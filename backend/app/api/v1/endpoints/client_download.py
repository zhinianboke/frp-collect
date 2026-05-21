"""
客户端下载API端点
"""
import os
import uuid
import shutil
import zipfile
import tempfile
import time
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User, FrpConfig, Server, FrpLocalConfig
from app.utils.dependencies import get_current_user

router = APIRouter()


@router.post("/download/{package_id}")
def download_client(
    package_id: int,
    client_type: str = Query(..., description="客户端类型"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """下载客户端配置包"""
    
    # 验证客户端类型
    allowed_types = ['windows', 'linux', 'android', 'mac']
    if client_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的客户端类型: {client_type}"
        )
    
    # 查找用户的套餐配置
    package = db.query(FrpConfig).filter(
        FrpConfig.id == package_id,
        FrpConfig.user_id == current_user.id,
        FrpConfig.status == 'active'
    ).first()

    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="套餐不存在或已过期"
        )

    # 获取服务器信息
    server = db.query(Server).filter(Server.id == package.server_id).first()
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="服务器信息不存在"
        )
    
    try:
        # 生成配置文件内容
        config_content = generate_frp_config(package, server, db)

        # 创建项目temp目录
        project_temp_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../temp'))
        os.makedirs(project_temp_dir, exist_ok=True)

        # 在项目temp目录中创建UUID命名的临时目录
        temp_dir_name = f"frp_client_{uuid.uuid4().hex[:8]}_{int(time.time())}"
        temp_dir = os.path.join(project_temp_dir, temp_dir_name)
        os.makedirs(temp_dir, exist_ok=True)

        print(f"🔧 创建临时目录: {temp_dir}")
        print(f"📁 项目temp目录: {project_temp_dir}")
        print(f"📦 准备 {client_type} 客户端，用户: {current_user.username}")
        
        # 根据客户端类型处理
        print(f"🚀 开始准备 {client_type} 客户端")
        if client_type == 'windows':
            zip_path = prepare_windows_client(temp_dir, config_content)
        elif client_type == 'linux':
            zip_path = prepare_linux_client(temp_dir, config_content)
        elif client_type == 'android':
            zip_path = prepare_android_client(temp_dir, config_content)
        elif client_type == 'mac':
            zip_path = prepare_mac_client(temp_dir, config_content)

        # 返回文件下载响应
        filename = f"frp_client_{client_type}_{package.username}.zip"
        print(f"📥 准备下载文件: {filename}")
        print(f"📍 ZIP文件路径: {zip_path}")
        
        # 创建后台任务来清理临时文件
        from starlette.background import BackgroundTask
        cleanup_task = BackgroundTask(cleanup_temp_files, temp_dir, zip_path)

        return FileResponse(
            path=zip_path,
            filename=filename,
            media_type='application/zip',
            background=cleanup_task
        )
        
    except Exception as e:
        # 清理临时文件
        if 'temp_dir' in locals():
            shutil.rmtree(temp_dir, ignore_errors=True)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成客户端包失败: {str(e)}"
        )


def generate_frp_config(package: FrpConfig, server: Server, db: Session) -> str:
    """生成FRP配置文件内容"""
    config = f"""serverAddr = "{server.domain or server.ip}"
serverPort = {server.frp_port or 7000}
user = "{package.username}"
metadatas.token = "{package.password}"

"""

    # 查询用户的通道配置
    channels = db.query(FrpLocalConfig).filter(
        FrpLocalConfig.package_code == str(package.id)
    ).all()

    # 添加通道配置
    if channels:
        for channel in channels:
            config += f"""[[proxies]]
name = "{channel.name}"
type = "{channel.protocol or 'tcp'}"
localIP = "{channel.local_ip or '127.0.0.1'}"
localPort = {channel.local_port}
remotePort = {channel.remote_port}

"""
    else:
        # 如果没有通道，添加示例配置
        config += f"""# 请添加您的代理配置
# 示例配置：
# [[proxies]]
# name = "ssh"
# type = "tcp"
# localIP = "127.0.0.1"
# localPort = 22
# remotePort = 6000

"""

    return config


def prepare_windows_client(temp_dir: str, config_content: str) -> str:
    """准备Windows客户端"""
    client_base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../client/windows'))
    print(f"📁 Windows客户端源目录: {client_base_path}")
    print(f"📁 临时目录: {temp_dir}")

    if not os.path.exists(client_base_path):
        raise FileNotFoundError(f"Windows客户端目录不存在: {client_base_path}")

    # 复制客户端文件到临时目录
    for item in os.listdir(client_base_path):
        src_path = os.path.join(client_base_path, item)
        dst_path = os.path.join(temp_dir, item)
        print(f"📋 复制: {src_path} -> {dst_path}")

        if os.path.isdir(src_path):
            # 复制整个目录
            shutil.copytree(src_path, dst_path)

            # 在复制的目录中替换配置文件
            config_file = os.path.join(dst_path, 'frpc.toml')
            print(f"⚙️ 生成配置文件: {config_file}")
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_content)
    
    # 创建ZIP文件（也放在项目temp目录中）
    project_temp_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../temp'))
    zip_path = os.path.join(project_temp_dir, f"frp_windows_{uuid.uuid4().hex[:8]}.zip")
    print(f"📦 创建Windows ZIP文件: {zip_path}")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                print(f"📄 添加到ZIP: {arcname}")
                zipf.write(file_path, arcname)

    print(f"✅ Windows客户端准备完成: {zip_path}")
    return zip_path


def prepare_linux_client(temp_dir: str, config_content: str) -> str:
    """准备Linux客户端"""
    client_base_path = os.path.join(os.path.dirname(__file__), '../../../client/linux')

    if not os.path.exists(client_base_path):
        raise FileNotFoundError(f"Linux客户端目录不存在: {client_base_path}")

    # 复制客户端文件到临时目录
    for item in os.listdir(client_base_path):
        src_path = os.path.join(client_base_path, item)
        dst_path = os.path.join(temp_dir, item)

        if os.path.isdir(src_path):
            # 复制整个目录
            shutil.copytree(src_path, dst_path)

            # 在复制的目录中替换配置文件
            config_file = os.path.join(dst_path, 'frpc.toml')
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_content)
    
    # 创建ZIP文件（也放在项目temp目录中）
    project_temp_dir = os.path.join(os.path.dirname(__file__), '../../../temp')
    zip_path = os.path.join(project_temp_dir, f"frp_linux_{uuid.uuid4().hex[:8]}.zip")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                zipf.write(file_path, arcname)
    
    return zip_path


def prepare_android_client(temp_dir: str, config_content: str) -> str:
    """准备Android客户端"""
    client_base_path = os.path.join(os.path.dirname(__file__), '../../../client/app')

    if not os.path.exists(client_base_path):
        raise FileNotFoundError(f"Android客户端目录不存在: {client_base_path}")

    # 复制客户端文件（保持原始文件名不变）
    for item in os.listdir(client_base_path):
        src_path = os.path.join(client_base_path, item)
        dst_path = os.path.join(temp_dir, item)

        if os.path.isfile(src_path):
            # 如果是frpc.toml文件，用新配置覆盖，否则直接复制
            if item == 'frpc.toml':
                with open(dst_path, 'w', encoding='utf-8') as f:
                    f.write(config_content)
            else:
                shutil.copy2(src_path, dst_path)
        elif os.path.isdir(src_path):
            shutil.copytree(src_path, dst_path)

    # 如果没有frpc.toml文件，创建一个
    config_file = os.path.join(temp_dir, 'frpc.toml')
    if not os.path.exists(config_file):
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
    
    # 创建ZIP文件（也放在项目temp目录中）
    project_temp_dir = os.path.join(os.path.dirname(__file__), '../../../temp')
    zip_path = os.path.join(project_temp_dir, f"frp_android_{uuid.uuid4().hex[:8]}.zip")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                zipf.write(file_path, arcname)
    
    return zip_path


def prepare_mac_client(temp_dir: str, config_content: str) -> str:
    """准备Mac客户端"""
    client_base_path = os.path.join(os.path.dirname(__file__), '../../../client/mac')

    if not os.path.exists(client_base_path):
        raise FileNotFoundError(f"Mac客户端目录不存在: {client_base_path}")

    # 复制客户端文件到临时目录
    for item in os.listdir(client_base_path):
        src_path = os.path.join(client_base_path, item)
        dst_path = os.path.join(temp_dir, item)

        if os.path.isdir(src_path):
            # 复制整个目录
            shutil.copytree(src_path, dst_path)

            # 在复制的目录中替换配置文件
            config_file = os.path.join(dst_path, 'frpc.toml')
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_content)
    
    # 创建ZIP文件（也放在项目temp目录中）
    project_temp_dir = os.path.join(os.path.dirname(__file__), '../../../temp')
    zip_path = os.path.join(project_temp_dir, f"frp_mac_{uuid.uuid4().hex[:8]}.zip")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                zipf.write(file_path, arcname)
    
    return zip_path


def cleanup_temp_files(temp_dir: str, zip_path: str):
    """清理临时文件的后台任务"""
    try:
        shutil.rmtree(temp_dir, ignore_errors=True)
        if os.path.exists(zip_path):
            os.remove(zip_path)
    except Exception:
        pass  # 忽略清理错误
