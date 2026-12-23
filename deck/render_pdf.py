"""Local PDF of the deck: python deck/render_pdf.py  (needs playwright and a Chromium)."""
import base64, json, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).parent; F = D.parent / "dashboard" / "fonts"; S = D / "source"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
face = lambda n, w, f: f"@font-face{{font-family:'{n}';font-weight:{w};src:url(data:font/woff2;base64,{b64(F / f)})}}"
css = face("Limelight", 400, "limelight-latin-400-normal.woff2") + "".join(face("Libre Franklin", w, f"libre-franklin-latin-{w}-normal.woff2") for w in (400, 600, 700))
css += "*{box-sizing:border-box}body{margin:0}h1,h2,h3,p{margin:0}section{position:relative;width:1920px;height:1080px;overflow:hidden;display:flex;flex-direction:column;break-after:page}aside{display:none}table{border-collapse:collapse}th,td{padding:.45em .6em;border-bottom:2px solid #c9d6e6;text-align:left}th{background:#e3ecf6;font-weight:600}td:nth-child(2),th:nth-child(2){text-align:right!important}@page{size:1920px 1080px;margin:0}" + (S / "deck.css").read_text()
order = json.loads((S / "deck.json").read_text())["order"]; html = "\n".join((S / "slides" / f"{i}.html").read_text() for i in order)
html = re.sub(r'src="([\w]+\.png)"', lambda m: f'src="data:image/png;base64,{b64(D / m[1])}"', html)
doc = f"<!doctype html><meta charset=utf-8><style>{css}</style>{html}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv) > 1 else None, args=["--no-sandbox"]); g = b.new_page(viewport={"width": 1920, "height": 1080}); g.set_content(doc); g.wait_for_timeout(800)
    g.pdf(path=str(D / "Do speed humps prevent injuries.pdf"), width="1920px", height="1080px", print_background=True)
    bad = g.evaluate("""()=>[...document.querySelectorAll('section')].flatMap(s=>{const r=s.getBoundingClientRect();return [...s.querySelectorAll('p,h1,h2,h3,td')].filter(e=>{const q=e.getBoundingClientRect();return q.right>r.right-60||q.bottom>r.bottom-6||e.scrollWidth>e.clientWidth+2}).map(e=>s.id+': '+e.innerText.slice(0,50))})""")
    print("overflow:", bad); b.close()
