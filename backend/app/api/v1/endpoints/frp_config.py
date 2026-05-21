"""
FRP配置管理API端点
"""
from typing import Any, Optional, List, Literal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
import random
import string
import requests
import json

from app.core.database import get_db
from app.models import (
    FrpConfig, FrpPort, FrpLocalConfig, User, Server, Order
)
from app.models.user import UserRole
from app.utils.dependencies import get_current_active_user, get_admin_user
from app.utils.security import generate_random_string
from app.core.redis import RedisUtil

# 常量定义
class FrpProtocol:
    TCP = "tcp"
    UDP = "udp"
    HTTP = "http"
    HTTPS = "https"
    STCP = "stcp"
    SUDP = "sudp"

class FrpConfigStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    SUSPENDED = "suspended"



class OrderStatus:
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

router = APIRouter()

# 创建一个独立的路由器用于不需要认证的端点
public_router = APIRouter()


class FrpConfigCreate(BaseModel):
    """FRP配置创建模式"""
    server_id: int


class FrpPortCreate(BaseModel):
    """FRP端口创建模式"""
    port: int
    protocol: Literal["tcp", "udp", "http", "https", "stcp", "sudp"] = "tcp"
    description: Optional[str] = None


class FrpLocalConfigCreate(BaseModel):
    """FRP本地配置创建模式"""
    name: str
    local_ip: str
    local_port: int
    remote_port: Optional[int] = None
    protocol: Literal["tcp", "udp", "http", "https", "stcp", "sudp"] = "tcp"
    custom_domain: Optional[str] = None
    subdomain: Optional[str] = None
    use_encryption: bool = False
    use_compression: bool = False


class FrpConfigListItem(BaseModel):
    """FRP配置列表项"""
    id: int
    user_id: str
    username: Optional[str] = None
    server_id: int
    server_name: Optional[str] = None
    password: str
    status: str
    vdate: Optional[str] = None
    mdate: Optional[str] = None
    created_at: datetime
    # 新增价格相关字段
    price: Optional[float] = 0.0
    price_source: Optional[str] = "unknown"
    # 注意：不返回is_proxy字段，避免暴露服务器类型信息

    class Config:
        from_attributes = True


class FrpConfigDetail(FrpConfigListItem):
    """FRP配置详情"""
    password: str
    bandwidth_limit: Optional[int] = None
    resone: Optional[str] = None
    ports: List[dict] = []
    local_configs: List[dict] = []


class FrpConfigListResponse(BaseModel):
    """FRP配置列表响应"""
    items: List[FrpConfigListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/test")
def test_frp_config_route():
    """测试FRP配置路由是否正常工作"""
    return {"message": "FRP配置路由正常工作", "timestamp": "2025-08-19"}

@router.get("", response_model=FrpConfigListResponse)
@router.get("/", response_model=FrpConfigListResponse)
def get_frp_configs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    server_id: int = Query(None),
    order_by: str = Query("created_at", description="排序字段"),
    order_direction: str = Query("desc", description="排序方向: asc/desc"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取FRP配置列表"""
    query = db.query(FrpConfig).join(Server)
    
    # 普通用户只能看到自己的配置
    if current_user.role == UserRole.USER:
        query = query.filter(FrpConfig.user_id == str(current_user.id))
    # 管理员只能看到自己服务器的配置
    elif current_user.role == UserRole.ADMIN:
        query = query.filter(Server.owner_id == current_user.id)
    
    # 状态过滤
    if status:
        query = query.filter(FrpConfig.status == status)
    
    # 服务器过滤
    if server_id:
        query = query.filter(FrpConfig.server_id == server_id)

    # 排序
    valid_order_fields = {
        'created_at': FrpConfig.created_at,
        'mdate': FrpConfig.mdate,
        'vdate': FrpConfig.vdate,
        'username': FrpConfig.username,
        'server_name': Server.name
    }

    if order_by in valid_order_fields:
        order_field = valid_order_fields[order_by]
        if order_direction.lower() == 'desc':
            query = query.order_by(order_field.desc())
        else:
            query = query.order_by(order_field.asc())
    else:
        # 默认按创建时间倒序
        query = query.order_by(FrpConfig.created_at.desc())

    # 总数
    total = query.count()

    # 分页
    offset = (page - 1) * page_size
    configs = query.offset(offset).limit(page_size).all()
    
    # 构建响应数据
    items = []
    for config in configs:
        item_data = FrpConfigListItem.model_validate(config)
        item_data.server_name = config.server.name if config.server else "未知服务器"
        item_data.username = config.username

        # 计算价格信息（根据用户和管理员关系判断）
        price = 0.0
        price_source = "unknown"

        if config.server:
            # 获取当前用户的管理员ID
            if current_user.role == UserRole.USER:
                # 普通用户：使用parent_admin_id
                admin_id = current_user.parent_admin_id
            else:
                # 管理员用户：使用自己的ID
                admin_id = current_user.id

            # 判断是否为对接服务器：服务器所有者不是当前用户的管理员
            is_proxy_server = config.server.owner_id != admin_id

            if is_proxy_server:
                # 对接服务器：查找frp_proxy_servers表的价格
                from app.models import FrpProxyServer
                # 对接服务器的价格记录中，user_id存储的是管理员ID，不是普通用户ID
                proxy_server = db.query(FrpProxyServer).filter(
                    FrpProxyServer.server_id == config.server.id,
                    FrpProxyServer.user_id == admin_id
                ).first()
                if proxy_server and proxy_server.price is not None and float(proxy_server.price) > 0:
                    price = float(proxy_server.price)
                    price_source = "proxy"
            else:
                # 自有服务器（管理员的服务器）：使用服务器的sale_price
                if config.server.sale_price is not None and float(config.server.sale_price) > 0:
                    price = float(config.server.sale_price)
                    price_source = "server"

            # 如果都没有价格，保持为0（不设置默认价格）
            if price == 0.0:
                price_source = "none"  # 表示没有找到价格

        item_data.price = price
        item_data.price_source = price_source
        # 不设置is_proxy字段，避免暴露服务器类型信息
        items.append(item_data)
    
    return FrpConfigListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{config_id}", response_model=FrpConfigDetail)
def get_frp_config(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取FRP配置详情"""
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if current_user.role.value == UserRole.USER and config.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    elif current_user.role.value == UserRole.ADMIN and config.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 构建详情数据
    detail = FrpConfigDetail.model_validate(config)
    detail.server_name = config.server.name
    detail.ports = [port.to_dict() for port in config.ports]
    detail.local_configs = [lc.to_dict() for lc in config.local_configs]
    
    return detail


@router.post("/", response_model=dict)
def create_frp_config(
    config_data: FrpConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建FRP配置"""
    # 检查用户是否有该服务器的有效订单
    valid_order = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.server_id == config_data.server_id,
        Order.status == 'paid',
        Order.expire_at > datetime.now()
    ).first()
    
    if not valid_order:
        return {
            "success": False,
            "message": "没有该服务器的有效订单"
        }
    
    # 检查是否已有配置
    existing_config = db.query(FrpConfig).filter(
        FrpConfig.user_id == current_user.id,
        FrpConfig.server_id == config_data.server_id,
        FrpConfig.status == 'active'
    ).first()
    
    if existing_config:
        return {
            "success": False,
            "message": "该服务器已有活跃配置"
        }
    
    # 创建配置
    from datetime import datetime
    config = FrpConfig(
        user_id=str(current_user.id),
        server_id=config_data.server_id,
        password=generate_random_string(16),
        vdate=datetime.now().strftime('%Y-%m-%d'),
        mdate=valid_order.expire_at.strftime('%Y-%m-%d') if valid_order.expire_at else None,
        status='active',
        max_tunnels=5  # 默认通道上限为5
    )
    
    db.add(config)
    db.commit()
    db.refresh(config)
    
    return {"message": "配置创建成功", "config_id": config.id}


@router.post("/{config_id}/ports", response_model=dict)
def add_frp_port(
    config_id: int,
    port_data: FrpPortCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """添加FRP端口"""
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查端口是否已被使用
    existing_port = db.query(FrpPort).join(FrpConfig).filter(
        FrpConfig.server_id == config.server_id,
        FrpPort.port == port_data.port,
        FrpPort.protocol == port_data.protocol
    ).first()
    
    if existing_port:
        return {
            "success": False,
            "message": "端口已被使用"
        }
    
    # 添加端口
    port = FrpPort(
        config_id=config.id,
        port=port_data.port,
        protocol=port_data.protocol,
        description=port_data.description
    )
    
    db.add(port)
    db.commit()
    
    return {"message": "端口添加成功", "port_id": port.id}


@router.post("/{config_id}/local-configs", response_model=dict)
def add_local_config(
    config_id: int,
    local_config_data: FrpLocalConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """添加本地配置"""
    from app.utils.port_utils import is_port_available, generate_random_port

    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )

    # 权限检查
    if config.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    # 处理远程端口
    remote_port = local_config_data.remote_port

    if remote_port is not None:
        # 如果指定了远程端口，需要验证端口是否可用
        if not is_port_available(db, config.server_id, remote_port):
            return {
                "success": False,
                "message": "指定的远程端口不可用或不在允许范围内"
            }
    else:
        # 如果没有指定远程端口，自动生成一个
        remote_port = generate_random_port(db, config.server_id)
        if remote_port is None:
            return {
                "success": False,
                "message": "服务器没有可用端口"
            }

    # 创建本地配置
    local_config = FrpLocalConfig(
        server_id=config.server_id,
        name=local_config_data.name,
        local_ip=local_config_data.local_ip,
        local_port=local_config_data.local_port,
        remote_port=remote_port,
        protocol=local_config_data.protocol,
        custom_domain=local_config_data.custom_domain,
        subdomain=local_config_data.subdomain,
        use_encryption='1' if local_config_data.use_encryption else '0',
        use_compression='1' if local_config_data.use_compression else '0'
    )

    db.add(local_config)
    db.commit()
    db.refresh(local_config)

    return {
        "message": "本地配置添加成功",
        "local_config_id": local_config.id,
        "remote_port": remote_port
    }


@router.get("/{config_id}/download")
def download_frp_config(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """下载FRP配置文件"""
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 生成配置文件内容
    config_content = f"""[common]
server_addr = {config.server.ip}
server_port = {config.server.frp_port}
token = {config.password}
user = {current_user.username}

"""
    
    # 添加本地配置
    for local_config in config.local_configs:
        config_content += f"""[{local_config.name}]
type = {local_config.protocol.value}
local_ip = {local_config.local_ip}
local_port = {local_config.local_port}
"""
        
        if local_config.remote_port:
            config_content += f"remote_port = {local_config.remote_port}\n"
        
        if local_config.custom_domain:
            config_content += f"custom_domains = {local_config.custom_domain}\n"
        
        if local_config.subdomain:
            config_content += f"subdomain = {local_config.subdomain}\n"
        
        config_content += "\n"
    
    return {"config_content": config_content}


class CreateTestFrpRequest(BaseModel):
    """创建测试FRP配置请求"""
    token: str
    server_id: int
    user_id: str


def generate_random_user(length: int = 5) -> str:
    """生成随机用户名（数字和字母大小写）"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def generate_random_token(length: int = 7) -> str:
    """生成随机token（数字和字母大小写）"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def get_frp_cookie(server_id: int, db: Session) -> str:
    """获取FRP管理面板的cookie"""
    try:
        print(f"🍪 开始获取服务器 {server_id} 的cookie...")

        # 直接查询服务器信息，避免使用FrpCookiesService中的数据库连接
        server = db.query(Server).filter(Server.id == server_id).first()
        if not server:
            print(f"❌ 服务器 {server_id} 不存在")
            return ""

        # 检查服务器配置
        if not all([server.ip, server.frp_dashboard_port, server.frp_dashboard_user, server.frp_dashboard_pwd]):
            print(f"❌ 服务器 {server_id} 配置不完整")
            return ""

        # 尝试从Redis缓存获取cookie
        try:
            cache_key = f"frp_cookies:server_{server_id}"
            cookies = RedisUtil.get(cache_key)
            if cookies:
                print(f"✅ 从缓存获取cookie: {cookies[:50]}...")
                return cookies
        except Exception as e:
            print(f"⚠️ Redis缓存获取失败: {str(e)}")

        # 缓存中没有，尝试登录获取
        print(f"🔐 尝试登录FRP服务器获取cookie...")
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
                            RedisUtil.set(cache_key, cookies, ex=3600)  # 1小时过期
                        except Exception as e:
                            print(f"⚠️ Redis缓存保存失败: {str(e)}")

                        print(f"✅ 登录成功获取cookie: {cookies[:50]}...")
                        return cookies
                    else:
                        print(f"❌ 登录响应中没有cookie")
                        return ""
                else:
                    print(f"❌ 登录失败: {response_json}")
                    return ""
            except json.JSONDecodeError:
                print(f"❌ 登录响应JSON解析失败")
                return ""
        else:
            print(f"❌ 登录请求失败: {response.status_code}")
            return ""

    except requests.exceptions.Timeout:
        print(f"❌ 登录请求超时")
        return ""
    except requests.exceptions.ConnectionError:
        print(f"❌ 无法连接到FRP服务器")
        return ""
    except Exception as e:
        print(f"❌ 获取cookie异常: {str(e)}")
        return ""


@router.post("/create-test-frp")
def create_test_frp(
    request: CreateTestFrpRequest,
    db: Session = Depends(get_db)
) -> Any:
    """创建测试FRP配置"""

    print(f"🚀 开始创建测试FRP配置 - 服务器ID: {request.server_id}, 用户ID: {request.user_id}")

    # 1. 验证用户token
    user = db.query(User).filter(User.token == request.token).first()
    if not user:
        print(f"❌ 用户token验证失败: {request.token}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的用户token"
        )

    print(f"✅ 用户验证成功: {user.username} (角色: {user.role})")

    # 2. 验证用户ID匹配
    if str(user.id) != request.user_id:
        print(f"❌ 用户ID不匹配: 数据库ID={user.id}, 请求ID={request.user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户ID不匹配"
        )

    # 3. 验证服务器是否存在
    server = db.query(Server).filter(Server.id == request.server_id).first()
    if not server:
        print(f"❌ 服务器不存在: ID={request.server_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )

    print(f"✅ 服务器验证成功: {server.name} (ID: {server.id}, 所有者: {server.owner_id})")

    # 4. 验证服务器权限（试用功能允许所有用户使用所有服务器）
    print(f"🔐 权限验证 - 用户: {user.username}, 角色: {user.role}, 服务器ID: {server.id}, 服务器所有者: {server.owner_id}")

    if user.role == UserRole.USER:
        # 普通用户可以试用所有可用的服务器
        print(f"✅ 普通用户 {user.username} 可以试用服务器 {server.name}")
        pass  # 允许试用
    elif user.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        # 管理员和超级管理员可以试用所有服务器
        print(f"✅ 管理员 {user.username} 可以试用服务器 {server.name}")
        pass  # 允许试用

    # 5. 生成随机用户名和token
    frp_username = generate_random_user(5)
    frp_token = generate_random_token(7)

    # 6. 获取当前日期
    current_date = datetime.now().strftime('%Y-%m-%d')

    # 7. 创建FRP配置记录
    frp_config = FrpConfig(
        user_id=request.user_id,
        username=frp_username,
        password=frp_token,
        server_id=request.server_id,
        vdate=current_date,
        mdate=current_date,
        status='active',
        max_tunnels=5  # 默认通道上限为5
    )

    db.add(frp_config)
    db.commit()
    db.refresh(frp_config)

    # 8. 调用外部API创建FRP用户
    try:
        print(f"🌐 开始调用外部API创建FRP用户...")

        # 获取cookie
        print(f"🍪 准备获取服务器 {server.id} 的cookie...")
        try:
            cookie = get_frp_cookie(server.id, db)
            print(f"🍪 Cookie获取结果: {'成功' if cookie else '失败'}")
        except Exception as cookie_error:
            print(f"❌ Cookie获取异常: {str(cookie_error)}")
            cookie = ""

        if not cookie:
            print(f"❌ 无法获取cookie，但继续尝试调用外部API...")
            # 即使cookie获取失败，也尝试调用外部API（可能有其他方式）
            cookie = ""  # 使用空cookie继续

        # 构建请求URL
        api_url = f"http://{server.ip}:{server.frp_dashboard_port}/add"
        print(f"📡 API URL: {api_url}")

        # 构建请求数据
        request_data = {
            "user": frp_username,
            "token": frp_token,
            "comment": f"测试用户 - 创建者: {user.username}",
            "ports": [""],
            "domains": [""],
            "subdomains": [""]
        }
        print(f"📦 请求数据: {request_data}")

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
        print(f"📋 请求头: {headers}")

        # 发送请求
        print(f"🚀 发送POST请求到外部API...")
        response = requests.post(
            api_url,
            json=request_data,
            headers=headers,
            timeout=10
        )

        print(f"📨 外部API响应: 状态码={response.status_code}, 内容={response.text[:200]}...")

        if response.status_code == 200:
            print(f"✅ 外部API调用成功")
            return {
                "success": True,
                "message": "测试FRP配置创建成功",
                "data": {
                    "config_id": frp_config.id,
                    "username": frp_username,
                    "token": frp_token,
                    "server_id": request.server_id,
                    "server_name": server.name,
                    "server_ip": server.ip,
                    "server_port": server.frp_dashboard_port,
                    "valid_date": current_date,
                    "expire_date": current_date
                }
            }
        else:
            print(f"⚠️ 外部API调用失败，但保留数据库记录: {response.status_code} - {response.text}")
            # 外部API失败时不删除数据库记录，只是警告
            return {
                "success": True,
                "message": "测试FRP配置创建成功（外部API调用失败）",
                "data": {
                    "config_id": frp_config.id,
                    "username": frp_username,
                    "token": frp_token,
                    "server_id": request.server_id,
                    "server_name": server.name,
                    "server_ip": server.ip,
                    "server_port": server.frp_dashboard_port,
                    "valid_date": current_date,
                    "expire_date": current_date,
                    "warning": f"外部API调用失败: {response.status_code}"
                }
            }

    except requests.exceptions.RequestException as e:
        print(f"⚠️ 请求外部API异常，但保留数据库记录: {str(e)}")
        # 网络异常时不删除数据库记录，返回成功但带警告
        return {
            "success": True,
            "message": "测试FRP配置创建成功（外部API请求异常）",
            "data": {
                "config_id": frp_config.id,
                "username": frp_username,
                "token": frp_token,
                "server_id": request.server_id,
                "server_name": server.name,
                "server_ip": server.ip,
                "server_port": server.frp_dashboard_port,
                "valid_date": current_date,
                "expire_date": current_date,
                "warning": f"外部API请求异常: {str(e)}"
            }
        }
    except Exception as e:
        print(f"❌ 创建FRP配置异常: {str(e)}")
        # 其他异常，删除数据库记录
        db.delete(frp_config)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建FRP配置失败: {str(e)}"
        )



