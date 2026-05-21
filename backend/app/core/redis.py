"""
Redis连接配置
"""
import redis
import socket
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

# Redis连接池
redis_pool: Optional[redis.ConnectionPool] = None
redis_client: Optional[redis.Redis] = None

def init_redis():
    """初始化Redis连接"""
    global redis_pool, redis_client
    
    try:
        # 创建连接池（优化配置）
        from redis.retry import Retry
        from redis.backoff import ExponentialBackoff
        
        redis_pool = redis.ConnectionPool(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,      # 自动解码响应
            max_connections=20,          # 最大连接数
            retry_on_timeout=True,       # 超时重试
            socket_timeout=5,            # 套接字超时（秒）
            socket_connect_timeout=5,    # 连接超时（秒）
            socket_keepalive=True,       # 启用TCP keepalive
            socket_keepalive_options={   # TCP keepalive选项
                socket.TCP_KEEPIDLE: 60,    # 60秒后开始发送keepalive探测
                socket.TCP_KEEPINTVL: 10,   # 每10秒发送一次探测
                socket.TCP_KEEPCNT: 3       # 3次探测失败后断开连接
            },
            retry=Retry(ExponentialBackoff(), 3),  # 指数退避重试策略，最多3次
            health_check_interval=30     # 每30秒检查连接健康状态
        )
        
        # 创建Redis客户端
        redis_client = redis.Redis(connection_pool=redis_pool)
        
        # 测试连接
        redis_client.ping()
        logger.info(f"✅ Redis连接成功: {settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}")
        
    except Exception as e:
        logger.error(f"❌ Redis连接失败: {e}")
        redis_pool = None
        redis_client = None

def get_redis() -> Optional[redis.Redis]:
    """获取Redis客户端"""
    return redis_client

def close_redis():
    """关闭Redis连接"""
    global redis_pool, redis_client
    
    if redis_client:
        redis_client.close()
        redis_client = None
    
    if redis_pool:
        redis_pool.disconnect()
        redis_pool = None
    
    logger.info("🔌 Redis连接已关闭")

# Redis工具函数
class RedisUtil:
    """Redis工具类"""
    
    @staticmethod
    def set(key: str, value: str, ex: Optional[int] = None) -> bool:
        """设置键值对"""
        try:
            if redis_client:
                return redis_client.set(key, value, ex=ex)
            return False
        except Exception as e:
            logger.error(f"Redis SET错误: {e}")
            return False
    
    @staticmethod
    def get(key: str) -> Optional[str]:
        """获取值"""
        try:
            if redis_client:
                return redis_client.get(key)
            return None
        except Exception as e:
            logger.error(f"Redis GET错误: {e}")
            return None
    
    @staticmethod
    def delete(key: str) -> bool:
        """删除键"""
        try:
            if redis_client:
                return bool(redis_client.delete(key))
            return False
        except Exception as e:
            logger.error(f"Redis DELETE错误: {e}")
            return False
    
    @staticmethod
    def exists(key: str) -> bool:
        """检查键是否存在"""
        try:
            if redis_client:
                return bool(redis_client.exists(key))
            return False
        except Exception as e:
            logger.error(f"Redis EXISTS错误: {e}")
            return False
    
    @staticmethod
    def expire(key: str, seconds: int) -> bool:
        """设置过期时间"""
        try:
            if redis_client:
                return bool(redis_client.expire(key, seconds))
            return False
        except Exception as e:
            logger.error(f"Redis EXPIRE错误: {e}")
            return False
    
    @staticmethod
    def ttl(key: str) -> int:
        """获取剩余过期时间"""
        try:
            if redis_client:
                return redis_client.ttl(key)
            return -1
        except Exception as e:
            logger.error(f"Redis TTL错误: {e}")
            return -1
    
    @staticmethod
    def hset(name: str, key: str, value: str) -> bool:
        """设置哈希字段"""
        try:
            if redis_client:
                return bool(redis_client.hset(name, key, value))
            return False
        except Exception as e:
            logger.error(f"Redis HSET错误: {e}")
            return False
    
    @staticmethod
    def hget(name: str, key: str) -> Optional[str]:
        """获取哈希字段值"""
        try:
            if redis_client:
                return redis_client.hget(name, key)
            return None
        except Exception as e:
            logger.error(f"Redis HGET错误: {e}")
            return None
    
    @staticmethod
    def hgetall(name: str) -> dict:
        """获取所有哈希字段"""
        try:
            if redis_client:
                return redis_client.hgetall(name)
            return {}
        except Exception as e:
            logger.error(f"Redis HGETALL错误: {e}")
            return {}
    
    @staticmethod
    def hdel(name: str, *keys) -> int:
        """删除哈希字段"""
        try:
            if redis_client:
                return redis_client.hdel(name, *keys)
            return 0
        except Exception as e:
            logger.error(f"Redis HDEL错误: {e}")
            return 0
