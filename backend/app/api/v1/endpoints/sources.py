"""
货源管理API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User, Server
from app.utils.dependencies import get_current_active_user
from app.schemas.common import PaginatedResponse
from app.schemas.server import ServerDetail

router = APIRouter()

@router.get("", response_model=PaginatedResponse[ServerDetail])
async def get_sources(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    location: Optional[str] = Query(None, description="服务器位置"),
    status: Optional[str] = Query(None, description="服务器状态"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取货源列表（可对接的服务器）
    
    只有管理员可以查看所有可对接的服务器作为货源
    """
    print(f"🚀 货源列表请求")
    print(f"📊 获取货源列表 - 用户: {current_user.username}, 页码: {page}, 每页: {page_size}")
    
    # 检查权限 - 只有管理员可以查看货源
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以查看货源信息"
        )
    
    # 计算分页参数
    skip = (page - 1) * page_size
    print(f"📈 分页参数: skip={skip}, limit={page_size}")
    
    # 创建基础查询 - 查询所有标记为可对接的服务器
    print(f"🔍 创建基础查询对象")
    query = db.query(Server).filter(Server.is_proxy == True)
    
    # 添加搜索条件
    if search:
        print(f"🔍 添加搜索条件: {search}")
        query = query.filter(
            Server.name.contains(search) |
            Server.ip.contains(search) |
            Server.location.contains(search) |
            Server.description.contains(search)
        )
    
    # 添加位置过滤
    if location:
        print(f"📍 添加位置过滤: {location}")
        query = query.filter(Server.location.contains(location))
    
    # 添加状态过滤
    if status:
        print(f"📊 添加状态过滤: {status}")
        query = query.filter(Server.status == status)
    
    # 获取总数
    total = query.count()
    print(f"📊 查询到总数: {total}")
    
    # 获取分页数据
    servers = query.offset(skip).limit(page_size).all()
    print(f"📋 获取到 {len(servers)} 条货源记录")
    
    # 转换为响应格式
    items = []
    for server in servers:
        server_data = ServerDetail.model_validate(server)
        items.append(server_data)
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )

@router.get("/{source_id}", response_model=ServerDetail)
async def get_source_detail(
    source_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取货源详情
    """
    print(f"🔍 获取货源详情 - ID: {source_id}, 用户: {current_user.username}")
    
    # 检查权限
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以查看货源详情"
        )
    
    # 查询货源（可对接的服务器）
    server = db.query(Server).filter(
        Server.id == source_id,
        Server.is_proxy == True
    ).first()
    
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="货源不存在"
        )
    
    return ServerDetail.model_validate(server)

@router.post("/{source_id}/connect")
async def connect_source(
    source_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    对接货源（将货源服务器添加到自己的服务器列表）
    """
    print(f"🔗 对接货源 - ID: {source_id}, 用户: {current_user.username}")
    
    # 检查权限
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以对接货源"
        )
    
    # 查询原始货源服务器
    source_server = db.query(Server).filter(
        Server.id == source_id,
        Server.is_proxy == True
    ).first()
    
    if not source_server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="货源不存在"
        )
    
    # 检查是否已经对接过
    existing = db.query(Server).filter(
        Server.owner_id == current_user.id,
        Server.ip == source_server.ip,
        Server.frp_port == source_server.frp_port
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已经对接过这个货源"
        )
    
    # 创建新的服务器记录（对接货源）
    new_server = Server(
        name=f"{source_server.name} (对接)",
        ip=source_server.ip,
        frp_port=source_server.frp_port,
        frp_dashboard_port=source_server.frp_dashboard_port,
        frp_dashboard_user=source_server.frp_dashboard_user,
        frp_dashboard_pwd=source_server.frp_dashboard_pwd,
        port_range=source_server.port_range,
        domain=source_server.domain,
        upload_bandwidth=source_server.upload_bandwidth,
        download_bandwidth=source_server.download_bandwidth,
        cost_price=source_server.proxy_price,  # 使用对接价格作为成本价格
        sale_price=source_server.sale_price,
        location=source_server.location,
        description=f"对接自: {source_server.name}",
        owner_id=current_user.id,
        is_proxy=False,  # 对接后的服务器不再是货源
        status=source_server.status
    )
    
    db.add(new_server)
    db.commit()
    db.refresh(new_server)
    
    print(f"✅ 货源对接成功 - 新服务器ID: {new_server.id}")
    
    return {
        "message": "货源对接成功",
        "server_id": new_server.id
    }
