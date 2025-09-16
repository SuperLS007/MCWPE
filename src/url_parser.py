"""
URL解析和地址提取模块
从NFT平台URL中提取以太坊钱包地址
"""

import re
import os
from typing import List, Tuple, Optional, Set, Dict
import logging

logger = logging.getLogger(__name__)


class URLParser:
    """URL解析器，负责从URL列表中提取钱包地址"""
    
    # 以太坊地址正则表达式：0x开头的42位十六进制字符
    ADDRESS_PATTERN = re.compile(r'0x[a-fA-F0-9]{40}')
    
    def __init__(self):
        """初始化URL解析器"""
        pass
    
    def extract_addresses_from_urls(self, file_path: str) -> Tuple[List[str], Dict[str, int]]:
        """
        从URL文件中提取所有唯一的钱包地址，并提供详细统计
        
        Args:
            file_path: 包含URL列表的文件路径
            
        Returns:
            Tuple[List[str], Dict[str, int]]: (唯一地址列表, 详细统计信息)
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"输入文件不存在: {file_path}")
        
        addresses: Set[str] = set()
        all_found_addresses: List[str] = []  # 包含重复的所有地址
        urls_with_addresses: List[str] = []  # 包含地址的URL
        urls_without_addresses: List[str] = []  # 不包含地址的URL
        total_urls = 0
        empty_lines = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    url = line.strip()
                    if not url:  # 跳过空行
                        empty_lines += 1
                        continue
                    
                    total_urls += 1
                    address = self._extract_address_from_url(url)
                    
                    if address:
                        if self._validate_address(address):
                            addresses.add(address.lower())  # 统一转为小写
                            all_found_addresses.append(address.lower())
                            urls_with_addresses.append(url)
                            logger.debug(f"第{line_num}行提取到地址: {address}")
                        else:
                            logger.warning(f"第{line_num}行地址格式无效: {address}")
                            urls_without_addresses.append(url)
                    else:
                        logger.debug(f"第{line_num}行未找到地址: {url}")
                        urls_without_addresses.append(url)
        
        except Exception as e:
            logger.error(f"读取文件时发生错误: {e}")
            raise
        
        unique_addresses = list(addresses)
        
        # 构建详细统计信息
        stats = {
            'total_lines': total_urls + empty_lines,
            'empty_lines': empty_lines,
            'total_urls': total_urls,
            'urls_with_addresses': len(urls_with_addresses),
            'urls_without_addresses': len(urls_without_addresses),
            'total_addresses_found': len(all_found_addresses),  # 包含重复
            'unique_addresses': len(unique_addresses),  # 去重后
            'duplicate_addresses': len(all_found_addresses) - len(unique_addresses)
        }
        
        # 打印详细统计
        logger.info("="*50)
        logger.info("URL解析统计报告")
        logger.info("="*50)
        logger.info(f"📄 总输入行数: {stats['total_lines']}")
        logger.info(f"📝 空行数量: {stats['empty_lines']}")
        logger.info(f"🔗 有效URL数量: {stats['total_urls']}")
        logger.info(f"✅ 包含地址的URL: {stats['urls_with_addresses']}")
        logger.info(f"❌ 不包含地址的URL: {stats['urls_without_addresses']}")
        logger.info(f"🔍 检测到的地址总数(含重复): {stats['total_addresses_found']}")
        logger.info(f"🎯 去重后的唯一地址数: {stats['unique_addresses']}")
        logger.info(f"🔄 重复地址数量: {stats['duplicate_addresses']}")
        logger.info("="*50)
        
        return unique_addresses, stats
    
    def _extract_address_from_url(self, url: str) -> Optional[str]:
        """
        从单个URL中提取地址
        
        Args:
            url: 要解析的URL
            
        Returns:
            Optional[str]: 提取到的地址，如果没有找到则返回None
        """
        match = self.ADDRESS_PATTERN.search(url)
        return match.group(0) if match else None
    
    def _validate_address(self, address: str) -> bool:
        """
        验证地址格式的有效性
        
        Args:
            address: 要验证的地址
            
        Returns:
            bool: 地址是否有效
        """
        if not address:
            return False
        
        # 检查长度（0x + 40个十六进制字符）
        if len(address) != 42:
            return False
        
        # 检查是否以0x开头
        if not address.startswith('0x'):
            return False
        
        # 检查是否全为十六进制字符
        try:
            int(address[2:], 16)
            return True
        except ValueError:
            return False
    
    def get_address_statistics(self, addresses: List[str]) -> dict:
        """
        获取地址统计信息
        
        Args:
            addresses: 地址列表
            
        Returns:
            dict: 统计信息
        """
        if not addresses:
            return {
                'total_addresses': 0,
                'unique_addresses': 0,
                'address_length_distribution': {},
                'case_distribution': {'lowercase': 0, 'mixed_case': 0}
            }
        
        # 计算地址长度分布
        length_dist = {}
        case_dist = {'lowercase': 0, 'mixed_case': 0}
        
        for addr in addresses:
            length = len(addr)
            length_dist[length] = length_dist.get(length, 0) + 1
            
            # 检查大小写分布
            if addr == addr.lower():
                case_dist['lowercase'] += 1
            else:
                case_dist['mixed_case'] += 1
        
        return {
            'total_addresses': len(addresses),
            'unique_addresses': len(set(addresses)),
            'address_length_distribution': length_dist,
            'case_distribution': case_dist
        }
    
    def save_addresses_to_file(self, addresses: List[str], output_path: str):
        """
        将提取的地址保存到文件
        
        Args:
            addresses: 地址列表
            output_path: 输出文件路径
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as file:
                for address in sorted(addresses):
                    file.write(f"{address}\n")
            
            logger.info(f"地址列表已保存到: {output_path}")
        except Exception as e:
            logger.error(f"保存地址列表时发生错误: {e}")
            raise