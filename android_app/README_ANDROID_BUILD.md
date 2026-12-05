# SAI INFOTECH Billing — Android APK Build Guide (Android Studio Rabbit 2)

This `android_app/` folder is a ready-to-build Gradle project for **Android Studio Rabbit 2** (AGP 8.7.3, Gradle 8.10.2, Java 17, compileSdk 35, minSdk 24).

## Features Included in the Android App
- Built-in **Login Screen** verified against your Neon `app_users` table (with Sign Out in the menu).
- Connects live to your free **Vercel / Railway** cloud server (`server/`), which reads/writes your shared Neon Lakebase Postgres database (`production`).
- Shares **Customers, Invoices, Products, Stock, Outstanding Payments, and Expenses** with your Windows PC Billing EXE.
- Built-in **Server Settings** screen (change Cloud URL & API Key anytime without rebuilding the APK).
- Native Android **Print / Save PDF** (`PrintManager`) and **Share via WhatsApp / SMS / Email**.
- Pull-to-refresh sync and friendly offline retry screen.

---

## How to Build the APK in Android Studio Rabbit 2
1. Open **Android Studio Rabbit 2**.
2. Click **Open** and select the `android_app` folder:
   `SAI_INFOTECH_Billing_v14\android_app`
3. Wait for **Gradle Sync** to finish automatically (internet needed the first time to download AndroidX & Material libraries).
   - *Tip:* If Android Studio prompts to upgrade AGP/Gradle, you can accept or keep the current `8.7.3` / `8.10.2` setup — both work cleanly.
4. *(Optional)* If you want your Vercel/Railway URL pre-filled in the APK, open:
   `app/src/main/java/com/saiinfotech/billing/MainActivity.java`
   and put your URL inside `DEFAULT_SERVER_URL = "https://your-app.vercel.app";`.
5. In the top menu, click:
   **Build → Build App Bundle(s) / APK(s) → Build APK(s)**
6. When the build finishes, click **locate** in the bottom-right popup. Your APK is at:
   `android_app\app\build\outputs\apk\debug\app-debug.apk`
7. Copy `app-debug.apk` to your Android phone, install it, tap **Configure Server URL**, enter your Vercel/Railway URL + API Key, and start billing!
