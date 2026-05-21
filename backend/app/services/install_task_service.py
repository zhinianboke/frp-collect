"""
安装任务服务
"""
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models import InstallTask, InstallTaskLog, InstallTaskStatus, InstallTaskType
from app.core.database import get_db


class InstallTaskService:
    """安装任务服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_task(
        self,
        user_id: int,
        task_type: InstallTaskType,
        task_name: str,
        host: str,
        port: int,
        username: str,
        install_path: str = None,
        description: str = None,
        config: Dict[str, Any] = None
    ) -> InstallTask:
        """创建安装任务"""
        
        task_id = str(uuid.uuid4())
        
        task = InstallTask(
            task_id=task_id,
            user_id=user_id,
            task_type=task_type,
            task_name=task_name,
            description=description or f"{task_type.value} 安装任务",
            host=host,
            port=port,
            username=username,
            install_path=install_path,
            status=InstallTaskStatus.PENDING,
            config=config or {},
            logs=[]
        )
        
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        
        return task
    
    def get_task(self, task_id: str) -> Optional[InstallTask]:
        """根据任务ID获取任务"""
        return self.db.query(InstallTask).filter(InstallTask.task_id == task_id).first()
    
    def get_user_tasks(
        self,
        user_id: int,
        task_type: InstallTaskType = None,
        status: InstallTaskStatus = None,
        limit: int = 50
    ) -> List[InstallTask]:
        """获取用户的安装任务列表"""
        
        query = self.db.query(InstallTask).filter(InstallTask.user_id == user_id)
        
        if task_type:
            query = query.filter(InstallTask.task_type == task_type)
        
        if status:
            query = query.filter(InstallTask.status == status)
        
        return query.order_by(InstallTask.created_at.desc()).limit(limit).all()
    
    def update_task_status(
        self,
        task_id: str,
        status: InstallTaskStatus,
        progress: int = None,
        error_message: str = None,
        result_data: Dict[str, Any] = None
    ) -> bool:
        """更新任务状态"""
        
        task = self.get_task(task_id)
        if not task:
            return False
        
        task.status = status
        
        if progress is not None:
            task.progress = progress
        
        if error_message:
            task.error_message = error_message
        
        if result_data:
            task.result_data = result_data
        
        # 更新时间戳
        if status == InstallTaskStatus.RUNNING and not task.started_at:
            task.started_at = datetime.now()
        elif status in [InstallTaskStatus.SUCCESS, InstallTaskStatus.FAILED, InstallTaskStatus.CANCELLED]:
            if not task.finished_at:
                task.finished_at = datetime.now()
            if task.started_at:
                task.duration = int((task.finished_at - task.started_at).total_seconds())
            task.success = (status == InstallTaskStatus.SUCCESS)
        
        self.db.commit()
        return True
    
    def add_log(
        self,
        task_id: str,
        message: str,
        log_level: str = "INFO",
        step: str = None,
        details: Dict[str, Any] = None
    ) -> bool:
        """添加任务日志"""
        
        task = self.get_task(task_id)
        if not task:
            return False
        
        # 添加到任务的日志列表中
        if not task.logs:
            task.logs = []
        
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "level": log_level,
            "message": message,
            "step": step,
            "details": details
        }
        
        task.logs.append(log_entry)

        # 同时创建独立的日志记录
        log = InstallTaskLog(
            task_id=task_id,
            log_level=log_level,
            message=message,
            step=step,
            details=details
        )

        self.db.add(log)

        # 立即提交任务表和日志表的更新
        try:
            self.db.commit()
            self.db.refresh(task)  # 刷新任务对象
        except Exception as e:
            self.db.rollback()
            print(f"日志提交失败: {e}")
            return False

        return True
    
    def get_task_logs(self, task_id: str) -> List[InstallTaskLog]:
        """获取任务日志"""
        return self.db.query(InstallTaskLog).filter(
            InstallTaskLog.task_id == task_id
        ).order_by(InstallTaskLog.created_at.asc()).all()
    
    def delete_task(self, task_id: str) -> bool:
        """删除任务"""
        
        task = self.get_task(task_id)
        if not task:
            return False
        
        # 删除相关日志
        self.db.query(InstallTaskLog).filter(InstallTaskLog.task_id == task_id).delete()
        
        # 删除任务
        self.db.delete(task)
        self.db.commit()
        
        return True
    
    def cleanup_old_tasks(self, days: int = 30) -> int:
        """清理旧任务"""
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # 获取要删除的任务
        old_tasks = self.db.query(InstallTask).filter(
            InstallTask.created_at < cutoff_date
        ).all()
        
        count = 0
        for task in old_tasks:
            # 删除相关日志
            self.db.query(InstallTaskLog).filter(
                InstallTaskLog.task_id == task.task_id
            ).delete()
            
            # 删除任务
            self.db.delete(task)
            count += 1
        
        self.db.commit()
        return count


def get_install_task_service(db: Session = None) -> InstallTaskService:
    """获取安装任务服务实例"""
    if db is None:
        db = next(get_db())
    return InstallTaskService(db)
