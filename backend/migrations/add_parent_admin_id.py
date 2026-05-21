"""
添加parent_admin_id字段到frp_users表
用于记录普通用户属于哪个管理员
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def add_parent_admin_id_field():
    """添加parent_admin_id字段"""
    
    # 创建数据库连接
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # 检查字段是否已存在
            check_sql = """
            SELECT COUNT(*) as count
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = 'frp_users' 
            AND COLUMN_NAME = 'parent_admin_id'
            """
            
            result = conn.execute(text(check_sql))
            field_exists = result.fetchone()[0] > 0
            
            if field_exists:
                print("✅ parent_admin_id字段已存在，跳过添加")
                return
            
            # 添加parent_admin_id字段
            add_column_sql = """
            ALTER TABLE frp_users 
            ADD COLUMN parent_admin_id INT NULL 
            COMMENT '所属管理员ID（仅普通用户）'
            """
            
            conn.execute(text(add_column_sql))
            
            # 添加外键约束
            add_fk_sql = """
            ALTER TABLE frp_users 
            ADD CONSTRAINT fk_parent_admin 
            FOREIGN KEY (parent_admin_id) REFERENCES frp_users(id) 
            ON DELETE SET NULL
            """
            
            conn.execute(text(add_fk_sql))
            
            # 提交事务
            conn.commit()
            
            print("✅ 成功添加parent_admin_id字段和外键约束")
            
    except Exception as e:
        print(f"❌ 添加parent_admin_id字段失败: {str(e)}")
        raise

def rollback_parent_admin_id_field():
    """回滚parent_admin_id字段"""
    
    # 创建数据库连接
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # 删除外键约束
            try:
                drop_fk_sql = """
                ALTER TABLE frp_users 
                DROP FOREIGN KEY fk_parent_admin
                """
                conn.execute(text(drop_fk_sql))
                print("✅ 成功删除外键约束")
            except Exception as e:
                print(f"⚠️ 删除外键约束失败（可能不存在）: {str(e)}")
            
            # 删除字段
            try:
                drop_column_sql = """
                ALTER TABLE frp_users 
                DROP COLUMN parent_admin_id
                """
                conn.execute(text(drop_column_sql))
                print("✅ 成功删除parent_admin_id字段")
            except Exception as e:
                print(f"⚠️ 删除字段失败（可能不存在）: {str(e)}")
            
            # 提交事务
            conn.commit()
            
    except Exception as e:
        print(f"❌ 回滚parent_admin_id字段失败: {str(e)}")
        raise

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='管理parent_admin_id字段')
    parser.add_argument('--rollback', action='store_true', help='回滚更改')
    
    args = parser.parse_args()
    
    if args.rollback:
        print("🔄 开始回滚parent_admin_id字段...")
        rollback_parent_admin_id_field()
    else:
        print("🚀 开始添加parent_admin_id字段...")
        add_parent_admin_id_field()
