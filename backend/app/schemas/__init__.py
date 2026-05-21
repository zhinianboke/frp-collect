# Pydantic模式模块

from .common import PaginatedResponse, MessageResponse, IDResponse, StatusResponse, BaseFilter, DateRangeFilter
from .auth import LoginRequest, LoginResponse, TokenResponse
from .user import UserCreateRequest, UserUpdateRequest, UserDetail
from .server import ServerCreate, ServerUpdate, ServerDetail
from .frps_install import FrpsInstallRequest, FrpsInstallResponse, SSHTestRequest, SSHTestResponse

__all__ = [
    # 通用模型
    "PaginatedResponse", "MessageResponse", "IDResponse", "StatusResponse",
    "BaseFilter", "DateRangeFilter",

    # 认证模型
    "LoginRequest", "LoginResponse", "TokenResponse",

    # 用户模型
    "UserCreateRequest", "UserUpdateRequest", "UserDetail",

    # 服务器模型
    "ServerCreate", "ServerUpdate", "ServerDetail",

    # FRPS安装模型
    "FrpsInstallRequest", "FrpsInstallResponse", "SSHTestRequest", "SSHTestResponse",
]
