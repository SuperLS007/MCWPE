"""
缓存管理系统
实现基于文件的数据缓存，提高API调用效率
"""

import json
import os
import hashlib
import time
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """缓存管理器，负责API响应数据的缓存和检索"""
    
    def __init__(self, cache_dir: str = 'data/cache', cache_enabled: bool = True):
        """
        初始化缓存管理器
        
        Args:
            cache_dir: 缓存目录路径
            cache_enabled: 是否启用缓存
        """
        self.cache_dir = cache_dir
        self.cache_enabled = cache_enabled
        
        if self.cache_enabled:
            self._ensure_cache_dir()
    
    def _ensure_cache_dir(self):
        """确保缓存目录存在"""
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
            logger.debug(f"缓存目录已准备: {self.cache_dir}")
        except Exception as e:
            logger.error(f"创建缓存目录失败: {e}")
            self.cache_enabled = False
    
    def get_cached_data(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """
        从缓存中获取数据
        
        Args:
            cache_key: 缓存键
            
        Returns:
            Optional[Dict]: 缓存的数据，如果不存在则返回None
        """
        if not self.cache_enabled:
            return None
        
        cache_file = self._get_cache_file_path(cache_key)
        
        if not os.path.exists(cache_file):
            logger.debug(f"缓存文件不存在: {cache_key}")
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as file:
                cached_data = json.load(file)
            
            # 检查缓存是否过期（可选功能）
            if self._is_cache_expired(cached_data):
                logger.debug(f"缓存已过期: {cache_key}")
                self._remove_cache_file(cache_file)
                return None
            
            logger.debug(f"从缓存加载数据: {cache_key}")
            return cached_data.get('data')
        
        except (json.JSONDecodeError, KeyError, IOError) as e:
            logger.warning(f"读取缓存文件失败: {cache_key}, 错误: {e}")
            # 删除损坏的缓存文件
            self._remove_cache_file(cache_file)
            return None
    
    def save_to_cache(self, cache_key: str, data: Dict[str, Any]):
        """
        将数据保存到缓存
        
        Args:
            cache_key: 缓存键
            data: 要缓存的数据
        """
        if not self.cache_enabled:
            return
        
        cache_file = self._get_cache_file_path(cache_key)
        
        try:
            cache_data = {
                'timestamp': time.time(),
                'cache_key': cache_key,
                'data': data
            }
            
            with open(cache_file, 'w', encoding='utf-8') as file:
                json.dump(cache_data, file, indent=2, ensure_ascii=False)
            
            logger.debug(f"数据已缓存: {cache_key}")
        
        except Exception as e:
            logger.error(f"保存缓存失败: {cache_key}, 错误: {e}")
    
    def generate_cache_key(self, address: str, chain: str, tx_type: str) -> str:
        """
        生成缓存键
        
        Args:
            address: 钱包地址
            chain: 区块链名称
            tx_type: 交易类型
            
        Returns:
            str: 生成的缓存键
        """
        # 使用地址、链和交易类型生成唯一的缓存键
        key_string = f"{address.lower()}_{chain}_{tx_type}"
        
        # 使用MD5哈希确保文件名的有效性和唯一性
        hash_object = hashlib.md5(key_string.encode())
        hash_hex = hash_object.hexdigest()
        
        return f"{address.lower()[:10]}_{chain}_{tx_type}_{hash_hex[:8]}"
    
    def _get_cache_file_path(self, cache_key: str) -> str:
        """
        获取缓存文件的完整路径
        
        Args:
            cache_key: 缓存键
            
        Returns:
            str: 缓存文件路径
        """
        return os.path.join(self.cache_dir, f"{cache_key}.json")
    
    def _is_cache_expired(self, cached_data: Dict[str, Any], max_age_hours: int = 24) -> bool:
        """
        检查缓存是否过期
        
        Args:
            cached_data: 缓存数据
            max_age_hours: 最大缓存时间（小时）
            
        Returns:
            bool: 是否过期
        """
        try:
            timestamp = cached_data.get('timestamp', 0)
            current_time = time.time()
            age_hours = (current_time - timestamp) / 3600
            
            return age_hours > max_age_hours
        except (TypeError, KeyError):
            return True  # 如果无法确定时间，认为已过期
    
    def _remove_cache_file(self, cache_file: str):
        """
        删除缓存文件
        
        Args:
            cache_file: 缓存文件路径
        """
        try:
            if os.path.exists(cache_file):
                os.remove(cache_file)
                logger.debug(f"已删除缓存文件: {cache_file}")
        except Exception as e:
            logger.warning(f"删除缓存文件失败: {cache_file}, 错误: {e}")
    
    def clear_cache(self, pattern: Optional[str] = None):
        """
        清理缓存
        
        Args:
            pattern: 可选的文件名模式，如果提供则只删除匹配的文件
        """
        if not self.cache_enabled or not os.path.exists(self.cache_dir):
            return
        
        try:
            deleted_count = 0
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.json'):
                    if pattern is None or pattern in filename:
                        file_path = os.path.join(self.cache_dir, filename)
                        os.remove(file_path)
                        deleted_count += 1
            
            logger.info(f"已清理 {deleted_count} 个缓存文件")
        
        except Exception as e:
            logger.error(f"清理缓存时发生错误: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            Dict: 缓存统计信息
        """
        if not self.cache_enabled or not os.path.exists(self.cache_dir):
            return {
                'enabled': False,
                'total_files': 0,
                'total_size_mb': 0,
                'oldest_file': None,
                'newest_file': None
            }
        
        try:
            files = [f for f in os.listdir(self.cache_dir) if f.endswith('.json')]
            total_size = 0
            file_times = []
            
            for filename in files:
                file_path = os.path.join(self.cache_dir, filename)
                file_stat = os.stat(file_path)
                total_size += file_stat.st_size
                file_times.append(file_stat.st_mtime)
            
            return {
                'enabled': True,
                'total_files': len(files),
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'oldest_file': time.ctime(min(file_times)) if file_times else None,
                'newest_file': time.ctime(max(file_times)) if file_times else None
            }
        
        except Exception as e:
            logger.error(f"获取缓存统计信息失败: {e}")
            return {'enabled': True, 'error': str(e)}