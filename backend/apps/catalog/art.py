"""Studio-style product illustrations, drawn in code.

Placeholders for real photography: each shows the actual kind of item in the actual colour.
Upload real photos in the dashboard to replace them.
"""

COLOURS = {
    "Black": "#2b2b2e", "White": "#efece6", "Red": "#cf2e33", "Blue": "#2f5da8", "Navy": "#25355e",
    "Green": "#2f7d5b", "Yellow": "#e3ac25", "Pink": "#dc7a93", "Grey": "#8b8f95", "Brown": "#87573a",
    "Beige": "#cbb08a", "Maroon": "#7c2532", "Purple": "#6f508f", "Silver": "#b9bec4", "Steel": "#aab1b8",
    "Wood": "#b5824d", "Teal": "#1f7a80", "Orange": "#d9702c",
}
BACKDROPS = {
    "kitchen-dining": ("#f7f1e8", "#eadfce"), "bathroom-personal-care": ("#eef4f4", "#d9e7e8"),
    "home-living": ("#f4efee", "#e7dcd9"), "cleaning-laundry": ("#eef3ee", "#dce7dc"),
    "baby-kids": ("#f7f0f3", "#ecdde4"), "clothing-fashion": ("#f2f1ef", "#e2e0dc"),
    "footwear": ("#f1f0f4", "#e0dee7"), "fashion-accessories": ("#f6f1ec", "#e8ded3"),
    "household-goods": ("#eff1f4", "#dde2e9"), "stationery-school": ("#f5f3ea", "#e8e3cf"),
}


def shade(hex_colour, amount):
    """amount > 0 lightens, < 0 darkens."""
    rgb = [int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)]
    target = 255 if amount > 0 else 0
    return "#" + "".join(f"{round(c + (target - c) * abs(amount)):02x}" for c in rgb)


def r(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def e(cx, cy, rx, ry, fill, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" {extra}/>'


def p(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, colour, width=10, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round" {extra}/>')


# Every shape receives: m main (gradient), c flat main, d dark, l light.
def pot(m, c, d, l):
    return (line("M205 390 q-70 0 -60 50", d, 26) + line("M595 390 q70 0 60 50", d, 26)
            + p("M200 360 h400 v190 q0 90 -90 90 h-220 q-90 0 -90 -90 z", m) + e(400, 360, 208, 46, d)
            + e(400, 350, 200, 40, l) + e(400, 345, 170, 28, m) + r(365, 280, 70, 46, d, 18) + r(235, 420, 18, 150, l, 9, 'opacity=".55"'))


def sufuria(m, c, d, l):
    return (p("M190 390 h420 l-25 170 q-10 62 -90 66 h-190 q-80 -4 -90 -66 z", m) + e(400, 390, 225, 58, d)
            + e(400, 386, 214, 50, l) + e(400, 400, 196, 36, m) + r(222, 440, 16, 110, l, 8, 'opacity=".7"'))


def pan(m, c, d, l):
    return (r(520, 385, 240, 42, d, 20, 'transform="rotate(-14 520 405)"') + e(345, 455, 225, 150, d)
            + e(345, 440, 222, 142, m) + e(345, 440, 182, 108, d) + e(345, 448, 170, 96, shade(c, -.15)) + line("M215 420 q60 -55 140 -55", l, 12, 'opacity=".5"'))


def utensils(m, c, d, l):
    jar = p("M285 460 h230 l-18 180 q-4 28 -34 28 h-126 q-30 0 -34 -28 z", "#d9d3c8") + r(285, 460, 230, 26, "#c4bdb0", 8)
    tools = (line("M340 470 L270 200", m, 24) + e(262, 180, 44, 62, m, 'transform="rotate(-16 262 180)"')
             + line("M400 470 L400 170", m, 24) + r(362, 110, 76, 100, m, 18) + line("M385 130v55M415 130v55", d, 9)
             + line("M460 470 L540 205", m, 24) + e(550, 180, 40, 56, "none", f'stroke="{c}" stroke-width="12" transform="rotate(17 550 180)"'))
    return tools + jar


def cutlery(m, c, d, l):
    fork = r(232, 330, 46, 320, m, 23) + p("M210 150 h90 v110 q0 60 -45 80 q-45 -20 -45 -80 z", m) + line("M240 160v90M270 160v90", d, 9)
    knife = r(377, 390, 46, 260, d, 22) + p("M378 400 V180 q0 -55 45 -55 q20 140 0 275 z", m)
    spoon = r(522, 330, 46, 320, m, 23) + e(545, 240, 62, 100, m) + e(545, 232, 40, 70, l, 'opacity=".6"')
    return fork + knife + spoon


def plate(m, c, d, l):
    return (e(400, 450, 270, 190, d) + e(400, 435, 265, 182, m) + e(400, 435, 190, 126, l)
            + e(400, 435, 165, 106, m) + line("M180 405 q60 -100 190 -115", "#fff", 10, 'opacity=".55"'))


def bowl(m, c, d, l):
    return (p("M165 380 h470 q-10 200 -170 250 h-130 q-160 -50 -170 -250 z", m) + r(320, 620, 160, 28, d, 12)
            + e(400, 380, 235, 68, d) + e(400, 377, 222, 58, l) + e(400, 395, 190, 38, m))


def cup(m, c, d, l):
    return (line("M545 360 q130 -5 100 95 q-25 70 -125 65", c, 40) + p("M240 280 h320 v270 q0 75 -75 75 h-170 q-75 0 -75 -75 z", m)
            + e(400, 280, 160, 40, d) + e(400, 283, 142, 30, l) + e(400, 290, 130, 22, "#7a4b2a") + r(270, 340, 18, 210, l, 9, 'opacity=".6"'))


def glass(m, c, d, l):
    def one(x, s):
        return (p(f"M{x} {s} h160 l-22 {620 - s} q-2 20 -24 20 h-68 q-22 0 -24 -20 z", m, 'opacity=".55"')
                + e(x + 80, s, 80, 20, l, f'stroke="{d}" stroke-width="5"') + r(x + 26, s + 40, 12, 620 - s - 80, "#fff", 6, 'opacity=".7"'))
    return one(215, 250) + one(425, 320)


def dish(m, c, d, l):
    return (r(120, 440, 90, 40, d, 18) + r(590, 440, 90, 40, d, 18) + p("M175 420 h450 q0 190 -140 200 h-170 q-140 -10 -140 -200 z", m)
            + e(400, 420, 228, 52, d) + p("M180 410 q20 -130 220 -135 q200 5 220 135 q-220 40 -440 0 z", m) + e(400, 265, 48, 20, d))


def container(m, c, d, l):
    def box(x, y, w, h):
        return (r(x, y + 34, w, h, "#e8eef0", 24, f'stroke="{shade(c, -.2)}" stroke-width="5" opacity=".92"')
                + r(x - 10, y, w + 20, 46, m, 18) + r(x + 22, y + 70, 14, h - 70, "#fff", 7))
    return box(175, 405, 270, 200) + box(475, 300, 160, 305) + box(245, 210, 130, 145)


def bottle(m, c, d, l):
    return (r(345, 110, 110, 70, d, 20) + r(360, 175, 80, 45, shade(c, -.1), 8) + p("M360 210 h80 q65 30 65 100 v320 q0 45 -45 45 h-120 q-45 0 -45 -45 v-320 q0 -70 65 -100 z", m)
            + r(295, 400, 210, 130, l, 0, 'opacity=".8"') + r(322, 290, 18, 330, "#fff", 9, 'opacity=".45"'))


def flask(m, c, d, l):
    return (line("M525 290 q110 10 100 130 q-8 90 -100 100", d, 34) + r(300, 130, 200, 90, d, 30) + r(280, 215, 240, 36, shade("#b9bec4", 0), 10)
            + r(270, 245, 260, 430, m, 48) + r(270, 590, 260, 30, d) + r(305, 280, 22, 290, "#fff", 11, 'opacity=".4"'))


def rack(m, c, d, l):
    s = line("M200 660V190M600 660V190", d, 22)
    for y in (300, 450, 600):
        s += r(185, y, 430, 24, m, 10)
    jars = "".join(r(x, 225, 62, 75, shade(col, .1), 14) + r(x + 8, 210, 46, 20, d, 6) for x, col in ((250, "#d9702c"), (335, "#2f7d5b"), (420, "#cf2e33")))
    return s + jars + e(320, 425, 80, 24, l) + e(320, 410, 80, 24, "#efece6") + r(450, 370, 90, 80, shade(c, .3), 14) + r(240, 540, 320, 60, shade(c, .5), 12)


def board(m, c, d, l):
    s = r(200, 190, 400, 480, m, 46) + r(360, 110, 80, 100, m, 30) + e(400, 155, 17, 17, "#f4efe6")
    for x, o in ((260, .35), (320, .2), (420, .3), (500, .2), (545, .25)):
        s += line(f"M{x} 240 q30 190 -6 390", d, 7, f'opacity="{o}"')
    return s


def sponge(m, c, d, l):
    s = r(175, 440, 300, 140, m, 26) + r(175, 420, 300, 60, "#2f7d5b", 22)
    s += "".join(e(x, y, 10, 8, d, 'opacity=".5"') for x, y in ((220, 520), (290, 540), (360, 505), (420, 550), (260, 560)))
    return s + e(560, 500, 110, 105, "#aab1b8") + "".join(line(f"M{470 + i * 18} {440 + i * 6} q90 {40 - i * 9} {160 - i * 14} {110 - i * 4}", "#d8dce0", 6) for i in range(5))


def towel(m, c, d, l):
    s = ""
    for i, y in enumerate((470, 360, 250)):
        col = [m, shade(c, .25), m][i]
        s += r(180 + i * 10, y, 440 - i * 20, 130, col, 40) + r(190 + i * 10, y + 82, 420 - i * 20, 16, l, 8) + line(f"M{215 + i * 10} {y + 14} h{370 - i * 20}", d, 6, 'opacity=".25"')
    return s


def mat(m, c, d, l):
    s = p("M225 270 h350 l80 340 h-510 z", m, f'stroke="{d}" stroke-width="10" stroke-linejoin="round"')
    s += p("M265 315 h270 l55 250 h-380 z", "none", f'stroke="{l}" stroke-width="10"')
    return s + "".join(line(f"M{150 + i * 30} 618 v34", c, 9) for i in range(18))


def curtain(m, c, d, l):
    s = r(120, 130, 560, 22, "#8a7a66", 11) + e(120, 141, 22, 22, "#8a7a66") + e(680, 141, 22, 22, "#8a7a66")
    for x in (170, 440):
        s += p(f"M{x} 150 h190 l20 540 q-30 25 -57 0 q-29 25 -58 0 q-29 25 -58 0 q-27 22 -57 0 z", m)
        s += "".join(line(f"M{x + k} 170 q18 250 {(k - 95) / 6:.0f} 490", d, 9, 'opacity=".3"') for k in (48, 96, 144))
        s += "".join(e(x + k, 143, 11, 17, "none", f'stroke="{d}" stroke-width="7"') for k in (30, 95, 160))
    return s


def dispenser(m, c, d, l):
    return (line("M400 250 v-80 h110 v35", "#9aa1a8", 24) + r(350, 240, 100, 45, "#9aa1a8", 10) + r(280, 280, 240, 370, m, 70)
            + r(320, 420, 160, 110, l, 16, 'opacity=".85"') + r(308, 330, 18, 250, "#fff", 9, 'opacity=".4"'))


def holder(m, c, d, l):
    brushes = ""
    for x1, x2, col in ((350, 280, "#2f5da8"), (400, 415, "#dc7a93"), (450, 530, "#2f7d5b")):
        brushes += line(f"M{x1} 440 L{x2} 180", col, 22) + r(x2 - 16, 140, 32, 70, "#efece6", 8, f'transform="rotate({(x2 - x1) / 6:.0f} {x2} 180)"')
    return brushes + p("M270 420 h260 l-20 220 q-3 30 -40 30 h-140 q-37 0 -40 -30 z", m) + e(400, 420, 130, 28, d) + r(300, 470, 16, 160, l, 8, 'opacity=".6"')


def caddy(m, c, d, l):
    s = line("M400 440 V200", d, 24) + r(345, 185, 110, 34, d, 17)
    s += r(215, 300, 70, 170, "#2f5da8", 22) + r(300, 340, 62, 130, "#dc7a93", 18) + r(450, 320, 70, 150, "#2f7d5b", 20) + r(535, 360, 52, 110, "#e3ac25", 16)
    s += p("M160 440 h480 l-30 180 q-6 30 -40 30 h-340 q-34 0 -40 -30 z", m) + r(160, 440, 480, 28, d, 10)
    return s + "".join(r(x, 500, 22, 100, l, 11, 'opacity=".55"') for x in range(230, 580, 65))


def bucket(m, c, d, l):
    return (line("M220 320 C230 100 570 100 580 320", "#9aa1a8", 14) + p("M205 310 h390 l-45 340 q-5 30 -45 30 h-210 q-40 0 -45 -30 z", m)
            + e(400, 310, 198, 48, d) + e(400, 314, 178, 36, shade(c, .2)) + e(218, 325, 16, 16, d) + e(582, 325, 16, 16, d)
            + line("M255 380 l28 250", l, 16, 'opacity=".55"'))


def basin(m, c, d, l):
    return (p("M120 390 h560 l-70 180 q-20 50 -90 55 h-240 q-70 -5 -90 -55 z", m) + e(400, 390, 285, 90, d)
            + e(400, 386, 268, 78, c) + e(400, 402, 225, 56, shade(c, -.18)) + line("M190 370 q60 -55 190 -58", l, 12, 'opacity=".6"'))


def comb(m, c, d, l):
    s = e(300, 290, 110, 140, m) + e(300, 285, 76, 102, d) + r(275, 410, 50, 250, m, 25)
    s += "".join(e(300 + dx, 285 + dy, 7, 7, l) for dx in (-45, -15, 15, 45) for dy in (-60, -20, 20, 60))
    s += r(480, 220, 70, 430, d, 30) + "".join(r(540, 240 + i * 28, 80, 13, d, 6) for i in range(14))
    return s


def pouch(m, c, d, l):
    return (p("M170 340 q230 -55 460 0 l25 260 q0 45 -45 45 h-420 q-45 0 -45 -45 z", m) + line("M190 352 q210 -45 420 0", d, 14)
            + line("M570 345 l60 55", "#d8b25c", 12) + e(636, 410, 18, 24, "#d8b25c") + r(300, 455, 200, 70, l, 18, 'opacity=".8"'))


def bedsheet(m, c, d, l):
    s = p("M130 470 l90 -200 h360 l90 200 z", m) + r(130, 465, 540, 140, shade(c, -.08), 22)
    s += r(245, 285, 140, 72, "#f6f3ee", 26) + r(415, 285, 140, 72, "#f6f3ee", 26)
    s += p("M180 390 h440 l18 40 h-476 z", l) + "".join(line(f"M{x} 490 v95", l, 8, 'opacity=".5"') for x in range(190, 640, 60))
    return s + r(160, 600, 30, 60, "#87573a", 6) + r(610, 600, 30, 60, "#87573a", 6)


def blanket(m, c, d, l):
    s = r(160, 300, 480, 340, m, 50) + r(160, 300, 480, 110, shade(c, .18), 50)
    for x in range(230, 600, 90):
        s += line(f"M{x} 320 V625", l, 14, 'opacity=".5"')
    for y in (470, 555):
        s += line(f"M180 {y} H620", d, 14, 'opacity=".35"')
    return s


def pillow(m, c, d, l):
    def one(y, col):
        return p(f"M170 {y} q230 -55 460 0 q30 100 0 200 q-230 55 -460 0 q-30 -100 0 -200 z", col, f'stroke="{d}" stroke-width="5"')
    return one(390, shade(c, -.06)) + one(250, m) + line("M230 290 q170 -35 340 0", l, 9, 'opacity=".8"')


def rug(m, c, d, l):
    s = p("M230 250 h340 l90 380 h-520 z", m)
    s += p("M265 290 h270 l62 290 h-394 z", "none", f'stroke="{l}" stroke-width="16"')
    s += p("M400 330 l85 95 l-85 100 l-85 -100 z", d) + p("M400 375 l42 50 l-42 52 l-42 -52 z", l)
    return s + "".join(line(f"M{145 + i * 30} 640 v30", d, 8) for i in range(18))


def cushion(m, c, d, l):
    return (p("M190 220 q210 45 420 0 q-45 205 0 420 q-210 -45 -420 0 q45 -215 0 -420 z", m, f'stroke="{d}" stroke-width="6"')
            + e(400, 430, 105, 105, "none", f'stroke="{l}" stroke-width="16"') + e(400, 430, 46, 46, l))


def vase(m, c, d, l):
    stems = line("M400 330 q-20 -130 -100 -180M400 330 q10 -140 5 -215M400 330 q40 -110 110 -140", "#5c7a4a", 10)
    blooms = "".join(e(x, y, 34, 34, col) + e(x, y, 12, 12, "#f3d27a") for x, y, col in ((300, 150, "#cf2e33"), (405, 112, "#e8a0a8"), (512, 188, "#d9702c")))
    return stems + blooms + p("M350 320 h100 q-5 45 40 90 q55 55 40 150 q-15 105 -130 105 q-115 0 -130 -105 q-15 -95 40 -150 q45 -45 40 -90 z", m) + e(400, 322, 52, 14, d) + line("M300 500 q-5 70 40 120", l, 14, 'opacity=".6"')


def clock(m, c, d, l):
    s = e(400, 420, 250, 250, m) + e(400, 420, 205, 205, "#f8f5ef")
    s += "".join(line("M400 232 v26", "#444", 9, f'transform="rotate({a} 400 420)"') for a in range(0, 360, 30))
    return s + line("M400 420 V300", "#222", 16) + line("M400 420 L490 465", "#222", 16) + e(400, 420, 17, 17, "#cf2e33")


def basket(m, c, d, l):
    s = line("M265 330 q0 -110 135 -110 q135 0 135 110", d, 26) + p("M190 320 h420 l-40 320 q-5 35 -45 35 h-250 q-40 0 -45 -35 z", m)
    s += "".join(line(f"M{198 + i * 5} {385 + i * 70} h{404 - i * 10}", d, 8, 'opacity=".45"') for i in range(4))
    s += "".join(line(f"M{x} 335 L{400 + (x - 400) * .82:.0f} 665", l, 8, 'opacity=".6"') for x in range(240, 600, 55))
    return s + r(175, 300, 450, 45, shade(c, -.15), 20)


def mop(m, c, d, l):
    s = line("M560 110 L380 520", "#9aa1a8", 26) + line("M560 110 L520 200", c, 34) + r(310, 500, 130, 50, d, 16, 'transform="rotate(14 375 525)"')
    s += "".join(line(f"M{320 + i * 17} {540 + i * 4} q{-70 + i * 16} 60 {-90 + i * 22} 130", shade(c, (i % 3) * .2), 18) for i in range(8))
    return s


def broom(m, c, d, l):
    s = line("M400 90 V480", "#b5824d", 30) + r(385, 80, 30, 80, m, 15) + p("M340 470 h120 l20 50 h-160 z", d) + p("M320 515 h160 l60 170 h-280 z", m)
    s += "".join(line(f"M{335 + i * 17} 540 L{282 + i * 30} 680", d, 5, 'opacity=".5"') for i in range(9))
    return s + r(318, 510, 164, 30, d, 8)


def brush(m, c, d, l):
    s = p("M180 440 q20 -110 220 -115 q200 5 220 115 q0 30 -30 30 h-380 q-30 0 -30 -30 z", m)
    s += line("M300 395 q100 -65 200 0", d, 22)
    return s + "".join(line(f"M{205 + i * 28} 470 v95", shade(c, .35), 14) for i in range(15))


def dustbin(m, c, d, l):
    s = p("M235 280 h330 l-30 370 q-3 30 -40 30 h-190 q-37 0 -40 -30 z", m) + r(215, 225, 370, 62, d, 22) + r(360, 190, 80, 40, d, 14)
    s += "".join(line(f"M{x} 340 L{400 + (x - 400) * .9:.0f} 620", d, 10, 'opacity=".35"') for x in (310, 370, 430, 490))
    return s + r(330, 660, 140, 30, "#444", 8)


def detergent(m, c, d, l):
    return (r(300, 135, 100, 70, d, 18) + p("M270 200 h170 q10 30 60 35 q55 10 55 70 v330 q0 45 -45 45 h-260 q-45 0 -45 -45 v-340 q10 -80 65 -95 z", m)
            + line("M470 310 q45 0 40 90 l-5 70", l, 30) + r(240, 400, 220, 175, "#f8f5ef", 20) + e(350, 465, 44, 44, shade(c, .2))
            + r(285, 525, 130, 16, d, 8) + e(580, 250, 34, 34, l, 'opacity=".8"') + e(625, 180, 20, 20, l, 'opacity=".8"'))


def cloth(m, c, d, l):
    s = ""
    for i, col in enumerate((shade(c, -.15), shade(c, .25), m)):
        x, y = 185 + i * 35, 420 - i * 90
        s += r(x, y, 360, 200, col, 26, f'transform="rotate({-8 + i * 7} {x + 180} {y + 100})"')
        s += r(x + 22, y + 22, 316, 156, "none", 16, f'stroke="{l}" stroke-width="5" stroke-dasharray="14 10" transform="rotate({-8 + i * 7} {x + 180} {y + 100})"')
    return s


def pegs(m, c, d, l):
    def peg(x, y, a, col):
        return (f'<g transform="rotate({a} {x} {y})">' + r(x - 36, y - 130, 30, 260, col, 14) + r(x + 6, y - 130, 30, 260, col, 14)
                + e(x, y - 25, 40, 30, "none", 'stroke="#8b8f95" stroke-width="10"') + "</g>")
    return peg(265, 420, -24, shade(c, .2)) + peg(410, 400, 8, m) + peg(550, 440, 30, d)


def hanger(m, c, d, l):
    s = ""
    for dy, col in ((140, shade(c, .35)), (70, d), (0, m)):
        s += line(f"M400 {330 + dy} v-35 q0 -35 35 -45 q38 -15 25 -52 q-18 -40 -60 -20 q-18 10 -18 30", "#9aa1a8", 14)
        s += line(f"M400 {330 + dy} L170 {455 + dy} q-20 28 15 30 H615 q35 -2 15 -30 Z", col, 24)
    return s


def babybottle(m, c, d, l):
    return (p("M355 190 q0 -80 45 -80 q45 0 45 80 z", "#e6b98c") + r(310, 180, 180, 70, m, 18) + p("M320 250 h160 q30 40 30 90 v290 q0 45 -45 45 h-130 q-45 0 -45 -45 v-290 q0 -50 30 -90 z", "#eef4f6", f'stroke="{d}" stroke-width="7"')
            + p("M294 450 h212 v180 q0 40 -40 40 h-132 q-40 0 -40 -40 z", shade(c, .55)) + "".join(line(f"M320 {y} h55", d, 8) for y in range(330, 620, 55)))


def lotion(m, c, d, l):
    return (r(225, 190, 90, 55, d, 14) + r(190, 240, 160, 400, m, 55) + r(215, 360, 110, 150, "#fdfbf7", 20)
            + r(400, 330, 90, 50, d, 12) + r(375, 375, 140, 265, shade(c, .3), 45) + r(395, 450, 100, 100, "#fdfbf7", 16)
            + e(590, 590, 80, 52, shade(c, .15)) + r(510, 548, 160, 30, d, 12) + e(270, 435, 28, 28, c) + e(445, 500, 22, 22, c))


def romper(m, c, d, l):
    return (p("M300 160 q100 70 200 0 l120 80 l-45 110 l-55 -25 v200 q35 60 30 140 h-100 l-30 -90 h-40 l-30 90 h-100 q-5 -80 30 -140 v-200 l-55 25 l-45 -110 z", m)
            + line("M305 165 q95 70 190 0", d, 16) + line("M400 250 v260", d, 6) + "".join(e(400, y, 11, 11, l) for y in (275, 340, 405, 470))
            + e(400, 560, 11, 11, l))


def toy(m, c, d, l):
    def cube(x, y, col, mark):
        return r(x, y, 160, 160, col, 24) + r(x + 24, y + 24, 112, 112, "#fdfbf7", 16) + f'<text x="{x + 80}" y="{y + 112}" font-family="Arial" font-weight="bold" font-size="92" text-anchor="middle" fill="{col}">{mark}</text>'
    return cube(215, 470, c, "A") + cube(425, 470, "#2f5da8", "2") + cube(320, 300, "#e3ac25", "C") + p("M330 295 l70 -130 l70 130 z", "#2f7d5b")


def backpack(m, c, d, l):
    return (line("M330 230 q0 -100 70 -100 q70 0 70 100", d, 28) + line("M250 320 q-80 80 -50 270M550 320 q80 80 50 270", d, 34)
            + p("M225 310 q0 -130 175 -130 q175 0 175 130 v310 q0 50 -50 50 h-250 q-50 0 -50 -50 z", m)
            + r(270, 450, 260, 180, shade(c, -.12), 40) + line("M295 490 h210", l, 10) + line("M270 300 q130 -55 260 0", l, 10) + e(505, 500, 12, 22, l))


def dress(m, c, d, l):
    return (p("M325 130 q75 65 150 0 l40 25 q-30 120 -35 170 l135 340 q-215 55 -430 0 l135 -340 q-5 -50 -35 -170 z", m)
            + r(318, 315, 164, 34, d, 12) + line("M330 135 q70 62 140 0", d, 9) + line("M355 360 L290 650M445 360 L510 650M400 360 V660", d, 7, 'opacity=".28"'))


def top(m, c, d, l):
    return (p("M295 170 q105 80 210 0 l165 85 l-55 135 l-75 -30 v290 q-140 25 -280 0 v-290 l-75 30 l-55 -135 z", m)
            + line("M300 174 q100 80 200 0", d, 20) + line("M262 360 v-70M538 360 v-70", d, 6, 'opacity=".4"') + line("M265 630 q135 22 270 0", d, 6, 'opacity=".4"'))


def shirt(m, c, d, l):
    return (p("M310 160 h180 l150 75 l20 330 l-85 8 l-35 -230 v312 q-140 20 -280 0 v-312 l-35 230 l-85 -8 l20 -330 z", m)
            + p("M310 158 l90 85 l-55 40 l-55 -112 z", l, f'stroke="{d}" stroke-width="5"') + p("M490 158 l-90 85 l55 40 l55 -112 z", l, f'stroke="{d}" stroke-width="5"')
            + line("M400 245 v410", d, 6) + "".join(e(418, y, 9, 9, d) for y in range(290, 640, 70)) + r(300, 340, 68, 70, "none", 8, f'stroke="{d}" stroke-width="5"'))


def jacket(m, c, d, l):
    return (p("M300 150 h200 l130 75 l45 390 l-95 15 l-40 -270 v315 h-280 v-315 l-40 270 l-95 -15 l45 -390 z", m)
            + p("M300 150 l100 120 l100 -120 l-40 -15 h-120 z", d) + line("M400 270 v395", l, 9) + r(283, 640, 234, 35, d, 8)
            + line("M295 500 l55 45M505 500 l-55 45", d, 12))


def skirt(m, c, d, l):
    return (r(285, 200, 230, 55, d, 14) + p("M290 250 h220 l115 390 q-225 55 -450 0 z", m)
            + "".join(line(f"M{400 + k * 36} 265 L{400 + k * 80} 650", d, 8, 'opacity=".3"') for k in (-2, -1, 0, 1, 2)))


def trousers(m, c, d, l):
    return (p("M275 140 h250 l40 520 h-115 l-50 -350 l-50 350 h-115 z", m) + r(275, 140, 250, 48, d, 8)
            + line("M400 190 v110 M290 205 q15 65 70 70 M510 205 q-15 65 -70 70", d, 7) + e(418, 164, 10, 10, l))


def leggings(m, c, d, l):
    return (p("M300 150 h200 q35 170 -10 320 l-10 200 h-65 l-15 -320 l-15 320 h-65 l-10 -200 q-45 -150 -10 -320 z", m)
            + r(298, 150, 204, 60, d, 10) + line("M330 240 q-18 140 20 250", l, 10, 'opacity=".4"'))


def shorts(m, c, d, l):
    return (p("M255 240 h290 l40 330 h-155 l-30 -170 l-30 170 h-155 z", m) + r(255, 240, 290, 55, d, 8)
            + line("M400 295 v100", d, 7) + line("M380 280 q-10 50 -30 70M420 280 q10 50 30 70", l, 9))


def innerwear(m, c, d, l):
    def brief(x, y, col):
        return (p(f"M{x} {y} h230 l-12 95 q-65 10 -80 95 h-46 q-15 -85 -80 -95 z", col) + r(x, y, 230, 34, d, 8))
    return brief(160, 260, shade(c, .3)) + brief(410, 260, d if c != COLOURS["Black"] else "#8b8f95") + brief(285, 480, m)


def shoe_sole(colour):
    return p("M135 525 h545 q15 75 -55 80 h-440 q-60 -5 -50 -80 z", colour)


def sneaker(m, c, d, l):
    return (p("M150 525 v-170 q55 -35 105 5 q45 40 105 15 l110 80 q70 40 160 45 q50 10 45 55 z", m)
            + shoe_sole("#f7f5f1") + line("M145 570 h520", d, 9) + "".join(line(f"M{330 + i * 40} {393 + i * 28} l-38 48", "#fff", 12) for i in range(4))
            + line("M185 470 q130 20 225 40", l, 20) + e(214, 395, 38, 22, d))


def formal(m, c, d, l):
    return (p("M150 535 v-160 q70 -30 125 10 q55 30 115 15 q80 85 210 100 q75 10 75 45 z", m)
            + p("M135 530 h545 q5 45 -45 45 h-365 v30 h-135 z", shade(c, -.45)) + line("M335 430 l-30 40M375 445 l-30 40", l, 8) + line("M480 470 q85 30 160 45", "#fff", 10, 'opacity=".35"'))


def sandal(m, c, d, l):
    return (e(400, 560, 270, 55, shade(c, -.35)) + e(400, 535, 270, 52, "#c9a173") + line("M250 525 q20 -140 115 -140 q90 5 100 135", m, 46)
            + line("M470 525 q30 -100 90 -90 q55 10 60 90", m, 38) + line("M190 520 q-5 -130 55 -165 h60", m, 24) + e(365, 388, 18, 12, "#d8b25c"))


def slipper(m, c, d, l):
    def one(x, a):
        return (f'<g transform="rotate({a} {x} 430)">' + e(x, 430, 115, 250, d) + e(x, 418, 112, 245, m) + e(x, 460, 75, 140, l, 'opacity=".5"')
                + p(f"M{x - 112} 330 q112 -130 224 0 v75 q-112 -75 -224 0 z", shade(c, -.2)) + "</g>")
    return one(280, -9) + one(530, 9)


def heel(m, c, d, l):
    return (p("M170 300 q30 -45 75 -15 q45 130 185 205 q100 45 200 60 q35 25 0 50 h-175 q-90 -5 -140 -75 q-30 -35 -80 -45 q-75 -20 -65 -180 z", m)
            + p("M178 455 l62 25 l-18 170 h-24 z", d) + line("M270 350 q50 90 170 150", l, 14, 'opacity=".55"'))


def boot(m, c, d, l):
    return (p("M250 160 h175 v260 q30 70 130 80 q105 15 105 80 v20 h-410 z", m) + r(238, 150, 200, 55, d, 18)
            + p("M235 590 h440 q0 55 -50 55 h-240 l-10 -25 l-25 25 h-115 z", shade(c, -.45))
            + "".join(line(f"M360 {y} h62", l, 11) for y in (250, 300, 350, 400)) + line("M275 240 v320", "#fff", 10, 'opacity=".25"'))


def handbag(m, c, d, l):
    return (line("M290 340 q0 -185 110 -185 q110 0 110 185", d, 30) + p("M205 320 h390 l45 300 q5 40 -40 40 h-400 q-45 0 -40 -40 z", m)
            + r(205, 320, 390, 40, d, 10) + r(360, 390, 80, 55, "#d8b25c", 14) + line("M215 580 h370", l, 7, 'stroke-dasharray="16 14"'))


def wallet(m, c, d, l):
    return (r(250, 260, 300, 180, "#2f7d5b", 16, 'transform="rotate(-9 400 350)"') + r(270, 290, 260, 160, "#efece6", 14)
            + r(170, 340, 460, 300, m, 36) + r(470, 430, 180, 120, d, 28) + e(515, 490, 22, 22, "#d8b25c")
            + r(192, 362, 416, 256, "none", 24, f'stroke="{l}" stroke-width="5" stroke-dasharray="14 11"'))


def belt(m, c, d, l):
    s = e(400, 440, 250, 185, "none", f'stroke="{c}" stroke-width="70"') + e(400, 440, 250, 185, "none", f'stroke="{l}" stroke-width="4" stroke-dasharray="14 11"')
    s += p("M430 600 q110 20 215 -30 l30 62 q-115 55 -250 35 z", m)
    return s + r(300, 570, 140, 108, "none", 20, 'stroke="#c9ced4" stroke-width="24"') + line("M370 624 h80", "#c9ced4", 14)


def cap(m, c, d, l):
    return (p("M180 500 q0 -250 220 -250 q190 0 210 210 v40 z", m) + p("M470 462 q190 -10 250 75 q-70 45 -260 -15 z", d)
            + r(180, 478, 300, 45, d, 18) + e(398, 250, 30, 15, d) + line("M400 262 q-70 60 -80 215M400 262 q85 55 105 200", l, 6, 'opacity=".6"'))


def hat(m, c, d, l):
    return (e(400, 525, 290, 90, m) + p("M265 520 q-5 -260 135 -265 q140 5 135 265 q-135 50 -270 0 z", m)
            + p("M268 455 q132 42 264 0 l3 55 q-135 50 -270 0 z", d) + line("M145 525 q70 65 255 67", l, 9, 'opacity=".55"'))


def sunglasses(m, c, d, l):
    lens = f'stroke="{c}" stroke-width="28"'
    return (line("M165 390 l-55 -80M635 390 l55 -80", c, 24) + e(265, 430, 108, 92, "#33454f", lens) + e(535, 430, 108, 92, "#33454f", lens)
            + line("M370 405 q30 -35 60 0", c, 24) + line("M215 395 l55 -30M485 395 l55 -30", "#fff", 14, 'opacity=".55"'))


def necklace(m, c, d, l):
    s = line("M200 180 q10 330 200 340 q190 -10 200 -340", c, 10)
    s += "".join(e(x, y, 17, 17, m) for x, y in ((213, 290), (242, 380), (290, 455), (345, 500), (455, 500), (510, 455), (558, 380), (587, 290)))
    s += p("M400 510 l48 58 l-48 70 l-48 -70 z", "#cf2e33")
    return s + "".join(e(x, 640, 26, 26, "none", f'stroke="{c}" stroke-width="12"') for x in (215, 585))


def scarf(m, c, d, l):
    s = p("M250 230 q150 -90 300 0 q-10 70 -75 75 q-75 -45 -150 0 q-65 -5 -75 -75 z", d)
    s += p("M300 275 l105 25 l-60 340 h-120 z", m) + p("M425 290 l80 -20 l85 310 l-115 30 z", shade(c, .15))
    s += "".join(line(f"M{232 + i * 22} 645 v45", c, 8) for i in range(6)) + "".join(line(f"M{480 + i * 21} {614 - i * 6} l10 43", c, 8) for i in range(6))
    return s + line("M285 420 l95 16M272 490 l95 16", l, 16)


def book(m, c, d, l):
    s = ""
    for i, col in enumerate((shade(c, -.3), "#2f5da8", m)):
        x, y = 205 + i * 30, 270 - i * 55
        s += r(x, y + 170, 330, 260, "#fdfbf7", 14) + r(x - 14, y + 160, 330, 260, col, 18) + r(x - 14, y + 160, 38, 260, d, 10, 'opacity=".5"')
    return s + r(330, 325, 180, 60, "#fdfbf7", 10) + line("M355 348 h130M355 366 h90", "#999", 7)


def pen(m, c, d, l):
    def one(x, col, a):
        return (f'<g transform="rotate({a} {x} 420)">' + r(x - 24, 180, 48, 430, col, 20) + r(x - 24, 180, 48, 110, shade(col, -.3), 20)
                + p(f"M{x - 24} 605 h48 l-24 75 z", "#c9ced4") + r(x + 20, 195, 12, 130, "#c9ced4", 6) + "</g>")
    return one(290, "#2b2b2e", -14) + one(400, c, 0) + one(510, "#2f5da8", 14)


def pencil(m, c, d, l):
    s = ""
    for i, col in enumerate((c, "#2f5da8", "#2f7d5b", "#e3ac25", "#6f508f")):
        x = 240 + i * 80
        s += r(x - 27, 250 + (i % 2) * 40, 54, 300, col) + p(f"M{x - 27} {251 + (i % 2) * 40} l27 -95 l27 95 z", "#e6c394") + p(f"M{x - 9} {188 + (i % 2) * 40} l9 -32 l9 32 z", col)
    return s + r(190, 500, 420, 170, shade(c, -.2), 26) + r(230, 540, 340, 80, "#fdfbf7", 16)


def geometry(m, c, d, l):
    return (r(150, 500, 500, 160, m, 24) + r(180, 530, 440, 100, l, 14) + p("M180 470 l0 -310 l210 310 z", "#7fb7d9", 'opacity=".75"')
            + p("M230 425 v-145 l100 145 z", "#f5f3ea") + p("M400 470 a125 125 0 0 1 250 0 z", "#e3ac25", 'opacity=".8"') + p("M470 470 a55 55 0 0 1 110 0 z", "#f5f3ea")
            + line("M430 160 L380 330M430 160 L490 330", "#8b8f95", 18) + e(430, 160, 24, 24, d))


def lunchbox(m, c, d, l):
    return (line("M310 290 v-50 q0 -40 40 -40 h100 q40 0 40 40 v50", d, 28) + r(165, 285, 470, 130, m, 46) + r(180, 405, 440, 240, shade(c, .15), 46)
            + r(165, 385, 470, 40, d, 16) + r(365, 370, 70, 90, "#fdfbf7", 16) + r(230, 500, 340, 70, l, 20, 'opacity=".7"'))


def organiser(m, c, d, l):
    s = line("M250 430 L215 210", "#2f5da8", 22) + line("M295 430 L310 180", "#e3ac25", 22) + r(375, 200, 65, 230, "#efece6", 6) + line("M520 430 L575 215", "#2f7d5b", 22)
    return s + r(180, 390, 140, 260, m, 20) + r(325, 340, 170, 310, shade(c, -.1), 20) + r(500, 440, 120, 210, shade(c, .15), 20) + r(155, 630, 490, 35, d, 14)


def stool(m, c, d, l):
    return (p("M250 320 l-55 340 h55 l45 -320 z", d) + p("M550 320 l55 340 h-55 l-45 -320 z", d) + p("M330 330 l-10 300 h45 l5 -300 z", shade(c, -.15))
            + p("M470 330 l10 300 h-45 l-5 -300 z", shade(c, -.15)) + e(400, 320, 205, 80, d) + e(400, 305, 205, 76, m) + r(355, 292, 90, 26, d, 13))


SHAPES = {f.__name__: f for f in (
    pot, sufuria, pan, utensils, cutlery, plate, bowl, cup, glass, dish, container, bottle, flask, rack, board,
    sponge, towel, mat, curtain, dispenser, holder, caddy, bucket, basin, comb, pouch, bedsheet, blanket, pillow,
    rug, cushion, vase, clock, basket, mop, broom, brush, dustbin, detergent, cloth, pegs, hanger, babybottle,
    lotion, romper, toy, backpack, dress, top, shirt, jacket, skirt, trousers, leggings, shorts, innerwear, sneaker,
    formal, sandal, slipper, heel, boot, handbag, wallet, belt, cap, hat, sunglasses, necklace, scarf, book, pen,
    pencil, geometry, lunchbox, organiser, stool)}


def item(shape, colour, uid):
    c = COLOURS[colour]
    d, l = shade(c, -.3), shade(c, .45)
    gradient = (f'<linearGradient id="{uid}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{shade(c, -.12)}"/>'
                f'<stop offset=".35" stop-color="{shade(c, .16)}"/><stop offset="1" stop-color="{shade(c, -.2)}"/></linearGradient>')
    body = SHAPES[shape](f"url(#{uid})", c, d, l)
    # Gradient strokes do not render on straight lines, so strokes use the flat colour.
    body = body.replace(f'stroke="url(#{uid})"', f'stroke="{c}"')
    return f"<defs>{gradient}</defs>{body}"


def product_svg(shape, colour, backdrop, detail=False):
    a, b = BACKDROPS[backdrop]
    view = "170 170 460 460" if detail else "0 0 800 800"
    floor = e(400, 685, 260, 26, "#000", 'opacity=".09"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" width="800" height="800">'
            f'<rect width="800" height="800" fill="{a}"/>'
            + (f'<circle cx="400" cy="400" r="290" fill="{b}" opacity=".55"/>' if not detail else "")
            + floor + item(shape, colour, "g0") + "</svg>")


def scene_svg(items, bg, width=1200, height=800, align=.5):
    """A still-life of several items, for room tiles and banners."""
    a, b = bg
    scale = height / 800 * .72
    step = 800 * scale * .62
    start = width * align - (step * (len(items) - 1) + 800 * scale) / 2
    body = f'<rect width="{width}" height="{height}" fill="{a}"/><rect y="{height * .76:.0f}" width="{width}" height="{height * .24:.0f}" fill="{b}"/>'
    for i, (shape, colour) in enumerate(items):
        lift = height * .84 - 685 * scale - (height * .06 if i % 2 else 0)
        body += f'<g transform="translate({start + i * step:.0f} {lift:.0f}) scale({scale:.3f})">{e(400, 690, 250, 24, "#000", "opacity=\".12\"")}{item(shape, colour, f"s{i}")}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">{body}</svg>'
