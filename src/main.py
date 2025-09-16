"""
多链钱包画像引擎主程序
协调所有模块的执行，生成最终的分析报告
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import List, Dict, Any
import traceback

# 添加src目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # 尝试相对导入（当作为模块运行时）
    from .config import Config
    from .url_parser import URLParser
    from .data_aggregator import TransactionFetcher
    from .feature_profiler import WalletProfiler
except ImportError:
    # 尝试直接导入（当直接运行时）
    from config import Config
    from url_parser import URLParser
    from data_aggregator import TransactionFetcher
    from feature_profiler import WalletProfiler

# 创建logger
logger = logging.getLogger(__name__)


class WalletAnalyzer:
    """钱包分析器主控制类"""
    
    def __init__(self, config_file: str = 'config.ini', input_file: str = 'data/input_urls.txt'):
        """
        初始化钱包分析器
        
        Args:
            config_file: 配置文件路径
            input_file: 输入URL文件路径
        """
        self.config_file = config_file
        self.input_file = input_file
        self.config = None
        self.url_parser = None
        self.transaction_fetcher = None
        self.wallet_profiler = None
        
        # 设置日志
        self._setup_logging()
        
        logger.info("=== 多链钱包画像引擎启动 ===")
    
    def _setup_logging(self):
        """设置日志配置"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('mcwpe.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # 设置第三方库的日志级别
        logging.getLogger('requests').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    def run_analysis(self):
        """运行完整的钱包分析流程"""
        try:
            # 1. 初始化组件
            self._initialize_components()
            
            # 2. 提取地址
            addresses, extraction_stats = self._extract_addresses()
            
            if not addresses:
                logger.error("未提取到任何有效地址，程序退出")
                return
            
            # 3. 处理地址
            profiles = self._process_addresses(addresses)
            
            # 4. 生成输出
            self._generate_output(profiles)
            
            # 5. 打印摘要
            self._print_summary(profiles, extraction_stats)
            
            # 6. 保存API调用计数
            if hasattr(self.transaction_fetcher, '_save_daily_call_count'):
                self.transaction_fetcher._save_daily_call_count()
            
            logger.info("=== 分析完成 ===")
            
            # 显示生成的文件信息
            if hasattr(self, 'latest_json_file'):
                logger.info(f"📁 本次生成的文件:")
                logger.info(f"   JSON画像: {self.latest_json_file}")
                if hasattr(self, 'latest_csv_file') and self.latest_csv_file:
                    logger.info(f"   CSV摘要: {self.latest_csv_file}")
                logger.info(f"📋 使用说明:")
                logger.info(f"   1. 复制 analysis_prompt.md 的内容")
                logger.info(f"   2. 复制 {self.latest_json_file} 的内容")
                logger.info(f"   3. 发送给大语言模型生成分析报告")
        
        except Exception as e:
            logger.error(f"分析过程中发生错误: {e}")
            logger.error(traceback.format_exc())
            
            # 即使出错也要保存API调用计数
            if hasattr(self, 'transaction_fetcher') and hasattr(self.transaction_fetcher, '_save_daily_call_count'):
                self.transaction_fetcher._save_daily_call_count()
            
            sys.exit(1)
    
    def _initialize_components(self):
        """初始化所有组件"""
        logger.info("初始化系统组件...")
        
        try:
            # 加载配置
            self.config = Config(self.config_file)
            if not self.config.validate_config():
                raise ValueError("配置验证失败")
            
            # 初始化各个模块
            self.url_parser = URLParser()
            self.transaction_fetcher = TransactionFetcher(self.config)
            self.wallet_profiler = WalletProfiler()
            
            logger.info("所有组件初始化完成")
        
        except Exception as e:
            logger.error(f"组件初始化失败: {e}")
            raise
    
    def _extract_addresses(self) -> tuple:
        """提取钱包地址"""
        logger.info("开始提取钱包地址...")
        
        if not os.path.exists(self.input_file):
            raise FileNotFoundError(f"输入文件不存在: {self.input_file}")
        
        logger.info(f"使用输入文件: {self.input_file}")
        addresses, stats = self.url_parser.extract_addresses_from_urls(self.input_file)
        
        # 打印提取的地址
        if addresses:
            logger.info("提取到的唯一地址列表:")
            for i, addr in enumerate(addresses, 1):
                logger.info(f"  {i}. {addr}")
        
        return addresses, stats
    
    def _process_addresses(self, addresses: List[str]) -> List[Dict[str, Any]]:
        """处理地址列表，生成画像"""
        logger.info(f"开始处理 {len(addresses)} 个地址...")
        
        profiles = []
        
        for i, address in enumerate(addresses, 1):
            logger.info(f"\n--- 处理地址 {i}/{len(addresses)}: {address} ---")
            
            try:
                # 获取交易数据
                logger.info("获取多链交易数据...")
                transaction_data = self.transaction_fetcher.fetch_all_data(address)
                
                if not transaction_data:
                    logger.warning(f"地址 {address} 在所有链上都没有交易数据")
                    # 创建空画像
                    profile = self._create_empty_profile(address)
                else:
                    # 生成特征画像
                    logger.info("生成特征画像...")
                    profile = self.wallet_profiler.generate_profile(address, transaction_data)
                
                profiles.append(profile)
                logger.info(f"地址 {address} 处理完成")
            
            except Exception as e:
                logger.error(f"处理地址 {address} 时发生错误: {e}")
                logger.error(traceback.format_exc())
                
                # 创建错误画像
                error_profile = self._create_error_profile(address, str(e))
                profiles.append(error_profile)
        
        logger.info(f"所有地址处理完成，成功生成 {len(profiles)} 个画像")
        return profiles
    
    def _create_empty_profile(self, address: str) -> Dict[str, Any]:
        """创建空的画像（无交易数据的地址）"""
        return {
            'address': address.lower(),
            'analysis_timestamp': datetime.utcnow().isoformat() + 'Z',
            'active_chains': [],
            'wallet_age_days': 0,
            'first_transaction_utc': None,
            'last_transaction_utc': None,
            'total_transactions': 0,
            'lifetime_in_blocks': 0,
            'native_token_balances': {},
            'total_native_token_received_usd': 0.0,
            'total_native_token_sent_usd': 0.0,
            'net_native_flow_usd': 0.0,
            'token_portfolio': [],
            'token_portfolio_diversity_score': 0,
            'largest_transaction_usd': 0.0,
            'total_gas_fees_paid_native': {},
            'transaction_frequency_per_week': 0.0,
            'periods_of_dormancy': [],
            'primary_activity_hours_utc': [],
            'is_contract': False,
            'transaction_out_to_in_ratio': 0.0,
            'unique_counterparties': 0,
            'top_5_counterparties': [],
            'interacted_with_known_cex': False,
            'interacted_with_known_mixer': False,
            'interacted_with_defi_protocols': [],
            'total_nfts_acquired': 0,
            'total_nfts_sold_or_sent': 0,
            'total_nfts_minted': 0,
            'current_nft_holdings_count': 0,
            'nft_collections_interacted_with': [],
            'nft_trader_type': 'No NFT Activity',
            'average_nft_holding_period_days': 0.0,
            'analysis_status': 'no_data'
        }
    
    def _create_error_profile(self, address: str, error_message: str) -> Dict[str, Any]:
        """创建错误画像（处理失败的地址）"""
        profile = self._create_empty_profile(address)
        profile.update({
            'analysis_status': 'error',
            'error_message': error_message
        })
        return profile
    
    def _generate_output(self, profiles: List[Dict[str, Any]]):
        """生成输出文件 - 带时间戳防覆盖"""
        logger.info("生成输出文件...")
        
        # 确保输出目录存在
        output_dir = 'output'
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 生成JSON报告
        json_filename = f'wallet_profiles_{timestamp}.json'
        json_output_file = os.path.join(output_dir, json_filename)
        
        # 同时保存一个最新版本的链接
        latest_json_file = os.path.join(output_dir, 'wallet_profiles_latest.json')
        
        try:
            # 保存带时间戳的版本
            with open(json_output_file, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, indent=self.config.get_json_indent(), ensure_ascii=False)
            
            # 保存最新版本
            with open(latest_json_file, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, indent=self.config.get_json_indent(), ensure_ascii=False)
            
            logger.info(f"JSON报告已保存到: {json_output_file}")
            logger.info(f"最新版本链接: {latest_json_file}")
            
            # 保存文件信息到实例变量，供后续使用
            self.latest_json_file = json_output_file
            self.latest_csv_file = None
        
        except Exception as e:
            logger.error(f"保存输出文件失败: {e}")
            raise
        
        # 生成摘要CSV（如果配置启用）
        if self.config.include_summary():
            self._generate_summary_csv(profiles, timestamp)
    
    def _generate_summary_csv(self, profiles: List[Dict[str, Any]], timestamp: str):
        """生成摘要CSV文件 - 带时间戳防覆盖"""
        try:
            import csv
            
            # 生成带时间戳的CSV文件名
            csv_filename = f'wallet_summary_{timestamp}.csv'
            csv_output_file = f'output/{csv_filename}'
            latest_csv_file = 'output/wallet_summary_latest.csv'
            
            # 写入带时间戳的版本
            with open(csv_output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # 写入表头
                headers = [
                    '钱包地址', '钱包年龄(天)', '活跃公链', '总交易数',
                    '原生代币净流入(USD)', 'CEX交互', '混币服务交互', 'NFT交易者类型'
                ]
                writer.writerow(headers)
                
                # 写入数据
                for profile in profiles:
                    row = [
                        profile.get('address', ''),
                        profile.get('wallet_age_days', 0),
                        len(profile.get('active_chains', [])),
                        profile.get('total_transactions', 0),
                        round(profile.get('net_native_flow_usd', 0), 2),
                        profile.get('interacted_with_known_cex', False),
                        profile.get('interacted_with_known_mixer', False),
                        profile.get('nft_trader_type', 'Unknown')
                    ]
                    writer.writerow(row)
            
            # 同时保存最新版本
            with open(latest_csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                for profile in profiles:
                    row = [
                        profile.get('address', ''),
                        profile.get('wallet_age_days', 0),
                        len(profile.get('active_chains', [])),
                        profile.get('total_transactions', 0),
                        round(profile.get('net_native_flow_usd', 0), 2),
                        profile.get('interacted_with_known_cex', False),
                        profile.get('interacted_with_known_mixer', False),
                        profile.get('nft_trader_type', 'Unknown')
                    ]
                    writer.writerow(row)
            
            logger.info(f"摘要CSV已保存到: {csv_output_file}")
            logger.info(f"最新版本链接: {latest_csv_file}")
            
            # 保存文件信息
            self.latest_csv_file = csv_output_file
        
        except Exception as e:
            logger.warning(f"生成摘要CSV失败: {e}")
    
    def _print_summary(self, profiles: List[Dict[str, Any]], extraction_stats: Dict[str, int]):
        """打印分析摘要"""
        logger.info("\n" + "="*60)
        logger.info("最终分析摘要报告")
        logger.info("="*60)
        
        # URL提取统计
        logger.info("📊 输入数据统计:")
        logger.info(f"  总输入行数: {extraction_stats['total_lines']}")
        logger.info(f"  有效URL数: {extraction_stats['total_urls']}")
        logger.info(f"  包含地址的URL: {extraction_stats['urls_with_addresses']}")
        logger.info(f"  检测到地址总数(含重复): {extraction_stats['total_addresses_found']}")
        logger.info(f"  去重后唯一地址数: {extraction_stats['unique_addresses']}")
        logger.info(f"  重复地址数量: {extraction_stats['duplicate_addresses']}")
        
        # 地址分析统计
        total_addresses = len(profiles)
        successful_profiles = len([p for p in profiles if p.get('analysis_status') != 'error'])
        error_profiles = total_addresses - successful_profiles
        
        logger.info(f"\n🔍 地址分析统计:")
        logger.info(f"  处理的地址数: {total_addresses}")
        logger.info(f"  成功分析地址数: {successful_profiles}")
        logger.info(f"  分析失败地址数: {error_profiles}")
        
        # 活跃链统计
        all_chains = set()
        chain_counts = {}
        for profile in profiles:
            chains = profile.get('active_chains', [])
            all_chains.update(chains)
            for chain in chains:
                chain_counts[chain] = chain_counts.get(chain, 0) + 1
        
        if all_chains:
            logger.info(f"\n⛓️  区块链活动统计:")
            logger.info(f"  发现活跃链: {', '.join(sorted(all_chains))}")
            for chain in sorted(chain_counts.keys()):
                logger.info(f"    {chain}: {chain_counts[chain]} 个地址")
        
        # 交易统计
        total_transactions = sum(p.get('total_transactions', 0) for p in profiles)
        logger.info(f"\n💰 交易活动统计:")
        logger.info(f"  总交易数: {total_transactions:,}")
        
        # NFT统计
        nft_active_addresses = len([p for p in profiles if p.get('total_nfts_acquired', 0) > 0])
        total_nfts = sum(p.get('total_nfts_acquired', 0) for p in profiles)
        logger.info(f"  有NFT活动的地址数: {nft_active_addresses}")
        logger.info(f"  NFT获得总数: {total_nfts}")
        
        # 风险指标统计
        cex_interactions = len([p for p in profiles if p.get('interacted_with_known_cex', False)])
        mixer_interactions = len([p for p in profiles if p.get('interacted_with_known_mixer', False)])
        
        logger.info(f"\n⚠️  风险指标统计:")
        logger.info(f"  与CEX交互的地址数: {cex_interactions}")
        logger.info(f"  与混币器交互的地址数: {mixer_interactions}")
        
        # 处理效率统计
        success_rate = (successful_profiles / total_addresses * 100) if total_addresses > 0 else 0
        logger.info(f"\n📈 处理效率:")
        logger.info(f"  成功率: {success_rate:.1f}%")
        logger.info(f"  地址去重率: {(extraction_stats['duplicate_addresses'] / extraction_stats['total_addresses_found'] * 100) if extraction_stats['total_addresses_found'] > 0 else 0:.1f}%")
        
        logger.info("="*60)


def main():
    """主函数"""
    # 确保正确的工作目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    os.chdir(project_root)
    
    # 添加src目录到Python路径
    src_dir = os.path.join(project_root, 'src')
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    
    print(f"工作目录: {project_root}")
    print(f"Python路径已添加: {src_dir}")
    
    # 创建并运行分析器
    analyzer = WalletAnalyzer()
    analyzer.run_analysis()


if __name__ == "__main__":
    main()