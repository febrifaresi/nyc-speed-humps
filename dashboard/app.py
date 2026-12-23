"""Do speed humps prevent injuries? A winter walk through New York City data."""
import base64
import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

D = Path(__file__).parent
RED, BLUE, GREY, INK, GRID, PINE = "#b3202e", "#2b62ad", "#7c8aa3", "#14213d", "#d5e0ee", "#1b5e43"
st.set_page_config(page_title="NYC speed humps", page_icon="🚕", layout="wide", initial_sidebar_state="collapsed")

@st.cache_data
def load():
    j = lambda n: json.loads((D / "data" / n).read_text())
    return j("effect.json"), j("priority.json"), pd.read_csv(D / "data/candidates.csv", dtype={"segmentid": str}), pd.read_csv(D / "data/crash_links.csv")

@st.cache_data
def style():
    b = lambda p: base64.b64encode((D / p).read_bytes()).decode()
    f = lambda n, w, p: f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b('fonts/' + p)}) format('woff2')}}"
    css = f("Limelight", 400, "limelight-latin-400-normal.woff2") + "".join(f("Libre Franklin", w, f"libre-franklin-latin-{w}-normal.woff2") for w in (400, 600, 700))
    flakes = "".join(f'<i style="left:{(k*37)%100}%;animation-duration:{7+(k*5)%8}s;animation-delay:-{(k*3)%11}s;width:{3+k%4}px;height:{3+k%4}px"></i>' for k in range(34))
    return css, b("assets/street.svg"), b("assets/lights.svg"), flakes

E, P, C, L = load(); FONT, STREET, LIGHTS, FLAKES = style()
st.markdown(f"""<style>{FONT}
html,body,.stApp,.stApp p,.stApp label,.stApp li,.stApp input,.stApp button{{font-family:'Libre Franklin',Arial,sans-serif}}
.stApp h1,.stApp h2,.stApp h3{{font-family:'Limelight',Georgia,serif;font-weight:400;color:{INK};letter-spacing:0;padding:0}}
.stApp h2{{font-size:2rem;margin:.6rem 0 .3rem}} .stApp h3{{font-size:1.3rem;margin:.6rem 0 .2rem}}
header[data-testid=stHeader]{{background:transparent}} [data-testid=stMain]{{overflow-x:hidden}} .block-container{{padding:0 2.2rem 0;max-width:1320px}}
.hero{{position:relative;height:430px;margin:-16px calc(50% - 50vw) 0;overflow:hidden;background:#0b1730 url(data:image/svg+xml;base64,{STREET}) right bottom/cover no-repeat}}
.hero:after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,23,48,.82) 0,rgba(11,23,48,.6) 30%,rgba(11,23,48,0) 46%)}}
[data-testid=stAppDeployButton]{{display:none}} .tile span,.foot,.foot a{{font-family:'Libre Franklin',Arial,sans-serif}}
.hero .in{{position:absolute;left:max(2.2rem,calc(50vw - 660px + 2.2rem));top:58px;width:min(520px,82vw);z-index:2}}
.hero h1{{color:#f3f7fc!important;font-size:clamp(2.1rem,3.7vw,3.3rem);line-height:1.08;margin:0 0 1rem;text-shadow:0 2px 14px #0b1730}}
.hero p{{color:#e6eef8;font-size:1.06rem;line-height:1.5;margin:0;text-shadow:0 1px 8px #0b1730}} .hero b{{color:#ffd98a}}
.hero i{{position:absolute;top:-10px;border-radius:50%;background:#fff;opacity:.85;animation:fall linear infinite;z-index:1}}
@keyframes fall{{to{{transform:translate(26px,450px)}}}} @media (prefers-reduced-motion:reduce){{.hero i{{animation:none;display:none}}}}
.lights{{height:60px;margin:0 calc(50% - 50vw) .4rem;background:url(data:image/svg+xml;base64,{LIGHTS}) center top/auto 60px repeat-x}}
.tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:.4rem 0 1rem}} .tile{{background:#fff;border-radius:12px;border-top:6px solid {RED};padding:18px 20px;box-shadow:0 4px 16px rgba(20,33,61,.09)}}
.tile b{{display:block;font-family:'Limelight',Georgia,serif;font-weight:400;font-size:2.1rem;line-height:1.15;color:{RED}}} .tile span{{font-size:.95rem;line-height:1.42;color:#3a4a69;display:block;margin-top:6px}}
.tile.g{{border-color:{GREY}}} .tile.g b{{color:#475775}}
div[data-testid=stButtonGroup] button{{background:{PINE};border:2px solid #f3f7fc!important;box-shadow:0 0 0 2px {PINE};border-radius:6px!important;margin:3px 7px 7px 3px;padding:.4rem 1rem}}
div[data-testid=stButtonGroup] button p{{color:#f3f7fc;font-weight:700;font-size:1rem}}
div[data-testid=stButtonGroup] button[kind$=Active],div[data-testid=stButtonGroup] button[aria-checked=true]{{background:#ffd98a!important;box-shadow:0 0 0 2px #8a5a00}} div[data-testid=stButtonGroup] button[kind$=Active] p,div[data-testid=stButtonGroup] button[aria-checked=true] p{{color:{INK}!important}} div[data-testid=stButtonGroup] button:hover{{background:#24785a}}
div[data-testid=stButtonGroup] button:focus-visible{{outline:3px solid {BLUE};outline-offset:4px}}
.note{{color:#475775;font-size:.95rem;line-height:1.5;max-width:900px}} .lead{{font-size:1.08rem;line-height:1.6;max-width:900px}}
.bulbs{{background:#0f1e3c;border-radius:14px;padding:18px}} .foot{{margin:2.4rem calc(50% - 50vw) 0;background:#0f1e3c;color:#c9d9ec;padding:26px max(2.2rem,calc(50vw - 640px));font-size:.92rem;line-height:1.6}} .foot a{{color:#ffd98a}}
@media(max-width:820px){{.tiles{{grid-template-columns:1fr 1fr}} .block-container{{padding:0 1rem}} .hero{{height:520px;background-position:74% bottom;background-size:auto 300px;background-color:#0b1730}} .hero:after{{background:linear-gradient(#0b1730 0,#0b1730 43%,rgba(11,23,48,0) 60%)}} .hero .in{{top:40px;left:1rem;width:88vw}} .tile b{{font-size:1.6rem}} }}
</style>""", unsafe_allow_html=True)

pc = lambda v, d=1: f"{100*v:+.{d}f}%".replace("-", "\u2212")
rng = lambda t: f"{pc(t[1])} to {pc(t[2])}"
def tiles(rows): st.markdown('<div class="tiles">' + "".join(f'<div class="tile {c}"><b>{a}</b><span>{b}</span></div>' for a, b, c in rows) + "</div>", unsafe_allow_html=True)
def note(t): st.markdown(f'<p class="note">{t}</p>', unsafe_allow_html=True)
def lead(t): st.markdown(f'<p class="lead">{t}</p>', unsafe_allow_html=True)
def show(f, h, **k):
    f.update_layout(height=h, margin=dict(l=10, r=10, t=16, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Libre Franklin, Arial", size=14, color=INK), showlegend=False,
                    hoverlabel=dict(bgcolor="#fff", font=dict(family="Libre Franklin, Arial", color=INK)), **k)
    st.plotly_chart(f, width="stretch", config={"displayModeBar": False})

def forest(rows, h):
    f = go.Figure(); f.add_vline(x=0, line=dict(color=GREY, width=2)); n = [r[0] for r in rows]
    for c in {r[2] for r in rows}:
        q = [r for r in rows if r[2] == c]
        f.add_scatter(x=[100*r[1][0] for r in q], y=[r[0] for r in q], mode="markers", marker=dict(size=12, color=c, line=dict(color="#f1f6fc", width=2)), customdata=[rng(r[1]) for r in q],
                      error_x=dict(type="data", symmetric=False, array=[100*(r[1][2]-r[1][0]) for r in q], arrayminus=[100*(r[1][0]-r[1][1]) for r in q], color=c, thickness=3, width=0), hovertemplate="%{y}<br><b>%{x:.1f}%</b> (%{customdata})<extra></extra>")
    f.update_yaxes(categoryorder="array", categoryarray=n[::-1], ticktext=[f"{r[0]}  <b>{pc(r[1][0])}</b>" for r in rows], tickvals=n, automargin=True); f.update_xaxes(ticksuffix="%", gridcolor=GRID, zeroline=False, title="Change in injury crashes")
    show(f, h)

def bulbs(dark):
    col = ["#ff6a5e", "#ffd166", "#5fd6a0", "#7dbdff", "#ffb14a"]; off = [92, 13, 74, 41, 66, 28, 57, 5, 80, 36, 19, 61][:dark]; s = ""
    for k in range(100):
        x, y = 24 + (k % 20) * 40, 30 + (k // 20) * 44
        if k % 20 == 0: s += f'<line x1="4" y1="{y-15}" x2="804" y2="{y-15}" stroke="#40557e" stroke-width="2"/>'
        s += f'<ellipse cx="{x}" cy="{y}" rx="8" ry="11" fill="#0f1e3c" stroke="#8ea3c6" stroke-width="2" stroke-dasharray="3 3"/>' if k in off else f'<circle cx="{x}" cy="{y}" r="17" fill="{col[k%5]}" opacity=".18"/><ellipse cx="{x}" cy="{y}" rx="8" ry="11" fill="{col[k%5]}"/>'
    st.markdown(f'<div class="bulbs"><svg viewBox="0 0 808 230" width="100%" role="img" aria-label="100 bulbs, {dark} dark">{s}</svg></div>', unsafe_allow_html=True)

m = E["main|all"]
st.markdown(f"""<div class="hero">{FLAKES}<div class="in"><h1>Do speed humps prevent injuries?</h1>
<p>Yes, modestly. On 1,810 New York City blocks, injury crashes fell <b>{abs(100*m[0]):.1f}%</b> after a hump went in, compared with similar blocks nearby.</p></div></div><div class="lights"></div>""", unsafe_allow_html=True)
PAGES = ["The answer", "The evidence", "Where it works", "Who goes first", "Data and method"]
def keep_page():                                  # clicking the open page again must not close it
    if st.session_state.nav: st.session_state.page = st.session_state.nav
    else: st.session_state.nav = st.session_state.page
st.session_state.setdefault("page", PAGES[0]); st.session_state.setdefault("nav", PAGES[0])
st.segmented_control("Section", PAGES, key="nav", on_change=keep_page, label_visibility="collapsed"); page = st.session_state.page

if page == PAGES[0]:
    av, qa, qb = E["avoided_per_100_blocks_per_year"], P["queue_200"]["by_crashes"]["avoided_per_year"], P["queue_200"]["by_age"]["avoided_per_year"]
    st.markdown("## Seven bulbs go dark")
    a, b = st.columns([3, 2], gap="large")
    with a:
        bulbs(round(-100 * m[0])); note("Each bulb is one injury crash you would expect without a hump. Dark bulbs are the crashes avoided.")
    with b:
        lead(f"For every 100 injury crashes expected on and beside a block, about seven did not happen once it had a speed hump. The 95% interval runs from {abs(100*m[2]):.1f} to {abs(100*m[1]):.1f}.")
        lead("The size depends on the comparison: stricter versions give about 4%. The direction is the same in every version.")
    tiles([(f"{av[0]:.0f} fewer", f"injury crashes a year per 100 blocks with a hump ({av[1]:.0f} to {av[2]:.0f})", ""), (pc(E['main|ped'][0]), f"crashes that hurt a pedestrian ({rng(E['main|ped'])})", ""),
           (pc(E['persistence']['years_4_6'][0]), f"in years 4 to 6, so the effect lasts ({rng(E['persistence']['years_4_6'])})", ""), ("About 2×", f"the benefit when the waiting list is ordered by crashes: {qa[0]:.0f} crashes avoided a year instead of {qb[0]:.0f}, for 200 blocks (1.4× if long blocks gain less)", "")])

elif page == PAGES[1]:
    st.markdown("## Crashes dropped after the humps went in")
    w = st.radio("Count", ["All injury crashes", "Crashes that hurt a pedestrian"], horizontal=True, label_visibility="collapsed"); v = E["event|all" if w.startswith("All") else "event|ped"]
    x = ["3 years before", "2 years before", "1 year before", "1 year after", "2 years after", "3 years after"]; f = go.Figure(); f.add_hline(y=0, line=dict(color=GREY, width=2)); f.add_vline(x=2.5, line=dict(color=GREY, width=2, dash="dash"))
    f.add_scatter(x=x, y=[100*q[0] for q in v], mode="markers+text", text=[pc(q[0], 0) if abs(q[0]) >= .005 else "0%" for q in v], textposition=["middle right" if abs(q[0]) >= .005 else "top right" for q in v], textfont=dict(size=15), customdata=[rng(q) for q in v], marker=dict(size=14, color=[GREY]*3 + [RED]*3, line=dict(color="#f1f6fc", width=2)), hovertemplate="%{x}<br><b>%{y:.1f}%</b> (%{customdata})<extra></extra>")
    for i, q in enumerate(v): f.add_shape(type="line", x0=i, x1=i, y0=100*q[1], y1=100*q[2], line=dict(color=RED if i > 2 else GREY, width=4), layer="below")
    f.add_annotation(x=2.5, y=1, yref="paper", text="Hump installed", showarrow=False, xanchor="left", xshift=8, font=dict(color="#475775")); f.update_yaxes(ticksuffix="%", gridcolor=GRID, zeroline=False, title="Difference from matched blocks"); f.update_xaxes(range=[-.5, 5.6])
    show(f, 420); note("0 is the average of the three years before installation. Lines are 95% intervals.")
    st.markdown("## How well it holds up"); R = E["robustness"]
    forest([("Main result", m, RED), ("Ten controls instead of five", R["10 controls"], RED), ("Controls 300 m or more from humps", R["controls >= 300 m from humps"], RED), ("No signal change nearby", R["no signal change (LPI) in window"], RED), ("Installed 2015 to 2019", R["installs 2015-2019"], RED), ("Installed 2020 to 2023", R["installs 2020-2023"], RED),
            ("Feasible but declined controls only", R["feasible but declined only"], RED), ("Last year as the baseline", R["baseline last year only"], RED), ("Check: neighbors within 150 m", E["spillover_150m"]["all"], GREY), ("Check: fake date, two years early", E["placebo"]["main|all"], GREY)], 460)
    note("Grey rows are checks that should be near zero, and neither can be told apart from it.")
    st.markdown("## The method that failed"); h, hp, mp = E["history|all"], E["placebo"]["history|all"], E["placebo"]["main|all"]
    lead(f"Matching blocks on their past crash counts gave a bigger effect, {pc(h[0])}. But with a fake install date two years too early it still “found” {pc(hp[0])}, so the method was creating the drop. It was rejected. The method used here gives {pc(mp[0])} on the same test ({rng(mp)}).")

elif page == PAGES[2]:
    st.markdown("## Short blocks show the larger drop"); T, dfr = E["heterogeneity"], E["het_difference"]
    lead("These splits were explored after the main result, so treat them as leads for a follow-up study.")
    forest([(f"{n} ({T[k]['n']:,} blocks)", T[k]["effect"], c) for n, k, c in (("Short, under 174 m", "short block", RED), ("Long", "long block", RED), ("Queens", "Queens", BLUE), ("Bronx", "Bronx", BLUE), ("Manhattan", "Manhattan", BLUE), ("Brooklyn", "Brooklyn", BLUE), ("One-way", "one-way", GREY), ("Two-way", "two-way", GREY), ("One hump", "one hump", GREY), ("Two or more humps", "two or more humps", GREY), ("Quiet area", "quiet area", GREY), ("Busy area", "busy area", GREY))], 520)
    note(f"Red: block length, p = {dfr['long vs short block']['p']:.3f} before correcting for several splits. Blue: boroughs; the split was noticed after seeing the results. Grey: no clear difference. Staten Island is left out: 133 blocks give an interval from {pc(T['Staten Island']['effect'][1],0)} to {pc(T['Staten Island']['effect'][2],0)}.")

elif page == PAGES[3]:
    st.markdown("## Plan the next round of humps")
    lead("Pick a budget and a rule. The map shows which blocks would get a hump, and how many injury crashes that should avoid each year.")
    c1, c2, c3, c4 = st.columns([1.2, 1.3, 1.3, 1.3], gap="medium")
    pool = c1.selectbox("Which blocks", ["Waiting list", "All feasible blocks"]); rule = c2.selectbox("Order by", ["Most crashes in 3 years", "Oldest request first"]); bo = c3.multiselect("Borough", sorted(C.geoboroughname.unique()), placeholder="All boroughs")
    d = C[~C.beyond_study]; d = d[d.status_group.eq("Waiting list")] if pool == "Waiting list" else d; d = d[d.geoboroughname.isin(bo)] if bo else d
    top = min(500, len(d)); n = c4.slider("Number of blocks", 1, max(top, 2), min(200, top)) if top > 1 else top
    def pick(rule): return (d.sort_values(["past3", "expected_yr"], ascending=False) if rule.startswith("Most") else d.sort_values(["requested", "segmentid"])).head(n)
    def gain(s):
        if not len(s): return 0, 0, 0
        k = L[L.block.isin(s.block)].crash.nunique() / max(s.past3.sum(), 1); t = s.expected_yr.sum() * k          # shared corners counted once
        return tuple(-v * t for v in (m[0], m[2], m[1]))
    s = pick(rule); g, o = gain(s), gain(pick("Oldest request first" if rule.startswith("Most") else "Most crashes in 3 years"))
    other = "with the oldest requests first" if rule.startswith("Most") else "with the most crashes first"
    tiles([(f"{g[0]:.1f} a year", f"injury crashes avoided ({g[1]:.1f} to {g[2]:.1f})", ""), (f"{o[0]:.1f} a year", f"for the same number of blocks {other}", "g"), (f"{s.past3.mean() if len(s) else 0:.1f}", "injury crashes per chosen block in the last 3 years", "g"), (f"{len(s):,} of {len(d):,}", "blocks chosen from this list", "g")])
    f = go.Figure(); r = d[~d.segmentid.isin(s.segmentid)]
    for q, c, z, nm in ((r, "#8fa3c2", 6, "Not chosen"), (s, RED, 9, "Chosen")):
        t = q.on_street + ", " + q.fromstreet + " to " + q.tostreet
        f.add_scattermap(lat=(q.lat1 + q.lat2) / 2, lon=(q.lon1 + q.lon2) / 2, mode="markers", marker=dict(size=z, color=c, opacity=.9 if nm == "Chosen" else .55), name=nm, text=t, customdata=q[["past3", "requested", "status_group"]], hovertemplate="<b>%{text}</b><br>%{customdata[0]} injury crashes in 3 years<br>Requested %{customdata[1]}<br>%{customdata[2]}<extra>" + nm + "</extra>")
    show(f, 520, map=dict(style="carto-positron", center=dict(lat=40.70, lon=-73.96), zoom=9.4)); note("Red: chosen. Grey-blue: also feasible, not chosen. Hover over a dot for the block.")
    t = s[["on_street", "fromstreet", "tostreet", "geoboroughname", "past3", "ped3", "requested", "status_group"]].rename(columns=dict(on_street="Street", fromstreet="From", tostreet="To", geoboroughname="Borough", past3="Injury crashes, 3 yr", ped3="Pedestrian, 3 yr", requested="Requested", status_group="Status"))
    st.dataframe(t, hide_index=True, width="stretch", height=330, column_config={"Injury crashes, 3 yr": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=21)})
    st.download_button("Download this list (CSV)", t.to_csv(index=False), "speed_hump_priority.csv", "text/csv")
    note("This is a list to check, not to build from. It assumes the average effect holds for every block. If long blocks gain less, as the exploratory split suggests, ordering 200 waiting-list blocks by crashes gives about 1.4 times the benefit, not twice. Also, feasibility decisions can be years old. Closed requests need a fresh review of why they were closed. 77 parkways and very busy blocks fall outside the study range and are left out.")
    st.markdown("## Why a simple count is enough"); q = P["backtest"]["2023-12"]["rules"]
    bars = [("Most crashes in last 3 years", "most crashes in last 3 years", RED), ("Poisson regression", "Poisson regression", BLUE), ("Gradient boosting", "gradient boosting", BLUE), ("Random order", "random order", GREY), ("Oldest request first", "oldest request first", GREY)]
    f = go.Figure(go.Bar(y=[b[0] for b in bars], x=[q[b[1]]["300"] for b in bars], orientation="h", marker=dict(color=[b[2] for b in bars], cornerradius=5), text=[f"{q[b[1]]['300']:,.0f}" for b in bars], textposition="outside", width=.62, hovertemplate="%{y}: <b>%{x:,.0f}</b><extra></extra>"))
    f.update_yaxes(autorange="reversed", automargin=True); f.update_xaxes(gridcolor=GRID, range=[0, 3500], title="Injury crashes near the 300 blocks chosen"); show(f, 300)
    note("Each rule chose 300 blocks as of December 2023, using only what was known then. The bars count what happened there from December 2023 to November 2026. Machine learning adds nothing over counting.")

else:
    st.markdown("## The trap in the data")
    lead("The file has 9,978 rows with an install date, but only 4,388 of those blocks were marked feasible. The date belongs to the project, and one project often covers several blocks. Taking every dated row as a hump labels thousands of blocks wrongly. My own first test made this mistake.")
    st.markdown("## How the comparison works")
    st.markdown(f"""
- **Blocks with a hump:** 1,810, installed July 2015 to November 2023.
- **Comparison blocks:** five for each, from the same borough and traffic direction, nearest in place and length (median {E['n']['median_distance_m']:.0f} m away). They asked for a hump and did not have one during the study window.
- **Window:** three years before against three years after, in the same calendar months.
- **Crashes counted:** those with an injury or death within 20 meters of the block, corners included.
- **Intervals:** resampling 2 km squares of the city, because neighboring blocks share corners.""")
    st.markdown("## Limits")
    st.markdown("""
- Hump locations were not chosen at random. Speed cameras and other street changes are not in the model.
- About 9.5% of injury crashes have no usable location.
- Few crashes are recorded mid-block, so the result includes some traffic from cross streets.""")
    st.markdown("## Sources")
    st.markdown("""NYC Open Data, downloaded 23 December 2026: [Speed Reducer Tracking System](https://data.cityofnewyork.us/d/9n6h-pt9g), [Motor Vehicle Collisions](https://data.cityofnewyork.us/d/h9gi-nx95), [Leading Pedestrian Interval Signals](https://data.cityofnewyork.us/d/xc4v-ntf4).""")

st.markdown('<div class="foot">Febri Faresi, December 2026. <a href="https://github.com/febrifaresi/nyc-speed-humps">Code and notebooks on GitHub</a>. Independent project, not affiliated with the City of New York.</div>', unsafe_allow_html=True)
