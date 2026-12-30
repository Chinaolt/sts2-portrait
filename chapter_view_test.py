"""Portrait and save regression tests using existing rooms and isolated storage."""
from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 page.set_default_timeout(55000)
 page.on('console', lambda msg:print(msg.text[:130],flush=True) if msg.type=='error' else None)
 page.emulate_media(reduced_motion='reduce')
 errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 def tap(sel):
  page.locator(sel).first.tap()
  page.wait_for_function("!busy")
 tap("#lobby .primary")
 assert not page.is_checked("#original")
 tap("#lobby .primary");tap("#lobby .primary")
 assert page.evaluate("chapterKey(run)==='forest' && !isPort()")
 assert page.evaluate("mapLayout([{x:1,y:0},{x:2,y:20}]).rows===21")
 def layouts():
  for w,h in [(320,568),(360,740),(412,915)]:
   page.set_viewport_size(dict(width=w,height=h))
   page.evaluate("world()")
   print(w,page.locator('#floor').inner_text(),flush=True)
   assert page.evaluate('''()=>{
    const bs=[...document.querySelectorAll('#paper button')].map(b=>b.getBoundingClientRect());
    const p=el('paper').getBoundingClientRect(),t=el('trail').getBoundingClientRect();
    return bs.length===Object.keys(nodes).length&&bs.every((b,i)=>b.left>=t.left&&b.right<=t.right&&b.top>=p.top&&b.bottom<=p.bottom&&!bs.slice(i+1).some(c=>b.left<c.right&&b.right>c.left&&b.top<c.bottom&&b.bottom>c.top))&&el('tools').getBoundingClientRect().bottom<=innerHeight+1
   }'''),page.evaluate("[innerHeight,el('tools').getBoundingClientRect().bottom,el('trail').getBoundingClientRect()]")
 layouts()
 tap("#lab");tap("#jumpRoom");tap("#paper button[data-type=Boss]")
 assert page.evaluate("result==='play'")
 tap("#cycle .devopen");tap("#killAll");tap("#options button:last-child")
 assert page.locator("#options button").count()==1
 tap("#options button");tap("#new");tap("#options button")
 tap("#lobby .primary");tap("#original");tap("#lobby .primary");tap("#lobby .primary")
 tap("#lab");tap("#jumpPort");tap("#options button")
 assert page.evaluate("isPort()&&run.chapter==='port'")
 page.evaluate("delete run.chapter;save()")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("isPort()&&document.querySelector('main.tide')")
 layouts()
 tap("#route button");tap("#options button:last-child")
 page.evaluate("run.chapter='unassigned';run.chapterTitle='第二幕';run.original=false;run.boss='';save()")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("!isPort()&&!document.querySelector('main.tide')&&!el('turn').textContent.includes('铸城')")
 before=page.evaluate("checkpoint")
 tap("#route button")
 assert page.locator("#title").inner_text()=="章节数据未就绪"
 assert page.evaluate("checkpoint")==before
 assert not errors,errors
 print("PASS portrait, first boss, optional map, legacy save, missing chapter")
 browser.close()
"""
if 'mobile' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 s=s.replace("body=archive.read('assets/'+name)","body=Path('Mobile/assets/index.html').read_bytes() if name=='index.html' else archive.read('assets/'+name)")
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
