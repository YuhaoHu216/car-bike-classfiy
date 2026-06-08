"""
模型与训练超参数配置
"""

import torch

# --- 设备 ---
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# --- 数据 ---
DATA_ROOT = "data"  # 包含 train/ val/ test/ 的根目录
NUM_CLASSES = 2
IMG_SIZE = 224

# --- 训练超参数 ---
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 1e-4
WEIGHT_DECAY = 1e-4
EARLY_STOPPING_PATIENCE = 7  # 验证集准确率不提升多少轮后停止

# --- 模型保存 ---
MODEL_SAVE_PATH = "models/best_model.pth"
