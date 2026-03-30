#!/usr/bin/env python3
"""
数据库初始化脚本
"""
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.database import init_database
from app.services.data_processor import import_data

def main():
    print("🚀 开始初始化数据库...")
    
    # 初始化表结构
    init_database()
    
    # 导入数据
    data_path = Path(__file__).parent.parent / "data" / "招聘信息1.csv"
    if data_path.exists():
        import_data(data_path)
    else:
        print(f"⚠️ 数据文件不存在: {data_path}")
        print("请将CSV数据文件放入 data/ 目录")
    
    print("✅ 初始化完成")

if __name__ == "__main__":
    main()
