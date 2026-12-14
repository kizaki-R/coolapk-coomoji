# 酷安內建 Emoji 提取包 · Coolapk Coomoji

從酷安（Coolapk）官方 Android App 提取的內建表情，共 **163 張 96×96 透明背景 PNG**，
包含預設「酷安表情」與「牛牛表情」兩組，並附上可重現的提取腳本。頁面支援繁體中文／简体中文切換。

Built-in emoji extracted from the official Coolapk Android app (v16.7.5):
163 transparent 96×96 PNGs across two sticker sets, plus extraction scripts.

## 線上瀏覽與下載

- **互動畫廊（GitHub Pages）**：<https://kizaki-r.github.io/coolapk-coomoji/>
  - 點擊表情圖片會直接複製圖片到剪貼簿；按右上角放大鏡按鈕可放大預覽
  - 每張表情下方有「複製 N」「下載 N」按鈕：分別複製圖片／下載 PNG，並顯示累計次數；預覽視窗中也可下載、複製圖片或複製連結
  - 工具列可切換「繁中 / 简中」，介面文字與表情中文顯示名稱會一起切換，選擇會記在瀏覽器
  - 以酷安官方中文標籤顯示（原檔名不變），可依「酷安表情 / 牛牛表情」分組，或用中文名／原檔名搜尋
  - 頁面下方有「下載榜 / 複製榜」前 20 名
- **整包下載**：<https://github.com/kizaki-R/coolapk-coomoji/releases/latest>

## SEO 與社群分享

- 已加入 canonical、keywords、Open Graph、Twitter Card 與 JSON-LD（`ImageGallery`）結構化資料。
- 社群分享圖為 1200×630 PNG：`og-image.png`（繁中）、`og-image-zh-hans.png`（简中）；原始版面在 `scripts/social-card.html`，頁面切換語言時 OG/Twitter 的圖片與文字也會跟著切換。
- `sitemap.xml` 列出畫廊首頁；`robots.txt` 允許收錄。GitHub Pages 專案站的 robots.txt 位於子路徑，Google 可能只讀取網域根目錄的 robots.txt，建議另外在 Google Search Console 提交 `https://kizaki-r.github.io/coolapk-coomoji/sitemap.xml`。

## 統計與排行榜

- 按下卡片或預覽視窗的複製／下載按鈕（或直接點擊表情圖片、複製連結）時，頁面會呼叫公開的 [Abacus](https://github.com/JasonLovesDoggo/abacus) 計數器 +1；卡片按鈕、預覽視窗按鈕與排行榜會顯示該表情目前的次數。
- 排行榜由 GitHub Actions 每隔約 2 小時抓取所有計數器，寫入 `stats.json`；畫廊再讀取這份快照顯示「下載榜 / 複製榜」前 20 名。Actions 排程可能延遲，因此排名不是即時，頁面會顯示快照時間。
- 你剛按下的那一次會即時更新該表情的數字；其他表情與排名要等下一次快照。
- 計數 key 形式為 `dl_<set>_<name>` / `cp_<set>_<name>`，namespace 為 `kizaki-r-coolapk-coomoji`。計數是公開匿名的，只儲存次數，不儲存個人識別資訊。
- 「複製」次數包含點擊圖片、卡片／預覽視窗的複製圖片按鈕與複製連結；「下載」次數以按下卡片或預覽視窗的下載按鈕為準。
- 若第三方服務不可用，畫廊仍可正常使用，只是統計不會更新。想手動更新快照可執行 `python scripts/update_stats.py`（需要網路，約 2–4 分鐘）。
- 計數器沒有身分驗證，任何人都能直接呼叫 API 增加數字；排行榜僅供趣味參考。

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
| `scripts/` | — | — | 提取、統計腳本與依賴 |
| `.github/workflows/` | — | — | 定期更新統計快照的 Actions |

- 所有圖片皆為 APK 內原生 **96×96 PNG**、透明背景（RGBA，少數為 LA/P 模式）。
- 檔名沿用 APK 資源名並去掉前綴：`酷安表情/1_hahaha.png` 對應 `coolapk_emotion_1_hahaha`，**檔案與下載檔名不變**。
- 頁面上的顯示名稱使用酷安官方中文標籤，並提供繁體轉換；對照表在 `scripts/emoji_names.json`（含 `zh-Hans` / `zh-Hant` 兩欄，不影響原檔名）。例如 `1_hahaha` 顯示為「哈哈哈」，繁體模式下 `aggrieved` 顯示為「牛牛傷心」。
- 無重複圖片（131 / 32 張皆唯一）。
- `labels.json`：App 內表情名稱陣列（酷安 108 個、牛牛 32 個；另有酷幣貼紙名稱清單）。
- `scripts/emoji_names.json`：163 張表情的繁中／簡中顯示名稱對照表（key 為 `set/name`，不影響原檔名）。
- `index.html`：可互動的縮圖畫廊，支援點圖直接複製、放大鏡預覽、單張下載、繁簡切換、搜尋、分組與統計排行榜；GitHub Pages 即由此檔提供。
- `stats.json`：下載／複製次數的排行榜快照（由 Actions 定期更新）。

## 目錄結構

```
coolapk-coomoji/
├── 酷安表情/            131 張 PNG
├── 牛牛表情/             32 張 PNG
├── 其他/                  1 張 PNG
├── 預覽/                  3 張預覽拼圖
├── .github/workflows/
│   └── update-stats.yml         定期抓取 Abacus 計數快照
├── scripts/
│   ├── extract_coolapk_emojis.py
│   ├── gallery_template.html
│   ├── emoji_names.json
│   ├── social-card.html          社群分享圖版面來源
│   ├── update_stats.py
│   └── requirements.txt
├── labels.json
├── stats.json                    下載／複製次數快照
├── og-image.png                  社群分享圖（繁中，1200×630）
├── og-image-zh-hans.png          社群分享圖（简中，1200×630）
├── sitemap.xml
├── robots.txt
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

腳本會輸出 `酷安表情/`、`牛牛表情/`、`其他/`、`預覽/`、`labels.json` 與 `index.html`（用 `gallery_template.html` 產生）。`stats.json` 由 Actions 定期更新；若新增表情，下一次快照會自動把新項目加入統計。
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

3. 打開 `coolapk-emojis/` 檢查結果。腳本會產生 `酷安表情/`、`牛牛表情/`、`其他/`、`預覽/`、`labels.json` 與互動畫廊 `index.html`。新表情若沒有中文對照，會先顯示原檔名；可在 `scripts/emoji_names.json` 補上中文名。
4. 若要更新本 repo，把產生的資料夾與檔案覆蓋回 repo 的對應位置，commit 並 push 即可（GitHub Pages 會自動重新部署）。若新版本移除了某些表情，記得把舊檔一併刪掉。

- **會自動適應**：新增或刪除 `coolapk_emotion_*`、`niuniu_emotion_*` 表情時，數量、名稱、預覽與畫廊都會跟著更新。
- **可能需要修改腳本**：資源前綴改名、改成遠端下載（酷幣貼紙就是例子）、加密容器、split APK 拆分，或 `resources.arsc` 格式讓 androguard 解析失敗。
- 本專案只在 **CoolApk 16.7.5** 實測；新版若失敗，歡迎開 issue 附上版本號與錯誤訊息。

## 授權與聲明

- 本專案僅供個人收藏、技術研究與粉絲交流，**請勿用於商業用途**。
- 所有表情圖像的著作權屬於酷安（Coolapk）及其創作者，本專案僅做格式整理與備份。
- 提取腳本可自由用於學習與研究。
- 若權利人希望移除內容，請開 issue 或聯絡，會立即處理。
