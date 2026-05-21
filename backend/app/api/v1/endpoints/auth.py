"""
认证相关API端点
"""
from datetime import timedelta, datetime
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models import User
from app.models.user import UserStatus, UserRole
from app.schemas.auth import (
    LoginRequest, LoginResponse, RegisterRequest, UserResponse,
    ChangePasswordRequest, ResetPasswordRequest, SendEmailCodeRequest,
    CaptchaResponse, TokenResponse, EmailLoginRequest
)
from app.utils.security import (
    create_access_token, get_password_hash, verify_password,
    generate_user_token, validate_email, validate_username, validate_password,
    generate_invite_code
)
from app.utils.dependencies import get_current_active_user

router = APIRouter()


@router.post("/login")
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
) -> Any:
    """用户登录"""
    # 查找用户（支持用户名或邮箱登录）
    user = None
    if validate_email(login_data.username):
        user = db.query(User).filter(User.email == login_data.username).first()
    else:
        user = db.query(User).filter(User.username == login_data.username).first()

    if not user or not verify_password(login_data.password, user.password):
        return {"success": False, "message": "用户名或密码错误"}

    if user.status != UserStatus.ACTIVE:
        return {"success": False, "message": "账户已被禁用"}

    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    # 更新最后登录信息
    user.last_login_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    db.commit()

    return {
        "success": True,
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "balance": float(user.balance) if user.balance is not None else 0.0,
            "token": user.token,  # 添加数据库中的用户token字段
            "created_at": user.created_at.isoformat(),
            "updated_at": user.updated_at.isoformat()
        }
    }


@router.post("/email-login")
def email_login(
    login_data: EmailLoginRequest,
    db: Session = Depends(get_db)
) -> Any:
    """邮箱验证码登录"""
    from app.services.verification_service import get_verification_service

    # 先检查用户是否存在
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user:
        return {"success": False, "message": "用户不存在"}

    if user.status != UserStatus.ACTIVE:
        return {"success": False, "message": "账户已被禁用"}

    # 验证邮箱验证码（只验证不删除）
    verification_service = get_verification_service()
    if not verification_service.check_code(login_data.email, login_data.code, "login"):
        return {"success": False, "message": "邮箱验证码错误或已过期"}

    # 验证成功，删除验证码
    verification_service.delete_code(login_data.email, "login")

    # 生成访问令牌
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    # 更新最后登录信息
    user.last_login_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    db.commit()

    return {
        "success": True,
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "balance": float(user.balance) if user.balance is not None else 0.0,
            "token": user.token,  # 添加数据库中的用户token字段
            "created_at": user.created_at.isoformat(),
            "updated_at": user.updated_at.isoformat()
        }
    }


@router.post("/register", response_model=dict)
def register(
    register_data: RegisterRequest,
    db: Session = Depends(get_db)
) -> Any:
    """用户注册"""
    from app.services.verification_service import get_verification_service

    # 只验证邮箱验证码（图形验证码在发送邮箱验证码时已验证）
    # 使用check_code只验证不删除，注册成功后再删除
    verification_service = get_verification_service()
    if not verification_service.check_code(register_data.email, register_data.email_code, "register"):
        return {"success": False, "message": "邮箱验证码错误或已过期"}

    # 验证用户名格式
    if not validate_username(register_data.username):
        return {"success": False, "message": "用户名格式不正确，只能包含字母、数字、下划线，长度3-20个字符"}

    # 验证密码强度
    if not validate_password(register_data.password):
        return {"success": False, "message": "密码强度不够，至少8位且包含字母和数字"}

    # 检查用户名是否已存在
    if db.query(User).filter(User.username == register_data.username).first():
        return {"success": False, "message": "用户名已存在"}

    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == register_data.email).first():
        return {"success": False, "message": "邮箱已被注册"}

    # 根据用户类型处理邀请码验证
    parent_admin_id = None

    if register_data.is_seller:
        # 卖家（管理员）注册，不需要邀请码
        role = UserRole.ADMIN
    else:
        # 买家（普通用户）注册，需要邀请码
        role = UserRole.USER

        # 如果邀请码为空，使用默认邀请码
        if not register_data.invitecode or not register_data.invitecode.strip():
            invite_code = "73aea9886c394c8d"  # 默认邀请码
        else:
            invite_code = register_data.invitecode.strip()

        # 根据邀请码查找对应的管理员用户
        admin_user = db.query(User).filter(
            User.invite_code == invite_code,
            User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN]),
            User.status == UserStatus.ACTIVE  # 确保管理员账户是活跃状态
        ).first()

        if not admin_user:
            return {"success": False, "message": "邀请码无效、不存在或对应的管理员账户已被禁用"}

        # 验证邀请码格式（可选：添加额外的格式验证）
        if len(invite_code) < 6:
            return {"success": False, "message": "邀请码格式不正确"}

        parent_admin_id = admin_user.id

    # 创建新用户
    user_kwargs = {
        'username': register_data.username,
        'email': register_data.email,
        'password': get_password_hash(register_data.password),
        'role': role,
        'phone': register_data.phone,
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

    # 注册成功后删除邮箱验证码
    verification_service.delete_code(register_data.email, "register")

    return {"success": True, "message": "注册成功"}


@router.post("/logout")
def logout(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """用户登出"""
    # 这里可以添加token黑名单逻辑
    return {"message": "登出成功"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """获取当前用户信息"""
    return UserResponse.model_validate(current_user)


@router.post("/change-password")
def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """修改密码"""
    # 验证旧密码
    if not verify_password(password_data.old_password, current_user.password):
        return {
            "success": False,
            "message": "原密码错误"
        }

    # 验证新密码强度
    if not validate_password(password_data.new_password):
        return {
            "success": False,
            "message": "新密码强度不够，至少8位且包含字母和数字"
        }
    
    # 更新密码
    current_user.password = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"message": "密码修改成功"}


@router.get("/captcha", response_model=CaptchaResponse)
def get_captcha() -> Any:
    """获取图形验证码"""
    from app.services.captcha_service import captcha_service

    try:
        captcha_id, captcha_image = captcha_service.generate_captcha()
        return CaptchaResponse(
            captcha_id=captcha_id,
            captcha_image=captcha_image
        )
    except Exception as e:
        print(f"生成验证码失败: {e}")
        # 备用方案：返回简单的验证码
        import uuid
        captcha_id = str(uuid.uuid4())
        captcha_image = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAHgAAAAoCAYAAAA16j4lAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAALEgAACxIB0t1+/AAAABx0RVh0U29mdHdhcmUAQWRvYmUgRmlyZXdvcmtzIENTNui8sowAAAAWdEVYdENyZWF0aW9uIFRpbWUAMDcvMTQvMTfqNTDiAAAA"
        return CaptchaResponse(
            captcha_id=captcha_id,
            captcha_image=captcha_image
        )


@router.post("/send-email-code")
def send_email_code(
    email_data: SendEmailCodeRequest,
    db: Session = Depends(get_db)
) -> Any:
    """发送邮箱验证码"""
    from app.services.captcha_service import captcha_service
    from app.services.verification_service import get_verification_service

    # 验证图形验证码
    if not captcha_service.verify_captcha(email_data.captcha_id, email_data.captcha):
        return {"success": False, "message": "图形验证码错误"}

    verification_service = get_verification_service()

    # 检查是否可以发送验证码（防止频繁发送）
    can_send, wait_time = verification_service.can_send_code(email_data.email, email_data.purpose)
    if not can_send:
        return {"success": False, "message": f"发送过于频繁，请等待 {wait_time} 秒后再试"}

    # 根据用途检查邮箱状态
    user = db.query(User).filter(User.email == email_data.email).first()
    if email_data.purpose == "register":
        # 注册时邮箱不应该存在
        if user:
            return {"success": False, "message": "邮箱已被注册"}
    elif email_data.purpose == "login":
        # 登录时邮箱必须存在且账户活跃
        if not user:
            return {"success": False, "message": "邮箱未注册"}
        if user.status != UserStatus.ACTIVE:
            return {"success": False, "message": "账户已被禁用"}

    # 生成验证码
    verification_code = verification_service.generate_code()

    # 发送邮件
    try:
        from app.services.email_service import get_email_service
        # 验证码发送是关键流程，必须保证邮件服务可用
        email_service = get_email_service(required=True)
        purpose_text = "注册验证" if email_data.purpose == "register" else "登录验证"
        success = email_service.send_verification_code(
            email=email_data.email,
            code=verification_code,
            purpose=purpose_text
        )

        if success:
            # 存储验证码到Redis
            if verification_service.store_code(email_data.email, verification_code, email_data.purpose):
                return {"success": True, "message": "验证码已发送，请查收邮件"}
            else:
                return {"success": False, "message": "验证码存储失败"}
        else:
            return {"success": False, "message": "邮件发送失败"}
    except ValueError as e:
        # 邮件服务不可用（配置缺失等）
        logger.error(f"邮件服务不可用: {e}")
        return {"success": False, "message": "邮件服务暂时不可用，请稍后重试或联系管理员"}
    except Exception as e:
        logger.error(f"发送验证码异常: {e}")
        return {"success": False, "message": "邮件发送失败，请稍后重试"}


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """刷新访问令牌"""
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(current_user.id)}, expires_delta=access_token_expires
    )
    
    return TokenResponse(access_token=access_token)
