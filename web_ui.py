import json


def render_web_ui(company: dict, auth_required: bool = True) -> str:
    company_json = json.dumps(company, ensure_ascii=False)
    auth_flag = "true" if auth_required else "false"
    html = _HTML_TEMPLATE
    html = html.replace("__COMPANY_JSON__", company_json)
    html = html.replace("__AUTH_FLAG__", auth_flag)
    return html


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>SAI INFOTECH | Billing &amp; Inventory</title>
<link rel="icon" type="image/png" href="/assets/logo.png">
<script>
  (function () {
    try {
      var th = localStorage.getItem("sai_theme_mode") || "SYSTEM";
      var zm = parseInt(localStorage.getItem("sai_zoom_pct") || "100", 10);
      var dark = th === "DARK" || (th === "SYSTEM" && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
      var r = document.documentElement;
      if (dark || th === "HIGH_CONTRAST") r.classList.add("theme-dark");
      if (th === "HIGH_CONTRAST") r.classList.add("theme-hc");
      r.style.zoom = (Math.max(80, Math.min(150, zm)) / 100).toFixed(2);
    } catch (e) {}
  })();
</script>
<style>
  :root {
    --blue: #1A365D;
    --blue-mid: #1E4172;
    --blue-dark: #0F2942;
    --blue-light: #2B4C7E;
    --blue-container: #E6EEF8;
    --orange: #ED8936;
    --orange-dark: #DD6B20;
    --orange-container: #FFF1DC;
    --green: #2F855A;
    --red: #E53E3E;
    --bg: #F3F6FB;
    --card: #FFFFFF;
    --card-alt: #F8FAFC;
    --rail-bg: #FFFFFF;
    --text: #1E293B;
    --muted: #64748B;
    --heading: #1A365D;
    --border: #E2E8F0;
    --inp-bg: #FFFFFF;
    --inp-bd: #CBD5E1;
    --soft-fg: #1A365D;
    --soft-hv: #D6E3F4;
    --outline-fg: #1A365D;
    --outline-bd: #1A365D;
    --alert-bg: #FFF1DC;
    --alert-bd: #FBD38D;
    --alert-sub: #475569;
    --rail-act-bg: #FFF1DC;
    --rail-act-fg: #1A365D;
    --date-bg: #E6EEF8;
    --date-fg: #1A365D;
    --qa-or-bg: #FFF1DC;
    --qa-or-fg: #9C4221;
    --qa-or-bd: #FBD38D;
    --qa-or-hv: #FFE7C2;
    --qa-bl-bg: #E6EEF8;
    --qa-bl-fg: #1A365D;
    --qa-bl-bd: #CBD5E1;
    --qa-bl-hv: #D6E4F6;
    --red-soft-bg: #FEE2E2;
    --green-soft-bg: #DCFCE7;
    --green-soft-fg: #166534;
    --seg-bg: #1A365D;
    --bill-navy: #1F4E79;
    --bill-brown: #8B5A2B;
    --bill-border: #C5CED6;
  }
  html.theme-dark, body.theme-dark {
    --bg: #0F172A;
    --card: #1E293B;
    --card-alt: #172133;
    --rail-bg: #141D2E;
    --text: #F1F5F9;
    --muted: #94A3B8;
    --heading: #E2E8F0;
    --border: #334155;
    --inp-bg: #0F172A;
    --inp-bd: #475569;
    --blue-container: #27354D;
    --orange-container: #3A2511;
    --soft-fg: #E2E8F0;
    --soft-hv: #334666;
    --outline-fg: #93C5FD;
    --outline-bd: #3B82F6;
    --alert-bg: #3A2511;
    --alert-bd: #92400E;
    --alert-sub: #FDE68A;
    --rail-act-bg: #3A2511;
    --rail-act-fg: #FBD38D;
    --date-bg: #253349;
    --date-fg: #93C5FD;
    --qa-or-bg: #312214;
    --qa-or-fg: #FDBA74;
    --qa-or-bd: #7C2D12;
    --qa-or-hv: #442E18;
    --qa-bl-bg: #1D2B42;
    --qa-bl-fg: #93C5FD;
    --qa-bl-bd: #2B4C7E;
    --qa-bl-hv: #263957;
    --green: #4ADE80;
    --red: #F87171;
    --red-soft-bg: #451A1A;
    --green-soft-bg: #143825;
    --green-soft-fg: #86EFAC;
    --seg-bg: #1E293B;
  }
  html.theme-hc, body.theme-hc {
    --bg: #000000;
    --card: #0A0F1A;
    --card-alt: #111827;
    --rail-bg: #05080F;
    --text: #FFFFFF;
    --muted: #CBD5E1;
    --heading: #93C5FD;
    --border: #94A3B8;
    --inp-bg: #000000;
    --inp-bd: #E2E8F0;
    --outline-bd: #60A5FA;
    --outline-fg: #93C5FD;
  }
  html.theme-dark .rail-btn, body.theme-dark .rail-btn { color: #CBD5E1; }
  html.theme-dark .rail-btn:hover, body.theme-dark .rail-btn:hover { background: #1E293B; color: #FFFFFF; }
  html.theme-dark .rail-btn.active, body.theme-dark .rail-btn.active { background: var(--rail-act-bg); color: var(--rail-act-fg); box-shadow: inset 4px 0 0 var(--orange); }
  html.theme-dark .list-row:hover, body.theme-dark .list-row:hover { border-color: #475569; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); }
  html.theme-dark .kpi-card, body.theme-dark .kpi-card { box-shadow: 0 4px 16px rgba(0, 0, 0, 0.24); }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body { max-width: 100%; overflow-x: hidden; }
  body {
    margin: 0; font-family: 'Segoe UI', system-ui, -apple-system, Roboto, sans-serif;
    background: var(--bg); color: var(--text); min-height: 100vh;
  }

  /* LOGIN GATE */
  #login-screen {
    position: fixed; inset: 0; z-index: 500;
    background: linear-gradient(180deg, #1A365D 0%, #0A3264 52%, #F4F7FB 100%);
    display: none; align-items: center; justify-content: center; padding: 20px; overflow-y: auto;
  }
  #login-screen.open { display: flex; }
  .login-wrap { width: 100%; max-width: 420px; text-align: center; }
  .login-logo-box {
    width: 104px; height: 104px; margin: 0 auto 14px; background: #fff; border-radius: 22px;
    padding: 10px; box-shadow: 0 10px 28px rgba(0,0,0,0.22);
    display: flex; align-items: center; justify-content: center;
  }
  .login-logo-box img { max-width: 100%; max-height: 100%; object-fit: contain; }
  .login-brand { font-size: 26px; font-weight: 800; color: #fff; letter-spacing: 1px; margin: 0; }
  .login-sub { font-size: 13px; color: var(--orange-container); margin: 4px 0 22px; font-weight: 500; }
  .login-card {
    background: #fff; border-radius: 20px; padding: 24px 22px; text-align: left; color: #1E293B;
    box-shadow: 0 14px 36px rgba(15, 23, 42, 0.16);
  }
  .login-card h2 { margin: 0 0 16px; font-size: 20px; font-weight: 800; color: var(--blue); }
  .login-card input { background: #FFFFFF !important; color: #1E293B !important; border-color: #CBD5E1 !important; }
  .login-card .field-lbl { color: #475569 !important; }
  .login-card .chk-row { color: #1E293B !important; }
  .field-wrap { margin-bottom: 14px; }
  .field-lbl { display: block; font-size: 12px; font-weight: 700; color: #475569; margin-bottom: 5px; }
  .input-icon-box { position: relative; display: flex; align-items: center; }
  .input-icon-box .ico-l { position: absolute; left: 12px; color: var(--muted); font-size: 15px; pointer-events: none; }
  .input-icon-box input { padding-left: 36px; }
  .input-icon-box .ico-r {
    position: absolute; right: 8px; background: none; border: none; cursor: pointer;
    color: var(--muted); font-size: 14px; padding: 4px 6px;
  }
  .chk-row { display: flex; align-items: center; gap: 8px; margin: 10px 0 14px; font-size: 13px; font-weight: 600; color: var(--text); cursor: pointer; }
  .chk-row input[type="checkbox"] { width: 17px; height: 17px; accent-color: var(--orange); cursor: pointer; }
  .err-pill {
    background: #FEE2E2; color: var(--red); border-radius: 10px; padding: 9px 12px;
    font-size: 12px; font-weight: 700; margin-bottom: 12px; display: none;
  }

  /* TOP APP BAR */
  .topbar {
    height: 66px;
    background: linear-gradient(90deg, #14294A 0%, #1A365D 55%, #234778 100%);
    color: #fff; padding: 0 20px;
    display: flex; align-items: center; justify-content: space-between;
    position: sticky; top: 0; z-index: 100;
    box-shadow: 0 4px 16px rgba(15, 41, 66, 0.22);
  }
  .topbar-left { display: flex; align-items: center; gap: 12px; min-width: 0; }
  .top-logo-badge {
    width: 40px; height: 40px; border-radius: 8px; background: #fff; padding: 4px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.18);
  }
  .top-logo-badge img { max-width: 100%; max-height: 100%; object-fit: contain; }
  .top-title { font-size: 18px; font-weight: 800; letter-spacing: 0.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .top-sub { font-size: 11px; color: #FFF1DC; font-weight: 600; opacity: 0.95; }
  .topbar-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .user-pill {
    height: 36px; padding: 0 12px; border-radius: 10px;
    background: rgba(237, 137, 54, 0.22); border: 1px solid rgba(251, 211, 141, 0.45);
    color: #FFF1DC; font-size: 12px; font-weight: 700; cursor: pointer;
    display: inline-flex; align-items: center; gap: 6px;
  }
  .user-pill:hover { background: rgba(237, 137, 54, 0.34); }
  .icon-btn {
    height: 36px; min-width: 36px; padding: 0 11px; border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.22);
    background: rgba(255,255,255,0.14); color: #fff; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center; gap: 6px; font-size: 13px; font-weight: 700;
    transition: all 0.16s ease;
  }
  .icon-btn:hover { background: rgba(255,255,255,0.26); transform: translateY(-1px); }
  .spin { animation: spinAnim 0.9s linear infinite; }
  @keyframes spinAnim { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

  /* SHELL LAYOUT (Desktop Left Rail + Mobile Bottom Bar) */
  .app-shell { display: flex; min-height: calc(100vh - 66px); }
  .side-rail {
    width: 220px; background: var(--rail-bg); border-right: 1px solid var(--border);
    padding: 16px 12px; display: flex; flex-direction: column; gap: 6px; flex-shrink: 0;
  }
  .rail-btn {
    border: none; background: transparent; border-radius: 12px; padding: 12px 14px;
    display: flex; align-items: center; gap: 12px; cursor: pointer;
    font-size: 14px; font-weight: 600; color: var(--muted); text-align: left;
    transition: all 0.16s ease; position: relative;
  }
  .rail-btn .r-ico { font-size: 18px; width: 22px; text-align: center; }
  .rail-btn:hover { background: var(--blue-container); color: var(--soft-fg); }
  .rail-btn.active {
    background: var(--rail-act-bg); color: var(--rail-act-fg); font-weight: 800;
    box-shadow: inset 4px 0 0 var(--orange);
  }
  .rail-btn.active .r-ico { color: var(--orange); }
  .rail-footer {
    margin-top: auto; padding: 12px 10px 4px; border-top: 1px solid var(--border);
    font-size: 11px; color: var(--muted); text-align: center; line-height: 1.4;
  }

  .main-content { flex: 1; min-width: 0; padding: 18px 22px; max-width: 1220px; margin: 0 auto; width: 100%; }

  .bottom-bar {
    display: none; position: fixed; bottom: 0; left: 0; right: 0; height: 64px;
    background: var(--rail-bg); border-top: 1px solid var(--border); z-index: 120;
    grid-template-columns: repeat(6, 1fr); padding: 4px;
  }
  .bnav-btn {
    border: none; background: transparent; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 2px; font-size: 10.5px;
    font-weight: 600; color: var(--muted); cursor: pointer; border-radius: 10px;
  }
  .bnav-btn.active { color: var(--heading); font-weight: 800; }
  .bnav-btn.active .b-pill {
    background: var(--rail-act-bg); color: var(--orange); padding: 2px 12px; border-radius: 14px;
  }
  @media (max-width: 820px) {
    .side-rail { display: none; }
    .bottom-bar { display: grid; }
    .main-content { padding: 14px 12px 84px; }
    .user-pill { display: none; }
  }

  /* COMMON COMPONENTS */
  .section-page { display: none; }
  .section-page.active { display: block; }
  .section-title { font-size: 17px; font-weight: 800; color: var(--heading); margin: 0 0 12px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .date-badge {
    background: var(--date-bg); color: var(--date-fg); padding: 5px 12px;
    border-radius: 12px; font-size: 12px; font-weight: 700;
  }
  .field-lbl { display: block; font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 5px; }
  input, select, textarea {
    width: 100%; padding: 10px 12px; border: 1px solid var(--inp-bd); border-radius: 10px;
    font-size: 14px; font-family: inherit; color: var(--text); background: var(--inp-bg);
  }
  input:focus, select:focus, textarea:focus {
    outline: none; border-color: var(--orange); box-shadow: 0 0 0 2px rgba(237, 137, 54, 0.22);
  }
  .btn {
    border: none; border-radius: 10px; padding: 10px 16px; font-size: 13px; font-weight: 700;
    cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    transition: opacity 0.15s, background 0.15s, border-color 0.15s;
  }
  .btn:hover { opacity: 0.94; }
  .btn-blue { background: var(--blue); color: #fff; }
  .btn-orange { background: var(--orange); color: #fff; }
  .btn-soft { background: var(--blue-container); color: var(--soft-fg); }
  .btn-soft:hover { background: var(--soft-hv); }
  .btn-outline { background: transparent; color: var(--outline-fg); border: 1.5px solid var(--outline-bd); }
  .btn-red-soft { background: var(--red-soft-bg); color: var(--red); }
  .btn-green-soft { background: var(--green-soft-bg); color: var(--green-soft-fg); }
  .btn-sm { padding: 7px 11px; font-size: 12px; border-radius: 8px; }
  .btn-lg { height: 48px; font-size: 15px; border-radius: 12px; }
  .btn-block { width: 100%; }

  .grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
  @media (max-width: 820px) { .grid-4 { grid-template-columns: repeat(2, 1fr); } }
  @media (max-width: 680px) {
    .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
  }

  /* SEGMENTED CHIPS & PILLS */
  .seg-bar {
    background: var(--seg-bg); border-radius: 12px; padding: 6px; display: inline-flex; gap: 6px; margin-bottom: 14px;
  }
  .seg-chip {
    border: none; background: transparent; color: #CBD5E1; font-weight: 700; font-size: 13px;
    padding: 8px 18px; border-radius: 9px; cursor: pointer;
  }
  .seg-chip.active { background: var(--orange); color: #fff; }

  .chip-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 4px; }
  .choice-chip {
    border: 1.5px solid var(--inp-bd); background: var(--inp-bg); color: var(--text); font-size: 12px; font-weight: 700;
    padding: 7px 14px; border-radius: 20px; cursor: pointer;
  }
  .choice-chip.sel-blue { background: var(--blue); color: #fff; border-color: var(--blue); }
  .choice-chip.sel-orange { background: var(--orange); color: #fff; border-color: var(--orange); }

  /* DASHBOARD KPI & QUICK ACTIONS */
  .low-alert-card {
    background: var(--alert-bg); border: 1.5px solid var(--alert-bd); border-radius: 14px;
    padding: 13px 16px; margin-bottom: 14px; display: none; align-items: center; gap: 12px; cursor: pointer;
  }
  .low-alert-card .la-ico { font-size: 22px; color: var(--red); }
  .low-alert-card .la-title { font-size: 14px; font-weight: 800; color: var(--red); }
  .low-alert-card .la-sub { font-size: 12px; color: var(--alert-sub); }

  .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 20px; }
  @media (max-width: 740px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }
  .kpi-card {
    background: var(--card); border-radius: 16px; padding: 16px 18px; border: 1px solid var(--border);
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04); transition: transform 0.16s ease, box-shadow 0.16s ease;
  }
  .kpi-card:hover { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(26, 54, 93, 0.10); border-color: var(--outline-bd); }
  .kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .kpi-lbl { font-size: 11.5px; font-weight: 800; color: var(--muted); text-transform: uppercase; letter-spacing: 0.4px; }
  .kpi-badge {
    width: 36px; height: 36px; border-radius: 11px; display: flex; align-items: center;
    justify-content: center; font-size: 16px; font-weight: 800; flex-shrink: 0;
  }
  .kpi-val { font-size: 22px; font-weight: 800; color: var(--text); margin-top: 10px; font-variant-numeric: tabular-nums; }

  .qa-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  @media (max-width: 640px) { .qa-grid { grid-template-columns: repeat(2, 1fr); } }
  .qa-tile {
    border: 1.5px solid transparent; border-radius: 16px; padding: 18px 14px; cursor: pointer;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 9px;
    font-size: 14px; font-weight: 800; transition: all 0.16s ease;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04); min-height: 88px;
  }
  .qa-tile:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(26, 54, 93, 0.12); }
  .qa-tile.orange { background: var(--qa-or-bg); color: var(--qa-or-fg); border-color: var(--qa-or-bd); }
  .qa-tile.orange:hover { background: var(--qa-or-hv); border-color: var(--orange); }
  .qa-tile.orange .qa-ico { color: var(--orange); font-size: 26px; }
  .qa-tile.blue { background: var(--qa-bl-bg); color: var(--qa-bl-fg); border-color: var(--qa-bl-bd); }
  .qa-tile.blue:hover { background: var(--qa-bl-hv); border-color: var(--outline-bd); }
  .qa-tile.blue .qa-ico { color: var(--qa-bl-fg); font-size: 26px; }

  .card {
    background: var(--card); border-radius: 16px; padding: 18px;
    border: 1px solid var(--border); box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    margin-bottom: 14px;
  }
  .sub-panel {
    background: var(--card-alt); border: 1px solid var(--border); border-radius: 12px; padding: 12px; margin-bottom: 12px;
  }
  .list-row {
    background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
    margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03); transition: border-color 0.15s, box-shadow 0.15s;
  }
  .list-row:hover { border-color: var(--inp-bd); box-shadow: 0 6px 16px rgba(26, 54, 93, 0.06); }
  .status-pill {
    display: inline-block; padding: 3px 9px; border-radius: 12px; font-size: 10px; font-weight: 800;
    text-transform: uppercase; letter-spacing: 0.3px;
  }
  .st-PAID, .st-ACCEPTED, .st-CONVERTED, .st-ACTIVE { background: var(--green-soft-bg); color: var(--green-soft-fg); }
  .st-PARTIAL, .st-PENDING, .st-STAFF, .st-CASHIER { background: var(--orange-container); color: var(--qa-or-fg); }
  .st-UNPAID, .st-CANCELLED, .st-REJECTED, .st-DISABLED { background: var(--red-soft-bg); color: var(--red); }
  .st-ADMIN { background: var(--blue-container); color: var(--soft-fg); }
  .st-VIEWER { background: var(--card-alt); color: var(--muted); border: 1px solid var(--border); }

  .user-avatar {
    width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center;
    justify-content: center; font-weight: 800; font-size: 15px; flex-shrink: 0;
  }
  .item-card {
    border: 1px solid var(--border); border-radius: 12px; padding: 11px 12px; margin-bottom: 9px; background: var(--card-alt);
  }
  .stepper {
    display: inline-flex; align-items: center; background: var(--blue-container); border-radius: 20px; padding: 2px;
  }
  .stepper button {
    width: 28px; height: 28px; border: none; border-radius: 50%; background: var(--card); color: var(--soft-fg);
    font-weight: 800; cursor: pointer; font-size: 15px;
  }
  .stepper input {
    width: 48px; border: none; background: transparent; text-align: center; font-weight: 800; padding: 2px; color: var(--text);
  }
  .suggest-list {
    margin-top: 6px; display: flex; flex-direction: column; gap: 5px;
  }
  .suggest-item {
    background: var(--blue-container); border: none; border-radius: 10px; padding: 8px 11px;
    text-align: left; cursor: pointer; font-size: 12px; display: flex; justify-content: space-between;
    color: var(--soft-fg); font-weight: 700;
  }
  .suggest-item:hover { background: var(--soft-hv); }

  /* MODALS */
  .modal-bg {
    position: fixed; inset: 0; background: rgba(15, 23, 42, 0.62); z-index: 300;
    display: none; align-items: center; justify-content: center; padding: 14px;
  }
  .modal-bg.open { display: flex; }
  .modal-box {
    background: var(--card); color: var(--text); border: 1px solid var(--border);
    border-radius: 16px; width: 100%; max-width: min(640px, 95vw); max-height: 92vh;
    overflow-y: auto; padding: 20px; box-shadow: 0 18px 40px rgba(0,0,0,0.32);
  }
  .modal-box.wide { max-width: min(860px, 96vw); background: var(--card-alt); }
  .top-select {
    height: 36px; width: auto; min-width: 72px; padding: 0 8px; border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.24); background: rgba(255,255,255,0.14);
    color: #fff; font-size: 12px; font-weight: 700; cursor: pointer;
  }
  .top-select option { color: #1E293B; background: #FFFFFF; }
  .sync-ok { background: rgba(47, 133, 90, 0.32) !important; border-color: rgba(134, 239, 172, 0.45) !important; }
  .sync-busy { background: rgba(237, 137, 54, 0.36) !important; border-color: rgba(251, 211, 141, 0.55) !important; }
  .sync-offline { background: rgba(229, 62, 62, 0.42) !important; border-color: rgba(254, 202, 202, 0.65) !important; }
  #floating-cart-pill {
    position: fixed; bottom: 22px; right: 22px; z-index: 140;
    display: none; align-items: center; gap: 10px;
    background: var(--orange); color: #fff; border: none; border-radius: 999px;
    padding: 12px 20px; font-size: 14px; font-weight: 800; cursor: pointer;
    box-shadow: 0 10px 26px rgba(221, 107, 32, 0.42);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
  }
  #floating-cart-pill:hover { transform: translateY(-2px); box-shadow: 0 14px 30px rgba(221, 107, 32, 0.52); }
  @media (max-width: 820px) {
    #floating-cart-pill { bottom: 74px; right: 12px; padding: 10px 16px; font-size: 13px; }
  }

  /* PRINT SHEET (EXACT ANDROID / PDF LAYOUT) */
  .print-sheet {
    background: #fff; border-radius: 10px; padding: 22px; color: #111827;
    box-shadow: 0 4px 16px rgba(0,0,0,0.08); margin: 0 auto;
  }
  .print-sheet.sz-A4 { max-width: 790px; }
  .print-sheet.sz-A5 { max-width: 560px; font-size: 12px; }
  .print-sheet.sz-80MM { max-width: 340px; font-family: 'Consolas', 'Courier New', monospace; font-size: 12px; padding: 14px; }
  .print-sheet.sz-58MM, .print-sheet.sz-50MM { max-width: 265px; font-family: 'Consolas', 'Courier New', monospace; font-size: 11px; padding: 10px; }

  .inv-hdr { display: flex; justify-content: space-between; gap: 14px; align-items: flex-start; }
  .inv-brown-rule { height: 2px; background: var(--bill-brown); margin: 12px 0; border: none; }
  .inv-tbl { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13px; }
  .inv-tbl th {
    background: var(--bill-navy); color: #fff; padding: 8px 9px; text-align: left;
    border: 1px solid #fff; font-weight: 700;
  }
  .inv-tbl td { border: 1px solid var(--bill-border); padding: 7px 9px; }
  .inv-tbl .num { text-align: right; }
  .upi-box {
    background: #F8FAFC; border: 1px solid var(--bill-border); border-radius: 10px;
    padding: 10px 14px; display: inline-flex; align-items: center; gap: 14px; margin-top: 10px;
  }
  .upi-box img { width: 76px; height: 76px; object-fit: contain; background: #fff; border: 1px solid #E2E8F0; border-radius: 6px; padding: 2px; image-rendering: pixelated; }

  .toast {
    position: fixed; bottom: 78px; left: 50%; transform: translateX(-50%);
    background: #0F172A; color: #fff; padding: 10px 18px; border-radius: 24px;
    font-size: 13px; font-weight: 700; z-index: 600; display: none;
    box-shadow: 0 6px 18px rgba(0,0,0,0.28);
  }

  .toggle-switch { position: relative; display: inline-block; width: 46px; height: 26px; flex-shrink: 0; }
  .toggle-switch input { opacity: 0; width: 0; height: 0; }
  .slider {
    position: absolute; cursor: pointer; inset: 0; background-color: #CBD5E1;
    transition: .2s; border-radius: 26px;
  }
  .slider:before {
    position: absolute; content: ""; height: 20px; width: 20px; left: 3px; bottom: 3px;
    background-color: white; transition: .2s; border-radius: 50%;
  }
  .toggle-switch input:checked + .slider { background-color: var(--orange); }
  .toggle-switch input:checked + .slider:before { transform: translateX(20px); }

  @media print {
    html, body { zoom: 1 !important; overflow: visible !important; background: #fff !important; }
    .topbar, .side-rail, .bottom-bar, .main-content, .no-print, #floating-cart-pill { display: none !important; }
    .modal-bg { position: static; background: none; padding: 0; display: block !important; }
    .modal-box { max-height: none; overflow: visible; box-shadow: none; padding: 0; background: #fff; max-width: 100%; border: none; }
    .print-sheet { box-shadow: none; padding: 6px; }
  }
</style>
<style id="dynamic-page-style"></style>
</head>
<body>

<!-- BRANDED LOGIN GATE -->
<div id="login-screen">
  <div class="login-wrap">
    <div class="login-logo-box"><img src="/assets/logo.png" alt="SAI INFOTECH"></div>
    <h1 class="login-brand">SAI INFOTECH</h1>
    <div class="login-sub">Billing &amp; Inventory Management</div>
    <div class="login-card">
      <div id="login-signin-view">
        <h2>Sign In</h2>
        <div class="field-wrap">
          <label class="field-lbl">Username</label>
          <div class="input-icon-box">
            <span class="ico-l">👤</span>
            <input id="login-user" autocomplete="username" placeholder="SAI INFOTECH or sai_name">
          </div>
        </div>
        <div class="field-wrap">
          <label class="field-lbl">Password</label>
          <div class="input-icon-box">
            <span class="ico-l">🔒</span>
            <input id="login-pass" type="password" autocomplete="current-password" placeholder="Password" onkeydown="if(event.key==='Enter')submitLogin()">
            <button type="button" class="ico-r" onclick="toggleLoginPw()">👁</button>
          </div>
        </div>
        <label class="chk-row"><input id="login-remember" type="checkbox" checked> Keep me signed in</label>
        <div class="err-pill" id="login-err"></div>
        <div id="login-info" style="display:none;background:var(--green-soft-bg);color:var(--green-soft-fg);padding:10px 12px;border-radius:10px;font-size:12.5px;font-weight:700;margin-bottom:10px;"></div>
        <button class="btn btn-orange btn-lg btn-block" onclick="submitLogin()">Login</button>
        <button type="button" class="btn btn-soft btn-block" id="btn-show-register" style="margin-top:10px;" onclick="toggleLoginMode(true)">➕ Create User</button>
      </div>

      <div id="login-register-view" style="display:none;">
        <h2>Create User / Request Account</h2>
        <div style="font-size:12px;color:var(--muted);margin-bottom:10px;">Submit a staff account request. An Administrator must approve it before sign-in.</div>
        <div class="field-wrap">
          <label class="field-lbl">Full Name *</label>
          <input id="reg-name" placeholder="e.g. Akhil" oninput="onRegFullNameInput(this.value)">
        </div>
        <div class="field-wrap">
          <label class="field-lbl">Username * (<code>sai_&lt;name&gt;</code> format)</label>
          <input id="reg-user" placeholder="e.g. sai_akhil" oninput="_regUserEdited=true;this.value=this.value.toLowerCase().replace(/\s+/g,'')">
        </div>
        <div class="field-wrap">
          <label class="field-lbl">Password * (min 6 chars, letter + number/symbol)</label>
          <div class="input-icon-box">
            <span class="ico-l">🔒</span>
            <input id="reg-pass" type="password" placeholder="e.g. Staff@123">
            <button type="button" class="ico-r" onclick="toggleInputEye('reg-pass')">👁</button>
          </div>
        </div>
        <div class="field-wrap">
          <label class="field-lbl">Confirm Password *</label>
          <div class="input-icon-box">
            <span class="ico-l">🔒</span>
            <input id="reg-pass2" type="password" placeholder="Confirm password" onkeydown="if(event.key==='Enter')submitRegister()">
            <button type="button" class="ico-r" onclick="toggleInputEye('reg-pass2')">👁</button>
          </div>
        </div>
        <div class="err-pill" id="reg-err"></div>
        <button type="button" class="btn btn-orange btn-lg btn-block" onclick="submitRegister()">Request Approval</button>
        <button type="button" class="btn btn-outline btn-block" style="margin-top:8px;" onclick="toggleLoginMode(false)">← Back to Sign In</button>
      </div>
    </div>
  </div>
</div>

<!-- PERSISTENT TOP APP BAR -->
<header class="topbar">
  <div class="topbar-left">
    <div class="top-logo-badge"><img id="top-logo-img" src="/assets/logo.png" alt="Logo"></div>
    <div style="min-width:0;">
      <div class="top-title" id="top-biz-name">SAI INFOTECH</div>
      <div class="top-sub" id="top-gstin">GSTIN: 32GDEPR4446G1ZH</div>
    </div>
  </div>
  <div class="topbar-right">
    <button class="user-pill" id="top-user-pill" title="Signed in Account" onclick="onUserPillClick()">👤 saiinfotech</button>
    <select class="top-select" id="top-zoom-sel" title="UI Scale / Zoom (Ctrl+ / Ctrl-)" onchange="setAppZoom(this.value)">
      <option value="80">80%</option>
      <option value="90">90%</option>
      <option value="100" selected>100%</option>
      <option value="110">110%</option>
      <option value="125">125%</option>
      <option value="150">150%</option>
    </select>
    <button class="icon-btn" id="top-theme-btn" title="Switch Theme (System / Light / Dark / High Contrast)" onclick="cycleAppTheme()">◐</button>
    <button class="icon-btn sync-ok" id="sync-btn" title="Sync Now" onclick="syncAll(true)">● Cloud Synced</button>
    <button class="icon-btn" title="Barcode / QR Scanner (F3)" onclick="openBarcodeLookup()">⌘ Scan (F3)</button>
    <button class="icon-btn" title="Download Desktop .exe &amp; Android .apk" onclick="openDownloadsModal()">⬇ Apps</button>
    <button class="icon-btn" title="Settings" onclick="switchSection('settings')">⚙</button>
  </div>
</header>

<div class="app-shell">
  <!-- LEFT NAVIGATION RAIL (Matches Desktop EXE) -->
  <aside class="side-rail">
    <button class="btn btn-orange btn-block" style="margin-bottom:8px;height:44px;border-radius:12px;" onclick="openDocForm('invoice')">＋  New Bill (F1)</button>
    <button class="rail-btn active" data-sec="home" onclick="switchSection('home')"><span class="r-ico">🏠</span><span>Home</span></button>
    <button class="rail-btn" data-sec="bills" onclick="switchSection('bills')"><span class="r-ico">🧾</span><span>Bills</span></button>
    <button class="rail-btn" data-sec="products" onclick="switchSection('products')"><span class="r-ico">📦</span><span>Products</span></button>
    <button class="rail-btn" data-sec="parties" onclick="switchSection('parties')"><span class="r-ico">👥</span><span>Parties</span></button>
    <button class="rail-btn" data-sec="expenses" onclick="switchSection('expenses')"><span class="r-ico">💳</span><span>Expenses</span></button>
    <button class="rail-btn" id="rail-users-btn" data-sec="users" onclick="switchSection('users')" style="display:none;"><span class="r-ico">🛡️</span><span>Users</span><span id="users-pending-badge" class="status-pill st-PENDING" style="display:none;margin-left:auto;padding:2px 7px;font-size:10.5px;">0</span></button>
    <div style="margin-top:auto;padding-top:10px;">
      <button class="btn btn-blue btn-block" id="rail-cart-btn" style="height:42px;border-radius:12px;margin-bottom:10px;" onclick="openCartModal()">🛒 Cart (0)</button>
      <div class="rail-footer" style="margin-top:0;">
        <div style="font-weight:800;color:var(--heading);">SAI INFOTECH</div>
        <div>v1.0.0</div>
      </div>
    </div>
  </aside>

  <main class="main-content">
    <!-- SECTION: HOME (DASHBOARD) -->
    <section id="sec-home" class="section-page active">
      <div id="low-stock-banner" class="low-alert-card" onclick="switchSection('products', {lowOnly:true})">
        <div class="la-ico">⚠</div>
        <div>
          <div class="la-title" id="low-stock-title">Low Stock Alert</div>
          <div class="la-sub">Click to view products running low in inventory</div>
        </div>
      </div>

      <div class="section-title">
        <span>Business Overview</span>
        <span class="date-badge" id="home-date-badge">📅 Today</span>
      </div>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">Sales Today</span><span class="kpi-badge" style="background:#DCFCE7;color:#2F855A;">₹</span></div>
          <div class="kpi-val" id="k-today" style="color:var(--green);">₹ 0.00</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">Monthly Sales</span><span class="kpi-badge" style="background:#E6EEF8;color:#1A365D;">📈</span></div>
          <div class="kpi-val" id="k-month">₹ 0.00</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">Net Profit (Month)</span><span class="kpi-badge" style="background:#DCFCE7;color:#2F855A;">✦</span></div>
          <div class="kpi-val" id="k-profit">₹ 0.00</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">Expenses (Month)</span><span class="kpi-badge" style="background:#FFF1DC;color:#ED8936;">🧾</span></div>
          <div class="kpi-val" id="k-exp">₹ 0.00</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">To Receive</span><span class="kpi-badge" style="background:#DCFCE7;color:#2F855A;">↓</span></div>
          <div class="kpi-val" id="k-rec" style="color:var(--green);">₹ 0.00</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-lbl">To Pay</span><span class="kpi-badge" style="background:#FEE2E2;color:#E53E3E;">↑</span></div>
          <div class="kpi-val" id="k-pay" style="color:var(--red);">₹ 0.00</div>
        </div>
      </div>

      <h3 class="section-title">Quick Actions</h3>
      <div class="qa-grid">
        <button class="qa-tile orange" onclick="openDocForm('invoice')"><span class="qa-ico">🧾</span><span>New Bill (F1)</span></button>
        <button class="qa-tile blue" onclick="openDocForm('quotation')"><span class="qa-ico">📝</span><span>New Quotation</span></button>
        <button class="qa-tile orange" onclick="openProductModal()"><span class="qa-ico">➕</span><span>Add Product</span></button>
        <button class="qa-tile blue" onclick="openBarcodeLookup()"><span class="qa-ico">⌗</span><span>Scan Barcode (F3)</span></button>
        <button class="qa-tile orange" onclick="switchSection('products')"><span class="qa-ico">📦</span><span>Inventory (F2)</span></button>
        <button class="qa-tile blue" onclick="switchSection('parties')"><span class="qa-ico">👥</span><span>Customers</span></button>
      </div>

      <h3 class="section-title" style="margin-top:18px;">Recent Bills</h3>
      <div id="home-recent-bills"></div>
      <div id="home-staff-summary-card" class="card" style="display:none;margin-top:16px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
          <h3 class="section-title" style="margin:0;">📊 Bills Generated by Staff</h3>
          <button class="btn btn-soft btn-sm" onclick="switchSection('users')">Manage Staff &amp; Approvals</button>
        </div>
        <div id="home-staff-summary-wrap"></div>
      </div>
      <div style="margin-top:16px;display:flex;justify-content:flex-start;align-items:center;gap:10px;flex-wrap:wrap;">
        <button class="btn btn-blue" id="home-bottom-cart-btn" style="height:42px;border-radius:12px;" onclick="openCartModal()">🛒 Cart (0)</button>
        <button class="btn btn-soft" style="height:42px;border-radius:12px;" onclick="openBarcodeLookup()">⌗ Quick Scan-to-Cart (F3)</button>
      </div>
    </section>

    <!-- SECTION: BILLS & QUOTATIONS -->
    <section id="sec-bills" class="section-page">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <div class="seg-bar" style="margin-bottom:0;">
          <button class="seg-chip active" id="chip-sub-bills" onclick="switchBillsSub('invoices')">Tax Invoice / Bills</button>
          <button class="seg-chip" id="chip-sub-quotes" onclick="switchBillsSub('quotations')">Quotations</button>
          <button class="seg-chip" id="chip-sub-inv" onclick="switchSection('products')">Inventory</button>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-blue" id="bills-cart-btn" onclick="openCartModal()">🛒 Cart (0)</button>
          <button class="btn btn-orange" onclick="openDocForm(BILLS_SUB==='quotations'?'quotation':'invoice')">+ New <span id="new-doc-lbl">Bill</span></button>
        </div>
      </div>

      <div id="bills-list-view">
        <div class="card" style="padding:12px;">
          <input id="bill-search" placeholder="Search invoice/quotation no, customer name, phone..." oninput="renderDocsList()">
        </div>
        <div id="docs-list-wrap">Loading...</div>
      </div>

      <!-- CREATE BILL / QUOTATION FORM -->
      <div id="doc-create-view" style="display:none;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;gap:8px;flex-wrap:wrap;">
          <h3 class="section-title" style="margin:0;" id="doc-form-title">Create Bill</h3>
          <div style="display:flex;gap:8px;">
            <button type="button" class="btn btn-blue btn-sm" id="df-cart-open-btn" onclick="openCartModal()">🛒 Cart (0)</button>
            <button type="button" class="btn btn-soft btn-sm" onclick="closeDocForm()">← Back to List</button>
          </div>
        </div>
        <div class="bill-split">
          <div>
            <!-- CARD 1: BILL & CUSTOMER DETAILS (PHONE FIRST!) -->
            <div class="card">
              <div class="section-title">
                <span>Bill &amp; Customer Details</span>
                <button class="btn btn-soft btn-sm" onclick="openCustomerPicker()">Select Customer</button>
              </div>
              <div class="grid-2">
                <div>
                  <label class="field-lbl" id="doc-no-lbl">Invoice Number</label>
                  <input id="df-no">
                </div>
                <div>
                  <label class="field-lbl">Date (DD-MM-YYYY)</label>
                  <input id="df-date">
                </div>
              </div>
              <div id="df-validity-wrap" style="display:none;margin-top:10px;">
                <label class="field-lbl">Validity</label>
                <div class="chip-row">
                  <button type="button" class="choice-chip" onclick="setValidityDays(7, this)">7 Days</button>
                  <button type="button" class="choice-chip sel-blue" onclick="setValidityDays(15, this)">15 Days</button>
                  <button type="button" class="choice-chip" onclick="setValidityDays(30, this)">30 Days</button>
                </div>
              </div>

              <!-- PHONE FIRST -->
              <div style="margin-top:12px;">
                <label class="field-lbl">Customer Phone (auto-fills details from DB)</label>
                <div class="input-icon-box">
                  <span class="ico-l">📞</span>
                  <input id="df-phone" type="tel" placeholder="Type mobile number (3+ digits suggests, 7+ auto-fills)" oninput="onDocPhoneInput()">
                </div>
                <div id="df-phone-status" style="font-size:12px;font-weight:700;margin-top:5px;"></div>
                <div id="df-phone-suggest" class="suggest-list"></div>
              </div>

              <div class="grid-2" style="margin-top:10px;">
                <div><label class="field-lbl">Customer Name *</label><input id="df-name" placeholder="Full Name / Shop" onblur="this.value=autocorrectJs(this.value)"></div>
                <div><label class="field-lbl">Customer GSTIN (Optional)</label><input id="df-gstin" placeholder="GSTIN" style="text-transform:uppercase;"></div>
              </div>
              <div style="margin-top:10px;">
                <label class="field-lbl">Customer Address</label>
                <input id="df-addr" placeholder="Address" onblur="this.value=autocorrectJs(this.value)">
              </div>

              <div style="margin-top:12px;">
                <label class="field-lbl">Bill Type</label>
                <div class="chip-row">
                  <button type="button" id="chip-gst" class="choice-chip sel-blue" onclick="setDocBillType(true)">GST Bill</button>
                  <button type="button" id="chip-nongst" class="choice-chip" onclick="setDocBillType(false)">Non-GST Bill</button>
                </div>
              </div>
              <div id="df-taxmode-wrap" style="margin-top:10px;">
                <label class="field-lbl">Tax Split</label>
                <div class="chip-row">
                  <button type="button" id="chip-intra" class="choice-chip sel-blue" onclick="setDocTaxMode('Intra-state (CGST + SGST)')">Intra-State (CGST+SGST)</button>
                  <button type="button" id="chip-inter" class="choice-chip" onclick="setDocTaxMode('Inter-state (IGST)')">Inter-State (IGST)</button>
                </div>
              </div>
            </div>

            <!-- CARD 2: ITEMS (CART) -->
            <div class="card">
              <div class="section-title" style="flex-wrap:wrap;">
                <div style="display:flex;align-items:center;gap:8px;">
                  <span>Bill Items</span>
                  <span class="date-badge" id="df-cart-badge">0 items • 0 qty</span>
                </div>
                <div style="display:flex;gap:6px;flex-wrap:wrap;">
                  <button type="button" class="btn btn-red-soft btn-sm" id="btn-clear-cart" style="display:none;" onclick="clearCart()">Clear Cart</button>
                  <button type="button" class="btn btn-blue btn-sm" onclick="openProductPicker()">+ Add Product</button>
                  <button type="button" class="btn btn-outline btn-sm" onclick="openCustomItemModal()">Custom Item</button>
                </div>
              </div>
              <div class="input-icon-box" style="margin-bottom:8px;">
                <span class="ico-l">⌗</span>
                <input id="df-cart-search" placeholder="Scan barcode or type item name + Enter (auto spelling correction)..." oninput="onCartSearchInput()" onkeydown="if(event.key==='Enter'){event.preventDefault();onCartSearchEnter();}">
              </div>
              <div id="df-cart-suggest" class="suggest-list" style="margin-bottom:10px;"></div>
              <div id="df-items-list"></div>
            </div>
          </div>

          <!-- RIGHT COLUMN: SUMMARY & ACTIONS -->
          <div>
            <div class="card">
              <h3 class="section-title">Summary &amp; Payment</h3>
              <div style="display:flex;justify-content:space-between;margin-bottom:6px;font-size:12px;color:var(--muted);"><span>Items / Qty</span><strong id="df-items-count">0 items (0 qty)</strong></div>
              <div style="display:flex;justify-content:space-between;margin-bottom:6px;font-size:13px;"><span>Sub Total</span><strong id="df-sub">₹ 0.00</strong></div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;font-size:13px;gap:8px;">
                <span>Bill Discount</span>
                <div style="display:flex;gap:6px;align-items:center;">
                  <select id="df-disc-type" style="width:68px;padding:5px 6px;font-size:12px;" onchange="recalcDoc()">
                    <option value="flat">₹</option>
                    <option value="pct">%</option>
                  </select>
                  <input id="df-disc-amt" type="number" step="any" value="0" style="width:96px;text-align:right;padding:5px 8px;" oninput="recalcDoc()">
                </div>
              </div>
              <div id="df-tax-summary-rows"></div>
              <div style="border-top:2px solid var(--border);padding-top:10px;margin-top:8px;display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:15px;font-weight:800;color:var(--heading);">Grand Total</span>
                <span style="font-size:21px;font-weight:800;color:var(--green);" id="df-grand">₹ 0.00</span>
              </div>
              <div id="df-words" style="font-size:11px;color:var(--muted);font-weight:600;margin-top:4px;"></div>

              <div id="df-pay-section" style="margin-top:14px;">
                <label class="field-lbl">Payment Mode</label>
                <div class="chip-row" id="df-pay-chips">
                  <button type="button" class="choice-chip sel-orange" onclick="setDocPayMode('Cash',this)">Cash</button>
                  <button type="button" class="choice-chip" onclick="setDocPayMode('UPI',this)">UPI</button>
                  <button type="button" class="choice-chip" onclick="setDocPayMode('Card',this)">Card</button>
                  <button type="button" class="choice-chip" onclick="setDocPayMode('Bank Transfer',this)">Bank Transfer</button>
                  <button type="button" class="choice-chip" onclick="setDocPayMode('Credit',this)">Credit</button>
                </div>
                <div style="margin-top:10px;">
                  <label class="field-lbl">Amount Paid (₹)</label>
                  <div style="display:flex;gap:6px;">
                    <input id="df-paid" type="number" step="any" value="0" oninput="recalcChangeReturn()">
                    <button type="button" class="btn btn-soft btn-sm" onclick="setPaidFull()">Full Paid</button>
                    <button type="button" class="btn btn-red-soft btn-sm" onclick="setPaidZero()">Unpaid</button>
                  </div>
                </div>
                <div id="df-cash-change-wrap" style="margin-top:10px;display:flex;gap:8px;align-items:center;">
                  <div style="flex:1;">
                    <label class="field-lbl">Cash Tendered (₹)</label>
                    <input id="df-tendered" type="number" step="any" placeholder="Received cash..." oninput="recalcChangeReturn()">
                  </div>
                  <div style="flex:1;">
                    <label class="field-lbl">Change Due</label>
                    <div id="df-change-lbl" style="font-size:15px;font-weight:800;color:var(--green);padding:8px 0;">₹ 0.00</div>
                  </div>
                </div>
              </div>

              <div style="margin-top:10px;">
                <label class="field-lbl" id="df-notes-lbl">Notes</label>
                <input id="df-notes" placeholder="Optional notes">
              </div>

              <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px;">
                <button class="btn btn-outline btn-lg" onclick="saveDocForm(false)">Save</button>
                <button class="btn btn-orange btn-lg" onclick="saveDocForm(true)">Save &amp; Print</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION: PRODUCTS & INVENTORY -->
    <section id="sec-products" class="section-page">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
        <h3 class="section-title" style="margin:0;">Products &amp; Stock Control</h3>
        <div style="display:flex;gap:8px;">
          <button class="btn btn-soft" onclick="openPurchaseModal()">+ Record Purchase</button>
          <button class="btn btn-orange" onclick="openProductModal()">+ Add Product</button>
        </div>
      </div>
      <div class="card" style="padding:12px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <input id="prod-search" style="flex:1;min-width:200px;" placeholder="Search product name, barcode, HSN..." oninput="renderProductsList()">
          <button class="choice-chip" id="low-only-chip" onclick="toggleLowOnly()">Low Stock Only</button>
        </div>
        <div class="chip-row" id="prod-cat-chips" style="margin-top:10px;"></div>
      </div>
      <div id="products-list-wrap">Loading...</div>
    </section>

    <!-- SECTION: PARTIES (CUSTOMERS & SUPPLIERS) -->
    <section id="sec-parties" class="section-page">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <div class="seg-bar" style="margin-bottom:0;">
          <button class="seg-chip active" id="chip-sub-cust" onclick="switchPartiesSub('customers')">Customers</button>
          <button class="seg-chip" id="chip-sub-sup" onclick="switchPartiesSub('suppliers')">Suppliers</button>
        </div>
        <button class="btn btn-orange" onclick="openPartyModal()">+ Add <span id="new-party-lbl">Customer</span></button>
      </div>
      <div class="card" style="padding:12px;">
        <input id="party-search" placeholder="Search name, phone, GSTIN..." oninput="renderPartiesList()">
      </div>
      <div id="parties-list-wrap">Loading...</div>
    </section>

    <!-- SECTION: EXPENSES -->
    <section id="sec-expenses" class="section-page">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
        <h3 class="section-title" style="margin:0;">Expenses Ledger</h3>
        <button class="btn btn-orange" onclick="openExpenseModal()">+ Add Expense</button>
      </div>
      <div class="card" style="padding:12px;">
        <input id="exp-search" placeholder="Filter by category, description..." oninput="renderExpensesList()">
      </div>
      <div id="expenses-list-wrap">Loading...</div>
    </section>

    <!-- SECTION: USER MANAGEMENT (ADMIN ONLY) -->
    <section id="sec-users" class="section-page">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
        <div>
          <h3 class="section-title" style="margin:0;">Admin User Management</h3>
          <div style="font-size:12px;color:var(--muted);margin-top:2px;">Approve staff registration requests, reset passwords &amp; view staff billing reports</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-soft" onclick="openResetPasswordModal({ id: 0, username: CURRENT_USER.username || 'saiinfotech', full_name: CURRENT_USER.full_name || 'SAI INFOTECH' })">🔑 Reset My Password</button>
          <button class="btn btn-orange" id="btn-add-user" onclick="openUserModal()">+ Create Staff / User</button>
        </div>
      </div>

      <div id="pending-users-banner" class="card" style="display:none;border-color:var(--orange);background:var(--orange-container);padding:12px 16px;">
        <div style="font-weight:800;color:var(--qa-or-fg);font-size:13.5px;margin-bottom:8px;" id="pending-users-title">⏳ Pending Staff Approval Requests</div>
        <div id="pending-users-wrap"></div>
      </div>

      <div class="grid-4" style="margin-bottom:14px;">
        <div class="kpi-card" style="padding:14px;">
          <div class="kpi-lbl">Total Users</div>
          <div class="kpi-val" id="u-kpi-total" style="font-size:20px;margin-top:6px;">0</div>
        </div>
        <div class="kpi-card" style="padding:14px;">
          <div class="kpi-lbl">Approved Active</div>
          <div class="kpi-val" id="u-kpi-active" style="font-size:20px;margin-top:6px;color:var(--green);">0</div>
        </div>
        <div class="kpi-card" style="padding:14px;">
          <div class="kpi-lbl">Pending Approval</div>
          <div class="kpi-val" id="u-kpi-pending" style="font-size:20px;margin-top:6px;color:var(--orange);">0</div>
        </div>
        <div class="kpi-card" style="padding:14px;">
          <div class="kpi-lbl">Staff / Admins</div>
          <div class="kpi-val" id="u-kpi-staff" style="font-size:20px;margin-top:6px;">0</div>
        </div>
      </div>

      <div class="card" style="padding:12px;">
        <input id="user-search" placeholder="Search by username, full name, status or role..." oninput="renderUsersList()">
        <div class="chip-row" id="user-role-chips" style="margin-top:10px;">
          <button type="button" class="choice-chip sel-blue" data-ur="ALL" onclick="setUserRoleFilter('ALL')">All</button>
          <button type="button" class="choice-chip" data-ur="pending" onclick="setUserRoleFilter('pending')">Pending</button>
          <button type="button" class="choice-chip" data-ur="approved" onclick="setUserRoleFilter('approved')">Approved</button>
          <button type="button" class="choice-chip" data-ur="admin" onclick="setUserRoleFilter('admin')">Admin</button>
          <button type="button" class="choice-chip" data-ur="staff" onclick="setUserRoleFilter('staff')">Staff</button>
        </div>
      </div>
      <div id="users-list-wrap">Loading users...</div>

      <div class="card" style="margin-top:16px;">
        <h3 class="section-title" style="margin-bottom:8px;">📊 Staff Billing Summary (Bills Generated by Staff)</h3>
        <div id="staff-billing-wrap">Loading summary...</div>
      </div>
    </section>

    <!-- SECTION: SETTINGS -->
    <section id="sec-settings" class="section-page">
      <h3 class="section-title">Settings &amp; Configuration</h3>

      <div class="grid-2">
        <!-- BUSINESS PROFILE & LOGO -->
        <div class="card">
          <h3 class="section-title">Business Logo &amp; Profile</h3>
          <div style="display:flex;align-items:center;gap:14px;margin-bottom:12px;">
            <img id="set-logo-prev" src="/assets/logo.png" style="width:68px;height:68px;object-fit:contain;border:1px solid var(--border);border-radius:10px;padding:4px;background:#fff;">
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <input type="file" id="set-logo-file" accept="image/*" style="display:none;" onchange="uploadLogoFile(this)">
              <button class="btn btn-soft btn-sm" onclick="document.getElementById('set-logo-file').click()">Upload Logo</button>
              <button class="btn btn-red-soft btn-sm" onclick="removeCustomLogo()">Reset Default</button>
            </div>
          </div>
          <div class="field-wrap"><label class="field-lbl">Business Name</label><input id="set-biz-name"></div>
          <div class="grid-2">
            <div class="field-wrap"><label class="field-lbl">GSTIN</label><input id="set-gstin"></div>
            <div class="field-wrap"><label class="field-lbl">Phone</label><input id="set-phone"></div>
          </div>
          <div class="field-wrap"><label class="field-lbl">Email</label><input id="set-email"></div>
          <div class="field-wrap"><label class="field-lbl">Address</label><textarea id="set-addr" rows="2"></textarea></div>
        </div>

        <!-- UPI PAYMENT DETAILS & QR CODE -->
        <div class="card">
          <div class="section-title">
            <span>UPI Payment Details &amp; QR Code</span>
            <label class="toggle-switch"><input type="checkbox" id="set-upi-en" onchange="refreshUpiPreview()"><span class="slider"></span></label>
          </div>
          <div style="display:flex;align-items:center;gap:14px;margin-bottom:12px;">
            <div style="width:90px;height:90px;border:1px solid var(--border);border-radius:10px;display:flex;align-items:center;justify-content:center;background:#fff;overflow:hidden;">
              <img id="set-upi-prev" style="max-width:86px;max-height:86px;object-fit:contain;display:none;">
              <span id="set-upi-none" style="font-size:11px;color:var(--muted);text-align:center;">No QR</span>
            </div>
            <div style="display:flex;flex-direction:column;gap:7px;">
              <input type="file" id="set-upi-file" accept="image/*" style="display:none;" onchange="uploadUpiQrFile(this)">
              <button class="btn btn-soft btn-sm" onclick="document.getElementById('set-upi-file').click()">Upload / Change UPI QR</button>
              <button class="btn btn-red-soft btn-sm" onclick="removeUpiQr()">Remove QR Image</button>
            </div>
          </div>
          <div class="field-wrap"><label class="field-lbl">UPI ID (auto-generates dynamic QR if no image uploaded)</label><input id="set-upi-id" placeholder="e.g. saiinfotech@okicici" oninput="refreshUpiPreview()"></div>
          <div class="field-wrap"><label class="field-lbl">UPI Payee Name</label><input id="set-upi-name" placeholder="SAI INFOTECH"></div>
        </div>
      </div>

      <div class="grid-2">
        <!-- INVOICE & BANK DEFAULTS -->
        <div class="card">
          <h3 class="section-title">Invoice, Tax &amp; Bank Details</h3>
          <div class="grid-3">
            <div class="field-wrap"><label class="field-lbl">Invoice Prefix</label><input id="set-inv-pre"></div>
            <div class="field-wrap"><label class="field-lbl">Quotation Prefix</label><input id="set-qtn-pre"></div>
            <div class="field-wrap"><label class="field-lbl">Default GST %</label><input id="set-def-gst" type="number"></div>
          </div>
          <div class="field-wrap"><label class="field-lbl">Terms &amp; Conditions</label><textarea id="set-terms" rows="2"></textarea></div>
          <div style="display:flex;align-items:center;justify-content:space-between;margin:8px 0;">
            <span class="field-lbl" style="margin:0;">Show Bank Details on Bills</span>
            <label class="toggle-switch"><input type="checkbox" id="set-bank-en"><span class="slider"></span></label>
          </div>
          <div class="grid-2">
            <div class="field-wrap"><label class="field-lbl">Bank Name</label><input id="set-bank-name"></div>
            <div class="field-wrap"><label class="field-lbl">Account Number</label><input id="set-acc-no"></div>
            <div class="field-wrap"><label class="field-lbl">IFSC Code</label><input id="set-ifsc"></div>
            <div class="field-wrap"><label class="field-lbl">Branch</label><input id="set-branch"></div>
          </div>
        </div>

        <!-- CLOUD SYNC, BACKUP & ACCOUNT -->
        <div class="card">
          <h3 class="section-title">Cloud Sync, Backup &amp; Session</h3>
          <div class="sub-panel">
            <div style="font-size:13px;font-weight:700;color:var(--heading);" id="set-db-badge">Cloud Database: Active</div>
            <div style="font-size:12px;color:var(--muted);margin-top:3px;" id="set-last-sync">Auto-sync runs every 30s &amp; on every save</div>
            <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
              <button class="btn btn-blue btn-sm" onclick="syncAll(true)">⟳ Sync Now</button>
              <button class="btn btn-soft btn-sm" onclick="downloadBackupZip()">⬇ Download Backup ZIP</button>
            </div>
          </div>
          <button class="btn btn-orange btn-lg btn-block" onclick="saveSettings()">Save Settings</button>
          <div style="border-top:1px solid var(--border);margin-top:16px;padding-top:14px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
            <div>
              <div style="font-size:13px;font-weight:800;">Account Session</div>
              <div style="font-size:12px;color:var(--muted);" id="set-acc-user">Signed in as saiinfotech</div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button class="btn btn-soft btn-sm" id="set-manage-users-btn" style="display:none;" onclick="switchSection('users')">🛡️ Manage Users &amp; Reset PW</button>
              <button class="btn btn-red-soft btn-sm" onclick="logoutUser()">Sign Out</button>
            </div>
          </div>
        </div>
      </div>

      <!-- APP SETTINGS (THEME, ZOOM, RELEASES, COPYRIGHT) -->
      <div class="card">
        <h3 class="section-title">App Settings, Zoom &amp; Downloads</h3>
        <div class="grid-2">
          <div>
            <label class="field-lbl">Theme Mode</label>
            <div class="chip-row" id="app-theme-chips">
              <button type="button" class="choice-chip" data-th="SYSTEM" onclick="setAppTheme('SYSTEM')">SYSTEM</button>
              <button type="button" class="choice-chip" data-th="LIGHT" onclick="setAppTheme('LIGHT')">LIGHT</button>
              <button type="button" class="choice-chip" data-th="DARK" onclick="setAppTheme('DARK')">DARK</button>
              <button type="button" class="choice-chip" data-th="HIGH_CONTRAST" onclick="setAppTheme('HIGH_CONTRAST')">HIGH CONTRAST</button>
            </div>
          </div>
          <div>
            <label class="field-lbl">UI Zoom Level: <span id="app-zoom-lbl">100%</span></label>
            <input type="range" id="app-zoom-slider" min="80" max="150" step="10" value="100" oninput="setAppZoom(this.value)" style="padding:4px 0;border:none;background:transparent;">
            <div class="chip-row" id="app-zoom-presets">
              <button type="button" class="choice-chip" onclick="setAppZoom(80)">80%</button>
              <button type="button" class="choice-chip" onclick="setAppZoom(90)">90%</button>
              <button type="button" class="choice-chip" onclick="setAppZoom(100)">100%</button>
              <button type="button" class="choice-chip" onclick="setAppZoom(110)">110%</button>
              <button type="button" class="choice-chip" onclick="setAppZoom(125)">125%</button>
              <button type="button" class="choice-chip" onclick="setAppZoom(150)">150%</button>
            </div>
          </div>
        </div>
        <div class="sub-panel" style="margin-top:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <div>
              <div style="font-weight:800;color:var(--heading);font-size:13.5px;">🚀 Native App Installers &amp; Downloads</div>
              <div style="font-size:12px;color:var(--muted);">Direct installers from the official SAI INFOTECH Downloads release</div>
            </div>
            <button type="button" class="btn btn-soft btn-sm" onclick="openDownloadsModal()">Open Downloads</button>
          </div>
          <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
            <a class="btn btn-blue btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing_Setup.exe" target="_blank" rel="noopener">💻 Setup Installer (.exe)</a>
            <a class="btn btn-soft btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing.exe" target="_blank" rel="noopener">⚡ Portable App (.exe)</a>
            <a class="btn btn-orange btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing.apk" target="_blank" rel="noopener">📱 Android App (.apk)</a>
          </div>
        </div>
        <div style="border-top:1px solid var(--border);margin-top:14px;padding-top:12px;text-align:center;">
          <div style="font-size:12px;font-weight:800;color:var(--muted);">© SAI INFOTECH</div>
          <div style="font-size:11px;color:var(--muted);margin-top:2px;">Version 1.0.0</div>
        </div>
      </div>
    </section>
  </main>
</div>

<!-- MOBILE BOTTOM NAV -->
<nav class="bottom-bar">
  <button class="bnav-btn active" data-sec="home" onclick="switchSection('home')"><span class="b-pill">🏠</span><span>Home</span></button>
  <button class="bnav-btn" data-sec="bills" onclick="switchSection('bills')"><span class="b-pill">🧾</span><span>Bills</span></button>
  <button class="bnav-btn" data-sec="products" onclick="switchSection('products')"><span class="b-pill">📦</span><span>Products</span></button>
  <button class="bnav-btn" data-sec="parties" onclick="switchSection('parties')"><span class="b-pill">👥</span><span>Parties</span></button>
  <button class="bnav-btn" data-sec="expenses" onclick="switchSection('expenses')"><span class="b-pill">💳</span><span>Expenses</span></button>
  <button class="bnav-btn" id="bnav-users-btn" data-sec="users" onclick="switchSection('users')" style="display:none;"><span class="b-pill">🛡️</span><span>Users</span></button>
</nav>

<!-- PRINTABLE INVOICE / QUOTATION DETAIL MODAL -->
<div class="modal-bg" id="print-modal">
  <div class="modal-box wide">
    <div class="no-print" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:12px;">
      <div class="chip-row" style="margin:0;" id="print-size-chips">
        <button class="choice-chip sel-blue" onclick="setPrintSize('A4', this)">A4</button>
        <button class="choice-chip" onclick="setPrintSize('A5', this)">A5</button>
        <button class="choice-chip" onclick="setPrintSize('80MM', this)">80MM</button>
        <button class="choice-chip" onclick="setPrintSize('58MM', this)">58MM</button>
        <button class="choice-chip" onclick="setPrintSize('50MM', this)">50MM</button>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn btn-soft btn-sm" onclick="shareWhatsAppDoc()">💬 WhatsApp</button>
        <button class="btn btn-soft btn-sm" onclick="shareCurrentDoc()">📤 Share</button>
        <button class="btn btn-blue btn-sm" onclick="downloadPdfCurrentDoc()">⬇ Download PDF</button>
        <button class="btn btn-orange btn-sm" onclick="window.print()">🖨 Print / PDF</button>
        <button class="btn btn-outline btn-sm" onclick="closeModal('print-modal')">Close</button>
      </div>
    </div>
    <div id="print-sheet-host"></div>
  </div>
</div>

<!-- FLOATING VIEW CART BAR -->
<button id="floating-cart-pill" class="no-print" onclick="openCartModal()">🛒 View Cart (0)</button>

<!-- PICKER / FORM MODALS -->
<div class="modal-bg" id="picker-modal"><div class="modal-box" id="picker-body"></div></div>
<div class="toast" id="toast"></div>

<script>
let COMPANY = __COMPANY_JSON__;
const AUTH_REQUIRED = __AUTH_FLAG__;
let CURRENT_SEC = "home";
let BILLS_SUB = "invoices";
let PARTIES_SUB = "customers";
let ALL_INVOICES = [];
let ALL_QUOTATIONS = [];
let ALL_PRODUCTS = [];
let ALL_CUSTOMERS = [];
let ALL_SUPPLIERS = [];
let ALL_EXPENSES = [];
let ALL_USERS = [];
let STAFF_BILLING_SUMMARY = [];
let PENDING_USERS_COUNT = 0;
let CURRENT_USER = { username: localStorage.getItem("sai_auth_user") || "saiinfotech", role: (localStorage.getItem("sai_auth_role") || "admin").toLowerCase(), full_name: localStorage.getItem("sai_auth_name") || "" };
let CAN_MANAGE_USERS = CURRENT_USER.role === "admin";
let USER_ROLE_FILTER = "ALL";
let PRINT_SIZE = localStorage.getItem("sai_print_size") || "A4";
let CURRENT_PRINT_DOC = null;

// Doc form state
let DOC_MODE = "invoice";
let DOC_IS_GST = true;
let DOC_TAX_MODE = "Intra-state (CGST + SGST)";
let DOC_PAY_MODE = "Cash";
let DOC_VALIDITY_DAYS = 15;
let DOC_ITEMS = [];
let PROD_CAT_FILTER = "All";
let PROD_LOW_ONLY = false;
let CART_ITEMS = [];
try { CART_ITEMS = JSON.parse(localStorage.getItem("sai_active_cart_v1") || "[]"); if (!Array.isArray(CART_ITEMS)) CART_ITEMS = []; } catch (e) { CART_ITEMS = []; }
let CART_IS_GST = true;
let CART_PAY_MODE = "Cash";
let CART_DISC_TYPE = "flat";
let CART_DISC_VAL = 0;
let OFFLINE_QUEUE = [];
try { OFFLINE_QUEUE = JSON.parse(localStorage.getItem("sai_offline_queue_v1") || "[]"); if (!Array.isArray(OFFLINE_QUEUE)) OFFLINE_QUEUE = []; } catch (e) { OFFLINE_QUEUE = []; }
let _camStream = null;
let _camTimer = null;
let _html5Qr = null;

// --- SPELLING AUTOCORRECTOR (1:1 PORT) ---
const WORD_FIX = {
  keybord:"Keyboard", keybaord:"Keyboard", keboard:"Keyboard", wirless:"Wireless", wireles:"Wireless",
  mose:"Mouse", mouce:"Mouse", opticl:"Optical", blutooth:"Bluetooth", bluetoth:"Bluetooth",
  webcm:"Webcam", hedphone:"Headphone", headfone:"Headphone", speker:"Speaker", microfone:"Microphone",
  printr:"Printer", prntr:"Printer", priter:"Printer", scannr:"Scanner", scaner:"Scanner",
  lazer:"Laser", lazerjet:"LaserJet", inkjt:"Inkjet", tonar:"Toner", cartige:"Cartridge",
  cartidge:"Cartridge", cartrige:"Cartridge", catridge:"Cartridge", thrmal:"Thermal", termal:"Thermal",
  reciept:"Receipt", recipt:"Receipt", barcod:"Barcode", pendrv:"Pen Drive", pendrive:"Pen Drive",
  hardisk:"Hard Disk", harddisk:"Hard Disk", hardrive:"Hard Drive", memry:"Memory", extrnal:"External",
  intrnal:"Internal", laptp:"Laptop", labtop:"Laptop", lapotp:"Laptop", desktp:"Desktop",
  computr:"Computer", monitr:"Monitor", moniter:"Monitor", proccesor:"Processor", procesor:"Processor",
  mothrboard:"Motherboard", motherbord:"Motherboard", grafics:"Graphics", cabnet:"Cabinet",
  coolr:"Cooler", batry:"Battery", batery:"Battery", battrey:"Battery", adpter:"Adapter", adaptor:"Adapter",
  chager:"Charger", chargr:"Charger", powr:"Power", suplly:"Supply", invertor:"Inverter",
  stablizer:"Stabilizer", routr:"Router", roter:"Router", modm:"Modem", swich:"Switch",
  ethrnet:"Ethernet", cabl:"Cable", cabel:"Cable", conector:"Connector", convrter:"Converter",
  extensn:"Extension", extention:"Extension", camra:"Camera", camara:"Camera", survellance:"Surveillance",
  antivrus:"Antivirus", instalation:"Installation", formating:"Formatting", reparing:"Repairing",
  repar:"Repair", maintanance:"Maintenance", maintenence:"Maintenance", srvice:"Service", servis:"Service",
  upgrde:"Upgrade", configration:"Configuration", softwre:"Software", hardwre:"Hardware",
  waranty:"Warranty", replcment:"Replacement", accesories:"Accessories", stationry:"Stationery",
  enterprices:"Enterprises", enterprizes:"Enterprises", solutins:"Solutions", systms:"Systems",
  techology:"Technology", electrncs:"Electronics", offce:"Office", streat:"Street",
  roadd:"Road", bulding:"Building", trivandrum:"Thiruvananthapuram", tvm:"Thiruvananthapuram",
  eletricity:"Electricity", intenet:"Internet", brodband:"Broadband", curier:"Courier", salry:"Salary"
};
const ACRONYMS = {
  usb:"USB", ssd:"SSD", hdd:"HDD", nvme:"NVMe", ram:"RAM", cpu:"CPU", gpu:"GPU",
  hdmi:"HDMI", vga:"VGA", dvi:"DVI", lan:"LAN", wan:"WAN", wifi:"Wi-Fi", ups:"UPS",
  smps:"SMPS", cctv:"CCTV", dvr:"DVR", nvr:"NVR", ip:"IP", poe:"PoE", cat6:"CAT6",
  rj45:"RJ45", led:"LED", lcd:"LCD", fhd:"FHD", uhd:"UHD", "4k":"4K", otg:"OTG",
  pc:"PC", os:"OS", gst:"GST", hsn:"HSN", hp:"HP", dell:"Dell", asus:"ASUS", acer:"Acer",
  lenovo:"Lenovo", msi:"MSI", lg:"LG", tvs:"TVS", "tp-link":"TP-Link", "d-link":"D-Link",
  wd:"WD", rgb:"RGB", ddr4:"DDR4", ddr5:"DDR5", sata:"SATA", "type-c":"Type-C", "usb-c":"USB-C",
  amc:"AMC", sai:"SAI", it:"IT", upi:"UPI", qr:"QR", pos:"POS"
};
function autocorrectJs(text) {
  const s = String(text || "").trim().replace(/\s+/g, " ");
  if (!s) return "";
  return s.split(" ").map(tok => {
    const m = tok.match(/^([^A-Za-z0-9]*)([A-Za-z0-9.\-/]+)([^A-Za-z0-9]*)$/);
    if (!m) return tok;
    const [, lead, core, trail] = m;
    const lc = core.toLowerCase();
    if (WORD_FIX[lc]) return lead + WORD_FIX[lc] + trail;
    if (ACRONYMS[lc]) return lead + ACRONYMS[lc] + trail;
    const cm = core.match(/^(\d+)(gb|tb|mb|mah|va|kva|w|hz|ghz|v|a|mm|cm|m|ft|pcs)$/i);
    if (cm) {
      const uMap = {gb:"GB",tb:"TB",mb:"MB",mah:"mAh",va:"VA",kva:"kVA",w:"W",hz:"Hz",ghz:"GHz",v:"V",a:"A",mm:"mm",cm:"cm",m:"m",ft:"ft",pcs:"pcs"};
      return lead + cm[1] + (uMap[cm[2].toLowerCase()] || cm[2]) + trail;
    }
    if (core === core.toLowerCase() || core === core.toUpperCase()) {
      if (core.length <= 3 && core === core.toUpperCase() && /^[A-Z]+$/.test(core)) return tok;
      return lead + core[0].toUpperCase() + core.slice(1).toLowerCase() + trail;
    }
    return tok;
  }).join(" ");
}
function levenshteinJs(a, b) {
  a = String(a || "").toLowerCase(); b = String(b || "").toLowerCase();
  const m = a.length, n = b.length;
  if (!m) return n; if (!n) return m;
  let dp = Array.from({ length: n + 1 }, (_, i) => i);
  for (let i = 1; i <= m; i++) {
    const next = [i];
    for (let j = 1; j <= n; j++) {
      next[j] = Math.min(dp[j] + 1, next[j - 1] + 1, dp[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
    dp = next;
  }
  return dp[n];
}
function numericSignatureJs(s) {
  return (String(s || "").toLowerCase().match(/\d+[a-z]*/g) || []).join("|");
}
function findBestInventoryMatchJs(query, candidates, maxRatio = 0.30) {
  const qNorm = autocorrectJs(query).toLowerCase();
  if (!qNorm) return null;
  const qNum = numericSignatureJs(qNorm);
  let best = null, bestScore = 999;
  for (const cand of candidates || []) {
    const cNorm = String(cand || "").toLowerCase().trim();
    if (!cNorm) continue;
    if (cNorm === qNorm) return cand;
    if (qNum && numericSignatureJs(cNorm) !== qNum) continue;
    const maxLen = Math.max(qNorm.length, cNorm.length);
    if (!maxLen) continue;
    const ratio = levenshteinJs(qNorm, cNorm) / maxLen;
    if (ratio <= maxRatio && ratio < bestScore) { bestScore = ratio; best = cand; }
  }
  return best;
}
function playScanBeep(ok = true) {
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!window._saiAudioCtx) window._saiAudioCtx = new AC();
    const ctx = window._saiAudioCtx;
    if (ctx.state === "suspended") ctx.resume().catch(() => {});
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = ok ? "sine" : "triangle";
    osc.frequency.value = ok ? 920 : 240;
    gain.gain.value = 0.08;
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + (ok ? 0.075 : 0.14));
  } catch (e) {}
}
function saveOfflineQueue() {
  try { localStorage.setItem("sai_offline_queue_v1", JSON.stringify(OFFLINE_QUEUE)); } catch (e) {}
  updateSyncIndicator();
}
function enqueueOfflineOp(path, method, body) {
  OFFLINE_QUEUE.push({ id: Date.now() + "_" + Math.random().toString(36).slice(2, 6), path, method, body, ts: new Date().toISOString() });
  saveOfflineQueue();
}
function updateSyncIndicator(state) {
  const btn = document.getElementById("sync-btn");
  if (!btn) return;
  const qCnt = OFFLINE_QUEUE.length;
  btn.classList.remove("sync-ok", "sync-busy", "sync-offline");
  if (state === "syncing") {
    btn.classList.add("sync-busy");
    btn.textContent = "⟳ Syncing...";
  } else if (state === "offline" || qCnt > 0 || !navigator.onLine) {
    btn.classList.add("sync-offline");
    btn.textContent = qCnt > 0 ? `⚠ Offline (${qCnt} queued)` : "⚠ Offline";
  } else {
    btn.classList.add("sync-ok");
    btn.textContent = "● Online / Synced";
  }
}
async function flushOfflineQueue() {
  if (!OFFLINE_QUEUE.length || !getAuthToken() || !navigator.onLine) return 0;
  let flushed = 0;
  const remaining = [];
  for (let i = 0; i < OFFLINE_QUEUE.length; i++) {
    const op = OFFLINE_QUEUE[i];
    try {
      await api(op.path, { method: op.method || "POST", body: JSON.stringify(op.body) });
      flushed++;
    } catch (e) {
      remaining.push(op);
      for (let j = i + 1; j < OFFLINE_QUEUE.length; j++) remaining.push(OFFLINE_QUEUE[j]);
      break;
    }
  }
  OFFLINE_QUEUE = remaining;
  saveOfflineQueue();
  return flushed;
}

// --- AUTH & API ---
function getAuthToken() {
  return localStorage.getItem("sai_auth_token") || sessionStorage.getItem("sai_auth_token") || "";
}
let _regUserEdited = false;
function formatStaffDisplayName(fullName, username) {
  let fn = String(fullName || "").trim();
  const un = String(username || "").trim();
  if (un.toLowerCase().replace(/\s+/g, "") === "saiinfotech") return "SAI INFOTECH";
  if (fn && !fn.toLowerCase().startsWith("sai_")) {
    if (fn === fn.toLowerCase()) return fn.split(/\s+/).filter(Boolean).map(w => w[0].toUpperCase() + w.slice(1)).join(" ");
    return fn;
  }
  let raw = fn || un;
  if (!raw) return "";
  if (raw.toLowerCase().startsWith("sai_")) raw = raw.slice(4);
  raw = raw.replace(/_/g, " ").trim();
  if (raw.toLowerCase().replace(/\s+/g, "") === "saiinfotech") return "SAI INFOTECH";
  return raw ? raw.split(/\s+/).filter(Boolean).map(w => w[0].toUpperCase() + w.slice(1)).join(" ") : un;
}
function onRegFullNameInput(val) {
  if (_regUserEdited) return;
  const slug = String(val || "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  const uEl = document.getElementById("reg-user");
  if (uEl) uEl.value = slug ? ("sai_" + slug) : "";
}
function showLogin(msg = "", infoMsg = "") {
  const err = document.getElementById("login-err");
  err.textContent = msg;
  err.style.display = msg ? "block" : "none";
  const inf = document.getElementById("login-info");
  if (inf) {
    inf.textContent = infoMsg;
    inf.style.display = infoMsg ? "block" : "none";
  }
  toggleLoginMode(false);
  document.getElementById("login-screen").classList.add("open");
  setTimeout(() => document.getElementById("login-user")?.focus(), 80);
}
function toggleLoginMode(registerMode) {
  const s = document.getElementById("login-signin-view");
  const r = document.getElementById("login-register-view");
  if (s) s.style.display = registerMode ? "none" : "block";
  if (r) r.style.display = registerMode ? "block" : "none";
  const re = document.getElementById("reg-err"); if (re) re.style.display = "none";
  if (registerMode) {
    _regUserEdited = false;
    setTimeout(() => document.getElementById("reg-name")?.focus(), 60);
  }
}
function toggleInputEye(id) {
  const inp = document.getElementById(id);
  if (inp) inp.type = inp.type === "password" ? "text" : "password";
}
function validatePasswordPolicyJs(pwd) {
  const s = String(pwd || "").trim();
  if (s.length < 6) return "Password must be at least 6 characters long.";
  if (/\s/.test(s)) return "Password cannot contain spaces or whitespace.";
  if (!/[A-Za-z]/.test(s) || !/[0-9!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?`~]/.test(s)) {
    return "Password must include at least one letter and one number or symbol.";
  }
  return "";
}
async function submitRegister() {
  const fullName = (document.getElementById("reg-name")?.value || "").trim();
  const uname = (document.getElementById("reg-user")?.value || "").trim().toLowerCase().replace(/\s+/g, "");
  const p1 = (document.getElementById("reg-pass")?.value || "").trim();
  const p2 = (document.getElementById("reg-pass2")?.value || "").trim();
  const errEl = document.getElementById("reg-err");
  errEl.style.display = "none";
  if (!fullName) { errEl.textContent = "Full Name is required."; errEl.style.display = "block"; return; }
  if (!/^sai_[a-z0-9_]{2,}$/.test(uname)) {
    errEl.textContent = "Username must be in sai_<name> format (e.g. sai_akhil).";
    errEl.style.display = "block";
    return;
  }
  if (!p1 || !p2) { errEl.textContent = "Password and Confirm Password are required."; errEl.style.display = "block"; return; }
  const pwErr = validatePasswordPolicyJs(p1);
  if (pwErr) { errEl.textContent = pwErr; errEl.style.display = "block"; return; }
  if (p1 !== p2) { errEl.textContent = "Password and Confirm Password do not match."; errEl.style.display = "block"; return; }
  try {
    const res = await fetch("/api/auth/register", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ full_name: fullName, username: uname, password: p1 })
    });
    const d = await res.json();
    if (!res.ok || !d.ok) {
      errEl.textContent = d.error || "Could not submit registration.";
      errEl.style.display = "block";
      return;
    }
    const okMsg = "Request submitted! Account pending Admin approval from SAI INFOTECH";
    document.getElementById("reg-name").value = "";
    document.getElementById("reg-user").value = "";
    document.getElementById("reg-pass").value = "";
    document.getElementById("reg-pass2").value = "";
    _regUserEdited = false;
    toggleLoginMode(false);
    const inf = document.getElementById("login-info");
    if (inf) { inf.textContent = okMsg; inf.style.display = "block"; }
    const lerr = document.getElementById("login-err");
    if (lerr) lerr.style.display = "none";
    toast(okMsg);
  } catch (e) {
    errEl.textContent = "Connection error: " + e.message;
    errEl.style.display = "block";
  }
}
function hideLogin() {
  document.getElementById("login-screen").classList.remove("open");
  document.getElementById("login-pass").value = "";
}
function toggleLoginPw() {
  toggleInputEye("login-pass");
}
async function submitLogin() {
  const u = document.getElementById("login-user").value.trim();
  const p = (document.getElementById("login-pass").value || "").trim();
  const keep = document.getElementById("login-remember").checked;
  const err = document.getElementById("login-err");
  if (!u || !p) { err.textContent = "Enter username and password."; err.style.display = "block"; return; }
  err.style.display = "none";
  try {
    const res = await fetch("/api/auth/login", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: u, password: p })
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      err.textContent = data.error || "Invalid username or password.";
      err.style.display = "block";
      return;
    }
    if (keep) localStorage.setItem("sai_auth_token", data.token);
    else sessionStorage.setItem("sai_auth_token", data.token);
    CURRENT_USER = { username: data.username || u, role: String(data.role || "staff").toLowerCase(), full_name: data.full_name || "" };
    CAN_MANAGE_USERS = CURRENT_USER.role === "admin";
    localStorage.setItem("sai_auth_user", CURRENT_USER.username);
    localStorage.setItem("sai_auth_role", CURRENT_USER.role);
    localStorage.setItem("sai_auth_name", CURRENT_USER.full_name || "");
    refreshUserBadges();
    hideLogin();
    toast("✓ Signed in as " + (CURRENT_USER.full_name || CURRENT_USER.username));
    syncAll(false);
  } catch (e) {
    err.textContent = "Connection error: " + e.message;
    err.style.display = "block";
  }
}
function logoutUser() {
  localStorage.removeItem("sai_auth_token");
  sessionStorage.removeItem("sai_auth_token");
  localStorage.removeItem("sai_auth_user");
  localStorage.removeItem("sai_auth_role");
  localStorage.removeItem("sai_auth_name");
  showLogin("");
}
function onUserPillClick() {
  if ((CURRENT_USER.role || "staff").toLowerCase() === "admin") switchSection("users");
  else toast("Signed in as " + (CURRENT_USER.full_name || CURRENT_USER.username) + " (Staff) — Contact SAI INFOTECH Admin for password resets.");
}
function refreshUserBadges() {
  const pill = document.getElementById("top-user-pill");
  const u = CURRENT_USER.username || "saiinfotech";
  const disp = CURRENT_USER.full_name || u;
  const r = (CURRENT_USER.role || "staff").toUpperCase();
  const isAdmin = CURRENT_USER.role === "admin";
  CAN_MANAGE_USERS = isAdmin;
  if (pill) {
    pill.textContent = isAdmin && PENDING_USERS_COUNT > 0 ? `👤 ${disp} • ADMIN (${PENDING_USERS_COUNT} pending)` : `👤 ${disp} • ${r}`;
    pill.title = isAdmin ? "Admin User Management & Pending Requests" : "Signed in Staff Account";
  }
  const acc = document.getElementById("set-acc-user");
  if (acc) acc.textContent = `Signed in as ${disp} (@${u} • ${r})`;
  const ru = document.getElementById("rail-users-btn");
  if (ru) ru.style.display = isAdmin ? "flex" : "none";
  const bu = document.getElementById("bnav-users-btn");
  if (bu) bu.style.display = isAdmin ? "flex" : "none";
  const smu = document.getElementById("set-manage-users-btn");
  if (smu) smu.style.display = isAdmin ? "inline-flex" : "none";
  const pbdg = document.getElementById("users-pending-badge");
  if (pbdg) {
    pbdg.style.display = isAdmin && PENDING_USERS_COUNT > 0 ? "inline-block" : "none";
    pbdg.textContent = String(PENDING_USERS_COUNT);
  }
  const addBtn = document.getElementById("btn-add-user");
  if (addBtn) addBtn.style.display = isAdmin ? "inline-flex" : "none";
}
async function loadCurrentUser() {
  try {
    const me = await api("/api/auth/me");
    CURRENT_USER = { username: me.username || "saiinfotech", role: String(me.role || "staff").toLowerCase(), full_name: me.full_name || localStorage.getItem("sai_auth_name") || "" };
    localStorage.setItem("sai_auth_user", CURRENT_USER.username);
    localStorage.setItem("sai_auth_role", CURRENT_USER.role);
    refreshUserBadges();
  } catch (e) {}
}
async function api(path, opts = {}) {
  const headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
  const tok = getAuthToken();
  if (tok) headers["Authorization"] = "Bearer " + tok;
  const res = await fetch(path, Object.assign({}, opts, { headers }));
  const data = await res.json().catch(() => ({ ok: false, error: "Invalid server response" }));
  if (res.status === 401) {
    localStorage.removeItem("sai_auth_token");
    sessionStorage.removeItem("sai_auth_token");
    showLogin("Please sign in to continue.");
    throw new Error("Unauthorized");
  }
  if (!res.ok || data.ok === false) throw new Error(data.error || ("Error " + res.status));
  return data;
}

// --- FORMAT HELPERS ---
function esc(s) { return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
function money(v) { return "₹ " + Number(v || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function todayDMY() {
  const d = new Date();
  return String(d.getDate()).padStart(2,"0") + "-" + String(d.getMonth()+1).padStart(2,"0") + "-" + d.getFullYear();
}
function amountWords(n) {
  const ones = ["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"];
  const tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"];
  function u1000(x) {
    let o = "";
    if (x >= 100) { o += ones[Math.floor(x/100)] + " Hundred"; x %= 100; if (x) o += " "; }
    if (x >= 20) { o += tens[Math.floor(x/10)]; if (x%10) o += " " + ones[x%10]; }
    else if (x) o += ones[x];
    return o;
  }
  const tp = Math.round(Math.abs(Number(n || 0)) * 100);
  let r = Math.floor(tp / 100), p = tp % 100, words = "Zero";
  if (r > 0) {
    const parts = [];
    for (const [val, lbl] of [[10000000,"Crore"],[100000,"Lakh"],[1000,"Thousand"],[1,""]]) {
      const q = Math.floor(r / val); r %= val;
      if (q) parts.push(u1000(q) + (lbl ? " " + lbl : ""));
    }
    words = parts.join(" ");
  }
  return "Indian Rupees " + words + (p ? " and " + u1000(p) + " Paise" : "") + " Only";
}
function toast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg; el.style.display = "block";
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.style.display = "none", 2600);
}
function openModal(id) { document.getElementById(id).classList.add("open"); }
function closeModal(id) { document.getElementById(id).classList.remove("open"); }

// --- NAVIGATION ---
function switchSection(sec, opts = {}) {
  if (sec === "users" && CURRENT_USER.role !== "admin") {
    toast("Admin privileges required.");
    return;
  }
  CURRENT_SEC = sec;
  document.querySelectorAll(".section-page").forEach(s => s.classList.remove("active"));
  document.getElementById("sec-" + sec).classList.add("active");
  document.querySelectorAll(".rail-btn, .bnav-btn").forEach(b => {
    b.classList.toggle("active", b.getAttribute("data-sec") === sec);
  });
  if (sec === "home") loadDashboard();
  if (sec === "bills") { closeDocForm(); loadDocs(); }
  if (sec === "products") {
    if (opts.lowOnly !== undefined) PROD_LOW_ONLY = !!opts.lowOnly;
    loadProducts();
  }
  if (sec === "parties") loadParties();
  if (sec === "expenses") loadExpenses();
  if (sec === "users") loadUsers();
  if (sec === "settings") loadSettings();
}

function applyBranding() {
  document.getElementById("top-biz-name").textContent = COMPANY.business_name || "SAI INFOTECH";
  document.getElementById("top-gstin").textContent = COMPANY.gstin ? ("GSTIN: " + COMPANY.gstin) : (COMPANY.phone || "");
  const logoSrc = COMPANY.logo_base64 ? ("data:image/png;base64," + COMPANY.logo_base64) : "/assets/logo.png";
  document.getElementById("top-logo-img").src = logoSrc;
  const sp = document.getElementById("set-logo-prev");
  if (sp) sp.src = logoSrc;
}

// --- DASHBOARD ---
async function loadDashboard() {
  try {
    const sum = await api("/api/sync/summary");
    if (sum.company) { COMPANY = sum.company; applyBranding(); }
    document.getElementById("k-today").textContent = money(sum.today_sales);
    document.getElementById("k-month").textContent = money(sum.month_sales);
    const profEl = document.getElementById("k-profit");
    profEl.textContent = money(sum.net_profit_month);
    profEl.style.color = (sum.net_profit_month || 0) >= 0 ? "var(--green)" : "var(--red)";
    document.getElementById("k-exp").textContent = money(sum.month_expenses);
    document.getElementById("k-rec").textContent = money(sum.to_receive);
    document.getElementById("k-pay").textContent = money(sum.to_pay);
    const low = Number(sum.low_stock_count || 0);
    const banner = document.getElementById("low-stock-banner");
    if (low > 0) {
      document.getElementById("low-stock-title").textContent = `Low Stock Alert (${low} item${low>1?'s':''})`;
      banner.style.display = "flex";
    } else {
      banner.style.display = "none";
    }
    if (sum.pending_users_count !== undefined && CURRENT_USER.role === "admin") {
      PENDING_USERS_COUNT = Number(sum.pending_users_count || 0);
      refreshUserBadges();
    }
    const homeStaffCard = document.getElementById("home-staff-summary-card");
    const homeStaffWrap = document.getElementById("home-staff-summary-wrap");
    if (homeStaffCard && homeStaffWrap) {
      if (CURRENT_USER.role === "admin" && Array.isArray(sum.staff_billing)) {
        STAFF_BILLING_SUMMARY = sum.staff_billing;
        homeStaffCard.style.display = "block";
        homeStaffWrap.innerHTML = renderStaffBillingTable(STAFF_BILLING_SUMMARY);
      } else {
        homeStaffCard.style.display = "none";
      }
    }
    try {
      const invRes = await api("/api/invoices");
      ALL_INVOICES = invRes.invoices || [];
      const rec = ALL_INVOICES.slice(0, 5);
      document.getElementById("home-recent-bills").innerHTML = rec.length ? rec.map(i => {
        const pst = i.payment_status || (i.status === "CANCELLED" ? "CANCELLED" : "PAID");
        const cleanStaff = formatStaffDisplayName(i.created_by_name, i.created_by_username);
        const byWho = cleanStaff ? ` • Billed by: ${esc(cleanStaff)}` : "";
        return `<div class="list-row">
          <div>
            <div style="font-weight:800;color:var(--heading);">${esc(i.invoice_no)} <span class="status-pill st-${esc(pst)}">${esc(pst)}</span></div>
            <div style="font-size:12px;color:var(--muted);">${esc(i.customer)} • ${esc(i.invoice_date)}${byWho}</div>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            <strong>${money(i.total)}</strong>
            <button class="btn btn-soft btn-sm" onclick='openPrintDoc("invoice", ${JSON.stringify(i.invoice_no)})'>View / Print</button>
          </div>
        </div>`;
      }).join("") : "<div class='card' style='color:var(--muted);'>No bills yet. Click <b>+ New Bill</b> to create your first invoice.</div>";
    } catch (e) {}
  } catch (e) {}
}

// --- BILLS & QUOTATIONS ---
function switchBillsSub(sub) {
  BILLS_SUB = sub;
  document.getElementById("chip-sub-bills").classList.toggle("active", sub === "invoices");
  document.getElementById("chip-sub-quotes").classList.toggle("active", sub === "quotations");
  document.getElementById("new-doc-lbl").textContent = sub === "quotations" ? "Quotation" : "Bill";
  closeDocForm();
  loadDocs();
}
async function loadDocs() {
  try {
    if (BILLS_SUB === "invoices") {
      const d = await api("/api/invoices");
      ALL_INVOICES = d.invoices || [];
    } else {
      const d = await api("/api/quotations");
      ALL_QUOTATIONS = d.quotations || [];
    }
    renderDocsList();
  } catch (e) { toast(e.message); }
}
function renderDocsList() {
  const q = (document.getElementById("bill-search").value || "").toLowerCase();
  const wrap = document.getElementById("docs-list-wrap");
  if (BILLS_SUB === "invoices") {
    const list = ALL_INVOICES.filter(i => !q || String(i.invoice_no).toLowerCase().includes(q) || String(i.customer).toLowerCase().includes(q) || String(i.customer_phone||"").includes(q));
    if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No bills found.</div>"; return; }
    wrap.innerHTML = list.map(i => {
      const pst = i.payment_status || (i.status === "CANCELLED" ? "CANCELLED" : "PAID");
      const cleanStaff = formatStaffDisplayName(i.created_by_name, i.created_by_username);
      const byStr = cleanStaff ? ` • Billed by: ${esc(cleanStaff)}` : "";
      return `<div class="list-row">
        <div>
          <div style="font-weight:800;color:var(--heading);">${esc(i.invoice_no)} <span class="status-pill st-${esc(pst)}">${esc(pst)}</span></div>
          <div style="font-size:12px;color:var(--muted);margin-top:3px;">${esc(i.customer)} ${i.customer_phone?'• '+esc(i.customer_phone):''} • ${esc(i.invoice_date)} • ${esc(i.payment_mode)}${byStr}</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          <strong style="font-size:15px;color:var(--text);">${money(i.total)}</strong>
          <button class="btn btn-soft btn-sm" onclick='openPrintDoc("invoice", ${JSON.stringify(i.invoice_no)})'>View / Print</button>
          ${i.status!=="CANCELLED"?`<button class="btn btn-red-soft btn-sm" onclick='cancelInvoice(${JSON.stringify(i.invoice_no)})'>Cancel</button>`:""}
          <button class="btn btn-red-soft btn-sm" onclick='deleteInvoice(${JSON.stringify(i.invoice_no)})'>🗑</button>
        </div>
      </div>`;
    }).join("");
  } else {
    const list = ALL_QUOTATIONS.filter(i => !q || String(i.quotation_no).toLowerCase().includes(q) || String(i.customer).toLowerCase().includes(q) || String(i.customer_phone||"").includes(q));
    if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No quotations found.</div>"; return; }
    wrap.innerHTML = list.map(i => `<div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">${esc(i.quotation_no)} <span class="status-pill st-${esc(i.status)}">${esc(i.status)}</span></div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px;">${esc(i.customer)} • ${esc(i.quotation_date)} (Valid: ${esc(i.validity_date)})</div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        <strong style="font-size:15px;">${money(i.total)}</strong>
        <button class="btn btn-soft btn-sm" onclick='openPrintDoc("quotation", ${JSON.stringify(i.quotation_no)})'>Print</button>
        ${i.status!=="CONVERTED"?`<button class="btn btn-green-soft btn-sm" onclick='convertQuotation(${JSON.stringify(i.quotation_no)})'>Convert to Bill</button>`:""}
        <button class="btn btn-red-soft btn-sm" onclick='deleteQuotation(${JSON.stringify(i.quotation_no)})'>🗑</button>
      </div>
    </div>`).join("");
  }
}

async function openDocForm(mode) {
  DOC_MODE = mode;
  if (CURRENT_SEC !== "bills") switchSection("bills");
  document.getElementById("bills-list-view").style.display = "none";
  document.getElementById("doc-create-view").style.display = "block";
  document.getElementById("doc-form-title").textContent = mode === "quotation" ? "Create Quotation" : "Create Bill";
  document.getElementById("doc-no-lbl").textContent = mode === "quotation" ? "Quotation Number" : "Invoice Number";
  document.getElementById("df-validity-wrap").style.display = mode === "quotation" ? "block" : "none";
  document.getElementById("df-pay-section").style.display = mode === "quotation" ? "none" : "block";
  document.getElementById("df-notes-lbl").textContent = mode === "quotation" ? "Terms & Conditions" : "Notes";
  document.getElementById("df-notes").value = mode === "quotation" ? (COMPANY.terms_and_conditions || "") : "";
  document.getElementById("df-date").value = todayDMY();
  ["df-phone","df-name","df-addr","df-gstin","df-cart-search"].forEach(id => { const el = document.getElementById(id); if (el) el.value = ""; });
  document.getElementById("df-phone-status").textContent = "";
  document.getElementById("df-phone-suggest").innerHTML = "";
  const cs = document.getElementById("df-cart-suggest");
  if (cs) cs.innerHTML = "";
  document.getElementById("df-disc-amt").value = "0";
  const dt = document.getElementById("df-disc-type");
  if (dt) dt.value = "flat";
  const td = document.getElementById("df-tendered");
  if (td) td.value = "";
  DOC_ITEMS = [];
  setDocBillType(true);
  setDocTaxMode("Intra-state (CGST + SGST)");
  setDocPayMode("Cash");
  try {
    const ep = mode === "quotation" ? "/api/quotations/next-number" : "/api/invoices/next-number";
    const d = await api(ep);
    document.getElementById("df-no").value = d.quotation_no || d.invoice_no || "";
  } catch (e) {}
  await Promise.all([loadProductsCache(), loadCustomersCache()]);
  renderDocItems();
  recalcDoc();
}
function closeDocForm() {
  document.getElementById("doc-create-view").style.display = "none";
  document.getElementById("bills-list-view").style.display = "block";
}
function setDocBillType(isGst) {
  DOC_IS_GST = isGst;
  document.getElementById("chip-gst").className = "choice-chip " + (isGst ? "sel-blue" : "");
  document.getElementById("chip-nongst").className = "choice-chip " + (!isGst ? "sel-orange" : "");
  document.getElementById("df-taxmode-wrap").style.display = isGst ? "block" : "none";
  const defGst = Number(COMPANY.default_gst_rate ?? 18);
  DOC_ITEMS.forEach(it => {
    if (it.base_gst_rate === undefined) it.base_gst_rate = Number(it.gst_rate ?? defGst);
    it.gst_rate = isGst ? Number(it.base_gst_rate || defGst) : 0;
  });
  renderDocItems();
  recalcDoc();
}
function setDocTaxMode(mode) {
  DOC_TAX_MODE = mode;
  document.getElementById("chip-intra").className = "choice-chip " + (mode.includes("CGST") ? "sel-blue" : "");
  document.getElementById("chip-inter").className = "choice-chip " + (!mode.includes("CGST") ? "sel-blue" : "");
  recalcDoc();
}
function setDocPayMode(mode, btn) {
  DOC_PAY_MODE = mode;
  document.querySelectorAll("#df-pay-chips .choice-chip").forEach(b => {
    const act = btn ? (b === btn) : (b.textContent.trim() === mode);
    b.className = "choice-chip" + (act ? " sel-orange" : "");
  });
  const cc = document.getElementById("df-cash-change-wrap");
  if (cc) cc.style.display = mode === "Cash" ? "flex" : "none";
  if (mode === "Credit") document.getElementById("df-paid").value = "0";
  else setPaidFull();
  recalcChangeReturn();
}
function recalcChangeReturn() {
  const paid = parseFloat(document.getElementById("df-paid")?.value || "0") || 0;
  const tend = parseFloat(document.getElementById("df-tendered")?.value || "0") || 0;
  const chEl = document.getElementById("df-change-lbl");
  if (!chEl) return;
  const ch = tend > 0 ? Math.max(0, tend - paid) : 0;
  chEl.textContent = money(ch);
}
function setValidityDays(days, btn) {
  DOC_VALIDITY_DAYS = days;
  btn.parentElement.querySelectorAll(".choice-chip").forEach(b => b.className = "choice-chip");
  btn.className = "choice-chip sel-blue";
}
function setPaidFull() {
  const g = parseFloat(document.getElementById("df-grand").dataset.val || "0") || 0;
  document.getElementById("df-paid").value = g.toFixed(2);
}
function setPaidZero() {
  document.getElementById("df-paid").value = "0";
}

// PHONE AUTO-FILL
let _phoneDebounce = null;
function onDocPhoneInput() {
  const raw = document.getElementById("df-phone").value;
  const digits = raw.replace(/\D/g, "");
  const st = document.getElementById("df-phone-status");
  const sugBox = document.getElementById("df-phone-suggest");
  if (digits.length < 3) { sugBox.innerHTML = ""; st.textContent = ""; return; }

  const localMatches = ALL_CUSTOMERS.filter(c => {
    const cd = String(c.phone_key || c.phone || "").replace(/\D/g, "");
    return cd.includes(digits);
  }).slice(0, 5);
  renderPhoneSuggestions(localMatches);

  if (digits.length >= 7) {
    clearTimeout(_phoneDebounce);
    _phoneDebounce = setTimeout(async () => {
      try {
        const d = await api("/api/customers/phone/" + encodeURIComponent(digits));
        if (d.found && d.customer) {
          applyCustomerToForm(d.customer, true);
        } else if (d.suggestions && d.suggestions.length) {
          renderPhoneSuggestions(d.suggestions);
        } else {
          st.style.color = "#B45309";
          st.textContent = "New customer — enter details below (auto-saves on Save)";
        }
      } catch (e) {}
    }, 250);
  }
}
function renderPhoneSuggestions(list) {
  const box = document.getElementById("df-phone-suggest");
  box.innerHTML = list.map(c => `<button type="button" class="suggest-item" onclick='applyCustomerToForm(${JSON.stringify(c)}, true)'><span>${esc(c.name)}</span><span>${esc(c.phone)}</span></button>`).join("");
}
function applyCustomerToForm(c, hideSug = true) {
  document.getElementById("df-phone").value = c.phone || c.phone_key || "";
  document.getElementById("df-name").value = c.name || "";
  document.getElementById("df-addr").value = c.address || "";
  document.getElementById("df-gstin").value = c.gstin || "";
  const st = document.getElementById("df-phone-status");
  st.style.color = "var(--green)";
  st.textContent = "✓ Auto-filled from database: " + (c.name || "");
  if (hideSug) document.getElementById("df-phone-suggest").innerHTML = "";
}

function addOrIncrementCartItem(item) {
  const descL = String(item.description || "").trim().toLowerCase();
  const rateV = Number(Number(item.rate || 0).toFixed(2));
  const addQty = Number(item.qty || 1);
  const existing = DOC_ITEMS.find(it =>
    String(it.description || "").trim().toLowerCase() === descL &&
    Number(Number(it.rate || 0).toFixed(2)) === rateV
  );
  if (existing) {
    let nextQ = Number((Number(existing.qty || 0) + addQty).toFixed(3));
    if (item.stock_qty !== undefined && item.stock_qty !== null) existing.stock_qty = Number(item.stock_qty);
    if (DOC_MODE === "invoice" && existing.stock_qty !== null && existing.stock_qty > 0 && nextQ > existing.stock_qty) {
      toast(`⚠ Only ${existing.stock_qty} in stock for ${existing.description}`);
      if (item.capToStock) nextQ = existing.stock_qty;
    }
    existing.qty = nextQ;
  } else {
    const defGst = Number(COMPANY.default_gst_rate ?? 18);
    const baseGst = item.base_gst_rate !== undefined ? Number(item.base_gst_rate) : Number(item.gst_rate ?? defGst);
    const stkVal = item.stock_qty !== undefined && item.stock_qty !== null ? Number(item.stock_qty) : null;
    let initQ = addQty;
    if (DOC_MODE === "invoice" && stkVal !== null && stkVal > 0 && initQ > stkVal) {
      toast(`⚠ Only ${stkVal} in stock for ${item.description}`);
      if (item.capToStock) initQ = stkVal;
    }
    DOC_ITEMS.push({
      description: item.description,
      hsn: item.hsn || "",
      qty: initQ,
      rate: Number(item.rate || 0),
      discount: Number(item.discount || 0),
      gst_rate: DOC_IS_GST ? Number(item.gst_rate ?? baseGst) : 0,
      base_gst_rate: baseGst,
      stock_qty: stkVal
    });
  }
  renderDocItems();
  recalcDoc();
}
function clearCart() {
  if (!DOC_ITEMS.length) return;
  if (!confirm("Remove all items from this cart?")) return;
  DOC_ITEMS = [];
  renderDocItems();
  recalcDoc();
}
function onCartSearchInput() {
  const qRaw = (document.getElementById("df-cart-search")?.value || "").trim();
  const box = document.getElementById("df-cart-suggest");
  if (!box) return;
  if (qRaw.length < 2) { box.innerHTML = ""; return; }
  const q = qRaw.toLowerCase();
  const fixedQ = autocorrectJs(qRaw).toLowerCase();
  const bestFuzzy = findBestInventoryMatchJs(qRaw, ALL_PRODUCTS.map(p => p.name));
  const matches = ALL_PRODUCTS.filter(p => {
    const nm = String(p.name || "").toLowerCase();
    return nm.includes(q) || nm.includes(fixedQ) || String(p.barcode || "").toLowerCase().includes(q) || String(p.hsn_code || "").toLowerCase().includes(q) || String(p.id) === q || (bestFuzzy && p.name === bestFuzzy);
  }).slice(0, 6);
  let html = matches.map(p => `<button type="button" class="suggest-item" onclick='pickCartQuickProduct(${JSON.stringify(p)})'>
    <span>+ ${esc(p.name)}${p.barcode ? ' (' + esc(p.barcode) + ')' : ''}</span>
    <span>${money(p.last_rate)} • Stock: ${p.stock_qty}</span>
  </button>`).join("");
  const fixed = autocorrectJs(qRaw);
  if (fixed && !ALL_PRODUCTS.some(p => String(p.name || "").toLowerCase() === fixed.toLowerCase())) {
    html += `<button type="button" class="suggest-item" style="background:var(--orange-container);color:var(--qa-or-fg);" onclick='openCustomItemModal(${JSON.stringify(fixed)})'>
      <span>✦ Create &amp; Add "${esc(fixed)}"</span>
      <span>Auto-create in Inventory</span>
    </button>`;
  }
  box.innerHTML = html;
}
function onCartSearchEnter() {
  const inp = document.getElementById("df-cart-search");
  const qRaw = (inp?.value || "").trim();
  if (!qRaw) return;
  const q = qRaw.toLowerCase();
  let exact = ALL_PRODUCTS.find(p => String(p.barcode || "").trim().toLowerCase() === q || String(p.id) === q || String(p.name || "").toLowerCase() === q);
  if (!exact) {
    const fixed = autocorrectJs(qRaw).toLowerCase();
    exact = ALL_PRODUCTS.find(p => String(p.name || "").toLowerCase() === fixed);
  }
  if (!exact) {
    const best = findBestInventoryMatchJs(qRaw, ALL_PRODUCTS.map(p => p.name));
    if (best) exact = ALL_PRODUCTS.find(p => p.name === best);
  }
  if (!exact) {
    const subs = ALL_PRODUCTS.filter(p => String(p.name || "").toLowerCase().includes(q));
    if (subs.length === 1) exact = subs[0];
  }
  if (exact) { playScanBeep(true); pickCartQuickProduct(exact); }
  else openCustomItemModal(autocorrectJs(qRaw));
}
function pickCartQuickProduct(p) {
  const rawGst = Number(p.gst_rate ?? 18);
  addOrIncrementCartItem({
    description: p.name, hsn: p.hsn_code || "", qty: 1,
    rate: Number(p.last_rate || 0), discount: 0, discount_mode: "flat", discount_val: 0,
    gst_rate: DOC_IS_GST ? rawGst : 0, base_gst_rate: rawGst,
    stock_qty: Number(p.stock_qty ?? 0), capToStock: true
  });
  const inp = document.getElementById("df-cart-search");
  if (inp) { inp.value = ""; inp.focus(); }
  const box = document.getElementById("df-cart-suggest");
  if (box) box.innerHTML = "";
}
function computeItemDiscountAmt(it) {
  const gross = Math.max(0, Number(it.qty || 0) * Number(it.rate || 0));
  if (it.discount_mode === "pct") {
    const pct = Math.max(0, Math.min(100, Number(it.discount_val ?? 0)));
    return Math.round((gross * pct / 100) * 100) / 100;
  }
  return Math.max(0, Number(it.discount_val ?? it.discount ?? 0));
}
function updateCartItemField(idx, key, val) {
  const it = DOC_ITEMS[idx];
  if (!it) return;
  if (key === "discount_mode") {
    it.discount_mode = val === "pct" ? "pct" : "flat";
  } else {
    const num = Math.max(0, parseFloat(val) || 0);
    if (key === "discount_val") {
      it.discount_val = num;
    } else {
      it[key] = num;
      if (key === "discount") { it.discount_mode = "flat"; it.discount_val = num; }
    }
    if (key === "gst_rate" && DOC_IS_GST) it.base_gst_rate = num;
  }
  it.discount = computeItemDiscountAmt(it);
  const amt = Math.max(0, (Number(it.qty || 0) * Number(it.rate || 0)) - Number(it.discount || 0));
  const amtEl = document.getElementById("df-item-amt-" + idx);
  if (amtEl) amtEl.textContent = money(amt);
  const stkEl = document.getElementById("df-item-stk-" + idx);
  if (stkEl && it.stock_qty !== null && it.stock_qty !== undefined && DOC_MODE === "invoice") {
    const over = Number(it.qty || 0) > Number(it.stock_qty);
    stkEl.style.color = over ? "var(--red)" : "var(--muted)";
    stkEl.textContent = over ? `⚠ Only ${it.stock_qty} in stock` : `Stock available: ${it.stock_qty}`;
  }
  recalcDoc();
}

function renderDocItems() {
  const wrap = document.getElementById("df-items-list");
  const clearBtn = document.getElementById("btn-clear-cart");
  if (clearBtn) clearBtn.style.display = DOC_ITEMS.length ? "inline-flex" : "none";
  if (!DOC_ITEMS.length) {
    wrap.innerHTML = "<div style='color:var(--muted);font-size:13px;padding:12px 0;'>Cart is empty. Scan a barcode above or click <b>+ Add Product</b> / <b>Custom Item</b>.</div>";
    return;
  }
  wrap.innerHTML = DOC_ITEMS.map((it, idx) => {
    it.discount = computeItemDiscountAmt(it);
    const amt = Math.max(0, (it.qty * it.rate) - (it.discount || 0));
    const meta = [it.hsn ? ("HSN: " + it.hsn) : "", DOC_IS_GST ? ("GST " + (it.gst_rate || 0) + "%") : ""].filter(Boolean).join(" • ");
    const hasStk = it.stock_qty !== null && it.stock_qty !== undefined && DOC_MODE === "invoice";
    const over = hasStk && Number(it.qty || 0) > Number(it.stock_qty);
    const dMode = it.discount_mode || "flat";
    const dVal = it.discount_val !== undefined ? it.discount_val : (it.discount || 0);
    return `<div class="item-card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
        <div>
          <div style="font-weight:800;color:var(--heading);font-size:14px;">${esc(it.description)}</div>
          ${meta ? `<div style="font-size:11px;color:var(--muted);">${esc(meta)}</div>` : ""}
          ${hasStk ? `<div id="df-item-stk-${idx}" style="font-size:11px;font-weight:700;color:${over ? 'var(--red)' : 'var(--muted)'};">${over ? ('⚠ Only ' + it.stock_qty + ' in stock') : ('Stock available: ' + it.stock_qty)}</div>` : ""}
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          <strong id="df-item-amt-${idx}" style="font-size:14px;">${money(amt)}</strong>
          <button type="button" class="btn btn-red-soft btn-sm" onclick="DOC_ITEMS.splice(${idx},1);renderDocItems();recalcDoc()">🗑</button>
        </div>
      </div>
      <div style="display:flex;gap:10px;align-items:end;flex-wrap:wrap;">
        <div class="stepper">
          <button type="button" onclick="stepItemQty(${idx},-1)">−</button>
          <input type="number" step="any" value="${it.qty}" oninput="updateCartItemField(${idx},'qty',this.value)">
          <button type="button" onclick="stepItemQty(${idx},1)">+</button>
        </div>
        <div style="flex:1;min-width:86px;">
          <label class="field-lbl">Rate (₹)</label>
          <input type="number" step="any" value="${it.rate}" oninput="updateCartItemField(${idx},'rate',this.value)">
        </div>
        <div style="width:128px;">
          <label class="field-lbl">Item Disc</label>
          <div style="display:flex;gap:4px;">
            <select style="width:52px;padding:8px 4px;font-size:12px;" onchange="updateCartItemField(${idx},'discount_mode',this.value)">
              <option value="flat" ${dMode==='flat'?'selected':''}>₹</option>
              <option value="pct" ${dMode==='pct'?'selected':''}>%</option>
            </select>
            <input type="number" step="any" value="${dVal}" oninput="updateCartItemField(${idx},'discount_val',this.value)">
          </div>
        </div>
        ${DOC_IS_GST ? `<div style="width:68px;">
          <label class="field-lbl">GST %</label>
          <input type="number" step="any" value="${it.gst_rate||0}" oninput="updateCartItemField(${idx},'gst_rate',this.value)">
        </div>` : ""}
      </div>
    </div>`;
  }).join("");
}
function stepItemQty(idx, delta) {
  const it = DOC_ITEMS[idx];
  if (!it) return;
  const cur = parseFloat(it.qty) || 0;
  let nextQ = Number(Math.max(1, cur + delta).toFixed(3));
  if (DOC_MODE === "invoice" && it.stock_qty !== null && it.stock_qty !== undefined && Number(it.stock_qty) > 0 && nextQ > Number(it.stock_qty)) {
    toast(`⚠ Only ${it.stock_qty} in stock for ${it.description}`);
  }
  it.qty = nextQ;
  it.discount = computeItemDiscountAmt(it);
  renderDocItems();
  recalcDoc();
}
function getBillDiscountAmount(sub) {
  const raw = Math.max(0, parseFloat(document.getElementById("df-disc-amt")?.value || "0") || 0);
  const dtype = document.getElementById("df-disc-type")?.value || "flat";
  if (dtype === "pct") return Math.round((sub * Math.min(100, raw) / 100) * 100) / 100;
  return raw;
}
function recalcDoc() {
  const totalQty = Number(DOC_ITEMS.reduce((s, it) => s + Number(it.qty || 0), 0).toFixed(3));
  const badge = document.getElementById("df-cart-badge");
  if (badge) badge.textContent = `${DOC_ITEMS.length} item${DOC_ITEMS.length===1?'':'s'} • ${totalQty} qty`;
  const ic = document.getElementById("df-items-count");
  if (ic) ic.textContent = `${DOC_ITEMS.length} item${DOC_ITEMS.length===1?'':'s'} (${totalQty} qty)`;
  const sub = DOC_ITEMS.reduce((s, it) => s + Math.max(0, it.qty * it.rate - computeItemDiscountAmt(it)), 0);
  const disc = getBillDiscountAmount(sub);
  const taxable = Math.max(0, sub - disc);
  let gst = 0;
  if (DOC_IS_GST) {
    let rawGst = DOC_ITEMS.reduce((s, it) => s + Math.max(0, it.qty * it.rate - computeItemDiscountAmt(it)) * ((it.gst_rate || 0) / 100), 0);
    if (sub > 0 && disc > 0) rawGst *= (taxable / sub);
    gst = rawGst;
  }
  const grand = taxable + gst;
  document.getElementById("df-sub").textContent = money(sub);
  const taxHost = document.getElementById("df-tax-summary-rows");
  if (DOC_IS_GST && gst > 0) {
    if (DOC_TAX_MODE.includes("CGST")) {
      taxHost.innerHTML = `<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;"><span>CGST</span><strong>${money(gst/2)}</strong></div>
        <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;"><span>SGST</span><strong>${money(gst/2)}</strong></div>`;
    } else {
      taxHost.innerHTML = `<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;"><span>IGST</span><strong>${money(gst)}</strong></div>`;
    }
  } else {
    taxHost.innerHTML = "";
  }
  const gEl = document.getElementById("df-grand");
  gEl.textContent = money(grand);
  gEl.dataset.val = grand.toFixed(2);
  document.getElementById("df-words").textContent = amountWords(grand);
  if (DOC_MODE === "invoice" && DOC_PAY_MODE !== "Credit") {
    document.getElementById("df-paid").value = grand.toFixed(2);
  }
  recalcChangeReturn();
}

async function saveDocForm(andPrint) {
  const name = autocorrectJs(document.getElementById("df-name").value);
  if (!name) { toast("Enter customer name"); return; }
  if (!DOC_ITEMS.length) { toast("Add at least one item"); return; }
  const sub = DOC_ITEMS.reduce((s, it) => s + Math.max(0, it.qty * it.rate - computeItemDiscountAmt(it)), 0);
  const discAmt = getBillDiscountAmount(sub);
  const items = DOC_ITEMS.map(it => {
    const dAmt = computeItemDiscountAmt(it);
    return {
      description: autocorrectJs(it.description),
      hsn: it.hsn || "",
      qty: Number(it.qty || 0),
      rate: Number(it.rate || 0),
      discount: dAmt,
      gst_rate: DOC_IS_GST ? Number(it.gst_rate || 0) : 0,
      amount: Math.round(Math.max(0, it.qty * it.rate - dAmt) * 100) / 100
    };
  });
  const body = {
    customer: name,
    customer_phone: document.getElementById("df-phone").value.trim(),
    customer_address: autocorrectJs(document.getElementById("df-addr").value),
    customer_gstin: document.getElementById("df-gstin").value.trim().toUpperCase(),
    bill_type: DOC_IS_GST ? "GST Invoice" : "Non-GST Bill",
    tax_mode: DOC_IS_GST ? DOC_TAX_MODE : "Non-GST",
    tax_rate: DOC_IS_GST ? (COMPANY.default_gst_rate || 18) : 0,
    discount_amount: discAmt,
    items: items
  };
  const endpoint = DOC_MODE === "invoice" ? "/api/invoices" : "/api/quotations";
  if (DOC_MODE === "invoice") {
    body.invoice_no = document.getElementById("df-no").value.trim();
    body.invoice_date = document.getElementById("df-date").value.trim() || todayDMY();
    body.payment_mode = DOC_PAY_MODE;
    body.paid_amount = parseFloat(document.getElementById("df-paid").value) || 0;
    body.notes = document.getElementById("df-notes").value.trim();
  } else {
    body.quotation_no = document.getElementById("df-no").value.trim();
    body.quotation_date = document.getElementById("df-date").value.trim() || todayDMY();
    body.validity_days = DOC_VALIDITY_DAYS;
    body.terms = document.getElementById("df-notes").value.trim();
  }
  try {
    const res = await api(endpoint, { method: "POST", body: JSON.stringify(body) });
    if (DOC_MODE === "invoice") {
      toast("✓ Saved " + res.invoice.invoice_no);
      await loadDocs();
      closeDocForm();
      if (andPrint) showPrintModal("invoice", res.invoice);
    } else {
      toast("✓ Saved " + res.quotation.quotation_no);
      await loadDocs();
      closeDocForm();
      if (andPrint) showPrintModal("quotation", res.quotation);
    }
  } catch (e) {
    if (!navigator.onLine || /failed to fetch|network|timeout/i.test(String(e.message))) {
      enqueueOfflineOp(endpoint, "POST", body);
      toast("⚠ Offline — Bill queued for automatic cloud sync");
      closeDocForm();
      if (andPrint) {
        const localDoc = Object.assign({ subtotal: sub, gst: 0, total: Math.max(0, sub - discAmt), status: "QUEUED" }, body);
        showPrintModal(DOC_MODE, localDoc);
      }
    } else {
      toast(e.message);
    }
  }
}

async function cancelInvoice(invNo) {
  if (!confirm("Cancel invoice " + invNo + "? Stock will be restored.")) return;
  try {
    await api("/api/invoices/" + encodeURIComponent(invNo) + "/cancel", { method: "POST" });
    toast("Invoice cancelled & stock restored");
    loadDocs();
  } catch (e) { toast(e.message); }
}
async function deleteInvoice(invNo) {
  if (!confirm("Permanently delete " + invNo + " across all synced devices?")) return;
  try {
    await api("/api/invoices/" + encodeURIComponent(invNo), { method: "DELETE" });
    toast("Invoice deleted");
    loadDocs();
  } catch (e) { toast(e.message); }
}
async function convertQuotation(qNo) {
  try {
    const res = await api("/api/quotations/" + encodeURIComponent(qNo) + "/convert", { method: "POST", body: JSON.stringify({ payment_mode: "Cash" }) });
    toast("✓ Converted to " + res.invoice.invoice_no);
    switchBillsSub("invoices");
    showPrintModal("invoice", res.invoice);
  } catch (e) { toast(e.message); }
}
async function deleteQuotation(qNo) {
  if (!confirm("Delete quotation " + qNo + "?")) return;
  try {
    await api("/api/quotations/" + encodeURIComponent(qNo), { method: "DELETE" });
    toast("Quotation deleted");
    loadDocs();
  } catch (e) { toast(e.message); }
}

// --- PRODUCT PICKER & CUSTOM ITEM (AUTO-CREATE + SPELL CHECK) ---
async function openProductPicker() {
  await loadProductsCache();
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Select Product</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <input id="pp-q" placeholder="Search product or barcode (type new item to Create & Add)..." oninput="renderProdPickerList()">
    <div id="pp-list" style="margin-top:10px;max-height:360px;overflow-y:auto;"></div>
  `;
  openModal("picker-modal");
  renderProdPickerList();
}
function renderProdPickerList() {
  const qRaw = document.getElementById("pp-q").value.trim();
  const q = qRaw.toLowerCase();
  const bestFuzzy = qRaw.length >= 2 ? findBestInventoryMatchJs(qRaw, ALL_PRODUCTS.map(p => p.name)) : null;
  const qRawFixed = autocorrectJs(qRaw).toLowerCase();
  const list = ALL_PRODUCTS.filter(p => {
    const pName = String(p.name || "").toLowerCase();
    return !q || pName.includes(q) || pName.includes(qRawFixed) || String(p.barcode||"").toLowerCase().includes(q) || String(p.id) === q || (bestFuzzy && p.name === bestFuzzy);
  });
  let html = list.map(p => `<div class="list-row" style="margin-bottom:6px;">
    <div>
      <div style="font-weight:800;color:var(--heading);">${esc(p.name)}</div>
      <div style="font-size:11px;color:var(--muted);">Stock: ${p.stock_qty} ${esc(p.unit||'pcs')} • GST: ${p.gst_rate||18}%</div>
    </div>
    <div style="display:flex;align-items:center;gap:8px;">
      <strong>${money(p.last_rate)}</strong>
      <button class="btn btn-orange btn-sm" onclick='pickProdToDoc(${JSON.stringify(p)})'>Add</button>
    </div>
  </div>`).join("");
  if (qRaw && !ALL_PRODUCTS.some(p => p.name.toLowerCase() === autocorrectJs(qRaw).toLowerCase())) {
    const fixed = autocorrectJs(qRaw);
    html = `<div class="list-row" style="background:var(--orange-container);border-color:#FBD38D;">
      <div><div style="font-weight:800;color:#9C4221;">Create &amp; Add: "${esc(fixed)}"</div><div style="font-size:11px;color:#7B341E;">Auto-creates in inventory on save</div></div>
      <button class="btn btn-orange btn-sm" onclick='openCustomItemModal(${JSON.stringify(fixed)})'>Create</button>
    </div>` + html;
  }
  document.getElementById("pp-list").innerHTML = html || "<div style='color:var(--muted);'>No products found.</div>";
}
function pickProdToDoc(p) {
  const rawGst = Number(p.gst_rate ?? 18);
  addOrIncrementCartItem({
    description: p.name, hsn: p.hsn_code || "", qty: 1,
    rate: Number(p.last_rate || 0), discount: 0,
    gst_rate: DOC_IS_GST ? rawGst : 0, base_gst_rate: rawGst,
    stock_qty: Number(p.stock_qty ?? 0)
  });
  closeModal("picker-modal");
}
function openCustomItemModal(prefill = "") {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Add / Auto-Create Item</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="field-wrap"><label class="field-lbl">Item Name (auto spelling correction)</label>
      <input id="ci-name" value="${esc(prefill)}" placeholder="e.g. wirless keybord" oninput="document.getElementById('ci-prev').textContent='Auto-corrected: '+autocorrectJs(this.value)">
      <div id="ci-prev" style="font-size:11px;color:var(--green);font-weight:700;margin-top:4px;"></div>
    </div>
    <div class="grid-3">
      <div class="field-wrap"><label class="field-lbl">Qty</label><input id="ci-qty" type="number" step="any" value="1"></div>
      <div class="field-wrap"><label class="field-lbl">Rate (₹)</label><input id="ci-rate" type="number" step="any" value="0"></div>
      <div class="field-wrap"><label class="field-lbl">GST %</label><input id="ci-gst" type="number" value="${DOC_IS_GST ? (COMPANY.default_gst_rate||18) : 0}" ${DOC_IS_GST?'':'disabled'}></div>
    </div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">HSN (Optional)</label><input id="ci-hsn"></div>
      <div class="field-wrap"><label class="field-lbl">Opening Stock (Optional)</label><input id="ci-stock" type="number" step="any" value="0"></div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick="confirmCustomItem()">Add to Bill &amp; Save Inventory</button>
  `;
  openModal("picker-modal");
}
async function confirmCustomItem() {
  const name = autocorrectJs(document.getElementById("ci-name").value);
  if (!name) { toast("Enter item name"); return; }
  const qty = parseFloat(document.getElementById("ci-qty").value) || 1;
  const rate = parseFloat(document.getElementById("ci-rate").value) || 0;
  const rawGst = parseFloat(document.getElementById("ci-gst").value) || (COMPANY.default_gst_rate || 18);
  const gstR = DOC_IS_GST ? (parseFloat(document.getElementById("ci-gst").value) || 0) : 0;
  const hsn = document.getElementById("ci-hsn").value.trim();
  const stock = parseFloat(document.getElementById("ci-stock").value) || 0;
  try {
    await api("/api/products", { method: "POST", body: JSON.stringify({ name, last_rate: rate, hsn_code: hsn, gst_rate: gstR || rawGst || 18, stock_qty: stock }) });
    await loadProductsCache();
  } catch (e) {}
  addOrIncrementCartItem({ description: name, hsn, qty, rate, discount: 0, gst_rate: gstR, base_gst_rate: rawGst, stock_qty: stock });
  const cs = document.getElementById("df-cart-search");
  if (cs) cs.value = "";
  const cbox = document.getElementById("df-cart-suggest");
  if (cbox) cbox.innerHTML = "";
  closeModal("picker-modal");
}

async function openCustomerPicker() {
  await loadCustomersCache();
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Select Customer</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <input id="cp-q" placeholder="Search name or mobile..." oninput="renderCustPickerList()">
    <div id="cp-list" style="margin-top:10px;max-height:360px;overflow-y:auto;"></div>
  `;
  openModal("picker-modal");
  renderCustPickerList();
}
function renderCustPickerList() {
  const q = (document.getElementById("cp-q").value || "").toLowerCase();
  const list = ALL_CUSTOMERS.filter(c => !q || String(c.name).toLowerCase().includes(q) || String(c.phone).includes(q));
  document.getElementById("cp-list").innerHTML = list.map(c => `<div class="list-row" style="margin-bottom:6px;cursor:pointer;" onclick='applyCustomerToForm(${JSON.stringify(c)});closeModal("picker-modal")'>
    <div><div style="font-weight:800;color:var(--heading);">${esc(c.name)}</div><div style="font-size:12px;color:var(--muted);">${esc(c.phone)} ${c.gstin?'• '+esc(c.gstin):''}</div></div>
    <button class="btn btn-soft btn-sm">Select</button>
  </div>`).join("") || "<div style='color:var(--muted);'>No customers yet.</div>";
}

// --- PRINT / PDF MODAL (CRITICAL: NEVER PRINT "NON-GST") ---
function openPrintDoc(kind, docNo) {
  const doc = kind === "quotation"
    ? ALL_QUOTATIONS.find(x => x.quotation_no === docNo)
    : ALL_INVOICES.find(x => x.invoice_no === docNo);
  if (doc) showPrintModal(kind, doc);
}
function showPrintModal(kind, doc) {
  CURRENT_PRINT_DOC = { kind, doc };
  document.querySelectorAll("#print-size-chips .choice-chip").forEach(b => {
    b.className = "choice-chip " + (b.textContent === PRINT_SIZE ? "sel-blue" : "");
  });
  renderPrintSheet();
  openModal("print-modal");
}
function applyPrintPageStyle(sz) {
  const el = document.getElementById("dynamic-page-style");
  if (!el) return;
  const pageSize = sz === "80MM" ? "80mm auto" : (sz === "58MM" ? "58mm auto" : (sz === "50MM" ? "50mm auto" : (sz === "A5" ? "A5 portrait" : "A4 portrait")));
  const margin = ["80MM","58MM","50MM"].includes(sz) ? "2mm" : "8mm";
  el.textContent = `@media print { @page { size: ${pageSize}; margin: ${margin}; } }`;
}
function setPrintSize(sz, btn) {
  PRINT_SIZE = sz;
  localStorage.setItem("sai_print_size", sz);
  if (btn && btn.parentElement) {
    btn.parentElement.querySelectorAll(".choice-chip").forEach(b => b.className = "choice-chip");
    btn.className = "choice-chip sel-blue";
  }
  applyPrintPageStyle(sz);
  renderPrintSheet();
}
function renderPrintSheet() {
  if (!CURRENT_PRINT_DOC) return;
  const { kind, doc } = CURRENT_PRINT_DOC;
  const isQuo = kind === "quotation";
  const docNo = isQuo ? doc.quotation_no : doc.invoice_no;
  const docDate = isQuo ? doc.quotation_date : doc.invoice_date;
  const gstVal = Number(doc.gst || 0);
  const isGst = !isQuo ? (gstVal > 0.001 && !String(doc.bill_type||"").toLowerCase().includes("non")) : (gstVal > 0.001);
  // CRITICAL PRINT RULE: NEVER mention "Non-GST" anywhere! Clean title "INVOICE" when GST = 0
  const title = isQuo ? "QUOTATION" : (isGst ? "GST INVOICE" : "INVOICE");
  const logoSrc = COMPANY.logo_base64 ? ("data:image/png;base64," + COMPANY.logo_base64) : "/assets/logo.png";
  const tok = encodeURIComponent(getAuthToken());
  const upiImgUrl = `/api/upi-qr.png?amount=${encodeURIComponent(doc.total||0)}&doc_no=${encodeURIComponent(docNo)}&token=${tok}`;
  const hasUpi = !!COMPANY.upi_enabled && (!!COMPANY.upi_qr_base64 || !!COMPANY.upi_id);
  const isThermal = ["80MM","58MM","50MM"].includes(PRINT_SIZE);

  const items = doc.items || [];
  if (isThermal) {
    const itemLines = items.map(it => `
      <div style="margin:5px 0;">
        <div style="font-weight:700;">${esc(it.description)}</div>
        <div style="display:flex;justify-content:space-between;">
          <span>${it.qty} x ${Number(it.rate).toFixed(2)}</span>
          <strong>${Number(it.amount != null ? it.amount : it.qty*it.rate).toFixed(2)}</strong>
        </div>
      </div>`).join("");
    const taxLines = isGst ? (String(doc.tax_mode||"").includes("CGST")
      ? `<div style="display:flex;justify-content:space-between;"><span>CGST</span><span>${(gstVal/2).toFixed(2)}</span></div>
         <div style="display:flex;justify-content:space-between;"><span>SGST</span><span>${(gstVal/2).toFixed(2)}</span></div>`
      : `<div style="display:flex;justify-content:space-between;"><span>IGST</span><span>${gstVal.toFixed(2)}</span></div>`) : "";
    const discLine = Number(doc.discount_amount||0) > 0 ? `<div style="display:flex;justify-content:space-between;"><span>Discount :</span><span>-${Number(doc.discount_amount).toFixed(2)}</span></div>` : "";
    const upiThermal = hasUpi ? `<div style="border-top:1px dashed #000;margin-top:8px;padding-top:8px;text-align:center;">
      <div style="font-weight:800;margin-bottom:4px;">Scan &amp; Pay via UPI</div>
      <img src="${upiImgUrl}" style="width:128px;height:128px;image-rendering:pixelated;">
      ${COMPANY.upi_id ? `<div style="font-size:10px;margin-top:3px;">UPI: ${esc(COMPANY.upi_id)}</div>` : ""}
    </div>` : "";

    document.getElementById("print-sheet-host").innerHTML = `<div class="print-sheet sz-${PRINT_SIZE}">
      <div style="text-align:center;">
        <img src="${logoSrc}" style="max-height:46px;max-width:120px;object-fit:contain;margin-bottom:4px;">
        <div style="font-weight:800;font-size:15px;">${esc(COMPANY.business_name)}</div>
        <div style="font-size:10px;">${esc(COMPANY.address)}</div>
        <div style="font-size:10px;">Tel: ${esc(COMPANY.phone)}${COMPANY.email?' | '+esc(COMPANY.email):''}</div>
        ${COMPANY.gstin ? `<div style="font-size:10px;">GSTIN: ${esc(COMPANY.gstin)}</div>` : ""}
        <div style="font-weight:800;font-size:13px;margin:6px 0;">${title}</div>
      </div>
      <div style="font-size:11px;margin-bottom:6px;">
        <div>No: <strong>${esc(docNo)}</strong> | Date: ${esc(docDate)}</div>
        <div>Bill To: ${esc(doc.customer)} ${doc.customer_phone?'('+esc(doc.customer_phone)+')':''}</div>
        ${doc.customer_gstin ? `<div>Cust GSTIN: ${esc(doc.customer_gstin)}</div>` : ""}
        ${(!isQuo && (doc.created_by_name || doc.created_by_username)) ? `<div>Billed by: ${esc(formatStaffDisplayName(doc.created_by_name, doc.created_by_username))}</div>` : ""}
      </div>
      <div style="border-top:1px dashed #000;border-bottom:1px dashed #000;padding:4px 0;font-weight:800;display:flex;justify-content:space-between;">
        <span>ITEM / QTY x PRICE</span><span>TOTAL</span>
      </div>
      ${itemLines}
      <div style="border-top:1px dashed #000;margin-top:6px;padding-top:6px;">
        <div style="display:flex;justify-content:space-between;"><span>Items : ${items.length}</span><span>Sub Total: ${Number(doc.subtotal||0).toFixed(2)}</span></div>
        ${discLine}
        ${taxLines}
        <div style="text-align:center;font-weight:800;font-size:16px;margin:8px 0;">Total : ${money(doc.total)}</div>
        ${!isQuo ? `<div style="text-align:center;font-size:11px;">Payment: ${esc(doc.payment_mode)}</div>` : ""}
      </div>
      ${upiThermal}
      <div style="border-top:1px dashed #000;margin-top:8px;padding-top:6px;text-align:center;font-size:11px;">Thank You! Visit Again</div>
    </div>`;
    return;
  }

  // A4 / A5 SHEET
  const rowsHtml = items.map((it, idx) => `<tr>
    <td>${idx + 1}</td>
    <td>${esc(it.description)}${it.hsn ? `<br><small style="color:#64748B;">HSN: ${esc(it.hsn)}</small>` : ""}</td>
    <td class="num">${it.qty}</td>
    <td class="num">${money(it.rate)}</td>
    <td class="num">${money(it.amount != null ? it.amount : it.qty * it.rate)}</td>
  </tr>`).join("");
  const taxRows = isGst ? (String(doc.tax_mode||"").includes("CGST")
    ? `<tr><td colspan="4" class="num">CGST</td><td class="num">${money(gstVal/2)}</td></tr>
       <tr><td colspan="4" class="num">SGST</td><td class="num">${money(gstVal/2)}</td></tr>`
    : `<tr><td colspan="4" class="num">IGST</td><td class="num">${money(gstVal)}</td></tr>`) : "";
  const discRow = Number(doc.discount_amount||0) > 0
    ? `<tr><td colspan="4" class="num">Discount</td><td class="num">- ${money(doc.discount_amount)}</td></tr>` : "";
  const upiHtml = hasUpi ? `<div class="upi-box">
    <img src="${upiImgUrl}" alt="UPI QR">
    <div style="font-size:12px;">
      <div style="font-weight:800;color:var(--blue);font-size:13px;">Scan &amp; Pay via UPI</div>
      ${COMPANY.upi_id ? `<div>UPI ID: <strong>${esc(COMPANY.upi_id)}</strong></div>` : ""}
      <div>Payee: ${esc(COMPANY.upi_name || COMPANY.business_name)}</div>
    </div>
  </div>` : "";
  const bankHtml = COMPANY.bank_details_enabled && COMPANY.bank_name ? `<div style="font-size:11px;color:#475569;margin-top:8px;">
    <strong>Bank Details:</strong> ${esc(COMPANY.bank_name)} | A/C: ${esc(COMPANY.account_number)} | IFSC: ${esc(COMPANY.ifsc_code)} ${COMPANY.branch?'| '+esc(COMPANY.branch):''}
  </div>` : "";

  document.getElementById("print-sheet-host").innerHTML = `<div class="print-sheet sz-${PRINT_SIZE}">
    <div class="inv-hdr">
      <div style="display:flex;gap:12px;align-items:flex-start;">
        <img src="${logoSrc}" style="width:58px;height:58px;object-fit:contain;">
        <div>
          <div style="font-size:20px;font-weight:800;color:var(--blue);">${esc(COMPANY.business_name)}</div>
          <div style="font-size:11px;color:#475569;max-width:360px;">${esc(COMPANY.address)}</div>
          <div style="font-size:11px;color:#475569;">Phone: ${esc(COMPANY.phone)} ${COMPANY.email?'| '+esc(COMPANY.email):''} ${COMPANY.gstin?'| GSTIN: '+esc(COMPANY.gstin):''}</div>
        </div>
      </div>
      <div style="text-align:right;">
        <div style="font-size:18px;font-weight:800;color:var(--blue);">${title}</div>
        <div style="font-size:12px;"><strong>${isQuo?'Quotation':'Invoice'}:</strong> ${esc(docNo)}</div>
        <div style="font-size:12px;"><strong>Date:</strong> ${esc(docDate)}</div>
        ${(!isQuo && (doc.created_by_name || doc.created_by_username)) ? `<div style="font-size:12px;"><strong>Billed by:</strong> ${esc(formatStaffDisplayName(doc.created_by_name, doc.created_by_username))}</div>` : ""}
        ${isQuo && doc.validity_date ? `<div style="font-size:12px;"><strong>Valid Till:</strong> ${esc(doc.validity_date)}</div>` : ""}
      </div>
    </div>
    <hr class="inv-brown-rule">
    <div style="font-size:12px;margin-bottom:10px;">
      <strong style="color:var(--blue);">Bill To:</strong><br>
      <strong>${esc(doc.customer)}</strong><br>
      ${doc.customer_address ? esc(doc.customer_address) + "<br>" : ""}
      ${doc.customer_phone ? "Phone: " + esc(doc.customer_phone) + "<br>" : ""}
      ${doc.customer_gstin ? "GSTIN: " + esc(doc.customer_gstin) : ""}
    </div>
    <table class="inv-tbl">
      <thead><tr><th style="width:48px;">SL NO</th><th>Description</th><th class="num" style="width:65px;">Qty</th><th class="num" style="width:95px;">Rate</th><th class="num" style="width:105px;">Amount</th></tr></thead>
      <tbody>
        ${rowsHtml}
        <tr><td colspan="4" class="num">Subtotal</td><td class="num">${money(doc.subtotal)}</td></tr>
        ${discRow}
        ${taxRows}
        <tr><td colspan="4" class="num" style="border-top:2px solid var(--bill-brown);font-weight:800;color:var(--blue);font-size:14px;">GRAND TOTAL</td>
            <td class="num" style="border-top:2px solid var(--bill-brown);font-weight:800;color:var(--blue);font-size:14px;">${money(doc.total)}</td></tr>
      </tbody>
    </table>
    <div style="font-size:12px;font-weight:700;margin-top:8px;">Amount in Words: <span style="font-weight:600;">${esc(amountWords(doc.total))}</span></div>
    ${!isQuo ? `<div style="font-size:12px;font-weight:700;margin-top:4px;">Payment Mode: <span style="font-weight:600;">${esc(doc.payment_mode)}</span></div>` : ""}
    ${upiHtml}
    ${bankHtml}
    <div style="text-align:center;font-size:12px;color:#475569;margin:18px 0 22px;">Thank you for your business!</div>
    <div style="display:flex;justify-content:space-between;font-size:12px;padding-top:16px;">
      <div>Customer Signature<br><br>______________________</div>
      <div style="text-align:right;"><strong>For ${esc(COMPANY.business_name)}</strong><br><br>Authorised Signature</div>
    </div>
  </div>`;
}
function formatDocShareText(d) {
  const no = d.invoice_no || d.quotation_no || "BILL";
  const lines = (d.items || []).map((it, idx) =>
    `${idx + 1}. ${it.description} (${it.qty} x ${Number(it.rate||0).toFixed(2)}) = ${money(it.amount != null ? it.amount : it.qty * it.rate)}`
  );
  const gstVal = Number(d.gst || 0);
  const upiTxt = (COMPANY.upi_enabled && COMPANY.upi_id) ? `\nPay via UPI: ${COMPANY.upi_id} (${COMPANY.upi_name || COMPANY.business_name})` : "";
  const cleanStaff = formatStaffDisplayName(d.created_by_name, d.created_by_username);
  const billedLine = cleanStaff ? `\nBilled by: ${cleanStaff}` : "";
  return `*${COMPANY.business_name || 'SAI INFOTECH'}*\nDoc: ${no} | Date: ${d.invoice_date || d.quotation_date}${billedLine}\nCustomer: ${d.customer}${d.customer_phone ? ' (' + d.customer_phone + ')' : ''}\n\n${lines.join("\n")}\n\nSubtotal: ${money(d.subtotal)}${Number(d.discount_amount||0)>0 ? '\nDiscount: -' + money(d.discount_amount) : ''}${gstVal > 0 ? '\nGST: ' + money(gstVal) : ''}\n*Grand Total: ${money(d.total)}*${upiTxt}\nThank you for your business!`;
}
function shareCurrentDoc() {
  if (!CURRENT_PRINT_DOC) return;
  const d = CURRENT_PRINT_DOC.doc;
  const no = d.invoice_no || d.quotation_no;
  const txt = formatDocShareText(d);
  if (navigator.share) navigator.share({ title: no, text: txt }).catch(()=>{});
  else { navigator.clipboard?.writeText(txt); toast("Summary copied to clipboard!"); }
}
function shareWhatsAppDoc() {
  if (!CURRENT_PRINT_DOC) return;
  const d = CURRENT_PRINT_DOC.doc;
  const txt = formatDocShareText(d);
  let digits = String(d.customer_phone || "").replace(/\D/g, "");
  if (digits.length === 10) digits = "91" + digits;
  const url = (digits.length >= 11 ? `https://wa.me/${digits}?text=` : "https://wa.me/?text=") + encodeURIComponent(txt);
  window.open(url, "_blank", "noopener");
}
function downloadPdfCurrentDoc() {
  if (!CURRENT_PRINT_DOC) return;
  const d = CURRENT_PRINT_DOC.doc;
  const no = d.invoice_no || d.quotation_no || "Invoice";
  const prevTitle = document.title;
  applyPrintPageStyle(PRINT_SIZE);
  document.title = `${no} - ${d.customer || 'Bill'}`;
  toast("Select 'Save as PDF' in the print dialog (" + PRINT_SIZE + ")");
  setTimeout(() => {
    window.print();
    setTimeout(() => { document.title = prevTitle; }, 600);
  }, 120);
}

// --- PRODUCTS & INVENTORY ---
async function loadProductsCache() {
  const d = await api("/api/products");
  ALL_PRODUCTS = d.products || [];
}
async function loadProducts() {
  try {
    await loadProductsCache();
    renderProductsList();
  } catch (e) { toast(e.message); }
}
function toggleLowOnly() {
  PROD_LOW_ONLY = !PROD_LOW_ONLY;
  document.getElementById("low-only-chip").className = "choice-chip " + (PROD_LOW_ONLY ? "sel-orange" : "");
  renderProductsList();
}
function renderProductsList() {
  document.getElementById("low-only-chip").className = "choice-chip " + (PROD_LOW_ONLY ? "sel-orange" : "");
  const cats = ["All", ...new Set(ALL_PRODUCTS.map(p => p.category || "General"))];
  document.getElementById("prod-cat-chips").innerHTML = cats.map(c =>
    `<button class="choice-chip ${PROD_CAT_FILTER===c?'sel-blue':''}" onclick='PROD_CAT_FILTER=${JSON.stringify(c)};renderProductsList()'>${esc(c)}</button>`
  ).join("");
  const q = (document.getElementById("prod-search").value || "").toLowerCase();
  const list = ALL_PRODUCTS.filter(p => {
    if (PROD_CAT_FILTER !== "All" && (p.category || "General") !== PROD_CAT_FILTER) return false;
    if (PROD_LOW_ONLY && Number(p.stock_qty || 0) > Number(p.reorder_level || 5)) return false;
    return !q || String(p.name).toLowerCase().includes(q) || String(p.barcode||"").toLowerCase().includes(q) || String(p.hsn_code||"").toLowerCase().includes(q);
  });
  const wrap = document.getElementById("products-list-wrap");
  if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No matching products.</div>"; return; }
  wrap.innerHTML = list.map(p => {
    const low = Number(p.stock_qty || 0) <= Number(p.reorder_level || 5);
    return `<div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">${esc(p.name)} <span class="status-pill" style="background:var(--blue-container);color:var(--soft-fg);">${esc(p.category||'General')}</span></div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px;">Rate: <strong>${money(p.last_rate)}</strong> • GST: ${p.gst_rate||18}% ${p.barcode?'• Barcode: '+esc(p.barcode):''} ${p.hsn_code?'• HSN: '+esc(p.hsn_code):''}</div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        <span style="font-weight:800;color:${low?'var(--red)':'var(--green)'};">${p.stock_qty} ${esc(p.unit||'pcs')}</span>
        <button class="btn btn-soft btn-sm" onclick='printProductLabel(${JSON.stringify(p)})'>🏷 Label</button>
        <button class="btn btn-soft btn-sm" onclick='openStockModal(${JSON.stringify(p)})'>Manage Stock</button>
        <button class="btn btn-outline btn-sm" onclick='openProductModal(${JSON.stringify(p)})'>Edit</button>
        <button class="btn btn-red-soft btn-sm" onclick='deleteProduct(${JSON.stringify(p.name)})'>🗑</button>
      </div>
    </div>`;
  }).join("");
}
function printProductLabel(p) {
  const codeText = String(p.barcode || p.name || "");
  const tok = encodeURIComponent(getAuthToken());
  const qrUrl = `/api/qr.png?text=${encodeURIComponent(codeText)}&token=${tok}`;
  document.getElementById("picker-body").innerHTML = `
    <div class="no-print" style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <h3 class="section-title" style="margin:0;">🏷 Product Barcode / QR Label</h3>
      <div style="display:flex;gap:8px;">
        <button class="btn btn-orange btn-sm" onclick="window.print()">🖨 Print Label</button>
        <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
      </div>
    </div>
    <div style="display:flex;justify-content:center;padding:10px;background:#EFF3F8;border-radius:12px;">
      <div class="print-sheet sz-58MM" style="text-align:center;border:1px dashed #64748B;">
        <div style="font-size:10px;font-weight:800;color:#1A365D;">${esc(COMPANY.business_name||'SAI INFOTECH')}</div>
        <div style="font-size:13px;font-weight:800;margin:4px 0;">${esc(p.name)}</div>
        <img src="${qrUrl}" alt="QR" style="width:112px;height:112px;image-rendering:pixelated;margin:4px auto;display:block;">
        <div style="font-size:11px;font-family:monospace;">${esc(codeText)}</div>
        <div style="font-size:15px;font-weight:800;margin-top:4px;">MRP / Rate: ${money(p.last_rate)}</div>
      </div>
    </div>
  `;
  openModal("picker-modal");
}
function openProductModal(p = null) {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">${p ? 'Edit Product' : 'Add Product'}</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="field-wrap"><label class="field-lbl">Product Name *</label>
      <input id="pm-name" value="${esc(p?.name||'')}" oninput="document.getElementById('pm-fix').textContent='Auto-corrected: '+autocorrectJs(this.value)">
      <div id="pm-fix" style="font-size:11px;color:var(--green);font-weight:700;margin-top:4px;"></div>
    </div>
    <div class="grid-3">
      <div class="field-wrap"><label class="field-lbl">Selling Rate (₹)</label><input id="pm-rate" type="number" step="any" value="${p?.last_rate??0}"></div>
      <div class="field-wrap"><label class="field-lbl">Purchase Price (₹)</label><input id="pm-cost" type="number" step="any" value="${p?.purchase_price??0}"></div>
      <div class="field-wrap"><label class="field-lbl">GST %</label><input id="pm-gst" type="number" value="${p?.gst_rate??18}"></div>
    </div>
    <div class="grid-3">
      <div class="field-wrap"><label class="field-lbl">Category</label><input id="pm-cat" value="${esc(p?.category||'General')}"></div>
      <div class="field-wrap"><label class="field-lbl">Unit</label><input id="pm-unit" value="${esc(p?.unit||'pcs')}"></div>
      <div class="field-wrap"><label class="field-lbl">HSN Code</label><input id="pm-hsn" value="${esc(p?.hsn_code||'')}"></div>
    </div>
    <div class="grid-3">
      <div class="field-wrap"><label class="field-lbl">Barcode</label><input id="pm-bar" value="${esc(p?.barcode||'')}"></div>
      <div class="field-wrap"><label class="field-lbl">Stock Qty</label><input id="pm-stk" type="number" step="any" value="${p?.stock_qty??0}"></div>
      <div class="field-wrap"><label class="field-lbl">Low Stock Alert</label><input id="pm-low" type="number" step="any" value="${p?.reorder_level??5}"></div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick="saveProductModal(${p?.id||'null'})">Save Product</button>
  `;
  openModal("picker-modal");
}
async function saveProductModal(pid) {
  const name = autocorrectJs(document.getElementById("pm-name").value);
  if (!name) { toast("Enter product name"); return; }
  try {
    await api("/api/products", { method: "POST", body: JSON.stringify({
      id: pid, name,
      last_rate: parseFloat(document.getElementById("pm-rate").value)||0,
      purchase_price: parseFloat(document.getElementById("pm-cost").value)||0,
      gst_rate: parseFloat(document.getElementById("pm-gst").value)||18,
      category: autocorrectJs(document.getElementById("pm-cat").value) || "General",
      unit: document.getElementById("pm-unit").value.trim() || "pcs",
      hsn_code: document.getElementById("pm-hsn").value.trim(),
      barcode: document.getElementById("pm-bar").value.trim(),
      stock_qty: parseFloat(document.getElementById("pm-stk").value)||0,
      low_stock_threshold: parseFloat(document.getElementById("pm-low").value)||5
    })});
    closeModal("picker-modal");
    toast("✓ Product saved");
    loadProducts();
  } catch (e) { toast(e.message); }
}
function openStockModal(p) {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Manage Stock: ${esc(p.name)}</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div style="margin-bottom:10px;font-size:13px;">Current Stock: <strong>${p.stock_qty} ${esc(p.unit||'pcs')}</strong></div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">Action</label>
        <select id="sm-mode"><option value="ADD">+ Add Stock</option><option value="DEDUCT">- Deduct Stock</option><option value="SET_EXACT">= Set Exact</option></select>
      </div>
      <div class="field-wrap"><label class="field-lbl">Quantity</label><input id="sm-qty" type="number" step="any" value="0"></div>
      <div class="field-wrap"><label class="field-lbl">Reorder Level</label><input id="sm-reord" type="number" step="any" value="${p.reorder_level??5}"></div>
      <div class="field-wrap"><label class="field-lbl">Unit Cost (₹)</label><input id="sm-cost" type="number" step="any" value="${p.unit_cost??0}"></div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick='saveStockModal(${JSON.stringify(p.name)}, ${JSON.stringify(p.unit||"pcs")})'>Update Stock</button>
  `;
  openModal("picker-modal");
}
async function saveStockModal(pname, unit) {
  try {
    await api("/api/inventory", { method: "POST", body: JSON.stringify({
      product_name: pname, unit,
      mode: document.getElementById("sm-mode").value,
      stock_qty: parseFloat(document.getElementById("sm-qty").value)||0,
      reorder_level: parseFloat(document.getElementById("sm-reord").value)||5,
      unit_cost: parseFloat(document.getElementById("sm-cost").value)||0
    })});
    closeModal("picker-modal");
    toast("✓ Stock updated");
    loadProducts();
  } catch (e) { toast(e.message); }
}
async function deleteProduct(name) {
  if (!confirm("Delete product " + name + " across all synced devices?")) return;
  try {
    await api("/api/products/" + encodeURIComponent(name), { method: "DELETE" });
    toast("Product deleted");
    loadProducts();
  } catch (e) { toast(e.message); }
}
function saveCartStorage() {
  try { localStorage.setItem("sai_active_cart_v1", JSON.stringify(CART_ITEMS)); } catch (e) {}
  refreshCartBadges();
}
function getSharedCartDiscountAmt(sub) {
  if (CART_DISC_TYPE === "pct") return Math.round((sub * Math.min(100, Math.max(0, Number(CART_DISC_VAL || 0))) / 100) * 100) / 100;
  return Math.max(0, Number(CART_DISC_VAL || 0));
}
function getCartTotals() {
  const totalQty = Number(CART_ITEMS.reduce((s, it) => s + Number(it.qty || 0), 0).toFixed(3));
  const subtotal = CART_ITEMS.reduce((s, it) => s + Math.max(0, Number(it.qty || 0) * Number(it.rate || 0) - computeItemDiscountAmt(it)), 0);
  const discAmt = getSharedCartDiscountAmt(subtotal);
  const taxable = Math.max(0, subtotal - discAmt);
  let tax = 0;
  if (CART_IS_GST) {
    tax = CART_ITEMS.reduce((s, it) => s + Math.max(0, Number(it.qty || 0) * Number(it.rate || 0) - computeItemDiscountAmt(it)) * (Number(it.gst_rate || 0) / 100), 0);
    if (subtotal > 0 && discAmt > 0) tax *= (taxable / subtotal);
  }
  return { count: CART_ITEMS.length, totalQty, subtotal, discAmt, tax, total: taxable + tax };
}
function refreshCartBadges() {
  const { count, total } = getCartTotals();
  ["rail-cart-btn", "home-bottom-cart-btn", "bills-cart-btn", "df-cart-open-btn"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = `🛒 Cart (${count})`;
  });
  const vc = document.getElementById("scan-view-cart-btn");
  if (vc) vc.textContent = `🛒 View Cart (${count})`;
  const bp = document.getElementById("bc-cart-pill");
  if (bp) bp.textContent = `Cart: ${count} item${count === 1 ? "" : "s"}`;
  const fp = document.getElementById("floating-cart-pill");
  if (fp) {
    fp.style.display = count > 0 ? "inline-flex" : "none";
    fp.textContent = `🛒 View Cart (${count} • ${money(total)})`;
  }
}
function extractScanCandidates(rawCode) {
  const s = String(rawCode || "").trim();
  if (!s) return [];
  const out = [s];
  if (s.startsWith("{") && s.endsWith("}")) {
    try {
      const obj = JSON.parse(s);
      if (obj && typeof obj === "object") {
        ["barcode", "code", "sku", "id", "product_id", "name", "product_name"].forEach(k => {
          const v = String(obj[k] || "").trim();
          if (v && !out.includes(v)) out.push(v);
        });
      }
    } catch (e) {}
  }
  if (s.includes("=")) {
    const rx = /(?:barcode|code|sku|id|name)=([^&\s]+)/gi;
    let m;
    while ((m = rx.exec(s)) !== null) {
      if (m[1] && !out.includes(m[1])) out.push(decodeURIComponent(m[1]));
    }
  }
  const mp = s.match(/^(?:prod|product|sku|bc)[:/#-]\s*(.+)$/i);
  if (mp && mp[1].trim() && !out.includes(mp[1].trim())) out.push(mp[1].trim());
  return out;
}
function findLocalProductByCode(rawCode) {
  const cands = extractScanCandidates(rawCode);
  if (!cands.length) return null;
  for (const cand of cands) {
    const cl = cand.toLowerCase();
    const m = ALL_PRODUCTS.find(p => String(p.barcode || "").trim().toLowerCase() === cl);
    if (m) return m;
  }
  for (const cand of cands) {
    if (/^\d+$/.test(cand)) {
      const m = ALL_PRODUCTS.find(p => String(p.id) === cand);
      if (m) return m;
    }
  }
  for (const cand of cands) {
    const cl = cand.toLowerCase();
    const m = ALL_PRODUCTS.find(p => String(p.name || "").trim().toLowerCase() === cl);
    if (m) return m;
  }
  const ql = cands[0].toLowerCase();
  const fixed = autocorrectJs(cands[0]).toLowerCase();
  const byFix = ALL_PRODUCTS.find(p => String(p.name || "").trim().toLowerCase() === fixed);
  if (byFix) return byFix;
  const fuzzy = findBestInventoryMatchJs(cands[0], ALL_PRODUCTS.map(p => p.name));
  if (fuzzy) {
    const mf = ALL_PRODUCTS.find(p => p.name === fuzzy);
    if (mf) return mf;
  }
  const subs = ALL_PRODUCTS.filter(p => String(p.name || "").toLowerCase().includes(ql) || String(p.barcode || "").toLowerCase().includes(ql));
  return subs.length === 1 ? subs[0] : null;
}
function addProductToCart(p, qtyDelta = 1) {
  const pname = String(p.name || p.product_name || p.description || "").trim();
  if (!pname) return { ok: false, warn: true, msg: "Invalid product", item: null };
  const barcode = String(p.barcode || "").trim();
  const stockQty = Number(p.stock_qty ?? 0);
  const rate = Number(p.last_rate ?? p.rate ?? 0);
  const gstRate = Number(p.gst_rate ?? 18);
  const hsn = String(p.hsn_code || p.hsn || "").trim();
  const unit = String(p.unit || "pcs").trim() || "pcs";

  let existing = barcode ? CART_ITEMS.find(it => it.barcode && it.barcode.toLowerCase() === barcode.toLowerCase()) : null;
  if (!existing) existing = CART_ITEMS.find(it => it.product_name.toLowerCase() === pname.toLowerCase());

  let warn = "";
  if (existing) {
    let targetQty = Number((Number(existing.qty || 0) + Number(qtyDelta || 1)).toFixed(3));
    if (stockQty > 0 && targetQty > stockQty) {
      targetQty = stockQty;
      warn = `Stock limit reached for ${pname} (max ${stockQty} ${unit})`;
    }
    existing.qty = targetQty;
    existing.rate = rate;
    existing.gst_rate = gstRate;
    existing.stock_qty = stockQty;
    if (barcode) existing.barcode = barcode;
    if (hsn) existing.hsn = hsn;
    saveCartStorage();
    return {
      ok: true, warn: !!warn, item: existing,
      msg: warn || (`Updated ${pname} → Qty ${targetQty}` + (stockQty <= 0 ? " (0 in stock)" : ""))
    };
  }
  let targetQty = Math.max(0.01, Number(qtyDelta || 1));
  if (stockQty > 0 && targetQty > stockQty) {
    targetQty = stockQty;
    warn = `Stock limit reached for ${pname} (max ${stockQty} ${unit})`;
  }
  const row = {
    id: Date.now() + "_" + Math.random().toString(36).slice(2, 6),
    product_id: p.id || 0,
    product_name: pname,
    barcode, hsn, unit,
    qty: Number(targetQty.toFixed(3)),
    rate, discount: 0, discount_mode: "flat", discount_val: 0, gst_rate: gstRate, stock_qty: stockQty
  };
  CART_ITEMS.push(row);
  saveCartStorage();
  return {
    ok: true, warn: !!warn, item: row,
    msg: warn || (`Added ${pname} (Qty ${row.qty}) to Cart` + (stockQty <= 0 ? " • ⚠ 0 in stock" : ""))
  };
}
async function scanCodeToCart(rawCode, qtyDelta = 1) {
  const code = String(rawCode || "").trim();
  if (!code) return { ok: false, warn: true, msg: "Enter or scan a barcode / QR code.", item: null };
  let prod = findLocalProductByCode(code);
  if (!prod) {
    try {
      const res = await api("/api/products/lookup?code=" + encodeURIComponent(code));
      if (res.product) {
        prod = res.product;
        if (!ALL_PRODUCTS.some(x => x.name === prod.name)) ALL_PRODUCTS.push(prod);
      }
    } catch (e) {}
  }
  if (!prod) { playScanBeep(false); return { ok: false, warn: true, msg: `No product found for code: ${code}`, item: null }; }
  const out = addProductToCart(prod, qtyDelta);
  playScanBeep(!out.warn);
  return out;
}
function stopCameraScan() {
  if (_camTimer) { clearInterval(_camTimer); _camTimer = null; }
  if (_camStream) { _camStream.getTracks().forEach(t => t.stop()); _camStream = null; }
  if (_html5Qr) { try { _html5Qr.stop().then(() => _html5Qr.clear()).catch(() => {}); } catch (e) {} _html5Qr = null; }
  const wrap = document.getElementById("bc-cam-wrap");
  if (wrap) wrap.style.display = "none";
}
async function toggleCameraScan() {
  const wrap = document.getElementById("bc-cam-wrap");
  const vid = document.getElementById("bc-cam-video");
  if (_camStream || _html5Qr) { stopCameraScan(); return; }
  if (!navigator.mediaDevices?.getUserMedia) {
    toast("Camera requires HTTPS / browser permission — use USB/HID scanner input.");
    return;
  }
  if ("BarcodeDetector" in window) {
    try {
      _camStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      vid.style.display = "block";
      vid.srcObject = _camStream;
      wrap.style.display = "block";
      const detector = new BarcodeDetector({ formats: ["qr_code", "ean_13", "ean_8", "code_128", "code_39", "upc_a", "upc_e"] });
      let lastCode = "", lastTs = 0;
      _camTimer = setInterval(async () => {
        try {
          const codes = await detector.detect(vid);
          if (codes?.length) {
            const val = String(codes[0].rawValue || "").trim();
            const now = Date.now();
            if (val && (val !== lastCode || now - lastTs > 1800)) {
              lastCode = val; lastTs = now;
              document.getElementById("bc-inp").value = val;
              await findBarcode();
            }
          }
        } catch (e) {}
      }, 350);
      return;
    } catch (e) { stopCameraScan(); }
  }
  // Fallback: load html5-qrcode dynamically only if BarcodeDetector unavailable
  wrap.style.display = "block";
  vid.style.display = "none";
  if (!window.Html5Qrcode) {
    await new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js";
      s.onload = resolve; s.onerror = reject;
      document.head.appendChild(s);
    }).catch(() => {});
  }
  if (!window.Html5Qrcode) {
    toast("Camera QR library unavailable offline — use USB/HID scanner input.");
    stopCameraScan();
    return;
  }
  try {
    let readerHost = document.getElementById("bc-h5-reader");
    if (!readerHost) {
      readerHost = document.createElement("div");
      readerHost.id = "bc-h5-reader";
      wrap.appendChild(readerHost);
    }
    _html5Qr = new window.Html5Qrcode("bc-h5-reader");
    let lastCode = "", lastTs = 0;
    await _html5Qr.start({ facingMode: "environment" }, { fps: 10, qrbox: 220 }, async (decodedText) => {
      const val = String(decodedText || "").trim();
      const now = Date.now();
      if (val && (val !== lastCode || now - lastTs > 1800)) {
        lastCode = val; lastTs = now;
        document.getElementById("bc-inp").value = val;
        await findBarcode();
      }
    }, () => {});
  } catch (e) {
    toast("Camera unavailable: " + e.message);
    stopCameraScan();
  }
}
function openBarcodeLookup() {
  stopCameraScan();
  const { count } = getCartTotals();
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;">
      <div style="display:flex;align-items:center;gap:8px;">
        <h3 class="section-title" style="margin:0;">Scan Barcode / QR to Cart</h3>
        <span class="date-badge" id="bc-cart-pill">Cart: ${count} item${count===1?'':'s'}</span>
      </div>
      <button class="btn btn-soft btn-sm" onclick="stopCameraScan();closeModal('picker-modal')">Close</button>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <input id="bc-inp" style="flex:1;min-width:200px;" placeholder="Scan barcode / QR or type product name &amp; press Enter..." onkeydown="if(event.key==='Enter'){event.preventDefault();findBarcode();}">
      <button class="btn btn-orange" onclick="findBarcode()">Scan &amp; Add</button>
      <button class="btn btn-soft" onclick="toggleCameraScan()">📷 Camera</button>
    </div>
    <div id="bc-cam-wrap" style="display:none;margin-top:10px;border-radius:12px;overflow:hidden;border:1px solid var(--border);">
      <video id="bc-cam-video" autoplay playsinline style="width:100%;max-height:220px;object-fit:cover;background:#000;"></video>
    </div>
    <div id="bc-banner" style="margin-top:10px;padding:9px 12px;border-radius:10px;font-size:12.5px;font-weight:700;background:var(--card-alt);border:1px solid var(--border);color:var(--muted);">
      Ready to scan. Scanning the same barcode/QR twice increments Qty +1 automatically.
    </div>
    <div id="bc-res" style="margin-top:10px;"></div>
    <div style="display:flex;gap:8px;margin-top:14px;">
      <button class="btn btn-blue btn-lg" id="scan-view-cart-btn" style="flex:1;" onclick="stopCameraScan();closeModal('picker-modal');openCartModal()">🛒 View Cart (${count})</button>
      <button class="btn btn-outline btn-lg" onclick="stopCameraScan();closeModal('picker-modal')">Done</button>
    </div>
  `;
  openModal("picker-modal");
  setTimeout(() => document.getElementById("bc-inp")?.focus(), 80);
}
async function findBarcode() {
  const inp = document.getElementById("bc-inp");
  const raw = (inp?.value || "").trim();
  if (!raw) return;
  if (!ALL_PRODUCTS.length) {
    try { await loadProductsCache(); } catch (e) {}
  }
  const res = await scanCodeToCart(raw, 1);
  const banner = document.getElementById("bc-banner");
  const box = document.getElementById("bc-res");
  if (res.ok && res.item) {
    const it = res.item;
    if (banner) {
      banner.style.background = res.warn ? "var(--red-soft-bg)" : "var(--green-soft-bg)";
      banner.style.color = res.warn ? "var(--red)" : "var(--green-soft-fg)";
      banner.style.borderColor = res.warn ? "var(--red)" : "var(--green)";
      banner.textContent = (res.warn ? "⚠ " : "✓ ") + res.msg;
    }
    if (box) {
      const lineTot = Math.max(0, it.qty * it.rate - (it.discount || 0));
      box.innerHTML = `<div class="list-row" style="margin:0;">
        <div>
          <div style="font-weight:800;color:var(--heading);">${esc(it.product_name)} ${it.barcode?`<span style="font-size:11px;color:var(--muted);">(${esc(it.barcode)})</span>`:""}</div>
          <div style="font-size:12px;color:var(--muted);margin-top:2px;">Cart Qty: <strong style="color:var(--heading);">${it.qty} ${esc(it.unit)}</strong> • Rate: ${money(it.rate)} • Line Total: <strong>${money(lineTot)}</strong> • Stock: ${it.stock_qty}</div>
        </div>
        <button class="btn btn-soft btn-sm" onclick='scanCodeToCart(${JSON.stringify(it.barcode||it.product_name)},1).then(()=>{ const b=document.getElementById("bc-inp"); if(b){b.value=${JSON.stringify(it.barcode||it.product_name)};findBarcode();} })'>+1</button>
      </div>`;
    }
    toast((res.warn ? "⚠ " : "✓ ") + res.msg);
    if (inp) { inp.value = ""; inp.focus(); }
  } else {
    if (banner) {
      banner.style.background = "var(--red-soft-bg)";
      banner.style.color = "var(--red)";
      banner.style.borderColor = "var(--red)";
      banner.textContent = "✕ " + res.msg;
    }
    if (box) box.innerHTML = "<div style='color:var(--red);font-size:12px;font-weight:700;'>No matching product or barcode found.</div>";
    if (inp) { inp.select(); inp.focus(); }
  }
}
function openCartModal() {
  stopCameraScan();
  renderCartModal();
  openModal("picker-modal");
}
function updateSharedCartQty(id, newQty) {
  const idx = CART_ITEMS.findIndex(x => x.id === id);
  if (idx < 0) return;
  const it = CART_ITEMS[idx];
  const q = Number(newQty || 0);
  if (q <= 0) {
    CART_ITEMS.splice(idx, 1);
  } else {
    let finalQ = q;
    if (it.stock_qty > 0 && finalQ > it.stock_qty) {
      finalQ = it.stock_qty;
      toast(`⚠ Max available stock for ${it.product_name} is ${it.stock_qty}`);
    }
    it.qty = Number(finalQ.toFixed(3));
  }
  saveCartStorage();
  renderCartModal();
}
function removeSharedCartItem(id) {
  CART_ITEMS = CART_ITEMS.filter(x => x.id !== id);
  saveCartStorage();
  renderCartModal();
}
function clearSharedCart() {
  if (!CART_ITEMS.length) return;
  if (!confirm("Remove all items from the shopping cart?")) return;
  CART_ITEMS = [];
  saveCartStorage();
  renderCartModal();
}
function updateSharedCartField(id, key, val) {
  const it = CART_ITEMS.find(x => x.id === id);
  if (!it) return;
  if (key === "discount_mode") it.discount_mode = val === "pct" ? "pct" : "flat";
  else {
    const num = Math.max(0, parseFloat(val) || 0);
    if (key === "discount_val") it.discount_val = num;
    else it[key] = num;
  }
  it.discount = computeItemDiscountAmt(it);
  saveCartStorage();
  renderCartModal();
}
function recalcCartChangeReturn() {
  const { total } = getCartTotals();
  const tend = parseFloat(document.getElementById("cart-tendered")?.value || "0") || 0;
  const chEl = document.getElementById("cart-change-lbl");
  if (!chEl) return;
  const ch = tend > 0 ? Math.max(0, tend - total) : 0;
  chEl.textContent = "Change Due: " + money(ch);
}
function onCartPhoneInput() {
  const digits = (document.getElementById("cart-cust-phone")?.value || "").replace(/\D/g, "");
  const box = document.getElementById("cart-cust-suggest");
  if (!box) return;
  if (digits.length < 3) { box.innerHTML = ""; return; }
  const matches = ALL_CUSTOMERS.filter(c => String(c.phone || "").replace(/\D/g, "").includes(digits)).slice(0, 4);
  box.innerHTML = matches.map(c => `<button type="button" class="suggest-item" onclick='document.getElementById("cart-cust-phone").value=${JSON.stringify(c.phone||"")};document.getElementById("cart-cust-name").value=${JSON.stringify(c.name||"")};document.getElementById("cart-cust-suggest").innerHTML="";'>
    <span>✓ ${esc(c.name)}</span><span>${esc(c.phone)}</span>
  </button>`).join("");
  if (digits.length >= 7) {
    const exact = ALL_CUSTOMERS.find(c => String(c.phone || "").replace(/\D/g, "").endsWith(digits.slice(-10)));
    if (exact && !document.getElementById("cart-cust-name").value.trim()) {
      document.getElementById("cart-cust-name").value = exact.name || "";
      box.innerHTML = "";
    }
  }
}
function renderCartModal() {
  const { count, totalQty, subtotal, discAmt, tax, total } = getCartTotals();
  const rowsHtml = CART_ITEMS.length ? CART_ITEMS.map(it => {
    it.discount = computeItemDiscountAmt(it);
    const lineTot = Math.max(0, Number(it.qty || 0) * Number(it.rate || 0) - Number(it.discount || 0));
    const dMode = it.discount_mode || "flat";
    const dVal = it.discount_val !== undefined ? it.discount_val : (it.discount || 0);
    return `<div class="item-card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
        <div style="flex:1;min-width:160px;">
          <div style="font-weight:800;color:var(--heading);">${esc(it.product_name)}</div>
          <div style="font-size:11.5px;color:var(--muted);">${it.barcode?'Code: '+esc(it.barcode)+' • ':''}${CART_IS_GST ? ('GST ' + it.gst_rate + '% • ') : ''}Stock: ${it.stock_qty} ${esc(it.unit||'pcs')}</div>
        </div>
        <strong style="font-size:14px;color:var(--heading);">${money(lineTot)}</strong>
        <button type="button" class="btn btn-red-soft btn-sm" onclick='removeSharedCartItem(${JSON.stringify(it.id)})'>🗑</button>
      </div>
      <div style="display:flex;gap:8px;align-items:end;flex-wrap:wrap;">
        <div class="stepper">
          <button type="button" onclick='updateSharedCartQty(${JSON.stringify(it.id)}, ${Number(it.qty)-1})'>−</button>
          <input type="number" step="any" value="${it.qty}" onchange='updateSharedCartQty(${JSON.stringify(it.id)}, this.value)'>
          <button type="button" onclick='updateSharedCartQty(${JSON.stringify(it.id)}, ${Number(it.qty)+1})'>+</button>
        </div>
        <div style="width:88px;">
          <label class="field-lbl">Rate (₹)</label>
          <input type="number" step="any" value="${it.rate}" onchange='updateSharedCartField(${JSON.stringify(it.id)}, "rate", this.value)'>
        </div>
        <div style="width:124px;">
          <label class="field-lbl">Item Disc</label>
          <div style="display:flex;gap:4px;">
            <select style="width:48px;padding:7px 4px;font-size:12px;" onchange='updateSharedCartField(${JSON.stringify(it.id)}, "discount_mode", this.value)'>
              <option value="flat" ${dMode==='flat'?'selected':''}>₹</option>
              <option value="pct" ${dMode==='pct'?'selected':''}>%</option>
            </select>
            <input type="number" step="any" value="${dVal}" onchange='updateSharedCartField(${JSON.stringify(it.id)}, "discount_val", this.value)'>
          </div>
        </div>
      </div>
    </div>`;
  }).join("") : "<div class='card' style='text-align:center;color:var(--muted);'>Cart is empty. Scan a barcode/QR code or add items to build a cart.</div>";

  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap;">
      <div style="display:flex;align-items:center;gap:8px;">
        <h3 class="section-title" style="margin:0;">🛒 Shopping Cart</h3>
        <span class="date-badge">${count} item${count===1?'':'s'} • ${totalQty} qty</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <button type="button" class="choice-chip ${CART_IS_GST?'sel-blue':''}" onclick="CART_IS_GST=!CART_IS_GST;renderCartModal()">${CART_IS_GST?'GST Mode':'Non-GST'}</button>
        ${CART_ITEMS.length ? `<button class="btn btn-red-soft btn-sm" onclick="clearSharedCart()">Clear Cart</button>` : ""}
        <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
      </div>
    </div>
    <div style="max-height:250px;overflow-y:auto;">${rowsHtml}</div>
    ${CART_ITEMS.length ? `
    <div class="sub-panel" style="margin-top:10px;">
      <div class="grid-2">
        <div class="field-wrap" style="margin-bottom:6px;"><label class="field-lbl">Customer Phone (auto-fill)</label><input id="cart-cust-phone" placeholder="Mobile number" oninput="onCartPhoneInput()"></div>
        <div class="field-wrap" style="margin-bottom:6px;"><label class="field-lbl">Customer Name (or Walk-in)</label><input id="cart-cust-name" placeholder="Walk-in Customer" onblur="this.value=autocorrectJs(this.value)"></div>
      </div>
      <div id="cart-cust-suggest" class="suggest-list" style="margin-bottom:6px;"></div>
      <div class="grid-2" style="align-items:end;">
        <div>
          <label class="field-lbl">Payment Mode</label>
          <div class="chip-row" id="cart-pay-chips" style="margin:0;">
            ${["Cash","UPI","Card","Credit"].map(pm => `<button type="button" class="choice-chip ${CART_PAY_MODE===pm?'sel-orange':''}" onclick="CART_PAY_MODE='${pm}';renderCartModal()">${pm}</button>`).join("")}
          </div>
        </div>
        <div>
          <label class="field-lbl">Bill Discount</label>
          <div style="display:flex;gap:4px;">
            <select id="cart-disc-type" style="width:58px;padding:7px 4px;font-size:12px;" onchange="CART_DISC_TYPE=this.value;renderCartModal()">
              <option value="flat" ${CART_DISC_TYPE==='flat'?'selected':''}>₹</option>
              <option value="pct" ${CART_DISC_TYPE==='pct'?'selected':''}>%</option>
            </select>
            <input id="cart-disc-val" type="number" step="any" value="${CART_DISC_VAL}" onchange="CART_DISC_VAL=parseFloat(this.value)||0;renderCartModal()">
          </div>
        </div>
      </div>
      ${CART_PAY_MODE==='Cash' ? `<div style="display:flex;gap:10px;align-items:center;margin-top:8px;">
        <input id="cart-tendered" type="number" step="any" placeholder="Cash Tendered (₹)" oninput="recalcCartChangeReturn()" style="flex:1;">
        <strong id="cart-change-lbl" style="color:var(--green);font-size:13px;white-space:nowrap;">Change Due: ₹ 0.00</strong>
      </div>` : ""}
    </div>` : ""}
    <div class="sub-panel" style="margin-top:8px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <div style="font-size:12px;color:var(--muted);">Subtotal: <strong>${money(subtotal)}</strong>${discAmt>0?' • Disc: -'+money(discAmt):''}${CART_IS_GST?' • GST: '+money(tax):''}</div>
      <div style="font-size:18px;font-weight:800;color:var(--green);">Total: ${money(total)}</div>
    </div>
    <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
      <button class="btn btn-outline" onclick="closeModal('picker-modal')">Continue</button>
      <button class="btn btn-soft" ${CART_ITEMS.length?'':'disabled'} onclick="checkoutCartToBill()">Open in Bill Editor</button>
      <button class="btn btn-orange" style="flex:1;" ${CART_ITEMS.length?'':'disabled'} onclick="instantCheckoutCart()">⚡ Instant Checkout &amp; Print</button>
    </div>
  `;
}
async function instantCheckoutCart() {
  if (!CART_ITEMS.length) return;
  const cphone = (document.getElementById("cart-cust-phone")?.value || "").trim();
  const digits = cphone.replace(/\D/g, "");
  const matchedCust = digits.length >= 7 ? ALL_CUSTOMERS.find(c => String(c.phone_key || c.phone || "").replace(/\D/g, "").endsWith(digits.slice(-10))) : null;
  const cname = autocorrectJs(document.getElementById("cart-cust-name")?.value || matchedCust?.name || "") || "Walk-in Customer";
  const { subtotal, discAmt, total } = getCartTotals();
  let invNo = "";
  try {
    const nxt = await api("/api/invoices/next-number");
    invNo = nxt.invoice_no || "";
  } catch (e) {
    invNo = "INV-" + Date.now().toString().slice(-6);
  }
  const items = CART_ITEMS.map(it => {
    const dAmt = computeItemDiscountAmt(it);
    return {
      description: autocorrectJs(it.product_name),
      hsn: it.hsn || "",
      qty: Number(it.qty || 1),
      rate: Number(it.rate || 0),
      discount: dAmt,
      gst_rate: CART_IS_GST ? Number(it.gst_rate ?? 18) : 0,
      amount: Math.round(Math.max(0, Number(it.qty || 1) * Number(it.rate || 0) - dAmt) * 100) / 100
    };
  });
  const body = {
    invoice_no: invNo,
    invoice_date: todayDMY(),
    customer: cname,
    customer_phone: cphone,
    customer_address: autocorrectJs(matchedCust?.address || ""),
    customer_gstin: String(matchedCust?.gstin || "").toUpperCase(),
    bill_type: CART_IS_GST ? "GST Invoice" : "Non-GST Bill",
    tax_mode: CART_IS_GST ? "Intra-state (CGST + SGST)" : "Non-GST",
    tax_rate: CART_IS_GST ? (COMPANY.default_gst_rate || 18) : 0,
    discount_amount: discAmt,
    payment_mode: CART_PAY_MODE,
    paid_amount: CART_PAY_MODE === "Credit" ? 0 : Math.round(total * 100) / 100,
    notes: "",
    items
  };
  try {
    const res = await api("/api/invoices", { method: "POST", body: JSON.stringify(body) });
    CART_ITEMS = []; CART_DISC_VAL = 0;
    saveCartStorage();
    closeModal("picker-modal");
    toast("✓ Checked out " + res.invoice.invoice_no);
    loadDashboard();
    if (CURRENT_SEC === "bills") loadDocs();
    showPrintModal("invoice", res.invoice);
  } catch (e) {
    if (!navigator.onLine || /failed to fetch|network|timeout/i.test(String(e.message))) {
      enqueueOfflineOp("/api/invoices", "POST", body);
      CART_ITEMS = []; CART_DISC_VAL = 0;
      saveCartStorage();
      closeModal("picker-modal");
      toast("⚠ Offline — Checkout queued for Neon sync");
      showPrintModal("invoice", Object.assign({ subtotal, gst: 0, total, status: "QUEUED" }, body));
    } else {
      toast(e.message);
    }
  }
}
async function checkoutCartToBill() {
  if (!CART_ITEMS.length) return;
  const cname = autocorrectJs(document.getElementById("cart-cust-name")?.value || "");
  const cphone = (document.getElementById("cart-cust-phone")?.value || "").trim();
  const itemsToTransfer = CART_ITEMS.map(it => ({
    description: it.product_name,
    hsn: it.hsn || "",
    qty: Number(it.qty || 1),
    rate: Number(it.rate || 0),
    discount: computeItemDiscountAmt(it),
    discount_mode: it.discount_mode || "flat",
    discount_val: it.discount_val !== undefined ? it.discount_val : (it.discount || 0),
    gst_rate: Number(it.gst_rate ?? 18),
    base_gst_rate: Number(it.gst_rate ?? 18),
    stock_qty: Number(it.stock_qty ?? 0)
  }));
  closeModal("picker-modal");
  const alreadyInBill = CURRENT_SEC === "bills" && document.getElementById("doc-create-view")?.style.display === "block" && DOC_MODE === "invoice";
  if (!alreadyInBill) await openDocForm("invoice");
  if (cphone) {
    document.getElementById("df-phone").value = cphone;
    const digits = cphone.replace(/\D/g, "");
    const matchedCust = digits.length >= 7 ? ALL_CUSTOMERS.find(c => String(c.phone_key || c.phone || "").replace(/\D/g, "").endsWith(digits.slice(-10))) : null;
    if (matchedCust) applyCustomerToForm(matchedCust, true);
  }
  if (cname) document.getElementById("df-name").value = cname;
  setDocBillType(CART_IS_GST);
  if (CART_DISC_VAL > 0) {
    const dt = document.getElementById("df-disc-type");
    if (dt) dt.value = CART_DISC_TYPE;
    document.getElementById("df-disc-amt").value = String(CART_DISC_VAL);
  }
  itemsToTransfer.forEach(it => addOrIncrementCartItem(it));
  CART_ITEMS = []; CART_DISC_VAL = 0;
  saveCartStorage();
  toast(`✓ Transferred ${itemsToTransfer.length} cart item(s) to Bill`);
}
function openPurchaseModal() {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Record Supplier Purchase</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">Supplier Name *</label><input id="pur-sup"></div>
      <div class="field-wrap"><label class="field-lbl">Product Name (auto-creates if new) *</label><input id="pur-prod"></div>
      <div class="field-wrap"><label class="field-lbl">Quantity *</label><input id="pur-qty" type="number" step="any" value="1"></div>
      <div class="field-wrap"><label class="field-lbl">Unit Cost (₹)</label><input id="pur-cost" type="number" step="any" value="0"></div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick="savePurchase()">Save Purchase &amp; Add Stock</button>
  `;
  openModal("picker-modal");
}
async function savePurchase() {
  try {
    await api("/api/purchases", { method: "POST", body: JSON.stringify({
      supplier_name: document.getElementById("pur-sup").value.trim(),
      product_name: document.getElementById("pur-prod").value.trim(),
      quantity: parseFloat(document.getElementById("pur-qty").value)||0,
      unit_cost: parseFloat(document.getElementById("pur-cost").value)||0
    })});
    closeModal("picker-modal");
    toast("✓ Purchase recorded & stock added");
    loadProducts();
  } catch (e) { toast(e.message); }
}

// --- PARTIES (CUSTOMERS & SUPPLIERS) ---
function switchPartiesSub(sub) {
  PARTIES_SUB = sub;
  document.getElementById("chip-sub-cust").classList.toggle("active", sub === "customers");
  document.getElementById("chip-sub-sup").classList.toggle("active", sub === "suppliers");
  document.getElementById("new-party-lbl").textContent = sub === "suppliers" ? "Supplier" : "Customer";
  loadParties();
}
async function loadCustomersCache() {
  const d = await api("/api/customers");
  ALL_CUSTOMERS = d.customers || [];
}
async function loadParties() {
  try {
    if (PARTIES_SUB === "customers") {
      await loadCustomersCache();
      const due = await api("/api/outstanding");
      window._DUE_MAP = {};
      (due.outstanding || []).forEach(o => {
        const k = o.customer_phone || o.customer;
        window._DUE_MAP[k] = (window._DUE_MAP[k] || 0) + Number(o.balance || 0);
      });
    } else {
      const d = await api("/api/suppliers");
      ALL_SUPPLIERS = d.suppliers || [];
    }
    renderPartiesList();
  } catch (e) { toast(e.message); }
}
function renderPartiesList() {
  const q = (document.getElementById("party-search").value || "").toLowerCase();
  const wrap = document.getElementById("parties-list-wrap");
  if (PARTIES_SUB === "customers") {
    const list = ALL_CUSTOMERS.filter(c => !q || String(c.name).toLowerCase().includes(q) || String(c.phone).includes(q) || String(c.gstin||"").toLowerCase().includes(q));
    if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No customers found.</div>"; return; }
    wrap.innerHTML = list.map(c => {
      const due = (window._DUE_MAP || {})[c.phone] || (window._DUE_MAP || {})[c.name] || 0;
      return `<div class="list-row">
        <div>
          <div style="font-weight:800;color:var(--heading);">${esc(c.name)}</div>
          <div style="font-size:12px;color:var(--muted);">${esc(c.phone)} ${c.address?'• '+esc(c.address):''} ${c.gstin?'• GST: '+esc(c.gstin):''}</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          ${due>0 ? `<span style="color:var(--red);font-weight:800;">Due ${money(due)}</span>` : ""}
          <button class="btn btn-soft btn-sm" onclick='openDocForm("invoice").then(()=>applyCustomerToForm(${JSON.stringify(c)}))'>Bill</button>
          <button class="btn btn-red-soft btn-sm" onclick='deleteParty("customer", ${JSON.stringify(c.phone_key)})'>🗑</button>
        </div>
      </div>`;
    }).join("");
  } else {
    const list = ALL_SUPPLIERS.filter(s => !q || String(s.name).toLowerCase().includes(q) || String(s.phone||"").includes(q));
    if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No suppliers found.</div>"; return; }
    wrap.innerHTML = list.map(s => `<div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">${esc(s.name)}</div>
        <div style="font-size:12px;color:var(--muted);">${esc(s.phone||'')} ${s.gstin?'• GST: '+esc(s.gstin):''}</div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;">
        <span style="font-weight:800;color:${s.balance>0?'var(--red)':'var(--green)'};">Payable: ${money(s.balance||0)}</span>
        ${s.balance>0 ? `<button class="btn btn-soft btn-sm" onclick='paySupplier(${JSON.stringify(s.name)}, ${s.balance})'>Pay</button>` : ""}
        <button class="btn btn-red-soft btn-sm" onclick='deleteParty("supplier", ${JSON.stringify(s.name)})'>🗑</button>
      </div>
    </div>`).join("");
  }
}
function openPartyModal() {
  const isSup = PARTIES_SUB === "suppliers";
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Add / Update ${isSup?'Supplier':'Customer'}</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">Name *</label><input id="pt-name"></div>
      <div class="field-wrap"><label class="field-lbl">Phone ${isSup?'':'*'}</label><input id="pt-phone" type="tel"></div>
      <div class="field-wrap"><label class="field-lbl">GSTIN</label><input id="pt-gstin"></div>
      <div class="field-wrap"><label class="field-lbl">Address</label><input id="pt-addr"></div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick="savePartyModal(${isSup})">Save ${isSup?'Supplier':'Customer'}</button>
  `;
  openModal("picker-modal");
}
async function savePartyModal(isSup) {
  try {
    await api(isSup ? "/api/suppliers" : "/api/customers", { method: "POST", body: JSON.stringify({
      name: document.getElementById("pt-name").value.trim(),
      phone: document.getElementById("pt-phone").value.trim(),
      gstin: document.getElementById("pt-gstin").value.trim(),
      address: document.getElementById("pt-addr").value.trim()
    })});
    closeModal("picker-modal");
    toast("✓ Saved");
    loadParties();
  } catch (e) { toast(e.message); }
}
async function paySupplier(name, bal) {
  const amt = prompt(`Pay supplier ${name} (Payable ${money(bal)}):`, String(bal));
  if (!amt || Number(amt) <= 0) return;
  try {
    await api("/api/supplier-payments", { method: "POST", body: JSON.stringify({ supplier_name: name, amount: Number(amt), payment_mode: "Cash" }) });
    toast("✓ Supplier payment recorded");
    loadParties();
  } catch (e) { toast(e.message); }
}
async function deleteParty(kind, key) {
  if (!confirm("Delete this " + kind + " across all synced devices?")) return;
  try {
    await api((kind === "supplier" ? "/api/suppliers/" : "/api/customers/") + encodeURIComponent(key), { method: "DELETE" });
    toast("Deleted");
    loadParties();
  } catch (e) { toast(e.message); }
}

// --- EXPENSES ---
async function loadExpenses() {
  try {
    const d = await api("/api/expenses");
    ALL_EXPENSES = d.expenses || [];
    renderExpensesList();
  } catch (e) { toast(e.message); }
}
function renderExpensesList() {
  const q = (document.getElementById("exp-search").value || "").toLowerCase();
  const list = ALL_EXPENSES.filter(e => !q || String(e.category).toLowerCase().includes(q) || String(e.description||"").toLowerCase().includes(q));
  const wrap = document.getElementById("expenses-list-wrap");
  if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No expenses recorded yet.</div>"; return; }
  wrap.innerHTML = list.map(e => `<div class="list-row">
    <div>
      <div style="font-weight:800;color:var(--heading);">${esc(e.category)} <span style="font-size:11px;color:var(--muted);font-weight:600;">• ${esc(e.expense_date)} • ${esc(e.payment_mode)}</span></div>
      <div style="font-size:12px;color:var(--muted);">${esc(e.description||'')}</div>
    </div>
    <div style="display:flex;align-items:center;gap:10px;">
      <strong style="color:var(--red);">${money(e.amount)}</strong>
      <button class="btn btn-red-soft btn-sm" onclick="deleteExpense(${e.id})">🗑</button>
    </div>
  </div>`).join("");
}
function openExpenseModal() {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Add Expense</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">Category *</label><input id="exm-cat" placeholder="Rent, Electricity, Salary, Travel..."></div>
      <div class="field-wrap"><label class="field-lbl">Amount (₹) *</label><input id="exm-amt" type="number" step="any"></div>
      <div class="field-wrap"><label class="field-lbl">Payment Mode</label><select id="exm-mode"><option>Cash</option><option>UPI</option><option>Bank Transfer</option><option>Card</option></select></div>
      <div class="field-wrap"><label class="field-lbl">Date (DD-MM-YYYY)</label><input id="exm-date" value="${todayDMY()}"></div>
    </div>
    <div class="field-wrap"><label class="field-lbl">Description / Notes</label><input id="exm-desc"></div>
    <button class="btn btn-orange btn-lg btn-block" onclick="saveExpenseModal()">Save Expense</button>
  `;
  openModal("picker-modal");
}
async function saveExpenseModal() {
  try {
    await api("/api/expenses", { method: "POST", body: JSON.stringify({
      category: document.getElementById("exm-cat").value.trim() || "General",
      amount: parseFloat(document.getElementById("exm-amt").value) || 0,
      payment_mode: document.getElementById("exm-mode").value,
      expense_date: document.getElementById("exm-date").value.trim(),
      description: document.getElementById("exm-desc").value.trim()
    })});
    closeModal("picker-modal");
    toast("✓ Expense added");
    loadExpenses();
  } catch (e) { toast(e.message); }
}
async function deleteExpense(id) {
  if (!confirm("Delete this expense?")) return;
  try {
    await api("/api/expenses/" + id, { method: "DELETE" });
    toast("Expense deleted");
    loadExpenses();
  } catch (e) { toast(e.message); }
}

// --- SETTINGS & UPI QR UPLOAD ---
let TEMP_UPI_QR_B64 = null;
let TEMP_LOGO_B64 = null;

async function loadSettings() {
  try {
    const d = await api("/api/settings");
    COMPANY = d.settings || COMPANY;
    TEMP_UPI_QR_B64 = COMPANY.upi_qr_base64 || "";
    TEMP_LOGO_B64 = COMPANY.logo_base64 || "";
    applyBranding();
    document.getElementById("set-biz-name").value = COMPANY.business_name || "";
    document.getElementById("set-gstin").value = COMPANY.gstin || "";
    document.getElementById("set-phone").value = COMPANY.phone || "";
    document.getElementById("set-email").value = COMPANY.email || "";
    document.getElementById("set-addr").value = COMPANY.address || "";
    document.getElementById("set-inv-pre").value = COMPANY.invoice_prefix || "INV-2026-";
    document.getElementById("set-qtn-pre").value = COMPANY.quotation_prefix || "QTN-2026-";
    document.getElementById("set-def-gst").value = COMPANY.default_gst_rate ?? 18;
    document.getElementById("set-terms").value = COMPANY.terms_and_conditions || "";
    document.getElementById("set-bank-en").checked = !!COMPANY.bank_details_enabled;
    document.getElementById("set-bank-name").value = COMPANY.bank_name || "";
    document.getElementById("set-acc-no").value = COMPANY.account_number || "";
    document.getElementById("set-ifsc").value = COMPANY.ifsc_code || "";
    document.getElementById("set-branch").value = COMPANY.branch || "";
    document.getElementById("set-upi-en").checked = !!COMPANY.upi_enabled;
    document.getElementById("set-upi-id").value = COMPANY.upi_id || "";
    document.getElementById("set-upi-name").value = COMPANY.upi_name || COMPANY.business_name || "SAI INFOTECH";
    document.getElementById("set-db-badge").textContent = "Cloud Database: " + String(d.database || "postgres").toUpperCase() + " (Connected)";
    refreshUpiPreview();
  } catch (e) { toast(e.message); }
}

function resizeImgToBase64(file, maxDim, cb) {
  const reader = new FileReader();
  reader.onload = ev => {
    const img = new Image();
    img.onload = () => {
      const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
      const c = document.createElement("canvas");
      c.width = Math.round(img.width * scale);
      c.height = Math.round(img.height * scale);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      const dataUrl = c.toDataURL("image/png");
      cb(dataUrl.split(",")[1]);
    };
    img.src = ev.target.result;
  };
  reader.readAsDataURL(file);
}
function uploadUpiQrFile(inp) {
  if (!inp.files?.[0]) return;
  resizeImgToBase64(inp.files[0], 512, b64 => {
    TEMP_UPI_QR_B64 = b64;
    document.getElementById("set-upi-en").checked = true;
    refreshUpiPreview();
    toast("UPI QR ready — click Save Settings to sync!");
  });
}
function removeUpiQr() {
  TEMP_UPI_QR_B64 = "";
  refreshUpiPreview();
}
function uploadLogoFile(inp) {
  if (!inp.files?.[0]) return;
  resizeImgToBase64(inp.files[0], 512, b64 => {
    TEMP_LOGO_B64 = b64;
    document.getElementById("set-logo-prev").src = "data:image/png;base64," + b64;
    toast("Logo ready — click Save Settings!");
  });
}
function removeCustomLogo() {
  TEMP_LOGO_B64 = "";
  document.getElementById("set-logo-prev").src = "/assets/logo.png";
}
function refreshUpiPreview() {
  const prev = document.getElementById("set-upi-prev");
  const none = document.getElementById("set-upi-none");
  if (TEMP_UPI_QR_B64) {
    prev.src = "data:image/png;base64," + TEMP_UPI_QR_B64;
    prev.style.display = "block";
    none.style.display = "none";
  } else if (document.getElementById("set-upi-id").value.trim()) {
    const uid = encodeURIComponent(document.getElementById("set-upi-id").value.trim());
    const unm = encodeURIComponent(document.getElementById("set-upi-name").value.trim() || COMPANY.business_name || "SAI INFOTECH");
    prev.src = `/api/upi-qr.png?amount=0&upi_id=${uid}&upi_name=${unm}&token=${encodeURIComponent(getAuthToken())}&_t=${Date.now()}`;
    prev.style.display = "block";
    none.style.display = "none";
  } else {
    prev.style.display = "none";
    none.style.display = "block";
  }
}
async function saveSettings() {
  try {
    const body = {
      business_name: document.getElementById("set-biz-name").value.trim(),
      gstin: document.getElementById("set-gstin").value.trim(),
      phone: document.getElementById("set-phone").value.trim(),
      email: document.getElementById("set-email").value.trim(),
      address: document.getElementById("set-addr").value.trim(),
      invoice_prefix: document.getElementById("set-inv-pre").value.trim(),
      quotation_prefix: document.getElementById("set-qtn-pre").value.trim(),
      default_gst_rate: parseFloat(document.getElementById("set-def-gst").value)||18,
      terms_and_conditions: document.getElementById("set-terms").value.trim(),
      bank_details_enabled: document.getElementById("set-bank-en").checked,
      bank_name: document.getElementById("set-bank-name").value.trim(),
      account_number: document.getElementById("set-acc-no").value.trim(),
      ifsc_code: document.getElementById("set-ifsc").value.trim(),
      branch: document.getElementById("set-branch").value.trim(),
      upi_enabled: document.getElementById("set-upi-en").checked,
      upi_id: document.getElementById("set-upi-id").value.trim(),
      upi_name: document.getElementById("set-upi-name").value.trim(),
      upi_qr_base64: TEMP_UPI_QR_B64 ?? "",
      logo_base64: TEMP_LOGO_B64 ?? ""
    };
    const res = await api("/api/settings", { method: "POST", body: JSON.stringify(body) });
    COMPANY = res.settings;
    applyBranding();
    toast("✓ Settings saved & synced!");
  } catch (e) { toast(e.message); }
}
async function downloadBackupZip() {
  const tok = getAuthToken();
  const res = await fetch("/api/backup", { headers: { "Authorization": "Bearer " + tok } });
  if (!res.ok) { toast("Backup failed"); return; }
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "sai_infotech_backup_" + todayDMY() + ".zip";
  a.click();
}

// --- USER MANAGEMENT ---
// --- USER MANAGEMENT (ADMIN ONLY) & SELF PASSWORD ---
function renderStaffBillingTable(rows) {
  if (!rows || !rows.length) return "<div style='color:var(--muted);font-size:12.5px;'>No staff billing activity recorded yet.</div>";
  return `<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;font-size:13px;">
    <thead><tr style="border-bottom:1.5px solid var(--border);text-align:left;color:var(--muted);font-size:11.5px;">
      <th style="padding:8px 6px;">Staff Member</th>
      <th style="padding:8px 6px;text-align:right;">Bills Generated</th>
      <th style="padding:8px 6px;text-align:right;">Total Sales</th>
      <th style="padding:8px 6px;text-align:right;">Latest Invoice Date</th>
    </tr></thead>
    <tbody>
      ${rows.map(r => {
        const cleanName = formatStaffDisplayName(r.full_name, r.username);
        return `<tr style="border-bottom:1px solid var(--border);">
          <td style="padding:9px 6px;font-weight:700;color:var(--heading);">${esc(cleanName)} <span class="status-pill st-${esc(String(r.role||'staff').toUpperCase())}">${esc(String(r.role||'staff').toUpperCase())}</span></td>
          <td style="padding:9px 6px;text-align:right;font-weight:800;color:var(--blue);">${Number(r.total_bills || 0)}</td>
          <td style="padding:9px 6px;text-align:right;font-weight:700;">${money(r.total_amount || 0)}</td>
          <td style="padding:9px 6px;text-align:right;color:var(--muted);">${esc(r.latest_invoice_date || "—")}</td>
        </tr>`;
      }).join("")}
    </tbody>
  </table></div>`;
}
async function loadUsers() {
  if (CURRENT_USER.role !== "admin") return;
  try {
    const d = await api("/api/users");
    ALL_USERS = d.users || [];
    CAN_MANAGE_USERS = !!d.can_manage;
    PENDING_USERS_COUNT = Number(d.pending_count || ALL_USERS.filter(u => u.status === "pending").length);
    if (Array.isArray(d.staff_billing)) STAFF_BILLING_SUMMARY = d.staff_billing;
    if (d.current_user) {
      CURRENT_USER = { username: d.current_user, role: String(d.current_role || "staff").toLowerCase(), full_name: CURRENT_USER.full_name || "" };
    }
    refreshUserBadges();
    renderUsersList();
    const sbw = document.getElementById("staff-billing-wrap");
    if (sbw) sbw.innerHTML = renderStaffBillingTable(STAFF_BILLING_SUMMARY);
  } catch (e) { toast(e.message); }
}
function setUserRoleFilter(role) {
  USER_ROLE_FILTER = role;
  document.querySelectorAll("#user-role-chips .choice-chip").forEach(b => {
    b.className = "choice-chip " + (b.getAttribute("data-ur") === role ? "sel-blue" : "");
  });
  renderUsersList();
}
function renderUsersList() {
  const pendingList = ALL_USERS.filter(u => (u.status || "approved") === "pending");
  const activeCnt = ALL_USERS.filter(u => (u.status || "approved") === "approved" && u.is_active).length;
  const pendCnt = pendingList.length;
  const adminCnt = ALL_USERS.filter(u => (u.role || "staff") === "admin").length;
  const staffCnt = ALL_USERS.length - adminCnt;
  PENDING_USERS_COUNT = pendCnt;
  document.getElementById("u-kpi-total").textContent = String(ALL_USERS.length);
  document.getElementById("u-kpi-active").textContent = String(activeCnt);
  const pkEl = document.getElementById("u-kpi-pending");
  if (pkEl) pkEl.textContent = String(pendCnt);
  document.getElementById("u-kpi-staff").textContent = `${staffCnt} / ${adminCnt}`;
  refreshUserBadges();

  const pBan = document.getElementById("pending-users-banner");
  const pWrap = document.getElementById("pending-users-wrap");
  if (pBan && pWrap) {
    if (pendCnt > 0) {
      pBan.style.display = "block";
      document.getElementById("pending-users-title").textContent = `⏳ ${pendCnt} Pending Staff Approval Request${pendCnt > 1 ? "s" : ""}`;
      pWrap.innerHTML = pendingList.map(u => `<div class="list-row" style="margin-bottom:6px;background:var(--card);">
        <div>
          <div style="font-weight:800;color:var(--heading);">${esc(u.full_name || u.username)} <span style="font-size:12px;color:var(--muted);">@${esc(u.username)}</span></div>
          <div style="font-size:11.5px;color:var(--muted);">Requested: ${esc(String(u.created_at || "").slice(0, 16))}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-green-soft btn-sm" onclick="approveUser(${u.id})">✓ Approve</button>
          <button class="btn btn-red-soft btn-sm" onclick="rejectUser(${u.id})">✕ Reject</button>
        </div>
      </div>`).join("");
    } else {
      pBan.style.display = "none";
      pWrap.innerHTML = "";
    }
  }

  const q = (document.getElementById("user-search")?.value || "").toLowerCase();
  const list = ALL_USERS.filter(u => {
    const ust = (u.status || (u.is_active ? "approved" : "pending")).toLowerCase();
    if (USER_ROLE_FILTER === "pending" && ust !== "pending") return false;
    else if (USER_ROLE_FILTER === "approved" && ust !== "approved") return false;
    else if ((USER_ROLE_FILTER === "admin" || USER_ROLE_FILTER === "staff") && u.role !== USER_ROLE_FILTER) return false;
    return !q || u.username.toLowerCase().includes(q) || (u.full_name || "").toLowerCase().includes(q) || u.role.toLowerCase().includes(q) || ust.includes(q);
  });
  const wrap = document.getElementById("users-list-wrap");
  if (!list.length) { wrap.innerHTML = "<div class='card' style='color:var(--muted);'>No matching users found.</div>"; return; }

  const curLow = (CURRENT_USER.username || "").toLowerCase().replace(/\s+/g, "");
  wrap.innerHTML = list.map(u => {
    const uLow = String(u.username || "").toLowerCase().replace(/\s+/g, "");
    const isPrimary = uLow === "saiinfotech";
    const isSelf = uLow === curLow;
    const ust = (u.status || (u.is_active ? "approved" : "pending")).toLowerCase();
    const initials = (u.full_name || u.username || "U").trim().slice(0, 2).toUpperCase();
    const roleUpper = (u.role || "staff").toUpperCase();
    const statusPillClass = ust === "approved" ? "st-ACTIVE" : (ust === "pending" ? "st-PENDING" : "st-CANCELLED");
    const avBg = ust === "approved" ? (u.role === "admin" ? "var(--blue-container)" : "var(--orange-container)") : "var(--red-soft-bg)";
    const avFg = ust === "approved" ? (u.role === "admin" ? "var(--soft-fg)" : "var(--qa-or-fg)") : "var(--red)";
    const lastSeen = u.last_login_at ? ("Last login: " + u.last_login_at.replace("T", " ")) : (u.created_at ? ("Created: " + String(u.created_at).slice(0, 10)) : "");
    return `<div class="list-row">
      <div style="display:flex;align-items:center;gap:12px;">
        <div class="user-avatar" style="background:${avBg};color:${avFg};">${esc(initials)}</div>
        <div>
          <div style="font-weight:800;color:var(--heading);display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <span>${esc(u.full_name || u.username)}</span>
            <span style="font-size:12px;color:var(--muted);font-weight:600;">@${esc(u.username)}</span>
            <span class="status-pill st-${esc(roleUpper)}">${esc(roleUpper)}</span>
            <span class="status-pill ${statusPillClass}">${esc(ust.toUpperCase())}</span>
            ${isPrimary ? '<span class="status-pill st-ADMIN">PRIMARY</span>' : ''}
            ${isSelf ? '<span class="status-pill st-ACTIVE">YOU</span>' : ''}
          </div>
          <div style="font-size:12px;color:var(--muted);margin-top:3px;">${esc(lastSeen || 'Shared Web & Desktop EXE login account')}</div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        ${CAN_MANAGE_USERS && ust !== "approved" ? `<button class="btn btn-green-soft btn-sm" onclick="approveUser(${u.id})">✓ Approve</button>` : ""}
        ${CAN_MANAGE_USERS && ust === "pending" ? `<button class="btn btn-red-soft btn-sm" onclick="rejectUser(${u.id})">✕ Reject</button>` : ""}
        ${CAN_MANAGE_USERS ? `<button class="btn btn-soft btn-sm" onclick='openUserModal(${JSON.stringify(u)})'>Edit</button>` : ""}
        ${CAN_MANAGE_USERS ? `<button class="btn btn-outline btn-sm" onclick='openResetPasswordModal(${JSON.stringify(u)})'>🔑 Reset Password</button>` : ""}
        ${(CAN_MANAGE_USERS && !isPrimary && !isSelf) ? `<button class="btn btn-red-soft btn-sm" onclick='deleteUser(${u.id}, ${JSON.stringify(u.username)})'>🗑</button>` : ""}
      </div>
    </div>`;
  }).join("");
}
async function approveUser(uid) {
  try {
    await api(`/api/users/${uid}/approve`, { method: "POST" });
    toast("✓ User approved");
    await loadUsers();
  } catch (e) { toast(e.message); }
}
async function rejectUser(uid) {
  try {
    await api(`/api/users/${uid}/reject`, { method: "POST" });
    toast("User rejected");
    await loadUsers();
  } catch (e) { toast(e.message); }
}
let _umUserEdited = false;
function onUmNameInput(val) {
  if (_umUserEdited) return;
  const slug = String(val || "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  const uEl = document.getElementById("um-user");
  if (uEl && !uEl.disabled) uEl.value = slug ? ("sai_" + slug) : "";
}
function openUserModal(u = null) {
  if (!CAN_MANAGE_USERS) { toast("Admin privileges required."); return; }
  _umUserEdited = !!u;
  const isPrim = u && String(u.username || "").toLowerCase().replace(/\s+/g, "") === "saiinfotech";
  const curSt = (u ? (u.status || (u.is_active ? "approved" : "pending")) : "approved").toLowerCase();
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">${u ? 'Edit User' : 'Create Staff / User'}</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="grid-2">
      <div class="field-wrap"><label class="field-lbl">Full Name *</label><input id="um-name" value="${esc(u?.full_name||'')}" placeholder="e.g. Kiran" oninput="onUmNameInput(this.value)"></div>
      <div class="field-wrap"><label class="field-lbl">Username * (sai_&lt;name&gt;)</label><input id="um-user" value="${esc(u?.username||'')}" ${u?'disabled':''} placeholder="e.g. sai_kiran" oninput="_umUserEdited=true;this.value=this.value.toLowerCase().replace(/\s+/g,'')"></div>
      <div class="field-wrap"><label class="field-lbl">Role</label>
        <select id="um-role" ${isPrim ? 'disabled' : ''}>
          <option value="staff" ${(u?.role||'staff')==='staff'?'selected':''}>Staff (Billing &amp; Inventory)</option>
          <option value="admin" ${(u?.role||'staff')==='admin'?'selected':''}>Admin (Full Access + Users)</option>
        </select>
      </div>
      <div class="field-wrap"><label class="field-lbl">Account Status</label>
        <select id="um-status" ${isPrim ? 'disabled' : ''}>
          <option value="approved" ${curSt==='approved'?'selected':''}>Approved (Active Login)</option>
          <option value="pending" ${curSt==='pending'?'selected':''}>Pending Approval</option>
          <option value="rejected" ${curSt==='rejected'?'selected':''}>Rejected (Blocked)</option>
        </select>
      </div>
    </div>
    <div class="field-wrap"><label class="field-lbl">${u ? 'New Password (optional — leave blank to keep existing)' : 'Password * (min 6 chars, letter + number/symbol)'}</label>
      <div class="input-icon-box">
        <span class="ico-l">🔒</span>
        <input id="um-pass" type="password" placeholder="${u ? 'Leave blank to keep existing' : 'e.g. Staff@123'}">
        <button type="button" class="ico-r" onclick="toggleInputEye('um-pass')">👁</button>
      </div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick="saveUserModal(${u?.id||'null'})">${u ? 'Update User' : 'Create Approved User'}</button>
  `;
  openModal("picker-modal");
  setTimeout(() => document.getElementById(u ? "um-name" : "um-name")?.focus(), 60);
}
async function saveUserModal(uid) {
  try {
    const stVal = document.getElementById("um-status")?.value || "approved";
    const body = {
      username: (document.getElementById("um-user").value || "").trim().toLowerCase().replace(/\s+/g, ""),
      full_name: (document.getElementById("um-name").value || "").trim(),
      role: document.getElementById("um-role").value,
      password: (document.getElementById("um-pass").value || "").trim(),
      status: stVal,
      is_active: stVal === "approved"
    };
    if (!uid && !body.username) { toast("Username is required."); return; }
    if (!body.full_name) { toast("Full Name is required."); return; }
    if (body.password) {
      const pwErr = validatePasswordPolicyJs(body.password);
      if (pwErr) { toast(pwErr); return; }
    } else if (!uid) {
      toast("Password is required.");
      return;
    }
    if (uid) {
      await api("/api/users/" + uid, { method: "PUT", body: JSON.stringify(body) });
      toast("✓ User updated");
    } else {
      await api("/api/users", { method: "POST", body: JSON.stringify(body) });
      toast("✓ User created");
    }
    closeModal("picker-modal");
    await loadUsers();
  } catch (e) { toast(e.message); }
}
function openResetPasswordModal(u) {
  if (!CAN_MANAGE_USERS || (CURRENT_USER.role || "").toLowerCase() !== "admin") {
    toast("Admin privileges required.");
    return;
  }
  const disp = u.full_name || u.username || "";
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h3 class="section-title" style="margin:0;">Reset Password • ${esc(disp)} (@${esc(u.username)})</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div style="font-size:12px;color:var(--muted);margin-bottom:10px;">Password policy: at least 6 characters, no spaces, with at least one letter and one number or symbol.</div>
    <div class="field-wrap"><label class="field-lbl">New Password *</label>
      <div class="input-icon-box">
        <span class="ico-l">🔒</span>
        <input id="pw-new" type="password" placeholder="Enter new password">
        <button type="button" class="ico-r" onclick="toggleInputEye('pw-new')">👁</button>
      </div>
    </div>
    <div class="field-wrap"><label class="field-lbl">Confirm New Password *</label>
      <div class="input-icon-box">
        <span class="ico-l">🔒</span>
        <input id="pw-cnf" type="password" placeholder="Re-enter new password" onkeydown="if(event.key==='Enter')saveResetPasswordModal(${Number(u.id||0)}, ${JSON.stringify(u.username||"")})">
        <button type="button" class="ico-r" onclick="toggleInputEye('pw-cnf')">👁</button>
      </div>
    </div>
    <button class="btn btn-orange btn-lg btn-block" onclick='saveResetPasswordModal(${Number(u.id||0)}, ${JSON.stringify(u.username||"")})'>Reset Password</button>
  `;
  openModal("picker-modal");
  setTimeout(() => document.getElementById("pw-new")?.focus(), 60);
}
async function saveResetPasswordModal(uid, uname) {
  if (!CAN_MANAGE_USERS || (CURRENT_USER.role || "").toLowerCase() !== "admin") {
    toast("Admin privileges required.");
    return;
  }
  const n1 = (document.getElementById("pw-new").value || "").trim();
  const n2 = (document.getElementById("pw-cnf").value || "").trim();
  const pwErr = validatePasswordPolicyJs(n1);
  if (pwErr) { toast(pwErr); return; }
  if (n1 !== n2) { toast("Passwords do not match"); return; }
  try {
    await api("/api/users/reset-password", {
      method: "POST",
      body: JSON.stringify({
        user_id: uid || null,
        username: uname,
        new_password: n1
      })
    });
    closeModal("picker-modal");
    toast("✓ Password reset for @" + uname);
    await loadUsers();
  } catch (e) { toast(e.message); }
}
async function toggleUserActive(uid, active) {
  try {
    await api("/api/users/" + uid, { method: "PUT", body: JSON.stringify({ is_active: active, status: active ? "approved" : "pending" }) });
    toast(active ? "✓ User enabled" : "User disabled");
    await loadUsers();
  } catch (e) { toast(e.message); }
}
async function deleteUser(uid, uname) {
  if (!confirm(`Delete user '@${uname}'? They will no longer be able to sign in.`)) return;
  try {
    await api("/api/users/" + uid, { method: "DELETE" });
    toast("User deleted");
    await loadUsers();
  } catch (e) { toast(e.message); }
}

// --- APP UPDATES & DOWNLOADS HUB ---
const RELEASE_TAG_URL = "https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/tag/Downloads";
const RELEASE_API_URL = "https://api.github.com/repos/abhinasheaswar/sai-infotech-billing-server/releases/tags/Downloads";
function openDownloadsModal() {
  document.getElementById("picker-body").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <h3 class="section-title" style="margin:0;">🚀 SAI INFOTECH App Releases &amp; Downloads</h3>
      <button class="btn btn-soft btn-sm" onclick="closeModal('picker-modal')">Close</button>
    </div>
    <div class="sub-panel">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <div>
          <div style="font-weight:800;color:var(--heading);">🌐 Web Cloud Portal (Current)</div>
          <div style="font-size:12px;color:var(--muted);">Version 1.0.0 • Vercel + Neon PostgreSQL Sync</div>
        </div>
        <span class="status-pill st-ACTIVE">ACTIVE</span>
      </div>
    </div>
    <div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">💻 Windows Setup Installer (.exe)</div>
        <div style="font-size:12px;color:var(--muted);" id="dl-setup-meta">SAI_INFOTECH_Billing_Setup.exe • Desktop Installer</div>
      </div>
      <a id="dl-setup-link" class="btn btn-blue btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing_Setup.exe" target="_blank" rel="noopener">Download Setup</a>
    </div>
    <div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">⚡ Windows Standalone App (.exe)</div>
        <div style="font-size:12px;color:var(--muted);" id="dl-exe-meta">SAI_INFOTECH_Billing.exe • Portable Offline SQLite + Thermal Print</div>
      </div>
      <a id="dl-exe-link" class="btn btn-soft btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing.exe" target="_blank" rel="noopener">Download EXE</a>
    </div>
    <div class="list-row">
      <div>
        <div style="font-weight:800;color:var(--heading);">📱 Android Mobile App (.apk)</div>
        <div style="font-size:12px;color:var(--muted);" id="dl-apk-meta">SAI_INFOTECH_Billing.apk • Camera ML Kit + Bluetooth Print</div>
      </div>
      <a id="dl-apk-link" class="btn btn-orange btn-sm" style="text-decoration:none;" href="https://github.com/abhinasheaswar/sai-infotech-billing-server/releases/download/Downloads/SAI_INFOTECH_Billing.apk" target="_blank" rel="noopener">Download APK</a>
    </div>
    <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap;">
      <button class="btn btn-soft" style="flex:1;" onclick="checkGitHubReleases()">⟳ Refresh Release Assets</button>
      <a class="btn btn-outline" style="text-decoration:none;" href="${RELEASE_TAG_URL}" target="_blank" rel="noopener">Open Release Page</a>
    </div>
  `;
  openModal("picker-modal");
  checkGitHubReleases(false);
}
async function checkGitHubReleases(showToast = true) {
  try {
    const r = await fetch(RELEASE_API_URL);
    if (r.ok) {
      const d = await r.json();
      const assets = Array.isArray(d.assets) ? d.assets : [];
      const mapAssets = [
        ["SAI_INFOTECH_Billing_Setup.exe", "dl-setup-link", "dl-setup-meta", "Windows Setup"],
        ["SAI_INFOTECH_Billing.exe", "dl-exe-link", "dl-exe-meta", "Standalone EXE"],
        ["SAI_INFOTECH_Billing.apk", "dl-apk-link", "dl-apk-meta", "Android APK"],
      ];
      mapAssets.forEach(([fname, linkId, metaId, label]) => {
        const asset = assets.find(a => String(a.name || "").toLowerCase() === fname.toLowerCase());
        const aEl = document.getElementById(linkId);
        const mEl = document.getElementById(metaId);
        if (asset && aEl && asset.browser_download_url) aEl.href = asset.browser_download_url;
        if (asset && mEl) {
          const mb = (Number(asset.size || 0) / (1024 * 1024)).toFixed(1);
          mEl.textContent = `${fname} • ${mb} MB • Updated ${String(asset.updated_at || d.published_at || "").slice(0, 10)}`;
        }
      });
    }
  } catch (e) {}
  if (showToast) toast("Checked Downloads release assets");
}

// --- CONTINUOUS 30s & FOCUS AUTO-SYNC ---
async function syncAll(showMsg = false) {
  if (!getAuthToken()) { showLogin(""); return; }
  updateSyncIndicator("syncing");
  try {
    const flushed = await flushOfflineQueue();
    await Promise.all([loadCurrentUser(), loadDashboard(), loadProductsCache(), loadCustomersCache()]);
    if (CURRENT_SEC === "bills") await loadDocs();
    if (CURRENT_SEC === "products") renderProductsList();
    if (CURRENT_SEC === "parties") renderPartiesList();
    if (CURRENT_SEC === "expenses") await loadExpenses();
    if (CURRENT_SEC === "users") await loadUsers();
    document.getElementById("set-last-sync").textContent = "Last synced: " + new Date().toLocaleTimeString();
    updateSyncIndicator();
    if (flushed > 0) toast(`✓ Synced ${flushed} queued offline bill(s) to Neon!`);
    else if (showMsg) toast("✓ Synced with Cloud");
  } catch (e) {
    updateSyncIndicator("offline");
    if (showMsg && e.message !== "Unauthorized") toast(e.message);
  }
}

const ZOOM_STEPS = [80, 90, 100, 110, 125, 150];
const THEME_MODES = ["SYSTEM", "LIGHT", "DARK", "HIGH_CONTRAST"];
function applyAppPreferences() {
  const th = localStorage.getItem("sai_theme_mode") || "SYSTEM";
  const rawZm = parseInt(localStorage.getItem("sai_zoom_pct") || "100", 10);
  const zm = Math.max(80, Math.min(150, isNaN(rawZm) ? 100 : rawZm));
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  const isHC = th === "HIGH_CONTRAST";
  const isDark = isHC || th === "DARK" || (th === "SYSTEM" && prefersDark);
  [document.documentElement, document.body].forEach(node => {
    if (!node) return;
    node.classList.toggle("theme-dark", isDark);
    node.classList.toggle("theme-hc", isHC);
  });
  document.documentElement.style.zoom = (zm / 100).toFixed(2);
  document.querySelectorAll("#app-theme-chips .choice-chip").forEach(b => {
    b.className = "choice-chip " + (b.getAttribute("data-th") === th ? "sel-blue" : "");
  });
  const sl = document.getElementById("app-zoom-slider");
  const lb = document.getElementById("app-zoom-lbl");
  if (sl) sl.value = String(zm);
  if (lb) lb.textContent = zm + "%";
  const tzs = document.getElementById("top-zoom-sel");
  if (tzs) {
    const nearest = ZOOM_STEPS.reduce((a, b) => Math.abs(b - zm) < Math.abs(a - zm) ? b : a, 100);
    tzs.value = String(nearest);
  }
  const tb = document.getElementById("top-theme-btn");
  if (tb) {
    const icoMap = { SYSTEM: "◐", LIGHT: "☀", DARK: "🌙", HIGH_CONTRAST: "◈" };
    tb.textContent = icoMap[th] || "◐";
    tb.title = `Theme: ${th.replace("_", " ")} (Click to switch)`;
  }
  applyPrintPageStyle(PRINT_SIZE);
}
function setAppTheme(mode) {
  localStorage.setItem("sai_theme_mode", mode);
  applyAppPreferences();
}
function cycleAppTheme() {
  const cur = localStorage.getItem("sai_theme_mode") || "SYSTEM";
  const next = THEME_MODES[(THEME_MODES.indexOf(cur) + 1) % THEME_MODES.length];
  setAppTheme(next);
  toast("Theme: " + next.replace("_", " "));
}
function setAppZoom(pct) {
  const clamped = Math.max(80, Math.min(150, parseInt(pct, 10) || 100));
  localStorage.setItem("sai_zoom_pct", String(clamped));
  applyAppPreferences();
}
function stepAppZoom(delta) {
  const cur = parseInt(localStorage.getItem("sai_zoom_pct") || "100", 10) || 100;
  let idx = ZOOM_STEPS.findIndex(v => v >= cur);
  if (idx < 0) idx = ZOOM_STEPS.length - 1;
  const nextIdx = Math.max(0, Math.min(ZOOM_STEPS.length - 1, idx + delta));
  setAppZoom(ZOOM_STEPS[nextIdx]);
  toast("Zoom: " + ZOOM_STEPS[nextIdx] + "%");
}

window.addEventListener("DOMContentLoaded", () => {
  const hb = document.getElementById("home-date-badge");
  if (hb) hb.textContent = "📅  " + new Date().toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
  applyAppPreferences();
  applyBranding();
  refreshUserBadges();
  refreshCartBadges();
  updateSyncIndicator();
  try {
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => applyAppPreferences());
  } catch (e) {}
  window.addEventListener("online", () => { updateSyncIndicator(); if (getAuthToken()) syncAll(false); });
  window.addEventListener("offline", () => updateSyncIndicator("offline"));
  if (!getAuthToken()) showLogin("");
  else syncAll(false);
  setInterval(() => { if (getAuthToken() && !document.hidden) syncAll(false); }, 30000);
  window.addEventListener("focus", () => { if (getAuthToken()) syncAll(false); });
  window.addEventListener("keydown", (ev) => {
    if (!getAuthToken()) return;
    if ((ev.ctrlKey || ev.metaKey) && (ev.key === "+" || ev.key === "=")) {
      ev.preventDefault(); stepAppZoom(1); return;
    }
    if ((ev.ctrlKey || ev.metaKey) && ev.key === "-") {
      ev.preventDefault(); stepAppZoom(-1); return;
    }
    if ((ev.ctrlKey || ev.metaKey) && ev.key === "0") {
      ev.preventDefault(); setAppZoom(100); toast("Zoom: 100%"); return;
    }
    if (ev.key === "F1") { ev.preventDefault(); openDocForm("invoice"); }
    else if (ev.key === "F2") {
      ev.preventDefault();
      if (CURRENT_SEC === "bills" && document.getElementById("doc-create-view")?.style.display === "block") {
        document.getElementById("df-cart-search")?.focus();
      } else if (CURRENT_SEC === "products") {
        document.getElementById("prod-search")?.focus();
      } else if (CURRENT_SEC === "bills") {
        document.getElementById("bill-search")?.focus();
      } else {
        switchSection("products");
        setTimeout(() => document.getElementById("prod-search")?.focus(), 80);
      }
    }
    else if (ev.key === "F3") { ev.preventDefault(); openBarcodeLookup(); }
    else if (ev.key === "F9") { ev.preventDefault(); openCartModal(); }
    else if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "s") {
      if (CURRENT_SEC === "bills" && document.getElementById("doc-create-view")?.style.display === "block") {
        ev.preventDefault(); saveDocForm(false);
      }
    } else if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "p") {
      if (document.getElementById("print-modal")?.classList.contains("open")) {
        ev.preventDefault(); window.print();
      }
    }
  });
});
</script>
</body>
</html>
"""
