import random

import numpy as np
import pandas as pd

RANDOM_SEED = 42


def clean_credit_data(input_path="credit-dirty.csv",
                      output_path="credit-clean.csv",
                      quarantine_path="credit-quarantine.csv"):
    random.seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)

    df = pd.read_csv(input_path, keep_default_na=False)
    quarantine_source = df.copy()
    before_rows = len(df)
    missing_tokens = {"", "null", "n/a", "na", "unknown", "??"}

    for column in df.columns:
        df[column] = df[column].astype("string").str.strip()
        df[column] = df[column].where(~df[column].str.lower().isin(missing_tokens))

    invalid_id = df["ID"].isna()
    duplicate_id = df["ID"].duplicated(keep="first")
    excluded_id = invalid_id | duplicate_id
    quarantine = quarantine_source.loc[excluded_id].copy()
    quarantine["quarantine_reason"] = "missing ID"
    quarantine.loc[~invalid_id.loc[excluded_id], "quarantine_reason"] = "duplicate ID"
    quarantine.to_csv(quarantine_path, index=False)
    print(f"Quarantined {len(quarantine)} rows to {quarantine_path}")
    df = df.loc[~excluded_id].copy()
    print(
        f"Excluded {excluded_id.sum()} rows: {invalid_id.sum()} missing IDs, "
        f"{duplicate_id.sum()} duplicate-ID occurrences "
        "(excluding the first occurrence)"
    )

    df["AGE"] = pd.to_numeric(df["AGE"], errors="coerce")
    df.loc[(df["AGE"] < 18) | (df["AGE"] > 100), "AGE"] = pd.NA
    df["AGE"] = df["AGE"].astype("Int64")

    allowed_marital = {"single", "married", "divorced"}
    df["MARITAL_STATUS"] = df["MARITAL_STATUS"].where(
        df["MARITAL_STATUS"].isin(allowed_marital)
    )

    df["PAY_0"] = df["PAY_0"].replace({"late": "9"})
    df["PAY_0"] = pd.to_numeric(df["PAY_0"], errors="coerce")
    df.loc[(df["PAY_0"] < -2) | (df["PAY_0"] > 9), "PAY_0"] = pd.NA
    df["PAY_0"] = df["PAY_0"].astype("Int64")

    df["BILL_AMT1"] = pd.to_numeric(df["BILL_AMT1"], errors="coerce")
    df["default"] = pd.to_numeric(df["default"], errors="coerce").astype("Int64")
    df["LEAK_FUTURE_DEFAULT"] = pd.to_numeric(
        df["LEAK_FUTURE_DEFAULT"], errors="coerce"
    ).astype("Int64")

    signup = pd.to_datetime(
        df["signup_at"], format="%Y-%m-%dT%H:%M:%SZ",
        utc=True, errors="coerce"
    )
    signup = signup.fillna(pd.to_datetime(
        df["signup_at"], format="%Y/%m/%d %H:%M%z",
        utc=True, errors="coerce"
    ))
    signup = signup.fillna(pd.to_datetime(
        df["signup_at"], format="%m/%d/%Y",
        utc=True, errors="coerce"
    ))
    df["signup_at"] = signup.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    df["signup_at"] = df["signup_at"].replace("NaT", pd.NA)

    after_rows = len(df)
    missing_mask = df[["ID", "PAY_0", "default"]].isna().any(axis=1)
    missing_rate = missing_mask.mean()

    print(f"Processed rows: {before_rows} -> {after_rows}")
    print(f"Excluded rows: {before_rows - after_rows}")
    print(f"missing_rate: {missing_rate:.6f}")
    print("RANDOM_SEED:", RANDOM_SEED)

    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    clean_credit_data()
