# 多链钱包画像引擎 (MCWPE)

一个专业的区块链钱包分析工具，从NFT平台URL中提取钱包地址并生成详细的多链特征画像。

## 🎯 功能特点

- **智能URL解析**: 从OpenSea、Rarible等平台URL自动提取钱包地址
- **多链数据聚合**: 支持33条主流区块链的交易数据获取
- **全面特征分析**: 基础指标、财务状况、行为模式、网络关系、NFT活动
- **智能缓存系统**: 避免重复API调用，节省成本和时间
- **详细画像报告**: 生成JSON格式的完整钱包特征数据

## 📁 项目结构

```
mcwpe_project/
├── config/                 # 配置模板
├── data/                   # 数据目录
│   ├── input_urls.txt     # 输入URL列表
│   ├── cache/             # API响应缓存
│   └── api_call_counter.json # API调用计数
├── docs/                   # 文档
├── output/                 # 输出目录
├── src/                    # 核心源代码
│   ├── cache_manager.py   # 缓存管理
│   ├── config.py          # 配置管理
│   ├── data_aggregator.py # 多链数据聚合
│   ├── feature_profiler.py # 特征分析和画像生成
│   ├── main.py           # 主要业务逻辑
│   └── url_parser.py      # URL解析和地址提取
├── tests/                  # 测试文件
├── tools/                  # 工具脚本
└── run.py                 # 主运行脚本
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置API密钥
```bash
# 复制配置模板
cp config/config.ini.template config.ini

# 编辑配置文件，填入您的Etherscan API密钥
# [API]
# ETHERSCAN_API_KEY = YOUR_API_KEY_HERE
```

### 3. 准备输入数据
将要分析的NFT平台URL放入 `data/input_urls.txt` 文件中，每行一个URL。

### 4. 运行分析
```bash
python run.py
# 选择 "5. 运行钱包画像分析"
```

### 5. 查看结果
- `output/wallet_profiles_YYYYMMDD_HHMMSS.json` - 完整画像数据
- `output/wallet_summary_YYYYMMDD_HHMMSS.csv` - 摘要表格
- `output/wallet_profiles_latest.json` - 最新版本链接

## 📊 生成AI分析报告

将以下内容发送给大语言模型生成详细分析：

1. `docs/analysis_prompt.md` 的完整内容
2. 最新的 `output/wallet_profiles_*.json` 的完整内容

## 🔧 系统要求

- **Python**: 3.8+ (推荐3.10+)
- **内存**: 512MB+ (推荐2GB)
- **存储**: 100MB+ (推荐1GB用于缓存)
- **网络**: 稳定的互联网连接

## 🔧 支持的平台和链

### NFT平台
- OpenSea
- Rarible  
- SuperRare
- Foundation
- Zora
- MakersPlace
- Async Art
- Mintable
- LooksRare

### 区块链网络
支持33条主流区块链，包括：
- Ethereum, Polygon, BSC, Arbitrum, Optimism
- Avalanche, Base, Blast, Celo, Gnosis
- zkSync, Linea, Moonbeam 等

详细列表请查看 `docs/SUPPORTED_CHAINS.md`

## 📊 分析维度

### 基础指标
- 钱包余额和资产分布
- 交易频率和活跃度
- 首次和最近交易时间

### 财务特征
- 总交易金额和平均交易额
- 收入支出比例
- Gas费用统计

### 行为模式
- 交易时间分布
- 链使用偏好
- 交易对手分析

### NFT活动
- NFT持有数量和价值
- 交易历史和偏好
- 收藏品类分析

## 🛠️ 工具脚本

### 输出文件管理
```bash
python tools/manage_outputs.py
```
查看和清理历史输出文件。

## 📖 详细文档

- [分析提示词](docs/analysis_prompt.md) - AI分析报告生成指令
- [支持的区块链](docs/SUPPORTED_CHAINS.md) - 完整的支持链列表

## ⚡ 性能特点

- **智能缓存**: 自动缓存API响应，避免重复请求
- **速率限制**: 严格遵守API调用限制，确保稳定运行
- **并发优化**: 合理的请求间隔，平衡速度和稳定性
- **错误处理**: 完善的异常处理和重试机制

## 📝 许可证

MIT License - 仅供学习和研究使用。请遵守各API服务商的使用条款。

## 🔍 示例输出

对于包含36个URL的输入文件：
- 检测到11个唯一钱包地址
- 分析33条区块链网络
- 生成约1,452次API调用
- 处理时间约6-8分钟
- 生成完整的多维度钱包画像

---

**开始您的区块链钱包分析之旅！** 🚀