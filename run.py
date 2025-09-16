#!/usr/bin/env python3
"""
多链钱包画像引擎 - 主运行脚本
"""

import os
import sys
import subprocess
import requests
import time
import re

def setup_environment():
    """设置环境"""
    # 切换到项目目录
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # 添加src目录到Python路径
    src_path = os.path.join(project_dir, 'src')
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
    return project_dir

def test_environment():
    """测试环境配置"""
    print("\n🔧 环境配置测试")
    print("-" * 40)
    
    # 检查Python版本
    python_version = sys.version_info
    print(f"Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    if python_version < (3, 8):
        print("❌ Python版本过低，需要3.8+")
        return False
    else:
        print("✅ Python版本符合要求")
    
    # 检查必要文件
    required_files = ['config.ini', 'data/input_urls.txt', 'src/main.py']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print("❌ 缺少必要文件:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    else:
        print("✅ 所有必要文件存在")
    
    # 检查依赖库
    try:
        import requests
        import pandas
        print("✅ 依赖库检查通过")
    except ImportError as e:
        print(f"❌ 缺少依赖库: {e}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    # 检查配置文件
    try:
        from config import Config
        config = Config('config.ini')
        config.validate_config()
        print("✅ 配置文件验证通过")
        return True
    except Exception as e:
        print(f"❌ 配置文件错误: {e}")
        return False

def test_url_extraction():
    """测试URL提取和钱包地址解析"""
    print("\n🔍 URL提取测试")
    print("-" * 40)
    
    try:
        from url_parser import URLParser
        
        parser = URLParser()
        addresses, stats = parser.extract_addresses_from_urls('data/input_urls.txt')
        
        print(f"📄 总输入行数: {stats['total_lines']}")
        print(f"🔗 有效URL数: {stats['total_urls']}")
        print(f"✅ 包含地址的URL: {stats['urls_with_addresses']}")
        print(f"❌ 不包含地址的URL: {stats['urls_without_addresses']}")
        print(f"🔍 检测到地址总数(含重复): {stats['total_addresses_found']}")
        print(f"🎯 去重后唯一地址数: {stats['unique_addresses']}")
        print(f"🔄 重复地址数量: {stats['duplicate_addresses']}")
        
        if addresses:
            print(f"\n📋 提取到的地址列表:")
            for i, addr in enumerate(addresses[:5], 1):  # 只显示前5个
                print(f"  {i}. {addr}")
            if len(addresses) > 5:
                print(f"  ... 还有 {len(addresses) - 5} 个地址")
        
        return True, addresses
        
    except Exception as e:
        print(f"❌ URL提取测试失败: {e}")
        return False, []

def test_api_connectivity():
    """测试各家API连通性"""
    print("\n🌐 API连通性测试")
    print("-" * 40)
    
    try:
        from config import Config
        
        config = Config('config.ini')
        supported_chains = config.get_supported_chains()
        
        # 测试地址 (Vitalik的地址)
        test_address = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
        
        results = {}
        
        for chain, chain_config in supported_chains.items():
            print(f"\n测试 {chain}...")
            
            try:
                endpoint = chain_config['endpoint']
                api_key = config.get_api_key(chain)
                
                # 测试1: 余额查询
                params = {
                    'module': 'account',
                    'action': 'balance',
                    'address': test_address,
                    'tag': 'latest',
                    'apikey': api_key
                }
                
                # V2 API需要添加chainid参数
                if chain_config.get('use_v2', False):
                    params['chainid'] = chain_config['chainid']
                
                response = requests.get(endpoint, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if data.get('status') == '1':
                    print(f"  ✅ {chain} 余额查询成功")
                    
                    # 测试2: 交易历史查询
                    params2 = {
                        'module': 'account',
                        'action': 'txlist',
                        'address': test_address,
                        'startblock': 0,
                        'endblock': 99999999,
                        'page': 1,
                        'offset': 10,
                        'sort': 'asc',
                        'apikey': api_key
                    }
                    
                    # V2 API需要添加chainid参数
                    if chain_config.get('use_v2', False):
                        params2['chainid'] = chain_config['chainid']
                    
                    response2 = requests.get(endpoint, params=params2, timeout=10)
                    data2 = response2.json()
                    
                    if data2.get('status') == '1':
                        print(f"  ✅ {chain} 交易查询成功")
                        results[chain] = True
                    else:
                        print(f"  ⚠️  {chain} 交易查询失败: {data2.get('message', 'Unknown')}")
                        print(f"      详细信息: {data2}")
                        results[chain] = False
                        
                else:
                    print(f"  ❌ {chain} 余额查询失败: {data.get('message', 'Unknown error')}")
                    print(f"      详细信息: {data}")
                    results[chain] = False
                
                # 遵守速率限制
                time.sleep(0.8)
                
            except Exception as e:
                print(f"  ❌ {chain} 连接失败: {e}")
                results[chain] = False
        
        # 显示结果汇总
        successful = sum(results.values())
        total = len(results)
        
        print(f"\n📊 API连通性汇总: {successful}/{total} 成功")
        
        for chain, success in results.items():
            status = "✅ 正常" if success else "❌ 异常"
            print(f"  {chain:12}: {status}")
        
        if successful >= 2:  # 至少2个API工作就可以继续
            print("✅ 足够的API可用，可以继续分析")
            return True
        else:
            print("❌ 可用API太少，请检查配置")
            return False
            
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False

def debug_single_address():
    """调试单个地址的API调用"""
    print("\n🔍 单地址API调试")
    print("-" * 40)
    
    try:
        from config import Config
        from data_aggregator import TransactionFetcher
        
        # 获取测试地址
        test_address = input("请输入要测试的地址 (回车使用默认): ").strip()
        if not test_address:
            test_address = "0x60f80121c31a0d46b5279700f9df786054aa5ee5"  # 从日志中的第一个地址
        
        print(f"测试地址: {test_address}")
        
        config = Config('config.ini')
        fetcher = TransactionFetcher(config)
        
        # 测试单个链
        chain = input("请输入要测试的链 (ethereum/polygon/bsc/arbitrum/optimism/avalanche): ").strip()
        if chain not in config.get_supported_chains():
            print("❌ 无效的链名称")
            return
        
        print(f"\n开始测试 {chain} 链...")
        
        # 获取该链的数据
        chain_data = fetcher._fetch_chain_data(test_address, chain)
        
        print(f"\n📊 {chain} 链结果:")
        for tx_type, df in chain_data.items():
            print(f"  {tx_type}: {len(df)} 条记录")
            if not df.empty:
                print(f"    示例数据: {df.columns.tolist()}")
        
        # 检查是否有数据
        has_data = fetcher._has_transactions(chain_data)
        print(f"\n结果: {'✅ 有交易数据' if has_data else '❌ 无交易数据'}")
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()

def run_wallet_analysis():
    """运行钱包画像分析"""
    print("\n💰 多链钱包画像分析")
    print("-" * 40)
    print("⚠️  注意: 这将消耗API调用额度")
    
    confirm = input("\n确认开始分析? (y/N): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return
    
    try:
        # 设置Python路径并运行主程序
        env = os.environ.copy()
        env['PYTHONPATH'] = os.path.join(os.getcwd(), 'src')
        
        result = subprocess.run([
            sys.executable, 
            os.path.join('src', 'main.py')
        ], env=env, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("\n" + "="*60)
            print("✅ 分析完成!")
            print("📁 结果文件已保存 (带时间戳，防覆盖):")
            print("   - output/wallet_profiles_YYYYMMDD_HHMMSS.json")
            print("   - output/wallet_summary_YYYYMMDD_HHMMSS.csv")
            print("📎 最新版本链接:")
            print("   - output/wallet_profiles_latest.json")
            print("   - output/wallet_summary_latest.csv")
            print("📝 日志文件: mcwpe.log")
            print("\n📋 下一步:")
            print("   1. 复制 analysis_prompt.md 的内容")
            print("   2. 复制最新的 wallet_profiles_*.json 的内容")
            print("   3. 将两者发送给大语言模型生成报告")
            print("="*60)
        else:
            print("❌ 分析失败，请查看日志文件 mcwpe.log")
            
    except Exception as e:
        print(f"❌ 运行失败: {e}")

def main():
    """主函数"""
    print("="*60)
    print("多链钱包画像引擎 (MCWPE)")
    print("="*60)
    
    # 设置环境
    project_dir = setup_environment()
    print(f"工作目录: {project_dir}")
    
    while True:
        print("\n请选择操作:")
        print("1. 环境配置测试")
        print("2. URL提取钱包测试")
        print("3. API连通性测试")
        print("4. 单地址API调试")
        print("5. 运行钱包画像分析")
        print("6. 退出")
        
        choice = input("\n请输入选择 (1-6): ").strip()
        
        if choice == '1':
            test_environment()
        elif choice == '2':
            test_url_extraction()
        elif choice == '3':
            test_api_connectivity()
        elif choice == '4':
            debug_single_address()
        elif choice == '5':
            run_wallet_analysis()
        elif choice == '6':
            print("再见!")
            break
        else:
            print("❌ 无效选择，请输入1-6")

if __name__ == "__main__":
    main()