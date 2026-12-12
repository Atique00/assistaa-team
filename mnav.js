/* Phone menu: shown whenever the page's own top links are hidden. Copies those links into a panel. */
(function () {
  var links = document.querySelector('header .nav-links'), act = document.querySelector('header .nav-act');
  if (!links || !act) return;
  var css = document.createElement('style');
  css.textContent =
    '.mnav-btn{display:none;align-items:center;justify-content:center;width:42px;height:42px;border-radius:12px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.04);color:#F3F6FA;cursor:pointer;padding:0;flex:none}' +
    '.mnav-btn.on{display:inline-flex}.mnav-btn svg{width:20px;height:20px}' +
    '.mnav-btn .x{display:none}.mnav-open .mnav-btn .x{display:block}.mnav-open .mnav-btn .b{display:none}' +
    '.mnav{position:fixed;left:12px;right:12px;top:72px;z-index:1000;max-height:calc(100dvh - 90px);overflow:auto;padding:10px;border-radius:18px;background:#0B1321;border:1px solid #1B2638;box-shadow:0 30px 60px -20px rgba(0,0,0,.8);opacity:0;visibility:hidden;transform:translateY(-8px);transition:opacity .2s,transform .2s,visibility .2s}' +
    '.mnav-open .mnav{opacity:1;visibility:visible;transform:none}' +
    '.mnav a{display:block;padding:13px 14px;border-radius:12px;color:#F3F6FA;text-decoration:none;font:600 16px/1.3 var(--f-body,system-ui)}' +
    '.mnav a:active,.mnav a:hover{background:#13203A}' +
    '.mnav a small{display:block;font-weight:500;font-size:13px;color:#AEB9C9;margin-top:2px}' +
    '.mnav .grp{font:500 11px var(--f-mono,monospace);letter-spacing:.12em;text-transform:uppercase;color:#7FE0FF;padding:10px 14px 4px}' +
    '.mnav hr{border:0;border-top:1px solid #1B2638;margin:6px 8px}' +
    '@media (max-width:420px){header .nav-act .nav-login{display:none}}' +
    '@media (prefers-reduced-motion:reduce){.mnav{transition:none}}';
  document.head.appendChild(css);

  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'mnav-btn'; btn.setAttribute('aria-label', 'Menu'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'mnav');
  btn.innerHTML = '<svg class="b" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  act.appendChild(btn);

  var panel = document.createElement('nav');
  panel.className = 'mnav'; panel.id = 'mnav'; panel.setAttribute('aria-label', 'Menu');
  var html = '', dd = links.querySelector('.nav-dd .dd');
  if (dd) {
    html += '<div class="grp">Services</div>';
    [].forEach.call(dd.querySelectorAll('a'), function (a) {
      var b = a.querySelector('b'), s = a.querySelector('span');
      html += '<a href="' + a.getAttribute('href') + '">' + (b ? b.textContent : a.textContent) + (s ? '<small>' + s.textContent + '</small>' : '') + '</a>';
    });
    html += '<hr>';
  }
  [].forEach.call(links.children, function (el) {
    if (el.classList.contains('nav-dd')) return;
    if (el.tagName === 'A') html += '<a href="' + el.getAttribute('href') + '">' + el.textContent.trim() + '</a>';
  });
  if (!/href="\/blog"/.test(html)) html += '<a href="/blog">Guides</a>';
  var login = act.querySelector('.nav-login');
  if (login) html += '<hr><a href="' + login.getAttribute('href') + '">Log in</a>';
  panel.innerHTML = html;
  document.body.appendChild(panel);

  function set(open) {
    document.documentElement.classList.toggle('mnav-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function fit() {
    var show = getComputedStyle(links).display === 'none';
    btn.classList.toggle('on', show);
    if (!show) set(false);
    var h = document.querySelector('header');
    if (h) panel.style.top = Math.round(h.getBoundingClientRect().bottom + 8) + 'px';
  }
  btn.addEventListener('click', function (e) { e.stopPropagation(); fit(); set(!document.documentElement.classList.contains('mnav-open')); });
  panel.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  document.addEventListener('click', function (e) { if (!panel.contains(e.target) && e.target !== btn) set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { set(false); btn.focus(); } });
  addEventListener('resize', fit); fit();
})();
