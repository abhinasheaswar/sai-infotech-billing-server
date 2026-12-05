import json


def render_web_ui(company: dict, auth_required: bool = False) -> str:
    company_json = json.dumps(company, ensure_ascii=False)
    auth_flag = "true" if auth_required else "false"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>SAI INFOTECH | Cloud Billing</title>
<style>
  :root {{
    --blue: #123B75;
    --blue-light: #1E54A3;
    --orange: #F28C00;
    --bg: #F3F6FB;
    --card: #FFFFFF;
    --text: #1F2E43;
    --muted: #64748B;
    --border: #DCE4F0;
    --green: #15803D;
    --red: #B91C1C;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  body {{
    margin: 0; font-family: 'Segoe UI', system-ui, -apple-system, Roboto, sans-serif;
    background: var(--bg); color: var(--text); padding-bottom: 76px;
  }}
  header {{
    background: var(--blue); color: #fff; padding: 14px 16px;
    display: flex; align-items: center; justify-content: space-between;
    position: sticky; top: 0; z-index: 50; box-shadow: 0 2px 8px rgba(0,0,0,.15);
  }}
  header h1 {{ margin: 0; font-size: 18px; letter-spacing: .3px; }}
  header small {{ color: #C7DBF7; font-size: 11px; display: block; }}
  .badge {{
    background: rgba(255,255,255,.15); color: #FFD28A; padding: 4px 10px;
    border-radius: 20px; font-size: 11px; font-weight: 600; cursor: pointer;
    border: 1px solid rgba(255,255,255,.25);
  }}
  .container {{ max-width: 960px; margin: 0 auto; padding: 14px; }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px; margin-bottom: 14px; box-shadow: 0 1px 4px rgba(18,59,117,.05);
  }}
  .card h2 {{
    margin: 0 0 12px; font-size: 14px; color: var(--blue);
    text-transform: uppercase; letter-spacing: .5px;
    border-bottom: 1px solid var(--border); padding-bottom: 8px;
  }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
  .stats-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 14px; }}
  @media (min-width: 680px) {{
    .stats-grid {{ grid-template-columns: repeat(4, 1fr); }}
  }}
  .stat-card {{
    background: #fff; border: 1px solid var(--border); border-radius: 12px;
    padding: 12px 14px; border-left: 4px solid var(--blue);
  }}
  .stat-card.orange {{ border-left-color: var(--orange); }}
  .stat-card.green {{ border-left-color: var(--green); }}
  .stat-card.red {{ border-left-color: var(--red); }}
  .stat-card label {{ font-size: 11px; color: var(--muted); font-weight: 700; display: block; }}
  .stat-card .val {{ font-size: 19px; font-weight: 800; color: var(--blue); margin-top: 4px; }}
  .stat-card .sub {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
  label.fld {{ display: block; font-size: 11px; font-weight: 700; color: #475569; margin-bottom: 4px; }}
  input, select, textarea {{
    width: 100%; padding: 9px 10px; border: 1px solid #CBD5E1; border-radius: 8px;
    font-size: 14px; background: #fff; color: var(--text); font-family: inherit;
  }}
  input:focus, select:focus {{ outline: none; border-color: var(--blue); box-shadow: 0 0 0 2px rgba(18,59,117,.14); }}
  .row-inline {{ display: flex; gap: 8px; align-items: center; }}
  .btn {{
    border: none; border-radius: 8px; padding: 10px 14px; font-size: 13px;
    font-weight: 700; cursor: pointer; display: inline-flex; align-items: center;
    justify-content: center; gap: 6px;
  }}
  .btn-primary {{ background: var(--blue); color: #fff; }}
  .btn-orange {{ background: var(--orange); color: #fff; }}
  .btn-light {{ background: #E5ECF6; color: var(--blue); }}
  .btn-danger {{ background: #FEE2E2; color: var(--red); padding: 6px 10px; font-size: 12px; }}
  .btn-sm {{ padding: 6px 10px; font-size: 12px; }}
  .btn-block {{ width: 100%; }}
  .item-row {{
    display: grid; grid-template-columns: 1fr 72px 92px 34px; gap: 6px;
    align-items: center; margin-bottom: 8px;
  }}
  .totals-box {{
    background: #EAF0F8; border-radius: 10px; padding: 12px; margin-top: 10px;
  }}
  .totals-line {{ display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 5px; }}
  .totals-grand {{
    display: flex; justify-content: space-between; font-size: 18px; font-weight: 800;
    color: var(--blue); border-top: 1px solid #CBD5E1; padding-top: 8px; margin-top: 6px;
  }}
  .list-item {{
    display: flex; justify-content: space-between; align-items: center; gap: 10px;
    padding: 11px 0; border-bottom: 1px solid #EDF2F7;
  }}
  .list-item:last-child {{ border-bottom: none; }}
  .list-title {{ font-weight: 700; font-size: 14px; color: var(--text); }}
  .list-sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .pill {{
    display: inline-block; font-size: 10px; font-weight: 700; padding: 2px 7px;
    border-radius: 10px; background: #E0ECFF; color: var(--blue); margin-left: 4px;
  }}
  .pill.credit {{ background: #FEF3C7; color: #B45309; }}
  .bottom-nav {{
    position: fixed; bottom: 0; left: 0; right: 0; height: 62px;
    background: #fff; border-top: 1px solid var(--border);
    display: grid; grid-template-columns: repeat(4, 1fr); z-index: 60;
    box-shadow: 0 -2px 10px rgba(0,0,0,.06);
  }}
  .nav-btn {{
    background: none; border: none; color: var(--muted); font-size: 11px; font-weight: 700;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; cursor: pointer;
  }}
  .nav-btn.active {{ color: var(--blue); border-top: 3px solid var(--orange); }}
  .nav-btn span.ico {{ font-size: 18px; line-height: 1; }}
  .toast {{
    position: fixed; top: 70px; left: 50%; transform: translateX(-50%);
    background: #0F172A; color: #fff; padding: 10px 18px; border-radius: 24px;
    font-size: 13px; font-weight: 600; z-index: 200; display: none;
    box-shadow: 0 4px 14px rgba(0,0,0,.25);
  }}
  .modal-bg {{
    position: fixed; inset: 0; background: rgba(15,23,42,.55);
    display: none; align-items: center; justify-content: center; padding: 14px; z-index: 150;
  }}
  .modal-bg.open {{ display: flex; }}
  .modal {{
    background: #fff; border-radius: 12px; max-width: 720px; width: 100%;
    max-height: 90vh; overflow-y: auto; padding: 18px;
  }}
  .inv-table {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13px; }}
  .inv-table th {{ background: var(--blue); color: #fff; padding: 8px; text-align: left; }}
  .inv-table td {{ border: 1px solid #CBD5E1; padding: 7px 8px; }}
  .inv-table .num {{ text-align: right; }}
  .status-msg {{ font-size: 12px; font-weight: 600; margin-top: 4px; min-height: 16px; }}
  @media print {{
    header, .bottom-nav, .no-print, .container {{ display: none !important; }}
    .modal-bg {{ position: static; background: none; padding: 0; display: block !important; }}
    .modal {{ max-height: none; overflow: visible; box-shadow: none; padding: 0; }}
  }}
</style>
</head>
<body>
<header>
  <div>
    <h1>SAI INFOTECH</h1>
    <small id="hdr-sub">Cloud Billing • PC + Mobile Synced</small>
  </div>
  <div style="display:flex;gap:8px;align-items:center;">
    <button class="badge" onclick="syncAll(true)">⟳ Sync</button>
    <button class="badge" id="logout-btn" onclick="logoutUser()">Sign Out</button>
  </div>
</header>

<!-- LOGIN OVERLAY -->
<div class="modal-bg" id="login-modal" style="background:rgba(18,59,117,.94);z-index:300;">
  <div class="modal" style="max-width:390px;padding:24px;">
    <div style="text-align:center;margin-bottom:16px;">
      <div style="font-size:22px;font-weight:800;color:var(--blue);">SAI INFOTECH</div>
      <div style="font-size:12px;color:var(--muted);margin-top:2px;">Billing Software v14 • Sign In</div>
    </div>
    <div style="margin-bottom:10px;">
      <label class="fld">Username</label>
      <input id="login-user" autocomplete="username" placeholder="Enter username">
    </div>
    <div style="margin-bottom:12px;">
      <label class="fld">Password</label>
      <input id="login-pass" type="password" autocomplete="current-password" placeholder="Enter password" onkeydown="if(event.key==='Enter')submitLogin()">
    </div>
    <div id="login-err" style="color:var(--red);font-size:12px;font-weight:700;min-height:18px;margin-bottom:8px;"></div>
    <button class="btn btn-primary btn-block" id="login-submit" onclick="submitLogin()">Sign In</button>
  </div>
</div>

<div class="toast" id="toast"></div>

<div class="container">
  <!-- TAB 1: NEW BILL -->
  <section id="tab-bill" class="tab-panel active">
    <div class="card">
      <h2>Invoice Details</h2>
      <div class="grid-2">
        <div><label class="fld">Invoice No</label><input id="f-inv-no" placeholder="SAI-26-0001"></div>
        <div><label class="fld">Date (DD-MM-YYYY)</label><input id="f-inv-date"></div>
        <div>
          <label class="fld">Bill Type</label>
          <select id="f-bill-type" onchange="recalc()">
            <option>GST Invoice</option>
            <option>Non-GST Invoice</option>
          </select>
        </div>
        <div>
          <label class="fld">Payment Mode</label>
          <select id="f-pay-mode">
            <option>Cash</option>
            <option>UPI</option>
            <option>Card</option>
            <option>Bank Transfer</option>
            <option>Credit</option>
          </select>
        </div>
        <div>
          <label class="fld">Tax Mode</label>
          <select id="f-tax-mode" onchange="recalc()">
            <option>Intra-state (CGST + SGST)</option>
            <option>Inter-state (IGST)</option>
          </select>
        </div>
        <div class="grid-2">
          <div><label class="fld">GST %</label><input id="f-gst-rate" type="number" step="0.5" value="18" oninput="recalc()"></div>
          <div><label class="fld">Disc %</label><input id="f-disc-pct" type="number" step="0.5" value="0" oninput="recalc()"></div>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>Customer Details</h2>
      <div class="grid-2">
        <div>
          <label class="fld">Mobile Number (auto-fill)</label>
          <div class="row-inline">
            <input id="f-c-phone" type="tel" placeholder="10-digit mobile" oninput="onPhoneInput()">
            <button class="btn btn-light btn-sm" type="button" onclick="lookupPhone(true)">Find</button>
          </div>
          <div class="status-msg" id="phone-status"></div>
        </div>
        <div><label class="fld">Customer Name *</label><input id="f-c-name" placeholder="Full Name / Shop"></div>
        <div><label class="fld">Address</label><input id="f-c-addr" placeholder="Customer Address"></div>
        <div><label class="fld">Customer GSTIN</label><input id="f-c-gstin" placeholder="Optional GSTIN"></div>
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h2 style="margin:0;border:none;padding:0;">Invoice Items</h2>
        <button class="btn btn-light btn-sm" type="button" onclick="addItemRow()">+ Add Item</button>
      </div>
      <datalist id="product-list"></datalist>
      <div style="display:grid;grid-template-columns:1fr 72px 92px 34px;gap:6px;font-size:11px;font-weight:700;color:#64748B;margin-bottom:6px;">
        <span>Description</span><span>Qty</span><span>Rate (₹)</span><span></span>
      </div>
      <div id="items-wrap"></div>

      <div class="totals-box">
        <div class="totals-line"><span>Subtotal</span><strong id="t-sub">₹ 0.00</strong></div>
        <div class="totals-line" id="t-disc-row" style="display:none;color:#B45309;"><span>Discount</span><strong id="t-disc">- ₹ 0.00</strong></div>
        <div class="totals-line"><span id="t-gst-lbl">GST (18%)</span><strong id="t-gst">₹ 0.00</strong></div>
        <div class="totals-grand"><span>Grand Total</span><span id="t-total">₹ 0.00</span></div>
        <div id="t-words" style="font-size:11px;color:#475569;margin-top:4px;font-weight:600;"></div>
      </div>

      <div class="grid-2" style="margin-top:12px;">
        <button class="btn btn-primary btn-block" type="button" onclick="saveInvoice(false)">💾 Save Invoice</button>
        <button class="btn btn-orange btn-block" type="button" onclick="saveInvoice(true)">🖨 Save & Print / PDF</button>
      </div>
      <button class="btn btn-light btn-block" style="margin-top:8px;" type="button" onclick="resetBillForm()">＋ New Bill</button>
    </div>
  </section>

  <!-- TAB 2: INVOICES -->
  <section id="tab-invoices" class="tab-panel">
    <div class="card">
      <h2>Saved Invoices (PC + Mobile)</h2>
      <div class="row-inline" style="margin-bottom:10px;">
        <input id="inv-search" placeholder="Search invoice no, customer, mobile..." oninput="renderInvoices()">
        <button class="btn btn-light btn-sm" onclick="loadInvoices()">⟳</button>
      </div>
      <div id="inv-list">Loading...</div>
    </div>
  </section>

  <!-- TAB 3: CUSTOMERS -->
  <section id="tab-customers" class="tab-panel">
    <div class="card">
      <h2>Add / Update Customer</h2>
      <div class="grid-2">
        <div><label class="fld">Mobile *</label><input id="nc-phone" type="tel" placeholder="10-digit mobile"></div>
        <div><label class="fld">Name *</label><input id="nc-name" placeholder="Customer Name"></div>
        <div><label class="fld">Address</label><input id="nc-addr" placeholder="Address"></div>
        <div><label class="fld">GSTIN</label><input id="nc-gstin" placeholder="Optional GSTIN"></div>
      </div>
      <button class="btn btn-primary btn-block" style="margin-top:10px;" onclick="saveNewCustomer()">Save Customer</button>
    </div>
    <div class="card">
      <h2>Customer Directory</h2>
      <input id="cust-search" placeholder="Search by name, mobile, GSTIN..." oninput="renderCustomers()" style="margin-bottom:10px;">
      <div id="cust-list">Loading...</div>
    </div>
  </section>

  <!-- TAB 4: DASHBOARD & TOOLS -->
  <section id="tab-dash" class="tab-panel">
    <div class="stats-grid">
      <div class="stat-card"><label>TODAY'S SALES</label><div class="val" id="d-today">₹ 0</div><div class="sub" id="d-today-c">0 bills</div></div>
      <div class="stat-card green"><label>THIS MONTH</label><div class="val" id="d-month">₹ 0</div><div class="sub" id="d-month-c">0 bills</div></div>
      <div class="stat-card red"><label>OUTSTANDING</label><div class="val" id="d-due">₹ 0</div><div class="sub">Credit balance</div></div>
      <div class="stat-card orange"><label>CUSTOMERS</label><div class="val" id="d-cust">0</div><div class="sub" id="d-low">0 low stock</div></div>
    </div>

    <div class="card">
      <h2>Credit / Outstanding Payments</h2>
      <div id="due-list">Loading...</div>
    </div>

    <div class="card">
      <h2>Stock / Inventory</h2>
      <div class="grid-3" style="margin-bottom:8px;">
        <input id="st-name" placeholder="Product name">
        <input id="st-qty" type="number" step="1" placeholder="Qty">
        <input id="st-cost" type="number" step="1" placeholder="Unit cost ₹">
      </div>
      <button class="btn btn-primary btn-sm" onclick="saveStock()">Update Stock</button>
      <div id="stock-list" style="margin-top:10px;"></div>
    </div>

    <div class="card">
      <h2>Quick Business Expense</h2>
      <div class="grid-3" style="margin-bottom:8px;">
        <input id="ex-cat" placeholder="Category (Rent, Travel...)">
        <input id="ex-desc" placeholder="Description">
        <input id="ex-amt" type="number" step="1" placeholder="Amount ₹">
      </div>
      <button class="btn btn-orange btn-sm" onclick="saveExpense()">Add Expense</button>
      <div id="exp-list" style="margin-top:10px;"></div>
    </div>
  </section>
</div>

<!-- PRINTABLE INVOICE MODAL -->
<div class="modal-bg" id="inv-modal">
  <div class="modal">
    <div id="inv-preview"></div>
    <div class="row-inline no-print" style="margin-top:14px;justify-content:flex-end;">
      <button class="btn btn-light" onclick="shareCurrentInvoice()">📤 Share</button>
      <button class="btn btn-orange" onclick="printCurrentInvoice()">🖨 Print / PDF</button>
      <button class="btn btn-primary" onclick="closeModal()">Close</button>
    </div>
  </div>
</div>

<nav class="bottom-nav">
  <button class="nav-btn active" onclick="switchTab('bill', this)"><span class="ico">🧾</span>New Bill</button>
  <button class="nav-btn" onclick="switchTab('invoices', this)"><span class="ico">📂</span>Invoices</button>
  <button class="nav-btn" onclick="switchTab('customers', this)"><span class="ico">👥</span>Customers</button>
  <button class="nav-btn" onclick="switchTab('dash', this)"><span class="ico">📊</span>Dashboard</button>
</nav>

<script>
const COMPANY = {company_json};
const AUTH_REQUIRED = {auth_flag};
let ALL_INVOICES = [];
let ALL_CUSTOMERS = [];
let ALL_PRODUCTS = [];
let CURRENT_INVOICE = null;

function getAuthToken() {{
  const params = new URLSearchParams(window.location.search);
  const fromUrl = params.get("token");
  if (fromUrl) {{ localStorage.setItem("sai_auth_token", fromUrl); return fromUrl; }}
  if (window.__SAI_AUTH_TOKEN__) {{ localStorage.setItem("sai_auth_token", window.__SAI_AUTH_TOKEN__); return window.__SAI_AUTH_TOKEN__; }}
  return localStorage.getItem("sai_auth_token") || "";
}}
function getApiKey() {{
  const params = new URLSearchParams(window.location.search);
  const fromUrl = params.get("api_key");
  if (fromUrl) {{ localStorage.setItem("sai_api_key", fromUrl); return fromUrl; }}
  if (window.__SAI_API_KEY__) return window.__SAI_API_KEY__;
  return localStorage.getItem("sai_api_key") || "";
}}
function showLoginModal(errMsg = "") {{
  document.getElementById("login-err").textContent = errMsg;
  document.getElementById("login-modal").classList.add("open");
}}
function hideLoginModal() {{
  document.getElementById("login-modal").classList.remove("open");
  document.getElementById("login-pass").value = "";
  document.getElementById("login-err").textContent = "";
}}
async function submitLogin() {{
  const u = document.getElementById("login-user").value.trim();
  const p = document.getElementById("login-pass").value;
  const errEl = document.getElementById("login-err");
  if (!u || !p) {{ errEl.textContent = "Enter username and password."; return; }}
  errEl.textContent = "Signing in...";
  try {{
    const res = await fetch("/api/auth/login", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ username: u, password: p }})
    }});
    const data = await res.json().catch(() => ({{ ok: false, error: "Invalid server response" }}));
    if (!res.ok || !data.ok) {{
      errEl.textContent = data.error || "Invalid username or password.";
      return;
    }}
    localStorage.setItem("sai_auth_token", data.token);
    hideLoginModal();
    toast("✓ Signed in as " + data.username);
    syncAll(false);
  }} catch (e) {{
    errEl.textContent = "Connection error: " + e.message;
  }}
}}
function logoutUser() {{
  localStorage.removeItem("sai_auth_token");
  window.__SAI_AUTH_TOKEN__ = "";
  if (window.AndroidBridge && typeof window.AndroidBridge.logout === "function") {{
    window.AndroidBridge.logout();
  }} else {{
    showLoginModal("");
  }}
}}
async function api(path, opts = {{}}) {{
  const headers = Object.assign({{ "Content-Type": "application/json" }}, opts.headers || {{}});
  const tok = getAuthToken();
  if (tok) headers["Authorization"] = "Bearer " + tok;
  const key = getApiKey();
  if (key) headers["X-API-Key"] = key;
  const res = await fetch(path, Object.assign({{}}, opts, {{ headers }}));
  const data = await res.json().catch(() => ({{ ok: false, error: "Invalid server response" }}));
  if (res.status === 401) {{
    localStorage.removeItem("sai_auth_token");
    showLoginModal("Please sign in to continue.");
    throw new Error("Please sign in.");
  }}
  if (!res.ok || data.ok === false) throw new Error(data.error || ("Error " + res.status));
  return data;
}}
function toast(msg) {{
  const el = document.getElementById("toast");
  el.textContent = msg; el.style.display = "block";
  clearTimeout(window._tt);
  window._tt = setTimeout(() => el.style.display = "none", 2600);
}}
function money(v) {{
  return "₹ " + Number(v || 0).toLocaleString("en-IN", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
}}
function todayDMY() {{
  const d = new Date();
  return String(d.getDate()).padStart(2, "0") + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + d.getFullYear();
}}
function amountWords(n) {{
  const ones = ["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"];
  const tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"];
  function u1000(x) {{
    let o = "";
    if (x >= 100) {{ o += ones[Math.floor(x/100)] + " Hundred"; x %= 100; if (x) o += " "; }}
    if (x >= 20) {{ o += tens[Math.floor(x/10)]; if (x%10) o += " " + ones[x%10]; }}
    else if (x) o += ones[x];
    return o;
  }}
  const totalP = Math.round(Number(n || 0) * 100);
  let r = Math.floor(totalP / 100), p = totalP % 100;
  let words = "Zero";
  if (r > 0) {{
    const parts = [];
    for (const [val, lbl] of [[10000000,"Crore"],[100000,"Lakh"],[1000,"Thousand"],[1,""]]) {{
      const q = Math.floor(r / val); r %= val;
      if (q) parts.push(u1000(q) + (lbl ? " " + lbl : ""));
    }}
    words = parts.join(" ");
  }}
  let res = "Rupees " + words;
  if (p) res += " and " + u1000(p) + " Paise";
  return res + " Only";
}}
function switchTab(name, btn) {{
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-" + name).classList.add("active");
  if (btn) btn.classList.add("active");
  if (name === "invoices") loadInvoices();
  if (name === "customers") loadCustomers();
  if (name === "dash") loadDashboard();
}}
function addItemRow(desc = "", qty = 1, rate = "") {{
  const wrap = document.getElementById("items-wrap");
  const div = document.createElement("div");
  div.className = "item-row";
  div.innerHTML = `
    <input class="it-desc" list="product-list" placeholder="Item / Service" value="${{esc(desc)}}" onchange="onProductPick(this)">
    <input class="it-qty" type="number" step="any" value="${{qty}}" oninput="recalc()">
    <input class="it-rate" type="number" step="any" placeholder="0.00" value="${{rate}}" oninput="recalc()">
    <button class="btn btn-danger" type="button" onclick="this.parentElement.remove();recalc()">✕</button>
  `;
  wrap.appendChild(div);
  recalc();
}}
function esc(s) {{
  return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}
function onProductPick(inp) {{
  const match = ALL_PRODUCTS.find(p => p.name.toLowerCase() === inp.value.trim().toLowerCase());
  if (match && match.last_rate > 0) {{
    const rateInp = inp.parentElement.querySelector(".it-rate");
    if (!rateInp.value || Number(rateInp.value) === 0) {{
      rateInp.value = match.last_rate;
      recalc();
    }}
  }}
}}
function collectItems() {{
  const rows = [];
  document.querySelectorAll("#items-wrap .item-row").forEach(r => {{
    const d = r.querySelector(".it-desc").value.trim();
    const q = parseFloat(r.querySelector(".it-qty").value) || 0;
    const rt = parseFloat(r.querySelector(".it-rate").value) || 0;
    if (d) rows.push({{ description: d, qty: q, rate: rt, amount: Math.round(q * rt * 100) / 100 }});
  }});
  return rows;
}}
function recalc() {{
  const items = collectItems();
  const sub = items.reduce((s, i) => s + i.qty * i.rate, 0);
  const discPct = parseFloat(document.getElementById("f-disc-pct").value) || 0;
  const discAmt = sub * discPct / 100;
  const taxable = Math.max(0, sub - discAmt);
  const isGst = document.getElementById("f-bill-type").value.startsWith("GST");
  const gstRate = isGst ? (parseFloat(document.getElementById("f-gst-rate").value) || 0) : 0;
  const gst = taxable * gstRate / 100;
  const total = taxable + gst;
  document.getElementById("t-sub").textContent = money(sub);
  document.getElementById("t-disc-row").style.display = discAmt > 0 ? "flex" : "none";
  document.getElementById("t-disc").textContent = "- " + money(discAmt);
  const mode = document.getElementById("f-tax-mode").value;
  document.getElementById("t-gst-lbl").textContent = isGst ? (mode.includes("CGST") ? `CGST+SGST (${{gstRate}}%)` : `IGST (${{gstRate}}%)`) : "GST (Non-GST)";
  document.getElementById("t-gst").textContent = money(gst);
  document.getElementById("t-total").textContent = money(total);
  document.getElementById("t-words").textContent = amountWords(total);
}}
function onPhoneInput() {{
  const digits = document.getElementById("f-c-phone").value.replace(/\\D/g, "");
  if (digits.length >= 10) lookupPhone(false);
}}
async function lookupPhone(showNotFound) {{
  const phone = document.getElementById("f-c-phone").value.trim();
  const st = document.getElementById("phone-status");
  if (!phone) {{ st.textContent = ""; return; }}
  try {{
    const data = await api("/api/customers/phone/" + encodeURIComponent(phone));
    if (data.found && data.customer) {{
      document.getElementById("f-c-name").value = data.customer.name || "";
      document.getElementById("f-c-addr").value = data.customer.address || "";
      document.getElementById("f-c-gstin").value = data.customer.gstin || "";
      st.style.color = "#15803D"; st.textContent = "✓ Saved customer loaded";
    }} else if (showNotFound) {{
      st.style.color = "#B45309"; st.textContent = "New customer — enter details";
    }}
  }} catch (e) {{ if (showNotFound) toast(e.message); }}
}}
async function saveInvoice(andPrint) {{
  const items = collectItems();
  const payload = {{
    invoice_no: document.getElementById("f-inv-no").value.trim(),
    invoice_date: document.getElementById("f-inv-date").value.trim() || todayDMY(),
    bill_type: document.getElementById("f-bill-type").value,
    payment_mode: document.getElementById("f-pay-mode").value,
    tax_mode: document.getElementById("f-tax-mode").value,
    tax_rate: parseFloat(document.getElementById("f-gst-rate").value) || 0,
    discount_pct: parseFloat(document.getElementById("f-disc-pct").value) || 0,
    customer: document.getElementById("f-c-name").value.trim(),
    customer_phone: document.getElementById("f-c-phone").value.trim(),
    customer_address: document.getElementById("f-c-addr").value.trim(),
    customer_gstin: document.getElementById("f-c-gstin").value.trim(),
    items: items
  }};
  if (!payload.customer) {{ toast("Enter customer name"); return; }}
  if (!items.length) {{ toast("Add at least one item"); return; }}
  try {{
    const res = await api("/api/invoices", {{ method: "POST", body: JSON.stringify(payload) }});
    toast("✓ Saved " + res.invoice.invoice_no);
    await loadProducts();
    await loadNextInvoiceNo();
    if (andPrint) showInvoiceModal(res.invoice);
  }} catch (e) {{ toast(e.message); }}
}}
async function resetBillForm() {{
  document.getElementById("f-c-phone").value = "";
  document.getElementById("f-c-name").value = "";
  document.getElementById("f-c-addr").value = "";
  document.getElementById("f-c-gstin").value = "";
  document.getElementById("phone-status").textContent = "";
  document.getElementById("f-disc-pct").value = "0";
  document.getElementById("f-inv-date").value = todayDMY();
  document.getElementById("items-wrap").innerHTML = "";
  addItemRow();
  await loadNextInvoiceNo();
}}
async function loadNextInvoiceNo() {{
  try {{
    const d = await api("/api/invoices/next-number");
    document.getElementById("f-inv-no").value = d.invoice_no;
  }} catch (e) {{}}
}}
async function loadProducts() {{
  try {{
    const d = await api("/api/products");
    ALL_PRODUCTS = d.products || [];
    document.getElementById("product-list").innerHTML = ALL_PRODUCTS.map(p => `<option value="${{esc(p.name)}}">`).join("");
  }} catch (e) {{}}
}}
async function loadInvoices() {{
  try {{
    const d = await api("/api/invoices");
    ALL_INVOICES = d.invoices || [];
    renderInvoices();
  }} catch (e) {{ document.getElementById("inv-list").textContent = e.message; }}
}}
function renderInvoices() {{
  const q = (document.getElementById("inv-search").value || "").toLowerCase();
  const list = ALL_INVOICES.filter(i =>
    !q || String(i.invoice_no).toLowerCase().includes(q) || String(i.customer).toLowerCase().includes(q) || String(i.customer_phone||"").includes(q)
  );
  const el = document.getElementById("inv-list");
  if (!list.length) {{ el.innerHTML = "<div class='list-sub'>No invoices found.</div>"; return; }}
  el.innerHTML = list.map(i => `
    <div class="list-item">
      <div>
        <div class="list-title">${{esc(i.invoice_no)}} <span class="pill ${{String(i.payment_mode).toLowerCase()==='credit'?'credit':''}}">${{esc(i.payment_mode)}}</span></div>
        <div class="list-sub">${{esc(i.customer)}} ${{i.customer_phone ? '• ' + esc(i.customer_phone) : ''}} • ${{esc(i.invoice_date)}}</div>
      </div>
      <div style="text-align:right;">
        <div style="font-weight:800;color:var(--blue);">${{money(i.total)}}</div>
        <button class="btn btn-light btn-sm" style="margin-top:4px;" onclick='openInvByNo(${{JSON.stringify(i.invoice_no)}})'>View / Print</button>
      </div>
    </div>
  `).join("");
}}
function openInvByNo(no) {{
  const inv = ALL_INVOICES.find(x => x.invoice_no === no);
  if (inv) showInvoiceModal(inv);
}}
function showInvoiceModal(inv) {{
  CURRENT_INVOICE = inv;
  const rowsHtml = (inv.items || []).map((it, idx) => `
    <tr>
      <td>${{idx + 1}}</td>
      <td>${{esc(it.description)}}</td>
      <td class="num">${{it.qty}}</td>
      <td class="num">${{money(it.rate)}}</td>
      <td class="num">${{money(it.amount != null ? it.amount : it.qty * it.rate)}}</td>
    </tr>
  `).join("");
  const isGst = String(inv.bill_type || "").startsWith("GST");
  const isCgst = String(inv.tax_mode || "").includes("CGST");
  const halfGst = (Number(inv.gst || 0) / 2);
  const taxRows = isGst
    ? (isCgst
        ? `<tr><td colspan="4" class="num">CGST (${{inv.tax_rate/2}}%)</td><td class="num">${{money(halfGst)}}</td></tr>
           <tr><td colspan="4" class="num">SGST (${{inv.tax_rate/2}}%)</td><td class="num">${{money(halfGst)}}</td></tr>`
        : `<tr><td colspan="4" class="num">IGST (${{inv.tax_rate}}%)</td><td class="num">${{money(inv.gst)}}</td></tr>`)
    : "";
  const discRow = Number(inv.discount_amount || 0) > 0
    ? `<tr><td colspan="4" class="num">Discount (${{inv.discount_pct}}%)</td><td class="num">- ${{money(inv.discount_amount)}}</td></tr>`
    : "";
  document.getElementById("inv-preview").innerHTML = `
    <div style="border-bottom:2px solid var(--blue);padding-bottom:8px;margin-bottom:10px;">
      <div style="font-size:20px;font-weight:800;color:var(--blue);">${{esc(COMPANY.name)}}</div>
      <div style="font-size:11px;color:#475569;">${{esc(COMPANY.address)}}<br>Phone: ${{esc(COMPANY.phone)}} | GSTIN: ${{esc(COMPANY.gstin)}}</div>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:10px;gap:10px;flex-wrap:wrap;">
      <div>
        <strong>Bill To:</strong> ${{esc(inv.customer)}}<br>
        ${{inv.customer_phone ? 'Phone: ' + esc(inv.customer_phone) + '<br>' : ''}}
        ${{inv.customer_address ? esc(inv.customer_address) + '<br>' : ''}}
        ${{inv.customer_gstin ? 'GSTIN: ' + esc(inv.customer_gstin) : ''}}
      </div>
      <div style="text-align:right;">
        <strong>${{esc(inv.bill_type)}}</strong><br>
        Invoice No: <strong>${{esc(inv.invoice_no)}}</strong><br>
        Date: ${{esc(inv.invoice_date)}}<br>
        Payment: <strong>${{esc(inv.payment_mode)}}</strong>
      </div>
    </div>
    <table class="inv-table">
      <thead><tr><th>SL</th><th>Description</th><th class="num">Qty</th><th class="num">Rate</th><th class="num">Amount</th></tr></thead>
      <tbody>
        ${{rowsHtml}}
        <tr><td colspan="4" class="num">Subtotal</td><td class="num">${{money(inv.subtotal)}}</td></tr>
        ${{discRow}}
        ${{taxRows}}
        <tr style="font-weight:800;font-size:14px;color:var(--blue);"><td colspan="4" class="num">Grand Total</td><td class="num">${{money(inv.total)}}</td></tr>
      </tbody>
    </table>
    <div style="font-size:12px;font-weight:700;margin-top:6px;">Amount in Words: ${{esc(amountWords(inv.total))}}</div>
    <div style="text-align:center;font-size:11px;color:#475569;margin-top:16px;">Thank you for your business!</div>
  `;
  document.getElementById("inv-modal").classList.add("open");
}}
function closeModal() {{ document.getElementById("inv-modal").classList.remove("open"); }}
function printCurrentInvoice() {{
  if (window.AndroidBridge && typeof window.AndroidBridge.printInvoice === "function") {{
    window.AndroidBridge.printInvoice(CURRENT_INVOICE ? CURRENT_INVOICE.invoice_no : "SAI_Invoice");
  }} else {{
    window.print();
  }}
}}
function shareCurrentInvoice() {{
  if (!CURRENT_INVOICE) return;
  const i = CURRENT_INVOICE;
  const txt = `${{COMPANY.name}}\\nInvoice: ${{i.invoice_no}}\\nDate: ${{i.invoice_date}}\\nCustomer: ${{i.customer}}\\nTotal: ${{money(i.total)}} (${{i.payment_mode}})\\nThank you for your business!`;
  if (window.AndroidBridge && typeof window.AndroidBridge.shareText === "function") {{
    window.AndroidBridge.shareText("Invoice " + i.invoice_no, txt);
  }} else if (navigator.share) {{
    navigator.share({{ title: "Invoice " + i.invoice_no, text: txt }}).catch(() => {{}});
  }} else {{
    navigator.clipboard?.writeText(txt);
    toast("Invoice summary copied!");
  }}
}}
async function loadCustomers() {{
  try {{
    const d = await api("/api/customers");
    ALL_CUSTOMERS = d.customers || [];
    renderCustomers();
  }} catch (e) {{ document.getElementById("cust-list").textContent = e.message; }}
}}
function renderCustomers() {{
  const q = (document.getElementById("cust-search").value || "").toLowerCase();
  const list = ALL_CUSTOMERS.filter(c =>
    !q || String(c.name||"").toLowerCase().includes(q) || String(c.phone||"").includes(q) || String(c.gstin||"").toLowerCase().includes(q)
  );
  const el = document.getElementById("cust-list");
  if (!list.length) {{ el.innerHTML = "<div class='list-sub'>No customers saved yet.</div>"; return; }}
  el.innerHTML = list.map(c => `
    <div class="list-item">
      <div>
        <div class="list-title">${{esc(c.name)}}</div>
        <div class="list-sub">${{esc(c.phone)}} ${{c.address ? '• ' + esc(c.address) : ''}} ${{c.gstin ? '• GST: ' + esc(c.gstin) : ''}}</div>
      </div>
      <button class="btn btn-light btn-sm" onclick='billCustomer(${{JSON.stringify(c)}})'>Bill</button>
    </div>
  `).join("");
}}
function billCustomer(c) {{
  document.getElementById("f-c-phone").value = c.phone || "";
  document.getElementById("f-c-name").value = c.name || "";
  document.getElementById("f-c-addr").value = c.address || "";
  document.getElementById("f-c-gstin").value = c.gstin || "";
  switchTab("bill", document.querySelectorAll(".nav-btn")[0]);
  toast("Customer loaded into New Bill");
}}
async function saveNewCustomer() {{
  const payload = {{
    phone: document.getElementById("nc-phone").value.trim(),
    name: document.getElementById("nc-name").value.trim(),
    address: document.getElementById("nc-addr").value.trim(),
    gstin: document.getElementById("nc-gstin").value.trim(),
  }};
  try {{
    await api("/api/customers", {{ method: "POST", body: JSON.stringify(payload) }});
    toast("✓ Customer saved");
    ["nc-phone","nc-name","nc-addr","nc-gstin"].forEach(id => document.getElementById(id).value = "");
    loadCustomers();
  }} catch (e) {{ toast(e.message); }}
}}
async function loadDashboard() {{
  try {{
    const [sum, due, st, ex] = await Promise.all([
      api("/api/sync/summary"), api("/api/outstanding"), api("/api/inventory"), api("/api/expenses")
    ]);
    document.getElementById("d-today").textContent = money(sum.today_sales);
    document.getElementById("d-today-c").textContent = sum.today_count + " bills";
    document.getElementById("d-month").textContent = money(sum.month_sales);
    document.getElementById("d-month-c").textContent = sum.month_count + " bills";
    document.getElementById("d-due").textContent = money(sum.outstanding);
    document.getElementById("d-cust").textContent = sum.total_customers;
    document.getElementById("d-low").textContent = sum.low_stock_count + " low stock";
    document.getElementById("hdr-sub").textContent = `Cloud (${{sum.database.toUpperCase()}}) • ${{sum.total_invoices}} Bills`;

    const dueList = due.outstanding || [];
    document.getElementById("due-list").innerHTML = dueList.length ? dueList.map(d => `
      <div class="list-item">
        <div>
          <div class="list-title">${{esc(d.invoice_no)}} • ${{esc(d.customer)}}</div>
          <div class="list-sub">Total: ${{money(d.total)}} | Paid: ${{money(d.paid)}}</div>
        </div>
        <div style="text-align:right;">
          <div style="font-weight:800;color:var(--red);">Due ${{money(d.balance)}}</div>
          ${{d.balance > 0 ? `<button class="btn btn-light btn-sm" style="margin-top:4px;" onclick='recordPay(${{JSON.stringify(d.invoice_no)}},${{d.balance}})'>+ Pay</button>` : ''}}
        </div>
      </div>
    `).join("") : "<div class='list-sub'>No outstanding credit invoices.</div>";

    const invList = st.inventory || [];
    document.getElementById("stock-list").innerHTML = invList.length ? invList.map(s => `
      <div class="list-item">
        <div><div class="list-title">${{esc(s.product_name)}}</div><div class="list-sub">Cost: ${{money(s.unit_cost)}}</div></div>
        <div style="font-weight:800;color:${{s.stock_qty <= s.reorder_level ? 'var(--red)' : 'var(--green)'}};">${{s.stock_qty}} ${{esc(s.unit)}}</div>
      </div>
    `).join("") : "<div class='list-sub'>No tracked stock items yet.</div>";

    const expList = (ex.expenses || []).slice(0, 10);
    document.getElementById("exp-list").innerHTML = expList.length ? expList.map(e => `
      <div class="list-item">
        <div><div class="list-title">${{esc(e.category)}}</div><div class="list-sub">${{esc(e.description)}} • ${{esc(e.expense_date)}}</div></div>
        <div style="font-weight:800;color:var(--red);">${{money(e.amount)}}</div>
      </div>
    `).join("") : "<div class='list-sub'>No expenses recorded yet.</div>";
  }} catch (e) {{ toast(e.message); }}
}}
async function recordPay(invNo, maxBal) {{
  const amt = prompt(`Enter payment received for ${{invNo}} (Balance ₹${{maxBal}}):`, String(maxBal));
  if (!amt || Number(amt) <= 0) return;
  try {{
    await api("/api/payments", {{ method: "POST", body: JSON.stringify({{ invoice_no: invNo, amount: Number(amt), payment_mode: "Cash" }}) }});
    toast("✓ Payment recorded");
    loadDashboard();
  }} catch (e) {{ toast(e.message); }}
}}
async function saveStock() {{
  const name = document.getElementById("st-name").value.trim();
  const qty = parseFloat(document.getElementById("st-qty").value) || 0;
  const cost = parseFloat(document.getElementById("st-cost").value) || 0;
  if (!name) {{ toast("Enter product name"); return; }}
  try {{
    await api("/api/inventory", {{ method: "POST", body: JSON.stringify({{ product_name: name, stock_qty: qty, unit_cost: cost }}) }});
    toast("✓ Stock updated");
    ["st-name","st-qty","st-cost"].forEach(id => document.getElementById(id).value = "");
    loadDashboard();
  }} catch (e) {{ toast(e.message); }}
}}
async function saveExpense() {{
  const cat = document.getElementById("ex-cat").value.trim() || "General";
  const desc = document.getElementById("ex-desc").value.trim();
  const amt = parseFloat(document.getElementById("ex-amt").value) || 0;
  if (amt <= 0) {{ toast("Enter valid amount"); return; }}
  try {{
    await api("/api/expenses", {{ method: "POST", body: JSON.stringify({{ category: cat, description: desc, amount: amt }}) }});
    toast("✓ Expense added");
    ["ex-cat","ex-desc","ex-amt"].forEach(id => document.getElementById(id).value = "");
    loadDashboard();
  }} catch (e) {{ toast(e.message); }}
}}
async function syncAll(showMsg = false) {{
  try {{
    if (!getAuthToken() && !getApiKey()) {{
      showLoginModal("");
      return;
    }}
    await Promise.all([loadNextInvoiceNo(), loadProducts(), loadDashboard()]);
    if (showMsg) toast("✓ Synced with Cloud");
  }} catch (e) {{ if (showMsg) toast(e.message); }}
}}
window.addEventListener("DOMContentLoaded", () => {{
  document.getElementById("f-inv-date").value = todayDMY();
  addItemRow();
  syncAll(false);
}});
</script>
</body>
</html>
"""
