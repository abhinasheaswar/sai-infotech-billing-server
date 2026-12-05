# Keep JavaScript bridge methods intact if R8/ProGuard is enabled later
-keepclassmembers class com.saiinfotech.billing.MainActivity$AndroidBridge {
    @android.webkit.JavascriptInterface <methods>;
}
