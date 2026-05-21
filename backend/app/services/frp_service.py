"""
FRP配置文件生成服务
"""
import os
import tempfile
import zipfile
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models import Server, FrpConfig, FrpLocalConfig, FrpPort
from app.core.config import settings


class FrpConfigGenerator:
    """FRP配置文件生成器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def generate_client_config(self, server_id: int, user_id: str) -> str:
        """生成FRP客户端配置文件"""
        # 获取服务器信息
        server = self.db.query(Server).filter(Server.id == server_id).first()
        if not server:
            raise ValueError(f"服务器 {server_id} 不存在")
        
        # 获取FRP配置信息
        frp_config = self.db.query(FrpConfig).filter(
            FrpConfig.server_id == server_id,
            FrpConfig.user_id == user_id,
            FrpConfig.status == 'active'
        ).first()
        
        if not frp_config:
            raise ValueError(f"用户 {user_id} 在服务器 {server_id} 上没有有效的FRP配置")
        
        # 获取内网通道配置
        local_configs = self.db.query(FrpLocalConfig).filter(
            FrpLocalConfig.server_id == server_id
        ).all()
        
        # 生成配置文件内容
        config_content = self._generate_client_config_content(server, frp_config, local_configs)
        
        return config_content
    
    def _generate_client_config_content(self, server: Server, frp_config: FrpConfig, local_configs: List[FrpLocalConfig]) -> str:
        """生成客户端配置文件内容"""
        config_lines = []
        
        # 通用配置
        config_lines.extend([
            "[common]",
            f"server_addr = {server.ip}",
            f"server_port = {server.frp_port}",
            f"user = {frp_config.user_id}",
            f"token = {frp_config.password}",
            "",
        ])
        
        # 内网通道配置
        for local_config in local_configs:
            config_lines.append(f"[{local_config.name}]")
            config_lines.append(f"type = {local_config.protocol}")
            config_lines.append(f"local_ip = {local_config.local_ip}")
            config_lines.append(f"local_port = {local_config.local_port}")
            
            if local_config.protocol in ['tcp', 'udp'] and local_config.remote_port:
                config_lines.append(f"remote_port = {local_config.remote_port}")
            elif local_config.protocol in ['http', 'https'] and local_config.custom_domain:
                config_lines.append(f"custom_domains = {local_config.custom_domain}")
            
            config_lines.append("")
        
        return "\n".join(config_lines)
    
    def generate_server_config(self, server_id: int) -> str:
        """生成FRP服务端配置文件"""
        server = self.db.query(Server).filter(Server.id == server_id).first()
        if not server:
            raise ValueError(f"服务器 {server_id} 不存在")
        
        # 获取所有活跃的FRP配置
        frp_configs = self.db.query(FrpConfig).filter(
            FrpConfig.server_id == server_id,
            FrpConfig.status == 'active'
        ).all()
        
        config_lines = []
        
        # 服务端通用配置
        config_lines.extend([
            "[common]",
            f"bind_port = {server.frp_port}",
            f"dashboard_port = {getattr(server, 'frp_dashboard_port', 7500)}",
            f"dashboard_user = {getattr(server, 'frp_dashboard_user', 'admin')}",
            f"dashboard_pwd = {getattr(server, 'frp_dashboard_pwd', 'admin123')}",
            f"token = {getattr(server, 'frp_token', 'default_token')}",
            "",
        ])
        
        return "\n".join(config_lines)
    
    def create_config_package(self, server_id: int, user_id: str, platform: str = "windows") -> str:
        """创建配置文件包"""
        # 生成客户端配置
        client_config = self.generate_client_config(server_id, user_id)
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        
        try:
            # 写入配置文件
            config_file_path = os.path.join(temp_dir, "frpc.ini")
            with open(config_file_path, 'w', encoding='utf-8') as f:
                f.write(client_config)
            
            # 根据平台添加启动脚本
            if platform == "windows":
                self._create_windows_scripts(temp_dir)
            elif platform == "linux":
                self._create_linux_scripts(temp_dir)
            elif platform == "macos":
                self._create_macos_scripts(temp_dir)
            
            # 创建ZIP包
            zip_path = os.path.join(temp_dir, f"frp_config_{user_id}_{platform}.zip")
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        if file.endswith('.zip'):
                            continue
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        zipf.write(file_path, arcname)
            
            return zip_path
            
        except Exception as e:
            # 清理临时文件
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise e
    
    def _create_windows_scripts(self, temp_dir: str):
        """创建Windows启动脚本"""
        # 启动脚本
        start_script = """@echo off
echo Starting FRP Client...
frpc.exe -c frpc.ini
pause
"""
        with open(os.path.join(temp_dir, "start.bat"), 'w', encoding='utf-8') as f:
            f.write(start_script)
        
        # 安装服务脚本
        install_service_script = """@echo off
echo Installing FRP Client as Windows Service...
frpc.exe install -c frpc.ini
echo Service installed successfully!
pause
"""
        with open(os.path.join(temp_dir, "install_service.bat"), 'w', encoding='utf-8') as f:
            f.write(install_service_script)
        
        # README文件
        readme_content = """FRP客户端配置包 - Windows版本

文件说明：
- frpc.ini: FRP客户端配置文件
- start.bat: 启动FRP客户端
- install_service.bat: 安装为Windows服务

使用说明：
1. 下载对应平台的FRP客户端程序(frpc.exe)
2. 将frpc.exe放在与配置文件相同的目录
3. 双击start.bat启动客户端
4. 或者运行install_service.bat安装为系统服务

注意事项：
- 请确保本地服务正在运行
- 检查防火墙设置
- 如有问题请联系管理员
"""
        with open(os.path.join(temp_dir, "README.txt"), 'w', encoding='utf-8') as f:
            f.write(readme_content)
    
    def _create_linux_scripts(self, temp_dir: str):
        """创建Linux启动脚本"""
        # 启动脚本
        start_script = """#!/bin/bash
echo "Starting FRP Client..."
./frpc -c frpc.ini
"""
        script_path = os.path.join(temp_dir, "start.sh")
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(start_script)
        os.chmod(script_path, 0o755)
        
        # 系统服务脚本
        service_script = """[Unit]
Description=FRP Client
After=network.target

[Service]
Type=simple
User=frp
Restart=on-failure
RestartSec=5s
ExecStart=/path/to/frpc -c /path/to/frpc.ini
ExecReload=/bin/kill -s HUP $MAINPID

[Install]
WantedBy=multi-user.target
"""
        with open(os.path.join(temp_dir, "frpc.service"), 'w', encoding='utf-8') as f:
            f.write(service_script)
        
        # README文件
        readme_content = """FRP客户端配置包 - Linux版本

文件说明：
- frpc.ini: FRP客户端配置文件
- start.sh: 启动脚本
- frpc.service: systemd服务文件

使用说明：
1. 下载Linux版本的FRP客户端程序(frpc)
2. 给frpc添加执行权限: chmod +x frpc
3. 运行启动脚本: ./start.sh
4. 或者安装为系统服务:
   - 复制frpc.service到/etc/systemd/system/
   - 修改服务文件中的路径
   - 启用服务: systemctl enable frpc
   - 启动服务: systemctl start frpc

注意事项：
- 请确保本地服务正在运行
- 检查防火墙设置(iptables/ufw)
- 如有问题请联系管理员
"""
        with open(os.path.join(temp_dir, "README.txt"), 'w', encoding='utf-8') as f:
            f.write(readme_content)
    
    def _create_macos_scripts(self, temp_dir: str):
        """创建macOS启动脚本"""
        # 启动脚本
        start_script = """#!/bin/bash
echo "Starting FRP Client..."
./frpc -c frpc.ini
"""
        script_path = os.path.join(temp_dir, "start.sh")
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(start_script)
        os.chmod(script_path, 0o755)
        
        # LaunchDaemon配置
        launchd_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.frp.client</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/frpc</string>
        <string>-c</string>
        <string>/path/to/frpc.ini</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
"""
        with open(os.path.join(temp_dir, "com.frp.client.plist"), 'w', encoding='utf-8') as f:
            f.write(launchd_plist)
        
        # README文件
        readme_content = """FRP客户端配置包 - macOS版本

文件说明：
- frpc.ini: FRP客户端配置文件
- start.sh: 启动脚本
- com.frp.client.plist: LaunchDaemon配置文件

使用说明：
1. 下载macOS版本的FRP客户端程序(frpc)
2. 给frpc添加执行权限: chmod +x frpc
3. 运行启动脚本: ./start.sh
4. 或者安装为系统服务:
   - 修改plist文件中的路径
   - 复制到/Library/LaunchDaemons/
   - 加载服务: sudo launchctl load /Library/LaunchDaemons/com.frp.client.plist

注意事项：
- 请确保本地服务正在运行
- 检查防火墙设置
- 如有问题请联系管理员
"""
        with open(os.path.join(temp_dir, "README.txt"), 'w', encoding='utf-8') as f:
            f.write(readme_content)


def get_frp_service(db: Session) -> FrpConfigGenerator:
    """获取FRP服务实例"""
    return FrpConfigGenerator(db)
