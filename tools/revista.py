"""Posts de notícia e posts visuais de carros (fundo claro + fotografia).

Uso:
    python3 tools/revista.py tools/revista/<nome>.json

O JSON tem "saida" (prefixo dos slides 1080x1350) e "slides"; cada slide tem "t":
  capa_foto   foto, titulo, sub, placa
  calendario  placa, titulo, meses {"10": "tudo"}, linhas [[quem, quando]], nota
  texto       placa, titulo, itens [texto], fonte
  trio        titulo, fotos [[foto, legenda]], sub
  foto_num    foto, n, nome, linha, cta, escuro
  foto_texto  foto, titulo, sub, botao, contacto (texto branco sobre a foto)
  cor         fundo, texto, logo_claro, titulo, itens [[titulo, texto]], passos
"story" (opcional) é uma story 1080x1920: {"ficheiro", "foto", "titulo", "sub", "botao", "placa" ou "fotos", "credito" e "pos" opcionais}.
Story de venda: {"ficheiro", "venda": true, "cor": "escuro" ou "claro", "titulo", "itens", "botao"}.
Pode haver só "story", sem slides.
Nos títulos, \\n muda de linha. Fotos em assets/fotos/.
"""
import html
import json
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def a(p):
    return "file://" + os.path.join(ROOT, p)


def foto(n):
    return a(f"assets/fotos/{n}.jpg")


def e(t):
    return html.escape(t or "").replace("\n", "<br>")


FONTS = "".join(
    f"@font-face{{font-family:Inter;src:url('{a(f'assets/fonts/inter-{w}.woff2')}');font-weight:{w}}}" for w in (400, 500, 600, 800)
) + f"@font-face{{font-family:Sora;src:url('{a('assets/fonts/sora-var.woff2')}');font-weight:100 900}}"

CSS = FONTS + """
*{box-sizing:border-box;margin:0}
body{font-family:Inter;color:#1D2126;background:#fff;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#fff}
.s.st{height:1920px}
.bg{position:absolute;left:0;width:100%;object-fit:cover}
h1{font-family:Sora;font-weight:800;letter-spacing:-.04em;line-height:1.04}
.in{position:absolute;left:72px;right:72px}
.placa{display:inline-flex;align-items:stretch;height:84px;border-radius:10px;background:#fff;border:3px solid #1D2126;overflow:hidden;font-family:Sora;font-weight:700;font-size:50px;letter-spacing:.02em}
.placa i{width:46px;background:#0B3FA8;color:#fff;font:600 24px Inter;display:flex;align-items:flex-end;justify-content:center;padding-bottom:8px}
.placa b{padding:0 24px;display:flex;align-items:center;font-weight:700}
.logo{position:absolute;right:72px;height:34px}
.logo.esc{filter:invert(1)}
.pe{position:absolute;left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;font-size:26px;font-weight:500;color:#5B636D}
.cal{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.m{height:148px;border-radius:12px;background:#E9EDF2;font:600 32px Inter;color:#77808B;padding:16px 18px;display:flex;flex-direction:column;justify-content:space-between}
.m.on{background:#FF5252;color:#1A0707}
.l{display:flex;justify-content:space-between;align-items:baseline;gap:30px;padding:30px 0;border-bottom:2px solid #D9DEE5;font-size:41px}
.l b{font-family:Sora;font-weight:700;text-align:right}
.it{font-size:42px;line-height:1.36;padding:34px 0;border-bottom:2px solid #D9DEE5}
.sombra{position:absolute;left:0;right:0;bottom:0;height:240px;background:linear-gradient(transparent,rgba(0,0,0,.6))}
.k{position:absolute;left:0;top:0;width:104px;height:112px;background:#fff;display:flex;align-items:center;justify-content:center;font:800 72px/1 Sora}
.n{font-family:Sora;font-weight:800;font-size:330px;line-height:.8;letter-spacing:-.05em}
.btn{display:inline-block;background:#FF5252;color:#1A0707;border-radius:16px;padding:28px 42px;font:700 40px Sora}
"""


def placa(t):
    return f'<div class="placa"><i>P</i><b>{e(t)}</b></div>'


def logo(escuro=False, top=80):
    # o logo original é claro; sobre fundo claro inverte-se
    return f'<img class="logo {"" if escuro else "esc"}" style="top:{top}px" src="{a("assets/logo.svg")}">'


def pe(i, n, cor=""):
    dir_ = "Desliza" if i < n else ""
    return f'<div class="pe" style="color:{cor}"><span>@diogomachadomkt</span><span>{dir_}</span></div>'


def slide(s, i, n):
    t = s["t"]
    if t == "capa_foto":
        d = s.get("desce", 170)
        b = f'''<img class="bg" style="top:{d - 1349}px;height:1350px;transform:scaleY(-1)" src="{foto(s["foto"])}"><img class="bg" style="top:{d}px;height:1350px" src="{foto(s["foto"])}"><div class="sombra"></div>
<div class="in" style="top:64px">{placa(s["placa"])}<h1 style="font-size:{s.get("tamanho", 82)}px;margin-top:40px">{e(s["titulo"])}</h1>
<p style="font-size:38px;font-weight:500;margin-top:26px">{e(s["sub"])}</p></div>{logo(top=90)}{pe(i, n, "#fff")}'''
    elif t == "calendario":
        cal = "".join(f'<div class="m {"on" if str(k) in s["meses"] else ""}">{m}<span style="font-size:25px">{e(s["meses"].get(str(k), ""))}</span></div>'
                      for k, m in enumerate(MESES, 1))
        li = "".join(f'<div class="l"><span>{e(q)}</span><b>{e(r)}</b></div>' for q, r in s["linhas"])
        b = f'''<div class="in" style="top:64px">{placa(s["placa"])}<h1 style="font-size:72px;margin:44px 0 46px">{e(s["titulo"])}</h1>
<div class="cal">{cal}</div><div style="margin-top:34px">{li}</div>
<p style="font-size:30px;line-height:1.4;color:#5B636D;margin-top:28px">{e(s.get("nota"))}</p></div>{logo(top=90)}{pe(i, n)}'''
    elif t == "texto":
        it = "".join(f'<div class="it">{e(x)}</div>' for x in s["itens"])
        b = f'''<div class="in" style="top:64px">{placa(s["placa"])}<h1 style="font-size:72px;margin:44px 0 22px">{e(s["titulo"])}</h1>{it}
<p style="font-size:26px;line-height:1.45;color:#5B636D;margin-top:34px">{e(s.get("fonte"))}</p></div>{logo(top=90)}{pe(i, n)}'''
    elif t == "trio":
        fx = "".join(f'''<div style="position:relative;height:300px;overflow:hidden;margin-top:10px"><img style="position:absolute;width:1080px;top:{y}px" src="{foto(f)}">
<span class="k">{k}</span></div>''' for k, (f, y) in enumerate(s["fotos"], 1))
        b = f'''<div class="in" style="top:72px"><h1 style="font-size:84px">{e(s["titulo"])}</h1></div>
<div style="position:absolute;top:330px;left:0;right:0">{fx}</div>{pe(i, n)}'''
    elif t == "foto_num":
        cor = "#fff" if s.get("escuro") else "#1D2126"
        cta = f'<div class="in" style="bottom:128px"><span class="btn">{e(s["cta"])}</span></div>' if s.get("cta") else ""
        b = f'''<img class="bg" style="top:0;height:1350px" src="{foto(s["foto"])}">
<div class="sombra"></div><div class="in" style="top:84px;color:{cor};display:flex;gap:44px;align-items:flex-start"><span class="n">{s["n"]}</span>
<div style="padding-top:6px"><h1 style="font-size:68px">{e(s["nome"])}</h1><p style="font-size:38px;line-height:1.35;font-weight:500;margin-top:20px">{e(s["linha"])}</p></div></div>
{cta}{pe(i, n, "#fff")}'''
    elif t == "foto_texto":
        fim = (f'<div class="in" style="bottom:150px;color:#fff"><span class="btn" style="font-size:46px">{e(s["botao"])}</span>'
               f'<p style="font-size:36px;font-weight:600;margin-top:30px">{e(s.get("contacto"))}</p></div>') if s.get("botao") else ""
        b = f'''<img class="bg" style="top:0;height:1350px" src="{foto(s["foto"])}"><div class="sombra" style="height:{620 if fim else 240}px"></div>
<div class="in" style="top:150px;color:#fff"><h1 style="font-size:{s.get("tamanho", 96)}px">{e(s["titulo"])}</h1>
<p style="font-size:40px;line-height:1.35;font-weight:500;margin-top:28px">{e(s.get("sub"))}</p></div>{logo(True, top=70)}{fim}{pe(i, n, "#fff")}'''
    elif t == "cor":
        fundo, texto = s["fundo"], s["texto"]
        li = "".join(f'''<div style="display:flex;gap:36px;align-items:baseline;padding:38px 0;border-top:3px solid {texto}40">
{f'<span style="font:800 72px/1 Sora;min-width:60px">{k}</span>' if s.get("passos") else ""}<div><div style="font:700 48px/1.2 Sora;letter-spacing:-.02em">{e(x)}</div><p style="font-size:38px;line-height:1.36;margin-top:12px">{e(y)}</p></div></div>''' for k, (x, y) in enumerate(s["itens"], 1))
        b = f'''<div style="position:absolute;inset:0;background:{fundo}"></div><div class="in" style="top:150px;color:{texto}">
<h1 style="font-size:88px;margin-bottom:60px">{e(s["titulo"])}</h1>{li}</div>{logo(s.get("logo_claro", False), top=70)}{pe(i, n, texto)}'''
    else:
        raise ValueError(t)
    return f'<div class="s">{b}</div>'


def story_venda(s):
    escuro = s.get("cor", "escuro") == "escuro"
    fundo, texto, linha = ("#14171C", "#fff", "#3A4049") if escuro else ("#fff", "#1D2126", "#D9DEE5")
    it = "".join(f'<div style="font-size:46px;line-height:1.3;font-weight:500;padding:34px 0;border-top:3px solid {linha}">{e(x)}</div>' for x in s["itens"])
    return f'''<div class="s st" style="background:{fundo};color:{texto}">{logo(escuro, top=190)}
<div class="in" style="top:330px"><h1 style="font-size:{s.get("tamanho", 124)}px">{e(s["titulo"])}</h1><div style="margin-top:80px">{it}</div>
<span class="btn" style="font-size:50px;padding:36px 52px;margin-top:50px">{e(s["botao"])}</span></div></div>'''


def story_festas(s):
    return f'''<div class="s st" style="background:{s["fundo"]};color:#fff">
<img class="bg" style="top:{s.get("topo", 480)}px;height:1350px;-webkit-mask-image:linear-gradient(transparent,#000 {s.get("fade", 130)}px)" src="{foto(s["foto"])}">
<div style="position:absolute;left:0;right:0;bottom:0;height:{1920 - s.get("topo", 480) - 1349 + 130}px;background:linear-gradient(transparent,{s["chao"]} 130px)"></div>{logo(True, top=120)}
<div class="in" style="top:205px"><h1 style="font-size:{s.get("tamanho", 150)}px">{e(s["titulo"])}</h1><p style="font-size:44px;line-height:1.35;font-weight:500;margin-top:30px">{e(s["sub"])}</p></div>
<div class="in" style="top:1752px"><p style="font:700 42px Sora">{e(s["assina"])}</p><p style="font-size:24px;margin-top:16px;opacity:.85">Imagem criada com IA.</p></div></div>'''


def story_cara(s):
    return f'''<div class="s st" style="background:{s["fundo"]};color:#1D2126"><img class="bg" style="top:570px;height:1350px;-webkit-mask-image:linear-gradient(transparent,#000 140px)" src="{foto(s["foto"])}">{logo(top=130)}
<div class="in" style="top:230px"><h1 style="font-size:104px">{e(s["titulo"])}</h1><p style="font-size:42px;line-height:1.35;font-weight:500;margin-top:26px">{e(s["sub"])}</p></div>
<div class="in" style="top:1590px"><span class="btn" style="font-size:46px">{e(s["botao"])}</span></div><div class="sombra" style="height:170px"></div><p class="in" style="bottom:44px;color:#fff;font-size:26px;font-weight:500">Imagem criada com IA.</p></div>'''


def story_cor(s):
    """Story só com cor de fundo (sem foto), para perguntas."""
    texto = s.get("texto", "#1D2126")
    escuro = texto.lower() in ("#fff", "#ffffff")
    return f'''<div class="s st" style="background:{s["fundo"]};color:{texto}">{logo(escuro, top=190)}
<div class="in" style="top:520px">{placa(s["placa"]) if s.get("placa") else ""}<h1 style="font-size:{s.get("tamanho", 120)}px;margin-top:50px">{e(s["titulo"])}</h1>
<p style="font-size:46px;line-height:1.35;font-weight:500;margin-top:44px">{e(s.get("sub"))}</p>
<span class="btn" style="font-size:48px;padding:34px 50px;margin-top:70px">{e(s["botao"])}</span></div></div>'''


def story(s):
    if s.get("so_cor"):
        return story_cor(s)
    if s.get("cara"):
        return story_cara(s)
    if s.get("festas"):
        return story_festas(s)
    if s.get("venda"):
        return story_venda(s)
    if s.get("fotos"):
        fx = "".join(f'''<div style="position:relative;height:300px;overflow:hidden;margin-top:10px"><img style="position:absolute;width:1080px;top:{y}px" src="{foto(f)}">
<span class="k">{k}</span></div>''' for k, (f, y) in enumerate(s["fotos"], 1))
        corpo = f'<div style="position:absolute;top:590px;left:0;right:0">{fx}</div><div class="in" style="top:1555px"><span class="btn">{e(s["botao"])}</span></div>'
        topo = f'<h1 style="font-size:96px">{e(s["titulo"])}</h1>'
    else:
        cred = f'<div class="sombra" style="height:420px"></div><p class="in" style="bottom:200px;color:#fff;font-size:26px;font-weight:500">{e(s["credito"])}</p>' if s.get("credito") else ""
        corpo = f'<img class="bg" style="top:860px;height:1060px;object-position:{s.get("pos", "bottom")}" src="{foto(s["foto"])}">{cred}'
        topo = f'{placa(s["placa"])}<h1 style="font-size:{s.get("tamanho", 88)}px;margin-top:38px">{e(s["titulo"])}</h1><p style="font-size:40px;font-weight:500;margin-top:26px">{e(s["sub"])}</p><span class="btn" style="margin-top:38px">{e(s["botao"])}</span>'
    return f'<div class="s st"><div class="in" style="top:{270 if s.get("fotos") else 235}px">{topo}</div>{logo(top=160)}{corpo}</div>'


def main(path):
    c = json.load(open(path, encoding="utf-8"))
    jobs = [(slide(s, i, len(c.get("slides", []))), 1350, f"{c['saida']}-{i}.jpg") for i, s in enumerate(c.get("slides", []), 1)]
    if c.get("story"):
        jobs.append((story(c["story"]), 1920, c["story"]["ficheiro"]))
    tmp = os.path.join(ROOT, ".revista.html")
    with sync_playwright() as p:
        br = p.chromium.launch()
        for corpo, h, out in jobs:
            open(tmp, "w", encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{corpo}')
            pg = br.new_page(viewport={"width": 1080, "height": h})
            pg.goto("file://" + tmp)
            pg.evaluate("document.fonts.ready")
            dest = os.path.join(ROOT, out)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            pg.screenshot(path=dest + ".png")
            Image.open(dest + ".png").convert("RGB").save(dest, quality=91, optimize=True)
            os.remove(dest + ".png")
            pg.close()
            print("ok", out)
        br.close()
    os.remove(tmp)


if __name__ == "__main__":
    main(sys.argv[1])
