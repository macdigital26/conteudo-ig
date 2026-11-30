"""Gera stories 1080x1920 na identidade macdigital e renderiza-as para JPEG.

Uso:
    python3 tools/stories.py plano/semana-AAAA-MM-DD.json

Lê o plano da semana, gera um HTML por story em stories/AAAA-MM-DD.html,
renderiza com o Chrome headless e grava stories/AAAA-MM-DD.jpg.
Os caminhos de imagens no plano são relativos à raiz do repositório.
"""
import html
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
CORAL = "#FF5252"
VERDE = "#25D366"


def esc(t):
    return html.escape(t, quote=True)


def rich(t):
    """Texto com *destaque* a coral."""
    out, on = [], False
    for i, part in enumerate(esc(t).split("*")):
        if i:
            on = not on
        out.append(f'<span style="color:{CORAL}">{part}</span>' if on else part)
    return "".join(out).replace("\n", "<br>")


def asset(p):
    return "file://" + os.path.join(ROOT, p)


BASE_CSS = f"""
@font-face{{font-family:Sora;src:url('{asset('assets/fonts/sora-var.woff2')}') format('woff2');font-weight:100 900}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-400.woff2')}') format('woff2');font-weight:400}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-500.woff2')}') format('woff2');font-weight:500}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-600.woff2')}') format('woff2');font-weight:600}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-800.woff2')}') format('woff2');font-weight:800}}
*{{box-sizing:border-box}}
body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
.root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;color:#F3F0EE;font-family:Inter,sans-serif;
 background-color:#0C0C10;
 background-image:radial-gradient(circle at 88% 4%,rgba(255,82,82,.32),rgba(255,82,82,0) 38%),
  radial-gradient(circle at 0% 100%,rgba(255,82,82,.16),rgba(255,82,82,0) 40%),
  linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),
  linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
 background-size:auto,auto,60px 60px,60px 60px;
 padding:190px 80px 300px;display:flex;flex-direction:column;gap:40px}}
.content{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:44px}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.logo{{height:48px}}
.tag{{font-size:26px;font-weight:600;color:#A9A4AE;border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:12px 24px}}
.pill{{align-self:flex-start;display:inline-flex;align-items:center;gap:12px;padding:14px 28px;border-radius:999px;
 border:1px solid rgba(255,82,82,.45);background:rgba(255,82,82,.10);font-size:28px;font-weight:600;color:#FFD9D9}}
.dot{{width:13px;height:13px;border-radius:999px;background:{CORAL}}}
h1{{font-family:Sora,sans-serif;font-weight:800;margin:0;letter-spacing:-3px;color:#fff;line-height:1.02}}
p{{margin:0}}
.sub{{font-size:40px;line-height:1.4;color:#A9A4AE}}
.body{{font-size:40px;line-height:1.45;color:#F3F0EE}}
.shot{{display:block;border-radius:30px;border:2px solid rgba(255,255,255,.14);box-shadow:0 40px 90px rgba(0,0,0,.65)}}
.card{{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:30px;padding:44px 48px}}
.foot{{position:absolute;left:80px;right:80px;bottom:200px;display:flex;justify-content:space-between;font-size:30px;color:#A9A4AE}}
.btn{{align-self:flex-start;background:{CORAL};color:#1A0707;border-radius:18px;padding:32px 48px;font-family:Sora,sans-serif;font-size:42px;font-weight:700}}
.big{{font-family:Sora,sans-serif;font-weight:800;color:{CORAL};letter-spacing:-6px;line-height:.9}}
.num{{font-family:Sora,sans-serif;font-weight:800;color:{CORAL};font-size:64px;min-width:90px;line-height:1}}
.item{{display:flex;gap:28px;align-items:flex-start;font-size:40px;line-height:1.35}}
"""


def page(tag, inner, foot_right="macdigital.pt"):
    # "tag" (dia/tipo) é só para o plano interno: não aparece na imagem publicada.
    return f"""<!doctype html><html lang="pt"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head>
<body><div class="root">
<div class="top"><img class="logo" src="{asset('assets/logo.svg')}" alt="macdigital"></div>
<div class="content">{inner}</div>
</div></body></html>"""


def pill(t):
    return f'<div class="pill"><span class="dot"></span>{esc(t)}</div>'


def t_prova(s):
    img = f'<img class="shot" src="{asset(s["imagem"])}" style="width:{s.get("largura", 900)}px;align-self:center;transform:rotate(-1.5deg)">'
    return page(s.get("tag", "Resultado real"), f"""
{pill(s.get("pill", "Mensagem de um cliente"))}
<h1 style="font-size:{s.get("tamanho", 104)}px">{rich(s["titulo"])}</h1>
{img}
<p class="sub">{rich(s.get("texto", ""))}</p>""")


def t_dica(s):
    return page(s.get("tag", "Dica rápida"), f"""
{pill(s.get("pill", "Para stands automóveis"))}
<h1 style="font-size:{s.get("tamanho", 112)}px">{rich(s["titulo"])}</h1>
<div class="card"><p class="body">{rich(s["texto"])}</p></div>
<p class="sub">{rich(s.get("nota", ""))}</p>""")


def t_numero(s):
    return page(s.get("tag", "Números"), f"""
{pill(s.get("pill", "Últimos 30 dias"))}
<div class="big" style="font-size:{s.get("tamanho", 300)}px">{esc(s["valor"])}</div>
<h1 style="font-size:84px">{rich(s["titulo"])}</h1>
<p class="sub">{rich(s.get("texto", ""))}</p>""")


def t_lista(s):
    itens = "".join(
        f'<div class="item"><span class="num">{i + 1:02d}</span><span>{rich(x)}</span></div>'
        for i, x in enumerate(s["itens"]))
    return page(s.get("tag", "Bastidores"), f"""
{pill(s.get("pill", "Como trabalho"))}
<h1 style="font-size:{s.get("tamanho", 96)}px">{rich(s["titulo"])}</h1>
<div class="card" style="display:flex;flex-direction:column;gap:40px">{itens}</div>
<p class="sub">{rich(s.get("texto", ""))}</p>""")


def t_pergunta(s):
    return page(s.get("tag", "Pergunta frequente"), f"""
<div class="card" style="border-color:rgba(255,82,82,.4)"><p style="font-size:30px;font-weight:600;color:#A9A4AE;margin-bottom:18px">Perguntam-me muitas vezes:</p>
<h1 style="font-size:{s.get("tamanho", 88)}px">{rich(s["pergunta"])}</h1></div>
<p class="body" style="font-size:44px">{rich(s["resposta"])}</p>
<p class="sub">{rich(s.get("nota", ""))}</p>""")


def t_post(s):
    img = f'<img class="shot" src="{asset(s["imagem"])}" style="width:640px;align-self:center;transform:rotate(2deg)">'
    return page(s.get("tag", "Novo post"), f"""
{pill(s.get("pill", "Novo no perfil"))}
<h1 style="font-size:{s.get("tamanho", 100)}px">{rich(s["titulo"])}</h1>
{img}
<div class="btn">{esc(s.get("botao", "Vê o post no perfil"))}</div>""")


def t_resumo(s):
    itens = "".join(
        f'<div class="item"><span style="color:{VERDE};font-family:Sora;font-weight:800">✓</span><span>{rich(x)}</span></div>'
        for x in s["itens"])
    img = f'<img class="shot" src="{asset(s["imagem"])}" style="width:700px;align-self:center">' if s.get("imagem") else ""
    return page(s.get("tag", "Resumo da semana"), f"""
<h1 style="font-size:{s.get("tamanho", 100)}px">{rich(s["titulo"])}</h1>
<div class="card" style="display:flex;flex-direction:column;gap:30px">{itens}</div>
{img}
<p class="sub">{rich(s.get("texto", ""))}</p>""")


TIPOS = {"prova": t_prova, "dica": t_dica, "numero": t_numero, "lista": t_lista,
         "pergunta": t_pergunta, "post": t_post, "resumo": t_resumo}


def render(html_path, jpg_path):
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "s.png")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                        "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--window-size={W},{H}", f"--screenshot={png}", "file://" + html_path],
                       check=True, capture_output=True, timeout=120)
        Image.open(png).convert("RGB").resize((W, H)).save(jpg_path, quality=90, optimize=True)


def main(plano_path):
    plano = json.load(open(plano_path))
    os.makedirs(os.path.join(ROOT, "stories"), exist_ok=True)
    for s in plano["stories"]:
        base = os.path.join(ROOT, "stories", s["data"])
        open(base + ".html", "w").write(TIPOS[s["tipo"]](s))
        render(base + ".html", base + ".jpg")
        print("ok", s["data"], s["tipo"])


if __name__ == "__main__":
    main(sys.argv[1])
