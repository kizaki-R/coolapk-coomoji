# 酷安內建 Emoji 提取包 · Coolapk Coomoji

從酷安（Coolapk）官方 Android App 提取的內建表情，共 **163 張 96×96 透明背景 PNG**，
包含預設「酷安表情」與「牛牛表情」兩組，並附上可重現的提取腳本。

Built-in emoji extracted from the official Coolapk Android app (v16.7.5):
163 transparent 96×96 PNGs across two sticker sets, plus extraction scripts.

## 線上瀏覽與下載

- **互動畫廊（GitHub Pages）**：<https://kizaki-r.github.io/coolapk-coomoji/>
  - 點擊任一張表情即可放大預覽
  - 可單張「下載 PNG」、把圖片「複製」到剪貼簿，或複製圖片連結
  - 可依「酷安表情 / 牛牛表情」分組，或輸入檔名搜尋
- **整包下載**：<https://github.com/kizaki-R/coolapk-coomoji/releases/latest>

## 預覽

![酷安表情預覽 1](預覽/preview_coolapk_1.png)
![酷安表情預覽 2](預覽/preview_coolapk_2.png)
![牛牛表情預覽](預覽/preview_niuniu.png)

## 內容

| 資料夾 | 數量 | 原始資源名前綴 | 說明 |
|---|---:|---|---|
| `酷安表情/` | 131 | `coolapk_emotion_` | 預設表情，含 doge、滑稽系列、牛啤、yyds、綠帽等 |
| `牛牛表情/` | 32 | `niuniu_emotion_` | 「牛牛」表情組 |
| `其他/` | 1 | `niuniu_emotion_tab_logo` | 表情面板 tab 圖示，不算表情本身 |
| `預覽/` | 3 | — | 含檔名的預覽拼圖 |
| `scripts/` | — | — | 提取腳本與依賴 |

- 所有圖片皆為 APK 內原生 **96×96 PNG**、透明背景（RGBA，少數為 LA/P 模式）。
- 檔名沿用 APK 資源名並去掉前綴：`酷安表情/1_hahaha.png` 對應 `coolapk_emotion_1_hahaha`。
- 無重複圖片（131 / 32 張皆唯一）。
- `labels.json`：App 內表情名稱陣列（酷安 108 個、牛牛 32 個；另有酷幣貼紙名稱清單）。
- `index.html`：可互動的縮圖畫廊，支援放大預覽、單張下載、複製圖片、搜尋與分組；GitHub Pages 即由此檔提供。

## 目錄結構

```
coolapk-coomoji/
├── 酷安表情/            131 張 PNG
├── 牛牛表情/             32 張 PNG
├── 其他/                  1 張 PNG
├── 預覽/                  3 張預覽拼圖
├── scripts/
│   ├── extract_coolapk_emojis.py
│   ├── gallery_template.html
│   └── requirements.txt
├── labels.json
├── index.html
├── README.md
└── .gitignore
```

## 提取方式

1. 解析 APK 內 `resources.arsc` 的資源表（`drawable`）。
2. 篩選 `coolapk_emotion_*` 與 `niuniu_emotion_*` 資源，取得對應的 `res/*.png` 路徑。
3. 依原始資源名取出圖片，並解出 App 內的表情名稱陣列。

> 小細節：APK 內有不少 `res/` 檔名只差大小寫（例如 `pn5.png` 與 `Pn5.png`），
> 在 macOS 等大小寫不敏感的檔案系統上直接解壓縮會互相覆蓋；本專案與腳本直接從
> APK 以精確路徑讀取，避免這個問題。

## 重現 / 更新

```bash
pip install -r scripts/requirements.txt
python scripts/extract_coolapk_emojis.py /path/to/CoolApk-16.7.5.apk -o coolapk-emojis
```

腳本會輸出 `酷安表情/`、`牛牛表情/`、`其他/`、`預覽/`、`labels.json` 與 `index.html`（用 `gallery_template.html` 產生）。
此版本提取自 **CoolApk Android 16.7.5（build 2612081，arm64-v8a）**，APK SHA-256：

```
a323890ac9ab9757d3404fc13f8f0cf9f763e1af7e03c1ac6625c3cced77f344
```

## 你也能自己拆（更新到新版本）

不一定要等人更新。只要酷安沒有改變資源的儲存方式，你可以自己從新 APK 重新提取：

1. 到 [酷安官網](https://www.coolapk.com/) 點「立即下載酷安Android版」，取得最新 APK。
2. 準備 Python 3.9+（本專案以 Python 3.12 測試），然後執行：

   ```bash
   git clone https://github.com/kizaki-R/coolapk-coomoji.git
   cd coolapk-coomoji
   pip install -r scripts/requirements.txt
   python scripts/extract_coolapk_emojis.py /path/to/CoolApk-新版本.apk -o coolapk-emojis
   ```

3. 打開 `coolapk-emojis/` 檢查結果。腳本會產生 `酷安表情/`、`牛牛表情/`、`其他/`、`預覽/`、`labels.json` 與互動畫廊 `index.html`。
4. 若要更新本 repo，把產生的資料夾與檔案覆蓋回 repo 的對應位置，commit 並 push 即可（GitHub Pages 會自動重新部署）。若新版本移除了某些表情，記得把舊檔一併刪掉。

- **會自動適應**：新增或刪除 `coolapk_emotion_*`、`niuniu_emotion_*` 表情時，數量、名稱、預覽與畫廊都會跟著更新。
- **可能需要修改腳本**：資源前綴改名、改成遠端下載（酷幣貼紙就是例子）、加密容器、split APK 拆分，或 `resources.arsc` 格式讓 androguard 解析失敗。
- 本專案只在 **CoolApk 16.7.5** 實測；新版若失敗，歡迎開 issue 附上版本號與錯誤訊息。

## 授權與聲明

- 本專案僅供個人收藏、技術研究與粉絲交流，**請勿用於商業用途**。
- 所有表情圖像的著作權屬於酷安（Coolapk）及其創作者，本專案僅做格式整理與備份。
- 提取腳本可自由用於學習與研究。
- 若權利人希望移除內容，請開 issue 或聯絡，會立即處理。
