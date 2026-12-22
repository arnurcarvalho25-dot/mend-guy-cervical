package com.mendguy.cervical;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.print.PrintManager;
import android.provider.MediaStore;
import android.speech.tts.TextToSpeech;
import android.util.Base64;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.util.*;

/** Mostra o app web embutido nos assets. A origem https é local: nada é pedido à rede. */
public class Main extends Activity {
    static final String HOST = "appassets.androidplatform.net", HOME = "https://" + HOST + "/index.html";
    static final int CAMERA = 1, PICK = 2, SAVE = 3, CAPTURE = 4;
    WebView web;
    TextToSpeech tts;
    boolean ttsReady;
    PermissionRequest pendingCamera;
    ValueCallback<Uri[]> pendingFile;
    byte[] pendingSave;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().setStatusBarColor(0xFF102A2C);
        getWindow().setNavigationBarColor(0xFF081416);
        tts = new TextToSpeech(this, new TextToSpeech.OnInitListener() {
            @Override public void onInit(int status) {
                ttsReady = status == TextToSpeech.SUCCESS && tts.setLanguage(new Locale("pt", "BR")) >= 0;
            }
        });
        web = new WebView(this);
        web.setBackgroundColor(0xFF081416);
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        web.addJavascriptInterface(new Bridge(), "Android");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new Chrome());
        web.loadUrl(HOME);
    }

    class Client extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!HOST.equals(u.getHost())) return null;
            String path = u.getPath().substring(1);
            Map<String, String> h = new HashMap<String, String>();
            h.put("Cache-Control", "no-cache");
            try {
                return new WebResourceResponse(mime(path), null, 200, "OK", h, getAssets().open("www/" + path));
            } catch (IOException e) {
                return new WebResourceResponse("text/plain", null, 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
            }
        }
        // existe desde a API 24; a biblioteca de compilação é a 23, por isso sem @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            if (HOST.equals(r.getUrl().getHost())) return false;
            open(new Intent(Intent.ACTION_VIEW, r.getUrl()), 0);
            return true;
        }
    }

    static String mime(String p) {
        return p.endsWith(".html") ? "text/html" : p.endsWith(".js") || p.endsWith(".mjs") ? "text/javascript"
            : p.endsWith(".wasm") ? "application/wasm" : p.endsWith(".png") ? "image/png"
            : p.endsWith(".webmanifest") ? "application/manifest+json" : "application/octet-stream";
    }

    class Chrome extends WebChromeClient {
        @Override public void onPermissionRequest(PermissionRequest r) {
            boolean video = Arrays.asList(r.getResources()).contains(PermissionRequest.RESOURCE_VIDEO_CAPTURE);
            if (!video || !HOST.equals(r.getOrigin().getHost())) { r.deny(); return; }
            if (hasCamera()) grant(r);
            else { pendingCamera = r; requestPermissions(new String[]{Manifest.permission.CAMERA}, CAMERA); }
        }
        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
            if (pendingFile != null) pendingFile.onReceiveValue(null);
            pendingFile = cb;
            boolean video = Arrays.toString(p.getAcceptTypes()).contains("video");
            if (p.isCaptureEnabled()) {
                if (hasCamera()) startCapture(); else requestPermissions(new String[]{Manifest.permission.CAMERA}, CAPTURE);
            } else {
                open(new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType(video ? "video/*" : "*/*"), PICK);
            }
            return true;
        }
    }

    boolean hasCamera() { return checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED; }
    void grant(PermissionRequest r) { r.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE}); }
    void startCapture() { open(new Intent(MediaStore.ACTION_VIDEO_CAPTURE), PICK); }
    void toast(String t) { Toast.makeText(this, t, Toast.LENGTH_LONG).show(); }
    void finishFile(Uri u) {
        if (pendingFile != null) pendingFile.onReceiveValue(u == null ? null : new Uri[]{u});
        pendingFile = null;
    }
    void open(Intent i, int code) {
        try { if (code == 0) startActivity(i); else startActivityForResult(i, code); }
        catch (Exception e) { if (code == PICK) finishFile(null); toast("Nenhum aplicativo disponível para isso."); }
    }

    @Override public void onRequestPermissionsResult(int code, String[] p, int[] g) {
        boolean ok = g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED;
        if (code == CAMERA && pendingCamera != null) {
            if (ok) grant(pendingCamera); else pendingCamera.deny();
            pendingCamera = null;
        }
        if (code == CAPTURE) { if (ok) startCapture(); else finishFile(null); }
    }

    @Override protected void onActivityResult(int code, int result, Intent data) {
        Uri u = result == RESULT_OK && data != null ? data.getData() : null;
        if (code == PICK) finishFile(u);
        if (code == SAVE) {
            if (u != null && pendingSave != null) {
                try {
                    OutputStream o = getContentResolver().openOutputStream(u);
                    try { o.write(pendingSave); } finally { o.close(); }
                    toast("Arquivo salvo.");
                } catch (Exception e) { toast("Não foi possível salvar: " + e.getMessage()); }
            }
            pendingSave = null;
        }
    }

    /** Funções que o WebView não oferece: voz, salvar arquivo e imprimir. */
    class Bridge {
        @JavascriptInterface public void say(String t) {
            if (ttsReady) tts.speak(t, TextToSpeech.QUEUE_FLUSH, null, "say");
        }
        @JavascriptInterface public void save(final String name, final String base64) {
            runOnUiThread(new Runnable() { @Override public void run() {
                pendingSave = Base64.decode(base64, Base64.DEFAULT);
                open(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("text/csv").putExtra(Intent.EXTRA_TITLE, name), SAVE);
            }});
        }
        @JavascriptInterface public void print() {
            runOnUiThread(new Runnable() { @Override public void run() {
                ((PrintManager) getSystemService(PRINT_SERVICE)).print("Cervical AI", web.createPrintDocumentAdapter("Cervical AI"), null);
            }});
        }
    }

    // voltar não encerra: uma sessão em andamento seria perdida
    @Override public void onBackPressed() { moveTaskToBack(true); }
    @Override protected void onDestroy() { tts.shutdown(); web.destroy(); super.onDestroy(); }
}
