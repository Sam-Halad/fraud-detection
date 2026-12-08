from __future__ import annotations

import pandas as pd


def build_model_frame(transactions: pd.DataFrame, accounts: pd.DataFrame) -> pd.DataFrame:
    df = transactions.merge(accounts, on="account_id", how="left", indicator="_account_match")

    # A transaction whose account is not on file may be an account-cycling attempt.
    df["account_missing"] = (df["_account_match"] == "left_only").astype(int)
    df = df.drop(columns="_account_match")

    # International means the IP country differs from the account's home country.
    # (The source file's is_international flag was inconsistent, so it is recalculated.)
    # Without a home country on file, keep the source flag.
    has_home_country = df["country"].notna()
    df.loc[has_home_country, "is_international"] = (
        df.loc[has_home_country, "ip_country"] != df.loc[has_home_country, "country"]
    ).astype(int)

    # Account age is derived from signup_date as of the transaction date. The source
    # account_age_days column did not match signup_date, so it is replaced.
    signup = pd.to_datetime(df["signup_date"])
    tx_date = pd.to_datetime(df["timestamp"]).dt.normalize()
    df["account_age_days"] = (tx_date - signup).dt.days

    df["is_large_amount"] = (df["amount_usd"] >= 1000).astype(int)
    df["login_pressure"] = pd.cut(
        df["failed_logins_24h"],
        bins=[-1, 0, 2, 100],
        labels=["none", "low", "high"]
    )

    return df
