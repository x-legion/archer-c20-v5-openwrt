#!/usr/bin/env python3
"""Build guide.html from GUIDE.md, in the site's own shell.

    python3 build-guide.py

Keeps one source of truth: edit GUIDE.md, rerun this, commit both.
"""
import pathlib
import re
import markdown

SRC = pathlib.Path("GUIDE.md")
OUT = pathlib.Path("guide.html")

md_text = SRC.read_text(encoding="utf-8")
# the first H1 becomes the page's own display heading in the shell
lines = md_text.splitlines()
title = "Flashing OpenWrt on a TP-Link Archer C20 v5"
if lines and lines[0].startswith("# "):
    title = lines[0][2:].strip()
    md_text = "\n".join(lines[1:])

md_text = re.sub(r"\n-{3,}\n", "\n", md_text)

body = markdown.markdown(
    md_text,
    extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
    output_format="html5",
)

SHELL = """<!doctype html>
<html lang="en" data-type="product" data-radius="soft">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — tp_recovery.bin</title>
<meta name="description" content="Step-by-step, plain-language walkthrough: download the verified image, set a static address, run a TFTP server, hold reset, and reach OpenWrt at 192.168.1.1.">
<meta name="page-type" content="product">
<meta name="site-kind" content="tech">
<meta name="theme-color" content="#eeeeeb">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:image" content="assets/share.png">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Funnel+Display:wght@400..700&family=Funnel+Sans:wght@400..600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
</head>
<body class="doc-page">
<a class="skip" href="#main">Skip to content</a>

<header class="bar">
  <a class="mark" href="index.html">tp_recovery<span>.bin</span></a>
  <nav class="bar-nav" aria-label="Sections">
    <a href="index.html#why">Inside</a>
    <a href="index.html#flash">Flash</a>
    <a href="index.html#file">Checksums</a>
    <a href="guide.html" aria-current="page">Guide</a>
  </nav>
  <a class="bar-gh" href="https://github.com/x-legion/archer-c20-v5-openwrt">
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38v-1.35c-2.22.48-2.69-1.07-2.69-1.07-.36-.92-.88-1.17-.88-1.17-.72-.49.05-.48.05-.48.8.06 1.22.82 1.22.82.71 1.21 1.85.86 2.3.66.07-.51.28-.86.5-1.06-1.77-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>
    <span>Repository</span>
  </a>
</header>

<main id="main" class="doc-main">
  <div class="wrap doc-wrap">
    <p class="doc-kicker mono">beginner's walkthrough · Archer C20 v5 only</p>
    <h1>{title}</h1>
    <div class="doc-actions">
      <a class="btn btn-solid" href="tp_recovery.bin" download>Download the image</a>
      <a class="btn btn-line" href="index.html">Back to the overview</a>
    </div>
    <div class="doc-grid">
      <article class="doc">
{body}
      </article>
      <aside class="doc-aside" aria-label="The file">
        <p class="mono doc-aside-name">tp_recovery.bin</p>
        <p class="doc-aside-meta">6,029,627 bytes · OpenWrt 24.10.8 · Archer C20 v5</p>
        <p class="mono doc-aside-md5">md5 399e7e56b4edd3ea467a90462f7b32d0</p>
        <a class="btn btn-solid" href="tp_recovery.bin" download>Download the image</a>
        <a class="link-u doc-aside-link" href="index.html#file">Every checksum</a>
      </aside>
    </div>
    <div class="doc-foot">
      <a class="btn btn-solid" href="tp_recovery.bin" download>Download the image</a>
      <a class="link-u" href="https://github.com/x-legion/archer-c20-v5-openwrt">Repository</a>
      <a class="link-u" href="index.html">Overview</a>
    </div>
  </div>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <p>Image built from <a class="link-u" href="https://downloads.openwrt.org/releases/24.10.8/targets/ramips/mt76x8/">OpenWrt 24.10.8</a>
      and the stock bootloader, following <a class="link-u" href="https://github.com/openwrt/openwrt/pull/2623">openwrt/openwrt #2623</a>.</p>
    <p>Not affiliated with TP-Link or the OpenWrt project.</p>
  </div>
</footer>
</body>
</html>
"""

OUT.write_text(SHELL.format(title=title, body=body), encoding="utf-8")
print(f"wrote {OUT} ({OUT.stat().st_size} bytes, title: {title})")
