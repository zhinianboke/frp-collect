"""
安装任务模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum as SQLEnum, JSON
from sqlalchemy.sql import func
from enum import Enum
from app.models.base import Base


class InstallTaskStatus(str, Enum):
    """安装任务状态枚举"""
    PENDING = "PENDING"      # 等待中
    RUNNING = "RUNNING"      # 运行中
    SUCCESS = "SUCCESS"      # 成功
    FAILED = "FAILED"        # 失败
    CANCELLED = "CANCELLED"  # 已取消


class InstallTaskType(str, Enum):
    """安装任务类型枚举"""
    FRPS = "FRPS"                    # FRPS服务器安装
    XIANYU = "XIANYU"                # 闲鱼自动回复安装
    CUSTOM = "CUSTOM"                # 自定义安装


class InstallTask(Base):
    """安装任务表"""
    __tablename__ = "frp_install_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(36), unique=True, nullable=False, index=True, comment="任务UUID")
    user_id = Column(Integer, nullable=False, comment="创建用户ID")
    
    # 任务信息
    task_type = Column(SQLEnum(InstallTaskType, values_callable=lambda x: [e.value for e in x]), nullable=False, comment="任务类型")
    task_name = Column(String(200), nullable=False, comment="任务名称")
    description = Column(Text, comment="任务描述")
    
    # 服务器信息
    host = Column(String(100), nullable=False, comment="目标主机")
    port = Column(Integer, default=22, comment="SSH端口")
    username = Column(String(50), nullable=False, comment="SSH用户名")
    install_path = Column(String(200), comment="安装路径")
    
    # 任务状态
    status = Column(SQLEnum(InstallTaskStatus, values_callable=lambda x: [e.value for e in x]), default=InstallTaskStatus.PENDING, comment="任务状态")
    progress = Column(Integer, default=0, comment="进度百分比")
    
    # 执行信息
    started_at = Column(DateTime, comment="开始时间")
    finished_at = Column(DateTime, comment="结束时间")
    duration = Column(Integer, comment="执行耗时(秒)")
    
    # 结果信息
    success = Column(Boolean, default=False, comment="是否成功")
    error_message = Column(Text, comment="错误信息")
    result_data = Column(JSON, comment="结果数据")
    
    # 日志信息
    logs = Column(JSON, comment="执行日志")
    
    # 配置信息
    config = Column(JSON, comment="任务配置")
    
    # 时间戳
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")


class InstallTaskLog(Base):
    """安装任务日志表"""
    __tablename__ = "frp_install_task_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(36), nullable=False, index=True, comment="任务UUID")
    
    # 日志信息
    log_level = Column(String(20), default="INFO", comment="日志级别")
    message = Column(Text, nullable=False, comment="日志消息")
    timestamp = Column(DateTime, default=func.now(), comment="日志时间")
    
    # 额外信息
    step = Column(String(100), comment="执行步骤")
    details = Column(JSON, comment="详细信息")
    
    # 时间戳
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
