package com.saiinfotech.billing;

import android.annotation.SuppressLint;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintManager;
import android.view.LayoutInflater;
import android.view.Menu;
import android.view.MenuItem;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.activity.OnBackPressedCallback;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.Toolbar;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.Map;

public class MainActivity extends AppCompatActivity {

    private static final String PREFS_NAME = "sai_billing_prefs";
    private static final String KEY_SERVER_URL = "server_url";
    private static final String KEY_API_KEY = "api_key";
    private static final String KEY_AUTH_TOKEN = "auth_token";
    private static final String KEY_SIGNED_IN = "signed_in";
    private static final String KEY_USERNAME = "username";

    // Optional: set your permanent Vercel / Railway URL here before building APK if desired.
    private static final String DEFAULT_SERVER_URL = "";

    // Salted SHA-256 hash for local verification before a cloud server URL is configured (no plaintext password stored).
    private static final String OFFLINE_SALT = "sai2026authsalt9f3a";
    private static final String OFFLINE_HASH = "c29f284fa87d5085e8ef73c458960109d54c1787df16a45b55e682a457fa558a";

    private ScrollView loginLayout;
    private EditText edtLoginUsername;
    private EditText edtLoginPassword;
    private EditText edtLoginServerUrl;
    private TextView txtLoginError;
    private Button btnSignIn;

    private WebView webView;
    private SwipeRefreshLayout swipeRefresh;
    private ProgressBar progressBar;
    private LinearLayout emptyStateLayout;
    private TextView emptyTitle;
    private TextView emptySubtitle;

    private SharedPreferences prefs;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);

        Toolbar toolbar = findViewById(R.id.toolbar);
        setSupportActionBar(toolbar);

        loginLayout = findViewById(R.id.loginLayout);
        edtLoginUsername = findViewById(R.id.edtLoginUsername);
        edtLoginPassword = findViewById(R.id.edtLoginPassword);
        edtLoginServerUrl = findViewById(R.id.edtLoginServerUrl);
        txtLoginError = findViewById(R.id.txtLoginError);
        btnSignIn = findViewById(R.id.btnSignIn);

        webView = findViewById(R.id.webView);
        swipeRefresh = findViewById(R.id.swipeRefresh);
        progressBar = findViewById(R.id.progressBar);
        emptyStateLayout = findViewById(R.id.emptyStateLayout);
        emptyTitle = findViewById(R.id.emptyTitle);
        emptySubtitle = findViewById(R.id.emptySubtitle);

        Button btnConfigure = findViewById(R.id.btnConfigureServer);
        Button btnRetry = findViewById(R.id.btnRetry);

        btnSignIn.setOnClickListener(v -> performLogin());
        btnConfigure.setOnClickListener(v -> showServerSettingsDialog());
        btnRetry.setOnClickListener(v -> loadBillingApp());

        swipeRefresh.setColorSchemeResources(R.color.sai_blue, R.color.sai_orange);
        swipeRefresh.setOnRefreshListener(() -> {
            if (!isSignedIn()) {
                swipeRefresh.setRefreshing(false);
                showLoginScreen("");
            } else if (getSavedServerUrl().isEmpty()) {
                swipeRefresh.setRefreshing(false);
                showServerSettingsDialog();
            } else {
                webView.reload();
            }
        });

        setupWebView();

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (swipeRefresh.getVisibility() == View.VISIBLE && webView.canGoBack()) {
                    webView.goBack();
                } else {
                    finish();
                }
            }
        });

        // Always require login before accessing billing data
        if (isSignedIn() && !getSavedServerUrl().isEmpty() && !getSavedAuthToken().isEmpty()) {
            loadBillingApp();
        } else {
            showLoginScreen("");
        }
    }

    private boolean isSignedIn() {
        return prefs.getBoolean(KEY_SIGNED_IN, false);
    }

    private String getSavedServerUrl() {
        return normalizeUrl(prefs.getString(KEY_SERVER_URL, DEFAULT_SERVER_URL));
    }

    private String getSavedApiKey() {
        return prefs.getString(KEY_API_KEY, "").trim();
    }

    private String getSavedAuthToken() {
        return prefs.getString(KEY_AUTH_TOKEN, "").trim();
    }

    private String normalizeUrl(String raw) {
        if (raw == null) return "";
        String u = raw.trim();
        if (u.isEmpty()) return "";
        if (!u.startsWith("http://") && !u.startsWith("https://")) {
            u = "https://" + u;
        }
        while (u.endsWith("/")) {
            u = u.substring(0, u.length() - 1);
        }
        return u;
    }

    private boolean verifyOfflineCredentials(String username, String password) {
        try {
            String input = OFFLINE_SALT + ":" + username.trim().toLowerCase() + ":" + password;
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] digest = md.digest(input.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder();
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return OFFLINE_HASH.equals(hex.toString());
        } catch (Exception e) {
            return false;
        }
    }

    private void showLoginScreen(String errMsg) {
        edtLoginUsername.setText(prefs.getString(KEY_USERNAME, ""));
        edtLoginPassword.setText("");
        edtLoginServerUrl.setText(getSavedServerUrl());
        txtLoginError.setText(errMsg != null ? errMsg : "");
        loginLayout.setVisibility(View.VISIBLE);
        swipeRefresh.setVisibility(View.GONE);
        emptyStateLayout.setVisibility(View.GONE);
        progressBar.setVisibility(View.GONE);
    }

    private void performLogin() {
        String username = edtLoginUsername.getText().toString().trim();
        String password = edtLoginPassword.getText().toString();
        String serverUrl = normalizeUrl(edtLoginServerUrl.getText().toString());

        if (username.isEmpty() || password.isEmpty()) {
            txtLoginError.setText("Please enter both username and password.");
            return;
        }

        if (serverUrl.isEmpty()) {
            // Verify locally against hashed credentials so user can proceed to configure server URL
            if (verifyOfflineCredentials(username, password)) {
                prefs.edit()
                        .putBoolean(KEY_SIGNED_IN, true)
                        .putString(KEY_USERNAME, username)
                        .apply();
                showEmptyState(
                        getString(R.string.setup_needed_title),
                        getString(R.string.setup_needed_desc)
                );
                showServerSettingsDialog();
            } else {
                txtLoginError.setText("Invalid username or password.");
                edtLoginPassword.setText("");
            }
            return;
        }

        btnSignIn.setEnabled(false);
        txtLoginError.setText("Signing in to Neon Cloud...");

        new Thread(() -> {
            try {
                URL url = new URL(serverUrl + "/api/auth/login");
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod("POST");
                conn.setConnectTimeout(10000);
                conn.setReadTimeout(10000);
                conn.setDoOutput(true);
                conn.setRequestProperty("Content-Type", "application/json");

                JSONObject body = new JSONObject();
                body.put("username", username);
                body.put("password", password);
                try (OutputStream os = conn.getOutputStream()) {
                    os.write(body.toString().getBytes(StandardCharsets.UTF_8));
                }

                int code = conn.getResponseCode();
                BufferedReader br = new BufferedReader(new InputStreamReader(
                        code >= 200 && code < 300 ? conn.getInputStream() : conn.getErrorStream(),
                        StandardCharsets.UTF_8
                ));
                StringBuilder sb = new StringBuilder();
                String line;
                while ((line = br.readLine()) != null) sb.append(line);
                br.close();

                JSONObject res = new JSONObject(sb.toString());
                if (code == 200 && res.optBoolean("ok", false)) {
                    String token = res.optString("token", "");
                    prefs.edit()
                            .putBoolean(KEY_SIGNED_IN, true)
                            .putString(KEY_USERNAME, res.optString("username", username))
                            .putString(KEY_SERVER_URL, serverUrl)
                            .putString(KEY_AUTH_TOKEN, token)
                            .apply();
                    runOnUiThread(() -> {
                        btnSignIn.setEnabled(true);
                        Toast.makeText(this, "Signed in as " + username, Toast.LENGTH_SHORT).show();
                        loadBillingApp();
                    });
                } else {
                    String err = res.optString("error", "Invalid username or password.");
                    runOnUiThread(() -> {
                        btnSignIn.setEnabled(true);
                        txtLoginError.setText(err);
                        edtLoginPassword.setText("");
                    });
                }
            } catch (Exception e) {
                runOnUiThread(() -> {
                    btnSignIn.setEnabled(true);
                    txtLoginError.setText("Server unreachable: " + e.getMessage());
                });
            }
        }).start();
    }

    private void signOut() {
        prefs.edit()
                .putBoolean(KEY_SIGNED_IN, false)
                .remove(KEY_AUTH_TOKEN)
                .apply();
        webView.evaluateJavascript("localStorage.removeItem('sai_auth_token');", null);
        showLoginScreen("Signed out.");
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void setupWebView() {
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setDatabaseEnabled(true);
        ws.setLoadWithOverviewMode(true);
        ws.setUseWideViewPort(true);
        ws.setBuiltInZoomControls(false);
        ws.setCacheMode(WebSettings.LOAD_DEFAULT);

        webView.addJavascriptInterface(new AndroidBridge(), "AndroidBridge");
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                if (newProgress < 100 && swipeRefresh.getVisibility() == View.VISIBLE) {
                    progressBar.setVisibility(View.VISIBLE);
                    progressBar.setProgress(newProgress);
                } else {
                    progressBar.setVisibility(View.GONE);
                }
            }
        });

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageStarted(WebView view, String url, Bitmap favicon) {
                super.onPageStarted(view, url, favicon);
                if (isSignedIn()) {
                    loginLayout.setVisibility(View.GONE);
                    emptyStateLayout.setVisibility(View.GONE);
                    swipeRefresh.setVisibility(View.VISIBLE);
                }
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                swipeRefresh.setRefreshing(false);
                progressBar.setVisibility(View.GONE);
                String tok = getSavedAuthToken();
                if (!tok.isEmpty()) {
                    String safeTok = tok.replace("\\", "\\\\").replace("'", "\\'");
                    view.evaluateJavascript(
                            "window.__SAI_AUTH_TOKEN__ = '" + safeTok + "'; localStorage.setItem('sai_auth_token', '" + safeTok + "');",
                            null
                    );
                }
                String key = getSavedApiKey();
                if (!key.isEmpty()) {
                    String safeKey = key.replace("\\", "\\\\").replace("'", "\\'");
                    view.evaluateJavascript(
                            "window.__SAI_API_KEY__ = '" + safeKey + "'; localStorage.setItem('sai_api_key', '" + safeKey + "');",
                            null
                    );
                }
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                super.onReceivedError(view, request, error);
                if (request != null && request.isForMainFrame()) {
                    swipeRefresh.setRefreshing(false);
                    progressBar.setVisibility(View.GONE);
                    showEmptyState(
                            getString(R.string.connection_error_title),
                            "Could not reach:\n" + getSavedServerUrl() + "\n\nCheck internet connection or Server Settings."
                    );
                }
            }
        });
    }

    private void showEmptyState(String title, String subtitle) {
        emptyTitle.setText(title);
        emptySubtitle.setText(subtitle);
        loginLayout.setVisibility(View.GONE);
        swipeRefresh.setVisibility(View.GONE);
        emptyStateLayout.setVisibility(View.VISIBLE);
    }

    private void loadBillingApp() {
        if (!isSignedIn()) {
            showLoginScreen("");
            return;
        }
        String baseUrl = getSavedServerUrl();
        if (baseUrl.isEmpty()) {
            showEmptyState(getString(R.string.setup_needed_title), getString(R.string.setup_needed_desc));
            return;
        }

        String token = getSavedAuthToken();
        String apiKey = getSavedApiKey();
        StringBuilder targetUrl = new StringBuilder(baseUrl).append("/");
        String sep = "?";
        Map<String, String> headers = new HashMap<>();
        if (!token.isEmpty()) {
            headers.put("Authorization", "Bearer " + token);
            targetUrl.append(sep).append("token=").append(android.net.Uri.encode(token));
            sep = "&";
        }
        if (!apiKey.isEmpty()) {
            headers.put("X-API-Key", apiKey);
            targetUrl.append(sep).append("api_key=").append(android.net.Uri.encode(apiKey));
        }

        loginLayout.setVisibility(View.GONE);
        emptyStateLayout.setVisibility(View.GONE);
        swipeRefresh.setVisibility(View.VISIBLE);
        webView.loadUrl(targetUrl.toString(), headers);
    }

    private void showServerSettingsDialog() {
        View view = LayoutInflater.from(this).inflate(R.layout.dialog_server_settings, null);
        EditText edtUrl = view.findViewById(R.id.edtServerUrl);
        EditText edtKey = view.findViewById(R.id.edtApiKey);
        TextView txtTestStatus = view.findViewById(R.id.txtTestStatus);
        Button btnTest = view.findViewById(R.id.btnTestConnection);

        edtUrl.setText(getSavedServerUrl());
        edtKey.setText(getSavedApiKey());

        btnTest.setOnClickListener(v -> {
            String finalUrl = normalizeUrl(edtUrl.getText().toString());
            if (finalUrl.isEmpty()) {
                txtTestStatus.setText("Please enter your Vercel or Railway URL.");
                return;
            }
            txtTestStatus.setText("Testing connection...");
            new Thread(() -> {
                try {
                    URL url = new URL(finalUrl + "/api/health");
                    HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                    conn.setRequestMethod("GET");
                    conn.setConnectTimeout(8000);
                    conn.setReadTimeout(8000);
                    int code = conn.getResponseCode();
                    BufferedReader br = new BufferedReader(new InputStreamReader(
                            code >= 200 && code < 300 ? conn.getInputStream() : conn.getErrorStream(),
                            StandardCharsets.UTF_8
                    ));
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = br.readLine()) != null) sb.append(line);
                    br.close();
                    if (code == 200) {
                        JSONObject json = new JSONObject(sb.toString());
                        String dbKind = json.optString("database", "").toUpperCase();
                        runOnUiThread(() -> txtTestStatus.setText("Connected! Database: " + dbKind));
                    } else {
                        runOnUiThread(() -> txtTestStatus.setText("Server returned HTTP " + code));
                    }
                } catch (Exception e) {
                    runOnUiThread(() -> txtTestStatus.setText("Failed: " + e.getMessage()));
                }
            }).start();
        });

        new AlertDialog.Builder(this)
                .setTitle("Cloud Server Settings")
                .setView(view)
                .setPositiveButton("Save & Connect", (dialog, which) -> {
                    String u = normalizeUrl(edtUrl.getText().toString());
                    prefs.edit()
                            .putString(KEY_SERVER_URL, u)
                            .putString(KEY_API_KEY, edtKey.getText().toString().trim())
                            .apply();
                    if (getSavedAuthToken().isEmpty()) {
                        showLoginScreen("Now sign in to connect to your Neon server.");
                    } else {
                        loadBillingApp();
                    }
                })
                .setNegativeButton("Cancel", null)
                .show();
    }

    private void printWebView(String jobName) {
        PrintManager printManager = (PrintManager) getSystemService(Context.PRINT_SERVICE);
        if (printManager == null) {
            Toast.makeText(this, "Print service not available on this device.", Toast.LENGTH_SHORT).show();
            return;
        }
        String safeJob = (jobName == null || jobName.trim().isEmpty()) ? "SAI_INFOTECH_Invoice" : jobName.trim();
        PrintDocumentAdapter adapter = webView.createPrintDocumentAdapter(safeJob);
        PrintAttributes attrs = new PrintAttributes.Builder()
                .setMediaSize(PrintAttributes.MediaSize.ISO_A4)
                .build();
        printManager.print(safeJob, adapter, attrs);
    }

    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        getMenuInflater().inflate(R.menu.main_menu, menu);
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        int id = item.getItemId();
        if (id == R.id.action_refresh) {
            loadBillingApp();
            return true;
        } else if (id == R.id.action_print) {
            printWebView("SAI_INFOTECH_Invoice");
            return true;
        } else if (id == R.id.action_settings) {
            showServerSettingsDialog();
            return true;
        } else if (id == R.id.action_logout) {
            signOut();
            return true;
        }
        return super.onOptionsItemSelected(item);
    }

    public class AndroidBridge {
        @JavascriptInterface
        public void printInvoice(String invoiceNo) {
            runOnUiThread(() -> printWebView("SAI_Invoice_" + invoiceNo));
        }

        @JavascriptInterface
        public void shareText(String title, String text) {
            runOnUiThread(() -> {
                Intent share = new Intent(Intent.ACTION_SEND);
                share.setType("text/plain");
                share.putExtra(Intent.EXTRA_SUBJECT, title);
                share.putExtra(Intent.EXTRA_TEXT, text);
                startActivity(Intent.createChooser(share, "Share Invoice"));
            });
        }

        @JavascriptInterface
        public void openSettings() {
            runOnUiThread(MainActivity.this::showServerSettingsDialog);
        }

        @JavascriptInterface
        public void logout() {
            runOnUiThread(MainActivity.this::signOut);
        }
    }
}
