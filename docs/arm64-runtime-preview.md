# MarVoiReflex v0.4.3 Apple Silicon 本機執行環境備用預覽

這不是已驗收的 PyInstaller .app，也不是 v0.4.2 安裝包改名。它包含 v0.4.3 原始碼、原生 arm64 CPython 3.12.16 與已下載且鎖定雜湊的 Python 套件，可在 ARM64 Mac 上以本機直譯器執行。GitHub 原生 .app 建置因 runner 容量不足尚未完成，因此提供此獨立備用測試路徑。

1. 只適用 Apple Silicon（M 系列）macOS 14 或更新版本。Intel 使用已發布的 v0.4.3 Intel 安裝包。
2. 完整解壓縮 ZIP 到可讀寫資料夾，保留所有檔案。
3. 在 Finder 開啟 MarVoiReflex-ARM64-Start.command，依 macOS 個別安全提示處理。也可在原生 Terminal 輸入 /bin/bash 加一個空格，將該 .command 拖入後按 Return。不要停用 Gatekeeper。
4. 依提示同意建立本機執行環境。隨附套件會從 ZIP 離線安裝，不需要另裝 Python 或管理員權限。之後經同意下載並校驗約 1.05 GB 模型。留足至少 4 GB 可用磁碟空間。
5. 預設使用獨立資料目錄 ~/Library/Application Support/MarVoiReflex/ARM64RuntimePreview，不會刪除或覆蓋舊版 App／索引。先於交辦頁明確授權指定資料夾，再啟用圖片索引。可另外執行 MarVoiReflex-ARM64-Microphone.command 進入合成素材展示模式。
6. 若失敗，保留 Terminal 中的實際錯誤訊息（先遮蔽私人路徑），以便診斷。

此預覽使用本機 CPU、唯讀搜尋及本機瀏覽器。來源與雜湊見 wheel-manifest.json、requirements.lock、PACKAGE-SHA256.txt 及 build-evidence.json。Python Build Standalone 來源 https://github.com/astral-sh/python-build-standalone/releases/tag/20261110；各 wheel 自 PyPI 官方套件來源下載，保留原套件授權檔。語音和 SigLIP2 模型未隨 ZIP 分發，由使用者同意後向上游下載。

驗證限制：已對套件依賴、相容 wheel 標籤、原始檔案雜湊、封裝內 Mach-O ARM64 最低版本及啟動腳本做靜態檢查。v0.4.3 核心功能已於 Windows／Intel Mac 受控測試；此備用執行環境尚未在 Apple Silicon 實機執行，macOS 14 的故障原因也仍待實機診斷。不能保證首次啟動或模型推論成功，並不取代已驗收的 v0.4.2 Apple Silicon .app。
