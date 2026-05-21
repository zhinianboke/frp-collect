"""
删除服务器表中的废弃字段
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import engine

def remove_deprecated_fields():
    """删除废弃的字段"""
    
    # 要删除的字段列表
    deprecated_fields = [
        'port',        # SSH端口（已废弃）
        'username',    # SSH用户名（已废弃）
        'password',    # SSH密码（已废弃）
        'frp_token'    # FRP认证Token（已废弃）
    ]
    
    with engine.connect() as conn:
        # 检查字段是否存在并删除
        for field in deprecated_fields:
            try:
                # 检查字段是否存在
                result = conn.execute(text(f"""
                    SELECT COLUMN_NAME 
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_SCHEMA = 'frp_collect' 
                    AND TABLE_NAME = 'frp_servers' 
                    AND COLUMN_NAME = '{field}'
                """))
                
                if result.fetchone():
                    # 字段存在，删除它
                    conn.execute(text(f"ALTER TABLE frp_servers DROP COLUMN {field}"))
                    print(f"✅ 已删除字段: {field}")
                else:
                    print(f"⚠️  字段不存在: {field}")
                    
            except Exception as e:
                print(f"❌ 删除字段 {field} 失败: {e}")
        
        # 提交事务
        conn.commit()
        print("🎉 废弃字段清理完成！")

if __name__ == "__main__":
    print("🔧 开始清理服务器表中的废弃字段...")
    remove_deprecated_fields()
