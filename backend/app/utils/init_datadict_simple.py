"""
数据字典简单初始化工具 - 使用文件锁防止并发问题
"""

import os
import time
import threading
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.database import get_db
from app.models import DataDict, DataDictList

# 全局锁和标志
_init_lock = threading.Lock()
_initialized = False


def init_default_datadict_simple():
    """简单安全初始化默认数据字典"""
    
    global _initialized
    
    # 如果已经初始化过，直接返回
    if _initialized:
        return True
    
    # 使用线程锁防止同一进程内的并发
    with _init_lock:
        if _initialized:
            return True
            
        # 使用文件锁防止多进程并发
        import tempfile
        temp_dir = Path(tempfile.gettempdir())
        lock_file = temp_dir / "datadict_init.lock"
        
        # 检查锁文件是否存在且较新（2分钟内）
        if lock_file.exists():
            file_age = time.time() - lock_file.stat().st_mtime
            if file_age < 120:  # 2分钟
                print("⏭️ 其他进程正在初始化数据字典，跳过")
                _initialized = True
                return True
            else:
                # 锁文件过期，删除它
                try:
                    lock_file.unlink()
                except:
                    pass
        
        try:
            # 创建锁文件
            lock_file.touch()
            
            print("🚀 简单检查数据字典初始化状态...")
            
            db = next(get_db())
            
            try:
                # 检查数据字典表是否有数据
                existing_count = db.query(DataDict).count()
                
                if existing_count > 0:
                    print(f"📊 数据字典表已有 {existing_count} 条记录")
                    # 检查是否缺少必需的数据字典
                    print("🔍 检查缺失的数据字典...")
                    missing_count = _check_and_add_missing_dicts(db)
                    
                    if missing_count > 0:
                        print(f"✅ 补充了 {missing_count} 个缺失的数据字典")
                    else:
                        print("✅ 所有必需的数据字典都已存在")
                    
                    _initialized = True
                    return True
                
                print("📊 数据字典表为空，开始初始化...")
                
                # 使用 INSERT IGNORE 或 ON DUPLICATE KEY 语法
                success = _insert_datadict_safe(db)
                
                if success:
                    print("✅ 数据字典初始化完成！")
                    _initialized = True
                    return True
                else:
                    print("❌ 数据字典初始化失败")
                    return False
                    
            finally:
                db.close()
                
        finally:
            # 删除锁文件
            if lock_file.exists():
                lock_file.unlink()


def _get_required_dicts():
    """获取所有必需的数据字典定义"""
    return [
        {"dict_code": "server_location", "dict_name": "服务器位置"},
        {"dict_code": "server_status", "dict_name": "服务器状态"},
        {"dict_code": "payment_method", "dict_name": "支付方式"},
        {"dict_code": "order_status", "dict_name": "订单状态"},
        {"dict_code": "user_role", "dict_name": "用户角色"},
        {"dict_code": "frp_config_status", "dict_name": "FRP配置状态"},
        {"dict_code": "scheduled_task_type", "dict_name": "定时任务类型"},
        {"dict_code": "scheduled_task_status", "dict_name": "定时任务状态"}
    ]


def _get_required_dict_items():
    """获取所有必需的数据字典明细定义"""
    return [
        # 服务器位置（与前端locationUtils.ts保持一致）
        {"dict_code": "server_location", "item_code": "cn_mainland", "item_value": "中国大陆", "order_no": 1},
        {"dict_code": "server_location", "item_code": "cn_hk", "item_value": "中国香港", "order_no": 2},
        {"dict_code": "server_location", "item_code": "cn_tw", "item_value": "中国台湾", "order_no": 3},
        {"dict_code": "server_location", "item_code": "cn_beijing", "item_value": "北京", "order_no": 4},
        {"dict_code": "server_location", "item_code": "cn_shanghai", "item_value": "上海", "order_no": 5},
        {"dict_code": "server_location", "item_code": "cn_guangzhou", "item_value": "广州", "order_no": 6},
        {"dict_code": "server_location", "item_code": "cn_shenzhen", "item_value": "深圳", "order_no": 7},
        {"dict_code": "server_location", "item_code": "cn_hangzhou", "item_value": "杭州", "order_no": 8},
        {"dict_code": "server_location", "item_code": "cn_nanjing", "item_value": "南京", "order_no": 9},
        {"dict_code": "server_location", "item_code": "cn_chengdu", "item_value": "成都", "order_no": 10},
        {"dict_code": "server_location", "item_code": "cn_chongqing", "item_value": "重庆", "order_no": 11},
        {"dict_code": "server_location", "item_code": "sg", "item_value": "新加坡", "order_no": 20},
        {"dict_code": "server_location", "item_code": "jp", "item_value": "日本", "order_no": 21},
        {"dict_code": "server_location", "item_code": "kr", "item_value": "韩国", "order_no": 22},
        {"dict_code": "server_location", "item_code": "us_west", "item_value": "美国西部", "order_no": 30},
        {"dict_code": "server_location", "item_code": "us_east", "item_value": "美国东部", "order_no": 31},
        {"dict_code": "server_location", "item_code": "us", "item_value": "美国", "order_no": 32},
        {"dict_code": "server_location", "item_code": "eu_london", "item_value": "英国伦敦", "order_no": 40},
        {"dict_code": "server_location", "item_code": "eu_frankfurt", "item_value": "德国法兰克福", "order_no": 41},
        {"dict_code": "server_location", "item_code": "au", "item_value": "澳大利亚", "order_no": 50},
        {"dict_code": "server_location", "item_code": "ca", "item_value": "加拿大", "order_no": 51},
        {"dict_code": "server_location", "item_code": "in", "item_value": "印度", "order_no": 52},
        {"dict_code": "server_location", "item_code": "th", "item_value": "泰国", "order_no": 60},
        {"dict_code": "server_location", "item_code": "my", "item_value": "马来西亚", "order_no": 61},
        {"dict_code": "server_location", "item_code": "ph", "item_value": "菲律宾", "order_no": 62},
        {"dict_code": "server_location", "item_code": "vn", "item_value": "越南", "order_no": 63},
        {"dict_code": "server_location", "item_code": "id", "item_value": "印度尼西亚", "order_no": 64},
        {"dict_code": "server_location", "item_code": "br", "item_value": "巴西", "order_no": 70},
        {"dict_code": "server_location", "item_code": "ru", "item_value": "俄罗斯", "order_no": 71},
        # 保留旧的地区代码以保持向后兼容
        {"dict_code": "server_location", "item_code": "hk", "item_value": "香港", "order_no": 100},
        {"dict_code": "server_location", "item_code": "tw", "item_value": "台湾", "order_no": 101},
        
        # 服务器状态
        {"dict_code": "server_status", "item_code": "active", "item_value": "活跃", "order_no": 1},
        {"dict_code": "server_status", "item_code": "inactive", "item_value": "未激活", "order_no": 2},
        {"dict_code": "server_status", "item_code": "maintenance", "item_value": "维护中", "order_no": 3},
        
        # 支付方式
        {"dict_code": "payment_method", "item_code": "alipay", "item_value": "支付宝", "order_no": 1},
        {"dict_code": "payment_method", "item_code": "wechat", "item_value": "微信支付", "order_no": 2},
        {"dict_code": "payment_method", "item_code": "balance", "item_value": "余额支付", "order_no": 3},
        
        # 订单状态
        {"dict_code": "order_status", "item_code": "pending", "item_value": "待支付", "order_no": 1},
        {"dict_code": "order_status", "item_code": "paid", "item_value": "已支付", "order_no": 2},
        {"dict_code": "order_status", "item_code": "processing", "item_value": "处理中", "order_no": 3},
        {"dict_code": "order_status", "item_code": "completed", "item_value": "已完成", "order_no": 4},
        {"dict_code": "order_status", "item_code": "cancelled", "item_value": "已取消", "order_no": 5},
        {"dict_code": "order_status", "item_code": "refunded", "item_value": "已退款", "order_no": 6},
        
        # 用户角色
        {"dict_code": "user_role", "item_code": "SUPER_ADMIN", "item_value": "超级管理员", "order_no": 1},
        {"dict_code": "user_role", "item_code": "ADMIN", "item_value": "管理员", "order_no": 2},
        {"dict_code": "user_role", "item_code": "USER", "item_value": "普通用户", "order_no": 3},
        
        # FRP配置状态
        {"dict_code": "frp_config_status", "item_code": "active", "item_value": "活跃", "order_no": 1},
        {"dict_code": "frp_config_status", "item_code": "inactive", "item_value": "未激活", "order_no": 2},
        {"dict_code": "frp_config_status", "item_code": "expired", "item_value": "已过期", "order_no": 3},
        {"dict_code": "frp_config_status", "item_code": "suspended", "item_value": "已暂停", "order_no": 4},
        
        # 定时任务类型
        {"dict_code": "scheduled_task_type", "item_code": "DELETE_EXPIRED_CHANNELS", "item_value": "删除过期通道", "order_no": 1},
        {"dict_code": "scheduled_task_type", "item_code": "UPDATE_EXPIRED_PACKAGES", "item_value": "更新过期套餐状态", "order_no": 2},
        {"dict_code": "scheduled_task_type", "item_code": "CLEANUP_TEMP_FILES", "item_value": "清理临时文件", "order_no": 3},
        {"dict_code": "scheduled_task_type", "item_code": "BACKUP_DATABASE", "item_value": "数据库备份", "order_no": 4},
        
        # 定时任务状态
        {"dict_code": "scheduled_task_status", "item_code": "pending", "item_value": "待执行", "order_no": 1},
        {"dict_code": "scheduled_task_status", "item_code": "running", "item_value": "执行中", "order_no": 2},
        {"dict_code": "scheduled_task_status", "item_code": "success", "item_value": "执行成功", "order_no": 3},
        {"dict_code": "scheduled_task_status", "item_code": "failed", "item_value": "执行失败", "order_no": 4},
        {"dict_code": "scheduled_task_status", "item_code": "disabled", "item_value": "已禁用", "order_no": 5},
    ]


def _check_and_add_missing_dicts(db: Session):
    """检查并添加缺失的数据字典"""
    datadict_main = _get_required_dicts()
    datadict_items = _get_required_dict_items()
    
    added_count = 0
    
    # 检查并添加缺失的主字典
    for dict_data in datadict_main:
        try:
            existing = db.query(DataDict).filter(
                DataDict.dict_code == dict_data["dict_code"]
            ).first()
            
            if not existing:
                data_dict = DataDict(
                    dict_code=dict_data["dict_code"],
                    dict_name=dict_data["dict_name"],
                    create_user="system"
                )
                db.add(data_dict)
                db.commit()
                added_count += 1
                print(f"  ➕ 添加数据字典: {dict_data['dict_code']} - {dict_data['dict_name']}")
        except IntegrityError:
            db.rollback()
    
    # 检查并添加缺失的明细数据
    for item_data in datadict_items:
        try:
            existing_item = db.query(DataDictList).filter(
                DataDictList.dict_code == item_data["dict_code"],
                DataDictList.item_code == item_data["item_code"]
            ).first()
            
            if not existing_item:
                dict_item = DataDictList(
                    dict_code=item_data["dict_code"],
                    item_code=item_data["item_code"],
                    item_value=item_data["item_value"],
                    order_no=item_data["order_no"],
                    create_user="system"
                )
                db.add(dict_item)
                db.commit()
        except IntegrityError:
            db.rollback()
    
    return added_count


def _insert_datadict_safe(db: Session):
    """安全插入数据字典数据（全新初始化）"""
    
    try:
        # 获取必需的数据字典定义
        datadict_main = _get_required_dicts()
        datadict_items = _get_required_dict_items()
        
        created_dicts = 0
        created_items = 0
        
        # 逐个插入数据字典，忽略重复
        for dict_data in datadict_main:
            try:
                existing = db.query(DataDict).filter(DataDict.dict_code == dict_data["dict_code"]).first()
                if not existing:
                    data_dict = DataDict(
                        dict_code=dict_data["dict_code"],
                        dict_name=dict_data["dict_name"],
                        create_user="system"
                    )
                    db.add(data_dict)
                    db.commit()  # 立即提交每个字典
                    created_dicts += 1
                    print(f"✅ 创建数据字典: {dict_data['dict_code']} - {dict_data['dict_name']}")
            except IntegrityError:
                db.rollback()
                print(f"⏭️ 数据字典已存在: {dict_data['dict_code']}")
        
        # 逐个插入数据字典明细，忽略重复
        for item_data in datadict_items:
            try:
                existing = db.query(DataDictList).filter(
                    DataDictList.dict_code == item_data["dict_code"],
                    DataDictList.item_code == item_data["item_code"]
                ).first()
                if not existing:
                    dict_item = DataDictList(
                        dict_code=item_data["dict_code"],
                        item_code=item_data["item_code"],
                        item_value=item_data["item_value"],
                        order_no=item_data["order_no"],
                        create_user="system"
                    )
                    db.add(dict_item)
                    db.commit()  # 立即提交每个明细
                    created_items += 1
            except IntegrityError:
                db.rollback()
                continue
        
        print(f"📊 创建了 {created_dicts} 个字典，{created_items} 个明细")
        return True
        
    except Exception as e:
        print(f"❌ 插入数据字典失败: {e}")
        db.rollback()
        return False
