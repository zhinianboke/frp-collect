"""
定时任务服务
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import List
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import FrpConfig, Server, User, Order
# 服务器监控服务导入已删除
# from app.services.monitor_service import get_server_monitor_service
from app.services.email_service import get_email_service

logger = logging.getLogger(__name__)


class SchedulerService:
    """定时任务服务"""

    def __init__(self):
        self.email_service = None
        self._init_email_service()

    def _init_email_service(self):
        """初始化邮件服务"""
        try:
            self.email_service = get_email_service()
            logger.info("邮件服务初始化成功")
        except Exception as e:
            logger.warning(f"邮件服务初始化失败: {e}")
            self.email_service = None

    def _ensure_email_service(self):
        """确保邮件服务可用"""
        if self.email_service is None:
            self._init_email_service()
        return self.email_service is not None
    
    async def run_scheduled_tasks(self):
        """运行所有定时任务"""
        logger.info("开始执行定时任务")

        try:
            db = next(get_db())

            # 每小时执行的任务
            await self.check_expired_configs(db)

            # 临时禁用服务器监控任务
            # await self.monitor_servers(db)

            # 每天执行的任务
            current_hour = datetime.now().hour
            if current_hour == 9:  # 每天上午9点执行
                await self.send_expiring_notifications(db)
                await self.cleanup_old_data(db)

            db.close()

        except Exception as e:
            logger.error(f"执行定时任务失败: {str(e)}")
    
    async def check_expired_configs(self, db: Session):
        """检查过期配置"""
        try:
            logger.info("检查过期配置")
            
            # 查找已过期但状态仍为active的配置
            # 使用YYYY-MM-DD格式确保字符串比较的正确性
            today = datetime.now().date().strftime('%Y-%m-%d')
            
            # 由于mdate字段存储的是YYYY-MM-DD格式字符串，可以直接字符串比较
            # YYYY-MM-DD格式的字典序等同于日期顺序
            expired_configs = db.query(FrpConfig).filter(
                FrpConfig.status == 'active',
                FrpConfig.mdate.isnot(None),  # 确保mdate不为空
                FrpConfig.mdate != '',  # 确保mdate不为空字符串
                FrpConfig.mdate < today
            ).all()
            
            for config in expired_configs:
                # 更新配置状态为过期
                config.status = 'expired'
                logger.info(f"配置 {config.id} (用户: {config.user_id}) 已过期")
            
            if expired_configs:
                db.commit()
                logger.info(f"处理了 {len(expired_configs)} 个过期配置")
            
        except Exception as e:
            logger.error(f"检查过期配置失败: {str(e)}")
            db.rollback()
    
    async def send_expiring_notifications(self, db: Session):
        """发送即将到期通知"""
        try:
            logger.info("发送即将到期通知")
            
            # 查找7天内到期的配置
            today = datetime.now().date().strftime('%Y-%m-%d')
            expire_date = (datetime.now().date() + timedelta(days=7)).strftime('%Y-%m-%d')
            expiring_configs = db.query(FrpConfig).filter(
                FrpConfig.status == 'active',
                FrpConfig.mdate.isnot(None),
                FrpConfig.mdate != '',
                FrpConfig.mdate <= expire_date,
                FrpConfig.mdate >= today
            ).all()
            
            for config in expiring_configs:
                try:
                    # 获取服务器信息
                    server = db.query(Server).filter(Server.id == config.server_id).first()
                    if not server:
                        continue
                    
                    # 计算剩余天数
                    expire_datetime = datetime.strptime(config.mdate, '%Y-%m-%d')
                    days_left = (expire_datetime - datetime.now()).days
                    
                    # 查找用户邮箱（通过订单关联）
                    order = db.query(Order).join(User).filter(
                        Order.server_id == server.id,
                        Order.status == 'active'
                    ).first()
                    
                    if order and order.user:
                        # 发送到期提醒邮件
                        if self._ensure_email_service():
                            self.email_service.send_expiring_notification(
                                email=order.user.email,
                                username=order.user.username,
                                server_name=server.name,
                                expire_date=config.mdate,
                                days_left=days_left
                            )
                            logger.info(f"已发送到期提醒: 用户 {order.user.username}, 服务器 {server.name}")
                        else:
                            logger.warning(f"邮件服务不可用，跳过到期提醒: 用户 {order.user.username}, 服务器 {server.name}")
                
                except Exception as e:
                    logger.error(f"发送到期通知失败: {str(e)}")
            
            if expiring_configs:
                logger.info(f"发送了 {len(expiring_configs)} 个到期通知")
            
        except Exception as e:
            logger.error(f"发送即将到期通知失败: {str(e)}")
    
    async def cleanup_old_data(self, db: Session):
        """清理旧数据"""
        try:
            logger.info("开始清理旧数据")

            # 清理30天前的监控记录（ServerMonitor 已删除，跳过）
            logger.info("ServerMonitor 模型已删除，跳过监控记录清理")

            # 清理90天前的审计日志（AuditLog 已删除，跳过）
            logger.info("AuditLog 模型已删除，跳过审计日志清理")

            # 清理90天前的任务执行日志
            cutoff_date_90 = datetime.now() - timedelta(days=90)

            from app.models import TaskExecutionLog
            old_task_logs = db.query(TaskExecutionLog).filter(
                TaskExecutionLog.created_at < cutoff_date_90
            )

            task_log_count = old_task_logs.count()
            old_task_logs.delete()

            # 清理90天前的余额日志
            from app.models import BalanceLog
            old_balance_logs = db.query(BalanceLog).filter(
                BalanceLog.created_at < cutoff_date_90
            )

            balance_log_count = old_balance_logs.count()
            old_balance_logs.delete()

            db.commit()

            logger.info(f"清理完成: 删除了 {task_log_count} 条任务执行日志, {balance_log_count} 条余额日志")

        except Exception as e:
            logger.error(f"清理旧数据失败: {str(e)}")
            db.rollback()
    
    async def auto_renew_orders(self, db: Session):
        """自动续费订单（如果用户开启了自动续费）"""
        try:
            logger.info("检查自动续费订单")
            
            # 查找即将到期且开启自动续费的订单
            expire_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            
            # 这里需要在订单表中添加auto_renew字段
            # 暂时跳过自动续费功能
            
            logger.info("自动续费检查完成")
            
        except Exception as e:
            logger.error(f"自动续费检查失败: {str(e)}")
    
    async def generate_daily_report(self, db: Session):
        """生成日报"""
        try:
            logger.info("生成日报")
            
            # 统计今日数据（使用datetime对象而不是字符串）
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
            # 新增用户数
            new_users = db.query(User).filter(
                User.created_at >= today_start
            ).count()
            
            # 新增订单数
            new_orders = db.query(Order).filter(
                Order.created_at >= today_start
            ).count()
            
            # 收入统计
            paid_orders = db.query(Order).filter(
                Order.created_at >= today_start,
                Order.status == 'paid'
            ).all()
            
            daily_revenue = sum(order.amount for order in paid_orders)
            
            # 服务器状态统计
            total_servers = db.query(Server).count()
            active_servers = db.query(Server).filter(Server.status == 'active').count()
            
            # 活跃配置数
            active_configs = db.query(FrpConfig).filter(FrpConfig.status == 'active').count()
            
            # 发送日报邮件给管理员
            admins = db.query(User).filter(
                User.role.in_(['SUPER_ADMIN', 'ADMIN'])
            ).all()
            
            if admins:
                admin_emails = [admin.email for admin in admins]
                
                subject = f"FRP系统日报 - {today}"
                content = f"""
                <h2>FRP系统日报</h2>
                <p>日期: {today}</p>
                
                <h3>用户统计</h3>
                <ul>
                    <li>新增用户: {new_users} 人</li>
                    <li>新增订单: {new_orders} 个</li>
                    <li>今日收入: ￥{daily_revenue:.2f}</li>
                </ul>
                
                <h3>服务器状态</h3>
                <ul>
                    <li>总服务器数: {total_servers} 台</li>
                    <li>在线服务器: {active_servers} 台</li>
                    <li>活跃配置: {active_configs} 个</li>
                </ul>
                
                <p>报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                """
                
                if self._ensure_email_service():
                    self.email_service.send_email(admin_emails, subject, content, "html")
                    logger.info(f"已发送日报邮件给 {len(admin_emails)} 个管理员")
                else:
                    logger.warning("邮件服务不可用，跳过日报邮件发送")
            
        except Exception as e:
            logger.error(f"生成日报失败: {str(e)}")


# 全局调度器实例
scheduler_service = SchedulerService()


def get_scheduler_service() -> SchedulerService:
    """获取调度器服务实例"""
    return scheduler_service


# 调度器已完全禁用
