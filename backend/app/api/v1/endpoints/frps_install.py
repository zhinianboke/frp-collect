"""
FRPS安装管理API端点
"""
import asyncio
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

# 存储安装任务的全局字典（保留用于向后兼容，但主要使用数据库）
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
        stdin, stdout, stderr = ssh.exec_command('uname -a && cat /etc/os-release')
        server_info_raw = stdout.read().decode('utf-8')
        
        # 解析服务器信息
        server_info = {
            'system_info': server_info_raw.split('\n')[0] if server_info_raw else 'Unknown',
            'os_info': 'Linux'
        }
        
        # 检查是否有sudo权限
        stdin, stdout, stderr = ssh.exec_command('sudo -n echo "sudo test" 2>/dev/null || echo "no sudo"')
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


def execute_frps_install(install_id: str, host: str, port: int, username: str, password: str, frp_dashboard_user: str, frp_dashboard_pwd: str, install_path: str):
    """执行FRPS安装"""
    # 获取数据库会话
    db = next(get_db())
    task_service = get_install_task_service(db)

    # 同时支持内存任务（向后兼容）
    memory_task = install_tasks.get(install_id)

    try:
        # 更新任务状态为运行中
        task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=0)
        task_service.add_log(install_id, f"正在连接到服务器 {host}:{port}...", step="connect")

        # 向后兼容：更新内存任务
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
        
        # 创建安装目录并切换到该目录执行安装脚本
        task_service.add_log(install_id, f"创建安装目录: {install_path}", step="prepare")

        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 创建安装目录: {install_path}")
        
        # 创建目录并切换到该目录执行安装
        install_command = (
            f"mkdir -p {install_path} && cd {install_path} "
            f"&& wget -O install-frp.sh http://your-download-server/shell/other/installFrp/install-frp.sh "
            f"&& chmod -R 777 install-frp.sh && bash install-frp.sh"
        )

        task_service.add_log(install_id, "开始执行FRPS安装脚本...", step="install")
        task_service.add_log(install_id, f"安装路径: {install_path}", step="install")
        task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=40)

        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 开始执行FRPS安装脚本...")
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 安装路径: {install_path}")
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 执行命令: {install_command}")
        
        # 执行命令并实时获取输出
        stdin, stdout, stderr = ssh.exec_command(install_command)

        # 实时读取stdout输出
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

                # 更新进度
                progress = min(90, progress + 1)
                task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=progress)

        # 读取stderr输出（很多命令会把正常信息输出到stderr）
        error_output = stderr.read().decode('utf-8')
        if error_output:
            for error_line in error_output.split('\n'):
                if error_line.strip():
                    # 只对真正的错误信息添加ERROR前缀
                    log_line = error_line.strip()
                    if any(keyword in log_line.lower() for keyword in ['error:', 'failed', 'cannot', 'permission denied', 'no such file']):
                        task_service.add_log(install_id, f"ERROR: {log_line}", log_level="ERROR", step="install")
                        if memory_task:
                            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ERROR: {log_line}")
                    else:
                        # wget进度、docker输出等正常信息
                        task_service.add_log(install_id, log_line, step="install")
                        if memory_task:
                            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] {log_line}")
        
        # 检查命令执行结果
        exit_status = stdout.channel.recv_exit_status()

        if exit_status == 0:
            task_service.add_log(install_id, "✅ FRPS安装完成", step="complete")
            task_service.update_task_status(install_id, InstallTaskStatus.RUNNING, progress=90)

            if memory_task:
                memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ FRPS安装完成")
            
            # 配置FRP面板用户名和密码
            if frp_dashboard_user or frp_dashboard_pwd:
                task_service.add_log(install_id, "🔧 开始配置FRP面板用户名和密码...", step="config")
                if memory_task:
                    memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 🔧 开始配置FRP面板用户名和密码...")
                
                config_commands = []
                
                # 修改 frps.toml
                if frp_dashboard_user:
                    config_commands.append(f'sed -i \'s/webServer.user = "admin"/webServer.user = "{frp_dashboard_user}"/\' /vdd/frp/frp_0.61.0_linux_amd64/frps.toml')
                if frp_dashboard_pwd:
                    config_commands.append(f'sed -i \'s/webServer.password = "admin"/webServer.password = "{frp_dashboard_pwd}"/\' /vdd/frp/frp_0.61.0_linux_amd64/frps.toml')
                
                # 修改 frps-panel.toml
                if frp_dashboard_user:
                    config_commands.append(f'sed -i \'s/admin_user = "admin"/admin_user = "{frp_dashboard_user}"/\' /vdd/frp/frp_0.61.0_linux_amd64/handler/frps-panel.toml')
                    config_commands.append(f'sed -i \'s/dashboard_user = "admin"/dashboard_user = "{frp_dashboard_user}"/\' /vdd/frp/frp_0.61.0_linux_amd64/handler/frps-panel.toml')
                if frp_dashboard_pwd:
                    config_commands.append(f'sed -i \'s/admin_pwd = "admin"/admin_pwd = "{frp_dashboard_pwd}"/\' /vdd/frp/frp_0.61.0_linux_amd64/handler/frps-panel.toml')
                    config_commands.append(f'sed -i \'s/dashboard_pwd = "admin"/dashboard_pwd = "{frp_dashboard_pwd}"/\' /vdd/frp/frp_0.61.0_linux_amd64/handler/frps-panel.toml')
                
                # 重启docker容器
                config_commands.append('docker restart frp')
                
                # 执行所有配置命令
                for cmd in config_commands:
                    task_service.add_log(install_id, f"执行: {cmd}", step="config")
                    if memory_task:
                        memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] 执行: {cmd}")
                    
                    stdin_cmd, stdout_cmd, stderr_cmd = ssh.exec_command(cmd)
                    cmd_exit = stdout_cmd.channel.recv_exit_status()
                    
                    if cmd_exit != 0:
                        error_out = stderr_cmd.read().decode('utf-8')
                        task_service.add_log(install_id, f"⚠️ 命令执行警告: {error_out}", step="config")
                        if memory_task:
                            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ 命令执行警告: {error_out}")
                
                task_service.add_log(install_id, "✅ FRP面板配置完成", step="config")
                if memory_task:
                    memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ FRP面板配置完成")
            
            # 最终标记为成功
            task_service.update_task_status(install_id, InstallTaskStatus.SUCCESS, progress=100)
            if memory_task:
                memory_task['status'] = 'completed'
                memory_task['success'] = True
        else:
            task_service.add_log(install_id, f"❌ FRPS安装失败，退出码: {exit_status}", log_level="ERROR", step="complete")
            task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=f"安装失败，退出码: {exit_status}")

            if memory_task:
                memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ FRPS安装失败，退出码: {exit_status}")
                memory_task['status'] = 'failed'
                memory_task['success'] = False

        ssh.close()

    except paramiko.AuthenticationException as e:
        error_msg = f"SSH认证失败: {str(e)}"
        task_service.add_log(install_id, f"❌ {error_msg}", log_level="ERROR", step="error")
        task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=error_msg)

        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ {error_msg}")
            memory_task['status'] = 'failed'
            memory_task['success'] = False

    except paramiko.SSHException as e:
        error_msg = f"SSH连接失败: {str(e)}"
        task_service.add_log(install_id, f"❌ {error_msg}", log_level="ERROR", step="error")
        task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=error_msg)

        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ {error_msg}")
            memory_task['status'] = 'failed'
            memory_task['success'] = False

    except Exception as e:
        error_msg = f"安装过程中发生错误: {str(e)}"
        task_service.add_log(install_id, f"❌ {error_msg}", log_level="ERROR", step="error")
        task_service.update_task_status(install_id, InstallTaskStatus.FAILED, error_message=error_msg)

        if memory_task:
            memory_task['logs'].append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ {error_msg}")
            memory_task['status'] = 'failed'
            memory_task['success'] = False

    finally:
        # 确保数据库会话关闭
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
def install_frps(
    request: FrpsInstallRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """一键安装FRPS"""
    
    # 创建数据库任务记录
    task_service = get_install_task_service(db)
    task = task_service.create_task(
        user_id=current_user.id,
        task_type=InstallTaskType.FRPS,
        task_name=f"FRPS安装 - {request.host}",
        host=request.host,
        port=request.port,
        username=request.username,
        install_path=request.install_path,
        description=f"在服务器 {request.host}:{request.port} 上安装 FRPS",
        config={
            "host": request.host,
            "port": request.port,
            "username": request.username,
            "frp_dashboard_user": request.frp_dashboard_user,
            "frp_dashboard_pwd": "***" if request.frp_dashboard_pwd else "",  # 不记录密码明文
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
        target=execute_frps_install,
        args=(install_id, request.host, request.port, request.username, request.password, 
              request.frp_dashboard_user or "", request.frp_dashboard_pwd or "", request.install_path)
    )
    thread.daemon = True
    thread.start()
    
    return FrpsInstallResponse(
        success=True,
        message="FRPS安装任务已启动",
        install_id=install_id,
        log_url=f"/api/v1/frps-install/logs/{install_id}"
    )


@router.get("/logs/{install_id}")
def get_install_logs(
    install_id: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取安装日志"""

    task_service = get_install_task_service(db)

    # 重新查询任务以获取最新状态
    db.expire_all()  # 清除会话缓存
    task = task_service.get_task(install_id)

    if not task:
        # 尝试从内存任务中获取（向后兼容）
        if install_id not in install_tasks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="安装任务不存在"
            )

        memory_task = install_tasks[install_id]

        # 检查权限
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

    # 检查权限
    if task.user_id != current_user.id and current_user.role.value != 'SUPER_ADMIN':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    # 获取实时日志：优先从独立日志表获取最新日志
    recent_logs = task_service.get_task_logs(install_id)

    # 格式化日志为字符串列表（兼容前端）
    formatted_logs = []

    # 如果有独立日志记录，使用它们（更实时）
    if recent_logs:
        for log in recent_logs:
            timestamp = log.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            level_prefix = "ERROR: " if log.log_level == "ERROR" else ""
            formatted_logs.append(f"[{timestamp}] {level_prefix}{log.message}")
    elif task.logs:
        # 否则使用任务表中的日志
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
    """实时流式获取安装日志"""
    
    task_service = get_install_task_service(db)
    db_task = task_service.get_task(install_id)

    # 优先使用数据库任务，如果不存在则使用内存任务
    if db_task:
        # 检查权限
        if db_task.user_id != current_user.id and current_user.role.value != 'SUPER_ADMIN':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    elif install_id in install_tasks:
        memory_task = install_tasks[install_id]
        # 检查权限
        if memory_task['user_id'] != current_user.id and current_user.role.value != 'SUPER_ADMIN':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="安装任务不存在"
        )
    
    def generate_logs():
        """生成日志流"""
        last_log_count = 0

        while True:
            # 刷新任务状态
            current_task = task_service.get_task(install_id) if db_task else install_tasks.get(install_id)
            if not current_task:
                break

            if db_task:
                # 使用数据库任务
                status = current_task.status.value.lower()
                logs = current_task.logs or []
                success = current_task.success

                # 格式化日志
                formatted_logs = []
                for log_entry in logs:
                    if isinstance(log_entry, dict):
                        timestamp = log_entry.get('timestamp', '')
                        message = log_entry.get('message', '')
                        formatted_logs.append(f"[{timestamp}] {message}")
                    else:
                        formatted_logs.append(str(log_entry))

                current_logs = formatted_logs[last_log_count:]
                last_log_count = len(formatted_logs)
            else:
                # 使用内存任务
                status = current_task['status']
                logs = current_task['logs']
                success = current_task['success']

                current_logs = logs[last_log_count:]
                last_log_count = len(logs)

            # 发送新日志
            for log in current_logs:
                yield f"data: {json.dumps({'type': 'log', 'message': log}, ensure_ascii=False)}\n\n"

            # 检查是否完成
            if status not in ['running', 'pending']:
                # 发送最终状态
                yield f"data: {json.dumps({'type': 'status', 'status': status, 'success': success}, ensure_ascii=False)}\n\n"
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
