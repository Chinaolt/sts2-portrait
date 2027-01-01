package local.portrait.forest;
import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.webkit.*;
import android.net.Uri;
import android.graphics.Color;
import java.io.*;
import java.util.*;
public class MainActivity extends Activity {
 WebView web;
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  web=new WebView(this);
  web.setBackgroundColor(Color.rgb(12,23,32));
  WebSettings settings=web.getSettings();
  settings.setJavaScriptEnabled(true);
  settings.setDomStorageEnabled(true);
  settings.setAllowFileAccess(false);
  settings.setAllowContentAccess(false);
  web.setWebChromeClient(new WebChromeClient(){
   @Override public boolean onConsoleMessage(ConsoleMessage m){
    if(m.messageLevel()==ConsoleMessage.MessageLevel.ERROR)android.util.Log.e("ForestView",m.message());
    return true;
   }
  });
  web.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest req){
    if("portrait:exit".equals(req.getUrl().toString()) && req.isForMainFrame())finishAndRemoveTask();
    return true;
   }
   @Override public WebResourceResponse shouldInterceptRequest(WebView view,WebResourceRequest req){
    Uri u=req.getUrl();
    String name=u.getLastPathSegment();
    if("https".equals(u.getScheme())&&"portrait.invalid".equals(u.getHost())&&name!=null&&name.matches("[a-zA-Z0-9_.-]+")){
     String mime=name.endsWith(".js")?"application/javascript":name.endsWith(".html")?"text/html":name.endsWith(".json")?"application/json":name.endsWith(".wasm")?"application/wasm":"application/octet-stream";
     try{return new WebResourceResponse(mime,mime.contains("application/wasm")||mime.contains("octet")?null:"UTF-8",getAssets().open(name));}catch(IOException e){android.util.Log.e("ForestView","missing "+name);}
    }
    return new WebResourceResponse("text/plain","UTF-8",404,"Missing",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
   }
  });
  setContentView(web);
  web.loadUrl("https://portrait.invalid/index.html");
 }
 @Override public void onWindowFocusChanged(boolean focus){
  super.onWindowFocusChanged(focus);
  if(focus) getWindow().getDecorView().setSystemUiVisibility(5894);
 }
 @Override public void onBackPressed(){
  web.evaluateJavascript("(()=>{let d=[...document.querySelectorAll('dialog[open]')].at(-1);if(d){if(d.id==='inspect')d.close();else d.querySelector('.bar button,#closePile,#focus button')?.click();return}if(!el('lobby').hidden){if(el('lobby').className==='page0')location.href='portrait:exit';else front(el('lobby').className==='page2'?1:0)}else if(chosen>=0)select(-1);else if(!busy)inspectBox('退出游戏','退出后本局进度将丢失。',[[ '退出',()=>location.href='portrait:exit'],back])})()",null);
 }
 @Override public void onDestroy(){web.destroy();super.onDestroy();}
}
