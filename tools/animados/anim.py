import sys,subprocess
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
import revista as R
from playwright.sync_api import sync_playwright
D,FPS=9,30
html=f'''<!doctype html><meta charset=utf-8><style>{R.CSS}
.ln{{overflow:hidden;padding:6px 0 14px;margin-bottom:-16px}}.ln span{{display:inline-block}}</style>
<div class="s st" style="background:#D2CAC0;color:#1D2126">
<div id=f style="position:absolute;left:0;top:570px;width:1080px;height:1350px;overflow:hidden;-webkit-mask-image:linear-gradient(transparent,#000 140px)"><img id=p style="width:1080px;height:1350px;transform-origin:60% 45%" src="{R.foto('diogo-secretaria')}"></div>
<div class=sombra style="height:170px"></div>{R.logo(top=130)}
<div class=in style="top:222px"><h1 style="font-size:104px"><div class=ln><span id=a>Já fizeste</span></div><div class=ln><span id=b>anúncios</span></div><div class=ln><span id=c>e não resultou?</span></div></h1>
<p style="font-size:42px;line-height:1.35;font-weight:500;margin-top:30px"><span id=d style="display:block">Diz-me o que fizeste.</span><span id=g style="display:block">Eu digo-te o que mudava.</span></p></div>
<div class=in style="top:1590px"><span id=h class=btn style="font-size:46px;transform-origin:0 50%">Responde STAND</span></div>
<p class=in style="bottom:44px;color:#fff;font-size:26px;font-weight:500">Imagem criada com IA.</p></div>
<script>
const q=i=>document.getElementById(i),cl=x=>Math.max(0,Math.min(1,x)),eo=x=>1-Math.pow(1-x,4);
window.seek=t=>{{
 q('p').style.transform=`scale(${{1.0+0.07*(t/{D})}})`;
 [['a',.25],['b',.45],['c',1.35]].forEach(([i,s])=>q(i).style.transform=`translateY(${{(1-eo(cl((t-s)/.7)))*125}}%)`);
 [['d',3.0],['g',4.1]].forEach(([i,s])=>{{const k=eo(cl((t-s)/.6));q(i).style.opacity=k;q(i).style.transform=`translateX(${{(1-k)*-40}}px)`}});
 const k=cl((t-5.5)/.5),b=1+1.9*Math.pow(k-1,3)+.9*Math.pow(k-1,2);let z=k?b:0;
 if(t>6.8&&t<7.4)z*=1+.06*Math.sin((t-6.8)/.6*Math.PI);
 q('h').style.transform=`scale(${{z}})`;q('h').style.opacity=k>0?1:0;
}}</script>'''
open('p.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file:///'+__import__('os').path.abspath('p.html')); pg.evaluate('document.fonts.ready')
    if sys.argv[1]=='t':
        for t in (0,.6,2.5,4.4,5.75,8.9): pg.evaluate(f'seek({t})'); pg.screenshot(path=f't{t:05.2f}.jpg',type='jpeg',quality=90)
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-movflags','+faststart','tmp.mp4'],stdin=subprocess.PIPE)
        for n in range(D*FPS): pg.evaluate(f'seek({n/FPS})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); assert ff.wait()==0; __import__('os').rename('tmp.mp4','Story animada exemplo.mp4')
