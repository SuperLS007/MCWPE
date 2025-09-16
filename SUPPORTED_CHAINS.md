# 支持的区块链列表

## 📊 总览

- **总支持链数**: 33条主网区块链 (所有Etherscan V2支持的主网)
- **API架构**: 统一Etherscan V2 API
- **覆盖范围**: 100%的Etherscan支持的主流生态
- **速率限制**: 严格遵守4次/秒 (低于5次/秒限制)

## 📋 完整支持链列表 (33条主网)

| 链名 | Chain ID | 生态特点 |
|------|----------|----------|
| Ethereum Mainnet | 1 | 最大DeFi和NFT生态 |
| OP Mainnet | 10 | Optimism生态L2 |
| Cronos Mainnet | 25 | Crypto.com生态 |
| XDC Mainnet | 50 | 企业区块链 |
| BNB Smart Chain | 56 | Binance生态 |
| Gnosis | 100 | 去中心化治理 |
| Unichain Mainnet | 130 | Uniswap专用L2 |
| Polygon Mainnet | 137 | 低费用L2 |
| Sonic Mainnet | 146 | 高速区块链 |
| BitTorrent Chain | 199 | TRON生态 |
| opBNB Mainnet | 204 | BNB的L2 |
| Fraxtal Mainnet | 252 | Frax生态L2 |
| zkSync Mainnet | 324 | Matter Labs zkEVM |
| World Mainnet | 480 | WorldCoin生态 |
| HyperEVM Mainnet | 999 | 高性能EVM |
| Polygon zkEVM | 1101 | Polygon的zkEVM |
| Moonbeam | 1284 | Polkadot平行链 |
| Moonriver | 1285 | Kusama平行链 |
| Sei Mainnet | 1329 | 高频交易优化 |
| Swellchain Mainnet | 1923 | 流动性质押 |
| Abstract Mainnet | 2741 | 新兴L2 |
| Mantle Mainnet | 5000 | BitDAO L2 |
| Base Mainnet | 8453 | Coinbase L2 |
| ApeChain Mainnet | 33139 | ApeCoin生态 |
| Arbitrum Nova | 42170 | 游戏专用L2 |
| Celo Mainnet | 42220 | 移动优先区块链 |
| Arbitrum One | 42161 | 主流L2 |
| Avalanche C-Chain | 43114 | 高性能公链 |
| Sophon Mainnet | 50104 | 游戏和娱乐 |
| Linea Mainnet | 59144 | ConsenSys L2 |
| Berachain Mainnet | 80094 | 流动性证明 |
| Blast Mainnet | 81457 | 原生收益L2 |
| Taiko Mainnet | 167000 | 去中心化zkEVM |
| Scroll Mainnet | 534352 | zkEVM L2 |
| Katana Mainnet | 747474 | 游戏专用链 |

## 🎯 技术规格

- **API架构**: Etherscan V2统一API
- **端点**: `https://api.etherscan.io/v2/api`
- **认证**: 单一API密钥
- **参数**: 通过chainid区分不同区块链
- **速率限制**: 4次/秒 (严格遵守5次/秒限制)
- **每日限制**: 95,000次调用

## ⚠️ 重要说明

### API支持情况
- **完全支持**: 大部分主流链支持所有4种交易类型API
- **部分支持**: 某些新兴链可能不支持所有API端点
- **自动处理**: 系统会自动跳过不支持的API，不影响整体分析

### 错误处理
- **403 Forbidden**: 自动跳过不支持的API端点
- **超时重试**: 服务器繁忙时自动重试，最多3次
- **智能缓存**: 避免重复调用，提高效率

### 预期结果
- **完整覆盖**: 33条主网链覆盖所有Etherscan支持的生态
- **智能分析**: 即使部分链失败，也能生成完整画像
- **详细日志**: 完整记录每条链的处理状态
- **防覆盖保存**: 每次运行生成带时间戳的新文件

## 🎯 使用建议

1. **首次运行**: 让系统尝试所有33条主网链
2. **查看日志**: 了解哪些链成功，哪些失败
3. **重复运行**: 利用缓存机制和防覆盖保存
4. **文件管理**: 使用 `python manage_outputs.py` 管理历史文件
5. **分析结果**: 基于多链数据获得全面的钱包画像