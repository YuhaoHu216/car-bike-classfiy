"""
数据集加载 & 数据增强 & 数据划分
"""

import os
import random
import shutil
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Dataset
from torchvision import datasets, transforms

# ImageNet 标准均值 & 标准差
MEAN = [0.485, 0.456, 0.406]
STD = [0.229, 0.224, 0.225]

# 输入尺寸
IMG_SIZE = 224


def _to_rgb(img):
    """将调色板(P)或RGBA图片安全转为RGB，消除Palette/Alpha警告"""
    if img.mode == "P":
        img = img.convert("RGBA" if "transparency" in img.info else "RGB")
    if img.mode == "RGBA":
        img = img.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")
    return img


def get_train_transform():
    """训练集数据增强"""
    return transforms.Compose(
        [
            transforms.Lambda(_to_rgb),
            transforms.RandomResizedCrop(IMG_SIZE, scale=(0.7, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.RandomRotation(15),
            transforms.ToTensor(),
            transforms.Normalize(MEAN, STD),
        ]
    )


def get_eval_transform():
    """验证集 / 测试集：仅 resize + 归一化"""
    return transforms.Compose(
        [
            transforms.Lambda(_to_rgb),
            transforms.Resize((IMG_SIZE, IMG_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(MEAN, STD),
        ]
    )


def create_dataloaders(
    data_root: str,
    batch_size: int = 32,
    num_workers: int = 0,
):
    """
    从 train / val / test 目录创建 DataLoader。
    目录结构:
        data_root/
        ├── train/bicycle/, train/car/
        ├── val/bicycle/,   val/car/
        └── test/bicycle/,  test/car/
    """
    train_dir = os.path.join(data_root, "train")
    val_dir = os.path.join(data_root, "val")
    test_dir = os.path.join(data_root, "test")

    # 数据集
    train_dataset = datasets.ImageFolder(train_dir, transform=get_train_transform())
    val_dataset = datasets.ImageFolder(val_dir, transform=get_eval_transform())
    test_dataset = datasets.ImageFolder(test_dir, transform=get_eval_transform())

    # 类别映射
    class_names = train_dataset.classes
    print(f"类别映射: {train_dataset.class_to_idx}")

    # DataLoader
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True,
    )
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True,
    )

    print(f"训练集: {len(train_dataset)} 张")
    print(f"验证集: {len(val_dataset)} 张")
    print(f"测试集: {len(test_dataset)} 张")

    return train_loader, val_loader, test_loader, class_names


def split_dataset(
    raw_dir: str = "data/raw",
    output_dir: str = "data",
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42,
):
    """
    将 raw/ 目录下的图片按比例随机划分到 train/ val/ test/。

    raw_dir/
    ├── bicycle/
    └── car/

    划分后:
    output_dir/
    ├── train/bicycle/, train/car/
    ├── val/bicycle/,   val/car/
    └── test/bicycle/,  test/car/
    """
    random.seed(seed)

    # 清除旧的划分目录
    for split in ["train", "val", "test"]:
        split_path = os.path.join(output_dir, split)
        if os.path.exists(split_path):
            shutil.rmtree(split_path)

    for cls_name in os.listdir(raw_dir):
        cls_raw_dir = os.path.join(raw_dir, cls_name)
        if not os.path.isdir(cls_raw_dir):
            continue

        # 获取该类别所有图片
        images = [
            f
            for f in os.listdir(cls_raw_dir)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp"))
        ]
        random.shuffle(images)

        n_total = len(images)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)

        train_imgs = images[:n_train]
        val_imgs = images[n_train : n_train + n_val]
        test_imgs = images[n_train + n_val :]

        # 复制文件
        for split_name, split_imgs in [
            ("train", train_imgs),
            ("val", val_imgs),
            ("test", test_imgs),
        ]:
            split_cls_dir = os.path.join(output_dir, split_name, cls_name)
            os.makedirs(split_cls_dir, exist_ok=True)
            for img in split_imgs:
                src = os.path.join(cls_raw_dir, img)
                dst = os.path.join(split_cls_dir, img)
                shutil.copy2(src, dst)

        print(
            f"  {cls_name}: "
            f"train={len(train_imgs)}, val={len(val_imgs)}, test={len(test_imgs)}"
        )

    print(f"\n数据集划分完成 → {output_dir}/")
