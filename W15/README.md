# W15｜AI 評分調教競賽

本資料夾是信用違約預測專案 `credit_pipeline_v2.py` 的個人交付成果。

## 文件

- `defect_taxonomy.md`：依實際程式碼辨識缺陷及退件理由。
- `grading_prompt.md`：實際拿去調教 AI 品質驗證工程師的完整 Prompt。
- `accuracy_report.md`：兩次量測結果、漏抓、誤判與修正歷程。
- `MANIFEST.json`：本週交付文件與內容雜湊。

## 實際分析證據

- 特徵欄位：`PAY_0`、`BILL_AMT1`、`LEAK_FUTURE_DEFAULT`
- 缺陷專案：`credit_pipeline_v2.py`
- 第二次缺陷辨識量測：F1 0.77、精確率 1.00、召回率 0.63
- 第二次量測結果：實際抓到 5 項正確缺陷、0 項誤判、尚漏 3 項

## 重現方式

1. 將本資料夾放入學期專案 Repo 的 `W15/` 目錄。
2. 檢查 `MANIFEST.json` 中的檔案雜湊是否與實際文件一致。
3. 將三份 `.md` 成果上傳到相同的 GitHub Repo。
4. 在 3D GitHub 交件櫃貼上 Repo URL 並指定 `W15/` 資料夾。

本成果沒有聲稱尚未驗證的正確答案；所有缺陷均應對照 `credit_pipeline_v2.py` 的實際程式、註解與執行流程核對。
