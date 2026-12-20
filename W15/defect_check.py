"""W15 缺陷驗證腳本：把 credit_pipeline_v2.py 裡我認定的每個缺陷，用課程資料實際跑一次留下證據。

用法（在 repo 根目錄或 W15 目錄都可以）：
    python W15/defect_check.py [credit-dirty.csv 的路徑]

- 預設輸入：../W12/credit-dirty.csv（課程原始資料，219 列）。
- 不修改 credit_pipeline_v2.py，只在這支程式裡照它的步驟重做，並把它寫死在作者
  電腦上的資料路徑改成參數（這本身就是缺陷 D1）。
- 需要 pandas、numpy、scikit-learn；不連網。
- random seed 固定為 42（RANDOM_SEED）；每個有隨機性的步驟都明確傳入 seed，
  同一份資料重跑，輸出完全相同。
"""
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

RANDOM_SEED = 42  # 固定 seed：切分與隨機森林都用它，重跑結果相同
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "W12" / "credit-dirty.csv"


def header(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def v2_clean(raw):
    """照 credit_pipeline_v2.py 第 24–28 行的順序做。"""
    df = raw.copy()
    df["BILL_AMT1"] = pd.to_numeric(df["BILL_AMT1"], errors="coerce").fillna(0)
    df = df.drop_duplicates()
    df = df[df["ID"] != ""]
    return df


def v2_features(df, cols):
    """照第 36 行：轉數字失敗一律補 0。"""
    return df[cols].apply(pd.to_numeric, errors="coerce").fillna(0)


def v2_run(df, cols, seed):
    """照第 40–51 行：先對全部資料 fit scaler，再切分。

    v2 原本沒有 random_state，等於每次執行抽到一個不同的 seed；
    這裡改成明確傳入 seed，用不同 seed 模擬「每次執行結果都不一樣」，本身仍可重現。
    """
    X = StandardScaler().fit_transform(v2_features(df, cols))
    y = df["default"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=seed)
    m = RandomForestClassifier(n_estimators=200, max_depth=8, random_state=seed).fit(Xtr, ytr)
    return accuracy_score(yte, m.predict(Xte)), yte


raw = pd.read_csv(DATA)
print(f"輸入：{DATA.name}，{len(raw)} 列")

header("D1 寫死作者本機路徑（第 18 行）")
print("v2 的 DATA_PATH 是作者 Windows 桌面上的絕對路徑（見 defect_taxonomy.md）；")
print("換一台電腦就沒有這個檔案，read_csv 直接 FileNotFoundError。")
print(f"這支腳本改成參數，預設用 repo 內的相對位置：{DATA.relative_to(HERE.parent) if DATA.is_relative_to(HERE.parent) else DATA}")

header("D2 ID 空白過濾無效（第 28 行 df['ID'] != ''）")
print(f"原始 ID 空白列數：{raw['ID'].isna().sum()}（pandas 讀成 NaN，不是空字串）")
clean = v2_clean(raw)
print(f"v2 清理後列數：{len(clean)}；其中 ID 仍是空白的列：{clean['ID'].isna().sum()}")
print(f"去除重複列數：{len(raw) - len(raw.drop_duplicates())}")
print("W12 課程基準（排除 ID 空白與重複）應為 190 列 → v2 多留了 ID 空白、無法對帳的列")
print("另外第 29 行只印「資料清理完成」，沒有印出排除幾列、為什麼 → 無法對帳")

header("D3 BILL_AMT1 的 n/a（同步失敗）也被補 0 當作「沒欠款」（第 24 行）")
bill_str = pd.read_csv(DATA, dtype=str, keep_default_na=False)["BILL_AMT1"].str.strip()
blank, na_txt = bill_str.eq(""), bill_str.str.lower().eq("n/a")
print(f"BILL_AMT1 空白：{blank.sum()} 列；'n/a'：{na_txt.sum()} 列（共 {len(raw)} 列）")
print("W12 的規則：空白＝新戶未出帳 → 補 0 合理；n/a＝系統同步失敗 → 是未知，應保留缺值")
print("v2 用 errors='coerce' + fillna(0)，兩種一起變成 0，n/a 的未知被當成『確定沒欠款』")
print("違約率：n/a 列 {:.1%}、空白列 {:.1%}、有金額列 {:.1%}".format(
    raw.loc[na_txt, "default"].mean(), raw.loc[blank, "default"].mean(),
    raw.loc[~(blank | na_txt), "default"].mean()))
print("→ 合併後模型分不出『新戶』和『資料壞掉』，也沒有留缺值旗標或任何紀錄")

header("D4 PAY_0 的 'late' 被強制轉成 0（=當期正常繳款）（第 36 行）")
late = raw["PAY_0"].astype("string").str.strip().str.lower().eq("late")
print(f"PAY_0 = 'late' 的列：{late.sum()}；違約率 {raw.loc[late, 'default'].mean():.1%}")
print(f"PAY_0 = '0'    的列：{raw['PAY_0'].astype('string').eq('0').sum()}；違約率 "
      f"{raw.loc[raw['PAY_0'].astype('string').eq('0'), 'default'].mean():.1%}")
x = v2_features(raw, ["PAY_0"])
print(f"v2 轉換後 'late' 列的 PAY_0 值：{sorted(x.loc[late, 'PAY_0'].unique())}")
print("→ 有逾期的客戶被標成『沒逾期』，最重要的風險訊號被反轉，而且不會報錯")

header("D5 目標洩漏：LEAK_FUTURE_DEFAULT 放進特徵（第 33 行）")
same = (raw["LEAK_FUTURE_DEFAULT"] == raw["default"]).mean()
print(f"LEAK_FUTURE_DEFAULT 與 default 一致比例：{same:.1%}（事後回填的結果欄位）")
X = v2_features(clean, ["PAY_0", "BILL_AMT1", "LEAK_FUTURE_DEFAULT"])
y = clean["default"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=RANDOM_SEED, stratify=y)
for cols in (["PAY_0", "BILL_AMT1", "LEAK_FUTURE_DEFAULT"], ["PAY_0", "BILL_AMT1"]):
    m = RandomForestClassifier(n_estimators=200, max_depth=8, random_state=RANDOM_SEED)
    m.fit(Xtr[cols], ytr)
    proba = m.predict_proba(Xte[cols])[:, 1]
    print(f"特徵 {cols}: 準確率 {accuracy_score(yte, m.predict(Xte[cols])):.2%}，AUC {roc_auc_score(yte, proba):.3f}")
print("→ 有洩漏欄位時分數接近完美，拿掉後掉回來；申請當下根本拿不到這個欄位")

header("D6 沒有固定 random seed（第 43–47 行）")
accs = [v2_run(clean, ["PAY_0", "BILL_AMT1"], seed=s)[0] for s in range(10)]
print("不帶洩漏欄位、照 v2 的步驟用 10 個不同 seed（模擬沒固定 seed 時每次執行）：")
print("準確率：", " ".join(f"{a:.1%}" for a in accs))
print(f"範圍 {min(accs):.1%} – {max(accs):.1%} → 沒固定 seed 時，報告的數字取決於剛好抽到哪一次")
fixed = {v2_run(clean, ["PAY_0", "BILL_AMT1"], seed=RANDOM_SEED)[0] for _ in range(3)}
print(f"固定 RANDOM_SEED = 42 重跑 3 次：{sorted(fixed)}（只有一個值）")

header("D7 先在全部資料上 fit StandardScaler 再切分（第 40–44 行）")
X2 = v2_features(clean, ["PAY_0", "BILL_AMT1"])
s_all = StandardScaler().fit(X2)
Xtr2, Xte2 = train_test_split(X2, test_size=0.2, random_state=RANDOM_SEED)
s_tr = StandardScaler().fit(Xtr2)
print("BILL_AMT1 的平均數：全部資料 {:.1f} vs 只用訓練集 {:.1f}".format(s_all.mean_[1], s_tr.mean_[1]))
print("→ 測試集的資訊混進了前處理（前處理洩漏）；樹模型其實也不需要標準化")

header("D8 用準確率評估不平衡資料、沒有基準模型、沒分層（第 44、51 行）")
rate = clean["default"].mean()
print(f"違約率 {rate:.1%}；全部猜『不違約』的基準準確率就有 {1 - rate:.1%}")
tests = [v2_run(clean, ["PAY_0", "BILL_AMT1"], seed=s)[1] for s in range(10)]
print("不分層切分時，各次測試集的違約率：", " ".join(f"{t.mean():.0%}" for t in tests))
print(f"測試集只有 {len(tests[0])} 列 → 單一準確率的不確定性很大，專案 DoD 看的是 AUC")

header("D9 結論沒有證據支持（第 54 行「準確率很高，模型可以上線了」）")
print("在 D5 洩漏、D4 標籤反轉、D8 沒基準的情況下，高準確率不能代表可上線；")
print("專案目前合規特徵的驗證 AUC 只有 0.541（W14），沒有任何上線門檻或審核紀錄")

header("D10 套件沒固定版本（第 10 行）")
import sklearn
print(f"這台機器：pandas {pd.__version__}、scikit-learn {sklearn.__version__}；v2 只寫 pip install pandas scikit-learn")
print("→ 換版本後預設值（例如缺值字串的判讀）可能不同，結果無法對照")