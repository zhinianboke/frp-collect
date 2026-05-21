"""
FRP服务器Cookies管理服务
"""
import json
import requests
from typing import Optional, Dict, Any
from app.core.redis import RedisUtil
from app.models.server import Server
from app.core.database import get_db
from sqlalchemy.orm import Session

class FrpCookiesService:
    """FRP服务器Cookies管理服务"""
    
    # Redis缓存键前缀
    CACHE_PREFIX = "frp_cookies:"
    # Cookies过期时间（秒）- 1小时
    CACHE_EXPIRE = 3600
    
    @classmethod
    def _get_cache_key(cls, server_id: int) -> str:
        """生成缓存键"""
        return f"{cls.CACHE_PREFIX}server_{server_id}"
    
    @classmethod
    def get_server_info(cls, server_id: int) -> Optional[Dict[str, Any]]:
        """获取服务器信息"""
        try:
            db = next(get_db())
            server = db.query(Server).filter(Server.id == server_id).first()
            if not server:
                return None
            
            return {
                "id": server.id,
                "name": server.name,
                "ip": server.ip,
                "frp_dashboard_port": server.frp_dashboard_port,
                "frp_dashboard_user": server.frp_dashboard_user,
                "frp_dashboard_pwd": server.frp_dashboard_pwd
            }
        except Exception as e:
            return None
    
    @classmethod
    def get_cookies_from_cache(cls, server_id: int) -> Optional[str]:
        """从Redis缓存中获取cookies"""
        try:
            cache_key = cls._get_cache_key(server_id)
            cookies = RedisUtil.get(cache_key)
            if cookies:
                return cookies
            return None
        except Exception as e:
            return None
    
    @classmethod
    def save_cookies_to_cache(cls, server_id: int, cookies: str) -> bool:
        """将cookies保存到Redis缓存"""
        try:
            cache_key = cls._get_cache_key(server_id)
            success = RedisUtil.set(cache_key, cookies, ex=cls.CACHE_EXPIRE)
            return success
        except Exception as e:
            return False
    
    @classmethod
    def login_and_get_cookies(cls, server_id: int) -> Optional[str]:
        """登录FRP服务器获取cookies"""
        # 获取服务器信息
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]
        username = server_info["frp_dashboard_user"]
        password = server_info["frp_dashboard_pwd"]

        if not all([ip, port, username, password]):
            return None
        
        login_url = f"http://{ip}:{port}/login"
        
        try:
            # 设置请求头（参照frp-user-init.py）
            headers = {
                "accept": "*/*",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8",
                "cache-control": "no-cache",
                "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "Referer": f"http://{ip}:{port}/login",
                "Referrer-Policy": "strict-origin-when-cross-origin"
            }

            # 登录数据
            login_data = f"username={username}&password={password}"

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
                            cls.save_cookies_to_cache(server_id, cookies)

                            return cookies
                        else:
                            return None
                    else:
                        return None
                except json.JSONDecodeError:
                    return None
            else:
                return None
                
        except requests.exceptions.Timeout:
            return None
        except requests.exceptions.ConnectionError:
            return None
        except Exception as e:
            return None
    
    @classmethod
    def get_or_refresh_cookies(cls, server_id: int) -> Optional[str]:
        """获取或刷新cookies（先从缓存获取，如果没有则重新登录）"""
        # 1. 先从缓存获取
        cookies = cls.get_cookies_from_cache(server_id)
        if cookies:
            return cookies

        # 2. 缓存中没有，重新登录获取
        cookies = cls.login_and_get_cookies(server_id)
        
        return cookies
    
    @classmethod
    def clear_cookies_cache(cls, server_id: int) -> bool:
        """清除指定服务器的cookies缓存"""
        try:
            cache_key = cls._get_cache_key(server_id)
            success = RedisUtil.delete(cache_key)
            return success
        except Exception as e:
            return False
    
    @classmethod
    def test_cookies(cls, server_id: int, cookies: str) -> bool:
        """测试cookies是否有效"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return False
        
        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]
        
        try:
            # 尝试访问需要认证的页面
            test_url = f"http://{ip}:{port}/api/proxy/tcp"
            headers = {
                "Cookie": cookies,
                "accept": "application/json"
            }
            
            response = requests.get(test_url, headers=headers, timeout=5)
            
            # 如果返回200且不是登录页面，说明cookies有效
            if response.status_code == 200:
                # 检查响应内容，如果包含登录相关内容说明cookies无效
                if "login" not in response.text.lower():
                    return True
            
            return False
            
        except Exception as e:
            return False

    @classmethod
    def get_tcp_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取TCP链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            # 构建TCP链接API URL
            tcp_url = f"http://{ip}:{port}/proxy/api/proxy/tcp"

            # 设置请求头（参照您提供的fetch请求）
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(tcp_url, headers=headers, timeout=10)

            if response.status_code == 200:
                try:
                    # 解析响应JSON
                    tcp_data = response.json()

                    # 检查是否是有效的TCP链接数据
                    if isinstance(tcp_data, dict):
                        # 检查是否有data字段且是字符串（需要再次解析）
                        if 'data' in tcp_data and isinstance(tcp_data['data'], str):
                            try:
                                # 解析嵌套的JSON字符串
                                inner_data = json.loads(tcp_data['data'])
                                if isinstance(inner_data, dict) and 'proxies' in inner_data:
                                    tcp_links = inner_data['proxies']
                                else:
                                    tcp_links = inner_data if isinstance(inner_data, list) else []
                            except json.JSONDecodeError as e:
                                return []
                        # 如果返回的是对象，可能包含proxies字段
                        elif 'proxies' in tcp_data:
                            tcp_links = tcp_data['proxies']
                        else:
                            # 如果直接是代理列表
                            tcp_links = tcp_data
                    elif isinstance(tcp_data, list):
                        # 如果直接返回列表
                        tcp_links = tcp_data
                    else:
                        return []

                    return tcp_links if isinstance(tcp_links, list) else []

                except json.JSONDecodeError as e:
                    return None
            else:
                return None

        except requests.exceptions.Timeout:
            return None
        except requests.exceptions.ConnectionError:
            return None
        except Exception as e:
            return None

    @classmethod
    def get_udp_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取UDP链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            udp_url = f"http://{ip}:{port}/proxy/api/proxy/udp"
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(udp_url, headers=headers, timeout=10)

            if response.status_code == 200:
                udp_data = response.json()
                if isinstance(udp_data, dict) and 'proxies' in udp_data:
                    return udp_data['proxies']
                elif isinstance(udp_data, list):
                    return udp_data
                else:
                    return []
            return None

        except Exception as e:
            return None

    @classmethod
    def get_http_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取HTTP链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            http_url = f"http://{ip}:{port}/proxy/api/proxy/http"
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(http_url, headers=headers, timeout=10)

            if response.status_code == 200:
                http_data = response.json()
                if isinstance(http_data, dict) and 'proxies' in http_data:
                    return http_data['proxies']
                elif isinstance(http_data, list):
                    return http_data
                else:
                    return []
            return None

        except Exception as e:
            return None

    @classmethod
    def get_https_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取HTTPS链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            https_url = f"http://{ip}:{port}/proxy/api/proxy/https"
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(https_url, headers=headers, timeout=10)

            if response.status_code == 200:
                https_data = response.json()
                if isinstance(https_data, dict) and 'proxies' in https_data:
                    return https_data['proxies']
                elif isinstance(https_data, list):
                    return https_data
                else:
                    return []
            return None

        except Exception as e:
            return None

    @classmethod
    def get_stcp_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取STCP链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            # 构建STCP链接API URL
            stcp_url = f"http://{ip}:{port}/proxy/api/proxy/stcp"

            # 设置请求头
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(stcp_url, headers=headers, timeout=10)

            if response.status_code == 200:
                try:
                    # 解析响应JSON
                    stcp_data = response.json()

                    # 检查是否是有效的STCP链接数据
                    if isinstance(stcp_data, dict) and 'proxies' in stcp_data:
                        return stcp_data['proxies']
                    elif isinstance(stcp_data, list):
                        return stcp_data
                    else:
                        return []
                except ValueError:
                    return []
            return None

        except Exception as e:
            return None

    @classmethod
    def get_sudp_links(cls, server_id: int, cookies: str) -> Optional[list]:
        """获取SUDP链接列表"""
        server_info = cls.get_server_info(server_id)
        if not server_info:
            return None

        ip = server_info["ip"]
        port = server_info["frp_dashboard_port"]

        try:
            # 构建SUDP链接API URL
            sudp_url = f"http://{ip}:{port}/proxy/api/proxy/sudp"

            # 设置请求头
            headers = {
                "accept": "application/json, text/javascript, */*; q=0.01",
                "accept-language": "en,zh-CN;q=0.9,zh;q=0.8,ru;q=0.7",
                "cache-control": "no-cache",
                "pragma": "no-cache",
                "x-requested-with": "XMLHttpRequest",
                "cookie": cookies,
                "Referer": f"http://{ip}:{port}/"
            }

            response = requests.get(sudp_url, headers=headers, timeout=10)

            if response.status_code == 200:
                try:
                    # 解析响应JSON
                    sudp_data = response.json()

                    # 检查是否是有效的SUDP链接数据
                    if isinstance(sudp_data, dict) and 'proxies' in sudp_data:
                        return sudp_data['proxies']
                    elif isinstance(sudp_data, list):
                        return sudp_data
                    else:
                        return []
                except ValueError:
                    return []
            return None

        except Exception as e:
            return None
