"""
修复订单状态枚举类型
解决: Data truncated for column 'status' at row 1 错误
"""
import logging
from sqlalchemy import text
from app.core.database import engine, SessionLocal
from app.models import Order

logger = logging.getLogger(__name__)


def fix_order_status_enum():
    """修复订单表的status字段枚举定义"""
    try:
        db = SessionLocal()
        
        print("🔧 开始修复订单状态枚举...")
        
        # 1. 检查当前status字段类型
        check_sql = text("""
            SELECT COLUMN_TYPE 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'frp_orders' 
            AND COLUMN_NAME = 'status'
        """)
        
        result = db.execute(check_sql).fetchone()
        if result:
            current_type = result[0]
            print(f"📊 当前status字段类型: {current_type}")
        
        # 2. 修改status字段为包含所有状态的enum类型
        # 注意：这里的enum值要与OrderStatus枚举的value保持一致（都用小写）
        alter_sql = text("""
            ALTER TABLE frp_orders 
            MODIFY COLUMN status ENUM(
                'pending', 
                'processing', 
                'paid', 
                'active', 
                'expired', 
                'cancelled', 
                'refunded'
            ) DEFAULT 'pending' COMMENT '订单状态'
        """)
        
        print("🔄 执行ALTER TABLE语句...")
        db.execute(alter_sql)
        db.commit()
        
        print("✅ 订单状态枚举修复成功！")
        print("📋 支持的状态值:")
        print("   - pending (待支付)")
        print("   - processing (处理中)")
        print("   - paid (已支付)")
        print("   - active (已开通)")
        print("   - expired (已到期)")
        print("   - cancelled (已取消)")
        print("   - refunded (已退款)")
        
        # 3. 验证修复结果
        result = db.execute(check_sql).fetchone()
        if result:
            new_type = result[0]
            print(f"✅ 修复后status字段类型: {new_type}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    fix_order_status_enum()
