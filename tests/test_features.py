import pandas as pd

from features import build_model_frame


def _accounts():
    return pd.DataFrame(
        {
            "account_id": [1, 2],
            "country": ["NG", "US"],
            "prior_chargebacks": [0, 0],
            "signup_date": ["2026-01-01", "2025-02-01"],
            "account_age_days": [999, 999],
        }
    )


def _tx(account_id, ip_country, flag):
    return {
        "transaction_id": account_id * 10,
        "account_id": account_id,
        "amount_usd": 10.0,
        "timestamp": "2026-01-31 10:00:00",
        "failed_logins_24h": 0,
        "ip_country": ip_country,
        "is_international": flag,
    }


def test_ip_matching_home_country_is_not_international():
    # Source file wrongly flagged this as international.
    df = build_model_frame(pd.DataFrame([_tx(1, "NG", 1)]), _accounts())
    assert df.loc[0, "is_international"] == 0


def test_ip_different_from_home_country_is_international():
    # Source file wrongly flagged this as domestic.
    df = build_model_frame(pd.DataFrame([_tx(2, "PH", 0)]), _accounts())
    assert df.loc[0, "is_international"] == 1


def test_missing_account_is_flagged():
    df = build_model_frame(pd.DataFrame([_tx(1, "NG", 0), _tx(99, "US", 0)]), _accounts())
    assert list(df["account_missing"]) == [0, 1]


def test_account_age_matches_signup_date_at_transaction_time():
    df = build_model_frame(pd.DataFrame([_tx(1, "NG", 0), _tx(2, "US", 0)]), _accounts())
    # 2026-01-01 -> 2026-01-31 is 30 days; 2025-02-01 -> 2026-01-31 is 364 days.
    assert list(df["account_age_days"]) == [30, 364]
