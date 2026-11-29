# MarVoiReflex

**結合 Agentic AI 的數位行銷工作流程語音助理**

國立臺北大學｜數位行銷進修學士學位學程｜專題製作（N4072）

指導教授：戴敏育

MarVoiReflex 協助小型商家的社群行銷人員，以中文語音或文字搜尋與整理活動圖片、文案等素材。系統顯示分類預覽，經使用者確認後執行搬移，並核對處理結果。

開發目標為 **Windows、CPU、8GB 記憶體、無獨顯**。目前已於 31.76GiB 記憶體主機完成 CPU 模式的特定技術檢查，8GB 實機驗證列於後續測試規劃。

## v0.4.2 核心重構（持久圖片索引與 OCR／LOGO 預覽）

本次加入 SenseVoice 快速唯讀語音搜尋、Breeze2 神經語音、自然語言檔名、文件內容、SigLIP 2 持久圖片內容索引、OCR、參考 LOGO 及真人麥克風驗收工具、自適應 CPU 執行緒，以及不載入 Gemma/MCP 的快速唯讀預覽。Windows Python 3.12 使用者可雙擊 scripts/Start-Search-Preview.cmd。完整模式仍支援原有模型資產，且尚未全面驗收。現有 v0.3.3 安裝包尚未包含這些更新；Windows 獨立唯讀預覽請見 Releases 的 prerelease。請見 [v0.4 開發預覽](docs/v04-preview.md)。

## macOS 預覽版｜Apple Silicon / Intel

**[Mac 版本下載（Releases）](https://github.com/marvoireflexai/MarVoiReflex/releases)** ｜ [原生建置進度](https://github.com/marvoireflexai/MarVoiReflex/actions/workflows/macos-preview.yml) ｜ [安裝說明與原始碼](https://github.com/marvoireflexai/MarVoiReflex/tree/feature/macos-preview)

ARM64 與 Intel x86_64 分別建置、驗收及發布；通過該架構的凍結程式測試後才會出現對應的 macOS ZIP 預覽版。若 Releases 尚無該架構的安裝包，表示仍在建置或驗收，請勿下載 Windows CMD 於 Mac 執行。Mac 版以 Gemma 4 E2B Vision 本機 CPU 推論為基礎，目標 macOS 14+。預覽版不取代 Windows 正式發行版。

## 下載與啟動｜Gemma 4 E2B Vision

**[下載 Windows 一鍵安裝／啟動工具（CMD）](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.3.3-search-speed-20261128/MarVoiReflex-Download-Windows.cmd)** ／ [新版發行頁面](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/v0.3.3-search-speed-20261128)

目前預設模型為 **Gemma 4 E2B IT QAT Q4_0 + 視覺 projector**。不需要 API Key 或獨顯。首次下載約 5.06 GB，請預留至少 12 GB 磁碟空間。

1. 下載並雙擊 CMD，工具自動下載與校驗 App、Google 官方模型及視覺權重。
2. 下載完成自動開啟本機瀏覽器介面，不再預設依賴 WebView2。
3. 在任務模式匯入圖片，輸入「找出有汽車的照片」或「找出紅色背景的素材」。即使檔名無關，也能依圖片內容辨識。
4. 使用「整理全部圖片，先給我預覽」進行分類，畫面確認後才搬移。

支援 Windows x64 純 CPU。32GB 桌機測試與 8GB／跨電腦相容性限制見[發行紀錄](docs/releases/2026-11-28-presentation.md)。操作方式見[使用指南](docs/user-guide.md)。舊 MiniCPM5-2B 下載僅保留在[歷史版本](docs/releases/2026-10-31.md)。

**安裝工具 r2：** 修正 Windows 長路徑解壓相容性，新安裝採短路徑並沿用既有下載快取。

**v0.3.3 更新：** 圖片搜尋使用精簡判定與雙重複核、工作階段快取、實際進度及停止控制。三張合成圖首次搜尋約 11.5–11.6 秒，重複相同條件約 0.076 秒（受控測試）。[效能驗證](docs/releases/2026-11-28-search-speed.md)。

**v0.3.2 更新：** 新增獨立成果展示模式、圖片縮圖及一般聊天的檔案任務路由；[展示啟動工具](https://github.com/marvoireflexai/MarVoiReflex/releases/download/v0.3.3-search-speed-20261128/MarVoiReflex-Presentation.cmd)（需先安裝最新版）。[成果發表驗收計畫](docs/presentation-readiness.md)。

**v0.3.1 更新：** 通話中的語音指令直接處理，不需再次送出；結果卡可開啟原檔、下載或預覽。改動工作區檔案仍須確認。

**v0.3.0 更新：** 既有標準安裝可重新執行新版下載工具，只需約 21 MB 更新包。任務頁一次性啟用個人檔案搜尋或擴及本機磁碟，即可直接搜尋原始檔案，無須匯入。

## 多引擎本機語音架構（原始碼更新）

已加入 Moonshine Mandarin 增量辨識、Whisper 複核、Silero VAD、選用 Gemma 4 E4B 路由與 E2B 備援、逐句語音合成及本機素材索引。開發環境實測及啟用方式見[多引擎語音架構](docs/local-voice-pipeline.md)。v0.3.0 標準 Windows 封裝提供本機搜尋與基礎離線引擎；選用語音及向量權重另行配置。

## 免匯入本機搜尋

使用任務頁的本機搜尋授權，直接找出目前帳號可讀取的原始檔案，支援檔名、類型、修改日期及分批圖片內容辨識。首次需建立索引，可撤銷授權並清除索引。原始磁碟檔案僅供唯讀搜尋；詳細範圍、限制及測試見[本機搜尋發行紀錄](docs/releases/2026-11-28-local-search.md)。

## 操作展示

[![素材分類預覽，點擊開啟影片](docs/images/demo-material-preview.png)](docs/demo/MarVoiReflex-Material-Task-20261031.mp4)

[觀看 MP4](docs/demo/MarVoiReflex-Material-Task-20261031.mp4)／[GitHub 影片下載](https://github.com/marvoireflexai/MarVoiReflex/releases/tag/demo-20261031)／[操作紀錄](docs/demo.md)

2026-10-31 實際操作 Windows App，輸入「整理本週的圖片與文案，先給我預覽。」系統列出兩份素材，經畫面確認後完成分類並逐檔驗證；上週文案與 CSV 保持原位。影片長約 3 分 42 秒，無聲、原速，保留操作與等待過程。

2026-10-31 歷史展示採合成素材、中文文字輸入與 MiniCPM5-2B CPU 模式；目前新版預設 Gemma 4 E2B Vision。8GB 實機與語音操作的測試狀態見[技術驗證紀錄](docs/testing/feasibility.md)。

## 功能狀態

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

| 職務 | 姓名 | 主要分工 | 聯絡方式 |
|---|---|---|---|
| 組長 | 唐丞佑 | 規劃進度、整合成果 | [yo20ywork@gmail.com](mailto:yo20ywork@gmail.com) |
| 組員 | 劉邦昱 | 語音輸入與語音回覆 | [xvxxeo@gmail.com](mailto:xvxxeo@gmail.com) |
| 組員 | 劉芮妘 | 畫面資訊與結果確認 | [llrayunn@gmail.com](mailto:llrayunn@gmail.com) |
| 組員 | 李心愉 | 理解指令、整理研究資料 | [omary389520@gmail.com](mailto:omary389520@gmail.com) |

## 開發環境與啟動

需要 Windows 11 x64、Python 3.12、WebView2，以及完整 CPU App 的執行資產，包括語言模型、ASR 模型、llama-server 與 Node／MCP。執行資產可從上方 Windows 發行檔案取得。詳細步驟見[開發與打包說明](docs/development.md)。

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

前期開發紀錄：[GhostReflex_System](https://github.com/yo20ywork-max/GhostReflex_System)。目前版本資訊見[發行紀錄](docs/releases/2026-11-28.md)。

### macOS v0.4.2 快速搜尋預覽

Apple Silicon／Intel 專屬原生 .app，移植 v0.4.2 的神經語音、持久圖片索引、OCR、參考 LOGO 及文件搜尋。原生 CI 驗收通過後，對應版本會出現在 [GitHub Releases](https://github.com/marvoireflexai/MarVoiReflex/releases)。[原生建置與驗收紀錄](https://github.com/marvoireflexai/MarVoiReflex/actions/workflows/macos-v042-preview.yml)｜[Mac 安裝及限制](docs/macos-search-preview.md)。此為唯讀搜尋預覽，與既有 v0.3.3 Mac 完整模式不同；Windows 版本不變。
