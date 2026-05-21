"""
修复所有数据库ENUM列定义
确保数据库ENUM定义与Python枚举值完全一致
"""
from sqlalchemy import text
from app.core.database import engine


def fix_all_enum_columns():
    """修复所有ENUM列的数据库定义"""
    print("🔧 开始修复数据库ENUM列定义...")
    
    with engine.connect() as conn:
        try:
            # 1. 修复 frp_users.role
            print("📝 修复 frp_users.role...")
            conn.execute(text("""
                ALTER TABLE frp_users 
                MODIFY COLUMN role ENUM('SUPER_ADMIN', 'ADMIN', 'USER') 
                NOT NULL DEFAULT 'USER' 
                COMMENT '用户角色'
            """))
            conn.commit()
            print("   ✅ frp_users.role 修复完成")
            
            # 2. 修复 frp_users.status
            print("📝 修复 frp_users.status...")
            conn.execute(text("""
                ALTER TABLE frp_users 
                MODIFY COLUMN status ENUM('active', 'inactive', 'banned') 
                DEFAULT 'active' 
                COMMENT '用户状态'
            """))
            conn.commit()
            print("   ✅ frp_users.status 修复完成")
            
            # 3. 修复 frp_orders.status
            print("📝 修复 frp_orders.status...")
            conn.execute(text("""
                ALTER TABLE frp_orders 
                MODIFY COLUMN status ENUM('pending', 'processing', 'paid', 'active', 'expired', 'cancelled', 'refunded') 
                DEFAULT 'pending' 
                COMMENT '订单状态'
            """))
            conn.commit()
            print("   ✅ frp_orders.status 修复完成")
            
            # 4. 修复 frp_servers.status
            print("📝 修复 frp_servers.status...")
            conn.execute(text("""
                ALTER TABLE frp_servers 
                MODIFY COLUMN status ENUM('active', 'inactive', 'maintenance') 
                DEFAULT 'active' 
                COMMENT '服务器状态'
            """))
            conn.commit()
            print("   ✅ frp_servers.status 修复完成")
            
            # 5. 修复 frp_balance_logs.type
            print("📝 修复 frp_balance_logs.type...")
            conn.execute(text("""
                ALTER TABLE frp_balance_logs 
                MODIFY COLUMN type ENUM('recharge', 'consume', 'refund', 'reward', 'deduct') 
                NOT NULL 
                COMMENT '变更类型'
            """))
            conn.commit()
            print("   ✅ frp_balance_logs.type 修复完成")
            
            # 6. 修复 frp_scheduled_tasks.task_type (如果表存在)
            print("📝 修复 frp_scheduled_tasks.task_type...")
            try:
                conn.execute(text("""
                    ALTER TABLE frp_scheduled_tasks 
                    MODIFY COLUMN task_type ENUM('DELETE_EXPIRED_CHANNELS', 'UPDATE_EXPIRED_PACKAGES', 'CLEANUP_TEMP_FILES', 'BACKUP_DATABASE') 
                    NOT NULL 
                    COMMENT '任务类型'
                """))
                conn.commit()
                print("   ✅ frp_scheduled_tasks.task_type 修复完成")
            except Exception as e:
                print(f"   ⚠️  frp_scheduled_tasks.task_type 跳过（表可能不存在）: {e}")
            
            # 7. 修复 frp_scheduled_tasks.status (如果表存在)
            print("📝 修复 frp_scheduled_tasks.status...")
            try:
                conn.execute(text("""
                    ALTER TABLE frp_scheduled_tasks 
                    MODIFY COLUMN status ENUM('ENABLED', 'DISABLED', 'RUNNING', 'ERROR') 
                    DEFAULT 'DISABLED' 
                    COMMENT '任务状态'
                """))
                conn.commit()
                print("   ✅ frp_scheduled_tasks.status 修复完成")
            except Exception as e:
                print(f"   ⚠️  frp_scheduled_tasks.status 跳过（表可能不存在）: {e}")
            
            # 8. 修复 frp_install_tasks.task_type (如果表存在)
            print("📝 修复 frp_install_tasks.task_type...")
            try:
                conn.execute(text("""
                    ALTER TABLE frp_install_tasks 
                    MODIFY COLUMN task_type ENUM('FRPS', 'XIANYU', 'CUSTOM') 
                    NOT NULL 
                    COMMENT '任务类型'
                """))
                conn.commit()
                print("   ✅ frp_install_tasks.task_type 修复完成")
            except Exception as e:
                print(f"   ⚠️  frp_install_tasks.task_type 跳过（表可能不存在）: {e}")
            
            # 9. 修复 frp_install_tasks.status (如果表存在)
            print("📝 修复 frp_install_tasks.status...")
            try:
                conn.execute(text("""
                    ALTER TABLE frp_install_tasks 
                    MODIFY COLUMN status ENUM('PENDING', 'RUNNING', 'SUCCESS', 'FAILED', 'CANCELLED') 
                    DEFAULT 'PENDING' 
                    COMMENT '任务状态'
                """))
                conn.commit()
                print("   ✅ frp_install_tasks.status 修复完成")
            except Exception as e:
                print(f"   ⚠️  frp_install_tasks.status 跳过（表可能不存在）: {e}")
            
            print("✅ 所有ENUM列修复完成！")
            
        except Exception as e:
            print(f"❌ 修复ENUM列时出错: {e}")
            import traceback
            traceback.print_exc()
            raise


if __name__ == "__main__":
    fix_all_enum_columns()
