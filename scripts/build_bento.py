"""Builds the profile bento card from live GitHub data; run daily by .github/workflows/profile.yml."""
import collections, datetime, html, json, os, sys, urllib.request

USER = os.environ.get("PROFILE_USER", "ayushi-shahi")
QUERY = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"


def fetch_stats():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    by_day = collections.Counter()
    for week in cal["weeks"]:
        for d in week["contributionDays"]:
            by_day[datetime.date.fromisoformat(d["date"]).strftime("%A")] += d["contributionCount"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    days = [(datetime.date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    grid = [[(datetime.date.fromisoformat(d["date"]), d["contributionCount"], d["contributionLevel"], d["weekday"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    return {"grid": grid, "total": cal["totalContributions"], "day": by_day.most_common(1)[0][0], "weeks": weeks[-26:], "all_weeks": weeks, "days": days}


SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
BG, LINE, INK, MUTE, DIM = "#0e1116", "#262d37", "#f2f5f8", "#9aa5b4", "#5d6878"
C = {"edu": "#8b95a5", "amazon": "#ffb020", "storyvord": "#ff6b5b", "zeko": "#4c8dff", "oss": "#3ecf8e"}
e = html.escape

def base_style(extra=""):
    return f"""<style>
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes flow{{to{{stroke-dashoffset:-20}}}}
@keyframes blink{{50%{{opacity:.25}}}}
.bar{{transform-box:fill-box;transform-origin:left center;animation:grow .9s cubic-bezier(.2,.7,.2,1) both}}
.up{{animation:up .6s ease-out both}}
.flow{{stroke-dasharray:4 6;animation:flow 1s linear infinite}}
.blink{{animation:blink 1.6s ease-in-out infinite}}
{extra}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""

def frame(w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            + base_style(extra)
            + f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="{BG}" stroke="{LINE}"/>' + body + "</svg>")


def icon(kind, cx, cy, col):
    if kind == "search":
        return f'<circle cx="{cx-1.5}" cy="{cy-1.5}" r="4.5" fill="none" stroke="{col}" stroke-width="1.8"/><line x1="{cx+2}" y1="{cy+2}" x2="{cx+5.5}" y2="{cy+5.5}" stroke="{col}" stroke-width="2" stroke-linecap="round"/>'
    if kind == "graph":
        pts = [(cx, cy-5), (cx-5, cy+4), (cx+5, cy+4)]
        lines = "".join(f'<line x1="{pts[0][0]}" y1="{pts[0][1]}" x2="{q[0]}" y2="{q[1]}" stroke="{col}" stroke-width="1.4"/>' for q in pts[1:])
        return lines + "".join(f'<circle cx="{px}" cy="{py}" r="2.3" fill="{col}"/>' for px, py in pts)
    if kind == "card":
        return f'<rect x="{cx-6}" y="{cy-4.5}" width="12" height="9" rx="2" fill="none" stroke="{col}" stroke-width="1.6"/><line x1="{cx-6}" y1="{cy-1}" x2="{cx+6}" y2="{cy-1}" stroke="{col}" stroke-width="1.6"/>'
    return (f'<path d="M{cx} {cy-6} L{cx+5.5} {cy-3} L{cx+5.5} {cy+3} L{cx} {cy+6} L{cx-5.5} {cy+3} L{cx-5.5} {cy-3}Z" fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M{cx-5.5} {cy-3} L{cx} {cy} L{cx+5.5} {cy-3} M{cx} {cy} L{cx} {cy+6}" fill="none" stroke="{col}" stroke-width="1.2"/>')


def bento(stats, today=None):
    today = today or datetime.date.today()
    W, H, P, G2 = 840, 420, 14, 12
    cw = (W - 2 * P - 3 * G2) / 4
    rh = (H - 2 * P - 2 * G2) / 3
    T = "#131922"
    BUILD = [("search engines", "#4c8dff", "search"), ("AI orchestration", "#c58cff", "graph"),
             ("payment systems", "#ff6b5b", "card"), ("cloud infrastructure", "#ffb020", "cube")]
    def tile(c, r, cs, rs, fill=T, stroke=LINE, delay=0):
        x = P + c * (cw + G2); y = P + r * (rh + G2)
        w = cs * cw + (cs - 1) * G2; h = rs * rh + (rs - 1) * G2
        b.append(f'<rect class="up" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" fill="{fill}" stroke="{stroke}"/>')
        return x, y, w, h
    b = ['<defs><radialGradient id="glow"><stop offset="0" stop-color="#4c8dff" stop-opacity=".5"/><stop offset="1" stop-color="#4c8dff" stop-opacity="0"/></radialGradient>'
         '<clipPath id="nameclip"><rect x="14" y="14" width="398" height="257.3" rx="14"/></clipPath>'
         '<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".9" fill="#222a35"/></pattern>'
         '<linearGradient id="ng" x1="0" x2="1"><stop offset="0" stop-color="#4c8dff"/><stop offset="1" stop-color="#9cc2ff"/></linearGradient>'
         '<linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="#4c8dff"/><stop offset="1" stop-color="#c58cff"/></linearGradient></defs>']
    extra = ("@keyframes pulse{0%{r:3;opacity:.9}100%{r:14;opacity:0}} .ping{animation:pulse 2s ease-out infinite}"
             " @keyframes drift{50%{transform:translate(-20px,12px)}} .glow{animation:drift 7s ease-in-out infinite}"
             " @keyframes spin{to{transform:rotate(360deg)}} .orb{transform-box:view-box;animation:spin linear infinite}"
             " @keyframes cyc{0%{opacity:0;transform:translateY(6px)}4%,22%{opacity:1;transform:none}26%,100%{opacity:0;transform:translateY(-6px)}}"
             " .cyc{animation:cyc 10s ease-in-out infinite backwards}")
    # name tile
    x, y, w, h = tile(0, 0, 2, 2)
    ox, oy = x + w - 72, y + 86
    b.append(f'<g clip-path="url(#nameclip)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dots)" opacity=".8"/>'
             f'<circle class="glow" cx="{ox:.0f}" cy="{oy:.0f}" r="140" fill="url(#glow)"/>')
    for r, dash in ((28, "2 5"), (46, "3 7"), (64, "2 9")):
        b.append(f'<circle cx="{ox:.0f}" cy="{oy:.0f}" r="{r}" fill="none" stroke="#3a4656" stroke-dasharray="{dash}"/>')
    for (t, col, _), r, dur, a0 in zip(BUILD, (28, 46, 64, 46), (9, 14, 20, 14), (0, 40, 200, 220)):
        b.append(f'<g class="orb" style="transform-origin:{ox:.0f}px {oy:.0f}px;animation-duration:{dur}s"><g transform="rotate({a0} {ox:.0f} {oy:.0f})">'
                 f'<circle cx="{ox+r:.0f}" cy="{oy:.0f}" r="4.5" fill="{col}"/><circle cx="{ox+r:.0f}" cy="{oy:.0f}" r="9" fill="{col}" opacity=".18"/></g></g>')
    b.append(f'<circle cx="{ox:.0f}" cy="{oy:.0f}" r="7" fill="#e6edf3"/><circle cx="{ox:.0f}" cy="{oy:.0f}" r="13" fill="none" stroke="#e6edf3" stroke-opacity=".25"/></g>')
    b.append(f'<text class="m up" x="{x+26:.0f}" y="{y+42:.0f}" font-size="13" fill="{MUTE}" style="animation-delay:.1s"><tspan fill="#3ecf8e">~ $</tspan> whoami</text>')
    b.append(f'<text class="s up" x="{x+24:.0f}" y="{y+102:.0f}" font-size="56" font-weight="800" fill="{INK}" style="animation-delay:.15s">Ayushi</text>')
    b.append(f'<text class="s up" x="{x+24:.0f}" y="{y+158:.0f}" font-size="56" font-weight="800" fill="url(#ng)" style="animation-delay:.2s">Shahi</text>')
    b.append(f'<text class="s up" x="{x+26:.0f}" y="{y+196:.0f}" font-size="15.5" font-weight="600" fill="{INK}" style="animation-delay:.25s">Software Engineer <tspan fill="{DIM}" font-weight="400">\u00b7 I build</tspan></text>')
    for i, (t, col, _) in enumerate(BUILD):
        op = "" if i == 0 else ' opacity="0"'
        b.append(f'<text class="s cyc" x="{x+26:.0f}" y="{y+230:.0f}" font-size="22" font-weight="800" fill="{col}"{op} style="animation-delay:{i*2.5}s">{e(t)}<tspan class="blink" fill="{col}"> \u258d</tspan></text>')
    # education
    x, y, w, h = tile(2, 0, 2, 1, delay=.1)
    b.append(f'<text class="m" x="{x+18:.0f}" y="{y+30:.0f}" font-size="11.5" fill="{DIM}">education</text>'
             f'<text class="s" x="{x+18:.0f}" y="{y+70:.0f}" font-size="21" font-weight="700" fill="{INK}">B.Tech in Computer Science</text>'
             f'<text class="s" x="{x+18:.0f}" y="{y+94:.0f}" font-size="14" fill="{MUTE}">class of 2027</text>')
    # what I build with icons
    x, y, w, h = tile(2, 1, 2, 1, delay=.2)
    b.append(f'<text class="m" x="{x+18:.0f}" y="{y+30:.0f}" font-size="11.5" fill="{DIM}">what I build</text>')
    for i, (t, col, kind) in enumerate(BUILD):
        cx = x + 18 + (i % 2) * (w / 2 - 6); cy = y + 62 + (i // 2) * 32
        b.append(f'<rect x="{cx:.0f}" y="{cy-13:.0f}" width="{w/2-30:.0f}" height="27" rx="9" fill="{col}" fill-opacity=".11" stroke="{col}" stroke-opacity=".28"/>'
                 + icon(kind, round(cx + 15), cy + 1, col) +
                 f'<text class="s" x="{cx+30:.0f}" y="{cy+6:.0f}" font-size="13.5" font-weight="600" fill="{INK}">{e(t)}</text>')
    # motto with checklist (quiet tile, amber accent only)
    x, y, w, h = tile(0, 2, 2, 1, delay=.25)
    b.append(f'<rect x="{x:.1f}" y="{y+18:.1f}" width="3" height="{h-36:.1f}" rx="1.5" fill="#ffb020" opacity=".85"/>'
             f'<text class="m" x="{x+22:.0f}" y="{y+28:.0f}" font-size="11.5" fill="{DIM}">how I build</text>'
             f'<text class="s" x="{x+22:.0f}" y="{y+58:.0f}" font-size="20" font-weight="700" fill="{INK}">Correct under <tspan fill="#ffb020">real traffic</tspan>,</text>'
             f'<text class="s" x="{x+22:.0f}" y="{y+84:.0f}" font-size="20" font-weight="700" fill="{MUTE}">not just the happy path.</text>')
    cx = x + 22
    for i, t in enumerate(["retries", "idempotency", "timeouts", "observability"]):
        tw = len(t) * 6.3 + 24
        b.append(f'<g class="up" style="animation-delay:{.6+i*.15:.2f}s"><rect x="{cx:.0f}" y="{y+96:.0f}" width="{tw:.0f}" height="18" rx="9" fill="none" stroke="{LINE}"/>'
                 f'<text class="m" x="{cx+9:.0f}" y="{y+109:.0f}" font-size="10.5" fill="{MUTE}"><tspan fill="#3ecf8e">\u2713</tspan> {t}</text></g>')
        cx += tw + 6
    # stack as a code file
    x, y, w, h = tile(2, 2, 1, 1, delay=.3)
    b.append(f'<text class="m" x="{x+18:.0f}" y="{y+30:.0f}" font-size="11.5" fill="{DIM}">stack.lock</text>'
             f'<line x1="{x+30:.0f}" y1="{y+42:.0f}" x2="{x+30:.0f}" y2="{y+110:.0f}" stroke="{LINE}"/>')
    for i, (k, v) in enumerate([("lang", "python"), ("api", "fastapi"), ("data", "postgres redis"), ("cloud", "aws k8s")]):
        yy = y + 56 + i * 17
        b.append(f'<text class="m" x="{x+18:.0f}" y="{yy:.0f}" font-size="10" fill="{DIM}">{i+1}</text>'
                 f'<text class="m" x="{x+38:.0f}" y="{yy:.0f}" font-size="11.5"><tspan fill="#c58cff">{k}</tspan><tspan fill="{DIM}"> = </tspan><tspan fill="#a5d6ff">{v}</tspan></text>')
    # live github tile with 26-week sparkline
    x, y, w, h = tile(3, 2, 1, 1, delay=.35)
    b.append(f'<text class="m" x="{x+18:.0f}" y="{y+30:.0f}" font-size="11.5" fill="{DIM}">on github</text>'
             f'<circle class="ping" cx="{x+w-22:.0f}" cy="{y+26:.0f}" r="3" fill="none" stroke="#3ecf8e" stroke-width="1.5"/><circle cx="{x+w-22:.0f}" cy="{y+26:.0f}" r="3" fill="#3ecf8e"/>'
             f'<text class="s" x="{x+18:.0f}" y="{y+60:.0f}" font-size="26" font-weight="800" fill="#3ecf8e">{stats["total"]:,}</text>'
             f'<text class="s" x="{x+18:.0f}" y="{y+77:.0f}" font-size="11.5" fill="{MUTE}">contributions \u00b7 past year</text>')
    wk = stats["weeks"]; mx = max(wk) or 1; bw = (w - 36) / len(wk)
    for i, v in enumerate(wk):
        bh = max(2, 22 * v / mx)
        b.append(f'<rect class="up" style="animation-delay:{.5+i*.02:.2f}s" x="{x+18+i*bw:.1f}" y="{y+110-bh:.1f}" width="{bw-1.5:.1f}" height="{bh:.1f}" rx="1" fill="#3ecf8e" fill-opacity="{.35+.65*v/mx:.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">' + base_style(extra) + "".join(b) + "</svg>")


def activity(stats):
    W, H = 840, 270
    days, weeks = stats["days"], stats["all_weeks"]
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    best_d, best_c = max(days, key=lambda d: d[1])
    b = [f'<text class="m" x="28" y="36" font-size="12" fill="{DIM}"><tspan fill="#3ecf8e">~ $</tspan> git log --author=ayushi --since=1.year --stat</text>']
    tiles = [(f'{stats["total"]:,}', "contributions", "#3ecf8e"), (f"{longest} days", "longest streak", "#4c8dff"),
             (str(best_c), f'best day \u00b7 {best_d.strftime("%d %b %Y")}', "#ffb020"), (stats["day"], "most active weekday", "#c58cff")]
    cw = (W - 56) / 4
    for i, (big, small, col) in enumerate(tiles):
        x = 28 + i * cw
        b.append(f'<g class="up" style="animation-delay:{.1*i:.1f}s"><rect x="{x:.0f}" y="54" width="3" height="40" rx="1.5" fill="{col}"/>'
                 f'<text class="s" x="{x+14:.0f}" y="76" font-size="22" font-weight="800" fill="{INK}">{e(big)}</text>'
                 f'<text class="s" x="{x+14:.0f}" y="93" font-size="11.5" fill="{MUTE}">{e(small)}</text></g>')
    x0, x1, y0, y1 = 28, W - 28, 224, 122
    mx = max(weeks) or 1
    pts = [(x0 + (x1 - x0) * i / (len(weeks) - 1), y0 - (y0 - y1) * v / mx) for i, v in enumerate(weeks)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cx = (ax + bx) / 2
        d += f" C{cx:.1f} {ay:.1f} {cx:.1f} {by:.1f} {bx:.1f} {by:.1f}"
    b.append('<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4c8dff" stop-opacity=".35"/><stop offset="1" stop-color="#4c8dff" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="#4c8dff"/><stop offset=".6" stop-color="#c58cff"/><stop offset="1" stop-color="#3ecf8e"/></linearGradient></defs>')
    for f in (0, .5, 1):
        yy = y0 - (y0 - y1) * f
        b.append(f'<line x1="{x0}" y1="{yy:.0f}" x2="{x1}" y2="{yy:.0f}" stroke="{LINE}" stroke-dasharray="2 4"/>')
    b.append(f'<path class="up" style="animation-delay:.8s" d="{d} L{x1} {y0} L{x0} {y0}Z" fill="url(#ar)"/>')
    b.append(f'<path class="draw" d="{d}" fill="none" stroke="url(#ln)" stroke-width="2.4" stroke-linecap="round" pathLength="1"/>')
    pk = max(range(len(weeks)), key=weeks.__getitem__)
    px, py = pts[pk]
    b.append(f'<g class="up" style="animation-delay:1.6s"><circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#ffb020"/><circle class="ping" cx="{px:.1f}" cy="{py:.1f}" r="4" fill="none" stroke="#ffb020"/>'
             f'<text class="m" x="{px:.1f}" y="{py-12:.1f}" font-size="11" fill="#ffb020" text-anchor="middle">peak week \u00b7 {weeks[pk]}</text></g>')
    start = days[0][0]
    seen = set()
    for i in range(len(weeks)):
        dt = start + datetime.timedelta(weeks=i)
        if dt.month not in seen and dt.day <= 7 and i:
            seen.add(dt.month)
            b.append(f'<text class="m" x="{pts[i][0]:.0f}" y="{y0+20}" font-size="10.5" fill="{DIM}" text-anchor="middle">{dt.strftime("%b").lower()}</text>')
    extra = ("@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}} .draw{stroke-dasharray:1;animation:draw 2.2s cubic-bezier(.4,0,.2,1) both}"
             " @keyframes pulse{0%{r:4;opacity:.9}100%{r:16;opacity:0}} .ping{animation:pulse 2s ease-out infinite}")
    return frame(W, H, "".join(b), extra)



def heatmap(stats):
    W, H = 840, 202
    grid = stats["grid"]
    lv = {"NONE": "#161b22", "FIRST_QUARTILE": "#1b3a66", "SECOND_QUARTILE": "#2b5fb3", "THIRD_QUARTILE": "#4c8dff", "FOURTH_QUARTILE": "#9cc2ff"}
    cell, gap = 11, 3
    step = cell + gap
    x0 = (W - len(grid) * step + gap + 30) / 2
    y0 = 66
    b = [f'<text class="s" x="28" y="34" font-size="13" fill="{INK}" font-weight="600">{stats["total"]:,} contributions in the last year</text>']
    for name, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        b.append(f'<text class="m" x="{x0-8:.0f}" y="{y0+row*step+9}" font-size="10" fill="{DIM}" text-anchor="end">{name}</text>')
    last = None
    for i, week in enumerate(grid):
        m = week[0][0].month
        if m != last and week[0][0].day <= 7 and i < len(grid) - 2:
            b.append(f'<text class="m" x="{x0+i*step:.0f}" y="{y0-8}" font-size="10" fill="{DIM}">{week[0][0].strftime("%b")}</text>')
        last = m
        g = [f'<g class="up" style="animation-delay:{i*.018:.2f}s">']
        for d, c, level, wd in week:
            g.append(f'<rect x="{x0+i*step:.1f}" y="{y0+wd*step}" width="{cell}" height="{cell}" rx="2.5" fill="{lv.get(level, lv["NONE"])}"><title>{c} on {d:%d %b %Y}</title></rect>')
        b.append("".join(g) + "</g>")
    gw, gh_ = len(grid) * step, 7 * step
    b.append(f'<defs><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#9cc2ff" stop-opacity="0"/><stop offset=".5" stop-color="#9cc2ff" stop-opacity=".22"/><stop offset="1" stop-color="#9cc2ff" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="gc"><rect x="{x0-2:.1f}" y="{y0-2}" width="{gw+2}" height="{gh_+2}"/></clipPath></defs>'
             f'<g clip-path="url(#gc)"><rect class="sweep" x="{x0-70:.1f}" y="{y0-2}" width="70" height="{gh_+2}" fill="url(#sw)"/></g>')
    days = [d for w in grid for d in w]
    top = sorted((d for d in days if d[1]), key=lambda d: -d[1])[:6]
    for k, (d, c, level, wd) in enumerate(top):
        i = next(n for n, w in enumerate(grid) if any(x[0] == d for x in w))
        b.append(f'<rect class="tw" style="animation-delay:{k*.7:.1f}s" x="{x0+i*step-1.5:.1f}" y="{y0+wd*step-1.5}" width="{cell+3}" height="{cell+3}" rx="3.5" fill="none" stroke="#e6edf3" stroke-width="1.2" opacity="0"/>')
    d, c, level, wd = grid[-1][-1]
    tx = x0 + (len(grid) - 1) * step
    b.append(f'<rect class="today" x="{tx-2:.1f}" y="{y0+wd*step-2}" width="{cell+4}" height="{cell+4}" rx="4" fill="none" stroke="#3ecf8e" stroke-width="1.6"/>'
             f'<text class="m" x="{tx+cell/2:.1f}" y="{y0+7*step+16}" font-size="10" fill="#3ecf8e" text-anchor="middle">today</text>')
    lx = x0
    b.append(f'<text class="m" x="{lx:.0f}" y="{y0+7*step+16}" font-size="10" fill="{DIM}">Less</text>')
    for k, col in enumerate(lv.values()):
        b.append(f'<rect x="{lx+30+k*step:.0f}" y="{y0+7*step+7}" width="{cell}" height="{cell}" rx="2.5" fill="{col}"/>')
    b.append(f'<text class="m" x="{lx+34+5*step:.0f}" y="{y0+7*step+16}" font-size="10" fill="{DIM}">More</text>')
    extra = (f"@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({gw+70}px)}}}} .sweep{{animation:sweep 6s linear infinite}}"
             " @keyframes tw{0%,100%{opacity:0}15%{opacity:.9}40%{opacity:0}} .tw{animation:tw 4.2s ease-in-out infinite}"
             " @keyframes today{50%{opacity:.25}} .today{animation:today 1.6s ease-in-out infinite}")
    return frame(W, H, "".join(b), extra)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/bento.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        stats = fetch_stats()
        f.write(bento(stats))
    with open(os.path.join(os.path.dirname(out) or ".", "activity.svg"), "w", encoding="utf-8") as f:
        f.write(activity(stats))
    with open(os.path.join(os.path.dirname(out) or ".", "heatmap.svg"), "w", encoding="utf-8") as f:
        f.write(heatmap(stats))
