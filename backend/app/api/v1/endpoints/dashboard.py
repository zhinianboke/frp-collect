"""
仪表板API端点
"""
from typing import Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.core.database import get_db
from app.models import User, Server, Order, FrpConfig, UserRole, OrderStatus, ServerStatus, FrpProxyServer
from app.utils.dependencies import get_current_active_user

router = APIRouter()


class DashboardStats(BaseModel):
    """仪表板统计数据"""
    total_servers: int
    total_orders: int
    total_configs: int
    user_balance: float
    active_servers: int
    pending_orders: int
    monthly_revenue: float
    total_users: int


class OrderTrendItem(BaseModel):
    """订单趋势项"""
    date: str
    count: int
    amount: float


class ServerStatusItem(BaseModel):
    """服务器状态项"""
    status: str
    count: int
    percentage: float


class ActivityItem(BaseModel):
    """活动项"""
    id: int
    description: str
    time: datetime
    type: str


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取仪表板统计数据"""
    
    if current_user.role == UserRole.USER:
        # 普通用户统计
        user_orders = db.query(Order).filter(Order.user_id == current_user.id)
        user_configs = db.query(FrpConfig).filter(FrpConfig.user_id == current_user.id)
        
        # 统计用户能看到的服务器数量（与服务器管理页面逻辑保持一致）
        server_query = db.query(Server)
        if current_user.parent_admin_id:
            # 有关联管理员：管理员的服务器 + 管理员已对接且已上架的服务器
            proxy_server_ids = db.query(FrpProxyServer.server_id).filter(
                and_(
                    FrpProxyServer.user_id == current_user.parent_admin_id,
                    FrpProxyServer.is_listed == True
                )
            ).subquery()
            
            server_query = server_query.filter(
                or_(
                    Server.owner_id == current_user.parent_admin_id,
                    Server.id.in_(proxy_server_ids)
                )
            )
        # 没有关联管理员：显示所有服务器（不添加过滤条件）
        
        total_servers_count = server_query.count()
        active_servers_count = server_query.filter(Server.status == ServerStatus.ACTIVE).count()
        
        return DashboardStats(
            total_servers=total_servers_count,
            total_orders=user_orders.count(),
            total_configs=user_configs.count(),
            user_balance=current_user.balance or 0.0,
            active_servers=active_servers_count,
            pending_orders=user_orders.filter(Order.status == OrderStatus.PENDING).count(),
            monthly_revenue=0.0,
            total_users=0
        )
    
    elif current_user.role == UserRole.ADMIN:
        # 管理员统计（自己的服务器）
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"管理员仪表盘统计 - 用户ID: {current_user.id}, 用户名: {current_user.username}")
        
        # 查询该管理员的所有服务器
        admin_servers = db.query(Server).filter(Server.owner_id == current_user.id)
        total_servers_count = admin_servers.count()
        
        logger.info(f"管理员 {current_user.username} 的服务器总数: {total_servers_count}")
        
        # 如果服务器数量为0，记录详细信息
        if total_servers_count == 0:
            all_servers = db.query(Server).all()
            logger.warning(f"⚠️ 管理员 {current_user.username} (ID: {current_user.id}) 没有服务器")
            logger.warning(f"   数据库中服务器总数: {len(all_servers)}")
            if all_servers:
                logger.warning(f"   服务器所有者ID列表: {[s.owner_id for s in all_servers[:5]]}")
        
        admin_orders = db.query(Order).join(Server).filter(Server.owner_id == current_user.id)
        
        # 本月收入
        start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_revenue = admin_orders.filter(
            and_(
                Order.status == OrderStatus.PAID,
                Order.paid_at >= start_of_month
            )
        ).with_entities(func.sum(Order.amount)).scalar() or 0.0
        
        return DashboardStats(
            total_servers=total_servers_count,
            total_orders=admin_orders.count(),
            total_configs=0,
            user_balance=current_user.balance or 0.0,
            active_servers=admin_servers.filter(Server.status == ServerStatus.ACTIVE).count(),
            pending_orders=admin_orders.filter(Order.status == OrderStatus.PENDING).count(),
            monthly_revenue=float(monthly_revenue),
            total_users=0
        )
    
    else:
        # 超级管理员统计（全局）
        start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_revenue = db.query(Order).filter(
            and_(
                Order.status == OrderStatus.PAID,
                Order.paid_at >= start_of_month
            )
        ).with_entities(func.sum(Order.amount)).scalar() or 0.0
        
        return DashboardStats(
            total_servers=db.query(Server).count(),
            total_orders=db.query(Order).count(),
            total_configs=db.query(FrpConfig).count(),
            user_balance=current_user.balance or 0.0,
            active_servers=db.query(Server).filter(Server.status == ServerStatus.ACTIVE).count(),
            pending_orders=db.query(Order).filter(Order.status == OrderStatus.PENDING).count(),
            monthly_revenue=float(monthly_revenue),
            total_users=db.query(User).count()
        )


@router.get("/order-trends", response_model=List[OrderTrendItem])
def get_order_trends(
    days: int = 7,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取订单趋势数据"""
    
    # 计算日期范围
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days-1)
    
    # 构建查询
    query = db.query(
        func.date(Order.created_at).label('date'),
        func.count(Order.id).label('count'),
        func.sum(Order.amount).label('amount')
    )
    
    # 根据用户角色过滤
    if current_user.role == UserRole.USER:
        # 普通用户：只查询自己的订单
        query = query.filter(Order.user_id == current_user.id)
    elif current_user.role == UserRole.ADMIN:
        # 管理员：查询关联到自己服务器的订单
        query = query.join(Server).filter(Server.owner_id == current_user.id)
    
    # 日期范围过滤
    query = query.filter(
        func.date(Order.created_at).between(start_date, end_date)
    ).group_by(func.date(Order.created_at))
    
    results = query.all()
    
    # 构建完整的日期序列
    trends = []
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        date_str = current_date.strftime('%Y-%m-%d')
        
        # 查找对应日期的数据
        found = False
        for result in results:
            if result.date == current_date:
                trends.append(OrderTrendItem(
                    date=date_str,
                    count=result.count,
                    amount=float(result.amount or 0)
                ))
                found = True
                break
        
        if not found:
            trends.append(OrderTrendItem(
                date=date_str,
                count=0,
                amount=0.0
            ))
    
    return trends


@router.get("/server-status", response_model=List[ServerStatusItem])
def get_server_status_distribution(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器状态分布"""
    
    # 构建查询
    query = db.query(
        Server.status,
        func.count(Server.id).label('count')
    )
    
    # 根据用户角色过滤
    if current_user.role == UserRole.ADMIN:
        query = query.filter(Server.owner_id == current_user.id)
    elif current_user.role == UserRole.USER:
        # 普通用户只能看到可购买的服务器
        query = query.filter(
            and_(
                Server.status == ServerStatus.ACTIVE,
                Server.sale_price.isnot(None)
            )
        )
    
    results = query.group_by(Server.status).all()
    
    # 计算总数
    total = sum(result.count for result in results)
    
    # 构建响应
    status_distribution = []
    for result in results:
        percentage = (result.count / total * 100) if total > 0 else 0
        status_distribution.append(ServerStatusItem(
            status=result.status.value,
            count=result.count,
            percentage=round(percentage, 2)
        ))
    
    return status_distribution


@router.get("/activities", response_model=List[ActivityItem])
def get_recent_activities(
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取最近活动"""
    
    activities = []
    
    # 获取最近的订单活动
    order_query = db.query(Order)
    if current_user.role == UserRole.USER:
        order_query = order_query.filter(Order.user_id == current_user.id)
    elif current_user.role == UserRole.ADMIN:
        order_query = order_query.join(Server).filter(Server.owner_id == current_user.id)
    
    recent_orders = order_query.order_by(Order.created_at.desc()).limit(limit//2).all()
    
    for order in recent_orders:
        activities.append(ActivityItem(
            id=order.id,
            description=f"创建了订单 {order.order_no}",
            time=order.created_at,
            type="order"
        ))
    
    # 获取最近的配置活动（如果是普通用户）
    if current_user.role == UserRole.USER:
        recent_configs = db.query(FrpConfig).filter(
            FrpConfig.user_id == current_user.id
        ).order_by(FrpConfig.created_at.desc()).limit(limit//2).all()
        
        for config in recent_configs:
            activities.append(ActivityItem(
                id=config.id,
                description=f"创建了FRP配置",
                time=config.created_at,
                type="config"
            ))
    
    # 按时间排序
    activities.sort(key=lambda x: x.time, reverse=True)
    
    return activities[:limit]
