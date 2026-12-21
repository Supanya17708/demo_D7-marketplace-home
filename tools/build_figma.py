#!/usr/bin/env python3
"""Builds every storefront page (desktop web view) straight from the Figma file
"หน้าร้าน (Storefront)" so the demo matches the design 1:1.

Input : tools/figma/<frame-id>.json  (layer tree exported from Figma: positions, fills,
        strokes, effects, text runs, inline SVG for vector icons)
Images: assets/fig/<hash12>.webp      (original Figma image fills, resized for 2x screens)
Shared header / footer / demo banner / TH-EN switch come from tools/build_pages.py.

Run from the repo root:  python3 tools/build_figma.py
Optional, to refresh images from raw Figma downloads (files named by image hash):
    python3 tools/build_figma.py --raw /path/to/raw
"""
import html, json, math, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from build_pages import head, header, footer, tail  # noqa: E402

FIG = ROOT / 'tools' / 'figma'
IMG = 'assets/fig/'

# page file -> (Figma frame id, Thai title, English title)
PAGES = {
    'index.html':        ('6:2',    'D7 · หน้าแรก', 'D7 · Home'),
    'about.html':        ('6:294',  'D7 · เกี่ยวกับเรา', 'D7 · About us'),
    'products.html':     ('7:91',   'D7 · สินค้าทั้งหมด', 'D7 · Products'),
    'product.html':      ('7:303',  'D7 · รายละเอียดสินค้า', 'D7 · Product'),
    'cart.html':         ('9:203',  'D7 · ตะกร้าสินค้า', 'D7 · Cart'),
    'checkout.html':     ('9:337',  'D7 · ชำระเงิน', 'D7 · Checkout'),
    'login.html':        ('9:485',  'D7 · เข้าสู่ระบบ', 'D7 · Sign in'),
    'account.html':      ('9:578',  'D7 · บัญชีของฉัน', 'D7 · My account'),
    'tracking.html':     ('9:705',  'D7 · ติดตามพัสดุ', 'D7 · Track order'),
    'news.html':         ('9:808',  'D7 · ข่าวสารกิจกรรม', 'D7 · News & events'),
    'promotions.html':   ('10:539', 'D7 · โปรโมชั่น', 'D7 · Promotions'),
    'contact.html':      ('10:672', 'D7 · ติดต่อเรา', 'D7 · Contact us'),
    'news-detail.html':  ('10:765', 'D7 · ข่าวสาร', 'D7 · News'),
    'order-result.html': ('11:707', 'D7 · ผลการสั่งซื้อ', 'D7 · Order result'),
    'search.html':       ('11:872', 'D7 · ค้นหา', 'D7 · Search'),
}

# Buttons / links: exact visible label -> target page
LINKS = {
    'ใส่ตะกร้า': 'cart.html', 'ซื้อเลย': 'cart.html', 'ซื้อเลย ฿25': 'cart.html',
    'ดูเครื่องดื่มนี้': 'product.html', 'ดูสินค้า': 'product.html',
    'เครื่องดื่มทั้งหมด ›': 'products.html', 'ดูผลิตภัณฑ์ทั้งหมด': 'products.html',
    'ดูสินค้าของเรา': 'products.html', '← เลือกซื้อสินค้าต่อ': 'products.html', 'ช้อปต่อ': 'products.html',
    'ดูข่าวทั้งหมด →': 'news.html', 'ช้อปโปรนี้': 'promotions.html', 'โปรทั้งหมด ›': 'promotions.html',
    'ดำเนินการสั่งซื้อ': 'checkout.html', 'ชำระเงิน [ยอดรวม]': 'order-result.html',
    'ติดตามออเดอร์': 'tracking.html', 'ติดตาม': 'tracking.html', 'กลับหน้าแรก': 'index.html',
    'ยืนยันรหัส': 'account.html', 'ดำเนินการต่อด้วย LINE': 'account.html',
    'ดำเนินการต่อด้วย Google': 'account.html', 'ดำเนินการต่อด้วย Facebook': 'account.html',
    'ออกจากระบบ': 'login.html', 'ลองชำระอีกครั้ง': 'checkout.html', 'เปลี่ยนวิธีชำระเงิน': 'checkout.html',
    'อ่านเพิ่มเติม →': 'about.html', 'ดูวิธีดื่มให้อร่อย ›': 'product.html', 'รายละเอียด': 'tracking.html',
}
PAGE_LINKS = {'news.html': {'อ่านเพิ่มเติม →': 'news-detail.html'}}

# Interactive bits Figma only draws (wired up by assets/figma-ui.js)
INPUT_VALUES = {'D7-000118', '🔍 กาแฟเย็น'}          # drawn as a filled-in value, not a placeholder
SELECT_OPTIONS = {
    'แนะนำ ▾': ['แนะนำ', 'ขายดี', 'ใหม่ล่าสุด', 'ราคา: ต่ำ → สูง', 'ราคา: สูง → ต่ำ'],
    'ช่วงราคา ▾': ['ช่วงราคา', 'ต่ำกว่า ฿30', '฿30 – ฿100', '฿100 – ฿300', 'มากกว่า ฿300'],
    'สอบถามสินค้า': ['สอบถามสินค้า', 'สถานะคำสั่งซื้อ', 'การจัดส่ง', 'ตัวแทนจำหน่าย / เอเย่น', 'อื่น ๆ'],
}

THAI_CHUNK = re.compile(r'[^\s]*[\u0e00-\u0e7f][^\s]*')
HDR_H = 109        # height of the shared Header component
AUTO_LH = None     # Figma "auto" line height -> CSS normal (same Noto Sans Thai metrics)


def px(v):
    v = round(float(v), 2)
    return ('%g' % v) + 'px'


def rgba(c, a=1.0):
    r, g, b = (round(x * 255) for x in c[:3])
    a = round(a, 3)
    return f'rgb({r},{g},{b})' if a >= 1 else f'rgba({r},{g},{b},{a:g})'


def inv2(m):
    (a, c, e), (b, d, f) = m
    det = a * d - b * c
    return [[d / det, -c / det, (c * f - d * e) / det], [-b / det, a / det, (b * e - a * f) / det]]


def app(m, x, y):
    return m[0][0] * x + m[0][1] * y + m[0][2], m[1][0] * x + m[1][1] * y + m[1][2]


def gradient_css(p, w, h):
    stops = p['st']
    op = p.get('o', 1)
    gi = inv2(p['gt'])
    if p['t'] == 'GRADIENT_LINEAR':
        sx, sy = app(gi, 0, .5); ex, ey = app(gi, 1, .5)
        sx, sy, ex, ey = sx * w, sy * h, ex * w, ey * h
        dx, dy = ex - sx, ey - sy
        ang = math.degrees(math.atan2(dx, -dy))
        ux, uy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        L = abs(w * ux) + abs(h * uy) or 1
        cx, cy = w / 2, h / 2
        ts = ((sx - cx) * ux + (sy - cy) * uy) / L + .5
        te = ((ex - cx) * ux + (ey - cy) * uy) / L + .5
        parts = [f'{rgba(s[1:4], s[4] * op)} {round((ts + s[0] * (te - ts)) * 100, 2):g}%' for s in stops]
        return f'linear-gradient({round(ang, 2):g}deg,{",".join(parts)})'
    cx, cy = app(gi, .5, .5); x1, y1 = app(gi, 1, .5); x2, y2 = app(gi, .5, 1)
    rx = math.hypot((x1 - cx) * w, (y1 - cy) * h); ry = math.hypot((x2 - cx) * w, (y2 - cy) * h)
    parts = [f'{rgba(s[1:4], s[4] * op)} {round(s[0] * 100, 2):g}%' for s in stops]
    return f'radial-gradient(ellipse {px(rx)} {px(ry)} at {px(cx * w)} {px(cy * h)},{",".join(parts)})'


class Page:
    def __init__(self, fname):
        self.fname = fname
        self.links = dict(LINKS, **PAGE_LINKS.get(fname, {}))
        self.images = {}   # hash -> needed css width
        self.over_header = False
        self.in_link = False
        self.input_box = None   # box currently rendered as a form field
        self.bg = '#fff'        # nearest opaque solid background (for outside text strokes)
        self.page_bg = '#fff'

    # ---------- helpers
    def pos(self, n, dy=0):
        (a, c, e), (b, d, f) = n['m']
        s = []
        if abs(a - 1) < 1e-3 and abs(d - 1) < 1e-3 and abs(b) < 1e-3 and abs(c) < 1e-3:
            s.append(f'left:{px(e)};top:{px(f + dy)}')
        else:
            s.append(f'left:0;top:0;transform-origin:0 0;transform:matrix({a:g},{b:g},{c:g},{d:g},{e:g},{f + dy:g})')
        s.append(f'width:{px(n["w"])};height:{px(n["h"])}')
        if n.get('op', 1) < 1:
            s.append(f'opacity:{n["op"]:g}')
        return s

    def radius(self, n):
        if n.get('ell'):
            return 'border-radius:50%'
        cr = n.get('cr')
        if not cr:
            return ''
        if isinstance(cr, list):
            return 'border-radius:' + ' '.join(px(v) for v in cr)
        return f'border-radius:{px(cr)}'

    def text_of(self, n):
        if n['k'] == 'text':
            return ''.join(s['c'] for s in n['seg'])
        return ''.join(self.text_of(k) for k in n.get('kids', []) if k['k'] in ('text', 'box', 'grp'))

    def note_img(self, p, w, h):
        it = p.get('it') or [[1, 0, 0], [0, 1, 0]]
        need = w / it[0][0] if p.get('sm') == 'CROP' and it[0][0] else w
        if p.get('sm') in ('FILL', 'FIT'):
            need = max(w, h) * 1.0
        self.images[p['h']] = max(self.images.get(p['h'], 0), need)

    def img_html(self, p, w, h, radius):
        src = IMG + p['h'][:12] + '.webp'
        self.note_img(p, w, h)
        op = f';opacity:{p["o"]:g}' if p.get('o', 1) < 1 else ''
        sm = p.get('sm')
        if sm == 'CROP':
            it = p.get('it') or [[1, 0, 0], [0, 1, 0]]
            (A, B, C), (D, E, F) = inv2(it)
            mat = f'matrix({A:.5g},{D * h / w:.5g},{B * w / h:.5g},{E:.5g},{C * w:.5g},{F * h:.5g})'
            return (f'<div class="gfi"{"" if not radius else f" style=\"{radius}\""}><img src="{src}" alt="" loading="lazy" '
                    f'style="left:0;top:0;width:{px(w)};height:{px(h)};transform-origin:0 0;transform:{mat}{op}"></div>')
        fit = 'contain' if sm == 'FIT' else 'cover'
        if sm == 'TILE':
            return f'<div class="gfi" style="background:url({src}) repeat;background-size:auto{op}{";" + radius if radius else ""}"></div>'
        return f'<img class="gfi" src="{src}" alt="" loading="lazy" style="object-fit:{fit}{op}{";" + radius if radius else ""}">'

    # ---------- nodes
    def node(self, n, dy=0):
        k = n['k']
        if k == 'grp':
            return ''.join(self.node(c, dy) for c in n['kids'])
        if k == 'svg':
            st = f'left:{px(n["x"])};top:{px(n["y"] + dy)}'
            if n.get('op', 1) < 1:
                st += f';opacity:{n["op"]:g}'
            dn = f' data-n="{html.escape(n.get("n", ""))}"' if n.get('n') else ''
            svg = n['svg'].replace('<svg ', f'<svg class="gfv" style="{st}" aria-hidden="true"{dn} ', 1)
            return svg
        if k == 'text':
            return self.text(n, dy)
        if k in ('HDR', 'FTR'):
            return ''
        return self.box(n, dy)

    def box(self, n, dy):
        st = self.pos(n, dy)
        rad = self.radius(n)
        if rad:
            st.append(rad)
        fills = n.get('f') if isinstance(n.get('f'), list) else []
        bgs, imgs = [], []
        for p in fills:
            if p['t'] == 'SOLID':
                bgs.append(rgba(p['c'], p.get('o', 1)))
            elif p['t'].startswith('GRADIENT'):
                bgs.append(gradient_css(p, n['w'], n['h']))
            elif p['t'] == 'IMAGE':
                imgs.append(p)
        if bgs:
            # CSS layers: first = top; Figma: last = top. A solid colour must be the bottom layer.
            layers = []
            for b in reversed(bgs):
                layers.append(b if 'gradient' in b else f'linear-gradient({b},{b})')
            st.append('background:' + ','.join(layers))
        shadows, filters = [], []
        for e in n.get('ef', []):
            off = e.get('off', [0, 0]); c = rgba(e['c'][:3], e['c'][3]) if e.get('c') else 'rgba(0,0,0,.25)'
            if e['t'] == 'DROP_SHADOW':
                # Figma ignores spread on frames that do not clip their content
                sp = e.get('sp', 0) if (n.get('clip') or n.get('ty') != 'FRAME') else 0
                if bgs or n.get('s'):
                    shadows.append(f'{px(off[0])} {px(off[1])} {px(e["r"])} {px(sp)} {c}')
                else:
                    filters.append(f'drop-shadow({px(off[0])} {px(off[1])} {px(e["r"] / 2)} {c})')
            elif e['t'] == 'INNER_SHADOW':
                shadows.append(f'inset {px(off[0])} {px(off[1])} {px(e["r"])} {px(e.get("sp", 0))} {c}')
            elif e['t'] == 'LAYER_BLUR':
                filters.append(f'blur({px(e["r"] / 2)})')
            elif e['t'] == 'BACKGROUND_BLUR':
                st.append(f'backdrop-filter:blur({px(e["r"] / 2)})')
        inner_sh = [s for s in shadows if s.startswith('inset')]
        outer_sh = [s for s in shadows if not s.startswith('inset')]
        if outer_sh:
            st.append('box-shadow:' + ','.join(outer_sh))
        if filters:
            st.append('filter:' + ' '.join(filters))
        if n.get('clip') or imgs:
            st.append('overflow:hidden')
        tag, attr = 'div', ''
        label = self.text_of(n).strip()
        linked = not self.in_link and label in self.links and n['w'] <= 420 and n['h'] <= 120
        if linked:
            tag, attr = 'a', f' href="{self.links[label]}"'
            self.in_link = True
        name = n.get('n', '')
        sel = SELECT_OPTIONS.get(label)
        field = (not sel and not linked and n.get('s') and n['h'] < 100 and
                 (name in ('input', 'inp') or (label.startswith('🔍') and n['w'] > 200)))
        if not linked:
            attr += f' data-n="{html.escape(name)}"'
            if label and len(label) <= 60:
                attr += f' data-l="{html.escape(label)}"'
        if field:
            self.input_box = n
        inner = ''.join(self.img_html(p, n['w'], n['h'], rad) for p in imgs)
        outer_bg = self.bg
        if fills and fills[-1]['t'] == 'SOLID' and fills[-1].get('o', 1) == 1 and not imgs:
            self.bg = rgba(fills[-1]['c'])
        kids = n.get('kids', [])
        if name == 'คูปอง':
            # notch circles sit centred on the tear line (x = 0)
            kids = [dict(c, m=[[c['m'][0][0], c['m'][0][1], -c['w'] / 2], c['m'][1]])
                    if c.get('n') == 'span' and c['w'] == c['h'] and c['m'][0][2] < 0 else c for c in kids]
        inner += ''.join(self.node(c) for c in kids)
        self.bg = outer_bg
        self.input_box = None
        if linked:
            self.in_link = False
        if sel:
            inner += ('<select class="gsel" aria-label="' + html.escape(sel[0]) + '">' +
                      ''.join(f'<option>{html.escape(o)}</option>' for o in sel) + '</select>')
        if inner_sh:
            inner += f'<i class="gfo" style="box-shadow:{",".join(inner_sh)}{";" + rad if rad else ""}"></i>'
        if n.get('s'):
            inner += self.stroke(n, rad)
        return f'<{tag} class="gfb"{attr} style="{";".join(st)}">{inner}</{tag}>'

    def stroke(self, n, rad):
        p = n['s'][0]
        if p['t'] != 'SOLID':
            return ''
        col = rgba(p['c'], p.get('o', 1))
        sw = n.get('sw', 1)
        if n.get('dash'):
            return self.dashed(n, col, sw)
        style = 'solid'
        if isinstance(sw, list):
            t, r, b, l = sw
            bw = f'border-width:{px(t)} {px(r)} {px(b)} {px(l)}'
            mx = max(sw)
        else:
            bw = f'border-width:{px(sw)}'
            mx = sw
        ins = {'INSIDE': 0, 'CENTER': -mx / 2, 'OUTSIDE': -mx}.get(n.get('sa'), 0)
        r = ''
        if rad and 'cr' in n and not isinstance(n['cr'], list) and ins:
            r = f';border-radius:{px(n["cr"] - ins)}'
        elif rad:
            r = ';' + rad
        return f'<i class="gfo" style="inset:{px(ins)};border:0 {style} {col};{bw}{r}"></i>'

    def dashed(self, n, col, sw):
        """CSS dashed borders use their own dash length: draw Figma's dash pattern with SVG."""
        w, h = n['w'], n['h']
        da = ' '.join(f'{v:g}' for v in n['dash'])
        k = {'INSIDE': 0.5, 'CENTER': 0, 'OUTSIDE': -0.5}.get(n.get('sa'), 0.5)
        if isinstance(sw, list) and n.get('n') == 'คูปอง' and sw[:3] == [0, 0, 0] and sw[3]:
            # coupon tear line: centred on the seam between the two halves (through the middle of the
            # notches), in the page colour so it reads as a perforation
            return (f'<svg class="gfo" width="{w:g}" height="{h:g}" style="overflow:visible" aria-hidden="true">'
                    f'<line x1="0" y1="0" x2="0" y2="{h:g}" stroke="{self.page_bg}" stroke-width="{sw[3]:g}" '
                    f'stroke-dasharray="{da}"/></svg>')
        if isinstance(sw, list):
            t, r, b, l = sw
            segs = []
            if t: segs.append((0, t * k, w, t * k, t))
            if r: segs.append((w - r * k, 0, w - r * k, h, r))
            if b: segs.append((0, h - b * k, w, h - b * k, b))
            if l: segs.append((l * k, 0, l * k, h, l))
            shapes = ''.join(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke-width="{v:g}"/>'
                             for x1, y1, x2, y2, v in segs)
        else:
            o = sw * k
            cr = n.get('cr') if isinstance(n.get('cr'), (int, float)) else 0
            shapes = (f'<rect x="{o:g}" y="{o:g}" width="{w - 2 * o:g}" height="{h - 2 * o:g}" '
                      f'rx="{max(0, cr - o):g}" stroke-width="{sw:g}"/>')
        return (f'<svg class="gfo" width="{w:g}" height="{h:g}" style="overflow:visible" fill="none" stroke="{col}" '
                f'stroke-dasharray="{da}" aria-hidden="true">{shapes}</svg>')

    def field(self, n, st):
        box = self.input_box
        full = ''.join(s['c'] for s in n['seg']).strip()
        x, y = n['m'][0][2], n['m'][1][2]
        st = [v for v in st if not v.startswith(('left:', 'width:', 'height:', 'justify', 'align', 'white-space'))]
        st.insert(0, f'left:{px(x)};right:{px(x)}')
        ta = box['h'] > 70
        st.insert(1, f'top:{px(y)};bottom:{px(y)}' if ta else 'top:0;bottom:0')
        icon = ''
        if full.startswith('🔍'):
            full = full[1:].strip()
            st.append('padding-left:1.55em')
            icon = (f'<div class="gft" style="left:{px(x)};top:{px(y)};width:auto;height:{px(n["h"])};'
                    f'font-size:{px(n["seg"][0]["fs"])};line-height:{px(n["h"])};pointer-events:none">🔍</div>')
        val = html.escape(full)
        attrs = f'aria-label="{val}"'
        if ('🔍 ' + full) in INPUT_VALUES or full in INPUT_VALUES:
            attrs += f' value="{val}"'
        else:
            attrs += f' placeholder="{val}"'
            st = [('--ph:' + v[6:]) if v.startswith('color:') else v for v in st]
        if full.startswith('08x'):
            attrs += ' type="tel" inputmode="tel" maxlength="12"'
        elif re.fullmatch(r'x{5,6}', full):
            attrs += f' inputmode="numeric" maxlength="{len(full)}"'
        elif icon:
            attrs += ' type="search" enterkeyhint="search"'
        if ta:
            return f'<textarea class="gin" {attrs.replace(" value=", " data-v=")} style="{";".join(st)}"></textarea>'
        return icon + f'<input class="gin" {attrs} style="{";".join(st)}">'

    def text(self, n, dy):
        st = self.pos(n, dy)
        segs = n['seg']
        ar = n.get('ar')
        ah = n.get('ah', 'LEFT'); av = n.get('av', 'TOP')
        st.append('justify-content:' + {'TOP': 'flex-start', 'CENTER': 'center', 'BOTTOM': 'flex-end'}[av])
        st.append('align-items:' + ({'LEFT': 'flex-start', 'CENTER': 'center', 'RIGHT': 'flex-end'}.get(ah, 'stretch')
                                    if ar == 'WIDTH_AND_HEIGHT' else 'stretch'))
        st.append('text-align:' + {'LEFT': 'left', 'CENTER': 'center', 'RIGHT': 'right', 'JUSTIFIED': 'justify'}[ah])
        if ar == 'WIDTH_AND_HEIGHT':
            st.append('white-space:pre')
        b = segs[0]

        def seg_style(s, base=None):
            out = []
            def diff(key):
                return base is None or s.get(key) != base.get(key)
            if diff('fs'): out.append(f'font-size:{px(s["fs"])}')
            if diff('wt'): out.append(f'font-weight:{s["wt"]}')
            if diff('f'):
                f = [p for p in s['f'] if p['t'] == 'SOLID']
                out.append('color:' + (rgba(f[-1]['c'], f[-1].get('o', 1)) if f else 'transparent'))
            if diff('lh'):
                lh = s['lh']
                out.append('line-height:' + ('normal' if lh is None else (lh if isinstance(lh, str) else px(lh))))
            if diff('ls') and (s.get('ls') or base is not None): out.append(f'letter-spacing:{px(s.get("ls") or 0)}')
            if diff('td') and s.get('td'): out.append('text-decoration:' + s['td'].lower().replace('strikethrough', 'line-through') + ';text-underline-offset:3px')
            if diff('tc') and s.get('tc'): out.append('text-transform:' + {'UPPER': 'uppercase', 'LOWER': 'lowercase', 'TITLE': 'capitalize'}.get(s['tc'], 'none'))
            if diff('fam') and s.get('fam') and s['fam'] != 'Noto Sans Thai': out.append(f"font-family:'{s['fam']}','Noto Sans Thai',sans-serif")
            return out
        st += seg_style(b)
        if n.get('s') and n['s'][0]['t'] == 'SOLID':
            sw = n.get('sw', 1)
            if n.get('sa') == 'OUTSIDE' and 'color:transparent' in st:
                # outline-only text with an outside stroke: draw it twice as wide under a fill of the
                # backdrop colour, so only the outer half shows (as in Figma)
                st[st.index('color:transparent')] = 'color:' + self.bg
                st.append('paint-order:stroke fill')
                sw *= 2
            st.append(f'-webkit-text-stroke:{px(sw)} {rgba(n["s"][0]["c"], n["s"][0].get("o", 1))}')
        if n.get('ml'):
            st.append(f'-webkit-line-clamp:{n["ml"]}')
        full = ''.join(s['c'] for s in segs).replace('\u2028', '\n')
        # Mixed line heights: Figma sizes each line by its own characters, so drop the paragraph strut
        # (font-size/line-height 0 on <p>) and give every run its full style
        # trailing runs that are only blank space draw nothing: let them share the previous line height
        while len(segs) > 1 and not segs[-1]['c'].strip() and segs[-1].get('lh') != segs[-2].get('lh'):
            segs = segs[:-1] + [dict(segs[-1], lh=segs[-2].get('lh'), fs=segs[-2]['fs'])]
        mixed = len({s.get('lh') for s in segs}) > 1 or (
            segs[0]['c'].endswith('\n') and any(s['fs'] != segs[0]['fs'] for s in segs[1:]))
        prev_lh = None
        parts = []
        for s in segs:
            txt = html.escape(s['c'].replace('\u2028', '\n'))
            if ar != 'WIDTH_AND_HEIGHT':
                # Figma wraps Thai only at spaces: keep each space-separated Thai chunk together
                txt = THAI_CHUNK.sub(lambda m: f'<span class="nw">{m.group(0)}</span>', txt)
            if mixed and parts and s.get('lh') != prev_lh:
                # Figma spaces each line by the line height of the run that follows the break: carry the
                # previous run's closing newline over, or put a zero-width space (it hangs at the line end)
                if parts[-1].endswith('\n</span>'):
                    parts[-1] = parts[-1][:-8] + '</span>'
                    txt = '\n' + txt
                else:
                    txt = '\u200b' + txt
            prev_lh = s.get('lh')
            ss = seg_style(s, None if mixed else b)
            if mixed and parts and segs[0]['c'].endswith('\n') and s['fs'] != segs[0]['fs']:
                # Figma sets a smaller font a little lower in its line than the browser does
                ss.append(f'position:relative;top:{px(round(0.28 * (segs[0]["fs"] - s["fs"]), 1))}')
            parts.append(f'<span style="{";".join(ss)}">{txt}</span>' if ss else txt)
        inner = ''.join(parts)
        label = full.strip()
        if self.input_box is not None:
            return self.field(n, st)
        tag, attr = 'div', ''
        if not self.in_link and label in self.links and (segs[0].get('td') or n['w'] < 300):
            tag, attr = 'a', f' href="{self.links[label]}"'
        pst = ' style="font-size:0;line-height:0"' if mixed else ''
        return f'<{tag} class="gft"{attr} style="{";".join(st)}"><p{pst}>{inner}</p></{tag}>'

    def wave_bands(self, sec, dy):
        """A full-width wave drawn at the bottom of a section is only 1280px wide: on wider screens
        carry its colour out to both edges from the height where the wave meets the frame edge."""
        out, sy, sh = [], sec['m'][1][2], sec['h']
        def walk(n, oy):
            if n.get('k') == 'svg':
                m = re.search(r'<path d="M0 ([\d.]+)', n['svg'])
                col = re.search(r'<path [^>]*fill="([^"]+)"', n['svg'])
                vb = re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"', n['svg'])
                if n['w'] >= 1270 and m and col and vb and oy + n['y'] + n['h'] >= sy + sh - 2:
                    bot = max(sy + sh, oy + n['y'] + n['h'])
                    mid = re.search(r'[ C]640 ([\d.]+)C', n['svg'])
                    if mid and abs(float(mid.group(1)) - float(m.group(1))) < 0.01:
                        # the wave repeats every 640px: tile it across the whole screen, lined up with the frame
                        uri = 'data:image/svg+xml,' + urllib.parse.quote(n['svg'].replace('<svg ', '<svg preserveAspectRatio="none" ', 1), safe='')
                        y0 = math.floor(oy + n['y'] + dy)
                        out.append(f'<div class="fband" style="top:{px(y0)};height:{px(math.ceil(bot + dy) - y0 + 1)};'
                                   f'background:url(&quot;{uri}&quot;) calc(50% + {px(n["x"] + sec["m"][0][2])}) '
                                   f'{px(round(oy + n["y"] + dy - y0, 1))}/{px(n["w"])} {px(n["h"])} repeat-x,'
                                   f'linear-gradient({col.group(1)},{col.group(1)}) 0 {px(round(oy + n["y"] + n["h"] + dy - y0 - 1, 1))}/100% 100% no-repeat"></div>')
                        return
                    top = oy + n['y'] + float(m.group(1)) * n['h'] / float(vb.group(1))
                    out.append(f'<div class="fband" style="top:{px(math.floor(top + dy))};height:{px(math.ceil(bot + dy) - math.floor(top + dy) + 1)};'
                               f'background:{col.group(1)}"></div>')
                return
            base = oy + (n['m'][1][2] if n.get('k') == 'box' else 0)
            for c in n.get('kids') or []:
                walk(c, base)
        for c in sec.get('kids') or []:
            walk(c, sy)
        return out

    # ---------- page
    def build(self, fid, title_th, title_en):
        d = json.loads((FIG / (fid.replace(':', '-') + '.json')).read_text())
        root = d['root']
        kids = root['kids']
        hdr = next((k for k in kids if k['k'] == 'HDR'), None)
        ftr = next((k for k in kids if k['k'] == 'FTR'), None)
        over = next((k for k in kids if k.get('n') == 'Header' and k['k'] == 'box'), None)
        top = HDR_H if hdr else 0
        bottom = ftr['m'][1][2] if ftr else root['h']
        H = bottom - top
        dy = -top
        bands, body = [], []
        rf0 = root.get('f') if isinstance(root.get('f'), list) else []
        if rf0 and rf0[-1]['t'] == 'SOLID':
            self.bg = rgba(rf0[-1]['c'])
        self.page_bg = self.bg
        for k in kids:
            if k is over or k['k'] in ('HDR', 'FTR'):
                continue
            body.append(self.node(k, dy))
            if k['k'] == 'box' and k['m'][0][2] <= 0 and k['m'][0][2] + k['w'] >= 1280 and isinstance(k.get('f'), list) and k['f']:
                p = k['f'][-1]
                col = rgba(p['c'], p.get('o', 1)) if p['t'] == 'SOLID' else (rgba(p['st'][-1][1:4], p['st'][-1][4]) if 'st' in p else None)
                if p['t'].startswith('GRADIENT'):
                    # use the section's own gradient (anchored to the centred 1280 frame) so the band
                    # outside the frame continues it without a seam
                    g = gradient_css(p, k['w'], k['h'])
                    m = re.search(r' at ([-\d.]+)px ', g)
                    if p['t'] == 'GRADIENT_RADIAL' and m:
                        col = g.replace(m.group(0), f' at calc(50% + {px(round(float(m.group(1)) + k["m"][0][2] - 640, 2))}) ')
                    elif p['t'] == 'GRADIENT_LINEAR' and re.match(r'linear-gradient\((180|0)deg', g):
                        col = g
                if col:
                    bands.append(f'<div class="fband" style="top:{px(k["m"][1][2] + dy)};height:{px(k["h"])};background:{col}"></div>')
                bands += self.wave_bands(k, dy)
        rootbg = ''
        rf = root.get('f') if isinstance(root.get('f'), list) else []
        if rf and rf[-1]['t'] == 'SOLID':
            rootbg = 'background:' + rgba(rf[-1]['c'], rf[-1].get('o', 1)) + ';'
        current = self.fname if self.fname != 'index.html' else ''
        out = head(title_th, title_en, '')
        out = out.replace('wght@400;600;700;800', 'wght@400;500;600;700;800')
        out = out.replace('<link rel="stylesheet" href="assets/site.css">',
                          '<link rel="stylesheet" href="assets/site.css">\n<link rel="stylesheet" href="assets/figma.css">')
        out += header(over=bool(over), current=current)
        out += (f'<main class="fpg" data-w="1280" style="height:{px(H)};{rootbg}">\n' + ''.join(bands) +
                f'\n<div class="fst">\n' + '\n'.join(body) + '\n</div></main>\n')
        out += footer() + tail('<script src="assets/figma-ui.js"></script>')
        return out


def make_images(raw_dir, needs):
    from PIL import Image
    dst = ROOT / IMG
    dst.mkdir(parents=True, exist_ok=True)
    for h, cssw in sorted(needs.items()):
        src = pathlib.Path(raw_dir) / h
        im = Image.open(src)
        im.load()
        target = min(im.width, max(64, int(math.ceil(cssw * 2))))
        if target < im.width:
            im = im.resize((target, max(1, round(im.height * target / im.width))), Image.LANCZOS)
        if im.mode not in ('RGB', 'RGBA'):
            im = im.convert('RGBA')
        im.save(dst / (h[:12] + '.webp'), 'WEBP', quality=82, method=6)


def main():
    raw = sys.argv[sys.argv.index('--raw') + 1] if '--raw' in sys.argv else None
    needs = {}
    for fname, (fid, th, en) in PAGES.items():
        pg = Page(fname)
        (ROOT / fname).write_text(pg.build(fid, th, en), encoding='utf-8')
        for h, w in pg.images.items():
            needs[h] = max(needs.get(h, 0), w)
        print('wrote', fname)
    if raw:
        make_images(raw, needs)
        print('images', len(needs))
    missing = [h for h in needs if not (ROOT / IMG / (h[:12] + '.webp')).exists()]
    if missing:
        print('MISSING images:', missing)


if __name__ == '__main__':
    main()
