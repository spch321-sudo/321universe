# 321認識宇宙

認識神所造的宇宙和星系，認識銀河系、太陽系，和地球在宇宙裡的位置與角色。

| 分頁 | 內容 | 來源檔 |
|---|---|---|
| 宇宙 | 十篇短文（經文、想一想、禱告），每天一節經文 | `src/read.txt` |
| 我們在哪裡 | 宇宙地址八層：地球 → 地月系 → 太陽系 → 鄰近恆星 → 銀河系 → 本星系群 → 超星系團 → 可觀測宇宙 | `src/ladder.txt` |
| 太陽系 | 太陽、八大行星、月亮、冥王星；軌道、大小、距離三種比較 | `src/solar.txt` |
| 星系星空 | 八個星系、聖經裡的星空六則 | `src/galaxies.txt`、`src/sky.txt` |
| 我的 | 小測驗（題庫 `src/quiz.txt`）、設定、資料來源 | |

## 製作

```
python3 tools/build.py   # 產生 data/、index.html、sw.js、version.json 和 sc/
```

- 英文版：譯文在 `src/en/*.txt`，與中文來源逐行對齊（改了中文要同步改那一行）；介面字串在 `src/en/ui.tsv`，語序不同的句子在 `src/en/patch.txt`；經文用 World English Bible。
- 繁體是唯一的來源；簡體版由 OpenCC 轉字，另照 `src/words_sc.txt` 換成大陸通行的天文名詞。
- 不要手改 `index.html`、`data/`、`sc/`，改 `tools/index.html` 和 `src/` 以後重跑 `build.py`。
- 程式一律用 ES5。`tts321.js`、`bgm321.js`、`spk.css` 是各 321 App 共用的模組，不在這裡修改。
- 照片在 `img/nasa/`，清單、出處和說明在 `src/photos.txt`（取自 images.nasa.gov，公有領域）；軌道、宇宙地址、星座是程式畫的示意圖。
- 經文：和合本。

貴格會新埔教會 · 國度321空中團契

## 觀星（今晚的星空）

- 星圖在「星系星空」分頁最上面，網址 `#/sky`。依地點和時間算出星星的高度和方位，畫成整片天空的圓形星圖。
- 星表 `src/gen/sky.json` 由 `python3 tools/sky.py <d3-celestial 的 data 資料夾>` 產生（ofrohn/d3-celestial，BSD 授權）；星表不變就不用重跑。
- 星座介紹在 `src/const.txt`（英文在 `src/en/const.txt`）；城市名單在 `tools/index.html` 的 `CITIES`。
- 太陽、月亮、行星（水、金、火、木、土）用簡化算法，誤差約一度以內；行星用 JPL 的簡化軌道根數（1800–2050 年適用）。
- 「跟著手機轉動」用 DeviceOrientation 事件把星空投影到畫布上（`liveStart`、`liveEv`、`liveDraw`）；iOS 要先取得「動作與方向」許可。城市名單裡最後一欄是磁偏角，用來把指南針的磁北換成真北。
- 觀星頁另有：點選行星、月亮、亮星、深空天體看資料與升落時間；「今晚的天象」；月相月曆；流星雨（`src/meteors.txt`）；深空天體（`src/deepsky.txt`）；搜尋；選日期時間與「讓天空轉動」；夜視紅光；跟著手機轉動時可縮放、可疊上相機畫面。英文在 `src/en/deepsky.txt`、`src/en/meteors.txt`（與中文同順序）。

## 自動更新

- 偵測：開啟後 2.5 秒、每 30 分鐘、回到前景、恢復連線、Service Worker 有新版時，讀 `version.json`（不吃快取）。
- 套用：閒著就自動換新版；正在朗讀、播放聲音、打字時不打斷，只在下方出現「已有新版本，點這裡更新」，忙完（每 20 秒再看一次）自動換。
- 防無限重整：同一個新版本在同一個分頁最多自動重整兩次（第二次先清掉本 App 的快取），再不行只顯示更新條。
- 只刪自己前綴的快取、只註銷自己的 Service Worker（同一個網域還有其他 321 App）。
- 「我的」頁有「檢查更新」和「強制更新」。
- 發佈時 `index.html` 的 `APPVER`、`sw.js` 的 `V`／`VER`、`version.json` 三處版本要一致（`tools/build.py` 會一起寫）。

- 星圖畫法：星表收到 5.7 等（3,596 顆，`tools/sky.py`），依 B-V 色指數上色（`sky.json` 的 `col`），亮星有光暈與閃爍，深夜畫出銀河；白天開啟時預設顯示今晚 8 點。點星座時資料卡有放大的星座示意圖（`conFig`）。「星座連線」可以關掉，只看星星。
