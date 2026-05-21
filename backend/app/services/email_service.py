"""
邮件服务
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.header import Header
from email import encoders
from typing import List, Optional, Dict, Any
import logging
from jinja2 import Template
from datetime import datetime, timedelta

# 移除settings导入，不再使用环境变量配置
from app.core.database import get_db
from app.models.email_config import EmailConfig
# EmailTemplate 已删除，使用内置模板

logger = logging.getLogger(__name__)

# 邮件配置缓存
_email_config_cache = {}
_cache_ttl = timedelta(minutes=5)


def _get_cached_email_config(config_id=None) -> Optional[EmailConfig]:
    """
    从缓存获取邮件配置，缓存过期则重新查询
    :param config_id: 配置ID，None表示默认配置
    :return: 邮件配置对象或None
    """
    cache_key = f"email_config_{config_id or 'default'}"
    
    # 检查缓存
    if cache_key in _email_config_cache:
        config, cached_time = _email_config_cache[cache_key]
        if datetime.now() - cached_time < _cache_ttl:
            logger.debug(f"使用缓存的邮件配置: {cache_key}")
            return config
    
    # 缓存过期或不存在，从数据库查询
    try:
        from sqlalchemy.orm import sessionmaker
        from app.core.database import engine
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            if config_id:
                # 查询指定配置
                config = db.query(EmailConfig).filter(
                    EmailConfig.id == config_id,
                    EmailConfig.is_active == True
                ).first()
            else:
                # 查询默认配置
                config = db.query(EmailConfig).filter(
                    EmailConfig.is_default == True,
                    EmailConfig.is_active == True
                ).first()
            
            if config:
                # 缓存配置
                _email_config_cache[cache_key] = (config, datetime.now())
                logger.info(f"邮件配置已缓存: {config.config_name}")
            
            return config
        finally:
            db.close()
    except Exception as e:
        logger.error(f"查询邮件配置失败: {e}")
        return None


def clear_email_config_cache(config_id=None):
    """
    清除邮件配置缓存
    :param config_id: 配置ID，None表示清除所有缓存
    """
    if config_id is None:
        _email_config_cache.clear()
        logger.info("已清除所有邮件配置缓存")
    else:
        cache_key = f"email_config_{config_id}"
        if cache_key in _email_config_cache:
            del _email_config_cache[cache_key]
            logger.info(f"已清除邮件配置缓存: {cache_key}")


class EmailService:
    """邮件服务类 - 仅使用数据库配置"""

    def __init__(self, config_id=None):
        """
        初始化邮件服务
        :param config_id: 指定的配置ID，None则使用默认配置
        """
        self.smtp_server = None
        self.smtp_port = None
        self.smtp_user = None
        self.smtp_password = None
        self.smtp_use_tls = None
        self.smtp_use_ssl = None
        self.from_email = None
        self.from_name = None

        if config_id:
            self._load_config_by_id(config_id)
        else:
            self._load_default_config()

    def _load_default_config(self):
        """加载默认邮箱配置（使用缓存）"""
        try:
            # 使用缓存获取配置
            config = _get_cached_email_config(None)
            
            if config:
                self._set_config(config)
                logger.debug(f"使用默认邮箱配置: {config.config_name}")
            else:
                logger.error("未找到可用的默认邮箱配置")
                raise ValueError("未找到可用的默认邮箱配置，请先在系统中配置邮箱")

        except Exception as e:
            logger.error(f"加载默认邮箱配置失败: {e}")
            raise ValueError(f"加载邮箱配置失败: {e}")

    def _load_config_by_id(self, config_id):
        """根据ID加载指定邮箱配置（使用缓存）"""
        try:
            # 使用缓存获取配置
            config = _get_cached_email_config(config_id)
            
            if config:
                self._set_config(config)
                logger.debug(f"使用指定邮箱配置: {config.config_name}")
            else:
                logger.error(f"未找到ID为{config_id}的邮箱配置")
                raise ValueError(f"未找到ID为{config_id}的邮箱配置")

        except Exception as e:
            logger.error(f"加载指定邮箱配置失败: {e}")
            raise ValueError(f"加载邮箱配置失败: {e}")

    def _set_config(self, config):
        """设置邮箱配置"""
        self.smtp_server = config.smtp_host
        self.smtp_port = config.smtp_port
        self.smtp_user = config.smtp_user
        self.smtp_password = config.smtp_password
        self.smtp_use_tls = config.smtp_use_tls
        self.smtp_use_ssl = config.smtp_use_ssl
        self.from_email = config.from_email or config.smtp_user
        self.from_name = config.from_name

    def _validate_config(self):
        """验证邮箱配置是否完整"""
        if not all([self.smtp_server, self.smtp_port, self.smtp_user, self.smtp_password]):
            raise ValueError("邮箱配置不完整，请检查SMTP服务器、端口、用户名和密码配置")
        
        # 验证 from_email 是否存在（QQ邮箱要求）
        if not self.from_email:
            raise ValueError("发件人邮箱地址未配置")

    def test_connection(self) -> Dict[str, Any]:
        """测试SMTP连接"""
        try:
            self._validate_config()

            logger.info(f"测试SMTP连接: {self.smtp_server}:{self.smtp_port}")

            server = None
            try:
                if self.smtp_use_ssl:
                    server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=10)
                    logger.info("SSL连接建立成功")
                else:
                    server = smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10)
                    logger.info("SMTP连接建立成功")

                    if self.smtp_use_tls:
                        server.starttls()
                        logger.info("TLS加密启用成功")

                # 测试认证
                server.login(self.smtp_user, self.smtp_password)
                logger.info("SMTP认证成功")

                return {
                    "success": True,
                    "message": "SMTP连接和认证测试成功"
                }

            finally:
                if server:
                    server.quit()

        except Exception as e:
            logger.error(f"SMTP连接测试失败: {str(e)}")
            return {
                "success": False,
                "message": f"SMTP连接测试失败: {str(e)}"
            }
    
    def send_email(
        self,
        to_emails: List[str],
        subject: str,
        content: str,
        content_type: str = "html",
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """发送邮件"""
        try:
            # 验证配置
            self._validate_config()

            logger.info(f"开始发送邮件: {subject} -> {to_emails}")
            logger.info(f"SMTP配置: {self.smtp_server}:{self.smtp_port}, TLS={self.smtp_use_tls}, SSL={self.smtp_use_ssl}")

            # 创建邮件消息
            msg = MIMEMultipart()
            
            # 设置 From 头，符合 RFC5322 和 RFC2047 标准
            if self.from_name and self.from_name.strip():
                # 如果有发件人名称，使用 Header 编码以支持中文和特殊字符
                try:
                    # 尝试编码发件人名称
                    encoded_name = Header(self.from_name.strip(), 'utf-8').encode()
                    from_header = f"{encoded_name} <{self.from_email}>"
                except Exception as e:
                    logger.warning(f"发件人名称编码失败: {e}，仅使用邮箱地址")
                    from_header = self.from_email
            else:
                # 如果没有发件人名称，只使用邮箱地址
                from_header = self.from_email
            
            msg['From'] = from_header
            logger.debug(f"From header: {from_header}")
            
            # 设置 Subject，也需要编码以支持中文
            msg['Subject'] = Header(subject, 'utf-8')

            # 处理收件人
            if isinstance(to_emails, str):
                to_emails = [to_emails]
            msg['To'] = ', '.join(to_emails)

            # 添加邮件内容
            if content_type.lower() == "html":
                msg.attach(MIMEText(content, 'html', 'utf-8'))
            else:
                msg.attach(MIMEText(content, 'plain', 'utf-8'))

            # 添加附件
            if attachments:
                for attachment in attachments:
                    self._add_attachment(msg, attachment)

            # 发送邮件
            server = None
            try:
                logger.info("正在建立SMTP连接...")

                if self.smtp_use_ssl:
                    # 使用 SSL 连接
                    logger.info("使用SSL连接")
                    server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=30)
                else:
                    # 使用普通连接
                    logger.info("使用普通SMTP连接")
                    server = smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30)

                    if self.smtp_use_tls:
                        # 启用 TLS
                        logger.info("启用TLS加密")
                        server.starttls()

                logger.info("SMTP连接建立成功，开始认证...")

                # 登录认证
                server.login(self.smtp_user, self.smtp_password)
                logger.info("SMTP认证成功，开始发送邮件...")

                # 发送邮件
                server.send_message(msg, to_addrs=to_emails)
                logger.info("邮件发送完成")

            except smtplib.SMTPAuthenticationError as e:
                logger.error(f"SMTP认证失败: {str(e)}")
                raise Exception(f"邮箱认证失败，请检查用户名和密码: {str(e)}")
            except smtplib.SMTPConnectError as e:
                logger.error(f"SMTP连接失败: {str(e)}")
                raise Exception(f"无法连接到SMTP服务器: {str(e)}")
            except smtplib.SMTPServerDisconnected as e:
                logger.error(f"SMTP连接意外断开: {str(e)}")
                raise Exception(f"SMTP连接意外断开: {str(e)}")
            except Exception as e:
                logger.error(f"SMTP操作失败: {str(e)}")
                raise Exception(f"邮件发送失败: {str(e)}")
            finally:
                if server:
                    try:
                        server.quit()
                        logger.info("SMTP连接已关闭")
                    except:
                        pass

            logger.info(f"邮件发送成功: {subject} -> {to_emails}")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败: {str(e)}")
            return False
    
    def _add_attachment(self, msg: MIMEMultipart, attachment: Dict[str, Any]):
        """添加附件"""
        try:
            with open(attachment['path'], "rb") as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {attachment["filename"]}'
            )
            msg.attach(part)
            
        except Exception as e:
            logger.error(f"添加附件失败: {str(e)}")
    
    def send_template_email(
        self,
        to_emails: List[str],
        template_code: str,
        template_vars: Dict[str, Any],
        db_session=None
    ) -> bool:
        """使用模板发送邮件"""
        try:
            template_info = self._get_template(template_code)
            if not template_info:
                logger.error(f"未找到模板: {template_code}")
                return False

            subject = self._render_template(template_info['subject'], template_vars)
            content = self._render_template(template_info['content'], template_vars)

            return self.send_email(to_emails, subject, content, "html")

        except Exception as e:
            logger.error(f"模板邮件发送失败: {str(e)}")
            return False
    
    def _render_template(self, template_str: str, variables: Dict[str, Any]) -> str:
        """渲染模板"""
        template = Template(template_str)
        return template.render(**variables)

    def _get_template(self, template_code: str) -> Optional[Dict[str, str]]:
        """获取邮件模板"""
        templates = {
            'welcome': {
                'subject': '欢迎注册FRP代理服务',
                'content': '''
                <h2>欢迎注册FRP代理服务！</h2>
                <p>亲爱的 {{ username }}，</p>
                <p>感谢您注册我们的FRP代理服务。您的账户已经创建成功。</p>
                <p>您可以登录系统开始使用我们的服务。</p>
                <p>如有任何问题，请联系我们的客服。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'order_paid': {
                'subject': '订单支付成功通知',
                'content': '''
                <h2>订单支付成功</h2>
                <p>亲爱的 {{ username }}，</p>
                <p>您的订单 {{ order_no }} 已支付成功。</p>
                <p>订单详情：</p>
                <ul>
                    <li>服务器：{{ server_name }}</li>
                    <li>金额：￥{{ amount }}</li>
                    <li>时长：{{ duration }}天</li>
                </ul>
                <p>服务将在24小时内开通，请耐心等待。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'service_activated': {
                'subject': 'FRP服务开通通知',
                'content': '''
                <h2>FRP服务已开通</h2>
                <p>亲爱的 {{ username }}，</p>
                <p>您的FRP服务已成功开通。</p>
                <p>服务详情：</p>
                <ul>
                    <li>服务器：{{ server_name }}</li>
                    <li>用户名：{{ frp_username }}</li>
                    <li>密码：{{ frp_password }}</li>
                    <li>到期时间：{{ expire_date }}</li>
                </ul>
                <p>请登录系统下载配置文件。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'service_expiring': {
                'subject': 'FRP服务即将到期提醒',
                'content': '''
                <h2>服务即将到期</h2>
                <p>亲爱的 {{ username }}，</p>
                <p>您的FRP服务将在 {{ days_left }} 天后到期。</p>
                <p>服务详情：</p>
                <ul>
                    <li>服务器：{{ server_name }}</li>
                    <li>到期时间：{{ expire_date }}</li>
                </ul>
                <p>请及时续费以免影响使用。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'verification_code': {
                'subject': '邮箱验证码',
                'content': '''
                <h2>邮箱验证码</h2>
                <p>亲爱的用户，</p>
                <p>您的验证码是：<strong>{{ verification_code }}</strong></p>
                <p>验证码有效期为10分钟，请及时使用。</p>
                <p>如果这不是您的操作，请忽略此邮件。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'login_verification': {
                'subject': '登录验证码',
                'content': '''
                <h2>登录验证码</h2>
                <p>亲爱的用户，</p>
                <p>您的登录验证码是：<strong>{{ verification_code }}</strong></p>
                <p>验证码有效期为10分钟，请及时使用。</p>
                <p>如果这不是您的操作，请忽略此邮件。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'register_verification': {
                'subject': '注册验证码',
                'content': '''
                <h2>注册验证码</h2>
                <p>亲爱的用户，</p>
                <p>您的注册验证码是：<strong>{{ verification_code }}</strong></p>
                <p>验证码有效期为10分钟，请及时使用。</p>
                <p>如果这不是您的操作，请忽略此邮件。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            },
            'password_reset': {
                'subject': '密码重置验证码',
                'content': '''
                <h2>密码重置验证码</h2>
                <p>亲爱的用户，</p>
                <p>您的密码重置验证码是：<strong>{{ verification_code }}</strong></p>
                <p>验证码有效期为10分钟，请及时使用。</p>
                <p>如果这不是您的操作，请忽略此邮件。</p>
                <br>
                <p>FRP代理服务团队</p>
                '''
            }
        }

        return templates.get(template_code)

    
    def send_verification_code(self, email: str, code: str, purpose: str = "验证") -> bool:
        """发送验证码邮件"""
        try:
            template_vars = {
                'verification_code': code,
                'purpose': purpose
            }

            # 根据用途选择模板
            template_code = 'verification_code'
            if purpose == "登录":
                template_code = 'login_verification'
            elif purpose == "注册":
                template_code = 'register_verification'
            elif purpose == "重置密码":
                template_code = 'password_reset'

            return self.send_template_email([email], template_code, template_vars)

        except Exception as e:
            logger.error(f"验证码邮件发送失败: {str(e)}")
            return False
    
    def send_welcome_email(self, email: str, username: str) -> bool:
        """发送欢迎邮件"""
        return self.send_template_email(
            [email],
            'welcome',
            {'username': username}
        )
    
    def send_order_notification(
        self,
        email: str,
        username: str,
        order_no: str,
        server_name: str,
        amount: float,
        duration: int
    ) -> bool:
        """发送订单通知邮件"""
        return self.send_template_email(
            [email],
            'order_paid',
            {
                'username': username,
                'order_no': order_no,
                'server_name': server_name,
                'amount': amount,
                'duration': duration
            }
        )
    
    def send_service_activation_email(
        self,
        email: str,
        username: str,
        server_name: str,
        frp_username: str,
        frp_password: str,
        expire_date: str
    ) -> bool:
        """发送服务开通通知邮件"""
        return self.send_template_email(
            [email],
            'service_activated',
            {
                'username': username,
                'server_name': server_name,
                'frp_username': frp_username,
                'frp_password': frp_password,
                'expire_date': expire_date
            }
        )
    
    def send_expiring_notification(
        self,
        email: str,
        username: str,
        server_name: str,
        expire_date: str,
        days_left: int
    ) -> bool:
        """发送即将到期通知邮件"""
        return self.send_template_email(
            [email],
            'service_expiring',
            {
                'username': username,
                'server_name': server_name,
                'expire_date': expire_date,
                'days_left': days_left
            }
        )


# 全局邮件服务实例
email_service = None


def get_email_service(config_id=None, required=False) -> EmailService:
    """
    获取邮件服务实例
    :param config_id: 指定的配置ID，None则使用默认配置
    :param required: 是否必须可用，True时配置缺失将抛出异常
    """
    global email_service

    try:
        if config_id:
            # 使用指定配置创建新实例
            return EmailService(config_id=config_id)

        # 使用缓存的全局实例或创建新的默认实例
        if email_service is None:
            email_service = EmailService()

        return email_service

    except Exception as e:
        logger.error(f"获取邮件服务失败: {e}")
        
        # 如果是关键流程（required=True），则抛出异常
        if required:
            raise ValueError(f"邮件服务不可用，无法完成操作: {e}")
        
        # 非关键流程返回禁用的邮件服务实例作为备用
        logger.warning("返回禁用的邮件服务实例（仅用于非关键流程）")
        
        class DisabledEmailService:
            def send_email(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过发送")
                return False
            def send_template_email(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过模板邮件发送")
                return False
            def send_verification_code(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过验证码发送")
                return False
            def send_welcome_email(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过欢迎邮件发送")
                return False
            def send_order_notification(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过订单通知发送")
                return False
            def send_service_activation_email(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过服务开通邮件发送")
                return False
            def send_expiring_notification(self, *args, **kwargs):
                logger.warning("邮件服务不可用，跳过到期通知发送")
                return False

        return DisabledEmailService()


def create_email_service_with_config(config: EmailConfig) -> EmailService:
    """使用指定配置创建邮件服务实例"""
    service = EmailService()
    service._set_config(config)
    return service


def reload_email_service():
    """重新加载邮件服务配置"""
    global email_service
    email_service = None


def get_smtp_config_suggestions(email_domain: str) -> Dict[str, Any]:
    """根据邮箱域名获取SMTP配置建议"""
    suggestions = {
        'gmail.com': {
            'smtp_host': 'smtp.gmail.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '需要使用应用专用密码，不能使用普通密码'
        },
        'qq.com': {
            'smtp_host': 'smtp.qq.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '需要开启SMTP服务并获取授权码'
        },
        '163.com': {
            'smtp_host': 'smtp.163.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '需要开启SMTP服务并设置授权密码'
        },
        '126.com': {
            'smtp_host': 'smtp.126.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '需要开启SMTP服务并设置授权密码'
        },
        'outlook.com': {
            'smtp_host': 'smtp-mail.outlook.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '可能需要应用专用密码'
        },
        'hotmail.com': {
            'smtp_host': 'smtp-mail.outlook.com',
            'smtp_port': 587,
            'smtp_use_tls': True,
            'smtp_use_ssl': False,
            'note': '可能需要应用专用密码'
        }
    }

    return suggestions.get(email_domain.lower(), {
        'smtp_host': '',
        'smtp_port': 587,
        'smtp_use_tls': True,
        'smtp_use_ssl': False,
        'note': '请联系邮箱服务商获取SMTP配置信息'
    })
