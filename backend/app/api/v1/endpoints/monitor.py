"""
系统监控API端点
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User, Server
from app.utils.dependencies import get_current_active_user, require_admin
from app.services.monitor_service import (
    get_server_monitor_service, 
    get_system_monitor_service,
    get_alert_service
)

router = APIRouter()


@router.get("/system")
def get_system_info(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Any:
    """获取系统信息"""
    
    monitor_service = get_system_monitor_service()
    return monitor_service.get_system_info()


@router.get("/services")
def get_service_status(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务状态"""
    
    monitor_service = get_system_monitor_service()
    return monitor_service.get_service_status()


@router.get("/servers")
def get_servers_status(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器状态"""
    
    monitor_service = get_server_monitor_service(db)
    
    # 普通用户只能查看自己的服务器
    if not current_user.is_admin():
        servers = db.query(Server).filter(Server.owner_id == current_user.id).all()
        results = []
        for server in servers:
            result = monitor_service.check_server_status(server)
            results.append(result)
        return {"servers": results}
    
    # 管理员可以查看所有服务器
    results = monitor_service.check_all_servers()
    return {"servers": results}


@router.post("/servers/{server_id}/check")
def check_server_status(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """检查指定服务器状态"""
    
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if not current_user.is_admin() and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限检查此服务器"
        )
    
    monitor_service = get_server_monitor_service(db)
    result = monitor_service.check_server_status(server)
    
    return result


@router.get("/servers/{server_id}/statistics")
def get_server_statistics(
    server_id: int,
    hours: int = Query(24, ge=1, le=168, description="统计时间范围(小时)"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器统计信息"""
    
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if not current_user.is_admin() and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限查看此服务器统计"
        )
    
    monitor_service = get_server_monitor_service(db)
    statistics = monitor_service.get_server_statistics(server_id, hours)
    
    return statistics


@router.get("/alerts")
def get_alerts(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Any:
    """获取系统告警"""
    
    alert_service = get_alert_service(db)
    alerts = alert_service.check_alerts()
    
    return {"alerts": alerts}


@router.get("/dashboard")
def get_dashboard_data(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取仪表板数据"""
    
    from app.models import Order, FrpConfig
    from datetime import datetime, timedelta
    
    # 基础统计
    if current_user.is_admin():
        # 管理员看全局数据
        total_servers = db.query(Server).count()
        active_servers = db.query(Server).filter(Server.status == 'active').count()
        total_configs = db.query(FrpConfig).count()
        active_configs = db.query(FrpConfig).filter(FrpConfig.status == 'active').count()
        
        # 今日订单
        today = datetime.now().strftime('%Y-%m-%d')
        today_orders = db.query(Order).filter(Order.created_at >= today).count()
        today_revenue = db.query(Order).filter(
            Order.created_at >= today,
            Order.status == 'paid'
        ).all()
        today_revenue_amount = sum(order.amount for order in today_revenue)
        
    else:
        # 普通用户看自己的数据
        total_servers = db.query(Server).filter(Server.owner_id == current_user.id).count()
        active_servers = db.query(Server).filter(
            Server.owner_id == current_user.id,
            Server.status == 'active'
        ).count()
        
        # 用户的配置数据需要通过订单关联
        user_orders = db.query(Order).filter(Order.user_id == current_user.id).all()
        server_ids = [order.server_id for order in user_orders if order.status == 'active']
        
        total_configs = db.query(FrpConfig).filter(FrpConfig.server_id.in_(server_ids)).count() if server_ids else 0
        active_configs = db.query(FrpConfig).filter(
            FrpConfig.server_id.in_(server_ids),
            FrpConfig.status == 'active'
        ).count() if server_ids else 0
        
        today_orders = 0
        today_revenue_amount = 0
    
    # 系统信息（仅管理员）
    system_info = None
    if current_user.is_admin():
        monitor_service = get_system_monitor_service()
        system_info = monitor_service.get_system_info()
    
    return {
        "statistics": {
            "total_servers": total_servers,
            "active_servers": active_servers,
            "total_configs": total_configs,
            "active_configs": active_configs,
            "today_orders": today_orders,
            "today_revenue": float(today_revenue_amount)
        },
        "system_info": system_info
    }


@router.get("/health")
def health_check() -> Any:
    """健康检查"""
    
    try:
        # 检查数据库连接
        from app.core.database import get_db
        db = next(get_db())
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    from datetime import datetime
    return {
        "status": "healthy" if db_status == "healthy" else "unhealthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "database": db_status,
            "api": "healthy"
        }
    }


@router.get("/metrics")
def get_metrics(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Any:
    """获取系统指标（Prometheus格式）"""
    
    from app.models import Order, FrpConfig
    
    # 基础指标
    total_users = db.query(User).count()
    total_servers = db.query(Server).count()
    active_servers = db.query(Server).filter(Server.status == 'active').count()
    total_orders = db.query(Order).count()
    paid_orders = db.query(Order).filter(Order.status == 'paid').count()
    total_configs = db.query(FrpConfig).count()
    active_configs = db.query(FrpConfig).filter(FrpConfig.status == 'active').count()
    
    # 系统指标
    monitor_service = get_system_monitor_service()
    system_info = monitor_service.get_system_info()
    
    metrics = f"""# HELP frp_users_total Total number of users
# TYPE frp_users_total counter
frp_users_total {total_users}

# HELP frp_servers_total Total number of servers
# TYPE frp_servers_total counter
frp_servers_total {total_servers}

# HELP frp_servers_active Number of active servers
# TYPE frp_servers_active gauge
frp_servers_active {active_servers}

# HELP frp_orders_total Total number of orders
# TYPE frp_orders_total counter
frp_orders_total {total_orders}

# HELP frp_orders_paid Number of paid orders
# TYPE frp_orders_paid counter
frp_orders_paid {paid_orders}

# HELP frp_configs_total Total number of FRP configs
# TYPE frp_configs_total counter
frp_configs_total {total_configs}

# HELP frp_configs_active Number of active FRP configs
# TYPE frp_configs_active gauge
frp_configs_active {active_configs}

# HELP system_cpu_usage_percent CPU usage percentage
# TYPE system_cpu_usage_percent gauge
system_cpu_usage_percent {system_info.get('cpu', {}).get('percent', 0)}

# HELP system_memory_usage_percent Memory usage percentage
# TYPE system_memory_usage_percent gauge
system_memory_usage_percent {system_info.get('memory', {}).get('percent', 0)}

# HELP system_disk_usage_percent Disk usage percentage
# TYPE system_disk_usage_percent gauge
system_disk_usage_percent {system_info.get('disk', {}).get('percent', 0)}
"""
    
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(content=metrics, media_type="text/plain")
