"""
添加售后服务配置表
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def add_support_config_table():
    """添加售后服务配置表"""
    engine = create_engine(settings.DATABASE_URL)
    
    # 创建支持配置表的SQL
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS frp_support_configs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        qq_service JSON DEFAULT '{"enabled": false, "qq_number": "", "service_time": "9:00-22:00"}',
        wechat_service JSON DEFAULT '{"enabled": false, "wechat_id": "", "service_time": "9:00-22:00"}',
        FOREIGN KEY (user_id) REFERENCES frp_users (id) ON DELETE CASCADE
    );
    """

    # 创建索引
    create_index_sql = """
    CREATE INDEX IF NOT EXISTS idx_frp_support_configs_user_id ON frp_support_configs (user_id);
    """
    
    try:
        with engine.connect() as conn:
            # 创建表
            conn.execute(text(create_table_sql))
            print("✅ 支持配置表创建成功")
            
            # 创建索引
            conn.execute(text(create_index_sql))
            print("✅ 支持配置表索引创建成功")
            
            # 提交事务
            conn.commit()
            print("✅ 数据库迁移完成")
            
    except Exception as e:
        print(f"❌ 数据库迁移失败: {e}")
        raise

if __name__ == "__main__":
    add_support_config_table()
