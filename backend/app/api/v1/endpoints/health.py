"""
健康检查端点
提供系统健康状态检查功能
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import redis
import psutil
import time
from datetime import datetime
from typing import Dict, Any

from app.core.database import get_db
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    基础健康检查
    返回简单的健康状态
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "FRP Collect API",
        "version": "2.0.0"
    }


@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    详细健康检查
    检查数据库、Redis、系统资源等
    """
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "FRP Collect API",
        "version": "2.0.0",
        "checks": {}
    }
    
    overall_healthy = True
    
    # 检查数据库连接
    try:
        start_time = time.time()
        db.execute(text("SELECT 1"))
        db_response_time = (time.time() - start_time) * 1000
        
        health_status["checks"]["database"] = {
            "status": "healthy",
            "response_time_ms": round(db_response_time, 2),
            "connection": "active"
        }
    except Exception as e:
        overall_healthy = False
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "error": str(e),
            "connection": "failed"
        }
    
    # 检查Redis连接
    try:
        start_time = time.time()
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB
        )
        redis_client.ping()
        redis_response_time = (time.time() - start_time) * 1000
        
        # 获取Redis信息
        redis_info = redis_client.info()
        
        health_status["checks"]["redis"] = {
            "status": "healthy",
            "response_time_ms": round(redis_response_time, 2),
            "connection": "active",
            "memory_usage": redis_info.get("used_memory_human", "unknown"),
            "connected_clients": redis_info.get("connected_clients", 0)
        }
    except Exception as e:
        overall_healthy = False
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "error": str(e),
            "connection": "failed"
        }
    
    # 检查系统资源
    try:
        # CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # 内存使用情况
        memory = psutil.virtual_memory()
        
        # 磁盘使用情况
        disk = psutil.disk_usage('/')
        
        # 网络统计
        network = psutil.net_io_counters()
        
        health_status["checks"]["system"] = {
            "status": "healthy",
            "cpu": {
                "usage_percent": cpu_percent,
                "count": psutil.cpu_count()
            },
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent,
                "used": memory.used
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            },
            "network": {
                "bytes_sent": network.bytes_sent,
                "bytes_recv": network.bytes_recv,
                "packets_sent": network.packets_sent,
                "packets_recv": network.packets_recv
            }
        }
        
        # 检查资源使用是否过高
        if cpu_percent > 90:
            health_status["checks"]["system"]["warnings"] = health_status["checks"]["system"].get("warnings", [])
            health_status["checks"]["system"]["warnings"].append("High CPU usage")
        
        if memory.percent > 90:
            health_status["checks"]["system"]["warnings"] = health_status["checks"]["system"].get("warnings", [])
            health_status["checks"]["system"]["warnings"].append("High memory usage")
        
        if (disk.used / disk.total) * 100 > 90:
            health_status["checks"]["system"]["warnings"] = health_status["checks"]["system"].get("warnings", [])
            health_status["checks"]["system"]["warnings"].append("High disk usage")
            
    except Exception as e:
        health_status["checks"]["system"] = {
            "status": "error",
            "error": str(e)
        }
    
    # 检查应用配置
    try:
        health_status["checks"]["configuration"] = {
            "status": "healthy",
            "environment": settings.ENVIRONMENT,
            "debug": settings.DEBUG,
            "database_url": f"mysql://{settings.DB_USER}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}",
            "redis_url": f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
        }
    except Exception as e:
        health_status["checks"]["configuration"] = {
            "status": "error",
            "error": str(e)
        }
    
    # 设置总体状态
    health_status["status"] = "healthy" if overall_healthy else "unhealthy"
    
    # 如果不健康，返回503状态码
    if not overall_healthy:
        raise HTTPException(status_code=503, detail=health_status)
    
    return health_status


@router.get("/health/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """
    就绪检查
    检查服务是否准备好接收请求
    """
    try:
        # 检查数据库连接
        db.execute(text("SELECT 1"))
        
        # 检查Redis连接
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB
        )
        redis_client.ping()
        
        return {
            "status": "ready",
            "timestamp": datetime.utcnow().isoformat(),
            "message": "Service is ready to accept requests"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
                "message": "Service is not ready to accept requests"
            }
        )


@router.get("/health/live")
async def liveness_check():
    """
    存活检查
    检查服务是否还活着
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
        "message": "Service is alive"
    }


@router.get("/version")
async def version_info():
    """
    版本信息
    """
    return {
        "service": "FRP Collect API",
        "version": "2.0.0",
        "build_date": "2024-01-15",
        "python_version": "3.11+",
        "framework": "FastAPI",
        "database": "MySQL 8.0",
        "cache": "Redis 7",
        "environment": settings.ENVIRONMENT
    }
