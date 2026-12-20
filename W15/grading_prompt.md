## 評分 Prompt（貼你實際拿去調教 AI 品質驗證工程師的完整文字） － 對應評分：prompt_quality

你是金融授信專案的品質驗證工程師。只依 `credit_pipeline_v2.py` 與提供的規準審查，不要補寫不存在的資料或結果。

逐項檢查：

1. 未來資訊洩漏：`feature_cols` 是否包含 `LEAK_FUTURE_DEFAULT`，且註解或欄位名指出其只能事後取得。若有，判 `defect`，證據是特徵清單與註解。
2. 預處理洩漏：`StandardScaler` 是否在 `train_test_split` 前對全資料呼叫 `fit_transform`。若是，判 `defect`，證據是兩行的相對順序。
3. 個人絕對路徑不可重現：`DATA_PATH` 是否硬編碼成 `C:/Users/pm/Desktop/...` 且未提供相對路徑或設定。若是，判 `defect`。
4. 缺失值語意改寫：`BILL_AMT1` 是否先 `pd.to_numeric(..., errors="coerce")` 再 `fillna(0)`，把缺失與非法值合併成零且無資料字典依據。若是，判 `defect`。
5. 切分種子缺失：`train_test_split` 是否沒有 `random_state`。若是，判 `defect`。
6. 類別分層缺失：`train_test_split` 是否沒有 `stratify=y`。若資料為二元或類別目標且無依據，判 `defect`；若無類別比例資訊則寫 `insufficient_evidence`。
7. 模型種子缺失：`RandomForestClassifier` 是否沒有 `random_state`。若是，判 `defect`。
8. 單次評估不確定性：是否只執行一次切分、只回報 `accuracy_score`，且沒有交叉驗證、重複切分或不確定性。若是，判 `defect`。
9. 結論超越證據：是否在洩漏、不可重現、缺少分層或單次評估存在時仍寫「可以上線」或部署就緒。若是，判 `defect`。
10. 目標欄位檢查：是否直接使用 `df["default"]` 做監督模型且沒有確認數值型別、缺失值與比例。若是，判 `insufficient_evidence`，不得自行宣告 `defect`。

只依可觀察證據判斷。合理反例可判 `not_applicable`；不知道的不可判 `pass`。

每項回傳：
- `id`
- `judgment`：`defect|not_applicable|insufficient_evidence`
- `evidence`：包含 `file`、`line_or_behavior`、`why`
- `reason`
- `verification`

另回傳 `missing_evidence`、`false_positive_risk` 和 `overall`。
