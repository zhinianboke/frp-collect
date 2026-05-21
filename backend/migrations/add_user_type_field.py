"""
添加user_type字段到frp_users表
用于区分买家和卖家
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def add_user_type_field():
    """添加user_type字段"""
    print("🔧 检查并添加user_type字段...")
    
    try:
        from app.core.database import engine
        
        with engine.connect() as conn:
            # 检查字段是否已存在
            check_sql = text("""
                SELECT COUNT(*) as count
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'frp_users' 
                AND COLUMN_NAME = 'user_type'
            """)
            
            result = conn.execute(check_sql)
            field_exists = result.fetchone()[0] > 0
            
            if field_exists:
                print("✅ user_type字段已存在")
                return True
            
            # 添加user_type字段
            add_column_sql = text("""
                ALTER TABLE frp_users 
                ADD COLUMN user_type ENUM('buyer', 'seller') NOT NULL DEFAULT 'buyer'
                COMMENT '用户类型'
            """)
            
            conn.execute(add_column_sql)
            
            # 提交事务
            conn.commit()
            
            print("✅ 成功添加user_type字段")
            return True
            
    except Exception as e:
        print(f"❌ 添加user_type字段失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始添加user_type字段...")
    add_user_type_field()
