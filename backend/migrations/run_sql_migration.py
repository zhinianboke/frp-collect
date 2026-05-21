"""
执行SQL迁移脚本
"""

import os
import pymysql

def run_sql_migration():
    """执行SQL迁移"""
    
    # 数据库连接配置（从环境变量读取）
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'frp_collect'),
        'charset': 'utf8mb4'
    }
    
    # 读取SQL文件
    sql_file = os.path.join(os.path.dirname(__file__), 'add_parent_admin_id.sql')
    
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 连接数据库
        connection = pymysql.connect(**config)
        
        try:
            with connection.cursor() as cursor:
                # 执行SQL语句
                for statement in sql_content.split(';'):
                    statement = statement.strip()
                    if statement and not statement.startswith('--'):
                        cursor.execute(statement)
                
                # 提交事务
                connection.commit()
                print("✅ SQL迁移执行成功")
                
        finally:
            connection.close()
            
    except Exception as e:
        print(f"❌ SQL迁移执行失败: {str(e)}")
        raise

if __name__ == "__main__":
    print("🚀 开始执行SQL迁移...")
    run_sql_migration()
