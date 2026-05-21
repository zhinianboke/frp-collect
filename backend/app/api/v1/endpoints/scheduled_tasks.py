"""
定时任务管理API端点
"""
import json
from typing import Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.models import User, ScheduledTask, TaskExecutionLog, TaskStatus, TaskType
from app.utils.dependencies import get_current_active_user
from app.services.task_service import get_task_service

router = APIRouter()


def check_admin_permission(current_user: User):
    """检查管理员权限"""
    if not current_user.has_role(['SUPER_ADMIN', 'ADMIN']):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，需要管理员权限"
        )


class TaskCreateRequest(BaseModel):
    """创建任务请求"""
    name: str
    task_type: TaskType
    description: str = ""
    cron_expression: str
    config: dict = {}


class TaskUpdateRequest(BaseModel):
    """更新任务请求"""
    name: str = None
    description: str = None
    cron_expression: str = None
    status: TaskStatus = None
    config: dict = None


@router.get("")
def get_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: TaskStatus = Query(None),
    task_type: TaskType = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取定时任务列表"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    # 只显示当前管理员的任务
    query = db.query(ScheduledTask).filter(ScheduledTask.admin_id == current_user.id)
    
    # 筛选条件
    if status:
        query = query.filter(ScheduledTask.status == status)
    if task_type:
        query = query.filter(ScheduledTask.task_type == task_type)
    
    # 分页
    total = query.count()
    tasks = query.offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "items": [
            {
                "id": task.id,
                "name": task.name,
                "task_type": task.task_type,
                "description": task.description,
                "cron_expression": task.cron_expression,
                "status": task.status,
                "total_runs": task.total_runs,
                "success_runs": task.success_runs,
                "failed_runs": task.failed_runs,
                "last_run_at": task.last_run_at.isoformat() if task.last_run_at else None,
                "last_run_status": task.last_run_status,
                "last_run_duration": task.last_run_duration,
                "next_run_at": task.next_run_at.isoformat() if task.next_run_at else None,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
            for task in tasks
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }


@router.post("")
def create_task(
    request: TaskCreateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建定时任务"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    # 检查任务名称是否重复
    existing_task = db.query(ScheduledTask).filter(
        ScheduledTask.admin_id == current_user.id,
        ScheduledTask.name == request.name
    ).first()
    if existing_task:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="任务名称已存在"
        )
    
    # 创建任务
    task = ScheduledTask(
        admin_id=current_user.id,
        name=request.name,
        task_type=request.task_type,
        description=request.description,
        cron_expression=request.cron_expression,
        config=json.dumps(request.config, ensure_ascii=False) if request.config else None,
        status=TaskStatus.DISABLED
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return {
        "id": task.id,
        "name": task.name,
        "task_type": task.task_type,
        "status": task.status,
        "message": "任务创建成功"
    }


@router.get("/{task_id}")
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取任务详情"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    # 获取任务统计信息
    task_service = get_task_service(db)
    statistics = task_service.get_task_statistics(task_id)
    
    return {
        "id": task.id,
        "name": task.name,
        "task_type": task.task_type,
        "description": task.description,
        "cron_expression": task.cron_expression,
        "status": task.status,
        "config": json.loads(task.config) if task.config else {},
        "total_runs": task.total_runs,
        "success_runs": task.success_runs,
        "failed_runs": task.failed_runs,
        "last_run_at": task.last_run_at.isoformat() if task.last_run_at else None,
        "last_run_status": task.last_run_status,
        "last_run_result": json.loads(task.last_run_result) if task.last_run_result else None,
        "last_run_duration": task.last_run_duration,
        "next_run_at": task.next_run_at.isoformat() if task.next_run_at else None,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat(),
        "statistics": statistics
    }


@router.put("/{task_id}")
def update_task(
    task_id: int,
    request: TaskUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新任务"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    # 更新字段
    if request.name is not None:
        # 检查名称是否重复
        existing_task = db.query(ScheduledTask).filter(
            ScheduledTask.admin_id == current_user.id,
            ScheduledTask.name == request.name,
            ScheduledTask.id != task_id
        ).first()
        if existing_task:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="任务名称已存在"
            )
        task.name = request.name
    
    if request.description is not None:
        task.description = request.description
    if request.cron_expression is not None:
        task.cron_expression = request.cron_expression
    if request.status is not None:
        task.status = request.status
    if request.config is not None:
        task.config = json.dumps(request.config, ensure_ascii=False)
    
    task.updated_at = datetime.now()
    db.commit()
    
    return {
        "id": task.id,
        "name": task.name,
        "status": task.status,
        "message": "任务更新成功"
    }


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除任务"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    # 删除相关的执行日志
    db.query(TaskExecutionLog).filter(TaskExecutionLog.task_id == task_id).delete()
    
    # 删除任务
    db.delete(task)
    db.commit()
    
    return {"message": "任务删除成功"}


@router.post("/{task_id}/execute")
def execute_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """手动执行任务"""
    
    # 检查管理员权限
    check_admin_permission(current_user)
    
    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    # 执行任务
    task_service = get_task_service(db)
    result = task_service.execute_task_manually(task_id)
    
    return {
        "task_id": task_id,
        "task_name": task.name,
        "execution_result": result,
        "message": "任务执行完成"
    }


@router.post("/{task_id}/enable")
def enable_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """启用任务"""

    # 检查管理员权限
    check_admin_permission(current_user)

    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )

    task.status = TaskStatus.ENABLED
    task.updated_at = datetime.now()
    db.commit()

    return {
        "task_id": task_id,
        "status": task.status,
        "message": "任务已启用"
    }


@router.post("/{task_id}/disable")
def disable_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """停用任务"""

    # 检查管理员权限
    check_admin_permission(current_user)

    task = db.query(ScheduledTask).filter(
        ScheduledTask.id == task_id,
        ScheduledTask.admin_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )

    task.status = TaskStatus.DISABLED
    task.updated_at = datetime.now()
    db.commit()

    return {
        "task_id": task_id,
        "status": task.status,
        "message": "任务已停用"
    }
