package local.portrait.forest;
import android.app.Activity;
import android.content.Intent;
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
  web.addJavascriptInterface(new LogExport(),"ForestLog");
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
     String mime=name.endsWith(".mp3")?"audio/mpeg":name.endsWith(".webp")?"image/webp":name.endsWith(".js")?"application/javascript":name.endsWith(".html")?"text/html":name.endsWith(".json")?"application/json":name.endsWith(".wasm")?"application/wasm":"application/octet-stream";
     try{return new WebResourceResponse(mime,mime.startsWith("audio/")||mime.contains("application/wasm")||mime.contains("octet")?null:"UTF-8",getAssets().open(name));}catch(IOException e){android.util.Log.e("ForestView","missing "+name);}
    }
    return new WebResourceResponse("text/plain","UTF-8",404,"Missing",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
   }
  });
  web.setOverScrollMode(View.OVER_SCROLL_NEVER);
  web.setHorizontalScrollBarEnabled(false);
  settings.setSupportZoom(false);
  settings.setBuiltInZoomControls(false);
  settings.setDisplayZoomControls(false);
  settings.setTextZoom(100);
  android.widget.FrameLayout root=new android.widget.FrameLayout(this);
  root.setBackgroundColor(Color.rgb(12,23,32));
  root.addView(web);
  if(android.os.Build.VERSION.SDK_INT>=30)getWindow().setDecorFitsSystemWindows(false);
  android.view.WindowManager.LayoutParams params=getWindow().getAttributes();
  params.layoutInDisplayCutoutMode=android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
  getWindow().setAttributes(params);
  root.setOnApplyWindowInsetsListener((view,insets)->{
   android.view.DisplayCutout cut=insets.getDisplayCutout();
   int l=0,t=0,r=0,bottom=0;
   if(cut!=null){l=cut.getSafeInsetLeft();t=cut.getSafeInsetTop();r=cut.getSafeInsetRight();bottom=cut.getSafeInsetBottom();}
   view.setPadding(Math.max(l,insets.getSystemWindowInsetLeft()),Math.max(t,insets.getSystemWindowInsetTop()),Math.max(r,insets.getSystemWindowInsetRight()),Math.max(bottom,insets.getSystemWindowInsetBottom()));
   return insets.consumeSystemWindowInsets().consumeDisplayCutout();
  });
  setContentView(root);
  web.loadUrl("https://portrait.invalid/index.html");
 }
 @Override public void onWindowFocusChanged(boolean focus){
  super.onWindowFocusChanged(focus);
  if(focus) getWindow().getDecorView().setSystemUiVisibility(5894);
 }
 @Override public void onBackPressed(){
  web.evaluateJavascript("(()=>{let d=[...document.querySelectorAll('dialog[open]')].at(-1);if(d){if(d.id==='inspect'||d.classList.contains('routePreview'))d.close();else d.querySelector('.bar button,#closePile,#focus button')?.click();return}if(!el('lobby').hidden){if(el('lobby').className==='page0')location.href='portrait:exit';else front(el('lobby').className==='page2'?1:0)}else if(chosen>=0)select(-1);else if(!busy)inspectBox('退出游戏','正式战斗可从本场开局继续。',[[ '退出',()=>location.href='portrait:exit'],back])})()",null);
 }
 private String pendingReport;
 public final class LogExport {
  @JavascriptInterface public void share(String text){
   if(text==null||text.length()>250000)return;
   runOnUiThread(()->startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,text),"分享战斗报告")));
  }
  @JavascriptInterface public void save(String text){
   if(text==null||text.length()>250000)return;
   runOnUiThread(()->{
    pendingReport=text;
    Intent intent=new Intent(Intent.ACTION_CREATE_DOCUMENT);
    intent.addCategory(Intent.CATEGORY_OPENABLE).setType("text/plain").putExtra(Intent.EXTRA_TITLE,"Forest-"+System.currentTimeMillis()+".txt");
    startActivityForResult(intent,75);
   });
  }
 }
 @Override protected void onActivityResult(int code,int result,Intent intent){
  super.onActivityResult(code,result,intent);
  if(code!=75)return;
  String report=pendingReport;pendingReport=null;
  if(result!=RESULT_OK||intent==null||intent.getData()==null||report==null)return;
  try(OutputStream out=getContentResolver().openOutputStream(intent.getData(),"wt")){
   out.write(report.getBytes("UTF-8"));
   android.widget.Toast.makeText(this,"已保存战斗报告",0).show();
  }catch(Exception error){android.widget.Toast.makeText(this,"保存失败，请重新选择位置",1).show();}
 }
 @Override public void onDestroy(){web.destroy();super.onDestroy();}
}
