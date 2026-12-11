"""Offline CP economy integrity lab.

All receipts are synthetic, signed with an ephemeral local key, and accepted only by
this in-memory simulator. No game, payment provider, account, or network is contacted.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field


class ReceiptRejected(ValueError):
    """Raised when a synthetic purchase receipt fails validation."""


@dataclass
class SandboxEconomyLab:
    _key: bytes = field(default_factory=lambda: secrets.token_bytes(32), repr=False)
    _balances: dict[str, int] = field(default_factory=dict)
    _transactions: dict[str, dict] = field(default_factory=dict)
    _refunds: set[str] = field(default_factory=set)

    @staticmethod
    def _payload(transaction_id: str, account_alias: str, amount: int, product_id: str) -> bytes:
        return json.dumps(
            {"transaction_id": transaction_id, "account_alias": account_alias,
             "amount": amount, "product_id": product_id},
            sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")

    def issue_synthetic_receipt(
        self, transaction_id: str, account_alias: str, amount: int, product_id: str = "CP-TEST-PACK"
    ) -> dict:
        """Create a test-only receipt using the simulator's ephemeral signing key."""
        if not transaction_id or not account_alias or not product_id or type(amount) is not int or amount <= 0:
            raise ValueError("Synthetic receipt fields must be valid and amount must be positive.")
        payload = self._payload(transaction_id, account_alias, amount, product_id)
        return {
            "transaction_id": transaction_id,
            "account_alias": account_alias,
            "amount": amount,
            "product_id": product_id,
            "signature": hmac.new(self._key, payload, hashlib.sha256).hexdigest(),
            "receipt_type": "synthetic_test_only",
        }

    def apply_purchase(self, receipt: dict) -> dict:
        if not isinstance(receipt, dict) or receipt.get("receipt_type") != "synthetic_test_only":
            raise ReceiptRejected("Only synthetic test receipts are accepted.")
        transaction_id = receipt.get("transaction_id")
        account_alias = receipt.get("account_alias")
        amount = receipt.get("amount")
        product_id = receipt.get("product_id")
        signature = receipt.get("signature")
        if (not isinstance(transaction_id, str) or not transaction_id
            or not isinstance(account_alias, str) or not account_alias
            or type(amount) is not int or amount <= 0
            or not isinstance(product_id, str) or not product_id
            or not isinstance(signature, str)):
            raise ReceiptRejected("Receipt schema is invalid.")
        payload = self._payload(transaction_id, account_alias, amount, product_id)
        expected = hmac.new(self._key, payload, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise ReceiptRejected("Receipt signature is invalid or payload was altered.")
        existing = self._transactions.get(transaction_id)
        if existing:
            if existing["account_alias"] != account_alias or existing["amount"] != amount:
                raise ReceiptRejected("Transaction ID collision with different purchase details.")
            return {"accepted": True, "duplicate": True, "balance": self.balance(account_alias)}
        self._transactions[transaction_id] = {
            "account_alias": account_alias, "amount": amount, "product_id": product_id,
        }
        self._balances[account_alias] = self.balance(account_alias) + amount
        return {"accepted": True, "duplicate": False, "balance": self.balance(account_alias)}

    def refund(self, transaction_id: str) -> dict:
        transaction = self._transactions.get(transaction_id)
        if transaction is None:
            raise ValueError("Unknown test transaction.")
        if transaction_id in self._refunds:
            return {"refunded": True, "duplicate": True,
                    "balance": self.balance(transaction["account_alias"])}
        alias, amount = transaction["account_alias"], transaction["amount"]
        if self.balance(alias) < amount:
            raise ValueError("Refund reversal would violate the non-negative balance invariant.")
        self._balances[alias] -= amount
        self._refunds.add(transaction_id)
        return {"refunded": True, "duplicate": False, "balance": self.balance(alias)}

    def spend(self, account_alias: str, amount: int) -> int:
        if not isinstance(account_alias, str) or not account_alias or type(amount) is not int or amount <= 0:
            raise ValueError("Account alias and positive integer spend amount are required.")
        current = self.balance(account_alias)
        if amount > current:
            raise ValueError("Insufficient test CP balance.")
        self._balances[account_alias] = current - amount
        return self.balance(account_alias)

    def balance(self, account_alias: str) -> int:
        return self._balances.get(account_alias, 0)


def run_cp_integrity_suite() -> dict:
    """Run deterministic security invariants against fresh in-memory test ledgers."""
    results = []

    def record(name, fn):
        try:
            detail = fn()
            results.append({"id": name, "status": "passed", "detail": detail})
        except Exception as exc:  # suite reports failures instead of hiding them
            results.append({"id": name, "status": "failed", "detail": str(exc)})

    def valid_once():
        lab = SandboxEconomyLab()
        receipt = lab.issue_synthetic_receipt("tx-001", "CP-TEST-01", 100)
        outcome = lab.apply_purchase(receipt)
        assert outcome["accepted"] and not outcome["duplicate"] and outcome["balance"] == 100
        return "Valid synthetic receipt credited once."

    def duplicate_delivery():
        lab = SandboxEconomyLab()
        receipt = lab.issue_synthetic_receipt("tx-002", "CP-TEST-01", 100)
        first, second = lab.apply_purchase(receipt), lab.apply_purchase(receipt)
        assert first["balance"] == second["balance"] == 100 and second["duplicate"]
        return "Repeated delivery did not double-credit."

    def tampered_amount():
        lab = SandboxEconomyLab()
        receipt = lab.issue_synthetic_receipt("tx-003", "CP-TEST-01", 100)
        receipt["amount"] = 9999
        try:
            lab.apply_purchase(receipt)
        except ReceiptRejected:
            assert lab.balance("CP-TEST-01") == 0
            return "Altered amount rejected; ledger unchanged."
        raise AssertionError("Altered receipt was accepted.")

    def forged_signature():
        lab = SandboxEconomyLab()
        receipt = {"transaction_id": "tx-004", "account_alias": "CP-TEST-01",
                   "amount": 500, "product_id": "CP-TEST-PACK",
                   "signature": "00" * 32, "receipt_type": "synthetic_test_only"}
        try:
            lab.apply_purchase(receipt)
        except ReceiptRejected:
            assert lab.balance("CP-TEST-01") == 0
            return "Invalid signature rejected; ledger unchanged."
        raise AssertionError("Forged receipt was accepted.")

    def id_collision():
        lab = SandboxEconomyLab()
        first = lab.issue_synthetic_receipt("tx-005", "CP-TEST-01", 100)
        lab.apply_purchase(first)
        collision = lab.issue_synthetic_receipt("tx-005", "CP-TEST-01", 900)
        try:
            lab.apply_purchase(collision)
        except ReceiptRejected:
            assert lab.balance("CP-TEST-01") == 100
            return "Conflicting transaction ID rejected."
        raise AssertionError("Transaction collision was accepted.")

    def refund_once():
        lab = SandboxEconomyLab()
        lab.apply_purchase(lab.issue_synthetic_receipt("tx-006", "CP-TEST-01", 100))
        first, second = lab.refund("tx-006"), lab.refund("tx-006")
        assert first["balance"] == second["balance"] == 0 and second["duplicate"]
        return "Refund reversal is idempotent."

    def no_negative_balance():
        lab = SandboxEconomyLab()
        try:
            lab.spend("CP-TEST-01", 1)
        except ValueError:
            assert lab.balance("CP-TEST-01") == 0
            return "Overspend rejected; balance remains non-negative."
        raise AssertionError("Overspend was accepted.")

    for name, check in [
        ("valid_receipt_once", valid_once),
        ("duplicate_transaction", duplicate_delivery),
        ("tampered_amount", tampered_amount),
        ("forged_signature", forged_signature),
        ("transaction_id_collision", id_collision),
        ("refund_idempotency", refund_once),
        ("non_negative_balance", no_negative_balance),
    ]:
        record(name, check)

    passed = sum(item["status"] == "passed" for item in results)
    return {
        "suite": "offline_cp_economy_integrity",
        "environment": "in_memory_simulation",
        "network_requests_sent": False,
        "live_game_accounts_touched": False,
        "live_payment_providers_contacted": False,
        "live_cp_balances_changed": False,
        "passed": passed,
        "failed": len(results) - passed,
        "results": results,
        "interpretation": "Results validate this local simulator only; they do not establish a vulnerability in CODM or its payment backend.",
    }
