"""靜態重現 credit_pipeline_v2.py 中的主要缺陷。

用法：
    python defect_check.py [要審查的 Python 檔案]

腳本不連網、不執行待審程式、不修改原始檔案。
"""

import sys
from pathlib import Path


DEFAULT_FILE = Path(__file__).resolve().parent / "credit_pipeline_v2.py"
target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_FILE

if not target.is_file():
    print(f"找不到待審程式：{target}")
    raise SystemExit(2)

text = target.read_text(encoding="utf-8")
lines = text.splitlines()


def find_lines(fragment):
    return [index for index, line in enumerate(lines, start=1) if fragment in line]


def report(number, title, found, evidence, fix):
    verdict = "DEFECT" if found else "PASS"
    print(f"{number} {title}: {verdict}")
    print(f"  evidence: {evidence}")
    print(f"  fix: {fix}")


absolute_path = [line for line in lines if 'DATA_PATH = "' in line and "C:/Users/" in line]
report(
    "D1",
    "硬編碼絕對路徑",
    bool(absolute_path),
    f"line {find_lines('DATA_PATH = ')[0]}" if find_lines("DATA_PATH = ") else "no evidence",
    "使用相對路徑、參數或環境變數。",
)

bill_fill = [line for line in lines if "pd.to_numeric" in line and "fillna(0)" in line and "BILL_AMT1" in line]
report(
    "D2",
    "BILL_AMT1 缺失語意改寫",
    bool(bill_fill),
    f"line {find_lines('BILL_AMT1')[0]}" if find_lines("BILL_AMT1") else "no evidence",
    "保留缺值旗標，依資料字典建立轉換規則。",
)

feature_fill = [line for line in lines if "apply(pd.to_numeric" in line and "fillna(0)" in line]
report(
    "D3",
    "文字類別強制轉數值",
    bool(feature_fill),
    f"line {find_lines('apply(pd.to_numeric')[0]}" if find_lines("apply(pd.to_numeric") else "no evidence",
    "建立明確類別對應表；未知值不要默默變成 0。",
)

id_filter = [line for line in lines if 'df["ID"] != ""' in line]
report(
    "D4",
    "ID 空白過濾與清理追溯",
    bool(id_filter),
    f"line {find_lines('df[\"ID\"] != \"\"')[0]}" if find_lines('df["ID"] != ""') else "no evidence",
    "用 notna/isna 排除空白 ID，並輸出排除筆數與原因。",
)

leak = [line for line in lines if "LEAK_FUTURE_DEFAULT" in line]
report(
    "D5",
    "目標洩漏特徵",
    bool(leak),
    f"line {find_lines('LEAK_FUTURE_DEFAULT')[0]}" if find_lines("LEAK_FUTURE_DEFAULT") else "no evidence",
    "移除事後或未來欄位。",
)

scaler_index = find_lines("X_scaled = scaler.fit_transform(X)")
split_index = find_lines("X_train, X_test")
preprocess_before_split = bool(scaler_index and split_index and scaler_index[0] < split_index[0])
report(
    "D6",
    "標準化洩漏",
    preprocess_before_split,
    "fit_transform 在 train_test_split 之前" if preprocess_before_split else "no evidence",
    "先切分，再只用訓練集 fit 前處理。",
)

split_lines = [i for i, line in enumerate(lines, start=1) if "train_test_split(" in line]
split_block = text[text.find("train_test_split("): text.find(")", text.find("train_test_split(")) + 1] if split_lines else ""
missing_split_seed = split_lines and "random_state" not in split_block
missing_stratify = split_lines and "stratify" not in split_block
report(
    "D7",
    "切分種子或分層缺失",
    bool(missing_split_seed or missing_stratify),
    f"random_state={'PASS' if not missing_split_seed else 'MISSING'}; stratify={'PASS' if not missing_stratify else 'MISSING'}",
    "固定 random_state；二元或類別目標使用 stratify。",
)

model_block = text[text.find("RandomForestClassifier("): text.find(")", text.find("RandomForestClassifier(")) + 1] if "RandomForestClassifier(" in text else ""
missing_model_seed = bool(model_block) and "random_state" not in model_block
report(
    "D8",
    "模型種子或評估不確定性不足",
    missing_model_seed or ("accuracy_score" in text and "cross_val" not in text),
    "RandomForest seed 或單次 accuracy 證據",
    "固定模型 seed；使用交叉驗證或重複切分並報告多項指標。",
)
