from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


def _base_tx(**overrides):
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 20,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    tx.update(overrides)
    return tx


def test_high_risk_device_adds_risk():
    assert score_transaction(_base_tx(device_risk_score=85)) == 25
    assert score_transaction(_base_tx(device_risk_score=50)) == 10


def test_international_adds_risk():
    assert score_transaction(_base_tx(is_international=1)) == 15


def test_high_velocity_adds_risk():
    assert score_transaction(_base_tx(velocity_24h=6)) == 20
    assert score_transaction(_base_tx(velocity_24h=3)) == 5


def test_prior_chargebacks_add_risk():
    assert score_transaction(_base_tx(prior_chargebacks=2)) == 20
    assert score_transaction(_base_tx(prior_chargebacks=1)) == 5


def test_known_fraud_pattern_scores_high():
    # Transaction 50003 pattern: risky device, international, large, fast, failed logins.
    tx = _base_tx(
        device_risk_score=81,
        is_international=1,
        amount_usd=1250,
        velocity_24h=6,
        failed_logins_24h=5,
    )
    assert score_transaction(tx) == 100
    assert label_risk(score_transaction(tx)) == "high"


def test_missing_account_adds_risk():
    assert score_transaction(_base_tx(account_missing=1)) == 25
    assert score_transaction(_base_tx(account_missing=0)) == 0
