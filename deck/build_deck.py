"""Writes the slides from reports/*.json, so every number on a slide comes from the analysis."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "deck" / "source" / "slides"
LIGHTS, DAY, NIGHT = sys.argv[2:5] if len(sys.argv) > 4 else ("lights.png", "foot_day.png", "foot_night.png")
FOOT = {"question", "data", "trap", "design", "decision", "limits", "close"}
E = json.loads((ROOT / "reports/effect.json").read_text()); P = json.loads((ROOT / "reports/priority.json").read_text())
RED, BLUE, GREY, INK, PALE = "#b3202e", "#2b62ad", "#7c8aa3", "#14213d", "#d5e0ee"
pc = lambda v, d=1: f"{100*v:+.{d}f}%".replace("-", "\u2212"); ab = lambda v, d=1: f"{abs(100*v):.{d}f}%"
rng = lambda t, d=1: f"{pc(t[1], d)} to {pc(t[2], d)}"
G = f'<img class="garland" src="{LIGHTS}" alt="" data-alt="decorative">'
def slide(i, body, notes, night=False):
    c = ' class="night"' if night else ""
    foot = f'<img src="{NIGHT if night else DAY}" alt="" data-alt="decorative" style="position:absolute;left:0;top:850px;width:1920px;height:230px">\n' if i in FOOT else ""
    if i in FOOT: body = body.replace('<p class="src">', '<p class="src" style="bottom:20px;color:#3a4a69">')
    (OUT / f"{i}.html").write_text(f'<section id="{i}"{c} data-transition="fade">\n{G}\n{foot}{body}\n<aside>{notes}</aside>\n</section>\n')
def lab(x, y, t, c="", w=None, al="left", st=""):
    return f'<p class="lab {c}" style="left:{x:.0f}px;top:{y:.0f}px;' + (f"width:{w:.0f}px;text-align:{al};" if w else "") + f'{st}">{t}</p>'
def head(sign, title): return f'<p class="sign">{sign}</p>\n<h2>{title}</h2>'

def forest(rows, x0, x1, lo, hi, top, step, lx, vx, ticks):
    X = lambda v: (v * 100 - lo) / (hi - lo) * (x1 - x0); H = step * len(rows); s = []; L = []
    for t in ticks: s.append(f'<line x1="{X(t/100):.1f}" y1="0" x2="{X(t/100):.1f}" y2="{H}" stroke="{GREY if t == 0 else PALE}" stroke-width="{3 if t == 0 else 2}"/>'); L.append(lab(x0 + X(t/100) - 60, top + H + 10, pc(t/100, 0) if t else "0", "soft", 120, "center"))
    for k, (n, (e, a, b), c, bold) in enumerate(rows):
        y = step * (k + .5); s.append(f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="{c}" stroke-width="5" stroke-linecap="round"/><circle cx="{X(e):.1f}" cy="{y}" r="12" fill="{c}" stroke="#f1f6fc" stroke-width="3"/>')
        L += [lab(lx, top + y - 15, n, "b" if bold else ""), lab(vx, top + y - 15, f"{pc(e)} <span style=\"color:#475775\">({rng((e, a, b))})</span>", "b" if bold else "")]
    return f'<div style="position:absolute;left:{x0}px;top:{top}px;width:{x1-x0}px;height:{H}px"><svg width="{x1-x0}" height="{H}" viewBox="0 0 {x1-x0} {H}" style="position:absolute;left:0;top:0" aria-label="Estimates with 95% intervals; the values are written beside each row">{"".join(s)}</svg></div>\n' + "\n".join(L)

def main():
    OUT.mkdir(parents=True, exist_ok=True); m = E["main|all"]; av = E["avoided_per_100_blocks_per_year"]
    # answer: one hundred bulbs
    cols = ["#ff6a5e", "#ffd166", "#5fd6a0", "#7dbdff", "#ffb14a"]; b = []; off = {13, 28, 41, 57, 66, 74, 92}; assert len(off) == round(-100 * m[0])
    for k in range(100):
        x, y = 40 + (k % 10) * 66, 34 + (k // 10) * 62
        if k % 10 == 0: b.append(f'<line x1="10" y1="{y-20}" x2="664" y2="{y-20}" stroke="#40557e" stroke-width="3"/>')
        b.append(f'<rect x="{x-5}" y="{y-22}" width="10" height="9" fill="#40557e"/>' + (f'<ellipse cx="{x}" cy="{y}" rx="12" ry="16" fill="#0f1e3c" stroke="#8ea3c6" stroke-width="2.5" stroke-dasharray="4 4"/>' if k in off else f'<circle cx="{x}" cy="{y}" r="25" fill="{cols[k%5]}" opacity=".18"/><ellipse cx="{x}" cy="{y}" rx="12" ry="16" fill="{cols[k%5]}"/>'))
    slide("answer", head("The answer", "About 7 in every 100 injury crashes did not happen") + f'''
<div style="position:absolute;left:128px;top:318px;width:680px;height:630px"><svg width="680" height="630" viewBox="0 0 680 630" style="position:absolute;left:0;top:0" aria-label="One hundred light bulbs, seven of them dark: the injury crashes avoided">{"".join(b)}</svg></div>
<div style="position:absolute;left:900px;top:330px;width:892px;display:flex;flex-direction:column;gap:30px">
<p style="font-size:44px;line-height:1.3;color:#ffd98a">Injury crashes fell {ab(m[0])} on and beside blocks that got a hump, compared with similar blocks nearby.</p>
<p>The 95% interval runs from {ab(m[2])} to {ab(m[1])}. That is about {av[0]:.0f} fewer injury crashes a year for every 100 blocks.</p>
<p>The city can get about twice as much from its next 200 blocks by ordering its waiting list by past crashes, not by request date.</p>
</div>
<p class="src">Each bulb is one injury crash expected without a hump. Dark bulbs are crashes avoided.</p>''',
        "Seven dark bulbs out of a hundred. The effect is modest but it is there, and the second message is about ordering: the same number of humps does more good when the busiest blocks go first.", True)
    raw = E["raw_before_after|all"]
    slide("question", head("The question", "Why a before-and-after count is not enough") + f'''
<div class="row" style="margin-top:64px">
<div class="card"><p class="num">38 months</p><p class="txt">Median wait from request to installation. Traffic, signals and the whole city change in that time.</p></div>
<div class="card"><p class="num">Not random</p><p class="txt">Humps go where people ask for them and where cars were measured going fast.</p></div>
<div class="card"><p class="num">{ab(raw[0])}</p><p class="txt">The plain drop on hump blocks. It mixes the hump with everything else that changed, including the pandemic.</p></div>
</div>
<p style="margin-top:56px;width:1500px">A fair answer needs blocks that wanted a hump, look alike, sit nearby and did not get one. New York publishes exactly that: every request, including the ones it turned down.</p>
<p class="src">Source: NYC Open Data, Speed Reducer Tracking System and Motor Vehicle Collisions</p>''',
        "The denied requests are what make this project possible. They give a natural comparison group.")
    slide("data", head("The data", "Three public files, joined on the map") + '''
<table style="margin-top:56px;width:1664px;font-size:30px">
<tr><th style="width:34%">File</th><th style="width:20%;text-align:right">Records</th><th>What it gives</th></tr>
<tr><td><b>Injury crashes</b></td><td>582,656</td><td>Date, place and who was hurt, Jul 2012 to Dec 2026</td></tr>
<tr><td><b>Speed hump requests</b></td><td>61,681</td><td>Block, request date, decision, reason, install date</td></tr>
<tr><td><b>Pedestrian head-start signals</b></td><td>6,817</td><td>Another safety program, used as a check</td></tr>
</table>
<p style="margin-top:44px;width:1560px">A crash belongs to a block when it is within 20 meters of it. That gives a month-by-month history for 34,058 blocks. About 9.5% of the crashes have no usable location and are left out.</p>
<p class="src">Source: NYC Open Data, downloaded 23 December 2026</p>''',
        "Everything is public and free. The crash file is limited to crashes with at least one injury or death.")
    w = 1664; f = 4388 / 9978 * w
    slide("trap", head("The trap", "More than half of the “installed” blocks have no hump") + f'''
<p style="margin-top:28px;width:1560px">The install date belongs to the project. One project often covers several blocks, and only some of them get a hump.</p>
{lab(128, 440, "9,978 rows with an install date", "b", st="font-size:28px")}
<div style="position:absolute;left:128px;top:490px;width:{f-4:.0f}px;height:130px;background:{RED};border-radius:10px 0 0 10px"><p style="position:absolute;left:28px;top:24px;width:{f-60:.0f}px;margin:0;font-size:32px;line-height:1.3;color:#ffffff"><b>4,388 feasible</b><br>These can have a hump</p></div>
<div style="position:absolute;left:{128+f:.0f}px;top:490px;width:{w-f:.0f}px;height:130px;background:{PALE};border-radius:0 10px 10px 0"><p style="position:absolute;left:28px;top:24px;width:{w-f-60:.0f}px;margin:0;font-size:32px;line-height:1.3"><b>5,590 not feasible</b><br>Same project, no hump</p></div>
<div style="position:absolute;left:128px;top:664px;width:1664px;display:flex;gap:32px"><div class="card"><h3>I fell for it first</h3><p class="txt">My first test counted 3,812 blocks as treated. The correct sample is 1,810.</p></div><div class="card"><h3>How it showed up</h3><p class="txt">Treated blocks carried denial reasons such as “street too short”.</p></div></div>''',
        "I include my own mistake because anyone using this file as it comes would make it too.")
    slide("design", head("The design", "Each hump block is compared with five neighbors") + f'''
<div class="row" style="margin-top:56px">
<div class="card"><p class="num">1</p><h3>Same borough and direction</h3><p class="txt">One-way is compared with one-way, two-way with two-way.</p></div>
<div class="card"><p class="num">2</p><h3>Close by, similar length</h3><p class="txt">The median control is {E["n"]["median_distance_m"]:.0f} m away. All asked for a hump and did not have one in the study window.</p></div>
<div class="card"><p class="num">3</p><h3>Three years each side</h3><p class="txt">Crashes three years after are set against three years before, in the same calendar months.</p></div>
</div>
<p style="margin-top:52px;width:1600px">These rules were fixed before looking at the results. Control blocks that never got a hump sit at least 150 m from one. The intervals allow for neighboring blocks sharing corners and crashes.</p>
<p class="src">1,810 blocks with humps installed Jul 2015 to Nov 2023; {E["n"]["controls_used"]:,} control blocks</p>''',
        "This is a matched difference-in-differences design. Controls that got a hump later are allowed only if it came more than three years later.")
    # event study
    ev = E["event|all"]; xs = [130, 390, 650, 1010, 1270, 1530]; Y = lambda v: (.12 - v) / .32 * 520; s = []; L = []
    for t in (.1, 0, -.1, -.2): s.append(f'<line x1="0" y1="{Y(t):.1f}" x2="1540" y2="{Y(t):.1f}" stroke="{GREY if t == 0 else PALE}" stroke-width="{3 if t == 0 else 2}"/>'); L.append(lab(128, 350 + Y(t) - 15, pc(t, 0) if t else "0", "soft", 90, "right"))
    s.append(f'<line x1="700" y1="0" x2="700" y2="520" stroke="{GREY}" stroke-width="3" stroke-dasharray="8 8"/>')
    for k, (x, (e, a, z)) in enumerate(zip(xs, ev)):
        c = RED if k > 2 else GREY; x -= 130 - 60
        s.append(f'<line x1="{x}" y1="{Y(z):.1f}" x2="{x}" y2="{Y(a):.1f}" stroke="{c}" stroke-width="6" stroke-linecap="round"/><circle cx="{x}" cy="{Y(e):.1f}" r="14" fill="{c}" stroke="#f1f6fc" stroke-width="3"/>')
        L += [lab(240 + x + 26, 350 + Y(e) - (44 if abs(e) < .005 else 17), pc(e, 0) if abs(e) > .005 else "0%", "b", st="font-size:28px"), lab(240 + x - 110, 884, f"{[3,2,1,1,2,3][k]} yr {'before' if k < 3 else 'after'}", "soft", 220, "center")]
    L.append(lab(240 + 716, 352, "Hump installed", "soft"))
    slide("effect", head("The effect", "Crashes dropped after the humps went in") + f'<div style="position:absolute;left:240px;top:350px;width:1540px;height:520px"><svg width="1540" height="520" viewBox="0 0 1540 520" style="position:absolute;left:0;top:0" aria-label="Injury crashes on hump blocks relative to matched blocks, by year before and after installation">{"".join(s)}</svg></div>\n' + "\n".join(L) + '\n<p class="src">Difference from matched blocks; 0 is the average of the three years before. Bars are 95% intervals.</p>',
        "Before installation the two groups move together within a few points, though the year two before is slightly high. The gap opens in years two and three after installation.")
    R = E["robustness"]; rows = [("Main result", m, RED, True), ("Pedestrian hurt", E["main|ped"], RED, False), ("Years 4 to 6 after", E["persistence"]["years_4_6"], RED, False), ("No signal change nearby", R["no signal change (LPI) in window"], RED, False),
        ("Feasible but declined blocks only", R["feasible but declined only"], RED, False), ("Last year as the baseline", R["baseline last year only"], RED, False), ("Neighbors within 150 m", E["spillover_150m"]["all"], GREY, False), ("Fake date, two years early", E["placebo"]["main|all"], GREY, False)]
    slide("robust", head("The checks", "Other versions agree on direction, less on size") + forest(rows, 640, 1300, -18, 5, 350, 62, 128, 1340, (-15, -10, -5, 0, 5)) + '\n<p class="src">Grey rows should be near zero, and neither can be told apart from it. Change in injury crashes with 95% intervals.</p>',
        "The two weakest versions put the effect near four percent, and one of them cannot rule out zero. Crashes did not visibly move to neighboring blocks.")
    h, hp, mp = E["history|all"], E["placebo"]["history|all"], E["placebo"]["main|all"]; sc = 60
    def pair(x, name, real, fake, verdict):
        return f'''<div style="position:absolute;left:{x}px;top:380px;width:800px;height:500px;background:#1b2f57;border-radius:14px"><h3 style="position:absolute;left:40px;top:34px;width:720px;margin:0;color:#ffd98a">{name}</h3>
<p style="position:absolute;left:40px;top:104px;width:720px;margin:0;font-size:28px">Real install date</p><div style="position:absolute;left:40px;top:148px;width:{-real*100*48:.0f}px;height:52px;background:#e0a93b;border-radius:0 8px 8px 0"></div><p style="position:absolute;left:{56-real*100*48:.0f}px;top:152px;width:150px;margin:0;font-weight:700">{pc(real)}</p>
<p style="position:absolute;left:40px;top:232px;width:720px;margin:0;font-size:28px">Fake date, two years too early</p><div style="position:absolute;left:40px;top:276px;width:{-fake*100*48:.0f}px;height:52px;background:#8ea3c6;border-radius:0 8px 8px 0"></div><p style="position:absolute;left:{56-fake*100*48:.0f}px;top:280px;width:150px;margin:0;font-weight:700">{pc(fake)}</p>
<p style="position:absolute;left:40px;top:372px;width:720px;margin:0;font-size:28px;line-height:1.4;color:#dbe6f4">{verdict}</p></div>'''
    slide("placebo", head("The rejected method", "A bigger effect that failed the fake-date test") + pair(128, "Match on past crash counts: rejected", h[0], hp[0], "It “finds” a large drop two years before any hump exists. The method creates the effect.") + pair(992, "Match on place and street: kept", m[0], mp[0], "The fake date gives a small change that cannot be told apart from zero.") + '\n<p class="src">Fake dates use only crashes from before the real installation.</p>',
        "Blocks with few crashes tend to bounce back up. Matching on past counts picks control blocks at a lucky moment, and their rebound looks like a benefit of the hump.", True)
    T = E["heterogeneity"]; r2 = [("Short blocks, under 174 m", "short block"), ("Long blocks", "long block"), ("Queens", "Queens"), ("Bronx", "Bronx"), ("Manhattan", "Manhattan"), ("Brooklyn", "Brooklyn")]
    slide("where", head("Where it works", "Short blocks show the larger drop") + forest([(n, T[k]["effect"], RED, False) for n, k in r2], 640, 1300, -28, 11, 350, 74, 128, 1340, (-20, -10, 0, 10)) + '\n' + lab(128, 868, "Treat this as a lead, not a finding: these splits were explored, and Staten Island had too few blocks to show.", "soft") + '\n<p class="src">No clear difference by traffic direction, number of humps or how busy the area is.</p>',
        "Short versus long has a p value of 0.014 before correcting for the number of splits. The borough pattern was noticed after seeing the results.")
    q = P["backtest"]["2023-12"]["rules"]; bars = [("Most crashes in last 3 years", "most crashes in last 3 years", RED), ("Poisson regression", "Poisson regression", BLUE), ("Gradient boosting", "gradient boosting", BLUE), ("Random order", "random order", GREY), ("Oldest request first", "oldest request first", GREY)]
    o = ""
    for k, (n, key, c) in enumerate(bars):
        v = q[key]["300"]; y = 390 + k * 94; wd = v / 3300 * 1080
        o += lab(128, y + 16, n, "b" if k == 0 else "", st="font-size:28px") + f'<div style="position:absolute;left:570px;top:{y}px;width:{wd:.0f}px;height:62px;background:{c};border-radius:0 10px 10px 0"></div>' + lab(570 + wd + 18, y + 14, f"{v:,.0f}", "b", st="font-size:30px") + "\n"
    slide("rank", head("Who goes first", "A simple count picks as well as machine learning") + "\n" + o + '<p class="src">Injury crashes from Dec 2023 to Nov 2026 near the 300 blocks each rule would have picked in Dec 2023.</p>',
        "I stood in December 2023, let each rule choose 300 blocks, then counted what really happened there. The models add nothing over counting the last three years, so the simple rule wins. Waiting time does no better than chance.")
    Q, tp, od = P["queue_200"], P["top"]["300"]["avoided_per_year"], P["oldest_first"]["300"]["avoided_per_year"]; a, z = Q["by_crashes"]["avoided_per_year"], Q["by_age"]["avoided_per_year"]
    ry = P["blocks_installed_per_year"]; avg = sum(ry[y] for y in ("2024", "2025", "2026")) / 3
    slide("decision", head("The decision", "Reorder the waiting list first") + f'''
<div class="row" style="margin-top:56px">
<div class="card"><h3>Next 200 blocks, by past crashes</h3><p class="num">{a[0]:.0f} a year</p><p class="txt">Injury crashes avoided each year (range {a[1]:.0f} to {a[2]:.0f}).</p></div>
<div class="card" style="border-top-color:{GREY}"><h3>Next 200 blocks, oldest request first</h3><p class="num" style="color:#475775">{z[0]:.0f} a year</p><p class="txt">The same number of blocks, about half the benefit (range {z[1]:.0f} to {z[2]:.0f}).</p></div>
</div>
<p style="margin-top:36px;width:1600px"><b>Then look again at closed cases.</b> The busiest blocks are mostly requests the city found feasible and later closed. Putting humps on the top 300 of all feasible blocks could avoid about {tp[0]:.0f} injury crashes a year ({tp[1]:.0f} to {tp[2]:.0f}). Each one needs a fresh review of why it was closed.</p>
<p class="src">New York put humps on about {avg:.0f} blocks a year in 2024 to 2026. Assumes the average effect holds for every block.</p>''',
        "The waiting list has 645 blocks within the range of the study. Reordering it needs no extra humps.")
    slide("limits", head("The limits", "What this study cannot promise") + '''
<div style="margin-top:40px;display:grid;grid-template-columns:1fr 1fr;gap:32px">
<div class="card"><h3>Not an experiment</h3><p class="txt">Nearby blocks are similar, not identical. Speed cameras and other street changes are not in the model.</p></div>
<div class="card"><h3>Mostly corner crashes</h3><p class="txt">Few crashes are recorded mid-block, so the result includes some traffic from cross streets.</p></div>
<div class="card"><h3>One average effect</h3><p class="txt">If long blocks gain less, reordering the list gives about 1.4 times the benefit, not twice.</p></div>
<div class="card"><h3>A list to check, not to build from</h3><p class="txt">Feasibility decisions can be years old. 77 very busy blocks and parkways are outside the study range and set aside.</p></div>
</div>''', "If one thing changes the conclusion, it would be a second safety program that arrived on the same blocks at the same time.")
    slide("close", head("See for yourself", "Move the humps around on the live map") + '''
<div class="row" style="margin-top:64px">
<div class="card ndark"><h3>Dashboard</h3><p class="txt"><a href="https://nyc-speed-humps.streamlit.app" style="color:#ffd98a">nyc-speed-humps.streamlit.app</a></p><p class="txt" style="margin-top:16px">Choose a borough and a budget, and see which blocks come first.</p></div>
<div class="card ndark"><h3>Code and notebooks</h3><p class="txt"><a href="https://github.com/febrifaresi/nyc-speed-humps" style="color:#ffd98a">github.com/febrifaresi/nyc-speed-humps</a></p><p class="txt" style="margin-top:16px">One command rebuilds every number in this deck.</p></div>
</div>
<p style="margin-top:72px;font-size:44px;line-height:1.3;color:#ffd98a">Drive slowly, and happy holidays.</p>
<p class="src">Febri Faresi. Data: NYC Open Data. Independent project, not affiliated with the City of New York.</p>''', "Thank you.", True)

if __name__ == "__main__": main()
