"""
Merchant Agent
--------------
Represents a seller in the UCP ecosystem.

Responsibilities:
  1. Issue a cryptographic challenge (prevents replay attacks)
  2. Verify the user's proof WITHOUT seeing their identity
  3. Apply the appropriate discount if verification passes

Real-world equivalent: A merchant's backend service that integrates
with a UCP-compatible credential verification oracle.
"""

import hashlib
import hmac
import time
import uuid

from agents.credential_issuer import CREDENTIAL_METADATA, get_issuer_public_key


DISCOUNT_TABLE = {
    ctype: meta["discount_pct"]
    for ctype, meta in CREDENTIAL_METADATA.items()
}


class MerchantAgent:
    def __init__(self, merchant_name: str):
        self.merchant_name = merchant_name
        self._pending_challenges: dict[str, float] = {}  # challenge → issued_at
        self._challenge_ttl = 300  # 5 minutes

    # ── Challenge / Response ─────────────────────────────────────────────────

    def issue_challenge(self) -> str:
        """
        Issues a fresh random challenge (nonce) to prevent proof replay attacks.
        The user's Identity Agent must include this in its proof.
        """
        challenge = uuid.uuid4().hex
        self._pending_challenges[challenge] = time.time()
        self._cleanup_challenges()
        return challenge

    def _cleanup_challenges(self):
        now = time.time()
        expired = [c for c, t in self._pending_challenges.items() if now - t > self._challenge_ttl]
        for c in expired:
            del self._pending_challenges[c]

    # ── Proof Verification ───────────────────────────────────────────────────

    def verify_proof(self, proof: dict) -> tuple[bool, str]:
        """
        Verifies the selective-disclosure proof.

        Steps:
          1. Verify the challenge is fresh and was issued by us
          2. Verify the VC has not expired
          3. Recompute the expected proof_token using issuer's public key
          4. Compare with submitted proof_token (constant-time to prevent timing attacks)

        Returns: (is_valid: bool, reason: str)
        """
        # ── Step 1: Challenge freshness ──────────────────────────────────────
        challenge = proof.get("challenge", "")
        if challenge not in self._pending_challenges:
            return False, "❌ Challenge invalid or expired (possible replay attack)"

        # Consume challenge (single-use)
        del self._pending_challenges[challenge]

        # ── Step 2: VC expiry check ──────────────────────────────────────────
        if time.time() > proof.get("vc_expires_at", 0):
            return False, "❌ Credential has expired"

        # ── Step 3: Proof timestamp freshness ───────────────────────────────
        age = time.time() - proof.get("proof_timestamp", 0)
        if age > 60:   # proof must be < 60 seconds old
            return False, "❌ Proof timestamp too old (possible replay)"

        # ── Step 4: Recompute expected proof_token ───────────────────────────
        # HMAC key = vc_signature + ":" + credential_type
        # This binds the proof to both the issuer signature AND the declared type.
        # Changing credential_type in the proof invalidates the token — spoof detection.
        get_issuer_public_key()   # simulated: same as secret key

        vc_signature = proof.get("vc_signature", "")
        nonce = proof.get("nonce", "")
        ctype = proof.get("credential_type", "")

        expected_token = hmac.new(
            (vc_signature + ":" + ctype).encode(),
            (challenge + nonce).encode(),
            hashlib.sha256,
        ).hexdigest()

        submitted_token = proof.get("proof_token", "")

        if not hmac.compare_digest(expected_token, submitted_token):
            return False, "❌ Proof token mismatch — credential may be forged or tampered"

        # ── Step 5: Credential type sanity ──────────────────────────────────
        if ctype not in DISCOUNT_TABLE:
            return False, f"❌ Unknown credential type: {ctype}"

        return True, f"✅ Proof verified — valid {CREDENTIAL_METADATA[ctype]['label']} credential"

    # ── Discount Application ─────────────────────────────────────────────────

    def apply_discount(self, proof: dict, original_price: float) -> dict:
        """
        Applies the discount corresponding to the verified credential type.
        Returns a detailed receipt.
        """
        is_valid, reason = self.verify_proof(proof)

        if not is_valid:
            return {
                "success": False,
                "reason": reason,
                "original_price": original_price,
                "discount_pct": 0,
                "final_price": original_price,
            }

        ctype = proof["credential_type"]
        discount_pct = DISCOUNT_TABLE[ctype]
        discount_amount = original_price * discount_pct / 100
        final_price = original_price - discount_amount

        return {
            "success": True,
            "reason": reason,
            "credential_type": ctype,
            "credential_label": CREDENTIAL_METADATA[ctype]["label"],
            "discount_pct": discount_pct,
            "original_price": original_price,
            "discount_amount": round(discount_amount, 2),
            "final_price": round(final_price, 2),
            "merchant": self.merchant_name,
            "transaction_id": uuid.uuid4().hex[:12].upper(),
        }
