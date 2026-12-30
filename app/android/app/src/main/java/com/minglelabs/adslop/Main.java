package com.minglelabs.adslop;

import android.app.Activity;
import android.content.Intent;
import android.content.res.AssetFileDescriptor;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowInsets;
import android.webkit.*;
import java.io.*;
import java.util.*;

/** The site, whole, inside the app: every address https://app.adslop.invalid/... is a file of the www folder of the assets. */
public class Main extends Activity {
  static final String HOME = "https://app.adslop.invalid/";
  static final int PICK = 1;
  WebView web;
  ValueCallback<Uri[]> picked;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    web = new WebView(this);
    web.setBackgroundColor(getColor(R.color.night));
    // Android 15 and later draw behind the bars: the page keeps clear of them
    web.setOnApplyWindowInsetsListener((v, in) -> {
      if (android.os.Build.VERSION.SDK_INT >= 30) { android.graphics.Insets i = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime()); ((android.view.View) v.getParent()).setPadding(i.left, i.top, i.right, i.bottom); }
      return in; });
    android.widget.FrameLayout box = new android.widget.FrameLayout(this); box.setBackgroundColor(getColor(R.color.night)); box.addView(web); setContentView(box);
    WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setTextZoom(100);
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return r.getUrl().toString().startsWith(HOME) ? file(r) : null; }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
        if (r.getUrl().toString().startsWith(HOME)) return false;
        if (r.hasGesture()) try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (Exception e) { /* no browser */ }
        return true; }
      // Android may take the page's memory while the app is in the background
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
    });
    web.setWebChromeClient(new WebChromeClient() {
      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
        if (picked != null) picked.onReceiveValue(null); picked = cb;
        Intent i = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"image/*", "video/*"}).putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        try { startActivityForResult(i, PICK); return true; } catch (Exception e) { picked = null; return false; } }
    });
    if (android.os.Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
    web.loadUrl(HOME);
  }

  static String path(Uri u) {
    String p = u.getPath() == null ? "/" : u.getPath();
    if (p.equals("/") || p.isEmpty()) return "index.html";
    if (p.startsWith("/p/")) return ("1".equals(u.getQueryParameter("feed")) ? "feed/" : "p/") + p.substring(3) + ".html";
    return p.substring(1);
  }
  static String type(String f) {
    switch (f.substring(f.lastIndexOf('.') + 1)) { case "html": return "text/html"; case "js": return "text/javascript"; case "webp": return "image/webp"; case "png": return "image/png"; case "jpg": return "image/jpeg"; case "mp4": return "video/mp4"; case "json": return "application/json"; default: return "application/octet-stream"; }
  }
  WebResourceResponse file(WebResourceRequest r) {
    String f = path(r.getUrl()), t = type(f), text = t.startsWith("text/") ? "utf-8" : null;
    Map<String, String> h = new HashMap<>(); h.put("Accept-Ranges", "bytes"); h.put("Cache-Control", "no-store");
    try {
      String range = r.getRequestHeaders().get("Range");
      if (range == null || !range.startsWith("bytes=") || !f.endsWith(".mp4")) return new WebResourceResponse(t, text, 200, "OK", h, getAssets().open("www/" + f));
      // films are only played when byte ranges are answered
      AssetFileDescriptor d = getAssets().openFd("www/" + f); long size = d.getLength(); String[] q = range.substring(6).split("-", 2);
      long a = q[0].isEmpty() ? 0 : Long.parseLong(q[0]), e = q.length < 2 || q[1].isEmpty() ? size - 1 : Math.min(Long.parseLong(q[1]), size - 1);
      InputStream in = d.createInputStream(); long skip = a; while (skip > 0) { long n = in.skip(skip); if (n <= 0) break; skip -= n; }
      h.put("Content-Range", "bytes " + a + "-" + e + "/" + size); h.put("Content-Length", "" + (e - a + 1));
      return new WebResourceResponse(t, null, 206, "Partial Content", h, in);
    } catch (IOException | NumberFormatException e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0])); }
  }
  @Override protected void onActivityResult(int q, int code, Intent i) {
    super.onActivityResult(q, code, i); if (q != PICK || picked == null) return; Uri[] u = null;
    if (code == RESULT_OK && i != null) { if (i.getClipData() != null) { u = new Uri[i.getClipData().getItemCount()]; for (int k = 0; k < u.length; k++) u[k] = i.getClipData().getItemAt(k).getUri(); } else if (i.getData() != null) u = new Uri[]{i.getData()}; }
    picked.onReceiveValue(u); picked = null;
  }
  void back() { if (web.canGoBack()) web.goBack(); else finish(); }
  @Override public void onBackPressed() { back(); }
  @Override protected void onPause() { super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }
  @Override protected void onDestroy() { ((android.view.ViewGroup) web.getParent()).removeView(web); web.destroy(); super.onDestroy(); }
}
