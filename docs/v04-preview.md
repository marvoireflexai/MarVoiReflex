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

修正部分台灣口語查詢中的「我電腦裡的」「我之前做的」等殘留字串；以 Unicode 正規化比對全形、空白及連字號。常見報價單、合約、簡報等檔案語音請求進入工具路由。仍需先授權搜尋範圍；不繞過敏感資料、唯讀與路徑驗證。同一授權範圍重啟時保留既有 metadata 索引，背景更新以 upsert 方式補充新檔案與更新過的檔案；完整掃描才清理舊索引。通話頁可直接經明確確認啟用個人搜尋。完整文件內容語意索引、跨磁碟長期監控及大規模圖片索引尚待完成。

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
