"""Genera assets/languages.svg con los lenguajes de los repos públicos propios (sin forks)."""
import json, os, urllib.request
from html import escape
from pathlib import Path

USER = "xv0rtex"
# Código que no es solo mío (tema de Jekyll, prácticas, hackathon en equipo) y este mismo repo
EXCLUDE = {"website_2", "TH_practica_2", "hackaton-agent-architect", USER}
TOP = 6
COLORS = {"Java": "#b07219", "Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
          "HTML": "#e34c26", "CSS": "#663399", "Shell": "#89e051", "C": "#8a8a8a", "C++": "#f34b7d",
          "PowerShell": "#5391fe", "Dockerfile": "#3d8b9c", "Other": "#8b949e"}


def get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def collect():
    totals, page = {}, 1
    while True:
        repos = get(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            if repo["fork"] or repo["name"] in EXCLUDE:
                continue
            for lang, size in get(repo["languages_url"]).items():
                totals[lang] = totals.get(lang, 0) + size
        if len(repos) < 100:
            return totals
        page += 1


def render(totals):
    total = sum(totals.values())
    if not total:
        raise SystemExit("Sin datos de lenguajes: no se toca el SVG")
    ranked = sorted(totals.items(), key=lambda x: -x[1])
    rows, rest = ranked[:TOP], sum(s for _, s in ranked[TOP:])
    if rest:
        rows.append(("Other", rest))
    W, bar_w, x, bar, legend = 480, 440, 20.0, [], []
    for i, (lang, size) in enumerate(rows):
        pct, color = size / total, COLORS.get(lang, "#58a6ff")
        bar.append(f'<rect x="{x:.2f}" y="50" width="{pct * bar_w:.2f}" height="10" fill="{color}"/>')
        x += pct * bar_w
        lx, ly = 20 + (i % 2) * 225, 88 + (i // 2) * 24
        legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                      f'<text class="l" x="{lx + 18}" y="{ly}">{escape(lang)} <tspan class="p">{pct:.1%}</tspan></text>')
    H = 88 + ((len(rows) - 1) // 2) * 24 + 20
    alt = escape("Languages: " + ", ".join(f"{l} {s / total:.1%}" for l, s in rows))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}">
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
.t{{font-size:16px;font-weight:600;fill:#1f2328}}.l{{font-size:13px;fill:#1f2328}}.p{{fill:#59636e}}
@media (prefers-color-scheme:dark){{.t,.l{{fill:#f0f6fc}}.p{{fill:#9198a1}}}}
</style>
<clipPath id="r"><rect x="20" y="50" width="{bar_w}" height="10" rx="5"/></clipPath>
<text class="t" x="20" y="32">Languages in my repos</text>
<g clip-path="url(#r)">{"".join(bar)}</g>
{"".join(legend)}
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "languages.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(collect()), encoding="utf-8")
    print("OK", out)
