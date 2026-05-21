"""
支付渠道相关的Pydantic模式
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class PaymentChannelBase(BaseModel):
    """支付渠道基础模式"""
    channel_name: str = Field(..., max_length=100, description="渠道名称（用户自定义）")
    channel_type: str = Field(..., description="渠道类型：alipay, alipay_f2f, codepay, epay, wechat")
    supported_methods: List[str] = Field(..., description="支持的支付方式：[\"alipay\", \"wechat\", \"qq\"]")
    config_data: Dict[str, Any] = Field(..., description="渠道配置数据")
    is_enabled: bool = Field(True, description="是否启用")
    sort_order: int = Field(0, description="排序")
    remark: Optional[str] = Field(None, description="备注说明")


class PaymentChannelCreate(PaymentChannelBase):
    """创建支付渠道"""
    pass


class PaymentChannelUpdate(BaseModel):
    """更新支付渠道"""
    channel_name: Optional[str] = None
    channel_type: Optional[str] = None
    supported_methods: Optional[List[str]] = None
    config_data: Optional[Dict[str, Any]] = None
    is_enabled: Optional[bool] = None
    is_default: Optional[bool] = None
    sort_order: Optional[int] = None
    remark: Optional[str] = None


class PaymentChannelResponse(PaymentChannelBase):
    """支付渠道响应"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaymentChannelListResponse(BaseModel):
    """支付渠道列表响应"""
    channels: List[PaymentChannelResponse]
    total: int


class PaymentChannelOption(BaseModel):
    """支付渠道选项（用于支付方式选择）"""
    id: int
    channel_name: str
    channel_type: str
    supported_methods: List[str]
    is_enabled: bool


class PaymentChannelTestRequest(BaseModel):
    """支付渠道测试请求"""
    channel_id: int
    test_amount: float = Field(0.01, description="测试金额")


class PaymentChannelConfigTemplate(BaseModel):
    """支付渠道配置模板"""
    channel_type: str
    channel_name: str
    supported_methods: List[str]
    required_fields: List[str]
    optional_fields: List[str]
    field_descriptions: Dict[str, str]
    default_values: Optional[Dict[str, str]] = None
    example_config: Dict[str, Any]


# 支付渠道配置模板定义
PAYMENT_CHANNEL_TEMPLATES = {
    "alipay": PaymentChannelConfigTemplate(
        channel_type="alipay",
        channel_name="支付宝官方",
        supported_methods=["alipay"],
        required_fields=["app_id", "private_key", "alipay_public_key"],
        optional_fields=["gateway_url", "notify_url", "return_url"],
        field_descriptions={
            "app_id": "支付宝应用ID",
            "private_key": "应用私钥",
            "alipay_public_key": "支付宝公钥",
            "gateway_url": "支付宝网关地址",
            "notify_url": "异步通知地址",
            "return_url": "同步返回地址"
        },
        default_values={
            "gateway_url": "https://openapi.alipay.com/gateway.do",
            "notify_url": "http://localhost:8000/api/v1/payment/notify/alipay",
            "return_url": "http://localhost:3000/packages"
        },
        example_config={
            "app_id": "your_alipay_app_id",
            "private_key": "your_private_key",
            "alipay_public_key": "your_alipay_public_key",
            "gateway_url": "https://openapi.alipay.com/gateway.do",
            "notify_url": "",
            "return_url": ""
        }
    ),
    "alipay_f2f": PaymentChannelConfigTemplate(
        channel_type="alipay_f2f",
        channel_name="支付宝当面付",
        supported_methods=["alipay"],
        required_fields=["app_id", "private_key", "alipay_public_key"],
        optional_fields=["gateway_url", "notify_url"],
        field_descriptions={
            "app_id": "支付宝应用ID",
            "private_key": "应用私钥",
            "alipay_public_key": "支付宝公钥",
            "gateway_url": "支付宝网关地址",
            "notify_url": "异步通知地址"
        },
        default_values={
            "gateway_url": "https://openapi.alipay.com/gateway.do",
            "notify_url": "http://localhost:8043/api/v1/payment/notify/alipay"
        },
        example_config={
            "app_id": "your_alipay_app_id",
            "private_key": "your_private_key",
            "alipay_public_key": "your_alipay_public_key",
            "gateway_url": "https://openapi.alipay.com/gateway.do",
            "notify_url": ""
        }
    ),
    "wechat": PaymentChannelConfigTemplate(
        channel_type="wechat",
        channel_name="微信支付官方",
        supported_methods=["wechat"],
        required_fields=["app_id", "mch_id", "mch_key"],
        optional_fields=["notify_url", "return_url"],
        field_descriptions={
            "app_id": "微信应用ID",
            "mch_id": "商户号",
            "mch_key": "商户密钥",
            "notify_url": "异步通知地址",
            "return_url": "同步返回地址"
        },
        default_values={
            "notify_url": "http://localhost:8043/api/v1/payment/notify/wechat",
            "return_url": "http://localhost:3023/packages"
        },
        example_config={
            "app_id": "your_wechat_app_id",
            "mch_id": "your_merchant_id",
            "mch_key": "your_merchant_key",
            "notify_url": "",
            "return_url": ""
        }
    ),
    "codepay": PaymentChannelConfigTemplate(
        channel_type="codepay",
        channel_name="码支付平台",
        supported_methods=["alipay", "wechat", "qq"],
        required_fields=["api_url", "app_id", "app_secret"],
        optional_fields=["notify_url", "return_url"],
        field_descriptions={
            "api_url": "码支付API地址",
            "app_id": "应用ID",
            "app_secret": "应用密钥",
            "notify_url": "异步通知地址",
            "return_url": "同步返回地址"
        },
        default_values={
            "notify_url": "http://localhost:8043/api/v1/payment/notify/codepay",
            "return_url": "http://localhost:3023/packages"
        },
        example_config={
            "api_url": "https://api.codepay.com",
            "app_id": "your_app_id",
            "app_secret": "your_app_secret",
            "notify_url": "",
            "return_url": ""
        }
    ),
    "epay": PaymentChannelConfigTemplate(
        channel_type="epay",
        channel_name="易支付平台",
        supported_methods=["alipay", "wechat", "qq"],
        required_fields=["api_url", "partner_id", "partner_key"],
        optional_fields=["notify_url", "return_url"],
        field_descriptions={
            "api_url": "易支付API地址",
            "partner_id": "商户ID",
            "partner_key": "商户密钥",
            "notify_url": "异步通知地址",
            "return_url": "同步返回地址"
        },
        default_values={
            "notify_url": "http://localhost:8000/api/v1/payment/notify/epay",
            "return_url": "http://localhost:3000/packages"
        },
        example_config={
            "api_url": "https://api.epay.com",
            "partner_id": "your_partner_id",
            "partner_key": "your_partner_key",
            "notify_url": "",
            "return_url": ""
        }
    )
}
