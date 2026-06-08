"""
爬虫配置：搜索关键词、每类目标数量、图源设置
"""

import os

# 每类目标下载数量（总计1000张，每类500张）
TARGET_PER_CLASS = 500

# 图片保存根目录（基于项目根目录的绝对路径）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

# 搜索关键词（大幅扩充以覆盖更多搜索结果）
KEYWORDS = {
    "bicycle": [
        # 英文
        "bicycle",
        "bike",
        "mountain bike",
        "road bike",
        "racing bicycle",
        "city bike",
        "touring bike",
        "foldable bike",
        "electric bike",
        "fixie bike",
        "BMX bike",
        "cruiser bicycle",
        "gravel bike",
        "hybrid bicycle",
        "vintage bicycle",
        "single speed bike",
        "bicycle on street",
        "bicycle parking",
        "cyclist riding bike",
        # 中文
        "自行车",
        "单车",
        "山地车",
        "公路车",
        "死飞自行车",
        "折叠自行车",
        "电动车自行车",
        "城市自行车",
        "旅行自行车",
        "自行车街拍",
    ],
    "car": [
        # 英文
        "car",
        "sedan",
        "SUV",
        "automobile",
        "sports car",
        "family car",
        "hatchback car",
        "pickup truck",
        "convertible car",
        "electric car",
        "luxury sedan",
        "compact car",
        "SUV offroad",
        "car on highway",
        "car parking",
        "modern automobile",
        "classic car",
        "muscle car",
        "coupe car",
        "station wagon",
        # 中文
        "汽车",
        "轿车",
        "跑车",
        "越野车",
        "SUV汽车",
        "新能源汽车",
        "电动汽车",
        "豪车",
        "家用轿车",
        "汽车街拍",
    ],
}

# 图片最小尺寸（过滤太小的图）
MIN_WIDTH = 100
MIN_HEIGHT = 100
