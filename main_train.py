"""
训练入口：
1. 划分数据集（raw → train/val/test）
2. 训练模型
"""

import os
from src.dataset import split_dataset
from src.train import train

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_DIR = os.path.join(BASE_DIR, "data")

if __name__ == "__main__":
    # 1. 划分数据集 (8:1:1)
    # print("📂 划分数据集 (8:1:1)...")
    # split_dataset(raw_dir=RAW_DIR, output_dir=DATA_DIR)

    # 2. 训练
    print("\n")
    train(data_root=DATA_DIR)
