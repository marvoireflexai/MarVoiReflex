# MarVoiReflex v0.4 核心重構｜開發預覽

本分支針對實際使用者回報的語音辨識失敗、找不到檔案、速度慢及機器朗讀聲進行第一階段修復。**這是原始碼開發預覽，不是已驗收的正式安裝版本。** 目前正式安裝仍為 v0.3.3；不要以合成語音或測試檔案的結果聲稱真人成功率。

## 本機神經語音

- 新增 Breeze2-VITS-ONNX（台灣華語）本機推論，使用 sherpa-onnx。
- 不再預設使用 SAPI；未安裝神經模型時保留文字回覆並顯示提示。若需要舊版語音，需明確設定 MARVOI_ALLOW_SAPI=1。
- 權重來源：https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx 。原廠模型卡未明列授權，使用前請確認上游條款；本專案不轉載權重。
- 可在已安裝標準版資產的 Windows Python 3.12 開發環境執行：
  ```powershell
  python -m pip install -r requirements-voice-v04.txt
  python scripts/setup_voice_v04.py --app-root "C:\path\to\FullApp" --tts --asr turbo
  python scripts/configure_runtime.py --app-root "C:\path\to\FullApp" --check-hash
  python scripts/build_ui.py
  python src/main.py
  ```
  如裝置記憶體較低，可先使用 --asr none 保留既有 Whisper Small，或選 medium。安裝器為明確下載步驟，正常推論保持離線。
  打包前需在建置環境安裝 requirements-voice-v04.txt；權重另行配置。已安裝的 v0.3.3 EXE 不會自動取得 v0.4 功能。

## 語音輸入

調整錄音門檻、保留前段音訊、縮短自動送出前的停頓；取消雙重硬性 VAD 拒絕及兩個 ASR 結果逐字一致的要求。Whisper 最終轉錄採較小 beam，低信心才重試。若安裝 Turbo 或 Medium，優先採用較高能力模型。未確認的變更操作仍需使用者確認。

## 檔案搜尋

修正部分台灣口語查詢中的「我電腦裡的」「我之前做的」等殘留字串；以 Unicode 正規化比對全形、空白及連字號。常見報價單、合約、簡報等檔案語音請求進入工具路由。仍需先授權搜尋範圍；不繞過敏感資料、唯讀與路徑驗證。同一授權範圍重啟時保留既有 metadata 索引，背景更新以 upsert 方式補充新檔案與更新過的檔案；完整掃描才清理舊索引。通話頁可直接經明確確認啟用個人搜尋。加入 PDF、DOCX、XLSX、PPTX、TXT、MD、CSV 內容關鍵字搜尋。跨磁碟長期監控、向量語意搜尋及大規模圖片索引尚待完成。

## 效能

LLM 與 Whisper 依可用實體 CPU 核心數調整執行緒；可設定 MARVOI_CPU_THREADS 限制資源。移除 Windows 模型服務低優先級。既有模型執行檔仍為 CPU 版，尚未導入可驗證的 GPU runtime。視覺搜尋仍逐張驗證，不能宣稱已解決大圖庫效能問題。

## 驗收

執行 `python scripts/test_v04_core.py`、`python -m compileall -q src scripts`、`node --check web/voice/live.js`。完整實機驗收須包括至少兩台 Windows 電腦、真人麥克風及噪音測試、非合成檔案資料集、端到端延遲與 8GB 記憶體驗證。聲音自然度需真人試聽。本分支不更改既有正式發行下載網址。

## 2026-11-30 Windows 開發測試結果

- 三組自動回歸測試全部通過，涵蓋授權、自然語言檔名、索引更新、檔案變更與授權撤銷。
- 實際 Breeze2-VITS ONNX 合成三段音訊，單段耗時約 0.37–0.53 秒。品牌名稱及常見英文術語使用中文口語替換；尚未驗證任意中英混讀。
- 實際 Whisper Turbo INT8 在兩段合成華語、兩種音量共四次轉錄中均有輸出且未判為低信心；約 5.77–5.88 秒，仍不符合即時語音需求。不是 4 位真人或真人任務成功率。
- 完整測試：[JSON evidence](evidence/v04-core-preview-20261130.json)。
- 未進行真人麥克風、完整 EXE、真實圖庫、GPU、8GB 或 macOS 驗收。使用者可以重跑原始碼，但目前不可把本分支視為正式發布。

## 第三階段：快速唯讀搜尋預覽

- Windows 上新增 SenseVoice Small INT8（2024-07-17），來源：https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17 。僅明確唯讀搜尋可走快速辨識；非唯讀或不明確指令於完整模式使用 Whisper 複核，快速預覽拒絕修改。快速引擎未提供可信的字元信心分數，不得視為真人成功率。
- 以 `--search-only` 啟動，不載入 Gemma 或 MCP。只能搜尋授權檔名、日期、類型和文件文字；不提供自由對話、圖片內容理解、匯入或搬移。使用者可直接由通話頁確認授權。
- 內容搜尋語法：「找內容包含『春季廣告預算』的文件」（實際指令使用全形雙引號或「」）。逐批檢查最多 50 份文件，不是已完成語意向量索引。每份最多 16 MiB、PDF 前 25 頁、OOXML 部分文字，有可能漏掉掃描 PDF、加密、圖表、超限或舊二進位 Office 檔案。不讀取巨集，不修改原始檔案。
- 原始碼預覽：Windows x64 需 Python 3.12，雙擊 scripts/Start-Search-Preview.cmd 並確認上游權重下載。獨立 EXE 若成功完成驗收，則由 GitHub 預發行版另行提供，內附固定權重下載與 SHA256 校驗。權重不隨發行包重散布。
- 實際來源版 API 測試：服務與合成素材索引就緒 0.328 秒；合成語音「幫我找春季活動的文案」辨識、SQLite 查詢、神經語音完成共 1.136 秒（ASR 0.174、工具 0.004、TTS 0.777 秒）。不含前端 VAD、播放或真人麥克風，僅單次受控案例。另通過 PDF 原檔逐位元組下載、文字與內容搜尋、拒絕未授權存取及拒絕工作區變更。
- 四句合成指令中三句快速路由（0.062–0.250 秒），其中一個 PDF 關鍵字因 TTS 中文替換與 ASR 漏字不可作為精確 PDF 辨識案例；另一次將「找出」誤認成「匯出」而回退 Whisper（9.267 秒）。必須保留失敗資料。

## 封裝版驗收與限制

Windows x64 獨立唯讀預覽已完成 EXE 建置與隔離驗收。兩次語音任務伺服器端測量 3.118 秒及 0.764 秒；第二次包含瀏覽器文字輸入及模擬麥克風自動送出、檔案結果卡、無頁面錯誤。另一次模擬麥克風測試未成功，故不能宣稱穩定性或真人辨識率。完整紀錄見 docs/evidence/v04-fast-search-20261130.json。

ZIP 解壓後雙擊 Start-MarVoiReflex-Preview.cmd；首次需同意下載約 363 MB 上游語音權重，下載及啟動前驗證 SHA-256。封裝程式不含模型權重。無需預裝 Python；未簽署的開發預覽請先核對發布包 SHA-256 及來源。正式 v0.3.3 發行版保持不變。預覽只支援唯讀檔案搜尋，不是完整聊天與圖片理解版本。

## v0.4.1：圖片內容辨識

- 快速預覽增加本機多語言 SigLIP 2 INT8 視覺與文字編碼器。以圖片像素計算向量，不使用檔名推測物體。中文查詢支援物體、背景色及部分場景；輸出是相關圖片候選，而非完整圖片描述或物件存在的保證。
- 每批最多 48 張，按相關程度排序；可說「繼續搜尋」或在任務頁操作下一批。新查詢重用內容雜湊向量，工作階段最多 8192 張，重啟或撤銷授權清除快取。未提供持久全圖庫向量索引、OCR、精準品牌 LOGO 辨識或完整聊天。
- 上游： https://huggingface.co/google/siglip2-base-patch16-224 ；ONNX 量化： https://huggingface.co/onnx-community/siglip2-base-patch16-224-ONNX ，固定 revision ba1f3b0843f24bc5417d38e19c37b287d719b2f4。權重與 tokenizer 由使用者確認後下載、SHA256 校驗，不隨 ZIP 重散布。視覺資產約 412 MB；語音與視覺合計約 775 MB。
- CPU Windows 32GB 級測試電腦：隔離三張無語意檔名圖片，汽車、紅色背景、黃色花朵、缺少的狗、重複汽車五組文字查詢皆符合預期；首次含模型載入 1.624 秒，重用向量約 0.037–0.075 秒。合成語音到檔案與神經語音 API 回覆 1.578 秒。實際瀏覽器縮圖、原圖下載與位元組比對通過。
- 四張獨立公開實拍樣本（scikit-image v0.24.0）：太空人、貓、咖啡、火箭各自排名第一；太空人與火箭查詢各有一張交叉相關候選。不能用此小樣本推估整體準確率。測試腳本只下載公開樣本，不讀取使用者個人照片。
- 真實麥克風、完整私人圖庫規模、8GB、GPU、OCR 與 macOS 尚未驗收。詳見 docs/evidence/v041-visual-search-20261130.json。

封裝版修正 OpenCC 依賴衝突後，Windows EXE 五組圖片查詢、原始檔案、合成語音直達圖片結果、瀏覽器縮圖及下載測試通過。首次 1.667 秒，重用向量 0.024–0.077 秒，合成語音到神經語音回覆的伺服器端 2.921 秒。原始碼與封裝數據分列，不代表真人語音成功率。建議以乾淨的 Python 3.12 venv 及 requirements-search-preview.txt 建置，避免 OpenCC 同名套件衝突。
