"""
FRP配置管理API端点
"""
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.models import FrpConfig, FrpLocalConfig, Server, User, UserRole
from app.utils.dependencies import get_current_active_user

router = APIRouter()


class FrpConfigCreate(BaseModel):
    """FRP配置创建请求"""
    name: str
    server_id: int
    local_ip: str
    local_port: int
    remote_port: int
    protocol: str = "tcp"
    custom_domain: str = None


class FrpConfigUpdate(BaseModel):
    """FRP配置更新请求"""
    name: str = None
    local_ip: str = None
    local_port: int = None
    remote_port: int = None
    protocol: str = None
    custom_domain: str = None


class FrpConfigItem(BaseModel):
    """FRP配置列表项"""
    id: int
    name: str
    server_id: int
    server_name: str
    local_ip: str
    local_port: int
    remote_port: int
    protocol: str
    custom_domain: str = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class FrpConfigListResponse(BaseModel):
    """FRP配置列表响应"""
    items: List[FrpConfigItem]
    total: int
    page: int
    page_size: int


@router.get("/configs", response_model=FrpConfigListResponse)
@router.get("/configs/", response_model=FrpConfigListResponse)
def get_frp_configs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=1000),
    name: str = Query(None),
    server_id: str = Query(None),  # 改为字符串类型，避免422错误
    protocol: str = Query(None),
    status: str = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取FRP配置列表"""
    
    query = db.query(FrpConfig).join(Server)
    
    # 根据用户角色过滤数据
    if current_user.role == UserRole.USER:
        # 普通用户只能看到自己的配置
        query = query.filter(FrpConfig.user_id == current_user.id)
    elif current_user.role == UserRole.ADMIN:
        # 管理员只能看到自己服务器的配置
        query = query.filter(Server.owner_id == current_user.id)
    elif current_user.role == UserRole.SUPER_ADMIN:
        # 超级管理员可以看到所有配置
        pass  # 不添加任何过滤条件
    
    # 搜索过滤
    if name:
        query = query.filter(FrpConfig.name.contains(name))
    
    if server_id and server_id.isdigit():
        query = query.filter(FrpConfig.server_id == int(server_id))

    if protocol:
        query = query.filter(FrpConfig.protocol == protocol)

    if status:
        query = query.filter(FrpConfig.status == status)

    # 总数
    total = query.count()

    # 分页
    configs = query.offset(skip).limit(limit).all()

    # 构建响应数据
    items = []
    for config in configs:
        item = FrpConfigItem.from_orm(config)
        item.server_name = config.server.name if config.server else "未知"
        items.append(item)

    return FrpConfigListResponse(
        items=items,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit
    )


@router.get("/configs/{config_id}", response_model=FrpConfigItem)
def get_frp_config_detail(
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
    if current_user.role == UserRole.USER and config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此配置"
        )
    elif current_user.role == UserRole.ADMIN and config.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此配置"
        )
    
    item = FrpConfigItem.from_orm(config)
    item.server_name = config.server.name
    return item


@router.post("/configs", response_model=FrpConfigItem)
def create_frp_config(
    config_data: FrpConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建FRP配置"""
    
    # 检查服务器是否存在
    server = db.query(Server).filter(Server.id == config_data.server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER:
        # 普通用户需要有该服务器的使用权限（通过订单）
        # 这里简化处理，允许创建
        pass
    elif current_user.role == UserRole.ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权在此服务器创建配置"
        )
    
    # 检查端口是否已被使用
    existing_config = db.query(FrpConfig).filter(
        and_(
            FrpConfig.server_id == config_data.server_id,
            FrpConfig.remote_port == config_data.remote_port,
            FrpConfig.status == "active"
        )
    ).first()
    
    if existing_config:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="远程端口已被使用"
        )
    
    # 创建配置
    config = FrpConfig(
        name=config_data.name,
        user_id=current_user.id,
        server_id=config_data.server_id,
        local_ip=config_data.local_ip,
        local_port=config_data.local_port,
        remote_port=config_data.remote_port,
        protocol=config_data.protocol,
        custom_domain=config_data.custom_domain,
        status="active",
        max_tunnels=5  # 默认通道上限为5
    )
    
    db.add(config)
    db.commit()
    db.refresh(config)
    
    item = FrpConfigItem.from_orm(config)
    item.server_name = server.name
    return item


@router.put("/configs/{config_id}", response_model=FrpConfigItem)
def update_frp_config(
    config_id: int,
    config_data: FrpConfigUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新FRP配置"""
    
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER and config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此配置"
        )
    elif current_user.role == UserRole.ADMIN and config.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此配置"
        )
    
    # 更新字段
    update_data = config_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)
    
    config.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(config)
    
    item = FrpConfigItem.from_orm(config)
    item.server_name = config.server.name
    return item


@router.delete("/configs/{config_id}")
def delete_frp_config(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除FRP配置"""
    
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER and config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此配置"
        )
    elif current_user.role == UserRole.ADMIN and config.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此配置"
        )
    
    db.delete(config)
    db.commit()
    
    return {"message": "配置删除成功"}


@router.patch("/configs/{config_id}/status")
def toggle_frp_config_status(
    config_id: int,
    status_data: dict,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """切换FRP配置状态"""
    
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER and config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此配置"
        )
    elif current_user.role == UserRole.ADMIN and config.server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此配置"
        )
    
    new_status = status_data.get("status")
    if new_status not in ["active", "inactive"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的状态值"
        )
    
    config.status = new_status
    config.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": f"配置状态已更新为{new_status}"}


@router.get("/configs/{config_id}/generate")
def generate_frp_config_file(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """生成FRP配置文件内容"""
    
    config = db.query(FrpConfig).filter(FrpConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.USER and config.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此配置"
        )
    
    # 生成配置文件内容
    config_content = f"""[{config.name}]
type = {config.protocol}
local_ip = {config.local_ip}
local_port = {config.local_port}
remote_port = {config.remote_port}"""
    
    if config.custom_domain:
        config_content += f"\ncustom_domains = {config.custom_domain}"
    
    return {
        "config_name": config.name,
        "config_content": config_content
    }
