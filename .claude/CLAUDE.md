# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

基于 PyTorch 迁移学习的自行车 vs 汽车二分类图像识别系统，包含爬虫、训练、GUI 识别三个模块。

## 环境

- Conda 环境: `ai`（所有命令需先 `conda activate ai`）
- Python 3.10
- GPU: NVIDIA RTX 3060 (6GB)
- PyTorch (CUDA), torchvision, icrawler, opencv-python, tqdm, matplotlib, scikit-learn, pillow

## 常用命令

```bash
# 激活环境
conda activate ai

# 爬取训练图片（Bing + Baidu，每类 500 张）
python -m crawler.spider

# 训练模型（自动划分数据集 8:1:1 + 训练）
python main_train.py

# 启动 Tkinter 图形化识别界面
python main_gui.py
```

## 架构

```
crawler/          # 图片爬虫：icrawler 多源抓取 → PIL 校验 → MD5 去重
  spider.py       #   入口: python -m crawler.spider
  config.py       #   关键词、数量、最小尺寸配置

src/              # 核心逻辑
  config.py       #   超参数（DEVICE/BATCH_SIZE/EPOCHS/LR/EARLY_STOPPING 等）
  dataset.py      #   数据增强（训练集 RandomResizedCrop/Flip/ColorJitter/Rotation）、
                  #   数据划分（raw → train/val/test 8:1:1）、DataLoader 创建
  train.py        #   模型构建（ResNet-18 + ImageNet 预训练，冻结 backbone 仅训 layer4+FC）、
                  #   训练循环（Adam + ReduceLROnPlateau + Early Stopping）、
                  #   评估与绘图（混淆矩阵 + loss/acc 曲线）
  predict.py      #   单张图片推理，全局懒加载模型，返回 (类别名, 置信度, 概率列表)

gui/              # Tkinter GUI
  app.py          #   图片选择 → PIL 预览 → matplotlib 置信度柱状图

main_train.py     # 训练入口（划分 + 训练串联）
main_gui.py       # GUI 入口
```

### 数据流

1. `crawler/` 爬取原始图片 → `data/raw/bicycle/` 和 `data/raw/car/`
2. `src/dataset.py` 将 `data/raw/` 划分为 `data/train/`, `data/val/`, `data/test/`
3. `src/train.py` 训练 ResNet-18，保存最佳模型到 `models/best_model.pth`
4. `gui/app.py` 加载模型，用户选择图片后进行推理并展示结果

### 关键设计决策

- **迁移学习策略**: 冻结 ResNet-18 的 conv1～layer3，只微调 layer4 和全连接层（`src/train.py:45-47`）
- **全连接层**: 替换为 Dropout(0.3) + Linear(512, 2) 的二分类头
- **类别顺序**: ImageFolder 按字母序，即 `["bicycle", "car"]`
- **图片处理**: 训练时 RandomResizedCrop(224) + 多种增强；推理时 Resize(224) + 归一化，使用 ImageNet 标准均值和标准差
- **模型保存**: 按验证集准确率保存最佳模型，触发 early stopping 后恢复最佳权重
