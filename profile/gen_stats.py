"""Desenha o que muda com o tempo: projetos, ano solar e linguagens.

Roda no GitHub Actions. Usa GH_TOKEN; o token padrao do Actions le os dados
publicos, e um token pessoal em METRICS_TOKEN inclui tambem os privados.

    python profile/gen_stats.py            dados reais
    python profile/gen_stats.py --empty    cards de espera, antes da 1a execucao
    python profile/gen_stats.py --mock X   dados de teste do arquivo X
"""
import json
import math
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

from config import IGNORED_LANGS, MAX_PROJECTS, PROJECTS, USER
from ink import EMBER, INK, LINE, MIST, OUT, SAND, SEA, SUN, Canvas, fit, measure, wrap

README = OUT.parent / "README.md"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
BANDS = [SUN, EMBER, SEA, SAND, "#8FD0DE", "#F79A35"]


# ---------------------------------------------------------------- coleta
def gql(query, token, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]["user"]


REPO = """name url description isFork isPrivate stargazerCount pushedAt
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}"""
Q_YEAR = """query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){createdAt
  contributionsCollection(from:$a,to:$b){totalCommitContributions totalPullRequestContributions
    contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
Q_REPOS = """query($u:String!,$c:String){user(login:$u){repositories(first:100,after:$c,ownerAffiliations:OWNER,
  orderBy:{field:PUSHED_AT,direction:DESC}){pageInfo{hasNextPage endCursor} nodes{%s}}}}""" % REPO
Q_PINS = "query($u:String!){user(login:$u){pinnedItems(first:6,types:REPOSITORY){nodes{...on Repository{%s}}}}}" % REPO


def collect(token):
    now = datetime.now(timezone.utc)
    me = gql(Q_YEAR, token, u=USER, a=(now - timedelta(days=364)).isoformat(), b=now.isoformat())
    year = me["contributionsCollection"]

    repos, cursor = [], None
    while True:
        page = gql(Q_REPOS, token, u=USER, c=cursor)["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    # cada repositorio vale o mesmo: um projeto enorme nao apaga os outros
    share = {}
    for r in repos:
        edges = [e for e in r["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS]
        size = sum(e["size"] for e in edges)
        if r["isFork"] or not size:
            continue
        for e in edges:
            share[e["node"]["name"]] = share.get(e["node"]["name"], 0) + e["size"] / size
    whole = sum(share.values()) or 1

    public = [r for r in repos if not r["isPrivate"] and r["name"].lower() != USER.lower()]
    if PROJECTS:
        by_name = {r["name"].lower(): r for r in public}
        chosen = []
        for repo, title, desc in PROJECTS:
            if repo.lower() in by_name:
                chosen.append({**by_name[repo.lower()], "title": title, "description": desc})
            else:
                print(f"aviso: {repo} nao e um repositorio publico de {USER}; card omitido")
    else:
        pins = [p for p in gql(Q_PINS, token, u=USER)["pinnedItems"]["nodes"]
                if p and not p["isPrivate"] and p["name"].lower() != USER.lower()]
        chosen = pins or [r for r in public if not r["isFork"]]

    return {
        "weeks": [[[d["date"], d["contributionCount"]] for d in w["contributionDays"]]
                  for w in year["contributionCalendar"]["weeks"]],
        "total": year["contributionCalendar"]["totalContributions"],
        "commits": year["totalCommitContributions"], "prs": year["totalPullRequestContributions"],
        "repos": len(repos), "since": me["createdAt"][:4],
        "langs": sorted(([k, v * 100 / whole] for k, v in share.items()), key=lambda x: -x[1]),
        "projects": [{"title": r.get("title") or r["name"].replace("-", " ").replace("_", " "), "url": r["url"], "desc": r["description"] or "",
                      "stars": r["stargazerCount"], "pushed": r["pushedAt"],
                      "langs": [e["node"]["name"] for e in r["languages"]["edges"]
                                if e["node"]["name"] not in IGNORED_LANGS][:3]}
                     for r in chosen[:MAX_PROJECTS]],
    }


# ---------------------------------------------------------------- desenho
def solar_year(d):
    """Um raio por semana; o comprimento e o numero de contribuicoes."""
    c = Canvas(880, 500, f"{d['total']} contributions in the last year, one sun ray per week" if d
               else "Solar year: waiting for the first update")
    c.rect(0, 0, 880, 500, INK)
    cx, cy, r0, reach = 262, 250, 84, 112
    weeks = d["weeks"] if d else [[["", 0]]] * 53
    sums = [sum(n for _, n in w) for w in weeks]
    top = max(sums) or 1
    for k in (.5, 1):
        c.add(f'<circle cx="{cx}" cy="{cy}" r="{r0+10+reach*k:.0f}" fill="none" stroke="{LINE}" stroke-dasharray="2 6"/>')
    c.css.append("@keyframes rise{from{transform:scaleX(0)}}.r{animation:rise .7s cubic-bezier(.2,.8,.3,1) backwards}")
    n, seen = len(weeks), None
    for i, (week, total) in enumerate(zip(weeks, sums)):
        ang = 360 * i / n - 90                           # comeca no alto, sentido horario
        size = 3 + reach * total / top if total else 3
        fill = EMBER if total and total == top else SUN if total else LINE
        c.add(f'<g transform="translate({cx} {cy}) rotate({ang:.2f}) translate({r0+10} 0)">'
              f'<rect class="r" style="animation-delay:{i*.02:.2f}s" y="-4" width="{size:.1f}" height="8" rx="2" fill="{fill}"/></g>')
        month = week[0][0][5:7]
        if month and month != seen:
            if seen and i < n - 1:
                a, rr = math.radians(ang), r0 + reach + 30
                c.text(cx + rr * math.cos(a), cy + rr * math.sin(a) + 5, MONTHS[int(month) - 1], 14, MIST, "t", "middle")
            seen = month
    c.add(f'<circle cx="{cx}" cy="{cy}" r="{r0}" fill="{SUN}"/>')
    if not d:
        c.text(cx, cy + 10, "Soon", 30, INK, "d", "middle")
        c.text(540, 235, "Waiting for sunrise", 25, SAND, "d")
        for i, ln in enumerate(wrap("This chart fills in after the first GitHub Actions run.", 17, 290)):
            c.text(540, 268 + i * 24, ln, 17, MIST)
        return c.save("year.svg")
    c.text(cx, cy + 8, f"{d['total']:,}", 40 if d["total"] < 1000 else 32, INK, "d", "middle")
    c.text(cx, cy + 32, "contributions", 15, INK, "b", "middle")

    days = [x for w in weeks for x in w]
    best = run = 0
    for _, k in days:
        run = run + 1 if k else 0
        best = max(best, run)
    peak = weeks[sums.index(max(sums))][0][0]
    peak = f"{MONTHS[int(peak[5:7])-1]} {int(peak[8:])}" if max(sums) else "-"
    rows = [("Brightest week", peak, EMBER), ("Active days", sum(1 for _, k in days if k), SAND),
            ("Longest streak", f"{best} day{'s' * (best != 1)}", SAND), ("Commits", f"{d['commits']:,}", SAND),
            ("Pull requests", d["prs"], SAND), ("Repositories", d["repos"], SAND), ("On GitHub since", d["since"], SAND)]
    for i, (k, v, col) in enumerate(rows):
        y = 82 + i * 56
        if i:
            c.rect(540, y - 34, 304, 1, LINE)
        c.text(540, y, k, 17, MIST)
        c.text(844, y + 2, str(v), 22, col, "d", "end")
    c.text(540, 468, "Each ray is one week, clockwise from the top.", 13.5, MIST)
    c.save("year.svg")


def languages(d):
    langs = d["langs"] if d else []
    if len(langs) > 6:
        langs = langs[:5] + [["Other", sum(v for _, v in langs[5:])]]
    c = Canvas(880, 176 if len(langs) > 3 else 140,
               "Languages: " + (", ".join(f"{k} {v:.0f}%" for k, v in langs) or "waiting for the first update"))
    c.rect(0, 0, 880, c.h, INK)
    c.text(36, 44, "Languages across my repositories", 18, SAND, "b")
    if not langs:
        c.rect(36, 64, 808, 22, LINE, 4)
        c.text(36, 116, "No language data yet.", 17, MIST)
        return c.save("langs.svg")
    x = 36
    for i, (k, v) in enumerate(langs):
        w = 808 * v / 100
        c.rect(x, 64, max(w - 3, 1), 22, BANDS[i], 3)
        x += w
        lx, ly = 36 + i % 3 * 272, 118 + i // 3 * 32
        c.rect(lx, ly - 12, 14, 14, BANDS[i], 3)
        c.text(lx + 24, ly, k, 17, SAND, "b")
        c.text(lx + 32 + measure(k, 17, "b"), ly, f"{v:.0f}%" if v >= 1 else "<1%", 17, MIST)
    c.save("langs.svg")


def project(i, p):
    c = Canvas(430, 204, f"{p['title']}: {p['desc']}" if p["desc"] else p["title"], 14)
    c.rect(0, 0, 430, 204, INK)
    c.rect(.5, .5, 429, 203, "none", 13.5, f'stroke="{LINE}"')
    size = max(17, min(23, 23 * 382 / max(measure(p["title"], 23, "d"), 1)))
    c.text(24, 46, fit(p["title"], size, 382, "d"), size, SAND, "d")
    for j, ln in enumerate(wrap(p["desc"] or "Open the repository to see the code.", 16, 382, max_lines=3)):
        c.text(24, 80 + j * 23, ln, 16, MIST)
    c.rect(24, 152, 382, 1, LINE)
    when = date.fromisoformat(p["pushed"][:10])
    right = f"{MONTHS[when.month-1]} {when.year}"
    if p["stars"]:
        right = f"{p['stars']} star{'s' * (p['stars'] != 1)} · {right}"
    c.text(406, 180, right, 14, MIST, "t", "end")
    c.text(24, 180, fit(" / ".join(p["langs"]) or "Documentation", 15, 370 - measure(right, 14), "b"), 15, SUN, "b")
    c.save(f"project-{i+1}.svg")


def projects(d):
    for old in OUT.glob("project-*.svg"):
        old.unlink()
    items = d["projects"] if d else []
    for i, p in enumerate(items):
        project(i, p)
    cards = [f'  <a href="{escape(p["url"])}"><img src="profile/project-{i+1}.svg" width="49%" '
             f'alt="{escape(" ".join((p["title"] + ". " + p["desc"]).split()))}" /></a>' for i, p in enumerate(items)]
    cards = cards or [f'  <a href="https://github.com/{USER}?tab=repositories">See all my repositories</a>']
    rows = ['<p align="center">\n' + "\n".join(cards[i:i+2]) + "\n</p>" for i in range(0, len(cards), 2)]
    block = "<!-- projects:start -->\n" + "\n".join(rows) + "\n<!-- projects:end -->"
    text = README.read_text(encoding="utf-8")
    new, hits = re.subn(r"<!-- projects:start -->.*?<!-- projects:end -->", lambda _: block, text, flags=re.S)
    if not hits:
        sys.exit("Marcadores projects:start/end nao encontrados no README.md")
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    if "--empty" in sys.argv:
        data = None
    elif "--mock" in sys.argv:
        data = json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GH_TOKEN") or sys.exit("GH_TOKEN nao definido; nada foi alterado.")
        data = collect(token)
    solar_year(data), languages(data), projects(data)
    print("ok")
