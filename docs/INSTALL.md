# 📦 安装指南

## 🔧 系统要求

### 最低要求
- **Python**: 3.8 或更高版本
- **内存**: 512MB RAM
- **存储**: 100MB 可用空间
- **网络**: 稳定的互联网连接

### 推荐配置
- **Python**: 3.10+
- **内存**: 2GB RAM
- **存储**: 1GB 可用空间 (用于缓存)
- **网络**: 高速稳定连接

## 🚀 快速安装

### 方法1: 直接运行 (推荐)
```bash
# 1. 克隆或下载项目
git clone https://github.com/mcwpe/mcwpe.git
cd mcwpe

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置API密钥
cp config/config.ini.template config.ini
# 编辑 config.ini，将 YOUR_API_KEY_HERE 替换为您的实际Etherscan API密钥

# 4. 运行
python run.py
```

### 方法2: 使用setup.py安装
```bash
# 1. 安装包
python setup.py install

# 2. 配置
cp config/config.ini.template config.ini
# 编辑配置文件

# 3. 运行
mcwpe
```

### 方法3: 开发模式安装
```bash
# 1. 克隆项目
git clone https://github.com/mcwpe/mcwpe.git
cd mcwpe

# 2. 创建虚拟环境 (推荐)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\\Scripts\\activate  # Windows

# 3. 安装开发依赖
pip install -e .
pip install -r requirements-dev.txt  # 如果有开发依赖

# 4. 配置和运行
cp config.ini.template config.ini
python run.py
```

## 🔑 API密钥配置

### 获取Etherscan API密钥
1. 访问 [Etherscan.io](https://etherscan.io/)
2. 注册账户并登录
3. 进入 [API Keys](https://etherscan.io/apis) 页面
4. 创建新的API密钥
5. 复制密钥到 `config.ini` 文件

### 配置文件设置
```ini
[API]
# 将 YOUR_API_KEY_HERE 替换为您的实际API密钥
ETHERSCAN_API_KEY = YOUR_API_KEY_HERE

[SETTINGS]
REQUEST_DELAY_SECONDS = 0.25
CACHE_ENABLED = True
MAX_RETRIES = 3
TIMEOUT_SECONDS = 60
MAX_DAILY_CALLS = 95000

[OUTPUT]
JSON_INDENT = 4
INCLUDE_SUMMARY = True
```

## 🐍 Python版本兼容性

| Python版本 | 支持状态 | 测试状态 |
|------------|----------|----------|
| 3.8        | ✅ 支持  | ✅ 测试  |
| 3.9        | ✅ 支持  | ✅ 测试  |
| 3.10       | ✅ 支持  | ✅ 测试  |
| 3.11       | ✅ 支持  | ✅ 测试  |
| 3.12       | ✅ 支持  | ⚠️ 部分测试 |

## 📦 依赖包说明

### 核心依赖
- `requests>=2.31.0` - HTTP请求库
- `pandas>=2.0.0` - 数据处理
- `web3>=6.0.0` - 以太坊工具
- `numpy>=1.24.0` - 数值计算

### 可选依赖
- `pytest` - 单元测试 (开发用)
- `black` - 代码格式化 (开发用)
- `flake8` - 代码检查 (开发用)

## 🔧 故障排除

### 常见问题

#### 1. Python版本问题
```bash
# 检查Python版本
python --version

# 如果版本过低，请升级Python
# 或使用pyenv管理多个Python版本
```

#### 2. 依赖安装失败
```bash
# 升级pip
pip install --upgrade pip

# 使用国内镜像 (中国用户)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 3. 权限问题
```bash
# Linux/Mac 使用用户安装
pip install --user -r requirements.txt

# 或使用虚拟环境
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 4. 网络连接问题
```bash
# 测试网络连接
ping api.etherscan.io

# 检查防火墙设置
# 考虑使用代理或VPN
```

#### 5. API密钥问题
- 确认密钥正确复制到config.ini
- 检查密钥是否有效 (访问Etherscan账户)
- 确认没有超出API调用限制

### 日志调试
```bash
# 查看详细日志
tail -f mcwpe.log

# 或在代码中启用调试模式
# 编辑 src/config.py，设置 DEBUG = True
```

## 🐳 Docker安装 (可选)

### 使用Docker运行
```bash
# 构建镜像
docker build -t mcwpe .

# 运行容器
docker run -it --rm \
  -v $(pwd)/config.ini:/app/config.ini \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/output:/app/output \
  mcwpe
```

### Docker Compose
```yaml
version: '3.8'
services:
  mcwpe:
    build: .
    volumes:
      - ./config.ini:/app/config.ini
      - ./data:/app/data
      - ./output:/app/output
    environment:
      - ETHERSCAN_API_KEY=${ETHERSCAN_API_KEY}
```

## ✅ 安装验证

### 运行测试
```bash
# 1. API连通性测试
python run.py
# 选择 "3. API连通性测试"

# 2. URL解析测试
python run.py
# 选择 "2. URL提取钱包测试"

# 3. 完整功能测试
python run.py
# 选择 "5. 运行钱包画像分析"
```

### 预期结果
- ✅ 所有33条链显示连接正常
- ✅ 成功解析输入URL中的钱包地址
- ✅ 生成完整的钱包画像文件

## 📞 获得帮助

如果安装过程中遇到问题：

1. 查看 [故障排除](#-故障排除) 部分
2. 检查 [GitHub Issues](https://github.com/mcwpe/mcwpe/issues)
3. 提交新的Issue描述问题
4. 联系技术支持: support@mcwpe.dev

---

**安装成功后，请查看 [QUICK_START.md](QUICK_START.md) 开始使用！** 🚀