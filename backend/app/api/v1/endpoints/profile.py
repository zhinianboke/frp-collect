"""
个人中心API端点
"""
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime
from pydantic import BaseModel, EmailStr
import os
import uuid

from app.core.database import get_db
from app.models import User, BalanceLog, BalanceLogType, Order, OrderStatus
from app.utils.dependencies import get_current_user
from app.utils.security import get_password_hash, verify_password, generate_order_no

router = APIRouter()


class ProfileResponse(BaseModel):
    """个人信息响应"""
    id: int
    username: str
    email: str
    phone: Optional[str] = None
    avatar: Optional[str] = None
    balance: float
    role: str
    status: str
    token: Optional[str] = None
    created_at: datetime
    last_login_at: Optional[str] = None
    parent_admin_id: Optional[int] = None
    invite_code: Optional[str] = None

    class Config:
        from_attributes = True


class ProfileUpdateRequest(BaseModel):
    """个人信息更新请求"""
    email: EmailStr
    phone: Optional[str] = None
    avatar: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    """密码修改请求"""
    current_password: str
    new_password: str


class RechargeRequest(BaseModel):
    """充值请求"""
    amount: float
    payment_method: str = "alipay"


class BalanceRecordItem(BaseModel):
    """余额记录项"""
    id: int
    type: str
    amount: float
    balance_before: float
    balance_after: float
    description: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class BalanceRecordsResponse(BaseModel):
    """余额记录响应"""
    items: List[BalanceRecordItem]
    total: int
    page: int
    page_size: int


@router.get("", response_model=ProfileResponse)
@router.get("/", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user)
) -> Any:
    """获取个人信息"""
    return ProfileResponse.model_validate(current_user)


@router.put("", response_model=ProfileResponse)
@router.put("/", response_model=ProfileResponse)
def update_profile(
    profile_data: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新个人信息"""
    
    # 检查邮箱是否已被其他用户使用
    if profile_data.email != current_user.email:
        existing_user = db.query(User).filter(
            User.email == profile_data.email,
            User.id != current_user.id
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被使用"
            )
    
    # 更新用户信息
    current_user.email = profile_data.email
    current_user.phone = profile_data.phone
    current_user.avatar = profile_data.avatar
    current_user.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(current_user)
    
    return ProfileResponse.model_validate(current_user)


@router.put("/password")
def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """修改密码"""
    
    # 验证当前密码
    if not verify_password(password_data.current_password, current_user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前密码错误"
        )
    
    # 检查新密码长度
    if len(password_data.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="新密码长度不能少于6位"
        )
    
    # 更新密码
    current_user.password = get_password_hash(password_data.new_password)
    current_user.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "密码修改成功"}


@router.post("/avatar")
def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """上传头像"""
    
    # 检查文件类型
    if not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能上传图片文件"
        )
    
    # 检查文件大小（限制为2MB）
    if file.size > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件大小不能超过2MB"
        )
    
    # 生成文件名
    file_extension = file.filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{file_extension}"
    
    # 创建上传目录
    upload_dir = "uploads/avatars"
    os.makedirs(upload_dir, exist_ok=True)
    
    # 保存文件
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())
    
    # 更新用户头像URL
    avatar_url = f"/static/uploads/avatars/{filename}"
    current_user.avatar = avatar_url
    current_user.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"avatar_url": avatar_url}


@router.get("/balance-records", response_model=BalanceRecordsResponse)
def get_balance_records(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取余额记录"""
    
    query = db.query(BalanceLog).filter(BalanceLog.user_id == current_user.id)
    
    # 总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    records = query.order_by(desc(BalanceLog.created_at)).offset(offset).limit(page_size).all()
    
    # 构建响应
    items = []
    for record in records:
        items.append(BalanceRecordItem(
            id=record.id,
            type=record.type.value,
            amount=record.amount,
            balance_before=record.balance_before,
            balance_after=record.balance_after,
            description=record.description or "",
            created_at=record.created_at
        ))
    
    return BalanceRecordsResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size
    )


@router.post("/recharge")
def create_recharge_order(
    recharge_data: RechargeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建充值订单"""
    
    # 验证充值金额
    if recharge_data.amount <= 0 or recharge_data.amount > 10000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="充值金额必须在1-10000之间"
        )
    
    # 创建充值订单（这里简化处理，实际应该创建专门的充值订单表）
    order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        server_id=None,  # 充值订单没有关联服务器
        amount=recharge_data.amount,
        duration=0,  # 充值订单没有时长
        payment_method=recharge_data.payment_method,
        status=OrderStatus.PENDING
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # 这里应该调用支付接口，简化处理直接返回订单信息
    return {
        "order_id": order.id,
        "order_no": order.order_no,
        "amount": order.amount,
        "payment_method": order.payment_method,
        "message": "充值订单创建成功，请完成支付"
    }


@router.get("/security")
def get_security_settings(
    current_user: User = Depends(get_current_user)
) -> Any:
    """获取安全设置"""
    return {
        "email_verified": current_user.email_verified,
        "phone_verified": bool(current_user.phone),
        "two_factor_enabled": False,  # 暂未实现
        "last_login_at": current_user.last_login_at,
        "last_login_ip": current_user.last_login_ip
    }


@router.put("/security")
def update_security_settings(
    settings: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新安全设置"""

    # 这里可以实现两步验证等安全功能
    # 暂时返回成功消息
    return {"message": "安全设置更新成功"}


@router.post("/reset-token")
def reset_user_token(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """重置用户Token"""

    # 生成32位UUID作为新的token
    new_token = str(uuid.uuid4()).replace('-', '')

    # 更新用户token
    current_user.token = new_token
    current_user.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Token重置成功",
        "token": new_token
    }
