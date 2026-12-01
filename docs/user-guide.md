# MarVoiReflex 使用指南｜v0.4.3 / v0.4.2

目前提供 Windows x64、Intel Mac **v0.4.3**，及 Apple Silicon **v0.4.3 備用執行環境／v0.4.2 原生版**的本機唯讀搜尋。

**[查看最新下載與安裝說明](downloads.md)** ／ [最新發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/latest)

## 快速開始

1. 在[下載與安裝說明](downloads.md)選擇符合電腦架構的 ZIP，完整解壓縮。
2. Windows 執行 `Start-MarVoiReflex-Preview.cmd`；Mac 保留整個資料夾內的 .app、web 與啟動腳本，執行 `MarVoiReflex-Install.command`；Apple Silicon v0.4.3 備用版則執行 MarVoiReflex-ARM64-Start.command（尚未實機驗收，不是 .app）。
3. 依提示同意下載並校驗模型。Windows 約 775 MB；Mac 約 1.05 GB，兩者皆不需要 API Key 或另外安裝 Python。
4. 在任務頁明確授權本機檔案搜尋，再選擇建立圖片內容索引；索引完成的內容即可用於圖片、OCR 文字與參考 LOGO 搜尋。

此版專注唯讀檔案與圖片搜尋，使用 SenseVoice 辨識和 Breeze2 神經語音回覆。一般聊天、分類搬移屬於下方舊版流程；新版不會以舊版更新包覆蓋現有安裝。下載來源、功能範圍與驗證限制請以[當前安裝說明](downloads.md)及對應版本的發行紀錄為準。

### v0.4.3 指定資料夾與結果檢視

1. 進入交辦頁，選擇「指定資料夾」，明確確認唯讀搜尋授權；可先選小型展示資料夾，不掃描其他個人照片。
2. 啟用該範圍的圖片內容索引。切回個人／原有廣域範圍時，原索引保留；Mac 不會默認索引整台磁碟。
3. 可於交辦頁底部或通話頁輸入文字送出，或用語音交辦。結果提供放大的格狀／清單區域與接近全畫面的圖片預覽。
4. 可搜尋文件、OCR 圖中文字、圖片內容與參考 Logo，並取得原始檔案；搜尋維持唯讀。撤銷授權會清除索引，原檔不變。

Apple Silicon v0.4.3 備用版僅通過靜態稽核，請先以展示模式測試。詳見[備用版說明](https://github.com/marvoireflexai/MarVoiReflex/blob/v0.4.3-macos-arm64-runtime-preview-20261202/docs/arm64-runtime-preview.md)。

## 歷史指南｜v0.3.3 Gemma 4 E2B Vision

以下保留 v0.3.3 的一鍵工具、模型及素材整理操作，適用於既有舊版安裝。新安裝請使用上方新版入口。

**[下載 Windows 一鍵安裝／啟動工具](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.3.3-search-speed-20261128/MarVoiReflex-Download-Windows.cmd)** ／ [v0.3.3 歷史發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.3.3-search-speed-20261128)

此版本預設使用 Gemma 4 E2B IT QAT Q4_0 及視覺 projector。首次需下載 App、3.35 GB 語言權重和 0.99 GB 視覺權重，合計約 5.06 GB（含任務修正包）。模型由 Google 官方來源下載，校驗 SHA-256 後放置到正確位置。無需 GitHub 帳號、API Key、獨顯、另外安裝 Python 或 Node.js。

1. 下載並雙擊 MarVoiReflex-Download-Windows.cmd。
2. 下載完成會自動開啟本機瀏覽器介面。再次雙擊工具可啟動現有安裝。從 v0.2.0 或 v0.2.1 更新時請先關閉 App，再執行新版工具；已安裝的模型與使用者資料會保留。
3. 進入任務模式，按新增素材匯入 PNG／JPEG／WebP 或 TXT／MD。
4. 輸入「找出有汽車的照片」或「找出紅色背景的素材」來搜尋圖片內容，無須依靠檔名。
5. 要依檔案類型整理時，輸入「整理全部圖片，先給我預覽」，核對計畫並按確認。

語音任務辨識後自動處理；低信心時請使用者重說，搜尋結果直接顯示在通話畫面。工作區搬移仍須檢視預覽並按確認。圖片搜尋的複核結果不一致時會列為需確認。

## 成果展示模式

先完成新版安裝／更新並關閉原本 App，再執行 [成果展示啟動工具](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.3.3-search-speed-20261128/MarVoiReflex-Presentation.cmd)。每次建立獨立的合成素材 session，不讀取個人磁碟。詳細流程及驗收見[成果發表驗收計畫](presentation-readiness.md)。

## 圖片搜尋進度與停止

圖片搜尋時顯示已辨識數量、符合數量及快取重用數量；可按「停止搜尋」，待當前推論完成後停止。取消會保留輸入指令。若需清除當前工作階段快取，可在任務頁輸入「清除圖片辨識快取」。確定結果仍須兩次模型判斷一致，需確認項目不是確定命中。詳見[驗證方法](testing/search-responsiveness.md)。

## 免匯入本機搜尋

任務頁按「啟用個人檔案搜尋」即可索引個人資料夾；需要固定或外接磁碟時，確認「擴及本機磁碟」。索引完成後直接以檔名、類型、修改日期或圖片內容搜尋。結果卡可直接開啟支援格式的原檔、下載原始檔案（單檔最多 128 MiB）、預覽圖片或文字；不必再尋找資料夾。新檔案可透過「更新索引」重新掃描；「停用並清除索引」撤銷授權。檔案操作仍限已匯入工作區，需明確指定並確認。請參考[完整範圍與限制](releases/2026-11-28-local-search.md)。

## 環境與限制

- Windows 10/11 x64，建議至少預留 12 GB 磁碟空間。CPU 模式、4 執行緒，4096 context。
- 本機 UI 使用 Chrome／Edge 等現代瀏覽器；避免原生 WebView2 白畫面。原生視窗為選用的 --native 模式。
- 語音辨識使用 faster-whisper small INT8；朗讀須有 Windows 中文 SAPI 語音。
- 圖片內容搜尋單次最多 40 張；不支援指定路徑或複合日期條件。辨識結果不會自動搬移檔案。
- 32GB 桌機的驗證結果尚不能代表 8GB 記憶體裝置、其他硬體配置及受管理的 Windows 環境之相容性。受管理電腦須遵守管理員的執行及網路政策。

安裝工具 r2 將新 App 安裝在 LocalAppData/MVR/a-XXXXXXXX 短路徑，下載快取仍在 LocalAppData/MarVoiReflex/20261128-E2B/downloads。舊安裝仍可辨識，不必重新下載已校驗的權重。資料在各安裝目錄的 Data-MarVoiVoice；舊安裝不會被覆寫。若網路受限，請檢查安裝日誌並聯絡管理員。不要公開 connection.json（含本機連線權杖）。

## 手動下載

下方完整 ZIP 為 v0.2.0 基礎安裝包；建議優先使用 v0.3.3 一鍵工具，會自動套用修正並校驗。手動安裝基礎版後，若非標準安裝目錄，需將 v0.3.3 搜尋反應速度更新包內 files/ 的 4 個檔案依原相對路徑套用；操作前先關閉 App、備份原始程式檔並核對 SHA-256，勿覆蓋使用者資料。

1. 從 [基礎發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.2.0-e2b-20261128) 下載 MarVoiReflex-Gemma4-E2B-Windows-x64.zip 並完整解壓。
2. 從 [Google 官方 Gemma 4 E2B QAT GGUF](https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf) 下載 gemma-4-E2B_q4_0-it.gguf 及 gemma-4-E2B-it-mmproj.gguf。
3. 將兩個檔案放入 MarVoiReflex/assets/gemma4-e2b，保留 runtime 子資料夾及其他所有檔案。
4. 雙擊 MarVoiReflex.exe。

完整校驗碼、版本限制與驗證結果見[本次發行紀錄](releases/2026-11-28-presentation.md)。舊版 MiniCPM5-2B 僅作為[歷史版本](releases/2026-10-31.md)保留。
