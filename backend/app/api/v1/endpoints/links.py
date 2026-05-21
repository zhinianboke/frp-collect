"""
链接管理API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User, FrpLocalConfig
from app.utils.dependencies import get_current_active_user
from app.schemas.common import PaginatedResponse, MessageResponse

router = APIRouter()

@router.options("/tcp")
async def tcp_links_options():
    """处理TCP链接CORS预检请求"""
    return {"message": "OK"}

@router.get("/tcp", response_model=PaginatedResponse[dict])
async def get_tcp_links(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取TCP链接列表
    """
    print(f"🚀 开始处理TCP链接列表请求")
    print(f"📊 获取TCP链接列表 - 用户: {current_user.username}, 页码: {page}, 每页: {page_size}")
    
    # 计算分页参数
    skip = (page - 1) * page_size
    print(f"📈 分页参数: skip={skip}, limit={page_size}")
    
    # 创建基础查询 - 查询TCP协议的本地配置
    print(f"🔍 创建基础查询对象")
    query = db.query(FrpLocalConfig).filter(FrpLocalConfig.protocol == 'tcp')

    # 如果不是管理员，只能查看自己的配置
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        # 通过server_id关联查询用户的服务器
        from app.models import Server
        query = query.join(Server).filter(Server.owner_id == current_user.id)

    # 添加搜索条件
    if search:
        print(f"🔍 添加搜索条件: {search}")
        query = query.filter(
            FrpLocalConfig.name.contains(search) |
            FrpLocalConfig.local_ip.contains(search) |
            FrpLocalConfig.custom_domain.contains(search)
        )
    
    # 获取总数
    total = query.count()
    print(f"📊 查询到总数: {total}")
    
    # 获取分页数据
    configs = query.offset(skip).limit(page_size).all()
    print(f"📋 获取到 {len(configs)} 条TCP链接记录")
    
    # 转换为响应格式
    items = []
    for config in configs:
        config_data = {
            "id": config.id,
            "name": config.name,
            "local_ip": config.local_ip,
            "local_port": config.local_port,
            "remote_port": config.remote_port,
            "protocol": config.protocol,
            "custom_domain": config.custom_domain,
            "server_id": config.server_id,
            "created_at": config.created_at.isoformat() if config.created_at else None,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None
        }
        items.append(config_data)
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )

@router.get("/udp", response_model=PaginatedResponse[dict])
async def get_udp_links(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取UDP链接列表
    """
    print(f"🚀 开始处理UDP链接列表请求")
    print(f"📊 获取UDP链接列表 - 用户: {current_user.username}, 页码: {page}, 每页: {page_size}")
    
    # 计算分页参数
    skip = (page - 1) * page_size
    print(f"📈 分页参数: skip={skip}, limit={page_size}")
    
    # 创建基础查询 - 查询UDP协议的本地配置
    print(f"🔍 创建基础查询对象")
    query = db.query(FrpLocalConfig).filter(FrpLocalConfig.protocol == 'udp')

    # 如果不是管理员，只能查看自己的配置
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        # 通过server_id关联查询用户的服务器
        from app.models import Server
        query = query.join(Server).filter(Server.owner_id == current_user.id)

    # 添加搜索条件
    if search:
        print(f"🔍 添加搜索条件: {search}")
        query = query.filter(
            FrpLocalConfig.name.contains(search) |
            FrpLocalConfig.local_ip.contains(search) |
            FrpLocalConfig.custom_domain.contains(search)
        )
    
    # 获取总数
    total = query.count()
    print(f"📊 查询到总数: {total}")
    
    # 获取分页数据
    configs = query.offset(skip).limit(page_size).all()
    print(f"📋 获取到 {len(configs)} 条UDP链接记录")
    
    # 转换为响应格式
    items = []
    for config in configs:
        config_data = {
            "id": config.id,
            "name": config.name,
            "local_ip": config.local_ip,
            "local_port": config.local_port,
            "remote_port": config.remote_port,
            "protocol": config.protocol,
            "custom_domain": config.custom_domain,
            "server_id": config.server_id,
            "created_at": config.created_at.isoformat() if config.created_at else None,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None
        }
        items.append(config_data)
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )

@router.get("/http", response_model=PaginatedResponse[dict])
async def get_http_links(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取HTTP链接列表
    """
    print(f"🚀 开始处理HTTP链接列表请求")
    print(f"📊 获取HTTP链接列表 - 用户: {current_user.username}, 页码: {page}, 每页: {page_size}")
    
    # 计算分页参数
    skip = (page - 1) * page_size
    print(f"📈 分页参数: skip={skip}, limit={page_size}")
    
    # 创建基础查询 - 查询HTTP/HTTPS协议的本地配置
    print(f"🔍 创建基础查询对象")
    query = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.protocol.in_(['http', 'https'])
    )

    # 如果不是管理员，只能查看自己的配置
    from app.models.user import UserRole
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        # 通过server_id关联查询用户的服务器
        from app.models import Server
        query = query.join(Server).filter(Server.owner_id == current_user.id)

    # 添加搜索条件
    if search:
        print(f"🔍 添加搜索条件: {search}")
        query = query.filter(
            FrpLocalConfig.name.contains(search) |
            FrpLocalConfig.local_ip.contains(search) |
            FrpLocalConfig.custom_domain.contains(search)
        )
    
    # 获取总数
    total = query.count()
    print(f"📊 查询到总数: {total}")
    
    # 获取分页数据
    configs = query.offset(skip).limit(page_size).all()
    print(f"📋 获取到 {len(configs)} 条HTTP链接记录")
    
    # 转换为响应格式
    items = []
    for config in configs:
        config_data = {
            "id": config.id,
            "name": config.name,
            "local_ip": config.local_ip,
            "local_port": config.local_port,
            "remote_port": config.remote_port,
            "protocol": config.protocol,
            "custom_domain": config.custom_domain,
            "server_id": config.server_id,
            "created_at": config.created_at.isoformat() if config.created_at else None,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None
        }
        items.append(config_data)
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )
