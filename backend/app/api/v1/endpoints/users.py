"""
用户管理API端点
"""
from typing import Any, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, date

from app.core.database import get_db
from app.models import User, UserRole, UserStatus, BalanceLog, BalanceLogType
from app.schemas.user import (
    UserListQuery, UserListResponse, UserListItem, UserDetail,
    UserCreateRequest, UserUpdateRequest, UserBalanceUpdateRequest,
    UserRegisterRequest, UserStatsResponse
)
from app.utils.dependencies import get_admin_user, get_super_admin_user, get_current_user
from app.utils.security import get_password_hash, generate_user_token, generate_invite_code

router = APIRouter()


@router.get("", response_model=UserListResponse)
@router.get("/", response_model=UserListResponse)
def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    search: str = Query(None),
    role: UserRole = Query(None),
    status: str = Query(None),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取用户列表"""
    query = db.query(User)
    
    # 搜索过滤
    if search:
        query = query.filter(
            or_(
                User.username.contains(search),
                User.email.contains(search)
            )
        )
    
    # 角色过滤
    if role:
        query = query.filter(User.role == role)
    
    # 状态过滤
    if status:
        query = query.filter(User.status == status)
    
    # 非超级管理员只能看到普通用户和管理员
    if not current_user.is_super_admin():
        query = query.filter(User.role != UserRole.SUPER_ADMIN)
    
    # 按最后登录时间倒序排列，未登录的排在最后
    query = query.order_by(User.last_login_at.desc())
    
    # 总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()
    
    return UserListResponse(
        items=[UserListItem.from_orm(user) for user in users],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/stats", response_model=UserStatsResponse)
def get_user_stats(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取用户统计信息"""
    # 总用户数
    total_users = db.query(User).count()
    
    # 活跃用户数
    active_users = db.query(User).filter(User.status == 'active').count()
    
    # 管理员用户数
    admin_users = db.query(User).filter(
        User.role.in_([UserRole.SUPER_ADMIN, UserRole.ADMIN])
    ).count()
    
    # 今日新增用户
    today = date.today()
    new_users_today = db.query(User).filter(
        func.date(User.created_at) == today
    ).count()
    
    # 总余额
    total_balance = db.query(func.sum(User.balance)).scalar() or 0
    
    return UserStatsResponse(
        total_users=total_users,
        active_users=active_users,
        admin_users=admin_users,
        new_users_today=new_users_today,
        total_balance=float(total_balance)
    )


@router.get("/managed-users/stats")
def get_managed_users_stats(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取管理员名下用户的统计信息"""
    # 基础查询：当前管理员名下的所有普通用户
    base_query = db.query(User).filter(
        User.parent_admin_id == current_user.id,
        User.role == UserRole.USER
    )
    
    # 总用户数
    total_users = base_query.count()
    
    # 活跃用户数
    active_users = base_query.filter(User.status == 'active').count()
    
    # 今日新增用户数
    today = date.today()
    new_users_today = base_query.filter(
        func.date(User.created_at) == today
    ).count()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "new_users_today": new_users_today
    }


@router.get("/managed-users", response_model=UserListResponse)
def get_managed_users(
    page: int = 1,
    page_size: int = 20,
    search: str = None,
    status: str = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取当前管理员名下的所有普通用户"""
    print(f"🔍 获取管理员用户列表 - 管理员: {current_user.username}, ID: {current_user.id}")
    print(f"📊 参数 - page: {page}, page_size: {page_size}, search: {search}, status: {status}")
    
    # 只查询当前管理员名下的普通用户
    query = db.query(User).filter(
        User.parent_admin_id == current_user.id,
        User.role == UserRole.USER
    )
    print(f"🔎 查询条件 - parent_admin_id: {current_user.id}, role: USER")
    
    # 搜索过滤
    if search:
        query = query.filter(
            or_(
                User.username.contains(search),
                User.email.contains(search)
            )
        )
    
    # 状态过滤
    if status:
        query = query.filter(User.status == status)
    
    # 按最后登录时间倒序排列，未登录的排在最后
    query = query.order_by(User.last_login_at.desc())
    
    # 总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()
    
    # 为每个用户查询套餐数量和订单数量
    from app.models import FrpConfig, Order
    user_items = []
    for user in users:
        config_count = db.query(FrpConfig).filter(
            FrpConfig.user_id == str(user.id)
        ).count()
        
        # 查询订单数量
        order_count = db.query(Order).filter(
            Order.user_id == user.id
        ).count()
        
        print(f"👤 用户 {user.username} (ID:{user.id}) 的套餐数: {config_count}, 订单数: {order_count}")
        
        user_dict = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'balance': user.balance,
            'status': user.status,
            'created_at': user.created_at,
            'last_login_at': user.last_login_at,
            'parent_admin_id': user.parent_admin_id,
            'invite_code': user.invite_code,
            'frp_config_count': config_count,
            'order_count': order_count
        }
        user_items.append(UserListItem(**user_dict))
    
    return UserListResponse(
        items=user_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{user_id}", response_model=UserDetail)
def get_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取用户详情"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 非超级管理员不能查看超级管理员信息
    if not current_user.is_super_admin() and user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    return UserDetail.from_orm(user)


@router.post("", response_model=UserDetail)
@router.post("/", response_model=UserDetail)
def create_user(
    user_data: UserCreateRequest,
    current_user: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建用户"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建用户
    user_kwargs = {
        'username': user_data.username,
        'email': user_data.email,
        'password': get_password_hash(user_data.password),
        'role': user_data.role,
        'balance': user_data.balance,
        'phone': user_data.phone,
        'token': generate_user_token(),
        'parent_admin_id': user_data.parent_admin_id
    }

    # 只有管理员权限的用户才生成邀请码
    if user_data.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        user_kwargs['invite_code'] = generate_invite_code()

    user = User(**user_kwargs)
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserDetail.from_orm(user)


@router.post("/register", response_model=UserDetail)
def register_user(
    user_data: UserRegisterRequest,
    db: Session = Depends(get_db)
) -> Any:
    """用户注册"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )

    # 根据用户类型处理邀请码验证
    parent_admin_id = None

    if user_data.is_seller:
        # 卖家（管理员）注册，不需要邀请码
        role = UserRole.ADMIN
    else:
        # 买家（普通用户）注册，需要邀请码
        role = UserRole.USER

        # 验证邀请码（买家必填）
        if not user_data.invitecode or not user_data.invitecode.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="买家注册需要邀请码，请通过管理员提供的邀请链接注册"
            )

        invite_code = user_data.invitecode.strip()

        # 根据邀请码查找对应的管理员用户
        admin_user = db.query(User).filter(
            User.invite_code == invite_code,
            User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN]),
            User.status == UserStatus.ACTIVE  # 确保管理员账户是活跃状态
        ).first()

        if not admin_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邀请码无效、不存在或对应的管理员账户已被禁用"
            )

        # 验证邀请码格式（可选：添加额外的格式验证）
        if len(invite_code) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邀请码格式不正确"
            )

        parent_admin_id = admin_user.id

    # 创建用户
    user_kwargs = {
        'username': user_data.username,
        'email': user_data.email,
        'password': get_password_hash(user_data.password),
        'role': role,
        'phone': user_data.phone,
        'token': generate_user_token(),
        'balance': 0.0,  # 所有用户余额默认为0
        'parent_admin_id': parent_admin_id  # 设置关联的管理员ID（仅买家有值）
    }

    # 只有管理员权限的用户才生成邀请码
    if role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        user_kwargs['invite_code'] = generate_invite_code()

    user = User(**user_kwargs)

    db.add(user)
    db.commit()
    db.refresh(user)

    return UserDetail.from_orm(user)


@router.put("/{user_id}", response_model=UserDetail)
def update_user(
    user_id: int,
    user_data: UserUpdateRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 非超级管理员不能修改超级管理员信息
    if not current_user.is_super_admin() and user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 更新字段
    update_data = user_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return UserDetail.from_orm(user)


@router.post("/{user_id}/balance", response_model=dict)
def update_user_balance(
    user_id: int,
    balance_data: UserBalanceUpdateRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新用户余额"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 记录余额变更前的金额
    balance_before = user.balance
    
    # 将 float 转换为 Decimal 类型以避免类型错误
    amount_decimal = Decimal(str(balance_data.amount))
    
    # 更新余额
    user.balance += amount_decimal
    
    # 创建余额变更记录
    balance_log = BalanceLog(
        user_id=user.id,
        type=BalanceLogType.REWARD if balance_data.amount > 0 else BalanceLogType.DEDUCT,
        amount=abs(amount_decimal),
        balance_before=balance_before,
        balance_after=user.balance,
        description=balance_data.description or "管理员调整余额"
    )
    
    db.add(balance_log)
    db.commit()
    
    return {"message": "余额更新成功", "new_balance": float(user.balance)}


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 不能删除自己
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户"
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "用户删除成功"}


@router.get("/me/invite-code")
def get_my_invite_code(
    current_user: User = Depends(get_current_user)
) -> Any:
    """获取当前用户的邀请码（仅管理员）"""
    # 检查用户是否是管理员
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员用户才有邀请码"
        )

    if not current_user.invite_code:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邀请码不存在"
        )

    return {
        "invite_code": current_user.invite_code,
        "username": current_user.username,
        "role": current_user.role
    }


@router.post("/me/regenerate-invite-code")
def regenerate_my_invite_code(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """重新生成当前用户的邀请码（仅管理员）"""
    # 检查用户是否是管理员
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员用户才能重新生成邀请码"
        )

    # 生成新的邀请码，确保唯一性
    max_attempts = 10
    for _ in range(max_attempts):
        new_invite_code = generate_invite_code()

        # 检查是否已存在
        existing_user = db.query(User).filter(User.invite_code == new_invite_code).first()
        if not existing_user:
            break
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成邀请码失败，请重试"
        )

    # 更新用户邀请码
    current_user.invite_code = new_invite_code
    db.commit()
    db.refresh(current_user)

    return {
        "message": "邀请码重新生成成功",
        "invite_code": new_invite_code
    }


@router.get("/validate-invite-code/{invite_code}")
def validate_invite_code(
    invite_code: str,
    db: Session = Depends(get_db)
) -> Any:
    """验证邀请码是否有效"""
    # 查找对应的管理员用户
    admin_user = db.query(User).filter(
        User.invite_code == invite_code,
        User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN])
    ).first()

    if admin_user:
        return {
            "valid": True,
            "admin_info": {
                "id": admin_user.id,
                "username": admin_user.username,
                "role": admin_user.role
            },
            "message": f"邀请码有效，来自管理员: {admin_user.username}"
        }
    else:
        return {
            "valid": False,
            "admin_info": None,
            "message": "邀请码无效或已过期"
        }


@router.get("/{user_id}/frp-configs")
def get_user_frp_configs(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取指定用户的所有FRP配置（管理员专用）"""
    try:
        from app.models import FrpConfig, Server
        
        # 查询目标用户
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 权限检查：管理员只能查看自己名下用户的配置
        if current_user.role == UserRole.ADMIN:
            if target_user.parent_admin_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权查看该用户的配置信息"
                )
        
        # 查询用户的所有FRP配置（使用左外连接以避免server为空的情况）
        # 按到期日降序排序
        configs = db.query(FrpConfig).filter(
            FrpConfig.user_id == str(user_id)
        ).outerjoin(Server, FrpConfig.server_id == Server.id).order_by(
            FrpConfig.mdate.desc()
        ).all()
        
        print(f"🔍 查询用户 {user_id} 的配置，user_id字符串: '{str(user_id)}'")
        print(f"📊 查询到 {len(configs)} 个配置")
        
        # 构建返回数据
        from app.models.frp_config import FrpLocalConfig
        config_list = []
        for config in configs:
            try:
                server = config.server if hasattr(config, 'server') else None
                
                # 安全获取ports
                ports = []
                try:
                    if hasattr(config, 'ports') and config.ports:
                        ports = [{"port": port.port} for port in config.ports]
                except Exception as port_error:
                    print(f"获取配置 {config.id} 的端口失败: {str(port_error)}")
                    ports = []
                
                # 查询该套餐已添加的通道数量
                tunnel_count = 0
                try:
                    tunnel_count = db.query(FrpLocalConfig).filter(
                        FrpLocalConfig.package_code == str(config.id)
                    ).count()
                except Exception as tunnel_error:
                    print(f"获取配置 {config.id} 的通道数量失败: {str(tunnel_error)}")
                    tunnel_count = 0
                
                config_data = {
                    "id": config.id if hasattr(config, 'id') else 0,
                    "user_id": config.user_id if hasattr(config, 'user_id') else "",
                    "username": config.username if hasattr(config, 'username') and config.username else "-",
                    "server_name": server.name if server and hasattr(server, 'name') else "未知服务器",
                    "server_address": server.host if server and hasattr(server, 'host') else "-",
                    "server_port": server.port if server and hasattr(server, 'port') else 0,
                    "vdate": config.vdate if hasattr(config, 'vdate') and config.vdate else "-",
                    "mdate": config.mdate if hasattr(config, 'mdate') and config.mdate else "-",
                    "status": config.status if hasattr(config, 'status') and config.status else "unknown",
                    "max_tunnels": config.max_tunnels if hasattr(config, 'max_tunnels') and config.max_tunnels else 5,
                    "tunnel_count": tunnel_count,  # 已添加的通道数量
                    "created_at": config.created_at.isoformat() if hasattr(config, 'created_at') and config.created_at else None,
                    "ports": ports
                }
                config_list.append(config_data)
                print(f"✅ 成功添加配置 {config.id}")
            except Exception as e:
                # 记录错误但仍然添加基本信息
                print(f"⚠️ 配置 {getattr(config, 'id', 'unknown')} 处理异常: {str(e)}")
                import traceback
                traceback.print_exc()
                # 添加一个最小化的配置信息，避免数量不一致
                try:
                    config_list.append({
                        "id": getattr(config, 'id', 0),
                        "user_id": getattr(config, 'user_id', ""),
                        "username": "-",
                        "server_name": "数据异常",
                        "server_address": "-",
                        "server_port": 0,
                        "vdate": "-",
                        "mdate": "-",
                        "status": "unknown",
                        "created_at": None,
                        "ports": []
                    })
                except:
                    pass
        
        return {
            "user_id": user_id,
            "username": target_user.username,
            "configs": config_list,
            "total": len(config_list)
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"获取用户FRP配置失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            detail=f"获取用户配置失败: {str(e)}"
        )


@router.patch("/{user_id}/frp-configs/{config_id}/max-tunnels")
def update_frp_config_max_tunnels(
    user_id: int,
    config_id: int,
    max_tunnels: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """修改指定套餐的通道上限（管理员专用）"""
    try:
        from app.models.frp_config import FrpConfig
        
        # 查询目标用户
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 权限检查：管理员只能修改自己名下用户的套餐
        if current_user.role == UserRole.ADMIN:
            if target_user.parent_admin_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权修改该用户的套餐配置"
                )
        
        # 查询FRP配置
        frp_config = db.query(FrpConfig).filter(
            FrpConfig.id == config_id,
            FrpConfig.user_id == str(user_id)
        ).first()
        
        if not frp_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="套餐配置不存在"
            )
        
        # 验证通道上限值
        if max_tunnels < 1 or max_tunnels > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="通道上限必须在1-100之间"
            )
        
        # 更新通道上限
        frp_config.max_tunnels = max_tunnels
        db.commit()
        db.refresh(frp_config)
        
        print(f"✅ 套餐 {config_id} 通道上限已更新为: {max_tunnels}")
        
        return {
            "message": "通道上限修改成功",
            "config_id": config_id,
            "max_tunnels": max_tunnels
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"修改通道上限失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"修改通道上限失败: {str(e)}"
        )


@router.patch("/{user_id}/frp-configs/{config_id}/expire-date")
def update_frp_config_expire_date(
    user_id: int,
    config_id: int,
    expire_date: str = Query(..., description="到期日期，格式：YYYY-MM-DD"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """修改指定套餐的到期日（管理员专用）"""
    try:
        from app.models.frp_config import FrpConfig
        from datetime import datetime
        
        # 查询目标用户
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 权限检查：管理员只能修改自己名下用户的套餐
        if current_user.role == UserRole.ADMIN:
            if target_user.parent_admin_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权修改该用户的套餐配置"
                )
        
        # 查询FRP配置
        frp_config = db.query(FrpConfig).filter(
            FrpConfig.id == config_id,
            FrpConfig.user_id == str(user_id)
        ).first()
        
        if not frp_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="套餐配置不存在"
            )
        
        # 验证日期格式
        try:
            expire_datetime = datetime.strptime(expire_date, '%Y-%m-%d')
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="日期格式错误，请使用 YYYY-MM-DD 格式"
            )
        
        # 验证日期不能是过去的日期（可选，根据需求决定是否启用）
        # today = datetime.now().date()
        # if expire_datetime.date() < today:
        #     raise HTTPException(
        #         status_code=status.HTTP_400_BAD_REQUEST,
        #         detail="到期日期不能早于今天"
        #     )
        
        # 更新到期日期
        frp_config.mdate = expire_date
        db.commit()
        db.refresh(frp_config)
        
        print(f"✅ 套餐 {config_id} 到期日期已更新为: {expire_date}")
        
        return {
            "message": "到期日期修改成功",
            "config_id": config_id,
            "expire_date": expire_date
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"修改到期日期失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"修改到期日期失败: {str(e)}"
        )


@router.get("/{user_id}/orders")
def get_user_orders(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取指定用户的所有订单（管理员专用）"""
    try:
        from app.models import Order, Server
        
        # 查询目标用户
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 权限检查：管理员只能查看自己名下用户的订单
        if current_user.role == UserRole.ADMIN:
            if target_user.parent_admin_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权查看该用户的订单信息"
                )
        
        # 查询用户的所有订单，按时间倒序排列
        orders = db.query(Order).filter(
            Order.user_id == user_id
        ).order_by(Order.created_at.desc()).all()
        
        print(f"🔍 查询用户 {user_id} 的订单，共 {len(orders)} 个")
        
        # 构建返回数据
        order_list = []
        for order in orders:
            try:
                # 查询服务器信息
                server = None
                if order.server_id:
                    server = db.query(Server).filter(Server.id == order.server_id).first()
                
                # 将OrderStatus枚举转换为字符串
                status_str = order.status.value if hasattr(order.status, 'value') else str(order.status)
                
                order_data = {
                    "id": order.id,
                    "order_no": order.order_no,
                    "user_id": order.user_id,
                    "server_id": order.server_id,
                    "server_name": order.server_name if order.server_name else (server.name if server else "-"),
                    "package_name": order.package_name if order.package_name else "-",
                    "amount": float(order.amount) if order.amount else 0.0,
                    "final_amount": float(order.final_amount) if order.final_amount else 0.0,
                    "duration": order.duration if order.duration else 0,
                    "status": status_str,
                    "payment_method": order.payment_method if order.payment_method else "-",
                    "created_at": order.created_at.strftime('%Y-%m-%d %H:%M:%S') if order.created_at else "-",
                    "paid_at": order.paid_at.strftime('%Y-%m-%d %H:%M:%S') if order.paid_at else "-",
                    "expire_at": order.expire_at.strftime('%Y-%m-%d %H:%M:%S') if order.expire_at else "-",
                }
                order_list.append(order_data)
                
            except Exception as e:
                print(f"⚠️ 订单 {getattr(order, 'id', 'unknown')} 处理异常: {str(e)}")
                import traceback
                traceback.print_exc()
                # 添加一个最小化的订单信息，避免数量不一致
                try:
                    order_list.append({
                        "id": getattr(order, 'id', 0),
                        "order_no": getattr(order, 'order_no', "-"),
                        "user_id": getattr(order, 'user_id', 0),
                        "server_id": getattr(order, 'server_id', 0),
                        "server_name": "数据异常",
                        "package_name": "-",
                        "amount": 0.0,
                        "final_amount": 0.0,
                        "duration": 0,
                        "status": "unknown",
                        "payment_method": "-",
                        "created_at": "-",
                        "paid_at": "-",
                        "expire_at": "-",
                    })
                except:
                    pass
        
        return {
            "user_id": user_id,
            "username": target_user.username,
            "orders": order_list,
            "total": len(order_list)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"获取用户订单失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户订单失败: {str(e)}"
        )


@router.get("/balance-logs")
def get_balance_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    user_id: int = Query(None),
    type: str = Query(None),
    start_date: str = Query(None),
    end_date: str = Query(None),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取余额变动日志（管理员查看所有管理的用户）"""
    
    # 构建基础查询
    query = db.query(BalanceLog).join(User, BalanceLog.user_id == User.id)
    
    # 根据用户角色过滤数据
    if current_user.role == UserRole.ADMIN:
        # 普通管理员只能看到自己邀请的用户的余额变动
        query = query.filter(User.invited_by == current_user.id)
    elif current_user.role == UserRole.SUPER_ADMIN:
        # 超级管理员可以看到所有余额变动
        pass
    
    # 用户筛选
    if user_id:
        query = query.filter(BalanceLog.user_id == user_id)
    
    # 类型筛选
    if type:
        if type == "recharge":
            query = query.filter(BalanceLog.type == BalanceLogType.RECHARGE)
        elif type == "consume":
            query = query.filter(BalanceLog.type == BalanceLogType.CONSUME)
        elif type == "refund":
            query = query.filter(BalanceLog.type == BalanceLogType.REFUND)
    
    # 时间范围过滤
    if start_date:
        try:
            start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(BalanceLog.created_at >= start_datetime)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_datetime = datetime.strptime(end_date, "%Y-%m-%d")
            end_datetime = end_datetime.replace(hour=23, minute=59, second=59)
            query = query.filter(BalanceLog.created_at <= end_datetime)
        except ValueError:
            pass
    
    # 总数
    total = query.count()
    
    # 按创建时间倒序排列
    query = query.order_by(BalanceLog.created_at.desc())
    
    # 分页查询
    from sqlalchemy.orm import joinedload
    logs = query.options(joinedload(BalanceLog.user)).offset(skip).limit(limit).all()
    
    # 构建响应数据
    items = []
    for log in logs:
        items.append({
            "id": log.id,
            "user_id": log.user_id,
            "username": log.user.username if log.user else "未知用户",
            "type": log.type.value,
            "amount": float(log.amount),
            "balance_before": float(log.balance_before),
            "balance_after": float(log.balance_after),
            "description": log.description or "",
            "created_at": log.created_at
        })
    
    return {
        "items": items,
        "total": total,
        "page": (skip // limit) + 1,
        "page_size": limit,
        "total_pages": (total + limit - 1) // limit
    }