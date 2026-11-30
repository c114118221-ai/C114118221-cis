## 轉換摘要 － 對應評分：reproducibility
（數字都從你的清洗程式來：讓程式把處理前後的列數、排除的筆數印出來，再照抄到這裡。）
- 處理前總列數：219　處理後總列數：190
- 被排除／隔離的列數：29　原因：12 筆 ID 缺值、17 筆重複 ID 的後續出現列被隔離；每組重複只保留第一筆。隔離列另存於 `credit-quarantine.csv`，並以 `quarantine_reason` 標記原因
- 做了哪些轉換（逐步寫，至少三個步驟或三個欄位各自的處理）：
  1. 將空白、NULL、n/a、na、unknown、?? 先標記為缺值
  2. 排除缺少或重複的 ID；排除後保留 190 列
  3. 將 AGE 的 unknown、-1 與空白設為 NULL，並保留 18–100 範圍
  4. 將 MARITAL_STATUS 的 NULL 與 ?? 設為 NULL，只保留三個合法類別
  5. 將 PAY_0 的 late 轉為合法代碼 9
  6. 將 BILL_AMT1 的 n/a 與空白設為 NULL
  7. 將可解析的 signup_at 轉成 ISO-8601 UTC；not-a-date 設為 NULL
  8. 保留 default 與所有其他欄位；LEAK_FUTURE_DEFAULT 仍為 0/1
- missing_rate：0.000000（門檻 < 20%；計算方式：輸出檔中 ID、PAY_0、default 任一欄缺值的列數／190；範圍限這三欄）
  （算法與範圍問 QA 工程師；實際的數字看繳交後系統量到的結果。）
- random seed：42；每次執行清洗函式時都初始化 Python `random` 與 NumPy 隨機數產生器。目前清洗步驟本身沒有隨機操作；若後續加入隨機抽樣，固定種子可確保結果可重現。
  （示範，已填好：清洗程式範本裡的 RANDOM_SEED 就是 42。你改了程式裡的值，這裡要跟著改。）
