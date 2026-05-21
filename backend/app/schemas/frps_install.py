"""
FRPS安装相关的Pydantic模式
"""
from typing import Optional
from pydantic import BaseModel, validator
import ipaddress


class SSHTestRequest(BaseModel):
    """SSH连接测试请求"""
    host: str
    port: int = 22
    username: str
    password: str

    @validator('host')
    def validate_host(cls, v):
        """验证主机地址"""
        if not v:
            raise ValueError('主机地址不能为空')
        
        # 尝试验证IP地址格式
        try:
            ipaddress.ip_address(v)
        except ValueError:
            # 如果不是IP地址，检查是否是有效的域名格式
            if not v.replace('.', '').replace('-', '').replace('_', '').isalnum():
                raise ValueError('主机地址格式不正确')
        return v

    @validator('port')
    def validate_port(cls, v):
        """验证端口号"""
        if not 1 <= v <= 65535:
            raise ValueError('端口号必须在1-65535之间')
        return v

    @validator('username')
    def validate_username(cls, v):
        """验证用户名"""
        if not v or len(v.strip()) == 0:
            raise ValueError('用户名不能为空')
        return v.strip()

    @validator('password')
    def validate_password(cls, v):
        """验证密码"""
        if not v:
            raise ValueError('密码不能为空')
        return v


class SSHTestResponse(BaseModel):
    """SSH连接测试响应"""
    success: bool
    message: str
    response_time: Optional[int] = None  # 响应时间(毫秒)
    server_info: Optional[dict] = None   # 服务器信息


class FrpsInstallRequest(BaseModel):
    """FRPS安装请求"""
    host: str
    port: int = 22
    username: str
    password: str
    frp_dashboard_user: Optional[str] = "admin"  # FRP面板用户名
    frp_dashboard_pwd: Optional[str] = "admin123"  # FRP面板密码
    install_path: Optional[str] = "/opt/frp"  # 安装路径
    
    @validator('host')
    def validate_host(cls, v):
        """验证主机地址"""
        if not v:
            raise ValueError('主机地址不能为空')
        
        # 尝试验证IP地址格式
        try:
            ipaddress.ip_address(v)
        except ValueError:
            # 如果不是IP地址，检查是否是有效的域名格式
            if not v.replace('.', '').replace('-', '').replace('_', '').isalnum():
                raise ValueError('主机地址格式不正确')
        return v

    @validator('port')
    def validate_port(cls, v):
        """验证端口号"""
        if not 1 <= v <= 65535:
            raise ValueError('端口号必须在1-65535之间')
        return v

    @validator('username')
    def validate_username(cls, v):
        """验证用户名"""
        if not v or len(v.strip()) == 0:
            raise ValueError('用户名不能为空')
        return v.strip()

    @validator('password')
    def validate_password(cls, v):
        """验证密码"""
        if not v:
            raise ValueError('密码不能为空')
        return v

    @validator('install_path')
    def validate_install_path(cls, v):
        """验证安装路径"""
        if v and not v.startswith('/'):
            raise ValueError('安装路径必须是绝对路径')
        return v or "/opt/frp"


class FrpsInstallResponse(BaseModel):
    """FRPS安装响应"""
    success: bool
    message: str
    install_id: Optional[str] = None  # 安装任务ID，用于获取实时日志
    log_url: Optional[str] = None     # 日志获取URL
