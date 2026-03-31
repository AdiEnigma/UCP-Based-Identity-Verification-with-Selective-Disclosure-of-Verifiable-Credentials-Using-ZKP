"""
Credential Issuer Agent
-----------------------
Mocks a trusted third-party issuer (e.g., a University or Government body).
It signs a Verifiable Credential (VC) using HMAC-SHA256 — simulating
asymmetric-key signing without requiring full PKI infrastructure.

Real-world equivalent: A decentralized issuer using Ed25519 signatures
stored on a DID (Decentralized Identifier) registry.
"""

import hashlib
import hmac
import json
import time
import uuid

# ─── Issuer "Private" Key (simulated) ────────────────────────────────────────
# In the real world this would be a private key in a HSM or KMS.
ISSUER_SECRET_KEY = b"ucp-issuer-secret-2024-antigravity"

CREDENTIAL_METADATA = {
    "student": {
        "issuer": "National University Credential Authority",
        "discount_pct": 15,
        "label": "Student",
        "icon": "🎓",
        "description": "Enrolled full-time student at an accredited institution",
    },
    "veteran": {
        "issuer": "Department of Veterans Affairs",
        "discount_pct": 20,
        "label": "Veteran",
        "icon": "🎖️",
        "description": "Honorably discharged military veteran",
    },
    "senior": {
        "issuer": "Government Social Security Registry",
        "discount_pct": 10,
        "label": "Senior Citizen",
        "icon": "🧓",
        "description": "Citizen aged 60 years or above",
    },
    "disability": {
        "issuer": "State Disability Certification Board",
        "discount_pct": 25,
        "label": "Person with Disability",
        "icon": "♿",
        "description": "Holder of government-issued disability certificate",
    },
}


def issue_credential(credential_type: str, subject_id: str) -> dict:
    """
    Issues a signed Verifiable Credential for a given credential type.

    The VC contains:
      - subject_id  : opaque pseudonym (NOT the real identity)
      - claims      : {"eligible": True, "type": credential_type}
      - issued_at   : Unix timestamp
      - expires_at  : Unix timestamp (30 days later)
      - signature   : HMAC-SHA256 over the canonical payload
    """
    if credential_type not in CREDENTIAL_METADATA:
        raise ValueError(f"Unknown credential type: {credential_type}")

    meta = CREDENTIAL_METADATA[credential_type]
    issued_at = int(time.time())
    expires_at = issued_at + 30 * 24 * 3600  # 30 days validity

    payload = {
        "vc_id": str(uuid.uuid4()),
        "issuer": meta["issuer"],
        "subject_id": subject_id,          # pseudonymous DID — not real name
        "credential_type": credential_type,
        "claims": {
            "eligible": True,
            "category": meta["label"],
        },
        "issued_at": issued_at,
        "expires_at": expires_at,
    }

    # Sign the canonical JSON payload
    canonical = json.dumps(payload, sort_keys=True).encode()
    signature = hmac.new(ISSUER_SECRET_KEY, canonical, hashlib.sha256).hexdigest()

    vc = {**payload, "signature": signature}
    return vc


def get_issuer_public_key() -> bytes:
    """
    Returns a simulated 'public key' — the verifier uses this to check signatures.
    In practice this would be fetched from a DID document on a ledger.
    """
    return ISSUER_SECRET_KEY   # symmetric simulation; real system uses asymmetric


def list_credential_types() -> list:
    return list(CREDENTIAL_METADATA.keys())
