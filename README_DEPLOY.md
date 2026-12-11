# SAI INFOTECH Billing — Free 24/7 Cloud Server Deployment Guide

This `server/` folder is a lightweight Python cloud web service + shared database + mobile/PC web app that lets your **Windows PC Billing EXE** and **Android Mobile App** share the exact same customers, invoices, products, stock, outstanding credit, and expenses 24/7 for **$0/month**.

---

## Recommended 100% Free 24/7 Setup: GitHub + Vercel + Neon Postgres

> **Why Neon Postgres?** Vercel serverless functions do not keep local SQLite files across restarts. Connecting a free **Neon.tech** (or **Supabase**) PostgreSQL database gives you permanent, reliable 24/7 storage for free.

### Step 1: Create a Free 24/7 PostgreSQL Database (Neon.tech)
1. Go to https://neon.tech and sign in with GitHub or Google (free tier, no credit card needed).
2. Click **Create Project** → Name: `sai-infotech-billing` → Region: nearest (e.g., Singapore / Mumbai).
3. Copy the **Connection String** (starts with `postgresql://...`). Keep it safe.

### Step 2: Upload the `server` Folder to a Private GitHub Repository
1. Go to https://github.com → click **New repository**.
2. Name it `sai-infotech-cloud-server` and set visibility to **Private**.
3. Upload all files **inside** the `server/` folder (`app.py`, `core.py`, `web_ui.py`, `requirements.txt`, `vercel.json`, `Procfile`, `railway.json`, `api/index.py`, etc.).

### Step 3: Deploy Free on Vercel
1. Go to https://vercel.com and sign in with GitHub.
2. Click **Add New → Project** and import your `sai-infotech-cloud-server` repository.
3. Expand **Environment Variables** and add:
   - `DATABASE_URL` = *(paste your Neon PostgreSQL connection string)*
   - `API_KEY` = *(choose a secret password, e.g. `sai2026secret`)*
4. Click **Deploy**.
5. Within ~30 seconds, Vercel gives you a permanent HTTPS URL like:
   `https://sai-infotech-cloud-server.vercel.app`
6. Open `https://your-url.vercel.app/api/health` — it should show `"ok": true, "database": "postgres"`.

---

## Alternative Setup: Railway (GitHub → Railway)
1. Push the `server/` folder to GitHub (same Step 2 above).
2. Go to https://railway.app → **New Project → Deploy from GitHub Repo**.
3. In the same Railway project, click **+ New → Database → Add PostgreSQL**.
4. In your web service's **Variables** tab, add:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}`
   - `API_KEY` = *(your secret key)*
5. Generate a public domain under **Settings → Networking → Generate Domain**.

---

## Connect PC Billing App & Android App

### On Windows PC (`SAI_INFOTECH_Billing.exe`):
1. Open **Business Tools → Cloud Sync Settings...**
2. Paste your **Cloud Server URL** (e.g. `https://sai-infotech-cloud-server.vercel.app`) and **API Key**.
3. Click **Test Connection**, check **Auto-sync when saving invoices**, and click **Save**.
4. Click **Business Tools → Sync with Cloud Now** to upload your existing PC customers & invoices immediately.

### On Android Mobile App (`android_app/`):
1. Build & install the APK from `android_app/` using Android Studio.
2. Open the app → tap the **Settings (⚙)** icon → enter the exact same **Cloud Server URL** and **API Key** → tap **Save & Connect**.
3. Invoices and customers created on your phone immediately sync to your PC, and vice versa!

---

## Local Test on Windows (Zero Extra Installs)
```powershell
cd server
python app.py
```
Then open http://127.0.0.1:5000 in your browser.
https://neon.com/.well-known/agent-skills/neon/SKILL.md