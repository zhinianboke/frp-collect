"""
定时任务模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from enum import Enum
from app.models.base import Base


class TaskStatus(str, Enum):
    """任务状态枚举"""
    ENABLED = "ENABLED"      # 启用
    DISABLED = "DISABLED"    # 停用
    RUNNING = "RUNNING"      # 运行中
    ERROR = "ERROR"          # 错误


class TaskType(str, Enum):
    """任务类型枚举"""
    DELETE_EXPIRED_CHANNELS = "DELETE_EXPIRED_CHANNELS"  # 删除过期通道
    UPDATE_EXPIRED_PACKAGES = "UPDATE_EXPIRED_PACKAGES"  # 更新过期套餐状态
    CLEANUP_TEMP_FILES = "CLEANUP_TEMP_FILES"            # 清理临时文件
    BACKUP_DATABASE = "BACKUP_DATABASE"                  # 数据库备份


class ScheduledTask(Base):
    """定时任务表"""
    __tablename__ = "frp_scheduled_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, nullable=False, comment="管理员ID")
    name = Column(String(100), nullable=False, comment="任务名称")
    task_type = Column(SQLEnum(TaskType, values_callable=lambda x: [e.value for e in x]), nullable=False, comment="任务类型")
    description = Column(Text, comment="任务描述")
    cron_expression = Column(String(100), nullable=False, comment="Cron表达式")
    status = Column(SQLEnum(TaskStatus, values_callable=lambda x: [e.value for e in x]), default=TaskStatus.DISABLED, comment="任务状态")
    
    # 执行统计
    total_runs = Column(Integer, default=0, comment="总执行次数")
    success_runs = Column(Integer, default=0, comment="成功执行次数")
    failed_runs = Column(Integer, default=0, comment="失败执行次数")
    
    # 最后执行信息
    last_run_at = Column(DateTime, comment="最后执行时间")
    last_run_status = Column(String(20), comment="最后执行状态")
    last_run_result = Column(Text, comment="最后执行结果")
    last_run_duration = Column(Integer, comment="最后执行耗时(秒)")
    
    # 下次执行时间
    next_run_at = Column(DateTime, comment="下次执行时间")
    
    # 任务配置
    config = Column(Text, comment="任务配置(JSON格式)")
    
    # 时间戳
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")


class TaskExecutionLog(Base):
    """任务执行日志表"""
    __tablename__ = "frp_task_execution_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, nullable=False, comment="任务ID")
    task_name = Column(String(100), nullable=False, comment="任务名称")
    
    # 执行信息
    started_at = Column(DateTime, default=func.now(), comment="开始时间")
    finished_at = Column(DateTime, comment="结束时间")
    duration = Column(Integer, comment="执行耗时(秒)")
    status = Column(String(20), nullable=False, comment="执行状态")
    
    # 执行结果
    result = Column(Text, comment="执行结果")
    error_message = Column(Text, comment="错误信息")
    
    # 执行统计
    processed_count = Column(Integer, default=0, comment="处理数量")
    success_count = Column(Integer, default=0, comment="成功数量")
    failed_count = Column(Integer, default=0, comment="失败数量")
    
    # 时间戳
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
