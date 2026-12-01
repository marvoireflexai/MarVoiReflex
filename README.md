# MarVoiReflex

**結合 Agentic AI 的數位行銷工作流程語音助理**

國立臺北大學｜數位行銷進修學士學位學程｜專題製作（N4072）

指導教授：戴敏育

MarVoiReflex 協助小型商家的社群行銷人員，以中文語音或文字搜尋活動圖片、文案等素材。**目前提供 Windows／Intel Mac v0.4.3、Apple Silicon v0.4.3 備用版及 v0.4.2 原生版 的唯讀搜尋預覽**，包含圖片內容索引、OCR 與參考 Logo 比對。

支援 **Windows x64、macOS Apple Silicon 與 Intel，採本機 CPU 推論**。8GB 實機、實體麥克風與大型私人資料庫仍需進一步驗證。

## 下載最新版

**[最新發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/latest)** ｜ [完整下載與安裝說明](docs/downloads.md)

| 平台 | 直接下載 | ZIP 大小 |
| --- | --- | --- |
| Windows x64 | [Windows v0.4.3](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-presentation-20261202/MarVoiReflex-v0.4.3-presentation-Windows-x64.zip) | 359.6 MB |
| macOS Apple Silicon | [v0.4.3 備用執行環境](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-macos-arm64-runtime-preview-20261202/MarVoiReflex-v0.4.3-macOS-ARM64-Runtime-Preview.zip) | 189.5 MB |
| macOS Apple Silicon | [Mac arm64 v0.4.2 原生版](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.2-macos-arm64-b02619a/MarVoiReflex-v0.4.2-macOS-arm64.zip) | 165.1 MB |
| macOS Intel | [Mac x86_64 v0.4.3](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-macos-x86_64-8671178/MarVoiReflex-v0.4.3-macOS-x86_64.zip) | 202.6 MB |

Windows 與 Intel Mac v0.4.3 新增指定資料夾搜尋、放大檔案結果工作區、格狀／清單檢視及文字交辦欄；保留原有語音、圖片辨識、OCR 與 Logo 比對功能。Intel Mac v0.4.3 已通過封裝與 macOS 14 最低版本靜態稽核；Apple Silicon v0.4.3 原生 .app 因 ARM64 runner 容量不足尚未完成；已另外發布附原生 CPython 的 v0.4.3 備用版（靜態稽核通過，尚未實機驗收），保留 v0.4.2 原生版。

### Windows 啟動

1. 下載 Windows ZIP，完整解壓縮到一個新資料夾。
2. 執行 `Start-MarVoiReflex-Preview.cmd`。語音與 SigLIP2 模型會在同意後另行下載並校驗，約 775 MB；OCR 模型已包含在 ZIP。
3. 在工作面板授權本機檔案搜尋，再開啟圖片內容索引。

v0.3.3 的舊 CMD 安裝工具仍會安裝舊版；升級至 v0.4.3 請使用上方 ZIP。

### Mac 啟動

1. 依 Mac 晶片下載 Apple Silicon 或 Intel ZIP，完整解壓縮。
2. 保留 `.app`、網頁與指令檔在同一資料夾，執行 `MarVoiReflex-Install.command`。
3. 同意下載並校驗約 1.05 GB 的模型，再於工作面板授權本機檔案及圖片內容索引。

Apple Silicon v0.4.3 備用版請執行 MarVoiReflex-ARM64-Start.command（不是 .app）；附原生 CPython、36 個校驗依賴，不需另外安裝 Python。該版未在 Mac 實機執行，使用獨立資料目錄。原生 Mac .app 採 ad-hoc 簽署，尚未經 Apple 公證。

[備用版安裝說明](https://github.com/marvoireflexai/MarVoiReflex/blob/v0.4.3-macos-arm64-runtime-preview-20261202/docs/arm64-runtime-preview.md) ｜ [原生 ARM64 建置紀錄](https://github.com/marvoireflexai/MarVoiReflex/actions/runs/46716273102) ｜ [v0.4.3 開發原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/feature/v0.4.3-presentation)

[Apple Silicon 發布與驗證報告](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.2-macos-arm64-b02619a) ｜ [Intel 發布與驗證報告](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.4.3-macos-x86_64-8671178)

### 核心功能

- 持久化圖片內容索引與完整索引排序，每頁顯示 50 筆結果。
- RapidOCR 圖片文字搜尋與 SIFT 參考 Logo 比對。
- 中文語音／文字搜尋，結果可預覽、開啟或下載原始檔案。
- v0.4.3 支援指定資料夾隔離、獨立索引與保留原廣域索引；放大結果工作區、格狀／清單，以及交辦與通話頁文字輸入。
- 本機檔案搜尋與圖片索引須由使用者明確授權；可撤銷授權。
- [v0.4.3 Windows 封裝驗收](https://github.com/marvoireflexai/MarVoiReflex/blob/867117896e90cb0590965ad9c5bcd56d193d6c7e/docs/evidence/v043-presentation-20261202.json)；[Intel Mac 驗收紀錄](https://github.com/marvoireflexai/MarVoiReflex/actions/runs/46711038366)；Apple Silicon 備用版只有靜態稽核。

此版本為唯讀搜尋預覽，未開放檔案搬移。封裝驗證使用受控測試資料；驗證範圍與麥克風驗收方式見[下載與安裝說明](docs/downloads.md)。

若 macOS 14 無法開啟，請下載 [Mac 啟動相容性診斷工具](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.4.3-presentation-20261202/MarVoiReflex-Mac-Compatibility.zip)，將其中的 .command 放在完整解壓後的 .app 旁執行，提供診斷報告。工具只使用合成展示素材，不讀取私人檔案或變更安全設定。

## 歷史版本與研究原型

以下保留較早的功能、研究與展示紀錄。最新版本的下載、模型與操作方式以[目前安裝說明](docs/downloads.md)為準。

### 多引擎本機語音架構（歷史原始碼研究）

已加入 Moonshine Mandarin 增量辨識、Whisper 複核、Silero VAD、選用 Gemma 4 E4B 路由與 E2B 備援、逐句語音合成及本機素材索引。開發環境實測及啟用方式見[多引擎語音架構](docs/local-voice-pipeline.md)。v0.3.0 標準 Windows 封裝提供本機搜尋與基礎離線引擎；選用語音及向量權重另行配置。

### 免匯入本機搜尋（歷史版本）

使用任務頁的本機搜尋授權，直接找出目前帳號可讀取的原始檔案，支援檔名、類型、修改日期及分批圖片內容辨識。首次需建立索引，可撤銷授權並清除索引。原始磁碟檔案僅供唯讀搜尋；詳細範圍、限制及測試見[本機搜尋發行紀錄](docs/releases/2026-11-28-local-search.md)。

## 歷史操作展示（2026-10-31）

[![素材分類預覽，點擊開啟影片](docs/images/demo-material-preview.png)](docs/demo/MarVoiReflex-Material-Task-20261031.mp4)

[觀看 MP4](docs/demo/MarVoiReflex-Material-Task-20261031.mp4)／[GitHub 影片下載](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/demo-20261031)／[操作紀錄](docs/demo.md)

2026-10-31 實際操作 Windows App，輸入「整理本週的圖片與文案，先給我預覽。」系統列出兩份素材，經畫面確認後完成分類並逐檔驗證；上週文案與 CSV 保持原位。影片長約 3 分 42 秒，無聲、原速，保留操作與等待過程。

2026-10-31 歷史展示採合成素材、中文文字輸入與 MiniCPM5-2B CPU 模式，未代表 v0.4.2 的功能範圍。8GB 實機與語音操作的測試狀態見[技術驗證紀錄](docs/testing/feasibility.md)。

## 歷史原型功能狀態

| 功能 | 狀態 |
|---|---|
| 聊天與任務分流 | 已實作；聊天模式獨立於檔案操作 |
| 素材匯入、清單與搜尋 | 已實作；操作範圍限定授權工作區 |
| 圖片內容搜尋（Gemma 4 E2B） | 已實作；依圖片內容辨識，單次最多 40 張，不依檔名 |
| 活動名稱、圖片／文案與日期篩選 | 已實作基本流程；日期依檔名判定 |
| 分類預覽、畫面確認、搬移與驗證 | 已實作；分類至圖片／文案資料夾 |
| 取消、同名檔及越界處理 | 已實作基本控制；完整案例驗證待完成 |
| 語音辨識與回覆 | 已整合 faster-whisper-small INT8 與 Windows SAPI |
| 指定 App／瀏覽器啟動 | 開發規劃中 |
| 自動發文與跨平台帳號操作 | 後續擴充項目 |

截至 2026-10-31，既有打包版通過 **17 項特定技術檢查**，涵蓋原生視窗、CPU 運行與部分素材操作流程。完整任務、真人語音及 8GB 實機測試另行規劃，詳見[技術驗證紀錄](docs/testing/feasibility.md)。

## 專案文件

- [研究需求與驗收對照](docs/requirements.md)
- [成果資料與驗證進度](docs/project-readiness.md)
- [研究簡報 PPTX](docs/presentation/MarVoiReflex-Revision-20261031.pptx)／[簡報說明](docs/presentation/outline.md)
- [研究定位與現有工具比較](docs/project-positioning.md)
- [MVP 功能規格](docs/mvp-spec.md)／[系統架構與工作流程](docs/architecture.md)
- [測試案例規劃](docs/testing/50-cases.md)／[CSV](docs/testing/50-cases.csv)
- [使用者研究方法](docs/testing/user-study.md)／[需求訪談規劃](docs/interviews.md)
- [商業模式畫布](docs/business-model.md)／[系統展示與操作紀錄](docs/demo.md)
- [團隊成員與分工](docs/team.md)／[16 週開發計畫](docs/roadmap.md)
- [成果交付規劃](docs/deliverables.md)／[開發議題與里程碑](docs/github-tracking.md)

## 團隊成員

| 職務 | 姓名 | 主要分工 | 聯絡方式 | 個人網站 |
|---|---|---|---|---|
| 組長 | 唐丞佑 | 規劃進度、整合成果 | [yo20ywork@gmail.com](mailto:yo20ywork@gmail.com) | [danieldowork.com](https://danieldowork.com) |
| 組員 | 劉邦昱 | 語音輸入與語音回覆 | [xvxxeo@gmail.com](mailto:xvxxeo@gmail.com) | [xvxxeo.github.io/xvxxeo/](https://xvxxeo.github.io/xvxxeo/) |
| 組員 | 劉芮妘 | 畫面資訊與結果確認 | [llrayunn@gmail.com](mailto:llrayunn@gmail.com) | [311259005.github.io](https://311259005.github.io) |
| 組員 | 李心愉 | 理解指令、整理研究資料 | [omary389520@gmail.com](mailto:omary389520@gmail.com) | [cyrrxin7.github.io](https://cyrrxin7.github.io) |

## 舊版開發環境與啟動

需要 Windows 11 x64、Python 3.12、WebView2，以及完整 CPU App 的執行資產，包括語言模型、ASR 模型、llama-server 與 Node／MCP。以下步驟對應舊版原始碼與其執行資產；v0.4.2 ZIP 使用上方啟動方式。舊版詳細步驟見[開發與打包說明](docs/development.md)。

在 PowerShell 切換至倉庫目錄後執行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/configure_runtime.py --app-root 'D:\Path\To\FullApp' --check-hash
.\.venv\Scripts\python.exe scripts/build_ui.py
.\.venv\Scripts\python.exe src/main.py
```

`--app-root` 指向含 `assets` 子目錄的完整 App。設定儲存於本機 `app-link.json`；開發資料預設儲存於 `.local-data/`，也可透過 `CROSSGEN_DATA_DIR` 指定獨立目錄。

## 專案結構

```text
src/       模型服務、安全控制器、語音與原生視窗
ui/        HTML、CSS、圖示、字型與互動元件
web/voice/ App 前端與語音控制器
runtime/   MCP bridge、元件版本與模型校驗資訊
scripts/   UI 建置、執行設定、Windows 打包與文件檢查
docs/      研究規格、系統設計、測試方法與驗證紀錄
```

## 授權與相關專案

原始程式授權條款見 [LICENSE](LICENSE)，第三方來源與授權見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

前期開發紀錄：[GhostReflex_System](https://github.com/yo20ywork-max/GhostReflex_System)。目前版本資訊見[最新發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/latest)，舊版資訊見[歷史發行紀錄](docs/releases/2026-11-28.md)。
