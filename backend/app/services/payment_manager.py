"""
新的支付管理器 - 使用PaymentConfig
"""
import json
import hashlib
import requests
import logging
from typing import Dict, Any

from app.core.config import settings
from app.models import PaymentConfig, Order

logger = logging.getLogger(__name__)


class PaymentManager:
    """支付管理器 - 使用PaymentConfig"""
    
    def __init__(self, db_session):
        self.db = db_session
    
    def create_payment(self, order: Order, channel_type: str) -> Dict[str, Any]:
        """创建支付订单"""
        try:
            # 获取管理员ID（普通用户使用其管理员的支付配置）
            admin_id = 2  # 默认管理员ID，实际应该从用户关系中获取

            # 从订单中获取真正的支付类型
            order_payment_method = getattr(order, 'payment_method', 'alipay')
            print(f"🔍 订单支付方式: {order_payment_method}, 渠道类型: {channel_type}")

            # 获取支付配置（包含关联的支付渠道）- 使用订单中的支付方式作为payment_type
            from app.models.payment_channel import PaymentChannel
            config = self.db.query(PaymentConfig).join(
                PaymentChannel, PaymentConfig.channel_id == PaymentChannel.id, isouter=True
            ).filter(
                PaymentConfig.user_id == admin_id,
                PaymentConfig.payment_type == order_payment_method,
                PaymentConfig.channel_type == channel_type,
                PaymentConfig.is_enabled == True
            ).first()

            print(f"🔍 查询支付配置: user_id={admin_id}, payment_type={order_payment_method}, channel_type={channel_type}")
            print(f"🔍 查询结果: {config}")

            if not config:
                return {'success': False, 'message': f'支付配置 {channel_type} 不可用或未启用'}

            # 根据渠道类型创建支付订单
            if channel_type == 'codepay':
                return self._create_codepay_order(order, config)
            elif channel_type == 'epay':
                return self._create_epay_order(order, config)
            else:
                return {'success': False, 'message': f'不支持的支付渠道: {channel_type}'}

        except Exception as e:
            logger.error(f"创建支付订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def verify_payment(self, channel_type: str, params: Dict[str, Any], payment_type: str = None) -> Dict[str, Any]:
        """验证支付回调"""
        try:
            # 获取管理员ID
            admin_id = 2  # 默认管理员ID

            # 如果没有指定支付类型，尝试从订单号查询
            if not payment_type:
                order_no = params.get('out_trade_no')
                if order_no:
                    from app.models.order import Order
                    order = self.db.query(Order).filter(Order.order_no == order_no).first()
                    if order:
                        payment_type = order.payment_method

                # 如果还是没有，使用默认值
                if not payment_type:
                    payment_type = 'alipay'

            print(f"🔍 验证支付回调: payment_type={payment_type}, channel_type={channel_type}")

            # 获取支付配置
            config = self.db.query(PaymentConfig).filter(
                PaymentConfig.user_id == admin_id,
                PaymentConfig.payment_type == payment_type,
                PaymentConfig.channel_type == channel_type,
                PaymentConfig.is_enabled == True
            ).first()

            if not config:
                return {'success': False, 'message': f'支付配置 {channel_type} 不可用'}

            # 根据渠道类型验证支付
            if channel_type == 'codepay':
                return self._verify_codepay_payment(params, config)
            elif channel_type == 'epay':
                return self._verify_epay_payment(params, config)
            else:
                return {'success': False, 'message': f'不支持的支付渠道: {channel_type}'}

        except Exception as e:
            logger.error(f"验证支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _create_codepay_order(self, order: Order, config: PaymentConfig) -> Dict[str, Any]:
        """创建码支付订单 - 根据官方文档实现"""
        try:
            # 优先从关联的支付渠道获取配置
            config_data = None
            if config.channel_id and config.payment_channel:
                print(f"🔧 从支付渠道获取配置: channel_id={config.channel_id}")
                config_data = config.payment_channel.config_data
                print(f"🔧 支付渠道配置数据: {config_data}")
            else:
                # 兼容旧版本：从PaymentConfig的config_data获取
                config_data = config.config_data
                print(f"🔧 支付配置数据（旧版本）: {config_data}")

            if not config_data:
                config_data = {}

            print(f"🔧 最终使用的配置数据: {config_data}")

            api_url = config_data.get('api_url', '').rstrip('/')
            # 支持两种字段名：app_id/partner_id 和 app_secret/partner_key
            pid = config_data.get('app_id', '') or config_data.get('partner_id', '')
            key = config_data.get('app_secret', '') or config_data.get('partner_key', '')

            print(f"🔧 配置检查:")
            print(f"   api_url: '{api_url}' (长度: {len(api_url)})")
            print(f"   pid: '{pid}' (长度: {len(pid)})")
            print(f"   key: '{key}' (长度: {len(key)})")

            if not all([api_url, pid, key]):
                missing_fields = []
                if not api_url:
                    missing_fields.append('api_url')
                if not pid:
                    missing_fields.append('app_id/partner_id')
                if not key:
                    missing_fields.append('app_secret/partner_key')

                return {'success': False, 'message': f'码支付配置不完整，缺少字段: {", ".join(missing_fields)}'}

            # 从配置中获取URL，如果没有则使用默认值
            notify_url = config_data.get('notify_url', "http://localhost:8000/api/v1/payment/notify/codepay")
            return_url = config_data.get('return_url', "http://localhost:3000/packages")

            # 根据支付方式映射码支付的type参数
            payment_type_map = {
                'alipay': 'alipay',    # 支付宝
                'wechat': 'wxpay',     # 微信支付
                'qqpay': 'qqpay',      # QQ钱包
                'qq': 'qqpay'          # QQ钱包（别名）
            }

            # 从订单中获取支付方式，这是用户真正选择的支付方式
            order_payment_method = getattr(order, 'payment_method', 'alipay')
            config_payment_type = config.payment_type if config else order_payment_method

            # 获取码支付的type参数 - 优先使用订单中的支付方式
            codepay_type = payment_type_map.get(order_payment_method, 'alipay')

            print(f"🔧 码支付配置:")
            print(f"   api_url: {api_url}")
            print(f"   pid: {pid}")
            print(f"   order_payment_method: {order_payment_method} (用户选择)")
            print(f"   config_payment_type: {config_payment_type} (配置类型)")
            print(f"   codepay_type: {codepay_type} (最终映射)")
            print(f"   notify_url: {notify_url}")
            print(f"   return_url: {return_url}")

            # 根据官方文档构建支付参数
            params = {
                'pid': pid,
                'type': codepay_type,  # 根据支付方式动态设置
                'out_trade_no': order.order_no,
                'notify_url': notify_url,
                'return_url': return_url,
                'name': f"FRP服务-{getattr(order, 'package_name', '套餐')}",
                'money': str(order.final_amount),
                'sitename': 'FRP代理服务',
            }

            # 根据官方文档生成签名
            params['sign'] = self._generate_codepay_sign_official(params, key)
            params['sign_type'] = 'MD5'
            
            # 根据官方文档，码支付使用GET方式构建支付URL
            print(f"🌐 构建码支付URL: {api_url}/submit.php")
            print(f"📋 请求参数: {params}")

            # 构建支付URL（GET方式）
            from urllib.parse import urlencode
            payment_url = f"{api_url}/submit.php?" + urlencode(params)

            print(f"✅ 码支付URL构建成功: {payment_url}")

            return {
                'success': True,
                'payment_url': payment_url,
                'order_no': order.order_no
            }

        except requests.exceptions.Timeout:
            logger.error("码支付API请求超时")
            return {'success': False, 'message': '码支付API请求超时'}
        except requests.exceptions.ConnectionError:
            logger.error("无法连接到码支付API")
            return {'success': False, 'message': '无法连接到码支付API'}
        except Exception as e:
            logger.error(f"创建码支付订单失败: {str(e)}")
            return {'success': False, 'message': f'系统错误: {str(e)}'}
    
    def _create_epay_order(self, order: Order, config: PaymentConfig) -> Dict[str, Any]:
        """创建易支付订单"""
        try:
            config_data = config.config_data or {}
            
            api_url = config_data.get('api_url', '')
            partner_id = config_data.get('partner_id', '')
            partner_key = config_data.get('partner_key', '')
            
            if not all([api_url, partner_id, partner_key]):
                return {'success': False, 'message': '易支付配置不完整'}

            # 从配置中获取URL，如果没有则使用默认值
            notify_url = config_data.get('notify_url', "http://localhost:8000/api/v1/payment/notify/epay")
            return_url = config_data.get('return_url', "http://localhost:3000/packages")

            # 根据支付方式映射易支付的type参数
            payment_type_map = {
                'alipay': 'alipay',    # 支付宝
                'wechat': 'wxpay',     # 微信支付
                'qqpay': 'qqpay',      # QQ钱包
                'qq': 'qqpay'          # QQ钱包（别名）
            }

            # 从订单中获取支付方式，这是用户真正选择的支付方式
            order_payment_method = getattr(order, 'payment_method', 'alipay')
            config_payment_type = config.payment_type if config else order_payment_method

            # 获取易支付的type参数 - 优先使用订单中的支付方式
            epay_type = payment_type_map.get(order_payment_method, 'alipay')

            print(f"🔧 易支付配置:")
            print(f"   api_url: {api_url}")
            print(f"   partner_id: {partner_id}")
            print(f"   order_payment_method: {order_payment_method} (用户选择)")
            print(f"   config_payment_type: {config_payment_type} (配置类型)")
            print(f"   epay_type: {epay_type} (最终映射)")
            print(f"   notify_url: {notify_url}")
            print(f"   return_url: {return_url}")

            # 构建支付参数
            params = {
                'pid': partner_id,
                'type': epay_type,  # 根据支付方式动态设置
                'out_trade_no': order.order_no,
                'notify_url': notify_url,
                'return_url': return_url,
                'name': f"FRP服务-{getattr(order, 'package_name', '套餐')}",
                'money': str(order.final_amount),
                'sitename': 'FRP代理服务',
            }
            
            # 生成签名
            params['sign'] = self._generate_md5_sign(params, partner_key)
            params['sign_type'] = 'MD5'
            
            # 构建支付URL
            from urllib.parse import urlencode
            payment_url = f"{api_url}/submit.php?" + urlencode(params)
            
            return {
                'success': True,
                'payment_url': payment_url,
                'order_no': order.order_no
            }
            
        except Exception as e:
            logger.error(f"创建易支付订单失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _verify_codepay_payment(self, params: Dict[str, Any], config: PaymentConfig) -> Dict[str, Any]:
        """验证码支付回调 - 根据官方文档实现"""
        try:
            config_data = config.config_data or {}
            # 支持两种字段名：app_secret/partner_key
            key = config_data.get('app_secret', '') or config_data.get('partner_key', '')

            # 根据官方文档，回调参数包括：
            # pid, trade_no, out_trade_no, type, name, money, trade_status, sign, sign_type

            # 验证签名
            sign = params.get('sign', '')

            # 根据官方文档的回调签名算法：
            # MD5(money={支付金额}&name=测试商品&out_trade_no={商户订单号}&pid={商户ID}&trade_no={支付平台订单号}&trade_status=TRADE_SUCCESS&type={支付方式}{商户密匙})
            sign_str = (
                f"money={params.get('money', '')}&"
                f"name={params.get('name', '')}&"
                f"out_trade_no={params.get('out_trade_no', '')}&"
                f"pid={params.get('pid', '')}&"
                f"trade_no={params.get('trade_no', '')}&"
                f"trade_status={params.get('trade_status', '')}&"
                f"type={params.get('type', '')}"
                f"{key}"
            )

            expected_sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()

            print(f"🔐 码支付回调签名验证:")
            print(f"   签名字符串: {sign_str}")
            print(f"   接收签名: {sign}")
            print(f"   期望签名: {expected_sign}")

            if sign != expected_sign:
                return {'success': False, 'message': '签名验证失败'}

            # 检查支付状态
            if params.get('trade_status') != 'TRADE_SUCCESS':
                return {'success': False, 'message': f"支付状态异常: {params.get('trade_status')}"}

            return {
                'success': True,
                'order_no': params.get('out_trade_no'),
                'trade_no': params.get('trade_no'),
                'amount': float(params.get('money', 0))
            }

        except Exception as e:
            logger.error(f"验证码支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _verify_epay_payment(self, params: Dict[str, Any], config: PaymentConfig) -> Dict[str, Any]:
        """验证易支付回调"""
        try:
            config_data = config.config_data or {}
            partner_key = config_data.get('partner_key', '')
            
            # 验证签名
            sign = params.pop('sign', '')
            expected_sign = self._generate_md5_sign(params, partner_key)
            
            if sign != expected_sign:
                return {'success': False, 'message': '签名验证失败'}
            
            return {
                'success': True,
                'order_no': params.get('out_trade_no'),
                'trade_no': params.get('trade_no'),
                'amount': float(params.get('money', 0))
            }
            
        except Exception as e:
            logger.error(f"验证易支付回调失败: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _generate_codepay_sign_official(self, params: Dict[str, Any], key: str) -> str:
        """根据官方文档生成码支付签名"""
        # 根据官方文档的签名算法：
        # MD5(money={商品金额}&name={商品名称}&notify_url={异步通知地址}&out_trade_no={商户订单号}&pid={商户ID}&return_url={同步通知地址}&sitename={站点名称}&type={支付方式}{商户密匙})

        sign_str = (
            f"money={params.get('money', '')}&"
            f"name={params.get('name', '')}&"
            f"notify_url={params.get('notify_url', '')}&"
            f"out_trade_no={params.get('out_trade_no', '')}&"
            f"pid={params.get('pid', '')}&"
            f"return_url={params.get('return_url', '')}&"
            f"sitename={params.get('sitename', '')}&"
            f"type={params.get('type', '')}"
            f"{key}"
        )

        print(f"🔐 码支付签名字符串: {sign_str}")

        # 生成MD5签名
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()

    def _generate_codepay_sign(self, params: Dict[str, Any], key: str) -> str:
        """生成码支付签名（旧版本，保持兼容性）"""
        # 排序参数
        sorted_params = sorted(params.items())

        # 构建签名字符串
        sign_str = '&'.join([f"{k}={v}" for k, v in sorted_params if k != 'sign' and v])
        sign_str += key

        # 生成MD5签名
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    
    def _generate_md5_sign(self, params: Dict[str, Any], key: str) -> str:
        """生成MD5签名"""
        # 排序参数
        sorted_params = sorted(params.items())
        
        # 构建签名字符串
        sign_str = '&'.join([f"{k}={v}" for k, v in sorted_params if k != 'sign' and v])
        sign_str += key
        
        # 生成MD5签名
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()


def get_payment_manager(db_session):
    """获取支付管理器实例"""
    return PaymentManager(db_session)
