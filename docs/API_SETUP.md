# API配置指南 - Etherscan V2统一API

## 🎉 重大更新：统一API密钥

**好消息！** Etherscan现在提供V2 API，支持用**单个API密钥**访问50+条区块链！

## 🔑 新的API架构

### ✅ 统一API端点
- **端点**: `https://api.etherscan.io/v2/api`
- **密钥**: 您的Etherscan API密钥 (请在config.ini中配置)
- **支持链**: Ethereum, Polygon, BSC, Arbitrum, Optimism 等50+条链

### 🔧 支持的20条主流链

**Tier 1 - 顶级主流链:**
- Ethereum (1), Polygon (137), BSC (56)
- Arbitrum One (42161), Optimism (10), Avalanche (43114)

**Tier 2 - 重要L2和新兴链:**
- Base (8453), Linea (59144), Scroll (534352)
- zkSync (324), Polygon zkEVM (1101), Mantle (5000)

**Tier 3 - 其他重要链:**
- Blast (81457), Celo (42220), Gnosis (100)
- Moonbeam (1284), Moonriver (1285), Fraxtal (252)
- opBNB (204), Arbitrum Nova (42170)

## 📋 配置步骤

### 1. 复制配置模板
```bash
cp config/config.ini.template config.ini
```

### 2. 编辑配置文件
```ini
[API]
# 将 YOUR_API_KEY_HERE 替换为您的实际Etherscan API密钥
ETHERSCAN_API_KEY = YOUR_API_KEY_HERE

[SETTINGS]
# 优化的API调用设置
REQUEST_DELAY_SECONDS = 0.25
MAX_DAILY_CALLS = 95000
```

## 🚀 优势

1. **单一密钥**: 不需要申请多个API密钥
2. **统一端点**: 所有链使用相同的API格式
3. **简化配置**: 大大减少配置复杂性
4. **更好维护**: Etherscan官方统一维护

## 📊 预期结果

## 📊 预期结果

现在支持**33条主网区块链**，全部使用统一API：
- ✅ **所有链**: 统一Etherscan V2 API端点
- ✅ **单一密钥**: 您的Etherscan密钥
- ✅ **完整覆盖**: 所有Etherscan支持的主网生态

## 🧪 测试命令

```bash
python run.py
# 选择 "3. API连通性测试"
```

应该看到所有33条链的测试结果！

## ⚡ API消耗说明

**重要**: 即使查询结果为空（无交易），也会消耗API调用次数。
- **每个地址**: 33链 × 4交易类型 = 132次调用
- **11个地址**: 约1,452次API调用
- **速率限制**: 严格遵守4次/秒 (低于5次/秒限制)
- **处理时间**: 约6-8分钟
- **在免费限制内**: 95,000次/天完全够用