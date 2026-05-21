from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import random

from app.core.database import get_db
from app.utils.dependencies import get_current_active_user
from app.models.user import User
from app.models.frp_config import FrpLocalConfig
from app.models.server import Server
from app.schemas.channel import ChannelCreate, ChannelUpdate, ChannelResponse, ChannelListResponse

router = APIRouter()


def parse_port_range(port_range: str) -> tuple:
    """
    解析端口范围字符串
    支持格式: "10000-20000" 或 "10000,10001,10002-10005"
    """
    if not port_range:
        return None, None

    try:
        # 简单处理，假设格式为 "start-end"
        if '-' in port_range:
            parts = port_range.split('-')
            if len(parts) == 2:
                start_port = int(parts[0].strip())
                end_port = int(parts[1].strip())
                return start_port, end_port
    except ValueError:
        pass

    return None, None


def is_port_available(db: Session, server_id: int, port: int) -> bool:
    """
    检查指定服务器上的端口是否可用
    """
    existing = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.server_id == server_id,
        FrpLocalConfig.remote_port == port
    ).first()

    return existing is None


def is_channel_name_available(db: Session, package_code: str, name: str) -> bool:
    """
    检查指定套餐内的通道名称是否可用
    同一套餐内通道名称不能重复，不同套餐可以重复
    """
    existing = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.package_code == package_code,
        FrpLocalConfig.name == name
    ).first()

    return existing is None


def allocate_random_port(db: Session, server_id: int) -> int:
    """
    为指定服务器分配一个随机可用端口
    """
    # 获取服务器信息
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server or not server.port_range:
        # 如果没有端口范围配置，使用默认范围
        start_port, end_port = 10000, 65535
    else:
        start_port, end_port = parse_port_range(server.port_range)
        if start_port is None or end_port is None:
            # 端口范围格式错误，使用默认范围
            start_port, end_port = 10000, 65535

    # 最多尝试1000次
    for _ in range(1000):
        port = random.randint(start_port, end_port)
        if is_port_available(db, server_id, port):
            return port

    # 如果1000次都没找到可用端口，返回None让调用者处理
    return None


@router.get("", response_model=ChannelListResponse)
def get_channels(
    package_code: str = Query(..., description="套餐代码"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取指定套餐的通道列表
    """
    try:
        # 查询指定套餐的通道
        channels = db.query(FrpLocalConfig).filter(
            FrpLocalConfig.package_code == package_code
        ).all()
        
        # 转换为响应格式
        channel_list = []
        for channel in channels:
            channel_list.append({
                "id": channel.id,
                "name": channel.name,
                "local_ip": channel.local_ip,
                "local_port": channel.local_port,
                "remote_port": channel.remote_port,
                "protocol": channel.protocol,
                "package_code": channel.package_code,
                "server_id": channel.server_id,
                "created_at": channel.created_at
            })
        
        return {
            "items": channel_list,
            "total": len(channel_list)
        }
        
    except Exception as e:
        print(f"获取通道列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取通道列表失败")


@router.post("", response_model=ChannelResponse)
def create_channel(
    channel_in: ChannelCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    创建新通道
    """
    try:
        # 检查套餐的通道数量限制
        from app.models.frp_config import FrpConfig
        
        # 获取套餐信息
        frp_config = db.query(FrpConfig).filter(
            FrpConfig.id == channel_in.package_code
        ).first()
        
        if frp_config:
            # 获取最大通道数限制（如果为空，默认为5）
            max_tunnels = frp_config.max_tunnels if frp_config.max_tunnels else 5
            
            # 统计当前套餐的通道数量
            current_tunnel_count = db.query(FrpLocalConfig).filter(
                FrpLocalConfig.package_code == channel_in.package_code
            ).count()
            
            print(f"🔍 套餐 {channel_in.package_code} 当前通道数: {current_tunnel_count}/{max_tunnels}")
            
            # 检查是否超过限制
            if current_tunnel_count >= max_tunnels:
                return {
                    "success": False,
                    "message": f"通道数量已达上限（{max_tunnels}个），无法继续添加"
                }
        
        # 检查通道名称是否重复（同一套餐内不能重复，不同套餐可以重复）
        if not is_channel_name_available(db, channel_in.package_code, channel_in.name):
            return {
                "success": False,
                "message": f"通道名称 '{channel_in.name}' 在该套餐内已存在，请使用其他名称"
            }

        # 处理远程端口
        remote_port = channel_in.remote_port

        if remote_port:
            # 如果指定了远程端口，检查是否已被使用
            if not is_port_available(db, channel_in.server_id, remote_port):
                return {
                    "success": False,
                    "message": f"远程端口 {remote_port} 已被使用，请选择其他端口"
                }
        else:
            # 如果没有指定远程端口，自动分配一个
            remote_port = allocate_random_port(db, channel_in.server_id)
            if remote_port is None:
                return {
                    "success": False,
                    "message": "无法分配可用端口，端口范围已满"
                }
            print(f"🎲 自动分配远程端口: {remote_port}")

        # 创建通道对象
        channel = FrpLocalConfig(
            name=channel_in.name,
            local_ip=channel_in.local_ip,
            local_port=channel_in.local_port,
            remote_port=remote_port,
            protocol=channel_in.protocol,
            package_code=channel_in.package_code,
            server_id=channel_in.server_id
        )

        # 保存到数据库
        db.add(channel)
        db.commit()
        db.refresh(channel)

        print(f"✅ 通道创建成功: {channel.name} (ID: {channel.id}, 远程端口: {remote_port})")

        return {
            "success": True,
            "message": "通道创建成功",
            "data": {
                "id": channel.id,
                "name": channel.name,
                "local_ip": channel.local_ip,
                "local_port": channel.local_port,
                "remote_port": channel.remote_port,
                "protocol": channel.protocol,
                "package_code": channel.package_code,
                "server_id": channel.server_id,
                "created_at": channel.created_at
            }
        }

    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        db.rollback()
        print(f"创建通道失败: {str(e)}")
        return {
            "success": False,
            "message": "创建通道失败，请稍后重试"
        }


@router.delete("/{channel_id}")
def delete_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    删除通道
    """
    try:
        # 查找通道
        channel = db.query(FrpLocalConfig).filter(
            FrpLocalConfig.id == channel_id
        ).first()
        
        if not channel:
            raise HTTPException(status_code=404, detail="通道不存在")
        
        # 删除通道
        db.delete(channel)
        db.commit()
        
        print(f"✅ 通道删除成功: {channel.name} (ID: {channel_id})")
        
        return {"message": "通道删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"删除通道失败: {str(e)}")
        raise HTTPException(status_code=500, detail="删除通道失败")


@router.put("/{channel_id}", response_model=ChannelResponse)
def update_channel(
    channel_id: int,
    channel_in: ChannelUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    更新通道
    """
    try:
        # 查找通道
        channel = db.query(FrpLocalConfig).filter(
            FrpLocalConfig.id == channel_id
        ).first()
        
        if not channel:
            raise HTTPException(status_code=404, detail="通道不存在")
        
        # 更新字段
        update_data = channel_in.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(channel, field, value)
        
        # 保存到数据库
        db.commit()
        db.refresh(channel)
        
        print(f"✅ 通道更新成功: {channel.name} (ID: {channel_id})")
        
        return {
            "id": channel.id,
            "name": channel.name,
            "local_ip": channel.local_ip,
            "local_port": channel.local_port,
            "remote_port": channel.remote_port,
            "protocol": channel.protocol,
            "package_code": channel.package_code,
            "server_id": channel.server_id,
            "created_at": channel.created_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"更新通道失败: {str(e)}")
        raise HTTPException(status_code=500, detail="更新通道失败")
