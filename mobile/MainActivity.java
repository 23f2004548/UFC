package app.roundbook.archive;

import android.app.Activity;
import android.content.Intent;
import android.content.ActivityNotFoundException;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.io.IOException;

public final class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private WebView view;

    private static String mime(String path) {
        if (path.endsWith(".js")) return "application/javascript";
        if (path.endsWith(".css")) return "text/css";
        if (path.endsWith(".html")) return "text/html";
        if (path.endsWith(".json")) return "application/json";
        if (path.endsWith(".woff2")) return "font/woff2";
        if (path.endsWith(".woff")) return "font/woff";
        if (path.endsWith(".svg")) return "image/svg+xml";
        if (path.endsWith(".png")) return "image/png";
        if (path.endsWith(".webp")) return "image/webp";
        if (path.endsWith(".webmanifest")) return "application/manifest+json";
        return "application/octet-stream";
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        FrameLayout frame = new FrameLayout(this);
        frame.setFitsSystemWindows(true);
        view = new WebView(this);
        frame.addView(view);
        setContentView(frame);
        WebSettings settings = view.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        view.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView w, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (!"https".equals(uri.getScheme())) return true;
                if (HOST.equals(uri.getAuthority())) return false;
                if (request.isForMainFrame() && request.hasGesture()) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); }
                    catch (ActivityNotFoundException ex) {
                        Toast.makeText(MainActivity.this, "No browser available", Toast.LENGTH_SHORT).show();
                    }
                }
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView w, WebResourceRequest req) {
                Uri uri = req.getUrl();
                String host = uri.getAuthority();
                if ("https".equals(uri.getScheme())) {
                    if (!req.isForMainFrame() && ("upload.wikimedia.org".equals(host) ||
                        "thumb.wikimedia.org".equals(host))) return null;
                    String path = uri.getPath();
                    if (HOST.equals(host) && path != null && !path.contains("..") && path.startsWith("/")) {
                        String file = path.equals("/") ? "index.html" : path.substring(1);
                        try { return new WebResourceResponse(mime(file), null, getAssets().open(file)); }
                        catch (IOException ignored) { /* unknown asset */ }
                    }
                }
                return new WebResourceResponse("text/plain", "UTF-8", 404, "Not found", null, null);
            }
        });
        if (state == null || view.restoreState(state) == null) view.loadUrl("https://" + HOST + "/");
    }
    @Override protected void onSaveInstanceState(Bundle out) {
        view.saveState(out);
        super.onSaveInstanceState(out);
    }
    @Override public void onBackPressed() {
        view.evaluateJavascript("(function(){const d=document.querySelector('dialog[open]');if(d)d.close();return !!d})()", value -> {
            if ("true".equals(value)) return;
            if (view.canGoBack()) view.goBack(); else finish();
        });
    }
    @Override protected void onDestroy() {
        view.destroy();
        super.onDestroy();
    }
}
