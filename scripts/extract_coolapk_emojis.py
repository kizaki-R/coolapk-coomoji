#!/usr/bin/env python3
"""從酷安 (Coolapk) Android APK 提取內建表情。

用法:
    pip install -r requirements.txt
    python extract_coolapk_emojis.py /path/to/CoolApk-16.7.5.apk -o output

會輸出:
    酷安表情/    coolapk_emotion_*  資源
    牛牛表情/    niuniu_emotion_*   資源
    其他/        niuniu_emotion_tab_logo 等非表情資源
    預覽/        含檔名的預覽拼圖
    labels.json  App 內表情名稱陣列
    index.html   縮圖瀏覽頁（使用 scripts/emoji_names.json 顯示中文名）
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import zipfile

from loguru import logger

logger.remove()  # 關閉 androguard 的解析 log

from androguard.core.axml import ARSCParser

PACKAGE = "com.coolapk.market"
COOLAPK_PREFIX = "coolapk_emotion_"
NIUNIU_PREFIX = "niuniu_emotion_"
EXTRA_PREFIXES = ("niuniu_emotion_",)  # tab_logo 等


def natural_key(path: str):
    """讓 1_xxx, 2_xxx, 10_xxx 依數字排序。"""
    name = os.path.splitext(os.path.basename(path))[0]
    m = re.match(r"(\d+)(.*)", name)
    if m:
        return (0, int(m.group(1)), m.group(2))
    return (1, 0, name)


def extract(apk_path: str, out_dir: str, previews: bool = True) -> None:
    out_dir = os.path.abspath(out_dir)
    dirs = {
        "coolapk": os.path.join(out_dir, "酷安表情"),
        "niuniu": os.path.join(out_dir, "牛牛表情"),
        "other": os.path.join(out_dir, "其他"),
        "preview": os.path.join(out_dir, "預覽"),
    }
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)

    with zipfile.ZipFile(apk_path) as apk:
        arsc = ARSCParser(apk.read("resources.arsc"))
        arsc._analyse()
        rk = arsc.resource_keys[PACKAGE]
        drawables = rk["drawable"]

        counts = {"coolapk": 0, "niuniu": 0, "other": 0}
        for name, rid in drawables.items():
            if name.startswith(COOLAPK_PREFIX):
                setname, short = "coolapk", name[len(COOLAPK_PREFIX):]
            elif name.startswith(NIUNIU_PREFIX):
                setname, short = "niuniu", name[len(NIUNIU_PREFIX):]
                if short == "tab_logo":
                    setname = "other"
            else:
                continue

            entry = arsc.get_res_configs(rid)[0][1]
            res_path = entry.key.format_value()  # e.g. res/55n.png
            ext = os.path.splitext(res_path)[1]
            dst = os.path.join(dirs[setname], short + ext)
            with open(dst, "wb") as f:
                f.write(apk.read(res_path))
            counts[setname] += 1

        # 解出 App 內用於顯示表情名稱的字串陣列
        labels = {}
        for arr_name in ("coolapk_emotion_array", "coolb_emotion_array", "niuniu_emotion_array"):
            rid = rk["array"].get(arr_name)
            if rid is None:
                continue
            val = arsc.get_res_configs(rid)[0][1]
            labels[arr_name] = [item.format_value() for _, item in val.item.items]
        labels["_note"] = (
            "coolapk_emotion_array / niuniu_emotion_array are the display labels used in the app; "
            "coolb_emotion_array is the Coolcoin sticker label list."
        )
        with open(os.path.join(out_dir, "labels.json"), "w", encoding="utf-8") as f:
            json.dump(labels, f, ensure_ascii=False, indent=2)

    print(f"酷安表情: {counts['coolapk']} 張, 牛牛表情: {counts['niuniu']} 張, 其他: {counts['other']} 張")

    if previews:
        try:
            make_previews(out_dir, dirs["preview"])
            make_index(out_dir, dirs)
        except ImportError:
            print("找不到 Pillow，略過預覽圖產生 (pip install Pillow)", file=sys.stderr)


def make_previews(out_dir: str, preview_dir: str) -> None:
    from PIL import Image, ImageDraw

    def sheet(files, out_path, cols=11, tile=96, label_h=16):
        import math
        rows = math.ceil(len(files) / cols)
        canvas = Image.new("RGB", (cols * tile, rows * (tile + label_h)), (245, 245, 245))
        draw = ImageDraw.Draw(canvas)
        for i, path in enumerate(files):
            im = Image.open(path).convert("RGBA")
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            bg.alpha_composite(im)
            x, y = (i % cols) * tile, (i // cols) * (tile + label_h)
            canvas.paste(bg.convert("RGB"), (x, y))
            draw.text((x + 3, y + tile + 2), os.path.splitext(os.path.basename(path))[0], fill=(40, 40, 40))
        canvas.save(out_path)

    coolapk_files = sorted(
        [os.path.join(out_dir, "酷安表情", f) for f in os.listdir(os.path.join(out_dir, "酷安表情")) if f.endswith(".png")],
        key=natural_key,
    )
    for i in range(0, len(coolapk_files), 66):
        sheet(coolapk_files[i:i + 66], os.path.join(preview_dir, f"preview_coolapk_{i // 66 + 1}.png"))

    niuniu_files = sorted(
        [os.path.join(out_dir, "牛牛表情", f) for f in os.listdir(os.path.join(out_dir, "牛牛表情")) if f.endswith(".png")],
        key=natural_key,
    )
    sheet(niuniu_files, os.path.join(preview_dir, "preview_niuniu.png"))


def make_index(out_dir: str, dirs: dict) -> None:
    """用 gallery_template.html 產生可互動的 index.html。"""
    names_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emoji_names.json")
    try:
        with open(names_path, encoding="utf-8") as f:
            display_names = json.load(f)
    except FileNotFoundError:
        display_names = {}

    entries = []
    for set_key, folder in (("coolapk", "酷安表情"), ("niuniu", "牛牛表情")):
        folder_path = os.path.join(out_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        files = sorted(
            [f for f in os.listdir(folder_path) if f.endswith(".png")],
            key=natural_key,
        )
        for f in files:
            name = os.path.splitext(f)[0]
            display = display_names.get(f"{set_key}/{name}")
            if isinstance(display, dict):
                display_hans = display.get("zh-Hans") or display.get("hans") or name
                display_hant = display.get("zh-Hant") or display.get("hant") or display_hans
            elif isinstance(display, str):
                display_hans = display
                display_hant = display
            else:
                display_hans = display_hant = name
            entries.append({
                "set": set_key,
                "name": name,
                "display": display_hans,
                "displayHant": display_hant,
                "file": f"{folder}/{f}",
            })

    template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gallery_template.html")
    with open(template_path, encoding="utf-8") as f:
        template = f.read()
    data = json.dumps(entries, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__EMOJIS__", data)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

def main() -> None:
    parser = argparse.ArgumentParser(description="提取酷安 APK 內建表情")
    parser.add_argument("apk", help="CoolApk APK 檔案路徑")
    parser.add_argument("-o", "--output", default="coolapk-emojis", help="輸出資料夾")
    parser.add_argument("--no-previews", action="store_true", help="不產生預覽拼圖與 index.html")
    args = parser.parse_args()
    extract(args.apk, args.output, previews=not args.no_previews)


if __name__ == "__main__":
    main()
