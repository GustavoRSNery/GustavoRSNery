"""Gera assets/atividade.svg: contribuicoes por semana (ultimos 12 meses), escala de raiz quadrada."""
import json, math, os, urllib.request
from datetime import date, timedelta

USER = os.environ.get("PERFIL_USER", "GustavoRSNery")
TOKEN = os.environ["GH_TOKEN"]
Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{firstDay contributionDays{contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "perfil-atividade"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]][-52:]
total = sum(c for _, c in weeks); mx = max(c for _, c in weeks) or 1
ativas = sum(1 for _, c in weeks if c)
W, H = 860, 250; X0, X1, YB, YT = 40, 840, 196, 54
n = len(weeks); step = (X1 - X0) / n; bw = step * .74
F = 'font-family="Segoe UI,Arial,sans-serif"'
MES = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
     f'<text x="{X0}" y="32" {F} font-size="16" font-weight="700" fill="#e6edf3">Atividade por semana</text>',
     f'<text x="{X1}" y="32" text-anchor="end" {F} font-size="13" fill="#8b949e">{total} contribuições · {ativas} semanas ativas de {n} · escala suavizada</text>',
     f'<line x1="{X0}" y1="{YB}" x2="{X1}" y2="{YB}" stroke="#30363d"/>']
ult = None
for i, (fd, c) in enumerate(weeks):
    x = X0 + i * step + (step - bw) / 2
    h = 3 if c == 0 else max(6, (YB - YT) * math.sqrt(c / mx))
    cor = "#21262d" if c == 0 else ("#26c6b0" if c / mx > .5 else "#3a8fd8" if c / mx > .15 else "#5b8cff")
    o.append(f'<rect x="{x:.1f}" y="{YB-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="2.5" fill="{cor}"><title>Semana de {fd}: {c}</title></rect>')
    if c: o.append(f'<text x="{x+bw/2:.1f}" y="{YB-h-5:.1f}" text-anchor="middle" {F} font-size="11" font-weight="600" fill="#c9d1d9">{c}</text>')
    d = date.fromisoformat(fd); m = (d.year, d.month)
    if m != ult and d.day <= 7 or i == 0:
        o.append(f'<text x="{x+bw/2:.1f}" y="{YB+18}" text-anchor="middle" {F} font-size="11" fill="#8b949e">{MES[d.month-1]}</text>')
        ult = m
o.append(f'<text x="{X0}" y="{H-14}" {F} font-size="11" fill="#6e7681">Cada barra é uma semana. Altura em raiz quadrada, para semanas pequenas aparecerem ao lado dos picos.</text>')
o.append('</svg>')
open(os.path.join(os.path.dirname(__file__), "..", "assets", "atividade.svg"), "w", encoding="utf-8").write("".join(o))
print("ok", total, ativas, n)
