"""
模型训练入口脚本
运行所有模型训练
"""

import sys
import os

# 添加backend到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.training.train_xgboost import main as train_xgboost
from app.training.train_prophet import main as train_prophet

def main():
    """运行所有模型训练"""
    print("=" * 60)
    print("🚀 IT岗位招聘数据分析平台 - 模型训练")
    print("=" * 60)
    
    # 1. 训练XGBoost薪资预测模型
    print("\n📊 步骤 1/2: 训练 XGBoost 薪资预测模型")
    print("-" * 60)
    try:
        train_xgboost()
        print("✅ XGBoost模型训练完成")
    except Exception as e:
        print(f"❌ XGBoost模型训练失败: {e}")
    
    # 2. 训练Prophet趋势预测模型
    print("\n📈 步骤 2/2: 训练 Prophet 趋势预测模型")
    print("-" * 60)
    try:
        train_prophet()
        print("✅ Prophet模型训练完成")
    except Exception as e:
        print(f"❌ Prophet模型训练失败: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 所有模型训练完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
