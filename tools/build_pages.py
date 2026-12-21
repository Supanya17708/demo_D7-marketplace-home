#!/usr/bin/env python3
"""Builds index.html (หน้าแรก แบบ E) and about.html (S01 เกี่ยวกับเรา) from the Figma
handoff file "หน้าร้าน (Storefront)". Shared header/footer live here so both pages stay in sync.
Run from the repo root:  python3 tools/build_pages.py
Every visible text has a Thai default and an English version in data-en (switched by assets/site.js).
"""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
I = 'assets/img/'

def t(th, en, tag='span', cls='', attrs=''):
    """Bilingual element: Thai shown by default, English in data-en."""
    c = f' class="{cls}"' if cls else ''
    a = f' {attrs}' if attrs else ''
    return f'<{tag}{c}{a} data-en="{html.escape(en, quote=True)}">{th}</{tag}>'

def head(title_th, title_en, page_css):
    return f'''<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-en-title="{title_en}">{title_th}</title>
<link rel="icon" href="{I}logo-gold.webp">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
<style>
{page_css}
</style>
</head>
<body>
<div class="demo" role="note">{t("<b>เว็บไซต์ตัวอย่าง (Demo)</b> · ข้อความ ราคา และภาพในหน้านี้เป็นตัวอย่าง ยังสั่งซื้อจริงไม่ได้", "<b>Demo website</b> · Text, prices and images on this page are samples. Orders cannot be placed yet.")}</div>
'''

NAV = [('about.html', 'เกี่ยวกับเรา', 'About us'), ('products.html', 'สินค้า', 'Products'),
       ('news.html', 'ข่าวสารกิจกรรม', 'News & events'), ('promotions.html', 'โปรโมชั่น', 'Promotions'),
       ('contact.html', 'ติดต่อเรา', 'Contact us')]

def header(over=False, current=''):
    links = ''.join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""} data-en="{en}">{th}</a>' for h, th, en in NAV)
    return f'''<header class="hdr{' over' if over else ''}"><div class="wrap">
<nav aria-label="เมนูหลัก" data-en-label="Main menu">{links}</nav>
<a class="logo" href="index.html" aria-label="D7 หน้าแรก" data-en-label="D7 home"><img src="{I}logo-gold.webp" alt="D7"></a>
<div class="tools">
<div class="lang" role="group" aria-label="ภาษา" data-en-label="Language"><button type="button" data-lang="th" aria-pressed="true">TH</button><button type="button" data-lang="en" aria-pressed="false">EN</button></div>
<a class="ib" href="login.html" aria-label="เข้าสู่ระบบ" data-en-label="Sign in"><img src="{I}icons/user.svg" alt=""></a>
<a class="ib" href="cart.html" aria-label="ตะกร้า 2 ชิ้น" data-en-label="Cart, 2 items"><img src="{I}icons/cart.svg" alt=""><span class="n">2</span></a>
</div></div></header>
'''

FOOT_LINKS = [('about.html', 'เกี่ยวกับเรา', 'About us'), ('products.html', 'สินค้า', 'Products'),
              ('news.html', 'ข่าวสารกิจกรรม', 'News & events'), ('promotions.html', 'โปรโมชั่น', 'Promotions'),
              ('tracking.html', 'ติดตามพัสดุ', 'Track parcel'), ('contact.html', 'ติดต่อเรา', 'Contact us')]

# Official D7 Thailand channels (from the client, 2026-12-21)
SOCIAL = {
    'facebook': 'https://www.facebook.com/share/1AMg75SuM9/?mibextid=wwXIfr',
    'x': 'https://x.com/D7Thailand',
    'instagram': 'https://www.instagram.com/d7official_th/',
    'tiktok': 'https://www.tiktok.com/@d7thailand?_r=1&_t=ZS-9CLrCIWH55o',
    'shopee': 'https://th.shp.ee/ohgreixy',
    'lazada': 'https://s.lazada.co.th/s.09czgM',
    'line': 'https://line.me/R/ti/p/@087hazas?ts=07091256&oat_content=url#~',
}

def footer():
    links = ''.join(f'<a href="{h}" data-en="{en}">{th}</a>' for h, th, en in FOOT_LINKS)
    def icons(items):
        return ''.join(f'<a class="fi" href="{html.escape(SOCIAL[f])}" target="_blank" rel="noopener" aria-label="{n}" title="{n}"><img src="{I}icons/f-{f}.webp" alt="" style="width:{w}px;height:{w}px"></a>'
                       for f, n, w in items)
    shops = icons([('shopee', 'Shopee', 35), ('lazada', 'Lazada', 33)])
    social = icons([('facebook', 'Facebook', 28), ('x', 'X', 24), ('instagram', 'Instagram', 28),
                    ('tiktok', 'TikTok', 28), ('line', 'LINE', 33)])
    return f'''<footer class="ftr" data-w="1280" data-min="901"><div class="wrap">
<a class="flogo" href="index.html" aria-label="D7"><img src="{I}logo-gold.webp" alt="D7"></a>
<div class="links">{links}</div>
<div class="mid">{t('ร้านออนไลน์ / ติดตามเรา', 'Online stores / Follow us', 'h4')}
{t('ร้านค้าออนไลน์', 'Online stores', 'small')}<div class="fis">{shops}</div>
{t('ช่องทางการติดตาม <b>D7 Thailand</b>', 'Follow <b>D7 Thailand</b>', 'small', 'follow')}<div class="fis">{social}</div></div>
<div class="app">{t('แอป D7', 'D7 app', 'h4')}<a href="#">App Store · Google Play</a>{t('นโยบายความเป็นส่วนตัว (PDPA)', 'Privacy policy (PDPA)', 'a', attrs='href="#"')}{t('เงื่อนไขการใช้งาน', 'Terms of use', 'a', attrs='href="#"')}</div>
</div></footer>
'''

def tail(extra_js=''):
    return f'''<script src="assets/site.js"></script>
{extra_js}
</body>
</html>
'''

# ---------------------------------------------------------------- index.html
HOME_CSS = r'''
/* hero 1280x816 */
.hero{position:relative;background:radial-gradient(circle 1077px at calc(50% + 319px) 325px,#00A434 0,#00812F 27.5%,#005E2A 55%);overflow:hidden}
.stage{position:relative;width:1280px;margin:0 auto}
.hero .stage{height:816px}
.ab{position:absolute;display:block}
.hero-art{position:absolute;inset:0}
.art-in{position:absolute;left:0;top:0;width:1280px;height:816px}
.rot{position:absolute;display:flex;align-items:center;justify-content:center}
.rot img{flex:none;display:block}
.sh{filter:drop-shadow(0 4px 4px rgba(0,0,0,.25))}
.man1{left:472px;top:147px;width:461px;height:692px;overflow:hidden}
.man1 img{position:absolute;height:100.1%;width:100%;left:-11.12%;top:.05%;max-width:none}
.man2{left:630px;top:142px;width:450px;height:674px;object-fit:cover}
.play{position:absolute;left:378px;top:575px;width:150px;height:150px;display:block;text-decoration:none;transition:transform .3s}
.play:hover{transform:scale(1.06)}
.play .btn-i{position:absolute;left:33.5px;top:34px;width:83px;height:82px;transform:rotate(-25.19deg)}
.play svg{position:absolute;inset:0}
.hero-copy{position:absolute;left:64px;top:214px;width:560px;color:#fff;z-index:2}
.eyebrow{font-size:14px;font-weight:700;color:var(--lime);letter-spacing:1.7px;white-space:pre;margin:0;line-height:21px}
.hero h1{margin:39px 0 0;font-weight:800;line-height:67.2px;width:520px}
.hero h1 .l1{font-size:96px;display:block}.hero h1 .l2{font-size:68px;display:block}
.hero .lead{margin:25px 0 0;width:448px;font-size:22px;font-weight:600;line-height:35.2px;color:var(--cream)}
.hl{color:var(--lime)}.hg{color:var(--gold)}
.hero .cta{display:flex;align-items:center;gap:12px;margin-top:29px}
.hero .cta .btn{height:48px;padding:0 26px}
.hero .cta .ulink{color:#fff}
.sl{display:flex;align-items:center;gap:10px;margin-top:44px}
.sl button{width:48px;height:48px;border-radius:14px;border:1px solid rgba(255,255,255,.5);background:transparent;color:#fff;font-size:20px;cursor:pointer}
.sl button+button{background:#fff;color:var(--green)}
.sl span{margin-left:8px;color:var(--lime);font-size:14px}
.wave{position:absolute;left:0;top:773px;width:1280px;height:60px;display:block}
.hero:after{content:"";position:absolute;left:0;right:0;top:803px;bottom:0;background:var(--cream)}

/* chips */
.chips{background:var(--cream);height:73px;display:flex;justify-content:center;align-items:center;gap:10px;position:relative;z-index:1}
.chips span{height:37px;border-radius:18.5px;padding:0 18px;display:flex;align-items:center;font-size:14px;font-weight:700;white-space:nowrap}

/* products */
.prod{height:681px}
.prod .in{width:1200px;margin:0 auto;padding:0 24px;position:relative;height:100%}
.outline{position:absolute;left:24px;top:61px;margin:0;font-size:88px;line-height:88px;font-weight:800;letter-spacing:12.3px;color:transparent;-webkit-text-stroke:2.4px #AF8247}
.prod h2{position:absolute;left:24px;top:159px;margin:0;font-size:28px;font-weight:700;color:var(--brown)}
.filters{position:absolute;right:24px;top:149px;display:flex;gap:8px}
.filters button{height:44px;padding:0 20px;border-radius:22px;border:1px solid var(--line);background:#fff;font:400 13.3px 'Noto Sans Thai',sans-serif;color:#000;cursor:pointer}
.filters button[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff;font-weight:700;font-size:14px;padding:0 26px}
.cards{position:absolute;left:24px;top:333px;display:flex;gap:20px}
.card{position:relative;width:273px;height:294px;border-radius:28px;text-decoration:none;color:inherit;transition:transform .35s cubic-bezier(.2,.8,.2,1)}
.card:hover{transform:translateY(-8px)}
.card .can{position:absolute;filter:drop-shadow(0 4px 4px rgba(0,0,0,.25));transition:transform .35s}
.card:hover .can{transform:translateY(-10px) scale(1.03)}
.card .nm{position:absolute;left:0;right:0;top:147px;text-align:center;font-size:22px;font-weight:800;color:#005E2B;white-space:nowrap}
.card .sub{position:absolute;left:0;right:0;top:189px;text-align:center;font-size:14px;color:var(--mut);white-space:pre}
.card .sub b{font-weight:700}
.card .buy{position:absolute;left:0;right:0;top:226px;display:flex;justify-content:center;align-items:center;gap:12.6px}
.card .pr{font-size:22px;font-weight:700;color:var(--ink)}
.card .add{height:44px;padding:0 19px;border-radius:22px;background:var(--green);color:#fff;font-size:15px;font-weight:700;display:flex;align-items:center}
.card:hover .add{background:var(--green2)}
.card .bad{position:absolute;right:16px;top:16px;min-width:48px;padding:0 9px;height:26px;border-radius:13px;background:var(--green);color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.empty{position:absolute;left:24px;top:400px;color:var(--mut);font-size:18px}
:lang(en) .hero h1 .l1{font-size:80px}:lang(en) .hero h1 .l2{font-size:56px;margin-top:6px}
:lang(en) .hero .lead{font-size:19px;line-height:30px;width:400px}
:lang(en) .card .nm{font-size:18px}
:lang(en) .prem .tag{font-size:32px}

/* premium 1280x624 */
.prem{background:var(--cream2)}
.prem .stage{height:624px}
.prem .num{font-weight:800;text-align:center;white-space:nowrap;line-height:1.2}
.prem .num b{font-size:64px;font-weight:800}.prem .num i{font-style:normal;font-size:40px}
.prem .cap{font-size:18px;font-weight:700;color:var(--brown);text-align:center;white-space:nowrap}
.prem .big{font-size:70px;font-weight:800;letter-spacing:4.2px;color:var(--green);line-height:67px;text-align:center;width:577px}
.prem .tag{font-size:36px;font-weight:700;color:var(--brown);line-height:48px;text-align:center;width:506px;margin:0}
.prem .btn{height:56px;padding:0 26px;border-radius:32px;font-size:24px}
.prem .pill{height:33px;border-radius:16.5px;background:#fff;padding:0 14px;display:flex;align-items:center;font-size:14px;white-space:nowrap}

/* product lines */
.lines{background:linear-gradient(#EAF4EE,#fff);height:605px;text-align:center}
.lines h2{margin:0;padding-top:53px;font-size:48px;font-weight:700;color:var(--brown);line-height:73px}
.lines .sub{margin:0;font-size:28px;font-weight:700;color:var(--brown2);line-height:42px}
.lrow{display:flex;width:1215px;margin:-8px auto 0;padding-left:0;justify-content:flex-start}
.lcol{position:relative;flex:none;width:243px;height:296px;text-decoration:none;color:var(--ink)}
.lcol .el{position:absolute;left:22.5px;top:200px;width:198px;height:32px;border-radius:50%}
.lcol img{position:absolute;filter:drop-shadow(0 4px 4px rgba(0,0,0,.25));transition:transform .35s}
.lcol:hover img{transform:translateY(-8px)}
.lcol span{position:absolute;left:0;right:0;top:245px;font-size:22px;font-weight:700}
.lines .btn{height:62px;padding:0 17px;font-size:24px;margin-top:42px}

/* about */
.about{height:675px;margin-top:-20px;position:relative}
.about .in{width:1280px;margin:0 auto;padding:60px 0 0 69px}
.ab-top{display:flex;gap:42px}
.ab-top>img{width:571px;height:321px;border-radius:54px;object-fit:cover;display:block}
.ab-txt{padding-top:28px;width:552px}
.ab-txt h3{margin:0;font-size:24px;font-weight:700;color:var(--green);line-height:52px}
.ab-txt h2{margin:22px 0 0;font-size:48px;font-weight:700;color:var(--brown);line-height:52px;height:63px}
.ab-txt p{margin:0;font-size:18px;line-height:30.6px;color:var(--mut)}
.ab-txt a{display:inline-block;margin-top:38px;color:var(--green);font-size:20px;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.stats{display:grid;grid-template-columns:440px 438px 1fr;margin-top:83px}
.stat{display:flex;gap:31px;align-items:flex-start}
.stat .tile{width:100px;height:100px;border-radius:20px;background:#E6F0C8;position:relative;flex:none;margin-top:18px}
.stat .tile img{position:absolute}
.stat b{display:block;font-size:64px;font-weight:800;color:var(--green);line-height:88px}
.stat span{display:block;font-size:24px;font-weight:600;color:var(--mut)}

/* news */
.news{background:var(--cream);height:594px;margin-bottom:18px}
.news .in{width:1280px;margin:0 auto;padding:72px 64px 0}
.news h2{margin:0;font-size:38px;font-weight:700;line-height:57px}
.ncols{display:grid;grid-template-columns:588px 564px;margin-top:10px}
.feat{display:flex;flex-direction:column;justify-content:flex-end;text-decoration:none;color:inherit;padding-bottom:3px}
.feat h3{margin:12px 0 0;font-size:22px;font-weight:700}
.feat img{width:564px;height:293px;border-radius:25px;object-fit:cover;display:block;margin:0 0 19px -3px;transition:transform .35s}
.feat:hover img{transform:scale(1.02)}
.ntag{display:inline-flex;align-items:center;height:24px;border-radius:12px;background:#EAF4EE;color:var(--green);font-size:12px;font-weight:700;padding:0 10px;width:max-content}
.nlist{display:flex;flex-direction:column;gap:16px}
.ncard{display:block;height:97px;border-radius:20px;background:#fff;padding:20px;text-decoration:none;color:inherit;transition:box-shadow .2s,transform .2s}
.ncard:hover{transform:translateX(4px);box-shadow:0 10px 24px -16px rgba(24,32,27,.4)}
.ncard .top{display:flex;align-items:center;gap:9px;font-size:14px;color:var(--mut);height:24px}
.ncard h3{margin:6px 0 0;font-size:18px;font-weight:700}
.nall{display:inline-block;margin-top:31px;color:var(--green);font-size:18px;font-weight:700;text-decoration:underline;text-underline-offset:3px}

/* promo */
.promo{height:543px}
.promo .in{width:1280px;margin:0 auto;padding:72px 64px 0}
.pbox{position:relative;height:365px;border-radius:28px;background:var(--green);overflow:hidden;color:#fff}
.pbox .ey{position:absolute;left:40px;top:40px;font-size:14px;font-weight:700;color:var(--lime);letter-spacing:1.7px}
.pbox h2{position:absolute;left:40px;top:70px;margin:0;font-size:40px;font-weight:700;line-height:48px}
.pbox h2 b{font-size:64px}
.cd{position:absolute;left:40px;top:185px;display:flex;gap:10px}
.cd div{width:58.1px;height:78px;border-radius:14px;background:rgba(255,255,255,.14);text-align:center}
.cd b{display:block;font-size:26px;font-weight:800;margin-top:10px;line-height:39px}
.cd small{display:block;font-size:12px;margin-top:1px}
.pbox .acts{position:absolute;left:40px;top:277px;display:flex;align-items:center;gap:12px}
.pbox .acts .btn{height:48px;padding:0 26px}
.pbox .acts .ulink{color:#fff;font-size:16px}
.pbox .ell{position:absolute;left:342px;top:218px;width:412px;height:107px;border-radius:50%;background:#E8B931}
.pbox .pack{position:absolute;left:394px;top:32px;width:312px;height:312px;filter:drop-shadow(0 4px 4px rgba(0,0,0,.25))}
.coupon{position:absolute;left:736.7px;top:0;width:415.3px;height:365px;background:var(--cream);border-left:3px dashed var(--green);color:var(--brown)}
.coupon .nt{position:absolute;left:-16px;width:30px;height:30px;border-radius:15px;background:#fff}
.coupon .k{position:absolute;left:32px;top:81px;font-size:20px;font-weight:700}
.coupon .v{position:absolute;left:32px;top:122px;font-size:52px;font-weight:800;line-height:44px;padding-top:6px}
.coupon .c{position:absolute;left:32px;top:188px;font-size:13px}
.coupon .code{position:absolute;left:32px;top:219.5px;width:258.4px;height:41px;border:1px dashed var(--brown2);border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center;font-size:16px}
.coupon button{position:absolute;left:298.4px;top:218px;width:81.9px;height:44px;border:0;border-radius:10px;background:var(--brown);color:var(--cream);font:700 13.3px 'Noto Sans Thai',sans-serif;cursor:pointer}

/* 901-1279px: sections with data-w keep the desktop composition, scaled by site.js */
/* phone */
@media (max-width:900px){
 .hdr.over{position:relative}
 .hero .stage{width:auto;height:auto;padding:16px 16px 0;display:flex;flex-direction:column}
 .hero-copy{order:-1}
 .play{display:none}
 .hero-copy{position:static;width:auto}
 .hero h1{width:auto;margin-top:18px;line-height:1.05}
 .hero h1 .l1{font-size:56px}.hero h1 .l2{font-size:40px}
 .hero .lead{width:auto;font-size:18px;line-height:1.6;margin-top:14px}
 .sl{display:none}
 .hero-art{position:relative;inset:auto;width:920px;height:716px;margin:16px -16px 0;overflow:hidden}
 .art-in{left:-380px;top:-100px}
 .wave{display:none}
 .hero:after{display:none}
 .chips{height:auto;flex-wrap:wrap;padding:14px 16px;gap:8px}
 .prod{height:auto;padding:32px 0}
 .prod .in{width:auto;padding:0 16px;height:auto}
 .outline,.prod h2,.filters,.cards,.empty{position:static}
 .outline{font-size:48px;line-height:56px;letter-spacing:5px;-webkit-text-stroke-width:1.6px}
 .prod h2{font-size:22px;margin-top:4px}
 .filters{margin-top:16px;flex-wrap:wrap}
 .cards{flex-wrap:wrap;justify-content:center;gap:110px 16px;margin-top:120px}
 .empty{margin-top:20px}
 .prem .stage{width:auto;height:auto;display:flex;flex-direction:column;align-items:center;padding:28px 16px 36px;gap:14px}
 .prem .ab{position:static!important;width:auto!important;height:auto!important;transform:none!important}
 .prem .cap{white-space:normal}
 .prem .dash{display:none!important}
 .prem .bnr{width:min(420px,100%)!important;height:auto!important}
 .prem .big{font-size:44px;line-height:1.1}.prem .tag{font-size:24px;line-height:1.4}
 .prem .grp{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}
 .prem .logo-p{width:110px!important;height:auto!important}
 .prem .stats3{display:flex!important;gap:18px;flex-wrap:wrap;justify-content:center}
 .lines{height:auto;padding-bottom:40px}
 .lines h2{font-size:34px;padding-top:36px;line-height:1.4}.lines .sub{font-size:18px;line-height:1.5;padding:0 16px}
 .lrow{width:auto;overflow-x:auto;margin-top:-30px;padding:0 8px;scrollbar-width:none}
 .about{height:auto;padding-bottom:40px;margin-top:0}
 .about .in{width:auto;padding:32px 16px 0}
 .ab-top{flex-direction:column;gap:12px}
 .ab-top>img{width:100%;height:auto;aspect-ratio:571/321;border-radius:32px}
 .ab-txt{width:auto;padding:0}
 .ab-txt h2{font-size:34px;height:auto;margin-top:4px}
 .ab-txt a{margin-top:16px}
 .ab-txt p br,.hero .lead br{display:none}
 .stats{grid-template-columns:1fr;gap:12px;margin-top:28px}
 .stat b{font-size:48px;line-height:60px}.stat span{font-size:18px}
 .stat .tile{margin-top:4px}
 .news{height:auto;padding-bottom:36px}
 .news .in{width:auto;padding:32px 16px 0}
 .news h2{font-size:28px}
 .ncols{grid-template-columns:1fr;gap:20px}
 .feat{order:2}
 .feat img{width:100%;height:auto;aspect-ratio:564/293;margin:0 0 14px;border-radius:20px}
 .ncard{height:auto}
 .promo{height:auto;padding-bottom:40px}
 .promo .in{width:auto;padding:32px 16px 0}
 .pbox{height:auto;padding:28px 20px 0}
 .pbox .ey,.pbox h2,.cd,.pbox .acts{position:static}
 .pbox h2{margin-top:8px;font-size:30px;line-height:40px}.pbox h2 b{font-size:48px}
 .cd{margin-top:14px}.pbox .acts{margin-top:16px}
 .pbox .art{position:relative;height:300px;margin:8px -20px 0}
 .pbox .ell{left:50%;margin-left:-180px;top:200px;width:360px;height:94px}
 .pbox .pack{left:50%;margin-left:-140px;top:10px;width:280px;height:280px}
 .coupon{position:relative;left:auto;width:auto;height:290px;margin:0 -20px;border-left:0;border-top:3px dashed var(--green)}
 .coupon .nt{display:none}
 .coupon .k{top:28px}.coupon .v{top:64px;font-size:44px}.coupon .c{top:124px}
 .coupon .code{top:160px;width:calc(100% - 64px)}
 .coupon button{left:32px;top:214px;width:calc(100% - 64px)}
}
'''

def can_card(cat, bg, img, can_pos, name_th, name_en, sub_th, sub_en, badge=True):
    l, tp, w, h = can_pos
    bad = t('ขายดี', 'Best seller', 'span', 'bad') if badge else ''
    return f'''<a class="card" href="product.html" data-cat="{cat}" style="background:{bg}">
<img class="can" src="{I}{img}.webp" alt="" style="left:{l}px;top:{tp}px;width:{w}px;height:{h}px" loading="lazy">{bad}
{t(name_th, name_en, 'span', 'nm')}
{t(sub_th, sub_en, 'span', 'sub')}
<span class="buy"><span class="pr">฿17</span>{t('ใส่ตะกร้า', 'Add to cart', 'span', 'add')}</span></a>'''

def build_index():
    chips = [('คั่วเข้มหอม', 'Dark roast', '#9B6B29', '#fff'), ('ไม่ใส่น้ำตาล สูตรไม่หวาน', 'No sugar added', '#603814', '#F9F3D9'),
             ('กาแฟไทย', 'Thai coffee', '#fff', '#603814'), ('มาตรฐาน อย.', 'Thai FDA approved', '#D9AD28', '#3A2410'),
             ('ฮาลาล', 'Halal', '#005E2A', '#fff'), ('ซ่าสดชื่น', 'Sparkling fresh', '#B2CD4A', '#18201B'),
             ('แคลอรีต่ำ', 'Low calorie', '#AF8247', '#fff'), ('ส่งเย็นในเขต', 'Chilled local delivery', '#00A434', '#fff')]
    chip_html = ''.join(t(th, en, 'span', attrs=f'style="background:{bg};color:{fg}"') for th, en, bg, fg in chips)

    cards = ''.join([
        can_card('coffee', '#E6F0C8', 'can-green', (45, -100, 184, 267), 'เอสเพรสโซ่ผสมวิตามินบี', 'Espresso with vitamin B',
                 '<b>กาแฟอาราบิก้าคัดสรรพิเศษ</b> · 180 ml', '<b>Selected Arabica coffee</b> · 180 ml'),
        can_card('coffee', '#F5E6D6', 'can-red', (46, -98, 182, 262), 'โรบัสต้าผสมวิตามินบี', 'Robusta with vitamin B',
                 '<b>กาแฟอาราบิก้าคัดสรรพิเศษ</b> · 180 ml', '<b>Selected Arabica coffee</b> · 180 ml'),
        can_card('coffee', '#F2F3F1', 'can-black', (50, -74, 157, 209), 'แบล็คคอฟฟี่ผสมวิตามินบี', 'Black coffee with vitamin B',
                 '<b>ไม่หวาน น้ำตาล 0%</b>  · 180 ml', '<b>Unsweetened, 0% sugar</b> · 180 ml', badge=False),
        can_card('tea', '#F7E9B8', 'can-orange', (44, -100, 186, 270), 'ชาไทยผสมวิตามินบี', 'Thai tea with vitamin B',
                 '<b>ชาไทยสูตรโบราณ·</b> 180 ml', '<b>Classic Thai tea ·</b> 180 ml', badge=False),
    ])

    lines = [('line-coffee-tea', 'D7 Coffee &amp; D7 Tea', '#E5D8C9', -9, 24, 256),
             ('line-premium', 'D7 Coffee Premium', '#E6F0C8', 39, 74, 160),
             ('line-3in1', 'D7 Coffee 3 in 1', '#F7E9B8', 14, 41, 215),
             ('line-beautie', 'D7 Beautie &amp; Zlim', '#DCB981', -17, 2, 273),
             ('line-lacto', 'D7 Lacto', '#B2CD4A', 1, 34, 222)]
    line_html = ''.join(
        f'<a class="lcol" href="products.html"><i class="el" style="background:{c}"></i>'
        f'<img src="{I}{f}.webp" alt="" loading="lazy" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><span>{n}</span></a>'
        for f, n, c, x, y, s in lines)

    news = [('12 พ.ย.', '12 Nov', 'กิจกรรม / CSR', 'Event / CSR', 'D7 ร่วมปลูกกาแฟกับชุมชนบนดอย', 'D7 plants coffee with a hill community'),
            ('5 พ.ย.', '5 Nov', 'รสใหม่', 'New flavour', 'เปิดตัวลาเต้สูตรใหม่ หอมนุ่มกว่าเดิม', 'New latte recipe, smoother than ever'),
            ('28 ต.ค.', '28 Oct', 'พรีเซนเตอร์', 'Presenter', 'เบื้องหลังการถ่ายโฆษณากับพรีเซนเตอร์ D7', 'Behind the scenes of the D7 commercial shoot')]
    news_html = ''.join(
        f'<a class="ncard" href="news-detail.html"><span class="top">{t(d, de)}{t(g, ge, "span", "ntag")}</span>{t(h, he, "h3")}</a>'
        for d, de, g, ge, h, he in news)

    body = f'''{head('D7 — ดี เข้ม โดน จนหยดสุดท้าย', 'D7 — Bold to the last drop', HOME_CSS)}
<main id="top">
<section class="hero" aria-label="D7 Ready to drink">
{header(over=True)}
<div class="stage" data-w="1280" data-min="901">
 <div class="hero-art" data-w="920" data-max="900"><div class="art-in" aria-hidden="true">
  <div class="rot" style="left:1010.25px;top:104.25px;width:284.9px;height:284.9px"><img class="sh" src="{I}hero-cup.webp" alt="" style="width:202.5px;height:202.5px;transform:rotate(129.09deg)"></div>
  <div class="rot" style="left:650px;top:308px;width:724.3px;height:724.3px"><img src="{I}hero-beans.webp" alt="" style="width:516.7px;height:516.7px;transform:rotate(52.66deg)"></div>
  <img class="ab" src="{I}hero-lines.svg" alt="" style="left:272px;top:371.6px;width:751.5px;height:461.5px">
  <div class="ab man1"><img src="{I}hero-man1.webp" alt=""></div>
  <img class="ab man2" src="{I}hero-man2.webp" alt="">
  <div class="rot" style="left:867px;top:209px;width:440.6px;height:568.2px"><img src="{I}hero-can-green.webp" alt="" style="width:354px;height:512.8px;transform:rotate(10.38deg)"></div>
 </div>
 <a class="play" href="#" aria-label="ดูวิดีโอโฆษณา" data-en-label="Watch the commercial">
  <svg viewBox="0 0 150 150" aria-hidden="true"><defs><path id="pc" d="M75 75 m-60 0 a60 60 0 1 1 120 0 a60 60 0 1 1 -120 0"/></defs><text font-size="12" font-weight="700" fill="#F9F3D9" letter-spacing="2" font-family="Noto Sans Thai, sans-serif" transform="rotate(-35 75 75)"><textPath href="#pc">ดูวิดีโอโฆษณา · PLAY VIDEO</textPath></text></svg>
  <img class="btn-i" src="{I}play.svg" alt="">
 </a>
 </div>
 <div class="hero-copy">
  <p class="eyebrow">R E A D Y    T O   D R I N K</p>
  <h1>{t('<span class="l1">ดี เข้ม โดน</span><span class="l2">จนหยดสุดท้าย</span>', '<span class="l1">Bold &amp; rich</span><span class="l2">to the last drop</span>', 'span')}</h1>
  {t('<span class="hl">D7</span> คัดเมล็ดกาแฟและผลไม้จากแหล่งปลูกที่ดี<br>ให้ได้<span class="hg">รสชาติพรีเมียม</span> ใน <span class="hl">ราคาที่ดื่มได้ทุกวัน</span>',
     '<span class="hl">D7</span> selects coffee beans and fruit from the best farms for a <span class="hg">premium taste</span> at an <span class="hl">everyday price</span>', 'p', 'lead')}
  <div class="cta"><a class="btn w" href="product.html" data-en="See this drink">ดูเครื่องดื่มนี้</a><a class="ulink" href="products.html" data-en="All drinks ›">เครื่องดื่มทั้งหมด ›</a></div>
  <div class="sl"><button type="button" aria-label="ก่อนหน้า" data-en-label="Previous">←</button><button type="button" aria-label="ถัดไป" data-en-label="Next">→</button><span>01 / 04</span></div>
 </div>
 <img class="wave" src="{I}wave-cream.svg" alt="">
</div>
</section>

<div class="chips" data-w="1280" data-min="901">{chip_html}</div>

<section class="prod" id="products" data-w="1280" data-min="901" aria-labelledby="prod-h">
<div class="in">
 <p class="outline" aria-hidden="true">PRODUCTS</p>
 {t('ค้นพบรสชาติที่คุณชื่นชอบ', 'Find your favourite taste', 'h2', attrs='id="prod-h"')}
 <div class="filters" role="group" aria-label="กรองสินค้า" data-en-label="Filter products">
  <button type="button" class="fbtn" data-f="all" aria-pressed="true" data-en="All">ทั้งหมด</button><button type="button" class="fbtn" data-f="coffee" aria-pressed="false" data-en="Coffee">กาแฟ</button><button type="button" class="fbtn" data-f="juice" aria-pressed="false" data-en="Juice / Soda">น้ำผลไม้ / โซดา</button><button type="button" class="fbtn" data-f="pack" aria-pressed="false" data-en="Water / Packs">น้ำดื่ม / แพ็กรวม</button>
 </div>
 <div class="cards">{cards}</div>
 {t('ยังไม่มีสินค้าในหมวดนี้ในเดโม', 'No products in this category in the demo yet', 'p', 'empty', 'hidden')}
</div>
</section>

<section class="prem" aria-labelledby="prem-h">
<div class="stage" data-w="1280" data-min="901">
 <img class="ab bnr" src="{I}premium-banner.webp" alt="D7 Premium Espresso Shot" style="left:43px;top:59px;width:496px;height:526px;object-fit:cover;object-position:0 0" loading="lazy">
 <img class="ab dash" src="{I}dash-1.svg" alt="" style="left:433px;top:131px;width:80.5px;height:39px">
 <img class="ab dash" src="{I}dash-2.svg" alt="" style="left:458px;top:317px;width:67px;height:16px">
 <img class="ab dash" src="{I}dash-3.svg" alt="" style="left:448px;top:454px;width:77px;height:51px">
 <div class="ab stats3" style="left:0;top:0;width:0;height:0">
  <div class="ab" style="left:531px;top:98px;width:151px">
   <div class="num" style="color:var(--green)"><b>100</b><i>%</i></div>
   {t('เมล็ดกาแฟอาราบิก้า', '100% Arabica beans', 'div', 'cap', 'style="margin-top:-19px"')}</div>
  <div class="ab" style="left:495px;top:258px;width:240px">
   <div class="num" style="color:var(--brown2);width:163px"><b>0</b><i>%</i></div>
   {t('ไม่มีน้ำตาล ไม่มีไขมัน', 'No sugar, no fat', 'div', 'cap', 'style="width:185px;margin:-19px 0 0 29px"')}</div>
  <div class="ab" style="left:539px;top:425px;width:200px">
   <div style="font-size:45px;line-height:45px;font-weight:800;color:var(--green)">FRESH<br>MILK</div>
   {t('นมโคแท้ จากเกษตรไทย', 'Pure milk from Thai farms', 'div', 'cap', 'style="text-align:left;margin-top:-1px"')}</div>
 </div>
 <img class="ab logo-p" src="{I}logo-gold.webp" alt="D7" style="left:903px;top:68px;width:149px;height:127px;object-fit:contain">
 <h2 class="ab big" id="prem-h" style="left:689px;top:224px;margin:0">D7 PREMIUM</h2>
 {t('พร้อมยกระดับกาแฟกระป๋อง<br>ให้เหนือชั้นกว่าที่เคย', 'Taking canned coffee<br>to a higher level', 'p', 'ab tag', 'style="left:725px;top:303px"')}
 <div class="ab grp" style="left:830px;top:423px;width:300px">
  <div style="display:flex;align-items:center;gap:20px"><a class="btn" href="product.html" data-en="Buy now ฿25">ซื้อเลย ฿25</a><a class="ulink" href="#" style="color:var(--green);font-size:16px" data-en="How to enjoy it ›">ดูวิธีดื่มให้อร่อย ›</a></div>
  <div style="display:flex;gap:10px;margin:27px 0 0 15px">{t('☀️ ดื่มตอนเช้า', '☀️ Morning drink', 'span', 'pill')}{t('🏃 ก่อนออกกำลังกาย', '🏃 Before a workout', 'span', 'pill')}</div>
 </div>
</div>
</section>

<section class="lines" data-w="1280" data-min="901" aria-labelledby="lines-h">
 {t('ผลิตภัณฑ์ของเรา', 'Our products', 'h2', attrs='id="lines-h"')}
 {t('ครบครันด้วยผลิตภัณฑ์ที่หลากหลาย ตอบโจทย์ทุกความต้องการ', 'A full range of products for every need', 'p', 'sub')}
 <div class="lrow">{line_html}</div>
 <a class="btn" href="products.html" data-en="See all products">ดูผลิตภัณฑ์ทั้งหมด</a>
</section>

<section class="about" data-w="1280" data-min="901" aria-labelledby="ab-h">
<div class="in">
 <div class="ab-top">
  <img src="{I}farm-to-cup.webp" alt="จากผลกาแฟสู่กาแฟร้อนในแก้ว" loading="lazy">
  <div class="ab-txt">
   {t('เกี่ยวกับบริษัท', 'About the company', 'h3')}
   {t('จากไร่กาแฟถึงมือคุณ', 'From farm to your hands', 'h2', attrs='id="ab-h"')}
   {t('D7 มุ่งมั่นสู่การเป็นผู้นำธุรกิจเครื่องดื่มในระดับสากล<br>ผ่านการส่งมอบผลิตภัณฑ์ที่มีคุณภาพ เพื่อขับเคลื่อนธุรกิจให้เติบโตอย่างยั่งยืน',
      'D7 aims to be a global leader in beverages by delivering quality products and growing the business sustainably.', 'p')}
   <a href="about.html" data-en="Read more →">อ่านเพิ่มเติม →</a>
  </div>
 </div>
 <div class="stats">
  <div class="stat"><span class="tile"><img src="{I}icon-years.webp" alt="" style="left:6px;top:6px;width:87px;height:87px"></span><div><b>30+</b>{t('ปีแห่งประสบการณ์', 'Years of experience')}</div></div>
  <div class="stat" style="gap:23px"><span class="tile"><img src="{I}icon-products.webp" alt="" style="left:13px;top:13px;width:73px;height:73px"></span><div><b>120+</b>{t('ผลิตภัณฑ์เครื่องดื่ม', 'Beverage products', 'span', attrs='style="margin-left:8px"')}</div></div>
  <div class="stat" style="gap:27px"><span class="tile" style="margin-top:14px"><img src="{I}icon-provinces.webp" alt="" style="left:7px;top:3px;width:93px;height:93px"></span><div><b>77</b>{t('จังหวัดทั่วประเทศ', 'Provinces nationwide')}</div></div>
 </div>
</div>
</section>

<section class="news" data-w="1280" data-min="901" aria-labelledby="news-h">
<div class="in">
 {t('ข่าวสารและกิจกรรม', 'News &amp; events', 'h2', attrs='id="news-h"')}
 <div class="ncols">
  <a class="feat" href="news-detail.html"><img src="{I}news-feature.webp" alt="พรีเซนเตอร์ D7 ในธีมคริสต์มาส" loading="lazy">{t('กิจกรรม', 'Event', 'span', 'ntag')}{t('D7 มีของขวัญมาให้ในงาน “ Merry Coffee X\' Mas', 'D7 brings gifts to “Merry Coffee X\'Mas”', 'h3')}</a>
  <div><div class="nlist">{news_html}</div><a class="nall" href="news.html" data-en="All news →">ดูข่าวทั้งหมด →</a></div>
 </div>
</div>
</section>

<section class="promo" data-w="1280" data-min="901" aria-labelledby="promo-h">
<div class="in"><div class="pbox">
 {t('โปรโมชั่นเดือนนี้', 'This month\'s promotion', 'span', 'ey')}
 {t('ยกแพ็ก <b>6</b> กระป๋อง<br>ลด 15%', 'Buy a pack of <b>6</b> cans<br>save 15%', 'h2', attrs='id="promo-h"')}
 <div class="cd" aria-label="เหลือเวลา" data-en-label="Time left"><div><b data-cd="0">03</b>{t('วัน', 'days', 'small')}</div><div><b data-cd="1">12</b>{t('ชม.', 'hrs', 'small')}</div><div><b data-cd="2">44</b>{t('นาที', 'min', 'small')}</div></div>
 <div class="acts"><a class="btn w" href="promotions.html" data-en="Shop this deal">ช้อปโปรนี้</a><a class="ulink" href="promotions.html" data-en="All promotions ›">โปรทั้งหมด ›</a></div>
 <div class="art"><span class="ell"></span><img class="pack" src="{I}pack6.webp" alt="D7 แพ็ก 6 กระป๋อง" loading="lazy"></div>
 <div class="coupon"><span class="nt" style="top:-16px"></span><span class="nt" style="top:351px"></span>
  {t('คูปองสมาชิกใหม่', 'New member coupon', 'span', 'k')}
  {t('ลด ฿100', '฿100 off', 'span', 'v')}
  {t('ขั้นต่ำ ฿500 · ถึง 31 ธ.ค.', 'Min. spend ฿500 · until 31 Dec', 'span', 'c')}
  <span class="code">D7SIP</span><button type="button" id="coupon" data-en="Collect">เก็บคูปอง</button>
 </div>
</div></div>
</section>
</main>
{footer()}'''
    js = r'''<script>
(function(){
  var btns=document.querySelectorAll('.fbtn'),empty=document.querySelector('.empty');
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
    var f=b.dataset.f,n=0;
    document.querySelectorAll('#products .card').forEach(function(c){var on=f==='all'||c.dataset.cat===f;c.hidden=!on;if(on)n++});
    empty.hidden=n>0;
  })});
  var cb=document.getElementById('coupon');
  cb.addEventListener('click',function(){
    var done=function(){cb.textContent=document.documentElement.lang==='en'?'Saved ✓':'เก็บแล้ว ✓'};
    try{navigator.clipboard.writeText('D7SIP').then(done,done)}catch(e){done()}
  });
  var end=Date.now()+((3*24+12)*60+45)*60000;
  function tick(){var m=Math.max(0,Math.floor((end-Date.now())/60000));var v=[Math.floor(m/1440),Math.floor(m/60)%24,m%60];
    v.forEach(function(n,i){var el=document.querySelector('[data-cd="'+i+'"]');if(el)el.textContent=String(n).padStart(2,'0')})}
  tick();setInterval(tick,20000);
})();
</script>'''
    (ROOT / 'index.html').write_text(body + tail(js), encoding='utf-8')

# ---------------------------------------------------------------- about.html
ABOUT_CSS = r'''
.story{position:relative;height:541px;background:radial-gradient(circle 1013px at calc(50% + 320px) 217px,#00A434 0,#00812F 27.5%,#005E2A 55%);overflow:hidden;text-align:center;color:#fff}
.story .in{width:1280px;margin:0 auto;position:relative;height:100%}
.story .ey{position:absolute;left:0;right:0;top:46px;font-size:20px;font-weight:700;color:var(--lime);margin:0}
.story h1{position:absolute;left:0;right:0;top:76px;margin:0;font-size:32px;font-weight:800;line-height:57.6px;color:var(--cream)}
.story p{position:absolute;left:58px;width:1164px;top:146px;margin:0;font-size:18px;line-height:32.4px;color:#EAF4EE}
.story p b{font-weight:700}
.story .all{position:absolute;left:180px;top:243px;width:919px;height:267px;object-fit:cover;filter:drop-shadow(0 4px 4px rgba(0,0,0,.25))}
.story .wave{position:absolute;left:0;bottom:0;width:100%;height:48px;display:block}
.vmq{width:1200px;margin:0 auto;height:269px;padding:40px 24px 0 22px;display:flex;gap:24px}
.vmq div{flex:none;width:369px;min-height:178px;border-radius:28px;background:var(--cream2);padding:28px 0 0 28px}
.vmq div:nth-child(2){width:368px;padding:29px 0 0 23px}
.vmq div:nth-child(3){padding-left:24px}
.vmq h2{margin:0;font-size:24px;font-weight:800;color:var(--green);line-height:36px}
.vmq p{margin:11px 0 0;font-size:16px;line-height:27.2px;color:var(--mut)}
.path{background:var(--cream);height:320px}
.path .in{width:1280px;margin:0 auto;padding:49px 64px 0}
.path h2{margin:0;font-size:34px;font-weight:800;color:var(--green);line-height:51px}
.tl{display:flex;gap:20px;margin-top:28px}
.tl div{width:273px;min-height:135px;border-radius:16px;background:#fff;padding:21.8px 0 0 22px}
.tl .y{display:inline-flex;align-items:center;justify-content:center;width:64px;height:32px;border-radius:16px;background:var(--gold);color:#3A2410;font-size:16px;font-weight:800}
.tl h3{margin:16px 0 0;font-size:15px;font-weight:700;color:var(--mut)}
.tl p{margin:0;font-size:15px;color:var(--mut)}
.fac{width:1200px;margin:0 auto;padding:44px 24px 0;position:relative;height:591px}
.fac h2{margin:0;font-size:34px;font-weight:800;color:var(--green);line-height:51px}
.fac p{margin:15px 0 0;font-size:16px;line-height:27.2px;color:var(--mut);width:740px}
.fac p b{font-weight:700}
.fac .btn{position:absolute;right:24px;top:144px;height:48px;padding:0 34px;font-size:20px;font-weight:600}
.pics{display:grid;grid-template-columns:358px 358px 373px;gap:32px 32px;margin-top:39px}
.pics img{width:100%;height:301px;border-radius:34px;object-fit:cover;object-position:0 50%;display:block}
@media (max-width:900px){
 .story{height:auto;padding:28px 16px 64px}
 .story .in{width:auto;height:auto}
 .story .ey,.story h1,.story p,.story .all{position:static}
 .story h1{font-size:26px;line-height:1.5}
 .story p{width:auto;font-size:16px;line-height:1.75;margin-top:10px}
 .story p br{display:none}
 .story .all{width:100%;height:auto;margin-top:18px}
 .vmq{width:auto;height:auto;flex-direction:column;padding:24px 16px}
 .vmq div,.vmq div:nth-child(2){width:auto;height:auto;padding:22px}
 .vmq p br{display:none}
 .path{height:auto;padding-bottom:28px}
 .path .in{width:auto;padding:28px 16px 0}
 .path h2,.fac h2{font-size:26px}
 .tl{flex-direction:column;gap:12px;margin-top:16px}
 .tl div{width:auto;height:auto;padding:18px}
 .fac{width:auto;height:auto;padding:28px 16px 40px}
 .fac p{width:auto}.fac p br{display:none}
 .fac .btn{position:static;margin-top:16px}
 .pics{grid-template-columns:1fr;gap:14px;margin-top:22px}
 .pics img{height:auto;aspect-ratio:4/3;border-radius:24px}
}
'''

def build_about():
    tl = [('2549', 'ก่อตั้งบริษัท', 'Company founded', '<b>บริษัท ไทยแอทลาสโกลบอล ฟูด จำกัด</b>', '<b>Thai Atlas Global Food Co., Ltd.</b>'),
          ('2550', 'เปิดตัวแบรนด์ D7', 'D7 brand launched', 'ก้าวสู่ตลาดกาแฟกระป๋องพร้อมดื่ม', 'Entered the ready-to-drink canned coffee market'),
          ('2552', 'ขยายกลุ่มผลิตภัณฑ์', 'Product range expanded', 'เปิดตัวกาแฟคั่วบรรจุขวดระดับพรีเมียม', 'Launched premium bottled roasted coffee'),
          ('2565', 'ก้าวสู่ตลาดเครื่องดื่มสุขภาพ', 'Entered the health drinks market', 'เปิดตัวกาแฟคั่วบรรจุขวดระดับพรีเมียม', 'Launched premium bottled roasted coffee')]
    tl_html = ''.join(f'<div><span class="y" data-en="{str(int(y) - 543)}">{y}</span>{t(h, he, "h3")}{t(p, pe, "p")}</div>'
                      for y, h, he, p, pe in tl)
    body = f'''{head('D7 เกี่ยวกับเรา', 'About D7', ABOUT_CSS)}
{header(current='about.html')}
<main>
<section class="story" data-w="1280" data-min="901" aria-labelledby="st-h">
<div class="in">
 {t('เกี่ยวกับเรา', 'About us', 'p', 'ey')}
 {t('บริษัท ไทยแอทลาสโกลบอล ฟูด จำกัด', 'Thai Atlas Global Food Co., Ltd.', 'h1', attrs='id="st-h"')}
 {t('ก่อตั้งขึ้นโดย <b>คุณสมบัติ อรรถสกุลชัย</b> ด้วยทุนจดทะเบียน 300 ล้านบาท ในปี 2549 เริ่มต้นผลิตและจำหน่ายกาแฟสำเร็จรูปพร้อมดื่ม<br><b>ภายใต้แบรนด์ D7 (ดีเซเว่น)</b> มุ่งมั่นพัฒนาสูตรและยกระดับรสชาติให้ถูกใจผู้บริโภค โดยคำนึงถึงสุขภาพเป็นสำคัญ<br>ต่อมาได้ขยายกลุ่มผลิตภัณฑ์ เช่น <b>D7 Kurve, D7 Lacto, D7 Zlim and Beautie และ D7 Kombucha</b>',
    'Founded by <b>Mr. Sombat Atthasakulchai</b> in 2006 with registered capital of 300 million baht, the company began producing and selling ready-to-drink coffee<br><b>under the D7 (D-Seven) brand</b>, constantly improving its recipes and taste for consumers with health as the top priority.<br>It later expanded into products such as <b>D7 Kurve, D7 Lacto, D7 Zlim and Beautie, and D7 Kombucha</b>', 'p')}
 <img class="all" src="{I}about-all-products.webp" alt="ผลิตภัณฑ์ทั้งหมดของ D7">
</div>
<img class="wave" src="{I}wave-white.svg" alt="" aria-hidden="true">
</section>

<section class="vmq" data-w="1280" data-min="901" aria-label="วิสัยทัศน์ พันธกิจ คุณภาพ" data-en-label="Vision, mission, quality">
 <div>{t('วิสัยทัศน์', 'Vision', 'h2')}{t('D7 มุ่งมั่นสู่การเป็นผู้นำธุรกิจเครื่องดื่มในระดับสากล<br>ผ่านการส่งมอบผลิตภัณฑ์สินค้าที่มีคุณภาพ<br>เพื่อขับเคลื่อนธุรกิจให้เติบโตอย่างยั่งยืน', 'D7 aims to be a global leader in the beverage business by delivering quality products and growing sustainably.', 'p')}</div>
 <div>{t('พันธกิจ', 'Mission', 'h2')}{t('ส่งมอบสินค้าที่มีคุณภาพ ได้มาตรฐาน วิจัยและพัฒนา<br>อย่างต่อเนื่อง ประยุกต์ใช้เทคโนโลยีที่ทันสมัย<br>พัฒนาศักยภาพบุคลากร และกำกับดูแลกิจการที่ดี', 'Deliver quality, standard-certified products, research and develop continuously, apply modern technology, develop our people and practise good governance.', 'p')}</div>
 <div>{t('คุณภาพ', 'Quality', 'h2')}{t('มุ่งมั่นในการวิจัยและพัฒนาสินค้า เพื่อยกระดับ<br>คุณภาพและรสชาติ ให้ตอบสนองความพึงพอใจสูงสุด<br>แก่ผู้บริโภคด้วยวัตถุดิบที่ดี มีคุณภาพ', 'We research and develop our products to raise quality and taste, using good ingredients to give consumers the highest satisfaction.', 'p')}</div>
</section>

<section class="path" data-w="1280" data-min="901" aria-labelledby="path-h"><div class="in">
 {t('เส้นทางของเรา', 'Our journey', 'h2', attrs='id="path-h"')}
 <div class="tl">{tl_html}</div>
</div></section>

<section class="fac" data-w="1280" data-min="901" aria-labelledby="fac-h">
 {t('โรงงานและมาตรฐานกระบวนการผลิต', 'Factory and production standards', 'h2', attrs='id="fac-h"')}
 {t('นอกจากนั้นทาง <b>บริษัท ไทยแอทลาสโกลบอล ฟูด จำกัด</b> ยังมีผลิตภัณฑ์อื่นๆที่วางขายอยู่ในท้องตลาด<br>ซึ่งได้การยอมรับในเรื่องของรสชาติที่ถูกปาก และส่วนผสมที่ไม่ทำลายสุขภาพ ไม่ว่าจะเป็น <b>D7 KURVE กาแฟ 3 in1</b><br>กาแฟสดบรรจุขวดแก้วพร้อมดื่ม กาแฟสดบรรจุถ้วยพร้อมดื่ม และเครื่องดื่ม <b>Yoghurt</b> ภายใต้แบรนด์ <b>“Cheer up”</b>',
    '<b>Thai Atlas Global Food Co., Ltd.</b> also sells other products that are well liked for their taste and healthy ingredients, including <b>D7 KURVE 3-in-1 coffee</b>, ready-to-drink fresh coffee in glass bottles and cups, and <b>yoghurt</b> drinks under the <b>“Cheer up”</b> brand.', 'p')}
 <a class="btn" href="products.html" data-en="See our products">ดูสินค้าของเรา</a>
 <div class="pics">
  <img src="{I}factory-1.webp" alt="สายการผลิตในโรงงาน D7" loading="lazy">
  <img src="{I}factory-3.webp" alt="เมล็ดกาแฟคั่ว" loading="lazy">
  <img src="{I}factory-2.webp" alt="ห้องบรรจุภัณฑ์ที่ได้มาตรฐาน" loading="lazy">
 </div>
</section>
</main>
{footer()}'''
    (ROOT / 'about.html').write_text(body + tail(), encoding='utf-8')

if __name__ == '__main__':
    # index.html and about.html are now generated from Figma by tools/build_figma.py,
    # together with the other storefront pages. This file keeps the shared head/header/footer.
    print('Run tools/build_figma.py instead (it rebuilds all storefront pages from Figma).')
