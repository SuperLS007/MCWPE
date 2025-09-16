#!/usr/bin/env python3
"""
Project integrity checker for MCWPE
检查项目完整性和配置状态
"""

import os
import sys
import json
from pathlib import Path


def check_file_exists(filepath, description):
    """检查文件是否存在"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (缺失)")
        return False


def check_directory_exists(dirpath, description):
    """检查目录是否存在"""
    if os.path.isdir(dirpath):
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"❌ {description}: {dirpath} (缺失)")
        return False


def check_config_file():
    """检查配置文件"""
    print("\n🔧 配置文件检查:")
    
    # 检查模板文件
    template_exists = check_file_exists("config.ini.template", "配置模板")
    
    # 检查实际配置文件
    config_exists = check_file_exists("config.ini", "配置文件")
    
    if config_exists:
        try:
            import configparser
            config = configparser.ConfigParser()
            config.read('config.ini')
            
            # 检查API密钥
            api_key = config.get('API', 'ETHERSCAN_API_KEY', fallback='')
            if api_key and api_key != 'YOUR_API_KEY_HERE':
                print("✅ API密钥已配置")
            else:
                print("⚠️  API密钥未配置 (请编辑config.ini)")
                
        except Exception as e:
            print(f"❌ 配置文件格式错误: {e}")
    
    return template_exists and config_exists


def check_core_files():
    """检查核心文件"""
    print("\n📁 核心文件检查:")
    
    core_files = [
        ("run.py", "主运行脚本"),
        ("manage_outputs.py", "输出管理脚本"),
        ("requirements.txt", "依赖列表"),
        ("src/__init__.py", "源码包初始化"),
        ("src/main.py", "主程序"),
        ("src/config.py", "配置模块"),
        ("src/url_parser.py", "URL解析模块"),
        ("src/data_aggregator.py", "数据聚合模块"),
        ("src/feature_profiler.py", "特征分析模块"),
        ("src/cache_manager.py", "缓存管理模块"),
    ]
    
    all_exist = True
    for filepath, description in core_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist


def check_documentation():
    """检查文档文件"""
    print("\n📚 文档文件检查:")
    
    doc_files = [
        ("README.md", "项目说明"),
        ("API_SETUP.md", "API设置指南"),
        ("USAGE.md", "使用说明"),
        ("SUPPORTED_CHAINS.md", "支持链列表"),
        ("QUICK_START.md", "快速开始"),
        ("INSTALL.md", "安装指南"),
        ("PROJECT_STATUS.md", "项目状态"),
        ("CHANGELOG.md", "更新日志"),
        ("LICENSE", "许可证"),
        ("SECURITY.md", "安全政策"),
        ("analysis_prompt.md", "分析指令"),
    ]
    
    all_exist = True
    for filepath, description in doc_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist


def check_directories():
    """检查目录结构"""
    print("\n📂 目录结构检查:")
    
    directories = [
        ("src", "源代码目录"),
        ("data", "数据目录"),
        ("data/cache", "缓存目录"),
        ("output", "输出目录"),
        ("tests", "测试目录"),
    ]
    
    all_exist = True
    for dirpath, description in directories:
        if not check_directory_exists(dirpath, description):
            all_exist = False
    
    return all_exist


def check_development_files():
    """检查开发相关文件"""
    print("\n🛠️  开发文件检查:")
    
    dev_files = [
        (".gitignore", "Git忽略文件"),
        ("setup.py", "安装脚本"),
        ("Dockerfile", "Docker配置"),
        ("docker-compose.yml", "Docker Compose配置"),
        ("Makefile", "Make配置"),
        (".pre-commit-config.yaml", "Pre-commit配置"),
        ("requirements-dev.txt", "开发依赖"),
    ]
    
    all_exist = True
    for filepath, description in dev_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist


def check_input_data():
    """检查输入数据"""
    print("\n📊 输入数据检查:")
    
    input_file = "data/input_urls.txt"
    if check_file_exists(input_file, "输入URL文件"):
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip()]
                print(f"✅ 输入URL数量: {len(urls)}")
                return True
        except Exception as e:
            print(f"❌ 读取输入文件失败: {e}")
            return False
    return False


def check_python_dependencies():
    """检查Python依赖"""
    print("\n🐍 Python依赖检查:")
    
    required_packages = ['requests', 'pandas', 'web3', 'numpy']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (未安装)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    return True


def generate_report():
    """生成完整性报告"""
    print("=" * 60)
    print("🔍 MCWPE 项目完整性检查报告")
    print("=" * 60)
    
    checks = [
        ("配置文件", check_config_file),
        ("核心文件", check_core_files),
        ("文档文件", check_documentation),
        ("目录结构", check_directories),
        ("开发文件", check_development_files),
        ("输入数据", check_input_data),
        ("Python依赖", check_python_dependencies),
    ]
    
    results = {}
    for name, check_func in checks:
        results[name] = check_func()
    
    print("\n" + "=" * 60)
    print("📋 检查结果汇总:")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 项目完整性检查全部通过！")
        print("项目已准备就绪，可以开始使用。")
    else:
        print("⚠️  发现问题，请根据上述检查结果进行修复。")
    print("=" * 60)
    
    return all_passed


if __name__ == "__main__":
    success = generate_report()
    sys.exit(0 if success else 1)