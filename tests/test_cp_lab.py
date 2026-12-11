from evo_unlink.cp_lab import ReceiptRejected, SandboxEconomyLab, run_cp_integrity_suite


def test_cp_integrity_suite_passes_all_local_invariants():
    result = run_cp_integrity_suite()
    assert result["failed"] == 0
    assert result["passed"] == 7
    assert result["network_requests_sent"] is False
    assert result["live_cp_balances_changed"] is False


def test_duplicate_receipt_does_not_double_credit():
    lab = SandboxEconomyLab()
    receipt = lab.issue_synthetic_receipt("tx-1", "TEST-1", 50)
    assert lab.apply_purchase(receipt)["balance"] == 50
    assert lab.apply_purchase(receipt)["balance"] == 50


def test_tampered_receipt_is_rejected_without_credit():
    lab = SandboxEconomyLab()
    receipt = lab.issue_synthetic_receipt("tx-2", "TEST-1", 50)
    receipt["amount"] = 500
    try:
        lab.apply_purchase(receipt)
    except ReceiptRejected:
        pass
    else:
        raise AssertionError("tampered receipt should be rejected")
    assert lab.balance("TEST-1") == 0


def test_refund_cannot_make_balance_negative():
    lab = SandboxEconomyLab()
    lab.apply_purchase(lab.issue_synthetic_receipt("tx-3", "TEST-1", 50))
    lab.spend("TEST-1", 40)
    try:
        lab.refund("tx-3")
    except ValueError:
        pass
    else:
        raise AssertionError("refund should be blocked when it would create a negative balance")
    assert lab.balance("TEST-1") == 10
