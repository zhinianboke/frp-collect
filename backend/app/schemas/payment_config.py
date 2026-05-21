"""
支付配置相关的Pydantic模式
"""
from typing import Optional, List
from pydantic import BaseModel, validator
from datetime import datetime


class PaymentConfigCreate(BaseModel):
    """创建支付配置"""
    payment_type: str  # alipay, wechat, qq
    channel_type: str  # alipay, alipay_f2f, codepay, epay, wechat
    channel_id: Optional[int] = None  # 关联的支付渠道ID
    is_enabled: bool = False
    
    @validator('payment_type')
    def validate_payment_type(cls, v):
        allowed_types = ['alipay', 'wechat', 'qq']
        if v not in allowed_types:
            raise ValueError(f'支付类型必须是以下之一: {", ".join(allowed_types)}')
        return v
    
    @validator('channel_type')
    def validate_channel_type(cls, v):
        allowed_channels = ['alipay', 'alipay_f2f', 'codepay', 'epay', 'wechat']
        if v not in allowed_channels:
            raise ValueError(f'支付渠道必须是以下之一: {", ".join(allowed_channels)}')
        return v


class PaymentConfigUpdate(BaseModel):
    """更新支付配置"""
    is_enabled: Optional[bool] = None


class PaymentConfigResponse(BaseModel):
    """支付配置响应"""
    id: int
    user_id: int
    payment_type: str
    channel_type: str
    channel_id: Optional[int] = None
    is_enabled: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PaymentConfigListResponse(BaseModel):
    """支付配置列表响应"""
    items: List[PaymentConfigResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PaymentChannelOption(BaseModel):
    """支付渠道选项"""
    value: str
    label: str
    description: str


class PaymentTypeConfig(BaseModel):
    """支付类型配置"""
    type: str
    name: str
    channels: List[PaymentChannelOption]
    current_channel: Optional[str] = None
    is_enabled: bool = False
