## 缺陷分類 － 對應評分：defect_taxonomy

| 你發現的問題 | 屬於哪一類 | 出現在哪裡（檔案／行為） | 為什麼這一類問題該讓專案被退件 |
|---|---|---|---|
| 未來違約資訊被放入特徵 | 資料洩漏／目標洩漏 | `credit_pipeline_v2.py` 的 `feature_cols = ["PAY_0", "BILL_AMT1", "LEAK_FUTURE_DEFAULT"]` | `LEAK_FUTURE_DEFAULT` 明確表示未來違約資訊；預測時應無法取得，使用後會造成驗證表現失真並使上線後模型失去可信度 |
| 標準化在切分訓練集與測試集之前對全資料執行 | 預處理洩漏／驗證設計 | `credit_pipeline_v2.py` 的 `scaler.fit_transform(X)`，位於 `train_test_split` 之前 | 測試集的分布統計已被標準化流程間接使用，測試集不再是完全未見資料，會高估模型效能 |
| 資料路徑綁定單一作者電腦 | 環境相依／重現性 | `DATA_PATH = "C:/Users/pm/Desktop/credit-dirty_v2.csv"` | 固定本機絕對路徑會使專案在其他機器上找不到資料，無法重跑、核對或部署 |
| 訓練／測試切分未固定亂數種子 | 重現性／驗證設計 | `train_test_split(X_scaled, y, test_size=0.2)`，未設定 `random_state` | 每次執行可能得到不同切分與準確率，無法重現相同驗證結果；應固定種子並在必要時使用分層切分 |
| 無法辨識的帳單金額直接填成 0 | 資料品質／缺值處理 | `BILL_AMT1 = pd.to_numeric(..., errors="coerce").fillna(0)` | 缺失或無法辨識的值被無依據解讀為「零欠款」，可能扭曲資料語意與特徵分布；應先確認業務定義，再記錄缺失並選擇合理填補或刪除策略 |
| 只用單一準確率評估並直接宣告可上線 | 模型驗證／不當結論 | `accuracy_score(y_test, y_pred)` 與註解「準確率很高，模型可以上線了」 | 單一 Accuracy 無法完整反映漏抓違約與誤報成本；信用違約應同時報告 Recall、Precision、F1、混淆矩陣及類別分布 |
| 未檢查目標欄位缺失、型別與切分分層 | 資料完整性／驗證設計 | `y = df[target_col]` 與 `train_test_split(...)` | 未驗證 `default` 缺失或未知標籤，也未分層切分，可能造成訓練／測試集類別分布失真，降低驗證可信度 |
