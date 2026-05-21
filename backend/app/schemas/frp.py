"""
FRP相关的Pydantic模型
"""
from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime


# FRP配置信息相关Schema
class FrpConfigBase(BaseModel):
    """FRP配置基础模型"""
    user_id: str
    username: Optional[str] = None
    password: str
    server_id: int
    vdate: Optional[str] = None
    mdate: Optional[str] = None
    resone: Optional[str] = None
    status: str = 'active'


class FrpConfigCreate(FrpConfigBase):
    """创建FRP配置"""
    pass


class FrpConfigUpdate(BaseModel):
    """更新FRP配置"""
    username: Optional[str] = None
    password: Optional[str] = None
    vdate: Optional[str] = None
    mdate: Optional[str] = None
    resone: Optional[str] = None
    status: Optional[str] = None


class FrpConfigResponse(FrpConfigBase):
    """FRP配置响应"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FrpConfigListResponse(BaseModel):
    """FRP配置列表响应"""
    total: int
    items: List[FrpConfigResponse]


# FRP端口信息相关Schema
class FrpPortBase(BaseModel):
    """FRP端口基础模型"""
    port: int
    
    @validator('port')
    def validate_port(cls, v):
        if v < 1 or v > 65535:
            raise ValueError('端口号必须在1-65535之间')
        return v


class FrpPortCreate(FrpPortBase):
    """创建FRP端口"""
    config_id: int


class FrpPortResponse(FrpPortBase):
    """FRP端口响应"""
    id: int
    config_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FrpPortListResponse(BaseModel):
    """FRP端口列表响应"""
    total: int
    items: List[FrpPortResponse]





class ConfigPackageRequest(BaseModel):
    """配置包请求"""
    server_id: int
    user_id: str
    platform: str = 'windows'
    
    @validator('platform')
    def validate_platform(cls, v):
        allowed_platforms = ['windows', 'linux', 'macos']
        if v not in allowed_platforms:
            raise ValueError(f'平台必须是以下之一: {", ".join(allowed_platforms)}')
        return v


# 批量操作相关Schema
class BatchPortCreate(BaseModel):
    """批量创建端口"""
    config_id: int
    ports: List[int]
    
    @validator('ports')
    def validate_ports(cls, v):
        if not v:
            raise ValueError('端口列表不能为空')
        for port in v:
            if port < 1 or port > 65535:
                raise ValueError(f'端口号 {port} 必须在1-65535之间')
        return v


class BatchOperationResponse(BaseModel):
    """批量操作响应"""
    success_count: int
    failed_count: int
    errors: List[str] = []


# 统计信息相关Schema
class FrpStatistics(BaseModel):
    """FRP统计信息"""
    total_configs: int
    active_configs: int
    expired_configs: int
    total_ports: int
    servers_count: int
    users_count: int


class ServerFrpInfo(BaseModel):
    """服务器FRP信息"""
    server_id: int
    server_name: str
    total_configs: int
    active_configs: int
    total_ports: int
    last_check: Optional[str] = None


# 配置验证相关Schema
class ConfigValidationRequest(BaseModel):
    """配置验证请求"""
    server_id: int
    protocol: str
    remote_port: Optional[int] = None
    custom_domain: Optional[str] = None


class ConfigValidationResponse(BaseModel):
    """配置验证响应"""
    is_valid: bool
    message: str
    conflicts: List[dict] = []


# 配置导入导出相关Schema
class ConfigExportRequest(BaseModel):
    """配置导出请求"""
    server_ids: List[int]
    include_passwords: bool = False


class ConfigImportRequest(BaseModel):
    """配置导入请求"""
    configs: List[dict]
    overwrite_existing: bool = False


class ConfigImportResponse(BaseModel):
    """配置导入响应"""
    imported_count: int
    skipped_count: int
    error_count: int
    errors: List[str] = []
