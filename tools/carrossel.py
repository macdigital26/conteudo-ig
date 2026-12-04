"""Gera slides de carrossel 1080x1350 na identidade macdigital e renderiza para JPEG.

Uso:
    python3 tools/carrossel.py tools/carrosseis/<nome>.json

O JSON tem "saida" (ex.: "2026-12/carrossel3") e "slides" (lista de HTML interior,
com *destaque* a coral nos campos de texto). Grava <saida>-<n>.html/.jpg.
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import ROOT, CORAL, VERDE, esc, rich, asset  # noqa: E402

W, H = 1080, 1350

CSS = f"""
@font-face{{font-family:Sora;src:url('{asset('assets/fonts/sora-var.woff2')}') format('woff2');font-weight:100 900}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-400.woff2')}') format('woff2');font-weight:400}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-500.woff2')}') format('woff2');font-weight:500}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-600.woff2')}') format('woff2');font-weight:600}}
@font-face{{font-family:Inter;src:url('{asset('assets/fonts/inter-800.woff2')}') format('woff2');font-weight:800}}
*{{box-sizing:border-box}}
body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
.root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;color:#F3F0EE;font-family:Inter,sans-serif;
 background-color:#0C0C10;
 background-image:radial-gradient(circle at 92% 0%,rgba(255,82,82,.30),rgba(255,82,82,0) 45%),
  radial-gradient(circle at 0% 100%,rgba(255,82,82,.14),rgba(255,82,82,0) 40%),
  linear-gradient(rgba(255,255,255,.03) 1px,transparent 1px),
  linear-gradient(90deg,rgba(255,255,255,.03) 1px,transparent 1px);
 background-size:auto,auto,60px 60px,60px 60px;
 padding:78px 80px 150px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center;height:52px}}
.logo{{height:44px}}
.count{{font-size:24px;font-weight:600;color:#A9A4AE;border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:12px 24px}}
.content{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.pill{{align-self:flex-start;display:inline-flex;align-items:center;gap:12px;padding:12px 26px;border-radius:999px;
 border:1px solid rgba(255,82,82,.45);background:rgba(255,82,82,.10);font-size:24px;font-weight:600;color:#FFD9D9}}
.dot{{width:11px;height:11px;border-radius:999px;background:{CORAL}}}
h1{{font-family:Sora,sans-serif;font-weight:800;margin:0;letter-spacing:-3px;color:#fff;line-height:1.02}}
h2{{font-family:Sora,sans-serif;font-weight:700;margin:0;letter-spacing:-1px;color:#fff;font-size:40px;line-height:1.15}}
p{{margin:0}}
.sub{{font-size:34px;line-height:1.4;color:#A9A4AE}}
.body{{font-size:32px;line-height:1.45;color:#F3F0EE}}
.card{{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:28px;padding:38px 44px}}
.row{{display:flex;gap:30px;align-items:flex-start}}
.num{{font-family:Sora,sans-serif;font-weight:800;color:{CORAL};font-size:64px;min-width:100px;line-height:1}}
.desc{{font-size:28px;line-height:1.45;color:#A9A4AE;margin-top:10px}}
.tip{{background:{CORAL};color:#1A0707;border-radius:28px;padding:38px 44px}}
.tip b{{font-family:Sora,sans-serif;font-size:30px;letter-spacing:1px;display:block;margin-bottom:12px}}
.tip p{{font-size:32px;line-height:1.45;font-weight:500}}
.btn{{align-self:flex-start;background:{CORAL};color:#1A0707;border-radius:18px;padding:30px 46px;font-family:Sora,sans-serif;font-size:38px;font-weight:700}}
.shot{{display:block;border-radius:26px;border:2px solid rgba(255,255,255,.14);box-shadow:0 36px 80px rgba(0,0,0,.6)}}
.label{{align-self:center;font-size:24px;font-weight:600;color:#C9C4CE;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:999px;padding:12px 26px}}
.foot{{position:absolute;left:80px;right:80px;bottom:70px;display:flex;justify-content:space-between;font-size:26px;color:#A9A4AE}}
.foot .go{{color:{CORAL};font-weight:600}}
"""


def pill(t):
    return f'<div class="pill"><span class="dot"></span>{esc(t)}</div>'


def shot(src, width, rot=0, extra=""):
    return (f'<img class="shot" src="{asset(src)}" style="width:{width}px;align-self:center;'
            f'transform:rotate({rot}deg);{extra}">')


def bloco(b):
    t = b["t"]
    if t == "pill":
        return pill(b["texto"])
    if t == "h1":
        return f'<h1 style="font-size:{b.get("tamanho", 100)}px">{rich(b["texto"])}</h1>'
    if t == "sub":
        return f'<p class="sub">{rich(b["texto"])}</p>'
    if t == "body":
        return f'<p class="body">{rich(b["texto"])}</p>'
    if t == "itens":
        out = []
        for i, it in enumerate(b["itens"]):
            n = it.get("n", f"{b.get('inicio', 1) + i:02d}")
            out.append(f'<div class="card row"><span class="num">{esc(n)}</span><div><h2>{rich(it["titulo"])}</h2>'
                       f'<p class="desc">{rich(it.get("texto", ""))}</p></div></div>')
        return "".join(out)
    if t == "dica":
        return f'<div class="tip"><b>{esc(b.get("titulo", "DICA"))}</b><p>{rich(b["texto"])}</p></div>'
    if t == "img":
        return shot(b["src"], b["largura"], b.get("rot", 0))
    if t == "label":
        return f'<div class="label">{esc(b["texto"])}</div>'
    if t == "btn":
        return f'<div class="btn">{esc(b["texto"])}</div>'
    raise ValueError(t)


def slide(blocos, n, total, gap=34):
    inner = "\n".join(bloco(b) for b in blocos)
    go = '<span class="go">Desliza →</span>' if n < total else "<span></span>"
    return f"""<!doctype html><html lang="pt"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="root">
<div class="top"><img class="logo" src="{asset('assets/logo.svg')}" alt="macdigital"><span class="count">{n}/{total}</span></div>
<div class="content" style="gap:{gap}px">{inner}</div>
<div class="foot"><span>@diogomachadomkt</span>{go}</div>
</div></body></html>"""


def render(html_path, jpg_path):
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "s.png")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                        "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--window-size={W},{H}", f"--screenshot={png}", "file://" + html_path],
                       check=True, capture_output=True, timeout=120)
        Image.open(png).convert("RGB").resize((W, H)).save(jpg_path, quality=90, optimize=True)


def main(path):
    c = json.load(open(path))
    total = len(c["slides"])
    base = os.path.join(ROOT, c["saida"])
    os.makedirs(os.path.dirname(base), exist_ok=True)
    tmpdir = tempfile.mkdtemp()
    for i, s in enumerate(c["slides"], 1):
        h = os.path.join(tmpdir, f"{i}.html")
        open(h, "w").write(slide(s["blocos"], i, total, s.get("gap", 34)))
        render(h, f"{base}-{i}.jpg")
        print("ok", f"{c['saida']}-{i}.jpg")


if __name__ == "__main__":
    main(sys.argv[1])
