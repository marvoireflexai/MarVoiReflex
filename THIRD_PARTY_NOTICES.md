# 第三方來源與授權

原始程式授權條款見 LICENSE；第三方元件及識別素材依各自授權使用。

| 元件 | 本次用途 | 來源／授權紀錄 |
|---|---|---|
| Noto Sans TC | 中英共用字型 | ui/NotoSansTC-OFL.txt；SIL OFL 1.1 |
| 國立臺北大學識別圖 | 專題展示識別 | https://new.ntpu.edu.tw/assets/logo/ntpu.svg；原始圖形；商標及識別權利屬校方 |
| MiniCPM5-2B（歷史版本） | Windows 發行包隨附 Q4_K_M 本機模型 | https://huggingface.co/openbmb/MiniCPM5-2B；保留發行包內該版本模型卡、Apache-2.0 與來源紀錄 |
| Gemma 4 E2B IT QAT Q4_0 ＋視覺 projector | 新版預設；權重由下載工具從 Google 官方來源取得，未重新散布於 App ZIP | https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf；https://ai.google.dev/gemma/terms |
| llama.cpp | Windows 發行包隨附 CPU 推論程式 | https://github.com/ggml-org/llama.cpp/blob/master/LICENSE |
| Desktop Commander | Windows 發行包隨附本機 MCP 0.3.1 | https://github.com/wonderwhy-er/DesktopCommanderMCP；依安裝版本 LICENSE，與 remote-desktop-commander 分開記錄 |
| faster-whisper / CTranslate2 | Windows 發行包隨附 CPU 語音辨識元件及模型 | https://github.com/SYSTRAN/faster-whisper / https://github.com/OpenNMT/CTranslate2；MIT |
| pywebview / pythonnet | 原生視窗橋接 | https://github.com/r0x0r/pywebview / https://github.com/pythonnet/pythonnet；依固定版本 LICENSE |
| Windows SAPI / WebView2 | Windows 安裝環境 | 使用者電腦提供；本倉庫未重新分發語音包／WebView2 runtime |

完整 App 的第三方授權資料夾應與程式一同保留。runtime/manifest.json 記錄固定版本。模型與 Windows App ZIP 隨 GitHub Release 分開提供，Node 及 Python 執行元件包含在 ZIP 內，未放入 Git 原始碼歷史；發行包不含真人錄音、聊天紀錄或連線權杖。

## 選用語音與索引元件（開發環境）

Moonshine Voice 0.1.6、Mandarin Tiny Streaming、EmbeddingGemma 300M Q4、RapidOCR ONNX Runtime 的程式及模型依各上游條款使用；參考 [多引擎語音架構](docs/local-voice-pipeline.md)。模型資產不提交至 Git 歷史。

## v0.4.2 圖片內容索引預覽

- RapidOCR ONNX Runtime 1.4.4： https://github.com/RapidAI/RapidOCR ，Apache-2.0。套件內 OCR 模型源自 PaddleOCR；上游模型許可及歸屬：https://rapidai.github.io/RapidOCRDocs/main/en/model_licenses/ ，https://github.com/PaddlePaddle/PaddleOCR 。發行包保留套件授權、模型來源與雜湊。
- OpenCV 4.10.0.84： https://github.com/opencv/opencv ，Apache-2.0；SIFT 局部特徵與影像比對。其他依賴依各套件授權。
- SigLIP 2 / SenseVoice / Breeze2 權重依原發行紀錄由使用者同意後下載，未包入發行 ZIP。OCR 套件隨附之 PaddleOCR 衍生權重另依 Apache-2.0 條款分發。

RapidOCR 1.4.4 wheel 所含 ONNX 檔案 SHA-256：

- ch_PP-OCRv4_det_infer.onnx: d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9
- ch_PP-OCRv4_rec_infer.onnx: 48fc40f24f6d2a207a2b1091d3437eb3cc3eb6b676dc3ef9c37384005483683b
- ch_ppocr_mobile_v2.0_cls_infer.onnx: e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c
