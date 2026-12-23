"""Original illustration: a snowy New York side street at night, with a speed hump. Pure SVG."""
import random
from config import ROOT
C = dict(sky0="#0b1730", sky1="#1d3b6b", sky2="#4a6fa5", far="#17305a", mid="#122547", snow="#f3f7fc", shade="#c9d9ec", win="#ffd98a",
         brass="#e0a93b", pine="#1b5e43", pine2="#2a7d5a", red="#b3202e", road="#2a3a56", road2="#22304a", ink="#0b1730")
BULBS = ["#ff5a4e", "#ffd166", "#5fd6a0", "#6db7ff", "#ffb14a"]

def rect(x, y, w, h, f, r=0, o=1): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" rx="{r}" opacity="{o}"/>'
def snowcap(x, y, w, h=9):
    n = max(2, int(w / 26)); s = w / n; d = f"M{x-3:.1f},{y:.1f} q{-2},{-h} {8},{-h} L{x+w-5:.1f},{y-h:.1f} q8,0 8,{h} "
    for i in range(n): d += f"q{-s/2:.1f},{5 + (i * 7) % 6} {-s:.1f},0 "
    return f'<path d="{d}Z" fill="{C["snow"]}"/>'

def lights(x1, y1, x2, y2, sag, n, r=4.2, k=0):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 2 * sag; o = [f'<path d="M{x1},{y1} Q{mx},{my} {x2},{y2}" fill="none" stroke="#0a1226" stroke-width="2"/>']
    for i in range(1, n):
        t = i / n; x = (1-t)**2*x1 + 2*(1-t)*t*mx + t*t*x2; y = (1-t)**2*y1 + 2*(1-t)*t*my + t*t*y2; c = BULBS[(i + k) % 5]
        o.append(f'<circle cx="{x:.1f}" cy="{y+6:.1f}" r="{r*2.6:.1f}" fill="{c}" opacity=".22"/><ellipse cx="{x:.1f}" cy="{y+6:.1f}" rx="{r*.8:.1f}" ry="{r*1.15:.1f}" fill="{c}"/>')
    return "".join(o)

def wreath(x, y, r):
    o = [f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{C["pine2"]}" stroke-width="{r*.55:.1f}"/>']
    o += [f'<circle cx="{x + r*a:.1f}" cy="{y + r*b:.1f}" r="{r*.17:.1f}" fill="#ff5a4e"/>' for a, b in ((.9, -.4), (-.9, -.3), (.55, .8), (-.6, .75), (0, -1))]
    return "".join(o) + f'<path d="M{x},{y+r} l{-r*.6},{r*.45} l0,{-r*.7}Z M{x},{y+r} l{r*.6},{r*.45} l0,{-r*.7}Z" fill="{C["red"]}"/>'

def brownstone(x, base, w, h, col, dark, rnd):
    y = base - h; o = [rect(x, y, w, h, col), rect(x, y, w, 14, dark), rect(x - 4, y - 6, w + 8, 9, dark), snowcap(x - 4, y - 5, w + 8)]
    cols, ww = 3, w * .17; gap = (w - cols * ww) / (cols + 1); fl = (h - 118) / 3
    for f in range(3):
        for c in range(cols):
            wx, wy, wh = x + gap + c * (ww + gap), y + 30 + f * fl, fl * .64; lit = rnd.random() < .68
            o += [rect(wx - 4, wy - 7, ww + 8, 7, dark), rect(wx, wy, ww, wh, C["win"] if lit else "#24395f"), rect(wx + ww/2 - 1, wy, 2, wh, dark), rect(wx, wy + wh/2 - 1, ww, 2, dark),
                  rect(wx - 5, wy + wh, ww + 10, 5, dark), f'<ellipse cx="{wx+ww/2:.1f}" cy="{wy+wh:.1f}" rx="{ww/2+5:.1f}" ry="3.6" fill="{C["snow"]}"/>']
            if lit and f == 1 and c == 1: o.append(wreath(wx + ww/2, wy + wh*.45, ww*.27))
    dx, dw, dh = x + w * .60, w * .22, 74; dy = base - 34 - dh
    o += [rect(dx - 7, dy - 11, dw + 14, dh + 11, dark), rect(dx, dy, dw, dh, C["pine"]), rect(dx + 5, dy + 6, dw - 10, 20, C["win"], 2), wreath(dx + dw/2, dy + 42, dw*.25), snowcap(dx - 9, dy - 10, dw + 18, 7)]
    for i in range(4): o += [rect(dx - 8 - i*6, base - 34 + i * 8.5, dw + 16 + i*12, 8.5, dark), rect(dx - 8 - i*6, base - 35 + i * 8.5, dw + 16 + i*12, 3.4, C["snow"], 1.5)]
    bx = x + w * .1; o += [rect(bx, base - 78, w * .36, 42, C["win"]), rect(bx + w*.18 - 1, base - 78, 2, 42, dark), rect(bx - 4, base - 36, w*.36 + 8, 5, dark), snowcap(bx - 4, base - 35, w*.36 + 8, 6)]
    return "".join(o)

def tree(x, base, h):
    o = [rect(x - h*.04, base - h*.1, h*.08, h*.1, "#4b3524")]
    for i, (a, b, w) in enumerate(((.08, .5, .3), (.32, .72, .23), (.56, .97, .155))):
        o.append(f'<path d="M{x-w*h:.1f},{base-a*h:.1f} L{x},{base-b*h:.1f} L{x+w*h:.1f},{base-a*h:.1f} Q{x},{base-(a-.05)*h:.1f} {x-w*h:.1f},{base-a*h:.1f}Z" fill="{C["pine"] if i%2 else C["pine2"]}"/>')
        o.append(f'<path d="M{x-w*h*.36:.1f},{base-(a+(b-a)*.64)*h:.1f} L{x},{base-b*h:.1f} L{x+w*h*.36:.1f},{base-(a+(b-a)*.64)*h:.1f} q{-w*h*.18:.1f},{h*.03:.1f} {-w*h*.36:.1f},0 q{-w*h*.18:.1f},{h*.03:.1f} {-w*h*.36:.1f},0Z" fill="{C["snow"]}"/>')
        for j in range(5 - i): o.append(f'<circle cx="{x - w*h*.68 + j*w*h*1.36/(4-i):.1f}" cy="{base-(a+.045+.018*(j%2))*h:.1f}" r="{h*.016:.1f}" fill="{BULBS[(i*2+j)%5]}"/>')
    return "".join(o) + f'<circle cx="{x}" cy="{base-.985*h:.1f}" r="{h*.075:.1f}" fill="{C["brass"]}" opacity=".3"/><path d="M{x},{base-1.04*h:.1f} l{h*.018:.1f},{h*.04:.1f} l{h*.04:.1f},{h*.005:.1f} l{-h*.03:.1f},{h*.027:.1f} l{h*.01:.1f},{h*.04:.1f} l{-h*.038:.1f},{-h*.022:.1f} l{-h*.038:.1f},{h*.022:.1f} l{h*.01:.1f},{-h*.04:.1f} l{-h*.03:.1f},{-h*.027:.1f} l{h*.04:.1f},{-h*.005:.1f}Z" fill="{C["win"]}"/>'

def lamp(x, base, h=190):
    return (f'<circle cx="{x}" cy="{base-h-10}" r="58" fill="{C["win"]}" opacity=".13"/><circle cx="{x}" cy="{base-h-10}" r="30" fill="{C["win"]}" opacity=".2"/>' + rect(x-3, base-h, 6, h, C["ink"]) + rect(x-8, base-16, 16, 16, C["ink"], 2)
            + f'<path d="M{x-10},{base-h} L{x-13},{base-h-24} L{x+13},{base-h-24} L{x+10},{base-h}Z" fill="{C["win"]}"/>' + rect(x-15, base-h-29, 30, 6, C["ink"], 2) + snowcap(x-15, base-h-28, 30, 7) + wreath(x, base-h+34, 11))

def cab(x, y, s):
    y0 = y
    return f'''<g transform="translate({x},{y0}) scale({s})"><path d="M168,-24 L330,-34 L330,0 L168,-14Z" fill="{C['win']}" opacity=".25"/>
<path d="M4,-14 q0,-24 26,-27 l20,-3 q14,-26 36,-26 h26 q20,0 34,26 q22,2 24,18 v14 q0,5 -6,5 H10 q-6,0 -6,-7Z" fill="#f2b52c"/>
<path d="M58,-44 q10,-19 25,-19 h10 v19Z M98,-63 h12 q14,0 25,19 h-37Z" fill="#bcd6f2"/><rect x="84" y="-82" width="28" height="11" rx="2" fill="{C['snow']}"/><path d="M62,-66 q30,-12 72,0 q-10,-9 -36,-9 q-26,0 -36,9Z" fill="{C['snow']}"/>
<rect x="6" y="-28" width="162" height="4" fill="{C['ink']}" opacity=".75"/><rect x="160" y="-24" width="10" height="7" rx="2" fill="#fff3c9"/><rect x="3" y="-24" width="6" height="8" rx="2" fill="#ff5a4e"/>
<circle cx="40" cy="-6" r="15" fill="{C['ink']}"/><circle cx="40" cy="-6" r="6.5" fill="{C['shade']}"/><circle cx="136" cy="-6" r="15" fill="{C['ink']}"/><circle cx="136" cy="-6" r="6.5" fill="{C['shade']}"/></g>'''

def scene(W, H, seed=4, base_frac=.76, flakes=150, left_clear=0):
    """left_clear: leave the first px of the row as open night sky so a title can sit there."""
    rnd = random.Random(seed); base = H * base_frac; o = []
    o.append(f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["sky0"]}"/><stop offset=".6" stop-color="{C["sky1"]}"/><stop offset="1" stop-color="{C["sky2"]}"/></linearGradient></defs>' + rect(0, 0, W, H, "url(#s)"))
    x = -20
    while x < W:                                                     # far skyline
        w, h = rnd.randint(46, 104), rnd.randint(int(H*.22), int(H*(.5 if left_clear else .66))); y = base - h; o.append(rect(x, y, w, h, C["far"]))
        if rnd.random() < .35: o += [rect(x + w*.2, y - 26, w*.6, 26, C["far"]), rect(x + w*.36, y - 48, w*.28, 22, C["far"]), rect(x + w/2 - 1.5, y - 84, 3, 36, C["far"])]
        for _ in range(int(h / 22)): o.append(rect(x + 7 + rnd.randint(0, max(1, (w-20)//11))*11, y + 12 + rnd.randint(0, h//16)*15, 4.5, 7, C["win"], 0, .5))
        x += w + rnd.randint(-6, 8)
    pal = [("#8a3f36", "#5f2a26"), ("#6f4a3a", "#4b3128"), ("#a35443", "#6f372d"), ("#7a5146", "#523530"), ("#94483a", "#653026")]
    x, k, xs = left_clear, 0, []
    while x < W:
        w, h = rnd.choice([168, 180, 194]), rnd.choice([.50, .54, .58]) * H; h = min(max(h, 330), 460); a, d = pal[k % 5]; o.append(brownstone(x, base, w, h, a, d, rnd)); xs.append((x, w, h)); x += w + 2; k += 1
    o.append(rect(0, base - 3, W, 30, C["snow"])); o.append(f'<path d="M0,{base-2} ' + "".join(f'q{30},{-7-(i*5)%7} 60,0 ' for i in range(int(W/60)+1)) + f'V{base+10} H0Z" fill="{C["snow"]}"/>'); o.append(rect(0, base + 20, W, 9, C["shade"]))
    o.append(rect(0, base + 29, W, H - base, C["road"])); 
    for i in range(int(W / 120) + 1): o.append(rect(i * 120 + 20, base + 29 + (H - base - 29) * .8, 62, 5, C["shade"], 2, .55))
    hx, hy = left_clear + (W - left_clear) * .57, base + 29 + (H - base - 29) * .62                        # the hump
    o.append(f'<path d="M{hx-125},{hy+3} Q{hx},{hy+16} {hx+125},{hy+3} L{hx+110},{hy} H{hx-110}Z" fill="{C["ink"]}" opacity=".35"/><path d="M{hx-125},{hy+4} C{hx-70},{hy} {hx-60},{hy-40} {hx},{hy-40} C{hx+60},{hy-40} {hx+70},{hy} {hx+125},{hy+4}Z" fill="#6f86ad"/><path d="M{hx-62},{hy-24} C{hx-40},{hy-37} {hx-24},{hy-40} {hx},{hy-40} C{hx+24},{hy-40} {hx+40},{hy-37} {hx+62},{hy-24} C{hx+34},{hy-34} {hx-34},{hy-34} {hx-62},{hy-24}Z" fill="{C["snow"]}"/>' + "".join(f'<path d="M{hx+q-8},{hy-4} L{hx+q+8},{hy-4} L{hx+q},{hy-e}Z" fill="{C["snow"]}"/>' for q, e in ((-56, 17), (-28, 27), (0, 30), (28, 27), (56, 17))))
    o.append(cab(hx - 370, hy + 4, 1.12))
    L = [left_clear + (W - left_clear) * q for q in (.03, .36, .70, .985)]
    for a, z, i in zip(L, L[1:], range(3)): o.append(lights(a, base - 172, z, base - 172, 34, 17, 4.6, i))
    o += [lamp(q, base + 6) for q in L]; o.append(tree(left_clear + (W - left_clear) * .845, base + 14, 215))
    for _ in range(flakes): o.append(f'<circle cx="{rnd.uniform(0,W):.0f}" cy="{rnd.uniform(0,H):.0f}" r="{rnd.choice([1.2,1.6,2.1,2.8])}" fill="#fff" opacity="{rnd.uniform(.35,.9):.2f}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Snowy New York street at night with a yellow cab reaching a speed hump">' + "".join(o) + "</svg>"

def footer(W=1920, H=230, night=False, seed=11):
    """Low skyline with a snowdrift, for the foot of a slide."""
    rnd = random.Random(seed); a, d, w_, o = ("#1a2f5a", "#24407a", C["win"], .75) if night else ("#dfe9f5", "#d0deee", "#f7e3b0", 1); s = []; x = -10
    while x < W:
        w, h = rnd.randint(60, 130), rnd.randint(60, 165); y = H - 30 - h; c = a if rnd.random() < .5 else d; s.append(rect(x, y, w, h, c))
        if rnd.random() < .3 and h < 130: s += [rect(x + w*.25, y - 16, w*.5, 16, c), rect(x + w/2 - 1.5, y - 44, 3, 30, c)]
        s.append(snowcap(x, y, w, 6))
        for _ in range(int(h / 14)): s.append(rect(x + 9 + rnd.randint(0, max(1, (w-24)//14))*14, y + 14 + rnd.randint(0, max(1, h//20))*17, 6, 9, w_, 0, o))
        x += w + rnd.randint(-4, 14)
    g = "#f3f7fc" if night else "#ffffff"
    s.append(f'<path d="M0,{H-62} C200,{H-92} 420,{H-34} 700,{H-60} S1180,{H-88} 1400,{H-58} S1760,{H-38} 1920,{H-72} V{H} H0Z" fill="{g if not night else "#dbe6f4"}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(s) + "</svg>"

if __name__ == "__main__":
    a = ROOT / "dashboard" / "assets"; a.mkdir(parents=True, exist_ok=True)
    (a / "street.svg").write_text(scene(1600, 640, left_clear=640)); strip = "".join(lights(q * 480 - 20, -8, q * 480 + 480 - 20, -8, 40, 13, 6.5, q) for q in range(5))
    (ROOT / "deck" / "lights.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 90">{strip}</svg>'); (ROOT / "dashboard" / "assets" / "lights.svg").write_text((ROOT / "deck" / "lights.svg").read_text())
    (ROOT / "deck" / "foot_day.svg").write_text(footer()); (ROOT / "deck" / "foot_night.svg").write_text(footer(night=True, seed=5))
    (ROOT / "deck" / "cover.svg").write_text(scene(1920, 1080, left_clear=0, base_frac=.8, flakes=220))
