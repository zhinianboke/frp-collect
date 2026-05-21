"""
闲鱼自动回复安装管理API端点
"""
import uuid
import time
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import paramiko
import json
import threading
from datetime import datetime

from app.core.database import get_db
from app.models import User, InstallTask, InstallTaskStatus, InstallTaskType
from app.schemas.frps_install import (
    SSHTestRequest, SSHTestResponse,
    FrpsInstallRequest, FrpsInstallResponse
)
from app.utils.dependencies import get_admin_user
from app.services.install_task_service import get_install_task_service

router = APIRouter()

# 存储安装任务的全局字典
install_tasks: Dict[str, Dict] = {}


def test_ssh_connection(host: str, port: int, username: str, password: str) -> Dict[str, Any]:
    """测试SSH连接"""
    start_time = time.time()
    
    try:
        # 创建SSH客户端
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        # 连接到服务器
        ssh.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            timeout=10
        )
        
        # 获取服务器信息
        _, stdout, _ = ssh.exec_command('uname -a && cat /etc/os-release')
        server_info_raw = stdout.read().decode('utf-8')
        
        # 解析服务器信息
        server_info = {
            'system_info': server_info_raw.split('\n')[0] if server_info_raw else 'Unknown',
            'os_info': 'Linux'
        }
        
        # 检查是否有sudo权限
        _, stdout, _ = ssh.exec_command('sudo -n echo "sudo test" 2>/dev/null || echo "no sudo"')
        sudo_result = stdout.read().decode('utf-8').strip()
        server_info['has_sudo'] = sudo_result == "sudo test"
        
        ssh.close()
        
        response_time = int((time.time() - start_time) * 1000)
        
        return {
            'success': True,
            'message': 'SSH连接测试成功',
            'response_time': response_time,
            'server_info': server_info
        }
        
    except paramiko.AuthenticationException:
        return {
            'success': False,
            'message': 'SSH认证失败，请检查用户名和密码',
            'response_time': int((time.time() - start_time) * 1000)
        }
    except paramiko.SSHException as e:
        return {
            'success': False,
            'message': f'SSH连接失败: {str(e)}',
            'response_time': int((time.time() - start_time) * 1000)
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'连接测试失败: {str(e)}',
            'response_time': int((time.time() - start_time) * 1000)
        }


def execute_xianyu_install(install_id: str, host: str, port: int, username: str, password: str, install_path: str):
    """执行闲鱼自动回复安装（数据库持久化 + 内存兼容）"""
    # 获取数据库会话与服务
    db = next(get_db())
    task_service = get_install_task_service(db)

    # 向后兼容：同时更新内存任务
    memory_task = install_tasks.get(install_id)

    try:
        # 更新任务状态为运行中
        task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=0)
        task_service.add_log(install_id, f"正在连接到服务器 {host}:{port}...", step="connect")

        if memory_task:
            memory_task['status'] = 'running'
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 正在连接到服务器 {host}:{port}...")

        # 创建SSH客户端
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        # 连接到服务器
        ssh.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            timeout=30
        )

        task_service.add_log(install_id, "SSH连接成功", step="connect")
        task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=20)
        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] SSH连接成功")

        # 创建安装目录并执行安装脚本（保持原有方式）
        task_service.add_log(install_id, f"创建安装目录: {install_path}", step="prepare")
        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 创建安装目录: {install_path}")

        install_command = (
            f"mkdir -p {install_path} && cd {install_path} "
            f"&& wget -O install-xianyu.sh http://your-download-server/shell/other/installXy/install-xianyu.sh "
            f"&& chmod -R 777 install-xianyu.sh && bash install-xianyu.sh"
        )

        task_service.add_log(install_id, "开始执行闲鱼自动回复安装脚本...", step="install")
        task_service.add_log(install_id, f"安装路径: {install_path}", step="install")
        task_service.add_log(install_id, f"执行命令: {install_command}", step="install")
        task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=40)
        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 开始执行闲鱼自动回复安装脚本...")
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 安装路径: {install_path}")
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 执行命令: {install_command}")

        # 执行命令并实时读取输出
        _, stdout, stderr = ssh.exec_command(install_command)
        progress = 40
        while True:
            line = stdout.readline()
            if not line:
                break
            log_line = line.strip()
            if log_line:
                task_service.add_log(install_id, log_line, step="install")
                if memory_task:
                    memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] {log_line}")
                progress = min(90, progress + 1)
                task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=progress)

        # 读取stderr输出
        error_output = stderr.read().decode('utf-8')
        if error_output:
            for error_line in error_output.split('\n'):
                if error_line.strip():
                    log_line = error_line.strip()
                    if any(k in log_line.lower() for k in ['error:', 'failed', 'cannot', 'permission denied', 'no such file']):
                        task_service.add_log(install_id, f"ERROR: {log_line}", log_level="ERROR", step="install")
                        if memory_task:
                            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ERROR: {log_line}")
                    else:
                        task_service.add_log(install_id, log_line, step="install")
                        if memory_task:
                            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] {log_line}")

        exit_status = stdout.channel.recv_exit_status()
        if exit_status == 0:
            task_service.add_log(install_id, "✅ 闲鱼自动回复安装完成", step="complete")
            task_service.update_task_status(install_id, InstallTaskStatus.SUCCESS, progress=100)
            if memory_task:
                memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ 闲鱼自动回复安装完成")
                memory_task['status'] = 'completed'
                memory_task['success'] = True
        else:
            task_service.add_log(install_id, f"❌ 闲鱼自动回复安装失败，退出码: {exit_status}", log_level="ERROR", step="complete")
            task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=f"安装失败，退出码: {exit_status}")
            if memory_task:
                memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ 闲鱼自动回复安装失败，退出码: {exit_status}")
                memory_task['status'] = 'failed'
                memory_task['success'] = False

        ssh.close()

    except Exception as e:
        error_msg = f"安装过程中发生错误: {str(e)}"
        task_service.add_log(install_id, f"❌ {error_msg}", log_level="ERROR", step="error")
        task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=error_msg)
        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ {error_msg}")
            memory_task['status'] = 'failed'
            memory_task['success'] = False
    finally:
        try:
            db.close()
        except:
            pass


@router.post("/test-ssh", response_model=SSHTestResponse)
def test_ssh(
    request: SSHTestRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """测试SSH连接"""
    
    result = test_ssh_connection(
        host=request.host,
        port=request.port,
        username=request.username,
        password=request.password
    )
    
    return SSHTestResponse(**result)


@router.post("/install", response_model=FrpsInstallResponse)
def install_xianyu(
    request: FrpsInstallRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """一键安装闲鱼自动回复"""

    # 创建数据库任务记录
    task_service = get_install_task_service(db)
    task = task_service.create_task(
        user_id=current_user.id,
        task_type=InstallTaskType.XIANYU,
        task_name=f"闲鱼自动回复安装 - {request.host}",
        host=request.host,
        port=request.port,
        username=request.username,
        install_path=request.install_path,
        description=f"在服务器 {request.host}:{request.port} 上安装 闲鱼自动回复",
        config={
            "host": request.host,
            "port": request.port,
            "username": request.username,
            "install_path": request.install_path
        }
    )

    install_id = task.task_id

    # 向后兼容：同时创建内存任务
    install_tasks[install_id] = {
        'id': install_id,
        'status': 'pending',
        'success': False,
        'logs': [],
        'created_at': datetime.now(),
        'user_id': current_user.id
    }

    # 在后台线程中执行安装
    thread = threading.Thread(
        target=execute_xianyu_install,
        args=(install_id, request.host, request.port, request.username, request.password, request.install_path)
    )
    thread.daemon = True
    thread.start()

    return FrpsInstallResponse(
        success=True,
        message="闲鱼自动回复安装任务已启动",
        install_id=install_id,
        log_url=f"/api/v1/xianyu-install/logs/{install_id}"
    )


@router.get("/logs/{install_id}")
def get_install_logs(
    install_id: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取安装日志（数据库优先，内存兼容）"""

    task_service = get_install_task_service(db)

    # 确保获取最新状态
    db.expire_all()
    task = task_service.get_task(install_id)

    if not task:
        # 回退到内存任务
        if install_id not in install_tasks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="安装任务不存在"
            )
        memory_task = install_tasks[install_id]
        # 权限校验
        if memory_task['user_id'] != current_user.id and current_user.role.value != 'SUPER_ADMIN':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
        return {
            'install_id': install_id,
            'status': memory_task['status'],
            'success': memory_task['success'],
            'logs': memory_task['logs'],
            'created_at': memory_task['created_at']
        }

    # 权限校验
    if task.user_id != current_user.id and current_user.role.value != 'SUPER_ADMIN':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    recent_logs = task_service.get_task_logs(install_id)
    formatted_logs = []
    if recent_logs:
        for log in recent_logs:
            timestamp = log.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            level_prefix = "ERROR: " if log.log_level == "ERROR" else ""
            formatted_logs.append(f"[{timestamp}] {level_prefix}{log.message}")
    elif task.logs:
        for log_entry in task.logs:
            if isinstance(log_entry, dict):
                timestamp = log_entry.get('timestamp', '')
                message = log_entry.get('message', '')
                level = log_entry.get('level', 'INFO')
                level_prefix = "ERROR: " if level == "ERROR" else ""
                formatted_logs.append(f"[{timestamp}] {level_prefix}{message}")
            else:
                formatted_logs.append(str(log_entry))

    return {
        'install_id': install_id,
        'status': task.status.value.lower(),
        'success': task.success,
        'logs': formatted_logs,
        'created_at': task.created_at,
        'progress': task.progress,
        'error_message': task.error_message,
        'log_count': len(formatted_logs)
    }


@router.get("/logs/{install_id}/stream")
def stream_install_logs(
    install_id: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """实时流式获取安装日志（数据库优先，内存兼容）"""

    task_service = get_install_task_service(db)
    db_task = task_service.get_task(install_id)

    if db_task:
        if db_task.user_id != current_user.id and current_user.role.value != 'SUPER_ADMIN':
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="权限不足")
    elif install_id in install_tasks:
        memory_task = install_tasks[install_id]
        if memory_task['user_id'] != current_user.id and current_user.role.value != 'SUPER_ADMIN':
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="权限不足")
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="安装任务不存在")

    def generate_logs():
        last_log_count = 0
        while True:
            current = task_service.get_task(install_id) if db_task else install_tasks.get(install_id)
            if not current:
                break

            if db_task:
                status_str = current.status.value.lower()
                logs = current.logs or []
                success = current.success
                formatted_logs = []
                for log_entry in logs:
                    if isinstance(log_entry, dict):
                        ts = log_entry.get('timestamp', '')
                        msg = log_entry.get('message', '')
                        formatted_logs.append(f"[{ts}] {msg}")
                    else:
                        formatted_logs.append(str(log_entry))
                current_logs = formatted_logs[last_log_count:]
                last_log_count = len(formatted_logs)
            else:
                status_str = current['status']
                logs = current['logs']
                success = current['success']
                current_logs = logs[last_log_count:]
                last_log_count = len(logs)

            for log in current_logs:
                yield f"data: {json.dumps({'type': 'log', 'message': log}, ensure_ascii=False)}\n\n"

            if status_str not in ['running', 'pending']:
                yield f"data: {json.dumps({'type': 'status', 'status': status_str, 'success': success}, ensure_ascii=False)}\n\n"
                break

            time.sleep(1)

    return StreamingResponse(
        generate_logs(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
