#!/usr/bin/env python3
"""Build three colour versions of the live homepage at /1, /2 and /3.

Palette (from the "Nordlys" reference Atiq picked, Dec 2026):
  Polar Night #0B1426 · Frost White #EEF2F6 · Aurora Green #3DF5A6

  /1  Polar Night  — dark site, green only as the accent
  /2  Frost        — light site, night ink, green fills
  /3  Aurora       — dark site, strong aurora light and green gradients

Each copy is generated from index.html, so content always matches the live site.
Run again after any homepage change:  python3 tools/make-variants.py
The real logo files (/brand/*.svg, cyan) are left untouched on purpose.
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
# The editable homepage source lives in tools/site-source.html (not deployed).
# This script writes the live homepage (index.html = Design 3 + world globe) and /1-/5 from it.
SRC = (ROOT / "tools" / "site-source.html").read_text()

NIGHT, FROST, AUR = "#0B1426", "#EEF2F6", "#3DF5A6"
AUR_RGB, FROST_RGB, NIGHT_RGB = "61,245,166", "238,242,246", "11,20,38"

# ---------- shared colour map for the dark versions ----------
DARK_HEX = {
    # brand cyan family -> aurora green
    "#00AEEF": AUR, "#2CC0FF": AUR, "#0091D4": AUR, "#0A7CC4": AUR,
    "#7FE0FF": "#9DF9CF", "#7FD8FF": "#9DF9CF", "#C3CDFF": "#BDFBDF",
    # amber "signal" family -> frost white
    "#FFC14A": FROST, "#FFB43A": FROST, "#FFD27A": FROST, "#FFE29A": FROST, "#FFF3C4": FROST,
    "#C7801C": "#2A3A5C", "#E88A00": FROST, "#F59E0B": FROST, "#E07B00": FROST, "#C97F00": FROST,
    "#D9C49A": "#C9D3E0",
    "#1A1205": NIGHT, "#1A1405": NIGHT, "#021019": NIGHT,
    # lime + greens -> aurora
    "#B6FF3B": AUR, "#E8FFC9": "#D6FDEB", "#3CD58A": AUR, "#8FF0BE": "#9DF9CF", "#7FE3AE": "#9DF9CF",
    "#9AF0C0": "#9DF9CF", "#7DFFB0": AUR, "#1F9D63": AUR, "#0B8A4C": AUR,
    "#26331A": "#14304A", "#5E7A3A": "#1E6B55", "#0B1205": NIGHT,
    # other glow colours -> night/green
    "#0E6E7C": "#1E6B55", "#2F55D4": "#1E6B55", "#7A4BD6": "#2A3A5C",
    "#FF6B9A": AUR, "#6B3A2C": "#1E6B55", "#3A2A4A": "#22314F",
    # backgrounds -> polar night family
    "#050912": NIGHT, "#060B15": NIGHT, "#04070E": "#08101F", "#020304": "#08101F", "#02060D": "#08101F",
    "#070D18": "#0D182D", "#06101A": "#0D182D", "#08101C": "#0D182D", "#090C11": "#0D182D",
    "#0B1220": "#101C33", "#0C1422": "#111D35", "#0D1728": "#111D35",
    "#141A22": "#1A2742", "#16263D": "#1A2742", "#1B2638": "#22314F", "#22304A": "#22314F",
    # light text greys -> frost
    "#F3F6FA": FROST, "#EEF3F9": FROST, "#E9EEF5": FROST, "#F3F6FB": FROST, "#EEF2F8": FROST,
}
DARK_RGBA = [
    (r"0,\s*174,\s*239", AUR_RGB), (r"127,\s*216,\s*255", AUR_RGB),
    (r"255,\s*180,\s*58", FROST_RGB), (r"255,\s*176,\s*40", FROST_RGB), (r"255,\s*170,\s*40", FROST_RGB),
    (r"182,\s*255,\s*59", AUR_RGB),
    (r"6,\s*11,\s*21", NIGHT_RGB), (r"5,\s*9,\s*18", NIGHT_RGB), (r"18,\s*32,\s*52", "17,29,53"),
    (r"5,\s*20,\s*45", "4,9,20"), (r"4,\s*12,\s*28", "8,16,31"),
]
KEEP = {"#4285F4", "#34A853"}  # Google calendar/Meet marks stay Google's colours


def recolour(s, hexmap, rgbamap):
    def h(m):
        v = m.group(0).upper()
        if v in KEEP:
            return m.group(0)
        return hexmap.get(v, m.group(0))
    s = re.sub(r"#[0-9a-fA-F]{6}\b", h, s)
    for pat, rep in rgbamap:
        s = re.sub(r"rgba\(\s*" + pat + r"\s*,", "rgba(" + rep + ",", s)
        s = re.sub(r"rgb\(\s*" + pat + r"\s*\)", "rgb(" + rep + ")", s)
    return s


# ---------- smooth scrolling (all three) ----------
PERF_HEAD = """<script>document.documentElement.classList.add('lite','v-smooth')</script>
<meta name="robots" content="noindex,nofollow">"""

PERF_CSS = """
/* ===== Apple-style browsing (variants): native scroll, no cursor follower, no tilt, no parallax,
   glows painted once, only the menu is frosted, calm fade-up reveals. ===== */
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%;text-rendering:optimizeLegibility}
body{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
.bgfx{transform:translateZ(0);contain:strict}
.bgfx .blob,.pfx i{animation:none!important;will-change:auto!important}
.page{will-change:auto!important;contain:paint}
.tilt:not(.console){transform:none!important;will-change:auto!important}
html.v-smooth .console.tilt{transform:perspective(1100px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg)) translateZ(0)!important;will-change:transform!important}
.cur-dot,.cur-ring{display:none!important}
header.nav{backdrop-filter:saturate(180%) blur(20px)!important;-webkit-backdrop-filter:saturate(180%) blur(20px)!important}
.rv{transition:opacity .9s cubic-bezier(.25,.1,.25,1),transform .9s cubic-bezier(.25,.1,.25,1)!important}
.btn,.svc,.plan,.rc,.cn{transition:transform .35s cubic-bezier(.25,.1,.25,1),background-color .25s,box-shadow .35s,border-color .25s!important}
@media (hover:hover){.svc:hover,.plan:hover{transform:translateY(-4px)}}
.vswitch{position:fixed;left:max(14px,env(safe-area-inset-left,0px));bottom:max(14px,env(safe-area-inset-bottom,0px));z-index:70;display:flex;align-items:center;gap:4px;padding:5px;border-radius:999px;background:rgba(11,20,38,.82);backdrop-filter:saturate(180%) blur(16px);-webkit-backdrop-filter:saturate(180%) blur(16px);border:1px solid rgba(238,242,246,.14);box-shadow:0 12px 30px -12px rgba(0,0,0,.6);font:600 13px/1 var(--f-body)}
.vswitch a{display:grid;place-items:center;min-width:36px;height:36px;padding:0 12px;border-radius:999px;color:#EEF2F6;text-decoration:none;opacity:.7}
.vswitch a:hover{opacity:1}
.vswitch a.on{background:#3DF5A6;color:#0B1426;opacity:1}
.vswitch span{padding:0 8px 0 10px;color:#EEF2F6;opacity:.6;font-weight:500}
@media (max-width:520px){.vswitch span{display:none}}
"""

PERF_JS = """<script>
/* Variants: pause the globe while it is off screen, so scrolling never pays for it. */
(function(){var cv=document.getElementById('globe');if(!cv||!('IntersectionObserver' in window))return;
var _raf=window.requestAnimationFrame.bind(window),vis=true,parked=null;
new IntersectionObserver(function(es){vis=es[0].isIntersecting;if(vis&&parked){var f=parked;parked=null;_raf(f);}}).observe(cv);
window.__globeRaf=function(f){if(vis)return _raf(f);parked=f;return 0;};})();
</script>"""


def switcher(n):
    links = "".join(
        f'<a href="/{i}"{" class=on" if i == n else ""} aria-label="Design {i}">{i}</a>' for i in (1, 2, 3)
    )
    return f'<nav class="vswitch" aria-label="Design versions"><span>Design</span>{links}<a href="/" aria-label="Current site">Live</a></nav>'


# ---------- per-variant palettes ----------
V1_CSS = f"""
/* ===== Design 1 · Polar Night: calm dark, green only where it matters ===== */
:root{{--bg:{NIGHT};--surface:#111D35;--ink:{FROST};--muted:#A9B6C8;--line:#22314F;--accent:{AUR};--accent-ink:{NIGHT};
--accent-soft:#12324A;--brand:{AUR};--signal:{FROST};--good:{AUR};--blob1:#1A6B57;--blob2:#1A2742;--blob3:#123D44;
--dot:{FROST};--con-bg:#0D182D;--con-fg:{FROST};--con-muted:#9AA9BE;--con-line:#22314F;
--page-bg:radial-gradient(1100px 560px at 78% -8%,rgba({AUR_RGB},.10),transparent 62%),linear-gradient(180deg,#0D182D,{NIGHT})}}
.hero h1 em{{background:none;-webkit-background-clip:initial;background-clip:initial;color:{AUR};filter:none}}
.stars{{color:{AUR}}}
header.nav{{background:rgba(11,20,38,.72)!important}}
"""

V3_CSS = f"""
/* ===== Design 3 · Aurora: night sky with the northern lights ===== */
:root{{--bg:#08101F;--surface:#0F1B33;--ink:{FROST};--muted:#AFC0D4;--line:#1E2E4C;--accent:{AUR};--accent-ink:{NIGHT};
--accent-soft:#0E3A3A;--brand:{AUR};--signal:{FROST};--good:{AUR};--blob1:{AUR};--blob2:#1E6B55;--blob3:#2FBF85;
--dot:{FROST};--con-bg:#0B1426;--con-fg:{FROST};--con-muted:#9FB3C9;--con-line:#1E2E4C;
--page-bg:radial-gradient(1200px 600px at 70% -12%,rgba({AUR_RGB},.22),transparent 60%),radial-gradient(900px 520px at -10% 110%,rgba({AUR_RGB},.10),transparent 60%),linear-gradient(180deg,{NIGHT},#08101F)}}
.aurora-sky{{position:absolute;inset:0 0 auto 0;height:min(100%,900px);pointer-events:none;z-index:0;overflow:hidden}}
.aurora-sky svg{{position:absolute;inset:0;width:100%;height:100%}}
.aurora-sky{{contain:strict}}
.hero>.wrap,.hero>canvas{{position:relative;z-index:1}}
.hero #globe{{position:absolute}}
.page:first-child{{background:linear-gradient(180deg,#060D1C,{NIGHT} 70%)!important}}
.bgfx .b1{{opacity:.42!important}}.bgfx .b2{{opacity:.30!important}}.bgfx .b3{{opacity:.22!important}}
.hero{{position:relative}}
.hero::before{{content:"";position:absolute;inset:-10% -20% auto -20%;height:620px;pointer-events:none;z-index:-1;
background:
 radial-gradient(60% 40% at 62% 18%,rgba({AUR_RGB},.38),transparent 70%),
 radial-gradient(35% 55% at 80% 10%,rgba({AUR_RGB},.28),transparent 70%),
 radial-gradient(45% 30% at 40% 4%,rgba({FROST_RGB},.08),transparent 70%);
transform:skewY(-6deg);opacity:.9}}
.hero h1 em{{background:linear-gradient(92deg,{AUR},#C8FCE4 55%,{FROST});-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 8px 34px rgba({AUR_RGB},.45))}}
.sec-head h2{{background:linear-gradient(180deg,{FROST} 40%,#B9FBDD);-webkit-background-clip:text;background-clip:text;color:transparent}}
.btn-primary{{box-shadow:0 0 0 1px rgba({AUR_RGB},.5),0 14px 40px -14px rgba({AUR_RGB},.9)}}
.stars{{color:{AUR}}}
header.nav{{background:rgba(8,16,31,.66)!important}}
.hero .cta .btn-ghost{{border:1.5px solid rgba({FROST_RGB},.6);background:rgba({FROST_RGB},.10);color:{FROST};box-shadow:inset 0 1px 0 rgba({FROST_RGB},.12)}}
.hero .cta .btn-ghost:hover{{border-color:{AUR};background:rgba({AUR_RGB},.12);color:{FROST};transform:translateY(-2px)}}
"""

# Light version: invert the dark palette into Frost White with night ink.
LIGHT_HEX = dict(DARK_HEX)
LIGHT_HEX.update({
    # backgrounds become frost / white
    "#050912": FROST, "#060B15": FROST, "#04070E": "#E4EAF1", "#020304": "#E4EAF1", "#02060D": "#E4EAF1",
    "#070D18": "#F5F8FB", "#06101A": "#FFFFFF", "#08101C": "#FFFFFF", "#090C11": "#FFFFFF",
    "#0B1220": "#FFFFFF", "#0C1422": "#FFFFFF", "#0D1728": "#FFFFFF",
    "#141A22": "#E4EAF1", "#16263D": "#DCE3EC", "#1B2638": "#D5DDE8", "#22304A": "#D5DDE8",
    # light text becomes night ink
    "#F3F6FA": NIGHT, "#EEF3F9": NIGHT, "#E9EEF5": NIGHT, "#DCE4EE": "#1B2742", "#FFFFFF": None, "#B9C5D4": "#3E4B63",
    "#AEB9C9": "#4A5770", "#9AA6B6": "#4A5770", "#B3C0D0": "#4A5770", "#8E9AAB": "#5A6680", "#7D8A9C": "#5A6680",
    # accents that were "light on dark" become night on light
    "#7FE0FF": NIGHT, "#7FD8FF": NIGHT, "#C3CDFF": NIGHT, "#9DF9CF": NIGHT,
    "#FFC14A": NIGHT, "#FFB43A": NIGHT, "#FFD27A": NIGHT, "#FFE29A": NIGHT, "#FFF3C4": NIGHT,
    "#8FF0BE": "#0B6B47", "#7FE3AE": "#0B6B47", "#9AF0C0": "#0B6B47", "#E8FFC9": NIGHT, "#D9C49A": "#4A5770",
    "#C7801C": "#BFEFD8", "#0E6E7C": "#CFF5E3", "#2F55D4": "#D6F9E8", "#7A4BD6": "#DCE3EC", "#1E6B55": "#CFF5E3",
})
LIGHT_HEX = {k: v for k, v in LIGHT_HEX.items() if v}
LIGHT_RGBA = [
    (r"255,\s*255,\s*255", NIGHT_RGB),  # white overlays/borders on dark -> night overlays on light
    (r"0,\s*0,\s*0", NIGHT_RGB),
    (r"0,\s*174,\s*239", AUR_RGB), (r"127,\s*216,\s*255", AUR_RGB),
    (r"255,\s*180,\s*58", AUR_RGB), (r"255,\s*176,\s*40", AUR_RGB), (r"255,\s*170,\s*40", AUR_RGB),
    (r"182,\s*255,\s*59", AUR_RGB),
    (r"6,\s*11,\s*21", FROST_RGB), (r"5,\s*9,\s*18", FROST_RGB), (r"18,\s*32,\s*52", "255,255,255"),
    (r"5,\s*20,\s*45", NIGHT_RGB), (r"4,\s*12,\s*28", "255,255,255"),
]

V2_CSS = f"""
/* ===== Design 2 · Frost: bright and clean, night ink, green as the light ===== */
:root{{--bg:{FROST};--surface:#FFFFFF;--ink:{NIGHT};--muted:#4A5770;--line:#D5DDE8;--accent:{AUR};--accent-ink:{NIGHT};
--accent-soft:#D6F9E8;--brand:#14B87A;--signal:{NIGHT};--good:#0B8A5A;--blob1:{AUR};--blob2:#C9D6E6;--blob3:{AUR};
--dot:{NIGHT};--logo-edge:{NIGHT};--con-bg:{NIGHT};--con-fg:{FROST};--con-muted:#A9B6C8;--con-line:#22314F;
--page-bg:radial-gradient(1100px 560px at 80% -10%,rgba({AUR_RGB},.20),transparent 62%),linear-gradient(180deg,#FFFFFF,{FROST});color-scheme:light}}
body{{color:{NIGHT}}}
.bgfx .b1{{opacity:.28!important}}.bgfx .b2{{opacity:.5!important}}.bgfx .b3{{opacity:.14!important}}
header.nav{{background:rgba(238,242,246,.72)!important;border-bottom-color:#D5DDE8!important}}
.nav-links,.nav-links a{{color:#1B2742!important}}
.nav-links a:hover,.nav-links a.is-on{{color:{NIGHT}!important}}
.nav-login{{color:{NIGHT}!important;border-color:#C5CFDC!important;background:#fff!important}}
.hero h1 em{{background:none;-webkit-background-clip:initial;background-clip:initial;color:{NIGHT};filter:none;
  box-shadow:inset 0 -.32em 0 rgba({AUR_RGB},.75);border-radius:2px}}
.stars{{color:#0B8A5A}}
/* light console + calculator */
:root{{--con-bg:#FFFFFF;--con-fg:{NIGHT};--con-muted:#5A6680;--con-line:#D5DDE8}}
.console{{box-shadow:0 1px 2px rgba(11,20,38,.06),0 30px 60px -30px rgba(11,20,38,.28)!important}}
.console::after{{opacity:.5}}
/* gradient text becomes clean night ink */
.svc-grid .svc h3,.pp .step::before,.pp .cn strong,.pp .band strong,.pp .plan .price,.calc-out strong,.wq{{background:none!important;-webkit-background-clip:initial!important;background-clip:initial!important;color:{NIGHT}!important;filter:none!important;animation:none!important}}
.book h2 em,.grad{{background:none!important;-webkit-background-clip:initial!important;background-clip:initial!important;color:{NIGHT}!important;box-shadow:inset 0 -.3em 0 rgba({AUR_RGB},.75)}}
.tw-stars,.rc-stars{{background:none!important;-webkit-background-clip:initial!important;background-clip:initial!important;color:{NIGHT}!important;animation:none!important}}
/* soft paper shadows instead of heavy dark ones */
h1,h2,h3,.pp .sec-head h2,.pp .case-head h2,.pp .book h2{{text-shadow:none!important;color:{NIGHT}}}
.pp .step,.pp .cn,.pp .band,.pp .plan,.pp .faq details,.pp .form,.pp .g-steps>div,.svc,.rc,.tw-spot,.tw-bar,.calc,.split{{box-shadow:0 1px 2px rgba(11,20,38,.05),0 18px 40px -26px rgba(11,20,38,.22)!important}}
.marquee,.svc,.plan,.rev,.form,.band,.split,.founder,.status,.rc{{background-color:#FFFFFF!important}}
.split,.tw-spot{{color:{NIGHT}!important}}
.btn-ghost{{border-color:#C5CFDC}}
.btn-primary:hover{{box-shadow:0 10px 28px -10px rgba(11,140,90,.55)}}
.page + .page{{box-shadow:0 -1px 0 #D5DDE8!important}}
.page.pp{{background:var(--page-bg)!important}}
"""


AURORA_SVG = """<div class="aurora-sky" aria-hidden="true"><svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="au" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3DF5A6" stop-opacity="0"/><stop offset=".42" stop-color="#3DF5A6" stop-opacity=".62"/><stop offset="1" stop-color="#3DF5A6" stop-opacity="0"/></linearGradient>
<linearGradient id="au2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF2F6" stop-opacity="0"/><stop offset=".5" stop-color="#EEF2F6" stop-opacity=".14"/><stop offset="1" stop-color="#EEF2F6" stop-opacity="0"/></linearGradient>
<radialGradient id="ag" cx=".7" cy=".18" r=".55"><stop offset="0" stop-color="#3DF5A6" stop-opacity=".22"/><stop offset="1" stop-color="#3DF5A6" stop-opacity="0"/></radialGradient></defs>
<rect width="1440" height="900" fill="url(#ag)"/>
<g opacity=".85"><path class="rb" d="M560 -60 C 700 120, 600 300, 860 390 S 1260 360, 1500 560 L 1500 460 C 1300 290, 1060 300, 960 230 S 800 40, 720 -60Z" fill="url(#au)"/>
<path class="rb rb2" d="M880 -80 C 950 80, 1050 140, 1170 190 S 1380 270, 1500 360 L 1500 290 C 1380 190, 1260 150, 1150 90 S 1000 -20, 980 -80Z" fill="url(#au)" opacity=".75"/>
<path class="rb" d="M300 -40 C 380 80, 360 180, 520 240 S 760 260, 860 330 L 860 300 C 760 230, 600 220, 520 180 S 400 40, 380 -40Z" fill="url(#au2)"/></g>
<g fill="#EEF2F6"><circle cx="120" cy="70" r="1.3" opacity=".7"/><circle cx="260" cy="150" r="1" opacity=".45"/><circle cx="430" cy="50" r="1.4" opacity=".7"/><circle cx="610" cy="120" r="1" opacity=".4"/><circle cx="1260" cy="80" r="1.3" opacity=".65"/><circle cx="1120" cy="40" r="1" opacity=".5"/><circle cx="200" cy="330" r="1" opacity=".3"/><circle cx="1380" cy="200" r="1.1" opacity=".5"/><circle cx="800" cy="36" r="1" opacity=".55"/><circle cx="360" cy="250" r="1.2" opacity=".35"/><circle cx="980" cy="110" r="1" opacity=".5"/><circle cx="60" cy="210" r="1.1" opacity=".45"/></g>
<path d="M0 860 L200 770 L340 830 L540 730 L720 820 L930 750 L1110 830 L1280 770 L1440 810 L1440 900 L0 900Z" fill="#060D1C" opacity=".9"/>
<path d="M540 730 L600 762 L565 776Z M930 750 L975 775 L948 784Z M200 770 L240 790 L214 798Z" fill="#EEF2F6" opacity=".16"/>
</svg></div>"""


def accent_text_selectors(src):
    """Selectors whose text colour is the accent: on the light design they need a deeper green to stay readable."""
    css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", src, flags=re.S))
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    sels = set()
    for m in re.finditer(r"([^{}@]+)\{([^{}]*)\}", css):
        body = m.group(2)
        if re.search(r"(?<![-\w])color:\s*(var\(--(accent|brand|good)\)|#3DF5A6|#9DF9CF)", body):
            for sel in m.group(1).split(","):
                sel = sel.strip()
                if sel and not sel.startswith(("from", "to", "0%", "50%", "100%")):
                    sels.add(sel)
    return sorted(sels)


def build(n, write=True):
    s = SRC
    if n == 2:
        s = recolour(s, LIGHT_HEX, LIGHT_RGBA)
        # pure white text literals on dark panels -> night ink (keep 'background:#fff' / 'fill="#fff"' light)
        s = re.sub(r"(?<![-\w])color:\s*#(?:fff|FFF|ffffff|FFFFFF)\b", "color:" + NIGHT, s)
        sels = accent_text_selectors(s)
        extra = V2_CSS + "\n" + ",".join(sels) + "{color:#0B6B47!important}\n" + \
            ".eyebrow,.page-tag,.mq-label{color:#4A5770!important}.btn-primary,.btn-primary *{color:" + NIGHT + "!important}\n"
        theme = FROST
    else:
        s = recolour(s, DARK_HEX, DARK_RGBA)
        extra = V1_CSS if n == 1 else V3_CSS
        theme = NIGHT if n == 1 else "#08101F"
    s = s.replace('<meta name="theme-color" content="#050912">', f'<meta name="theme-color" content="{theme}">', 1)
    s = re.sub(r'<meta name="theme-color" content="#[0-9A-Fa-f]+">', f'<meta name="theme-color" content="{theme}">', s, count=1)
    s = s.replace("<head>", "<head>\n" + PERF_HEAD, 1)
    if n == 3:
        s = s.replace('<section class="hero">', '<section class="hero">' + AURORA_SVG, 1)
    s = s.replace("<title>Assistaa · ", f"<title>Design {n} · Assistaa · ", 1)
    # console card tilts with the mouse again (only the console: cheap, and it was missed)
    s = s.replace("if (!reduce && !LITE && window.matchMedia('(hover:hover) and (pointer:fine)').matches){\ndocument.querySelectorAll('.tilt')",
                  "if (!reduce && window.matchMedia('(hover:hover) and (pointer:fine)').matches){\ndocument.querySelectorAll('.console.tilt')", 1)
    # globe loop goes through the pausing helper
    s = s.replace("if (!reduce) requestAnimationFrame(frame);", "if (!reduce) (window.__globeRaf||requestAnimationFrame)(frame);", 1)
    # last stylesheet before </head> gets the variant CSS
    idx = s.rfind("</style>", 0, s.find("</head>"))
    s = s[:idx] + PERF_CSS + extra + s[idx:]
    s = s.replace("</body>", switcher(n) + "\n" + PERF_JS + "\n</body>", 1)
    if write:
        save(n, s)
    return s


def save(n, s):
    out = ROOT / str(n) / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s)
    print("wrote", out.relative_to(ROOT), len(s))


# ================= Designs 4 and 5 (Dec 2026) =================
# 4 · Cloud Dancer: Polar Night + Aurora Green on a warm off-white (Pantone 2026 "Cloud Dancer" style)
# 5 · Teal Noir:    near-black + deep teal + warm off-white (calm, "premium agency")
# The logo keeps its real shapes; only its colours follow each palette (Atiq's request, 8 Dec 2026).
CLOUD = "#F0EEE9"; CLOUD_RGB = "240,238,233"
NOIR = "#0A0C0E"; TEAL = "#1F5C63"; TEAL_RGB = "31,92,99"
TEAL_LT = "#2E7F87"; TEAL_LT_RGB = "46,127,135"  # lighter tint of the teal, for glows and small marks on black


def sub_all(s, pairs):
    for a, b in pairs:
        s = re.sub(re.escape(a), b, s, flags=re.I)
    return s


def recolour_svg(src, fill):
    return re.sub(r'fill="#[0-9A-Fa-f]{6}"', f'fill="{fill}"', (ROOT / src).read_text())


def logo_files(tag, mark_fill, word_fill):
    d = ROOT / "brand" / "variants"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"mark-{tag}.svg").write_text(recolour_svg("brand/assistaa-mark.svg", mark_fill))
    (d / f"wordmark-{tag}.svg").write_text(recolour_svg("brand/assistaa-wordmark.svg", word_fill))
    (d / f"logo-word-{tag}.svg").write_text(recolour_svg("logo-word.svg", word_fill))


def use_logo(s, tag):
    s = s.replace("/brand/assistaa-mark.svg", f"/brand/variants/mark-{tag}.svg")
    s = s.replace("/brand/assistaa-wordmark.svg", f"/brand/variants/wordmark-{tag}.svg")
    s = s.replace('src="/logo-mark.svg"', f'src="/brand/variants/mark-{tag}.svg"')
    s = s.replace('href="/mark.svg"', f'href="/brand/variants/mark-{tag}.svg"')
    s = s.replace("url(/logo-word.svg)", f"url(/brand/variants/logo-word-{tag}.svg)")
    return s


def add_css(s, css):
    idx = s.rfind("</style>", 0, s.find("</head>"))
    return s[:idx] + css + s[idx:]


def retitle(s, n):
    s = re.sub(r"<title>Design \d · ", f"<title>Design {n} · ", s, count=1)
    return re.sub(r'<nav class="vswitch".*?</nav>', switcher(n), s, count=1, flags=re.S)


def design4(v2):
    s = sub_all(v2, [
        (FROST, CLOUD), (f"rgba({FROST_RGB},", f"rgba({CLOUD_RGB},"),
        ("#F5F8FB", "#F7F5F1"), ("#E4EAF1", "#E8E4DC"), ("#DCE3EC", "#E1DCD3"), ("#D5DDE8", "#DAD4CA"),
        ("#C5CFDC", "#CEC7BB"), ("#C9D6E6", "#E2DDD4"), ("#C9D3E0", "#D9D3C8"),
    ])
    logo_files("cloud", AUR, CLOUD)
    s = use_logo(s, "cloud")
    s = add_css(s, f"""
/* ===== Design 4 · Cloud Dancer: warm off-white, Polar Night ink, Aurora Green light ===== */
:root{{--bg:{CLOUD};--line:#DAD4CA;--page-bg:radial-gradient(1100px 560px at 80% -10%,rgba({AUR_RGB},.16),transparent 62%),linear-gradient(180deg,#F7F5F1,{CLOUD})}}
header.nav{{background:rgba(240,238,233,.74)!important;border-bottom-color:#DAD4CA!important}}
/* logo capsule in Polar Night so the Aurora mark and Cloud wordmark read clearly */
.glass-logo{{background:{NIGHT}!important;box-shadow:0 8px 22px -12px rgba(11,20,38,.6)!important;border:0!important}}
.glass-logo .mark-glow{{background:radial-gradient(circle,rgba({AUR_RGB},.45),transparent 70%)!important}}
.glass-logo::after{{background:radial-gradient(closest-side,rgba({AUR_RGB},.25),transparent)!important}}
footer{{background:{NIGHT}!important;color:{CLOUD}!important}}
footer a,footer span,footer p{{color:rgba({CLOUD_RGB},.78)!important}}
footer a:hover{{color:{CLOUD}!important}}
""")
    return retitle(s.replace(f'content="{FROST}"', f'content="{CLOUD}"'), 4)


def design5(v1):
    s = sub_all(v1, [
        # night family -> near-black family
        (NIGHT, NOIR), ("#08101F", "#060708"), ("#0D182D", "#101315"), ("#101C33", "#14181B"),
        ("#111D35", "#14181B"), ("#1A2742", "#1B2024"), ("#22314F", "#262C31"), ("#2A3A5C", "#22292E"),
        ("#14304A", "#18393D"), ("#1E6B55", TEAL), ("#12324A", "#12302F"),
        (f"rgba({NIGHT_RGB},", "rgba(10,12,14,"), ("rgba(17,29,53,", "rgba(20,24,27,"),
        ("rgba(8,16,31,", "rgba(6,7,8,"), ("rgba(4,9,20,", "rgba(3,4,5,"),
        # aurora green -> teal; light greens -> off-white
        (AUR, TEAL_LT), (f"rgba({AUR_RGB},", f"rgba({TEAL_LT_RGB},"),
        ("#9DF9CF", CLOUD), ("#BDFBDF", CLOUD), ("#D6FDEB", CLOUD), ("#C8FCE4", CLOUD), ("#B9FBDD", CLOUD),
        # frost -> warm off-white, cool greys -> warm greys
        (FROST, CLOUD), (f"rgba({FROST_RGB},", f"rgba({CLOUD_RGB},"),
        ("#A9B6C8", "#ACA79E"), ("#9AA9BE", "#9C978E"), ("#AEB9C9", "#ACA79E"), ("#9AA6B6", "#9C978E"),
        ("#B9C5D4", "#BDB8AE"), ("#B3C0D0", "#B6B1A7"), ("#DCE4EE", "#E4E0D8"), ("#8E9AAB", "#8F8A82"),
        ("#7D8A9C", "#827D75"), ("#C9D3E0", "#D3CEC4"),
    ])
    sels = accent_text_selectors(v1)
    logo_files("teal", CLOUD, CLOUD)
    s = use_logo(s, "teal")
    s = add_css(s, f"""
/* ===== Design 5 · Teal Noir: near-black, deep teal, warm off-white ===== */
:root{{--bg:{NOIR};--surface:#14181B;--ink:{CLOUD};--muted:#ACA79E;--line:#262C31;--accent:{TEAL};--accent-ink:{CLOUD};
--accent-soft:#12302F;--brand:{TEAL_LT};--signal:{CLOUD};--good:{TEAL_LT};--blob1:{TEAL};--blob2:#1B2024;--blob3:{TEAL};
--dot:{CLOUD};--con-bg:#101315;--con-fg:{CLOUD};--con-muted:#9C978E;--con-line:#262C31;
--page-bg:radial-gradient(1100px 560px at 78% -8%,rgba({TEAL_RGB},.30),transparent 62%),linear-gradient(180deg,#101315,{NOIR})}}
{",".join(sels)}{{color:{CLOUD}!important}}
.hero h1 em{{color:{CLOUD}!important;background:none!important;-webkit-background-clip:initial!important;background-clip:initial!important;filter:none!important;
  text-decoration:underline;text-decoration-color:{TEAL_LT};text-decoration-thickness:.08em;text-underline-offset:.12em}}
.btn-primary{{background:{TEAL}!important;color:{CLOUD}!important;box-shadow:inset 0 1px 0 rgba(240,238,233,.12)}}
.btn-primary *{{color:{CLOUD}!important}}
.btn-primary:hover{{background:#256C74!important;box-shadow:0 10px 28px -12px rgba({TEAL_LT_RGB},.7)!important}}
.stars{{color:{CLOUD}}}
header.nav{{background:rgba(10,12,14,.72)!important}}
.vswitch a.on{{background:{TEAL}!important;color:{CLOUD}!important}}
/* logo capsule in deep teal, off-white logo */
.glass-logo{{background:{TEAL}!important;border:0!important;box-shadow:0 8px 24px -12px rgba({TEAL_LT_RGB},.8)!important}}
.glass-logo .mark-glow{{background:radial-gradient(circle,rgba({CLOUD_RGB},.25),transparent 70%)!important}}
.glass-logo::after{{display:none}}
""")
    return retitle(s.replace(f'content="{NIGHT}"', f'content="{NOIR}"'), 5)


def switcher_all(s, n):
    return re.sub(r'<nav class="vswitch".*?</nav>', switcher(n), s, count=1, flags=re.S)


def design3_logo(v3):
    """Design 3: real logo shapes, recoloured to the aurora palette (Atiq, 8 Dec 2026)."""
    logo_files("aurora", AUR, FROST)
    s = use_logo(v3, "aurora")
    return add_css(s, f"""
/* Design 3 logo: Aurora mark + Frost wordmark in a Polar Night capsule with a soft aurora edge */
.glass-logo{{background:linear-gradient(180deg,#0F1B33,{NIGHT})!important;border:0!important;
  box-shadow:inset 0 1px 0 rgba({FROST_RGB},.08),0 0 0 1px rgba({AUR_RGB},.28),0 10px 30px -12px rgba({AUR_RGB},.55)!important}}
.glass-logo .mark-glow{{background:radial-gradient(circle,rgba({AUR_RGB},.5),transparent 70%)!important}}
.glass-logo::after{{background:radial-gradient(closest-side,rgba({AUR_RGB},.22),transparent)!important}}
""")


def globe_parts():
    raw = (ROOT / "tools" / "globe-section.html").read_text()
    land = (ROOT / "tools" / "land-points.json").read_text().strip()
    part = {}
    for name in ("CSS", "SECTION", "HERO", "STAGE", "SCRIPT"):
        m = re.search(r"<!--" + name + r"-->(.*?)(?=<!--[A-Z]+-->|\Z)", raw, flags=re.S)
        part[name] = m.group(1).strip()
    part["SECTION"] = part["SECTION"].replace("__STAGE__", part["STAGE"])
    part["HERO"] = part["HERO"].replace("__STAGE__", part["STAGE"])
    part["SCRIPT"] = part["SCRIPT"].replace("__LAND__", land)
    return part


def cut_block(s, start_marker, tag="div"):
    """Remove the element that starts at start_marker (balanced by tag) and return (s_without, block)."""
    i = s.index(start_marker)
    depth, j = 0, i
    pat = re.compile(r"<" + tag + r"\b|</" + tag + r">")
    for m in pat.finditer(s, i):
        depth += 1 if m.group(0).startswith("<" + tag) else -1
        if depth == 0:
            j = m.end()
            break
    return s[:i] + s[j:], s[i:j]


def with_globe_css_js(s, g):
    s = add_css(s, g["CSS"].replace("<style>", "").replace("</style>", ""))
    return s.replace("</body>", g["SCRIPT"] + "\n</body>", 1)


HOME_END = '</div>\n<div class="page pp pp-svc"'


def layout_hero_globe(s):
    """Option A (/1): globe in the hero where the console was; the Store X-Ray report right below the hero."""
    g = globe_parts()
    s = s.replace('<canvas id="globe" aria-hidden="true"></canvas>', "", 1)
    # the console stays in the page (its script fills it) but is hidden; the globe takes its column
    s = add_css(s, ".hero .console{display:none!important}")
    # put the globe as the hero's second column
    i = s.index('<div class="wrap hero-grid">')
    end_hero = s.index("</section>", i)
    k = s.rfind("</div>", i, end_hero)  # closes hero-grid
    s = s[:k] + g["HERO"] + "\n" + s[k:]
    s, xr = cut_block(s, '<section id="xray"', tag="section")
    xr_page = '<div class="page pp pp-how" data-page="Store X-Ray"><div class="pfx" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n' + xr.replace('style="padding-top:0"', "", 1) + "\n</div>\n"
    s = s.replace(HOME_END, "</div>\n" + xr_page + '<div class="page pp pp-svc"', 1)
    return with_globe_css_js(s, g)


def layout_globe_after_xray(s):
    """Option B (/2): hero as before (console + background globe), full interactive globe right after the X-Ray report."""
    g = globe_parts()
    i = s.index('<section id="xray"')
    j = s.index("</section>", i) + len("</section>")
    s = s[:j] + "\n" + g["SECTION"] + s[j:]
    return with_globe_css_js(s, g)


def add_world_globe(s):
    """Design 3 / homepage: the hero globe becomes its own 'One team in Dhaka, stores in 16+ countries' section
    with real continents, client countries and sample work flowing in and out."""
    g = globe_parts()
    s = s.replace('<canvas id="globe" aria-hidden="true"></canvas>', "", 1)
    assert HOME_END in s, "globe anchor missing"
    s = s.replace(HOME_END, g["SECTION"] + "\n" + HOME_END, 1)
    return with_globe_css_js(s, g)


NO_GOLD_HEX = {
    "#FFC14A": "#7FE0FF", "#FFB43A": "#7FE0FF", "#FFD27A": "#BDEFFF", "#FFE29A": "#BDEFFF", "#FFF3C4": "#E6F8FF",
    "#C7801C": "#0E6E7C", "#E88A00": "#2CC0FF", "#F59E0B": "#2CC0FF", "#E07B00": "#2CC0FF", "#C97F00": "#0A7CC4",
    "#D9C49A": "#B9C5D4", "#1A1205": "#021019", "#1A1405": "#021019",
    "#B6FF3B": "#7FE0FF", "#E8FFC9": "#E6F8FF", "#26331A": "#0A2639", "#5E7A3A": "#0E6E7C", "#0B1205": "#021019",
}
NO_GOLD_RGBA = [(r"255,\s*180,\s*58", "127,224,255"), (r"255,\s*176,\s*40", "127,224,255"),
                (r"255,\s*170,\s*40", "127,224,255"), (r"182,\s*255,\s*59", "127,224,255")]


def hero_world_globe(s):
    """Original design: the hero globe keeps its size and place, but becomes a real world map you can spin,
    with Assistaa HQ in Dhaka and the countries we serve (Netherlands, US, UK always labelled)."""
    raw = (ROOT / "tools" / "globe-hero.html").read_text()
    land = (ROOT / "tools" / "land-points.json").read_text().strip()
    part = {n: re.search(r"<!--" + n + r"-->(.*?)(?=<!--[A-Z]+-->|\Z)", raw, flags=re.S).group(1).strip() for n in ("CSS", "MARKUP", "SCRIPT")}
    assert '<canvas id="globe" aria-hidden="true"></canvas>' in s
    s = s.replace('<canvas id="globe" aria-hidden="true"></canvas>', part["MARKUP"], 1)
    s = add_css(s, part["CSS"].replace("<style>", "").replace("</style>", ""))
    return s.replace("</body>", part["SCRIPT"].replace("__LAND__", land) + "\n</body>", 1)


def original_no_gold():
    """/3: the site as it was before the redesign (cyan on navy), with the gold/amber and lime accents taken out."""
    s = recolour(SRC, NO_GOLD_HEX, NO_GOLD_RGBA)
    s = s.replace("<head>", "<head>\n" + PERF_HEAD, 1)
    s = s.replace("<title>Assistaa · ", "<title>Design 3 · Assistaa · ", 1)
    s = s.replace("if (!reduce && !LITE && window.matchMedia('(hover:hover) and (pointer:fine)').matches){\ndocument.querySelectorAll('.tilt')",
                  "if (!reduce && window.matchMedia('(hover:hover) and (pointer:fine)').matches){\ndocument.querySelectorAll('.console.tilt')", 1)
    s = s.replace("if (!reduce) requestAnimationFrame(frame);", "if (!reduce) (window.__globeRaf||requestAnimationFrame)(frame);", 1)
    s = add_css(s, PERF_CSS + """
/* X-Ray scan panel: score area and waiting steps easier to see */
.xr-nums small{color:#BDEFFF!important;opacity:1}
.xr-nums strong{color:#7FE0FF!important;text-shadow:0 0 18px rgba(44,192,255,.55),0 0 2px rgba(127,224,255,.6)}
.xr-nums span{color:#D6E6F5!important}
.xr-ring circle{stroke:rgba(127,224,255,.22)}
.xr-ring #xrArc{stroke:#2CC0FF!important;filter:drop-shadow(0 0 6px rgba(44,192,255,.7))}
.xr-steps li{opacity:.5}
.xr-steps li.in{opacity:1}
/* smoothness: sections that are off screen pause their decorative animations */
.page.off *,.page.off *::before,.page.off *::after{animation-play-state:paused!important}
/* smoothness: the reviews glow was blurred and animated (repainted every frame); soft gradients need neither */
.tw::before{filter:none!important;animation:none!important}
.tw-spot,.tw-row,.svc,.pp .plan,.pp .form,.split{contain:paint}
.hero .cta .btn{font-size:17px;padding:18px 28px}
.hero .cta .btn-ghost{font-weight:700;border:2px solid rgba(220,232,245,.75);background:rgba(220,232,245,.12);color:#FFFFFF;box-shadow:0 0 0 4px rgba(44,192,255,.08),0 10px 28px -14px rgba(44,192,255,.7)}
.hero .cta .btn-ghost:hover{border-color:#2CC0FF;background:rgba(44,192,255,.16);transform:translateY(-2px)}
@media (max-width:520px){.hero .cta .btn{font-size:16px;padding:16px 22px}}
/* soft moving light that passes over headings while they are on screen */
.sheen{background:linear-gradient(100deg,#F3F6FA 0%,#F3F6FA 42%,#BDEFFF 48%,#7FE0FF 50%,#BDEFFF 52%,#F3F6FA 58%,#F3F6FA 100%) 0 0/250% 100%;
  -webkit-background-clip:text;background-clip:text;color:transparent!important;text-shadow:none!important}
.sheen.go{animation:sheen 4.7s cubic-bezier(.45,0,.25,1) infinite}
@keyframes sheen{0%{background-position:100% 0}52%,100%{background-position:0 0}}
/* headline stays still (no rise on load, no jump when it scrolls back into view); only the light moves */
.hero h1 .line span{animation:none!important;transform:none!important}
.hero h1 .line span.sheen.go{animation:sheen 4.7s cubic-bezier(.45,0,.25,1) .6s infinite!important}
@media (prefers-reduced-motion:reduce){.sheen.go{animation:none}}
.vswitch a.on{background:#2CC0FF!important;color:#021019!important}
""")
    s = hero_world_globe(s)
    sheen_js = """<script>
/* pause decorative animations in sections that are off screen (big win on phones) */
(function(){if(!('IntersectionObserver' in window))return;var io=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('off',!e.isIntersecting);});},{rootMargin:'200px 0px'});
[].forEach.call(document.querySelectorAll('.page'),function(pg){io.observe(pg);});})();
</script>
<script>
/* soft light sweep over headings, only while they are visible */
(function(){var hs=[].slice.call(document.querySelectorAll('.hero h1 .line:not(:last-child) span, .sec-head h2, .case-head h2, .xray h2, .book h2'));
if(!hs.length||!('IntersectionObserver' in window))return;
hs.forEach(function(h,i){h.classList.add('sheen');h.style.animationDelay=(i%4)*0.6+'s';});
var io=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('go',e.isIntersecting);});});
hs.forEach(function(h){io.observe(h);});})();
</script>"""
    s = s.replace("</body>", sheen_js + "\n</body>", 1)
    return s.replace("</body>", switcher(3) + "\n" + PERF_JS + "\n</body>", 1)


def homepage(v3):
    s = v3.replace('<meta name="robots" content="noindex,nofollow">\n', "", 1)
    s = s.replace("<title>Design 3 · ", "<title>", 1)
    s = re.sub(r'<nav class="vswitch[^"]*".*?</nav>\n?', "", s, count=1, flags=re.S)
    s = re.sub(r"<title>Lights \d+ · ", "<title>", s, count=1)
    (ROOT / "index.html").write_text(s)
    print("wrote index.html (homepage = Design 3)", len(s))


# Dec 8 round 3: the original cyan design (old /3) is the homepage. /1-/10 are the same page with
# 10 different background-light treatments for Atiq to pick from. Nothing else changes between them.
LIGHTS = [
    # name, page glow 1, page glow 2, fixed blobs (3), glow opacity, extra css
    ("Original", None, None, None, None, ""),
    ("Pure cyan", "#00AEEF", "#0091D4", ("#00AEEF", "#0091D4", "#0E6E7C"), .5, ""),
    ("Deep ocean", "#0E6E7C", "#0A3D66", ("#0E6E7C", "#0A3D66", "#0A2639"), .45, ""),
    ("Aurora", "#00AEEF", "#3DF5A6", ("#00AEEF", "#3DF5A6", "#0E6E7C"), .45, ""),
    ("Midnight clean", "#0091D4", "#0A3D66", ("#0A3D66", "#0A2639", "#0A2639"), .18, ".bgfx .b2,.bgfx .b3{display:none}"),
    # Locked for the homepage on 8 Dec 2026 ("lock /6 and add bit more"): stronger, wider spotlight
    ("Top spotlight", "#00AEEF", "#00AEEF", ("#00AEEF", "#0A2639", "#0A2639"), .68,
     ".pfx i:nth-child(n+2){display:none!important}.pfx i:nth-child(1){width:1400px!important;height:820px!important;top:-430px!important;left:50%!important;right:auto!important;margin-left:-700px}"
     ".bgfx .b2,.bgfx .b3{display:none}.bgfx .b1{width:720px!important;height:720px!important;left:50%!important;right:auto!important;margin-left:-360px;top:-340px!important;opacity:.62!important}"),
    ("Side beams", "#00AEEF", "#2F55D4", ("#00AEEF", "#2F55D4", "#0A2639"), .55,
     ".pfx i:nth-child(n+3){display:none!important}"
     ".pfx i:nth-child(1){width:520px!important;height:900px!important;top:20%!important;right:-330px!important;left:auto!important;bottom:auto!important}"
     ".pfx i:nth-child(2){width:520px!important;height:900px!important;top:10%!important;left:-330px!important;right:auto!important;bottom:auto!important}"),
    ("Cyan and violet", "#00AEEF", "#7A4BD6", ("#00AEEF", "#7A4BD6", "#2F55D4"), .6, ""),
    ("Ice", "#BDEFFF", "#7FE0FF", ("#BDEFFF", "#7FE0FF", "#0E6E7C"), .22, ""),
    ("Living lights", "#00AEEF", "#0E6E7C", ("#00AEEF", "#2F55D4", "#0E6E7C"), .5,
     ".pfx i,.bgfx .blob{will-change:transform!important}"
     ".pfx i:nth-child(1),.bgfx .b1{animation:drift1 26s ease-in-out infinite alternate!important}"
     ".pfx i:nth-child(2),.bgfx .b2{animation:drift2 30s ease-in-out infinite alternate!important}"
     ".pfx i:nth-child(3),.bgfx .b3{animation:drift3 32s ease-in-out infinite alternate!important}"
     ".pfx i:nth-child(4){animation:drift1 28s ease-in-out infinite alternate-reverse!important}"
     "@media (prefers-reduced-motion:reduce){.pfx i,.bgfx .blob{animation:none!important}}"),
]


def lights_switcher(n):
    links = "".join(f'<a href="/{i}"{" class=on" if i == n else ""} aria-label="Lights {i}: {LIGHTS[i-1][0]}" title="{LIGHTS[i-1][0]}">{i}</a>' for i in range(1, 11))
    return f'<nav class="vswitch lights" aria-label="Background light versions"><span>{LIGHTS[n-1][0]}</span>{links}<a href="/" aria-label="Current site">Live</a></nav>'


LIGHTS_UI = """
.vswitch.lights{max-width:calc(100vw - 28px);overflow-x:auto;scrollbar-width:none}
.vswitch.lights a{min-width:32px;padding:0 9px}
.vswitch.lights span{white-space:nowrap;min-width:9.5em}
@media (max-width:520px){.vswitch.lights span{display:none}.vswitch.lights a{min-width:30px;padding:0 6px}}
"""


def lights_variant(base, n):
    name, c1, c2, blobs, op, extra = LIGHTS[n - 1]
    css = LIGHTS_UI
    if c1:
        css += f"html .page.pp{{--c1:{c1}!important;--c2:{c2}!important}}\n"
        css += f":root{{--blob1:{blobs[0]}!important;--blob2:{blobs[1]}!important;--blob3:{blobs[2]}!important}}\n"
        css += f"html .pfx i{{opacity:{op}!important}}html .bgfx .blob{{opacity:{min(.6, op + .05)}!important}}\n"
    css += extra
    s = add_css(base, "\n/* ===== Background lights " + str(n) + " · " + name + " ===== */\n" + css)
    s = re.sub(r'<nav class="vswitch".*?</nav>', lights_switcher(n), s, count=1, flags=re.S)
    return s.replace("<title>Design 3 · ", f"<title>Lights {n} · ", 1)


home = original_no_gold()
for n in range(1, 11):
    save(n, lights_variant(home, n))
HOME_LIGHTS = 6  # locked by Atiq, 8 Dec 2026
homepage(lights_variant(home, HOME_LIGHTS))
