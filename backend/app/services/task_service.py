"""
定时任务服务
"""
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models import (
    ScheduledTask, TaskExecutionLog, TaskStatus, TaskType,
    FrpConfig, FrpLocalConfig, User, Server
)
from app.core.database import get_db


class TaskService:
    """定时任务服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def execute_delete_expired_channels_task(self, task: ScheduledTask) -> Dict[str, Any]:
        """
        执行删除过期通道任务
        删除该管理员对应的服务器所有过期2天的通道数据
        """
        start_time = datetime.now()
        result = {
            "status": "success",
            "processed_count": 0,
            "success_count": 0,
            "failed_count": 0,
            "details": []
        }
        
        try:
            # 计算过期时间点（2天前）
            expiry_cutoff = datetime.now() - timedelta(days=2)
            
            # 获取该管理员的所有服务器
            admin_servers = self.db.query(Server).filter(
                Server.owner_id == task.admin_id
            ).all()
            
            if not admin_servers:
                result["details"].append({
                    "message": f"管理员 {task.admin_id} 没有关联的服务器",
                    "status": "no_servers"
                })
                return result
            
            server_ids = [server.id for server in admin_servers]
            
            # 查找这些服务器上过期的套餐配置
            expired_configs = self.db.query(FrpConfig).filter(
                and_(
                    FrpConfig.status == 'expired',
                    FrpConfig.mdate < expiry_cutoff,
                    FrpConfig.server_id.in_(server_ids)
                )
            ).all()
            
            result["processed_count"] = len(expired_configs)
            
            for config in expired_configs:
                try:
                    # 查找该套餐的所有通道
                    channels = self.db.query(FrpLocalConfig).filter(
                        FrpLocalConfig.package_code == str(config.id)
                    ).all()
                    
                    channel_count = len(channels)
                    if channel_count > 0:
                        # 删除通道数据
                        for channel in channels:
                            self.db.delete(channel)
                        
                        self.db.commit()
                        result["success_count"] += 1
                        result["details"].append({
                            "config_id": config.id,
                            "username": config.username,
                            "server_id": config.server_id,
                            "expired_date": config.mdate.isoformat() if config.mdate else None,
                            "deleted_channels": channel_count,
                            "status": "success"
                        })
                    else:
                        result["details"].append({
                            "config_id": config.id,
                            "username": config.username,
                            "server_id": config.server_id,
                            "expired_date": config.mdate.isoformat() if config.mdate else None,
                            "deleted_channels": 0,
                            "status": "no_channels"
                        })
                        
                except Exception as e:
                    result["failed_count"] += 1
                    result["details"].append({
                        "config_id": config.id,
                        "username": getattr(config, 'username', 'unknown'),
                        "server_id": getattr(config, 'server_id', 'unknown'),
                        "error": str(e),
                        "status": "failed"
                    })
                    self.db.rollback()
            
            # 更新任务统计
            task.total_runs += 1
            task.success_runs += 1
            task.last_run_at = start_time
            task.last_run_status = "success"
            task.last_run_result = json.dumps(result, ensure_ascii=False)
            task.last_run_duration = int((datetime.now() - start_time).total_seconds())
            
            self.db.commit()
            
        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            
            # 更新任务统计
            task.total_runs += 1
            task.failed_runs += 1
            task.last_run_at = start_time
            task.last_run_status = "error"
            task.last_run_result = json.dumps(result, ensure_ascii=False)
            task.last_run_duration = int((datetime.now() - start_time).total_seconds())
            
            self.db.commit()
        
        return result

    def execute_update_expired_packages_task(self, task: ScheduledTask) -> Dict[str, Any]:
        """
        执行更新过期套餐状态任务
        将到期日小于当前日期的套餐状态设置为expired
        """
        start_time = datetime.now()
        result = {
            "status": "success",
            "processed_count": 0,
            "success_count": 0,
            "failed_count": 0,
            "details": []
        }

        try:
            # 获取当前日期（只比较日期，不包含时间）
            today = datetime.now().date()

            # 获取该管理员的所有服务器
            admin_servers = self.db.query(Server).filter(
                Server.owner_id == task.admin_id
            ).all()

            if not admin_servers:
                result["details"].append({
                    "message": f"管理员 {task.admin_id} 没有关联的服务器",
                    "status": "no_servers"
                })
                return result

            server_ids = [server.id for server in admin_servers]

            # 查找这些服务器上需要更新状态的套餐配置
            # 条件：状态不是expired且到期日期小于今天
            expired_configs = self.db.query(FrpConfig).filter(
                and_(
                    FrpConfig.status != 'expired',  # 状态不是已过期
                    FrpConfig.mdate.isnot(None),    # 有到期日期
                    FrpConfig.server_id.in_(server_ids)  # 属于管理员的服务器
                )
            ).all()

            # 过滤出真正过期的配置（需要解析日期字符串）
            configs_to_update = []
            for config in expired_configs:
                try:
                    if config.mdate:
                        # 解析到期日期字符串
                        if isinstance(config.mdate, str):
                            expire_date = datetime.strptime(config.mdate, '%Y-%m-%d').date()
                        else:
                            expire_date = config.mdate

                        # 检查是否已过期
                        if expire_date < today:
                            configs_to_update.append(config)
                except ValueError as e:
                    result["details"].append({
                        "config_id": config.id,
                        "username": config.username,
                        "error": f"日期格式错误: {config.mdate}",
                        "status": "date_parse_error"
                    })
                    result["failed_count"] += 1

            result["processed_count"] = len(configs_to_update)

            # 更新过期套餐的状态
            for config in configs_to_update:
                try:
                    old_status = config.status
                    config.status = 'expired'

                    self.db.commit()
                    result["success_count"] += 1
                    result["details"].append({
                        "config_id": config.id,
                        "username": config.username,
                        "server_id": config.server_id,
                        "expire_date": config.mdate,
                        "old_status": old_status,
                        "new_status": "expired",
                        "status": "success"
                    })

                except Exception as e:
                    result["failed_count"] += 1
                    result["details"].append({
                        "config_id": config.id,
                        "username": getattr(config, 'username', 'unknown'),
                        "server_id": getattr(config, 'server_id', 'unknown'),
                        "error": str(e),
                        "status": "failed"
                    })
                    self.db.rollback()

            # 更新任务统计
            task.total_runs += 1
            task.success_runs += 1
            task.last_run_at = start_time
            task.last_run_status = "success"
            task.last_run_result = json.dumps(result, ensure_ascii=False)
            task.last_run_duration = int((datetime.now() - start_time).total_seconds())

            self.db.commit()

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

            # 更新任务统计
            task.total_runs += 1
            task.failed_runs += 1
            task.last_run_at = start_time
            task.last_run_status = "error"
            task.last_run_result = json.dumps(result, ensure_ascii=False)
            task.last_run_duration = int((datetime.now() - start_time).total_seconds())

            self.db.commit()

        return result

    def execute_task_manually(self, task_id: int) -> Dict[str, Any]:
        """手动执行任务"""
        task = self.db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
        if not task:
            return {"status": "error", "message": "任务不存在"}
        
        # 记录执行日志
        log = TaskExecutionLog(
            task_id=task.id,
            task_name=task.name,
            started_at=datetime.now(),
            status="running"
        )
        self.db.add(log)
        self.db.commit()
        
        try:
            # 根据任务类型执行对应的任务
            if task.task_type == TaskType.DELETE_EXPIRED_CHANNELS:
                result = self.execute_delete_expired_channels_task(task)
            elif task.task_type == TaskType.UPDATE_EXPIRED_PACKAGES:
                result = self.execute_update_expired_packages_task(task)
            else:
                result = {"status": "error", "message": f"未知的任务类型: {task.task_type}"}
            
            # 更新执行日志
            log.finished_at = datetime.now()
            log.duration = int((log.finished_at - log.started_at).total_seconds())
            log.status = result["status"]
            log.result = json.dumps(result, ensure_ascii=False)
            log.processed_count = result.get("processed_count", 0)
            log.success_count = result.get("success_count", 0)
            log.failed_count = result.get("failed_count", 0)
            
            if result["status"] == "error":
                log.error_message = result.get("error", "未知错误")
            
            self.db.commit()
            
            return result
            
        except Exception as e:
            # 更新执行日志
            log.finished_at = datetime.now()
            log.duration = int((log.finished_at - log.started_at).total_seconds())
            log.status = "error"
            log.error_message = str(e)
            
            self.db.commit()
            
            return {"status": "error", "message": str(e)}
    
    def get_task_statistics(self, task_id: int) -> Dict[str, Any]:
        """获取任务统计信息"""
        task = self.db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
        if not task:
            return {}
        
        # 获取最近10次执行日志
        recent_logs = self.db.query(TaskExecutionLog).filter(
            TaskExecutionLog.task_id == task_id
        ).order_by(TaskExecutionLog.started_at.desc()).limit(10).all()
        
        return {
            "task_info": {
                "id": task.id,
                "name": task.name,
                "status": task.status,
                "total_runs": task.total_runs,
                "success_runs": task.success_runs,
                "failed_runs": task.failed_runs,
                "last_run_at": task.last_run_at.isoformat() if task.last_run_at else None,
                "last_run_status": task.last_run_status,
                "last_run_duration": task.last_run_duration,
                "next_run_at": task.next_run_at.isoformat() if task.next_run_at else None
            },
            "recent_logs": [
                {
                    "id": log.id,
                    "started_at": log.started_at.isoformat(),
                    "finished_at": log.finished_at.isoformat() if log.finished_at else None,
                    "duration": log.duration,
                    "status": log.status,
                    "processed_count": log.processed_count,
                    "success_count": log.success_count,
                    "failed_count": log.failed_count,
                    "error_message": log.error_message
                }
                for log in recent_logs
            ]
        }


def get_task_service(db: Session = None) -> TaskService:
    """获取任务服务实例"""
    if db is None:
        db = next(get_db())
    return TaskService(db)
