"""
端口相关工具函数
"""
import random
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models import Server, FrpLocalConfig


def parse_port_range(port_range: str) -> Tuple[int, int]:
    """
    解析端口范围字符串
    例如: "500-700" -> (500, 700)
    """
    if not port_range or '-' not in port_range:
        raise ValueError("端口范围格式错误，应为 'start-end' 格式")
    
    try:
        start_str, end_str = port_range.split('-', 1)
        start_port = int(start_str.strip())
        end_port = int(end_str.strip())
        
        if start_port < 1 or end_port > 65535:
            raise ValueError("端口号必须在1-65535之间")
        
        if start_port > end_port:
            raise ValueError("起始端口不能大于结束端口")
        
        return start_port, end_port
    except ValueError as e:
        if "invalid literal" in str(e):
            raise ValueError("端口范围格式错误，端口必须为数字")
        raise


def get_used_ports(db: Session, server_id: int) -> List[int]:
    """
    获取服务器已使用的端口列表
    """
    used_ports = []
    
    # 查询该服务器所有已使用的远程端口
    local_configs = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.server_id == server_id,
        FrpLocalConfig.remote_port.isnot(None)
    ).all()
    
    for config in local_configs:
        if config.remote_port:
            used_ports.append(config.remote_port)
    
    return used_ports


def get_available_ports(db: Session, server_id: int) -> List[int]:
    """
    获取服务器可用的端口列表
    """
    # 获取服务器信息
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server or not server.port_range:
        return []
    
    try:
        # 解析端口范围
        start_port, end_port = parse_port_range(server.port_range)
        
        # 获取已使用的端口
        used_ports = set(get_used_ports(db, server_id))
        
        # 生成可用端口列表
        available_ports = []
        for port in range(start_port, end_port + 1):
            if port not in used_ports:
                available_ports.append(port)
        
        return available_ports
    except ValueError:
        return []


def is_port_available(db: Session, server_id: int, port: int) -> bool:
    """
    检查端口是否可用
    """
    # 获取服务器信息
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        return False
    
    # 检查端口是否在允许范围内
    if server.port_range:
        try:
            start_port, end_port = parse_port_range(server.port_range)
            if port < start_port or port > end_port:
                return False
        except ValueError:
            return False
    
    # 检查端口是否已被使用
    existing_config = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.server_id == server_id,
        FrpLocalConfig.remote_port == port
    ).first()
    
    return existing_config is None


def generate_random_port(db: Session, server_id: int) -> Optional[int]:
    """
    为服务器生成一个随机可用端口
    """
    available_ports = get_available_ports(db, server_id)
    
    if not available_ports:
        return None
    
    return random.choice(available_ports)


def get_port_statistics(db: Session, server_id: int) -> dict:
    """
    获取服务器端口使用统计
    """
    # 获取服务器信息
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        return {
            "total_ports": 0,
            "used_ports": 0,
            "available_ports": 0,
            "port_range": None
        }
    
    # 计算总端口数
    total_ports = 0
    if server.port_range:
        try:
            start_port, end_port = parse_port_range(server.port_range)
            total_ports = end_port - start_port + 1
        except ValueError:
            total_ports = 0
    
    # 获取已使用端口数
    used_ports_count = len(get_used_ports(db, server_id))
    
    # 计算可用端口数
    available_ports_count = total_ports - used_ports_count
    
    return {
        "total_ports": total_ports,
        "used_ports": used_ports_count,
        "available_ports": available_ports_count,
        "port_range": server.port_range
    }
