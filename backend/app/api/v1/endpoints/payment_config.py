"""
支付配置管理API端点
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import PaymentConfig, User, Order, OrderStatus, Server
from app.schemas.payment_config import (
    PaymentConfigCreate, PaymentConfigUpdate, PaymentConfigResponse, 
    PaymentConfigListResponse, PaymentTypeConfig, PaymentChannelOption
)
from app.utils.dependencies import get_admin_user
from app.services.order_service import OrderService
from app.services.alipay_service import AlipayService
from app.services.wechat_service import WechatService

router = APIRouter()


@router.get("/types", response_model=List[PaymentTypeConfig])
def get_payment_types(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取支付类型配置"""
    
    # 定义支付类型和对应的渠道选项
    payment_types = [
        {
            "type": "alipay",
            "name": "支付宝支付",
            "channels": [
                {"value": "alipay", "label": "支付宝", "description": "支付宝官方接口"},
                {"value": "alipay_f2f", "label": "支付宝当面付", "description": "支付宝当面付扫码"},
                {"value": "codepay", "label": "码支付", "description": "第三方码支付平台"},
                {"value": "epay", "label": "易支付", "description": "第三方易支付平台"}
            ]
        },
        {
            "type": "wechat",
            "name": "微信支付",
            "channels": [
                {"value": "wechat", "label": "微信支付", "description": "微信支付官方接口"},
                {"value": "codepay", "label": "码支付", "description": "第三方码支付平台"},
                {"value": "epay", "label": "易支付", "description": "第三方易支付平台"}
            ]
        },
        {
            "type": "qq",
            "name": "QQ支付",
            "channels": [
                {"value": "codepay", "label": "码支付", "description": "第三方码支付平台"},
                {"value": "epay", "label": "易支付", "description": "第三方易支付平台"}
            ]
        }
    ]
    
    # 获取当前用户的配置
    user_configs = db.query(PaymentConfig).filter(
        PaymentConfig.user_id == current_user.id
    ).all()
    
    # 将当前配置合并到返回数据中
    config_map = {config.payment_type: config for config in user_configs}
    
    result = []
    for payment_type in payment_types:
        config = config_map.get(payment_type["type"])
        payment_type_config = PaymentTypeConfig(
            type=payment_type["type"],
            name=payment_type["name"],
            channels=[PaymentChannelOption(**channel) for channel in payment_type["channels"]],
            current_channel=config.channel_type if config else None,
            is_enabled=config.is_enabled if config else False
        )
        result.append(payment_type_config)
    
    return result


@router.get("", response_model=PaymentConfigListResponse)
@router.get("/", response_model=PaymentConfigListResponse)
def get_payment_configs(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    payment_type: str = Query(None, description="支付类型"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取支付配置列表"""
    
    # 计算分页参数
    skip = (page - 1) * page_size
    
    # 构建查询
    query = db.query(PaymentConfig).filter(PaymentConfig.user_id == current_user.id)
    
    if payment_type:
        query = query.filter(PaymentConfig.payment_type == payment_type)
    
    # 获取总数
    total = query.count()
    
    # 获取分页数据
    configs = query.offset(skip).limit(page_size).all()

    print(f"查询到的支付配置数量: {len(configs)}")
    for config in configs:
        print(f"配置: {config.payment_type}, channel_type: {config.channel_type}, is_enabled: {config.is_enabled}")

    return PaymentConfigListResponse(
        items=[PaymentConfigResponse.model_validate(config) for config in configs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/", response_model=PaymentConfigResponse)
def create_or_update_payment_config(
    config_data: PaymentConfigCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建或更新支付配置"""
    
    # 验证支付类型和渠道的匹配关系
    valid_combinations = {
        "alipay": ["alipay", "alipay_f2f", "codepay", "epay"],
        "wechat": ["wechat", "codepay", "epay"],
        "qq": ["codepay", "epay"]
    }
    
    if config_data.channel_type not in valid_combinations.get(config_data.payment_type, []):
        return {
            "success": False,
            "message": f"支付类型 {config_data.payment_type} 不支持渠道 {config_data.channel_type}"
        }
    
    # 检查是否已存在该支付类型的配置
    existing_config = db.query(PaymentConfig).filter(
        PaymentConfig.user_id == current_user.id,
        PaymentConfig.payment_type == config_data.payment_type
    ).first()
    
    if existing_config:
        # 更新现有配置
        print(f"更新支付配置: {config_data.payment_type}, is_enabled: {config_data.is_enabled}")
        print(f"当前配置状态: channel_type={existing_config.channel_type}, channel_id={existing_config.channel_id}, is_enabled={existing_config.is_enabled}")
        print(f"新配置状态: channel_type={config_data.channel_type}, channel_id={config_data.channel_id}, is_enabled={config_data.is_enabled}")

        # 检查是否有实际变化
        has_changes = (
            existing_config.channel_type != config_data.channel_type or
            existing_config.channel_id != config_data.channel_id or
            existing_config.is_enabled != config_data.is_enabled
        )
        print(f"是否有变化: {has_changes}")

        existing_config.channel_type = config_data.channel_type
        existing_config.channel_id = config_data.channel_id
        existing_config.is_enabled = config_data.is_enabled

        db.commit()
        db.refresh(existing_config)

        print(f"更新后的配置: is_enabled={existing_config.is_enabled}")
        return PaymentConfigResponse.model_validate(existing_config)
    else:
        # 创建新配置
        payment_config = PaymentConfig(
            user_id=current_user.id,
            payment_type=config_data.payment_type,
            channel_type=config_data.channel_type,
            channel_id=config_data.channel_id,
            is_enabled=config_data.is_enabled
        )
        
        db.add(payment_config)
        db.commit()
        db.refresh(payment_config)
        
        return PaymentConfigResponse.model_validate(payment_config)


@router.get("/{payment_type}", response_model=PaymentConfigResponse)
def get_payment_config(
    payment_type: str,
    channel_type: str = Query(None, description="支付渠道类型"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取指定支付类型和渠道的配置"""

    # 构建查询条件
    query = db.query(PaymentConfig).filter(
        PaymentConfig.user_id == current_user.id,
        PaymentConfig.payment_type == payment_type
    )

    # 如果指定了渠道类型，则按渠道查询
    if channel_type:
        query = query.filter(PaymentConfig.channel_type == channel_type)

    config = query.first()

    if not config:
        # 如果指定了渠道类型，返回空配置而不是404错误
        if channel_type:
            print(f"支付配置不存在: {payment_type} - {channel_type}，返回空配置")
            return PaymentConfigResponse(
                id=0,
                user_id=current_user.id,
                payment_type=payment_type,
                channel_type=channel_type,
                is_enabled=False,
                created_at=None,
                updated_at=None
            )
        else:
            # 不指定渠道类型的查询仍然返回404
            error_msg = f"支付配置不存在: {payment_type}"
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_msg
            )

    return PaymentConfigResponse.model_validate(config)


@router.put("/{payment_type}", response_model=PaymentConfigResponse)
def update_payment_config(
    payment_type: str,
    config_data: PaymentConfigUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新支付配置"""
    
    config = db.query(PaymentConfig).filter(
        PaymentConfig.user_id == current_user.id,
        PaymentConfig.payment_type == payment_type
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付配置不存在"
        )
    
    # 更新字段
    if config_data.is_enabled is not None:
        config.is_enabled = config_data.is_enabled
    
    db.commit()
    db.refresh(config)
    
    return PaymentConfigResponse.model_validate(config)


@router.delete("/{payment_type}")
def delete_payment_config(
    payment_type: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除支付配置"""
    
    config = db.query(PaymentConfig).filter(
        PaymentConfig.user_id == current_user.id,
        PaymentConfig.payment_type == payment_type
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付配置不存在"
        )
    
    db.delete(config)
    db.commit()
    
    return {"message": "支付配置删除成功"}


@router.post("/test")
def test_payment(
    test_data: dict,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """测试支付功能"""
    try:
        print(f"收到测试支付请求: {test_data}")

        # 验证必需参数
        required_fields = ['payment_type', 'channel_type', 'amount', 'subject']
        for field in required_fields:
            if field not in test_data:
                print(f"缺少必需参数: {field}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"缺少必需参数: {field}"
                )
            if not test_data[field]:
                print(f"参数 {field} 不能为空: {test_data[field]}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"参数 {field} 不能为空"
                )

        # 创建测试订单
        order_service = OrderService(db)

        # 生成测试订单数据
        from datetime import datetime, timedelta
        import random

        order_no = f"TEST{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"

        # 查找一个存在的服务器ID，如果没有则跳过数据库操作，直接生成支付URL
        test_server = db.query(Server).first()

        if test_server:
            # 如果有服务器，创建真实的测试订单记录
            test_order = Order(
                order_no=order_no,
                user_id=current_user.id,
                server_id=test_server.id,
                package_id=None,  # 测试订单不关联套餐
                package_name="支付功能测试",
                server_name=test_server.name,
                amount=test_data['amount'],
                original_price=test_data['amount'],
                final_amount=test_data['amount'],
                discount_amount=0.00,
                duration=1,  # 测试订单1天
                current_expire_date=datetime.now(),
                new_expire_date=datetime.now() + timedelta(days=1),
                status=OrderStatus.PENDING,
                payment_method=test_data['payment_type'],
                expire_at=datetime.now() + timedelta(hours=2),
                user_ip="127.0.0.1",
                user_agent="Payment Test"
            )

            db.add(test_order)
            db.commit()
            db.refresh(test_order)
        else:
            # 如果没有服务器，抛出错误
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="系统中没有可用的服务器，无法创建测试订单"
            )


        # 生成支付URL
        payment_url = None

        # 优先根据channel_type判断支付渠道
        if test_data['channel_type'] == 'codepay':
            try:
                print(f"🧪 正在为用户 {current_user.id} 创建码支付测试URL...")

                # 使用新的PaymentManager创建码支付订单
                from app.services.payment_manager import PaymentManager
                payment_manager = PaymentManager(db)

                # 创建码支付订单
                result = payment_manager.create_payment(test_order, 'codepay')

                print(f"🧪 码支付测试结果: {result}")

                if result.get('success'):
                    payment_url = result.get('payment_url')
                    print(f"✅ 码支付测试成功，支付URL: {payment_url}")
                else:
                    print(f"❌ 码支付测试失败: {result.get('message')}")
                    # 不返回假的URL，直接返回错误信息
                    return JSONResponse(
                        status_code=400,
                        content={
                            "success": False,
                            "message": f"码支付测试失败: {result.get('message')}",
                            "error_type": "codepay_create_failed"
                        }
                    )

            except Exception as e:
                print(f"❌ 创建码支付测试URL失败: {e}")
                import traceback
                traceback.print_exc()
                # 不返回假的URL，直接返回错误信息
                return JSONResponse(
                    status_code=500,
                    content={
                        "success": False,
                        "message": f"码支付服务异常: {str(e)}",
                        "error_type": "codepay_service_error"
                    }
                )

        elif test_data['channel_type'] == 'epay':
            try:
                print(f"🧪 正在为用户 {current_user.id} 创建易支付测试URL...")

                # 使用新的PaymentManager创建易支付订单
                from app.services.payment_manager import PaymentManager
                payment_manager = PaymentManager(db)

                # 创建易支付订单
                result = payment_manager.create_payment(test_order, 'epay')

                print(f"🧪 易支付测试结果: {result}")

                if result.get('success'):
                    payment_url = result.get('payment_url')
                    print(f"✅ 易支付测试成功，支付URL: {payment_url}")
                else:
                    print(f"❌ 易支付测试失败: {result.get('message')}")
                    # 不返回假的URL，直接返回错误信息
                    return JSONResponse(
                        status_code=400,
                        content={
                            "success": False,
                            "message": f"易支付测试失败: {result.get('message')}",
                            "error_type": "epay_create_failed"
                        }
                    )

            except Exception as e:
                print(f"❌ 创建易支付测试URL失败: {e}")
                import traceback
                traceback.print_exc()
                # 不返回假的URL，直接返回错误信息
                return JSONResponse(
                    status_code=500,
                    content={
                        "success": False,
                        "message": f"易支付服务异常: {str(e)}",
                        "error_type": "epay_service_error"
                    }
                )

        elif test_data['payment_type'] == 'alipay' and test_data['channel_type'] == 'alipay':
            try:
                print(f"正在为用户 {current_user.id} 创建支付宝官方支付URL...")
                alipay_service = AlipayService(current_user.id)

                order_data = {
                    'out_trade_no': order_no,
                    'total_amount': test_data['amount'],
                    'subject': test_data['subject'],
                    'body': test_data.get('body', '支付功能测试'),
                    'timeout_express': '30m'
                }

                print(f"支付宝订单数据: {order_data}")
                payment_url = alipay_service.create_page_pay(order_data)
                print(f"生成的支付宝支付URL: {payment_url}")

                if not payment_url:
                    print("支付宝服务返回空URL，可能是配置问题")
                    payment_url = f"https://openapi.alipaydev.com/gateway.do?error=config_missing&order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}"

            except Exception as e:
                print(f"创建支付宝支付URL失败: {e}")
                import traceback
                traceback.print_exc()
                payment_url = f"https://openapi.alipaydev.com/gateway.do?error=service_failed&order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}&error_msg={str(e)}"

        elif test_data['payment_type'] == 'alipay' and test_data['channel_type'] == 'alipay_f2f':
            try:
                print(f"正在为用户 {current_user.id} 创建支付宝当面付二维码...")
                alipay_service = AlipayService(current_user.id)

                order_data = {
                    'out_trade_no': order_no,
                    'total_amount': test_data['amount'],
                    'subject': test_data['subject'],
                    'body': test_data.get('body', '支付宝当面付测试'),
                    'timeout_express': '30m',
                    'notify_url': test_data.get('notify_url', '')
                }

                print(f"支付宝当面付订单数据: {order_data}")
                f2f_result = alipay_service.create_f2f_pay(order_data)
                print(f"支付宝当面付结果: {f2f_result}")

                if f2f_result and f2f_result.get('success'):
                    # 当面付返回二维码内容，而不是支付URL
                    qr_code = f2f_result.get('qr_code')
                    payment_url = qr_code  # 前端会将此作为二维码内容

                    # 添加额外信息用于前端处理
                    return {
                        "success": True,  # 标记测试成功
                        "message": "支付宝当面付测试订单创建成功",
                        "order_no": order_no,
                        "amount": test_data['amount'],
                        "payment_url": payment_url,
                        "payment_type": "alipay_f2f",
                        "qr_code": qr_code,
                        "is_qr_payment": True,  # 标记为二维码支付
                        "is_mock": f2f_result.get('is_mock', False),
                        "is_demo": f2f_result.get('is_demo', False),
                        "demo_reason": f2f_result.get('demo_reason', ''),
                        "status": "pending"
                    }
                else:
                    print("支付宝当面付服务返回失败结果")
                    payment_url = f"https://qr.alipay.com/mock_f2f_error?order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}&error=service_failed"

            except Exception as e:
                print(f"创建支付宝当面付失败: {e}")
                import traceback
                traceback.print_exc()
                payment_url = f"https://qr.alipay.com/mock_f2f_error?order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}&error_msg={str(e)}"

        elif test_data['payment_type'] == 'wechat' and test_data['channel_type'] == 'wechat':
            try:
                print(f"正在为用户 {current_user.id} 创建微信支付URL...")
                wechat_service = WechatService(current_user.id)

                order_data = {
                    'out_trade_no': order_no,
                    'total_amount': test_data['amount'],
                    'subject': test_data['subject'],
                    'body': test_data.get('body', '支付功能测试'),
                    'notify_url': test_data.get('notify_url', '')
                }

                print(f"微信订单数据: {order_data}")
                payment_url = wechat_service.create_native_pay(order_data)
                print(f"生成的微信支付URL: {payment_url}")

                if not payment_url:
                    print("微信支付服务返回空URL，可能是配置问题")
                    payment_url = f"weixin://wxpay/bizpayurl?error=config_missing&order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}"

                # 为微信支付生成二维码
                qr_code_data = None
                if payment_url and not payment_url.startswith('weixin://wxpay/bizpayurl?error='):
                    try:
                        import qrcode
                        import io
                        import base64

                        # 生成二维码
                        qr = qrcode.QRCode(
                            version=1,
                            error_correction=qrcode.constants.ERROR_CORRECT_L,
                            box_size=10,
                            border=4,
                        )
                        qr.add_data(payment_url)
                        qr.make(fit=True)

                        # 创建二维码图片
                        img = qr.make_image(fill_color="black", back_color="white")

                        # 转换为base64
                        buffer = io.BytesIO()
                        img.save(buffer, format='PNG')
                        qr_code_data = base64.b64encode(buffer.getvalue()).decode()

                        print(f"微信支付二维码生成成功")

                    except ImportError:
                        print("qrcode库未安装，无法生成二维码")
                    except Exception as qr_e:
                        print(f"生成二维码失败: {qr_e}")

            except Exception as e:
                print(f"创建微信支付URL失败: {e}")
                import traceback
                traceback.print_exc()
                payment_url = f"weixin://wxpay/bizpayurl?error=service_failed&order_no={order_no}&amount={test_data['amount']}&subject={test_data['subject']}&error_msg={str(e)}"



        # 检查支付URL是否创建成功
        success = True
        message = "测试订单创建成功"

        if not payment_url:
            success = False
            message = "支付URL创建失败，请检查支付配置"
            payment_url = f"https://example.com/payment?error=unsupported_payment_type&type={test_data['payment_type']}&order_no={order_no}&amount={test_data['amount']}"
        elif "error=" in payment_url:
            success = False
            message = "支付配置有误，请检查支付渠道配置"

        # 构建返回数据
        result = {
            "success": success,
            "message": message,
            "order_no": order_no,
            "amount": test_data['amount'],
            "payment_url": payment_url,
            "status": "pending" if success else "failed",
            "payment_type": test_data['payment_type'],
            "channel_type": test_data['channel_type']
        }

        # 如果是微信支付且有二维码数据，添加到返回结果中
        if test_data['payment_type'] == 'wechat' and test_data['channel_type'] == 'wechat' and 'qr_code_data' in locals():
            result["qr_code"] = qr_code_data

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建测试订单失败: {str(e)}"
        )


@router.get("/test/status/{order_no}")
def get_test_payment_status(
    order_no: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """查询测试支付状态"""
    try:
        # 查找测试订单
        order = db.query(Order).filter(Order.order_no == order_no).first()

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="测试订单不存在"
            )

        return {
            "order_no": order_no,
            "status": order.status.value if hasattr(order.status, 'value') else order.status,
            "amount": float(order.amount),
            "created_at": order.created_at,
            "paid_at": order.paid_at
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询测试订单状态失败: {str(e)}"
        )
