"""
添加售后服务配置表的服务条款和公告配置字段
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def add_support_config_fields():
    """添加售后服务配置表的新字段"""
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.connect() as conn:
        # 检查字段是否已存在
        try:
            # 添加服务条款配置字段
            conn.execute(text("""
                ALTER TABLE frp_support_configs
                ADD COLUMN service_terms JSON
            """))
            print("✅ 添加 service_terms 字段成功")
        except Exception as e:
            if "Duplicate column name" in str(e) or "already exists" in str(e):
                print("⚠️ service_terms 字段已存在，跳过")
            else:
                print(f"❌ 添加 service_terms 字段失败: {e}")

        try:
            # 添加公告配置字段
            conn.execute(text("""
                ALTER TABLE frp_support_configs
                ADD COLUMN notice_config JSON
            """))
            print("✅ 添加 notice_config 字段成功")
        except Exception as e:
            if "Duplicate column name" in str(e) or "already exists" in str(e):
                print("⚠️ notice_config 字段已存在，跳过")
            else:
                print(f"❌ 添加 notice_config 字段失败: {e}")
        
        # 提交事务
        conn.commit()
        print("✅ 数据库迁移完成")

if __name__ == "__main__":
    add_support_config_fields()
