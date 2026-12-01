# MarVoiReflex 下載與安裝

更新日期：2026-12-02。Windows／Intel Mac v0.4.3、Apple Silicon v0.4.3 備用版及 v0.4.2 原生版 為目前的下載版本，提供本機 CPU 的唯讀檔案與圖片搜尋預覽。

## 選擇平台

| 平台 | 下載 ZIP | 大小 | 發布與校驗資料 |
| --- | --- | --- | --- |
| Windows x64 | [Windows v0.4.3](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-presentation-20261202/MarVoiReflex-v0.4.3-presentation-Windows-x64.zip) | 359.6 MB | [發布頁](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.3-presentation-20261202) |
| macOS Apple Silicon | [v0.4.3 備用執行環境](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-macos-arm64-runtime-preview-20261202/MarVoiReflex-v0.4.3-macOS-ARM64-Runtime-Preview.zip) | 189.5 MB | [發布頁與靜態驗證](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.3-macos-arm64-runtime-preview-20261202) |
| macOS Apple Silicon | [Mac arm64 v0.4.2 原生版](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.2-macos-arm64-b02619a/MarVoiReflex-v0.4.2-macOS-arm64.zip) | 165.1 MB | [發布頁與驗證報告](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.2-macos-arm64-b02619a) |
| macOS Intel | [Mac x86_64 v0.4.3](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-macos-x86_64-8671178/MarVoiReflex-v0.4.3-macOS-x86_64.zip) | 202.6 MB | [發布頁與驗證報告](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.3-macos-x86_64-8671178) |

各發布頁的 Assets 均附 SHA-256 校驗檔。請選擇平台對應的 App ZIP；GitHub 自動提供的 Source code ZIP 是原始碼。

Windows 與 Intel Mac v0.4.3 新增指定資料夾搜尋、放大檔案結果工作區、格狀／清單檢視及文字交辦欄；保留原有語音、圖片辨識、OCR 與 Logo 比對功能。Intel Mac v0.4.3 已通過封裝與 macOS 14 最低版本靜態稽核；Apple Silicon v0.4.3 原生 .app 因 ARM64 runner 容量不足尚未完成；已另外發布附原生 CPython 的 v0.4.3 備用版（靜態稽核通過，尚未實機驗收），保留 v0.4.2 原生版。

## Windows

1. 下載 Windows x64 ZIP，完整解壓縮到新資料夾，保留包內的檔案結構。
2. 執行 `Start-MarVoiReflex-Preview.cmd`。
3. 首次使用時，同意另行下載並驗證語音與 SigLIP2 模型，約 775 MB。OCR 模型已包含在 ZIP。
4. 開啟工作面板，明確授權本機檔案搜尋；需要圖片內容、OCR 或參考 Logo 搜尋時，再開啟圖片內容索引。
5. 等待索引建立後，以中文文字或語音搜尋。結果可預覽、開啟或下載原始檔案。

### 從 v0.3.3 使用者升級

請另行下載並完整解壓縮 v0.4.3 ZIP，再使用上述啟動檔。舊的 `MarVoiReflex-Download-Windows.cmd` 安裝工具固定指向 v0.3.3，重新執行不會升級至 v0.4.3。v0.4.3 為獨立的唯讀搜尋預覽，原有 v0.3.3 可保留。

## macOS

1. 在「關於這台 Mac」確認晶片：Apple 晶片選 Apple Silicon，Intel 處理器選 Intel。
2. 下載對應 ZIP 並完整解壓縮，保留 `.app`、網頁和指令檔在同一資料夾。
3. 執行 `MarVoiReflex-Install.command`；不需自行安裝 Python 或提供 API Key。
4. 首次使用時，依提示輸入 `y`，同意下載並校驗約 1.05 GB 的模型。
5. 在工作面板授權本機檔案搜尋，並依需要啟用圖片內容索引。

Mac 包採 ad-hoc 簽署，尚未通過 Apple 公證。系統目標為 macOS 14+；本次原生建置與自動驗收在 macOS 15 執行，macOS 14 實機仍待驗證。

若 macOS 14 無法開啟，請下載 [Mac 啟動相容性診斷工具](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-presentation-20261202/MarVoiReflex-Mac-Compatibility.zip)，將其中的 .command 放在完整解壓後的 .app 旁執行，提供診斷報告。工具只使用合成展示素材，不讀取私人檔案或變更安全設定。

### Apple Silicon v0.4.3 備用執行環境

下載上表備用 ZIP（不是原生 .app），完整解壓後執行 MarVoiReflex-ARM64-Start.command；首次同意在解壓資料夾內展開原生 CPython 3.12.16、離線安裝 36 個鎖定雜湊的依賴，及下載約 1.05 GB 模型。使用獨立資料目錄，不會刪除舊版索引。214 個 ARM64 Mach-O 切片的最低版本均不高於 macOS 14.0；尚未在 Apple Silicon 實機執行，不能視為 macOS 14 問題已修復。原生 .app v0.4.3 仍待建置驗收。保留 v0.4.2 原生版。

[備用版完整說明](https://github.com/marvoireflexai/MarVoiReflex/blob/v0.4.3-macos-arm64-runtime-preview-20261202/docs/arm64-runtime-preview.md) ｜ [原生 ARM64 建置紀錄](https://github.com/marvoireflexai/MarVoiReflex/actions/runs/46716273102)

## 功能與驗證範圍

v0.4.2 包含持久化 SigLIP2 圖片索引、RapidOCR 文字辨識及 SIFT 參考 Logo 比對。搜尋會對完整索引排序，每頁呈現 50 筆。使用者可撤銷搜尋授權；此預覽版本不執行檔案搬移。

v0.4.3 Windows 與 Intel Mac 封裝介面及 API 已通過受控測試；Apple Silicon v0.4.2 原生封裝通過既有驗證，v0.4.3 備用版只有依賴、Mach-O 與封裝靜態檢查。實體麥克風、8GB 實機與大型私人資料庫仍待進一步驗證，受控資料結果不代表任意資料庫的辨識準確率。

如需自行驗收麥克風，Windows 使用 `Start-Microphone-Acceptance.cmd`，Mac 使用 `MarVoiReflex-Microphone.command`，依五項案例操作並匯出結果。

## 版本與來源

- [最新發行入口](https://github.com/marvoireflexai/MarVoiReflex/releases/latest)
- [Windows v0.4.3 原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/v0.4.3-presentation-20261202)
- [Mac Apple Silicon v0.4.3 備用版原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/v0.4.3-macos-arm64-runtime-preview-20261202)
- [Mac Apple Silicon v0.4.2 原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/v0.4.2-macos-arm64-b02619a)
- [Mac Intel v0.4.3 原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/v0.4.3-macos-x86_64-8671178)
- [使用指南與歷史功能](user-guide.md)
