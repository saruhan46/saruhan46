package oyun.caglar;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Oyunun tam ekran penceresi. Çevrimdışı sürüm APK içindeki dosyaları açar, internet izni yoktur.
 * Çevrimiçi sürüm (yap.sh, SUNUCU=https://...) oyunu sunucudan açar; Google girişi ve ödeme telefonun tarayıcısında yapılır.
 */
public class Ana extends Activity {
    private static final String KOK = "https://caglar.oyun/";
    private static final Map<String, String> TUR = new HashMap<>();
    static {
        TUR.put("html", "text/html"); TUR.put("js", "text/javascript"); TUR.put("css", "text/css"); TUR.put("webp", "image/webp");
        TUR.put("png", "image/png"); TUR.put("woff2", "font/woff2"); TUR.put("webmanifest", "application/manifest+json"); TUR.put("mp3", "audio/mpeg");
    }
    private WebView web;
    /** Sunucu adresi, sonu / ile biter; çevrimdışı sürümde boştur. */
    private String sunucu = "";

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        int no = getResources().getIdentifier("sunucu", "string", getPackageName());
        if (no != 0) sunucu = getString(no);
        web = new WebView(this);
        web.setBackgroundColor(0xFF23272C);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return sunucu.isEmpty() ? dosya(r.getUrl().getHost(), r.getUrl().getPath()) : null; }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString();
                if (u.startsWith(sunucu.isEmpty() ? KOK : sunucu)) return false;
                if (!sunucu.isEmpty() && r.isForMainFrame() && "https".equals(r.getUrl().getScheme())) try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (ActivityNotFoundException e) { /* tarayıcı yok */ }
                return true;
            }
            @Override public void onPageFinished(WebView v, String u) { if (!sunucu.isEmpty()) v.evaluateJavascript("window.UYGULAMA = true", null); }
        });
        setContentView(web);
        if (!giris(getIntent())) web.loadUrl(sunucu.isEmpty() ? KOK : sunucu);
    }

    /** Tarayıcıdaki Google girişinden dönüş: caglar://giris?kod=... Kod tek kullanımlıktır ve yalnızca girişi başlatan pencerede geçer. */
    private boolean giris(Intent i) {
        Uri u = i == null ? null : i.getData();
        if (sunucu.isEmpty() || u == null || !"caglar".equals(u.getScheme()) || !"giris".equals(u.getHost())) return false;
        String kod = u.getQueryParameter("kod");
        if (kod == null) return false;
        web.loadUrl(sunucu + "api/google/kod?kod=" + Uri.encode(kod));
        return true;
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); giris(i); }

    private WebResourceResponse dosya(String host, String yol) {
        if ("caglar.oyun".equals(host) && yol != null && !yol.contains("..")) {
            String ad = yol.equals("/") ? "index.html" : yol.substring(1), tur = TUR.get(ad.substring(ad.lastIndexOf('.') + 1));
            boolean metin = tur != null && tur.startsWith("text/");
            try { return new WebResourceResponse(tur, metin ? "utf-8" : null, getAssets().open("www/" + ad)); } catch (IOException e) { /* 404 */ }
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Yok", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
    }

    @Override public void onWindowFocusChanged(boolean var) {
        super.onWindowFocusChanged(var);
        if (var) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onBackPressed() { web.evaluateJavascript("!!(window.geri && geri())", r -> { if (!"true".equals(r)) moveTaskToBack(true); }); }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
