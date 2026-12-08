import pandas as pd

from analyze_fraud import summarize_results


def _scored():
    return pd.DataFrame(
        {
            "transaction_id": [1, 2, 3, 4],
            "amount_usd": [1000.0, 200.0, 50.0, 50.0],
            "risk_label": ["high", "high", "medium", "low"],
        }
    )


def _chargebacks():
    return pd.DataFrame(
        {"transaction_id": [1, 3], "loss_amount_usd": [900.0, 40.0]}
    )


def test_summary_reports_fraud_loss_dollars():
    summary = summarize_results(_scored(), _chargebacks()).set_index("risk_label")
    assert summary.loc["high", "fraud_loss_usd"] == 900.0
    assert summary.loc["medium", "fraud_loss_usd"] == 40.0
    assert summary.loc["low", "fraud_loss_usd"] == 0.0
    assert summary.loc["high", "chargebacks"] == 1


def test_summary_is_ordered_high_medium_low():
    summary = summarize_results(_scored(), _chargebacks())
    assert list(summary["risk_label"]) == ["high", "medium", "low"]


def test_duplicate_chargeback_rows_do_not_inflate_counts():
    chargebacks = pd.concat(
        [_chargebacks(), pd.DataFrame({"transaction_id": [1], "loss_amount_usd": [10.0]})]
    )
    summary = summarize_results(_scored(), chargebacks).set_index("risk_label")
    assert summary.loc["high", "transactions"] == 2
    assert summary.loc["high", "chargebacks"] == 1
    assert summary.loc["high", "fraud_loss_usd"] == 910.0
