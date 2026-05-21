"""
订单管理API端点
"""
from typing import Any, Optional, List
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.core.database import get_db
from app.models import Order, User, Server, OrderStatus, UserRole, BalanceLog, BalanceLogType, ServerStatus
from app.utils.dependencies import get_current_active_user, get_admin_user
from app.utils.security import generate_order_no

router = APIRouter()


class OrderCreate(BaseModel):
    """订单创建模式"""
    server_id: int
    duration: int  # 天数
    payment_method: str = "balance"


class OrderListItem(BaseModel):
    """订单列表项"""
    id: int
    order_no: str
    user_id: int
    username: Optional[str] = None
    server_id: int
    server_name: str
    amount: float
    duration: int
    status: OrderStatus
    payment_method: Optional[str] = None
    created_at: datetime
    paid_at: Optional[datetime] = None
    expire_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """订单列表响应"""
    items: List[OrderListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("", response_model=OrderListResponse)
@router.get("/", response_model=OrderListResponse)
def get_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    order_no: str = Query(None),
    username: str = Query(None),
    status: str = Query(None),
    start_date: str = Query(None),
    end_date: str = Query(None),
    payment_method: str = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取订单列表"""
    query = db.query(Order).join(Server).join(User)

    # 根据用户角色过滤数据
    if current_user.role == UserRole.USER:
        # 普通用户只能看到自己的订单
        query = query.filter(Order.user_id == current_user.id)
    elif current_user.role == UserRole.ADMIN:
        # 管理员只能看到自己服务器的订单
        query = query.filter(Server.owner_id == current_user.id)
    elif current_user.role == UserRole.SUPER_ADMIN:
        # 超级管理员可以看到所有订单
        pass  # 不添加任何过滤条件

    # 订单号过滤
    if order_no:
        query = query.filter(Order.order_no.contains(order_no))

    # 用户名过滤（仅管理员和超级管理员可用）
    if username and current_user.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        query = query.filter(User.username.contains(username))

    # 状态过滤
    if status:
        if status == "pending":
            query = query.filter(Order.status == OrderStatus.PENDING)
        elif status == "paid":
            query = query.filter(Order.status == OrderStatus.PAID)
        elif status == "cancelled":
            query = query.filter(Order.status == OrderStatus.CANCELLED)
        elif status == "refunded":
            query = query.filter(Order.status == OrderStatus.REFUNDED)
    
    # 时间范围过滤
    if start_date:
        try:
            start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(Order.created_at >= start_datetime)
        except ValueError:
            pass  # 忽略无效的日期格式
    
    if end_date:
        try:
            end_datetime = datetime.strptime(end_date, "%Y-%m-%d")
            # 结束日期包含当天的所有时间
            end_datetime = end_datetime.replace(hour=23, minute=59, second=59)
            query = query.filter(Order.created_at <= end_datetime)
        except ValueError:
            pass  # 忽略无效的日期格式
    
    # 支付方式过滤
    if payment_method:
        query = query.filter(Order.payment_method == payment_method)

    # 总数
    total = query.count()

    # 按创建时间倒序排列
    query = query.order_by(Order.created_at.desc())

    # 分页查询，预加载关联数据避免N+1查询
    from sqlalchemy.orm import joinedload
    orders = query.options(
        joinedload(Order.server),
        joinedload(Order.user)
    ).offset(skip).limit(limit).all()

    # 构建响应数据
    items = []
    for order in orders:
        item_data = OrderListItem.from_orm(order)
        item_data.server_name = order.server.name if order.server else "未知"
        item_data.username = order.user.username if order.user else "未知"
        items.append(item_data)

    return OrderListResponse(
        items=items,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit,
        total_pages=(total + limit - 1) // limit
    )


@router.post("/", response_model=dict)
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建订单"""
    # 查找服务器
    server = db.query(Server).filter(Server.id == order_data.server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 检查服务器是否可购买
    if server.status != ServerStatus.ACTIVE or server.sale_price is None:
        return {
            "success": False,
            "message": "服务器不可购买"
        }
    
    # 计算订单金额
    daily_price = server.get_display_price()
    # 确保价格是Decimal类型
    if not isinstance(daily_price, Decimal):
        daily_price = Decimal(str(daily_price))
    total_amount = daily_price * order_data.duration
    
    # 检查余额（如果使用余额支付）
    if order_data.payment_method == "balance":
        if current_user.balance < total_amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="余额不足"
            )
    
    # 创建订单
    order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        server_id=server.id,
        amount=total_amount,
        duration=order_data.duration,
        payment_method=order_data.payment_method
    )
    
    db.add(order)
    db.flush()  # 获取订单ID
    
    # 如果使用余额支付，直接扣款并更新订单状态
    if order_data.payment_method == "balance":
        # 扣除余额
        balance_before = current_user.balance
        current_user.balance -= total_amount
        
        # 创建余额变更记录
        balance_log = BalanceLog(
            user_id=current_user.id,
            type=BalanceLogType.CONSUME,
            amount=total_amount,
            balance_before=balance_before,
            balance_after=current_user.balance,
            order_id=order.id,
            description=f"购买服务器 {server.name} {order_data.duration}天"
        )
        db.add(balance_log)
        
        # 更新订单状态
        order.status = OrderStatus.PAID
        order.paid_at = datetime.now()
        order.expire_at = datetime.now() + timedelta(days=order_data.duration)
    
    db.commit()
    db.refresh(order)
    
    return {"message": "订单创建成功", "order_id": order.id, "order_no": order.order_no}


@router.get("/{order_id}")
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取订单详情"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    elif current_user.role == UserRole.ADMIN and order.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    return order


@router.post("/{order_id}/refund")
def refund_order(
    order_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """订单退款"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    # 检查是否可以退款
    if not order.can_refund():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单不可退款"
        )
    
    # 计算退款金额（简化逻辑，实际应该根据剩余时间计算）
    refund_amount = order.amount
    # 确保退款金额是Decimal类型
    if not isinstance(refund_amount, Decimal):
        refund_amount = Decimal(str(refund_amount))
    
    # 退款到用户余额
    user = order.user
    balance_before = user.balance
    user.balance += refund_amount
    
    # 创建余额变更记录
    balance_log = BalanceLog(
        user_id=user.id,
        type=BalanceLogType.REFUND,
        amount=refund_amount,
        balance_before=balance_before,
        balance_after=user.balance,
        order_id=order.id,
        description=f"订单退款 {order.order_no}"
    )
    db.add(balance_log)
    
    # 更新订单状态
    order.status = OrderStatus.REFUNDED
    order.refund_amount = refund_amount
    order.refund_reason = "管理员退款"
    
    db.commit()
    
    return {"message": "退款成功", "refund_amount": float(refund_amount)}
