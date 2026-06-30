# -*- coding: utf-8 -*-
"""
posts/ 폴더의 .txt 글을 읽어 기사 데이터로 변환합니다.
글쓴이는 이 파일을 건드릴 필요가 없습니다 — posts/ 에 글만 쓰면 됩니다.
"""
import os, re, html as htmllib

POSTS_DIR = os.path.join(os.path.dirname(__file__), "posts")

CAT_SLUG = {"영화": "film", "미술": "art", "문화": "culture", "에세이": "essay"}

def slugify(title, idx):
    # 한글 제목은 안전한 영문 슬러그로 자동 변환이 어려우므로 post 번호 기반 슬러그 사용
    # 파일명이 영문이면 그것을 우선 사용
    return None

def _esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def parse_body(raw):
    """본문 텍스트를 HTML로 변환"""
    lines = raw.split("\n")
    blocks = []
    buf = []

    def flush_para():
        if buf:
            text = " ".join(buf).strip()
            if text:
                blocks.append(f"<p>{_inline(text)}</p>")
            buf.clear()

    for line in lines:
        s = line.strip()
        if not s:
            flush_para()
        elif s.startswith("## "):
            flush_para()
            blocks.append(f"<h2>{_esc(s[3:].strip())}</h2>")
        elif s.startswith("### "):
            flush_para()
            blocks.append(f"<h3>{_esc(s[4:].strip())}</h3>")
        elif s.startswith("> "):
            flush_para()
            blocks.append(f"<blockquote>{_esc(s[2:].strip())}</blockquote>")
        elif s.startswith("[이미지:"):
            flush_para()
            inner = s[len("[이미지:"):].rstrip("]").strip()
            if "|" in inner:
                url, cap = inner.split("|", 1)
                url, cap = url.strip(), cap.strip()
            else:
                url, cap = inner.strip(), ""
            fig = f'<figure><img src="{url}" alt="">'
            if cap:
                fig += f'<figcaption>{_esc(cap)}</figcaption>'
            fig += "</figure>"
            blocks.append(fig)
        else:
            buf.append(s)
    flush_para()
    return "\n".join(blocks)

def _inline(text):
    """본문 안 강조: **굵게**, *기울임*, [링크텍스트](주소)"""
    text = _esc(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\)]+)\)',
                  r'<a class="inline-link" href="\2">\1</a>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    return text

def parse_post(path, idx):
    with open(path, encoding="utf-8") as f:
        content = f.read()

    if "---" not in content:
        raise ValueError(f"{os.path.basename(path)}: '---' 구분선이 없습니다")

    head_raw, body_raw = content.split("---", 1)

    meta = {}
    for line in head_raw.strip().split("\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()

    required = ["제목", "카테고리"]
    for r in required:
        if r not in meta:
            raise ValueError(f"{os.path.basename(path)}: '{r}' 항목이 없습니다")

    cat = meta["카테고리"].strip()
    if cat not in CAT_SLUG:
        raise ValueError(f"{os.path.basename(path)}: 카테고리는 영화/미술/문화/에세이 중 하나여야 합니다 (입력: {cat})")

    # slug: 파일명(확장자 제외)이 영문이면 사용, 아니면 post 번호
    fname = os.path.splitext(os.path.basename(path))[0]
    if re.match(r'^[a-zA-Z0-9_-]+$', fname):
        slug = fname
    else:
        slug = f"post-{idx:03d}"

    series_val = meta.get("연재", "없음").strip()
    if series_val in ("없음", "none", "", "-"):
        series_val = None

    trending_val = meta.get("주목", "아니오").strip().lower() in ("예", "yes", "true", "o")

    tags = [t.strip() for t in meta.get("태그", "").split(",") if t.strip()]

    return {
        "slug": slug,
        "cat": cat,
        "section": meta.get("섹션", "크리티크").strip(),
        "cat_sub": meta.get("섹션", "크리티크").strip(),
        "title": meta["제목"].strip(),
        "dek": meta.get("부제", "").strip(),
        "author": meta.get("글쓴이", "준혁").strip(),
        "date": meta.get("날짜", "2025.01.01").strip(),
        "read": meta.get("읽는시간", "5분").strip(),
        "img": meta.get("대표이미지", "https://images.unsplash.com/photo-1485846234645-a62644f84728?w=1200&q=80").strip(),
        "tags": tags,
        "series": series_val,
        "trending": trending_val,
        "body": parse_body(body_raw.strip()),
        "_source": "post",
    }

def parse_md_post(path, idx):
    """Decap CMS가 저장하는 마크다운 frontmatter(.md) 형식을 읽습니다.
    형식:
      ---
      title: 제목
      cat: 영화
      ...
      ---
      본문(마크다운)
    """
    with open(path, encoding="utf-8") as f:
        content = f.read()

    fm = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', content, re.S)
    if not fm:
        raise ValueError(f"{os.path.basename(path)}: frontmatter 형식이 아닙니다")

    head_raw, body_md = fm.group(1), fm.group(2)

    meta = {}
    cur_list = None
    for line in head_raw.split("\n"):
        if re.match(r'^\s*-\s+', line) and cur_list is not None:
            meta[cur_list].append(line.strip()[1:].strip().strip('"\''))
            continue
        m = re.match(r'^(\w+):\s*(.*)$', line)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if v == "":
                cur_list = k
                meta[k] = []
            else:
                cur_list = None
                meta[k] = v.strip('"\'')

    cat = meta.get("cat", "").strip()
    if cat not in CAT_SLUG:
        raise ValueError(f"{os.path.basename(path)}: 카테고리 오류 ({cat})")

    fname = os.path.splitext(os.path.basename(path))[0]
    slug = meta.get("slug", fname) or fname

    series_val = meta.get("series", "").strip()
    if series_val in ("", "없음", "none", "-"):
        series_val = None

    trending_val = str(meta.get("trending", "false")).lower() in ("true", "예", "yes")
    tags = meta.get("tags", []) if isinstance(meta.get("tags"), list) else \
           [t.strip() for t in str(meta.get("tags", "")).split(",") if t.strip()]

    section = meta.get("section", "크리티크").strip()

    return {
        "slug": slug,
        "cat": cat,
        "section": section,
        "cat_sub": section,
        "title": meta.get("title", "제목 없음").strip(),
        "dek": meta.get("dek", "").strip(),
        "author": meta.get("author", "준혁").strip(),
        "date": meta.get("date", "2025.01.01").strip(),
        "read": meta.get("read", "5분").strip(),
        "img": meta.get("img", "https://images.unsplash.com/photo-1485846234645-a62644f84728?w=1200&q=80").strip(),
        "tags": tags,
        "series": series_val,
        "trending": trending_val,
        "body": parse_body(_md_to_text(body_md.strip())),
        "_source": "cms",
    }

def _md_to_text(md):
    """CMS 마크다운을 우리 본문 변환기가 읽는 형식으로 살짝 정리.
    (마크다운 이미지 ![](url) → [이미지: url] 으로 변환)
    """
    md = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'[이미지: \2 | \1]', md)
    return md

def load_posts():
    """posts/ 폴더의 모든 글(.txt 와 .md)을 읽어 반환"""
    if not os.path.isdir(POSTS_DIR):
        return []
    posts = []
    files = sorted([f for f in os.listdir(POSTS_DIR)
                    if (f.endswith(".txt") or f.endswith(".md")) and not f.startswith("_")])
    for i, fn in enumerate(files, 1):
        path = os.path.join(POSTS_DIR, fn)
        try:
            if fn.endswith(".md"):
                posts.append(parse_md_post(path, i))
            else:
                posts.append(parse_post(path, i))
        except Exception as e:
            print(f"  ⚠ 글 변환 실패: {fn} — {e}")
    return posts

if __name__ == "__main__":
    ps = load_posts()
    print(f"posts/ 에서 {len(ps)}편 읽음:")
    for p in ps:
        print(f"  - [{p['cat']}/{p['section']}] {p['title']} (slug: {p['slug']})")
