"""
数据库连接和会话管理
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator

from app.core.config import settings

# 根据环境选择数据库
if settings.DB_HOST == "localhost" and settings.ENVIRONMENT == "development":
    # 开发环境使用SQLite
    DATABASE_URL = "sqlite:///./frp_collect.db"
    engine_kwargs = {
        "connect_args": {"check_same_thread": False},
        "echo": settings.DEBUG
    }
else:
    # 使用MySQL数据库
    DATABASE_URL = settings.DATABASE_URL
    engine_kwargs = {
        "pool_pre_ping": True,          # 连接前检查连接是否有效
        "pool_recycle": 300,             # 300秒后回收连接
        "pool_size": 10,                 # 连接池大小
        "max_overflow": 20,              # 超出pool_size后最多创建的连接数
        "pool_timeout": 30,              # 获取连接的超时时间（秒）
        "pool_reset_on_return": "rollback",  # 连接归还时自动回滚未提交的事务
        "echo": settings.DEBUG           # 调试模式下打印SQL
    }

# 创建数据库引擎
engine = create_engine(DATABASE_URL, **engine_kwargs)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 导入基础模型类
from app.models.base import Base


def get_db() -> Generator:
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库"""
    try:
        # 导入所有模型以确保它们被注册到Base.metadata
        from app.models import (
            User, Server, Order, FrpConfig, FrpPort, FrpLocalConfig,
            BalanceLog, SystemConfig, InstallTask, InstallTaskLog
            # AuditLog, EmailTemplate, ServerMonitor 已删除
        )

        print("📊 检查并创建数据库表...")

        # 检查表是否已存在，避免重复创建
        from sqlalchemy import inspect
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()

        # 检查关键表是否存在
        required_tables = ['frp_users', 'frp_install_tasks', 'frp_install_task_logs']
        missing_tables = [table for table in required_tables if table not in existing_tables]

        if not missing_tables:
            print("✅ 所有数据库表已存在，跳过创建")
        else:
            print(f"📋 发现缺失表: {missing_tables}")
            try:
                # 创建所有表（checkfirst=True 避免并发创建冲突）
                Base.metadata.create_all(bind=engine, checkfirst=True)
                print("✅ 数据库表创建成功")
            except Exception as create_error:
                # 如果是表已存在错误，说明其他进程已经创建了，这是正常的
                if "already exists" in str(create_error).lower():
                    print("✅ 数据库表已被其他进程创建，跳过")
                else:
                    print(f"⚠️ 数据库表创建警告: {create_error}")
                    # 不抛出异常，让应用继续启动

        # 检查是否需要创建默认用户
        db = SessionLocal()
        try:
            from app.models.user import User
            existing_users = db.query(User).count()
            if existing_users == 0:
                print("👤 未发现用户，创建默认用户...")
                create_default_users()
            else:
                print(f"👥 发现 {existing_users} 个用户，跳过默认用户创建")
        finally:
            db.close()

    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        # 不要抛出异常，让应用继续运行
        pass


def create_default_users():
    """创建默认用户"""
    from app.models.user import User, UserRole, UserStatus
    from app.utils.security import get_password_hash, generate_user_token

    db = SessionLocal()
    try:
        # 创建超级管理员用户
        print("👤 创建超级管理员用户...")
        admin_user = User(
            username="admin",
            email="admin@example.com",
            password=get_password_hash("admin123"),
            role=UserRole.SUPER_ADMIN,
            status=UserStatus.ACTIVE,
            balance=1000.00,
            token=generate_user_token(),
            email_verified=True
        )
        db.add(admin_user)

        # 创建普通管理员用户
        print("👤 创建管理员用户...")
        admin1_user = User(
            username="admin1",
            email="admin1@example.com",
            password=get_password_hash("admin123"),
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            balance=500.00,
            token=generate_user_token(),
            email_verified=True
        )
        db.add(admin1_user)

        # 创建普通用户示例
        print("👤 创建普通用户...")
        user_example = User(
            username="user1",
            email="user1@example.com",
            password=get_password_hash("user123"),
            role=UserRole.USER,
            status=UserStatus.ACTIVE,
            balance=100.00,
            token=generate_user_token(),
            email_verified=True
        )
        db.add(user_example)

        db.commit()
        print("✅ 默认用户创建成功")
        print("📋 默认用户信息:")
        print("   - 超级管理员: admin / admin123")
        print("   - 管理员: admin1 / admin123")
        print("   - 普通用户: user1 / user123")

    except Exception as e:
        print(f"❌ 创建默认用户失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()
