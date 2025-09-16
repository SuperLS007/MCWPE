"""
多链交易数据聚合器
负责跨多个区块链获取钱包的完整交易历史
"""

import requests
import time
import pandas as pd
import json
import os
from datetime import datetime, date
from typing import Dict, List, Optional, Any
import logging
try:
    from .config import Config
    from .cache_manager import CacheManager
except ImportError:
    from config import Config
    from cache_manager import CacheManager

logger = logging.getLogger(__name__)


class TransactionFetcher:
    """交易数据获取器，负责从多个区块链API获取交易数据"""
    
    # 支持的交易类型
    TRANSACTION_TYPES = {
        'txlist': '普通交易',
        'txlistinternal': '内部交易',
        'tokentx': 'ERC-20代币转账',
        'tokennfttx': 'ERC-721 NFT转账'
    }
    
    def __init__(self, config: Config):
        """
        初始化交易数据获取器
        
        Args:
            config: 配置管理器实例
        """
        self.config = config
        self.request_delay = config.get_request_delay()
        self.max_retries = config.get_max_retries()
        self.timeout = config.get_timeout_seconds()
        self.max_daily_calls = config.get_max_daily_calls()
        self.supported_chains = config.get_supported_chains()
        
        # 初始化缓存管理器
        self.cache_manager = CacheManager(
            cache_enabled=config.is_cache_enabled()
        )
        
        # API调用计数器
        self.api_call_counter_file = 'data/api_call_counter.json'
        self.daily_call_count = self._load_daily_call_count()
        
        # 请求会话
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'MCWPE/1.0.0 (Multi-Chain Wallet Profiling Engine)'
        })
        
        logger.info(f"交易获取器已初始化，支持 {len(self.supported_chains)} 条区块链")
        logger.info(f"今日已使用API调用: {self.daily_call_count}/{self.max_daily_calls}")
        
        # 显示链统计和API限制信息
        total_chains = len(self.supported_chains)
        logger.info(f"  支持的区块链总数: {total_chains}条主网")
        logger.info(f"  预估每地址API调用: {total_chains * 4} 次")
        logger.info(f"  API速率限制: 4次/秒 (严格遵守5次/秒限制)")
        logger.info(f"  每日调用限制: {self.max_daily_calls:,}次")
        
        # 预估处理时间
        estimated_calls_per_address = total_chains * 4
        estimated_time_per_address = estimated_calls_per_address * self.request_delay / 60  # 分钟
        logger.info(f"  预估每地址处理时间: {estimated_time_per_address:.1f}分钟")
    
    def fetch_all_data(self, address: str) -> Dict[str, Dict[str, pd.DataFrame]]:
        """
        获取地址在所有支持链上的完整交易数据
        
        Args:
            address: 钱包地址
            
        Returns:
            Dict: 按链和交易类型组织的数据
        """
        logger.info(f"开始获取地址 {address} 的全链交易数据")
        
        all_data = {}
        active_chains = []
        
        for chain_name in self.supported_chains:
            logger.info(f"正在处理 {chain_name} 链...")
            
            try:
                chain_data = self._fetch_chain_data(address, chain_name)
                
                # 检查是否有实际交易数据
                if self._has_transactions(chain_data):
                    all_data[chain_name] = chain_data
                    active_chains.append(chain_name)
                    logger.info(f"{chain_name} 链有交易数据")
                else:
                    logger.debug(f"{chain_name} 链无交易数据")
                
            except Exception as e:
                logger.error(f"获取 {chain_name} 链数据时发生错误: {e}")
                continue
        
        logger.info(f"地址 {address} 在 {len(active_chains)} 条链上有活动: {active_chains}")
        return all_data
    
    def _fetch_chain_data(self, address: str, chain: str) -> Dict[str, pd.DataFrame]:
        """
        获取单个链上的所有类型交易数据
        
        Args:
            address: 钱包地址
            chain: 区块链名称
            
        Returns:
            Dict[str, pd.DataFrame]: 按交易类型组织的数据
        """
        chain_data = {}
        
        for tx_type in self.TRANSACTION_TYPES:
            try:
                # 检查缓存
                cache_key = self.cache_manager.generate_cache_key(address, chain, tx_type)
                cached_data = self.cache_manager.get_cached_data(cache_key)
                
                if cached_data is not None:
                    logger.debug(f"从缓存加载 {chain}-{tx_type} 数据")
                    chain_data[tx_type] = pd.DataFrame(cached_data)
                else:
                    # 从API获取数据
                    logger.debug(f"从API获取 {chain}-{tx_type} 数据")
                    raw_data = self._fetch_transaction_data(address, chain, tx_type)
                    
                    if raw_data:
                        df = pd.DataFrame(raw_data)
                        chain_data[tx_type] = df
                        
                        # 保存到缓存
                        self.cache_manager.save_to_cache(cache_key, raw_data)
                    else:
                        chain_data[tx_type] = pd.DataFrame()
                
                # 遵守速率限制
                self._respect_rate_limit()
                
            except Exception as e:
                logger.error(f"获取 {chain}-{tx_type} 数据失败: {e}")
                chain_data[tx_type] = pd.DataFrame()
        
        return chain_data
    
    def _fetch_transaction_data(self, address: str, chain: str, tx_type: str) -> List[Dict[str, Any]]:
        """
        从API获取特定类型的交易数据
        
        Args:
            address: 钱包地址
            chain: 区块链名称
            tx_type: 交易类型
            
        Returns:
            List[Dict]: 交易数据列表
        """
        chain_config = self.supported_chains[chain]
        endpoint = chain_config['endpoint']
        
        # 获取对应链的API密钥
        api_key = self.config.get_api_key(chain)
        
        # 构建请求参数
        params = {
            'module': 'account',
            'action': tx_type,
            'address': address,
            'startblock': 0,
            'endblock': 99999999,
            'page': 1,
            'offset': 10000,  # 最大记录数
            'sort': 'asc',
            'apikey': api_key
        }
        
        # V2 API需要添加chainid参数
        if chain_config.get('use_v2', False):
            params['chainid'] = chain_config['chainid']
        
        for attempt in range(self.max_retries):
            try:
                response = self._make_api_request(endpoint, params)
                
                if response.get('status') == '1':
                    result = response.get('result', [])
                    if isinstance(result, list):
                        logger.debug(f"成功获取 {len(result)} 条 {chain}-{tx_type} 记录")
                        return result
                    else:
                        logger.debug(f"{chain}-{tx_type} 无数据")
                        return []
                else:
                    error_msg = response.get('message', 'Unknown error')
                    status = response.get('status', 'Unknown')
                    
                    # 详细的错误分析
                    if 'No transactions found' in error_msg or error_msg == 'No transactions found':
                        logger.debug(f"{chain}-{tx_type} 无交易记录")
                        return []
                    elif error_msg == 'NOTOK' or status == '0':
                        # 获取更详细的错误信息
                        detailed_error = response.get('result', error_msg)
                        logger.warning(f"{chain}-{tx_type} API错误: status={status}, message={error_msg}, result={detailed_error}")
                        
                        # 检查是否是API密钥问题
                        if 'Invalid API Key' in str(detailed_error) or 'Missing/Invalid API Key' in str(detailed_error):
                            logger.warning(f"{chain} API密钥无效，跳过该链")
                            return []
                        elif 'Max rate limit reached' in str(detailed_error):
                            logger.warning(f"{chain} 达到速率限制，等待后重试...")
                            time.sleep(5)
                            if attempt < self.max_retries - 1:
                                continue
                            elif 'timeout' in str(detailed_error).lower() or 'server too busy' in str(detailed_error).lower():
                            wait_time = 2 ** attempt + 1  # 指数退避: 2, 5, 9秒
                            logger.warning(f"{chain}-{tx_type} 服务器繁忙或超时，等待{wait_time}秒后重试...")
                            time.sleep(wait_time)
                            if attempt < self.max_retries - 1:
                                continue
                        elif 'API endpoint not supported' in str(detailed_error):
                            logger.debug(f"{chain}-{tx_type} API端点不支持，跳过")
                            return []
                        elif str(detailed_error) == 'No transactions found':
                            logger.debug(f"{chain}-{tx_type} 确认无交易记录")
                            return []
                        
                        if attempt < self.max_retries - 1:
                            time.sleep(2 ** attempt)  # 指数退避
                            continue
                        return []
                    else:
                        logger.warning(f"{chain}-{tx_type} API错误: {error_msg}")
                        if attempt < self.max_retries - 1:
                            time.sleep(2 ** attempt)
                            continue
                        return []
            
            except Exception as e:
                logger.error(f"API请求失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return []
        
        return []
    
    def _make_api_request(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行API请求
        
        Args:
            url: API端点URL
            params: 请求参数
            
        Returns:
            Dict: API响应数据
        """
        # 检查每日调用限制
        if not self._check_daily_limit():
            raise Exception("已达到每日API调用限制")
        
        try:
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            # 增加调用计数
            self._increment_call_count()
            
            return response.json()
        
        except requests.exceptions.RequestException as e:
            # 特殊处理403错误 - 某些链可能不支持某些API端点
            if '403' in str(e) or 'Forbidden' in str(e):
                logger.warning(f"HTTP 403错误 (可能该链不支持此API端点): {e}")
                # 返回空结果而不是抛出异常
                return {'status': '0', 'message': 'API endpoint not supported', 'result': []}
            else:
                logger.error(f"HTTP请求失败: {e}")
                raise
        except ValueError as e:
            logger.error(f"JSON解析失败: {e}")
            raise
    
    def _has_transactions(self, chain_data: Dict[str, pd.DataFrame]) -> bool:
        """
        检查链数据中是否有实际的交易记录
        
        Args:
            chain_data: 链上的交易数据
            
        Returns:
            bool: 是否有交易数据
        """
        for tx_type, df in chain_data.items():
            if not df.empty:
                return True
        return False
    
    def _load_daily_call_count(self) -> int:
        """加载今日API调用计数"""
        try:
            if os.path.exists(self.api_call_counter_file):
                with open(self.api_call_counter_file, 'r') as f:
                    data = json.load(f)
                    today = str(date.today())
                    if data.get('date') == today:
                        return data.get('count', 0)
            return 0
        except Exception as e:
            logger.warning(f"加载API调用计数失败: {e}")
            return 0
    
    def _save_daily_call_count(self):
        """保存今日API调用计数"""
        try:
            os.makedirs(os.path.dirname(self.api_call_counter_file), exist_ok=True)
            data = {
                'date': str(date.today()),
                'count': self.daily_call_count
            }
            with open(self.api_call_counter_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            logger.warning(f"保存API调用计数失败: {e}")
    
    def _check_daily_limit(self) -> bool:
        """检查是否超过每日调用限制"""
        if self.daily_call_count >= self.max_daily_calls:
            logger.error(f"已达到每日API调用限制 ({self.max_daily_calls})")
            return False
        return True
    
    def _increment_call_count(self):
        """增加API调用计数"""
        self.daily_call_count += 1
        if self.daily_call_count % 100 == 0:  # 每100次调用保存一次
            self._save_daily_call_count()
    
    def _respect_rate_limit(self):
        """遵守API速率限制"""
        if self.request_delay > 0:
            time.sleep(self.request_delay)
    
    def get_data_summary(self, all_data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """
        获取数据摘要统计
        
        Args:
            all_data: 所有链的交易数据
            
        Returns:
            Dict: 数据摘要
        """
        summary = {
            'active_chains': list(all_data.keys()),
            'total_chains': len(all_data),
            'transaction_counts': {},
            'total_transactions': 0
        }
        
        for chain, chain_data in all_data.items():
            chain_counts = {}
            chain_total = 0
            
            for tx_type, df in chain_data.items():
                count = len(df)
                chain_counts[tx_type] = count
                chain_total += count
            
            summary['transaction_counts'][chain] = chain_counts
            summary['total_transactions'] += chain_total
        
        return summary