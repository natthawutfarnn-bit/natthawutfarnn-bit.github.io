"""Apply the portfolio design to the assembled GitHub Pages site."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import sys


THEME_CSS = Path(__file__).with_suffix(".css")
APP_JS = THEME_CSS.with_name("app.js")
PAGE_MOTION = THEME_CSS.with_name("page-motion.js")
PORTRAIT = THEME_CSS.with_name("farnform-portrait.webp")
BRAND_MARK = THEME_CSS.with_name("farnform-mark.png")
BRAND_NAME = "FARNFORM"
CLIENT_COPY_PREFIX = "export const clientCopy = "
COPY = {
    "farnformMenuLabel": ("เมนู", "Menu"),
    "graphiteHeroLabel": ("นักออกแบบกราฟิก", "Graphic Designer"),
    "graphiteHeroLine1": ("งานดีไซน์", "DESIGN"),
    "graphiteHeroLine2": ("ที่ทำให้คน", "WORTH"),
    "graphiteHeroLine3": ("หยุดมองตั้งแต่แรกเห็น", "CAPTIVATING AT FIRST SIGHT."),
    "graphiteHeroWork": ("ดูผลงาน", "Explore my work"),
    "graphiteSelectedWork": ("ผลงานคัดสรร", "Selected work"),
    "graphiteAboutTitle": ("รู้จักฟาน", "Meet Farn"),
    "graphiteServicesTitle": ("บริการออกแบบ", "Design services"),
    "graphiteVideoTitle": ("ผลงานวิดีโอ", "Video work"),
    "graphiteContactTitle": ("มาคุยเรื่องงานกัน", "Let’s talk design"),
    "graphiteSeeService": ("ดูรายละเอียดบริการ", "View service details"),
}

HEADER_BRAND = re.compile(r'<a class="brand"[^>]*>.*?</a>', re.S)
MOTION_BUTTON = re.compile(r'<button\b(?=[^>]*\bid="motion-toggle")[^>]*>.*?</button>', re.S)
MENU_TOGGLE = re.compile(r'<button\b(?=[^>]*\bid="menu-toggle")[^>]*>.*?</button>', re.S)
HEADER_END = re.compile(r'</header>(?=\s*<main\b)')
MENU_BUTTON = (
    '<button type="button" class="menu-toggle farnform-menu-button" id="menu-toggle" '
    'aria-controls="main-nav" aria-expanded="false" aria-label="เปิดเมนู">'
    '<b class="farnform-menu-label" data-i18n="farnformMenuLabel">เมนู</b>'
    '<i class="farnform-menu-glyph" aria-hidden="true"></i></button>'
)
MENU_BACKDROP = '<div class="farnform-menu-backdrop" aria-hidden="true"></div>'
OLD_ICONS = re.compile(r'<link\b(?=[^>]*\brel="(?:shortcut icon|icon|apple-touch-icon)")[^>]*>\s*')
SOUND_BUTTON = (
    '<button type="button" class="farnform-sound" id="nav-sound-toggle" '
    'aria-label="เสียงนำทาง" aria-pressed="true" hidden>'
    '<span class="farnform-sound-icon" aria-hidden="true"></span></button>'
)

NAV = re.compile(r"(<nav\b[^>]*>)(.*?)(</nav>)", re.S)
VIDEO_LINK = r'<a\b[^>]*\bhref="/videos/"[^>]*>.*?</a>'
HERO = re.compile(r'<section class="home-masthead"[^>]*>.*?</section>', re.S)
HOME_COLLECTION = re.compile(r'<section class="home-collection"[^>]*>.*?</section>', re.S)
HOME_PROCESS = re.compile(
    r'<section class="shell client-section"><h2[^>]+data-i18n="clientProcess"[^>]*>.*?</section>',
    re.S,
)
FOOTER_HEAD = re.compile(r'<div class="footer-head">.*?</div>\s*(?=<div class="footer-directory">)', re.S)
FOOTER = re.compile(r'<footer\b[^>]*\bid="site-footer"[^>]*>')
CASE_HEAD = re.compile(
    r'<section class="case-page shell">(\s*<div class="case-top">.*?)(?=<div class="case-layout">)',
    re.S,
)
PAGE_INTROS = {
    "work/index.html": "page-intro shell reveal",
    "services/index.html": "shell page-intro",
    "about/index.html": "shell client-section about-hero",
    "contact/index.html": "page-intro contact-intro shell reveal",
}
HOME_VIDEO = re.compile(r'<section class="home-video-entry\b[^>]*>.*?</section>', re.S)
HOME_SERVICES = re.compile(
    r'<section class="alternate"><div class="shell client-section">'
    r'<div class="section-heading"><h2[^>]+data-i18n="serviceIndex"[^>]*>.*?</section>',
    re.S,
)


def translate(copy, key, tag="span", attrs=""):
    text = escape(copy[key]["th"])
    return f'<{tag} data-i18n="{key}"{attrs}>{text}</{tag}>'


def home_hero(copy, revision):
    ticker_keys = ("cover", "editorial", "social", "slides")
    ticker = "".join(translate(copy, key) for key in ticker_keys)
    return f"""
<section class="graphite-hero" aria-labelledby="home-title">
  <div class="shell graphite-hero-layout">
    <div class="graphite-hero-copy">
      <p class="graphite-identity">
        <span>{BRAND_NAME}</span><span class="graphite-identity-divider" aria-hidden="true"></span>{translate(copy, "graphiteHeroLabel")}
      </p>
      <h1 id="home-title" class="graphite-headline">
        {translate(copy, "graphiteHeroLine1")}
        {translate(copy, "graphiteHeroLine2")}
        {translate(copy, "graphiteHeroLine3", attrs=' class="graphite-headline-accent"')}
      </h1>
      {translate(copy, "homeHeroDescription", "p", ' class="graphite-hero-description"')}
      <div class="graphite-hero-actions">
        <a class="button button-primary" href="/contact/" data-i18n="getInTouch">ติดต่อร่วมงาน</a>
        <a class="button button-outline" href="#selected-work" data-i18n="graphiteHeroWork">{escape(copy["graphiteHeroWork"]["th"])}</a>
      </div>
    </div>
    <figure class="farnform-portrait" data-hero-portrait>
      <div class="farnform-portrait-aura" aria-hidden="true"></div>
      <div class="farnform-portrait-depth">
        <img src="/assets/{PORTRAIT.name}?v={revision}" width="1122" height="1402"
             alt="ฟานกับแท็บเล็ตวาดภาพและอุปกรณ์ทำงานสร้างสรรค์" fetchpriority="high" decoding="async">
      </div>
    </figure>
  </div>
</section>
<div class="graphite-marquee" aria-hidden="true">
  <div class="graphite-marquee-track">
    <div class="graphite-marquee-copy">{ticker}</div><div class="graphite-marquee-copy">{ticker}</div>
  </div>
</div>"""


def service_preview(copy):
    services = []
    for index, anchor in enumerate(("covers", "editorial", "social")):
        title = translate(copy, f"serviceIndexRowTitle{index}")
        detail = translate(copy, f"serviceIndexRowBody{index}", "p", ' class="body-copy"')
        state = " open" if index == 0 else ""
        services.append(f"""
      <details name="portfolio-services"{state}>
        <summary>{title}</summary>
        {detail}
        <a class="text-link" href="/services/#{anchor}">{translate(copy, "graphiteSeeService")}</a>
      </details>""")
    return f"""
<section class="graphite-services" aria-labelledby="graphite-services-title">
  <div class="shell client-section graphite-services-layout">
    <div class="graphite-services-intro">
      {translate(copy, "graphiteServicesTitle", "h2", ' class="editorial-heading" id="graphite-services-title"')}
      <a class="button button-outline" href="/services/">{translate(copy, "navServices")}</a>
    </div>
    <div class="question-list graphite-service-list">{"".join(services)}</div>
  </div>
</section>"""


def remove_video_menu(match):
    links = re.sub(r"<li>" + VIDEO_LINK + r"</li>|" + VIDEO_LINK, "", match[2], flags=re.S)
    return match[1] + links + match[3]


def replace_once(pattern, replacement, html, context):
    html, count = pattern.subn(lambda _: replacement, html, count=1)
    if count != 1:
        raise ValueError(f"Could not find {context} in the assembled site")
    return html


def wrap_section(html, classes, wrapper):
    section = re.compile(rf'<section class="{re.escape(classes)}"[^>]*>.*?</section>', re.S)
    match = section.search(html)
    if not match:
        raise ValueError(f"Could not find section {classes}")
    return replace_once(section, wrap(match[0], wrapper), html, classes)


def wrap(content, classes):
    return f'<div class="{classes}">{content}</div>'


def split_footer(html):
    heading = FOOTER_HEAD.search(html)
    footer = FOOTER.search(html)
    if not heading or not footer:
        raise ValueError("Could not find the portfolio footer")
    contact_band = (
        '<section class="graphite-contact-band" aria-labelledby="footer-heading">'
        + wrap(heading[0].strip(), "shell graphite-contact-inner") + '</section>'
    )
    start = footer[0].replace('aria-labelledby="footer-heading"', '')
    html = html[:heading.start()] + html[heading.end():]
    return replace_once(FOOTER, contact_band + start, html, "portfolio footer")


def redesign_home(html, copy, revision):
    html = replace_once(HERO, home_hero(copy, revision), html, "home masthead")
    collection = HOME_COLLECTION.search(html)
    process = HOME_PROCESS.search(html)
    if not collection or not process:
        raise ValueError("Could not find the home portfolio collection or process")
    selected_work = collection[0].replace(
        '<span class="" data-i18n="homeSelectedWork">ผลงานออกแบบ</span>',
        translate(copy, "graphiteSelectedWork"),
        1,
    )
    html = HOME_COLLECTION.sub("", html, count=1)
    html = replace_once(HOME_SERVICES, service_preview(copy) + selected_work, html, "home services")
    html = replace_once(HOME_PROCESS, wrap(process[0], "graphite-white-band"), html, "home process")
    return HOME_VIDEO.sub("", html, count=1)


def apply_brand(html, revision):
    mark = f"/assets/{BRAND_MARK.name}?v={revision}"
    header = (
        f'<a class="brand farnform-brand" href="/" aria-label="{BRAND_NAME}">'
        f'<img class="farnform-mark" src="{mark}" width="38" height="38" alt="">'
        f'<span class="farnform-wordmark">{BRAND_NAME}</span></a>'
    )
    html = replace_once(HEADER_BRAND, header, html, "header brand")
    html = html.replace("Natthawut • Graphic Designer", f"{BRAND_NAME} | Graphic Design")
    html = re.sub(
        r'aria-label="Natthawut home">\s*Natthawut<span>\.</span>',
        f'aria-label="{BRAND_NAME}">{BRAND_NAME}',
        html,
    )
    icons = (
        f'<link rel="icon" type="image/png" sizes="192x192" href="{mark}">'
        f'<link rel="apple-touch-icon" href="{mark}">'
        f'<meta property="og:site_name" content="{BRAND_NAME}">'
    )
    html = OLD_ICONS.sub("", html)
    html = html.replace("</head>", icons + "</head>", 1)
    html = MOTION_BUTTON.sub(lambda match: match[0] + SOUND_BUTTON, html, count=1)
    return html


def apply_compact_menu(html):
    html = replace_once(MENU_TOGGLE, MENU_BUTTON, html, "compact menu button")
    return replace_once(HEADER_END, "</header>" + MENU_BACKDROP, html, "site header end")


def apply_theme(site):
    sources = {
        THEME_CSS: site / THEME_CSS.name,
        APP_JS: site / APP_JS.name,
        PAGE_MOTION: site / PAGE_MOTION.name,
        PORTRAIT: site / "assets" / PORTRAIT.name,
        BRAND_MARK: site / "assets" / BRAND_MARK.name,
    }
    files = {target: source.read_bytes() for source, target in sources.items()}
    revision = sha256(Path(__file__).read_bytes() + b"".join(files.values())).hexdigest()[:12]

    client_copy = site / "client-copy.js"
    data = client_copy.read_text(encoding="utf-8")
    copy = json.loads(data.removeprefix(CLIENT_COPY_PREFIX).rstrip().removesuffix(";"))
    copy.update({key: {"th": th, "en": en} for key, (th, en) in COPY.items()})

    localized_titles = {
        "about/index.html": ("<h1>About Farn.</h1>", "graphiteAboutTitle"),
        "services/index.html": ('<h1>Design<br><span class="soft-text">services.</span></h1>', "graphiteServicesTitle"),
        "contact/index.html": ('<h1>Let\'s talk<span class="accent-text">.</span></h1>', "graphiteContactTitle"),
    }
    pages = []
    for page in site.rglob("index.html"):
        html = page.read_text(encoding="utf-8")
        if '<body data-page="' not in html:
            continue
        relative = page.relative_to(site).as_posix()
        html = NAV.sub(remove_video_menu, html)
        html = apply_brand(html, revision)
        html = apply_compact_menu(html)
        html = re.sub(r'<meta name="theme-color" content="[^"]+">', '<meta name="theme-color" content="#1e1a18">', html)
        html = re.sub(r'<link rel="preload" href="/assets/fonts/sarabun-[^>]+>\s*', "", html)
        html = html.replace("/app.js?v=11", f"/app.js?v={revision}")
        html = html.replace("/page-motion.js?v=11", f"/page-motion.js?v={revision}")
        html = html.replace("</head>", f'<link rel="stylesheet" href="/portfolio-theme.css?v={revision}"></head>', 1)

        if relative == "index.html":
            html = redesign_home(html, copy, revision)
        elif relative in PAGE_INTROS:
            if relative in localized_titles:
                original, key = localized_titles[relative]
                html = html.replace(original, translate(copy, key, "h1"), 1)
            html = wrap_section(html, PAGE_INTROS[relative], "graphite-page-hero")
            if relative == "services/index.html":
                html = wrap_section(html, "shell service-list", "graphite-white-band")
            if relative == "about/index.html":
                examples = re.compile(
                    r'<section class="shell client-section"><h2[^>]+data-i18n="approachExample"[^>]*>.*?</section>',
                    re.S,
                )
                example = examples.search(html)
                if example:
                    html = replace_once(examples, wrap(example[0], "graphite-white-band"), html, "about examples")
            if relative == "contact/index.html":
                html = html.replace('class="header-contact" href="/contact/"', 'class="header-contact" href="/contact/" aria-current="page"', 1)
                contact = re.compile(
                    r'<section class="contact-options shell">.*?</aside>', re.S
                )
                options = contact.search(html)
                if options:
                    html = replace_once(contact, wrap(options[0], "graphite-white-band graphite-contact-options"), html, "contact options")
        elif relative == "videos/index.html":
            old_title = '<div class="section-heading"><h1 class="editorial-heading">Video work.</h1></div>'
            title = translate(copy, "graphiteVideoTitle", "h1")
            hero = wrap(wrap(title, "shell page-intro"), "graphite-page-hero")
            html = html.replace(old_title, "", 1)
            html = html.replace('<section class="motion-collection alternate">', hero + '<section class="motion-collection alternate">', 1)
        else:
            heading = CASE_HEAD.search(html)
            if heading:
                masthead = wrap(wrap(heading[1], "shell graphite-case-heading"), "graphite-page-hero")
                html = replace_once(CASE_HEAD, masthead + '<section class="case-page shell">', html, "project heading")
        html = split_footer(html)

        for nav in NAV.finditer(html):
            if re.search(VIDEO_LINK, nav[2], re.S):
                raise ValueError(f"Video navigation remains in {relative}")
        pages.append((page, html))

    if not pages:
        raise ValueError(f"No portfolio pages found in {site}")

    for target, content in files.items():
        target.write_bytes(content)
    client_copy.write_text(CLIENT_COPY_PREFIX + json.dumps(copy, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    app = site / "app.js"
    app.write_text(app.read_text(encoding="utf-8").replace("/client-copy.js?v=11", f"/client-copy.js?v={revision}"), encoding="utf-8")
    for page, html in pages:
        page.write_text(html, encoding="utf-8")
    print(f"Applied the portfolio theme to {len(pages)} pages.")


if __name__ == "__main__":
    apply_theme(Path(sys.argv[1]))
