"""
邮箱配置Pydantic模式
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator


class EmailConfigBase(BaseModel):
    """邮箱配置基础模式"""
    smtp_host: str
    smtp_port: int = 587
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False
    smtp_user: str
    smtp_password: str
    from_email: Optional[str] = None
    from_name: str = "FRP代理服务"
    config_name: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True
    is_default: bool = False

    @field_validator('smtp_port')
    @classmethod
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('端口号必须在1-65535之间')
        return v

    @field_validator('from_email')
    @classmethod
    def validate_from_email(cls, v):
        # 在Pydantic v2中，我们不能直接访问其他字段的值
        # 这个验证将在业务逻辑中处理
        return v


class EmailConfigCreate(EmailConfigBase):
    """创建邮箱配置请求模式"""
    pass


class EmailConfigUpdate(BaseModel):
    """更新邮箱配置请求模式"""
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_use_tls: Optional[bool] = None
    smtp_use_ssl: Optional[bool] = None
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    from_email: Optional[str] = None
    from_name: Optional[str] = None
    config_name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None

    @field_validator('smtp_port')
    @classmethod
    def validate_port(cls, v):
        if v is not None and not 1 <= v <= 65535:
            raise ValueError('端口号必须在1-65535之间')
        return v


class EmailConfigResponse(EmailConfigBase):
    """邮箱配置响应模式"""
    id: int
    last_test_at: Optional[str] = None
    test_status: Optional[str] = None
    test_message: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    # 隐藏密码
    smtp_password: str = "******"

    class Config:
        from_attributes = True


class EmailConfigDetail(EmailConfigResponse):
    """邮箱配置详情模式（包含密码）"""
    smtp_password: str

    class Config:
        from_attributes = True


class EmailTestRequest(BaseModel):
    """邮箱测试请求模式"""
    test_email: EmailStr
    test_subject: str = "邮箱配置测试"
    test_content: str = "这是一封测试邮件，用于验证邮箱配置是否正确。"


class EmailTestResponse(BaseModel):
    """邮箱测试响应模式"""
    success: bool
    message: str
    test_time: str


class EmailConfigListQuery(BaseModel):
    """邮箱配置列表查询模式"""
    page: int = 1
    page_size: int = 20
    config_name: Optional[str] = None
    smtp_host: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class EmailConfigListResponse(BaseModel):
    """邮箱配置列表响应模式"""
    items: list[EmailConfigResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class SetDefaultConfigRequest(BaseModel):
    """设置默认配置请求模式"""
    config_id: int
