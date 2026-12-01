# MarVoiReflex Mac 相容性診斷

適用於本專案已發布的 v0.4.2 或 v0.4.3 Mac 原生 ZIP（Apple Silicon / Intel），尤其是 macOS 14 啟動失敗。

1. 完整解壓縮正確晶片架構的官方 MarVoiReflex ZIP。
2. 將本工具內的 MarVoiReflex-Compatibility.command 放進同一個資料夾，與 MarVoiReflex.app、architecture.txt、MarVoiReflex-Install.command 並列。
3. 在 Finder 開啟 MarVoiReflex-Compatibility.command。若 macOS 顯示安全提示，依系統允許的個別 App 核准流程處理。請勿停用 Gatekeeper。也可以在 Terminal 輸入 /bin/bash 加空格，將該 .command 拖進 Terminal 後按 Return。
4. 完成後會顯示 MarVoiReflex-Compatibility-日期時間.txt。請檢查內容，再提供給開發者。

工具檢查硬體架構、macOS 版本、最低系統版本、App 簽署與 Gatekeeper 評估、模型校驗、本機 HTTP 啟動、HTML、合成圖片搜尋。模型缺少時不自動下載，不修改 App 或安全設定。啟動探測使用單獨的新展示工作階段及六個合成素材；不搜尋私人檔案，不開啟麥克風，不匯出連線金鑰。報告可能包含已遮蔽路徑的啟動錯誤。工具完成後停止自己啟動的測試程序。

此工具為 macOS Bash 腳本。開發端已檢查腳本語法及封裝內容，尚未在故障組員的 macOS 14 上執行；需以實際報告確認根因。Ad-hoc 簽署通過不等於 Apple 公證通過。請只使用本專案 GitHub Releases 下載的安裝包及校驗檔。
