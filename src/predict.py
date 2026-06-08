"""
单张图片预测函数
"""

import torch
import torch.nn.functional as F
from PIL import Image

from src.config import DEVICE, NUM_CLASSES, MODEL_SAVE_PATH
from src.dataset import get_eval_transform
from src.train import build_model

# 全局模型实例（只加载一次）
_model = None
_class_names = ["bicycle", "car"]  # 按 ImageFolder 字母序


def load_model(model_path: str = MODEL_SAVE_PATH):
    """加载训练好的模型"""
    global _model
    _model = build_model(num_classes=NUM_CLASSES)
    _model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    _model.eval()
    print(f"✅ 模型已加载: {model_path}")
    return _model


def predict(image: Image.Image) -> tuple[str, float, list[float]]:
    """
    对一张 PIL Image 进行预测。

    返回:
        (预测类别名, 置信度, [两个类别的概率列表])
    """
    global _model
    if _model is None:
        _model = load_model()

    transform = get_eval_transform()
    img_tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        outputs = _model(img_tensor)
        probs = F.softmax(outputs, dim=1).squeeze().cpu().numpy()

    pred_idx = int(probs.argmax())
    class_name = _class_names[pred_idx]
    confidence = float(probs[pred_idx])

    return class_name, confidence, probs.tolist()
