# 🚲 自行车 vs 汽车 图像分类器 🚗

基于 PyTorch 迁移学习的二分类模型，包含爬虫、训练、GUI 识别。

## 环境
- Conda 环境: `ai`
- Python 3.10
- GPU: NVIDIA RTX 3060 (6GB)

## 项目结构
```
final-project/
├── crawler/         # 爬虫模块
├── src/             # 模型训练 & 预测
├── gui/             # Tkinter 图形化界面
├── data/            # 数据目录
├── models/          # 训练好的模型
├── main_train.py    # 训练入口
├── main_gui.py      # GUI 入口
└── requirements.txt
```

## 使用流程

### 1. 爬取图片
```bash
conda activate ai
python -m crawler.spider
```

### 2. 划分数据 & 训练模型
```bash
python main_train.py
```

### 3. 启动图形化界面
```bash
python main_gui.py
```

## 数据集
- 总计 1000 张（自行车 500 / 汽车 500）
- 划分比例: 训练集 80% / 测试集 10% / 验证集 10%

## 模型
- ResNet-18 + ImageNet 预训练
- 冻结浅层，微调 layer4 + FC
- Adam 优化器，学习率 1e-4
