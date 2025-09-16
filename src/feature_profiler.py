"""
钱包特征画像引擎
负责计算钱包的多维特征指标
"""

import pandas as pd
import numpy as np
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class WalletProfiler:
    """钱包画像分析器，负责计算各种特征指标"""
    
    def __init__(self):
        """初始化钱包画像分析器"""
        # 已知CEX地址（示例，实际应用中需要更完整的数据库）
        self.known_cex_addresses = {
            '0x3f5ce5fbfe3e9af3971dd833d26ba9b5c936f0be',  # Binance
            '0xd551234ae421e3bcba99a0da6d736074f22192ff',  # Binance
            '0x564286362092d8e7936f0549571a803b203aaced',  # Binance
            '0x0681d8db095565fe8a346fa0277bffde9c0edbbf',  # Binance
            '0xfe9e8709d3215310075d67e3ed32a380ccf451c8',  # Coinbase
            '0xa9d1e08c7793af67e9d92fe308d5697fb81d3e43',  # Coinbase
            '0x77696bb39917c91a0c3908d577d5e322095425ca',  # Coinbase
        }
        
        # 已知混币器地址
        self.known_mixer_addresses = {
            '0x12d66f87a04a9e220743712ce6d9bb1b5616b8fc',  # Tornado Cash
            '0x47ce0c6ed5b0ce3d3a51fdb1c52dc66a7c3c2936',  # Tornado Cash
            '0x910cbd523d972eb0a6f4cae4618ad62622b39dbf',  # Tornado Cash
        }
        
        # 已知DeFi协议地址
        self.known_defi_protocols = {
            '0x7a250d5630b4cf539739df2c5dacb4c659f2488d': 'Uniswap V2',
            '0xe592427a0aece92de3edee1f18e0157c05861564': 'Uniswap V3',
            '0x68b3465833fb72a70ecdf485e0e4c7bd8665fc45': 'Uniswap V3',
            '0x7d2768de32b0b80b7a3454c06bdac94a69ddc7a9': 'Aave',
            '0x3d9819210a31b4961b30ef54be2aed79b9c9cd3b': 'Compound',
            '0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2': 'WETH',
        }
    
    def generate_profile(self, address: str, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """
        生成完整的钱包画像
        
        Args:
            address: 钱包地址
            data: 多链交易数据
            
        Returns:
            Dict: 完整的钱包画像
        """
        logger.info(f"开始生成地址 {address} 的特征画像")
        
        profile = {
            'address': address.lower(),
            'analysis_timestamp': datetime.now(timezone.utc).isoformat(),
        }
        
        # 计算各类特征
        profile.update(self._calculate_basic_metrics(data))
        profile.update(self._calculate_financial_metrics(data))
        profile.update(self._calculate_behavioral_metrics(data))
        profile.update(self._calculate_network_metrics(data))
        profile.update(self._calculate_nft_metrics(data))
        
        logger.info(f"地址 {address} 的特征画像生成完成")
        return profile
    
    def _calculate_basic_metrics(self, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """计算基础和生命周期指标"""
        logger.debug("计算基础特征指标")
        
        # 活跃链列表
        active_chains = list(data.keys())
        
        # 收集所有交易的时间戳
        all_timestamps = []
        all_blocks = []
        total_transactions = 0
        
        for chain, chain_data in data.items():
            for tx_type, df in chain_data.items():
                if not df.empty:
                    total_transactions += len(df)
                    
                    # 收集时间戳
                    if 'timeStamp' in df.columns:
                        timestamps = pd.to_numeric(df['timeStamp'], errors='coerce')
                        all_timestamps.extend(timestamps.dropna().tolist())
                    
                    # 收集区块号
                    if 'blockNumber' in df.columns:
                        blocks = pd.to_numeric(df['blockNumber'], errors='coerce')
                        all_blocks.extend(blocks.dropna().tolist())
        
        # 计算时间相关指标
        first_transaction_utc = None
        last_transaction_utc = None
        wallet_age_days = 0
        
        if all_timestamps:
            first_timestamp = min(all_timestamps)
            last_timestamp = max(all_timestamps)
            
            first_transaction_utc = datetime.fromtimestamp(first_timestamp, timezone.utc).isoformat()
            last_transaction_utc = datetime.fromtimestamp(last_timestamp, timezone.utc).isoformat()
            
            # 计算钱包年龄
            wallet_age_days = int((datetime.now(timezone.utc).timestamp() - first_timestamp) / 86400)
        
        # 计算区块生命周期
        lifetime_in_blocks = 0
        if all_blocks:
            lifetime_in_blocks = int(max(all_blocks) - min(all_blocks))
        
        return {
            'active_chains': active_chains,
            'wallet_age_days': wallet_age_days,
            'first_transaction_utc': first_transaction_utc,
            'last_transaction_utc': last_transaction_utc,
            'total_transactions': total_transactions,
            'lifetime_in_blocks': lifetime_in_blocks
        }
    
    def _calculate_financial_metrics(self, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """计算财务状况和操作规模指标"""
        logger.debug("计算财务特征指标")
        
        native_token_balances = {}
        total_native_received = 0.0
        total_native_sent = 0.0
        largest_transaction_value = 0.0
        gas_fees_paid = {}
        token_portfolio = []
        token_symbols = set()
        
        for chain, chain_data in data.items():
            chain_received = 0.0
            chain_sent = 0.0
            chain_gas_fees = 0.0
            
            # 处理普通交易
            if 'txlist' in chain_data and not chain_data['txlist'].empty:
                df = chain_data['txlist']
                
                for _, tx in df.iterrows():
                    try:
                        value = float(tx.get('value', 0)) / 1e18  # 转换为以太单位
                        gas_used = float(tx.get('gasUsed', 0))
                        gas_price = float(tx.get('gasPrice', 0))
                        
                        # 计算Gas费用
                        gas_fee = (gas_used * gas_price) / 1e18
                        chain_gas_fees += gas_fee
                        
                        # 更新最大交易金额
                        if value > largest_transaction_value:
                            largest_transaction_value = value
                        
                        # 根据from/to判断收入/支出
                        if tx.get('to', '').lower() == data.get('address', '').lower():
                            chain_received += value
                        else:
                            chain_sent += value
                    
                    except (ValueError, TypeError):
                        continue
            
            # 处理ERC-20代币交易
            if 'tokentx' in chain_data and not chain_data['tokentx'].empty:
                df = chain_data['tokentx']
                
                for _, tx in df.iterrows():
                    try:
                        symbol = tx.get('tokenSymbol', 'UNKNOWN')
                        decimals = int(tx.get('tokenDecimal', 18))
                        value = float(tx.get('value', 0)) / (10 ** decimals)
                        
                        if symbol and value > 0:
                            token_symbols.add(symbol)
                            
                            # 添加到投资组合（简化版本）
                            existing_token = next((t for t in token_portfolio if t['symbol'] == symbol), None)
                            if existing_token:
                                existing_token['total_volume'] += value
                            else:
                                token_portfolio.append({
                                    'symbol': symbol,
                                    'contract_address': tx.get('contractAddress', ''),
                                    'total_volume': value,
                                    'chain': chain
                                })
                    
                    except (ValueError, TypeError):
                        continue
            
            # 更新链级别的统计
            total_native_received += chain_received
            total_native_sent += chain_sent
            gas_fees_paid[chain] = chain_gas_fees
            
            # 简化的余额计算（实际应用中需要调用余额API）
            native_token_balances[chain] = max(0, chain_received - chain_sent)
        
        return {
            'native_token_balances': native_token_balances,
            'total_native_token_received_usd': total_native_received * 2000,  # 简化的USD估算
            'total_native_token_sent_usd': total_native_sent * 2000,
            'net_native_flow_usd': (total_native_received - total_native_sent) * 2000,
            'token_portfolio': token_portfolio[:20],  # 限制返回数量
            'token_portfolio_diversity_score': len(token_symbols),
            'largest_transaction_usd': largest_transaction_value * 2000,
            'total_gas_fees_paid_native': gas_fees_paid
        }
    
    def _calculate_behavioral_metrics(self, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """计算行为模式和启发式分析指标"""
        logger.debug("计算行为特征指标")
        
        all_timestamps = []
        transaction_hours = []
        out_transactions = 0
        in_transactions = 0
        
        # 收集所有交易的时间信息
        for chain, chain_data in data.items():
            for tx_type, df in chain_data.items():
                if not df.empty:
                    for _, tx in df.iterrows():
                        try:
                            timestamp = int(tx.get('timeStamp', 0))
                            if timestamp > 0:
                                all_timestamps.append(timestamp)
                                
                                # 计算UTC小时
                                dt = datetime.fromtimestamp(timestamp, timezone.utc)
                                transaction_hours.append(dt.hour)
                                
                                # 统计交易方向（简化版本）
                                if tx.get('from', '').lower() == tx.get('to', '').lower():
                                    continue  # 跳过自转账
                                elif 'from' in tx:
                                    out_transactions += 1
                                else:
                                    in_transactions += 1
                        
                        except (ValueError, TypeError):
                            continue
        
        # 计算交易频率
        transaction_frequency_per_week = 0.0
        if all_timestamps:
            total_days = (max(all_timestamps) - min(all_timestamps)) / 86400
            if total_days > 0:
                transaction_frequency_per_week = (len(all_timestamps) / total_days) * 7
        
        # 计算休眠期
        periods_of_dormancy = self._calculate_dormancy_periods(all_timestamps)
        
        # 计算主要活跃时间
        primary_activity_hours = []
        if transaction_hours:
            hour_counts = pd.Series(transaction_hours).value_counts()
            primary_activity_hours = hour_counts.head(3).index.tolist()
        
        # 计算交易比率
        transaction_out_to_in_ratio = 0.0
        if in_transactions > 0:
            transaction_out_to_in_ratio = out_transactions / in_transactions
        
        # 简化的合约检测（实际需要调用getCode API）
        is_contract = False  # 需要实际的合约检测逻辑
        
        return {
            'transaction_frequency_per_week': round(transaction_frequency_per_week, 2),
            'periods_of_dormancy': periods_of_dormancy,
            'primary_activity_hours_utc': primary_activity_hours,
            'is_contract': is_contract,
            'transaction_out_to_in_ratio': round(transaction_out_to_in_ratio, 2)
        }
    
    def _calculate_network_metrics(self, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """计算网络和对手方分析指标"""
        logger.debug("计算网络特征指标")
        
        counterparties = set()
        counterparty_counts = {}
        interacted_cex = False
        interacted_mixer = False
        defi_protocols = set()
        
        for chain, chain_data in data.items():
            for tx_type, df in chain_data.items():
                if not df.empty:
                    for _, tx in df.iterrows():
                        # 收集对手方地址
                        from_addr = tx.get('from', '').lower()
                        to_addr = tx.get('to', '').lower()
                        
                        for addr in [from_addr, to_addr]:
                            if addr and addr != data.get('address', '').lower():
                                counterparties.add(addr)
                                counterparty_counts[addr] = counterparty_counts.get(addr, 0) + 1
                                
                                # 检查CEX交互
                                if addr in self.known_cex_addresses:
                                    interacted_cex = True
                                
                                # 检查混币器交互
                                if addr in self.known_mixer_addresses:
                                    interacted_mixer = True
                                
                                # 检查DeFi协议交互
                                if addr in self.known_defi_protocols:
                                    defi_protocols.add(self.known_defi_protocols[addr])
        
        # 获取前5个对手方
        top_counterparties = sorted(
            counterparty_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        top_5_counterparties = [
            {'address': addr, 'interaction_count': count}
            for addr, count in top_counterparties
        ]
        
        return {
            'unique_counterparties': len(counterparties),
            'top_5_counterparties': top_5_counterparties,
            'interacted_with_known_cex': interacted_cex,
            'interacted_with_known_mixer': interacted_mixer,
            'interacted_with_defi_protocols': list(defi_protocols)
        }
    
    def _calculate_nft_metrics(self, data: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
        """计算NFT专项活动画像指标"""
        logger.debug("计算NFT特征指标")
        
        total_nfts_acquired = 0
        total_nfts_sold_or_sent = 0
        total_nfts_minted = 0
        nft_collections = set()
        nft_transactions = []
        
        for chain, chain_data in data.items():
            if 'tokennfttx' in chain_data and not chain_data['tokennfttx'].empty:
                df = chain_data['tokennfttx']
                
                for _, tx in df.iterrows():
                    try:
                        from_addr = tx.get('from', '').lower()
                        to_addr = tx.get('to', '').lower()
                        contract_addr = tx.get('contractAddress', '').lower()
                        timestamp = int(tx.get('timeStamp', 0))
                        
                        # 添加到NFT合约集合
                        if contract_addr:
                            nft_collections.add(contract_addr)
                        
                        # 记录NFT交易
                        nft_transactions.append({
                            'from': from_addr,
                            'to': to_addr,
                            'contract': contract_addr,
                            'timestamp': timestamp,
                            'token_id': tx.get('tokenID', '')
                        })
                        
                        # 统计NFT流向
                        if from_addr == '0x0000000000000000000000000000000000000000':
                            # 铸造
                            total_nfts_minted += 1
                            if to_addr == data.get('address', '').lower():
                                total_nfts_acquired += 1
                        elif to_addr == data.get('address', '').lower():
                            # 接收
                            total_nfts_acquired += 1
                        elif from_addr == data.get('address', '').lower():
                            # 发送
                            total_nfts_sold_or_sent += 1
                    
                    except (ValueError, TypeError):
                        continue
        
        # 计算当前持有数量
        current_nft_holdings_count = max(0, total_nfts_acquired - total_nfts_sold_or_sent)
        
        # 分类NFT交易者类型
        nft_trader_type = self._classify_nft_trader(
            total_nfts_minted,
            total_nfts_acquired,
            total_nfts_sold_or_sent
        )
        
        # 计算平均持有期（简化版本）
        average_holding_period = self._calculate_average_holding_period(nft_transactions)
        
        return {
            'total_nfts_acquired': total_nfts_acquired,
            'total_nfts_sold_or_sent': total_nfts_sold_or_sent,
            'total_nfts_minted': total_nfts_minted,
            'current_nft_holdings_count': current_nft_holdings_count,
            'nft_collections_interacted_with': list(nft_collections),
            'nft_trader_type': nft_trader_type,
            'average_nft_holding_period_days': average_holding_period
        }
    
    def _calculate_dormancy_periods(self, timestamps: List[int]) -> List[Dict[str, Any]]:
        """计算休眠期"""
        if len(timestamps) < 2:
            return []
        
        sorted_timestamps = sorted(timestamps)
        dormancy_periods = []
        
        for i in range(1, len(sorted_timestamps)):
            gap_days = (sorted_timestamps[i] - sorted_timestamps[i-1]) / 86400
            
            if gap_days > 90:  # 超过90天的间隔
                start_date = datetime.fromtimestamp(sorted_timestamps[i-1], timezone.utc).isoformat()
                end_date = datetime.fromtimestamp(sorted_timestamps[i], timezone.utc).isoformat()
                
                dormancy_periods.append({
                    'start_date': start_date,
                    'end_date': end_date,
                    'duration_days': int(gap_days)
                })
        
        return dormancy_periods
    
    def _classify_nft_trader(self, minted: int, acquired: int, sold: int) -> str:
        """分类NFT交易者类型"""
        total_activity = minted + acquired + sold
        
        if total_activity == 0:
            return 'No NFT Activity'
        
        mint_ratio = minted / total_activity
        sell_ratio = sold / total_activity
        
        if mint_ratio > 0.6 and sell_ratio < 0.3:
            return 'Mint and Hold'
        elif mint_ratio > 0.6 and sell_ratio > 0.3:
            return 'Creator/Minter'
        elif acquired > sold and sell_ratio < 0.3:
            return 'Collector'
        elif sell_ratio > 0.4 and acquired > 0:
            return 'Flipper/Trader'
        else:
            return 'Mixed Activity'
    
    def _calculate_average_holding_period(self, nft_transactions: List[Dict]) -> float:
        """计算平均NFT持有期（简化版本）"""
        if not nft_transactions:
            return 0.0
        
        # 简化计算：假设平均持有期为30天
        # 实际实现需要追踪每个NFT的获得和转出时间
        return 30.0