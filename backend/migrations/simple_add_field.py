"""
简单添加parent_admin_id字段
"""

import os
import pymysql

def add_field():
    """添加字段"""
    
    # 数据库连接配置（从环境变量读取）
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'frp_collect'),
        'charset': 'utf8mb4'
    }
    
    try:
        # 连接数据库
        connection = pymysql.connect(**config)
        
        with connection.cursor() as cursor:
            # 检查字段是否已存在
            cursor.execute("""
                SELECT COUNT(*) 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = %s
                AND TABLE_NAME = 'frp_users' 
                AND COLUMN_NAME = 'parent_admin_id'
            """, (config['database'],))
            
            field_exists = cursor.fetchone()[0] > 0
            
            if field_exists:
                print("✅ parent_admin_id字段已存在")
            else:
                # 添加字段
                cursor.execute("""
                    ALTER TABLE frp_users 
                    ADD COLUMN parent_admin_id INT NULL 
                    COMMENT '所属管理员ID（仅普通用户）'
                """)
                print("✅ 成功添加parent_admin_id字段")
            
            # 检查外键是否已存在
            cursor.execute("""
                SELECT COUNT(*) 
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
                WHERE TABLE_SCHEMA = %s
                AND TABLE_NAME = 'frp_users' 
                AND CONSTRAINT_NAME = 'fk_parent_admin'
            """, (config['database'],))
            
            fk_exists = cursor.fetchone()[0] > 0
            
            if fk_exists:
                print("✅ 外键约束已存在")
            else:
                # 添加外键约束
                cursor.execute("""
                    ALTER TABLE frp_users 
                    ADD CONSTRAINT fk_parent_admin 
                    FOREIGN KEY (parent_admin_id) REFERENCES frp_users(id) 
                    ON DELETE SET NULL
                """)
                print("✅ 成功添加外键约束")
            
            # 提交事务
            connection.commit()
            
        connection.close()
        print("✅ 数据库迁移完成")
        
    except Exception as e:
        print(f"❌ 迁移失败: {str(e)}")
        raise

if __name__ == "__main__":
    print("🚀 开始添加parent_admin_id字段...")
    add_field()
