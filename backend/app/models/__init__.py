# 数据模型模块

from .base import BaseModel, Base
from .user import User, UserRole, UserStatus
from .server import Server, ServerStatus
from .order import Order, OrderStatus, PaymentMethod
from .frp_config import FrpConfig, FrpPort, FrpLocalConfig
from .frp_proxy_server import FrpProxyServer
from .datadict import DataDict, DataDictList
from .payment_config import PaymentConfig, PaymentType
from .payment_channel import PaymentChannel, PaymentChannelType
# PaymentChannel已废弃，使用PaymentConfig替代
# from .payment_channel import PaymentChannel, PaymentChannelType, PaymentChannelStatus
from .system import (
    BalanceLog, BalanceLogType,
    # AuditLog,  # 已删除
    SystemConfig,
    # EmailTemplate,  # 已删除
    # ServerMonitor  # 已删除
)
from .scheduled_task import ScheduledTask, TaskExecutionLog, TaskStatus, TaskType
from .install_task import InstallTask, InstallTaskLog, InstallTaskStatus, InstallTaskType
from .support_config import SupportConfig
from .payment import Payment, PaymentStatus
from .email_config import EmailConfig

__all__ = [
    # 基础
    "BaseModel", "Base",

    # 用户相关
    "User", "UserRole", "UserStatus",

    # 服务器相关
    "Server", "ServerStatus",

    # 订单相关
    "Order", "OrderStatus", "PaymentMethod",

    # FRP配置相关
    "FrpConfig", "FrpPort", "FrpLocalConfig", "FrpProxyServer",

    # 数据字典相关
    "DataDict", "DataDictList",

    # 系统相关
    "BalanceLog", "BalanceLogType",
    # "AuditLog",  # 已删除
    "SystemConfig",
    # "EmailTemplate",  # 已删除
    # "ServerMonitor",  # 已删除

    # 定时任务相关
    "ScheduledTask", "TaskExecutionLog", "TaskStatus", "TaskType",

    # 安装任务相关
    "InstallTask", "InstallTaskLog", "InstallTaskStatus", "InstallTaskType",

    # 支持配置相关
    "SupportConfig",

    # 支付相关
    "PaymentConfig", "PaymentType", "Payment", "PaymentStatus",
    # "PaymentChannel", "PaymentChannelType", "PaymentChannelStatus",  # 已废弃

    # 邮箱配置相关
    "EmailConfig",
]
