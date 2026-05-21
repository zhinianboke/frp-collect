"""
诊断邮件发送问题
检查邮件配置、日志输出、SMTP连接等
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.core.database import get_db
from app.models.email_config import EmailConfig
from app.services.email_service import EmailService
import logging

# 配置日志输出到控制台
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def check_email_config():
    """检查邮件配置"""
    print("\n" + "="*80)
    print("📧 检查邮件配置")
    print("="*80)
    
    db = next(get_db())
    try:
        # 查询默认邮件配置
        config = db.query(EmailConfig).filter(
            EmailConfig.is_default == True,
            EmailConfig.is_active == True
        ).first()
        
        if not config:
            print("❌ 未找到默认邮件配置！")
            print("\n请在管理后台配置邮件服务:")
            print("  1. 登录管理后台")
            print("  2. 进入 '系统管理' -> '邮件配置'")
            print("  3. 添加并启用默认邮件配置")
            return False
        
        print(f"✅ 找到默认邮件配置: {config.config_name}")
        print(f"   配置ID: {config.id}")
        print(f"   SMTP服务器: {config.smtp_host}")
        print(f"   SMTP端口: {config.smtp_port}")
        print(f"   SMTP用户: {config.smtp_user}")
        print(f"   使用TLS: {config.smtp_use_tls}")
        print(f"   使用SSL: {config.smtp_use_ssl}")
        print(f"   发件人邮箱: {config.from_email or config.smtp_user}")
        print(f"   发件人名称: {config.from_name}")
        print(f"   是否启用: {config.is_active}")
        print(f"   是否默认: {config.is_default}")
        
        # 检查密码是否配置
        if not config.smtp_password:
            print("❌ SMTP密码未配置！")
            return False
        else:
            print(f"   SMTP密码: {'*' * len(config.smtp_password)} (已配置)")
        
        return config
    except Exception as e:
        print(f"❌ 查询邮件配置失败: {e}")
        return False
    finally:
        db.close()


def test_smtp_connection(config):
    """测试SMTP连接"""
    print("\n" + "="*80)
    print("🔌 测试SMTP连接")
    print("="*80)
    
    try:
        email_service = EmailService()
        result = email_service.test_connection()
        
        if result.get('success'):
            print(f"✅ SMTP连接成功")
            print(f"   消息: {result.get('message')}")
            return True
        else:
            print(f"❌ SMTP连接失败")
            print(f"   错误: {result.get('message')}")
            print(f"\n建议检查:")
            print(f"   1. SMTP服务器地址和端口是否正确")
            print(f"   2. 用户名和密码是否正确")
            print(f"   3. 是否需要使用应用专用密码（如Gmail、QQ邮箱）")
            print(f"   4. 防火墙是否阻止了SMTP端口")
            return False
    except Exception as e:
        print(f"❌ SMTP连接测试异常: {e}")
        return False


def send_test_email(test_email):
    """发送测试邮件"""
    print("\n" + "="*80)
    print(f"📨 发送测试邮件到: {test_email}")
    print("="*80)
    
    try:
        email_service = EmailService()
        success = email_service.send_verification_code(
            email=test_email,
            code="123456",
            purpose="测试"
        )
        
        if success:
            print(f"✅ 测试邮件发送成功")
            print(f"\n请检查邮箱:")
            print(f"   1. 收件箱")
            print(f"   2. 垃圾邮件/spam文件夹")
            print(f"   3. 如果还是收不到，检查邮箱地址是否正确")
            return True
        else:
            print(f"❌ 测试邮件发送失败")
            print(f"\n请查看上方的详细错误日志")
            return False
    except Exception as e:
        print(f"❌ 发送测试邮件异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_redis():
    """检查Redis连接"""
    print("\n" + "="*80)
    print("🔍 检查Redis连接")
    print("="*80)
    
    try:
        from app.core.redis import redis_client
        
        # 测试Redis连接
        redis_client.ping()
        print("✅ Redis连接正常")
        
        # 检查验证码相关的key
        test_key = "email_code:*"
        keys = redis_client.keys(test_key)
        print(f"   当前验证码数量: {len(keys)}")
        
        if keys:
            print("   最近的验证码key:")
            for key in keys[:5]:
                ttl = redis_client.ttl(key)
                print(f"     - {key.decode() if isinstance(key, bytes) else key} (剩余TTL: {ttl}秒)")
        
        return True
    except Exception as e:
        print(f"❌ Redis连接失败: {e}")
        print(f"\n建议检查:")
        print(f"   1. Redis服务是否运行")
        print(f"   2. Redis连接配置是否正确（.env文件）")
        print(f"   3. 防火墙是否阻止了Redis端口")
        return False


def check_logs():
    """检查日志配置"""
    print("\n" + "="*80)
    print("📋 检查日志配置")
    print("="*80)
    
    import logging
    
    # 获取根日志记录器
    root_logger = logging.getLogger()
    print(f"根日志级别: {logging.getLevelName(root_logger.level)}")
    print(f"日志处理器数量: {len(root_logger.handlers)}")
    
    for i, handler in enumerate(root_logger.handlers):
        print(f"\n处理器 #{i+1}:")
        print(f"  类型: {type(handler).__name__}")
        print(f"  级别: {logging.getLevelName(handler.level)}")
        if hasattr(handler, 'baseFilename'):
            print(f"  文件: {handler.baseFilename}")
    
    # 检查email_service的日志记录器
    email_logger = logging.getLogger('app.services.email_service')
    print(f"\n邮件服务日志级别: {logging.getLevelName(email_logger.level)}")
    print(f"邮件服务日志处理器: {len(email_logger.handlers)}")
    
    print("\n💡 提示:")
    print("  如果日志级别为 WARNING 或更高，可能看不到详细的发送过程")
    print("  建议在 .env 文件中设置: DEBUG=True")


def main():
    """主函数"""
    print("\n" + "="*80)
    print("📧 邮件服务诊断工具")
    print("="*80)
    print("此工具将帮助您诊断邮件发送问题")
    print()
    
    # 1. 检查邮件配置
    config = check_email_config()
    if not config:
        print("\n❌ 邮件配置检查失败，无法继续诊断")
        return
    
    # 2. 检查Redis
    redis_ok = check_redis()
    
    # 3. 测试SMTP连接
    smtp_ok = test_smtp_connection(config)
    
    # 4. 检查日志配置
    check_logs()
    
    # 5. 询问是否发送测试邮件
    if smtp_ok:
        print("\n" + "="*80)
        test_email = input("是否发送测试邮件？请输入邮箱地址（直接回车跳过）: ").strip()
        
        if test_email:
            send_test_email(test_email)
    
    # 总结
    print("\n" + "="*80)
    print("📊 诊断总结")
    print("="*80)
    print(f"邮件配置: {'✅ 正常' if config else '❌ 异常'}")
    print(f"Redis连接: {'✅ 正常' if redis_ok else '❌ 异常'}")
    print(f"SMTP连接: {'✅ 正常' if smtp_ok else '❌ 异常'}")
    
    if config and redis_ok and smtp_ok:
        print("\n✅ 所有检查都通过了！")
        print("\n如果用户仍然收不到邮件，请检查:")
        print("  1. 邮箱的垃圾邮件文件夹")
        print("  2. 邮箱提供商是否阻止了来自您SMTP服务器的邮件")
        print("  3. 检查后端日志文件（logs/目录）查看详细发送日志")
        print("  4. 某些邮箱服务商（如Gmail）可能需要额外的域名验证（SPF、DKIM）")
    else:
        print("\n❌ 存在问题，请根据上述提示修复")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n❌ 诊断过程出错: {e}")
        import traceback
        traceback.print_exc()

