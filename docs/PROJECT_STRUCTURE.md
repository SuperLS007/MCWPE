# 📁 项目结构说明

## 🏗️ 目录结构

```
mcwpe_project/
├── 📁 src/                    # 核心源代码
│   ├── __init__.py           # 包初始化
│   ├── main.py              # 主程序入口
│   ├── config.py            # 配置管理
│   ├── url_parser.py        # URL解析模块
│   ├── data_aggregator.py   # 数据聚合模块
│   ├── feature_profiler.py  # 特征分析模块
│   └── cache_manager.py     # 缓存管理模块
│
├── 📁 docs/                   # 项目文档
│   ├── API_SETUP.md         # API配置指南
│   ├── INSTALL.md           # 安装指南
│   ├── QUICK_START.md       # 快速开始
│   ├── USAGE.md             # 使用说明
│   ├── SUPPORTED_CHAINS.md  # 支持的区块链
│   ├── SECURITY.md          # 安全政策
│   ├── PROJECT_STATUS.md    # 项目状态
│   ├── PROJECT_COMPLETENESS.md # 完善度报告
│   ├── PROJECT_STRUCTURE.md # 项目结构说明
│   └── analysis_prompt.md   # 分析报告指令
│
├── 📁 config/                 # 配置文件
│   └── config.ini.template  # 配置模板
│
├── 📁 tools/                  # 工具脚本
│   ├── manage_outputs.py    # 输出文件管理
│   └── check_project.py     # 项目完整性检查
│
├── 📁 scripts/                # 构建脚本
│   └── setup.py            # 安装脚本
│
├── 📁 docker/                 # 容器化配置
│   ├── Dockerfile           # Docker镜像配置
│   └── docker-compose.yml   # Docker编排配置
│
├── 📁 tests/                  # 测试文件
│   ├── __init__.py          # 测试包初始化
│   └── test_url_parser.py   # URL解析测试
│
├── 📁 data/                   # 数据目录
│   ├── input_urls.txt       # 输入URL列表
│   ├── api_call_counter.json # API调用计数
│   └── cache/               # 缓存目录
│
├── 📁 output/                 # 输出目录
│   └── .gitkeep            # 保持目录结构
│
├── 📄 run.py                  # 主运行脚本
├── 📄 README.md              # 项目主文档
├── 📄 CHANGELOG.md           # 更新日志
├── 📄 LICENSE                # 许可证
├── 📄 Makefile               # 自动化构建
├── 📄 requirements.txt       # 生产依赖
├── 📄 requirements-dev.txt   # 开发依赖
├── 📄 .gitignore            # Git忽略文件
├── 📄 .pre-commit-config.yaml # 代码质量检查
└── 📄 config.ini            # 实际配置文件 (用户创建)
```

## 📋 目录功能说明

### 🔧 **核心代码** (`src/`)
- 包含所有核心业务逻辑
- 模块化设计，职责分离
- 统一的包管理和导入

### 📚 **文档** (`docs/`)
- 所有项目文档集中管理
- 包含安装、使用、配置等完整指南
- 便于维护和查找

### ⚙️ **配置** (`config/`)
- 配置文件模板和示例
- 安全的配置管理
- 环境相关配置

### 🛠️ **工具** (`tools/`)
- 项目维护和管理工具
- 输出文件管理
- 项目健康检查

### 📦 **构建** (`scripts/`)
- 安装和部署脚本
- 打包和发布工具
- 自动化脚本

### 🐳 **容器化** (`docker/`)
- Docker相关配置
- 容器编排文件
- 部署配置

### 🧪 **测试** (`tests/`)
- 单元测试和集成测试
- 测试工具和框架
- 测试数据和配置

### 📊 **数据** (`data/`)
- 输入数据和配置
- 缓存文件
- 临时数据存储

### 📤 **输出** (`output/`)
- 分析结果输出
- 报告和日志文件
- 生成的数据文件

## 🚀 **使用指南**

### 快速开始
```bash
# 1. 配置
cp config/config.ini.template config.ini

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行
python run.py
```

### 开发模式
```bash
# 1. 安装开发依赖
pip install -r requirements-dev.txt

# 2. 运行测试
python -m pytest tests/

# 3. 代码检查
make lint
```

### 容器化部署
```bash
# 使用Docker Compose
cd docker/
docker-compose up --build
```

## 📈 **项目优势**

1. **清晰的结构**: 按功能分类，易于理解和维护
2. **模块化设计**: 代码职责分离，便于扩展
3. **完整的文档**: 涵盖所有使用场景
4. **标准化工具**: 统一的开发和部署流程
5. **安全配置**: 配置文件模板化管理

---

*此结构遵循Python项目最佳实践，适合团队协作和长期维护。*