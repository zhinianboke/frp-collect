"""
更新现有用户的user_type字段
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def update_existing_users():
    """更新现有用户的user_type字段"""
    print("🔧 更新现有用户的user_type字段...")
    
    try:
        from app.core.database import engine
        from sqlalchemy import text
        
        with engine.connect() as conn:
            # 更新所有现有用户的user_type字段
            # 管理员和超级管理员设为seller，普通用户设为buyer
            update_sql = text("""
                UPDATE frp_users 
                SET user_type = CASE 
                    WHEN role IN ('ADMIN', 'SUPER_ADMIN') THEN 'seller'
                    ELSE 'buyer'
                END
                WHERE user_type IS NULL OR user_type = ''
            """)
            
            result = conn.execute(update_sql)
            
            # 提交事务
            conn.commit()
            
            print(f"✅ 成功更新了 {result.rowcount} 个用户的user_type字段")
            return True
            
    except Exception as e:
        print(f"❌ 更新用户user_type字段失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始更新现有用户...")
    update_existing_users()
