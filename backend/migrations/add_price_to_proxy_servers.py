"""
添加售价字段到frp_proxy_servers表
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import engine

def upgrade():
    """添加price字段"""
    with engine.connect() as conn:
        # 添加price字段
        conn.execute(text("""
            ALTER TABLE frp_proxy_servers 
            ADD COLUMN price DECIMAL(10,2) COMMENT '售价'
        """))
        conn.commit()
        print("✅ 成功添加price字段到frp_proxy_servers表")

def downgrade():
    """删除price字段"""
    with engine.connect() as conn:
        # 删除price字段
        conn.execute(text("""
            ALTER TABLE frp_proxy_servers 
            DROP COLUMN price
        """))
        conn.commit()
        print("✅ 成功删除frp_proxy_servers表的price字段")

if __name__ == "__main__":
    upgrade()
