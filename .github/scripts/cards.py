#!/usr/bin/env python3
"""README görsellerini üretir ve README'deki dinamik blokları günceller.
Kullanım: python3 cards.py data.json feed.xml contrib.json assets/ [README.md]
data.json: GitHub GraphQL katkı verisi, feed.xml: furkankoseoglu.com RSS,
contrib.json: katkıda bulunulan repolar (contributions.js çıktısı)."""
import json, sys, html, os, email.utils
import xml.etree.ElementTree as ET
DATA, FEED, CONTRIB_F, OUT = sys.argv[1:5]
README = sys.argv[5] if len(sys.argv) > 5 else None
CONTRIB = json.load(open(CONTRIB_F))
os.makedirs(OUT, exist_ok=True)
d = json.load(open(DATA))['user']
cal = d['contributionsCollection']['contributionCalendar']
TOTAL = cal['totalContributions']
weeks = [[x['contributionCount'] for x in w['contributionDays']] for w in cal['weeks']]
firstdays = [w['contributionDays'][0]['date'] for w in cal['weeks']]
TRM = ["Oca","Şub","Mar","Nis","May","Haz","Tem","Ağu","Eyl","Eki","Kas","Ara"]
items = ET.parse(FEED).getroot().findall('./channel/item')
def _date(it):
    t = email.utils.parsedate_to_datetime(it.findtext('pubDate'))
    return f"{t.day:02d} {TRM[t.month-1]}"
POST_COUNT = len(items)
POSTS = [(_date(it), it.findtext('title').strip(), it.findtext('link').strip()) for it in items[:5]]
fmt = lambda n: f"{n:,}".replace(",", ".")
SERIF = "Newsreader, 'Iowan Old Style', Georgia, 'Times New Roman', serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "Inter, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
TH = {
 'light': dict(bg='#fbf9f4', fg='#1b1c19', mute='#5c5f60', line='#e4e2dd', acc='#a13f18', acc2='#fd8457', panel='#f5f3ee', term='#1c1c1a', termfg='#e5e2e0'),
 'dark':  dict(bg='#131312', fg='#e5e2e0', mute='#a19f99', line='#353533', acc='#d97746', acc2='#ffb694', panel='#1c1c1a', term='#0e0e0d', termfg='#e5e2e0'),
}
e = html.escape
def svg(w,h,t,body,style=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<style>
.serif{{font-family:{SERIF}}} .mono{{font-family:{MONO}}} .sans{{font-family:{SANS}}}
.fade{{opacity:0;animation:fade .8s ease forwards}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
{style}
</style>
<rect width="{w}" height="{h}" rx="12" fill="{t['bg']}"/>
{body}
</svg>'''

STATEMENT = "Yapay zekâyla yazılım geliştirmenin yollarını keşfediyorum."

def header_a(t):
    b = f'''
<g class="fade" style="animation-delay:.1s">
  <circle cx="48" cy="56" r="4" fill="{t['acc']}" style="animation:pulse 2s ease-in-out infinite"/>
  <text x="62" y="61" class="mono" font-size="13" letter-spacing="1.5" fill="{t['acc']}" font-weight="600">SOFTWARE ENGINEER</text>
  <text x="952" y="61" text-anchor="end" class="mono" font-size="13" fill="{t['mute']}">İstanbul / Remote</text>
</g>
<clipPath id="reveal"><rect x="0" y="0" width="0" height="300"><animate attributeName="width" from="0" to="1000" begin=".4s" dur="1.4s" fill="freeze" calcMode="spline" keySplines=".2 .7 .2 1" keyTimes="0;1"/></rect></clipPath>
<text x="44" y="150" class="serif" font-size="76" fill="{t['fg']}" letter-spacing="-1.5" clip-path="url(#reveal)">Furkan Köseoğlu</text>
<line x1="48" y1="178" x2="952" y2="178" stroke="{t['line']}" stroke-width="1" stroke-dasharray="904" stroke-dashoffset="904" style="animation:draw 1.2s ease 1.2s forwards"/>
<g class="fade" style="animation-delay:1.7s">
  <text x="48" y="222" class="serif" font-size="27" font-style="italic" fill="{t['acc']}">{e(STATEMENT)}<tspan dx="6" font-style="normal" font-weight="300" style="animation:blink 1s step-end infinite 2.5s">|</tspan></text>
</g>'''
    return svg(1000,250,t,b)

def spark(x0,y0,w,h,vals,col,delay):
    m=max(vals) or 1; n=len(vals)
    pts=" ".join(f"{x0+i*w/(n-1):.1f},{y0+h-v/m*h:.1f}" for i,v in enumerate(vals))
    return f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-dasharray="3000" stroke-dashoffset="3000" style="animation:draw 2.2s ease {delay}s forwards"/>'

def header_c(t):
    wk=[sum(w) for w in weeks]
    panels=[("YAZILAR",str(POST_COUNT),f"blog · son: {POSTS[0][0]}",None),("PROJELER","3","fokusapp · frame · phintech",None),
            ("KATKI · 12 AY",fmt(TOTAL),"",wk),("PODCAST","yayında","sesli yazılar · rss",None)]
    out=[f'''<g class="fade" style="animation-delay:.1s">
<text x="40" y="58" class="mono" font-size="12" letter-spacing="2" fill="{t['mute']}">KOKPİT</text>
<circle cx="112" cy="54" r="4" fill="#28c840" style="animation:pulse 1.6s ease-in-out infinite"/>
<text x="124" y="58" class="mono" font-size="12" fill="{t['mute']}">tüm sistemler çalışıyor</text>
<text x="960" y="58" text-anchor="end" class="mono" font-size="12" fill="{t['mute']}">İstanbul / Remote</text></g>
<text x="38" y="120" class="serif fade" font-size="54" fill="{t['fg']}" style="animation-delay:.3s">Furkan Köseoğlu</text>
<text x="40" y="152" class="serif fade" font-size="20" font-style="italic" fill="{t['acc']}" style="animation-delay:.6s">Ürünler ve onları daha iyi inşa etmenin yollarını geliştiriyorum.</text>''']
    pw=218; gap=13
    for i,(k,v,s,sp) in enumerate(panels):
        x=40+i*(pw+gap); dl=.9+i*.18
        g=f'''<g class="fade" style="animation-delay:{dl:.2f}s">
<rect x="{x}" y="180" width="{pw}" height="110" rx="8" fill="{t['panel']}" stroke="{t['line']}"/>
<circle cx="{x+pw-18}" cy="198" r="3.5" fill="{t['acc']}" style="animation:pulse {1.4+i*.3:.1f}s ease-in-out infinite"/>
<text x="{x+16}" y="202" class="mono" font-size="11" letter-spacing="1.5" fill="{t['mute']}">{k}</text>
<text x="{x+16}" y="244" class="serif" font-size="34" fill="{t['fg']}">{v}</text>'''
        if sp: g+=spark(x+16,256,pw-32,22,sp,t['acc'],dl+.4)
        else: g+=f'<text x="{x+16}" y="272" class="sans" font-size="12" fill="{t["mute"]}">{e(s)}</text>'
        out.append(g+'</g>')
    return svg(1000,320,t,"\n".join(out))

def anim_d(t):
    vals=[sum(w) for w in weeks]; n=len(vals); m=max(vals)
    x0,w,y0,h=40,920,70,130
    pts=[(x0+i*w/(n-1), y0+h-(v/m)*h) for i,v in enumerate(vals)]
    path="M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    area=path+f" L{x0+w},{y0+h} L{x0},{y0+h} Z"
    months=[]; last=None
    for i,fd in enumerate(firstdays):
        mo=int(fd[5:7])
        if mo!=last and i>0: months.append(f'<text x="{x0+i*w/(n-1):.0f}" y="{y0+h+24}" class="mono" font-size="11" fill="{t["mute"]}" text-anchor="middle">{TRM[mo-1]}</text>')
        last=mo
    peak=max(range(n),key=lambda i:vals[i])
    b=f'''<text x="40" y="44" class="serif" font-size="24" fill="{t['fg']}">Son 12 ay</text>
<text x="160" y="44" class="mono" font-size="13" fill="{t['mute']}">· {fmt(TOTAL)} katkı · haftalık</text>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['acc']}" stop-opacity=".28"/><stop offset="1" stop-color="{t['acc']}" stop-opacity="0"/></linearGradient>
<clipPath id="sweep"><rect x="0" y="0" width="0" height="260"><animate attributeName="width" from="0" to="1000" dur="2.6s" begin=".2s" fill="freeze"/></rect></clipPath></defs>
<line x1="{x0}" y1="{y0+h}" x2="{x0+w}" y2="{y0+h}" stroke="{t['line']}"/>
<g clip-path="url(#sweep)"><path d="{area}" fill="url(#g)"/><path d="{path}" fill="none" stroke="{t['acc']}" stroke-width="2.2" stroke-linejoin="round"/></g>
<rect x="{x0}" y="{y0-10}" width="2" height="{h+10}" fill="{t['acc2']}" opacity=".7"><animate attributeName="x" from="{x0}" to="{x0+w}" dur="2.6s" begin=".2s" fill="freeze"/><animate attributeName="opacity" values=".8;.8;0" keyTimes="0;.95;1" dur="2.8s" begin=".2s" fill="freeze"/></rect>
<g class="fade" style="animation-delay:2.7s"><circle cx="{pts[peak][0]:.1f}" cy="{pts[peak][1]:.1f}" r="5" fill="{t['acc']}" style="animation:pulse 1.6s infinite"/>
<text x="{pts[peak][0]-10:.1f}" y="{pts[peak][1]-2:.1f}" text-anchor="end" class="mono" font-size="12" fill="{t['fg']}">zirve: {vals[peak]} / hafta</text></g>
<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4" fill="{t['acc2']}" opacity="0" style="animation:fade .3s 2.8s forwards, pulse 1.2s 3.1s infinite"/>
{''.join(months)}'''
    return svg(1000,250,t,b)

def anim_e(t):
    m=max(max(w) for w in weeks) or 1
    out=[f'<text x="40" y="44" class="serif" font-size="24" fill="{t["fg"]}">{fmt(TOTAL)} katkı</text><text x="40" y="66" class="mono" font-size="12" fill="{t["mute"]}">son 12 ay · her nokta bir gün</text>']
    cell=17; x0=40; y0=88
    for wi,w in enumerate(weeks):
        dl=.2+wi*.035
        for di,v in enumerate(w):
            cx=x0+wi*cell+cell/2; cy=y0+di*cell+cell/2
            if v==0:
                out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="1.6" fill="{t["line"]}"/>')
            else:
                r=2.6+5.2*min(1,(v/m)**.5)
                op=.35+.65*min(1,(v/m)**.5)
                out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.1f}" fill="{t["acc"]}" fill-opacity="{op:.2f}" opacity="0" style="animation:fade .5s ease {dl:.2f}s forwards"/>')
    return svg(1000,220,t,"\n".join(out))

def nav_button(t, label):
    w = int(len(label) * 8.2 + 56)
    b = f'''<rect x="0.5" y="0.5" width="{w-1}" height="39" rx="6" fill="{t['panel']}" stroke="{t['line']}"/>
<text x="18" y="25" class="mono" font-size="14" fill="{t['fg']}">{e(label)}</text>
<text x="{w-18}" y="25" text-anchor="end" class="mono" font-size="14" font-weight="700" fill="{t['acc']}">→</text>'''
    return svg(w, 40, t, b).replace('<rect width="%d" height="40" rx="12" fill="%s"/>' % (w, t['bg']), '')

def post_row(t, i, dte, title):
    title = title if len(title) <= 72 else title[:70].rstrip() + "…"
    dl = .15 + i * .2
    b = f'''<g class="fade" style="animation-delay:{dl:.2f}s">
<rect x="0.5" y="0.5" width="999" height="63" rx="8" fill="{t['panel']}" stroke="{t['line']}"/>
<text x="24" y="37" class="mono" font-size="13" fill="{t['mute']}">{dte}</text>
<circle cx="104" cy="32" r="{5 if i == 0 else 4}" fill="{t['acc'] if i == 0 else t['panel']}" stroke="{t['acc']}" stroke-width="1.6"{' style="animation:pulse 1.6s infinite"' if i == 0 else ''}/>
<text x="126" y="39" class="serif" font-size="21" fill="{t['fg']}">{e(title)}</text>
{f'<text x="900" y="37" text-anchor="end" class="mono" font-size="11" letter-spacing="1" fill="{t["acc"]}">EN YENİ</text>' if i == 0 else ''}
<text x="976" y="38" text-anchor="end" class="mono" font-size="14" fill="{t['acc']}" font-weight="700">Oku →</text></g>'''
    return svg(1000, 64, t, b).replace(f'<rect width="1000" height="64" rx="12" fill="{t["bg"]}"/>', '')

def repo_card(t, i, r):
    desc = r['desc'] or 'Açıklama yok'
    desc = desc if len(desc) <= 60 else desc[:58].rstrip() + "…"
    owner, name = r['full'].split('/')
    prs = f"{r['prs']} merge edilmiş PR" if r['prs'] else "katkı"
    b = f'''<g class="fade" style="animation-delay:{.15 + i * .15:.2f}s">
<rect x="0.5" y="0.5" width="489" height="119" rx="8" fill="{t['panel']}" stroke="{t['line']}"/>
<text x="22" y="34" class="mono" font-size="12" fill="{t['mute']}">{e(owner)} /</text>
<text x="22" y="62" class="serif" font-size="24" fill="{t['fg']}">{e(name)}</text>
<text x="466" y="36" text-anchor="end" class="mono" font-size="14" font-weight="700" fill="{t['acc']}">→</text>
<text x="22" y="86" class="sans" font-size="13" fill="{t['mute']}">{e(desc)}</text>
<text x="22" y="106" class="mono" font-size="12" fill="{t['fg']}"><tspan fill="{t['acc']}">★</tspan> {r['stars']}{('   ·   ' + e(r['lang'])) if r['lang'] else ''}   ·   <tspan fill="{t['acc']}">{prs}</tspan></text></g>'''
    return svg(490, 120, t, b).replace(f'<rect width="490" height="120" rx="12" fill="{t["bg"]}"/>', '')

def picture(path, alt, width=None):
    w = f' width="{width}"' if width else ''
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{path}-dark.svg" />'
            f'<source media="(prefers-color-scheme: light)" srcset="./assets/{path}-light.svg" />'
            f'<img src="./assets/{path}-light.svg" alt="{e(alt)}"{w} /></picture>')

def replace_block(readme, key, content):
    import re
    start, end = f'<!-- {key}:START -->', f'<!-- {key}:END -->'
    return re.sub(re.escape(start) + r'[\s\S]*?' + re.escape(end), lambda m: f'{start}\n{content}\n{end}', readme)

for name,fn in [('header-a',header_a),('header-c',header_c),('anim-d',anim_d),('anim-e',anim_e)]:
    for th in ('light','dark'):
        open(os.path.join(OUT,f'{name}-{th}.svg'),'w',encoding='utf-8').write(fn(TH[th]))

def write(name, content):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(content)

# Menü düğmeleri
NAV = [("blog", "Blog", "https://www.furkankoseoglu.com/blog"),
       ("projeler", "Projeler", "https://www.furkankoseoglu.com/projects"),
       ("podcast", "Podcast", "https://www.furkankoseoglu.com/podcast"),
       ("hakkimda", "Hakkımda", "https://www.furkankoseoglu.com/about"),
       ("linkedin", "LinkedIn", "https://www.linkedin.com/in/frknkoseoglu/"),
       ("x", "X", "https://x.com/frknkoseoglu"),
       ("eposta", "E-posta", "mailto:info@furkankoseoglu.com")]
EXTRA = [("tum-yazilar", "Tüm yazılar")]
for key, label in EXTRA + [(k, l) for k, l, _ in NAV]:
    for th in ('light', 'dark'):
        write(f'nav-{key}-{th}.svg', nav_button(TH[th], label))
nav_md = '<p align="center">\n' + '\n'.join(f'  <a href="{url}">{picture("nav-" + key, label)}</a>' for key, label, url in NAV) + '\n</p>'

# Blog satırları (her biri kendi yazısına bağlı)
rows = []
for i, (dte, title, link) in enumerate(POSTS):
    for th in ('light', 'dark'):
        write(f'post-{i+1}-{th}.svg', post_row(TH[th], i, dte, title))
    rows.append(f'<a href="{e(link)}">{picture(f"post-{i+1}", title, "100%")}</a>')
blog_md = ('<p align="center">\n' + '<br/>\n'.join(rows) + '\n</p>\n\n<p align="center">\n  <a href="https://www.furkankoseoglu.com/blog">' + picture('nav-tum-yazilar', 'Tüm yazılar') + '</a>\n</p>')

# Katkıda bulunulan repolar
cards = []
for i, r in enumerate(CONTRIB[:8]):
    for th in ('light', 'dark'):
        write(f'repo-{i+1}-{th}.svg', repo_card(TH[th], i, r))
    cards.append(f'<a href="https://github.com/{e(r["full"])}">{picture(f"repo-{i+1}", r["full"], "49%")}</a>')
contrib_md = ('<p align="center">\n' + '\n'.join(cards) + '\n</p>') if cards else '_Henüz listelenecek açık kaynak katkı yok._'

if README:
    md = open(README, encoding='utf-8').read()
    md = replace_block(md, 'NAV', nav_md)
    md = replace_block(md, 'BLOG', blog_md)
    md = replace_block(md, 'CONTRIBUTIONS', contrib_md)
    open(README, 'w', encoding='utf-8').write(md)
print('üretildi:', OUT)
