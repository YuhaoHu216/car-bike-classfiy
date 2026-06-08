"""
图片爬虫：多源 + 翻页架构
面向国内网络优化：Bing（翻页）/ 360 图片 / Baidu
"""

import os
import time
import hashlib
import requests

from icrawler.builtin import BingImageCrawler, BaiduImageCrawler
from PIL import Image

from crawler.config import (
    KEYWORDS,
    RAW_DIR,
    MIN_WIDTH,
    MIN_HEIGHT,
    TARGET_PER_CLASS,
)


# ======================== 工具函数 ========================

IMG_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


def count_images(save_dir: str) -> int:
    """统计目录下有效图片数量"""
    if not os.path.isdir(save_dir):
        return 0
    return len([
        f for f in os.listdir(save_dir)
        if os.path.splitext(f)[1].lower() in IMG_EXTS
    ])


def _download_one(url: str, save_dir: str, prefix: str, timeout: int = 12) -> bool:
    """下载单张图片，成功返回 True"""
    try:
        resp = requests.get(url, headers={"User-Agent": UA}, timeout=timeout, stream=True)
        if resp.status_code != 200:
            return False

        # 推断扩展名
        ct = resp.headers.get("Content-Type", "")
        if "jpeg" in ct or "jpg" in ct:
            ext = ".jpg"
        elif "png" in ct:
            ext = ".png"
        elif "webp" in ct:
            ext = ".webp"
        elif "gif" in ct:
            ext = ".gif"
        else:
            u = os.path.splitext(url.split("?")[0])[1].lower()
            ext = u if u in IMG_EXTS else ".jpg"

        ts = int(time.time() * 1_000_000)
        fname = f"{prefix}_{ts}{ext}"
        fpath = os.path.join(save_dir, fname)

        c = 0
        while os.path.exists(fpath):
            c += 1
            fpath = os.path.join(save_dir, f"{prefix}_{ts}_{c}{ext}")

        with open(fpath, "wb") as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)

        # 校验图片有效性
        try:
            with Image.open(fpath) as img:
                img.verify()
            with Image.open(fpath) as img:
                if img.width < MIN_WIDTH or img.height < MIN_HEIGHT:
                    os.remove(fpath)
                    return False
        except Exception:
            os.remove(fpath)
            return False

        return True
    except Exception:
        return False


# ======================== 图源1：Bing（翻页版） ========================

def crawl_bing(keyword: str, max_num: int, save_dir: str) -> int:
    """
    Bing 图片搜索，通过 offset 翻页获取更多不重复图片。
    每页约 35 张，用不同 offset 翻到不同页面。
    """
    before = count_images(save_dir)
    per_page = 35

    for i, offset in enumerate(range(0, max_num, per_page)):
        if count_images(save_dir) - before >= max_num:
            break
        try:
            crawler = BingImageCrawler(
                downloader_threads=6,
                storage={"root_dir": save_dir},
                log_level="WARNING",
            )
            crawler.crawl(
                keyword=keyword,
                max_num=min(per_page, max_num - offset),
                min_size=(MIN_WIDTH, MIN_HEIGHT),
                offset=offset,
            )
        except Exception as e:
            if i == 0:
                print(f"    [Bing] 失败 ({keyword}): {e}")
            break

    actual = count_images(save_dir) - before
    if actual > 0:
        pages = len(list(range(0, max_num, per_page)))
        print(f"    [Bing] '{keyword}' → +{actual} 张 ({pages}页)")
    return actual


# ======================== 图源2：Baidu ========================

def crawl_baidu(keyword: str, max_num: int, save_dir: str) -> int:
    """百度图片搜索"""
    before = count_images(save_dir)
    try:
        crawler = BaiduImageCrawler(
            downloader_threads=4,
            storage={"root_dir": save_dir},
            log_level="WARNING",
        )
        crawler.crawl(
            keyword=keyword,
            max_num=max_num,
            min_size=(MIN_WIDTH, MIN_HEIGHT),
        )
    except Exception as e:
        print(f"    [Baidu] 失败 ({keyword}): {e}")

    actual = count_images(save_dir) - before
    if actual > 0:
        print(f"    [Baidu] '{keyword}' → +{actual} 张")
    return actual


# ======================== 图源3：360 图片搜索 ========================

def crawl_360(keyword: str, max_num: int, save_dir: str) -> int:
    """
    360 图片搜索 (image.so.com)，国内可用，无需代理。
    通过 HTTP API 获取 JSON 结果并下载图片。
    """
    before = count_images(save_dir)
    downloaded = 0
    per_page = 30  # 360 每页最多 30 张

    for sn in range(0, max_num, per_page):
        if downloaded >= max_num:
            break
        try:
            resp = requests.get(
                "https://image.so.com/j",
                params={
                    "q": keyword,
                    "src": "srp",
                    "sn": sn,
                    "pn": per_page,
                },
                headers={"User-Agent": UA, "Referer": "https://image.so.com/"},
                timeout=15,
            )
            if resp.status_code != 200:
                if sn == 0:
                    print(f"    [360] HTTP {resp.status_code} ({keyword})")
                break

            data = resp.json()
            items = data.get("list") or []
            if not items:
                break  # 没有更多结果

            for item in items:
                if downloaded >= max_num:
                    break
                img_url = item.get("img") or item.get("thumb")
                if not img_url:
                    continue
                # 360 返回的 URL 可能是 http://，补齐协议
                if img_url.startswith("//"):
                    img_url = "https:" + img_url
                if _download_one(img_url, save_dir, "360"):
                    downloaded += 1

            time.sleep(0.3)  # 礼貌间隔

        except Exception as e:
            if sn == 0:
                print(f"    [360] 失败 ({keyword}): {e}")
            break

    actual = count_images(save_dir) - before
    if actual > 0:
        print(f"    [360] '{keyword}' → +{actual} 张")
    return actual


# ======================== 图源注册 ========================

SOURCE_CRAWLERS = {
    "360": crawl_360,
    "bing": crawl_bing,
    "baidu": crawl_baidu,
}

# 优先级：360 最先（国内最快），然后 Bing，最后 Baidu
SOURCE_PRIORITY = ["360", "bing", "baidu"]


# ======================== 主爬取逻辑 ========================

def crawl_class(
    class_name: str,
    keywords: list[str],
    save_dir: str,
    total_target: int,
) -> None:
    """
    使用多关键词 × 多图源 × 翻页，爬取直到目标数量。
    """
    os.makedirs(save_dir, exist_ok=True)

    # 每个源对每个关键词的单次请求量
    per_source = {"360": 90, "bing": 70, "baidu": 30}

    print(f"  📡 图源: 360 / bing / baidu")
    print(f"  🔑 关键词: {len(keywords)} 个")

    # ---- 第一轮：每个关键词 → 每个源各抓一轮 ----
    for kw in keywords:
        current = count_images(save_dir)
        if current >= total_target:
            break

        short = kw[:24] + "…" if len(kw) > 24 else kw
        print(f"    🔍 '{short}' (已有 {current}/{total_target})")

        for src in SOURCE_PRIORITY:
            if count_images(save_dir) >= total_target:
                break
            to_fetch = min(per_source[src], total_target - count_images(save_dir))
            SOURCE_CRAWLERS[src](kw, to_fetch, save_dir)
            time.sleep(0.3)

    # ---- 第二轮：不足时用通用关键词补充 ----
    current = count_images(save_dir)
    if current < total_target:
        print(f"\n  ⏳ 尚缺 {total_target - current} 张，补充搜索……")
        fallback = {
            "bicycle": [
                "cycling outdoor", "bike on road", "bike lane city", "cycle sport",
                "骑自行车", "自行车户外", "单车出行", "山地车越野", "公路自行车赛",
            ],
            "car": [
                "automobile road", "car driving street", "vehicle highway",
                "汽车行驶", "轿车都市", "SUV户外", "新能源汽车", "街头汽车",
            ],
        }
        for kw in fallback.get(class_name, []):
            if count_images(save_dir) >= total_target:
                break
            print(f"    🔍 补充: '{kw}'")
            for src in SOURCE_PRIORITY:
                if count_images(save_dir) >= total_target:
                    break
                to_fetch = min(per_source[src], total_target - count_images(save_dir))
                SOURCE_CRAWLERS[src](kw, to_fetch, save_dir)
                time.sleep(0.5)

    final = count_images(save_dir)
    print(f"  ✅ [{class_name}] 最终: {final} 张\n")


# ======================== 清洗工具 ========================

def validate_images(root_dir: str) -> None:
    """清理损坏/过小的图片"""
    deleted = 0
    for cls_name in os.listdir(root_dir):
        cls_dir = os.path.join(root_dir, cls_name)
        if not os.path.isdir(cls_dir):
            continue
        for fname in os.listdir(cls_dir):
            fpath = os.path.join(cls_dir, fname)
            if os.path.splitext(fname)[1].lower() not in IMG_EXTS:
                continue
            try:
                with Image.open(fpath) as img:
                    img.verify()
                with Image.open(fpath) as img:
                    if img.width < MIN_WIDTH or img.height < MIN_HEIGHT:
                        os.remove(fpath)
                        deleted += 1
            except Exception:
                os.remove(fpath)
                deleted += 1
    print(f"🧹 清除无效/过小图片: {deleted} 张")


def deduplicate(root_dir: str) -> None:
    """基于 MD5 去重"""
    seen, removed = set(), 0
    for cls_name in os.listdir(root_dir):
        cls_dir = os.path.join(root_dir, cls_name)
        if not os.path.isdir(cls_dir):
            continue
        for fname in os.listdir(cls_dir):
            fpath = os.path.join(cls_dir, fname)
            if os.path.splitext(fname)[1].lower() not in IMG_EXTS:
                continue
            try:
                with open(fpath, "rb") as f:
                    h = hashlib.md5(f.read()).hexdigest()
                if h in seen:
                    os.remove(fpath)
                    removed += 1
                else:
                    seen.add(h)
            except Exception:
                pass
    print(f"🔍 去重删除: {removed} 张")


# ======================== 主入口 ========================

def run():
    print("=" * 55)
    print("🚀 多源图片爬虫 (360 + bing + baidu)")
    print("=" * 55)
    print(f"🎯 每类目标: {TARGET_PER_CLASS} 张")
    print(f"📁 保存路径: {os.path.abspath(RAW_DIR)}")
    print()

    for cls_name, kws in KEYWORDS.items():
        save_dir = os.path.join(RAW_DIR, cls_name)
        print(f"📁 类别: {cls_name}")
        crawl_class(cls_name, kws, save_dir, TARGET_PER_CLASS)

    print("\n🧹 清洗无效图片...")
    validate_images(RAW_DIR)

    print("\n🔍 去重...")
    deduplicate(RAW_DIR)

    print("\n" + "=" * 55)
    print("📊 最终统计:")
    total = 0
    for cls_name in KEYWORDS:
        cls_dir = os.path.join(RAW_DIR, cls_name)
        c = count_images(cls_dir)
        print(f"  {cls_name}: {c} 张")
        total += c
    print(f"  总计: {total} 张")
    print("=" * 55)


if __name__ == "__main__":
    run()
