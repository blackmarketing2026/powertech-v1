#!/usr/bin/env python3
"""
FunnelCockpit JSON -> Static HTML Converter
Converts funnel-BFsfAHAQi8vh8Ns6J.json into a complete static website.
"""

import json
import os
import re
import sys
import hashlib
import shutil
from pathlib import Path
from urllib.parse import unquote, urlparse

BASE_DIR = Path(__file__).parent
JSON_FILE = BASE_DIR / "funnel-BFsfAHAQi8vh8Ns6J.json"
OUTPUT_DIR = BASE_DIR / "dist"

BRANDING = {
    "0": "rgb(126, 62, 152)",
    "1": "#6E5283",
    "2": "rgb(222, 206, 224)",
    "3": "#fff",
}

FONT_FAMILIES = ["Red Hat Display", "Caveat"]

# Pages to skip (test/internal/deleted)
SKIP_SLUGS = {"tes2", "savethedate"}

# Build page ID -> slug map
ID_TO_SLUG = {}
SLUG_BY_NAME = {}
ALL_PAGES = []


IMAGE_URL_RE = re.compile(r'https?://[^"\s,}\\<>]+', re.IGNORECASE)
IMAGE_EXT_RE = re.compile(r'\.(?:png|jpg|jpeg|gif|webp|svg|ico)(?:\?|$)', re.IGNORECASE)


def resolve_branding(value):
    if not isinstance(value, str):
        return value
    m = re.match(r"branding:(\d)", str(value))
    if m:
        return BRANDING.get(m.group(1), value)
    return value


def css_value(key, value):
    value = resolve_branding(value)
    if value is None or value == "":
        return None
    px_props = {
        "fontSize", "lineHeight", "marginTop", "marginBottom", "marginLeft",
        "marginRight", "paddingTop", "paddingBottom", "paddingLeft",
        "paddingRight", "borderRadius", "borderWidth", "letterSpacing",
        "top", "bottom", "left", "right", "width", "height", "maxWidth",
        "minHeight", "gap",
    }
    camel_to_kebab = re.sub(r"([A-Z])", lambda m: "-" + m.group(1).lower(), key)
    # Remove vendor prefix handling for Webkit/Moz/Ms
    if key.startswith(("Webkit", "Moz", "Ms")):
        camel_to_kebab = "-" + re.sub(r"([A-Z])", lambda m: "-" + m.group(1).lower(), key).lower()

    if isinstance(value, (int, float)) and key in px_props:
        if key == "lineHeight" and value < 5:
            return (camel_to_kebab, str(value))
        return (camel_to_kebab, f"{value}px")
    if isinstance(value, str) and value.endswith("px"):
        return (camel_to_kebab, value)
    return (camel_to_kebab, str(value))


def style_to_css(style_dict, skip_keys=None):
    if not style_dict:
        return ""
    parts = []
    skip = skip_keys or set()
    for k, v in style_dict.items():
        if k in skip or k in ("chosen", "selected", "templateSelected"):
            continue
        if k in ("backgroundImage",):
            v = resolve_branding(v)
            img_path = image_url_to_local(v)
            parts.append(f"background-image: url('{img_path}')")
            continue
        if k in ("backgroundSize", "backgroundPosition", "backgroundRepeat", "backgroundAttachment"):
            result = css_value(k, v)
            if result:
                parts.append(f"{result[0]}: {result[1]}")
            continue
        result = css_value(k, v)
        if result and result[1] and result[1] != "None":
            parts.append(f"{result[0]}: {result[1]}")
    return "; ".join(parts)


def image_url_to_local(url):
    if not url or not isinstance(url, str):
        return ""
    if not url.startswith("http"):
        return url
    filename = image_filename(url)
    return f"assets/images/{filename}"


def image_filename(url):
    parsed = urlparse(url.rstrip("\\"))
    filename = Path(unquote(parsed.path)).name
    return filename or hashlib.md5(url.encode("utf-8")).hexdigest()


def is_image_url(url):
    if not isinstance(url, str) or not url.startswith("http"):
        return False
    return bool(
        IMAGE_EXT_RE.search(url)
        or "/upload/" in url
        or "/assets/img/" in url
        or "/assets/images/" in url
    )


def should_skip_image_url(url):
    return "row-templates" in url or "screenshot" in url


def collect_image_urls(data):
    urls = set()
    def walk(value):
        if isinstance(value, str):
            for m in IMAGE_URL_RE.finditer(value):
                url = m.group(0).rstrip("\\")
                if is_image_url(url) and not should_skip_image_url(url):
                    urls.add(url)
        elif isinstance(value, dict):
            for nested in value.values():
                walk(nested)
        elif isinstance(value, list):
            for nested in value:
                walk(nested)

    walk(data)
    return urls


def rewrite_image_urls(html):
    if not html:
        return html
    return IMAGE_URL_RE.sub(
        lambda m: image_url_to_local(m.group(0)) if is_image_url(m.group(0)) and not should_skip_image_url(m.group(0)) else m.group(0),
        html,
    )


def slug_to_path(slug):
    if not slug or slug == "":
        return "index.html"
    return f"{slug}.html"


def page_url(page):
    slug = page.get("slug", "")
    if not slug:
        return "index.html"
    if page.get("blogArticle"):
        return f"blog-{slug}.html"
    if page.get("blogMainPage"):
        return "blog.html"
    return slug_to_path(slug)


def page_id_to_url(page_id):
    if page_id not in ID_TO_SLUG:
        return None
    page = next((p for p in ALL_PAGES if p.get("_id") == page_id), None)
    return page_url(page) if page else slug_to_path(ID_TO_SLUG[page_id])


def rewrite_internal_links(html):
    if not html:
        return html
    # Rewrite FunnelCockpit internal URLs
    html = re.sub(
        r'href="https?://(?:www\.|ads\.)?powertech-performance\.(?:de|com)/([^"]*)"',
        lambda m: f'href="{path_to_flat_url(m.group(1))}"',
        html,
    )
    html = re.sub(
        r'href="/([^"#?][^"]*)"',
        lambda m: f'href="{path_to_flat_url(m.group(1))}"'
        if not m.group(1).startswith(("assets/", "/")) else m.group(0),
        html,
    )
    # Rewrite relative links that are just /slug
    # Keep anchor links (#) and external links unchanged
    return rewrite_image_urls(html)


def path_to_flat_url(path):
    path = (path or "").split("#", 1)
    base = path[0].split("?", 1)[0].strip("/")
    suffix = ""
    if len(path) > 1:
        suffix = "#" + path[1]
    if not base:
        return "index.html" + suffix
    if base.startswith("blog/"):
        slug = base.split("/", 1)[1].strip("/")
        return f"blog-{slug}.html{suffix}" if slug else f"blog.html{suffix}"
    return f"{base}.html{suffix}"


def render_element(elem, page, depth=0):
    etype = elem.get("type", "")
    eid = elem.get("id", "")
    style = style_to_css(elem.get("style", {}))
    style_attr = f' style="{style}"' if style else ""

    if etype == "editor":
        content = elem.get("content", "")
        content = rewrite_internal_links(content)
        # Replace FunnelCockpit image URLs in content
        content = re.sub(
            r'(https://static\.funnelcockpit\.com/upload/[^\s"\'<>]+)',
            lambda m: image_url_to_local(m.group(1)),
            content,
        )
        return f'<div class="fc-editor"{style_attr}>{content}</div>\n'

    elif etype == "image":
        img_url = elem.get("content", "")
        local_path = image_url_to_local(img_url)
        alt = elem.get("description", "")
        link_url = elem.get("url", "")
        link_target = elem.get("linkTarget", "")
        img_style = style_to_css(elem.get("imageStyle", {}))
        img_style_attr = f' style="{img_style}"' if img_style else ""
        img_tag = f'<img src="{local_path}" alt="{alt}" loading="lazy" class="fc-image"{img_style_attr}>'
        if link_url:
            link_url = rewrite_link_url(link_url)
            target_attr = f' target="{link_target}"' if link_target else ""
            return f'<div{style_attr}><a href="{link_url}"{target_attr}>{img_tag}</a></div>\n'
        return f'<div{style_attr}>{img_tag}</div>\n'

    elif etype == "button":
        text = elem.get("buttonContent", "")
        desc = elem.get("buttonDescription", "")
        icon = elem.get("icon", "")
        btn_style = style_to_css(elem.get("buttonStyle", {}))
        btn_target = elem.get("buttonTarget", "")
        url = elem.get("url", "")
        link_target = elem.get("linkTarget", "")
        page_id = elem.get("funnelPageId", "")

        if btn_target == "page" and page_id:
            resolved = page_id_to_url(page_id)
            url = resolved if resolved else url or "#"
        elif btn_target == "url" and url:
            url = rewrite_link_url(url)
        elif btn_target == "form":
            url = "#"
        else:
            url = rewrite_link_url(url) if url else "#"

        target_attr = f' target="{link_target}"' if link_target else ""
        icon_html = f'<i class="{icon}"></i> ' if icon else ""
        desc_html = ""
        if desc:
            desc_style = style_to_css(elem.get("buttonDescriptionStyle", {}))
            desc_html = f'<span class="btn-desc" style="{desc_style}">{desc}</span>'
        return f'<div{style_attr}><a href="{url}" class="fc-btn" style="{btn_style}"{target_attr}>{icon_html}{text}{desc_html}</a></div>\n'

    elif etype == "navigation":
        nav_items = elem.get("navItems", [])
        items_html = ""
        for item in nav_items:
            text = item.get("text", "")
            url = item.get("url", "")
            icon = item.get("icon", "")
            page_id = item.get("funnelPageId", "")
            target = item.get("target", "")

            resolved = None
            if page_id and page_id != "none":
                resolved = page_id_to_url(page_id)
            if resolved:
                url = resolved
            elif url:
                url = rewrite_link_url(url)
            else:
                # Try to guess from text
                slug_guess = SLUG_BY_NAME.get(text.strip().lower(), "")
                url = slug_to_path(slug_guess) if slug_guess else "#"

            target_attr = f' target="{target}"' if target else ""
            icon_html = f'<i class="{icon}"></i> ' if icon else ""
            items_html += f'<li><a href="{url}"{target_attr}>{icon_html}{text}</a></li>\n'

        return f'''<nav class="fc-nav"{style_attr}>
<button class="nav-toggle" aria-label="Menu"><span class="nav-bar"></span><span class="nav-bar"></span><span class="nav-bar"></span></button>
<ul class="nav-items">{items_html}</ul>
</nav>\n'''

    elif etype == "list":
        items = elem.get("listItems", [])
        items_html = ""
        for item in items:
            content = item.get("content", "")
            icon = item.get("listIcon", "") or elem.get("listIcon", "fas fa-check")
            icon_color = resolve_branding(item.get("color", "")) or resolve_branding(
                elem.get("iconStyle", {}).get("color", "")
            )
            icon_size = item.get("iconSize", "") or elem.get("iconStyle", {}).get("fontSize", "")
            icon_style = f' style="color:{icon_color};font-size:{icon_size}px"' if icon_color else ""
            items_html += f'<li><i class="{icon}"{icon_style}></i> <span>{content}</span></li>\n'
        return f'<ul class="fc-list"{style_attr}>{items_html}</ul>\n'

    elif etype == "icon":
        icon = elem.get("icon", "")
        icon_style = style_to_css(elem.get("iconStyle", {}))
        icon_style_attr = f' style="{icon_style}"' if icon_style else ""
        return f'<div class="fc-icon-wrap"{style_attr}><i class="{icon}"{icon_style_attr}></i></div>\n'

    elif etype == "accordion":
        items = elem.get("accordionItems", [])
        content_style = style_to_css(elem.get("contentStyle", {}))
        icon = elem.get("icon", "fa fa-angle-right")
        items_html = ""
        for idx, item in enumerate(items):
            title = escape_html(item.get("title", ""))
            content = rewrite_internal_links(item.get("content", ""))
            open_attr = " open" if idx == 0 else ""
            items_html += (
                f'<details class="fc-accordion-item"{open_attr}>'
                f'<summary><span>{title}</span><i class="{icon}"></i></summary>'
                f'<div class="fc-accordion-content" style="{content_style}">{content}</div>'
                f'</details>\n'
            )
        return f'<div class="fc-accordion"{style_attr}>{items_html}</div>\n'

    elif etype == "form":
        return f'''<div class="fc-contact-box"{style_attr}>
<p class="fc-contact-title">Jetzt Kontakt aufnehmen</p>
<a href="tel:+491737373574" class="fc-contact-btn fc-contact-phone"><i class="fas fa-phone"></i> +49 173 7373574</a>
<a href="https://wa.me/491737373574" target="_blank" class="fc-contact-btn fc-contact-whatsapp"><i class="fab fa-whatsapp"></i> WhatsApp schreiben</a>
<a href="mailto:info@powertech-performance.com" class="fc-contact-btn fc-contact-email"><i class="fas fa-envelope"></i> E-Mail senden</a>
</div>\n'''

    elif etype == "html":
        content = elem.get("content", "")
        content = rewrite_internal_links(content)
        return f'<div class="fc-html"{style_attr}>{content}</div>\n'

    elif etype == "spacing":
        height = elem.get("style", {}).get("height", 30)
        if isinstance(height, (int, float)):
            height = f"{height}px"
        return f'<div class="fc-spacing" style="height:{height}"></div>\n'

    elif etype == "contentBox":
        inner_html = render_rows(elem.get("rows", []), page, depth + 1)
        # Also check for direct elements
        for sub_elem in elem.get("elements", []):
            inner_html += render_element(sub_elem, page, depth + 1)
        box_style = style_to_css(elem.get("style", {}))
        return f'<div class="fc-content-box" style="{box_style}">{inner_html}</div>\n'

    elif etype == "countdownTime":
        return '<div class="fc-countdown"><!-- TODO: Countdown Timer --></div>\n'

    elif etype == "blogArticle":
        return render_blog_article(page, style_attr)

    elif etype == "blogArticleList":
        return render_blog_list()

    elif etype == "blogMoreArticles":
        return render_more_blog_articles(page)

    elif etype == "legalPage":
        return ""

    return f'<!-- Unknown element type: {etype} -->\n'


def render_blog_article(page, style_attr=""):
    title = page.get("blogArticleTitle") or page.get("title") or page.get("name", "")
    content = page.get("blogArticleContent") or ""
    content = rewrite_internal_links(content)
    content = re.sub(
        r'(https://static\.funnelcockpit\.com/upload/[^\s"\'<>]+)',
        lambda m: image_url_to_local(m.group(1)),
        content,
    )
    share_image = image_url_to_local(page.get("shareImage", ""))
    image_html = f'<img class="blog-article-hero" src="{share_image}" alt="{escape_html(title)}" loading="lazy">\n' if share_image else ""
    return f'''<article class="blog-article"{style_attr}>
<h1>{escape_html(title)}</h1>
{image_html}
<div class="blog-article-content">
{content}
</div>
</article>\n'''


def render_more_blog_articles(current_page, limit=3):
    articles = [
        p for p in ALL_PAGES
        if p.get("blogArticle") and not p.get("markedForDeletion") and p.get("_id") != current_page.get("_id")
    ]
    articles.sort(key=lambda p: p.get("createdAt", ""), reverse=True)
    seen_titles = set()
    unique_articles = []
    for a in articles:
        t = (a.get("title") or a.get("blogArticleTitle") or "").strip().lower()
        if t not in seen_titles:
            seen_titles.add(t)
            unique_articles.append(a)
        if len(unique_articles) >= limit:
            break
    html = '<div class="blog-more-list">\n'
    for article in unique_articles:
        title = article.get("title") or article.get("blogArticleTitle") or article.get("name", "")
        desc = article.get("description", "")
        html += f'''<article class="blog-more-card">
<a href="{page_url(article)}">
<strong>{escape_html(title)}</strong>
<span>{escape_html(desc[:120])}{"..." if len(desc) > 120 else ""}</span>
</a>
</article>\n'''
    html += '</div>\n'
    return html


def render_blog_list():
    blog_articles = [p for p in ALL_PAGES if p.get("blogArticle") and not p.get("markedForDeletion")]
    # Sort by createdAt descending
    blog_articles.sort(key=lambda p: p.get("createdAt", ""), reverse=True)

    html = '<div class="blog-list">\n'
    for article in blog_articles:
        slug = article.get("slug", "")
        title = article.get("title", article.get("name", ""))
        desc = article.get("description", "")
        created = article.get("createdAt", "")[:10]

        # Try to find a preview image from the article's rows
        preview_img = find_first_image(article)
        img_html = ""
        if preview_img:
            local = image_url_to_local(preview_img)
            img_html = f'<img src="{local}" alt="{title}" loading="lazy" class="blog-thumb">'

        html += f'''<article class="blog-card">
<a href="{page_url(article)}">
{img_html}
<div class="blog-card-content">
<h2>{title}</h2>
<p class="blog-date">{created}</p>
<p class="blog-excerpt">{desc[:160]}{"..." if len(desc) > 160 else ""}</p>
</div>
</a>
</article>\n'''
    html += "</div>\n"
    return html


def find_first_image(page):
    for row in page.get("rows", []):
        for col in row.get("cols", []):
            for elem in col.get("elements", []):
                if elem.get("type") == "image":
                    return elem.get("content", "")
                if elem.get("type") == "contentBox":
                    for sub_row in elem.get("rows", []):
                        for sub_col in sub_row.get("cols", []) if isinstance(sub_row, dict) else []:
                            for sub_elem in sub_col.get("elements", []):
                                if sub_elem.get("type") == "image":
                                    return sub_elem.get("content", "")
    return ""


def rewrite_link_url(url):
    if not url:
        return "#"
    # Fix FunnelCockpit bug: /https://... URLs
    url = re.sub(r"^/+(https?://)", r"\1", url)
    # Keep anchors, tel, mailto, external
    if url.startswith(("#", "tel:", "mailto:", "javascript:")):
        return url
    if url.startswith("https://wa.me/"):
        return url
    # Rewrite FunnelCockpit internal URLs
    m = re.match(r"https?://(?:www\.|ads\.)?powertech-performance\.(?:de|com)/([^?#]*)", url)
    if m:
        return path_to_flat_url(m.group(1))
    # External URLs stay as-is
    if url.startswith("http"):
        return url
    if url.startswith("/"):
        return path_to_flat_url(url)
    return url


def render_rows(rows, page, depth=0):
    html = ""
    for row in rows:
        if not isinstance(row, dict):
            continue
        row_id = row.get("id", "")
        row_style = row.get("style", {})
        inner_style = row.get("innerStyle", {})
        hidden_mobile = row.get("hiddenMobile", False)
        hidden_desktop = row.get("hiddenDesktop", False)
        cols = row.get("cols", [])

        classes = ["fc-row"]
        if hidden_mobile:
            classes.append("hidden-mobile")
        if hidden_desktop:
            classes.append("hidden-desktop")

        row_css = style_to_css(row_style)
        row_id_attr = f' id="row-{row_id}"' if row_id else ""
        row_style_attr = f' style="{row_css}"' if row_css else ""
        inner_css = style_to_css(inner_style)
        inner_style_attr = f' style="{inner_css}"' if inner_css else ""

        col_html = ""
        total_size = sum(c.get("size", 12) for c in cols if isinstance(c, dict))
        for col in cols:
            if not isinstance(col, dict):
                continue
            size = col.get("size", 12)
            col_style = style_to_css(col.get("style", {}))
            col_style_attr = f' style="{col_style}"' if col_style else ""
            width_pct = round(size / total_size * 100, 2) if total_size > 0 else 100

            elements_html = ""
            for elem in col.get("elements", []):
                elements_html += render_element(elem, page, depth)

            col_html += f'<div class="fc-col" style="flex:0 0 {width_pct}%;max-width:{width_pct}%{"; " + col_style if col_style else ""}">{elements_html}</div>\n'

        html += f'<section class="{" ".join(classes)}"{row_id_attr}{row_style_attr}>\n<div class="fc-container"{inner_style_attr}>\n<div class="fc-row-inner">\n{col_html}</div>\n</div>\n</section>\n'

    return html


def generate_page_html(page, is_blog_article=False):
    slug = page.get("slug", "")
    title = page.get("title", page.get("name", "Powertech Performance"))
    description = page.get("description", "")
    favicon = page.get("favicon", "")
    custom_styles = page.get("customStyles", "")
    header_codes = page.get("headerCodes", "")
    footer_codes = page.get("footerCodes", "")
    branding = page.get("brandingColors", BRANDING)

    # Resolve custom styles branding references
    if custom_styles:
        for k, v in branding.items():
            custom_styles = custom_styles.replace(f"branding:{k}", resolve_branding(v))

    # Calculate depth for relative paths
    if is_blog_article:
        css_path = "assets/css/style.css"
        js_path = "assets/js/main.js"
    else:
        css_path = "assets/css/style.css"
        js_path = "assets/js/main.js"

    favicon_path = image_url_to_local(favicon) if favicon else "assets/images/2afdc82158bb2cfffa76aee5a70883d7.png"

    page_style = page.get("style", {})
    body_css = style_to_css(page_style)

    # Render rows
    body_html = render_rows(page.get("rows", []), page)

    # Clean header/footer codes - remove FunnelCockpit tracking scripts
    header_codes = clean_tracking_scripts(header_codes)
    footer_codes = clean_tracking_scripts(footer_codes)

    canonical_url = slug_to_path(slug)
    canonical_url = page_url(page)

    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape_html(title)}</title>
<meta name="description" content="{escape_html(description)}">
<link rel="canonical" href="{canonical_url}">
<link rel="icon" href="{favicon_path}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@400;700&family=Red+Hat+Display:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<link rel="stylesheet" href="{css_path}">
{header_codes}
{f'<style>{custom_styles}</style>' if custom_styles else ''}
</head>
<body style="{body_css}">
{body_html}
<script src="{js_path}"></script>
{footer_codes}
</body>
</html>"""
    html = cleanup_placeholders(html)
    return html


def cleanup_placeholders(html):
    html = re.sub(
        r'<strong[^>]*>\[XX\]\s* ?\s*€</strong>',
        '<strong>Preis auf Anfrage</strong>',
        html,
    )
    html = re.sub(r'\[XX\]\s*€', 'Preis auf Anfrage', html)
    html = re.sub(
        r'<p>Das hier ist dein Text, hier kannst du deine Verkaufsargumente platzieren[^<]*</p>',
        '',
        html,
    )
    html = re.sub(
        r'<div class="fc-editor"[^>]*><p>Das hier ist dein Text[^<]*</p></div>',
        '',
        html,
    )
    html = html.replace('Bejamin lemmer', 'Benjamin Lemmer')
    html = html.replace('Bejamin Lemmer', 'Benjamin Lemmer')
    return html


def clean_tracking_scripts(code):
    if not code:
        return ""
    # Remove FunnelCockpit specific tracking/scripts
    code = re.sub(r'<script[^>]*funnelcockpit[^>]*>.*?</script>', '', code, flags=re.DOTALL | re.IGNORECASE)
    code = re.sub(r'<script[^>]*fcpit[^>]*>.*?</script>', '', code, flags=re.DOTALL | re.IGNORECASE)
    return code.strip()


def escape_html(text):
    if not text:
        return ""
    return text.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def write_page(page, output_dir):
    slug = page.get("slug", "")
    is_blog = page.get("blogArticle", False)
    is_blog_main = page.get("blogMainPage", False)
    deleted = page.get("markedForDeletion", False)

    if deleted or slug in SKIP_SLUGS:
        return None

    html = generate_page_html(page, is_blog_article=is_blog)

    if is_blog:
        page_path = output_dir / f"blog-{slug}.html"
    elif is_blog_main:
        page_path = output_dir / "blog.html"
    elif slug == "":
        page_path = output_dir / "index.html"
    else:
        page_path = output_dir / f"{slug}.html"

    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(html, encoding="utf-8")

    return {
        "slug": slug,
        "title": page.get("title", page.get("name", "")),
        "type": "blog" if is_blog else ("blog-main" if is_blog_main else "page"),
        "path": str(page_path.relative_to(output_dir)),
        "has_form": page.get("hasForm", False),
        "indexable": page.get("indexable", False),
    }


def build():
    global ID_TO_SLUG, ALL_PAGES

    print("Loading JSON...")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    ALL_PAGES = data["funnelPages"]

    # Build ID -> slug map and name -> slug map
    for p in ALL_PAGES:
        ID_TO_SLUG[p["_id"]] = p.get("slug", "")
        name = p.get("name", "").strip().lower()
        if name and p.get("slug"):
            SLUG_BY_NAME[name] = p["slug"]

    # Collect image URLs
    print("Collecting image URLs...")
    image_urls = collect_image_urls(data)
    for json_path in BASE_DIR.rglob("*.json"):
        if OUTPUT_DIR in json_path.parents or json_path == JSON_FILE:
            continue
        try:
            extra_data = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        image_urls.update(collect_image_urls(extra_data))
    print(f"Found {len(image_urls)} unique image URLs")

    # Create output directories
    print("Creating directory structure...")
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    (OUTPUT_DIR / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "assets" / "images").mkdir(parents=True, exist_ok=True)

    # Copy hand-authored assets into the distributable structure.
    shutil.copy2(BASE_DIR / "assets" / "css" / "style.css", OUTPUT_DIR / "assets" / "css" / "style.css")
    shutil.copy2(BASE_DIR / "assets" / "js" / "main.js", OUTPUT_DIR / "assets" / "js" / "main.js")

    # Generate pages
    print("Generating HTML pages...")
    generated = []
    for page in ALL_PAGES:
        result = write_page(page, OUTPUT_DIR)
        if result:
            generated.append(result)
            print(f"  Created: {result['path']} ({result['type']})")

    # Write image download list
    img_list_path = OUTPUT_DIR / "assets" / "images" / "image-download-list.md"
    with open(img_list_path, "w", encoding="utf-8") as f:
        f.write("# Image Download List\n\n")
        f.write("Run the download script or manually download these images:\n\n")
        for url in sorted(image_urls):
            filename = image_filename(url)
            f.write(f"- `{filename}`: {url}\n")

    # Write download script
    dl_script = OUTPUT_DIR / "download-images.py"
    with open(dl_script, "w", encoding="utf-8") as f:
        f.write('#!/usr/bin/env python3\n')
        f.write('"""Download all images from FunnelCockpit."""\n')
        f.write('import urllib.request\nimport os\nimport ssl\nimport sys\n\n')
        f.write('IMG_DIR = os.path.join(os.path.dirname(__file__), "assets", "images")\n')
        f.write('os.makedirs(IMG_DIR, exist_ok=True)\n\n')
        f.write('ctx = ssl.create_default_context()\n')
        f.write('ctx.check_hostname = False\n')
        f.write('ctx.verify_mode = ssl.CERT_NONE\n\n')
        f.write('IMAGES = [\n')
        for url in sorted(image_urls):
            filename = image_filename(url)
            f.write(f'    ("{url}", "{filename}"),\n')
        f.write(']\n\n')
        f.write('failed = []\n')
        f.write('for url, filename in IMAGES:\n')
        f.write('    dest = os.path.join(IMG_DIR, filename)\n')
        f.write('    if os.path.exists(dest):\n')
        f.write('        print(f"  Skip (exists): {filename}")\n')
        f.write('        continue\n')
        f.write('    try:\n')
        f.write('        print(f"  Downloading: {filename}...")\n')
        f.write('        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})\n')
        f.write('        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:\n')
        f.write('            data = resp.read()\n')
        f.write('        with open(dest, "wb") as out:\n')
        f.write('            out.write(data)\n')
        f.write('    except Exception as e:\n')
        f.write('        print(f"  FAILED: {filename} - {e}")\n')
        f.write('        failed.append((url, filename, str(e)))\n\n')
        f.write('fallback_logo = os.path.join(IMG_DIR, "28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png")\n')
        f.write('logo_dest = os.path.join(IMG_DIR, "logo.png")\n')
        f.write('if not os.path.exists(logo_dest) and os.path.exists(fallback_logo):\n')
        f.write('    import shutil\n')
        f.write('    shutil.copy2(fallback_logo, logo_dest)\n')
        f.write('    print("  Created fallback: logo.png")\n')
        f.write('    failed = [item for item in failed if item[1] != "logo.png"]\n\n')
        f.write('if failed:\n')
        f.write('    print(f"\\n{len(failed)} images failed to download:")\n')
        f.write('    for url, fn, err in failed:\n')
        f.write('        print(f"  {fn}: {err}")\n')
        f.write('    # Update the download list with failures\n')
        f.write('    with open(os.path.join(IMG_DIR, "image-download-list.md"), "a", encoding="utf-8") as f:\n')
        f.write('        f.write("\\n## Failed Downloads\\n\\n")\n')
        f.write('        for url, fn, err in failed:\n')
        f.write('            f.write(f"- `{fn}`: {url} (Error: {err})\\n")\n')
        f.write('else:\n')
        f.write('    print(f"\\nAll {len(IMAGES)} images downloaded successfully!")\n')

    print(f"\nGenerated {len(generated)} pages")
    print(f"Image download list: {img_list_path}")
    print(f"Image download script: {dl_script}")

    return generated, image_urls


if __name__ == "__main__":
    generated, image_urls = build()
    print("\nDone! Next steps:")
    print("1. Run: python dist/download-images.py")
    print("2. Deploy dist/ to your hosting provider")
