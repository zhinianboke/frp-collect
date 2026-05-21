"""
邮箱验证码服务
"""
import random
import string
import logging
from typing import Optional
from app.core.redis import get_redis

logger = logging.getLogger(__name__)


class VerificationCodeService:
    """邮箱验证码服务"""
    
    def __init__(self):
        self.redis_client = get_redis()
        self.code_length = 6
        self.expire_time = 600  # 10分钟过期
    
    def generate_code(self) -> str:
        """生成6位数字验证码"""
        return ''.join(random.choices(string.digits, k=self.code_length))
    
    def store_code(self, email: str, code: str, purpose: str = "register") -> bool:
        """
        存储验证码到Redis
        :param email: 邮箱地址
        :param code: 验证码
        :param purpose: 用途（register, reset_password等）
        :return: 是否存储成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            self.redis_client.setex(key, self.expire_time, code)
            logger.info(f"验证码已存储: {email} - {purpose}")
            return True
        except Exception as e:
            logger.error(f"存储验证码失败: {e}")
            return False
    
    def verify_code(self, email: str, code: str, purpose: str = "register") -> bool:
        """
        验证邮箱验证码（验证成功后删除验证码）
        :param email: 邮箱地址
        :param code: 用户输入的验证码
        :param purpose: 用途
        :return: 验证是否成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            stored_code = self.redis_client.get(key)

            if not stored_code:
                logger.warning(f"验证码不存在或已过期: {email} - {purpose}")
                return False

            # Redis配置了decode_responses=True，所以直接比较字符串
            if stored_code == code:
                # 验证成功后删除验证码
                self.redis_client.delete(key)
                logger.info(f"验证码验证成功: {email} - {purpose}")
                return True
            else:
                logger.warning(f"验证码错误: {email} - {purpose}")
                return False

        except Exception as e:
            logger.error(f"验证邮箱验证码失败: {e}")
            return False

    def check_code(self, email: str, code: str, purpose: str = "register") -> bool:
        """
        检查邮箱验证码（只验证不删除）
        :param email: 邮箱地址
        :param code: 用户输入的验证码
        :param purpose: 用途
        :return: 验证是否成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            stored_code = self.redis_client.get(key)

            if not stored_code:
                logger.warning(f"验证码不存在或已过期: {email} - {purpose}")
                return False

            # Redis配置了decode_responses=True，所以直接比较字符串
            if stored_code == code:
                logger.info(f"验证码检查成功: {email} - {purpose}")
                return True
            else:
                logger.warning(f"验证码错误: {email} - {purpose}")
                return False

        except Exception as e:
            logger.error(f"检查邮箱验证码失败: {e}")
            return False

    def delete_code(self, email: str, purpose: str = "register") -> bool:
        """
        删除邮箱验证码
        :param email: 邮箱地址
        :param purpose: 用途
        :return: 删除是否成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            result = self.redis_client.delete(key)
            logger.info(f"验证码删除成功: {email} - {purpose}")
            return result > 0

        except Exception as e:
            logger.error(f"删除邮箱验证码失败: {e}")
            return False

    def check_code(self, email: str, code: str, purpose: str = "register") -> bool:
        """
        检查邮箱验证码（只验证不删除）
        :param email: 邮箱地址
        :param code: 用户输入的验证码
        :param purpose: 用途
        :return: 验证是否成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            stored_code = self.redis_client.get(key)

            if not stored_code:
                logger.warning(f"验证码不存在或已过期: {email} - {purpose}")
                return False

            # Redis配置了decode_responses=True，所以直接比较字符串
            if stored_code == code:
                logger.info(f"验证码检查成功: {email} - {purpose}")
                return True
            else:
                logger.warning(f"验证码错误: {email} - {purpose}")
                return False

        except Exception as e:
            logger.error(f"检查邮箱验证码失败: {e}")
            return False

    def delete_code(self, email: str, purpose: str = "register") -> bool:
        """
        删除邮箱验证码
        :param email: 邮箱地址
        :param purpose: 用途
        :return: 删除是否成功
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return False

            key = f"email_code:{purpose}:{email}"
            result = self.redis_client.delete(key)
            logger.info(f"验证码删除成功: {email} - {purpose}")
            return result > 0

        except Exception as e:
            logger.error(f"删除邮箱验证码失败: {e}")
            return False
    
    def get_remaining_time(self, email: str, purpose: str = "register") -> Optional[int]:
        """
        获取验证码剩余有效时间
        :param email: 邮箱地址
        :param purpose: 用途
        :return: 剩余秒数，None表示不存在
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return None

            key = f"email_code:{purpose}:{email}"
            ttl = self.redis_client.ttl(key)
            return ttl if ttl > 0 else None
        except Exception as e:
            logger.error(f"获取验证码剩余时间失败: {e}")
            return None
    
    def can_send_code(self, email: str, purpose: str = "register", min_interval: int = 60) -> tuple[bool, Optional[int]]:
        """
        检查是否可以发送验证码（防止频繁发送）
        :param email: 邮箱地址
        :param purpose: 用途
        :param min_interval: 最小发送间隔（秒）
        :return: (是否可以发送, 剩余等待时间)
        """
        try:
            if not self.redis_client:
                logger.error("Redis客户端未初始化")
                return True, None  # Redis不可用时允许发送

            key = f"email_code:{purpose}:{email}"
            ttl = self.redis_client.ttl(key)

            if ttl <= 0:
                # 验证码不存在或已过期，可以发送
                return True, None

            # 计算剩余等待时间
            remaining_wait = self.expire_time - ttl
            if remaining_wait < min_interval:
                wait_time = min_interval - remaining_wait
                return False, wait_time

            return True, None

        except Exception as e:
            logger.error(f"检查验证码发送间隔失败: {e}")
            return True, None  # 出错时允许发送


# 全局验证码服务实例
verification_service = VerificationCodeService()


def get_verification_service() -> VerificationCodeService:
    """获取验证码服务实例"""
    return verification_service
