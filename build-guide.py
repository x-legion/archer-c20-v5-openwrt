#!/usr/bin/env python3
"""Build guide.html from GUIDE.md + GUIDE.bn.md (English default, Bangla on a toggle).

    python3 build-guide.py

One source of truth: edit the markdown files, rerun this, commit both.
"""
import html as html_mod
import pathlib
import re
import unicodedata

import markdown

LANGS = [
    {
        "code": "en",
        "src": pathlib.Path("GUIDE.md"),
        "label": "EN",
        "switch_name": "English",
        "fallback_title": "Flashing OpenWrt on a TP-Link Archer C20 v5",
        "kicker": "beginner's walkthrough · Archer C20 v5 only",
        "actions": (
            '<a class="btn btn-solid" href="tp_recovery.bin" download>Download the image</a>\n'
            '        <a class="btn btn-line" href="index.html">Back to the overview</a>'
        ),
        "download": "Download the image",
        "checksums": "Every checksum",
        "foot_btn": "Download the image",
    },
    {
        "code": "bn",
        "src": pathlib.Path("GUIDE.bn.md"),
        "label": "বাংলা",
        "switch_name": "বাংলা",
        "fallback_title": "TP-Link Archer C20 v5-এ OpenWrt ইনস্টল করার গাইড",
        "kicker": "শুরুদের জন্য ধাপে ধাপে গাইড · শুধু Archer C20 v5",
        "actions": (
            '<a class="btn btn-solid" href="tp_recovery.bin" download>ফাইল ডাউনলোড করুন</a>\n'
            '        <a class="btn btn-line" href="index.html">ওভারভিউ পেজে ফিরে যান</a>'
        ),
        "download": "ফাইল ডাউনলোড করুন",
        "checksums": "সব চেকসাম",
        "foot_btn": "ফাইল ডাউনলোড করুন",
    },
]


def github_slug(text: str) -> str:
    """The anchor GitHub generates for a heading (unicode-aware)."""
    text = html_mod.unescape(re.sub(r"<[^>]+>", "", text)).strip().lower()
    # GitHub keeps combining marks, so Bengali matras survive in the anchor
    kept = "".join(ch for ch in text
                   if ch.isalnum() or ch in " -_" or unicodedata.category(ch).startswith("M"))
    return kept.replace(" ", "-")


def add_heading_ids(body: str) -> str:
    def repl(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        return f'<{tag}{attrs} id="{github_slug(inner)}">{inner}</{tag}>'
    return re.sub(r"<(h[1-4])([^>]*)>(.*?)</\1>", repl, body, flags=re.S)


def prefix_ids(body: str, prefix: str) -> str:
    """Keep ids unique when two languages share a heading (windows-10--11 exists twice)."""
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    return body


def render(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = None
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        text = "\n".join(lines[1:])
    # the language cross-links at the top are redundant inside the page
    text = re.sub(r"^\*\*English\*\*.*\n", "", text, flags=re.M)
    text = re.sub(r"^\[English\]\(GUIDE\.md\).*\n", "", text, flags=re.M)
    # bare --- rules: the doc headings already draw their own rule
    text = re.sub(r"\n-{3,}\n", "\n", text)
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        output_format="html5",
    )
    body = add_heading_ids(body)
    if path.name.endswith(".bn.md"):
        body = prefix_ids(body, "bn-")
    return title, body


SHELL = """<!doctype html>
<html lang="en" data-type="product" data-radius="soft">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — tp_recovery.bin</title>
<meta name="description" content="Step-by-step walkthrough in English and Bangla: download the verified image, set a static address, run a TFTP server, hold reset, reach OpenWrt at 192.168.1.1.">
<meta name="page-type" content="product">
<meta name="site-kind" content="tech">
<meta name="theme-color" content="#eeeeeb">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:image" content="assets/share.png">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Funnel+Display:wght@400..700&family=Funnel+Sans:wght@400..600&family=DM+Mono:wght@400;500&family=Noto+Sans+Bengali:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
</head>
<body class="doc-page">
<a class="skip" href="#main">Skip to content</a>

<header class="bar">
  <a class="mark" href="index.html">tp_recovery<span>.bin</span></a>
  <div class="bar-tools">
    <nav class="bar-nav" aria-label="Sections">
      <a href="index.html#why">Inside</a>
      <a href="index.html#flash">Flash</a>
      <a href="index.html#file">Checksums</a>
      <a href="guide.html" aria-current="page">Guide</a>
    </nav>
    <div class="lang-switch" role="group" aria-label="Language / ভাষা">
      {switches}
    </div>
  </div>
  <a class="bar-gh" href="https://github.com/x-legion/archer-c20-v5-openwrt">
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38v-1.35c-2.22.48-2.69-1.07-2.69-1.07-.36-.92-.88-1.17-.88-1.17-.72-.49.05-.48.05-.48.8.06 1.22.82 1.22.82.71 1.21 1.85.86 2.3.66.07-.51.28-.86.5-1.06-1.77-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>
    <span>Repository</span>
  </a>
</header>

<main id="main" class="doc-main">
  <div class="wrap doc-wrap">
{heads}

    <div class="doc-grid">
{articles}
      <aside class="doc-aside" aria-label="The file">
        <p class="mono doc-aside-name">tp_recovery.bin</p>
        <p class="doc-aside-meta">6,029,627 bytes · OpenWrt 24.10.8</p>
        <p class="mono doc-aside-md5">md5 399e7e56b4edd3ea467a90462f7b32d0</p>
        <a class="btn btn-solid" href="tp_recovery.bin" download><span data-lang="en">Download the image</span><span data-lang="bn" hidden>ফাইল ডাউনলোড করুন</span></a>
        <a class="link-u doc-aside-link" href="index.html#file"><span data-lang="en">Every checksum</span><span data-lang="bn" hidden>সব চেকসাম</span></a>
        <p class="doc-aside-raw"><a class="link-u" href="https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8"><span data-lang="en">Also on the release page</span><span data-lang="bn" hidden>রিলিজ পেজেও আছে</span></a></p>
        <p class="doc-aside-raw mono"><a class="link-u" href="GUIDE.md">GUIDE.md</a> · <a class="link-u" href="GUIDE.bn.md">GUIDE.bn.md</a></p>
      </aside>
    </div>

    <div class="doc-foot">
      <a class="btn btn-solid" href="tp_recovery.bin" download><span data-lang="en">Download the image</span><span data-lang="bn" hidden>ফাইল ডাউনলোড করুন</span></a>
      <a class="link-u" href="https://github.com/x-legion/archer-c20-v5-openwrt">Repository</a>
      <a class="link-u" href="index.html">Overview</a>
    </div>
  </div>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <p data-lang="en">Image built from <a class="link-u" href="https://downloads.openwrt.org/releases/24.10.8/targets/ramips/mt76x8/">OpenWrt 24.10.8</a>
      and the stock bootloader, following <a class="link-u" href="https://github.com/openwrt/openwrt/pull/2623">openwrt/openwrt #2623</a>.</p>
    <p data-lang="bn" hidden>ইমেজটি তৈরি <a class="link-u" href="https://downloads.openwrt.org/releases/24.10.8/targets/ramips/mt76x8/">OpenWrt 24.10.8</a>
      ও স্টক বুটলোডার থেকে, <a class="link-u" href="https://github.com/openwrt/openwrt/pull/2623">openwrt/openwrt #2623</a> অনুসরণ করে।</p>
    <p data-lang="en">Not affiliated with TP-Link or the OpenWrt project.</p>
    <p data-lang="bn" hidden>TP-Link বা OpenWrt প্রজেক্টের সাথে কোনো সম্পর্ক নেই।</p>
  </div>
</footer>
<script type="module" src="assets/site.js"></script>
</body>
</html>
"""


def main():
    heads, articles = [], []
    title_en = None

    for lang in LANGS:
        title, body = render(lang["src"])
        title = title or lang["fallback_title"]
        if lang["code"] == "en":
            title_en = title
        hidden = "" if lang["code"] == "en" else " hidden"
        heads.append(
            f'    <div data-lang="{lang["code"]}"{hidden}>\n'
            f'      <p class="doc-kicker mono">{lang["kicker"]}</p>\n'
            f'      <h1>{title}</h1>\n'
            f'      <div class="doc-actions">\n        {lang["actions"]}\n      </div>\n'
            f'    </div>'
        )
        articles.append(
            f'      <article class="doc" lang="{lang["code"]}" data-lang="{lang["code"]}"{hidden}>\n'
            f'{body}\n      </article>'
        )

    switches = "\n      ".join(
        f'<button type="button" data-set-lang="{l["code"]}" aria-pressed="{"true" if l["code"] == "en" else "false"}"'
        f'{" lang=\"bn\"" if l["code"] == "bn" else ""} title="{l["switch_name"]}">{l["label"]}</button>'
        for l in LANGS
    )

    out = SHELL.format(
        title=title_en,
        switches=switches,
        heads="\n".join(heads),
        articles="\n".join(articles),
    )
    ids = set(re.findall(r'id="([^"]+)"', out))
    targets = {h[1:] for h in re.findall(r'href="(#[^"]+)"', out)}
    missing = sorted(t for t in targets if t not in ids)
    if missing:
        print("WARNING broken in-page links:", missing)
    else:
        print(f"in-page links: {len(targets)} anchors, all resolve")
    pathlib.Path("guide.html").write_text(out, encoding="utf-8")
    print(f"wrote guide.html ({len(out)} bytes, 2 languages)")


if __name__ == "__main__":
    main()
