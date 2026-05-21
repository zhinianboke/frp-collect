#!/usr/bin/env python3
"""
添加 channel_id 字段到支付配置表
创建时间: 2025-09-05
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import engine

def add_channel_id_field():
    """添加 channel_id 字段到 frp_payment_configs 表"""
    
    # 检查字段是否已存在
    check_column_sql = """
    SELECT COUNT(*) as count
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_SCHEMA = DATABASE()
    AND TABLE_NAME = 'frp_payment_configs' 
    AND COLUMN_NAME = 'channel_id'
    """
    
    # 添加字段的SQL
    add_column_sql = """
    ALTER TABLE frp_payment_configs 
    ADD COLUMN channel_id INT 
    COMMENT '关联的支付渠道ID'
    AFTER channel_type
    """
    
    # 添加外键约束的SQL
    add_foreign_key_sql = """
    ALTER TABLE frp_payment_configs 
    ADD CONSTRAINT fk_payment_configs_channel_id 
    FOREIGN KEY (channel_id) REFERENCES frp_payment_channels(id) 
    ON DELETE SET NULL
    """
    
    # 添加索引的SQL
    add_index_sql = """
    CREATE INDEX idx_payment_configs_channel_id 
    ON frp_payment_configs(channel_id)
    """
    
    try:
        with engine.connect() as connection:
            # 检查字段是否存在
            result = connection.execute(text(check_column_sql))
            count = result.fetchone()[0]
            
            if count == 0:
                print("添加 channel_id 字段...")
                connection.execute(text(add_column_sql))
                connection.commit()
                print("✅ channel_id 字段添加成功")
                
                # 添加外键约束
                try:
                    print("添加外键约束...")
                    connection.execute(text(add_foreign_key_sql))
                    connection.commit()
                    print("✅ 外键约束添加成功")
                except Exception as e:
                    print(f"⚠️ 外键约束添加失败（可能已存在）: {e}")
                
                # 添加索引
                try:
                    print("添加索引...")
                    connection.execute(text(add_index_sql))
                    connection.commit()
                    print("✅ 索引添加成功")
                except Exception as e:
                    print(f"⚠️ 索引添加失败（可能已存在）: {e}")
                    
            else:
                print("✅ channel_id 字段已存在")
                
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        raise

if __name__ == "__main__":
    print("开始执行支付配置表字段迁移...")
    add_channel_id_field()
    print("🎉 迁移完成！")
