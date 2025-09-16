# 🚀 快速开始指南

## 📋 前置条件

- Python 3.8+
- 网络连接
- Etherscan API密钥

## ⚡ 30秒快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置API密钥
```bash
cp config/config.ini.template config.ini
# 编辑 config.ini，填入您的Etherscan API密钥
```

### 3. 运行分析
```bash
python run.py
```
选择 "5. 运行钱包画像分析"

### 4. 获取结果
```bash
# 查看最新结果
cat output/wallet_profiles_latest.json
```

## 📊 预期输出

### 处理统计
- ✅ 处理36个输入URL
- ✅ 提取11个唯一钱包地址
- ✅ 扫描33条主网区块链
- ✅ 执行约1,452次API调用
- ⏱️ 处理时间: 6-8分钟

### 输出文件
- `output/wallet_profiles_YYYYMMDD_HHMMSS.json` - 完整画像数据
- `output/wallet_profiles_latest.json` - 最新版本链接
- `output/wallet_summary_latest.csv` - 摘要表格

## 🎯 生成分析报告

### 步骤1: 准备内容
1. 复制 `analysis_prompt.md` 的全部内容
2. 复制 `output/wallet_profiles_latest.json` 的全部内容

### 步骤2: 发送给AI
将两部分内容组合发送给大语言模型：

```
[analysis_prompt.md的内容]

---

以下是需要分析的钱包画像数据：

[wallet_profiles_latest.json的内容]
```

## 🔧 常用操作

### 查看API连通性
```bash
python run.py
# 选择 "3. API连通性测试"
```

### 管理历史文件
```bash
python tools/manage_outputs.py
```

### 查看URL提取统计
```bash
python run.py
# 选择 "2. URL提取钱包测试"
```

## ⚠️ 注意事项

1. **API限制**: 系统严格遵守4次/秒的速率限制
2. **处理时间**: 完整分析需要6-8分钟，请耐心等待
3. **文件保存**: 每次运行都会生成新的带时间戳文件，不会覆盖
4. **网络稳定**: 确保网络连接稳定，避免API调用中断

## 🆘 故障排除

### 常见问题

**Q: API调用失败**
A: 检查网络连接，系统会自动重试

**Q: 处理时间过长**
A: 正常现象，33条链 × 11地址需要较长时间

**Q: 部分链返回空数据**
A: 正常现象，不是所有地址在所有链上都有活动

**Q: 找不到输出文件**
A: 检查 `output/` 目录，使用 `*_latest.json` 文件

### 查看详细日志
```bash
tail -f mcwpe.log
```

---

**🎉 现在您已经可以开始使用多链钱包画像引擎了！**