"""Gera assets/oldschool/snake.svg (cobrinha) e assets/oldschool/ficha.svg (status de dev) a partir da API do GitHub."""
import json, os, urllib.request

USER = os.environ.get("PERFIL_USER", "GustavoRSNery")
TOKEN = os.environ["GH_TOKEN"]
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "oldschool")
os.makedirs(OUT, exist_ok=True)

Q = """query($u:String!){user(login:$u){
 followers{totalCount} createdAt
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount nodes{stargazerCount
  languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "perfil-oldschool"})
u = json.load(urllib.request.urlopen(req))["data"]["user"]
cal = u["contributionsCollection"]["contributionCalendar"]
_q = 'query($s:String!){search(query:$s,type:ISSUE,first:1){issueCount}}'
_r = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": _q, "variables": {"s": f"is:pr is:merged is:public author:{USER}"}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "perfil-oldschool"})
PRS = json.load(urllib.request.urlopen(_r))["data"]["search"]["issueCount"]
F = 'font-family="Courier New,monospace"'

# ---------------- ficha ----------------
stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
langs = {}
for n in u["repositories"]["nodes"]:
    for e in n["languages"]["edges"]:
        l = langs.setdefault(e["node"]["name"], [0, e["node"]["color"] or "#888"]); l[0] += e["size"]
top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]; tot = sum(v[0] for _, v in top) or 1
attrs = [("REPOSITÓRIOS", u["repositories"]["totalCount"]), ("SEGUIDORES", u["followers"]["totalCount"]),
         ("ESTRELAS", stars), ("PRs MERGEADOS", PRS),
         ("COMMITS (12m)", u["contributionsCollection"]["totalCommitContributions"]), ("CONTRIBUIÇÕES (12m)", cal["totalContributions"])]
since = u["createdAt"][:4]
W, H = 820, 300
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="#c0c0c0"/><path d="M0 0H{W}V2H2V{H-2}H0Z" fill="#fff"/><path d="M{W} {H}H0V{H-2}H{W-2}V2H{W}Z" fill="#404040"/>',
     f'<rect x="4" y="4" width="{W-8}" height="24" fill="#000080"/><text x="12" y="21" {F} font-size="14" font-weight="bold" fill="#fff">C:\\GITHUB\\FICHA_DO_JOGADOR.EXE</text>',
     f'<rect x="{W-30}" y="8" width="20" height="16" fill="#c0c0c0" stroke="#000"/><text x="{W-24}" y="21" font-family="Arial" font-size="12" font-weight="bold">X</text>',
     f'<rect x="14" y="40" width="{W-28}" height="{H-54}" fill="#000"/>',
     f'<text x="30" y="68" {F} font-size="17" font-weight="bold" fill="#00ff00">JOGADOR: GUSTAVO NERY   CLASSE: DEV FULL CYCLE   NO JOGO DESDE {since}</text>']
for i, (k, v) in enumerate(attrs):
    x = 30 + (i % 3) * 262; y = 108 + (i // 3) * 50
    s.append(f'<text x="{x}" y="{y}" {F} font-size="13" fill="#00cc00">{k}</text><text x="{x}" y="{y+24}" {F} font-size="26" font-weight="bold" fill="#ffff00">{v}</text>')
s.append(f'<text x="30" y="226" {F} font-size="13" fill="#00cc00">LINGUAGENS MAIS USADAS (repos públicos)</text>')
bx = 30; bw = W - 60
for name, (sz, color) in top:
    w = bw * sz / tot
    s.append(f'<rect x="{bx:.1f}" y="236" width="{max(w-2,1):.1f}" height="14" fill="{color}"/>')
    if w > 60: s.append(f'<text x="{bx+4:.1f}" y="247" {F} font-size="11" font-weight="bold" fill="#000">{name} {100*sz/tot:.0f}%</text>')
    bx += w
s.append(f'<text x="30" y="276" {F} font-size="12" fill="#00cc00">PRESS START ▮<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></text>')
s.append('</svg>')
open(os.path.join(OUT, "ficha.svg"), "w", encoding="utf-8").write("".join(s))

# ---------------- cobrinha ----------------
weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
cols = len(weeks); P = 15; C = 12; X0, Y0 = 20, 44
SW, SH = X0 * 2 + cols * P, Y0 + 7 * P + 34
cells = []
for c in range(cols):
    rows = range(len(weeks[c])) if c % 2 == 0 else range(len(weeks[c]) - 1, -1, -1)
    for r in rows: cells.append((c, r, weeks[c][r]))
N = len(cells); STEP = .07; MOVE = N * STEP; T = MOVE + 3
mx = max((v for _, _, v in cells), default=0) or 1
def lvl(v):
    if v == 0: return "#161b22"
    q = v / mx
    return "#0e4429" if q < .25 else "#006d32" if q < .5 else "#26a641" if q < .75 else "#39d353"
pts = [(X0 + c * P + C / 2, Y0 + r * P + C / 2) for c, r, _ in cells]
path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">',
     f'<rect width="{SW}" height="{SH}" fill="#c0c0c0"/><path d="M0 0H{SW}V2H2V{SH-2}H0Z" fill="#fff"/><path d="M{SW} {SH}H0V{SH-2}H{SW-2}V2H{SW}Z" fill="#404040"/>',
     f'<rect x="4" y="4" width="{SW-8}" height="22" fill="#000080"/><text x="10" y="20" {F} font-size="13" font-weight="bold" fill="#fff">SNAKE.EXE - cobrinha comendo as contribuições</text>',
     f'<rect x="10" y="32" width="{SW-20}" height="{SH-42}" fill="#0d1117"/>']
for i, (c, r, v) in enumerate(cells):
    x, y = X0 + c * P, Y0 + r * P
    if v:
        t = (i * STEP) / T
        o.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="2" fill="{lvl(v)}"><animate attributeName="fill" values="{lvl(v)};#0d1117;#0d1117" keyTimes="0;{t:.5f};1" calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/></rect>')
    else:
        o.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="2" fill="#161b22"/>')
kt = f"0;{MOVE/T:.5f};1"
for k in range(7):
    col = "#ff4d4d" if k == 0 else "#39d353"
    sz = C + 2 if k == 0 else C
    o.append(f'<rect x="{-sz/2}" y="{-sz/2}" width="{sz}" height="{sz}" rx="3" fill="{col}" stroke="#0d1117"><animateMotion dur="{T:.2f}s" begin="{-k*STEP:.2f}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="{kt}" path="{path}"/></rect>')
o.append(f'<text x="{X0}" y="{SH-12}" {F} font-size="12" fill="#000">{cal["totalContributions"]} contribuições no último ano · a cobrinha come uma por vez</text></svg>')
open(os.path.join(OUT, "snake.svg"), "w", encoding="utf-8").write("".join(o))
print("ok", attrs, [n for n, _ in top], N, round(T, 1))
