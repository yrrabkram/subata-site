#!/usr/bin/env python3
"""Build subata.com/press/ from the press kits in ~/Projects/press-kits.

For each kit it copies the original files to press/<kit>/files/, makes light
web previews in press/<kit>/view/, zips the kit to press/<kit>-press-kit.zip and
writes press/<kit>/index.html. It also writes press/index.html.
Run: python3 tools/make_press.py   (then preview, and push only on "push it live")
"""
import html, os, re, shutil, subprocess, zipfile
from pathlib import Path
from PIL import Image

KITS = Path.home() / "Projects/press-kits"
SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "press"

APPS = [  # slug, name, accent, homepage section class, primary link label
    ("likealog", "Likealog", "#aab4ff", "likealog", "View on the App Store"),
    ("who-finished-the-milk", "Who Finished The Milk", "#f0b46a", "wftm", "View on the App Store"),
    ("kyrtn", "Kyrtn", "#e66a83", "kyrtn", "Visit kyrtn.com"),
    ("recenter", "Recenter: Calming", "#8ee6a4", "recenter", "View on the App Store"),
]

esc = lambda s: html.escape(s, quote=True)

def inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r"\1", t)
    return t

def parse(md):
    """Title, tagline, the facts table, and {section: [lines]} from a fact sheet."""
    lines = md.splitlines()
    tagline, facts, sections, cur = "", {}, {}, None
    for ln in lines:
        if ln.startswith("## "):
            cur = ln[3:].strip(); sections[cur] = []; continue
        if cur is None:
            m = re.fullmatch(r"\*\*(.+)\*\*", ln.strip())
            if m: tagline = m.group(1)
            if ln.startswith("|"):
                c = [x.strip() for x in ln.strip("|").split("|")]
                if c[0] and not re.fullmatch(r"-*", c[0]): facts[c[0]] = c[1]
            continue
        if ln.strip(): sections[cur].append(ln)
    return tagline, facts, sections

def block(lines):
    out, inlist = [], False
    for ln in lines:
        if ln.startswith("- "):
            if not inlist: out.append('<ul class="feat">'); inlist = True
            out.append(f"<li>{inline(ln[2:])}</li>")
        else:
            if inlist: out.append("</ul>"); inlist = False
            out.append(f"<p>{inline(ln)}</p>")
    if inlist: out.append("</ul>")
    return "\n".join(out)

def usage(sec):
    """The logo usage rules from the fact sheet, shown under the logos."""
    rules = sec.get("Logo usage")
    return f'<div class="usage"><h3>Logo usage</h3><p class="terms">By downloading these assets, you agree to these logo usage guidelines:</p>{block(rules)}</div>' if rules else ""

def ver(p):
    """Short content hash, so browsers load a changed stylesheet right away."""
    import hashlib
    return hashlib.sha1(p.read_bytes()).hexdigest()[:8]

def size(p):
    n = p.stat().st_size
    return f"{n/1e6:.0f} MB" if n >= 1e7 else f"{n/1e6:.1f} MB" if n >= 1e6 else f"{n/1e3:.0f} KB"

def preview(src, dst, width):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src)
    if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if im.mode not in ("RGB", "RGBA"): im = im.convert("RGBA")
    im.save(dst, "WEBP", quality=86)
    return im.size

def zip_kit(slug):
    z = OUT / f"{slug}-press-kit.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted((KITS / slug).rglob("*")):
            if p.is_file() and p.name != ".DS_Store":
                f.write(p, p.relative_to(KITS))
    return z

def copy_files(slug):
    dst = OUT / slug / "files"
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(KITS / slug, dst, ignore=shutil.ignore_patterns(".DS_Store", "*.md"))
    view = OUT / slug / "view"
    if view.exists(): shutil.rmtree(view)
    return dst, view

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0c0d11">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="stylesheet" href="/site.css?v={site_v}">
<link rel="stylesheet" href="/press/press.css?v={press_v}">
</head>
<body class="press">
<header class="wrap top">
  <a class="name" href="/"><img class="logo-mark" src="/img/subata-labs-logo-white.svg" alt="Subata Labs" width="140" height="17"></a>
  <nav aria-label="Press"><a href="/press/">Press</a><a href="mailto:hello@subata.com">Contact</a></nav>
</header>
<main>
"""

FOOT = """</main>
<footer class="wrap">
  <span>© 2026 Subata Labs, LLC</span>
  <nav class="foot" aria-label="Press kits">
    <a href="/press/">All press kits</a>
    <a href="/">subata.com</a>
    <a href="mailto:hello@subata.com">hello@subata.com</a>
  </nav>
</footer>
</body>
</html>
"""

def pngs_for(svg):
    """The PNG renders of this SVG only (logo-3000.png, not logo-white-3000.png)."""
    return sorted(p for p in svg.parent.glob(svg.stem + "-*.png") if re.fullmatch(re.escape(svg.stem) + r"-\d+", p.stem))

def svgs(d):
    return sorted(d.glob("*.svg"), key=lambda p: ("white" in p.stem, p.name))

def tile(view_src, label, links, dark=False, kind="logo"):
    a = " ".join(f'<a href="{h}" download>{t}</a>' for t, h in links)
    return (f'<figure class="tile {kind}{" on-dark" if dark else ""}"><div class="art"><img src="{view_src}" alt="{esc(label)}" loading="lazy"></div>'
            f'<figcaption><span>{esc(label)}</span><span class="dl">{a}</span></figcaption></figure>')

def app_page(slug, name, accent, cls, link_label):
    kit = KITS / slug
    tagline, facts, sec = parse((kit / f"{slug}-fact-sheet.md").read_text())
    files, view = copy_files(slug)
    z = zip_kit(slug)
    rel = lambda p: "files/" + str(p.relative_to(kit))

    icon = next(iter(sorted((kit / "icon").glob("*.png"))), None)
    icon_view = f"view/icon.webp"; preview(icon, view / "icon.webp", 256)

    # facts row
    keep = [k for k in facts if k not in ("Developer", "Press contact", "Website", "App Store", "App Store name")]
    dl = "".join(f"<div><dt>{esc(k)}</dt><dd>{inline(facts[k])}</dd></div>" for k in keep)
    href = facts.get("App Store", "") if facts.get("App Store", "").startswith("http") else facts.get("Website", "")
    primary = ""
    if href.startswith("http"):
        label = link_label or ("Visit " + href.split("//")[1].rstrip("/"))
        primary = f'<a class="btn ghost" href="{esc(href)}">{esc(label)} ↗</a>'

    paras = sec.get("In one paragraph", [])
    about = block(paras)
    feats = [k for k in sec if k not in ("In one paragraph", "In this folder", "Logo usage")]
    feat_html = "".join(f'<div class="col"><h3>{esc(k)}</h3>{block(sec[k])}</div>' for k in feats)

    parts = []
    # logos
    logos = []
    ld = kit / "logo"
    if ld.exists():
        for svg in svgs(ld):
            white = "white" in svg.stem
            pngs = pngs_for(svg)
            v = f"view/{svg.name}"; (view).mkdir(parents=True, exist_ok=True); shutil.copy(svg, view / svg.name)
            links = [("SVG", rel(svg))] + [("PNG", rel(p)) for p in pngs]
            kind_ = "Horizontal logo" if "horizontal" in svg.stem else "Stacked logo" if "vertical" in svg.stem else "Logo"
            logos.append(tile(v, (kind_ + ", white" if white else kind_), links, dark=white))
        for p in sorted(ld.glob("*.png")):
            if not any(p in pngs_for(s) for s in ld.glob("*.svg")):
                preview(p, view / (p.stem + ".webp"), 1200)
                im = Image.open(p).convert("RGBA"); ink = [px for px in im.resize((200, 200)).getdata() if px[3] > 200]
                light = ink and sum(sum(px[:3]) for px in ink) / len(ink) / 3 > 128   # light ink goes on a dark tile
                logos.append(tile(f"view/{p.stem}.webp", "Wordmark", [("PNG", rel(p))], dark=light))
    icons = []
    for p in sorted((kit / "icon").iterdir()):
        if p.suffix == ".png":
            icons.append(tile(icon_view, "App icon", [("PNG " + "×".join(map(str, Image.open(p).size)), rel(p))] +
                              [("SVG", rel(s)) for s in (kit / "icon").glob("*.svg")], dark=True, kind="appicon"))
    if logos or icons:
        parts.append(f'<section class="block"><h2>Logos and icon</h2><div class="tiles">{"".join(logos + icons)}</div>{usage(sec)}</section>')

    # screenshots
    shots = sorted((kit / "screenshots").glob("*.png"))
    if shots:
        cells = []
        for p in shots:
            w, h = preview(p, view / (p.stem + ".webp"), 520)
            cells.append(f'<a class="shot" href="{rel(p)}" download><img src="view/{p.stem}.webp" width="{w}" height="{h}" alt="" loading="lazy"></a>')
        W, H = Image.open(shots[0]).size
        parts.append(f'<section class="block"><h2>Screenshots</h2><p class="note">{f"{len(shots)} screenshots" if len(shots) > 1 else "One screenshot"}, {W} × {H}. Click {"one" if len(shots) > 1 else "it"} to download it.</p>'
                     f'<div class="shots">{"".join(cells)}</div></section>')

    # video
    for p in sorted((kit / "video").glob("*.mp4")) if (kit / "video").exists() else []:
        poster = view / (p.stem + ".jpg"); view.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "3", "-i", str(p), "-frames:v", "1", "-vf", "scale=600:-2", str(poster)])
        parts.append(f'<section class="block"><h2>App preview</h2><div class="video"><video controls playsinline preload="none" poster="view/{poster.name}" src="{rel(p)}"></video>'
                     f'<p class="note">About 29 seconds, with sound. <a href="{rel(p)}" download>Download the video</a> ({size(p)}).</p></div></section>')

    # photos and wide images
    photos = sorted((kit / "photos").glob("*.jpg")) if (kit / "photos").exists() else []
    photos += sorted(kit.glob("*.png"))
    if photos:
        cells = []
        for p in photos:
            w, h = preview(p, view / (p.stem + ".webp"), 1200)
            W, H = Image.open(p).size
            cells.append(f'<a class="photo" href="{rel(p)}" download><img src="view/{p.stem}.webp" width="{w}" height="{h}" alt="" loading="lazy"><span>{W} × {H}</span></a>')
        parts.append(f'<section class="block"><h2>{"Photos" if (kit / "photos").exists() else "Images"}</h2><div class="photos">{"".join(cells)}</div></section>')

    pdf = next(iter(kit.glob("*.pdf")))
    page = HEAD.format(site_v=ver(SITE / "site.css"), press_v=ver(OUT / "press.css"), title=f"{name} press kit · Subata Labs", desc=f"The {name} press kit: fact sheet, logos, icon and screenshots.") + f"""
<section class="phero {cls}" style="--accent:{accent}">
  <div class="wrap">
    <a class="crumb" href="/press/">‹ Press</a>
    <div class="title"><img class="icon" src="{icon_view}" alt="" width="64" height="64"><h1>{esc(name)}</h1></div>
    <p class="lead">{inline(tagline)}</p>
    <div class="about">{about}</div>
    <dl class="facts">{dl}</dl>
    <div class="actions">
      <a class="btn" href="/press/{z.name}" download>Download the press kit <span>{size(z)} zip</span></a>
      <a class="btn ghost" href="{rel(pdf)}" download>Fact sheet (PDF)</a>
      {primary}
    </div>
  </div>
</section>
<div class="wrap body" style="--accent:{accent}">
  <section class="block"><div class="cols">{feat_html}</div></section>
  {"".join(parts)}
  <section class="block contact"><p>For interviews, review access or anything else, email <a href="mailto:hello@subata.com">hello@subata.com</a>.</p></section>
</div>
""" + FOOT
    (OUT / slug / "index.html").write_text(page)
    return tagline, icon_view, z

def index_page(cards):
    slug = "subata-labs"; kit = KITS / slug
    _, _, sec = parse((kit / "about-subata-labs.md").read_text())
    files, view = copy_files(slug)
    z = zip_kit(slug)
    rel = lambda p: f"{slug}/files/" + str(p.relative_to(kit))
    ld = kit / "logo"; view.mkdir(parents=True, exist_ok=True)
    tiles = []
    for svg in svgs(ld):
        white = "white" in svg.stem; shutil.copy(svg, view / svg.name)
        links = [("SVG", rel(svg))] + [("PNG", rel(p)) for p in pngs_for(svg)]
        tiles.append(tile(f"{slug}/view/{svg.name}", "White logo" if white else "Logo", links, dark=white, kind="logo wide"))
    card_html = "".join(f"""<a class="card {cls}" href="{s}/" style="--accent:{acc}"><img class="icon" src="{s}/{iv}" alt="" width="56" height="56">
      <span class="nm">{esc(n)}</span><span class="tg">{inline(t)}</span><span class="go">Press kit →</span></a>"""
        for (s, n, acc, cls, _), (t, iv, _z) in cards)
    page = HEAD.format(site_v=ver(SITE / "site.css"), press_v=ver(OUT / "press.css"), title="Press · Subata Labs", desc="Press kits for Subata Labs and its apps: Likealog, Who Finished The Milk, Kyrtn and Recenter: Calming.") + f"""
<section class="phero home">
  <div class="wrap">
    <h1>Press</h1>
    <p class="lead">Fact sheets, logos, icons and screenshots for Subata Labs and its apps. Everything here is free to use in coverage.</p>
    <div class="about">{block(sec.get("Boilerplate", []))}</div>
    <div class="actions"><a class="btn" href="/press/{z.name}" download>Subata Labs logo and boilerplate <span>{size(z)} zip</span></a>
      <a class="btn ghost" href="mailto:hello@subata.com">hello@subata.com</a></div>
  </div>
</section>
<div class="wrap body">
  <section class="block"><h2>The apps</h2><div class="cards">{card_html}</div></section>
  <section class="block"><h2>Subata Labs logo</h2><div class="tiles two">{"".join(tiles)}</div>{usage(sec)}</section>
</div>
""" + FOOT
    (OUT / "index.html").write_text(page)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    cards = [(a, app_page(*a)) for a in APPS]
    index_page(cards)
    print("built", OUT)
