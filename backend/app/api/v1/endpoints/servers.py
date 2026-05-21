"""
服务器管理API端点
"""
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.core.database import get_db
from app.models import Server, User, ServerStatus, UserRole, FrpProxyServer
from app.schemas.server import (
    ServerCreate, ServerUpdate, ServerListResponse, ServerListItem,
    ServerDetail, ServerStatsResponse, ServerMonitorResponse
)
from app.utils.dependencies import get_current_active_user, get_admin_user
from app.utils.security import generate_random_string

router = APIRouter()


@router.get("", response_model=ServerListResponse)
def get_servers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    name: str = Query(None),
    region: str = Query(None),
    status: str = Query(None),
    is_proxy: bool = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器列表"""
    print(f"🚀 开始处理服务器列表请求")
    print(f"📊 获取服务器列表 - 用户: {current_user.username}, 页码: {page}, 每页: {page_size}")

    try:
        # 计算skip和limit
        skip = (page - 1) * page_size
        limit = page_size
        print(f"📈 分页参数: skip={skip}, limit={limit}")

        query = db.query(Server)
        print(f"🔍 创建基础查询对象")

        # 根据用户角色过滤数据
        if current_user.role == UserRole.USER:
            # 普通用户的服务器查询逻辑
            if current_user.parent_admin_id:
                # 有关联管理员：查询管理员的服务器 + 管理员已对接且已上架的服务器
                print(f"👥 普通用户查看关联管理员(ID: {current_user.parent_admin_id})的服务器和对接服务器")

                # 子查询：获取管理员已对接且已上架的服务器ID
                proxy_server_ids = db.query(FrpProxyServer.server_id).filter(
                    and_(
                        FrpProxyServer.user_id == current_user.parent_admin_id,  # 管理员对接的
                        FrpProxyServer.is_listed == True  # 已上架的
                    )
                ).subquery()

                # 主查询：管理员自己的服务器 OR 管理员已对接且已上架的服务器
                query = query.filter(
                    or_(
                        Server.owner_id == current_user.parent_admin_id,  # 管理员自己的服务器
                        Server.id.in_(proxy_server_ids)  # 管理员已对接且已上架的服务器
                    )
                )
            else:
                # 没有关联管理员：只查询服务器表中的数据
                print(f"🌍 普通用户查看所有服务器（无关联管理员）")
                # 不添加过滤条件，显示所有服务器
        elif current_user.role == UserRole.ADMIN:
            # 管理员可以看到自己的服务器
            query = query.filter(Server.owner_id == current_user.id)
        elif current_user.role == UserRole.SUPER_ADMIN:
            # 超级管理员可以看到所有服务器
            pass  # 不添加任何过滤条件

        # 名称过滤
        if name:
            query = query.filter(Server.name.contains(name))

        # 地区过滤
        if region:
            query = query.filter(Server.location.contains(region))

        # 状态过滤
        if status:
            if status == "active":
                query = query.filter(Server.status == ServerStatus.ACTIVE)
            elif status == "inactive":
                query = query.filter(Server.status == ServerStatus.INACTIVE)
            elif status == "maintenance":
                query = query.filter(Server.status == ServerStatus.MAINTENANCE)

        # 是否可对接过滤
        if is_proxy is not None:
            query = query.filter(Server.is_proxy == is_proxy)

        # 只显示已上架的服务器（对于普通用户和货源管理）
        if current_user.role == UserRole.USER or is_proxy:
            query = query.filter(Server.is_listed == True)

        # 优化：先获取分页数据，再计算总数
        print(f"📊 开始获取分页数据...")
        servers = query.offset(skip).limit(limit).all()
        print(f"✅ 获取到 {len(servers)} 条服务器记录")

        # 计算总数（如果需要精确分页）
        print(f"🔢 开始计算总数...")
        total = query.count()
        print(f"📈 总计 {total} 条记录")

        # 构建响应数据
        from app.utils.port_utils import get_port_statistics

        items = []
        for server in servers:
            item = ServerListItem.model_validate(server)
            # 添加模拟的统计数据
            item.stats = {
                "cpu_usage": 45,
                "memory_usage": 60
            }
            # 添加端口统计信息
            item.port_stats = get_port_statistics(db, server.id)

            # 如果是普通用户且有关联管理员，添加对接信息
            if current_user.role == UserRole.USER and current_user.parent_admin_id:
                # 查询是否为对接服务器
                proxy_server = db.query(FrpProxyServer).filter(
                    and_(
                        FrpProxyServer.server_id == server.id,
                        FrpProxyServer.user_id == current_user.parent_admin_id,
                        FrpProxyServer.is_listed == True
                    )
                ).first()

                if proxy_server:
                    # 这是对接的服务器，添加对接信息
                    item.is_proxy_server = True
                    item.proxy_name = proxy_server.name
                    item.proxy_price = float(proxy_server.price) if proxy_server.price else 0
                    item.proxy_created_at = proxy_server.created_at
                else:
                    # 这是管理员自己的服务器
                    item.is_proxy_server = False

            items.append(item)

        response = ServerListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size
        )

        # 如果是普通用户，根据 is_proxy_server 字段控制价格字段显示
        if current_user.role == UserRole.USER:
            print(f"🔒 对普通用户应用字段隐藏逻辑")
            # 转换为字典格式，确保所有字段都是JSON可序列化的
            response_dict = response.model_dump(mode='json')

            # 过滤敏感字段和根据 is_proxy_server 控制价格字段
            sensitive_fields = ['frp_dashboard_port', 'is_proxy', 'cost_price']

            for item in response_dict['items']:
                # 过滤敏感字段
                for field in sensitive_fields:
                    if field in item:
                        del item[field]

                # 根据 is_proxy_server 字段控制价格字段显示
                if item.get('is_proxy_server'):
                    # 对接服务器：隐藏 sale_price，保留 proxy_price 和 proxy_name
                    if 'sale_price' in item:
                        del item['sale_price']
                    print(f"   - 服务器 {item.get('name')}: 隐藏 sale_price (对接服务器)")
                else:
                    # 自有服务器：隐藏 proxy_price 和 proxy_name，保留 sale_price
                    if 'proxy_price' in item:
                        del item['proxy_price']
                    if 'proxy_name' in item:
                        del item['proxy_name']
                    if 'proxy_created_at' in item:
                        del item['proxy_created_at']
                    print(f"   - 服务器 {item.get('name')}: 隐藏 proxy_price, proxy_name (自有服务器)")

            return JSONResponse(content=response_dict)
        else:
            print(f"👑 管理员/超级管理员用户，不应用字段隐藏逻辑")

        return response
    except Exception as e:
        print(f"❌ 获取服务器列表失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取服务器列表失败: {str(e)}"
        )


@router.get("/stats", response_model=ServerStatsResponse)
def get_server_stats(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器统计信息"""
    query = db.query(Server)
    
    # 管理员只能看到自己的服务器统计
    if current_user.role == UserRole.ADMIN:
        query = query.filter(Server.owner_id == current_user.id)
    
    # 总服务器数
    total_servers = query.count()
    
    # 活跃服务器数
    active_servers = query.filter(Server.status == ServerStatus.ACTIVE).count()
    
    # 代理服务器数
    proxy_servers = query.filter(Server.is_proxy == True).count()
    
    # 自有服务器数
    own_servers = query.filter(Server.is_proxy == False).count()
    
    # 平均在线率
    avg_uptime = query.with_entities(func.avg(Server.uptime)).scalar() or 0
    
    # 总带宽
    total_bandwidth = query.with_entities(
        func.sum(Server.upload_bandwidth + Server.download_bandwidth)
    ).scalar() or 0
    
    return ServerStatsResponse(
        total_servers=total_servers,
        active_servers=active_servers,
        proxy_servers=proxy_servers,
        own_servers=own_servers,
        average_uptime=float(avg_uptime),
        total_bandwidth=int(total_bandwidth)
    )


@router.get("/{server_id}", response_model=ServerDetail)
def get_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器详情"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )

    # 权限检查
    if current_user.role == UserRole.USER:
        # 普通用户可以查看关联管理员的服务器或所有服务器（只读）
        if current_user.parent_admin_id:
            # 有关联管理员，只能查看该管理员的服务器
            if server.owner_id != current_user.parent_admin_id:
                # 检查是否是管理员对接的服务器
                proxy_server = db.query(FrpProxyServer).filter(
                    and_(
                        FrpProxyServer.server_id == server_id,
                        FrpProxyServer.user_id == current_user.parent_admin_id,
                        FrpProxyServer.is_listed == True
                    )
                ).first()

                if not proxy_server:
                    raise HTTPException(
                        status_code=http_status.HTTP_403_FORBIDDEN,
                        detail="权限不足，只能查看关联管理员的服务器"
                    )
        # 没有关联管理员，可以查看所有服务器（只读）
        # 不添加额外限制
    elif current_user.role == UserRole.ADMIN:
        # 管理员只能查看自己的服务器
        if server.owner_id != current_user.id:
            raise HTTPException(
                status_code=http_status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )

    # 创建服务器详情对象
    server_detail = ServerDetail.model_validate(server)

    # 添加端口统计信息和服务器统计信息
    from app.utils.port_utils import get_port_statistics
    server_detail.port_stats = get_port_statistics(db, server.id)
    server_detail.stats = {
        "cpu_usage": 45,
        "memory_usage": 60
    }

    # 如果是普通用户且有关联管理员，添加对接信息
    if current_user.role == UserRole.USER and current_user.parent_admin_id:
        # 查询是否为对接服务器
        proxy_server = db.query(FrpProxyServer).filter(
            and_(
                FrpProxyServer.server_id == server.id,
                FrpProxyServer.user_id == current_user.parent_admin_id,
                FrpProxyServer.is_listed == True
            )
        ).first()

        if proxy_server:
            # 这是对接的服务器，添加对接信息
            server_detail.is_proxy_server = True
            server_detail.proxy_name = proxy_server.name
            server_detail.proxy_price = float(proxy_server.price) if proxy_server.price else 0
            server_detail.proxy_created_at = proxy_server.created_at
        else:
            # 这是管理员自己的服务器
            server_detail.is_proxy_server = False

    # 如果是普通用户，应用字段隐藏逻辑
    if current_user.role == UserRole.USER:
        # 转换为字典格式进行字段过滤
        response_dict = server_detail.model_dump(mode='json')

        # 过滤敏感字段
        sensitive_fields = ['frp_dashboard_port', 'is_proxy', 'cost_price']
        for field in sensitive_fields:
            if field in response_dict:
                del response_dict[field]

        # 根据 is_proxy_server 字段控制价格字段显示
        if response_dict.get('is_proxy_server'):
            # 对接服务器：隐藏 sale_price
            if 'sale_price' in response_dict:
                del response_dict['sale_price']
        else:
            # 自有服务器：隐藏 proxy_price 和 proxy_name
            if 'proxy_price' in response_dict:
                del response_dict['proxy_price']
            if 'proxy_name' in response_dict:
                del response_dict['proxy_name']
            if 'proxy_created_at' in response_dict:
                del response_dict['proxy_created_at']

        return JSONResponse(content=response_dict)

    return server_detail


@router.post("", response_model=ServerDetail)
def create_server(
    server_data: ServerCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建服务器"""
    # 检查IP地址是否已存在
    if db.query(Server).filter(Server.ip == server_data.ip).first():
        return {
            "success": False,
            "message": "服务器IP地址已存在"
        }

    # 创建服务器
    server = Server(
        **server_data.model_dump(),
        owner_id=current_user.id
    )

    db.add(server)
    db.commit()
    db.refresh(server)

    return ServerDetail.model_validate(server)


@router.put("/{server_id}", response_model=ServerDetail)
def update_server(
    server_id: int,
    server_data: ServerUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新服务器信息"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 更新字段
    update_data = server_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(server, field, value)
    
    db.commit()
    db.refresh(server)
    
    return ServerDetail.model_validate(server)


@router.delete("/{server_id}")
def delete_server(
    server_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除服务器"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查是否有关联的订单或配置
    if server.orders or server.frp_configs:
        return {
            "success": False,
            "message": "服务器存在关联数据，无法删除"
        }
    
    db.delete(server)
    db.commit()
    
    return {"message": "服务器删除成功"}


@router.patch("/{server_id}/toggle-listing")
def toggle_server_listing(
    server_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """切换服务器上架/下架状态"""

    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )

    # 权限检查：只有服务器所有者或超级管理员可以操作
    if current_user.role != UserRole.SUPER_ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="没有权限操作此服务器"
        )

    # 切换上架状态
    server.is_listed = not server.is_listed
    db.commit()
    db.refresh(server)

    status_text = "上架" if server.is_listed else "下架"
    return {"message": f"服务器已{status_text}", "is_listed": server.is_listed}


@router.get("/{server_id}/port-stats")
def get_server_port_stats(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器端口使用统计"""
    from app.utils.port_utils import get_port_statistics

    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )

    # 权限检查：只有服务器所有者或管理员可以查看
    if current_user.role == UserRole.USER and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="没有权限查看此服务器的端口统计"
        )

    stats = get_port_statistics(db, server_id)
    return stats


@router.get("/{server_id}/monitor", response_model=ServerMonitorResponse)
def get_server_monitor(
    server_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取服务器监控信息"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    return ServerMonitorResponse(
        server_id=server.id,
        server_name=server.name,
        status=server.status.value,
        response_time=server.response_time,
        uptime=server.uptime,
        last_check_at=server.last_check_at
    )


@router.post("/{server_id}/test-connection")
def test_server_connection(
    server_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """测试服务器连接"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )
    
    # 权限检查
    if current_user.role == UserRole.ADMIN and server.owner_id != current_user.id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 这里应该实现真实的连接测试逻辑
    # 简化实现
    return {"message": "连接测试成功", "response_time": 50}


@router.post("/{server_id}/ping")
def ping_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """测试服务器延迟"""

    print(f"🔍 延迟测试: 用户 {current_user.username} 测试服务器 {server_id}")

    # 查找服务器
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="服务器不存在"
        )

    # 使用统一的ping服务
    from app.services.ping_service import ping_service

    result = ping_service.ping_server(server.ip)

    print(f"✅ 延迟测试完成: {server.ip}, 结果: {result}")

    return result
