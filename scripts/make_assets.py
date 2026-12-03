# -*- coding: utf-8 -*-
"""Build the profile's SVG cards from a cached GitHub snapshot."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

BG = "#0B0B0C"
CARD = "#0E0E10"
BORDER = "#1F1F23"
TEXT = "#FAFAFA"
MUTED = "#A1A1AA"
DIM = "#71717A"
ACCENT = "#FF5C35"
SANS = "Segoe UI, Helvetica, Arial, sans-serif"
MONO = "Cascadia Mono, Consolas, monospace"

LANG_COLORS = {
    "JavaScript": "#F7DF1E",
    "Python": "#4B8BBE",
    "TypeScript": "#3178C6",
    "EJS": "#A91E50",
    "Shell": "#89E051",
    "CSS": "#663399",
    "HTML": "#E34F26",
    "PowerShell": "#5391FE",
    "Dockerfile": "#2496ED",
    "Fluent": "#8B949E",
    "Pug": "#A86454",
}

MONTHS = ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def parse_counts(html: str) -> dict[date, int]:
    dates = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"', html)
    tips = re.findall(r"<tool-tip[^>]*>(.*?)</tool-tip>", html, re.S)
    counts: dict[date, int] = {}
    for raw, tip in zip(dates, tips):
        m = re.match(r"\s*(\d+|No)\s+contribution", tip)
        counts[date.fromisoformat(raw)] = 0 if not m or m.group(1) == "No" else int(m.group(1))
    return counts


def streaks(counts: dict[date, int]) -> tuple[int, int]:
    days = sorted(counts)
    longest = cur = 0
    prev = None
    for d in days:
        if counts[d] > 0:
            cur = cur + 1 if prev == d - timedelta(days=1) else 1
            longest = max(longest, cur)
        else:
            cur = 0
        prev = d
    today = date.today()
    current = 0
    probe = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
    while counts.get(probe, 0) > 0:
        current += 1
        probe -= timedelta(days=1)
    return current, longest


def stats_svg(total: int, repos: int, stars: int, langs: int) -> str:
    w, h = 1000, 148
    metrics = [
        (str(total), "КОНТРИБУЦИЙ ЗА ГОД", ACCENT),
        (str(repos), "РЕПОЗИТОРИЕВ", TEXT),
        (str(stars), "ЗВЁЗД", TEXT),
        (str(langs), "ЯЗЫКОВ", TEXT),
    ]
    cells = []
    for i, (value, label, color) in enumerate(metrics):
        x = 40 + i * 235
        cells.append(
            f'<text x="{x}" y="98" font-family="{SANS}" font-size="46" font-weight="700" fill="{color}">{value}</text>'
            f'<text x="{x}" y="122" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{DIM}">{label}</text>'
        )
        if i:
            cells.append(f'<line x1="{x - 22}" y1="62" x2="{x - 22}" y2="128" stroke="{BORDER}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Статистика">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{CARD}" stroke="{BORDER}"/>
  <text x="40" y="38" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{DIM}">СТАТИСТИКА</text>
  <text x="960" y="38" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{DIM}" text-anchor="end">С 2021</text>
  {''.join(cells)}
</svg>'''


def langs_svg(totals: Counter) -> str:
    w, h = 1000, 118
    grand = sum(totals.values()) or 1
    items = totals.most_common(5)
    rest = grand - sum(v for _, v in items)
    segs = []
    x = 40.0
    bar_w = 920.0
    for name, size in items:
        seg_w = bar_w * size / grand
        segs.append(
            f'<rect x="{x:.1f}" y="52" width="{seg_w:.1f}" height="10" fill="{LANG_COLORS.get(name, DIM)}"/>'
        )
        x += seg_w
    if rest > 0:
        segs.append(f'<rect x="{x:.1f}" y="52" width="{bar_w * rest / grand:.1f}" height="10" fill="#2A2A30"/>')
    legend = []
    lx = 40
    values = [(n, s / grand * 100) for n, s in items]
    for name, pct in values:
        label = f"{esc(name)} {pct:.0f}%"
        legend.append(
            f'<circle cx="{lx + 4}" cy="88" r="4" fill="{LANG_COLORS.get(name, DIM)}"/>'
            f'<text x="{lx + 14}" y="92" font-family="{MONO}" font-size="11" fill="{MUTED}">{label}</text>'
        )
        lx += 14 + len(label) * 6.6 + 26
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Языки">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{CARD}" stroke="{BORDER}"/>
  <text x="40" y="34" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{DIM}">ЯЗЫКИ</text>
  <clipPath id="bar"><rect x="40" y="52" width="920" height="10" rx="5"/></clipPath>
  <g clip-path="url(#bar)">
    <rect x="40" y="52" width="920" height="10" fill="#1A1A1F"/>
    {''.join(segs)}
  </g>
  {''.join(legend)}
</svg>'''


def heatmap_svg(counts: dict[date, int]) -> str:
    days = sorted(counts)
    first = days[0] - timedelta(days=(days[0].weekday() + 1) % 7)
    weeks = ((days[-1] - first).days // 7) + 1
    cell, gap = 11, 3
    left, top = 46, 66
    w, h = 1000, 200
    palette = ["#16161A", "#4A1F12", "#8A2E16", "#C94A20", ACCENT]
    level = lambda n: 0 if n == 0 else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 6 else 4
    cells = []
    for d in days:
        idx = (d - first).days
        col, row = idx // 7, idx % 7
        x = left + col * (cell + gap)
        y = top + row * (cell + gap)
        cells.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{palette[level(counts[d])]}">'
            f"<title>{counts[d]} — {d.strftime('%d.%m.%Y')}</title></rect>"
        )
    months, seen = [], set()
    for d in days:
        key = (d.year, d.month)
        if key not in seen:
            seen.add(key)
            col = (d - first).days // 7
            months.append(
                f'<text x="{left + col * (cell + gap)}" y="{top - 10}" font-family="{MONO}" '
                f'font-size="9.5" fill="{DIM}">{MONTHS[d.month - 1]}</text>'
            )
    weekdays = [
        f'<text x="{left - 10}" y="{top + row * (cell + gap) + 9}" font-family="{MONO}" font-size="9" '
        f'fill="{DIM}" text-anchor="end">{label}</text>'
        for row, label in [(0, "пн"), (2, "ср"), (4, "пт")]
    ]
    legend_x = 960 - (5 * (cell + 2) + 10 + 40)
    legend = "".join(
        f'<rect x="{legend_x + i * (cell + 2)}" y="{h - 28}" width="{cell}" height="{cell}" rx="2.5" fill="{palette[i]}"/>'
        for i in range(5)
    )
    total = sum(counts.values())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Активность за год">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{CARD}" stroke="{BORDER}"/>
  <text x="40" y="34" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{DIM}">АКТИВНОСТЬ</text>
  <text x="960" y="34" font-family="{MONO}" font-size="11" fill="{DIM}" text-anchor="end">{total} за год</text>
  {''.join(months)}
  {''.join(weekdays)}
  {''.join(cells)}
  <text x="{legend_x - 18}" y="{h - 18}" font-family="{MONO}" font-size="9.5" fill="{DIM}" text-anchor="end">меньше</text>
  {legend}
  <text x="{legend_x + 5 * (cell + 2) + 10}" y="{h - 18}" font-family="{MONO}" font-size="9.5" fill="{DIM}">больше</text>
</svg>'''


def repo_card(index: int, name: str, desc: str, lang: str, stars: int) -> str:
    w, h = 480, 150
    star = f"★ {stars}" if stars else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(name)}">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>
  <text x="32" y="40" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{ACCENT}">{index:02d}</text>
  <text x="32" y="76" font-family="{SANS}" font-size="23" font-weight="700" fill="{TEXT}">{esc(name)}</text>
  <text x="32" y="101" font-family="{SANS}" font-size="13" fill="{MUTED}">{esc(desc)}</text>
  <circle cx="37" cy="124" r="4" fill="{LANG_COLORS.get(lang, DIM)}"/>
  <text x="49" y="128" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{DIM}">{esc(lang.upper())}</text>
  <text x="448" y="128" font-family="{MONO}" font-size="11" fill="{DIM}" text-anchor="end">{star}</text>
</svg>'''


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cards").mkdir(exist_ok=True)

    user = json.loads((data / "user.json").read_text(encoding="utf-8"))
    repos = json.loads((data / "repos.json").read_text(encoding="utf-8"))
    owned = [r for r in repos if not r["fork"]]

    totals: Counter = Counter()
    for block in (data / "languages.txt").read_text(encoding="utf-8").split("=== ")[1:]:
        try:
            totals.update(json.loads(block[block.index("{"):block.rindex("}") + 1]))
        except ValueError:
            pass

    counts = parse_counts((data / "contrib.html").read_text(encoding="utf-8"))
    total = sum(counts.values())
    stars = sum(r["stargazers_count"] for r in repos)
    langs = len({r["language"] for r in owned if r["language"]})

    (out / "stats.svg").write_text(stats_svg(total, len(repos), stars, langs), encoding="utf-8")
    (out / "langs.svg").write_text(langs_svg(totals), encoding="utf-8")
    (out / "heatmap.svg").write_text(heatmap_svg(counts), encoding="utf-8")

    cards = [
        ("slaybot", "SLAYBOT", "Модерация, музыка, тикеты и OCR-детект спама.", "JavaScript", 2),
        ("schedules", "telegram_bot_schedules", "Расписание служений: опросы, замены, автопилот.", "Python", 0),
        ("claude-mods", "claude-mods", "Плагины Claude Code: баланс, расходы, peak-часы.", "TypeScript", 0),
        ("epicstudia", "EpicStudia", "Сайт для фильмов и комментариев.", "JavaScript", 1),
    ]
    for i, (slug, name, desc, lang, star_count) in enumerate(cards, 1):
        (out / "cards" / f"{slug}.svg").write_text(
            repo_card(i, name, desc, lang, star_count), encoding="utf-8"
        )
    print(f"contributions={total} repos={len(repos)} stars={stars} langs={langs}")


if __name__ == "__main__":
    main()
