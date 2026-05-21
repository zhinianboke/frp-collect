"""
初始化定时任务
"""
from sqlalchemy.orm import Session
from app.models import ScheduledTask, TaskType, TaskStatus, User, UserRole
from app.core.database import get_db


def init_default_scheduled_tasks():
    """初始化默认的定时任务"""
    db = next(get_db())
    
    try:
        # 获取所有管理员用户
        admin_users = db.query(User).filter(User.role == UserRole.ADMIN).all()
        
        for admin in admin_users:
            # 检查是否已存在删除过期通道的任务
            existing_task = db.query(ScheduledTask).filter(
                ScheduledTask.admin_id == admin.id,
                ScheduledTask.task_type == TaskType.DELETE_EXPIRED_CHANNELS
            ).first()
            
            if not existing_task:
                # 创建删除过期通道任务
                task = ScheduledTask(
                    admin_id=admin.id,
                    name=f"删除过期通道数据 - {admin.username}",
                    task_type=TaskType.DELETE_EXPIRED_CHANNELS,
                    description="删除该管理员对应服务器的过期2天的通道数据",
                    cron_expression="0 2 * * *",  # 每天凌晨2点执行
                    status=TaskStatus.DISABLED,
                    config='{"expiry_days": 2}'
                )
                db.add(task)
                print(f"为管理员 {admin.username} 创建删除过期通道任务")
        
        db.commit()
        print("定时任务初始化完成")
        
    except Exception as e:
        print(f"初始化定时任务失败: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_default_scheduled_tasks()
