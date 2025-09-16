# 使用说明

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行分析
```bash
python run.py
```

### 3. 获取结果
- `output/wallet_profiles_YYYYMMDD_HHMMSS.json` - **带时间戳的完整画像文件**
- `output/wallet_summary_YYYYMMDD_HHMMSS.csv` - 带时间戳的摘要表格
- `output/wallet_profiles_latest.json` - **最新版本链接**
- `output/wallet_summary_latest.csv` - 最新摘要链接

## 📊 生成分析报告

### 发送给大语言模型的内容：

1. **复制 `analysis_prompt.md` 的全部内容**
2. **复制最新的 `wallet_profiles_*.json` 的全部内容**
3. **将两者组合发送**

格式如下：
```
[analysis_prompt.md的完整内容]

---

以下是需要分析的钱包画像数据：

[最新wallet_profiles文件的完整内容]
```

## 📈 当前输入统计

- **总URL数**: 36个
- **包含地址的URL**: 29个  
- **唯一钱包地址**: 11个
- **支持区块链**: 33条主网
- **预估API调用**: 1,452次 (11地址 × 33链 × 4类型)
- **预估处理时间**: 6-8分钟 (严格遵守4次/秒限制)

## ⚠️ 注意事项

1. **API限制**: 严格遵守4次/秒速率限制，确保稳定性
2. **缓存**: 不要删除 `data/cache/` 目录，提高重复运行效率
3. **文件管理**: 每次运行生成带时间戳的新文件，防止覆盖
4. **日志**: 查看 `mcwpe.log` 了解详细处理状态
5. **网络**: 确保网络连接稳定，处理时间较长

## 🗂️ 文件管理

- **防覆盖**: 每次运行生成新的时间戳文件
- **历史保留**: 所有历史分析结果都会保留
- **管理工具**: 运行 `python manage_outputs.py` 管理历史文件
- **最新链接**: 使用 `*_latest.*` 文件获取最新结果

## 🔧 如果出现问题

1. 检查网络连接
2. 查看 `mcwpe.log` 日志文件
3. 确认API密钥配置正确
4. 重新运行 `python run.py`