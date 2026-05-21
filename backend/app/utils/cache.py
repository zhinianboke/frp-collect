"""
缓存工具模块
"""
import json
from typing import Any, Optional
from app.core.redis import RedisUtil

class CacheManager:
    """缓存管理器"""
    
    # 缓存键前缀
    PREFIX = "frp_collect:"
    
    # 缓存过期时间（秒）
    DEFAULT_EXPIRE = 3600  # 1小时
    USER_SESSION_EXPIRE = 7 * 24 * 3600  # 7天
    USER_INFO_EXPIRE = 30 * 60  # 30分钟
    SERVER_INFO_EXPIRE = 10 * 60  # 10分钟
    
    @classmethod
    def _make_key(cls, key: str) -> str:
        """生成完整的缓存键"""
        return f"{cls.PREFIX}{key}"
    
    @classmethod
    def set(cls, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """设置缓存"""
        try:
            full_key = cls._make_key(key)
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            elif not isinstance(value, str):
                value = str(value)
            
            expire = expire or cls.DEFAULT_EXPIRE
            return RedisUtil.set(full_key, value, ex=expire)
        except Exception as e:
            print(f"缓存设置失败: {e}")
            return False
    
    @classmethod
    def get(cls, key: str) -> Optional[Any]:
        """获取缓存"""
        try:
            full_key = cls._make_key(key)
            value = RedisUtil.get(full_key)
            if value is None:
                return None
            
            # 尝试解析JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        except Exception as e:
            print(f"缓存获取失败: {e}")
            return None
    
    @classmethod
    def delete(cls, key: str) -> bool:
        """删除缓存"""
        try:
            full_key = cls._make_key(key)
            return RedisUtil.delete(full_key)
        except Exception as e:
            print(f"缓存删除失败: {e}")
            return False
    
    @classmethod
    def exists(cls, key: str) -> bool:
        """检查缓存是否存在"""
        try:
            full_key = cls._make_key(key)
            return RedisUtil.exists(full_key)
        except Exception as e:
            print(f"缓存检查失败: {e}")
            return False
    
    @classmethod
    def expire(cls, key: str, seconds: int) -> bool:
        """设置缓存过期时间"""
        try:
            full_key = cls._make_key(key)
            return RedisUtil.expire(full_key, seconds)
        except Exception as e:
            print(f"缓存过期设置失败: {e}")
            return False

class UserCache:
    """用户相关缓存"""
    
    @staticmethod
    def set_user_session(user_id: int, token: str) -> bool:
        """设置用户会话"""
        key = f"user_session:{user_id}"
        return CacheManager.set(key, token, CacheManager.USER_SESSION_EXPIRE)
    
    @staticmethod
    def get_user_session(user_id: int) -> Optional[str]:
        """获取用户会话"""
        key = f"user_session:{user_id}"
        return CacheManager.get(key)
    
    @staticmethod
    def delete_user_session(user_id: int) -> bool:
        """删除用户会话"""
        key = f"user_session:{user_id}"
        return CacheManager.delete(key)
    
    @staticmethod
    def set_user_info(user_id: int, user_data: dict) -> bool:
        """缓存用户信息"""
        key = f"user_info:{user_id}"
        return CacheManager.set(key, user_data, CacheManager.USER_INFO_EXPIRE)
    
    @staticmethod
    def get_user_info(user_id: int) -> Optional[dict]:
        """获取缓存的用户信息"""
        key = f"user_info:{user_id}"
        return CacheManager.get(key)
    
    @staticmethod
    def delete_user_info(user_id: int) -> bool:
        """删除用户信息缓存"""
        key = f"user_info:{user_id}"
        return CacheManager.delete(key)

class ServerCache:
    """服务器相关缓存"""
    
    @staticmethod
    def set_server_info(server_id: int, server_data: dict) -> bool:
        """缓存服务器信息"""
        key = f"server_info:{server_id}"
        return CacheManager.set(key, server_data, CacheManager.SERVER_INFO_EXPIRE)
    
    @staticmethod
    def get_server_info(server_id: int) -> Optional[dict]:
        """获取缓存的服务器信息"""
        key = f"server_info:{server_id}"
        return CacheManager.get(key)
    
    @staticmethod
    def delete_server_info(server_id: int) -> bool:
        """删除服务器信息缓存"""
        key = f"server_info:{server_id}"
        return CacheManager.delete(key)
    
    @staticmethod
    def set_server_list(user_id: int, server_list: list) -> bool:
        """缓存用户的服务器列表"""
        key = f"server_list:{user_id}"
        return CacheManager.set(key, server_list, CacheManager.SERVER_INFO_EXPIRE)
    
    @staticmethod
    def get_server_list(user_id: int) -> Optional[list]:
        """获取缓存的服务器列表"""
        key = f"server_list:{user_id}"
        return CacheManager.get(key)
    
    @staticmethod
    def delete_server_list(user_id: int) -> bool:
        """删除服务器列表缓存"""
        key = f"server_list:{user_id}"
        return CacheManager.delete(key)
