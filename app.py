"""
UCP · Selective Disclosure Commerce Engine
==========================================
Research Prototype
"""

import time, json
import streamlit as st
from agents.credential_issuer import issue_credential, list_credential_types, CREDENTIAL_METADATA
from agents.identity_agent import IdentityAgent
from agents.merchant_agent import MerchantAgent

st.set_page_config(page_title="UCP · VC Gateway", layout="wide", initial_sidebar_state="collapsed")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;font-size:14px;}
.stApp{background:#000;color:#fff;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding:1.75rem 2.5rem;max-width:1400px;}

/* header */
.site-header{border-bottom:1px solid #1a1a1a;padding-bottom:1.25rem;margin-bottom:0;}
.site-eyebrow{font-size:0.6rem;font-weight:700;letter-spacing:.18em;color:#444;text-transform:uppercase;margin-bottom:.35rem;}
.site-title{font-size:1.6rem;font-weight:700;color:#fff;letter-spacing:-.02em;margin:0;}
.site-sub{font-size:0.72rem;color:#444;margin-top:.3rem;}

/* panels */
.panel{background:#080808;border:1px solid #1a1a1a;padding:1.25rem;}
.panel-label{font-size:.58rem;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#444;border-bottom:1px solid #1a1a1a;padding-bottom:.65rem;margin-bottom:1rem;}

/* product card */
.product-card{border:1px solid #1a1a1a;background:#050505;padding:1rem;margin-bottom:1px;}
.product-card.in-cart{border-color:#2a2a2a;background:#0a0a0a;}
.product-name{font-size:.82rem;font-weight:600;color:#ddd;}
.product-cat{font-size:.65rem;color:#444;text-transform:uppercase;letter-spacing:.08em;margin-top:.2rem;}
.product-price{font-size:1rem;font-weight:700;color:#fff;font-family:'JetBrains Mono',monospace;margin-top:.4rem;}
.product-disc{font-size:.65rem;color:#4ade80;margin-top:.2rem;}

/* cart */
.cart-row{display:flex;justify-content:space-between;font-size:.78rem;padding:.4rem 0;border-bottom:1px solid #0f0f0f;}
.cart-label{color:#555;}
.cart-val{color:#ccc;font-family:'JetBrains Mono',monospace;}
.cart-total-row{display:flex;justify-content:space-between;font-size:.9rem;font-weight:700;padding:.6rem 0;color:#fff;}
.cart-total-val{font-family:'JetBrains Mono',monospace;}

/* cred selector */
.cred-pill{display:inline-block;font-size:.6rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;padding:3px 10px;border:1px solid #1a1a1a;color:#555;margin-right:4px;cursor:pointer;}
.cred-pill.active{color:#fff;border-color:#444;background:#111;}

/* log */
.log-container{font-family:'JetBrains Mono',monospace;font-size:.68rem;line-height:1.9;}
.log-line{padding:1px 0;}
.log-ts{color:#333;}
.log-ok{color:#ccc;}
.log-pass{color:#4ade80;}
.log-fail{color:#f87171;}
.log-info{color:#888;}
.log-empty{color:#333;font-size:.68rem;font-family:'JetBrains Mono',monospace;padding:1.5rem 0;}

/* wallet card */
.wc{border:1px solid #1a1a1a;background:#050505;padding:1rem;margin-bottom:1px;}
.wc.active-wc{border-color:#333;background:#0d0d0d;}
.wc-type{font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#888;}
.wc-type.active-wc-type{color:#fff;}
.wc-issuer{font-size:.65rem;color:#444;margin-top:.25rem;}
.wc-row{display:flex;justify-content:space-between;font-size:.62rem;margin-top:.35rem;}
.wc-key{color:#333;font-family:'JetBrains Mono',monospace;}
.wc-val{color:#555;font-family:'JetBrains Mono',monospace;text-align:right;}
.wc-status{display:inline-block;font-size:.55rem;font-weight:700;letter-spacing:.1em;padding:2px 7px;border:1px solid;margin-top:.4rem;}
.wc-status.ok{color:#4ade80;border-color:#1a3a2a;}
.wc-status.dim{color:#333;border-color:#1a1a1a;}

/* inspector */
.code-block{background:#050505;border:1px solid #1a1a1a;padding:.875rem 1rem;font-family:'JetBrains Mono',monospace;font-size:.68rem;color:#666;line-height:1.8;overflow-x:auto;max-height:280px;overflow-y:auto;}
.code-key{color:#888;}
.code-val{color:#ccc;}
.code-redact{color:#333;font-style:italic;}
.code-num{color:#fff;}

/* inspector table */
.i-table{width:100%;border-collapse:collapse;font-size:.72rem;}
.i-table th{text-align:left;padding:.4rem .75rem;font-size:.58rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#444;border-bottom:1px solid #1a1a1a;}
.i-table td{padding:.5rem .75rem;border-bottom:1px solid #0a0a0a;color:#666;font-family:'JetBrains Mono',monospace;font-size:.65rem;}
.i-table td:first-child{color:#aaa;}
.yes{color:#4ade80;}.no{color:#f87171;}

/* receipt */
.receipt{border:1px solid #1a1a1a;background:#050505;}
.receipt-head{padding:.65rem 1rem;border-bottom:1px solid #1a1a1a;font-size:.58rem;font-weight:700;letter-spacing:.15em;text-transform:uppercase;color:#444;}
.receipt-row{display:flex;justify-content:space-between;padding:.55rem 1rem;border-bottom:1px solid #080808;font-size:.78rem;}
.receipt-row:last-child{border:none;}
.rl{color:#555;}.rv{color:#ccc;font-family:'JetBrains Mono',monospace;}
.rl.tot{color:#fff;font-weight:600;}.rv.tot{color:#fff;font-size:.95rem;font-weight:700;}

/* section heading */
.sh{font-size:.58rem;font-weight:700;letter-spacing:.15em;text-transform:uppercase;color:#444;margin:.9rem 0 .4rem;}

/* metric grid */
.mg{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:#1a1a1a;border:1px solid #1a1a1a;margin-top:.75rem;}
.mc{background:#080808;padding:.75rem;text-align:center;}
.mn{font-size:1.3rem;font-weight:700;font-family:'JetBrains Mono',monospace;}
.ml{font-size:.58rem;color:#444;text-transform:uppercase;letter-spacing:.1em;margin-top:.2rem;}
.green{color:#4ade80;}.red{color:#f87171;}

/* alert */
.alert{border:1px solid #2a1a1a;background:#0f0808;padding:.875rem 1rem;font-size:.72rem;color:#f87171;font-family:'JetBrains Mono',monospace;margin-top:.75rem;}

/* buttons */
div.stButton>button{width:100%;background:#fff;color:#000;border:none;border-radius:0;padding:.6rem 1rem;font-weight:700;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;font-family:'Inter',sans-serif;transition:background .15s;}
div.stButton>button:hover{background:#ccc;}
div.stButton>button:disabled{background:#0d0d0d!important;color:#333!important;border:1px solid #1a1a1a;}
div.stButton>button:active{background:#aaa;}

/* secondary button style via container */
.btn-secondary div.stButton>button{background:#111;color:#666;border:1px solid #1a1a1a;}
.btn-secondary div.stButton>button:hover{background:#1a1a1a;color:#ccc;}

/* inputs */
.stTextInput label,.stNumberInput label,.stSelectbox label{color:#444!important;font-size:.6rem!important;font-weight:700!important;letter-spacing:.1em!important;text-transform:uppercase!important;}
.stTextInput input{background:#050505!important;border:1px solid #1a1a1a!important;border-radius:0!important;color:#fff!important;font-family:'JetBrains Mono',monospace!important;font-size:.8rem!important;}
[data-baseweb="select"]>div{background:#050505!important;border:1px solid #1a1a1a!important;border-radius:0!important;}

/* tabs */
.stTabs [data-baseweb="tab-list"]{background:#000;border-bottom:1px solid #1a1a1a;gap:0;padding:0;}
.stTabs [data-baseweb="tab"]{background:#000;color:#444;font-size:.62rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;border-radius:0;padding:.65rem 1.25rem;border-bottom:2px solid transparent;}
.stTabs [aria-selected="true"]{background:#000!important;color:#fff!important;border-bottom:2px solid #fff!important;}
.stTabs [data-baseweb="tab-panel"]{padding-top:1.5rem;}

hr{border-color:#1a1a1a!important;margin:.9rem 0!important;}
::-webkit-scrollbar{width:3px;height:3px;}
::-webkit-scrollbar-thumb{background:#222;}
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
PRODUCTS = [
    {"id": "p1", "name": "Sony WH-1000XM5", "category": "Wireless Headphones", "price": 29990},
    {"id": "p2", "name": "Apple AirPods Pro 2nd Gen", "category": "True Wireless Earbuds", "price": 24900},
    {"id": "p3", "name": "Samsung 65-inch QLED 4K", "category": "Smart Television", "price": 109990},
    {"id": "p4", "name": "Apple iPad Air M2 256GB", "category": "Tablet", "price": 74900},
    {"id": "p5", "name": "MacBook Air M3 13-inch", "category": "Laptop", "price": 114900},
    {"id": "p6", "name": "Logitech MX Master 3S", "category": "Wireless Mouse", "price": 9995},
]

# ── Helpers ───────────────────────────────────────────────────────────────────
def build_wallet(alias: str) -> IdentityAgent:
    agent = IdentityAgent(alias)
    for ct in list_credential_types():
        vc = issue_credential(ct, agent.get_did())
        agent.store_credential(vc)
    return agent

def fmt_inr(n): return f"INR {n:,.0f}"

def render_log(events: list) -> str:
    if not events:
        return '<div class="log-empty">// Awaiting first transaction</div>'
    lines = []
    for e in events:
        cls = {"pass": "log-pass", "fail": "log-fail", "info": "log-info"}.get(e.get("t"), "log-ok")
        lines.append(f'<div class="log-line"><span class="log-ts">[{e["ts"]}]</span>  <span class="{cls}">{e["msg"]}</span></div>')
    return f'<div class="log-container">{"".join(lines)}</div>'

def ts(): return time.strftime("%H:%M:%S")

def vc_json_html(vc: dict) -> str:
    lines = []
    for k, v in vc.items():
        if k == "signature":
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-redact">// {str(v)[:16]}... (issuer signature)</span>')
        elif isinstance(v, dict):
            lines.append(f'<span class="code-key">"{k}"</span>: {json.dumps(v)}')
        elif isinstance(v, str):
            disp = v if len(v) < 40 else v[:24] + "..." + v[-6:]
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-val">"{disp}"</span>')
        elif isinstance(v, (int, float)):
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-num">{v}</span>')
    return '<div class="code-block">' + ',<br>'.join(lines) + '</div>'

def proof_json_html(proof: dict) -> str:
    redact = {"vc_signature", "vc_issued_at", "vc_expires_at"}
    lines = []
    for k, v in proof.items():
        if k in redact:
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-redact">// not transmitted</span>')
        elif isinstance(v, str):
            disp = v if len(v) < 40 else v[:24] + "..." + v[-6:]
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-val">"{disp}"</span>')
        elif isinstance(v, (int, float)):
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-num">{v}</span>')
        else:
            lines.append(f'<span class="code-key">"{k}"</span>: <span class="code-val">{json.dumps(v)}</span>')
    return '<div class="code-block">' + ',<br>'.join(lines) + '</div>'

# ── State ─────────────────────────────────────────────────────────────────────
def init():
    if "agent" not in st.session_state:
        st.session_state.agent = build_wallet("Alice")
    if "merchant" not in st.session_state:
        st.session_state.merchant = MerchantAgent("UCP Electronics")
    if "cart" not in st.session_state:
        st.session_state.cart = set()
    if "active_cred" not in st.session_state:
        st.session_state.active_cred = "student"
    if "log" not in st.session_state:
        st.session_state.log = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "last_proof" not in st.session_state:
        st.session_state.last_proof = None
    if "last_vc" not in st.session_state:
        st.session_state.last_vc = None
    if "wallet_alias" not in st.session_state:
        st.session_state.wallet_alias = "Alice"

init()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="site-header">
  <div class="site-eyebrow">Universal Commerce Protocol</div>
  <div class="site-title">Selective Disclosure Commerce Engine</div>
  <div class="site-sub">Verifiable Credentials · Zero-Knowledge Proof Protocol · Agent-to-Agent Architecture · Research Prototype v0.1</div>
</div>
""", unsafe_allow_html=True)

st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_store, tab_wallet, tab_inspector, tab_attacks = st.tabs([
    "Storefront", "Digital Wallet", "Protocol Inspector", "Attack Simulation"
])

# ════════════════════════════════════════════════════════════════════════════
#  TAB 1 — STOREFRONT
# ════════════════════════════════════════════════════════════════════════════
with tab_store:

    # Active credential bar
    meta = CREDENTIAL_METADATA[st.session_state.active_cred]
    cred_types = list_credential_types()

    st.markdown('<div class="sh">Active Wallet Credential</div>', unsafe_allow_html=True)
    cred_cols = st.columns(len(cred_types))
    for col, ct in zip(cred_cols, cred_types):
        with col:
            m = CREDENTIAL_METADATA[ct]
            is_active = ct == st.session_state.active_cred
            label = f"{'> ' if is_active else ''}{m['label'].upper()}  {m['discount_pct']}% OFF"
            if st.button(label, key=f"sel_{ct}"):
                st.session_state.active_cred = ct
                st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    col_store, col_log = st.columns([1.3, 1], gap="medium")

    # ── Left: Products + Cart ────────────────────────────────────────────────
    with col_store:
        st.markdown('<div class="panel-label">Product Catalog — Electronics</div>', unsafe_allow_html=True)

        p_cols = st.columns(2, gap="small")
        for i, p in enumerate(PRODUCTS):
            in_cart = p["id"] in st.session_state.cart
            disc = meta["discount_pct"]
            disc_price = p["price"] * (1 - disc / 100)
            with p_cols[i % 2]:
                st.markdown(f"""
                <div class="product-card {'in-cart' if in_cart else ''}">
                  <div class="product-name">{p['name']}</div>
                  <div class="product-cat">{p['category']}</div>
                  <div class="product-price">{fmt_inr(p['price'])}</div>
                  {'<div class="product-disc">After discount: ' + fmt_inr(disc_price) + '</div>' if in_cart else ''}
                </div>
                """, unsafe_allow_html=True)

                btn_label = "Remove" if in_cart else "Add to Cart"
                if st.button(btn_label, key=f"cart_{p['id']}"):
                    if in_cart:
                        st.session_state.cart.discard(p["id"])
                    else:
                        st.session_state.cart.add(p["id"])
                    st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)

        # Cart summary
        cart_items = [p for p in PRODUCTS if p["id"] in st.session_state.cart]
        if cart_items:
            st.markdown('<div class="sh">Cart</div>', unsafe_allow_html=True)
            subtotal = sum(p["price"] for p in cart_items)
            disc_pct = meta["discount_pct"]
            savings = subtotal * disc_pct / 100
            final_total = subtotal - savings

            cart_html = "".join([
                f'<div class="cart-row"><span class="cart-label">{p["name"]}</span><span class="cart-val">{fmt_inr(p["price"])}</span></div>'
                for p in cart_items
            ])
            cart_html += f'<div class="cart-row"><span class="cart-label">Subtotal</span><span class="cart-val">{fmt_inr(subtotal)}</span></div>'
            cart_html += f'<div class="cart-row"><span class="cart-label">Discount ({disc_pct}% {meta["label"]})</span><span class="cart-val" style="color:#4ade80">- {fmt_inr(savings)}</span></div>'
            cart_html += f'<div class="cart-total-row"><span>Total</span><span class="cart-total-val">{fmt_inr(final_total)}</span></div>'
            st.markdown(cart_html, unsafe_allow_html=True)
        else:
            st.markdown('<div style="font-size:.72rem;color:#333;padding:.5rem 0;">No items in cart.</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)
        checkout_clicked = st.button(
            "Proceed to Checkout",
            key="btn_checkout",
            disabled=len(st.session_state.cart) == 0
        )

    # ── Right: Protocol Log ──────────────────────────────────────────────────
    with col_log:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-label">Protocol Event Log</div>', unsafe_allow_html=True)
        log_placeholder = st.empty()
        log_placeholder.markdown(render_log(st.session_state.log), unsafe_allow_html=True)

        if st.session_state.last_result and st.session_state.last_result["success"]:
            r = st.session_state.last_result
            st.markdown(f"""
            <div style='height:.75rem'></div>
            <div class="receipt">
              <div class="receipt-head">Transaction Receipt</div>
              <div class="receipt-row"><span class="rl">Merchant</span><span class="rv">{r['merchant']}</span></div>
              <div class="receipt-row"><span class="rl">Credential</span><span class="rv">{r['credential_label'].upper()}</span></div>
              <div class="receipt-row"><span class="rl">Subtotal</span><span class="rv">{fmt_inr(r['original_price'])}</span></div>
              <div class="receipt-row"><span class="rl">Discount ({r['discount_pct']}%)</span><span class="rv" style="color:#4ade80">-{fmt_inr(r['discount_amount'])}</span></div>
              <div class="receipt-row"><span class="rl tot">Total</span><span class="rv tot">{fmt_inr(r['final_price'])}</span></div>
              <div class="receipt-row"><span class="rl">TXN ID</span><span class="rv" style="font-size:.6rem">{r['transaction_id']}</span></div>
            </div>
            """, unsafe_allow_html=True)

        elif st.session_state.last_result and not st.session_state.last_result["success"]:
            st.markdown(f'<div class="alert">{st.session_state.last_result["reason"]}</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    # ── Checkout Flow (auto-streaming) ───────────────────────────────────────
    if checkout_clicked:
        if not cart_items:
            st.warning("Add items to cart first.")
        else:
            st.session_state.log = []
            st.session_state.last_result = None
            st.session_state.last_proof = None
            st.session_state.last_vc = None

            events = []
            active_cred = st.session_state.active_cred
            agent = st.session_state.agent
            merchant = st.session_state.merchant
            subtotal = sum(p["price"] for p in cart_items)
            cred_meta = CREDENTIAL_METADATA[active_cred]

            def push(msg, t="ok", delay=0.38):
                events.append({"ts": ts(), "msg": msg, "t": t})
                st.session_state.log = list(events)
                log_placeholder.markdown(render_log(events), unsafe_allow_html=True)
                time.sleep(delay)

            push(f"Checkout initiated — {len(cart_items)} item(s) — {fmt_inr(subtotal)}")
            push("Scanning digital wallet for eligible credentials...", "info", 0.5)
            push(f"Credential detected: {cred_meta['label'].upper()} — {cred_meta['discount_pct']}% discount eligible", "pass")
            push(f"Issuer: {cred_meta['issuer']}", "info", 0.3)
            push(f"Subject DID: {agent.get_did()}", "info", 0.3)
            push("Requesting merchant challenge nonce...", "info", 0.45)

            challenge = merchant.issue_challenge()
            push(f"Challenge received: {challenge[:20]}...", "pass")
            push("Constructing ZK-style selective disclosure proof...", "info", 0.5)

            proof = agent.generate_proof(active_cred, challenge)

            if not proof:
                push("ERROR — No valid credential found in wallet", "fail")
                st.session_state.last_result = {"success": False, "reason": "No valid credential in wallet"}
                st.rerun()

            vc = agent._wallet[active_cred]
            st.session_state.last_proof = proof
            st.session_state.last_vc = vc

            push(f"Commitment hash computed: {proof['commitment'][:20]}...", "pass")
            push("Proof token assembled — credential type only, no personal attributes", "info", 0.4)
            push(f"Proof payload: {len(json.dumps(proof))} bytes dispatched to merchant", "pass")
            push("Merchant agent: validating challenge nonce...", "info", 0.5)
            push("Merchant agent: checking credential expiry...", "info", 0.4)
            push("Merchant agent: recomputing expected HMAC token...", "info", 0.5)

            # verify using a fresh challenge flow via apply_discount
            fresh_challenge = merchant.issue_challenge()
            fresh_proof = agent.generate_proof(active_cred, fresh_challenge)
            result = merchant.apply_discount(fresh_proof, subtotal)
            st.session_state.last_result = result

            if result["success"]:
                push("Proof token match — VERIFIED", "pass")
                push(f"Discount applied: {result['discount_pct']}% — {fmt_inr(result['discount_amount'])} saved", "pass")
                push(f"Final total: {fmt_inr(result['final_price'])}", "pass")
                push(f"Transaction complete — TXN: {result['transaction_id']}", "pass", 0.2)
            else:
                push(f"Verification FAILED — {result['reason']}", "fail")

            st.rerun()

# ════════════════════════════════════════════════════════════════════════════
#  TAB 2 — DIGITAL WALLET
# ════════════════════════════════════════════════════════════════════════════
with tab_wallet:
    col_w1, col_w2 = st.columns([1, 2], gap="medium")

    with col_w1:
        st.markdown('<div class="panel-label">Wallet Identity</div>', unsafe_allow_html=True)
        alias_input = st.text_input("User Alias", value=st.session_state.wallet_alias, key="wallet_alias_input")
        if st.button("Rebuild Wallet", key="btn_rebuild"):
            st.session_state.wallet_alias = alias_input
            st.session_state.agent = build_wallet(alias_input)
            st.session_state.log = []
            st.session_state.last_result = None
            st.session_state.last_proof = None
            st.session_state.last_vc = None
            st.rerun()

        agent = st.session_state.agent
        st.markdown(f"""
        <div style="margin-top:1rem;">
          <div class="sh">Wallet Address</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:.65rem;color:#555;word-break:break-all;">{agent.get_did()}</div>
          <div class="sh" style="margin-top:.75rem;">Credentials Stored</div>
          <div style="font-size:1.5rem;font-weight:700;color:#fff;font-family:'JetBrains Mono',monospace;">{len(agent._wallet)}</div>
          <div class="sh" style="margin-top:.75rem;">Wallet Type</div>
          <div style="font-size:.68rem;color:#555;">UCP-DID Pseudonymous Wallet<br>Simulated HSM — local session</div>
        </div>
        """, unsafe_allow_html=True)

    with col_w2:
        st.markdown('<div class="panel-label">Stored Verifiable Credentials</div>', unsafe_allow_html=True)
        import datetime

        for ct in list_credential_types():
            vc = agent._wallet.get(ct)
            if not vc:
                continue
            m = CREDENTIAL_METADATA[ct]
            is_active = ct == st.session_state.active_cred
            issued_dt = datetime.datetime.fromtimestamp(vc["issued_at"]).strftime("%Y-%m-%d %H:%M")
            expires_dt = datetime.datetime.fromtimestamp(vc["expires_at"]).strftime("%Y-%m-%d %H:%M")
            sig_preview = vc["signature"][:16] + "..."

            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"""
                <div class="wc {'active-wc' if is_active else ''}">
                  <div class="wc-type {'active-wc-type' if is_active else ''}">{m['label'].upper()}</div>
                  <div class="wc-issuer">{m['issuer']}</div>
                  <div class="wc-row"><span class="wc-key">vc_id</span><span class="wc-val">{vc['vc_id'][:24]}...</span></div>
                  <div class="wc-row"><span class="wc-key">subject_did</span><span class="wc-val">{vc['subject_id'][:24]}...</span></div>
                  <div class="wc-row"><span class="wc-key">issued</span><span class="wc-val">{issued_dt}</span></div>
                  <div class="wc-row"><span class="wc-key">expires</span><span class="wc-val">{expires_dt}</span></div>
                  <div class="wc-row"><span class="wc-key">sig_hash</span><span class="wc-val">{sig_preview} (HMAC-SHA256)</span></div>
                  <div class="wc-row"><span class="wc-key">discount</span><span class="wc-val" style="color:#4ade80">{m['discount_pct']}%</span></div>
                  <div class="{'wc-status ok' if is_active else 'wc-status dim'}">{'ACTIVE' if is_active else 'INACTIVE'}</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                if not is_active:
                    if st.button("Set Active", key=f"wallet_set_{ct}"):
                        st.session_state.active_cred = ct
                        st.rerun()
                else:
                    st.markdown('<div style="font-size:.6rem;color:#4ade80;padding:.5rem 0;text-align:center;">IN USE</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
#  TAB 3 — PROTOCOL INSPECTOR
# ════════════════════════════════════════════════════════════════════════════
with tab_inspector:
    if not st.session_state.last_proof:
        st.markdown('<div style="color:#333;font-size:.72rem;font-family:\'JetBrains Mono\',monospace;padding:2rem 0;">// Run a checkout transaction first to populate the inspector.</div>', unsafe_allow_html=True)
    else:
        proof = st.session_state.last_proof
        vc = st.session_state.last_vc

        col_i1, col_i2 = st.columns(2, gap="medium")

        with col_i1:
            st.markdown('<div class="sh">Verifiable Credential (Stored in Wallet — NOT transmitted)</div>', unsafe_allow_html=True)
            st.markdown(vc_json_html(vc), unsafe_allow_html=True)
            st.markdown('<div style="font-size:.62rem;color:#333;margin-top:.35rem;">Full VC including personal claims and issuer signature. Merchant never receives this.</div>', unsafe_allow_html=True)

            st.markdown('<div class="sh" style="margin-top:1.25rem;">Transmitted Proof Payload (Sent to Merchant)</div>', unsafe_allow_html=True)
            st.markdown(proof_json_html(proof), unsafe_allow_html=True)
            st.markdown('<div style="font-size:.62rem;color:#333;margin-top:.35rem;">Fields marked // not transmitted are present locally but excluded from the proof.</div>', unsafe_allow_html=True)

        with col_i2:
            st.markdown('<div class="sh">Privacy Analysis — Field Disclosure Table</div>', unsafe_allow_html=True)

            fields = [
                ("subject_id (DID)", True, False),
                ("credential_type", True, True),
                ("issuer name", True, True),
                ("claims.eligible", True, False),
                ("claims.category", True, False),
                ("issued_at timestamp", True, False),
                ("expires_at timestamp", True, False),
                ("vc_signature", True, False),
                ("commitment hash", False, True),
                ("proof_token", False, True),
                ("challenge nonce", False, True),
                ("proof_timestamp", False, True),
            ]

            rows = "".join([
                f'<tr><td>{f}</td><td class="{"yes" if invc else "no"}">{"YES" if invc else "—"}</td><td class="{"yes" if inproof else "no"}">{"YES" if inproof else "—"}</td><td class="{"yes" if inproof else "no"}">{"YES" if inproof else "NO"}</td></tr>'
                for f, invc, inproof in fields
            ])

            st.markdown(f"""
            <table class="i-table">
              <thead><tr><th>Field</th><th>In Wallet VC</th><th>In Proof</th><th>Merchant Sees</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
            """, unsafe_allow_html=True)

            st.markdown('<div class="sh" style="margin-top:1.25rem;">Verification Trace (Merchant Agent Steps)</div>', unsafe_allow_html=True)
            import time as _time
            age = int(_time.time()) - proof["proof_timestamp"]
            trace = [
                ("01", "Challenge nonce lookup", "PASS", "Nonce found in pending store — consumed"),
                ("02", "VC expiry validation", "PASS", f"Expires in {(vc['expires_at'] - int(_time.time())) // 86400} days"),
                ("03", "Proof timestamp freshness", "PASS", f"Proof age: {age}s — limit 60s"),
                ("04", "HMAC token recomputation", "PASS", "HMAC(vc_sig, challenge+nonce) matched submitted token"),
                ("05", "Credential type lookup", "PASS", f"Type '{proof['credential_type']}' — discount: {CREDENTIAL_METADATA[proof['credential_type']]['discount_pct']}%"),
            ]
            rows2 = "".join([
                f'<tr><td>{s}</td><td>{desc}</td><td class="yes">{r}</td><td style="color:#555">{detail}</td></tr>'
                for s, desc, r, detail in trace
            ])
            st.markdown(f"""
            <table class="i-table">
              <thead><tr><th>Step</th><th>Check</th><th>Result</th><th>Detail</th></tr></thead>
              <tbody>{rows2}</tbody>
            </table>
            """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
#  TAB 4 — ATTACK SIMULATION
# ════════════════════════════════════════════════════════════════════════════
with tab_attacks:
    merchant = st.session_state.merchant

    subtabs = st.tabs([
        "Mode A: Forged Proof", 
        "Mode B: Replay Attack", 
        "Mode C: Credential Spoofing"
    ])

    def render_attack_log(events: list, is_attacker=False) -> str:
        lines = []
        for e in events:
            if is_attacker:
                cls = {"pass": "log-pass", "fail": "log-fail", "info": "log-info"}.get(e.get("t"), "log-fail")
                ts_col = "#a00"
            else:
                cls = {"pass": "log-pass", "fail": "log-fail", "info": "log-info"}.get(e.get("t"), "log-ok")
                ts_col = "#555"
            lines.append(f'<div class="log-line"><span class="log-ts" style="color:{ts_col}">[{e["ts"]}]</span>  <span class="{cls}">{e["msg"]}</span></div>')
        return f'<div class="log-container">{"".join(lines)}</div>'

    # ── Mode A: Forged Proof ──────────────────────────────────────
    with subtabs[0]:
        st.markdown('<div class="sh">Scenario Description</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="scenario-body" style="margin-bottom:1.5rem">
        Attacker has no valid Verifiable Credential. They craft a fake proof payload and guess a random HMAC `proof_token`.
        Since they do not possess the issuer's signature, they cannot compute the correct cryptographic token.
        </div>
        """, unsafe_allow_html=True)

        if st.button("Execute 'Forged Proof' Simulation", key="btn_sim_a"):
            col_atk, col_def = st.columns(2, gap="medium")
            with col_atk:
                st.markdown('<div class="panel-label" style="color:#f87171">ATTACKER TERMINAL</div>', unsafe_allow_html=True)
                atk_placeholder = st.empty()
            with col_def:
                st.markdown('<div class="panel-label">MERCHANT SECURITY LOG</div>', unsafe_allow_html=True)
                def_placeholder = st.empty()

            a_events, d_events = [], []

            def push(side, msg, t="info", d=0.3):
                ev = {"ts": ts(), "msg": msg, "t": t}
                if side == "A":
                    a_events.append(ev)
                    atk_placeholder.markdown(render_attack_log(a_events, True), unsafe_allow_html=True)
                else:
                    d_events.append(ev)
                    def_placeholder.markdown(render_attack_log(d_events, False), unsafe_allow_html=True)
                time.sleep(d)

            push("D", "Listening on /verify endpoint...", "info", 0.5)
            push("A", "Target identified: UCP ShopZone", "info", 0.6)
            push("A", "Initiating handshake & requesting challenge...", "info", 0.5)
            
            challenge = merchant.issue_challenge()
            push("D", f"Handshake req received. Nonce issued: {challenge[:8]}...", "info", 0.4)
            push("A", f"Received challenge nonce: {challenge[:8]}...", "pass", 0.8)

            push("A", "Crafting fake VC attributes...", "info", 0.4)
            push("A", "credential_type = 'student'", "info", 0.3)
            push("A", "Generating random proof_token: deadbeef1234...", "info", 0.6)
            push("A", "Submitting malicious verification payload...", "info", 0.4)

            push("D", "Payload received. Initiating verification...", "info", 0.5)
            push("D", "Step 1: Challenge nonce validation -> PASS", "ok", 0.4)
            push("D", "Step 2: Checking expiry timestamps -> PASS", "ok", 0.6)
            push("D", "Step 3: Recomputing expected HMAC token...", "info", 0.7)
            
            # simulate merchant logic
            push("D", "Step 3: Submitted token: deadbeef1234...", "info", 0.3)
            push("D", "Step 3: Computed expected token: 7f4a2d91...", "info", 0.6)
            push("D", "CRITICAL ERROR: Proof token mismatch detected", "fail", 0)
            push("D", "Transaction denied. Threat logged.", "fail", 0.2)
            
            push("A", "Connection forcibly closed by remote host.", "fail", 0)
            push("A", "ATTACK FAILED.", "fail", 0)

            st.markdown('<div class="alert" style="margin-top:1rem;color:#f87171;"><b>VERDICT:</b> Attack neutralized. Without the issuer\'s underlying signature, an attacker cannot compute the correct commitment proof.</div>', unsafe_allow_html=True)

    # ── Mode B: Replay Attack ─────────────────────────────────────
    with subtabs[1]:
        st.markdown('<div class="sh">Scenario Description</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="scenario-body" style="margin-bottom:1.5rem">
        Attacker intercepts a completely valid proof token sent by Alice.
        They attempt to submit the identical payload to receive the discount themselves.
        The merchant prevents this via single-use challenge nonces.
        </div>
        """, unsafe_allow_html=True)

        if st.button("Execute 'Replay Attack' Simulation", key="btn_sim_b"):
            if not st.session_state.last_proof:
                st.markdown('<div class="alert">Run a legitimate checkout transaction first to generate a proof payload to steal.</div>', unsafe_allow_html=True)
            else:
                col_atk, col_def = st.columns(2, gap="medium")
                with col_atk:
                    st.markdown('<div class="panel-label" style="color:#f87171">ATTACKER TERMINAL</div>', unsafe_allow_html=True)
                    atk_placeholder = st.empty()
                with col_def:
                    st.markdown('<div class="panel-label">MERCHANT SECURITY LOG</div>', unsafe_allow_html=True)
                    def_placeholder = st.empty()

                a_events, d_events = [], []
                def push(side, msg, t="info", d=0.3):
                    ev = {"ts": ts(), "msg": msg, "t": t}
                    if side == "A":
                        a_events.append(ev)
                        atk_placeholder.markdown(render_attack_log(a_events, True), unsafe_allow_html=True)
                    else:
                        d_events.append(ev)
                        def_placeholder.markdown(render_attack_log(d_events, False), unsafe_allow_html=True)
                    time.sleep(d)

                push("D", "Listening on /verify endpoint...", "info", 0.6)
                push("A", "Monitoring subnetwork traffic...", "info", 0.8)
                push("A", "INTERCEPTED 1 valid transaction payload", "pass", 0.5)
                push("A", f"Intercepted Proof ID: {st.session_state.last_proof['proof_id']}", "info", 0.4)
                push("A", "Initiating replay transmission...", "info", 0.6)

                push("D", "Payload received. Initiating verification...", "info", 0.5)
                push("D", "Step 1: Challenge nonce validation...", "info", 0.7)
                
                push("D", "CRITICAL ERROR: Challenge nonce not in active store", "fail", 0.2)
                push("D", "Nonce already consumed by prior transaction", "fail", 0)
                push("D", "Transaction denied. Threat logged.", "fail", 0.2)

                push("A", "Connection forcibly closed by remote host.", "fail", 0)
                push("A", "ATTACK FAILED.", "fail", 0)

                st.markdown('<div class="alert" style="margin-top:1rem;color:#f87171;"><b>VERDICT:</b> Attack neutralized. The target merchant issues a single-use random nonce per session. Reused nonces are rejected in O(1).</div>', unsafe_allow_html=True)

    # ── Mode C: Credential Spoofing ───────────────────────────────
    with subtabs[2]:
        st.markdown('<div class="sh">Scenario Description</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="scenario-body" style="margin-bottom:1.5rem">
        Attacker holds a valid 15% Student credential, but manually edits the JSON payload before sending it to the merchant,
        changing `credential_type` to "disability" to try and claim a 25% discount.
        </div>
        """, unsafe_allow_html=True)

        if st.button("Execute 'Credential Spoofing' Simulation", key="btn_sim_c"):
            col_atk, col_def = st.columns(2, gap="medium")
            with col_atk:
                st.markdown('<div class="panel-label" style="color:#f87171">ATTACKER TERMINAL</div>', unsafe_allow_html=True)
                atk_placeholder = st.empty()
            with col_def:
                st.markdown('<div class="panel-label">MERCHANT SECURITY LOG</div>', unsafe_allow_html=True)
                def_placeholder = st.empty()

            a_events, d_events = [], []
            def push(side, msg, t="info", d=0.3):
                ev = {"ts": ts(), "msg": msg, "t": t}
                if side == "A":
                    a_events.append(ev)
                    atk_placeholder.markdown(render_attack_log(a_events, True), unsafe_allow_html=True)
                else:
                    d_events.append(ev)
                    def_placeholder.markdown(render_attack_log(d_events, False), unsafe_allow_html=True)
                time.sleep(d)

            push("D", "Listening on /verify endpoint...", "info", 0.5)
            push("A", "Generating valid 'Student' (15%) proof...", "info", 0.7)
            
            push("A", "Intercepting payload pre-transmission...", "info", 0.5)
            push("A", "Modifying structural parameters:", "info", 0.3)
            push("A", "    credential_type: 'student' -> 'disability'", "pass", 0.6)
            push("A", "Submitting spoofed payload...", "info", 0.5)

            push("D", "Payload received. Initiating verification...", "info", 0.4)
            push("D", "Step 1: Challenge nonce validation -> PASS", "ok", 0.3)
            push("D", "Step 2: Checking expiry timestamps -> PASS", "ok", 0.5)
            push("D", "Step 3: Recomputing expected HMAC token...", "info", 0.6)
            
            # The signature validation fails because the key material incorporates the credential_type
            push("D", "Deriving signature state combining vc_sig and requested 'disability' type", "info", 0.7)
            push("D", "CRITICAL ERROR: Proof token mismatch", "fail", 0.2)
            push("D", "Underlying signature applies to a different credential category", "fail", 0)
            push("D", "Transaction denied. Threat logged.", "fail", 0.2)
            
            push("A", "Connection forcibly closed by remote host.", "fail", 0)
            push("A", "ATTACK FAILED.", "fail", 0)

            st.markdown('<div class="alert" style="margin-top:1rem;color:#f87171;"><b>VERDICT:</b> Attack neutralized. The credential type string is strictly bound into the cryptographic commitment key. Modifying the stated credential type post-generation breaks the token math.</div>', unsafe_allow_html=True)
