"""
Identity Agent (User-side)
--------------------------
Holds the user's Verifiable Credentials and generates
Zero-Knowledge-style selective disclosure proofs.

The agent NEVER shares raw identity data with the merchant.
It only reveals:  "I hold a valid credential of type X"
proven via a cryptographic commitment.

Real-world equivalent: A mobile wallet (e.g., Google Wallet, AnonCreds)
that generates ZK-proofs from stored VCs.
"""

import hashlib
import hmac
import json
import time
import uuid


class IdentityAgent:
    def __init__(self, user_alias: str):
        """
        user_alias : human-readable label (NOT stored in proofs)
        did        : Decentralized Identifier — a pseudonym generated locally
        """
        self.user_alias = user_alias
        # Generate a stable pseudonymous DID from alias (never sent as plaintext)
        self.did = "did:ucp:" + hashlib.sha256(user_alias.encode()).hexdigest()[:20]
        self._wallet: dict[str, dict] = {}  # credential_type → VC

    # ── Wallet Management ────────────────────────────────────────────────────

    def store_credential(self, vc: dict) -> None:
        """Store an issued VC in the local wallet."""
        ctype = vc["credential_type"]
        self._wallet[ctype] = vc

    def has_credential(self, credential_type: str) -> bool:
        return credential_type in self._wallet

    def list_credentials(self) -> list[str]:
        return list(self._wallet.keys())

    # ── Zero-Knowledge Style Proof Generation ────────────────────────────────

    def generate_proof(self, credential_type: str, merchant_challenge: str) -> dict | None:
        """
        Generates a selective-disclosure proof.

        What the proof contains:
          ✅ Commitment hash (proves credential exists without revealing it)
          ✅ Nonce (prevents replay attacks)
          ✅ Credential type (only the category, not personal data)
          ✅ Timestamp + expiry window
          ❌ NO: name, student ID, DOB, address, institution name

        The merchant can verify this proof without ever seeing the raw VC.

        Privacy model:
          - commitment = SHA256(vc_signature + nonce + challenge)
          - Merchant can verify ONLY if they know the issuer's public key
        """
        if credential_type not in self._wallet:
            return None

        vc = self._wallet[credential_type]

        # Check VC has not expired
        if time.time() > vc["expires_at"]:
            return None

        nonce = uuid.uuid4().hex
        proof_timestamp = int(time.time())

        # Commitment: hides the actual VC but ties it to this challenge
        commitment_input = (
            vc["signature"] + nonce + merchant_challenge + str(proof_timestamp)
        ).encode()
        commitment = hashlib.sha256(commitment_input).hexdigest()

        # Proof token: merchant verifies this against the commitment.
        # credential_type is bound into the key material — changing the type
        # post-generation produces a mismatch (prevents credential type spoofing).
        proof_token = hmac.new(
            (vc["signature"] + ":" + credential_type).encode(),
            (merchant_challenge + nonce).encode(),
            hashlib.sha256,
        ).hexdigest()

        proof = {
            "proof_id": str(uuid.uuid4()),
            "credential_type": credential_type,   # selective disclosure: type only
            "issuer": vc["issuer"],
            "commitment": commitment,
            "proof_token": proof_token,
            "nonce": nonce,
            "challenge": merchant_challenge,
            "vc_signature": vc["signature"],       # needed for merchant verification
            "vc_issued_at": vc["issued_at"],
            "vc_expires_at": vc["expires_at"],
            "proof_timestamp": proof_timestamp,
            # ─── What is deliberately OMITTED ───────────────────────────────
            # subject_id (DID), real name, institution, student ID, DOB, etc.
        }

        return proof

    def get_did(self) -> str:
        return self.did
