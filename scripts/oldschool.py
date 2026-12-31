"""Gera assets/oldschool/ficha.svg (status de dev) a partir da API do GitHub."""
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
from datetime import date
since = int(u["createdAt"][:4]); nivel = max(1, date.today().year - since + 1)
tot_c = u["contributionsCollection"]["totalCommitContributions"]
l1 = f"{top[0][0]} ({100*top[0][1][0]/tot:.0f}%)" if top else "-"
l2 = f"{top[1][0]} ({100*top[1][1][0]/tot:.0f}%)" if len(top) > 1 else "-"
linhas = [
 ("C:\\GITHUB>", "type ficha_de_personagem.txt", "p"),
 ("", "", "b"),
 ("NOME", "Gustavo Nery", ""), ("RACA", "Humano (movido a cafe)", ""),
 ("CLASSE", "Dev Full Cycle", ""), ("MULTICLASSE", "RPA / IA / SaaS", ""),
 ("NIVEL", f"{nivel} (anos de GitHub)", ""), ("ALINHAMENTO", "Leal e Bom (com prazo apertado)", ""),
 ("", "", "b"),
 ("PV (contribuicoes 12m)", f"{cal['totalContributions']}", "n"), ("XP (commits 12m)", f"{tot_c}", "n"),
 ("", "", "b"),
 ("FOR", "10 (+0)   levanta o servidor, nao o supino", ""), ("DES", "16 (+3)   automacao rapida no gatilho", ""),
 ("CON", "17 (+3)   aguenta deploy de sexta", ""), ("INT", "18 (+4)   IA, dados e visao computacional", ""),
 ("SAB", "14 (+2)   sabe quando nao mexer em producao", ""), ("CAR", "12 (+1)   convence pelo codigo", ""),
 ("", "", "b"),
 ("ARMA PRINCIPAL", l1, "n"), ("ARMA SECUNDARIA", l2, "n"),
 ("MAGIAS", "OCR, LLMs, Multiagentes, YOLO, SAM 2", ""), ("INVENTARIO", "Docker, AWS, Azure, Google Cloud", ""),
 ("", "", "b"),
 ("MASMORRAS EXPLORADAS", f"{u['repositories']['totalCount']} repositorios", "n"), ("MISSOES CONCLUIDAS", f"{PRS} PRs mergeados", "n"),
 ("ALIADOS", f"{u['followers']['totalCount']} seguidores", "n"), ("TESOURO", f"{stars} estrelas", "n"),
]
LH = 20; W = 820; H = 70 + LH * len(linhas) + 40
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="#c0c0c0"/><path d="M0 0H{W}V2H2V{H-2}H0Z" fill="#fff"/><path d="M{W} {H}H0V{H-2}H{W-2}V2H{W}Z" fill="#404040"/>',
     f'<rect x="4" y="4" width="{W-8}" height="24" fill="#000080"/><text x="12" y="21" {F} font-size="14" font-weight="bold" fill="#fff">C:\\WINDOWS\\system32\\cmd.exe</text>',
     f'<rect x="{W-30}" y="8" width="20" height="16" fill="#c0c0c0" stroke="#000"/><text x="{W-24}" y="21" font-family="Arial" font-size="12" font-weight="bold">X</text>',
     f'<rect x="12" y="38" width="{W-24}" height="{H-50}" fill="#000"/>',
     f'<text x="26" y="60" {F} font-size="13" fill="#c0c0c0">Microsoft Windows [Version 5.1.2600] (C) Copyright 1985-2001 Microsoft Corp.</text>']
y = 86
for k, v, kind in linhas:
    if kind == "b": y += LH // 2; continue
    if kind == "p":
        s.append(f'<text x="26" y="{y}" {F} font-size="15" fill="#c0c0c0">{k}{v}</text>')
    else:
        col = "#ffff55" if kind == "n" else "#ffffff"
        s.append(f'<text x="26" y="{y}" {F} font-size="15" fill="#55ff55" xml:space="preserve">{k}</text><text x="270" y="{y}" {F} font-size="15" fill="#c0c0c0">:</text><text x="286" y="{y}" {F} font-size="15" fill="{col}">{v}</text>')
    y += LH
s.append(f'<text x="26" y="{y+14}" {F} font-size="15" fill="#c0c0c0">C:\\GITHUB&gt;_<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.5;.5;1;1" dur="1s" repeatCount="indefinite"/></text>')
s.append('</svg>')
open(os.path.join(OUT, "ficha.svg"), "w", encoding="utf-8").write("".join(s))
print("ok")
