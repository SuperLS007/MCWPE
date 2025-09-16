#!/usr/bin/env python3
"""
输出文件管理工具
用于查看、清理和管理历史输出文件
"""

import os
import glob
from datetime import datetime
import json

def list_output_files():
    """列出所有输出文件"""
    print("📁 输出文件管理")
    print("="*50)
    
    output_dir = 'output'
    if not os.path.exists(output_dir):
        print("❌ 输出目录不存在")
        return
    
    # 查找所有JSON文件
    json_files = glob.glob(os.path.join(output_dir, 'wallet_profiles_*.json'))
    csv_files = glob.glob(os.path.join(output_dir, 'wallet_summary_*.csv'))
    
    print(f"\n📊 JSON画像文件 ({len(json_files)}个):")
    for file in sorted(json_files, reverse=True):
        file_size = os.path.getsize(file)
        file_time = datetime.fromtimestamp(os.path.getmtime(file))
        print(f"  {os.path.basename(file)} ({file_size:,} bytes, {file_time.strftime('%Y-%m-%d %H:%M:%S')})")
    
    print(f"\n📈 CSV摘要文件 ({len(csv_files)}个):")
    for file in sorted(csv_files, reverse=True):
        file_size = os.path.getsize(file)
        file_time = datetime.fromtimestamp(os.path.getmtime(file))
        print(f"  {os.path.basename(file)} ({file_size:,} bytes, {file_time.strftime('%Y-%m-%d %H:%M:%S')})")

def show_latest_summary():
    """显示最新文件的摘要信息"""
    latest_json = 'output/wallet_profiles_latest.json'
    
    if not os.path.exists(latest_json):
        print("❌ 没有找到最新的画像文件")
        return
    
    try:
        with open(latest_json, 'r', encoding='utf-8') as f:
            profiles = json.load(f)
        
        print(f"\n📋 最新分析摘要:")
        print(f"  分析时间: {datetime.fromtimestamp(os.path.getmtime(latest_json)).strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  钱包数量: {len(profiles)}")
        
        if profiles:
            # 统计活跃链
            all_chains = set()
            for profile in profiles:
                all_chains.update(profile.get('active_chains', []))
            
            print(f"  发现活跃链: {len(all_chains)}条")
            print(f"  链列表: {', '.join(sorted(all_chains)[:10])}{'...' if len(all_chains) > 10 else ''}")
            
            # 统计交易
            total_transactions = sum(p.get('total_transactions', 0) for p in profiles)
            print(f"  总交易数: {total_transactions:,}")
            
            # NFT统计
            nft_active = len([p for p in profiles if p.get('total_nfts_acquired', 0) > 0])
            print(f"  有NFT活动: {nft_active}个地址")
    
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")

def clean_old_files():
    """清理旧文件"""
    print("\n🧹 文件清理选项:")
    print("1. 保留最近3个文件")
    print("2. 保留最近7个文件")
    print("3. 保留最近30个文件")
    print("4. 取消")
    
    choice = input("\n请选择 (1-4): ").strip()
    
    keep_counts = {'1': 3, '2': 7, '3': 30}
    
    if choice not in keep_counts:
        print("已取消")
        return
    
    keep_count = keep_counts[choice]
    
    # 清理JSON文件
    json_files = sorted(glob.glob('output/wallet_profiles_[0-9]*.json'), reverse=True)
    csv_files = sorted(glob.glob('output/wallet_summary_[0-9]*.csv'), reverse=True)
    
    deleted_count = 0
    
    # 删除多余的JSON文件
    for file in json_files[keep_count:]:
        try:
            os.remove(file)
            print(f"🗑️  删除: {os.path.basename(file)}")
            deleted_count += 1
        except Exception as e:
            print(f"❌ 删除失败 {file}: {e}")
    
    # 删除多余的CSV文件
    for file in csv_files[keep_count:]:
        try:
            os.remove(file)
            print(f"🗑️  删除: {os.path.basename(file)}")
            deleted_count += 1
        except Exception as e:
            print(f"❌ 删除失败 {file}: {e}")
    
    print(f"\n✅ 清理完成，删除了 {deleted_count} 个文件")

def main():
    """主函数"""
    while True:
        print("\n" + "="*50)
        print("输出文件管理工具")
        print("="*50)
        print("1. 查看所有输出文件")
        print("2. 显示最新分析摘要")
        print("3. 清理旧文件")
        print("4. 退出")
        
        choice = input("\n请选择 (1-4): ").strip()
        
        if choice == '1':
            list_output_files()
        elif choice == '2':
            show_latest_summary()
        elif choice == '3':
            clean_old_files()
        elif choice == '4':
            print("再见!")
            break
        else:
            print("❌ 无效选择")

if __name__ == "__main__":
    main()