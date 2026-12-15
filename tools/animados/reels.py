import sys,os,subprocess
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
import revista as R
from playwright.sync_api import sync_playwright
FPS=30; F=R.foto
BASE=R.CSS+'''
.sc{position:absolute;inset:0;overflow:hidden;background:#fff}.ab{position:absolute}
.m{height:150px;font-size:34px}
.ln{overflow:hidden;padding:6px 0 16px;margin-bottom:-18px}.ln span{display:inline-block}'''
JS='''const q=i=>document.getElementById(i),cl=x=>Math.max(0,Math.min(1,x)),eo=x=>1-Math.pow(1-x,4),io=x=>x<.5?8*x*x*x*x:1-Math.pow(-2*x+2,4)/2;
const P=(t,s,d)=>eo(cl((t-s)/d)),I=(t,s,d)=>io(cl((t-s)/d));
const up=(i,t,s)=>q(i).style.transform=`translateY(${(1-P(t,s,.65))*130}%)`;
const fade=(i,t,s)=>{const k=P(t,s,.5);q(i).style.opacity=k;q(i).style.transform=`translateY(${(1-k)*30}px)`};
const pop=(i,t,s)=>{const k=cl((t-s)/.45);q(i).style.opacity=k>0?1:0;q(i).style.transform=`scale(${k?1+1.9*Math.pow(k-1,3)+.9*Math.pow(k-1,2):0})`};
'''
def ext(i,foto,top,st=1):  # foto em baixo, com o céu ou a parede prolongados em espelho
    return f'<div class=ab id={i} style="inset:0;transform-origin:50% 75%"><img class=ab style="left:0;top:{top-1350*st+1}px;width:1080px;height:{1350*st}px;transform:scaleY(-1)" src="{F(foto)}"><img class=ab style="left:0;top:{top}px;width:1080px;height:1350px" src="{F(foto)}"></div>'
IA='<p class=in id=ia style="bottom:50px;color:{c};font-size:25px;font-weight:500">Imagens criadas com IA.</p>'
CARS=[("citadino-amarelo",-480,"Citadino<br>a gasolina","#1D2126"),("carrinha-azul",-600,"Carrinha<br>a gasóleo","#fff"),("suv-eletrico-branco",-470,"SUV<br>elétrico","#fff")]
def bands(p):
    return "".join(f'<div class=ab id={p}{k} style="left:0;top:{560+k*350}px;width:1080px;height:340px;overflow:hidden"><img class=ab style="left:0;width:1080px;top:{y}px" src="{F(f)}"><span class=ab style="left:0;top:0;width:116px;height:124px;background:#fff;display:flex;align-items:center;justify-content:center;font:800 80px/1 Sora">{k+1}</span></div>' for k,(f,y,_,_) in enumerate(CARS))
carros=f'''<div class=sc>{R.logo(top=130)}<div class=in style="top:215px"><h1 style="font-size:104px"><div class=ln><span id=a>Qual saía</span></div><div class=ln><span id=b>primeiro do</span></div><div class=ln><span id=c>teu stand?</span></div></h1></div>{bands('x')}</div>'''
for k,(f,_,n,c) in enumerate(CARS):
    carros+=f'<div class=sc id=s{k}>{ext(f"z{k}",f,571)}<div class=sombra></div><div class=ab style="left:72px;top:215px;color:{c};display:flex;gap:44px"><span id=n{k} class=n style="display:block;transform-origin:0 50%">{k+1}</span><h1 id=t{k} style="font-size:92px;padding-top:18px">{n}</h1></div>{R.logo(k>0,top=130)}</div>'
carros+=f'<div class=sc id=e>{R.logo(top=130)}<div class=in style="top:225px"><h1 style="font-size:104px">O que achas?</h1><span id=btn class=btn style="margin-top:40px;font-size:52px;transform-origin:0 50%">Comenta 1, 2 ou 3</span></div>{bands("y")}</div>'+IA.format(c="#1D2126")
carrosJS=JS+'''window.seek=t=>{
 up('a',t,.1);up('b',t,.25);up('c',t,.4);
 [0,1,2].forEach(k=>{q('x'+k).style.transform=`translateX(${(1-P(t,.0+k*.15,.8))*(k%2?-1:1)*1080}px)`;
  const s=2.8+k*2.5;q('s'+k).style.transform=`translateY(${(1-I(t,s,.55))*100}%)`;q('z'+k).style.transform=`scale(${1.1-.1*P(t,s,2.6)})`;
  pop('n'+k,t,s+.35);const g=P(t,s+.55,.5);q('t'+k).style.opacity=g;q('t'+k).style.transform=`translateX(${(1-g)*60}px)`;});
 q('ia').style.color=(t<3.1||t>10.6)?'#1D2126':'#fff';
 q('e').style.transform=`translateY(${(1-I(t,10.3,.55))*100}%)`;pop('btn',t,11.1);
 const w=t>12&&t<12.6?1+.06*Math.sin((t-12)/.6*Math.PI):1;if(w!=1)q('btn').style.transform=`scale(${w})`;
 [0,1,2].forEach(k=>q('y'+k).style.transform=`translateX(${(1-P(t,10.6+k*.12,.6))*200}px)`);}'''
def plate(i,a,b=""):
    return f'<div class=placa id={i} style="height:120px;font-size:74px;transform-origin:0 50%"><i style="width:62px;font-size:30px">P</i><b style="padding:0 34px">{a}<span id=d{i}>{b}</span></b></div>'
cells="".join(f'<div class=m id=m{k}>{m}<span id=u{k} style="font-size:27px"></span></div>' for k,m in enumerate(R.MESES,1))
def rows(i,L): return f'<div class=ab id={i} style="left:72px;right:72px;top:1060px">'+"".join(f'<div class=l style="font-size:44px;padding:30px 0"><span>{a}</span><b>{b}</b></div>' for a,b in L)+'</div>'
iuc=f'''<div class=sc>{ext('z','hatch-vermelho',571,8)}<div class=sombra></div>{R.logo(top=150)}<div class=in style="top:215px">{plate('pa','IUC 2027')}<h1 style="font-size:102px;margin-top:40px"><div class=ln><span id=a>O mês da</span></div><div class=ln><span id=b>matrícula deixa</span></div><div class=ln><span id=c>de contar.</span></div></h1></div></div>
<div class=sc id=s1>{R.logo(top=150)}<div class=in style="top:215px">{plate('pb','202','7')}</div><h1 class=in id=h1 style="top:385px;font-size:88px">Paga-se<br>em outubro.</h1><h1 class=in id=h2 style="top:385px;font-size:88px">Abril passa a ser<br>o mês do IUC.</h1>
<div class="in cal" style="top:650px">{cells}</div>{rows('r1',[('IUC até 500 €','outubro'),('Acima de 500 €','julho e outubro')])}{rows('r2',[('IUC até 100 €','abril'),('De 100 € a 500 €','abril e outubro'),('Acima de 500 €','abril, julho e outubro')])}
<p class=in style="top:1500px;font-size:28px;color:#5B636D">Fonte: Decreto-Lei n.º 161/2026</p></div>
<div class=sc id=s2 style="background:#0B3FA8;color:#fff">{R.logo(True,top=150)}<div class=in style="top:420px"><h1 style="font-size:112px"><div class=ln><span id=f>Tens um stand?</span></div></h1><p id=g style="font-size:54px;line-height:1.35;font-weight:500;margin-top:50px">Revê os anúncios onde escreves o mês do IUC.</p><p id=i style="font-size:54px;line-height:1.35;font-weight:500;margin-top:40px">Quem vem ver o carro vai perguntar.</p><span id=btn class=btn style="margin-top:80px;font-size:52px;transform-origin:0 50%">Guarda este vídeo</span></div></div>'''+IA.replace('Imagens criadas','Imagem criada').format(c="#fff")

iucJS=JS+'''const mix=(k,a,b)=>a.map((v,i)=>Math.round(v+(b[i]-v)*k));
window.seek=t=>{
 q('z').style.transform=`scale(${1+.06*t/3.5})`;pop('pa',t+.3,0);up('a',t,.3);up('b',t,.45);up('c',t,.6);
 q('s1').style.transform=`translateY(${(1-I(t,3.2,.55))*100}%)`;q('ia').style.opacity=t<3.3?1:0;
 const sw=8.6,two=t>=sw;q('dpb').textContent=two?'8':'7';
 const fl=two?P(t,sw,.45):1;q('pb').style.transform=`scaleY(${two?fl:1-I(t,sw-.2,.2)})`;
 q('h1').style.opacity=two?0:1;q('h2').style.opacity=two?P(t,sw+.1,.4):0;
 for(let m=1;m<=12;m++){let on=0,tx='';
  if(!two){const w=cl((t-3.9)/1.1)*10;if(t<5.0&&t>3.9)on=Math.max(0,1-Math.abs(w-m)*.9);else if(t>=5.0){if(m==10){on=1;tx='todos'}if(m==7&&t>6.2){on=P(t,6.2,.4);tx='+ 500 €'}}}
  else{const T={4:[9.0,'todos'],10:[9.9,'+ 100 €'],7:[10.8,'+ 500 €']}[m];if(T&&t>T[0]){on=P(t,T[0],.4);tx=T[1]}}
  const c=q('m'+m);c.style.background=`rgb(${mix(on,[233,237,242],[255,82,82])})`;c.style.color=`rgb(${mix(on,[119,128,139],[26,7,7])})`;c.style.transform=`scale(${1+.07*Math.sin(Math.PI*on)})`;q('u'+m).textContent=tx;}
 const R=(id,ts,vis)=>[...q(id).children].forEach((e,i)=>{const k=vis?P(t,ts[i],.45):0;e.style.opacity=k;e.style.transform=`translateX(${(1-k)*50}px)`});
 R('r1',[5.2,6.4],!two);R('r2',[9.2,10.1,11.0],two);
 q('s2').style.transform=`translateY(${(1-I(t,14.2,.55))*100}%)`;up('f',t,14.6);fade('g',t,15.2);fade('i',t,16.2);pop('btn',t,17.2);}'''
V={"carros":(carros,carrosJS,14,"Video carros exemplo.mp4",(1.5,4.6,7,9.6,10.6,13)),"iuc":(iuc,iucJS,19.5,"Video IUC exemplo.mp4",(2.2,4.5,8,9.6,13.5,18.5))}
with sync_playwright() as p:
    b=p.chromium.launch()
    for n in sys.argv[2:]:
        h,j,D,out,T=V[n]; open(n+'.html','w').write(f'<!doctype html><meta charset=utf-8><style>{BASE}</style><div class="s st">{h}</div><script>{j}</script>')
        pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file://'+os.path.abspath(n+'.html')); pg.evaluate('document.fonts.ready')
        if sys.argv[1]=='t':
            for k,t in enumerate(T): pg.evaluate(f'seek({t})'); pg.screenshot(path=f'{n}{k}.jpg',type='jpeg',quality=90)
            continue
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-vf','scale=in_range=pc:out_range=tv,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-movflags','+faststart','tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(int(D*30)): pg.evaluate(f'seek({f/30})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); assert ff.wait()==0; os.rename('tmp.mp4',out); print(out,os.path.getsize(out))
