"""
用户套餐管理API端点
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.core.database import get_db
from app.utils.dependencies import get_current_active_user, get_current_user
from app.models.user import User
from app.models.frp_config import FrpConfig
from app.models.server import Server
from app.models.order import Order
from app.models.payment_config import PaymentConfig
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/payment-methods")
def get_available_payment_methods(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取可用的支付方式和对应的渠道
    """
    try:
        # 获取用户的管理员ID
        admin_id = current_user.parent_admin_id if current_user.parent_admin_id else current_user.id

        # 查询该管理员启用的支付配置
        payment_configs = db.query(PaymentConfig).filter(
            PaymentConfig.user_id == admin_id,
            PaymentConfig.is_enabled == True
        ).all()

        # 按支付类型分组
        payment_methods = {}

        for config in payment_configs:
            payment_type = config.payment_type
            if payment_type not in payment_methods:
                payment_methods[payment_type] = {
                    'type': payment_type,
                    'name': get_payment_type_name(payment_type),
                    'channels': []
                }

            payment_methods[payment_type]['channels'].append({
                'channel_type': config.channel_type,
                'channel_name': get_channel_name(config.channel_type),
                'config_id': config.id
            })

        # 转换为列表格式
        result = list(payment_methods.values())

        return {
            'success': True,
            'data': result
        }

    except Exception as e:
        logger.error(f"获取支付方式失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取支付方式失败: {str(e)}")


def get_payment_type_name(payment_type: str) -> str:
    """获取支付类型中文名称"""
    type_names = {
        'alipay': '支付宝',
        'wechat': '微信支付',
        'qq': 'QQ支付'
    }
    return type_names.get(payment_type, payment_type)


def get_channel_name(channel_type: str) -> str:
    """获取支付渠道中文名称"""
    channel_names = {
        'alipay': '支付宝官方',
        'alipay_f2f': '支付宝当面付',
        'wechat': '微信支付官方',
        'codepay': '码支付',
        'epay': '易支付'
    }
    return channel_names.get(channel_type, channel_type)


def generate_payment_url(payment_config: PaymentConfig, order: Order, base_url: str, db: Session, channel_type_override: str = None) -> str:
    """根据支付配置生成支付URL
    
    Args:
        payment_config: 支付配置
        order: 订单
        base_url: 基础URL
        db: 数据库会话
        channel_type_override: 覆盖的渠道类型（优先使用，从 PaymentChannel 获取的真正渠道类型）
    """
    try:
        # 优先使用传入的渠道类型，否则从 PaymentChannel 获取，最后才用 PaymentConfig.channel_type
        if channel_type_override:
            channel_type = channel_type_override
        elif payment_config.payment_channel:
            channel_type = payment_config.payment_channel.channel_type
        else:
            channel_type = payment_config.channel_type
            
        payment_type = payment_config.payment_type
        admin_id = payment_config.user_id

        # 从关联的支付渠道中获取配置数据
        config_data = {}
        if payment_config.payment_channel and payment_config.payment_channel.config_data:
            config_data = payment_config.payment_channel.config_data
        
        notify_url = config_data.get('notify_url') or f"{base_url}/api/v1/payment/notify/{channel_type}"
        return_url = config_data.get('return_url') or f"{base_url}/packages"

        logger.info(f"生成支付URL - 渠道: {channel_type}, 支付类型: {payment_type}")

        if channel_type == 'alipay':
            # 支付宝官方 - 页面支付
            from app.services.alipay_service import AlipayService
            alipay_service = AlipayService(admin_id)

            # 构建订单数据
            order_data = {
                'out_trade_no': order.order_no,
                'total_amount': float(order.amount),
                'subject': f"续费套餐 - {order.order_no}",
                'body': f"FRP服务续费",
                'timeout_express': '2h',
                'return_url': return_url,
                'notify_url': notify_url
            }

            return alipay_service.create_page_pay(order_data)

        elif channel_type == 'alipay_f2f':
            # 支付宝当面付 - 二维码支付
            from app.services.alipay_service import AlipayService
            alipay_service = AlipayService(admin_id)

            # 构建订单数据
            order_data = {
                'out_trade_no': order.order_no,
                'total_amount': float(order.amount),
                'subject': f"续费套餐 - {order.order_no}",
                'body': f"FRP服务续费",
                'timeout_express': '2h',
                'notify_url': notify_url
            }

            # 调用当面付接口
            f2f_result = alipay_service.create_f2f_pay(order_data)
            if f2f_result and f2f_result.get('success'):
                # 返回二维码内容，前端需要生成二维码图片
                return f2f_result.get('qr_code')
            else:
                raise HTTPException(status_code=500, detail="创建支付宝当面付失败")

        elif channel_type == 'wechat':
            # 微信支付官方
            from app.services.wechat_service import WechatService
            wechat_service = WechatService(admin_id)

            # 构建订单数据
            order_data = {
                'out_trade_no': order.order_no,
                'total_amount': float(order.amount),
                'subject': f"续费套餐 - {order.order_no}",
                'body': f"FRP服务续费",
                'notify_url': notify_url
            }

            return wechat_service.create_native_pay(order_data)

        elif channel_type in ['codepay', 'epay']:
            # 码支付和易支付
            from app.services.payment_manager import PaymentManager
            payment_manager = PaymentManager(db)
            result = payment_manager.create_payment(order, channel_type)

            if result['success']:
                return result.get('payment_url')
            else:
                raise HTTPException(status_code=500, detail=result.get('message', '创建支付失败'))

        else:
            return {
                "success": False,
                "message": f"不支持的支付渠道: {channel_type}"
            }

    except Exception as e:
        logger.error(f"生成支付URL失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"生成支付URL失败: {str(e)}")


@router.get("/packages/{package_id}/renew-preview")
def get_renew_preview(
    package_id: int,
    duration: int = Query(..., description="续费时长（月）"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取续费预览信息
    """
    try:
        # 查找套餐
        package = db.query(FrpConfig).filter(
            and_(
                FrpConfig.id == package_id,
                FrpConfig.user_id == str(current_user.id)
            )
        ).first()

        if not package:
            raise HTTPException(status_code=404, detail="套餐不存在")

        # 创建订单服务来计算价格和到期时间
        from app.services.order_service import OrderService
        order_service = OrderService(db)

        # 计算价格信息
        price_info = order_service._calculate_price(package, duration)
        if not price_info:
            raise HTTPException(status_code=400, detail="无法计算续费价格，请联系管理员设置服务器价格")

        # 计算到期时间信息
        expire_info = order_service._calculate_expire_date(package, duration)
        if not expire_info:
            return {
                "success": False,
                "message": "无法计算到期时间"
            }

        return {
            "success": True,
            "data": {
                "package_id": package_id,
                "duration": duration,
                "current_expire_date": expire_info['current_expire'].strftime('%Y-%m-%d') if expire_info['current_expire'] else None,
                "new_expire_date": expire_info['new_expire'].strftime('%Y-%m-%d'),
                "original_price": float(price_info['original_price']),
                "final_amount": float(price_info['final_amount']),
                "discount_amount": float(price_info['discount_amount'])
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取续费预览失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取续费预览失败: {str(e)}")


@router.get("/packages/{package_id}/ports")
def get_package_ports(
    package_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取指定套餐的所有端口列表
    """
    try:
        from app.models import FrpPort
        
        # 验证套餐是否属于当前用户
        package = db.query(FrpConfig).filter(
            FrpConfig.id == package_id,
            FrpConfig.user_id == str(current_user.id)
        ).first()
        
        if not package:
            raise HTTPException(status_code=404, detail="套餐不存在")
        
        # 获取该套餐的所有端口
        ports = db.query(FrpPort).filter(
            FrpPort.config_id == package_id
        ).all()
        
        port_list = [port.port for port in ports]
        
        return {
            "success": True,
            "data": {
                "package_id": package_id,
                "ports": port_list
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取套餐端口失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取套餐端口失败: {str(e)}")


@router.get("/packages")
def get_user_packages(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    server_id: int = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取当前用户的套餐列表
    """
    try:
        print(f"🔍 用户套餐查询请求开始")
        print(f"🔍 请求参数: page={page}, page_size={page_size}, status={status}, server_id={server_id}")

        if current_user:
            print(f"🔍 当前用户信息: id={current_user.id}, username={current_user.username}, role={current_user.role}")
        else:
            print("❌ 当前用户为空")
            raise HTTPException(status_code=401, detail="用户未认证")

        # 查询用户的FRP配置（套餐）
        query = db.query(FrpConfig).filter(
            FrpConfig.user_id == str(current_user.id)
        )
        
        # 状态过滤
        if status:
            query = query.filter(FrpConfig.status == status)
        
        # 服务器过滤
        if server_id:
            query = query.filter(FrpConfig.server_id == server_id)
        
        # 分页
        total = query.count()
        offset = (page - 1) * page_size
        packages = query.offset(offset).limit(page_size).all()
        
        # 关联服务器信息和价格
        package_list = []
        for pkg in packages:
            # 获取服务器信息
            server = db.query(Server).filter(Server.id == pkg.server_id).first()

            # 计算价格：优先使用服务器的sale_price，如果没有则查找代理服务器价格
            price = 0.0
            price_source = "unknown"

            if server:
                # 首先尝试使用服务器的sale_price
                if server.sale_price and server.sale_price > 0:
                    price = float(server.sale_price)
                    price_source = "server"
                # 如果没有sale_price，且是代理服务器，则查找代理价格
                elif server.is_proxy:
                    from app.models import FrpProxyServer
                    proxy_server = db.query(FrpProxyServer).filter(
                        FrpProxyServer.server_id == server.id,
                        FrpProxyServer.user_id == current_user.id
                    ).first()
                    if proxy_server and proxy_server.price and proxy_server.price > 0:
                        price = float(proxy_server.price)
                        price_source = "proxy"
                # 如果都没有，使用默认价格（可以根据需要调整）
                if price == 0.0:
                    price = 10.0  # 默认价格10元/月
                    price_source = "default"

            package_data = {
                "id": pkg.id,
                "username": pkg.username,
                "password": pkg.password,
                "server_id": pkg.server_id,
                "server_name": server.name if server else "未知服务器",
                "domain": server.domain if server else "",
                "ip": server.ip if server else "",
                "frp_port": server.frp_port if server else 7000,
                "frp_dashboard_port": server.frp_dashboard_port if server else 7500,
                "price": price,  # 套餐价格
                "price_source": price_source,  # 价格来源：server=自带服务器, proxy=对接服务器
                "is_proxy": server.is_proxy if server else False,  # 是否为对接服务器
                "vdate": pkg.vdate,
                "mdate": pkg.mdate,
                "status": pkg.status,
                "created_at": pkg.created_at,
                "updated_at": pkg.updated_at
            }
            package_list.append(package_data)
        
        print(f"✅ 用户 {current_user.username} 套餐查询成功: {len(package_list)} 条记录")
        
        return {
            "items": package_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        print(f"获取用户套餐失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取套餐列表失败")


from pydantic import BaseModel

class RenewPackageRequest(BaseModel):
    """续费套餐请求"""
    duration: int
    amount: float
    payment_method: str  # 支付类型: alipay, wechat, qq
    channel_type: str = None  # 支付渠道: alipay, alipay_f2f, codepay, epay, wechat

@router.post("/packages/{package_id}/renew")
def renew_package(
    package_id: int,
    request: RenewPackageRequest,
    http_request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    续费套餐 - 创建支付订单
    """
    try:
        # 查找套餐
        package = db.query(FrpConfig).filter(
            and_(
                FrpConfig.id == package_id,
                FrpConfig.user_id == str(current_user.id)
            )
        ).first()

        if not package:
            return {
                "success": False,
                "message": "套餐不存在"
            }

        # 验证支付方式
        valid_methods = ['alipay', 'wechat', 'qq']
        if request.payment_method not in valid_methods:
            return {
                "success": False,
                "message": "不支持的支付方式"
            }

        # 获取用户的管理员ID
        admin_id = current_user.parent_admin_id if current_user.parent_admin_id else current_user.id

        # 根据支付方式查找支付配置（预加载 payment_channel 关系）
        # 普通用户只需要选择支付方式（如"支付宝"），后端根据 payment_type 获取对应的 channel_type
        from sqlalchemy.orm import joinedload
        payment_config = db.query(PaymentConfig).options(
            joinedload(PaymentConfig.payment_channel)
        ).filter(
            PaymentConfig.user_id == admin_id,
            PaymentConfig.payment_type == request.payment_method,
            PaymentConfig.is_enabled == True
        ).first()

        if not payment_config:
            raise HTTPException(
                status_code=400,
                detail=f"未找到可用的{get_payment_type_name(request.payment_method)}支付配置"
            )

        # 从关联的 PaymentChannel 获取真正的 channel_type
        # PaymentConfig.channel_type 可能不准确，以 PaymentChannel.channel_type 为准
        actual_channel_type = payment_config.channel_type
        if payment_config.payment_channel:
            actual_channel_type = payment_config.payment_channel.channel_type
            print(f"📌 从 PaymentChannel 获取渠道类型: {actual_channel_type}")
        else:
            print(f"⚠️ PaymentConfig 没有关联 PaymentChannel，使用 PaymentConfig.channel_type: {actual_channel_type}")

        # 获取用户IP和User-Agent
        user_ip = http_request.client.host
        user_agent = http_request.headers.get("user-agent", "")

        # 创建订单服务
        from app.services.order_service import OrderService
        order_service = OrderService(db)

        # 创建订单，传入渠道类型
        order = order_service.create_order(
            user_id=current_user.id,
            package_id=package_id,
            duration=request.duration,
            payment_method=request.payment_method,
            channel_type=actual_channel_type,
            user_ip=user_ip,
            user_agent=user_agent
        )

        if not order:
            return {
                "success": False,
                "message": "创建订单失败"
            }

        # 生成支付URL
        payment_url = None

        # 构建基础URL和回调地址
        base_url = f"{http_request.url.scheme}://{http_request.url.netloc}"

        # 根据支付配置生成支付URL（使用 actual_channel_type）
        payment_url = generate_payment_url(
            payment_config=payment_config,
            order=order,
            base_url=base_url,
            db=db,
            channel_type_override=actual_channel_type  # 传递真正的渠道类型
        )

        # 调试日志
        print(f"✅ 续费订单创建成功:")
        print(f"   订单号: {order.order_no}")
        print(f"   支付方式: {request.payment_method}")
        print(f"   支付渠道: {actual_channel_type}")
        print(f"   支付URL: {payment_url[:100] if payment_url else 'None'}...")

        return {
            "success": True,
            "message": "订单创建成功",
            "data": {
                "order_no": order.order_no,
                "amount": float(order.amount),
                "payment_url": payment_url,
                "payment_method": request.payment_method,
                "channel_type": actual_channel_type,  # 返回真正的渠道类型
                "status": order.status
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"续费套餐失败: {str(e)}")
        print(f"用户ID: {current_user.id}, 套餐ID: {package_id}")
        print(f"请求数据: duration={request.duration}, amount={request.amount}, payment_method={request.payment_method}")
        import traceback
        print(f"异常堆栈: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"续费失败: {str(e)}")


@router.get("/orders/{order_no}/status")
async def get_order_payment_status(
    order_no: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询订单支付状态
    """
    try:
        # 查找订单
        order = db.query(Order).filter(
            Order.order_no == order_no,
            Order.user_id == current_user.id
        ).first()

        if not order:
            raise HTTPException(status_code=404, detail="订单不存在")

        # 返回订单状态
        return {
            "order_no": order.order_no,
            "status": order.status.value.lower(),  # pending, paid, failed, cancelled
            "amount": float(order.final_amount),
            "payment_method": order.payment_method,
            "created_at": order.created_at.isoformat(),
            "updated_at": order.updated_at.isoformat() if order.updated_at else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询订单状态失败: {e}")
        raise HTTPException(status_code=500, detail="查询失败，请重试")


@router.post("/packages/{package_id}/suspend")
def suspend_package(
    package_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    暂停套餐
    """
    try:
        # 查找套餐
        package = db.query(FrpConfig).filter(
            and_(
                FrpConfig.id == package_id,
                FrpConfig.user_id == str(current_user.id)
            )
        ).first()
        
        if not package:
            raise HTTPException(status_code=404, detail="套餐不存在")
        
        # 更新状态为暂停
        package.status = 'suspended'
        db.commit()
        
        print(f"✅ 套餐暂停成功: {package.username}")
        
        return {"message": "套餐已暂停"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"暂停套餐失败: {str(e)}")
        raise HTTPException(status_code=500, detail="暂停套餐失败")


@router.post("/packages/{package_id}/resume")
def resume_package(
    package_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    恢复套餐
    """
    try:
        # 查找套餐
        package = db.query(FrpConfig).filter(
            and_(
                FrpConfig.id == package_id,
                FrpConfig.user_id == str(current_user.id)
            )
        ).first()
        
        if not package:
            raise HTTPException(status_code=404, detail="套餐不存在")
        
        # 更新状态为活跃
        package.status = 'active'
        db.commit()
        
        print(f"✅ 套餐恢复成功: {package.username}")
        
        return {"message": "套餐已恢复"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"恢复套餐失败: {str(e)}")
        raise HTTPException(status_code=500, detail="恢复套餐失败")
