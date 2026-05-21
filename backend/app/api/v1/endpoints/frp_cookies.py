"""
FRP Cookies管理API
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.services.frp_cookies_service import FrpCookiesService
from app.utils.dependencies import get_current_user
from app.models.user import User
from app.core.database import get_db

router = APIRouter()

def _format_bytes(bytes_value: int) -> str:
    """将字节数转换为可读格式"""
    if bytes_value == 0:
        return "0 B"

    units = ['B', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    size = float(bytes_value)

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{int(size)} {units[unit_index]}"
    else:
        return f"{size:.2f} {units[unit_index]}"

@router.post("/servers/{server_id}/cookies")
async def get_server_cookies(
    server_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    获取指定服务器的FRP cookies
    先从Redis缓存获取，如果没有则重新登录获取
    """
    try:
        # 获取或刷新cookies
        cookies = FrpCookiesService.get_or_refresh_cookies(server_id)

        if not cookies:
            return {
                "success": False,
                "message": "无法获取服务器cookies，请检查服务器配置和网络连接"
            }
        
        return {
            "success": True,
            "message": "cookies获取成功",
            "data": {
                "server_id": server_id,
                "cookies": cookies,
                "from_cache": FrpCookiesService.get_cookies_from_cache(server_id) is not None
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取cookies失败: {str(e)}"
        )

@router.delete("/servers/{server_id}/cookies")
async def clear_server_cookies(
    server_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    清除指定服务器的cookies缓存
    """
    try:
        success = FrpCookiesService.clear_cookies_cache(server_id)
        
        return {
            "success": success,
            "message": "cookies缓存清除成功" if success else "cookies缓存清除失败",
            "data": {
                "server_id": server_id
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"清除cookies缓存失败: {str(e)}"
        )

@router.post("/servers/{server_id}/cookies/refresh")
async def refresh_server_cookies(
    server_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    强制刷新指定服务器的cookies
    清除缓存并重新登录获取
    """
    try:
        # 先清除缓存
        FrpCookiesService.clear_cookies_cache(server_id)
        
        # 重新登录获取
        cookies = FrpCookiesService.login_and_get_cookies(server_id)
        
        if not cookies:
            raise HTTPException(
                status_code=400,
                detail="无法刷新服务器cookies，请检查服务器配置和网络连接"
            )
        
        return {
            "success": True,
            "message": "cookies刷新成功",
            "data": {
                "server_id": server_id,
                "cookies": cookies
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"刷新cookies失败: {str(e)}"
        )

@router.get("/servers/{server_id}/cookies/test")
async def test_server_cookies(
    server_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    测试指定服务器的cookies是否有效
    """
    try:
        # 获取缓存中的cookies
        cookies = FrpCookiesService.get_cookies_from_cache(server_id)
        
        if not cookies:
            return {
                "success": False,
                "message": "缓存中没有cookies",
                "data": {
                    "server_id": server_id,
                    "valid": False,
                    "reason": "no_cookies"
                }
            }
        
        # 测试cookies有效性
        is_valid = FrpCookiesService.test_cookies(server_id, cookies)
        
        return {
            "success": True,
            "message": "cookies测试完成",
            "data": {
                "server_id": server_id,
                "valid": is_valid,
                "cookies": cookies if is_valid else None
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"测试cookies失败: {str(e)}"
        )

@router.get("/servers/{server_id}/links/{protocol}")
async def get_server_links(
    server_id: int,
    protocol: str,
    package_id: int = Query(None, description="套餐ID，用于过滤只显示该套餐的链接"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取指定服务器的FRP链接列表
    支持的协议: tcp, udp, http, https, stcp, sudp
    如果提供了package_id，则只返回该套餐端口对应的链接
    """
    try:
        # 获取套餐的端口列表（如果提供了package_id）
        package_ports = []
        if package_id:
            from app.models import FrpConfig, FrpPort
            
            # 验证套餐是否属于当前用户
            package = db.query(FrpConfig).filter(
                FrpConfig.id == package_id,
                FrpConfig.user_id == str(current_user.id)
            ).first()
            
            if not package:
                raise HTTPException(
                    status_code=404,
                    detail="套餐不存在或不属于当前用户"
                )
            
            # 获取该套餐的所有端口
            ports = db.query(FrpPort).filter(
                FrpPort.config_id == package_id
            ).all()
            
            package_ports = [port.port for port in ports]
            print(f"🔍 套餐 {package_id} 的端口列表: {package_ports}")
        
        # 验证协议类型
        if protocol not in ['tcp', 'udp', 'http', 'https', 'stcp', 'sudp']:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的协议类型: {protocol}"
            )

        # 获取cookies
        cookies = FrpCookiesService.get_or_refresh_cookies(server_id)
        if not cookies:
            raise HTTPException(
                status_code=400,
                detail="无法获取服务器cookies，请检查服务器配置"
            )

        # 根据协议类型获取链接列表
        links = None
        if protocol == 'tcp':
            links = FrpCookiesService.get_tcp_links(server_id, cookies)
        elif protocol == 'udp':
            links = FrpCookiesService.get_udp_links(server_id, cookies)
        elif protocol == 'http':
            links = FrpCookiesService.get_http_links(server_id, cookies)
        elif protocol == 'https':
            links = FrpCookiesService.get_https_links(server_id, cookies)
        elif protocol == 'stcp':
            links = FrpCookiesService.get_stcp_links(server_id, cookies)
        elif protocol == 'sudp':
            links = FrpCookiesService.get_sudp_links(server_id, cookies)

        if links is None:
            return {
                "success": False,
                "message": f"无法获取{protocol.upper()}链接列表，请检查服务器状态"
            }

        # 格式化链接数据
        formatted_links = []
        for link in links:
            conf = link.get('conf', {}) or {}
            remote_port = conf.get('remotePort', '')

            # 如果指定了套餐ID，则只返回该套餐端口对应的链接
            if package_id is not None:
                # 如果端口列表为空，说明该套餐没有任何端口，不应该显示任何链接
                if not package_ports:
                    print(f"⏭️ 套餐 {package_id} 没有端口，跳过所有链接")
                    continue
                
                # 尝试转换为整数进行比较
                try:
                    remote_port_int = int(remote_port) if remote_port else None
                    if remote_port_int is None or remote_port_int not in package_ports:
                        print(f"⏭️ 跳过链接 {link.get('name', '')}，远程端口 {remote_port} 不在套餐端口列表中")
                        continue
                except (ValueError, TypeError):
                    print(f"⚠️ 无法解析远程端口: {remote_port}")
                    continue

            # 格式化流量显示（字节转换为可读格式）
            traffic_in = link.get('todayTrafficIn', 0)
            traffic_out = link.get('todayTrafficOut', 0)

            formatted_link = {
                'name': link.get('name', ''),
                'status': link.get('status', 'unknown'),
                'remote_port': remote_port,
                'type': protocol,
                'traffic_in': traffic_in,
                'traffic_out': traffic_out,
                'traffic_in_formatted': _format_bytes(traffic_in),
                'traffic_out_formatted': _format_bytes(traffic_out),
                'connections': link.get('curConns', 0),
                'last_start_time': link.get('lastStartTime', ''),
                'last_close_time': link.get('lastCloseTime', ''),
                'client_version': link.get('clientVersion', '')
            }

            formatted_links.append(formatted_link)

        # 按链接名称排序
        formatted_links.sort(key=lambda x: x['name'])

        return {
            "success": True,
            "message": f"{protocol.upper()}链接列表获取成功",
            "data": {
                "server_id": server_id,
                "protocol": protocol,
                "links": formatted_links,
                "total": len(formatted_links)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取{protocol.upper()}链接列表失败: {str(e)}"
        )
