"""Сборка прототипа СрубМастер в бенто-сетке: шаблон + рисунки -> HTML рядом с папкой img.
Запуск: python -X utf8 build.py  (из любой папки). Сайт вер 2 собирает build_v2.py
Шаблон template.html правим, готовый HTML руками не трогаем."""
import math, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUTS = [('template.html', 'Прототип бенто_вер 1_от 25_12_26.html')]

f1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')

# ---------- рисунки ----------
def wall_svg(p=''):
    """Стенка из трех профилированных брусьев с торцами (вид с торца)."""
    x0, w, H, h = 22, 150, 50, 7
    teeth = [(44, 62), (110, 128)]
    def beam(y0):
        p = [f'M{x0+4} {y0}']
        for a, b in teeth:
            p += [f'L{a} {y0}', f'L{a+2} {y0-h}', f'L{b-2} {y0-h}', f'L{b} {y0}']
        p += [f'L{x0+w-4} {y0}', f'L{x0+w} {y0+4}', f'L{x0+w} {y0+H-4}', f'L{x0+w-4} {y0+H}']
        for a, b in reversed(teeth):
            p += [f'L{b} {y0+H}', f'L{b-2} {y0+H-h}', f'L{a+2} {y0+H-h}', f'L{a} {y0+H}']
        p += [f'L{x0+4} {y0+H}', f'L{x0} {y0+H-4}', f'L{x0} {y0+4}', 'Z']
        return ''.join(p)
    out = ['<svg class="draw draw-wall" viewBox="0 0 194 200" aria-hidden="true"><defs>']
    ys = [32, 82, 132]
    for k, y in enumerate(ys):
        out.append(f'<clipPath id="{p}bw{k}"><path d="{beam(y)}"/></clipPath>')
    out.append('</defs>')
    for k, y in enumerate(ys):
        cx, cy = 92 + (k - 1) * 9, y + 25 + (k % 2) * 3
        rings = ''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for r in range(7, 90, 9))
        out.append(f'<g clip-path="url(#{p}bw{k})" class="dw-rings">{rings}</g>')
        out.append(f'<path class="dw-beam" d="{beam(y)}"/>')
    out.append('</svg>')
    return ''.join(out)

def wood_svg(p=''):
    """Пачка пиломатериала с прокладками и биркой (вид с торца)."""
    out = ['<svg class="draw draw-wood" viewBox="0 0 330 190" aria-hidden="true"><defs>']
    bw, bh, gap, sp = 80, 24, 3, 8
    x0, y0 = 14, 26
    boards = []
    for r in range(4):
        for c in range(3):
            x = x0 + c * (bw + gap); y = y0 + r * (bh + sp)
            boards.append((x, y, r * 3 + c))
    for x, y, k in boards:
        out.append(f'<clipPath id="{p}wb{k}"><rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="2"/></clipPath>')
    out.append('</defs>')
    for r in range(3):  # прокладки между рядами
        y = y0 + r * (bh + sp) + bh
        for px in (x0 + 6, x0 + 3 * bw / 2 + gap - 6, x0 + 3 * bw + 2 * gap - 18):
            out.append(f'<rect class="ww-sp" x="{f1(px)}" y="{y}" width="12" height="{sp}"/>')
    for x, y, k in boards:
        cx = x + bw / 2 + ((k * 37) % 23 - 11)
        cy = y + bh + 26 + (k * 13) % 17
        rings = ''.join(f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{r}"/>' for r in range(30, 96, 8))
        out.append(f'<rect class="ww-b" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="2"/>')
        out.append(f'<g clip-path="url(#{p}wb{k})" class="ww-r">{rings}</g>')
        out.append(f'<rect class="ww-o" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="2"/>')
    ex = x0 + 3 * bw + 2 * gap  # бирка на шнурке
    out.append(f'<path class="ww-str" d="M{ex-2} {y0+6} C{ex+14} {y0+2} {ex+22} {y0+18} {ex+30} {y0+30}"/>')
    out.append(f'<g transform="translate({ex+16} {y0+28}) rotate(9)"><path class="ww-tag" d="M10 0H62a4 4 0 0 1 4 4V34a4 4 0 0 1 -4 4H10L0 19Z"/>'
               f'<circle class="ww-hole" cx="12" cy="19" r="3.2"/><text x="40" y="25" text-anchor="middle">1 СОРТ</text></g>')
    out.append('</svg>')
    return ''.join(out)

def turnkey_svg(p=''):
    """Разрез дома под ключ: фундамент, сруб, кровля."""
    o = ['<svg class="draw draw-turn" viewBox="0 0 300 196" aria-hidden="true"><defs>'
         f'<clipPath id="{p}tf"><rect x="52" y="152" width="196" height="30"/></clipPath>'
         f'<pattern id="{p}th" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8"/></pattern></defs>']
    o.append('<line class="tk-g" x1="12" y1="170" x2="288" y2="170"/>')
    o.append(f'<rect class="tk-f" x="52" y="152" width="196" height="30"/><rect class="tk-fh" x="52" y="152" width="196" height="30" fill="url(#{p}th)"/>')
    for k in range(6):  # венцы
        y = 141 - k * 11.5
        o.append(f'<rect class="tk-l" x="58" y="{f1(y)}" width="184" height="11" rx="5.5"/>')
        for cx in (52, 248):
            o.append(f'<circle class="tk-e" cx="{cx}" cy="{f1(y+5.5)}" r="5.5"/><circle class="tk-c" cx="{cx}" cy="{f1(y+5.5)}" r="1.4"/>')
    o.append('<path class="tk-r" d="M30 84 L150 22 L270 84"/><path class="tk-r2" d="M44 84 L150 30 L256 84 Z"/>')
    o.append('<circle class="tk-w" cx="150" cy="60" r="9"/><line class="tk-w" x1="141" y1="60" x2="159" y2="60"/><line class="tk-w" x1="150" y1="51" x2="150" y2="69"/>')
    for n, (x, y, lx, ly) in enumerate([(276, 166, 248, 166), (276, 116, 254, 116), (246, 44, 214, 56)], 1):
        o.append(f'<line class="tk-ld" x1="{lx}" y1="{ly}" x2="{x}" y2="{y}"/><circle class="tk-n" cx="{x}" cy="{y}" r="10"/><text x="{x}" y="{y+4.5}" text-anchor="middle">{n}</text>')
    o.append('</svg>')
    return ''.join(o)

def rings_svg():
    """Торец бревна, годовые кольца с легкой неровностью и трещина."""
    cx, cy = 210, 210
    R = [9, 17, 26, 36, 47, 57, 69, 80, 93, 105, 118, 130, 143, 155, 167, 178]
    d = []
    for k, r in enumerate(R):
        pts = []
        for a in range(0, 97):
            t = a / 96 * math.tau
            rr = r * (1 + 0.022 * math.sin(3 * t + k * .9) + 0.012 * math.sin(7 * t + k * 1.7) + 0.006 * math.sin(11 * t + k))
            x = cx + k * 0.55 + rr * math.cos(t); y = cy - k * 0.4 + rr * math.sin(t)
            pts.append(('M' if a == 0 else 'L') + f'{x:.1f} {y:.1f}')
        d.append(''.join(pts) + 'Z')
    bark = []
    for a in range(0, 145):
        t = a / 144 * math.tau
        rr = 194 * (1 + 0.02 * math.sin(4 * t) + 0.012 * math.sin(9 * t + 1) + 0.008 * math.sin(17 * t))
        bark.append(('M' if a == 0 else 'L') + f'{cx + 8.5 + rr * math.cos(t):.1f} {cy - 6 + rr * math.sin(t):.1f}')
    crack = f'M{cx+2} {cy-4} l6 -18 l-4 -14 l7 -16 l-3 -15 l8 -17 l-2 -16 l6 -15 l-1 -14 l5 -12'
    return (f'<svg class="draw draw-rings" viewBox="0 0 430 420" aria-hidden="true">'
            f'<path class="rg-bark" d="{"".join(bark)}Z"/><path class="rg" d="{"".join(d)}"/>'
            f'<path class="rg-crack" d="{crack}"/><circle class="rg-pith" cx="{cx+1}" cy="{cy}" r="3"/></svg>')

DRAW = {'<!--WALL-->': wall_svg(), '<!--WOOD-->': wood_svg(), '<!--TURNKEY-->': turnkey_svg(), '<!--RINGS-->': rings_svg()}

# ---------- типограф и проверка (как в прототипах Срубика) ----------
PREP = r'(?:[вкосуиаяВКОСУИАЯ]|во|на|не|по|от|до|из|за|об|со|Во|На|Не|По|От|До|Из|За|Со)'
def nb(s):
    s = re.sub(r'(?<![\w-])(' + PREP + r') (?=\S)', '\\1\u00a0', s)
    s = re.sub(r'(\d) (м³|м²|м\b|мм|см|сорт)', '\\1\u00a0\\2', s)
    return s

def typograph(html):
    parts = re.split(r'(<script>.*?</script>|<style>.*?</style>)', html, flags=re.S)
    return ''.join(p if p.startswith(('<script>', '<style>')) else re.sub(r'>([^<]+)<', lambda m: '>' + nb(m.group(1)) + '<', p) for p in parts)

STOP = ('можно', 'является', 'данный', 'качественн', 'надежн', 'уникальн', 'идеальн', 'не просто', 'не только', 'широкий ассортимент', 'индивидуальный подход')
def check(html):
    vis = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', html, flags=re.S)
    notes = ' '.join(re.findall(r'data-note="([^"]*)"', vis))
    vis = re.sub(r'<[^>]+>', ' ', vis) + ' ' + notes
    vis = vis.replace('\u00a0', ' ')
    problems = []
    if 'ё' in html or 'Ё' in html: problems.append('буква ё')
    if '—' in html or '–' in html: problems.append('длинное тире')
    for m in re.finditer(r'[^\s]{0,20}:\s', vis):
        if not re.search(r'https?:|tel:|mailto:', m.group(0)): problems.append('двоеточие: ' + m.group(0))
    for m in re.finditer(r'.{0,20}\s-\s.{0,20}', vis): problems.append('дефис вместо тире: ' + m.group(0).strip())
    for w in STOP:
        for m in re.finditer(w, vis, re.I): problems.append('стоп-слово: ' + vis[max(0, m.start()-25):m.end()+15].strip())
    js = re.search(r'<script>(.*?)</script>', html, re.S).group(1)
    for st in re.findall(r"'([^'\n]{3,})'|\"([^\"\n]{3,})\"|`([^`]{3,})`", js):
        s = st[0] or st[1] or st[2]
        if re.search(r'[А-Яа-я]', s) and re.search(r'[А-Яа-я»]:\s', s): problems.append('двоеточие в JS: ' + s[:50])
    return problems

if __name__ == '__main__':
  for tpl_name, out_name in OUTS:
      html = open(os.path.join(HERE, tpl_name), encoding='utf-8').read()
      for k, v in DRAW.items(): html = html.replace(k, v)
      html = typograph(html)
      out = os.path.join(ROOT, out_name)
      open(out, 'w', encoding='utf-8').write(html)
      print('ok', out_name, len(html.encode('utf-8')) // 1024, 'KB', '| замечания:', check(html) or 'нет')
