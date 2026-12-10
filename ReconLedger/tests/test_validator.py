from modules.transactions.validator import validate_transaction

def test_valid_row():
    result = validate_transaction({"transaction_date":"2026-12-01","amount":"10.00",
        "currency":"INR","source_transaction_id":"A1","description":"Payment"})
    assert result["valid"] is True

def test_invalid_row():
    result = validate_transaction({"transaction_date":"bad","amount":"abc",
        "currency":"XX","source_transaction_id":"A2","description":"Bad"})
    assert result["valid"] is False
    assert len(result["errors"]) >= 3
