"""
模型训练脚本：迁移学习 ResNet-18 + GPU 训练
"""

import os
import copy
import time

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torchvision import models
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
import matplotlib.pyplot as plt
import matplotlib

# 配置中文字体，消除 Glyph missing 警告
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False  # 避免负号显示为方块

import numpy as np
from tqdm import tqdm

from src.config import (
    DEVICE,
    NUM_CLASSES,
    EPOCHS,
    LEARNING_RATE,
    WEIGHT_DECAY,
    EARLY_STOPPING_PATIENCE,
    MODEL_SAVE_PATH,
)
from src.dataset import create_dataloaders


def build_model(num_classes: int = NUM_CLASSES) -> nn.Module:
    """
    构建 ResNet-18 迁移学习模型。
    冻结 backbone，只训练最后的全连接层 + layer4。
    """
    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

    # 冻结浅层，只微调 layer4 和 fc
    for name, param in model.named_parameters():
        if "layer4" not in name and "fc" not in name:
            param.requires_grad = False

    # 替换最后一层为二分类
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, num_classes),
    )

    return model.to(DEVICE)


def train_one_epoch(
    model: nn.Module,
    loader,
    criterion,
    optimizer,
) -> tuple[float, float]:
    """训练一个 epoch，返回 (avg_loss, accuracy)"""
    model.train()
    running_loss = 0.0
    all_preds, all_labels = [], []

    for images, labels in tqdm(loader, desc="Training", leave=False):
        images, labels = images.to(DEVICE), labels.to(DEVICE)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item() * images.size(0)
        _, preds = torch.max(outputs, 1)
        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())

    epoch_loss = running_loss / len(loader.dataset)
    epoch_acc = accuracy_score(all_labels, all_preds)
    return epoch_loss, epoch_acc


@torch.no_grad()
def evaluate(model: nn.Module, loader, criterion) -> tuple[float, float]:
    """评估模型，返回 (avg_loss, accuracy)"""
    model.eval()
    running_loss = 0.0
    all_preds, all_labels = [], []

    for images, labels in tqdm(loader, desc="Evaluating", leave=False):
        images, labels = images.to(DEVICE), labels.to(DEVICE)

        outputs = model(images)
        loss = criterion(outputs, labels)

        running_loss += loss.item() * images.size(0)
        _, preds = torch.max(outputs, 1)
        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())

    epoch_loss = running_loss / len(loader.dataset)
    epoch_acc = accuracy_score(all_labels, all_preds)
    return epoch_loss, epoch_acc


@torch.no_grad()
def final_evaluate(model: nn.Module, loader) -> dict:
    """
    最终评估：返回 accuracy, precision, recall, f1, 混淆矩阵, 预测值
    """
    model.eval()
    all_preds, all_labels = [], []
    all_probs = []

    for images, labels in loader:
        images = images.to(DEVICE)
        outputs = model(images)
        probs = torch.softmax(outputs, dim=1)
        _, preds = torch.max(outputs, 1)

        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.numpy())
        all_probs.extend(probs.cpu().numpy())

    cm = confusion_matrix(all_labels, all_preds)
    return {
        "accuracy": accuracy_score(all_labels, all_preds),
        "precision": precision_score(all_labels, all_preds, average="macro"),
        "recall": recall_score(all_labels, all_preds, average="macro"),
        "f1": f1_score(all_labels, all_preds, average="macro"),
        "confusion_matrix": cm,
        "preds": all_preds,
        "labels": all_labels,
        "probs": all_probs,
    }


def plot_curves(history: dict, save_path: str = "models/training_curves.png"):
    """绘制 loss / accuracy 曲线"""
    epochs = range(1, len(history["train_loss"]) + 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Loss 曲线
    ax1.plot(epochs, history["train_loss"], "b-", label="Train Loss")
    ax1.plot(epochs, history["val_loss"], "r-", label="Val Loss")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Loss")
    ax1.set_title("Training & Validation Loss")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Accuracy 曲线
    ax2.plot(epochs, history["train_acc"], "b-", label="Train Acc")
    ax2.plot(epochs, history["val_acc"], "r-", label="Val Acc")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Accuracy")
    ax2.set_title("Training & Validation Accuracy")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"📈 训练曲线已保存: {save_path}")


def plot_confusion_matrix(cm, class_names: list, save_path: str = "models/confusion_matrix.png"):
    """绘制测试集混淆矩阵"""
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)

    ax.set(
        xticks=np.arange(cm.shape[1]),
        yticks=np.arange(cm.shape[0]),
        xticklabels=class_names,
        yticklabels=class_names,
        ylabel="真实标签",
        xlabel="预测标签",
        title="测试集混淆矩阵",
    )

    # 在每个格子中标注数值
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j, i, str(cm[i, j]),
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black",
                fontsize=14,
            )

    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"📊 混淆矩阵已保存: {save_path}")


def train(data_root: str = "data"):
    """完整的训练流程"""
    print(f"🔧 设备: {DEVICE}")
    print(f"📦 模型: ResNet-18 (迁移学习)\n")

    # 1. 加载数据
    train_loader, val_loader, test_loader, class_names = create_dataloaders(data_root)

    # 2. 构建模型
    model = build_model()
    print(f"模型参数量: {sum(p.numel() for p in model.parameters()):,}")
    print(f"可训练参数量: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}\n")

    # 3. 损失函数 & 优化器 & 学习率调度
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
    )
    scheduler = ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=3, verbose=True
    )

    # 4. 训练循环
    history = {
        "train_loss": [],
        "train_acc": [],
        "val_loss": [],
        "val_acc": [],
    }
    best_val_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    patience_counter = 0

    print("=" * 60)
    print("🚀 开始训练")
    print("=" * 60)

    for epoch in range(1, EPOCHS + 1):
        start_time = time.time()

        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer)
        val_loss, val_acc = evaluate(model, val_loader, criterion)

        # 学习率调度
        scheduler.step(val_loss)

        # 记录
        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        elapsed = time.time() - start_time
        print(
            f"Epoch {epoch:2d}/{EPOCHS} | "
            f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f} | "
            f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.4f} | "
            f"⏱ {elapsed:.1f}s"
        )

        # 保存最佳模型
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            patience_counter = 0
            print(f"  ✅ 新的最佳模型! Val Acc = {val_acc:.4f}")
        else:
            patience_counter += 1

        # Early stopping
        if patience_counter >= EARLY_STOPPING_PATIENCE:
            print(f"\n⏹ Early stopping at epoch {epoch} (patience={EARLY_STOPPING_PATIENCE})")
            break

    # 5. 加载最佳模型
    model.load_state_dict(best_model_wts)
    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
    torch.save(model.state_dict(), MODEL_SAVE_PATH)
    print(f"\n💾 最佳模型已保存: {MODEL_SAVE_PATH} (Val Acc: {best_val_acc:.4f})")

    # 6. 测试集最终评估
    print("\n" + "=" * 60)
    print("📊 测试集最终评估")
    print("=" * 60)
    results = final_evaluate(model, test_loader)
    print(f"  Accuracy : {results['accuracy']:.4f}")
    print(f"  Precision: {results['precision']:.4f}")
    print(f"  Recall   : {results['recall']:.4f}")
    print(f"  F1 Score : {results['f1']:.4f}")
    print(f"  混淆矩阵:\n{results['confusion_matrix']}")

    # 7. 绘图
    plot_curves(history)
    plot_confusion_matrix(results["confusion_matrix"], class_names)

    return model, history, results
