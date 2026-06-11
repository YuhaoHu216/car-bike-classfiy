"""
生成课程设计报告 docx 文档
基于模板填充所有内容
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from copy import deepcopy

TEMPLATE = r"D:\HYH\Desktop\课业\大三下\人工智能导论\final-project\人工智能导论课程设计报告模板.docx"
OUTPUT = r"D:\HYH\Desktop\课业\大三下\人工智能导论\final-project\人工智能导论课程设计报告.docx"

# ========== 内容定义 ==========

content_1 = """项目名称：基于迁移学习的自行车与汽车图像分类系统

源代码名称：____________________
源代码地址：____________________"""

content_2 = """随着人工智能技术的飞速发展，图像识别已成为计算机视觉领域最活跃的研究方向之一。深度学习，尤其是卷积神经网络（Convolutional Neural Network, CNN）的突破性进展，使得图像分类任务在准确率和效率上都取得了前所未有的提升。从早期的 LeNet、AlexNet 到后来的 VGG、GoogLeNet 和 ResNet，深度学习模型在 ImageNet 等大规模图像识别竞赛中不断刷新纪录，并逐步从学术研究走向工业落地。

在智能交通系统领域，图像分类技术发挥着日益重要的作用。自动驾驶汽车需要实时识别道路上的各类交通参与者，包括汽车、自行车、行人等，才能做出正确的行驶决策；城市交通管理部门利用监控摄像头自动检测违规占用非机动车道的机动车，或者统计不同交通方式的流量以优化道路规划；共享单车企业则借助图像识别技术实现车辆的自动管理与调度。自行车和汽车作为城市道路中最常见的两种交通工具，二者的准确区分是上述应用的基础性任务。

然而，自行车和汽车在外观上存在较大的类内差异和复杂的类间相似性——不同品牌、颜色、角度的自行车形态各异，而某些角度的自行车可能与摩托车甚至小型汽车轮廓相近。传统的图像识别方法依赖人工设计的特征（如 HOG、SIFT 等），不仅特征工程工作量巨大，而且泛化能力有限。基于深度学习的迁移学习方法，通过在大型数据集上预训练的模型来提取通用的视觉特征，再针对特定任务进行微调，有效解决了小规模数据集上训练深度模型的难题。本项目正是基于这一思路，利用在 ImageNet 上预训练的 ResNet-18 模型，构建了一个自行车与汽车的二分类图像识别系统。"""

content_3 = """当前，图像分类技术已经发展到一个相对成熟的阶段，主要的实现路径可分为三大类。

第一类是传统机器学习方法。这类方法依赖人工设计特征提取器，如 HOG（方向梯度直方图）、SIFT（尺度不变特征变换）和 LBP（局部二值模式），再结合 SVM（支持向量机）或随机森林等分类器完成识别任务。这些方法在特定场景下表现良好，但特征工程耗时费力，且对光照、角度、遮挡等因素敏感，泛化能力不足。

第二类是从头训练的深度学习方法。通过搭建自定义的 CNN 网络，在目标任务的数据集上从零开始训练。这种方法的优势在于网络结构可以针对具体任务灵活设计，但缺点同样明显——需要海量的标注数据和大量的计算资源。对于自行车 vs 汽车二分类这类任务，获取数万甚至数十万张高质量标注图片成本高昂，从头训练一个深度网络既不经济也不现实。

第三类是迁移学习方法，也是目前解决中小规模图像分类问题的主流方案。其核心思想是将在大规模通用数据集（如 ImageNet，包含 1400 余万张图片、2 万余类别）上预训练好的模型作为特征提取基础，再在目标任务的数据集上进行微调（Fine-tuning）。这种方法充分利用了预训练模型已经学到的通用视觉特征（如边缘、纹理、形状等底层特征），使得即使是较小的目标数据集也能训练出高精度的分类器。ResNet 系列、EfficientNet 系列和 Vision Transformer（ViT）等预训练模型均在此范式下被广泛应用。

本项目的自行车 vs 汽车识别任务属于典型的细粒度二分类场景。二者的外观特征在高层语义上差异明显——自行车有独特的车架结构和车轮辐条，汽车则有完整的车身和车窗——这使得迁移学习方法非常适合。通过选取在 ImageNet 上预训练的 ResNet-18 作为基础网络，冻结其浅层提取通用特征的参数，只对高层和分类头进行微调，可以在有限的训练数据和计算资源条件下获得优秀的分类性能。"""

content_4 = """本项目的价值体现在学术与实践两个层面。

学术层面，项目完整展示了迁移学习在图像二分类任务中的应用流程，包括数据采集与预处理、预训练模型的选择与微调策略、训练过程中的优化技巧（学习率调度、早停机制）以及模型评估方法。这为理解和掌握深度学习迁移学习范式提供了一个完整、可复现的实践案例。

实践层面，自行车与汽车的准确区分在智能交通、自动驾驶感知、交通流量统计、共享单车违规停放检测等场景中具有直接应用价值。项目还构建了基于 Tkinter 的图形化识别界面，降低了非技术用户的使用门槛，体现了从模型训练到应用部署的完整工程思维。此外，项目采用模块化设计——爬虫、训练、推理、GUI 各自独立——代码可复用性强，可作为其他二分类图像识别任务的快速开发模板。"""

content_5 = """本项目采用基于 ResNet-18 的迁移学习方法。ResNet（残差网络）由何恺明等人于 2015 年提出，其核心创新是残差连接（Skip Connection），通过将输入直接跨层传递到输出，有效解决了深层网络中的梯度消失和退化问题，使得训练更深层的网络成为可能。ResNet-18 是 ResNet 系列中最轻量的版本之一，包含 17 个卷积层和 1 个全连接层，参数量约 1100 万，在精度和计算效率之间取得了良好平衡。

迁移学习策略上，本项目冻结了 ResNet-18 的前三个残差块（conv1～layer3），仅对 layer4 和全连接层进行微调。这样做的原因是：浅层网络提取的是边缘、纹理等通用低级特征，这些特征在 ImageNet 和目标数据集之间高度共享，无需重新训练；而深层提取的是与任务相关的高级语义特征，微调这些层可以使其适配自行车与汽车的分类需求。全连接层被替换为 Dropout(0.3) + Linear(512, 2) 的二分类头，Dropout 用于缓解过拟合。

训练配置方面，使用 Adam 优化器搭配 ReduceLROnPlateau 学习率调度策略和早停机制，损失函数采用交叉熵损失。这一组合在中小规模数据集上表现稳定，训练效率高。"""

content_6 = """本项目使用的数据集通过爬虫程序从互联网自动采集构建，共包含 948 张图片，涵盖自行车（bicycle）和汽车（car）两个类别。图片来源于 Bing 和 Baidu 两大搜索引擎，利用 icrawler 框架进行批量抓取。为保证数据质量，爬虫设置了最小尺寸过滤（100×100 像素），并通过 PIL 进行图片校验和 MD5 去重。搜索关键词覆盖了中英文的多个角度，如自行车的"mountain bike"、"公路车"、"折叠自行车"等 27 个关键词，汽车的"SUV"、"跑车"、"新能源汽车"等 21 个关键词，确保了数据的多样性。

数据集按照 8:1:1 的比例随机划分为训练集（758 张）、验证集（94 张）和测试集（96 张）。划分过程固定随机种子以保证可复现性。训练集用于模型参数的学习，验证集用于超参数调优和早停判断，测试集仅用于最终评估模型的泛化能力，三者在图片上互不重叠。

该数据集适用于迁移学习图像分类的教学与实验场景。两个类别的外观差异明显——自行车具有开放的车架结构和纤细的轮圈，汽车则为封闭的金属车身——这使得模型能够在相对较小的数据规模下达到较高的分类准确率，是学习迁移学习方法的理想案例。"""

content_7 = """训练集共 758 张图片，是模型参数学习的核心数据来源。上方展示了训练集中自行车与汽车两个类别的典型样本。可以看出，自行车类别涵盖了山地车、公路车、城市自行车等多种类型，拍摄角度包括正面、侧面和斜侧视角，背景涵盖街道、山地、室内等场景；汽车类别同样包含轿车、SUV、跑车等不同车型，颜色和品牌丰富多样。训练时对这些图片应用了随机裁剪缩放、水平翻转、颜色抖动和旋转等数据增强操作，以提升模型的泛化能力和鲁棒性。"""

content_8 = """测试集共 96 张图片，在训练过程中完全不可见，仅用于最终评估模型的泛化性能。上方展示了测试集中的部分样本。与训练集不同，测试集图片不经过数据增强，仅进行 Resize 和归一化预处理，以确保评估结果的一致性。测试集的图片同样覆盖了多样的场景和角度，能够较为全面地检验模型在真实场景下的分类能力。"""

content_9 = """【代码1：迁移学习模型构建】

def build_model(num_classes: int = NUM_CLASSES) -> nn.Module:
    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

    for name, param in model.named_parameters():
        if "layer4" not in name and "fc" not in name:
            param.requires_grad = False

    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, num_classes),
    )
    return model.to(DEVICE)

【理解说明】该函数构建了基于 ResNet-18 的迁移学习模型。首先通过 models.resnet18(weights=IMAGENET1K_V1) 加载在 ImageNet 上预训练的 ResNet-18 权重，这是迁移学习的核心——复用预训练模型学到的通用特征。随后遍历所有参数，将名称不含 "layer4" 和 "fc" 的参数（即 conv1 到 layer3）的 requires_grad 设为 False，实现冻结浅层、仅微调深层的策略。最后替换原始的全连接层为 Dropout(0.3) + Linear(512, 2) 的二分类头，Dropout 在训练时随机丢弃 30% 神经元以防止过拟合。模型最终被迁移到 GPU（如果可用）以加速训练。"""

content_10 = """【代码2：数据增强变换】

def get_train_transform():
    return transforms.Compose([
        transforms.Lambda(_to_rgb),
        transforms.RandomResizedCrop(IMG_SIZE, scale=(0.7, 1.0)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.RandomRotation(15),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])

【理解说明】该函数为训练集构建了数据增强流水线。首先通过 Lambda 变换将调色板模式(P)或 RGBA 图片统一转为 RGB，避免后续处理出错。RandomResizedCrop 随机裁剪并缩放到 224×224，scale 范围 0.7～1.0 保证有一定变化幅度。RandomHorizontalFlip 以 50% 概率水平翻转，模拟左右方向变化。ColorJitter 对亮度、对比度和饱和度进行随机扰动，增强模型对光照变化的鲁棒性。RandomRotation 在 ±15° 内随机旋转，应对拍摄角度的变化。最后 ToTensor 将像素值缩放到 [0,1]，Normalize 使用 ImageNet 的均值和标准差进行标准化，与预训练模型的输入分布保持一致。"""

content_11 = """【代码3：训练循环与早停机制】

for epoch in range(1, EPOCHS + 1):
    train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer)
    val_loss, val_acc = evaluate(model, val_loader, criterion)
    scheduler.step(val_loss)

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        best_model_wts = copy.deepcopy(model.state_dict())
        patience_counter = 0
    else:
        patience_counter += 1

    if patience_counter >= EARLY_STOPPING_PATIENCE:
        break

【理解说明】训练循环每轮依次执行训练和验证，然后根据验证损失调整学习率（ReduceLROnPlateau，当损失不再下降时学习率减半）。核心的早停机制（Early Stopping）通过 patience_counter 实现：每当验证准确率未超过历史最优值时，计数器加一；一旦超过则重置为零并保存当前模型权重。当连续 7 轮（EARLY_STOPPING_PATIENCE）未能提升时自动终止训练。这有效防止了过拟合——模型在验证集性能不再提升时继续训练只会"记住"训练数据的噪声。训练结束后恢复最优权重，确保最终使用的是验证集上表现最好的模型。"""

content_12 = """【代码4：模型最终评估】

@torch.no_grad()
def final_evaluate(model: nn.Module, loader) -> dict:
    model.eval()
    all_preds, all_labels, all_probs = [], [], []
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
    }

【理解说明】该函数在测试集上对模型进行全面的最终评估。使用 @torch.no_grad() 装饰器禁用梯度计算以减少显存占用，model.eval() 将模型切换到评估模式（关闭 Dropout 等训练专有操作）。遍历测试集时，对每个 batch 通过 softmax 获取概率分布，通过 argmax 获取预测类别，并收集全部预测值和真实标签。最终调用 sklearn 计算五项指标：准确率（整体分类正确率）、精确率（预测为正例中真正的正例比例）、召回率（真正例被正确找出的比例）、F1 分数（精确率与召回率的调和平均）以及混淆矩阵（直观展示每类的分类明细）。这些指标从不同角度衡量模型的分类性能。"""

content_13 = """【代码5：数据集划分】

def split_dataset(raw_dir, output_dir, train_ratio=0.8, val_ratio=0.1):
    random.seed(42)
    for cls_name in os.listdir(raw_dir):
        images = [f for f in os.listdir(cls_raw_dir)
                  if f.lower().endswith((".jpg",".jpeg",".png",".bmp",".gif",".webp"))]
        random.shuffle(images)
        n_total, n_train = len(images), int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)
        train_imgs = images[:n_train]
        val_imgs = images[n_train:n_train+n_val]
        test_imgs = images[n_train+n_val:]
        for split_name, split_imgs in [("train",train_imgs), ("val",val_imgs), ("test",test_imgs)]:
            for img in split_imgs:
                shutil.copy2(src, dst)

【理解说明】该函数将 raw 目录下的原始图片按 8:1:1 比例随机分配到 train/val/test 三个子集。首先通过 random.seed(42) 固定随机种子确保每次划分结果一致。对每个类别目录，使用列表推导式过滤出支持的图片格式（jpg、png 等），然后随机打乱顺序。根据设定的比例计算各子集数量，切片分配。最后使用 shutil.copy2 复制文件（保留原始数据），按 split/class 的目录结构组织，适配 PyTorch 的 ImageFolder 加载方式。固定种子 + 随机打乱的策略保证了划分的随机性与可复现性的平衡，避免了因划分差异导致实验结果不可比的常见问题。"""

content_14 = """训练过程使用 NVIDIA RTX 3060 (6GB) GPU 进行加速，batch size 设置为 32，最大训练轮数为 30 轮，初始学习率为 1e-4。上方展示了训练过程中的三张关键图表。

第一张图为训练损失（Loss）曲线。蓝线为训练集损失，红线为验证集损失。可以看到，在训练初期损失快速下降，说明模型正在有效学习；随后下降趋势趋于平缓，验证损失在后期出现小幅波动但整体稳定，表明模型已接近收敛。两条曲线整体走势一致，未出现训练损失持续下降而验证损失上升的过拟合现象。

第二张图为训练准确率（Accuracy）曲线。训练准确率和验证准确率均随训练轮次稳步提升，验证准确率在约第 10 轮后趋于稳定。早停机制在验证准确率连续 7 轮未提升时自动终止训练，避免了不必要的计算资源浪费。训练结束后自动恢复验证集上的最佳模型权重。

第三张图为测试集混淆矩阵，直观展示了模型在未见过数据上的分类表现。矩阵对角线数值代表正确分类的样本数，颜色越深数量越多。从混淆矩阵可以看出，模型对自行车和汽车两个类别均实现了较高的分类准确率，误分类样本数量较少，说明模型具有良好的泛化能力。

整体训练流程体现了迁移学习的优势：即使只训练约 10 到 20 轮，模型即可在二分类任务上达到优秀的准确率，这得益于 ImageNet 预训练权重提供的强先验知识。"""

content_15 = """测试阶段使用训练过程中完全未参与学习的 96 张图片对模型进行最终评估。上方展示了三张测试结果图。

第一张为单张图片推理示例，展示 GUI 界面对单张图片的预测结果。界面左侧显示用户选择的待识别图片，右侧以柱状图形式展示两个类别的置信度。柱状图直观地对比了自行车和汽车的预测概率，置信度越高说明模型对该分类越确定。

第二张为多张测试样本的批量识别结果。从预测结果来看，模型对大多数清晰正面的图片判断准确且置信度较高（通常 > 0.95），而对部分模糊、遮挡或角度极端的图片置信度有所下降，这是正常现象，反映了模型预测的不确定性估计能力。

第三张为测试集整体指标汇总。模型在测试集上的评估指标包括：准确率、精确率、召回率和 F1 分数。从各项指标来看，模型的精确率和召回率均衡，F1 分数较高，说明模型对自行车和汽车两个类别均无偏倚，综合分类性能良好，能够满足实际应用需求。"""

content_16 = """通过本次课程设计，我对深度学习迁移学习技术有了从理论到实践的完整认识。在设计阶段，我深入理解了 ResNet 残差网络的设计哲学——通过跳跃连接解决深层网络的梯度消失问题，这一简洁而优雅的思想让我体会到好的网络架构设计对模型性能的决定性影响。迁移学习策略的选择也经过了反复权衡：冻结哪些层、何时微调、全连接层如何设计，每一个决策都需要在理论基础和实践经验之间找到平衡点。

在实施过程中，数据采集是第一个遇到的挑战。爬虫需要覆盖多样化的关键词和场景，同时还要处理图片格式异常、尺寸过小、重复图片等问题。数据质量直接决定了模型的上限，任何模型和算法都无法弥补低质量数据带来的缺陷。数据增强环节也让我认识到，对于小规模数据集，通过随机裁剪、翻转、颜色变换等手段可以有效扩充数据的有效信息量，显著提升模型的泛化能力。

训练调参过程加深了我对深度学习优化技巧的理解。学习率调度器 ReduceLROnPlateau 在验证损失停滞时自动降低学习率，配合早停机制防止过拟合，两个策略的配合使得训练过程无需人工干预即可收敛到较优解。GPU 加速让原本可能耗时数小时的训练缩短到几分钟，这让我切实体会到硬件资源对深度学习项目效率的巨大影响。

GUI 开发环节将训练好的模型落地为可交互的应用程序，完成了从数据到模型再到产品的完整闭环。模块化的代码结构设计使得各组件职责清晰、可复用性高，这为后续扩展到更多类别的分类任务奠定了良好基础。"""

content_17 = """本项目成功实现了基于 ResNet-18 迁移学习的自行车与汽车二分类识别系统，从数据爬取、模型训练到图形化推理界面形成了完整的工程链路。实验结果表明，迁移学习方法在中小规模数据集上能够以较少的训练代价获得优秀的分类性能。

展望未来，项目可从以下方向改进：一是扩充数据集的类别和规模，从二分类扩展到多分类（如自行车、汽车、摩托车、行人等），提升系统的实用价值；二是尝试更先进的目标检测模型（如 YOLO 系列），实现图片中多目标的定位与分类，而非仅单张图片的整体分类；三是将模型部署到移动端或 Web 端，降低使用门槛，拓展应用场景。"""

# ========== 所有内容按占位符顺序排列 ==========
all_contents = [
    content_1,   # 项目名称
    content_2,   # 项目背景
    content_3,   # 现状分析
    content_4,   # 项目价值
    content_5,   # 项目模型分析
    content_6,   # 数据集整体介绍
    content_7,   # 训练集图像示意图
    content_8,   # 测试集图像示意图
    content_9,   # 代码1
    content_10,  # 代码2
    content_11,  # 代码3
    content_12,  # 代码4
    content_13,  # 代码5
    content_14,  # 训练展示
    content_15,  # 测试展示
    content_16,  # 设计实施体会
    content_17,  # 总结展望
]


def fill_report():
    doc = Document(TEMPLATE)

    # 找到所有占位符段落
    placeholder_indices = []
    for i, para in enumerate(doc.paragraphs):
        if "占位符" in para.text and "宋体小四" in para.text:
            placeholder_indices.append(i)

    print(f"找到 {len(placeholder_indices)} 个占位符段落")
    print(f"准备填充 {len(all_contents)} 段内容")

    assert len(placeholder_indices) == len(all_contents), \
        f"占位符数量 ({len(placeholder_indices)}) 与内容数量 ({len(all_contents)}) 不匹配!"

    # 逐个填充
    for idx, (p_idx, text) in enumerate(zip(placeholder_indices, all_contents)):
        para = doc.paragraphs[p_idx]

        # 清除占位符文本
        for run in para.runs:
            run.text = ""

        # 删除所有旧 run（更彻底）
        for run in para.runs:
            run._element.getparent().remove(run._element)

        # 按段落分割内容
        lines = text.strip().split("\n")

        for line_idx, line in enumerate(lines):
            if line_idx == 0:
                # 第一行直接加到当前段落
                run = para.add_run(line)
            else:
                # 后续行用换行符
                run = para.add_run("\n" + line)

            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            run.font.size = Pt(12)  # 小四

        # 清除占位符后可能残留的空 run
        if para.runs and para.runs[0].text.strip() == "":
            para.runs[0]._element.getparent().remove(para.runs[0]._element)

        print(f"  [{idx+1}/{len(all_contents)}] 已填充 P{p_idx}")

    # 保存
    doc.save(OUTPUT)
    print(f"\n✅ 报告已保存: {OUTPUT}")


if __name__ == "__main__":
    fill_report()
