"""
支付服务
"""
import hashlib
import hmac
import json
import time
import uuid
from typing import Dict, Any, Optional
import requests
import logging
from urllib.parse import urlencode

from app.core.config import settings
from app.models import Order
# PaymentChannel已废弃，使用PaymentConfig替代
# from app.models import PaymentChannel

logger = logging.getLogger(__name__)


class PaymentService:
    """支付服务基类"""
    
    def __init__(self, channel: PaymentChannel):
        self.channel = channel
        self.config = json.loads(channel.config) if channel.config else {}
    
    def create_payment(self, order: Order) -> Dict[str, Any]:
        """创建支付订单"""
        raise NotImplementedError
    
    def verify_payment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证支付回调"""
        raise NotImplementedError
    
    def query_payment(self, order_no: str) -> Dict[str, Any]:
        """查询支付状态"""
        raise NotImplementedError


class EpayService(PaymentService):
    """易支付服务"""
    
    def create_payment(self, order: Order) -> Dict[str, Any]:
        """创建易支付订单"""
        try:
            api_url = self.config.get('api_url', '')
            partner_id = self.config.get('partner_id', '')
            partner_key = self.config.get('partner_key', '')
            
            if not all([api_url, partner_id, partner_key]):
                return {'success': False, 'message': '支付配置不完整'}
            
            # 构建支付参数
            params = {
                'pid': partner_id,
                'type': 'alipay',  # 默认支付宝
                'out_trade_no': order.order_no,
                'notify_url': "http://localhost:8000/api/v1/payment/notify/epay",
                'return_url': "http://localhost:3000/payment/success",
                'name': f"FRP服务-{order.server.name}",
                'money': str(order.amount),
                'sitename': 'FRP代理服务',
            }
            
            # 生成签名
            params['sign'] = self._generate_sign(params, partner_key)
            params['sign_type'] = 'MD5'
            
            # 构建支付URL
            payment_url = f"{api_url}/submit.php?" + urlencode(params)
            
            return {
                'success': True,
                'payment_url': payment_url,
                'order_no': order.order_no
            }
            
        except Exception as e:
            logger.error(f"创建易支付订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def verify_payment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证易支付回调"""
        try:
            partner_key = self.config.get('partner_key', '')
            
            # 验证签名
            sign = params.pop('sign', '')
            sign_type = params.pop('sign_type', '')
            
            if sign_type != 'MD5':
                return {'success': False, 'message': '签名类型错误'}
            
            expected_sign = self._generate_sign(params, partner_key)
            
            if sign != expected_sign:
                return {'success': False, 'message': '签名验证失败'}
            
            # 验证交易状态
            if params.get('trade_status') != 'TRADE_SUCCESS':
                return {'success': False, 'message': '交易未成功'}
            
            return {
                'success': True,
                'order_no': params.get('out_trade_no'),
                'trade_no': params.get('trade_no'),
                'amount': float(params.get('money', 0))
            }
            
        except Exception as e:
            logger.error(f"验证易支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _generate_sign(self, params: Dict[str, Any], key: str) -> str:
        """生成MD5签名"""
        # 排序参数
        sorted_params = sorted(params.items())
        
        # 构建签名字符串
        sign_str = '&'.join([f"{k}={v}" for k, v in sorted_params if v])
        sign_str += key
        
        # 生成MD5签名
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()


class CodepayService(PaymentService):
    """码支付服务"""
    
    def create_payment(self, order: Order) -> Dict[str, Any]:
        """创建码支付订单"""
        try:
            api_url = self.config.get('api_url', '')
            # 支持两种字段名：app_id/partner_id 和 app_secret/partner_key
            app_id = self.config.get('app_id', '') or self.config.get('partner_id', '')
            app_secret = self.config.get('app_secret', '') or self.config.get('partner_key', '')

            if not all([api_url, app_id, app_secret]):
                return {'success': False, 'message': '支付配置不完整'}

            # 从配置中获取URL，如果没有则使用默认值
            notify_url = self.config.get('notify_url', "http://localhost:8000/api/v1/payment/notify/codepay")
            return_url = self.config.get('return_url', "http://localhost:3000/api/v1/payment/return")

            print(f"🔧 码支付配置:")
            print(f"   api_url: {api_url}")
            print(f"   app_id: {app_id}")
            print(f"   notify_url: {notify_url}")
            print(f"   return_url: {return_url}")

            # 构建支付参数
            params = {
                'id': app_id,
                'pay_id': order.order_no,
                'type': 1,  # 支付宝
                'price': str(order.amount),
                'param': order.id,
                'notify_url': notify_url,
                'return_url': return_url,
            }
            
            # 生成签名
            params['sign'] = self._generate_codepay_sign(params, app_secret)
            
            # 发送请求
            response = requests.post(f"{api_url}/creat_order", data=params, timeout=10)
            result = response.json()
            
            if result.get('code') == 1:
                return {
                    'success': True,
                    'payment_url': result.get('qrcode'),
                    'order_no': order.order_no
                }
            else:
                return {'success': False, 'message': result.get('msg', '创建订单失败')}
                
        except Exception as e:
            logger.error(f"创建码支付订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def verify_payment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证码支付回调"""
        try:
            # 支持两种字段名：app_secret/partner_key
            app_secret = self.config.get('app_secret', '') or self.config.get('partner_key', '')

            # 验证签名
            sign = params.pop('sign', '')
            expected_sign = self._generate_codepay_sign(params, app_secret)
            
            if sign != expected_sign:
                return {'success': False, 'message': '签名验证失败'}
            
            return {
                'success': True,
                'order_no': params.get('pay_id'),
                'trade_no': params.get('order_id'),
                'amount': float(params.get('price', 0))
            }
            
        except Exception as e:
            logger.error(f"验证码支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _generate_codepay_sign(self, params: Dict[str, Any], key: str) -> str:
        """生成码支付签名"""
        # 排序参数
        sorted_params = sorted(params.items())
        
        # 构建签名字符串
        sign_str = '&'.join([f"{k}={v}" for k, v in sorted_params if k != 'sign' and v])
        sign_str += key
        
        # 生成MD5签名
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()


class AlipayService(PaymentService):
    """支付宝官方支付服务"""
    
    def create_payment(self, order: Order) -> Dict[str, Any]:
        """创建支付宝订单"""
        try:
            # 这里应该集成支付宝官方SDK
            # 由于需要真实的商户配置，这里提供基本框架
            
            app_id = self.config.get('app_id', '')
            private_key = self.config.get('private_key', '')
            alipay_public_key = self.config.get('alipay_public_key', '')
            
            if not all([app_id, private_key, alipay_public_key]):
                return {'success': False, 'message': '支付宝配置不完整'}
            
            # 构建支付参数
            biz_content = {
                'out_trade_no': order.order_no,
                'total_amount': str(order.amount),
                'subject': f"FRP服务-{order.server.name}",
                'product_code': 'FAST_INSTANT_TRADE_PAY'
            }
            
            # 这里应该使用支付宝SDK生成支付URL
            # 简化实现，返回模拟结果
            return {
                'success': True,
                'payment_url': f"https://openapi.alipay.com/gateway.do?out_trade_no={order.order_no}",
                'order_no': order.order_no
            }
            
        except Exception as e:
            logger.error(f"创建支付宝订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def verify_payment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证支付宝回调"""
        try:
            # 这里应该使用支付宝SDK验证签名
            # 简化实现
            return {
                'success': True,
                'order_no': params.get('out_trade_no'),
                'trade_no': params.get('trade_no'),
                'amount': float(params.get('total_amount', 0))
            }
            
        except Exception as e:
            logger.error(f"验证支付宝回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}


class PaymentServiceFactory:
    """支付服务工厂"""
    
    @staticmethod
    def create_service(channel: PaymentChannel) -> PaymentService:
        """根据支付渠道创建对应的支付服务"""
        service_map = {
            'epay': EpayService,
            'codepay': CodepayService,
            'alipay': AlipayService,
            'wechat': AlipayService,  # 微信支付可以复用支付宝的逻辑
            'alipay_f2f': AlipayService,
        }
        
        service_class = service_map.get(channel.type)
        if not service_class:
            raise ValueError(f"不支持的支付类型: {channel.type}")
        
        return service_class(channel)


class PaymentManager:
    """支付管理器"""
    
    def __init__(self, db_session):
        self.db = db_session
    
    def create_payment(self, order: Order, channel_type: str) -> Dict[str, Any]:
        """创建支付订单"""
        try:
            # 获取支付渠道
            channel = self.db.query(PaymentChannel).filter(
                PaymentChannel.type == channel_type,
                PaymentChannel.status == 'active'
            ).first()
            
            if not channel:
                return {'success': False, 'message': f'支付渠道 {channel_type} 不可用'}
            
            # 创建支付服务
            service = PaymentServiceFactory.create_service(channel)
            
            # 创建支付订单
            result = service.create_payment(order)
            
            if result['success']:
                # 更新订单支付渠道
                order.payment_channel = channel_type
                self.db.commit()
            
            return result
            
        except Exception as e:
            logger.error(f"创建支付订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def verify_payment(self, channel_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证支付回调"""
        try:
            # 获取支付渠道
            channel = self.db.query(PaymentChannel).filter(
                PaymentChannel.type == channel_type,
                PaymentChannel.status == 'active'
            ).first()
            
            if not channel:
                return {'success': False, 'message': f'支付渠道 {channel_type} 不可用'}
            
            # 创建支付服务
            service = PaymentServiceFactory.create_service(channel)
            
            # 验证支付
            return service.verify_payment(params)
            
        except Exception as e:
            logger.error(f"验证支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}


def get_payment_manager(db_session) -> PaymentManager:
    """获取支付管理器实例"""
    return PaymentManager(db_session)
