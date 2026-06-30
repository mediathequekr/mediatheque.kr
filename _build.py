# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _data import ARTICLES as BASE_ARTICLES, CATEGORIES, SERIES
from _posts import load_posts

# posts/ 폴더의 글을 읽어 기존 글과 합칩니다 (새 글이 위로 오도록 앞에 배치)
_posts = load_posts()
ARTICLES = _posts + BASE_ARTICLES
# 날짜 내림차순으로 전체 정렬 (최신 글이 먼저)
ARTICLES.sort(key=lambda a: a.get("date", ""), reverse=True)

ROOT = os.path.dirname(__file__)
ART_DIR = os.path.join(ROOT, "articles")
os.makedirs(ART_DIR, exist_ok=True)

CAT_BY_KEY = {c["key"]: c for c in CATEGORIES}
SERIES_BY_KEY = {s["key"]: s for s in SERIES}

HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{ogimage}">
<meta property="og:site_name" content="mediatheque">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ogimage}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Archivo:wght@400;500;600;700;800;900&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="alternate" type="application/rss+xml" title="mediatheque" href="{prefix}feed.xml">
<link rel="stylesheet" href="{css}">
</head>
<body>"""

DEFAULT_OG = "https://images.unsplash.com/photo-1485846234645-a62644f84728?w=1200&q=80"

def head(title, desc, css, prefix, ogimage=None, ogtype="website"):
    return HEAD.format(title=title, desc=desc, css=css, prefix=prefix,
                       ogimage=ogimage or DEFAULT_OG, ogtype=ogtype)

def nav(prefix, active=None):
    def cls(key): return ' class="active"' if active == key else ''
    return f"""
<nav>
  <a href="{prefix}index.html" class="nav-logo">mediatheque</a>
  <button class="nav-toggle" id="navToggle" aria-label="메뉴 열기" aria-expanded="false">MENU ☰</button>
  <div class="nav-overlay" id="navOverlay"></div>
  <div class="nav-panel" id="navMenu">
    <button class="nav-close" id="navClose" aria-label="메뉴 닫기">CLOSE ✕</button>
    <ul class="nav-links">
      <li><a href="{prefix}film.html"{cls('영화')}>영화</a></li>
      <li><a href="{prefix}art.html"{cls('미술')}>미술</a></li>
      <li><a href="{prefix}culture.html"{cls('문화')}>문화</a></li>
      <li><a href="{prefix}essay.html"{cls('에세이')}>에세이</a></li>
      <li><a href="{prefix}series.html"{cls('series')}>연재</a></li>
      <li><a href="{prefix}archive.html"{cls('archive')}>아카이브</a></li>
      <li><a href="{prefix}about.html"{cls('about')}>ABOUT</a></li>
    </ul>
  </div>
</nav>"""

def footer(prefix):
    return f"""
<footer>
  <div class="footer-top">
    <div class="footer-logo-col">
      <p class="footer-logo">mediatheque</p>
      <p class="footer-tag">영화 · 미술 · 문화에 관한 독립 비평 매거진. 서울에서 시작해 베를린으로.</p>
    </div>
    <div class="footer-col">
      <h4>Sections</h4>
      <ul>
        <li><a href="{prefix}film.html">영화 보다</a></li>
        <li><a href="{prefix}art.html">미술 보다</a></li>
        <li><a href="{prefix}culture.html">문화 읽다</a></li>
        <li><a href="{prefix}essay.html">에세이 쓰다</a></li>
      </ul>
    </div>
    <div class="footer-col">
      <h4>More</h4>
      <ul>
        <li><a href="{prefix}series.html">연재</a></li>
        <li><a href="{prefix}archive.html">아카이브</a></li>
        <li><a href="{prefix}about.html">About</a></li>
        <li><a href="#">Instagram</a></li>
      </ul>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© 2025 mediatheque</span>
    <span>독립 비평 매거진 / SEOUL — BERLIN</span>
  </div>
</footer>
<script src="{prefix}menu.js"></script>
<script src="https://identity.netlify.com/v1/netlify-identity-widget.js"></script>
<script>
  if (window.netlifyIdentity) {{
    window.netlifyIdentity.on("init", function (user) {{
      if (!user) {{
        window.netlifyIdentity.on("login", function () {{
          document.location.href = "{prefix}admin/";
        }});
      }}
    }});
  }}
</script>
</body>
</html>"""

def card(a, prefix, span, ratio):
    return f"""  <a href="{prefix}articles/{a['slug']}.html" class="cell {span} {ratio}">
    <span class="cell-cat">{a['cat']} {CAT_BY_KEY[a['cat']]['verb']} / {a['section']}</span>
    <div class="poster-frame">
      <img src="{a['img']}" alt="" loading="lazy">
    </div>
    <h3 class="cell-title">{a['title']}</h3>
    <p class="cell-excerpt">{a['dek']}</p>
    <p class="cell-meta">{a['author']} — {a['date']}</p>
  </a>"""

def now_items(prefix, articles):
    rows = []
    for i,a in enumerate(articles, 1):
        rows.append(f"""    <a href="{prefix}articles/{a['slug']}.html" class="now-item">
      <span class="now-num">{i:02d}</span>
      <span class="now-body">
        <span class="now-cat">{a['cat']} / {a['section']}</span>
        <span class="now-title">{a['title']}</span>
      </span>
    </a>""")
    return "\n".join(rows)

# ─────────────────────────────────────────────
# INDEX
# ─────────────────────────────────────────────
def build_index():
    prefix = ""
    spans = [("span-7","ratio-land"),("span-5","ratio-poster"),
             ("span-4","ratio-square"),("span-4","ratio-land"),("span-4","ratio-poster"),
             ("span-6","ratio-land"),("span-6","ratio-land")]
    main_cards = []
    for i,a in enumerate(ARTICLES[:7]):
        s,r = spans[i % len(spans)]
        main_cards.append(card(a, prefix, s, r))
    grid = "\n".join(main_cards)

    trending = [a for a in ARTICLES if a.get("trending")][:5]
    now_html = now_items(prefix, trending)

    # series teaser for sidebar
    series_links = []
    for s in SERIES:
        series_links.append(f"""    <a href="series.html" class="now-item">
      <span class="now-num">→</span>
      <span class="now-body">
        <span class="now-cat">{s['status']}</span>
        <span class="now-title">{s['title']}</span>
      </span>
    </a>""")
    series_html = "\n".join(series_links)

    html = head("mediatheque — 영화·미술·문화 비평 매거진",
                "영화, 미술, 문화에 관한 독립 비평 매거진", "style.css", "")
    html += nav(prefix)
    html += f"""
<header class="masthead" style="padding: clamp(5.5rem,4rem + 6vw,8rem) var(--pad-edge) clamp(1.2rem,1rem + 1vw,2rem); border-bottom:1.5px solid var(--ink);">
  <h1 style="font-family:'Anton',sans-serif; font-size:clamp(3rem,1rem + 14vw,16rem); line-height:0.82; letter-spacing:-0.03em; text-transform:lowercase;">mediatheque</h1>
  <div style="display:flex; justify-content:space-between; align-items:flex-end; margin-top:clamp(1rem,0.8rem + 1vw,1.6rem); flex-wrap:wrap; gap:1rem;">
    <p style="font-family:'Space Mono',monospace; font-size:var(--fs-caption); letter-spacing:0.02em; line-height:1.7; max-width:38ch;">영화 보다 · 미술 보다 · 문화 읽다 · 에세이 쓰다. 이미지와 언어 사이의 간극에서 쓴다.</p>
    <p style="font-family:'Space Mono',monospace; font-size:var(--fs-caption); letter-spacing:0.06em; text-transform:uppercase; text-align:right; color:var(--mute); line-height:1.7;">ISSUE 01<br>2025 — SEOUL / BERLIN</p>
  </div>
</header>

<div class="section-tabs">
  <a href="film.html" class="section-tab">영화 보다</a>
  <a href="art.html" class="section-tab">미술 보다</a>
  <a href="culture.html" class="section-tab">문화 읽다</a>
  <a href="essay.html" class="section-tab">에세이 쓰다</a>
  <a href="series.html" class="section-tab">연재</a>
  <a href="archive.html" class="section-tab">아카이브</a>
</div>

<div class="home-split">
  <div class="home-main">
    <div class="page-header" style="border-top:none; border-bottom:1.5px solid var(--ink);">
      <p class="ph-eyebrow">최신 비평 / {len(ARTICLES)}편</p>
      <h1>Latest</h1>
    </div>
    <section class="grid" style="border-top:none;">
{grid}
    </section>
  </div>

  <aside class="home-side">
    <div class="side-block">
      <p class="side-head">NOW READING</p>
{now_html}
    </div>
    <div class="side-block">
      <p class="side-head">연재 SERIES</p>
{series_html}
    </div>
    <div class="side-block">
      <p class="side-head">ABOUT</p>
      <p style="font-size:0.88rem; line-height:1.65; color:var(--mute);">영화·미술·문화를 가로지르는 독립 비평 매거진. 빠른 소비가 아니라 오래 머무는 글을 씁니다.</p>
      <a href="about.html" style="display:inline-block; margin-top:1rem; font-family:'Space Mono',monospace; font-size:var(--fs-caption); text-transform:uppercase; letter-spacing:0.06em; color:var(--red); text-decoration:none; border-bottom:1.5px solid var(--red); padding-bottom:2px;">매거진 소개 →</a>
    </div>
  </aside>
</div>

<section class="display-band">
  <p class="kicker">에세이 — 에디터 칼럼</p>
  <p class="display-text">나는 왜 계속<br><span class="out">영화관에</span> 가는가</p>
</section>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT,"index.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# CATEGORY (with section filter tabs)
# ─────────────────────────────────────────────
def build_category(cat):
    prefix = ""
    arts = [a for a in ARTICLES if a["cat"] == cat["key"]]
    spans = [("span-6","ratio-land"),("span-6","ratio-land"),
             ("span-4","ratio-poster"),("span-4","ratio-square"),("span-4","ratio-land")]
    cards = []
    for i,a in enumerate(arts):
        s,r = spans[i % len(spans)]
        cards.append(card(a, prefix, s, r))
    grid = "\n".join(cards) if cards else '<div class="cell" style="grid-column:span 12;"><p>아직 이 카테고리의 글이 없습니다.</p></div>'

    # section filter tabs (visual; filters via data attr + tiny JS)
    tabs = ['<button class="section-tab active" data-sec="all">전체</button>']
    for sub in cat["subs"]:
        tabs.append(f'<button class="section-tab" data-sec="{sub}">{sub}</button>')
    tabs_html = "\n  ".join(tabs)

    # add data-sec to cells for filtering
    cards2 = []
    for i,a in enumerate(arts):
        s,r = spans[i % len(spans)]
        c = card(a, prefix, s, r).replace('class="cell ', f'data-sec="{a["section"]}" class="cell ')
        cards2.append(c)
    grid = "\n".join(cards2) if cards2 else grid

    html = head(f"{cat['key']} {cat['verb']} — mediatheque", cat["desc"], "style.css", "")
    html += nav(prefix, active=cat["key"])
    html += f"""
<p class="breadcrumb"><a href="index.html">mediatheque</a><span class="sep">/</span>{cat['key']} {cat['verb']}</p>

<header class="page-header">
  <p class="ph-eyebrow">{cat['en']} · {len(arts)}편</p>
  <h1>{cat['key']} <span style="color:var(--red);">{cat['verb']}</span></h1>
  <p class="ph-desc">{cat['desc']}</p>
</header>

<div class="section-tabs">
  {tabs_html}
</div>

<section class="grid" id="catGrid">
{grid}
</section>

<script>
(function(){{
  var tabs = document.querySelectorAll('.section-tab[data-sec]');
  var cells = document.querySelectorAll('#catGrid .cell[data-sec]');
  tabs.forEach(function(t){{
    t.addEventListener('click', function(){{
      tabs.forEach(function(x){{x.classList.remove('active');}});
      t.classList.add('active');
      var sec = t.getAttribute('data-sec');
      cells.forEach(function(c){{
        c.style.display = (sec==='all' || c.getAttribute('data-sec')===sec) ? '' : 'none';
      }});
    }});
  }});
}})();
</script>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT, f"{cat['slug']}.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# SERIES page
# ─────────────────────────────────────────────
def build_series():
    prefix = ""
    cards = []
    for s in SERIES:
        # articles in this series
        in_series = [a for a in ARTICLES if a.get("series") == s["key"]]
        count = len(in_series)
        cards.append(f"""  <a href="archive.html" class="series-card">
    <div class="series-card-bg"><img src="{s['img']}" alt="" loading="lazy"></div>
    <span class="series-status">{s['status']} · {count}편</span>
    <h2 class="series-title">{s['title']}</h2>
    <p class="series-subtitle">{s['subtitle']}</p>
  </a>""")
    grid = "\n".join(cards)

    html = head("연재 — mediatheque", "mediatheque 연재 시리즈", "style.css", "")
    html += nav(prefix, active="series")
    html += f"""
<p class="breadcrumb"><a href="index.html">mediatheque</a><span class="sep">/</span>연재</p>

<header class="page-header">
  <p class="ph-eyebrow">SERIES · {len(SERIES)}개 연재</p>
  <h1>연재</h1>
  <p class="ph-desc">하나의 주제를 길게 따라가는 글들. 단발 비평이 담지 못하는 흐름과 깊이를 시리즈로 엮는다.</p>
</header>

<section class="series-section">
  <div class="series-grid">
{grid}
  </div>
</section>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT,"series.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# ARCHIVE page (list view, date-sorted)
# ─────────────────────────────────────────────
def build_archive():
    prefix = ""
    arts = sorted(ARTICLES, key=lambda a: a["date"], reverse=True)
    rows = []
    for a in arts:
        rows.append(f"""  <a href="articles/{a['slug']}.html" class="archive-row">
    <span class="archive-date">{a['date']}</span>
    <span class="archive-main">
      <span class="archive-cat">{a['cat']} / {a['section']}</span>
      <span class="archive-title">{a['title']}</span>
    </span>
    <span class="archive-read">{a['read']}</span>
  </a>""")
    rows_html = "\n".join(rows)

    html = head("아카이브 — mediatheque", "mediatheque 전체 글 아카이브", "style.css", "")
    html += nav(prefix, active="archive")
    html += f"""
<p class="breadcrumb"><a href="index.html">mediatheque</a><span class="sep">/</span>아카이브</p>

<header class="page-header">
  <p class="ph-eyebrow">ARCHIVE · 전체 {len(arts)}편</p>
  <h1>아카이브</h1>
  <p class="ph-desc">발행된 모든 글을 시간순으로. 가장 최근의 글이 맨 위에 놓인다.</p>
</header>

<section class="archive-list">
{rows_html}
</section>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT,"archive.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# ARTICLE detail
# ─────────────────────────────────────────────
def build_article(a):
    prefix = "../"
    cat = CAT_BY_KEY[a["cat"]]
    related = [x for x in ARTICLES if x["cat"]==a["cat"] and x["slug"]!=a["slug"]][:2]
    if len(related) < 2:
        for x in ARTICLES:
            if x["slug"]!=a["slug"] and x not in related:
                related.append(x)
            if len(related)==2: break

    rel_cards = []
    for r in related:
        rel_cards.append(f"""  <a href="{r['slug']}.html" class="cell span-6 ratio-land">
    <span class="cell-cat">{r['cat']} / {r['section']}</span>
    <div class="poster-frame"><img src="{r['img']}" alt="" loading="lazy"></div>
    <h3 class="cell-title">{r['title']}</h3>
    <p class="cell-meta">{r['author']} — {r['date']}</p>
  </a>""")
    rel_grid = "\n".join(rel_cards)

    tags = "\n".join([f'    <a href="#" class="tag">#{t}</a>' for t in a["tags"]])

    series_badge = ""
    if a.get("series") and a["series"] in SERIES_BY_KEY:
        s = SERIES_BY_KEY[a["series"]]
        series_badge = f'<a href="{prefix}series.html" class="series-badge">연재 · {s["title"]}</a>\n    '

    html = head(f"{a['title']} — mediatheque", a["dek"], "../style.css", "../", ogimage=a["img"], ogtype="article")
    html += nav(prefix, active=a["cat"])
    html += f"""
<p class="breadcrumb"><a href="{prefix}index.html">mediatheque</a><span class="sep">/</span><a href="{prefix}{cat['slug']}.html">{a['cat']} {cat['verb']}</a><span class="sep">/</span>{a['section']}</p>

<article>
  <div class="article-head">
    {series_badge}<p class="article-cat">{a['cat']} {cat['verb']} / {a['section']}</p>
    <h1 class="article-title">{a['title']}</h1>
    <p class="article-dek">{a['dek']}</p>
    <div class="article-byline">
      <span>WORDS — {a['author']}</span>
      <span>{a['date']}</span>
      <span>읽는 시간 {a['read']}</span>
    </div>
  </div>

  <img class="article-hero-img" src="{a['img']}" alt="">

  <div class="article-body">
{a['body'].strip()}
  </div>

  <div class="article-foot">
    <div class="article-tags">
{tags}
    </div>
    <p style="font-family:'Space Mono',monospace; font-size:var(--fs-caption); color:var(--mute); text-transform:uppercase; letter-spacing:0.04em;">© 2025 mediatheque · {a['author']}</p>
  </div>
</article>

<section class="related">
  <h2 class="related-head">함께 읽기</h2>
  <div class="grid">
{rel_grid}
  </div>
</section>
"""
    html += footer(prefix)
    with open(os.path.join(ART_DIR, f"{a['slug']}.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# ABOUT
# ─────────────────────────────────────────────
def build_about():
    prefix = ""
    html = head("About — mediatheque", "mediatheque 소개", "style.css", "")
    html += nav(prefix, active="about")
    html += f"""
<p class="breadcrumb"><a href="index.html">mediatheque</a><span class="sep">/</span>About</p>

<header class="page-header">
  <p class="ph-eyebrow">매거진 소개</p>
  <h1>About</h1>
</header>

<div class="article-body" style="padding-top:clamp(2rem,1.5rem + 2vw,3.5rem);">
<p><strong>mediatheque</strong>는 영화, 미술, 문화를 가로지르는 독립 비평 매거진입니다. 이미지와 언어 사이의 간극, 보는 것과 말하는 것 사이의 거리를 탐구합니다.</p>

<h2>네 개의 동사</h2>
<p>우리는 예술을 네 개의 동사로 마주합니다. 영화를 <strong>보다</strong>, 미술을 <strong>보다</strong>, 문화를 <strong>읽다</strong>, 그리고 에세이를 <strong>쓰다</strong>. 각각의 동사는 하나의 태도이며, 대상에 다가가는 방식입니다.</p>

<blockquote>이미지는 상처를 보존하고 동시에 배반한다.</blockquote>

<h2>빠르지 않게</h2>
<p>우리는 빠른 소비를 위한 콘텐츠를 만들지 않습니다. 하나의 영화, 한 점의 작품 앞에 오래 머물며, 그것이 우리에게 무엇을 요구하는지를 천천히 묻습니다. 인정이나 조회수가 아니라, 대상에 대한 진실한 몰입이 우리가 지향하는 글쓰기입니다.</p>

<h2>서울에서 베를린으로</h2>
<p>2025년, mediatheque는 새로운 장을 준비합니다. 에디터의 베를린 체류와 함께, 한국어로 전하는 베를린의 영화·미술 현장이 <a href="series.html" class="inline-link">연재</a>로 기록될 예정입니다. 폐허를 지우지 않는 도시에서, 우리는 또 다른 시선을 길어 올리려 합니다.</p>

<p style="margin-top:2.5rem; font-family:'Space Mono',monospace; font-size:var(--fs-caption); text-transform:uppercase; letter-spacing:0.06em; color:var(--mute);">문의 · 제휴 — hello@mediatheque.kr</p>
</div>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT,"about.html"),"w",encoding="utf-8") as f:
        f.write(html)

# ─────────────────────────────────────────────
# 운영 안정성 파일들 (favicon, 404, robots, sitemap, RSS)
# ─────────────────────────────────────────────
SITE_URL = "https://mediatheque.netlify.app"  # 배포 후 실제 주소로 바꾸세요

def build_favicon():
    # 흑백 미학에 맞는 'm' 모노그램 SVG 파비콘
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
<rect width="100" height="100" fill="#111110"/>
<text x="50" y="50" font-family="Arial Black, Arial, sans-serif" font-size="70" font-weight="900" fill="#f4f2ed" text-anchor="middle" dominant-baseline="central" letter-spacing="-3">m</text>
<rect x="14" y="74" width="20" height="4" fill="#e8330a"/>
</svg>'''
    with open(os.path.join(ROOT,"favicon.svg"),"w",encoding="utf-8") as f:
        f.write(svg)

def build_404():
    prefix = ""
    html = head("페이지를 찾을 수 없습니다 — mediatheque", "요청하신 페이지가 존재하지 않습니다", "style.css", "")
    html += nav(prefix)
    html += """
<div style="min-height:60vh; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:8rem var(--pad-edge) 4rem;">
  <p style="font-family:'Anton',sans-serif; font-size:clamp(5rem,20vw,14rem); line-height:0.85; letter-spacing:-0.03em;">404</p>
  <p style="font-family:'Space Mono',monospace; font-size:var(--fs-caption); letter-spacing:0.1em; text-transform:uppercase; color:var(--red); margin:1.5rem 0;">PAGE NOT FOUND</p>
  <p style="font-size:var(--fs-dek); max-width:40ch; line-height:1.6; color:var(--mute); margin-bottom:2.5rem;">찾으시는 페이지가 사라졌거나 주소가 바뀌었습니다. 길을 잃으셨다면 처음으로 돌아가세요.</p>
  <a href="index.html" style="font-family:'Space Mono',monospace; font-size:var(--fs-caption); letter-spacing:0.06em; text-transform:uppercase; color:var(--ink); text-decoration:none; border:1.5px solid var(--ink); padding:0.8rem 1.5rem; transition:all 0.2s;" onmouseover="this.style.background='#111110';this.style.color='#f4f2ed'" onmouseout="this.style.background='none';this.style.color='#111110'">← 홈으로 돌아가기</a>
</div>
"""
    html += footer(prefix)
    with open(os.path.join(ROOT,"404.html"),"w",encoding="utf-8") as f:
        f.write(html)

def build_robots():
    txt = f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
    with open(os.path.join(ROOT,"robots.txt"),"w",encoding="utf-8") as f:
        f.write(txt)

def build_sitemap():
    urls = ["index.html","film.html","art.html","culture.html","essay.html",
            "series.html","archive.html","about.html"]
    urls += [f"articles/{a['slug']}.html" for a in ARTICLES]
    items = []
    for u in urls:
        items.append(f"  <url><loc>{SITE_URL}/{u}</loc></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "\n".join(items)
    xml += "\n</urlset>\n"
    with open(os.path.join(ROOT,"sitemap.xml"),"w",encoding="utf-8") as f:
        f.write(xml)

def build_rss():
    import re as _re
    def clean(t):
        return _re.sub(r'<[^>]+>', '', t).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    items = []
    for a in ARTICLES[:20]:
        link = f"{SITE_URL}/articles/{a['slug']}.html"
        items.append(f"""    <item>
      <title>{clean(a['title'])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <description>{clean(a['dek'])}</description>
      <category>{a['cat']}</category>
    </item>""")
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>mediatheque</title>
    <link>{SITE_URL}</link>
    <description>영화·미술·문화에 관한 독립 비평 매거진</description>
    <language>ko</language>
{chr(10).join(items)}
  </channel>
</rss>
"""
    with open(os.path.join(ROOT,"feed.xml"),"w",encoding="utf-8") as f:
        f.write(rss)

# ── run ──
build_index()
for c in CATEGORIES: build_category(c)
for a in ARTICLES: build_article(a)
build_series()
build_archive()
build_about()
build_favicon()
build_404()
build_robots()
build_sitemap()
build_rss()

print("생성 완료:")
print(" index.html  (사이드바 + 섹션탭 + 시리즈 티저)")
for c in CATEGORIES: print(f" {c['slug']}.html ({c['key']} {c['verb']}, 섹션필터)")
print(" series.html  (연재)")
print(" archive.html (아카이브 목록)")
for a in ARTICLES: print(f" articles/{a['slug']}.html")
print(" about.html")
print(" --- 운영 안정성 파일 ---")
print(" favicon.svg (탭 아이콘)")
print(" 404.html (에러 페이지)")
print(" robots.txt (검색엔진 안내)")
print(" sitemap.xml (검색 색인)")
print(" feed.xml (RSS 구독)")
print(f"\n총 글 {len(ARTICLES)}편 / posts 폴더에서 {len([a for a in ARTICLES if a.get('_source')=='post'])}편 자동 변환")
