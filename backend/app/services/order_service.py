"""
订单服务
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models import Order, Payment, FrpConfig, User, OrderStatus, PaymentMethod, PaymentStatus
from app.core.database import get_db
from app.services.alipay_service import AlipayService

logger = logging.getLogger(__name__)


class OrderService:
    """订单服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(self, user_id: int, package_id: int, duration: int,
                    payment_method: str, channel_type: str = None, user_ip: str = None, user_agent: str = None) -> Optional[Order]:
        """
        创建订单
        
        Args:
            user_id: 用户ID
            package_id: 套餐ID
            duration: 续费时长（月）
            payment_method: 支付方式
            user_ip: 用户IP
            user_agent: 用户代理
        
        Returns:
            订单对象或None
        """
        try:
            # 获取用户信息
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                logger.error(f"用户不存在: {user_id}")
                return None
            
            # 获取套餐信息，预加载关联数据避免重复查询
            from sqlalchemy.orm import joinedload
            package = self.db.query(FrpConfig).options(
                joinedload(FrpConfig.server)
            ).filter(FrpConfig.id == package_id).first()
            if not package:
                logger.error(f"套餐不存在: {package_id}")
                return None
            
            # 计算价格
            price_info = self._calculate_price(package, duration)
            if not price_info:
                logger.error(f"无法计算套餐价格: {package_id}")
                return None
            
            # 计算到期时间
            expire_info = self._calculate_expire_date(package, duration)
            
            # 生成订单号
            order_no = AlipayService.generate_order_no()
            
            # 创建订单
            order = Order(
                order_no=order_no,
                user_id=user_id,
                package_id=package_id,
                package_name=f"{package.server.name if package.server else '未知服务器'}",
                server_name=package.server.name if package.server else '未知服务器',
                server_id=package.server_id if package.server else None,
                amount=price_info['final_amount'],
                original_price=price_info['original_price'],
                final_amount=price_info['final_amount'],
                discount_amount=price_info['discount_amount'],
                duration=duration * 30,  # 转换为天数
                current_expire_date=expire_info['current_expire'],
                new_expire_date=expire_info['new_expire'],
                payment_method=payment_method,
                payment_channel=channel_type,
                status=OrderStatus.PENDING,
                expire_at=datetime.now() + timedelta(hours=2),  # 2小时后过期
                user_ip=user_ip,
                user_agent=user_agent
            )
            
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            
            logger.info(f"创建订单成功: {order_no}")
            return order
            
        except Exception as e:
            logger.error(f"创建订单失败: {e}")
            self.db.rollback()
            return None
    
    def _calculate_price(self, package: FrpConfig, duration: int) -> Optional[Dict[str, Decimal]]:
        """
        计算订单价格 - 与前端列表显示的价格保持一致

        Args:
            package: 套餐对象
            duration: 续费时长

        Returns:
            价格信息字典
        """
        try:
            # 获取服务器信息
            if not package.server:
                logger.error(f"套餐没有关联服务器: {package.id}")
                return None

            server = package.server
            price = 0.0
            price_source = "unknown"

            # 获取套餐所属用户
            user = self.db.query(User).filter(User.id == int(package.user_id)).first()
            if not user:
                logger.error(f"套餐用户不存在: {package.user_id}")
                return None

            # 获取管理员ID（与套餐列表API保持一致）
            from app.models.user import UserRole
            if user.role == UserRole.USER:
                admin_id = user.parent_admin_id
            else:
                admin_id = user.id

            # 判断是否为对接服务器（与套餐列表API保持一致）
            is_proxy_server = server.owner_id != admin_id

            if is_proxy_server:
                # 对接服务器：从frp_proxy_servers表获取价格
                from app.models import FrpProxyServer
                proxy_server = self.db.query(FrpProxyServer).filter(
                    FrpProxyServer.server_id == server.id,
                    FrpProxyServer.user_id == admin_id
                ).first()
                if proxy_server and proxy_server.price is not None and float(proxy_server.price) > 0:
                    price = float(proxy_server.price)
                    price_source = "proxy"
            else:
                # 自有服务器：使用服务器的sale_price
                if server.sale_price is not None and float(server.sale_price) > 0:
                    price = float(server.sale_price)
                    price_source = "server"

            # 如果都没有价格，返回错误（不使用默认价格）
            if price <= 0:
                if is_proxy_server:
                    logger.error(f"套餐{package.id}的对接服务器{server.id}没有设置代理价格 (admin_id={admin_id})")
                else:
                    logger.error(f"套餐{package.id}的自有服务器{server.id}没有设置销售价格 (sale_price)")
                return None

            logger.info(f"套餐{package.id}价格: {price}元/月 (来源: {price_source}, is_proxy={is_proxy_server})")

            original_price = Decimal(str(price)) * duration
            discount_amount = Decimal('0.00')  # 暂不支持折扣
            final_amount = original_price - discount_amount

            return {
                'original_price': original_price,
                'discount_amount': discount_amount,
                'final_amount': final_amount
            }

        except Exception as e:
            logger.error(f"计算价格失败: {e}")
            import traceback
            logger.error(f"价格计算异常堆栈: {traceback.format_exc()}")
            return None
    
    def _calculate_expire_date(self, package: FrpConfig, duration: int) -> Dict[str, Optional[datetime]]:
        """
        计算到期时间
        
        Args:
            package: 套餐对象
            duration: 续费时长
        
        Returns:
            到期时间信息
        """
        try:
            logger.info(f"=== 开始计算套餐{package.id}的续费到期时间 ===")
            logger.info(f"🔄 开始计算套餐{package.id}的续费到期时间")

            # 获取当前到期时间
            current_expire = None
            if hasattr(package, 'expires_at') and package.expires_at:
                current_expire = package.expires_at
                logger.info(f"从expires_at字段获取到期时间: {current_expire}")
            elif hasattr(package, 'mdate') and package.mdate:
                logger.info(f"从mdate字段获取到期时间: {package.mdate} (类型: {type(package.mdate)})")
                # 如果mdate是字符串，需要转换
                if isinstance(package.mdate, str):
                    try:
                        current_expire = datetime.strptime(package.mdate, '%Y-%m-%d %H:%M:%S')
                        logger.info(f"解析mdate(带时间): {current_expire}")
                    except:
                        try:
                            current_expire = datetime.strptime(package.mdate, '%Y-%m-%d')
                            logger.info(f"解析mdate(仅日期): {current_expire}")
                        except:
                            current_expire = datetime.now()
                            logger.error(f"mdate解析失败，使用当前时间: {current_expire}")
                else:
                    current_expire = package.mdate
                    logger.info(f"直接使用mdate对象: {current_expire}")
            else:
                logger.info("套餐没有到期时间字段")
            
            # 确定计算基准时间
            now = datetime.now()
            if not current_expire:
                # 没有到期时间，从当前时间开始计算
                current_expire = now
                logger.info(f"套餐{package.id}没有到期时间，从当前时间开始计算: {now.strftime('%Y-%m-%d %H:%M:%S')}")
            elif current_expire < now:
                # 已过期，从当前时间开始计算
                logger.info(f"套餐{package.id}已过期({current_expire.strftime('%Y-%m-%d %H:%M:%S')})，从当前时间开始计算: {now.strftime('%Y-%m-%d %H:%M:%S')}")
                current_expire = now
            else:
                # 未过期，从原到期时间开始计算
                logger.info(f"套餐{package.id}未过期，从原到期时间开始计算: {current_expire.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # 计算新的到期时间（使用relativedelta避免日期溢出问题）
            from dateutil.relativedelta import relativedelta
            from datetime import time
            
            # 使用relativedelta安全地添加月份，自动处理月份和日期溢出
            new_expire = current_expire + relativedelta(months=duration)
            
            # 保留年月日，时间设置为当天结束（23:59:59）
            new_expire_date = new_expire.date()
            new_expire = datetime.combine(new_expire_date, time(23, 59, 59))

            logger.info(f"续费计算完成:")
            logger.info(f"  原到期时间: {current_expire}")
            logger.info(f"  计算基准: {current_expire}")
            logger.info(f"  续费月数: {duration}")
            logger.info(f"  新到期时间: {new_expire}")
            logger.info(f"📅 套餐{package.id}续费计算结果: {current_expire} -> {new_expire}")
            logger.info(f"=== 套餐{package.id}续费计算完成 ===")

            return {
                'current_expire': current_expire,
                'new_expire': new_expire
            }
            
        except Exception as e:
            logger.error(f"计算到期时间失败: {e}")
            return {
                'current_expire': datetime.now(),
                'new_expire': datetime.now() + timedelta(days=30 * duration)
            }
    
    def get_order_by_no(self, order_no: str) -> Optional[Order]:
        """
        根据订单号获取订单
        
        Args:
            order_no: 订单号
        
        Returns:
            订单对象或None
        """
        try:
            return self.db.query(Order).filter(Order.order_no == order_no).first()
        except Exception as e:
            logger.error(f"获取订单失败: {e}")
            return None
    
    def update_order_status(self, order_id: int, status: str, **kwargs) -> bool:
        """
        更新订单状态
        
        Args:
            order_id: 订单ID
            status: 新状态
            **kwargs: 其他更新字段
        
        Returns:
            更新结果
        """
        try:
            order = self.db.query(Order).filter(Order.id == order_id).first()
            if not order:
                logger.error(f"订单不存在: {order_id}")
                return False
            
            order.status = status
            
            # 更新其他字段
            for key, value in kwargs.items():
                if hasattr(order, key):
                    setattr(order, key, value)
            
            self.db.commit()
            logger.info(f"更新订单状态成功: {order.order_no} -> {status}")
            return True
            
        except Exception as e:
            logger.error(f"更新订单状态失败: {e}")
            self.db.rollback()
            return False
    
    def create_payment_record(self, order: Order, notify_data: Dict[str, Any]) -> Optional[Payment]:
        """
        创建支付记录
        
        Args:
            order: 订单对象
            notify_data: 支付通知数据
        
        Returns:
            支付记录对象或None
        """
        try:
            # 生成支付流水号
            payment_no = f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}{order.id:04d}"
            
            # 创建支付记录
            payment = Payment(
                payment_no=payment_no,
                order_id=order.id,
                order_no=order.order_no,
                user_id=order.user_id,
                amount=Decimal(str(notify_data.get('total_amount', order.final_amount))),
                payment_method=order.payment_method,
                payment_channel='alipay',
                third_party_trade_no=notify_data.get('trade_no', ''),
                third_party_out_trade_no=notify_data.get('out_trade_no', ''),
                alipay_trade_status=notify_data.get('trade_status', ''),
                alipay_buyer_id=notify_data.get('buyer_id', ''),
                alipay_buyer_email=notify_data.get('buyer_logon_id', ''),
                alipay_seller_id=notify_data.get('seller_id', ''),
                alipay_seller_email=notify_data.get('seller_email', ''),
                alipay_total_amount=Decimal(str(notify_data.get('total_amount', 0))),
                alipay_receipt_amount=Decimal(str(notify_data.get('receipt_amount', 0))),
                alipay_invoice_amount=Decimal(str(notify_data.get('invoice_amount', 0))),
                alipay_point_amount=Decimal(str(notify_data.get('point_amount', 0))),
                status=PaymentStatus.SUCCESS.value,
                paid_at=datetime.strptime(notify_data.get('gmt_payment', datetime.now().strftime('%Y-%m-%d %H:%M:%S')), '%Y-%m-%d %H:%M:%S'),
                notify_time=datetime.now(),
                notify_id=notify_data.get('notify_id', ''),
                notify_data=str(notify_data),
                verify_result=1
            )
            
            self.db.add(payment)
            self.db.commit()
            self.db.refresh(payment)
            
            logger.info(f"创建支付记录成功: {payment_no}")
            return payment
            
        except Exception as e:
            logger.error(f"创建支付记录失败: {e}")
            self.db.rollback()
            return None
    
    def process_payment_success(self, order: Order) -> bool:
        """
        处理支付成功后的业务逻辑
        
        Args:
            order: 订单对象
        
        Returns:
            处理结果
        """
        try:
            # 更新套餐到期时间
            package = self.db.query(FrpConfig).filter(FrpConfig.id == order.package_id).first()
            if package:
                # 更新到期时间（只保留年月日，不包含时分秒）
                if hasattr(package, 'expires_at'):
                    # 如果是datetime字段，设置为当天的23:59:59
                    from datetime import datetime, time
                    expire_date = order.new_expire_date.date()  # 只取日期部分
                    package.expires_at = datetime.combine(expire_date, time(23, 59, 59))
                elif hasattr(package, 'mdate'):
                    # 如果是字符串字段，只保留年月日
                    package.mdate = order.new_expire_date.strftime('%Y-%m-%d')

                # 如果套餐是暂停状态，恢复它
                if hasattr(package, 'status') and package.status == 'suspended':
                    package.status = 'active'

                # 记录日志，显示只有年月日的格式
                expire_date_str = order.new_expire_date.strftime('%Y-%m-%d')
                logger.info(f"更新套餐到期时间成功: {package.id} -> {expire_date_str}")
                logger.info(f"📅 更新套餐到期时间: {package.id} -> {expire_date_str} (只保留年月日)")
            
            self.db.commit()
            return True
            
        except Exception as e:
            logger.error(f"处理支付成功业务逻辑失败: {e}")
            self.db.rollback()
            return False
