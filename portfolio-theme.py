"""Apply the portfolio design to the assembled GitHub Pages site."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import sys


THEME_CSS = Path(__file__).with_suffix(".css")
CLIENT_COPY_PREFIX = "export const clientCopy = "
COPY = {
    "graphiteHeroLabel": ("นักออกแบบกราฟิก", "Graphic Designer"),
    "graphiteHeroLine1": ("งานดีไซน์", "DESIGN"),
    "graphiteHeroLine2": ("ที่ทำให้คน", "WORTH"),
    "graphiteHeroLine3": ("หยุดมอง", "A CLOSER LOOK."),
    "graphiteHeroWork": ("ดูผลงาน", "Explore my work"),
    "graphiteSelectedWork": ("ผลงานคัดสรร", "Selected work"),
    "graphiteAboutTitle": ("รู้จักฟาน", "Meet Farn"),
    "graphiteServicesTitle": ("บริการออกแบบ", "Design services"),
    "graphiteVideoTitle": ("ผลงานวิดีโอ", "Video work"),
    "graphiteContactTitle": ("มาคุยเรื่องงานกัน", "Let’s talk design"),
    "graphiteSeeService": ("ดูรายละเอียดบริการ", "View service details"),
}

PORTFOLIO_ROUTES = {
    "unlocking-your-via": "unlocking-your-via-new-small.webp",
    "hr-coaching": "hr-coaching-small.webp",
}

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


def home_hero(copy):
    ticker_keys = ("cover", "editorial", "social", "slides")
    ticker = "".join(translate(copy, key) for key in ticker_keys)
    return f"""
<section class="graphite-hero" aria-labelledby="home-title">
  <div class="shell graphite-hero-layout">
    <div class="graphite-hero-copy">
      <p class="graphite-identity">
        <span>Natthawut</span><span class="graphite-identity-divider" aria-hidden="true"></span>{translate(copy, "graphiteHeroLabel")}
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
    <figure class="graphite-showcase">
      <div class="graphite-showcase-stage">
        <a href="/work/hr-coaching/" class="graphite-poster graphite-poster-back">
          <img src="/assets/{PORTFOLIO_ROUTES["hr-coaching"]}" width="738" height="1040" alt="HR as Coach" decoding="async">
        </a>
        <a href="/work/unlocking-your-via/" class="graphite-poster graphite-poster-front">
          <img src="/assets/{PORTFOLIO_ROUTES["unlocking-your-via"]}" width="714" height="1040" alt="Unlocking Your VIA Character Strengths" fetchpriority="high">
        </a>
      </div>
      <figcaption>{translate(copy, "graphiteSelectedWork")}<span>VIA / HR AS COACH</span></figcaption>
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


def redesign_home(html, copy):
    html = replace_once(HERO, home_hero(copy), html, "home masthead")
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


def apply_theme(site):
    stylesheet = THEME_CSS.read_bytes()
    revision = sha256(stylesheet + Path(__file__).read_bytes()).hexdigest()[:12]
    for project, asset in PORTFOLIO_ROUTES.items():
        for required_file in (site / "work" / project / "index.html", site / "assets" / asset):
            if not required_file.is_file():
                raise FileNotFoundError(required_file)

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
        html = re.sub(r'<meta name="theme-color" content="[^"]+">', '<meta name="theme-color" content="#1e1a18">', html)
        html = re.sub(r'<link rel="preload" href="/assets/fonts/sarabun-[^>]+>\s*', "", html)
        html = html.replace("/app.js?v=11", f"/app.js?v={revision}")
        html = html.replace("</head>", f'<link rel="stylesheet" href="/portfolio-theme.css?v={revision}"></head>', 1)

        if relative == "index.html":
            html = redesign_home(html, copy)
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

    (site / "portfolio-theme.css").write_bytes(stylesheet)
    client_copy.write_text(CLIENT_COPY_PREFIX + json.dumps(copy, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    app = site / "app.js"
    app.write_text(app.read_text(encoding="utf-8").replace("/client-copy.js?v=11", f"/client-copy.js?v={revision}"), encoding="utf-8")
    for page, html in pages:
        page.write_text(html, encoding="utf-8")
    print(f"Applied the portfolio theme to {len(pages)} pages.")


if __name__ == "__main__":
    apply_theme(Path(sys.argv[1]))
