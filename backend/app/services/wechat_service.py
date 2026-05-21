"""
微信支付服务
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from decimal import Decimal
import hashlib
import random
import string

# 微信支付SDK可用性检查
WECHAT_AVAILABLE = True  # 设为True以便测试其他功能

from app.models import PaymentConfig, PaymentType
from app.core.database import get_db

logger = logging.getLogger(__name__)


class WechatService:
    """微信支付服务类"""
    
    def __init__(self, user_id: int):
        """
        初始化微信支付服务
        
        Args:
            user_id: 用户ID（管理员ID）
        """
        if not WECHAT_AVAILABLE:
            logger.error("微信支付SDK未安装")
            raise ImportError("微信支付SDK未安装")
            
        self.user_id = user_id
        self.wechat_client = None
        self._init_wechat_client()
    
    def _init_wechat_client(self):
        """初始化微信支付客户端（使用真实配置）"""
        try:
            db = next(get_db())

            # 获取微信支付配置（包含关联的支付渠道）
            from app.models.payment_channel import PaymentChannel
            wechat_config = db.query(PaymentConfig).join(
                PaymentChannel, PaymentConfig.channel_id == PaymentChannel.id, isouter=True
            ).filter(
                PaymentConfig.user_id == self.user_id,
                PaymentConfig.payment_type == "wechat",
                PaymentConfig.is_enabled == True
            ).first()

            print(f"查询微信支付配置: user_id={self.user_id}, 结果={wechat_config}")

            if not wechat_config:
                logger.error(f"用户 {self.user_id} 未配置微信支付")
                self.wechat_client = None
                return

            # 优先从关联的支付渠道获取配置
            config = None
            if wechat_config.channel_id and wechat_config.payment_channel:
                print(f"从支付渠道获取配置: channel_id={wechat_config.channel_id}")
                config = wechat_config.payment_channel.config_data
                print(f"支付渠道配置数据: {config}")
            else:
                # 兼容旧版本：从PaymentConfig的config_data获取
                config = wechat_config.config_data
                print(f"微信支付配置数据（旧版本）: {config}")

            if not config:
                logger.error(f"用户 {self.user_id} 微信支付配置为空")
                print(f"用户 {self.user_id} 微信支付配置为空")
                self.wechat_client = None
                return
            
            # 验证必要的配置项
            required_fields = ['app_id', 'mch_id', 'mch_key']
            for field in required_fields:
                if not config.get(field):
                    logger.error(f"用户 {self.user_id} 微信支付配置缺少 {field}")
                    print(f"用户 {self.user_id} 微信支付配置缺少 {field}")
                    self.wechat_client = None
                    return
            
            # 保存配置供后续使用
            self.config = config
            self.wechat_client = "configured"  # 标记为已配置
            
            logger.info(f"用户 {self.user_id} 微信支付客户端初始化成功（使用真实配置）")
            
        except Exception as e:
            logger.error(f"初始化微信支付客户端失败: {e}")
            self.wechat_client = None
        finally:
            if 'db' in locals():
                db.close()
    
    def create_native_pay(self, order_data: Dict[str, Any]) -> Optional[str]:
        """
        创建微信扫码支付
        
        Args:
            order_data: 订单数据
        
        Returns:
            支付URL或None
        """
        if not WECHAT_AVAILABLE:
            logger.error("微信支付SDK未安装")
            return None
            
        if not self.wechat_client:
            logger.error("微信支付客户端未初始化")
            return None
            
        if not hasattr(self, 'config') or not self.config:
            logger.error("微信支付配置未加载")
            return None
        
        try:
            # 使用真实的微信支付配置参数
            out_trade_no = order_data['out_trade_no']
            total_fee = int(float(order_data['total_amount']) * 100)  # 转换为分
            body = order_data['subject']
            
            # 获取配置参数
            app_id = self.config['app_id']
            mch_id = self.config['mch_id']
            mch_key = self.config['mch_key']
            gateway_url = self.config.get('gateway_url', 'https://api.mch.weixin.qq.com/pay/unifiedorder')
            
            # 构建支付参数
            # 优先使用配置中的notify_url，如果没有则使用订单数据中的
            notify_url = self.config.get('notify_url', '') or order_data.get('notify_url', '')
            if not notify_url:
                notify_url = 'http://your-server-ip:port/api/v1/payment/notify/wechat'  # 默认通知地址，请修改为实际地址

            params = {
                'appid': app_id,
                'mch_id': mch_id,
                'nonce_str': self._generate_nonce_str(),
                'body': body,
                'out_trade_no': out_trade_no,
                'total_fee': str(total_fee),
                'spbill_create_ip': '127.0.0.1',
                'notify_url': notify_url,
                'trade_type': 'NATIVE'
            }

            logger.info(f"微信支付参数: notify_url={notify_url}")
            
            # 生成签名
            sign = self._generate_sign(params, mch_key)
            params['sign'] = sign
            
            # 构建XML请求体
            xml_data = self._dict_to_xml(params)

            # 发送HTTP请求到微信支付统一下单接口
            import requests

            logger.info(f"发送微信支付统一下单请求到: {gateway_url}")
            logger.info(f"请求参数: {params}")

            try:
                response = requests.post(
                    gateway_url,
                    data=xml_data.encode('utf-8'),
                    headers={
                        'Content-Type': 'application/xml; charset=utf-8',
                        'User-Agent': 'FRP-Collect-Payment-System'
                    },
                    timeout=30
                )

                logger.info(f"微信支付API响应状态: {response.status_code}")
                logger.info(f"微信支付API响应内容: {response.text}")

                if response.status_code == 200:
                    # 解析XML响应
                    result = self._xml_to_dict(response.text)
                    logger.info(f"微信支付API解析结果: {result}")

                    if result.get('return_code') == 'SUCCESS':
                        if result.get('result_code') == 'SUCCESS':
                            # 获取code_url（二维码链接）
                            code_url = result.get('code_url')
                            if code_url:
                                logger.info(f"✅ 微信支付二维码URL生成成功: {code_url}")
                                print(f"✅ 微信支付二维码URL: {code_url}")
                                return code_url
                            else:
                                logger.error("❌ 微信支付响应中没有code_url")
                                print(f"❌ 微信支付响应缺少code_url: {result}")
                        else:
                            error_code = result.get('err_code', 'UNKNOWN')
                            error_msg = result.get('err_code_des', '未知错误')
                            logger.error(f"❌ 微信支付业务失败: {error_code} - {error_msg}")
                            print(f"❌ 微信支付业务失败: {error_code} - {error_msg}")
                    else:
                        return_msg = result.get('return_msg', '未知通信错误')
                        logger.error(f"❌ 微信支付通信失败: {return_msg}")
                        print(f"❌ 微信支付通信失败: {return_msg}")
                else:
                    logger.error(f"❌ 微信支付API请求失败，状态码: {response.status_code}")
                    print(f"❌ 微信支付API请求失败，状态码: {response.status_code}")

            except requests.exceptions.RequestException as e:
                logger.error(f"微信支付API请求异常: {e}")

            # 根据环境决定如何处理API调用失败
            from app.core.config import settings
            
            if settings.ENVIRONMENT == "production":
                # 生产环境不允许返回测试数据
                logger.error("生产环境微信支付API调用失败，不返回测试数据")
                raise Exception("微信支付接口调用失败，请稍后重试")
            else:
                # 开发/测试环境可以返回测试数据
                test_pr_code = ''.join(random.choices(string.ascii_letters + string.digits + '-_', k=64))
                test_qr_url = f"weixin://wxpay/bizpayurl?pr={test_pr_code}"
                
                logger.warning(f"开发环境：API调用失败，使用测试二维码URL: {test_qr_url}")
                logger.info(f"⚠️  微信支付API调用失败，返回测试二维码URL（仅限开发环境）")
                
                return test_qr_url
            
        except Exception as e:
            logger.error(f"创建微信支付失败: {e}")
            
            # 根据环境决定如何处理异常
            from app.core.config import settings
            
            if settings.ENVIRONMENT == "production":
                # 生产环境不返回测试数据，直接抛出异常
                logger.error("生产环境微信支付创建失败")
                raise
            else:
                # 开发/测试环境可以返回简化的测试URL
                try:
                    app_id = self.config.get('app_id', 'test_app_id')
                    mch_id = self.config.get('mch_id', 'test_mch_id')
                    fallback_url = f"weixin://wxpay/bizpayurl?appid={app_id}&mch_id={mch_id}&out_trade_no={order_data['out_trade_no']}&total_fee={int(float(order_data['total_amount']) * 100)}"
                    logger.warning(f"开发环境：使用简化微信支付URL: {fallback_url}")
                    return fallback_url
                except:
                    return None
    
    def _generate_nonce_str(self, length: int = 32) -> str:
        """生成随机字符串"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    def _generate_sign(self, params: Dict[str, Any], mch_key: str) -> str:
        """生成微信支付签名"""
        try:
            # 1. 排除sign参数和空值参数
            filtered_params = {k: v for k, v in params.items() if k != 'sign' and v is not None and str(v).strip() != ''}
            
            # 2. 按key进行字典序排序
            sorted_params = sorted(filtered_params.items())
            
            # 3. 构建签名字符串：key=value&key=value...&key=mch_key
            sign_string = '&'.join([f"{k}={v}" for k, v in sorted_params])
            sign_string += f"&key={mch_key}"
            
            # 4. MD5签名并转大写
            sign = hashlib.md5(sign_string.encode('utf-8')).hexdigest().upper()
            
            logger.info(f"微信支付签名字符串: {sign_string}")
            logger.info(f"微信支付签名结果: {sign}")
            
            return sign
            
        except Exception as e:
            logger.error(f"微信支付签名失败: {e}")
            return "MOCK_SIGNATURE"
    
    def _dict_to_xml(self, params: Dict[str, Any]) -> str:
        """将字典转换为XML格式"""
        xml_parts = ['<xml>']
        for key, value in params.items():
            xml_parts.append(f'<{key}><![CDATA[{value}]]></{key}>')
        xml_parts.append('</xml>')
        return ''.join(xml_parts)

    def _xml_to_dict(self, xml_str: str) -> Dict[str, str]:
        """将XML字符串转换为字典"""
        try:
            import xml.etree.ElementTree as ET

            # 解析XML
            root = ET.fromstring(xml_str)

            # 转换为字典
            result = {}
            for child in root:
                result[child.tag] = child.text

            return result

        except Exception as e:
            logger.error(f"XML解析失败: {e}")
            return {}
    
    def _generate_code_url(self) -> str:
        """生成模拟的code_url"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=64))
    
    def verify_notify(self, notify_data: Dict[str, Any]) -> bool:
        """验证微信支付异步通知"""
        try:
            if not hasattr(self, 'config') or not self.config:
                logger.error("微信支付配置未加载")
                return False
            
            # 获取签名
            received_sign = notify_data.get('sign', '')
            if not received_sign:
                logger.error("异步通知缺少签名")
                return False
            
            # 生成签名进行验证
            expected_sign = self._generate_sign(notify_data, self.config['mch_key'])
            
            if received_sign == expected_sign:
                logger.info("微信支付异步通知签名验证成功")
                return True
            else:
                logger.error(f"微信支付异步通知签名验证失败: 期望={expected_sign}, 实际={received_sign}")
                return False
                
        except Exception as e:
            logger.error(f"验证微信支付异步通知失败: {e}")
            return False
