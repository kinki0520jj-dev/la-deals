# Gouache-style illustrations for the painted map: flat shapes, no outlines. Run `python art.py`; it writes art.svg (inlined into the page).
# All drawings are our own. Every place in places.json needs one here (w-<id>) and one in icons.py (i-<id>).
import math
CR, SH, DK, WH, GL = '#f3ead8', '#dccdb1', '#4b5560', '#fffdf8', '#9cc3d5'
GR, GD, GLT, TR, TD = '#2f8a4c', '#1f6a39', '#62b06c', '#a06c43', '#7c4f2e'
RD, OR, YE, PK, TE, BL, NV, SA = '#d9523f', '#ee8a3c', '#f7c94b', '#f19aa8', '#3c9c9c', '#4a86bd', '#2c4a73', '#f2d8a0'
p = lambda d, f, x='': f'<path d="{d}" fill="{f}"{x}/>'
l = lambda d, s, w=2: f'<path d="{d}" fill="none" stroke="{s}" stroke-width="{w:.3g}"/>'
r = lambda x, y, w, h, f, q=0: f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}"' + (f' rx="{q}"' if q else '') + '/>'
c = lambda x, y, q, f: f'<circle cx="{x:.4g}" cy="{y:.4g}" r="{q:.3g}" fill="{f}"/>'
e = lambda x, y, a, b, f, t=0: f'<ellipse cx="{x:.4g}" cy="{y:.4g}" rx="{a:.3g}" ry="{b:.3g}" fill="{f}"' + (f' transform="rotate({t} {x:.4g} {y:.4g})"' if t else '') + '/>'
g = lambda t, s: f'<g transform="{t}">{s}</g>'
at = lambda x, y, q, a: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
xy = lambda *P: 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in P) + 'Z'
rep = lambda xs, f: ''.join(f(x) for x in xs)


def frond(x, y, a, L, f, rib, droop=.9):
    """one palm leaf: a curved spine with cut, hanging leaflets"""
    A = math.radians(a); n = 8
    S = [(x + L * t * math.cos(A), y + L * t * math.sin(A) + droop * L * t * t * .75) for t in (i / n for i in range(n + 1))]
    top, bot = [], []
    for i, (u, v) in enumerate(S):
        t = i / n; w = L * .17 * math.sin(math.pi * min(1, t * .86 + .1)); top.append((u, v - w * .55))
        if i < n:
            u2, v2 = S[i + 1]; bot += [(u, v + w * .25), ((u + u2) / 2 + math.cos(A) * L * .05, (v + v2) / 2 + w * 1.5)]
    return p(xy(*top, *bot[::-1]), f) + l('M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in S[:-1:2]), rib, L * .022)


def palm(x, y, h, L, lean=0):
    tx, ty, w = x + lean, y - h, h * .045 + 1.2
    s = p(f'M{x - w * 1.5:.1f} {y}Q{x + lean * .2 - w:.1f} {y - h * .5:.1f} {tx - w * .8:.1f} {ty}H{tx + w * .8:.1f}Q{x + lean * .2 + w:.1f} {y - h * .5:.1f} {x + w * 1.6:.1f} {y}Z', TR)
    for i in range(1, 8):
        t = i / 8; k = x + lean * t * t; s += l(f'M{k - w:.1f} {y - h * t:.1f}q{w:.1f} {w * .8:.1f} {w * 2:.1f} 0', TD, w * .28)
    for a, f, rb in ((-168, GD, GR), (-12, GD, GR), (-120, GD, GR), (-62, GD, GR), (172, GR, GLT), (8, GR, GLT), (-145, GR, GLT), (-35, GR, GLT), (-92, GR, GLT)):
        s += frond(tx, ty, a, L, f, rb)
    return s + c(tx - w, ty + w * .6, w * .9, TD) + c(tx + w, ty + w * .7, w * .9, TR)


def tree(x, y, s, f=GR):
    return r(x - s * .1, y - s * .5, s * .2, s * .5, TD) + c(x, y - s * .85, s * .5, f) + c(x - s * .3, y - s * .6, s * .34, f) + c(x + s * .32, y - s * .6, s * .34, GD) + c(x - s * .12, y - s * .95, s * .22, GLT)


def wheel(x, y, q, cars, frame=WH):
    s = p(f'M{x - 2} {y}L{x - q * .6:.1f} {y + q * 1.28:.1f}h4L{x} {y + 6}L{x + q * .6 - 4:.1f} {y + q * 1.28:.1f}h4L{x + 2} {y}Z', DK)
    s += f'<circle cx="{x}" cy="{y}" r="{q}" fill="{GL}" fill-opacity=".6" stroke="{NV}" stroke-width="{q * .1:.1f}"/><circle cx="{x}" cy="{y}" r="{q * .62:.1f}" fill="none" stroke="{frame}" stroke-width="{q * .06:.1f}"/>'
    s += l(''.join('M%.1f %.1fL%.1f %.1f' % (*at(x, y, q, a), *at(x, y, q, a + 180)) for a in range(0, 180, 30)), frame, q * .06)
    for i, a in enumerate(range(15, 375, 30)):
        s += c(*at(x, y, q * 1.02, a), q * .15, cars[i % len(cars)])
    return s + c(x, y, q * .16, RD)


def rays(x, y, a, b, n, f, w):
    return ''.join(p(xy(at(x, y, a, i * 360 / n - w), at(x, y, b if i % 2 else b * .84, i * 360 / n), at(x, y, a, i * 360 / n + w)), f) for i in range(n))


def honey():
    s = ''
    for j in range(6):
        for i in range(12):
            x, y = 12 + i * 6.6 + (j % 2) * 3.3, 27 + j * 6.4 - i * .35
            if x < 86 and not (37 < x < 59 and 35 < y < 54): s += e(x, y, 2.1, 1.1, '#a9a69e', -32)
    return s


def face(x, y):
    return c(x - 7, y - 3, 2.3, DK) + c(x + 7, y - 3, 2.3, DK) + l(f'M{x - 7} {y + 5}q7 7 14 0', DK, 2.2) + e(x - 12, y + 4, 3.4, 2.2, RD) + e(x + 12, y + 4, 3.4, 2.2, RD) + l(f'M{x} {y - 2}v5h-2', OR, 1.8)


def lamp(x, y, h, f=YE):
    return r(x - 1.1, y - h, 2.2, h, '#8f9aa0') + r(x - 2.4, y - 5, 4.8, 5, '#7c878d') + r(x - 4, y - h, 8, 1.6, '#7c878d') + c(x, y - h - 4, 4.4, f) + c(x - 1.2, y - h - 5.2, 1.5, WH)


def waves(y, x0=2, n=6, f=BL):
    return p(f'M{x0} {y}' + 'q4 -5 8 0t8 0' * n + f'v9H{x0}Z', f)


def flower(x, y, q, f, d):
    return ''.join(e(*at(x, y, q * .55, a), q * .5, q * .4, f if i % 2 else d, a) for i, a in enumerate(range(0, 360, 60))) + ''.join(e(*at(x, y, q * .28, a), q * .3, q * .24, d if i % 2 else f, a) for i, a in enumerate(range(30, 390, 72))) + c(x, y, q * .17, YE)


A = {
 'broad': p('M8 78H92V84H8Z', '#c9bfae') + p('M14 60H88V79H14Z', GL) + rep(range(22, 88, 11), lambda x: r(x, 60, 1.6, 19, '#6f93a4'))
    + p('M6 24L94 18V62L70 66L40 57L10 68Z', WH) + p('M86 18.5L94 18V62L86 63.4Z', SH) + p('M6 24L94 18V21L6 27Z', SH) + honey()
    + p('M36 45Q48 33 60 43Q50 54 36 45Z', '#8f8b84') + p('M39 45Q48 37 57 43.5Q49 49 39 45Z', '#5d6468') + tree(12, 84, 13) + tree(90, 85, 11, GLT) + c(60, 79, 1.8, RD) + r(58.4, 80.5, 3.2, 5, RD, 1),
 'hammer': g('rotate(-38 50 50)', r(45, 34, 11, 60, '#c98b55', 4) + r(45, 34, 4, 60, '#dda56e', 2) + r(44, 76, 13, 18, RD, 4) + r(22, 16, 46, 21, '#7e8f99', 3) + r(22, 16, 46, 7, '#a3b2ba', 3) + p('M68 17Q84 16 92 32Q80 28 68 35Z', '#7e8f99') + r(17, 13, 8, 27, '#65757f', 2))
    + p('M82 56l3 8l8 3l-8 3l-3 8l-3 -8l-8 -3l8 -3z', YE) + p('M22 60l2 5.5l5.5 2l-5.5 2l-2 5.5l-2 -5.5l-5.5 -2l5.5 -2z', OR) + c(88, 44, 2.4, PK) + c(30, 84, 2.2, TE),
 'gettyc': p('M0 88Q16 60 50 62Q84 60 100 88Z', GR) + p('M0 88Q20 70 44 74Q30 80 30 88Z', GLT) + r(8, 44, 22, 26, WH) + rep((11, 17, 23), lambda x: r(x, 49, 4, 6, GL) + r(x, 59, 4, 6, GL))
    + p('M30 32Q44 26 58 32V70H30Z', CR) + p('M50 29.5Q54 30 58 32V70H50Z', SH) + rep((36, 44, 52), lambda y: l(f'M32 {y}Q44 {y - 5} 56 {y}', GL, 4)) + r(58, 24, 30, 46, WH) + r(80, 24, 8, 46, SH)
    + rep((30, 40, 50), lambda y: r(62, y, 14, 6, '#7fa9bd')) + r(40, 60, 8, 10, DK) + p('M18 88L38 70H54L66 88Z', SA) + rep((74, 79, 84), lambda y: l(f'M{38 - (y - 70) * 1.1:.1f} {y}H{54 + (y - 70) * .66:.1f}', SH, 1.4))
    + tree(84, 84, 15) + tree(10, 84, 13, GD) + r(70, 13, 1.4, 12, DK) + p('M71.4 13l9 3l-9 3z', RD),
 'gettyv': tree(8, 74, 22, GD) + tree(92, 74, 22) + p('M10 34L50 14L90 34Z', '#cf6a47') + p('M50 14L90 34H62Z', '#b65638') + p('M24 34L50 21L76 34Z', CR) + c(50, 29, 3, OR) + r(12, 34, 76, 6, CR) + r(12, 38.5, 76, 1.5, SH)
    + r(15, 40, 70, 24, '#b5533c') + r(44, 45, 12, 19, '#5c3a2c') + rep(range(15, 86, 11), lambda x: r(x, 40, 5, 24, WH) + r(x + 3.4, 40, 1.6, 24, SH) + r(x - 1, 39.5, 7, 2, CR) + r(x - 1, 62, 7, 2.4, CR))
    + r(8, 64, 84, 5, CR) + p('M22 69H78L90 88H10Z', '#e7d7b8') + p('M28 72H72L81 85H19Z', '#57a9c4') + l('M34 77h10M52 80h14M30 82h8', '#a7d8e4', 1.6) + c(13, 80, 4, GR) + c(87, 80, 4, GR),
 'griffith': p('M0 90Q12 70 50 72Q88 70 100 90Z', GD) + p('M0 90Q20 76 44 80Q60 84 64 90Z', GLT) + r(6, 52, 88, 24, CR) + r(6, 52, 88, 3, WH) + r(82, 55, 12, 21, SH)
    + p('M4 52Q4 36 16 36Q28 36 28 52Z M72 52Q72 36 84 36Q96 36 96 52Z', '#5f9c8c') + p('M8 50Q8 40 15 38Q11 44 12 50Z M76 50Q76 40 83 38Q79 44 80 50Z', '#9ccabb') + r(3, 51, 26, 3, SH) + r(71, 51, 26, 3, SH)
    + r(30, 42, 40, 34, WH) + r(62, 42, 8, 34, SH) + p('M29 42Q29 16 50 16Q71 16 71 42Z', '#5f9c8c') + p('M34 41Q34 23 47 18Q40 28 41 41Z', '#9ccabb') + p('M54 17Q59 28 58 42H63Q64 26 57 17.5Z', '#3f7567') + r(27, 41, 46, 3.4, SH) + r(49, 9, 2, 8, DK)
    + p('M44 76V62Q50 55 56 62V76Z', '#7b5a3e') + rep((34, 62), lambda x: r(x, 50, 4, 14, '#6c8794')) + rep((10, 17, 24, 74, 81, 88), lambda x: r(x - 1, 60, 3.6, 9, '#6c8794'))
    + p('M16 12l1.7 4.6l4.8 1.7l-4.8 1.7l-1.7 4.8l-1.7 -4.8l-4.8 -1.7l4.8 -1.7z M82 14l1.3 3.5l3.6 1.3l-3.6 1.3l-1.3 3.6l-1.3 -3.6l-3.6 -1.3l3.6 -1.3z', YE),
 'lacma': p('M2 78H98L92 90H8Z', '#d8cdbb') + rep(range(16, 90, 11), lambda x: lamp(x, 76, 42 if x % 2 else 47, '#fbe08a')) + rep(range(10, 95, 13), lambda x: lamp(x, 84, 44 if x % 2 else 38)) + p('M8 84h86v2H8Z', '#b8ab96'),
 'labrea': e(50, 84, 48, 12, '#3d4248') + e(40, 82, 26, 5, '#5a626a') + p('M14 76Q8 44 32 36Q40 20 60 22Q80 22 84 42Q88 60 84 76Q79 80 77 72Q78 60 72 54L68 58V82H56V66H38V82H25V70Z', '#9a6b47') + p('M14 76Q8 44 32 36Q36 30 42 27Q30 48 25 70L24 76Z', '#7d5436')
    + p('M42 30Q50 20 62 22Q50 30 49 44Q42 40 42 30Z', '#b78760') + p('M55 30Q46 36 52 50Q62 52 63 36Z', '#7d5436') + p('M68 56Q68 74 90 66Q80 76 68 72Q60 66 62 54Z', WH) + c(71, 40, 2.4, DK) + l('M18 58v8M27 52v9M34 46v8M30 64v6M62 64v10', '#6a4529', 1.8) + e(62, 84, 10, 3, '#5a626a') + e(30, 85, 8, 2.4, '#5a626a'),
 'nhm': e(52, 88, 34, 5, SH) + p('M4 66Q22 48 42 48Q56 46 58 32Q58 10 76 9Q94 10 95 22Q92 31 78 31Q80 52 74 62Q70 70 65 72V88H53V76H40V88H28V70Q16 64 4 66Z', '#5c9a58') + p('M30 70Q50 74 66 56Q72 46 70 30L78 31Q80 52 74 62Q70 70 65 72V88H60V74Q44 78 30 70Z', '#a9cd87')
    + p('M24 53l6 -9l5 7l6 -10l5 7l7 -11l3 9l4 -14l2 12Q54 48 42 48Q32 48 24 53Z', OR) + c(79, 17, 3, WH) + c(80, 17, 1.6, DK) + p('M82 25h11l-2 3h-2l-1 2.5l-1.5 -2.5h-2l-1 2l-1.5 -2z', WH) + l('M74 46l8 3l-1 4', '#5c9a58', 4) + c(34, 58, 2.4, GD) + c(44, 57, 2, GD) + c(52, 62, 2.4, GD),
 'skirball': ''.join(l(f'M{50 - q} 58A{q} {q} 0 0 1 {50 + q} 58', f, 7) for q, f in ((45, RD), (38, OR), (31, YE), (24, TE))) + p('M28 60V46L50 31L72 46V60Z', CR) + p('M24 47L50 28L76 47L72 51L50 35L28 51Z', '#a5603c') + r(36, 48, 8, 8, DK) + r(56, 48, 8, 8, DK)
    + p('M6 60H94Q90 82 74 84H24Q10 82 6 60Z', '#b87543') + p('M6 60H94L93 65H7Z', '#8e5630') + l('M11 71H89M17 78H83', '#8e5630', 1.8) + waves(86),
 'molaa': rays(50, 50, 30, 48, 16, OR, 9) + c(50, 50, 32, RD) + c(50, 50, 28, YE) + ''.join(c(*at(50, 50, 25, a), 1.7, f) for a, f in zip(range(0, 360, 20), [TE, RD, BL] * 6)) + face(50, 51) + p('M50 30l4 5l-4 5l-4 -5z', TE),
 'huntington': e(50, 86, 46, 8, SA) + p('M42 86V22Q42 10 51 10Q60 10 60 22V86Z', GR) + p('M54 86V11Q60 13 60 22V86Z', GD) + p('M42 62Q22 62 22 46V38Q22 32 27.5 32Q33 32 33 38V45Q33 51 42 51Z', GR) + p('M60 54Q78 54 78 40V32Q78 26 72.5 26Q67 26 67 32V38Q67 43 60 43Z', GD)
    + l('M47 18V82M51 14V84M27 36v12', GLT, 1.6) + c(51, 10, 4.6, PK) + c(27.5, 31, 3.6, PK) + c(72.5, 25, 3.6, RD) + e(20, 79, 12, 10, GR) + l('M14 71v15M20 69v18M26 71v15', YE, 1.5) + c(20, 69, 3, YE)
    + ''.join(p(xy((78, 86), at(78, 86, 17, a - 7), at(78, 86, 22, a), at(78, 86, 17, a + 7)), f) for a, f in ((-160, TE), (-130, '#58b3a6'), (-100, TE), (-70, '#58b3a6'), (-40, TE), (-18, '#58b3a6'))),
 'descanso': p('M6 66Q2 40 26 44Q36 64 6 66Z M94 72Q100 46 74 48Q62 68 94 72Z', GR) + p('M36 96Q22 78 44 70Q60 86 36 96Z M14 24Q30 14 38 30Q26 42 14 24Z', GD) + l('M8 64L28 48M92 70L74 52M37 93L44 74', GLT, 1.6) + flower(56, 36, 30, '#f5aab8', '#e77f96') + flower(30, 64, 21, '#e0566f', '#c53e5a') + flower(74, 74, 18, WH, '#fbd9de'),
 'simon': r(8, 14, 84, 70, '#b98136') + r(11, 17, 78, 64, '#e5b759') + r(18, 24, 64, 50, '#3f4d52') + p('M18 56H82V74H18Z', '#b5744a') + p('M18 56H82V59H18Z', '#d39a68') + p('M22 60Q34 55 50 60Q44 69 33 68Q24 67 22 60Z', '#dfe7e6') + c(29, 55, 6, YE) + c(38, 56, 6, '#f2dd6a')
    + p('M52 63V56H76L72 68H57Z', '#c98a55') + l('M54 60H74M56 64H73', '#8e5630', 1.4) + c(57, 52, 6, OR) + c(67, 52, 6, '#e2762a') + c(62, 43, 6, OR) + p('M62 37q6 -8 12 -5q-3 6 -12 5z', GLT) + l('M8 14L18 24M92 14L82 24M92 84L82 74M8 84L18 74', '#8f5f22', 1.4),
 'uscpam': tree(8, 86, 20) + tree(93, 86, 19, GD) + r(20, 58, 60, 28, RD) + r(20, 58, 60, 4, '#a83a2c') + rep((24, 35, 60, 71), lambda x: r(x, 64, 6, 16, SA) + l(f'M{x + 3} 64v16M{x} 72h6', '#8d2f24', 1)) + r(43, 63, 14, 23, '#8d2f24') + r(45, 65, 4.6, 21, YE) + r(50.4, 65, 4.6, 21, YE)
    + p('M8 56Q24 54 30 44H70Q76 54 92 56L96 50Q94 62 84 62H16Q6 62 4 50Z', '#2f7f78') + p('M30 44H70Q72 48 75 51H25Q28 48 30 44Z', '#4ea79b') + r(34, 33, 32, 11, CR) + rep((38, 46, 54), lambda x: r(x, 35, 5, 8, RD)) + p('M24 33Q42 29 50 12Q58 29 76 33L80 28Q78 38 70 38H30Q22 38 20 28Z', '#2f7f78') + p('M50 12Q54 25 66 31H50Z', '#4ea79b') + c(50, 11, 3, YE) + r(14, 86, 72, 4, SH),
 'smhm': wheel(36, 38, 27, (RD, YE, TE, OR, PK)) + l('M62 74V48Q70 26 78 50Q84 66 96 46V74', RD, 3.4) + l('M67 74V42M73 74V40M80 74V56M87 74V58M93 74V51', '#c98f73', 1.6) + r(2, 73, 96, 6, '#b87f52') + r(2, 73, 96, 2, '#d9a374') + rep(range(8, 98, 12), lambda x: r(x, 79, 3, 12, '#8a5a38')) + waves(89),
 'home': tree(14, 86, 22) + r(66, 18, 9, 20, '#a5563c') + p('M18 50L50 26L82 50V86H18Z', CR) + p('M70 41L82 50V86H70Z', SH) + p('M8 48L50 16L92 48L86 54L50 27L14 54Z', '#c9533f') + r(42, 58, 16, 28, TE) + c(54, 73, 1.6, YE) + r(24, 56, 12, 12, GL) + r(64, 56, 12, 12, GL) + l('M30 56v12M24 62h12M70 56v12M64 62h12', WH, 1.8)
    + p('M50 50q-9 -6 -5 -11q4 -3 5 2q1 -5 5 -2q4 5 -5 11z', PK) + r(10, 86, 80, 4, GR, 2),
 # ---- decorations ----
 'd-sign': p('M0 84Q10 46 34 44Q44 28 62 38Q86 40 100 84Z', '#8aa653') + p('M0 84Q14 60 36 62Q22 70 22 84Z M62 38Q86 40 100 84H74Q78 56 62 38Z', '#66853d') + '<g fill="#fffdf8" font-family="Arial,sans-serif" font-weight="900" font-size="14">'
    + ''.join(f'<text x="{17 + i * 7.6:.1f}" y="{60 + (0, -2, -3, -3, -4, -3, -3, -2, 0)[i]}" textLength="7" lengthAdjust="spacingAndGlyphs">{ch}</text>' for i, ch in enumerate('HOLLYWOOD')) + '</g>' + tree(14, 84, 10, GD) + tree(86, 84, 12) + tree(48, 84, 9, GD),
 'd-capitol': e(50, 90, 30, 4, SH) + r(27, 80, 46, 10, '#c9bca6') + ''.join(r(31, 22 + i * 7.4, 38, 4.4, WH) + r(31, 26.4 + i * 7.4, 38, 3, '#76919e') + r(60, 22 + i * 7.4, 9, 4.4, SH) for i in range(8)) + r(36, 16, 28, 6, '#d6c8ae') + p('M48.5 16L49.4 1H50.6L51.5 16Z', DK) + c(50, 2, 1.6, RD) + c(76, 66, 15, '#2b2d31') + c(76, 66, 5, OR) + l('M67 60A11 11 0 0 1 78 56', '#70757c', 1.2),
 'd-hall': p('M4 82H96V88H4Z', '#c9bfae') + p('M10 82V52Q24 60 34 40Q36 62 42 82Z', '#aab6bd') + p('M26 82Q24 40 52 18Q46 50 60 82Z', '#d5dde0') + p('M44 82Q50 44 84 28Q70 52 78 82Z', '#b7c3c9') + p('M64 82Q66 58 96 44Q88 64 92 82Z', '#dfe6e8') + p('M52 18Q46 50 60 82H52Q40 52 52 18Z M84 28Q70 52 78 82H71Q64 52 84 28Z', '#8e9ca4') + r(46, 72, 10, 10, DK) + tree(8, 88, 12) + tree(93, 88, 11, GD),
 'd-ball': p('M50 90L6 44Q50 2 94 44Z', '#5ba35a') + p('M50 88L26 62Q50 40 74 62Z', '#c98a55') + p('M50 80L35 64L50 50L65 64Z', '#6cb366') + ''.join(g(f'rotate(45 {x} {y})', r(x - 2.2, y - 2.2, 4.4, 4.4, WH)) for x, y in ((50, 80), (35, 64), (50, 50), (65, 64))) + c(50, 65, 3, '#c98a55') + l('M50 88L6 44M50 88L94 44', WH, 1.6)
    + c(80, 78, 12, WH) + l('M73 69q5 9 -1 17M88 70q-6 8 0 17', RD, 1.8) + g('rotate(38 22 78)', r(19, 60, 6, 34, '#c98b55', 3)),
 'd-palm': palm(50, 98, 62, 34, 4),
 'd-palms': palm(34, 98, 52, 29, -6) + palm(62, 98, 70, 30, 7),
 'd-sun': rays(50, 50, 25, 49, 20, '#f9d668', 5) + c(50, 50, 27, YE) + e(44, 43, 12, 9, '#fbdc7d', -30),
 'd-sail': p('M47 8Q50 40 47 72H14Q36 48 47 8Z', WH) + p('M38 30Q32 52 14 72H24Q38 54 44 20Z', OR) + p('M53 18Q78 46 82 72H53Z', NV) + p('M53 44Q70 58 74 72H53Z', '#7fb2d8') + r(48.6, 4, 2.6, 74, TD) + p('M8 76H92Q86 92 74 92H24Q12 90 8 76Z', WH) + p('M9.5 80H90.5L89 84H11Z', RD) + waves(92, 2, 6, '#a9cde4'),
 'd-yacht': p('M2 62H98Q92 80 80 80H16Q8 76 2 62Z', WH) + p('M4 66H96L94 70H6Z', NV) + p('M22 62L30 48H72L82 62Z', CR) + p('M34 48L40 38H62L68 48Z', WH) + p('M30 58L33 51H50V58Z M54 51H69L74 58H54Z', '#5c8299') + r(50, 26, 1.8, 12, DK) + p('M52 26l10 3l-10 3z', RD) + waves(80, 2, 6, '#a9cde4'),
 'd-plane': g('rotate(-16 50 50)', p('M44 46L26 14H36L62 44Z', '#a9b8c2') + p('M6 44L2 26H11L22 42Z', NV) + p('M4 46Q24 38 78 40Q94 42 97 50Q92 58 76 58H30Q10 56 4 46Z', WH) + p('M6 49Q40 52 97 50Q92 58 76 58H30Q12 56 6 49Z', BL) + p('M46 52L28 84H39L66 52Z', '#c6d1d8') + p('M86 43Q92 44 94.5 48H85Z', DK) + rep(range(30, 80, 7), lambda x: r(x, 44, 3.2, 3.6, DK, 1)) + p('M8 47L2 58H9L20 48Z', NV)),
 'd-surf': g('rotate(24 50 50)', p('M50 2Q66 26 64 60Q62 88 50 98Q38 88 36 60Q34 26 50 2Z', '#6dc0b4') + p('M50 2Q66 26 64 60Q62 88 50 98Z', '#4da89d') + p('M36.5 38Q50 30 63.5 38V50Q50 42 36 50Z', YE) + p('M36 54Q50 46 64 54V62Q50 54 36 62Z', RD) + l('M50 4V96', WH, 1.6)),
 'd-guard': e(50, 92, 44, 5, SA) + l('M28 92L34 58M72 92L66 58M30 80L68 66M70 80L32 66', '#c9d3d4', 3.4) + p('M4 92L28 58H36L12 92Z', '#b9c6c8') + r(22, 54, 60, 5, WH) + r(30, 30, 40, 24, '#7fc0d6') + r(58, 30, 12, 24, '#63a6bf') + r(35, 35, 13, 10, WH) + r(37, 37, 9, 6, DK) + p('M22 31L30 20H70L80 31Z', RD) + r(74, 8, 1.8, 46, DK) + p('M75.8 8l16 4l-16 5z', OR) + l('M24 54V44H30M78 54V44H70', WH, 2),
 'd-burger': p('M14 46Q14 20 50 20Q86 20 86 46Z', '#dd9448') + p('M20 42Q22 26 42 23Q28 32 28 42Z', '#efb671') + ''.join(e(x, y, 2.4, 1.5, CR, t) for x, y, t in ((38, 31, 20), (52, 27, 0), (66, 33, -20), (48, 37, 10), (72, 40, 0))) + p('M10 48q7 8 14 1t14 0t14 0t14 0t14 0t10 -2v7H10Z', '#79b94f')
    + r(13, 53, 74, 5, RD, 2) + r(12, 58, 76, 11, '#7a4a2c', 5) + p('M14 58H86L72 66L60 58Z', YE) + p('M14 70H86Q86 84 74 84H26Q14 84 14 70Z', '#dd9448'),
 'd-donut': c(50, 50, 38, '#c98646') + p('M50 14Q84 14 86 50Q82 54 80 64Q74 62 70 76Q60 72 52 84Q42 76 34 78Q30 68 20 66Q18 54 14 50Q16 14 50 14Z', '#f3a0b5') + c(50, 50, 14, '#a9692f') + c(50, 51, 11.5, '#f7f2ea')
    + ''.join(g(f'rotate({t} {x} {y})', r(x - 3.4, y - 1.2, 6.8, 2.4, f, 1.2)) for x, y, t, f in ((30, 34, 20, TE), (42, 22, 80, YE), (60, 24, 30, WH), (73, 36, 110, RD), (77, 52, 60, TE), (66, 66, 10, YE), (50, 72, 100, WH), (33, 66, 40, RD), (24, 50, 80, YE), (36, 46, 150, WH))),
 'd-taco': p('M10 70Q8 24 50 20Q94 22 92 70Z', '#e5a53f') + p('M16 46q2 -14 12 -14q2 -12 14 -12q8 -10 18 0q12 0 14 11q10 2 11 15q-4 10 -12 8H24Q14 56 16 46Z', '#7dbb55') + c(30, 38, 5.5, RD) + c(52, 26, 5.5, RD) + c(72, 37, 5.5, RD) + c(41, 30, 4, WH) + c(63, 31, 4, WH) + p('M6 76Q8 34 48 32Q88 34 88 76Q48 84 6 76Z', YE) + p('M6 76Q8 34 48 32Q20 44 18 78Z', '#fbdc7d')
    + ''.join(e(x, y, 2.5, 1.7, '#dd9448', 20) for x, y in ((34, 52), (52, 46), (66, 58), (44, 66), (28, 68), (74, 70), (58, 70))),
 'd-car': g('rotate(-5 50 30)', p('M6 30Q40 18 94 26Q60 38 6 30Z', '#5db2a8') + p('M14 30Q44 24 90 26.5Q50 33 14 30Z', WH)) + l('M36 32V48M66 32V48', DK, 2.4) + p('M28 50L36 35H62L72 50Z', '#cfe4ea') + p('M28 50L36 35H40L33 50Z M50 35H53V50H50Z', '#d9707f') + p('M4 56Q6 49 28 49H74Q95 50 97 60V72H4Z', '#f08c9b') + p('M4 63H97V72H4Z', '#d9707f')
    + r(2, 68, 97, 4, '#c8d0d3', 2) + c(93, 59, 3, YE) + c(25, 73, 10, '#33373c') + c(76, 73, 10, '#33373c') + c(25, 73, 5, CR) + c(76, 73, 5, CR),
 'd-coffee': p('M28 30H72L66 92H34Z', WH) + p('M60 30H72L66 92H58Z', SH) + p('M30 46H70.5L68 70H32.5Z', '#a5683d') + c(50, 58, 8, CR) + p('M50 63q-6 -4 -3.5 -7.5q2.5 -2 3.5 1.5q1 -3.5 3.5 -1.5q2.5 3.5 -3.5 7.5z', RD) + r(24, 22, 52, 9, DK, 3) + r(30, 15, 40, 8, DK, 3) + l('M42 11q-4 -4 0 -8M54 11q-4 -4 0 -8', '#b9b1a4', 2.4),
 'd-cone': p('M32 46H68L50 98Z', '#dca055') + l('M38 47L56 80M50 47L60 68M62 47L44 80M50 47L40 68', '#b87a36', 1.6) + c(37, 38, 15, PK) + c(63, 38, 15, '#fbe3a8') + c(50, 22, 16, '#a5683d') + e(44, 16, 5, 3.4, '#c58a5c', -30) + c(54, 5, 4.6, RD) + p('M24 44q5 10 10 3q5 8 10 1q6 8 11 0q6 7 10 -1q7 6 11 -4L70 40H30Z', PK),
 'd-light': p('M62 20L98 10V30Z M40 20L2 10V30Z', '#fbe08a', ' opacity=".7"') + p('M22 96Q28 80 50 80Q74 80 80 96Z', '#8d9a8b') + p('M40 84L44 32H58L62 84Z', WH) + p('M42.8 48L44 32H58L59.2 48Z M40.8 73L42 60H60L61.2 73Z', RD) + p('M54 32H58L62 84H56Z', '#000', ' opacity=".13"') + r(40, 29, 22, 4, DK) + r(44, 17, 14, 12, YE) + r(50, 17, 2, 12, DK) + p('M42 18L51 7L60 18Z', RD),
 'd-whale': p('M6 70Q4 38 36 36Q68 34 74 62Q80 64 82 54Q70 50 72 38Q82 38 86 46Q90 36 99 40Q98 54 88 57Q90 84 60 86H30Q10 86 6 70Z', '#274f78') + p('M8 73Q26 80 46 74Q52 82 42 86H30Q13 86 8 73Z', '#dfeaf0') + c(22, 60, 2.6, WH) + c(22, 60, 1.4, DK) + l('M38 34V22M38 22q-11 -9 -13 2M38 22q11 -9 13 2', '#bcdcec', 3.4) + p('M50 74q8 12 2 16q-9 -2 -10 -13z', '#1c3d60'),
 'd-castle': p('M4 88H96V95H4Z', GR) + r(24, 52, 52, 36, '#f6dfe3') + r(14, 44, 13, 44, CR) + r(73, 44, 13, 44, CR) + r(33, 34, 12, 34, WH) + r(55, 34, 12, 34, SH) + r(45, 24, 10, 40, WH) + p('M12 44L20.5 22L29 44Z M71 44L79.5 22L88 44Z', BL) + p('M31 34L39 14L47 34Z M53 34L61 14L69 34Z', '#5f8fc6') + p('M43 24L50 5L57 24Z', NV) + p('M41 88V72Q50 62 59 72V88Z', '#7b5a3e')
    + rep((19, 78, 37, 59), lambda x: r(x, 52, 3.4, 7, DK, 1.6)) + r(48.4, 32, 3.4, 8, DK, 1.6) + p('M50 5V0l8 2l-8 2z M20.5 22v-6l7 2l-7 2z', RD),
 'd-town': p('M2 92H98V96H2Z', SH) + r(6, 52, 16, 40, '#d3a291') + r(22, 36, 15, 56, '#8fb6c8') + p('M37 92V22Q46 12 55 22V92Z', '#e9d6a6') + p('M49 17.5Q53 19 55 22V92H49Z', '#cdb57c') + p('M55 92V40L64 30V92Z', '#6f9fb5') + p('M64 92V30L74 40V92Z', '#88b4c7') + r(74, 46, 12, 46, '#e0b6a6') + r(86, 60, 10, 32, '#b7c9b5') + r(45.2, 6, 1.6, 12, DK)
    + ''.join(r(x, y, 3, 3.6, f) for xs, ys, f in (((9, 15), range(57, 88, 8), '#8f5f50'), ((25, 31), range(41, 88, 8), '#d8ebf1'), ((41, 47), range(28, 88, 8), '#8c733c'), ((58, 67), range(46, 88, 8), '#d8ebf1'), ((77, 81), range(52, 88, 8), '#8f5f50')) for x in xs for y in ys),
 'd-hill': p('M0 90L28 34L46 62L64 22L100 90Z', '#5b8f63') + p('M28 34L46 62L40 90H16Z M64 22L100 90H70Q76 56 64 22Z', '#41744b') + p('M28 34L19 52L27 47L33 53L37 48Z M64 22L52 49L61 42L68 49L76 45Z', WH) + tree(16, 92, 12, GD) + tree(82, 92, 13, GD),
 'd-compass': p('M50 14L56 44L50 50L44 44Z M50 86L44 56L50 50L56 56Z', '#2b2d31') + p('M14 50L44 44L50 50L44 56Z M86 50L56 56L50 50L56 44Z', '#7d868c') + ''.join(p(xy((50, 50), at(50, 50, 9, a - 45), at(50, 50, 26, a), at(50, 50, 9, a + 45)), '#a7a49b') for a in (45, 135, 225, 315)) + c(50, 50, 4.5, RD)
    + '<g fill="#2b2d31" font-family="Arial,sans-serif" font-weight="700" font-size="13" text-anchor="middle"><text x="50" y="11">N</text><text x="50" y="99">S</text><text x="6" y="55">W</text><text x="94" y="55">E</text></g>',
 'd-umbrella': e(50, 90, 44, 6, SA) + g('rotate(14 50 50)', r(48.6, 30, 2.8, 60, TD) + p('M10 44Q14 10 50 8Q86 10 90 44Q80 36 70 44Q60 36 50 44Q40 36 30 44Q20 36 10 44Z', YE) + p('M30 44Q32 16 50 8Q68 16 70 44Q60 36 50 44Q40 36 30 44Z', RD) + p('M42 40.5Q44 18 50 8Q56 18 58 40.5Q54 41 50 44Q46 41 42 40.5Z', YE)) + g('rotate(-8 70 86)', r(52, 82, 36, 5, TE, 2) + r(58, 82, 4, 5, WH) + r(70, 82, 4, 5, WH)),
 'd-camera': l('M50 58L28 96M50 58L72 96M50 58V94', DK, 4) + r(22, 34, 46, 26, '#3f474e', 3) + r(22, 34, 46, 7, '#5d676f', 3) + p('M68 42L88 33V61L68 52Z', '#5d676f') + c(34, 22, 13, '#3f474e') + c(58, 24, 11, '#3f474e') + c(34, 22, 5, SH) + c(58, 24, 4, SH) + c(30, 50, 3, RD),
 'd-orange': c(36, 60, 27, '#f09a32') + e(27, 49, 9, 6, '#f7b75e', -35) + p('M38 36Q46 12 72 20Q64 40 38 36Z', GR) + l('M40 35Q54 24 70 21', GLT, 1.6) + c(70, 68, 22.5, '#e58a22') + c(70, 68, 19.5, '#f7e3b8') + ''.join(p(xy((70, 68), at(70, 68, 16.5, a + 5), at(70, 68, 16.5, a + 40)), '#f4a640') for a in range(0, 360, 45)),
 'd-hwy': p('M50 6Q62 14 78 8Q86 16 88 30Q96 66 50 96Q4 66 12 30Q14 16 22 8Q38 14 50 6Z', WH) + p('M18 33H82Q84 64 50 89Q16 64 18 33Z', '#2f5f9e') + p('M50 13Q62 20 76 14Q81 20 82 28H18Q19 20 24 14Q38 20 50 13Z', RD),
 'd-us': p('M50 4Q62 14 76 6L92 22Q84 34 92 52Q96 78 62 86Q54 88 50 96Q46 88 38 86Q4 78 8 52Q16 34 8 22L24 6Q38 14 50 4Z', '#2b2d31') + p('M50 12Q62 20 75 13L85 23Q78 36 86 53Q88 73 60 80Q54 82 50 87Q46 82 40 80Q12 73 14 53Q22 36 15 23L25 13Q38 20 50 12Z', WH),
 'd-ca': p('M50 4Q56 22 76 34Q98 50 90 72Q80 90 50 88Q20 90 10 72Q2 50 24 34Q44 22 50 4Z', '#256b41'),
}


def build():
    out = ''.join(f'<symbol id="w-{k}" viewBox="0 0 100 100">{v}</symbol>' for k, v in A.items())
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs stroke-linecap="round" stroke-linejoin="round">' + out + '</defs></svg>\n'


if __name__ == '__main__':
    s = build()
    open('art.svg', 'w', encoding='utf8', newline='\n').write(s)
    print(len(A), 'drawings', len(s) // 1024, 'KB')
