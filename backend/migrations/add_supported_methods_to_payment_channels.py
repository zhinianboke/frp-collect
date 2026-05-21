#!/usr/bin/env python3
"""
添加 supported_methods 字段到支付渠道表
创建时间: 2025-09-05
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import engine

def add_supported_methods_field():
    """添加 supported_methods 字段到 frp_payment_channels 表"""
    
    # 检查字段是否已存在
    check_column_sql = """
    SELECT COUNT(*) as count
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_SCHEMA = DATABASE()
    AND TABLE_NAME = 'frp_payment_channels' 
    AND COLUMN_NAME = 'supported_methods'
    """
    
    # 添加字段的SQL（分两步：先添加字段，再设置默认值）
    add_column_sql = """
    ALTER TABLE frp_payment_channels
    ADD COLUMN supported_methods JSON
    COMMENT '支持的支付方式：["alipay", "wechat", "qq"]'
    AFTER channel_type
    """
    
    # 更新现有数据的SQL
    update_data_sql = """
    UPDATE frp_payment_channels
    SET supported_methods = CASE
        WHEN channel_type = 'alipay' THEN JSON_ARRAY('alipay')
        WHEN channel_type = 'alipay_f2f' THEN JSON_ARRAY('alipay')
        WHEN channel_type = 'wechat' THEN JSON_ARRAY('wechat')
        WHEN channel_type = 'codepay' THEN JSON_ARRAY('alipay', 'wechat', 'qq')
        WHEN channel_type = 'epay' THEN JSON_ARRAY('alipay', 'wechat', 'qq')
        ELSE JSON_ARRAY()
    END
    WHERE supported_methods IS NULL
    """
    
    try:
        with engine.connect() as connection:
            # 检查字段是否存在
            result = connection.execute(text(check_column_sql))
            count = result.fetchone()[0]
            
            if count == 0:
                print("添加 supported_methods 字段...")
                connection.execute(text(add_column_sql))
                connection.commit()
                print("✅ supported_methods 字段添加成功")
                
                # 更新现有数据
                print("更新现有数据...")
                connection.execute(text(update_data_sql))
                connection.commit()
                print("✅ 现有数据更新成功")
            else:
                print("✅ supported_methods 字段已存在")
                
                # 检查是否有空数据需要更新
                check_empty_sql = """
                SELECT COUNT(*) as count
                FROM frp_payment_channels
                WHERE supported_methods IS NULL
                """
                result = connection.execute(text(check_empty_sql))
                empty_count = result.fetchone()[0]
                
                if empty_count > 0:
                    print(f"发现 {empty_count} 条空数据，正在更新...")
                    connection.execute(text(update_data_sql))
                    connection.commit()
                    print("✅ 空数据更新成功")
                else:
                    print("✅ 所有数据都已正确设置")
                    
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        raise

if __name__ == "__main__":
    print("开始执行支付渠道字段迁移...")
    add_supported_methods_field()
    print("🎉 迁移完成！")
