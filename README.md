# 多链钱包画像引擎 (MCWPE)

Multi-Chain Wallet Profiling Engine - 专业的区块链钱包分析工具，从NFT平台URL中提取钱包地址并生成详细的特征画像。

## 🎯 核心功能

- **多链支持**: Ethereum, Polygon, BSC, Arbitrum, Optimism, Avalanche
- **全面分析**: 基础指标、财务状况、行为模式、网络关系、NFT活动
- **智能缓存**: 避免重复API调用，节省成本
- **详细报告**: JSON格式的完整画像数据

## 📁 项目结构

```
mcwpe_project/
├── data/input_urls.txt         # 输入URL列表
├── output/wallet_profiles.json # 输出画像数据
├── src/                        # 核心代码
├── config.ini                  # API配置
├── analysis_prompt.md          # 报告生成指令
└── run.py                      # 运行脚本
```

## 🚀 快速使用

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行分析
```bash
python run.py
```

### 3. 获取结果
- `output/wallet_profiles_YYYYMMDD_HHMMSS.json` - 带时间戳的完整画像数据
- `output/wallet_summary_YYYYMMDD_HHMMSS.csv` - 带时间戳的摘要表格
- `output/wallet_profiles_latest.json` - 最新版本链接
- `output/wallet_summary_latest.csv` - 最新摘要链接

## 📊 生成分析报告

将以下内容发送给大语言模型：
1. `analysis_prompt.md` 的完整内容
2. 最新的 `output/wallet_profiles_*.json` 的完整内容

## 🗂️ 文件管理

- **防覆盖**: 每次运行都会生成带时间戳的新文件
- **最新链接**: `*_latest.*` 文件始终指向最新版本
- **管理工具**: 运行 `python tools/manage_outputs.py` 查看和清理历史文件

## 📁 项目结构

```
mcwpe_project/
├── src/                    # 核心源代码
├── docs/                   # 项目文档
├── config/                 # 配置文件
├── tools/                  # 工具脚本
├── scripts/                # 构建脚本
├── docker/                 # 容器化配置
├── tests/                  # 测试文件
├── data/                   # 数据目录
├── output/                 # 输出目录
├── run.py                  # 主运行脚本
└── README.md              # 项目说明
```

详细结构说明请查看 [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)

## ⚙️ 配置说明

**API状态** (已升级到Etherscan V2):
- ✅ **统一API**: 使用单个Etherscan密钥访问5条主流链
- ✅ **支持链**: Ethereum, Polygon, BSC, Arbitrum, Optimism, Avalanche
- 🎯 **简化配置**: 不再需要多个API密钥

**V2优势**: 统一端点、单一密钥、官方维护、支持50+条链。

## 📈 预期处理量

对于当前输入的36个URL：
- **检测到**: 11个唯一钱包地址
- **支持链**: 33条主网区块链 (所有Etherscan V2支持的主网)
- **API调用**: 约1,452次 (11地址 × 33链 × 4交易类型)
- **处理时间**: 约6-8分钟 (严格遵守4次/秒限制)
- **成功率**: 预计90%以上 (部分链可能不支持所有API)

## 🔧 故障排除

1. **API限制**: 系统已自动适配最严格的限制
2. **网络问题**: 检查网络连接，系统会自动重试
3. **错误详情**: 查看 `mcwpe.log` 日志文件

## 📝 许可证

仅供学习和研究使用。请遵守API服务商的使用条款。