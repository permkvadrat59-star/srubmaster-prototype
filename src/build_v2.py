"""Сборка сайта СрубМастер вер 2. Главная из v2/index.html, журнал из posts/*.md, общий каркас v2/layout.html.
Запуск: python -X utf8 build_v2.py            сборка для просмотра с диска (ссылки на index.html, закрыта от поиска)
        python -X utf8 build_v2.py --deploy --out <папка>   сборка для сервера (чистые адреса, индексация открыта)
Новая запись журнала = новый файл в posts (пишется в редакторе /admin или руками). Готовые файлы руками не трогаем.
На GitHub сборку запускает .github/workflows/pages.yml после каждой правки."""
import datetime as dt, email.utils, json, math, os, re, shutil, sys
from html import escape, unescape
from urllib.parse import quote, unquote
import yaml
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build import wall_svg, wood_svg, turnkey_svg, rings_svg, nb, STOP  # noqa: E402

SRC = os.path.join(HERE, 'v2')
POSTS_DIR = os.path.join(HERE, 'posts')
OUT = os.path.join(ROOT, 'Сайт_вер 2_от 31_12_26')
DOMAIN = 'https://srubmaster.example'  # заменить на настоящий домен перед запуском
DEPLOY = '--deploy' in sys.argv
if '--out' in sys.argv: OUT = os.path.abspath(sys.argv[sys.argv.index('--out') + 1])
TODAY = dt.date.today()
TEL, VK = '+79120614200', 'https://vk.ru/srubmaste'
ARR = '<svg viewBox="0 0 20 20"><path d="M6 14 14 6M7.5 6H14v6.5"/></svg>'
TZ = dt.timezone(dt.timedelta(hours=5))  # Пермь


def read(*p):
    return open(os.path.join(*p), encoding='utf-8').read().replace('\r\n', '\n')


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)
    return path


# ---------- рисунки ----------
_n = [0]
def pid():
    _n[0] += 1
    return f'd{_n[0]}'


def plans_svg():
    """План сруба 6×6 с перерубом, окнами, дверями и размерами."""
    o = ['<svg class="draw draw-plans" viewBox="0 0 250 232" aria-hidden="true">']
    for x, y, w, h in [(46, 44, 180, 10), (46, 194, 180, 10), (56, 34, 10, 180), (206, 34, 10, 180),
                       (148, 34, 10, 80), (148, 140, 10, 74)]:
        o.append(f'<rect class="pn-w" x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5"/>')
    for x, y, w, h in [(82, 44, 36, 10), (170, 44, 26, 10), (56, 108, 10, 34)]:
        o.append(f'<rect class="pn-o" x="{x}" y="{y}" width="{w}" height="{h}"/>')
    o.append('<rect class="pn-g" x="167" y="193" width="28" height="12"/>')
    o.append('<path class="pn-a" d="M158 114H184A26 26 0 0 1 158 140M168 194V168A26 26 0 0 1 194 194"/>')
    o.append('<path class="pn-d" d="M56 22H216M52 26 60 18M212 26 220 18M56 28V36M216 28V36M30 44V204M26 48 34 40M26 208 34 200M36 44H44M36 204H44"/>')
    o.append('<text x="136" y="16" text-anchor="middle">6000</text>'
             '<text transform="translate(22 124) rotate(-90)" text-anchor="middle">6000</text>')
    o.append('</svg>')
    return ''.join(o)


def compare_svg(p=''):
    """Бревна и профилированный брус рядом, вид с торца."""
    o = ['<svg class="draw draw-cmp" viewBox="0 0 300 212" aria-hidden="true"><defs>']
    x0, w, H, h = 178, 92, 46, 6
    teeth = [(x0 + 16, x0 + 30), (x0 + 62, x0 + 76)]
    def beam(y0):
        d = [f'M{x0+4} {y0}']
        for a, b in teeth:
            d += [f'L{a} {y0}', f'L{a+2} {y0-h}', f'L{b-2} {y0-h}', f'L{b} {y0}']
        d += [f'L{x0+w-4} {y0}', f'L{x0+w} {y0+4}', f'L{x0+w} {y0+H-4}', f'L{x0+w-4} {y0+H}']
        for a, b in reversed(teeth):
            d += [f'L{b} {y0+H}', f'L{b-2} {y0+H-h}', f'L{a+2} {y0+H-h}', f'L{a} {y0+H}']
        d += [f'L{x0+4} {y0+H}', f'L{x0} {y0+H-4}', f'L{x0} {y0+4}', 'Z']
        return ''.join(d)
    ys = [40, 88, 136]
    for k, y in enumerate(ys):
        o.append(f'<clipPath id="{p}cb{k}"><path d="{beam(y)}"/></clipPath>')
    o.append('</defs>')
    for k, cy in enumerate([160, 108, 56]):  # бревна снизу вверх, верхнее ложится на нижнее
        cx = 82 + (k - 1) * 3
        o.append(f'<circle class="cm-b" cx="{cx}" cy="{cy}" r="30"/>')
        o.append('<g class="cm-r">' + ''.join(f'<circle cx="{cx+2}" cy="{cy-1}" r="{r}"/>' for r in range(6, 28, 5)) + '</g>')
        o.append(f'<circle class="cm-p" cx="{cx+2}" cy="{cy-1}" r="1.8"/>')
    for k, y in enumerate(ys):
        cx, cy = x0 + w / 2 + (k - 1) * 7, y + 23 + (k % 2) * 3
        o.append(f'<path class="cm-b" d="{beam(y)}"/>')
        o.append(f'<g clip-path="url(#{p}cb{k})" class="cm-r">' + ''.join(f'<circle cx="{cx:.1f}" cy="{cy}" r="{r}"/>' for r in range(7, 80, 8)) + '</g>')
    o.append('<text x="82" y="208" text-anchor="middle">БРЕВНО</text><text x="224" y="208" text-anchor="middle">БРУС</text></svg>')
    return ''.join(o)


def found_svg(p=''):
    """Сруб бани на винтовых сваях, грунт и граница промерзания."""
    o = ['<svg class="draw draw-fnd" viewBox="-14 0 348 214" aria-hidden="true"><defs>'
         f'<pattern id="{p}gh" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line class="fd-h" x1="0" y1="0" x2="0" y2="9"/></pattern></defs>']
    o.append(f'<rect x="-10" y="120" width="340" height="88" fill="url(#{p}gh)"/>')
    o.append('<line class="fd-gnd" x1="-10" y1="120" x2="330" y2="120"/>')
    o.append('<line class="fd-fr" x1="-10" y1="168" x2="330" y2="168"/><text x="330" y="161" text-anchor="end">ПРОМЕРЗАНИЕ</text>')
    for x in (66, 150, 234):
        o.append(f'<rect class="fd-pile" x="{x-3}" y="108" width="6" height="88"/><path class="fd-pile" d="M{x-3} 196L{x} 206L{x+3} 196Z"/>')
        o.append(f'<path class="fd-bl" d="M{x-13} 186q13 -7 26 0M{x-13} 195q13 -7 26 0"/><rect class="fd-cap" x="{x-9}" y="105" width="18" height="4" rx="1"/>')
    o.append('<rect class="fd-pile" x="44" y="94" width="212" height="11" rx="2"/><line class="fd-wp" x1="44" y1="92.5" x2="256" y2="92.5"/>')
    for k in range(4):  # венцы
        y = 79.5 - k * 11.5
        o.append(f'<rect class="tk-l" x="52" y="{y:.1f}" width="196" height="11" rx="5.5"/>')
        for cx in (46, 254):
            o.append(f'<circle class="tk-e" cx="{cx}" cy="{y+5.5:.1f}" r="5.5"/><circle class="tk-c" cx="{cx}" cy="{y+5.5:.1f}" r="1.4"/>')
    o.append('</svg>')
    return ''.join(o)


def shrink_svg(p=''):
    """Стена сруба с окном в обсаде и зазором под усадку."""
    o = ['<svg class="draw draw-shr" viewBox="0 0 300 214" aria-hidden="true"><defs>'
         f'<pattern id="{p}sg" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line class="sh-gh" x1="0" y1="0" x2="0" y2="6"/></pattern></defs>']
    for x in (70, 150, 230):
        o.append(f'<path class="sh-ar" d="M{x} 6V25M{x-5} 20L{x} 26L{x+5} 20"/>')
    for k in range(7):
        y = 34 + k * 21
        parts = [(28, 118), (182, 272)] if 2 <= k <= 4 else [(28, 272)]
        for a, b in parts:
            o.append(f'<rect class="sh-l" x="{a}" y="{y}" width="{b-a}" height="19" rx="{9.5 if (a, b) == (28, 272) else 4}"/>')
        for cx in (28, 272):
            o.append(f'<circle class="sh-e" cx="{cx}" cy="{y+9.5}" r="9.5"/><circle class="sh-c" cx="{cx}" cy="{y+9.5}" r="1.6"/>')
    o.append(f'<rect class="sh-gap" x="121" y="78" width="58" height="14"/><rect x="121" y="78" width="58" height="14" fill="url(#{p}sg)"/>')
    o.append('<rect class="sh-fr" x="121" y="93" width="58" height="44"/><rect class="sh-gl" x="128" y="100" width="44" height="30"/>'
             '<line class="sh-gl" x1="150" y1="100" x2="150" y2="130"/>')
    o.append('<rect class="sh-gap" x="96" y="194" width="10" height="10" rx="2"/><text x="112" y="203">ЗАЗОР ПОД УСАДКУ</text></svg>')
    return ''.join(o)


DRAWS = {'wall': (lambda: wall_svg(pid()), 'forest'), 'turnkey': (lambda: turnkey_svg(pid()), 'forest'),
         'wood': (lambda: wood_svg(pid()), 'sand'), 'rings': (rings_svg, 'sand'), 'plans': (plans_svg, 'paper'),
         'compare': (lambda: compare_svg(pid()), 'sand'), 'found': (lambda: found_svg(pid()), 'forest'),
         'shrink': (lambda: shrink_svg(pid()), 'paper')}
try:
    from PIL import Image, ImageOps
except Exception:
    Image = ImageOps = None
IMG_SIZE = {}
if Image:
    for _f in os.listdir(os.path.join(ROOT, 'img')):
        if os.path.isfile(os.path.join(ROOT, 'img', _f)):
            IMG_SIZE[_f] = Image.open(os.path.join(ROOT, 'img', _f)).size
WARN = []
MEDIA = {}


def media(path):
    """Фото для страницы. Картинки сайта из img берем как есть, фото из редактора (img/journal)
    сжимаем в WebP 1400 и 700 пикселей и делаем JPG для соцсетей. Возвращает (src, srcset, w, h, og)."""
    rel = unquote(str(path)).strip().lstrip('/')
    if not rel.startswith('img/'):
        rel = 'img/' + rel
    if rel in MEDIA:
        return MEDIA[rel]
    name = rel[4:]
    full = os.path.join(ROOT, *rel.split('/'))
    if '/' not in name:
        w, h = IMG_SIZE.get(name) or (1000, 1000)
        small = name.replace('-1000.', '-600.')
        ss = f'img/{small} 600w, img/{name} 1000w' if small != name and small in IMG_SIZE else ''
        MEDIA[rel] = (rel, ss, w, h, rel)
    elif not (Image and os.path.isfile(full)):
        WARN.append('нет фото ' + rel)
        MEDIA[rel] = (rel, '', 1200, 800, rel)
    else:
        base = os.path.splitext(rel)[0]
        im = ImageOps.exif_transpose(Image.open(full)).convert('RGB')
        outs = {}
        for wmax in (1400, 700):
            c = im.copy(); c.thumbnail((wmax, wmax * 2))
            r = f'{base}-{wmax}.webp'
            os.makedirs(os.path.dirname(os.path.join(OUT, r)), exist_ok=True)
            c.save(os.path.join(OUT, r), 'WEBP', quality=80, method=5)
            outs[wmax] = (r, c.size)
        og = im.copy(); og.thumbnail((1200, 1200)); og_rel = f'{base}-og.jpg'
        og.save(os.path.join(OUT, og_rel), 'JPEG', quality=84)
        (big, (w, h)), (sm, (sw, _)) = outs[1400], outs[700]
        MEDIA[rel] = (big, f'{sm} {sw}w, {big} {w}w' if sm != big else '', w, h, og_rel)
    return MEDIA[rel]


def img_tag(path, root, alt='', sizes='(max-width: 700px) 92vw, 34vw'):
    src, ss, w, h, _ = media(path)
    sset = (' srcset="' + ', '.join(root + x for x in ss.split(', ')) + f'" sizes="{sizes}"') if ss else ''
    return f'<img src="{root}{src}"{sset} width="{w}" height="{h}" alt="{escape(alt)}" loading="lazy">'


def cover(p, root):
    if p['cover_image']:
        return f'<div class="cv cv-photo">{img_tag(p["cover_image"], root)}</div>'
    v = p['cover_draw'] if p['cover_draw'] in DRAWS else 'wall'
    fn, bg = DRAWS[v]
    return f'<div class="cv cv-{bg} cv-{v}">{fn()}</div>'


# ---------- записи ----------
TYPES = {'article': ('Статья', 'Статьи'), 'production': ('Цех', 'Новости цеха'), 'object': ('Объект', 'Объекты')}
KINDS = {'article': ('статья', 'статьи', 'статей'), 'production': ('новость цеха', 'новости цеха', 'новостей цеха'),
         'object': ('отчет с объекта', 'отчета с объекта', 'отчетов с объектов')}
EXAMPLE = {'production': 'новости цеха', 'object': 'отчеты с объектов', 'article': 'статьи'}
CTA = {'house': ('Посчитаем ваш дом', 'Ответьте на несколько вопросов, менеджер перезвонит и пришлет смету.', 'Рассчитать дом'),
       'banya': ('Посчитаем вашу баню', 'Ответьте на несколько вопросов, менеджер перезвонит и пришлет смету.', 'Рассчитать баню'),
       'brus': ('Посчитаем брус', 'Скажите объем или пришлите проект, назовем цену и срок отгрузки.', 'Узнать цену бруса'),
       'wood': ('Подберем пиломатериал', 'Скажите, что нужно и сколько, посчитаем с доставкой.', 'Заказать'),
       'turnkey': ('Посчитаем дом под ключ', 'Фундамент, сруб и кровля одной сметой. Ответьте на несколько вопросов, менеджер перезвонит.', 'Рассчитать под ключ')}
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
              'a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch _ y _ e yu ya'.split()))


def plural(n, forms):
    n = abs(n) % 100
    if 10 < n < 20: return forms[2]
    n1 = n % 10
    return forms[0] if n1 == 1 else forms[1] if 1 < n1 < 5 else forms[2]


def ru_date(d):
    return f'{d.day} {MONTHS[d.month - 1]} {d.year}'


def slugify(s):
    s = ''.join(TR.get(c, c) for c in s.lower()).replace('_', '')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:48]


ESC = r'\\([\\`*_{}\[\]()#+\-.!>|~])'


def unesc(s):
    return re.sub(ESC, r'\1', s)


def inline(s):
    """Жирный, курсив, ссылки. Экранированные знаки из редактора (\\*, \\[) остаются знаками."""
    keep = []
    def prot(m):
        keep.append(m.group(1)); return f'\x00{len(keep) - 1}\x00'
    s = re.sub(ESC, prot, s)
    s = escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*|__(.+?)__', lambda m: f'<strong>{m.group(1) or m.group(2)}</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])|(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])',
               lambda m: f'<em>{m.group(1) or m.group(2)}</em>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)(?:\s+"[^"]*")?\)', lambda m: f'<a href="{m.group(2)}"'
               + (' target="_blank" rel="noopener"' if m.group(2).startswith('http') else '') + f'>{m.group(1)}</a>', s)
    return re.sub('\x00(\\d+)\x00', lambda m: escape(keep[int(m.group(1))], quote=False), s)


IMG_RE = r'!\[([^\]]*)\]\(<?([^)\s>]+)>?(?:\s+"[^"]*")?\)'
CTA_MARK = ('[[cta]]', '[[расчет]]')


def md(body, cta_html, root):
    """Упрощенный markdown. ## и # раздел (в оглавление), ### подраздел, списки -, *, 1., выноска >,
    фото отдельным абзацем, [[cta]] блок расчета. Если блока нет, он встает перед последним разделом."""
    body = re.sub(r'^(#{1,6} .*|\\?\[\\?\[(?:cta|расчет)\\?\]\\?\])\s*$', r'\n\1\n', body.replace('\r', ''), flags=re.M | re.I)
    out, toc = [], []
    for block in re.split(r'\n\s*\n', body.strip()):
        b = block.strip()
        if not b or re.fullmatch(r'[-*_]{3,}', b):
            continue
        lines = [l.strip() for l in b.split('\n')]
        hm = re.match(r'(#{1,6}) +(.*?)\s*#*$', b)
        if unesc(b).strip().lower() in CTA_MARK:
            out.append(cta_html)
        elif hm and len(hm.group(1)) <= 2:
            t = unesc(hm.group(2)); i = slugify(t) or f'r{len(toc) + 1}'
            if any(i == x for x, _ in toc): i += f'-{len(toc) + 1}'
            toc.append((i, t)); out.append(f'<h2 id="{i}">{inline(hm.group(2))}</h2>')
        elif hm:
            out.append(f'<h3>{inline(hm.group(2))}</h3>')
        elif re.match(r'([-*+]|\d+[.)]) ', lines[0]):
            tag = 'ol' if re.match(r'\d', lines[0]) else 'ul'
            items = []
            for l in lines:
                m = re.match(r'(?:[-*+]|\d+[.)]) +(.*)', l)
                if m: items.append(m.group(1))
                elif items: items[-1] += ' ' + l
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>')
        elif all(l.startswith('>') for l in lines):
            out.append('<aside class="callout"><p>' + inline(' '.join(l.lstrip('> ') for l in lines)) + '</p></aside>')
        elif re.fullmatch(IMG_RE, b):
            alt, src = re.fullmatch(IMG_RE, b).groups()
            out.append(f'<figure>{img_tag(src, root, unesc(alt), "(max-width: 1100px) 92vw, 60vw")}'
                       + (f'<figcaption>{inline(alt)}</figcaption>' if alt else '') + '</figure>')
        else:
            out.append(f'<p>{inline(" ".join(lines))}</p>')
    if cta_html not in out:
        h2 = [k for k, x in enumerate(out) if x.startswith('<h2')]
        out.insert(h2[-1] if len(h2) >= 3 else len(out), cta_html)
    return '\n'.join(out), toc


def yes(v):
    return v is True or str(v).strip().lower() in ('yes', 'true', 'да', '1')


def parse(path):
    """Шапка записи в YAML между строками ---, ниже текст. Старый формат (cover: img:файл, yes) тоже читается."""
    raw = read(path).lstrip('\ufeff')
    m = re.match(r'---\n(.*?)\n---[ \t]*\n?(.*)', raw, re.S)
    if not m:
        raise ValueError('нет шапки между строками ---')
    p = {k: ('' if v is None else v) for k, v in (yaml.safe_load(m.group(1)) or {}).items()}
    p['title'] = ' '.join(str(p.get('title', '')).split())
    if not p['title']:
        raise ValueError('нет заголовка')
    d = p.get('date')
    if isinstance(d, dt.datetime): d = d.date()
    elif isinstance(d, str) and d.strip(): d = dt.date.fromisoformat(d.strip()[:10])
    elif not isinstance(d, dt.date): d = TODAY
    p['date'] = d
    p['slug'] = slugify(str(p.get('slug') or '')) or slugify(p['title'])
    p['type'] = p.get('type') if p.get('type') in TYPES else 'article'
    p['calc'] = p.get('calc') if p.get('calc') in CTA else 'house'
    p['example'], p['featured'], p['draft'] = yes(p.get('example')), yes(p.get('featured')), yes(p.get('draft'))
    old = str(p.get('cover') or '')
    p['cover_image'] = str(p.get('cover_image') or (old[4:] if old.startswith('img:') else '')).strip()
    p['cover_draw'] = str(p.get('cover_draw') or (old[5:] if old.startswith('draw:') else 'wall')).strip()
    p['description'] = ' '.join(str(p.get('description') or '').split())
    p['lead'] = ' '.join(str(p.get('lead') or p['description']).split())
    p['note'] = ' '.join(str(p.get('note') or '').split())
    p['body'] = m.group(2).strip()
    p['short'] = p['title'].split('. ')[0]
    p['read'] = max(1, math.ceil(len(re.findall(r'\w+', p['body'])) / 150))
    p['url'] = f'zhurnal/{p["slug"]}.html'
    return p


def load_posts():
    out, seen = [], {}
    for f in sorted(os.listdir(POSTS_DIR)):
        if not f.endswith('.md'):
            continue
        try:
            p = parse(os.path.join(POSTS_DIR, f))
        except Exception as e:
            WARN.append(f'запись {f} пропущена, {e}'); continue
        if p['draft']:
            WARN.append(f'черновик {f} не публикуется'); continue
        if p['slug'] in seen:
            WARN.append(f'адрес {p["slug"]} уже занят записью {seen[p["slug"]]}, {f} пропущена'); continue
        seen[p['slug']] = f; out.append(p)
    return sorted(out, key=lambda p: p['date'], reverse=True)


POSTS = load_posts()
FEATURED = next((p for p in POSTS if p['featured']), POSTS[0])
PUBLIC = [p for p in POSTS if not p['example']]


def card(p, root, cls='', hx='h3', desc=True):
    ex = '<span class="tag tag-honey jc-ex">Пример</span>' if p['example'] else ''
    return (f'<article class="t jc {cls}" data-type="{p["type"]}" data-reveal>'
            f'<div class="jc-cv">{cover(p, root)}{ex}</div>'
            f'<div class="jc-body"><p class="jc-meta"><span class="jc-type">{TYPES[p["type"]][0]}</span>'
            f'<time datetime="{p["date"].isoformat()}">{ru_date(p["date"])}</time></p>'
            f'<{hx} class="jc-h"><a class="stretch" href="{root}{p["url"]}">{escape(p["title"])}</a></{hx}>'
            + (f'<p class="tx">{escape(p["description"])}</p>' if desc else '') +
            f'<div class="jc-foot"><span>{p["read"]} мин чтения</span><span class="arr" aria-hidden="true">{ARR}</span></div>'
            f'</div></article>')


# ---------- разметка для поиска ----------
ORG_ID = DOMAIN + '/#org'
ORG = {'@type': 'HomeAndConstructionBusiness', '@id': ORG_ID, 'name': 'СрубМастер', 'url': DOMAIN + '/',
       'description': 'Срубы домов и бань, профилированный брус и пиломатериал от производителя. Доставка и сборка своими бригадами.',
       'telephone': '+7 912 061-42-00', 'email': 'srubmasterperm@mail.ru', 'image': DOMAIN + '/img/og.jpg',
       'logo': DOMAIN + '/favicon.svg', 'areaServed': ['Пермский край', 'Свердловская область'],
       'address': {'@type': 'PostalAddress', 'streetAddress': 'ул. Клубная, 30а', 'addressLocality': 'д. Касимово',
                   'addressRegion': 'Пермский край', 'postalCode': '614532', 'addressCountry': 'RU'},
       'geo': {'@type': 'GeoCoordinates', 'latitude': 57.816741, 'longitude': 56.2415},
       'hasMap': 'https://yandex.ru/maps/org/srubmaster/166532786540/',
       'openingHoursSpecification': [
           {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], 'opens': '09:00', 'closes': '18:00'},
           {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Saturday', 'opens': '10:00', 'closes': '14:00'}],
       'sameAs': [VK, 'https://yandex.ru/maps/org/srubmaster/166532786540/']}


def ld(*nodes):
    return json.dumps({'@context': 'https://schema.org', '@graph': list(nodes)}, ensure_ascii=False).replace('</', '<\\/')


def crumbs_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


# ---------- каркас ----------
LAYOUT = read(SRC, 'layout.html')
FOOTER_POSTS = '\n'.join(f'      <li><a href="{{{{root}}}}{p["url"]}">{escape(p["short"])}</a></li>' for p in sorted(POSTS, key=lambda q: (q['example'], -q['date'].toordinal()))[:3])


def page(*, root, page_id, title, description, canonical, main, jsonld, ogtype='website', ogimage=None, preload='', noindex=False):
    v = {'title': escape(title, quote=False), 'description': escape(description), 'canonical': canonical, 'ogtype': ogtype,
         'ogtitle': escape(title.split(' | ')[0]), 'ogimage': ogimage or DOMAIN + '/img/og.jpg', 'preload': preload,
         'jsonld': jsonld, 'page': page_id, 'main': main, 'footer_posts': FOOTER_POSTS,
         'robots': '<meta name="robots" content="noindex, follow">\n' if (noindex or not DEPLOY) else ''}
    html = re.sub(r'\{\{(\w+)\}\}', lambda m: v[m.group(1)] if m.group(1) != 'root' else '{{root}}', LAYOUT)
    html = html.replace('{{root}}', root)
    if page_id == 'home':
        html = re.sub(r'href="index\.html\?calc=\w+#calc"', 'href="#calc"', html)
        html = html.replace('href="index.html#', 'href="#')
    if DEPLOY:
        html = re.sub(r'(href=")([^"]*?)index\.html', lambda m: m.group(1) + (m.group(2) or './'), html)
    return typograph(html)


def typograph(html):
    parts = re.split(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)', html, flags=re.S)
    return ''.join(p if p.startswith(('<script', '<style')) else re.sub(r'>([^<]+)<', lambda m: '>' + nb(m.group(1)) + '<', p) for p in parts)


def check(html):
    vis = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', ' ', html, flags=re.S)
    extra = (re.findall(r'data-note="([^"]*)"', vis) + re.findall(r'aria-label="([^"]*)"', vis) + re.findall(r'alt="([^"]*)"', vis)
             + re.findall(r'<meta (?:name="description"|property="og:(?:title|description)") content="([^"]*)"', vis))
    vis = unescape(re.sub(r'<[^>]+>', ' ', vis) + ' ' + ' '.join(extra)).replace('\u00a0', ' ')
    pr = []
    if re.search('[ёЁ]', html): pr.append('буква ё')
    if '—' in html or '–' in html: pr.append('длинное тире')
    for m in re.finditer(r'[^\s]{0,20}:\s', vis):
        if not re.search(r'https?:|tel:|mailto:', m.group(0)): pr.append('двоеточие: ' + m.group(0))
    for m in re.finditer(r'.{0,20}\s-\s.{0,20}', vis): pr.append('дефис вместо тире: ' + m.group(0).strip())
    for w in STOP:
        for m in re.finditer(w, vis, re.I): pr.append('стоп-слово: ' + vis[max(0, m.start() - 25):m.end() + 15].strip())
    return pr


def check_js(js):
    pr = []
    if re.search('[ёЁ]', js): pr.append('буква ё в JS')
    for st in re.findall(r"'([^'\n]{3,})'|\"([^\"\n]{3,})\"|`([^`]{3,})`", js):
        s = st[0] or st[1] or st[2]
        if re.search(r'[А-Яа-я]', s) and re.search(r'[А-Яа-я»]:\s', s): pr.append('двоеточие в JS: ' + s[:50])
    return pr


# ---------- главная ----------
def home():
    html = read(SRC, 'index.html')
    for k, fn in {'<!--WALL-->': wall_svg, '<!--WOOD-->': wood_svg, '<!--TURNKEY-->': turnkey_svg}.items():
        html = html.replace(k, fn(pid()))
    html = html.replace('<!--RINGS-->', rings_svg())
    rest = [p for p in POSTS if p is not FEATURED][:3]
    counts = {t: sum(1 for p in POSTS if p['type'] == t) for t in TYPES}
    lst = ''.join(f'<li><b>{n}</b>{plural(n, KINDS[t])}</li>' for t, n in counts.items() if n)
    tiles = [card(FEATURED, '', 'jr-a jc-big')] + [card(p, '', c, desc=False) for p, c in zip(rest, ['jr-b', 'jr-c', 'jr-d'])]
    tiles.append(f'''<div class="t t-forest jr-all t-link" data-reveal data-note="Ритм журнала две записи в неделю, одна статья и одна новость цеха или объекта. План тем в документе по продвижению">
      <p class="lbl"><i></i>Журнал</p>
      <ul class="jr-n">{lst}</ul>
      <div class="foot"><div><h3 class="tt">Все записи</h3><p class="tx">Статьи, новости цеха и объекты</p></div>
      <a class="arr stretch" href="zhurnal/index.html" aria-label="Открыть журнал">{ARR}</a></div>
    </div>''')
    sec = f'''<!-- Журнал -->
<section class="sec wrap" id="journal" aria-labelledby="journal-h">
  <div class="sec-head">
    <div><p class="kick"><b>05</b>Журнал</p><h2 id="journal-h">Журнал <span>мастерской</span></h2></div>
    <p>Статьи о срубах и банях, новости цеха и отчеты с объектов. Отвечаем на то, что спрашивают перед покупкой.</p>
  </div>
  <div class="g g-jr">
    {"".join(tiles)}
  </div>
</section>'''
    html = html.replace('<!--JOURNAL-->', sec)
    faq = re.findall(r'<details class="t fq"[^>]*>\s*<summary>(.*?)<span class="pl">.*?</summary>\s*<p>(.*?)</p>', html, re.S)
    faq_ld = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': unescape(q).strip(),
              'acceptedAnswer': {'@type': 'Answer', 'text': unescape(a).strip()}} for q, a in faq]}
    site = {'@type': 'WebSite', '@id': DOMAIN + '/#site', 'url': DOMAIN + '/', 'name': 'СрубМастер', 'inLanguage': 'ru', 'publisher': {'@id': ORG_ID}}
    tpl = read(HERE, 'template.html')
    desc = unescape(re.search(r'<meta name="description" content="([^"]*)"', tpl).group(1))
    title = unescape(re.search(r'<title>(.*?)</title>', tpl).group(1))
    pre = '<link rel="preload" as="image" href="img/hero-1774.webp" media="(min-width: 701px)" fetchpriority="high">\n'
    return page(root='', page_id='home', title=title, description=desc, canonical=DOMAIN + '/', main=html,
                jsonld=ld(ORG, site, faq_ld), preload=pre), len(faq)


# ---------- лента журнала ----------
def journal():
    root = '../'
    counts = {t: sum(1 for p in POSTS if p['type'] == t) for t in TYPES}
    btns = [f'<button type="button" data-f="all" aria-pressed="true">Все записи <b>{len(POSTS)}</b></button>'] + \
           [f'<button type="button" data-f="{t}" aria-pressed="false">{TYPES[t][1]} <b>{n}</b></button>' for t, n in counts.items() if n]
    sub = f'''<div class="t t-forest jl-sub" data-reveal data-note="Если появится канал в Telegram или MAX, добавим сюда. Каждую запись дублируем в сообщество ВКонтакте и в Дзен, это бесплатные переходы">
      <p class="lbl"><i></i>Подписка</p>
      <h2 class="tt">Новые записи в ленте</h2>
      <p class="tx">Каждая запись выходит и в сообществе ВКонтакте. Подпишитесь, чтобы видеть новые объекты и статьи.</p>
      <div class="cta"><a class="btn btn-honey btn-sm" href="{VK}" target="_blank" rel="noopener" data-goal="vk_subscribe">ВКонтакте</a><a class="btn btn-dline btn-sm" href="{root}rss.xml">RSS</a></div>
    </div>'''
    calc = f'''<div class="t t-honey jl-calc" data-reveal>
      <p class="lbl"><i></i>Расчет</p>
      <h2 class="tt">Посчитаем ваш дом</h2>
      <p class="tx">Ответьте на несколько вопросов, менеджер перезвонит и пришлет смету.</p>
      <div class="cta"><a class="btn btn-ink btn-sm" href="{root}index.html#calc" data-goal="journal_cta">Рассчитать</a><a class="btn btn-line btn-sm" href="tel:{TEL}">Позвонить</a></div>
    </div>'''
    tiles = [card(FEATURED, root, 'jc-big', 'h2'), sub] + [card(p, root, hx='h2') for p in POSTS if p is not FEATURED] + [calc]
    main = f'''<section class="wrap sec-top" aria-labelledby="jh">
  <nav class="crumbs" aria-label="Навигационная цепочка"><a href="{root}index.html">Главная</a><i>/</i><span aria-current="page">Журнал</span></nav>
  <div class="sec-head" data-note="Журнал отвечает на поисковые вопросы о срубах и банях. Каждая статья ведет в расчет с нужным вариантом, заявка приходит в Битрикс с пометкой, с какой страницы пришел человек|Новые статьи добавляем по плану тем из поисковых запросов">
    <div><p class="kick"><b>{len(POSTS):02d}</b>{plural(len(POSTS), ("запись", "записи", "записей"))}</p><h1 class="page-h" id="jh">Журнал <span>мастерской</span></h1></div>
    <p>Пишем о срубах, банях и брусе. Рассказываем, как работает цех, и показываем объекты, которые строим.</p>
  </div>
  <div class="jf" role="group" aria-label="Тип записей">{"".join(btns)}</div>
  <div class="g g-jl">
    {"".join(tiles)}
    <p class="jl-empty" hidden>В этом разделе пока нет записей.</p>
  </div>
</section>'''
    blog = {'@type': 'Blog', '@id': DOMAIN + '/zhurnal/#blog', 'name': 'Журнал СрубМастер', 'url': DOMAIN + '/zhurnal/',
            'inLanguage': 'ru', 'publisher': {'@id': ORG_ID},
            'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': f'{DOMAIN}/{p["url"]}',
                          'datePublished': p['date'].isoformat()} for p in PUBLIC]}
    cr = crumbs_ld([('Главная', DOMAIN + '/'), ('Журнал', DOMAIN + '/zhurnal/')])
    return page(root=root, page_id='journal', title='Журнал о срубах, банях и брусе | СрубМастер',
                description='Статьи о срубах и банях, новости цеха и отчеты с объектов СрубМастер. Как выбрать сруб, из чего складывается цена и что входит в стройку под ключ.',
                canonical=DOMAIN + '/zhurnal/', main=main, jsonld=ld(ORG, blog, cr))


# ---------- запись ----------
def post(p):
    root = '../'
    canon = f'{DOMAIN}/{p["url"]}'
    c = CTA.get(p['calc'], CTA['house'])
    calc_url = f'{root}index.html?calc={p["calc"]}#calc'
    cta_in = (f'<div class="pcta"><div><h3>{c[0]}</h3><p>{c[1]}</p></div><div class="cta">'
              f'<a class="btn btn-honey" href="{calc_url}" data-goal="post_cta">{c[2]}</a>'
              f'<a class="btn btn-dline" href="tel:{TEL}">Позвонить</a></div></div>')
    body, toc = md(p['body'], cta_in, root)
    note = f' data-note="{escape(p["note"])}"' if p.get('note') and not p['example'] else ''
    rb = (f'<p class="ex-rb" data-note="{escape(p["note"])}"><span class="tag tag-honey">Пример</span>'
          f'Так будут выглядеть {EXAMPLE[p["type"]]}. Текст и фото заменим на настоящие.</p>') if p['example'] else ''
    toc_html = ('<nav class="t toc" aria-label="Содержание"><p class="lbl"><i></i>В записи</p><ol>'
                + ''.join(f'<li><a href="#{i}">{escape(t)}</a></li>' for i, t in toc) + '</ol></nav>') if len(toc) > 1 else ''
    share = (f'<div class="t share-t"><p class="lbl"><i></i>Поделиться</p><div class="share">'
             f'<a href="https://vk.com/share.php?url={quote(canon, safe="")}&amp;title={quote(p["title"], safe="")}" target="_blank" rel="noopener" data-goal="share_vk">ВКонтакте</a>'
             f'<a href="https://t.me/share/url?url={quote(canon, safe="")}&amp;text={quote(p["title"], safe="")}" target="_blank" rel="noopener" data-goal="share_tg">Telegram</a>'
             f'<button type="button" data-copy="{canon}">Скопировать ссылку</button></div></div>')
    side_cta = (f'<div class="t t-honey side-cta"><p class="lbl"><i></i>Расчет</p><h2 class="tt">{c[0]}</h2>'
                f'<p class="tx">{c[1]}</p><a class="btn btn-ink" href="{calc_url}" data-goal="post_cta">{c[2]}</a></div>')
    related = sorted([q for q in POSTS if q is not p], key=lambda q: (q['example'], -q['date'].toordinal()))[:3]
    main = f'''<div class="wrap">
  <nav class="crumbs" aria-label="Навигационная цепочка"><a href="{root}index.html">Главная</a><i>/</i><a href="index.html">Журнал</a><i>/</i><span aria-current="page">{escape(p["short"])}</span></nav>
  <div class="g g-ph">
    <header class="t t-paper ph-a" data-reveal>
      <p class="jc-meta" data-type="{p["type"]}"><span class="jc-type">{TYPES[p["type"]][0]}</span><time datetime="{p["date"].isoformat()}">{ru_date(p["date"])}</time><span>{p["read"]} мин чтения</span></p>
      <div class="push"><h1 class="post-h">{escape(p["title"])}</h1><p class="post-lead">{escape(p["lead"])}</p></div>
    </header>
    <div class="t ph-b" data-reveal>{cover(p, root)}</div>
  </div>
  {rb}
  <div class="g g-post">
    <article class="t t-paper prose"{note}>
{body}
    </article>
    <aside class="post-side" aria-label="Расчет и ссылки">{toc_html}{side_cta}{share}</aside>
  </div>
</div>
<section class="sec wrap" aria-labelledby="more-h">
  <div class="sec-head"><div><p class="kick"><b>{len(POSTS):02d}</b>Журнал</p><h2 id="more-h">Читайте <span>также</span></h2></div>
  <p>Еще записи о срубах, цехе и объектах. <a href="index.html" style="text-decoration:underline;text-underline-offset:3px">Открыть весь журнал</a></p></div>
  <div class="g">{"".join(card(q, root) for q in related)}</div>
</section>'''
    img = f'{DOMAIN}/{media(p["cover_image"])[4]}' if p['cover_image'] else None
    art = {'@type': 'BlogPosting', '@id': canon + '#post', 'headline': p['title'], 'description': p['description'],
           'datePublished': p['date'].isoformat(), 'dateModified': p['date'].isoformat(), 'inLanguage': 'ru',
           'articleSection': TYPES[p['type']][1], 'image': img or DOMAIN + '/img/og.jpg', 'mainEntityOfPage': canon,
           'author': {'@id': ORG_ID}, 'publisher': {'@id': ORG_ID}, 'wordCount': len(re.findall(r'\w+', p['body']))}
    cr = crumbs_ld([('Главная', DOMAIN + '/'), ('Журнал', DOMAIN + '/zhurnal/'), (p['short'], canon)])
    return page(root=root, page_id='post', title=f'{p["title"]} | Журнал СрубМастер', description=p['description'],
                canonical=canon, main=main, jsonld=ld(ORG, art, cr), ogtype='article', ogimage=img, noindex=p['example'])


# ---------- служебные файлы ----------
def sitemap():
    urls = [(DOMAIN + '/', TODAY), (DOMAIN + '/zhurnal/', PUBLIC[0]['date'] if PUBLIC else TODAY)] + \
           [(f'{DOMAIN}/{p["url"]}', p['date']) for p in PUBLIC]
    body = ''.join(f'  <url><loc>{u}</loc><lastmod>{d.isoformat()}</lastmod></url>\n' for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n'


def rss():
    items = ''.join(
        f'<item><title>{escape(p["title"])}</title><link>{DOMAIN}/{p["url"]}</link><guid isPermaLink="true">{DOMAIN}/{p["url"]}</guid>'
        f'<pubDate>{email.utils.format_datetime(dt.datetime.combine(p["date"], dt.time(9), TZ))}</pubDate>'
        f'<category>{TYPES[p["type"]][1]}</category><description>{escape(p["description"])}</description></item>\n' for p in PUBLIC)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
            f'<title>Журнал СрубМастер</title><link>{DOMAIN}/zhurnal/</link><language>ru</language>\n'
            '<description>Статьи о срубах и банях, новости цеха и отчеты с объектов</description>\n'
            f'<atom:link href="{DOMAIN}/rss.xml" rel="self" type="application/rss+xml"/>\n{items}</channel></rss>\n')


def robots():
    if not DEPLOY:
        return 'User-agent: *\nDisallow: /\n'
    return ('User-agent: *\nDisallow:\n\n'
            'User-agent: Yandex\nDisallow:\nClean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term&yclid&gclid&calc&kit\n\n'
            f'Sitemap: {DOMAIN}/sitemap.xml\n')


FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 44" fill="none">'
           '<path d="M4 21 24 4v34H10V16" stroke="#789744" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M24 4 44 21M38 16v22H24M27 25h10" stroke="#dfb13c" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    report = []
    h, nfaq = home()
    report.append(('index.html', h))
    report.append(('zhurnal/index.html', journal()))
    for p in POSTS:
        report.append((p['url'], post(p)))
    for rel, html in report:
        write(rel, html)
    css, js = read(SRC, 'site.css'), read(SRC, 'site.js')
    write('site.css', css); write('site.js', js)
    write('sitemap.xml', sitemap()); write('rss.xml', rss()); write('robots.txt', robots()); write('favicon.svg', FAVICON)
    os.makedirs(os.path.join(OUT, 'vendor'), exist_ok=True)
    for f in os.listdir(os.path.join(SRC, 'vendor')):
        shutil.copy2(os.path.join(SRC, 'vendor', f), os.path.join(OUT, 'vendor', f))
    for d in ('img', 'fonts'):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
        for f in os.listdir(os.path.join(ROOT, d)):
            if os.path.isfile(os.path.join(ROOT, d, f)):
                shutil.copy2(os.path.join(ROOT, d, f), os.path.join(OUT, d, f))
    if os.path.isdir(os.path.join(ROOT, 'admin')):
        shutil.copytree(os.path.join(ROOT, 'admin'), os.path.join(OUT, 'admin'), dirs_exist_ok=True)
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    if Image:
        Image.open(os.path.join(ROOT, 'img', 'og.webp')).convert('RGB').save(os.path.join(OUT, 'img', 'og.jpg'), quality=86)
    print('режим', 'сервер' if DEPLOY else 'просмотр с диска', '| записей', len(POSTS), '| в поиске', len(PUBLIC), '| вопросов в FAQ', nfaq)
    total = 0
    for rel, html in report:
        pr = check(html); total += len(pr)
        print(f'  {rel:44} {len(html.encode("utf-8")) // 1024:4} KB  замечания: {pr or "нет"}')
    pj = check_js(js); total += len(pj)
    print('  site.js', len(js.encode('utf-8')) // 1024, 'KB  замечания:', pj or 'нет')
    for w in WARN:
        print('  внимание', w)
    print('итого замечаний', total, '|', OUT)
