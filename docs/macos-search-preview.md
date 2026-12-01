# MarVoiReflex v0.4.2 macOS 快速搜尋預覽

基於 Windows v0.4.2 核心。目標 macOS 14+，分別建置 Apple Silicon (arm64) 與 Intel (x86_64) 原生 .app。只有該架構的凍結應用、實際模型及瀏覽器驗收通過，才會建立對應 GitHub 預發行版；實際 runner 版本以附帶 validation JSON 為準，不宣稱已驗證所有 macOS 14+ 實機。

## 安裝

1. 「關於這台 Mac」確認晶片架構並下載對應 ZIP。
2. 完整解壓，將整個資料夾放在有讀寫權限的位置，保留 .app、web、.command 與下載腳本在同一資料夾。
3. 雙擊 MarVoiReflex-Install.command，依提示同意下載約 1.05 GB 語音及視覺權重。每個模型以固定 SHA-256 驗證；OCR 權重已隨 RapidOCR 套件提供。
4. 啟動工具開啟本機瀏覽器；使用通話時才向瀏覽器及 macOS 申請麥克風權限。不需 Python、API Key、Windows 虛擬機或 Rosetta（正確架構版本）。
5. 前往任務頁，明確授權個人資料夾搜尋，再選擇建立圖片內容索引，開始在授權範圍內背景索引。可於索引完成前使用已有部分。

預覽版使用 ad-hoc 簽署，未取得 Developer ID 簽署及 Apple 公證。遵循 macOS 安全提示；不要求停用 Gatekeeper 或變更全域安全設定。如系統阻擋，確認 GitHub 來源和 ZIP SHA-256，依系統允許的個別 App 核准流程處理。

## 功能

- SenseVoice Small INT8 中文語音交辦，Breeze2-VITS 台灣華語神經語音，不使用 SAPI 或 macOS say。
- 檔名、類型、日期，以及 PDF、DOCX、XLSX、PPTX、TXT、CSV、MD 文字內容搜尋。
- SigLIP 2 INT8 圖片內容搜尋；選擇持久索引後可跨次啟動重用，對整個已索引圖庫計算相關程度，每頁 50 個結果。
- RapidOCR 圖片文字辨識；裁切 LOGO 參考圖上傳、SIFT 幾何及整體圖案複核；圖片縮圖與逐位元組原始檔案下載。
- Finder 原檔開啟及顯示位置。尊重 macOS 檔案權限；只搜尋桌面、下載、文件、圖片、影片、音樂等已授權且系統允許的個人資料夾。不掃描整個家目錄、其他帳號、系統 Library、掛載磁碟、照片圖庫套件、連結或敏感檔案，不要求完整磁碟存取。
- 資料及索引位於 ~/Library/Application Support/MarVoiReflex/SearchPreview，撤銷授權清除索引。外部檔案唯讀。
- 另有 MarVoiReflex-Microphone.command 開啟隔離合成素材與五題使用者操作驗收。匯出文字、任務結果與延遲，不匯出音訊。

## 限制

這是 v0.4.2 唯讀搜尋預覽的 Mac 移植，不包含一般聊天、素材搬移、任意圖片描述、GPU/Metal 推論或 Apple Photos 相簿 API。圖片辨識結果是相關候選，不是保證的品牌身分；索引未完成可能漏找。預設 CPU；macOS 14、實體 Mac、8GB RAM、真人麥克風、實際 Finder 點擊與大型圖庫尚須實機驗證。CI 使用原生架構的 GitHub hosted macOS runner 及隔離測試素材；不宣稱真人語音成功率。

## 建置與測試

原生 Python 3.12 macOS 安裝 requirements-macos-search-preview.txt，另執行 python -m playwright install chromium。執行 python scripts/build_macos_search_preview.py。固定上游模型權重只在測試時下載；OCR 套件模型與第三方授權留於 App，語音、SigLIP2 權重及測試字型不包入 ZIP。每架構獨立驗收與發布；Windows 正式版不受影響。

### 前幾輪 CI 診斷（2026-11-30）

第二輪兩種架構均通過原生封裝及權重校驗，Intel 的文件／原檔／神經語音通過，之後啟動逾時。第三輪修正 console bootloader 及唯一隔離工作階段後，ARM64 實際完成啟動與模型推論，但隨機合成音訊的「文案」誤辨為「話」，任務失敗（保留原始 Actions run 46321641410）。後續以固定合成音檔測試 ASR 任務，另要求實際 Breeze2 回覆及有效 WAV，避免把隨機 TTS 輸入視為可重現測試；此為受控平台回歸，不代表真人辨識率或隨機合成語音全部正確。

Intel ONNX Runtime 1.23.2 的 ConvInteger 核心不支援原 INT8 視覺編碼器（run 46321641410），故 macOS 改用同一 SigLIP 2 上游 FP32 視覺編碼器及 INT8 文字編碼器；Windows 版本不變。圖像向量版本獨立標記，避免錯誤重用。首次下載約 1.05 GB。

FP32 與 INT8 向量分數有差異。紅色背景測試素材在 Windows 的 FP32 驗證中仍為唯一相關候選，但 margin 0.007，未達確定候選的 0.012 門檻，保留「需確認」標示，不調低判定門檻。其餘汽車、花朵及不存在的狗仍須符合原驗收條件。

## v0.4.3 macOS 14 目標相容性
macOS 15 原生 runner 建置，所有封裝 Mach-O 的最低系統版本須 <=14.0，Info.plist 宣告 14.0。此為靜態相容性門檻，不等於實際 macOS 14 驗收；GitHub 已於 2026-11-02 退役 macOS 14 runner。改用硬體架構判斷、完整性檢查、下載驗證及失敗診斷。若無法啟動，執行 MarVoiReflex-Diagnose.command，確認後提供生成的診斷報告；不需停用 Gatekeeper、完整磁碟存取或上傳私人照片。Safari 音訊採樣率及 AudioWorklet 失敗增加備援。
