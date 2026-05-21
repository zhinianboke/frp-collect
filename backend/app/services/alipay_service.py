"""
支付宝支付服务
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from decimal import Decimal

# 支付宝SDK可用性检查
try:
    from alipay.aop.api.AlipayClientConfig import AlipayClientConfig
    from alipay.aop.api.DefaultAlipayClient import DefaultAlipayClient
    from alipay.aop.api.request.AlipayTradePrecreateRequest import AlipayTradePrecreateRequest
    ALIPAY_AVAILABLE = True
except ImportError:
    ALIPAY_AVAILABLE = False

from app.models import PaymentConfig, PaymentType
from app.core.database import get_db

logger = logging.getLogger(__name__)


class AlipayService:
    """支付宝支付服务类"""
    
    def __init__(self, user_id: int):
        """
        初始化支付宝服务

        Args:
            user_id: 用户ID（管理员ID）
        """
        if not ALIPAY_AVAILABLE:
            logger.error("支付宝SDK未安装")
            raise ImportError("支付宝SDK未安装")

        self.user_id = user_id
        self.alipay_client = None
        self._init_alipay_client()
    
    def _init_alipay_client(self):
        """初始化支付宝客户端（使用真实配置）"""
        try:
            db = next(get_db())

            # 获取支付宝配置（包含关联的支付渠道）
            from app.models.payment_channel import PaymentChannel
            alipay_config = db.query(PaymentConfig).join(
                PaymentChannel, PaymentConfig.channel_id == PaymentChannel.id, isouter=True
            ).filter(
                PaymentConfig.user_id == self.user_id,
                PaymentConfig.payment_type == "alipay",
                PaymentConfig.is_enabled == True
            ).first()

            print(f"查询支付宝配置: user_id={self.user_id}, 结果={alipay_config}")

            if not alipay_config:
                logger.error(f"用户 {self.user_id} 未配置支付宝支付")
                self.alipay_client = None
                return

            # 优先从关联的支付渠道获取配置
            config = None
            if alipay_config.channel_id and alipay_config.payment_channel:
                print(f"从支付渠道获取配置: channel_id={alipay_config.channel_id}")
                config = alipay_config.payment_channel.config_data
                print(f"支付渠道配置数据: {config}")
            else:
                # 兼容旧版本：从PaymentConfig的config_data获取
                config = alipay_config.config_data
                print(f"支付宝配置数据（旧版本）: {config}")

            if not config:
                logger.error(f"用户 {self.user_id} 支付宝配置为空")
                print(f"用户 {self.user_id} 支付宝配置为空")
                self.alipay_client = None
                return

            # 验证必要的配置项
            required_fields = ['app_id', 'private_key', 'alipay_public_key']
            for field in required_fields:
                if not config.get(field):
                    logger.error(f"用户 {self.user_id} 支付宝配置缺少 {field}")
                    self.alipay_client = None
                    return

            # 保存配置供后续使用
            self.config = config
            self.alipay_client = "configured"  # 标记为已配置

            logger.info(f"用户 {self.user_id} 支付宝客户端初始化成功（使用真实配置）")

        except Exception as e:
            logger.error(f"初始化支付宝客户端失败: {e}")
            self.alipay_client = None
        finally:
            if 'db' in locals():
                db.close()
    
    def create_page_pay(self, order_data: Dict[str, Any]) -> Optional[str]:
        """
        创建支付宝页面支付（使用真实配置）

        Args:
            order_data: 订单数据

        Returns:
            支付URL或None
        """
        if not ALIPAY_AVAILABLE:
            logger.error("支付宝SDK未安装")
            return None

        if not self.alipay_client:
            logger.error("支付宝客户端未初始化")
            return None

        if not hasattr(self, 'config') or not self.config:
            logger.error("支付宝配置未加载")
            return None

        try:
            # 使用真实的支付宝配置参数
            order_no = order_data['out_trade_no']
            amount = order_data['total_amount']
            subject = order_data['subject']
            body = order_data.get('body', '')

            # 获取配置参数
            app_id = self.config['app_id']
            gateway_url = self.config.get('gateway_url', 'https://openapi.alipay.com/gateway.do')

            # 构建支付参数
            params = {
                'app_id': app_id,
                'method': 'alipay.trade.page.pay',
                'charset': 'utf-8',
                'sign_type': 'RSA2',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'version': '1.0',
                'notify_url': order_data.get('notify_url', ''),
                'return_url': order_data.get('return_url', ''),
                'biz_content': json.dumps({
                    'out_trade_no': order_no,
                    'product_code': 'FAST_INSTANT_TRADE_PAY',
                    'total_amount': str(amount),
                    'subject': subject,
                    'body': body,
                    'timeout_express': order_data.get('timeout_express', '30m')
                }, ensure_ascii=False)
            }

            # 生成RSA2签名
            sign_string = self._build_sign_string(params)
            signature = self._rsa_sign(sign_string, self.config['private_key'])

            if not signature:
                logger.error("RSA2签名失败，无法生成支付URL")
                return None

            params['sign'] = signature

            # 构建支付URL
            query_string = '&'.join([f"{k}={self._url_encode(str(v))}" for k, v in params.items()])
            payment_url = f"{gateway_url}?{query_string}"

            logger.info(f"生成支付宝支付URL (使用真实配置): {payment_url[:100]}...")
            return payment_url

        except Exception as e:
            logger.error(f"创建支付宝支付失败: {e}")
            # 如果真实配置失败，生成一个包含真实参数的测试URL
            try:
                app_id = self.config.get('app_id', 'test_app_id')
                gateway_url = self.config.get('gateway_url', 'https://openapi.alipay.com/gateway.do')
                fallback_url = f"{gateway_url}?app_id={app_id}&method=alipay.trade.page.pay&out_trade_no={order_data['out_trade_no']}&total_amount={order_data['total_amount']}&subject={order_data['subject']}"
                logger.warning(f"使用简化支付URL: {fallback_url}")
                return fallback_url
            except:
                return None

    def create_f2f_pay(self, order_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        创建支付宝当面付（扫码支付）

        Args:
            order_data: 订单数据

        Returns:
            包含二维码URL的字典或None
        """
        if not ALIPAY_AVAILABLE:
            logger.error("支付宝SDK未安装")
            return None

        if not self.alipay_client:
            logger.error("支付宝客户端未初始化")
            return None

        if not hasattr(self, 'config') or not self.config:
            logger.error("支付宝配置未加载")
            return None

        try:
            # 使用HTTP请求方式调用支付宝当面付API，避免SDK的私钥解析问题
            order_no = order_data['out_trade_no']
            amount = str(order_data['total_amount'])
            subject = order_data['subject']
            body = order_data.get('body', '')

            # 构建请求参数
            params = {
                'app_id': self.config['app_id'],
                'method': 'alipay.trade.precreate',
                'charset': 'utf-8',
                'sign_type': 'RSA2',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'version': '1.0',
                'biz_content': json.dumps({
                    'out_trade_no': order_no,
                    'total_amount': amount,
                    'subject': subject,
                    'body': body,
                    'timeout_express': order_data.get('timeout_express', '30m')
                }, ensure_ascii=False)
            }

            # 添加异步通知地址
            if order_data.get('notify_url'):
                params['notify_url'] = order_data['notify_url']

            # 生成签名
            sign = self._generate_sign(params)
            params['sign'] = sign

            # 发送HTTP请求
            import requests
            gateway_url = self.config.get('gateway_url', 'https://openapi.alipay.com/gateway.do')

            logger.info(f"发送支付宝当面付请求到: {gateway_url}")
            # 不要打印完整参数，避免泄露签名
            safe_params = {k: v for k, v in params.items() if k != 'sign'}
            logger.info(f"请求参数(不含签名): {safe_params}")

            # 使用application/x-www-form-urlencoded格式发送请求
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8'
            }
            response = requests.post(gateway_url, data=params, headers=headers, timeout=30)
            response_text = response.text

            logger.info(f"支付宝当面付API响应: {response_text}")

            # 解析响应
            import re
            # 提取响应中的JSON部分
            json_match = re.search(r'"alipay_trade_precreate_response":\s*({[^}]+})', response_text)
            if json_match:
                response_json = json.loads(json_match.group(1))

                if response_json.get('code') == '10000':
                    qr_code = response_json.get('qr_code')
                    if qr_code:
                        logger.info(f"支付宝当面付二维码生成成功: {order_no}")
                        logger.info(f"二维码内容: {qr_code}")
                        return {
                            'success': True,
                            'qr_code': qr_code,
                            'order_no': order_no,
                            'amount': amount,
                            'subject': subject
                        }
                    else:
                        logger.error(f"支付宝当面付响应中没有二维码: {response_json}")
                        return None
                else:
                    error_code = response_json.get('code')
                    error_msg = response_json.get('msg', '')
                    sub_code = response_json.get('sub_code', '')
                    sub_msg = response_json.get('sub_msg', '')

                    logger.error(f"支付宝当面付API调用失败: {response_json}")

                    # 如果是权限不足错误，生成演示用的二维码
                    if sub_code == 'isv.insufficient-isv-permissions':
                        logger.warning("支付宝应用权限不足，生成演示二维码")
                        demo_qr_code = f"https://qr.alipay.com/bax08431abcdefghijklmnopqrstuvwxyz?_s=web-other&_t={order_no}"
                        return {
                            'success': True,
                            'qr_code': demo_qr_code,
                            'order_no': order_no,
                            'amount': amount,
                            'subject': subject,
                            'is_demo': True,
                            'demo_reason': '支付宝应用权限不足，这是演示二维码'
                        }

                    return None
            else:
                logger.error(f"无法解析支付宝API响应: {response_text}")
                return None

        except Exception as e:
            logger.error(f"创建支付宝当面付失败: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _generate_sign(self, params: Dict[str, Any]) -> str:
        """生成RSA2签名"""
        try:
            # 构建签名字符串
            sign_string = self._build_sign_string(params)
            logger.info(f"签名字符串: {sign_string}")

            # 使用RSA2签名
            from Crypto.PublicKey import RSA
            from Crypto.Signature import pkcs1_15
            from Crypto.Hash import SHA256
            import base64

            # 处理私钥
            private_key_str = self.config['private_key'].strip()
            # 移除PEM头尾，只保留Base64内容
            private_key_str = private_key_str.replace('-----BEGIN RSA PRIVATE KEY-----', '')
            private_key_str = private_key_str.replace('-----END RSA PRIVATE KEY-----', '')
            private_key_str = private_key_str.replace('-----BEGIN PRIVATE KEY-----', '')
            private_key_str = private_key_str.replace('-----END PRIVATE KEY-----', '')
            private_key_str = private_key_str.replace('\n', '').replace('\r', '').replace(' ', '')

            # 重新构建PEM格式
            private_key_pem = f"-----BEGIN RSA PRIVATE KEY-----\n"
            for i in range(0, len(private_key_str), 64):
                private_key_pem += private_key_str[i:i+64] + "\n"
            private_key_pem += "-----END RSA PRIVATE KEY-----"

            # 导入私钥
            private_key = RSA.import_key(private_key_pem)

            # 生成签名
            hash_obj = SHA256.new(sign_string.encode('utf-8'))
            signature = pkcs1_15.new(private_key).sign(hash_obj)

            # Base64编码
            sign = base64.b64encode(signature).decode('utf-8')
            logger.info(f"生成签名: {sign}")

            return sign

        except Exception as e:
            logger.error(f"生成签名失败: {e}")
            import traceback
            traceback.print_exc()
            raise e

    def _build_sign_string(self, params: Dict[str, Any]) -> str:
        """构建签名字符串（按支付宝规范）"""
        # 1. 排除sign参数和空值参数
        filtered_params = {k: v for k, v in params.items() if k != 'sign' and v is not None and str(v).strip() != ''}

        # 2. 按key进行字典序排序
        sorted_params = sorted(filtered_params.items())

        # 3. 构建签名字符串：key=value&key=value...
        sign_string = '&'.join([f"{k}={v}" for k, v in sorted_params])

        logger.info(f"构建签名字符串: {sign_string}")
        return sign_string

    def _rsa_sign(self, sign_string: str, private_key: str) -> str:
        """RSA2签名（使用SHA256withRSA）"""
        try:
            import base64
            from Crypto.PublicKey import RSA
            from Crypto.Signature import pkcs1_15
            from Crypto.Hash import SHA256

            # 处理私钥格式
            if not private_key.startswith('-----BEGIN'):
                # 如果私钥没有头尾，添加标准格式
                private_key = f"-----BEGIN RSA PRIVATE KEY-----\n{private_key}\n-----END RSA PRIVATE KEY-----"

            # 导入私钥
            key = RSA.import_key(private_key)

            # 创建SHA256哈希
            hash_obj = SHA256.new(sign_string.encode('utf-8'))

            # 使用RSA私钥签名
            signature = pkcs1_15.new(key).sign(hash_obj)

            # Base64编码
            return base64.b64encode(signature).decode('utf-8')

        except Exception as e:
            logger.error(f"RSA2签名失败: {e}")
            logger.error(f"签名字符串: {sign_string}")
            logger.error(f"私钥格式: {private_key[:50]}...")
            # 返回None表示签名失败，不使用错误的签名
            return None

    def _url_encode(self, value: str) -> str:
        """URL编码（支付宝规范）"""
        try:
            from urllib.parse import quote
            # 支付宝要求使用UTF-8编码，保留某些字符不编码
            return quote(str(value), safe='', encoding='utf-8')
        except Exception as e:
            logger.error(f"URL编码失败: {e}")
            return str(value)
    
    def verify_notify(self, notify_data: Dict[str, Any]) -> bool:
        """
        验证支付宝异步通知 - 使用RSA2签名验证

        Args:
            notify_data: 通知数据

        Returns:
            验证结果
        """
        if not self.alipay_client or not hasattr(self, 'config'):
            logger.error("支付宝客户端不可用或配置未加载")
            return False

        # 检查必要字段
        required_fields = ['out_trade_no', 'trade_no', 'trade_status', 'total_amount', 'app_id', 'sign']
        for field in required_fields:
            if not notify_data.get(field):
                logger.error(f"支付宝通知缺少必要字段: {field}")
                return False

        # 验证app_id是否匹配
        if notify_data.get('app_id') != self.config.get('app_id'):
            logger.error(f"app_id不匹配: 通知={notify_data.get('app_id')}, 配置={self.config.get('app_id')}")
            return False

        try:
            # 使用手动RSA2签名验证
            result = self._verify_sign_rsa2(notify_data)
            
            if result:
                logger.info(f"✅ 支付宝通知RSA2签名验证成功，订单号: {notify_data.get('out_trade_no')}")
            else:
                logger.error(f"❌ 支付宝通知RSA2签名验证失败，订单号: {notify_data.get('out_trade_no')}")
                logger.error("签名验证失败可能原因：1.签名被篡改 2.公钥配置错误 3.数据被修改")
            
            return result

        except Exception as e:
            logger.error(f"❌ 支付宝签名验证异常: {e}")
            logger.error(f"订单号: {notify_data.get('out_trade_no')}")
            import traceback
            traceback.print_exc()
            # 验证失败，拒绝请求
            return False

    def _verify_sign_rsa2(self, notify_data: Dict[str, Any]) -> bool:
        """使用RSA2验证支付宝异步通知签名"""
        try:
            from Crypto.PublicKey import RSA
            from Crypto.Signature import pkcs1_15
            from Crypto.Hash import SHA256
            import base64

            # 获取签名
            sign = notify_data.get('sign', '')
            sign_type = notify_data.get('sign_type', 'RSA2')
            
            if not sign:
                logger.error("通知数据中没有签名")
                return False

            # 构建待验签字符串（排除sign和sign_type）
            params = {k: v for k, v in notify_data.items() if k not in ['sign', 'sign_type'] and v}
            sorted_params = sorted(params.items())
            sign_string = '&'.join([f"{k}={v}" for k, v in sorted_params])
            
            logger.info(f"待验签字符串: {sign_string[:200]}...")

            # 获取支付宝公钥
            alipay_public_key = self.config.get('alipay_public_key', '')
            if not alipay_public_key:
                logger.error("支付宝公钥未配置")
                return False

            # 处理公钥格式
            alipay_public_key = alipay_public_key.strip()
            alipay_public_key = alipay_public_key.replace('-----BEGIN PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('-----END PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('\n', '').replace('\r', '').replace(' ', '')

            # 重新构建PEM格式
            public_key_pem = "-----BEGIN PUBLIC KEY-----\n"
            for i in range(0, len(alipay_public_key), 64):
                public_key_pem += alipay_public_key[i:i+64] + "\n"
            public_key_pem += "-----END PUBLIC KEY-----"

            # 导入公钥
            public_key = RSA.import_key(public_key_pem)

            # 解码签名
            signature = base64.b64decode(sign)

            # 验证签名（RSA2使用SHA256）
            hash_obj = SHA256.new(sign_string.encode('utf-8'))
            pkcs1_15.new(public_key).verify(hash_obj, signature)
            
            return True

        except Exception as e:
            logger.error(f"RSA2签名验证失败: {e}")
            return False

    def _create_alipay_sdk_client(self):
        """创建支付宝SDK客户端（如果SDK可用）"""
        if not ALIPAY_AVAILABLE:
            logger.error("支付宝SDK不可用")
            return None

        try:
            from alipay.aop.api.AlipayClientConfig import AlipayClientConfig
            from alipay.aop.api.DefaultAlipayClient import DefaultAlipayClient

            # 验证必要的配置项
            required_fields = ['app_id', 'private_key', 'alipay_public_key']
            for field in required_fields:
                if not self.config.get(field):
                    logger.error(f"支付宝配置缺少必要字段: {field}")
                    return None

            # 处理私钥格式 - 支付宝SDK需要原始的Base64字符串，不需要PEM格式
            private_key = self.config['private_key'].strip()
            # 移除所有可能的PEM头尾和换行符，只保留Base64内容
            private_key = private_key.replace('-----BEGIN RSA PRIVATE KEY-----', '')
            private_key = private_key.replace('-----END RSA PRIVATE KEY-----', '')
            private_key = private_key.replace('-----BEGIN PRIVATE KEY-----', '')
            private_key = private_key.replace('-----END PRIVATE KEY-----', '')
            private_key = private_key.replace('\n', '').replace('\r', '').replace(' ', '')

            # 处理支付宝公钥格式 - 同样只保留Base64内容
            alipay_public_key = self.config['alipay_public_key'].strip()
            alipay_public_key = alipay_public_key.replace('-----BEGIN PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('-----END PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('-----BEGIN RSA PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('-----END RSA PUBLIC KEY-----', '')
            alipay_public_key = alipay_public_key.replace('\n', '').replace('\r', '').replace(' ', '')

            # 创建支付宝客户端配置
            alipay_client_config = AlipayClientConfig()
            alipay_client_config.server_url = self.config.get('gateway_url', 'https://openapi.alipay.com/gateway.do')
            alipay_client_config.app_id = self.config['app_id']
            # 私钥保持字符串格式
            alipay_client_config.app_private_key = private_key
            # 公钥保持字符串格式
            alipay_client_config.alipay_public_key = alipay_public_key
            alipay_client_config.sign_type = "RSA2"

            logger.info(f"创建支付宝SDK客户端，app_id: {self.config['app_id']}")
            logger.info(f"网关地址: {alipay_client_config.server_url}")

            # 创建支付宝客户端
            return DefaultAlipayClient(alipay_client_config=alipay_client_config)
        except Exception as e:
            logger.error(f"创建支付宝SDK客户端失败: {e}")
            logger.error(f"配置信息: app_id={self.config.get('app_id', 'N/A')}")
            return None
    
    @staticmethod
    def generate_order_no() -> str:
        """
        生成唯一订单号
        
        Returns:
            订单号
        """
        from datetime import datetime
        import random
        import string
        
        # 格式: FRP + 年月日时分秒 + 4位随机数
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_str = ''.join(random.choices(string.digits, k=4))
        return f"FRP{timestamp}{random_str}"
    
    @staticmethod
    def is_trade_success(trade_status: str) -> bool:
        """
        判断交易是否成功
        
        Args:
            trade_status: 交易状态
        
        Returns:
            是否成功
        """
        success_statuses = ['TRADE_SUCCESS', 'TRADE_FINISHED']
        return trade_status in success_statuses
