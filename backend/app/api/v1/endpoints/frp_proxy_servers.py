"""
FRP代理服务器管理API端点
"""
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import FrpProxyServer, Server, User
from app.schemas.frp_proxy_server import (
    FrpProxyServerCreate, FrpProxyServerResponse, FrpProxyServerListResponse
)
from app.utils.dependencies import get_current_active_user

router = APIRouter()


@router.post("/", response_model=FrpProxyServerResponse)
def create_proxy_server(
    proxy_data: FrpProxyServerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建FRP代理服务器"""

    print(f"🔍 代理服务器创建请求开始")
    print(f"🔍 当前用户: id={current_user.id}, username={current_user.username}, role={current_user.role}")
    print(f"🔍 请求数据: {proxy_data}")

    # 检查原服务器是否存在
    server = db.query(Server).filter(Server.id == proxy_data.server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 检查服务器是否可对接
    if not server.is_proxy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该服务器不支持对接"
        )
    
    # 检查是否已经对接过
    existing_proxy = db.query(FrpProxyServer).filter(
        FrpProxyServer.server_id == proxy_data.server_id,
        FrpProxyServer.user_id == current_user.id
    ).first()
    
    if existing_proxy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已经对接过该服务器"
        )
    
    # 创建代理服务器记录
    proxy_server = FrpProxyServer(
        name=proxy_data.name,
        owner_id=server.owner_id,
        user_id=current_user.id,
        server_id=proxy_data.server_id,
        price=proxy_data.price
    )
    
    db.add(proxy_server)
    db.commit()
    db.refresh(proxy_server)
    
    return FrpProxyServerResponse.model_validate(proxy_server)


@router.get("/available", response_model=Any)
def get_available_servers(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取可对接的服务器列表（货源管理）"""

    print(f"🔍 货源管理查询: 用户 {current_user.username} 查询可对接服务器")

    # 计算分页参数
    skip = (page - 1) * page_size

    # 查询不是当前用户的服务器，且支持对接
    from app.models.server import Server
    query = db.query(Server).filter(
        Server.owner_id != current_user.id,  # 不是当前用户的服务器
        Server.is_proxy == True  # 支持对接
    )

    total = query.count()
    servers = query.offset(skip).limit(page_size).all()

    # 转换为响应格式
    server_list = []
    for server in servers:
        # 获取服务器所有者信息
        owner = db.query(User).filter(User.id == server.owner_id).first()

        # 检查当前用户是否已对接此服务器
        proxy_server = db.query(FrpProxyServer).filter(
            FrpProxyServer.server_id == server.id,
            FrpProxyServer.user_id == current_user.id
        ).first()

        is_connected = proxy_server is not None
        proxy_server_info = None
        if proxy_server:
            proxy_server_info = {
                "id": proxy_server.id,
                "name": proxy_server.name,
                "price": float(proxy_server.price) if proxy_server.price else 0,
                "is_listed": proxy_server.is_listed
            }

        server_data = {
            "id": server.id,
            "name": server.name,
            "domain": server.domain,
            "ip": server.ip,
            "frp_port": server.frp_port,
            "frp_dashboard_port": server.frp_dashboard_port,
            "frp_dashboard_user": server.frp_dashboard_user,
            "frp_dashboard_password": server.frp_dashboard_pwd,
            "port_range": server.port_range,
            "location": server.location,
            "description": server.description,
            "upload_bandwidth": server.upload_bandwidth,
            "download_bandwidth": server.download_bandwidth,
            "cost_price": float(server.cost_price) if server.cost_price else 0,
            "proxy_price": float(server.proxy_price) if server.proxy_price else 0,
            "sale_price": float(server.sale_price) if server.sale_price else 0,
            "expire_date": server.expire_date,
            "status": server.status.value if hasattr(server.status, 'value') else server.status,
            "owner_name": owner.username if owner else "未知",
            "owner_id": server.owner_id,
            "is_proxy": server.is_proxy,
            "is_listed": server.is_listed,
            "is_connected": is_connected,  # 是否已对接
            "proxy_server": proxy_server_info,  # 对接信息
            "last_check_at": server.last_check_at,
            "response_time": server.response_time,
            "uptime": server.uptime,
            "created_at": server.created_at,
            "updated_at": server.updated_at
        }
        server_list.append(server_data)

    print(f"✅ 找到 {len(server_list)} 个可对接服务器")

    return {
        "items": server_list,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }


@router.get("/server/{server_id}/detail")
def get_server_detail_for_proxy(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器详情（用于货源管理）"""

    print(f"🔍 货源详情查询: 用户 {current_user.username} 查询服务器 {server_id}")

    from app.models.server import Server
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="服务器不存在")

    # 检查是否是可对接的服务器
    if not server.is_proxy:
        raise HTTPException(status_code=403, detail="该服务器不支持对接")

    # 获取服务器所有者信息
    owner = db.query(User).filter(User.id == server.owner_id).first()

    # 检查当前用户是否已对接此服务器
    proxy_server = db.query(FrpProxyServer).filter(
        FrpProxyServer.server_id == server.id,
        FrpProxyServer.user_id == current_user.id
    ).first()

    server_detail = {
        "id": server.id,
        "name": server.name,
        "domain": server.domain,
        "ip": server.ip,
        "frp_port": server.frp_port,
        "frp_dashboard_port": server.frp_dashboard_port,
        "frp_dashboard_user": server.frp_dashboard_user,
        "frp_dashboard_password": server.frp_dashboard_pwd,
        "port_range": server.port_range,
        "location": server.location,
        "description": server.description,
        "upload_bandwidth": server.upload_bandwidth,
        "download_bandwidth": server.download_bandwidth,
        "cost_price": float(server.cost_price) if server.cost_price else 0,
        "proxy_price": float(server.proxy_price) if server.proxy_price else 0,
        "sale_price": float(server.sale_price) if server.sale_price else 0,
        "status": server.status.value if hasattr(server.status, 'value') else server.status,
        "owner_name": owner.username if owner else "未知",
        "owner_id": server.owner_id,
        "is_proxy": server.is_proxy,
        "is_listed": server.is_listed,
        "is_connected": proxy_server is not None,
        "proxy_server": {
            "id": proxy_server.id,
            "name": proxy_server.name,
            "price": float(proxy_server.price) if proxy_server.price else 0,
            "is_listed": proxy_server.is_listed
        } if proxy_server else None,
        "expire_date": server.expire_date,
        "last_check_at": server.last_check_at,
        "response_time": server.response_time,
        "uptime": server.uptime,
        "created_at": server.created_at,
        "updated_at": server.updated_at
    }

    print(f"✅ 服务器详情查询成功: {server.name}")

    return server_detail


@router.get("/", response_model=FrpProxyServerListResponse)
def get_proxy_servers(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取用户的代理服务器列表"""

    # 计算分页参数
    skip = (page - 1) * page_size

    # 查询用户的代理服务器
    query = db.query(FrpProxyServer).filter(FrpProxyServer.user_id == current_user.id)

    total = query.count()
    proxy_servers = query.offset(skip).limit(page_size).all()

    return FrpProxyServerListResponse(
        items=[FrpProxyServerResponse.model_validate(ps) for ps in proxy_servers],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.delete("/{proxy_id}")
def delete_proxy_server(
    proxy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除代理服务器"""
    
    proxy_server = db.query(FrpProxyServer).filter(FrpProxyServer.id == proxy_id).first()
    if not proxy_server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="代理服务器不存在"
        )
    
    # 权限检查：只能删除自己的代理服务器
    if proxy_server.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限删除此代理服务器"
        )
    
    db.delete(proxy_server)
    db.commit()
    
    return {"message": "代理服务器删除成功"}


@router.put("/{proxy_id}/toggle-listing")
def toggle_proxy_server_listing(
    proxy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """切换代理服务器上架/下架状态"""

    print(f"🔍 切换上架状态: 用户 {current_user.username} 操作代理服务器 {proxy_id}")

    # 查找代理服务器
    proxy_server = db.query(FrpProxyServer).filter(
        FrpProxyServer.id == proxy_id,
        FrpProxyServer.user_id == current_user.id
    ).first()

    if not proxy_server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="代理服务器不存在"
        )

    # 切换上架状态
    proxy_server.is_listed = not proxy_server.is_listed
    db.commit()

    action = "上架" if proxy_server.is_listed else "下架"
    print(f"✅ 代理服务器 {proxy_server.name} {action}成功")

    return {"message": f"代理服务器{action}成功", "is_listed": proxy_server.is_listed}
