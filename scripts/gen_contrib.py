"""Gera assets/contributions.svg: o calendario de contribuicoes como um campo de blocos.

Uso: python scripts/gen_contrib.py   (precisa do `gh` autenticado)
Cada dia e um bloco: terra quando nao houve contribuicao, grama cada vez mais viva
conforme o nivel. Uma ovelha percorre o campo comendo a grama, que rebrota depois.
"""
import json
import subprocess

from gen_blocks import OUT, SHEEP_BODY, SHEEP_HEAD, SHEEP_PAL, rect, runs, svg, text, text_width

QUERY = """
query {
  viewer {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionLevel } }
      }
    }
  }
}
"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
# (cor do bloco, cor do salpico)
BLOCKS = [("#6b4329", "#7a4e31"), ("#3f7d24", "#4c8f2c"), ("#55992f", "#63ab38"), ("#6dbb44", "#7fcf52"),
          ("#8fe05a", "#a8f070")]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
CELL, STEP, LEFT, TOP = 8, 9, 6, 16
SECONDS_PER_CELL = 0.16


def fetch():
    out = subprocess.run(["gh", "api", "graphql", "-f", "query=" + QUERY], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]


def block(x, y, level):
    color, speck = BLOCKS[level]
    return rect(x, y, CELL, CELL, color) + rect(x + 1, y + 2, 2, 1, speck) + rect(x + 5, y + 5, 2, 1, speck)


def main():
    calendar = fetch()
    weeks = calendar["weeks"]
    W = LEFT * 2 + len(weeks) * STEP - 1
    H = TOP + 7 * STEP + 14
    body = [rect(0, 0, W, H, "#1b1f24"), rect(1, 1, W - 2, H - 2, "#2b3038"), rect(2, 2, W - 4, H - 4, "#14171c")]
    path, eaten, last_month = [], [], None

    for w, week in enumerate(weeks):
        days = week["contributionDays"]
        month = int(days[0]["date"][5:7])

        # a primeira semana so ganha rotulo se o mes continuar pelas duas seguintes
        lasts = w > 0 or int(weeks[2]["contributionDays"][0]["date"][5:7]) == month

        if month != last_month and w < len(weeks) - 2 and lasts:
            body.append(text(MONTHS[month - 1], LEFT + w * STEP, 5, 1, "#c6c6c6", "#000000"))
            last_month = month

        for day in days:
            x, y = LEFT + w * STEP, TOP + day["weekday"] * STEP
            body.append(block(x, y, LEVELS[day["contributionLevel"]]))

        ordered = days if w % 2 == 0 else days[::-1]

        for day in ordered:
            path.append((LEFT + w * STEP, TOP + day["weekday"] * STEP, LEVELS[day["contributionLevel"]]))

    total = len(path) * SECONDS_PER_CELL

    for i, (x, y, level) in enumerate(path):
        if level == 0:
            continue

        delay = i * SECONDS_PER_CELL - total / 2
        eaten.append(f'<g class="eat" style="animation-delay:{delay:.2f}s">{block(x, y, 0)}</g>')

    keys = "".join(f"{100 * i / len(path):.3f}%{{transform:translate({x - 5}px,{y - 3}px)}}"
                   for i, (x, y, _) in enumerate(path))
    css = (
        f"@keyframes eat{{0%{{opacity:0}}50%{{opacity:1}}}}"
        f".eat{{animation:eat {total:.2f}s steps(1) infinite;opacity:0}}"
        f"@keyframes walk{{{keys}}}.walk{{animation:walk {total:.2f}s steps(1) infinite}}"
        "@keyframes chew{0%{transform:translate(0,0)}50%{transform:translate(0,2px)}}"
        ".chew{animation:chew .32s steps(1) infinite}"
    )
    sheep = runs(SHEEP_BODY, SHEEP_PAL) + f'<g class="chew">{runs(SHEEP_HEAD, SHEEP_PAL, 12, 0)}</g>'
    label = f"{calendar['totalContributions']} CONTRIBUTIONS IN THE LAST YEAR"
    body.append("".join(eaten))
    body.append(text(label, W - LEFT - text_width(label, 1), H - 11, 1, "#8fe05a", "#000000"))
    body.append(f'<g class="walk">{sheep}</g>')
    (OUT / "contributions.svg").write_text(svg(W, H, css, "".join(body), 2), encoding="utf-8")
    print("ok ->", OUT / "contributions.svg", calendar["totalContributions"])


if __name__ == "__main__":
    main()
