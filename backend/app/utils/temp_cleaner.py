"""
临时文件清理工具
用于定时清理项目temp目录中的过期文件
"""
import os
import time
import shutil
import logging
from datetime import datetime, timedelta
from typing import Optional

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TempCleaner:
    """临时文件清理器"""
    
    def __init__(self, temp_dir: Optional[str] = None, max_age_hours: int = 24):
        """
        初始化清理器
        
        Args:
            temp_dir: 临时目录路径，默认为项目temp目录
            max_age_hours: 文件最大保留时间（小时），默认24小时
        """
        if temp_dir is None:
            # 默认使用项目temp目录
            self.temp_dir = os.path.join(
                os.path.dirname(__file__), 
                '../../temp'
            )
        else:
            self.temp_dir = temp_dir
            
        self.max_age_hours = max_age_hours
        self.max_age_seconds = max_age_hours * 3600
        
        # 确保temp目录存在
        os.makedirs(self.temp_dir, exist_ok=True)
        
        logger.info(f"📁 临时文件清理器初始化")
        logger.info(f"📍 清理目录: {os.path.abspath(self.temp_dir)}")
        logger.info(f"⏰ 文件保留时间: {max_age_hours} 小时")
    
    def clean_expired_files(self) -> dict:
        """
        清理过期的临时文件
        
        Returns:
            dict: 清理结果统计
        """
        if not os.path.exists(self.temp_dir):
            logger.warning(f"⚠️ 临时目录不存在: {self.temp_dir}")
            return {"deleted_files": 0, "deleted_dirs": 0, "errors": 0}
        
        current_time = time.time()
        cutoff_time = current_time - self.max_age_seconds
        
        deleted_files = 0
        deleted_dirs = 0
        errors = 0
        
        logger.info(f"🧹 开始清理过期文件...")
        logger.info(f"📅 当前时间: {datetime.fromtimestamp(current_time)}")
        logger.info(f"📅 清理截止时间: {datetime.fromtimestamp(cutoff_time)}")
        
        try:
            for item in os.listdir(self.temp_dir):
                item_path = os.path.join(self.temp_dir, item)
                
                try:
                    # 获取文件/目录的修改时间
                    mtime = os.path.getmtime(item_path)
                    
                    if mtime < cutoff_time:
                        # 文件/目录过期，需要删除
                        item_age_hours = (current_time - mtime) / 3600
                        
                        if os.path.isfile(item_path):
                            os.remove(item_path)
                            deleted_files += 1
                            logger.info(f"🗑️ 删除过期文件: {item} (存在 {item_age_hours:.1f} 小时)")
                            
                        elif os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                            deleted_dirs += 1
                            logger.info(f"🗑️ 删除过期目录: {item} (存在 {item_age_hours:.1f} 小时)")
                    else:
                        # 文件/目录还未过期
                        remaining_hours = (mtime + self.max_age_seconds - current_time) / 3600
                        logger.debug(f"⏳ 保留文件: {item} (还有 {remaining_hours:.1f} 小时过期)")
                        
                except Exception as e:
                    errors += 1
                    logger.error(f"❌ 处理 {item} 时出错: {str(e)}")
                    
        except Exception as e:
            errors += 1
            logger.error(f"❌ 扫描临时目录时出错: {str(e)}")
        
        result = {
            "deleted_files": deleted_files,
            "deleted_dirs": deleted_dirs,
            "errors": errors,
            "temp_dir": self.temp_dir,
            "max_age_hours": self.max_age_hours
        }
        
        logger.info(f"✅ 清理完成:")
        logger.info(f"   📄 删除文件: {deleted_files} 个")
        logger.info(f"   📁 删除目录: {deleted_dirs} 个")
        logger.info(f"   ❌ 错误数量: {errors} 个")
        
        return result
    
    def get_temp_dir_info(self) -> dict:
        """
        获取临时目录信息
        
        Returns:
            dict: 目录信息统计
        """
        if not os.path.exists(self.temp_dir):
            return {
                "exists": False,
                "total_items": 0,
                "total_size": 0,
                "files": 0,
                "dirs": 0
            }
        
        total_items = 0
        total_size = 0
        files = 0
        dirs = 0
        
        try:
            for item in os.listdir(self.temp_dir):
                item_path = os.path.join(self.temp_dir, item)
                total_items += 1
                
                if os.path.isfile(item_path):
                    files += 1
                    total_size += os.path.getsize(item_path)
                elif os.path.isdir(item_path):
                    dirs += 1
                    # 计算目录大小
                    for root, _, dir_files in os.walk(item_path):
                        for file in dir_files:
                            file_path = os.path.join(root, file)
                            try:
                                total_size += os.path.getsize(file_path)
                            except (OSError, IOError):
                                pass
                                
        except Exception as e:
            logger.error(f"❌ 获取目录信息时出错: {str(e)}")
        
        return {
            "exists": True,
            "total_items": total_items,
            "total_size": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "files": files,
            "dirs": dirs,
            "temp_dir": os.path.abspath(self.temp_dir)
        }


def clean_temp_files(max_age_hours: int = 24) -> dict:
    """
    清理临时文件的便捷函数
    
    Args:
        max_age_hours: 文件最大保留时间（小时）
        
    Returns:
        dict: 清理结果
    """
    cleaner = TempCleaner(max_age_hours=max_age_hours)
    return cleaner.clean_expired_files()


def get_temp_info() -> dict:
    """
    获取临时目录信息的便捷函数
    
    Returns:
        dict: 目录信息
    """
    cleaner = TempCleaner()
    return cleaner.get_temp_dir_info()


if __name__ == "__main__":
    # 直接运行时执行清理
    result = clean_temp_files(max_age_hours=1)  # 清理1小时前的文件
    
    info = get_temp_info()
    for key, value in info.items():
