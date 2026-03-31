# UCP-Based Identity Verification with Selective Disclosure of Verifiable Credentials Using ZKP

## 📋 Project Details

| Field | Details |
|-------|---------|
| **Project Title** | UCP-Based Privacy-Preserving Identity Verification: Selective Disclosure of Verifiable Credentials Using Zero-Knowledge Proofs in Decentralized Commerce |
| **Project Topic** | Universal Commerce Protocol (UCP) for Decentralized Digital Identity Management with Selective Attribute Disclosure and Privilege-Based Access Control |
| **Domain** | Cybersecurity & Privacy Engineering · Universal Commerce Protocol (UCP) · Decentralized Identity (DID/VC) · Applied Cryptography |

---

# UCP Identity-Proof Discount Hunter

A working prototype demonstrating **privacy-preserving identity verification** using Universal Commerce Protocol (UCP) concepts, Verifiable Credentials (VCs), and Zero-Knowledge-style proofs.

## Quick Start (3 steps)

```bash
# 1. Install dependency
pip install streamlit

# 2. Navigate to project folder
cd "c:\Users\ADITYA\Desktop\coding\ucp project"

# 3. Run the app
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## Demo Flow

1. **Select** a credential type (Student, Veteran, Senior, Disability)
2. Click **"Request Credential from Issuer"** → VC is issued & stored in wallet
3. Click **"Generate ZK-Style Proof"** → Selective-disclosure proof created
4. Click **"Verify Proof & Apply Discount"** → Merchant verifies & applies discount
5. Try the **Attack demos** at the bottom (forged proof, replay attack)

---

## Project Structure

```
ucp project/
├── app.py                        # Streamlit UI (main entry point)
├── requirements.txt
└── agents/
    ├── __init__.py
    ├── credential_issuer.py      # Mocked trusted CA — issues signed VCs
    ├── identity_agent.py         # User wallet — generates ZK-style proofs
    └── merchant_agent.py         # Verifier — validates proofs & applies discounts
```

---

## Architecture

```
┌─────────────────┐   VC (signed)   ┌──────────────────────┐
│ Credential      │ ──────────────► │  Identity Agent       │
│ Issuer (CA)     │                 │  (User Wallet)        │
└─────────────────┘                 └──────────┬───────────┘
                                               │ ZK-style Proof
                                               │ (no identity data)
                                               ▼
                                    ┌──────────────────────┐
                                    │  Merchant Agent       │
                                    │  Verifier + Discounter│
                                    └──────────────────────┘
```

---

## What's Simulated vs Real-World

| Component | This Prototype | Production Equivalent |
|-----------|---------------|----------------------|
| VC Signing | HMAC-SHA256 | Ed25519 / BLS12-381 |
| ZK Proof | Commitment hash + HMAC | ZK-SNARK / AnonCreds / BBS+ |
| DID | SHA256 hash of alias | W3C DID on blockchain |
| Challenge/Response | UUID nonce, single-use | DIDComm protocol |
| Credential Storage | Session memory | Mobile HSM wallet |

---

## Privacy Model

The Identity Agent **never reveals**:
- Real name or student ID
- Institution, DOB, or address
- Raw VC data

It **only proves**: *"I hold a valid credential of type X, signed by a trusted issuer"*
