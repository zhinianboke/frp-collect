"""
FRP代理服务管理系统后端主入口
"""
import uvicorn
import os
import sys
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db
from app.core.redis import init_redis, close_redis
from app.api.v1.api import api_router

# 配置日志级别
log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

# 配置日志处理器
handlers = [logging.StreamHandler(sys.stdout)]

# 如果配置了日志文件，创建文件处理器
if settings.LOG_FILE:
    try:
        log_dir = os.path.dirname(settings.LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        handlers.append(logging.FileHandler(settings.LOG_FILE, encoding='utf-8'))
    except Exception as e:
        print(f"⚠️ 无法创建日志文件 {settings.LOG_FILE}: {e}")

logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)

logger = logging.getLogger(__name__)
logger.info(f"📋 日志级别设置为: {settings.LOG_LEVEL}")


def check_required_dependencies():
    """检查必要的依赖是否已安装"""
    missing_deps = []
    warnings = []
    
    # 检查支付相关依赖
    try:
        import alipay
    except ImportError:
        missing_deps.append('alipay-sdk-python>=3.7.0')
    
    # 检查加密相关依赖
    try:
        import cryptography
    except ImportError:
        missing_deps.append('cryptography>=43.0.0')
    
    # 检查bcrypt（密码哈希）
    try:
        import bcrypt
    except ImportError:
        missing_deps.append('bcrypt>=4.2.0')
    
    # 检查Redis
    try:
        import redis
    except ImportError:
        missing_deps.append('redis>=5.1.0')
    
    # 检查SQLAlchemy
    try:
        import sqlalchemy
    except ImportError:
        missing_deps.append('sqlalchemy>=2.0.35')
    
    # 检查FastAPI
    try:
        import fastapi
        # 简单的版本检查（不依赖packaging）
        version_parts = fastapi.__version__.split('.')
        major_version = int(version_parts[0])
        minor_version = int(version_parts[1]) if len(version_parts) > 1 else 0
        if major_version == 0 and minor_version < 100:
            warnings.append(f"FastAPI版本过旧 ({fastapi.__version__})，建议升级到0.115.0+")
    except ImportError:
        missing_deps.append('fastapi>=0.115.0')
    except (ValueError, IndexError):
        # 版本解析失败，跳过版本检查
        pass
    
    # 如果有缺失的依赖
    if missing_deps:
        error_msg = (
            f"\n❌ 缺少必要依赖:\n"
            f"{''.join([f'  - {dep}' + chr(10) for dep in missing_deps])}\n"
            f"请运行以下命令安装:\n"
            f"  pip install {' '.join(missing_deps)}\n"
            f"或者:\n"
            f"  pip install -r requirements.txt\n"
        )
        logger.critical(error_msg)
        print(error_msg)
        sys.exit(1)
    
    # 如果有警告
    if warnings:
        for warning in warnings:
            logger.warning(f"⚠️  {warning}")
            print(f"⚠️  {warning}")
    
    logger.info("✅ 所有必要依赖检查通过")
    print("✅ 依赖检查通过")


# 启动时检查依赖
try:
    check_required_dependencies()
except SystemExit:
    raise
except Exception as e:
    logger.error(f"依赖检查失败: {e}")
    print(f"⚠️  依赖检查失败: {e}")
    # 继续启动，但记录警告


# 初始化数据库
try:
    init_db()
except Exception as e:
    print(f"⚠️ 数据库初始化警告: {e}")
    print("🔄 应用将继续启动，请检查数据库配置")
    # 继续启动服务器

# 初始化Redis
try:
    init_redis()
except Exception as e:
    pass  # 继续启动服务器

# 初始化数据字典（简单安全模式）
try:
    from app.utils.init_datadict_simple import init_default_datadict_simple
    init_default_datadict_simple()
except Exception as e:
    print(f"⚠️ 数据字典初始化警告: {e}")
    # 继续启动服务器

# 初始化定时任务
try:
    from app.utils.init_scheduled_tasks import init_default_scheduled_tasks
    init_default_scheduled_tasks()
except Exception as e:
    pass  # 继续启动服务器

# 启动后台定时任务（临时禁用）
# try:
#     import asyncio
#     import threading
#     from app.services.scheduler_service import run_scheduler

#     def start_background_scheduler():
#         """在后台线程中启动定时任务"""
#         loop = asyncio.new_event_loop()
#         asyncio.set_event_loop(loop)
#         try:
#             loop.run_until_complete(run_scheduler())
#         except Exception as e:
#             print(f"定时任务启动失败: {e}")
#         finally:
#             loop.close()

#     # 在后台线程中启动定时任务
#     scheduler_thread = threading.Thread(target=start_background_scheduler, daemon=True)
#     scheduler_thread.start()
#     print("✅ 后台定时任务已启动")
# except Exception as e:
#     print(f"❌ 定时任务启动失败: {e}")
#     pass  # 继续启动服务器

print("⚠️ 定时任务调度器已临时禁用（包括服务器监控告警）")


# 创建FastAPI应用实例
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="FRP代理服务管理系统API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    debug=True  # 启用调试模式查看详细错误
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS + [
        f"http://localhost:{os.getenv('FRONTEND_PORT', '4000')}",
        f"http://127.0.0.1:{os.getenv('FRONTEND_PORT', '4000')}"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
)

# 添加详细的验证错误处理器
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """捕获并打印详细的验证错误"""
    print("=" * 80)
    print("❌ 请求验证失败!")
    print(f"📍 URL: {request.url}")
    print(f"📍 Method: {request.method}")
    print(f"📍 错误详情:")
    for error in exc.errors():
        print(f"  - 字段: {error.get('loc')}")
        print(f"    类型: {error.get('type')}")
        print(f"    消息: {error.get('msg')}")
        print(f"    输入: {error.get('input')}")
    print("=" * 80)
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body}
    )

# 启动时执行数据库迁移和检查
@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化工作"""
    try:
        logger.info("=" * 50)
        logger.info("🚀 开始启动时数据库检查和迁移")
        logger.info("=" * 50)
        
        # 执行max_tunnels字段迁移
        try:
            from migrations.add_max_tunnels_to_frp_config import add_max_tunnels_field
            logger.info("📊 检查并添加 max_tunnels 字段...")
            add_max_tunnels_field()
        except Exception as e:
            logger.error(f"❌ max_tunnels 字段迁移失败: {str(e)}")
            # 不阻止应用启动
        
        # 修复所有ENUM列
        try:
            from app.utils.fix_all_enum_columns import fix_all_enum_columns
            logger.info("📊 检查并修复所有ENUM列...")
            fix_all_enum_columns()
        except Exception as e:
            logger.error(f"❌ ENUM列修复失败: {str(e)}")
            # 不阻止应用启动
        
        logger.info("=" * 50)
        logger.info("✅ 数据库检查和迁移完成")
        logger.info("=" * 50)
    except Exception as e:
        logger.error(f"❌ 启动时初始化失败: {str(e)}")
        # 不阻止应用启动


# 注册API路由
app.include_router(api_router, prefix=settings.API_V1_STR)

# 创建独立的公共API路由器
from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models import User, Server, Order
from app.models.user import UserRole
from app.utils.security import get_password_hash
from datetime import datetime, timedelta
import string
import secrets
import uuid
import requests
import json

public_api_router = APIRouter()


def get_frp_cookie(server_id: int, db: Session) -> str:
    """获取FRP管理面板的cookie"""
    try:

        # 查询服务器信息
        server = db.query(Server).filter(Server.id == server_id).first()
        if not server:
            return ""

        # 检查服务器配置
        if not all([server.ip, server.frp_dashboard_port, server.frp_dashboard_user, server.frp_dashboard_pwd]):
            return ""

        # 尝试从Redis缓存获取cookie
        try:
            from app.core.redis import RedisUtil
            cache_key = f"frp_cookies:server_{server_id}"
            cookies = RedisUtil.get(cache_key)
            if cookies:
                return cookies
        except Exception as e:
            pass  # 缓存获取失败，继续尝试登录

        # 缓存中没有，尝试登录获取
        login_url = f"http://{server.ip}:{server.frp_dashboard_port}/login"

        headers = {
            "accept": "application/json, text/javascript, */*; q=0.01",
            "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
            "cache-control": "no-cache",
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "pragma": "no-cache",
            "x-requested-with": "XMLHttpRequest",
            "Referer": f"http://{server.ip}:{server.frp_dashboard_port}/"
        }

        # 登录数据
        login_data = f"username={server.frp_dashboard_user}&password={server.frp_dashboard_pwd}"

        response = requests.post(login_url, data=login_data, headers=headers, timeout=10)

        if response.status_code == 200:
            # 解析响应JSON
            try:
                response_json = response.json()
                if response_json.get('success', False):
                    # 获取Set-Cookie头
                    set_cookie = response.headers.get('Set-Cookie', '')
                    if set_cookie:
                        # 处理cookie，去掉"; Path=/"
                        cookies = set_cookie.replace("; Path=/", "")

                        # 保存到缓存
                        try:
                            from app.core.redis import RedisUtil
                            RedisUtil.set(cache_key, cookies, ex=3600)  # 1小时过期
                        except Exception as e:
                            pass  # 缓存保存失败

                        return cookies
                    else:
                        return ""
                else:
                    return ""
            except json.JSONDecodeError:
                return ""
        else:
            return ""

    except requests.exceptions.Timeout:
        return ""
    except requests.exceptions.ConnectionError:
        return ""
    except Exception as e:
        return ""


# 注册公共API路由
app.include_router(public_api_router, prefix="/public/frp-config", tags=["FRP配置-公共"])

# 静态文件服务
import os
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


# 数据库会话上下文管理器（用于非FastAPI端点）
from contextlib import contextmanager

@contextmanager
def get_db_context():
    """数据库会话上下文管理器 - 确保会话正确关闭"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "FRP代理服务管理系统API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/auto-create-user")
async def auto_create_user_with_package_direct(token: str, server_id: int):
    """
    自动创建用户并分配套餐 - 无认证版本

    该接口完全不受权限控制，通过token验证管理员身份
    """

    # 使用上下文管理器管理数据库会话
    with get_db_context() as db:
        # 1. 验证管理员token
        from app.models import User, Server, Order, FrpConfig
        from app.models.user import UserRole
        from app.models.order import OrderStatus

        admin_user = db.query(User).filter(User.token == token).first()
        if not admin_user:
            return {
                "success": False,
                "message": "无效的管理员token"
            }

        # 检查是否为管理员
        if admin_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
            return {
                "success": False,
                "message": "权限不足，需要管理员权限"
            }


        # 2. 验证服务器是否存在
        server = db.query(Server).filter(Server.id == server_id).first()
        if not server:
            return {
                "success": False,
                "message": "服务器不存在"
            }


        # 3. 验证服务器所有权（只有服务器所有者才能创建套餐）
        if admin_user.role == UserRole.ADMIN and server.owner_id != admin_user.id:
            return {
                "success": False,
                "message": "权限不足，只能为自己的服务器创建套餐"
            }


        # 4. 生成随机用户名（5位字符）
        import string
        import secrets

        def generate_random_username(length: int = 5) -> str:
            alphabet = string.ascii_lowercase + string.digits
            return ''.join(secrets.choice(alphabet) for _ in range(length))

        username = None
        max_attempts = 10
        for _ in range(max_attempts):
            temp_username = generate_random_username(5)
            # 检查用户名是否已存在
            existing_user = db.query(User).filter(User.username == temp_username).first()
            if not existing_user:
                username = temp_username
                break

        if not username:
            return {
                "success": False,
                "message": "无法生成唯一用户名"
            }

        # 4. 生成随机密码（8位字符）
        def generate_random_password(length: int = 8) -> str:
            alphabet = string.ascii_letters + string.digits
            return ''.join(secrets.choice(alphabet) for _ in range(length))

        password = generate_random_password(8)


        # 5. 创建用户
        from app.utils.security import get_password_hash
        import uuid

        new_user = User(
            username=username,
            email=f"{username}@auto.generated",  # 自动生成邮箱
            password=get_password_hash(password),
            role=UserRole.USER,
            balance=0.0,
            token=str(uuid.uuid4()).replace('-', ''),  # 生成32位UUID token
            status="active",
            parent_admin_id=admin_user.id,  # 设置父管理员
            phone=None
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)


        # 6. 生成FRP认证用户名和密码
        def generate_frp_username(length: int = 8) -> str:
            alphabet = string.ascii_lowercase + string.digits
            return ''.join(secrets.choice(alphabet) for _ in range(length))

        def generate_frp_password(length: int = 12) -> str:
            alphabet = string.ascii_letters + string.digits
            return ''.join(secrets.choice(alphabet) for _ in range(length))

        frp_username = None
        for _ in range(max_attempts):
            temp_frp_username = generate_frp_username(8)
            # 检查FRP用户名是否已存在
            existing_config = db.query(FrpConfig).filter(FrpConfig.username == temp_frp_username).first()
            if not existing_config:
                frp_username = temp_frp_username
                break

        if not frp_username:
            return {
                "success": False,
                "message": "无法生成唯一FRP用户名"
            }

        frp_password = generate_frp_password(12)


        # 7. 创建FRP配置
        from datetime import datetime, timedelta

        current_time = datetime.now()
        expire_time = current_time + timedelta(days=30)  # 30天有效期

        # 格式化日期为字符串
        vdate = current_time.strftime('%Y-%m-%d')
        mdate = expire_time.strftime('%Y-%m-%d')

        frp_config = FrpConfig(
            user_id=str(new_user.id),
            username=frp_username,
            password=frp_password,
            server_id=server_id,
            vdate=vdate,
            mdate=mdate,
            status='active'
        )

        db.add(frp_config)
        db.commit()
        db.refresh(frp_config)


        # 8. 创建订单记录（用于记录）
        order = Order(
            order_no=f"AUTO{current_time.strftime('%Y%m%d%H%M%S')}{secrets.randbelow(1000):03d}",
            user_id=new_user.id,
            server_id=server_id,
            package_id=frp_config.id,
            package_name=f"{server.name} - 自动创建套餐",
            server_name=server.name,
            amount=0.0,  # 免费套餐
            original_price=0.0,
            final_amount=0.0,
            discount_amount=0.0,
            duration=30,  # 30天
            current_expire_date=current_time,
            new_expire_date=expire_time,
            status=OrderStatus.ACTIVE,  # 直接设置为已开通
            payment_method="auto_create",
            payment_channel="auto_create",
            paid_at=current_time
        )

        db.add(order)
        db.commit()
        db.refresh(order)


        # 9. 调用外部API创建FRP用户
        try:

            # 获取FRP管理面板cookie
            cookie = get_frp_cookie(server_id, db)

            if cookie:
                # 构建请求URL
                api_url = f"http://{server.ip}:{server.frp_dashboard_port}/add"

                # 构建请求数据
                request_data = {
                    "user": frp_username,
                    "token": frp_password,
                    "comment": f"自动创建用户 - 管理员: {admin_user.username}",
                    "ports": [""],
                    "domains": [""],
                    "subdomains": [""]
                }

                # 构建请求头
                headers = {
                    "accept": "*/*",
                    "accept-language": "en",
                    "cache-control": "no-cache",
                    "content-type": "application/json",
                    "pragma": "no-cache",
                    "proxy-connection": "keep-alive",
                    "x-requested-with": "XMLHttpRequest",
                    "cookie": cookie,
                    "Referer": f"http://{server.ip}:{server.frp_dashboard_port}/"
                }

                # 发送请求
                response = requests.post(
                    api_url,
                    json=request_data,
                    headers=headers,
                    timeout=10
                )


                if response.status_code == 200:
                    # 返回格式化的字符串
                    result_text = f"""套餐创建成功！

用户名：{username}
密码：{password}
服务器：{server.name}
到期时间：{mdate}
登录地址：https://your-domain.com

请妥善保存用户凭据！"""

                    from fastapi.responses import PlainTextResponse
                    return PlainTextResponse(content=result_text, media_type="text/plain; charset=utf-8")
                else:
                    # 删除已创建的数据库记录
                    db.delete(order)
                    db.delete(frp_config)
                    db.delete(new_user)
                    db.commit()
                    return {
                        "success": False,
                        "message": f"外部API调用失败: {response.status_code} - {response.text}"
                    }
            else:
                # 删除已创建的数据库记录
                db.delete(order)
                db.delete(frp_config)
                db.delete(new_user)
                db.commit()
                return {
                    "success": False,
                    "message": "无法获取cookie，外部API调用失败"
                }

        except Exception as api_error:
            # 删除已创建的数据库记录（上下文管理器会自动rollback）
            try:
                db.delete(order)
                db.delete(frp_config)
                db.delete(new_user)
                db.commit()
            except Exception as cleanup_error:
                # 上下文管理器会自动rollback
                pass
            return {
                "success": False,
                "message": f"外部API调用异常: {str(api_error)}"
            }

        # 如果代码走到这里，说明成功了，上下文管理器会自动commit
        # 其他异常会被上下文管理器捕获并rollback


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理工作"""
    try:
        close_redis()
    except Exception as e:
        pass  # Redis关闭失败


if __name__ == "__main__":
    # 从环境变量读取端口，默认使用配置文件中的端口
    port = int(os.getenv("BACKEND_PORT", settings.BACKEND_PORT))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=False,  # 禁用自动重载，避免无限循环问题
        log_level=settings.LOG_LEVEL.lower()  # 使用配置的日志级别
    )
