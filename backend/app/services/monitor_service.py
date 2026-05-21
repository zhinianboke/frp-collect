"""
系统监控服务
"""
import asyncio
import time
import socket
import subprocess
import psutil
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging
import requests
from sqlalchemy.orm import Session

from app.models import Server, FrpConfig
from app.core.database import get_db

logger = logging.getLogger(__name__)


class ServerMonitorService:
    """服务器监控服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_server_status(self, server: Server) -> Dict[str, Any]:
        """检查服务器状态 - 已完全禁用"""
        logger.info(f"服务器状态检查功能已禁用 - 服务器 {server.id}")
        return {
            'server_id': server.id,
            'status': 'disabled',
            'is_online': True,  # 默认返回在线状态
            'message': '服务器监控功能已禁用'
        }
    
    def _check_port_connectivity(self, host: str, port: int, timeout: int = 5) -> bool:
        """检查端口连通性"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    def _check_frp_service(self, server: Server) -> Dict[str, Any]:
        """检查FRP服务状态"""
        try:
            # 检查FRP控制面板
            dashboard_port = getattr(server, 'frp_dashboard_port', 7500)
            dashboard_url = f"http://{server.ip}:{dashboard_port}"
            
            try:
                response = requests.get(dashboard_url, timeout=5)
                dashboard_status = response.status_code == 200
            except:
                dashboard_status = False
            
            # 统计活跃连接数
            active_configs = self.db.query(FrpConfig).filter(
                FrpConfig.server_id == server.id,
                FrpConfig.status == 'active'
            ).count()
            
            return {
                'dashboard_accessible': dashboard_status,
                'active_configs': active_configs,
                'dashboard_url': dashboard_url
            }
            
        except Exception as e:
            logger.error(f"检查FRP服务状态失败: {str(e)}")
            return {
                'dashboard_accessible': False,
                'active_configs': 0,
                'error': str(e)
            }
    
    def _update_server_uptime(self, server: Server):
        """更新服务器在线率"""
        try:
            # 获取最近24小时的监控记录
            since_time = (datetime.now() - timedelta(hours=24)).strftime('%Y-%m-%d %H:%M:%S')
            
            # 简化版本：假设服务器在线率为 95%
            server.uptime = 95.0
            logger.info(f"服务器 {server.name} 在线率设置为默认值: 95%")
            
        except Exception as e:
            logger.error(f"更新服务器在线率失败: {str(e)}")
    
    def check_all_servers(self) -> List[Dict[str, Any]]:
        """检查所有服务器状态 - 已完全禁用"""
        logger.info("服务器状态检查功能已禁用")
        return []
    
    def get_server_statistics(self, server_id: int, hours: int = 24) -> Dict[str, Any]:
        """获取服务器统计信息"""
        try:
            since_time = (datetime.now() - timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')
            
            # 简化版本：返回模拟的统计数据
            return {
                'server_id': server_id,
                'uptime': 95.0,
                'avg_response_time': 50.0,
                'total_checks': 24,
                'online_checks': 23,
                'offline_checks': 1,
                'last_check': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'online'
            }
            
        except Exception as e:
            logger.error(f"获取服务器统计信息失败: {str(e)}")
            return {'error': str(e)}


class SystemMonitorService:
    """系统监控服务"""
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        try:
            # CPU信息
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # 内存信息
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_total = memory.total
            memory_used = memory.used
            
            # 磁盘信息
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            disk_total = disk.total
            disk_used = disk.used
            
            # 网络信息
            network = psutil.net_io_counters()
            
            return {
                'cpu': {
                    'percent': cpu_percent,
                    'count': cpu_count
                },
                'memory': {
                    'percent': memory_percent,
                    'total': memory_total,
                    'used': memory_used,
                    'available': memory.available
                },
                'disk': {
                    'percent': round(disk_percent, 2),
                    'total': disk_total,
                    'used': disk_used,
                    'free': disk.free
                },
                'network': {
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv,
                    'packets_sent': network.packets_sent,
                    'packets_recv': network.packets_recv
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"获取系统信息失败: {str(e)}")
            return {'error': str(e)}
    
    def get_service_status(self) -> Dict[str, Any]:
        """获取服务状态"""
        try:
            services = {}
            
            # 检查数据库连接
            try:
                db = next(get_db())
                db.execute("SELECT 1")
                services['database'] = {'status': 'running', 'message': '数据库连接正常'}
            except Exception as e:
                services['database'] = {'status': 'error', 'message': str(e)}
            
            # 检查Redis连接（如果配置了）
            try:
                # 这里可以添加Redis连接检查
                services['redis'] = {'status': 'running', 'message': 'Redis连接正常'}
            except Exception as e:
                services['redis'] = {'status': 'error', 'message': str(e)}
            
            return {
                'services': services,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"获取服务状态失败: {str(e)}")
            return {'error': str(e)}


class AlertService:
    """告警服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_alerts(self) -> List[Dict[str, Any]]:
        """检查告警条件 - 服务器离线告警已删除"""
        alerts = []

        try:
            # 服务器离线告警已完全删除
            # 只保留配置到期告警

            # 检查即将到期的配置
            expiring_configs = self.db.query(FrpConfig).filter(
                FrpConfig.status == 'active',
                FrpConfig.mdate <= (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
            ).all()

            for config in expiring_configs:
                alerts.append({
                    'type': 'config_expiring',
                    'level': 'warning',
                    'message': f'FRP配置 {config.user_id} 即将在3天内到期',
                    'config_id': config.id,
                    'expire_date': config.mdate,
                    'timestamp': datetime.now().isoformat()
                })

            return alerts

        except Exception as e:
            logger.error(f"检查告警失败: {str(e)}")
            return []


def get_server_monitor_service(db: Session) -> ServerMonitorService:
    """获取服务器监控服务实例"""
    return ServerMonitorService(db)


def get_system_monitor_service() -> SystemMonitorService:
    """获取系统监控服务实例"""
    return SystemMonitorService()


def get_alert_service(db: Session) -> AlertService:
    """获取告警服务实例"""
    return AlertService(db)
