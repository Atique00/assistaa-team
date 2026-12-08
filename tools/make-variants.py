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
SRC = (ROOT / "index.html").read_text()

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
.tilt{transform:none!important;will-change:auto!important}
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


def build(n):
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
    # globe loop goes through the pausing helper
    s = s.replace("if (!reduce) requestAnimationFrame(frame);", "if (!reduce) (window.__globeRaf||requestAnimationFrame)(frame);", 1)
    # last stylesheet before </head> gets the variant CSS
    idx = s.rfind("</style>", 0, s.find("</head>"))
    s = s[:idx] + PERF_CSS + extra + s[idx:]
    s = s.replace("</body>", switcher(n) + "\n" + PERF_JS + "\n</body>", 1)
    out = ROOT / str(n) / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s)
    print("wrote", out.relative_to(ROOT), len(s))


for n in (1, 2, 3):
    build(n)
