"""
添加 max_tunnels 字段到 frp_config_info 表
"""
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def add_max_tunnels_field():
    """添加 max_tunnels 字段到 frp_config_info 表"""
    try:
        # 从环境变量获取数据库配置
        db_host = os.getenv('DB_HOST', 'localhost')
        db_port = os.getenv('DB_PORT', '3306')
        db_user = os.getenv('DB_USER', 'root')
        db_password = os.getenv('DB_PASSWORD', '')
        db_name = os.getenv('DB_NAME', 'frp_db')
        
        # 创建数据库连接URL
        database_url = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
        
        # 创建数据库引擎
        engine = create_engine(database_url)
        
        with engine.connect() as conn:
            # 检查字段是否已存在
            result = conn.execute(text("""
                SELECT COUNT(*) as count
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = :db_name
                AND TABLE_NAME = 'frp_config_info'
                AND COLUMN_NAME = 'max_tunnels'
            """), {"db_name": db_name})
            
            field_exists = result.fetchone()[0] > 0
            
            if not field_exists:
                print("添加 max_tunnels 字段...")
                
                # 添加字段
                conn.execute(text("""
                    ALTER TABLE frp_config_info
                    ADD COLUMN max_tunnels INT DEFAULT 5 COMMENT '最大通道数量'
                    AFTER status
                """))
                
                # 为历史数据设置默认值
                conn.execute(text("""
                    UPDATE frp_config_info
                    SET max_tunnels = 5
                    WHERE max_tunnels IS NULL
                """))
                
                conn.commit()
                print("[OK] max_tunnels 字段添加成功")
                return True
            else:
                print("[OK] max_tunnels 字段已存在")
                
                # 确保历史数据有默认值
                conn.execute(text("""
                    UPDATE frp_config_info
                    SET max_tunnels = 5
                    WHERE max_tunnels IS NULL OR max_tunnels = 0
                """))
                conn.commit()
                print("[OK] 历史数据已更新默认值")
                return False
                
    except Exception as e:
        print(f"[ERROR] 添加 max_tunnels 字段失败: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        print("=" * 50)
        print("开始数据库迁移: 添加套餐通道数量限制")
        print("=" * 50)
        
        add_max_tunnels_field()
        
        print("=" * 50)
        print("[OK] 数据库迁移完成")
        print("=" * 50)
        
    except Exception as e:
        print(f"[ERROR] 数据库迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)

if __name__ == "__main__":
    main()

