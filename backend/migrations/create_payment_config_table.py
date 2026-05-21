"""
创建支付配置表的迁移脚本
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import engine

def upgrade():
    """创建支付配置表"""
    with engine.connect() as conn:
        # 创建支付配置表
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS `frp_payment_configs` (
                `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
                `user_id` INT NOT NULL COMMENT '用户ID',
                `payment_type` VARCHAR(20) NOT NULL COMMENT '支付类型: alipay, wechat, qq',
                `channel_type` VARCHAR(20) NOT NULL COMMENT '支付渠道: alipay, alipay_f2f, codepay, epay, wechat',
                `is_enabled` BOOLEAN DEFAULT FALSE COMMENT '是否启用',
                `config_data` JSON COMMENT '配置数据',
                `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                
                -- 外键约束
                FOREIGN KEY (`user_id`) REFERENCES `frp_users`(`id`) ON DELETE CASCADE,
                
                -- 索引
                INDEX `idx_user_id` (`user_id`),
                INDEX `idx_payment_type` (`payment_type`),
                INDEX `idx_channel_type` (`channel_type`),
                INDEX `idx_is_enabled` (`is_enabled`),
                
                -- 唯一约束：每个用户每种支付类型只能有一个配置
                UNIQUE KEY `uk_user_payment_type` (`user_id`, `payment_type`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='支付配置表'
        """))
        conn.commit()
        print("✅ 成功创建支付配置表 frp_payment_configs")

def downgrade():
    """删除支付配置表"""
    with engine.connect() as conn:
        # 删除支付配置表
        conn.execute(text("DROP TABLE IF EXISTS `frp_payment_configs`"))
        conn.commit()
        print("✅ 成功删除支付配置表 frp_payment_configs")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='支付配置表迁移')
    parser.add_argument('--action', choices=['upgrade', 'downgrade'], default='upgrade',
                       help='迁移操作: upgrade=创建表, downgrade=删除表')
    
    args = parser.parse_args()
    
    try:
        if args.action == 'upgrade':
            upgrade()
        else:
            downgrade()
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        sys.exit(1)
