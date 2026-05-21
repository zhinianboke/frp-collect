#!/usr/bin/env python3
"""
数据库迁移脚本：将微信支付配置中的 api_key 字段统一为 mch_key
"""
import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.payment_channel import PaymentChannel

def update_wechat_api_key_to_mch_key():
    """将微信支付渠道配置中的 api_key 更新为 mch_key"""
    
    # 创建数据库连接
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        print("开始更新微信支付配置字段...")
        
        # 查询所有微信支付渠道
        wechat_channels = db.query(PaymentChannel).filter(
            PaymentChannel.channel_type == 'wechat'
        ).all()
        
        updated_count = 0
        
        for channel in wechat_channels:
            if channel.config_data and isinstance(channel.config_data, dict):
                config = channel.config_data.copy()
                
                # 检查是否有 api_key 但没有 mch_key
                if 'api_key' in config and 'mch_key' not in config:
                    print(f"更新渠道 {channel.id} ({channel.channel_name}): api_key -> mch_key")
                    
                    # 将 api_key 重命名为 mch_key
                    config['mch_key'] = config.pop('api_key')
                    
                    # 更新数据库
                    channel.config_data = config
                    updated_count += 1
                    
                elif 'api_key' in config and 'mch_key' in config:
                    print(f"渠道 {channel.id} ({channel.channel_name}) 同时存在 api_key 和 mch_key，删除 api_key")
                    
                    # 如果同时存在，删除 api_key，保留 mch_key
                    config.pop('api_key', None)
                    channel.config_data = config
                    updated_count += 1
        
        # 提交更改
        db.commit()
        print(f"✅ 成功更新 {updated_count} 个微信支付渠道配置")
        
        # 验证更新结果
        print("\n验证更新结果:")
        wechat_channels = db.query(PaymentChannel).filter(
            PaymentChannel.channel_type == 'wechat'
        ).all()
        
        for channel in wechat_channels:
            if channel.config_data and isinstance(channel.config_data, dict):
                has_mch_key = 'mch_key' in channel.config_data
                has_api_key = 'api_key' in channel.config_data
                print(f"渠道 {channel.id} ({channel.channel_name}): mch_key={has_mch_key}, api_key={has_api_key}")
        
    except Exception as e:
        print(f"❌ 更新失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    update_wechat_api_key_to_mch_key()
