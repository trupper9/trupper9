"""Gera as pecas em estilo de blocos do README (assets/*.svg).

Uso: python scripts/gen_blocks.py
Texturas, icones e fonte sao desenhados aqui mesmo (nada copiado de jogo).
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 11110 10001 10001 10001 01110", "7": "11111 00001 00010 00100 00100 00100 00100",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
    " ": "00000 00000 00000 00000 00000 00000 00000", ",": "00000 00000 00000 00000 00000 00100 01000",
    "'": "00100 00100 00000 00000 00000 00000 00000",
    ".": "00000 00000 00000 00000 00000 00000 00100", "!": "00100 00100 00100 00100 00100 00000 00100",
    "#": "01010 01010 11111 01010 11111 01010 01010", "+": "00000 00100 00100 11111 00100 00100 00000",
    "-": "00000 00000 00000 11111 00000 00000 00000", "/": "00001 00001 00010 00100 01000 10000 10000",
}

SKY = ["#6fb7ff", "#7cc0ff", "#8ac9ff", "#9ad2ff", "#abdbff"]


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def runs(grid, pal, ox=0, oy=0):
    """Grade de caracteres -> retangulos, juntando pixels iguais na mesma linha."""
    out = []

    for y, row in enumerate(grid):
        x = 0

        while x < len(row):
            c = row[x]

            if c == ".":
                x += 1
                continue

            x0 = x

            while x < len(row) and row[x] == c:
                x += 1

            out.append(rect(ox + x0, oy + y, x - x0, 1, pal[c]))

    return "".join(out)


def svg(w, h, css, body, scale=4):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * scale}" '
        f'height="{h * scale}" shape-rendering="crispEdges"><style>{css}</style>{body}</svg>'
    )


ACUTE, TILDE, CIRC, CEDILLA = ["00010", "00100"], ["01101", "10110"], ["00100", "01010"], ["00100", "01000"]
# letra acentuada -> (letra base, desenho do acento, linha onde o acento comeca)
ACCENTS = {
    **{ch: (base, ACUTE, -3) for ch, base in zip("ÁÉÍÓÚ", "AEIOU")},
    **{ch: (base, TILDE, -3) for ch, base in zip("ÃÕ", "AO")},
    **{ch: (base, CIRC, -3) for ch, base in zip("ÂÊÔ", "AEO")},
    "Ç": ("C", CEDILLA, 7),
}


def text(s, x, y, scale, fill, shadow="#000000"):
    """Texto na fonte 5x7; a sombra fica um pixel abaixo e a direita."""
    out = []

    for dx, dy, color in ((scale, scale, shadow), (0, 0, fill)):
        if color is None:
            continue

        for i, ch in enumerate(s):
            base, mark, first = ACCENTS.get(ch, (ch, [], 0))
            rows = list(enumerate(FONT[base].split())) + [(first + n, bits) for n, bits in enumerate(mark)]

            for row, bits in rows:
                for col, bit in enumerate(bits):
                    if bit == "1":
                        out.append(rect(x + dx + (i * 6 + col) * scale, y + dy + row * scale, scale, scale, color))

    return "".join(out)


def text_width(s, scale):
    return (len(s) * 6 - 1) * scale


def tile(pid, colors, seed, top=None):
    """Bloco 16x16 com ruido; `top` pinta as linhas de cima (grama)."""
    rnd = random.Random(seed)
    grid = [[rnd.choice(colors) for _ in range(16)] for _ in range(16)]

    if top:
        for x in range(16):
            for y in range(rnd.choice([3, 3, 4, 4, 5])):
                grid[y][x] = rnd.choice(top)

    cells = "".join(rect(x, y, 1, 1, grid[y][x]) for y in range(16) for x in range(16))
    return f'<pattern id="{pid}" width="16" height="16" patternUnits="userSpaceOnUse">{cells}</pattern>'


def bevel(x, y, w, h, face, light, dark):
    """Painel com borda clara em cima/esquerda e escura embaixo/direita."""
    return (rect(x, y, w, h, dark) + rect(x, y, w - 1, h - 1, light)
            + rect(x + 1, y + 1, w - 2, h - 2, face))


# --------------------------------------------------------------------------- cabecalho


SHEEP_BODY = ["..WWWWWWWWWW..", ".WWWWwWWWWWWW.", "WWWWWWWWWwWWWW", "WWwWWWWWWWWWWW", "WWWWWWwWWWWWWW",
              "WWWWWWWWWWWwWW", ".WWwWWWWWWWWW.", ".wwwwwwwwwwww.", "..LL......LL..", "..LL......LL..",
              "..DD......DD.."]
SHEEP_HEAD = [".FFFF.", "EFFFFE", ".FKFFF", ".FFFFP", ".FFFF.", "..FF.."]
SHEEP_PAL = dict(W="#ffffff", w="#d3dbe4", F="#e8cfa8", E="#c9a97a", K="#1a1a1a", P="#e89aa0", L="#d8c4a0",
                 D="#4a3a2a")
ALPACA_NECK = [".E..E..", ".CCCCC.", "CCCCCCC", "CCKCCcc", "CCCCCcN", ".CCCCC.", ".CCCC..", ".CCCC..", ".CCcC..",
               ".CCCC..", ".CCCC.."]
ALPACA_BODY = [".CCCCCCCCCCCCC.", "CCCCCCCCCCCCCCC", "CCCcCCCCCCcCCCC", "CCCCCCCCCCCCCCC", "CCCCCCcCCCCCCCC",
               ".ccccccccccccc.", ".CC.CC...CC.CC.", ".CC.CC...CC.CC.", ".CC.CC...CC.CC.", ".DD.DD...DD.DD."]
ALPACA_PAL = dict(C="#f6e8cc", c="#d9c49c", E="#c9b48a", K="#1a1a1a", N="#6b4a3a", D="#7a6548")
LEAVES = ["#2f7d32", "#3a9140", "#48a84a", "#2a6e2c"]


def sheep(x, ground):
    """Ovelha de 18x11; a cabeca desce para pastar."""
    body = runs(SHEEP_BODY, SHEEP_PAL) + f'<g class="graze">{runs(SHEEP_HEAD, SHEEP_PAL, 12, 0)}</g>'
    return f'<g transform="translate({x},{ground - 22}) scale(2)">{body}</g>'


def alpaca(x, ground):
    """Alpaca de 16x20; pescoco e cabeca balancam."""
    body = runs(ALPACA_BODY, ALPACA_PAL, 0, 10) + f'<g class="nod">{runs(ALPACA_NECK, ALPACA_PAL, 9, 0)}</g>'
    return f'<g transform="translate({x},{ground - 40}) scale(2)">{body}</g>'


def tree(x, ground, trunk, cw, ch, seed, cls):
    """Arvore de blocos: tronco e copa com folhas em ruido, cantos cortados."""
    rnd = random.Random(seed)
    out = [rect(x - 2, ground - trunk, 4, trunk, "#6b4329"), rect(x - 2, ground - trunk, 1, trunk, "#8a5a3a")]
    leaves = []

    for row in range(ch):
        inset = max(0, 2 - row, 2 - (ch - 1 - row))

        for col in range(inset, cw - inset):
            color = rnd.choice(LEAVES)

            if row >= ch - 3:
                color = "#235a26"

            leaves.append(rect(x - cw // 2 + col, ground - trunk - ch + 4 + row, 1, 1, color))

    out.append(f'<g class="{cls}">{"".join(leaves)}</g>')
    return "".join(out)


def header():
    W, H, GROUND = 300, 88, 72
    rnd = random.Random(11)
    css = [
        "@keyframes drift{0%{transform:translateX(-70px)}100%{transform:translateX(310px)}}",
        ".c1{animation:drift 34s linear infinite}.c2{animation:drift 46s linear -30s infinite}"
        ".c3{animation:drift 40s linear -14s infinite}.c4{animation:drift 52s linear -8s infinite}",
        "@keyframes cur{0%{opacity:1}50%{opacity:0}}.cur{animation:cur 1s steps(1) infinite}",
        "@keyframes graze{0%{transform:translate(0,0)}55%{transform:translate(1px,5px)}"
        "70%{transform:translate(1px,6px)}85%{transform:translate(1px,5px)}}"
        ".graze{animation:graze 5s steps(1) infinite}",
        "@keyframes nod{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
        ".nod{animation:nod 1.4s steps(1) infinite}",
        "@keyframes sway{0%{transform:translateX(0)}50%{transform:translateX(1px)}}"
        ".s1{animation:sway 3s steps(1) infinite}.s2{animation:sway 3.6s steps(1) -1s infinite}",
    ]
    defs = (tile("grass", ["#8a5a3a", "#7a4e31", "#96643f", "#6b4329"], 1, ["#5fa83a", "#6dbb44", "#55992f"])
            + tile("dirt", ["#8a5a3a", "#7a4e31", "#96643f", "#6b4329"], 2))
    body = [f"<defs>{defs}</defs>"]

    for i, color in enumerate(SKY):
        body.append(rect(0, i * 15, W, 15, color))

    body.append(rect(226, 6, 16, 16, "#fff7b0") + rect(228, 8, 12, 12, "#ffe95a"))

    for cls, y, shape in (
        ("c1", 5, ["....WWWWWWWW......", "..WWWWWWWWWWWWW...", "WWWWWWWWWWWWWWWWW.", ".WWWWWWWWWWWWWWWWW", "...ssssssssssss..."]),
        ("c2", 24, ["..WWWWWW....", "WWWWWWWWWWW.", ".WWWWWWWWWWW", "...ssssss..."]),
        ("c3", 14, ["...WWWWWWW......", ".WWWWWWWWWWWWW..", "WWWWWWWWWWWWWWWW", "..WWWWWWWWWWWW..", "....sssssss....."]),
        ("c4", 33, [".WWWWW...", "WWWWWWWWW", "..sssss.."]),
    ):
        cloud = runs(shape, {"W": "#ffffff", "s": "#dcecff"})
        body.append(f'<g class="{cls}"><g transform="translate(0,{y}) scale(2)">{cloud}</g></g>')

    for x, trunk, cw, ch, seed, cls in ((178, 14, 22, 18, 3, "s1"), (284, 18, 26, 22, 4, "s2")):
        body.append(f'<g transform="translate({x},{GROUND}) scale(2)">{tree(0, 0, trunk, cw, ch, seed, cls)}</g>')

    body.append(f'<g transform="translate(0,{GROUND})">{rect(0, 0, W, 16, "url(#grass)")}</g>')
    body.append(alpaca(202, GROUND) + sheep(240, GROUND))

    for _ in range(9):
        x = rnd.randint(4, W - 8)
        color = rnd.choice(["#ff5a5a", "#ffe95a", "#ffffff"])
        body.append(rect(x, GROUND - 2, 1, 2, "#3f7d24") + rect(x - 1, GROUND - 4, 3, 2, color))

    body.append(text("HI, I'M", 10, 11, 1, "#ffffff", "#2a4a6b"))
    body.append(text("LUAN", 10, 23, 4, "#ffffff", "#2a4a6b"))
    body.append(rect(14 + text_width("LUAN", 4), 23, 4, 28, "#ffffff", ' class="cur"'))
    body.append(text("BACKEND / DESKTOP / RUST", 10, 58, 1, "#fff36b", "#2a4a6b"))

    (OUT / "header.svg").write_text(svg(W, H, "".join(css), "".join(body)), encoding="utf-8")


# --------------------------------------------------------------------------- conquistas

ICONS = {
    "pickaxe": (["..CCCCCC....", ".CcccccCC...", "..CCCCcCC...", "......HcC...", ".....HHCcC..", "....HH.CcC..",
                 "...HH..CcC..", "..HH...CC...", ".HH.....C...", "HH..........", "H..........."],
                dict(C="#1f8f86", c="#4fe0d0", H="#7a4e31")),
    "chest": (["KKKKKKKKKKKK", "KBBBBBBBBBBK", "KBbbbbbbbbBK", "KBBBBBBBBBBK", "KKKKKGGKKKKK", "KBBBBGGBBBBK",
               "KBbbbbbbbbBK", "KBbbbbbbbbBK", "KBbbbbbbbbBK", "KBBBBBBBBBBK", "KKKKKKKKKKKK"],
              dict(K="#3d2613", B="#8a5a2b", b="#b07a3a", G="#d9d9d9")),
    "torch": ([".....YY.....", "....YOOY....", "....YOOY....", ".....HH.....", ".....HH.....", ".....HH.....",
               ".....HH.....", ".....HH.....", ".....HH.....", ".....HH.....", ".....HH....."],
              dict(Y="#ffe95a", O="#ff8a1f", H="#7a4e31")),
}


def toast(name, icon, title):
    W, H = 168, 30
    grid, pal = ICONS[icon]
    css = ("@keyframes in{0%{transform:translateX(-170px)}100%{transform:translateX(0)}}"
           ".in{animation:in .6s steps(12) 1 both}"
           "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}"
           ".bob{animation:bob 1s steps(1) infinite}")
    body = (
        rect(0, 0, W, H, "#000000") + rect(1, 1, W - 2, H - 2, "#555555")
        + rect(2, 2, W - 4, H - 4, "#212121")
        + f'<g class="bob">{runs(grid, pal, 9, 9)}</g>'
        + text("ADVANCEMENT MADE!", 28, 5, 1, "#fff36b", None)
        + text(title, 28, 17, 1, "#ffffff", None)
    )
    (OUT / name).write_text(svg(W, H, css, f'<g class="in">{body}</g>', 3), encoding="utf-8")


# --------------------------------------------------------------------------- inventario

ITEMS = [
    ("NODE", "#5fa83a"), ("TS", "#3178c6"), ("NEST", "#e0234e"), ("C#", "#8a3ff0"), (".NET", "#512bd4"),
    ("C++", "#00599c"), ("RUST", "#b7410e"), ("TAURI", "#24c8d8"), ("REACT", "#58c4dc"),
    ("PSQL", "#336791"), ("MONGO", "#4fa64a"), ("REDIS", "#d82c20"), ("DOCKER", "#2496ed"), ("AWS", "#ff9900"),
    ("NGINX", "#009639"), ("GIT", "#f05032"), ("WIN", "#00a4ef"), ("MACOS", "#a8a8a8"),
]


def shade(color, factor):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * factor))) for c in (r, g, b))


def inventory():
    SLOT, COLS, PAD, TOP = 38, 9, 7, 16
    W = COLS * SLOT + PAD * 2
    H = TOP + 2 * SLOT + PAD
    steps = len(ITEMS)
    keys = "".join(f"{100 * i / steps:.2f}%{{transform:translate({(i % COLS) * SLOT}px,{(i // COLS) * SLOT}px)}}"
                   for i in range(steps))
    css = f"@keyframes sel{{{keys}}}.sel{{animation:sel {steps * 0.7:.1f}s steps(1) infinite}}"
    body = [bevel(0, 0, W, H, "#c6c6c6", "#ffffff", "#555555"), text("INVENTORY", PAD + 1, 5, 1, "#404040", None)]

    for i, (label, color) in enumerate(ITEMS):
        x, y = PAD + (i % COLS) * SLOT, TOP + (i // COLS) * SLOT
        body.append(bevel(x, y, SLOT, SLOT, "#8b8b8b", "#373737", "#ffffff"))
        bx, by = x + 11, y + 5
        body.append(rect(bx, by, 16, 16, shade(color, 0.6)) + rect(bx, by, 15, 15, shade(color, 1.25))
                    + rect(bx + 1, by + 1, 14, 14, color) + rect(bx + 3, by + 3, 4, 2, shade(color, 1.25))
                    + rect(bx + 9, by + 10, 4, 2, shade(color, 0.75)))
        body.append(text(label, x + (SLOT - text_width(label, 1)) // 2, y + 26, 1, "#ffffff", "#3f3f3f"))

    frame = (rect(0, 0, SLOT, 2, "#ffffff") + rect(0, SLOT - 2, SLOT, 2, "#ffffff")
             + rect(0, 0, 2, SLOT, "#ffffff") + rect(SLOT - 2, 0, 2, SLOT, "#ffffff"))
    body.append(f'<g transform="translate({PAD},{TOP})"><g class="sel">{frame}</g></g>')
    (OUT / "inventory.svg").write_text(svg(W, H, css, "".join(body), 2), encoding="utf-8")


# --------------------------------------------------------------------------- hud

HEART = [".KK.KK.", "KRrKRRK", "KRRRRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]


def hud():
    W, H = 300, 34
    level = "4"  # anos no GitHub (desde 2022)
    label = "ON GITHUB SINCE 2022"
    css = ("@keyframes beat{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}"
           + "".join(f".h{i}{{animation:beat 1.2s steps(1) {i * 0.08:.2f}s infinite}}" for i in range(10))
           + "@keyframes xp{0%{transform:scaleX(.15)}100%{transform:scaleX(.8)}}"
           ".xp{animation:xp 6s steps(26) infinite alternate;transform-origin:1px 0}")
    body = []

    for i in range(10):
        body.append(f'<g class="h{i}">{runs(HEART, dict(K="#1a0000", R="#ff1313", r="#ff9a9a"), 1 + i * 8, 4)}</g>')

    body.append(text(label, W - text_width(label, 1) - 2, 4, 1, "#ffffff", "#3f3f3f"))
    body.append(rect(0, 26, W, 5, "#000000") + rect(1, 27, W - 2, 3, "#2c3b12"))
    body.append(rect(1, 27, W - 2, 3, "#80ff20", ' class="xp"'))

    for x in range(15, W, 15):
        body.append(rect(x, 27, 1, 3, "#000000", ' opacity="0.45"'))

    body.append(text(level, (W - text_width(level, 1)) // 2, 16, 1, "#80ff20", "#1a3300"))
    (OUT / "hud.svg").write_text(svg(W, H, css, "".join(body), 3), encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    header()
    toast("toast-projects.svg", "pickaxe", "WHAT I'M BUILDING")
    toast("toast-tools.svg", "chest", "TOOLS")
    toast("toast-activity.svg", "torch", "ACTIVITY")
    inventory()
    hud()
    print("ok ->", OUT)


if __name__ == "__main__":
    main()
