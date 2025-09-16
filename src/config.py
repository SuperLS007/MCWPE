"""
配置管理模块
负责从config.ini文件中读取API密钥和应用程序配置
"""

import configparser
import os
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class Config:
    """配置管理类，负责加载和管理应用程序配置"""
    
    def __init__(self, config_file: str = 'config.ini'):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        if not os.path.exists(self.config_file):
            raise FileNotFoundError(f"配置文件 {self.config_file} 不存在")
        
        try:
            self.config.read(self.config_file, encoding='utf-8')
            logger.info(f"成功加载配置文件: {self.config_file}")
        except Exception as e:
            raise ValueError(f"配置文件格式错误: {e}")
    
    def get_api_key(self, chain: str = 'ethereum') -> str:
        """
        获取指定链的API密钥
        
        Args:
            chain: 区块链名称
            
        Returns:
            str: API密钥
        """
        try:
            # 获取链配置
            chains_config = self.get_supported_chains()
            if chain not in chains_config:
                raise ValueError(f"不支持的区块链: {chain}")
            
            chain_config = chains_config[chain]
            
            # 所有链现在都使用V2 API和统一的Etherscan密钥
            api_key = self.config.get('API', 'ETHERSCAN_API_KEY')
            if not api_key:
                raise ValueError("请在config.ini中设置ETHERSCAN_API_KEY")
            return api_key
                
        except (configparser.NoSectionError, configparser.NoOptionError) as e:
            raise ValueError(f"配置文件中缺少API密钥配置: {e}")
    
    def get_etherscan_api_key(self) -> str:
        """获取Etherscan API密钥（向后兼容）"""
        return self.get_api_key('ethereum')
    
    def get_request_delay(self) -> float:
        """获取API请求延迟时间（秒）"""
        try:
            return self.config.getfloat('SETTINGS', 'REQUEST_DELAY_SECONDS')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            logger.warning("使用默认请求延迟: 0.2秒")
            return 0.2
    
    def is_cache_enabled(self) -> bool:
        """检查是否启用缓存"""
        try:
            return self.config.getboolean('SETTINGS', 'CACHE_ENABLED')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            logger.warning("使用默认缓存设置: True")
            return True
    
    def get_max_retries(self) -> int:
        """获取最大重试次数"""
        try:
            return self.config.getint('SETTINGS', 'MAX_RETRIES')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            logger.warning("使用默认重试次数: 2")
            return 2
    
    def get_max_daily_calls(self) -> int:
        """获取每日最大调用数限制"""
        try:
            return self.config.getint('SETTINGS', 'MAX_DAILY_CALLS')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            logger.warning("使用默认每日调用限制: 95000")
            return 95000
    
    def get_timeout_seconds(self) -> int:
        """获取请求超时时间"""
        try:
            return self.config.getint('SETTINGS', 'TIMEOUT_SECONDS')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            logger.warning("使用默认超时时间: 30秒")
            return 30
    
    def get_json_indent(self) -> int:
        """获取JSON输出缩进"""
        try:
            return self.config.getint('OUTPUT', 'JSON_INDENT')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return 4
    
    def include_summary(self) -> bool:
        """是否包含摘要信息"""
        try:
            return self.config.getboolean('OUTPUT', 'INCLUDE_SUMMARY')
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return True
    
    def get_supported_chains(self) -> Dict[str, Dict[str, any]]:
        """获取支持的区块链及其API配置 - 所有Etherscan V2支持的主网链"""
        return {
            # 所有主网链 (排除测试网) - 按Chain ID排序
            'ethereum': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1, 'use_v2': True, 'name': 'Ethereum Mainnet'},
            'optimism': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 10, 'use_v2': True, 'name': 'OP Mainnet'},
            'cronos': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 25, 'use_v2': True, 'name': 'Cronos Mainnet'},
            'xdc': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 50, 'use_v2': True, 'name': 'XDC Mainnet'},
            'bsc': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 56, 'use_v2': True, 'name': 'BNB Smart Chain Mainnet'},
            'gnosis': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 100, 'use_v2': True, 'name': 'Gnosis'},
            'unichain': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 130, 'use_v2': True, 'name': 'Unichain Mainnet'},
            'polygon': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 137, 'use_v2': True, 'name': 'Polygon Mainnet'},
            'sonic': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 146, 'use_v2': True, 'name': 'Sonic Mainnet'},
            'bittorrent': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 199, 'use_v2': True, 'name': 'BitTorrent Chain Mainnet'},
            'opbnb': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 204, 'use_v2': True, 'name': 'opBNB Mainnet'},
            'fraxtal': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 252, 'use_v2': True, 'name': 'Fraxtal Mainnet'},
            'zksync': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 324, 'use_v2': True, 'name': 'zkSync Mainnet'},
            'world': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 480, 'use_v2': True, 'name': 'World Mainnet'},
            'hyperevm': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 999, 'use_v2': True, 'name': 'HyperEVM Mainnet'},
            'polygon_zkevm': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1101, 'use_v2': True, 'name': 'Polygon zkEVM Mainnet'},
            'moonbeam': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1284, 'use_v2': True, 'name': 'Moonbeam Mainnet'},
            'moonriver': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1285, 'use_v2': True, 'name': 'Moonriver Mainnet'},
            'sei': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1329, 'use_v2': True, 'name': 'Sei Mainnet'},
            'swellchain': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 1923, 'use_v2': True, 'name': 'Swellchain Mainnet'},
            'abstract': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 2741, 'use_v2': True, 'name': 'Abstract Mainnet'},
            'mantle': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 5000, 'use_v2': True, 'name': 'Mantle Mainnet'},
            'base': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 8453, 'use_v2': True, 'name': 'Base Mainnet'},
            'apechain': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 33139, 'use_v2': True, 'name': 'ApeChain Mainnet'},
            'arbitrum_nova': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 42170, 'use_v2': True, 'name': 'Arbitrum Nova Mainnet'},
            'celo': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 42220, 'use_v2': True, 'name': 'Celo Mainnet'},
            'arbitrum': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 42161, 'use_v2': True, 'name': 'Arbitrum One Mainnet'},
            'avalanche': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 43114, 'use_v2': True, 'name': 'Avalanche C-Chain'},
            'sophon': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 50104, 'use_v2': True, 'name': 'Sophon Mainnet'},
            'linea': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 59144, 'use_v2': True, 'name': 'Linea Mainnet'},
            'berachain': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 80094, 'use_v2': True, 'name': 'Berachain Mainnet'},
            'blast': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 81457, 'use_v2': True, 'name': 'Blast Mainnet'},
            'taiko': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 167000, 'use_v2': True, 'name': 'Taiko Mainnet'},
            'scroll': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 534352, 'use_v2': True, 'name': 'Scroll Mainnet'},
            'katana': {'endpoint': 'https://api.etherscan.io/v2/api', 'chainid': 747474, 'use_v2': True, 'name': 'Katana Mainnet'},
        }
    
    def validate_config(self) -> bool:
        """验证配置的完整性"""
        try:
            # 验证各链的API密钥
            supported_chains = self.get_supported_chains()
            for chain in supported_chains.keys():
                api_key = self.get_api_key(chain)
                logger.info(f"{chain} API密钥: {api_key[:10]}...")
            
            # 验证其他配置项
            self.get_request_delay()
            self.is_cache_enabled()
            
            logger.info("配置验证通过")
            return True
        except Exception as e:
            logger.error(f"配置验证失败: {e}")
            return False