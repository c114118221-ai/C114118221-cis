# W15 工作坊：AI 評分調教競賽

| 檔案 | 用途 |
|---|---|
| [defect_taxonomy.md](defect_taxonomy.md) | 列出逐項缺陷、證據、類別、修正方式與合理反例 |
| [grading_prompt.md](grading_prompt.md) | 可直接貼給 AI 品質驗證工程師的規準與輸出格式 |
| [accuracy_report.md](accuracy_report.md) | 記錄實際測試的 TP、FP、FN、Precision、Recall、F1 與盲點修正 |
| [defect_check.py](defect_check.py) | 靜態檢查缺陷範本的可重跑驗證腳本 |

## 重跑

```powershell
python .\defect_check.py
```

預設審查 [credit_pipeline_v2.py](credit_pipeline_v2.py)。腳本不連網、不修改原始程式、不使用原作者的絕對路徑。

## 正式交件前核對

- 每一項缺陷都有檔名、行號或可觀察行為作為證據。
- 每個數字都有分母或計算公式。
- AI 回覆若證據不足，回報 `insufficient_evidence` 或待確認，不自行補答案。
- 未執行外部缺陷辨識評分時，不得填寫或宣稱 F1 = 1.00。
