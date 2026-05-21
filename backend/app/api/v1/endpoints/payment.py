"""
支付相关API
"""
import json
import logging
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.utils.dependencies import get_current_active_user
from app.models import User, Order, OrderStatus, PaymentMethod, Payment
from app.services.order_service import OrderService
from app.services.alipay_service import AlipayService
from app.services.payment_manager import get_payment_manager

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/alipay/notify")
@router.post("/notify/alipay")  # 添加路由别名，支持两种路径
async def alipay_notify(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    支付宝异步通知处理
    """
    logger.info("🚨🚨🚨 支付宝异步通知接口被调用了！🚨🚨🚨")

    import time
    start_time = time.time()
    request_id = f"ALIPAY_{int(start_time * 1000)}"

    logger.info(f"🔔 [{request_id}] ========== 开始处理支付宝异步通知 ==========")

    try:
        # 记录请求基本信息
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        content_type = request.headers.get("content-type", "unknown")

        logger.info(f"📡 [{request_id}] 请求基本信息:")
        logger.info(f"   URL: {request.url}")
        logger.info(f"   方法: {request.method}")
        logger.info(f"   客户端IP: {client_ip}")
        logger.info(f"   User-Agent: {user_agent}")
        logger.info(f"   Content-Type: {content_type}")

        # 获取通知数据
        logger.info(f"🔄 [{request_id}] 开始解析表单数据...")

        form_data = await request.form()
        notify_data = dict(form_data)

        logger.info(f"📨 [{request_id}] 支付宝异步通知数据:")
        logger.info(f"   数据字段数: {len(notify_data)} 个")

        # 打印所有通知数据（敏感信息会被部分隐藏）
        for key, value in notify_data.items():
            if key in ['sign']:
                # 签名只显示前后几位
                display_value = f"{str(value)[:10]}...{str(value)[-10:]}" if len(str(value)) > 20 else str(value)
            else:
                display_value = str(value)
            logger.info(f"   {key}: {display_value}")

        # 获取订单号
        out_trade_no = notify_data.get('out_trade_no')
        logger.info(f"🔍 [{request_id}] 检查订单号...")
        logger.info(f"   out_trade_no: {out_trade_no}")

        if not out_trade_no:
            logger.error(f"❌ [{request_id}] 支付宝通知缺少订单号")
            return "fail"
        
        # 获取订单
        logger.info(f"🔍 [{request_id}] 查询订单...")

        order_service = OrderService(db)
        order = order_service.get_order_by_no(out_trade_no)
        if not order:
            logger.error(f"❌ [{request_id}] 订单不存在: {out_trade_no}")
            return "fail"


        logger.info(f"✅ [{request_id}] 找到订单:")
        logger.info(f"   订单ID: {order.id}")
        logger.info(f"   订单号: {order.order_no}")
        logger.info(f"   用户ID: {order.user_id}")
        logger.info(f"   订单金额: {order.amount}")
        logger.info(f"   订单状态: {order.status}")
        logger.info(f"   支付方式: {order.payment_method}")

        # 获取管理员ID
        logger.info(f"🔍 [{request_id}] 查询用户信息...")

        user = db.query(User).filter(User.id == order.user_id).first()
        if not user:
            logger.error(f"❌ [{request_id}] 用户不存在: {order.user_id}")
            return "fail"

        admin_id = user.parent_admin_id if user.parent_admin_id else user.id


        logger.info(f"✅ [{request_id}] 找到用户:")
        logger.info(f"   用户ID: {user.id}")
        logger.info(f"   用户名: {user.username}")
        logger.info(f"   用户角色: {user.role}")
        logger.info(f"   管理员ID: {user.parent_admin_id}")
        logger.info(f"   使用的管理员ID: {admin_id}")
        
        # 验证通知
        logger.info(f"🔍 [{request_id}] 验证支付宝签名...")

        try:
            alipay_service = AlipayService(admin_id)
            logger.info(f"   支付宝服务初始化成功")

            is_valid = alipay_service.verify_notify(notify_data)
            logger.info(f"   签名验证结果: {is_valid}")

            if not is_valid:
                logger.error(f"❌ [{request_id}] 支付宝通知验签失败:")
                logger.error(f"   订单号: {out_trade_no}")
                logger.error(f"   管理员ID: {admin_id}")
                return "fail"

            logger.info(f"✅ [{request_id}] 签名验证通过")

        except Exception as verify_error:
            logger.error(f"❌ [{request_id}] 签名验证异常: {verify_error}")
            logger.error(f"   管理员ID: {admin_id}")
            return "fail"

        # 检查交易状态
        trade_status = notify_data.get('trade_status')
        logger.info(f"🔍 [{request_id}] 检查交易状态...")
        logger.info(f"   trade_status: {trade_status}")

        if not AlipayService.is_trade_success(trade_status):
            logger.info(f"⚠️  [{request_id}] 交易状态不是成功: {trade_status}")
            return "success"  # 返回success避免重复通知

        logger.info(f"✅ [{request_id}] 交易状态检查通过")

        # 使用数据库原子更新避免并发问题
        logger.info(f"🔍 [{request_id}] 检查订单支付状态（使用原子更新）...")
        logger.info(f"   订单ID: {order.id}")
        logger.info(f"   当前状态: {order.status}")

        # 尝试原子更新订单状态
        from sqlalchemy import update
        result = db.execute(
            update(Order)
            .where(Order.id == order.id, Order.status == OrderStatus.PENDING)
            .values(status=OrderStatus.PROCESSING)  # 先标记为处理中
        )
        db.commit()
        
        if result.rowcount == 0:
            # 订单已被处理（可能是并发回调）
            logger.info(f"✅ [{request_id}] 订单已被处理，直接返回成功: {out_trade_no}")
            return "success"
        
        logger.info(f"✅ [{request_id}] 订单状态更新为处理中，继续处理...")
        
        # 创建支付记录
        logger.info(f"💰 [{request_id}] 创建支付记录...")

        try:
            payment = order_service.create_payment_record(order, notify_data)
            if not payment:
                logger.error(f"❌ [{request_id}] 创建支付记录失败: {out_trade_no}")
                return "fail"

            logger.info(f"✅ [{request_id}] 支付记录创建成功:")
            logger.info(f"   支付记录ID: {payment.id}")
            logger.info(f"   支付金额: {payment.amount}")
            logger.info(f"   支付时间: {payment.paid_at}")
        except Exception as payment_error:
            logger.error(f"❌ [{request_id}] 创建支付记录异常: {payment_error}")
            return "fail"

        # 更新订单状态
        logger.info(f"📝 [{request_id}] 更新订单状态...")

        try:
            success = order_service.update_order_status(
                order.id,
                OrderStatus.PAID,
                paid_at=payment.paid_at,
                alipay_trade_no=notify_data.get('trade_no'),
                alipay_out_trade_no=out_trade_no
            )

            if not success:
                logger.error(f"❌ [{request_id}] 更新订单状态失败: {out_trade_no}")
                return "fail"

            logger.info(f"✅ [{request_id}] 订单状态更新成功:")
            logger.info(f"   订单状态: PAID")
            logger.info(f"   支付时间: {payment.paid_at}")
            logger.info(f"   支付宝交易号: {notify_data.get('trade_no')}")

        except Exception as update_error:
            logger.error(f"❌ [{request_id}] 更新订单状态异常: {update_error}")
            return "fail"

        # 处理支付成功业务逻辑
        logger.info(f"🔄 [{request_id}] 处理支付成功业务逻辑...")

        try:
            business_success = order_service.process_payment_success(order)
            if not business_success:
                logger.error(f"⚠️  [{request_id}] 处理支付成功业务逻辑失败: {out_trade_no}")
                # 这里不返回fail，因为支付已经成功，只是业务处理失败
            else:
                logger.info(f"✅ [{request_id}] 业务逻辑处理成功")
        except Exception as business_error:
            logger.error(f"⚠️  [{request_id}] 业务逻辑处理异常: {business_error}")

        end_time = time.time()
        process_time = round((end_time - start_time) * 1000, 2)


        logger.info(f"🎉 [{request_id}] 支付宝支付成功处理完成:")
        logger.info(f"   订单号: {out_trade_no}")
        logger.info(f"   处理时间: {process_time}ms")
        logger.info(f"🔔 [{request_id}] ========== 支付宝异步通知处理结束 ==========")

        return "success"
        
    except Exception as e:
        end_time = time.time()
        process_time = round((end_time - start_time) * 1000, 2)


        logger.error(f"❌ [{request_id}] 处理支付宝通知异常:")
        logger.error(f"   异常信息: {e}")
        logger.error(f"   处理时间: {process_time}ms")
        logger.error(f"🔔 [{request_id}] ========== 支付宝异步通知处理异常结束 ==========")

        import traceback
        logger.error(f"📋 [{request_id}] 异常堆栈:")
        logger.error(traceback.format_exc())

        return "fail"


@router.get("/notify/wechat/test")
async def wechat_notify_test():
    """
    微信支付通知接口测试
    """
    logger.info("🧪 微信支付通知接口测试被调用")
    return {
        "status": "ok",
        "message": "微信支付通知接口正常",
        "endpoint": "/api/v1/payment/notify/wechat",
        "method": "POST"
    }


@router.post("/notify/wechat")
async def wechat_notify(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    微信支付异步通知处理
    """
    # 立即打印日志，确保能看到
    logger.info("🚨🚨🚨 微信支付通知接口被调用了！🚨🚨🚨")

    import time
    start_time = time.time()
    request_id = f"WX_{int(start_time * 1000)}"

    logger.info(f"🔔 [{request_id}] ========== 开始处理微信支付通知 ==========")

    try:
        # 记录接收到通知的基本信息
        client_ip = request.client.host if request.client else "unknown"
        headers = dict(request.headers)
        url = str(request.url)
        method = request.method


        logger.info(f"📡 [{request_id}] 请求基本信息:")
        logger.info(f"   URL: {url}")
        logger.info(f"   方法: {method}")
        logger.info(f"   客户端IP: {client_ip}")
        logger.info(f"   User-Agent: {headers.get('user-agent', 'N/A')}")
        logger.info(f"   Content-Type: {headers.get('content-type', 'N/A')}")
        logger.info(f"   Content-Length: {headers.get('content-length', 'N/A')}")

        # 获取XML通知数据
        xml_data = await request.body()
        xml_str = xml_data.decode('utf-8')


        logger.info(f"📨 [{request_id}] 微信支付通知原始XML数据:")
        logger.info(f"   数据长度: {len(xml_str)} 字符")
        logger.info(f"   原始数据: {xml_str}")

        # 如果是空数据，直接返回成功（可能是测试请求）
        if not xml_str.strip():
            logger.warning(f"⚠️  [{request_id}] 收到空的微信支付通知数据，返回SUCCESS")
            return _wechat_response('SUCCESS', 'OK')

        # 解析XML数据
        logger.info(f"🔄 [{request_id}] 开始解析XML数据...")
        import xml.etree.ElementTree as ET

        try:
            root = ET.fromstring(xml_str)
            notify_data = {}
            for child in root:
                notify_data[child.tag] = child.text

            logger.info(f"✅ [{request_id}] XML解析成功")
            logger.info(f"📋 [{request_id}] 解析后的通知数据:")
            for key, value in notify_data.items():
                if key in ['sign']:
                    logger.info(f"   {key}: {value[:20]}...{value[-10:] if value and len(value) > 30 else value}")
                else:
                    logger.info(f"   {key}: {value}")

        except Exception as xml_error:
            logger.error(f"❌ [{request_id}] XML解析失败: {xml_error}")
            logger.error(f"   原始XML: {xml_str}")
            return _wechat_response('FAIL', 'XML解析失败')

        # 检查通信状态
        return_code = notify_data.get('return_code')

        logger.info(f"🔍 [{request_id}] 检查通信状态...")
        logger.info(f"   return_code: {return_code}")

        if return_code != 'SUCCESS':
            return_msg = notify_data.get('return_msg', '未知错误')
            logger.error(f"❌ [{request_id}] 微信支付通知通信失败:")
            logger.error(f"   return_code: {return_code}")
            logger.error(f"   return_msg: {return_msg}")
            return _wechat_response('FAIL', '通信失败')

        logger.info(f"✅ [{request_id}] 通信状态检查通过")

        # 检查业务状态
        result_code = notify_data.get('result_code')

        logger.info(f"🔍 [{request_id}] 检查业务状态...")
        logger.info(f"   result_code: {result_code}")

        if result_code != 'SUCCESS':
            err_code = notify_data.get('err_code', '未知错误码')
            err_code_des = notify_data.get('err_code_des', '未知错误描述')
            logger.error(f"❌ [{request_id}] 微信支付通知业务失败:")
            logger.error(f"   result_code: {result_code}")
            logger.error(f"   err_code: {err_code}")
            logger.error(f"   err_code_des: {err_code_des}")
            return _wechat_response('FAIL', '业务失败')

        logger.info(f"✅ [{request_id}] 业务状态检查通过")

        # 获取订单号
        out_trade_no = notify_data.get('out_trade_no')
        transaction_id = notify_data.get('transaction_id')
        total_fee = notify_data.get('total_fee')


        logger.info(f"🔍 [{request_id}] 获取订单信息...")
        logger.info(f"   out_trade_no: {out_trade_no}")
        logger.info(f"   transaction_id: {transaction_id}")
        logger.info(f"   total_fee: {total_fee}")

        if not out_trade_no:
            logger.error(f"❌ [{request_id}] 微信支付通知缺少订单号")
            return _wechat_response('FAIL', '缺少订单号')

        # 获取订单
        logger.info(f"🔍 [{request_id}] 查询订单...")
        order_service = OrderService(db)
        order = order_service.get_order_by_no(out_trade_no)

        if not order:
            logger.error(f"❌ [{request_id}] 订单不存在: {out_trade_no}")
            logger.error(f"   请检查订单号是否正确")
            return _wechat_response('FAIL', '订单不存在')


        logger.info(f"✅ [{request_id}] 找到订单:")
        logger.info(f"   订单ID: {order.id}")
        logger.info(f"   订单号: {order.order_no}")
        logger.info(f"   用户ID: {order.user_id}")
        logger.info(f"   订单金额: {order.final_amount}")
        logger.info(f"   订单状态: {order.status}")
        logger.info(f"   支付方式: {order.payment_method}")

        # 获取管理员ID
        logger.info(f"🔍 [{request_id}] 查询用户信息...")
        user = db.query(User).filter(User.id == order.user_id).first()

        if not user:
            logger.error(f"❌ [{request_id}] 用户不存在: {order.user_id}")
            return _wechat_response('FAIL', '用户不存在')


        admin_id = user.parent_admin_id if user.parent_admin_id else user.id

        logger.info(f"✅ [{request_id}] 找到用户:")
        logger.info(f"   用户ID: {user.id}")
        logger.info(f"   用户名: {user.username}")
        logger.info(f"   用户角色: {user.role}")
        logger.info(f"   管理员ID: {user.parent_admin_id}")
        logger.info(f"   使用的管理员ID: {admin_id}")

        # 验证通知签名
        logger.info(f"🔍 [{request_id}] 验证微信支付签名...")
        from app.services.wechat_service import WechatService

        try:
            wechat_service = WechatService(admin_id)
            logger.info(f"   微信支付服务初始化成功")

            is_valid = wechat_service.verify_notify(notify_data)
            logger.info(f"   签名验证结果: {is_valid}")

            if not is_valid:
                logger.error(f"❌ [{request_id}] 微信支付通知验签失败:")
                logger.error(f"   订单号: {out_trade_no}")
                logger.error(f"   管理员ID: {admin_id}")
                logger.error(f"   通知数据: {notify_data}")
                return _wechat_response('FAIL', '验签失败')

            logger.info(f"✅ [{request_id}] 签名验证通过")

        except Exception as verify_error:
            logger.error(f"❌ [{request_id}] 签名验证异常: {verify_error}")
            logger.error(f"   管理员ID: {admin_id}")
            return _wechat_response('FAIL', '验签异常')

        # 使用数据库原子更新避免并发问题
        logger.info(f"🔍 [{request_id}] 检查订单支付状态（使用原子更新）...")
        logger.info(f"   订单ID: {order.id}")
        logger.info(f"   当前状态: {order.status}")

        # 尝试原子更新订单状态
        from sqlalchemy import update
        result = db.execute(
            update(Order)
            .where(Order.id == order.id, Order.status == OrderStatus.PENDING)
            .values(status=OrderStatus.PROCESSING)  # 先标记为处理中
        )
        db.commit()
        
        if result.rowcount == 0:
            # 订单已被处理（可能是并发回调）
            logger.info(f"✅ [{request_id}] 订单已被处理，直接返回成功: {out_trade_no}")
            return _wechat_response('SUCCESS', 'OK')
        
        logger.info(f"✅ [{request_id}] 订单状态更新为处理中，继续处理...")

        # 创建支付记录
        logger.info(f"🔄 [{request_id}] 创建支付记录...")
        try:
            payment = order_service.create_payment_record(order, notify_data)
            if not payment:
                logger.error(f"❌ [{request_id}] 创建支付记录失败: {out_trade_no}")
                return _wechat_response('FAIL', '创建支付记录失败')

            logger.info(f"✅ [{request_id}] 支付记录创建成功:")
            logger.info(f"   支付记录ID: {payment.id if payment else 'N/A'}")

        except Exception as payment_error:
            logger.error(f"❌ [{request_id}] 创建支付记录异常: {payment_error}")
            return _wechat_response('FAIL', '创建支付记录异常')

        # 更新订单状态
        logger.info(f"🔄 [{request_id}] 更新订单状态...")
        try:
            success = order_service.update_order_status(
                order.id,
                OrderStatus.PAID,
                paid_at=payment.paid_at if payment else None,
                wechat_trade_no=notify_data.get('transaction_id'),
                wechat_out_trade_no=out_trade_no
            )

            if not success:
                logger.error(f"❌ [{request_id}] 更新订单状态失败: {out_trade_no}")
                return _wechat_response('FAIL', '更新订单状态失败')

            logger.info(f"✅ [{request_id}] 订单状态更新成功")

        except Exception as status_error:
            logger.error(f"❌ [{request_id}] 更新订单状态异常: {status_error}")
            return _wechat_response('FAIL', '更新订单状态异常')

        # 处理支付成功业务逻辑
        logger.info(f"🔄 [{request_id}] 处理支付成功业务逻辑...")
        try:
            business_success = order_service.process_payment_success(order)
            if not business_success:
                logger.error(f"⚠️  [{request_id}] 处理支付成功业务逻辑失败: {out_trade_no}")
                logger.error(f"   支付已成功，但业务处理失败，需要人工检查")
                # 这里不返回fail，因为支付已经成功，只是业务处理失败
            else:
                logger.info(f"✅ [{request_id}] 业务逻辑处理成功")

        except Exception as business_error:
            logger.error(f"⚠️  [{request_id}] 业务逻辑处理异常: {business_error}")
            logger.error(f"   支付已成功，但业务处理异常，需要人工检查")

        # 计算处理时间
        end_time = time.time()
        process_time = round((end_time - start_time) * 1000, 2)


        logger.info(f"🎉 [{request_id}] 微信支付通知处理成功:")
        logger.info(f"   订单号: {out_trade_no}")
        logger.info(f"   微信交易号: {transaction_id}")
        logger.info(f"   处理时间: {process_time}ms")
        logger.info(f"========== [{request_id}] 微信支付通知处理完成 ==========")

        return _wechat_response('SUCCESS', 'OK')

    except Exception as e:
        end_time = time.time()
        process_time = round((end_time - start_time) * 1000, 2)


        import traceback

        logger.error(f"💥 [{request_id}] 处理微信支付通知异常:")
        logger.error(f"   异常信息: {e}")
        logger.error(f"   处理时间: {process_time}ms")
        logger.error(f"   异常堆栈: {traceback.format_exc()}")
        logger.error(f"========== [{request_id}] 微信支付通知处理异常结束 ==========")

        return _wechat_response('FAIL', '处理异常')


def _wechat_response(return_code: str, return_msg: str):
    """生成微信支付通知响应"""
    xml_response = f"""<xml>
<return_code><![CDATA[{return_code}]]></return_code>
<return_msg><![CDATA[{return_msg}]]></return_msg>
</xml>"""

    from fastapi.responses import Response
    return Response(
        content=xml_response,
        media_type="application/xml",
        headers={"Content-Type": "application/xml; charset=utf-8"}
    )


@router.get("/orders/{order_no}")
async def get_order(
    order_no: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    查询订单状态
    """
    try:
        order_service = OrderService(db)
        order = order_service.get_order_by_no(order_no)
        
        if not order:
            raise HTTPException(status_code=404, detail="订单不存在")
        
        # 检查权限
        if order.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权访问此订单")
        
        return {
            "order_no": order.order_no,
            "status": order.status.value if hasattr(order.status, 'value') else order.status,
            "amount": float(order.final_amount or order.amount),
            "created_at": order.created_at,
            "paid_at": order.paid_at,
            "package_name": order.package_name,
            "duration": order.duration,
            "new_expire_date": order.new_expire_date
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询订单异常: {e}")
        raise HTTPException(status_code=500, detail="服务器内部错误")


@router.post("/notify/codepay")
async def codepay_notify(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    码支付异步通知处理
    """
    # 立即打印日志，确保能看到
    logger.info("🚨🚨🚨 码支付异步通知接口被调用了！🚨🚨🚨")

    import time
    start_time = time.time()
    request_id = f"CODEPAY_{int(start_time * 1000)}"

    logger.info(f"🔔 [{request_id}] ========== 开始处理码支付异步通知 ==========")

    try:
        # 获取通知数据
        if request.headers.get("content-type", "").startswith("application/json"):
            notify_data = await request.json()
        else:
            form_data = await request.form()
            notify_data = dict(form_data)

        logger.info(f"📨 [{request_id}] 接收到码支付通知数据: {notify_data}")

        # 获取关键参数
        pay_id = notify_data.get('pay_id')  # 商户订单号
        order_id = notify_data.get('order_id')  # 码支付订单号
        price = notify_data.get('price')  # 支付金额
        param = notify_data.get('param')  # 自定义参数
        sign = notify_data.get('sign')  # 签名

        logger.info(f"🔍 [{request_id}] 解析通知参数: pay_id={pay_id}, order_id={order_id}, price={price}")

        if not pay_id:
            logger.error(f"❌ [{request_id}] 缺少商户订单号")
            return "fail"

        # 查找订单
        logger.info(f"🔍 [{request_id}] 查找订单: {pay_id}")

        order = db.query(Order).filter(Order.order_no == pay_id).first()
        if not order:
            logger.error(f"❌ [{request_id}] 订单不存在: {pay_id}")
            return "fail"

        logger.info(f"✅ [{request_id}] 找到订单: ID={order.id}, 金额={order.final_amount}, 状态={order.status}")

        # 检查订单状态
        if order.status == OrderStatus.PAID:
            logger.warning(f"⚠️  [{request_id}] 订单已支付，跳过处理: {pay_id}")
            return "success"

        # 获取管理员ID（用于获取支付配置）
        admin_id = 2  # 假设管理员ID为2，实际应该从配置中获取
        logger.info(f"🔧 [{request_id}] 使用管理员ID: {admin_id}")

        # 验证签名
        logger.info(f"🔐 [{request_id}] 开始验证码支付签名...")

        try:
            # 使用PaymentManager验证签名
            payment_manager = get_payment_manager(db)
            verify_result = payment_manager.verify_payment('codepay', notify_data)

            logger.info(f"   签名验证结果: {verify_result}")

            if not verify_result.get('success'):
                logger.error(f"❌ [{request_id}] 码支付通知验签失败: {verify_result.get('message')}")
                return "fail"

            logger.info(f"✅ [{request_id}] 签名验证通过")

        except Exception as verify_error:
            logger.error(f"❌ [{request_id}] 签名验证异常: {verify_error}")
            return "fail"

        # 验证金额
        logger.info(f"💰 [{request_id}] 验证支付金额...")

        try:
            paid_amount = float(price)
            order_amount = float(order.final_amount)

            logger.info(f"   通知金额: {paid_amount}, 订单金额: {order_amount}")

            if abs(paid_amount - order_amount) > 0.01:  # 允许1分钱的误差
                logger.error(f"❌ [{request_id}] 支付金额不匹配: 通知={paid_amount}, 订单={order_amount}")
                return "fail"

            logger.info(f"✅ [{request_id}] 金额验证通过")

        except Exception as amount_error:
            logger.error(f"❌ [{request_id}] 金额验证异常: {amount_error}")
            return "fail"

        # 创建支付记录
        logger.info(f"💳 [{request_id}] 创建支付记录...")

        try:
            from datetime import datetime
            payment = Payment(
                order_id=order.id,
                payment_method='codepay',
                amount=paid_amount,
                status='success',
                transaction_id=order_id,  # 码支付订单号
                paid_at=datetime.now(),
                raw_data=json.dumps(notify_data, ensure_ascii=False)
            )

            db.add(payment)
            db.flush()  # 获取payment.id

            logger.info(f"✅ [{request_id}] 支付记录创建成功: ID={payment.id}, 金额={payment.amount}")

        except Exception as payment_error:
            logger.error(f"❌ [{request_id}] 创建支付记录异常: {payment_error}")
            db.rollback()
            return "fail"

        # 更新订单状态
        logger.info(f"📝 [{request_id}] 更新订单状态...")

        try:
            order_service = OrderService(db)
            success = order_service.update_order_status(
                order.id,
                OrderStatus.PAID,
                paid_at=payment.paid_at,
                alipay_trade_no=order_id,  # 使用码支付订单号
                alipay_out_trade_no=pay_id
            )

            if not success:
                logger.error(f"❌ [{request_id}] 更新订单状态失败: {pay_id}")
                return "fail"

            logger.info(f"✅ [{request_id}] 订单状态更新成功: 状态=PAID, 时间={payment.paid_at}")

        except Exception as update_error:
            logger.error(f"❌ [{request_id}] 更新订单状态异常: {update_error}")
            return "fail"

        # 处理支付成功业务逻辑
        logger.info(f"🔄 [{request_id}] 处理支付成功业务逻辑...")

        try:
            business_success = order_service.process_payment_success(order)
            if not business_success:
                logger.error(f"⚠️  [{request_id}] 处理支付成功业务逻辑失败: {pay_id}")
                # 这里不返回fail，因为支付已经成功，只是业务处理失败
            else:
                logger.info(f"✅ [{request_id}] 业务逻辑处理成功")
        except Exception as business_error:
            logger.error(f"⚠️  [{request_id}] 业务逻辑处理异常: {business_error}")

        # 提交事务
        logger.info(f"💾 [{request_id}] 提交数据库事务...")

        try:
            db.commit()
            logger.info(f"✅ [{request_id}] 事务提交成功")
        except Exception as commit_error:
            logger.error(f"❌ [{request_id}] 事务提交失败: {commit_error}")
            db.rollback()
            return "fail"

        logger.info(f"🎉 [{request_id}] ========== 码支付通知处理完成 ==========")

        return "success"

    except Exception as e:
        logger.error(f"💥 [{request_id}] 处理码支付通知时发生异常: {str(e)}")
        db.rollback()
        return "fail"


@router.get("/return", response_class=HTMLResponse)
async def payment_return(request: Request):
    """
    支付同步回调页面 - 支付完成后跳转到套餐管理界面
    """
    # 获取回调参数
    query_params = dict(request.query_params)


    # 提取关键参数
    order_no = query_params.get('out_trade_no') or query_params.get('pay_id') or query_params.get('order_no')
    trade_no = query_params.get('trade_no') or query_params.get('order_id')
    total_amount = query_params.get('total_amount') or query_params.get('price')


    # 这里可以根据需要处理同步回调
    # 通常只用于页面跳转，不做业务处理

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>支付结果</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                text-align: center;
                padding: 50px 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                margin: 0;
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
            }}
            .container {{
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
                border: 1px solid rgba(255, 255, 255, 0.18);
                max-width: 500px;
                width: 100%;
            }}
            .success {{ color: #52c41a; font-size: 48px; margin-bottom: 20px; }}
            .loading {{ color: #1890ff; font-size: 32px; margin-bottom: 20px; }}
            .order-info {{
                background: rgba(255, 255, 255, 0.1);
                border-radius: 10px;
                padding: 20px;
                margin: 20px 0;
                text-align: left;
            }}
            .info-item {{
                margin: 10px 0;
                font-size: 16px;
            }}
            .info-label {{
                font-weight: bold;
                color: #ffd700;
            }}
            .countdown {{
                font-size: 18px;
                margin-top: 20px;
                color: #ffd700;
            }}
            .spinner {{
                border: 3px solid rgba(255, 255, 255, 0.3);
                border-radius: 50%;
                border-top: 3px solid #fff;
                width: 30px;
                height: 30px;
                animation: spin 1s linear infinite;
                margin: 0 auto 20px;
            }}
            @keyframes spin {{
                0% {{ transform: rotate(0deg); }}
                100% {{ transform: rotate(360deg); }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="spinner"></div>
            <h2 class="loading">支付处理中...</h2>
            <p>请稍候，正在确认支付结果并更新套餐信息</p>

            {f'''
            <div class="order-info">
                <div class="info-item">
                    <span class="info-label">订单号:</span> {order_no}
                </div>
                {f'<div class="info-item"><span class="info-label">交易号:</span> {trade_no}</div>' if trade_no else ''}
                {f'<div class="info-item"><span class="info-label">支付金额:</span> ¥{total_amount}</div>' if total_amount else ''}
            </div>
            ''' if order_no else ''}

            <div class="countdown">
                <span id="countdown">3</span> 秒后自动跳转到套餐管理页面
            </div>
        </div>

        <script>
            let countdown = 3;
            const countdownElement = document.getElementById('countdown');

            const timer = setInterval(function() {{
                countdown--;
                if (countdownElement) {{
                    countdownElement.textContent = countdown;
                }}

                if (countdown <= 0) {{
                    clearInterval(timer);
                    // 跳转到套餐管理页面
                    window.location.href = '/user/packages';
                }}
            }}, 1000);

            // 如果用户点击页面，立即跳转
            document.addEventListener('click', function() {{
                clearInterval(timer);
                window.location.href = '/user/packages';
            }});
        </script>
    </body>
    </html>
    """

    return HTMLResponse(content=html_content)
