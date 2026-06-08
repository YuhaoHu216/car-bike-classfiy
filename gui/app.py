"""
自行车 vs 汽车 分类器 — 图形化界面 (Tkinter)
"""

import os
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.predict import load_model, predict


class ClassifierApp:
    """分类器 GUI 主程序"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🚲 自行车 vs 汽车 分类器 🚗")
        self.root.geometry("720x680")
        self.root.resizable(True, True)
        self.root.configure(bg="#f0f4f8")

        self.current_image = None  # PIL Image
        self.photo_img = None      # Tk PhotoImage (预览用)

        self._build_ui()
        self._load_model()

    def _build_ui(self):
        """构建界面布局"""
        # ── 标题 ──
        title = tk.Label(
            self.root,
            text="🚲 自行车 vs 汽车 分类器 🚗",
            font=("Microsoft YaHei", 18, "bold"),
            bg="#f0f4f8",
            fg="#1a365d",
        )
        title.pack(pady=12)

        # ── 图片预览区 ──
        preview_frame = tk.Frame(
            self.root, width=500, height=300, bg="white",
            relief=tk.GROOVE, bd=2,
        )
        preview_frame.pack(pady=8, padx=20, fill=tk.BOTH, expand=False)
        preview_frame.pack_propagate(False)

        self.preview_label = tk.Label(
            preview_frame,
            text="📷 请选择一张图片",
            font=("Microsoft YaHei", 12),
            bg="white",
            fg="#a0aec0",
        )
        self.preview_label.pack(expand=True)

        # ── 按钮区 ──
        btn_frame = tk.Frame(self.root, bg="#f0f4f8")
        btn_frame.pack(pady=10)

        select_btn = tk.Button(
            btn_frame,
            text="📂 选择图片",
            font=("Microsoft YaHei", 11),
            bg="#3182ce",
            fg="white",
            activebackground="#2b6cb0",
            activeforeground="white",
            padx=20, pady=6,
            cursor="hand2",
            command=self._select_image,
        )
        select_btn.pack(side=tk.LEFT, padx=6)

        self.classify_btn = tk.Button(
            btn_frame,
            text="🔍 开始识别",
            font=("Microsoft YaHei", 11),
            bg="#38a169",
            fg="white",
            activebackground="#2f855a",
            activeforeground="white",
            padx=20, pady=6,
            cursor="hand2",
            state=tk.DISABLED,
            command=self._classify,
        )
        self.classify_btn.pack(side=tk.LEFT, padx=6)

        # ── 结果区 ──
        result_frame = tk.LabelFrame(
            self.root,
            text=" 识别结果 ",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#f0f4f8",
            fg="#2d3748",
            padx=10, pady=10,
        )
        result_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        # 类别 & 置信度
        self.result_text = tk.StringVar(value="等待识别...")
        result_label = tk.Label(
            result_frame,
            textvariable=self.result_text,
            font=("Microsoft YaHei", 14, "bold"),
            bg="#f0f4f8",
            fg="#2d3748",
        )
        result_label.pack(pady=(6, 2))

        self.confidence_text = tk.StringVar(value="")
        confidence_label = tk.Label(
            result_frame,
            textvariable=self.confidence_text,
            font=("Microsoft YaHei", 11),
            bg="#f0f4f8",
            fg="#718096",
        )
        confidence_label.pack(pady=(0, 8))

        # 概率条形图 (matplotlib)
        self.fig = Figure(figsize=(5, 2.0), dpi=100)
        self.fig.set_facecolor("#f0f4f8")
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=result_frame)
        self.canvas.get_tk_widget().pack(pady=4, fill=tk.BOTH, expand=True)
        self._init_chart()

        # ── 状态栏 ──
        self.status_var = tk.StringVar(value="模型加载中...")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Microsoft YaHei", 9),
            bg="#edf2f7",
            fg="#718096",
            anchor=tk.W,
            padx=10, pady=3,
            relief=tk.SUNKEN,
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _init_chart(self):
        """初始化图表"""
        self.ax.clear()
        self.ax.set_xlim(0, 1)
        self.ax.set_xlabel("置信度", fontsize=9)
        self.ax.set_title("点击「开始识别」查看结果", fontsize=10, color="#a0aec0")
        self.ax.tick_params(labelsize=8)
        self.fig.subplots_adjust(left=0.05, right=0.95, top=0.88, bottom=0.18)
        self.canvas.draw()

    def _load_model(self):
        """启动时加载模型"""
        try:
            model_path = "models/best_model.pth"
            if not os.path.exists(model_path):
                self.status_var.set("⚠ 未找到模型文件，请先训练模型！")
                return
            load_model(model_path)
            self.status_var.set("✅ 模型已就绪，请选择图片...")
        except Exception as e:
            self.status_var.set(f"❌ 模型加载失败: {e}")

    def _select_image(self):
        """打开文件对话框选择图片"""
        filetypes = [
            ("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif *.webp"),
            ("所有文件", "*.*"),
        ]
        filepath = filedialog.askopenfilename(
            title="选择要识别的图片",
            filetypes=filetypes,
        )
        if not filepath:
            return

        try:
            self.current_image = Image.open(filepath).convert("RGB")
            self._show_preview()
            self.classify_btn.config(state=tk.NORMAL)
            self.status_var.set(f"已选择: {os.path.basename(filepath)}")

            # 重置结果
            self.result_text.set("点击「开始识别」")
            self.confidence_text.set("")
            self._init_chart()
        except Exception as e:
            self.status_var.set(f"❌ 无法打开图片: {e}")

    def _show_preview(self):
        """在预览区显示图片"""
        if self.current_image is None:
            return

        # 等比缩放适应预览区
        preview_w, preview_h = 480, 280
        img = self.current_image.copy()
        img.thumbnail((preview_w, preview_h), Image.Resampling.LANCZOS)

        self.photo_img = ImageTk.PhotoImage(img)
        self.preview_label.config(image=self.photo_img, text="")

    def _classify(self):
        """执行分类"""
        if self.current_image is None:
            return

        self.status_var.set("🔍 识别中...")
        self.root.update()

        try:
            class_name, confidence, probs = predict(self.current_image)
        except Exception as e:
            self.status_var.set(f"❌ 识别失败: {e}")
            return

        # 更新结果文字
        emoji = "🚲" if class_name == "bicycle" else "🚗"
        cn_name = "自行车" if class_name == "bicycle" else "汽车"
        self.result_text.set(f"{emoji} 识别结果: {cn_name} ({class_name})")
        self.confidence_text.set(f"置信度: {confidence:.2%}")

        # 更新柱状图
        self._update_chart(probs)

        self.status_var.set(
            f"✅ 识别完成 → {cn_name}（置信度 {confidence:.2%}）"
        )

    def _update_chart(self, probs: list[float]):
        """更新置信度柱状图"""
        self.ax.clear()

        labels = ["自行车 (bicycle)", "汽车 (car)"]
        colors = ["#4299e1", "#ed8936"]
        y_pos = [1, 0]

        bars = self.ax.barh(y_pos, probs, height=0.5, color=colors, edgecolor="white")
        self.ax.set_yticks(y_pos)
        self.ax.set_yticklabels(labels, fontsize=10)
        self.ax.set_xlim(0, 1)
        self.ax.set_xlabel("置信度", fontsize=9)
        self.ax.set_title("分类置信度", fontsize=10, fontweight="bold")

        # 在柱子上显示百分比
        for bar, prob in zip(bars, probs):
            self.ax.text(
                bar.get_width() + 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{prob:.2%}",
                va="center",
                fontsize=10,
                fontweight="bold",
            )

        self.fig.subplots_adjust(left=0.05, right=0.95, top=0.88, bottom=0.18)
        self.canvas.draw()


def run():
    """启动 GUI"""
    root = tk.Tk()
    app = ClassifierApp(root)
    root.mainloop()
