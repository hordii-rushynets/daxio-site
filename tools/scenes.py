"""Animated drawings for daxio.taxi: page scenes, promo pictures, card icons.

A page holds <svg class="art" data-a="name">...</svg>; seo_patch.py redraws every one from here, so edit only this file.
Moving parts have class "a a-<kind>" and --d (delay) / --t (duration); the keyframes are in site.css.
The markup is the FINAL state: that is what shows without JS or with reduced motion.
"""


def m(kind, d=0.0, t=None, extra=''):
    return f'class="a a-{kind}" style="--d:{d:g}s' + (f';--t:{t:g}s' if t else '') + (f';{extra}' if extra else '') + '"'


def pin(x, y, d, r=17, fill='#FF3D2E', dot='#fff'):
    return (f'<g {m("drop", d)}><path d="M{x} {y}c-{r * .5:g}-{r * .8:g}-{r}-{r * 1.1:g}-{r}-{r * 1.7:g}a{r} {r} 0 0 1 {2 * r} 0c0 {r * .6:g}-{r * .5:g} {r * .9:g}-{r} {r * 1.7:g}z" fill="{fill}"/>'
            f'<circle cx="{x}" cy="{y - r * 1.7:g}" r="{r * .4:g}" fill="{dot}"/></g>')


def coins(x, y, n, d):
    return ''.join(f'<g {m("drop", d + i * .12)}><ellipse cx="{x}" cy="{y - i * 11}" rx="30" ry="10" fill="#8F6A22"/>'
                   f'<ellipse cx="{x}" cy="{y - 5 - i * 11}" rx="30" ry="10" fill="#E0AE4A"/>'
                   f'<ellipse cx="{x}" cy="{y - 5 - i * 11}" rx="19" ry="5.5" fill="none" stroke="#8F6A22" stroke-width="2"/></g>' for i in range(n))


def steps(x, y, size, vals, d, gap):
    """Numbers that replace each other; the last one stays."""
    out = ''.join(f'<text x="{x}" y="{y}" font-size="{size}" opacity="0" {m("step", d + i * gap, gap)}>{v}</text>' for i, v in enumerate(vals[:-1]))
    return out + f'<text x="{x}" y="{y}" font-size="{size}" {m("pop", d + (len(vals) - 1) * gap)}>{vals[-1]}</text>'


def phone(x, y, d):
    return (f'<g transform="translate({x} {y})"><rect width="124" height="222" rx="20" fill="#07080b" stroke="#6b7280" stroke-width="2"/>'
            '<rect x="8" y="10" width="108" height="202" rx="13" fill="#1a1e26"/>'
            '<path d="M8 70H116M8 126H116M8 176H116M42 10V212M82 10V212" stroke="#2b313c" stroke-width="6"/>'
            f'<path d="M42 186V126H82V62" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="7" stroke-linejoin="round" {m("draw", d, 1.1)}/>'
            f'<circle cx="42" cy="186" r="8" fill="#F2F0EA"/>{pin(82, 62, d + 1, 13)}</g>')


SKY = ('<path d="M0 214V150H44V128H92V170H128V112H176V214H214V138H262V96H306V160H344V122H392V176H430V142H480V214Z" fill="#191d25"/>'
       '<path d="M0 214H480" stroke="#343a46" stroke-width="2"/>')


def windows(d):
    xy = [(14, 164), (28, 182), (56, 142), (72, 160), (56, 186), (140, 128), (156, 146), (140, 176), (228, 154), (244, 172), (274, 112),
          (290, 130), (274, 150), (290, 186), (356, 138), (374, 158), (356, 190), (444, 158), (460, 178)]
    return ''.join(f'<rect x="{x}" y="{y}" width="7" height="8" fill="#F1C46A" {m("fade", d + (i * 7 % 19) * .07, .2)}/>' for i, (x, y) in enumerate(xy))


# ---------------------------------------------------------------- page scenes, art on the left, 480x300
def route():
    p = 'M70 236H176V146H300V72H398'
    return ('<g stroke="#1d222b" stroke-width="22" fill="none"><path d="M-10 236H490M-10 146H490M-10 72H490M70-10V310M176-10V310M300-10V310M398-10V310"/></g>'
            f'<path d="{p}" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" {m("draw", .2, 2)}/>'
            f'<circle cx="70" cy="236" r="10" fill="#F2F0EA"/>'
            f'<g {m("ride", .2, 2, f"offset-path:path(&quot;{p}&quot;)")}><path d="M14-6L78-30V30L14 6Z" fill="url(#hl)"/><rect x="-19" y="-11" width="38" height="22" rx="8" fill="#F2F0EA"/><rect x="-7" y="-8" width="15" height="16" rx="4" fill="#2b313c"/></g>'
            + pin(398, 66, 1.9, 20) +
            '<defs><linearGradient id="hl"><stop stop-color="#FFF1CD" stop-opacity=".75"/><stop offset="1" stop-color="#FFF1CD" stop-opacity="0"/></linearGradient></defs>')


def peak():
    hs = [26, 48, 104, 164, 122, 62, 44, 52, 70, 98, 164, 164, 118, 60]
    out = ''
    for i, h in enumerate(hs):
        x, cap = 34 + i * 30, h == 164
        if cap:
            out += f'<rect x="{x}" y="36" width="20" height="60" rx="3" fill="none" stroke="#FF3D2E" stroke-width="2" stroke-dasharray="5 5" opacity="0" {m("ghost", .3 + i * .06, 2)}/>'
        out += f'<rect x="{x}" y="{260 - h}" width="20" height="{h}" rx="3" fill="{"#FF3D2E" if cap else "#4a5160"}" {m("grow", .1 + i * .06, .7)}/>'
    return (out + '<path d="M20 260H460" stroke="#343a46" stroke-width="2"/>'
            f'<path d="M20 92H460" pathLength="1" stroke="#F2F0EA" stroke-width="4" {m("draw", 1.3, .6)}/>'
            f'<text x="240" y="74" font-size="32" {m("pop", 1.7)}>+30%</text>')


def twenty():
    out = ''
    for i in range(20):
        x, y, last = 78 + i % 5 * 70, 48 + i // 5 * 62, i == 19
        ring = '#FF3D2E' if last else '#E0AE4A'
        c = (f'<circle cx="{x}" cy="{y}" r="25" fill="{ring}"/><circle cx="{x}" cy="{y}" r="19" fill="none" stroke="#14151A" stroke-opacity=".35" stroke-width="2"/>'
             f'<text x="{x}" y="{y + 6}" font-size="17" fill="#14151A">10</text>')
        out += f'<g {m("away", 1.75, .7)}><g {m("pop", i * .06)}>{c}</g></g>' if last else f'<g {m("pop", i * .06)}>{c}</g>'
    return out


def calendar():
    def page(year, day, extra):
        return (f'<g {extra}><rect x="130" y="46" width="220" height="214" rx="18" fill="#F2F0EA"/><path d="M130 104V64a18 18 0 0 1 18-18H332a18 18 0 0 1 18 18v40Z" fill="#FF3D2E"/>'
                f'<text x="240" y="87" font-size="30" fill="#fff">{year}</text><text x="240" y="204" font-size="58" fill="#14151A">{day}</text></g>')
    return ('<rect x="142" y="58" width="220" height="214" rx="18" fill="#2b313c"/>' + page('2027', '01.01', '') +
            page('2026', '31.12', 'opacity="0" ' + m('tear', .7, 1)) + '<path d="M190 32V62M290 32V62" stroke="#8b919d" stroke-width="9" stroke-linecap="round"/>')


def lamps():
    out = '<path d="M0 252H480" stroke="#343a46" stroke-width="2"/>'
    for i in range(5):
        x, d = 38 + i * 88, .25 + i * .38
        out += (f'<path d="M{x} 252V74q0-16 16-16h8" fill="none" stroke="#59606d" stroke-width="5"/><path d="M{x + 14} 54h24l5 9H{x + 9}z" fill="#8b919d"/>'
                f'<g {m("on", d, .5)}><path d="M{x + 14} 64H{x + 38}L{x + 66} 252H{x - 14}Z" fill="url(#lp)"/><ellipse cx="{x + 26}" cy="252" rx="42" ry="9" fill="#FFD696" opacity=".55"/>'
                f'<text x="{x + 26}" y="238" font-size="30">{i + 1}</text></g>')
    return out + '<defs><linearGradient id="lp" x2="0" y2="1"><stop stop-color="#FFE7B8" stop-opacity=".85"/><stop offset="1" stop-color="#FFD696" stop-opacity=".12"/></linearGradient></defs>'


def gauge():
    import math
    P = lambda r, a: (round(240 + r * math.sin(math.radians(a)), 1), round(236 - r * math.cos(math.radians(a)), 1))
    at = lambda r, a: '%s %s' % P(r, a)
    ticks = ''.join(f'<path d="M{at(124, a)}L{at(112 if a % 30 else 102, a)}" stroke="#8b919d" stroke-width="{2 if a % 30 else 4}"/>' for a in range(-90, 91, 10))
    marks = ''.join(f'<text x="{P(192 if a else 162, a)[0]}" y="{P(192 if a else 162, a)[1] + 9:.1f}" font-size="28" {m("fade", d, .3)}>{v}</text>' for a, v, d in ((-60, '12%', .5), (0, '10%', 1.1), (60, '5%', 1.8)))
    arc = lambda end: f'M{at(138, -90)}A138 138 0 0 1 {at(138, end)}'
    return (f'{ticks}<path d="{arc(90)}" fill="none" stroke="#2b313c" stroke-width="12"/>'
            f'<path d="{arc(60)}" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="12" {m("draw", .3, 1.9)}/>{marks}'
            f'<g transform="translate(240 236)"><g transform="rotate(60)"><path d="M-7 18L0-108L7 18Z" fill="#FF3D2E" {m("needle", .3, 1.9)}/></g><circle r="17" fill="#F2F0EA"/><circle r="7" fill="#14151A"/></g>')


def scales():
    pan = lambda x, y, t, kind, fill: (f'<g transform="translate({x} {y})"><g {m(kind, .4, 1.6)}><path d="M0 0L-52 92M0 0L52 92" stroke="#8b919d" stroke-width="3"/>'
                                 f'<path d="M-66 92H66a66 34 0 0 1-132 0Z" fill="#4a5160"/><rect x="-46" y="46" width="92" height="46" rx="8" fill="{fill}"/><text y="78" font-size="25" fill="#14151A">{t}</text></g></g>')
    return ('<path d="M240 50V262M180 264H300" stroke="#8b919d" stroke-width="8" stroke-linecap="round"/>'
            f'<g transform="translate(240 66)"><g transform="rotate(9.6)"><path d="M-130 0H130" stroke="#F2F0EA" stroke-width="8" stroke-linecap="round" {m("tilt", .4, 1.6)}/></g><circle r="10" fill="#FF3D2E"/></g>'
            + pan(112, 44, '10%', 'panl', '#E0AE4A') + pan(368, 88, 'ФОП', 'panr', '#FF3D2E'))


def wiper():
    """Full width: snow on the windscreen, the wiper clears the line of text."""
    flakes = ''.join(f'<circle cx="{(i * 593 + i * i * 7) % 960}" cy="{(i * 127 + i * i * 11) % 300}" r="{3 + i % 4 * 2}" fill="#fff" opacity="{.35 + i % 3 * .2:.2f}"/>' for i in range(70))
    fall = ''.join(f'<circle cx="{(i * 211 + 60) % 960}" cy="320" r="{3 + i % 3}" fill="#fff" {m("fall", i % 7 * .3, 2.2 + i % 4 * .4)}/>' for i in range(16))
    return ('<defs><mask id="wm"><rect width="960" height="300" fill="#fff"/>'
            f'<path d="M313 312A167 167 0 0 1 647 312" pathLength="1" fill="none" stroke="#000" stroke-width="306" {m("draw", .7, 1.3)}/></mask></defs>'
            f'<g mask="url(#wm)"><rect width="960" height="300" fill="#b9c4d2"/>{flakes}</g>{fall}'
            f'<g transform="translate(480 312) rotate(-86)"><g {m("wipe", .7, 2.6)}><path d="M0 0V-300" stroke="#050608" stroke-width="7"/><path d="M0-40V-316" stroke="#2b313c" stroke-width="13" stroke-linecap="round"/></g></g>')


def ask():
    return (phone(96, 38, .3) +
            f'<g {m("pop", 1.5)}><rect x="256" y="98" width="164" height="92" rx="20" fill="#FF3D2E"/><path d="M262 176L232 196L288 188Z" fill="#FF3D2E"/><text x="338" y="163" font-size="50">₴</text></g>'
            f'<g {m("pop", 2)}><circle cx="414" cy="98" r="25" fill="#F2F0EA"/><path d="M402 99l8 9 16-19" pathLength="1" fill="none" stroke="#14151A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" {m("draw", 2.2, .4)}/></g>')


# ---------------------------------------------------------------- promo pictures 480x270
def first():
    wheel = lambda x, y, d: f'<g {m("roll", d, 1.3)}><circle cx="{x}" cy="{y}" r="36" fill="none" stroke="#FF3D2E" stroke-width="20"/><path d="M{x} {y - 26}V{y + 26}M{x - 26} {y}H{x + 26}" stroke="#FF3D2E" stroke-width="7"/></g>'
    return wheel(180, 92, 0) + wheel(306, 188, .15) + f'<path d="M302 48L184 232" pathLength="1" stroke="#F2F0EA" stroke-width="22" stroke-linecap="round" {m("draw", 1.2, .45)}/>'


def ahead():
    t = ''.join(f'<path d="M240 58V{76 if i % 3 == 0 else 68}" stroke="#F2F0EA" stroke-width="{6 if i % 3 == 0 else 3}" transform="rotate({i * 30} 240 135)"/>' for i in range(12))
    hand = lambda r, l, w, c, turns: f'<g transform="translate(240 135) rotate({r})"><path d="M0 8V-{l}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {m("spin", .3, 1.9, f"--r:-{turns * 360}deg;transform-box:view-box;transform-origin:0 0")}/></g>'
    return (f'<circle cx="240" cy="135" r="94" fill="#101319"/><g transform="rotate(-90 240 135)"><circle cx="240" cy="135" r="94" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="13" {m("draw", .1, 2)}/></g>{t}'
            + hand(0, 60, 7, '#F2F0EA', 3) + hand(105, 42, 9, '#FF3D2E', 1) + '<circle cx="240" cy="135" r="8" fill="#F2F0EA"/>')


def weekend():
    stars = ''.join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="#fff" {m("pop", .5 + i * .09)}/>' for i, (x, y) in enumerate([(150, 40), (196, 74), (232, 32), (272, 60), (306, 26), (430, 48), (452, 96), (120, 92)]))
    return stars + f'<path d="M388 34a42 42 0 1 0 22 74a34 34 0 0 1-22-74z" fill="#F2F0EA" {m("rise", .1, 1.5)}/>' + SKY + windows(.9) + '<path d="M0 244H480" stroke="#F2F0EA" stroke-opacity=".5" stroke-width="3" stroke-dasharray="30 26"/>'


def share():
    rings = ''.join(f'<ellipse cx="150" cy="190" rx="{r}" ry="{r * .4:g}" fill="none" stroke="#FF3D2E" stroke-width="3" opacity="{o}" {m("ring", .5 + i * .25, 1)}/>' for i, (r, o) in enumerate([(44, .9), (78, .55), (112, .3)]))
    return (rings + pin(150, 190, .1, 30) + f'<path d="M184 128Q270 40 352 96" pathLength="1" fill="none" stroke="#8b919d" stroke-width="4" {m("draw", 1.1, .6)}/>'
            f'<g {m("pop", 1.6)}><circle cx="378" cy="122" r="44" fill="#F2F0EA"/><circle cx="378" cy="110" r="14" fill="#14151A"/><path d="M352 146a26 20 0 0 1 52 0z" fill="#14151A"/></g>'
            f'<g {m("pop", 2)}><circle cx="414" cy="90" r="15" fill="#FF3D2E"/><path d="M407 90l5 6 9-11" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')


def battery():
    return ('<rect x="106" y="72" width="248" height="132" rx="24" fill="#101319" stroke="#8b919d" stroke-width="8"/><rect x="360" y="112" width="16" height="52" rx="7" fill="#8b919d"/>'
            f'<rect x="120" y="86" width="220" height="104" rx="13" fill="#2FBF71" {m("fill", .3, 2)}/>' + steps(230, 157, 52, ['5%', '3%', '2%', '1%'], .4, .5))


def wheel():
    return ('<g transform="translate(176 140)">' f'<g {m("steer", .2, 2)}><circle r="84" fill="none" stroke="#4a5160" stroke-width="17"/><path d="M-78-14Q0-34 78-14L74 12Q30 6 24 34L12 82H-12L-24 34Q-30 6-74 12Z" fill="#4a5160"/><circle cy="4" r="21" fill="#FF3D2E"/></g></g>'
            + steps(364, 162, 60, ['12%', '10%', '5%'], .3, .65))


def quest():
    pts = [(120, 178, 25), (238, 128, 45), (356, 80, 70)]
    return (f'<path d="M24 224L120 178L238 128L356 80" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" {m("draw", .1, 1.7)}/>'
            + ''.join(f'<g {m("pop", .65 + i * .5)}><path d="M{x} {y}V{y - 62}" stroke="#F2F0EA" stroke-width="4"/><path d="M{x} {y - 62}h50l-11 15 11 15h-50z" fill="{"#F2F0EA" if n == 70 else "#FF3D2E"}"/>'
                      f'<text x="{x}" y="{y + 38}" font-size="24">{n}</text></g>' for i, (x, y, n) in enumerate(pts)) + coins(434, 206, 5, 1.8))


def welcome():
    return ('<circle cx="318" cy="120" r="58" fill="#101319" stroke="#8b919d" stroke-width="8"/>'
            f'<g {m("key", .2, 1.6)}><circle cx="104" cy="120" r="34" fill="none" stroke="#F2F0EA" stroke-width="15"/><path d="M138 120H322M270 120V150M300 120V144" stroke="#F2F0EA" stroke-width="15"/></g>'
            f'<g transform="rotate(-90 318 120)"><circle cx="318" cy="120" r="58" fill="none" stroke="#FF3D2E" stroke-width="8" pathLength="1" {m("draw", 1.6, .5)}/></g>' + coins(434, 226, 4, 1.8))


def friend():
    man = lambda x, c, d: f'<g {m("pop", d)}><circle cx="{x}" cy="142" r="27" fill="{c}"/><path d="M{x - 48} 232a48 50 0 0 1 96 0z" fill="{c}"/></g>'
    p = 'M112 100Q240-24 368 100'
    return (man(112, '#F2F0EA', .1) + f'<path d="{p}" pathLength="1" fill="none" stroke="#FF3D2E" stroke-width="7" stroke-linecap="round" {m("draw", .4, 1)}/>' + man(368, '#FF3D2E', 1.2)
            + coins(240, 226, 4, 1.6))


# ---------------------------------------------------------------- card icons 48x48, drawn with strokes
CHECK = 'M16 25l6 6 11-13'
ICONS = {
    'tag': f'<g {m("swing", .1, 1)}><path d="M24 5L39 18V43H9V18Z"/><circle cx="24" cy="17" r="2.5"/><path d="M17 27H31M17 34H26"/></g>',
    'pay': f'<rect x="4" y="14" width="29" height="21" rx="4"/><path d="M4 21H33"/><path d="M37 17q5 7.500 0 15" pathLength="1" {m("draw", .2, .4)}/><path d="M41 13q8 11.500 0 23" pathLength="1" {m("draw", .45, .4)}/>',
    'shield': f'<path d="M24 4L41 10V23Q41 37 24 44Q7 37 7 23V10Z" pathLength="1" {m("draw", 0, .9)}/><path d="{CHECK}" pathLength="1" {m("draw", .8, .35)}/>',
    'paw': ''.join(f'<ellipse cx="{x}" cy="{y}" rx="4" ry="5.500" {m("pop", .1 + i * .13)}/>' for i, (x, y) in enumerate([(9, 22), (18, 12), (30, 12), (39, 22)])) + f'<path d="M24 23c7 0 12 7 12 12s-6 6-12 4c-6 2-12 1-12-4s5-12 12-12z" {m("pop", .65)}/>',
    'pin': f'<path d="M6 42H18Q24 42 24 37" pathLength="1" {m("draw", .5, .4)}/><g {m("drop", 0)}><path d="M28 34C20 25 16 21 16 15a12 12 0 0 1 24 0C40 21 36 25 28 34Z"/><circle cx="28" cy="15" r="4"/></g>',
    'sliders': ''.join(f'<path d="M6 {y}H42"/><circle cx="{x}" cy="{y}" r="5" fill="#fff" {m("slide", .1 + i * .15, .7, f"--x:{dx}px")}/>' for i, (x, y, dx) in enumerate([(32, 12, -20), (15, 24, 20), (28, 36, -14)])),
    'ok': f'<g transform="rotate(-90 24 24)"><circle cx="24" cy="24" r="19" pathLength="1" {m("draw", 0, .8)}/></g><path d="{CHECK}" pathLength="1" {m("draw", .7, .35)}/>',
    'star': f'<path d="M24 5l6 12.500 13.500 1.800-9.800 9.500 2.400 13.600L24 35.800 11.900 42.400l2.400-13.600L4.500 19.300 18 17.500Z" {m("spin", 0, .9, "--r:-144deg")}/>',
    'lock': f'<path d="M15 22V14a9 9 0 0 1 18 0V22" {m("latch", .1, .8)}/><rect x="8" y="22" width="32" height="21" rx="5"/><path d="M24 30V35"/>',
    'clock': f'<circle cx="24" cy="24" r="19"/><path d="M24 24V12" {m("spin", .1, 1.2, "--r:-720deg;transform-box:view-box;transform-origin:24px 24px")}/><path d="M24 24L32 28" {m("spin", .1, 1.2, "--r:-120deg;transform-box:view-box;transform-origin:24px 24px")}/>',
    'cap': ''.join(f'<path d="M{x} 42V{y}" stroke-width="6" stroke-linecap="butt" {m("grow", .1 + i * .1, .5)}/>' for i, (x, y) in enumerate([(9, 32), (19, 22), (29, 14), (39, 14)])) + f'<path d="M4 8H44" pathLength="1" {m("draw", .7, .4)}/>',
    'wait': f'<g {m("spin", .1, 1, "--r:-180deg")}><path d="M12 5H36M12 43H36M15 5V12Q15 18 24 24Q33 30 33 36V43M33 5V12Q33 18 24 24Q15 30 15 36V43"/><path d="M20 38H28"/></g>',
    'coin': ''.join(f'<ellipse cx="24" cy="{38 - i * 9}" rx="16" ry="6" fill="#fff" {m("drop", i * .15)}/>' for i in range(4)),
    'flag': f'<path d="M12 44V6"/><path d="M12 7H38L31 16L38 25H12" pathLength="1" {m("draw", .1, .9)}/>',
    'key': f'<g {m("swing", .1, 1)}><circle cx="14" cy="24" r="9"/><path d="M23 24H44M36 24V32M43 24V30"/></g>',
}
SCENES = {'route': route, 'peak': peak, 'twenty': twenty, 'calendar': calendar, 'lamps': lamps, 'gauge': gauge, 'scales': scales, 'wiper': wiper, 'ask': ask}
PROMOS = {'first': first, 'ahead': ahead, 'price': ask, 'weekend': weekend, 'share': share, 'battery': battery, 'wheel': wheel, 'quest': quest, 'welcome': welcome, 'friend': friend}


def art(name):
    kind, n = name.split('-', 1)
    if kind == 'i':
        return f'<svg class="art ic" data-a="{name}" viewBox="0 0 48 48" aria-hidden="true">{ICONS[n]}</svg>'
    box = '0 0 960 300' if n == 'wiper' else '0 0 480 300' if kind == 's' or n == 'price' else '0 0 480 270'
    fit = ' preserveAspectRatio="xMidYMid slice"' if n == 'wiper' else ''
    return f'<svg class="art" data-a="{name}" viewBox="{box}"{fit} aria-hidden="true">{(SCENES if kind == "s" else PROMOS)[n]()}</svg>'


def scene(name, text):
    return f'<div class="night s-{name}"><p>{text}</p>{art("s-" + name)}</div>'
