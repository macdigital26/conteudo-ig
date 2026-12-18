"""Vídeo vertical (1080x1920, 30 fps) a partir de cenas descritas em JSON, com música original.

Uso:
    python3 tools/animados/cenas.py tools/animados/<nome>.json        # grava o MP4
    python3 tools/animados/cenas.py tools/animados/<nome>.json t      # só fotogramas de teste (em /tmp/cenas-<nome>-*.jpg)

JSON:
  "saida": "reels/AAAA-MM-DD-nome.mp4"
  "musica": {"estilo": 0 ou 1, "compasso": 2.0}
  "cenas": lista; cada cena tem "t" e "dur" (segundos):
    foto    foto (a cobrir o ecrã, 1536x1920), x (deslocação horizontal, defeito -228), placa, titulo, sub, cor ("#fff" ou "#1D2126"), credito
    numero  fundo, texto, placa, grande (ex.: "45,4%"), titulo, sub, fonte
    lista   fundo, texto, placa, titulo, itens [[titulo, texto]], fonte
    fim     fundo, texto, titulo, sub, botao, contacto, foto (opcional, em baixo)
Nos títulos, \\n muda de linha. Fotos em assets/fotos/.
"""
import html
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import revista as R  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
e = R.e

CSS = R.CSS + """
.sc{position:absolute;inset:0;overflow:hidden}.ab{position:absolute}
.ln{overflow:hidden;padding:6px 0 16px;margin-bottom:-18px}.ln span{display:inline-block}
.it2{padding:34px 0;border-top:3px solid currentColor}
"""


def linhas(pref, k, txt, size):
    out = "".join(f'<div class=ln><span id={pref}{k}l{j}>{html.escape(l)}</span></div>' for j, l in enumerate(txt.split("\n")))
    return f'<h1 style="font-size:{size}px">{out}</h1>', len(txt.split("\n"))


def placa(k, t, cor="#1D2126"):
    return f'<div id=p{k} style="transform-origin:0 50%;margin-bottom:40px">{R.placa(t)}</div>' if t else ""


def cena(k, c):
    t = c["t"]
    cor = c.get("texto", c.get("cor", "#1D2126"))
    escuro = cor.lower() in ("#fff", "#ffffff")
    tit, n = linhas("h", k, c.get("titulo", ""), c.get("tamanho", 100))
    sub = f'<p id=u{k} style="font-size:46px;line-height:1.35;font-weight:500;margin-top:34px">{e(c.get("sub"))}</p>' if c.get("sub") else ""
    if t == "foto":
        veu = "" if escuro else f'<div class=ab style="left:0;right:0;top:0;height:{c.get("veu", 0)}px;background:linear-gradient(rgba(255,255,255,.92) 55%,rgba(255,255,255,0))"></div>'
        if c.get("inteiro"):  # foto inteira (carro sem cortes) em baixo; por cima, a cor do topo da foto
            tp = c.get("topo", 570)
            img = f'''<div class=ab id=w{k} style="inset:0;background:{c.get("fundo_foto", "#C9C9C7")}"><img class=ab style="left:0;top:{tp}px;width:1080px;height:1350px;-webkit-mask-image:linear-gradient(transparent,#000 220px)" src="{R.foto(c["foto"])}"></div>{veu}<div class=sombra style="height:300px"></div>'''
        else:
            img = f'''<div class=ab id=z{k} style="inset:0;transform-origin:50% 80%"><img class=ab style="left:{c.get("x", -228)}px;top:0;width:1536px;height:1920px" src="{R.foto(c["foto"])}"></div>{veu}<div class=sombra style="height:300px"></div>'''
        cred = f'<p class=in style="bottom:46px;color:#fff;font-size:25px;font-weight:500">{e(c.get("credito", "Imagem criada com IA."))}</p>'
        corpo = f'{img}{R.logo(escuro, top=150)}<div class=in style="top:230px;color:{cor}">{placa(k, c.get("placa"))}{tit}{sub}</div>{cred}'
        fundo = "#fff"
    elif t == "numero":
        corpo = f'''{R.logo(escuro, top=150)}<div class=in style="top:300px;color:{cor}">{placa(k, c.get("placa"))}
<div id=g{k} class=n style="font-size:300px;color:{c.get("cor_numero", cor)};margin:20px 0 40px">{e(c["grande"])}</div>{tit}{sub}
<p style="font-size:28px;margin-top:60px;opacity:.75">{e(c.get("fonte"))}</p></div>'''
        fundo = c["fundo"]
    elif t == "lista":
        its = "".join(f'<div class=it2 id=i{k}_{j}><div style="font:700 52px/1.2 Sora;letter-spacing:-.02em">{e(a)}</div><p style="font-size:42px;line-height:1.35;margin-top:12px">{e(b)}</p></div>'
                      for j, (a, b) in enumerate(c["itens"]))
        corpo = f'''{R.logo(escuro, top=150)}<div class=in style="top:{260 if c["itens"] else 600}px;color:{cor}">{placa(k, c.get("placa"))}{tit}<div style="margin-top:60px">{its}</div>
<p style="font-size:28px;margin-top:40px;opacity:.75">{e(c.get("fonte"))}</p></div>'''
        fundo = c["fundo"]
    elif t == "fim":
        img = ""
        if c.get("foto"):
            img = f'<img class=ab id=z{k} style="left:0;top:1080px;width:1080px;height:1350px;-webkit-mask-image:linear-gradient(transparent,#000 160px)" src="{R.foto(c["foto"])}"><p class=in style="bottom:46px;color:#fff;font-size:25px;font-weight:500">Imagem criada com IA.</p>'
        ct = f'<p id=c{k} style="font-size:40px;font-weight:600;margin-top:34px">{e(c["contacto"])}</p>' if c.get("contacto") else ""
        corpo = f'''{img}{R.logo(escuro, top=150)}<div class=in style="top:{330 if c.get("foto") else 560}px;color:{cor}">{tit}{sub}
<span id=b{k} class=btn style="margin-top:60px;font-size:54px;padding:34px 50px;transform-origin:0 50%">{e(c["botao"])}</span>{ct}</div>'''
        fundo = c["fundo"]
    else:
        raise ValueError(t)
    return f'<div class=sc id=s{k} style="background:{fundo}">{corpo}</div>', n


JS = '''const q=i=>document.getElementById(i),cl=x=>Math.max(0,Math.min(1,x)),eo=x=>1-Math.pow(1-x,4),io=x=>x<.5?8*x*x*x*x:1-Math.pow(-2*x+2,4)/2;
const P=(t,s,d)=>eo(cl((t-s)/d)),I=(t,s,d)=>io(cl((t-s)/d));
const fade=(el,t,s)=>{if(!el)return;const k=P(t,s,.5);el.style.opacity=k;el.style.transform=`translateY(${(1-k)*30}px)`};
const pop=(el,t,s)=>{if(!el)return;const k=cl((t-s)/.45);el.style.opacity=k>0?1:0;el.style.transform=`scale(${k?1+1.9*Math.pow(k-1,3)+.9*Math.pow(k-1,2):0})`};
window.seek=T=>{C.forEach((c,k)=>{const t=T-c.ini,s=q('s'+k);
 s.style.transform=k?`translateY(${(1-I(t,0,.55))*100}%)`:'none';s.style.visibility=t<-0.01?'hidden':'visible';
 const z=q('z'+k);if(z)z.style.transform=`scale(${1.08-.08*P(t,0,c.dur)})`;
 const b0=k?.45:.15;pop(q('p'+k),t,b0);
 for(let j=0;j<c.n;j++){const el=q('h'+k+'l'+j);if(el)el.style.transform=`translateY(${(1-P(t,b0+.25+j*.15,.65))*130}%)`}
 const a=b0+.4+c.n*.15;fade(q('u'+k),t,a+.3);
 const g=q('g'+k);if(g){const k2=P(t,b0+.2,1.4);g.textContent=c.fmt(k2)}
 for(let j=0;j<(c.it||0);j++)fade(q('i'+k+'_'+j),t,a+.5+j*.9);
 const bt=q('b'+k);if(bt){pop(bt,t,a+1.0);const w=t>a+2&&t<a+2.6?1+.06*Math.sin((t-a-2)/.6*Math.PI):1;if(w!=1)bt.style.transform=`scale(${w})`}
 fade(q('c'+k),t,a+1.5);});}'''


def fmt_js(grande):
    """Contagem até ao número (ex.: "45,4%" ou "8.364")."""
    import re
    m = re.match(r"^([^\d]*)([\d.,]+)(.*)$", grande or "")
    if not m:
        return "x=>" + json.dumps(grande)
    pre, num, pos = m.groups()
    dec = len(num.split(",")[1]) if "," in num else 0
    val = float(num.replace(".", "").replace(",", "."))
    return (f"x=>{json.dumps(pre)}+(x*{val}).toFixed({dec}).replace('.',',').replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,'.')+{json.dumps(pos)}")


def main(path, teste=False):
    c = json.load(open(path, encoding="utf-8"))
    corpo, meta, ini, pops = "", [], 0.0, []
    for k, s in enumerate(c["cenas"]):
        h, n = cena(k, s)
        corpo += h
        it = len(s.get("itens", []))
        meta.append(f'{{ini:{ini},dur:{s["dur"]},n:{n},it:{it},fmt:{fmt_js(s.get("grande"))}}}')
        if s.get("botao"):
            pops.append(round(ini + (.45 if k else .15) + .4 + n * .15 + 1.0, 2))
        ini += s["dur"]
    D = ini
    cortes = [round(sum(x["dur"] for x in c["cenas"][:k]), 2) for k in range(1, len(c["cenas"]))]
    doc = f'<!doctype html><meta charset=utf-8><style>{CSS}</style><div class="s st">{corpo}</div><script>const C=[{",".join(meta)}];{JS}</script>'
    tmp = tempfile.mkdtemp()
    hp = os.path.join(tmp, "v.html")
    open(hp, "w", encoding="utf-8").write(doc)
    nome = os.path.splitext(os.path.basename(path))[0]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto("file://" + hp)
        pg.evaluate("document.fonts.ready")
        if teste:
            marcas = []
            for k, s in enumerate(c["cenas"]):
                st = sum(x["dur"] for x in c["cenas"][:k])
                marcas += [st + 0.3, st + s["dur"] - 0.1]
            for i, t in enumerate(marcas):
                pg.evaluate(f"seek({t})")
                pg.screenshot(path=f"/tmp/cenas-{nome}-{i:02d}.jpg", type="jpeg", quality=85)
            print("teste", len(marcas), "fotogramas", D, "s")
            return
        vid = os.path.join(tmp, "v.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", vid], stdin=subprocess.PIPE)
        for f in range(int(D * FPS)):
            pg.evaluate(f"seek({f / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        assert ff.wait() == 0
        b.close()
    m = c.get("musica", {})
    wav = os.path.join(tmp, "m.wav")
    if m.get("gerador", "trap") == "trap":  # estilo pedido pelo Diogo em 2026-12-18
        subprocess.run([sys.executable, os.path.join(AQUI, "musica_trap.py"), wav, str(D), str(m.get("bpm", 108)), str(m.get("variante", 0)),
                        ",".join(map(str, cortes)), ",".join(map(str, pops))], check=True)
    else:
        subprocess.run([sys.executable, os.path.join(AQUI, "musica.py"), wav, str(D), str(m.get("compasso", 2.0)), str(m.get("inicio", 0.5)),
                        str(m.get("estilo", 0)), ",".join(map(str, cortes)) or "0", ",".join(map(str, pops)) or str(D + 5)], check=True)
    out = os.path.join(R.ROOT, c["saida"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(c["saida"], round(D, 1), "s", os.path.getsize(out))


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "t")
