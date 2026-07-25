/* Amphoreus site — shared chrome (sidebar, header, view-mode toggle) */

(function () {
  const NAV = [
    { id: 'index',     href: 'index.html',     label: '实验总览', en: 'Overview' },
    { id: 'chronicle', href: 'chronicle.html', label: '编年史',   en: 'Chronicle' },
    { id: 'heirs',     href: 'heirs.html',     label: '黄金裔',   en: 'Chrysos Heirs' },
    { id: 'titans',    href: 'titans.html',    label: '泰坦',     en: 'Titans' },
    { id: 'tide',      href: 'tide.html',      label: '黑潮监测', en: 'Black Tide' },
    { id: 'scepter',   href: 'scepter.html',   label: 'δ-me13',   en: 'Scepter Log' },
    { id: 'cities',    href: 'cities.html',    label: '城邦',     en: 'Cities' },
    { id: 'codex',     href: 'codex.html',     label: '如我所书', en: 'As I\'ve Written' },
    { id: 'progress',  href: 'progress.html',  label: '项目进度', en: 'Progress' },
  ];

  // --- View mode persistence --------------------------------------------
  function getView() {
    return localStorage.getItem('amph-view') || 'classical';
  }
  function setView(v) {
    localStorage.setItem('amph-view', v);
    document.body.dataset.view = v;
    document.body.classList.toggle('view-lygus', v === 'lygus');
    document.body.classList.toggle('view-classical', v === 'classical');
    // notify any page-local listeners
    window.dispatchEvent(new CustomEvent('amph:viewchange', { detail: v }));
  }

  function mountChrome(activeId) {
    const view = getView();
    document.body.dataset.view = view;
    document.body.classList.toggle('view-lygus', view === 'lygus');
    document.body.classList.toggle('view-classical', view === 'classical');

    // sidebar
    const aside = document.createElement('aside');
    aside.className = 'amph-sidebar';
    aside.innerHTML = `
      <a class="amph-brand" href="index.html">
        <svg width="28" height="40" viewBox="0 0 28 40" fill="none" stroke="currentColor" stroke-width="1.4">
          <path d="M14 2 C7 2, 4 8, 4 16 C4 26, 9 32, 14 38 C19 32, 24 26, 24 16 C24 8, 21 2, 14 2 Z"/>
          <path d="M9 14 H19 M10 19 H18 M11 24 H17"/>
          <circle cx="14" cy="11" r="2"/>
        </svg>
        <div>
          <div class="amph-brand-cn">翁法罗斯</div>
          <div class="amph-brand-en">AMPHOREUS</div>
        </div>
      </a>

      <nav class="amph-nav">
        ${NAV.map(n => `
          <a href="${n.href}" class="amph-nav-item ${n.id === activeId ? 'is-active' : ''}">
            <span class="amph-nav-cn">${n.label}</span>
            <span class="amph-nav-en">${n.en}</span>
          </a>
        `).join('')}
      </nav>

      <div class="amph-sidebar-foot">
        <div class="amph-viewtoggle" role="tablist" aria-label="View mode">
          <button data-v="classical" class="${view === 'classical' ? 'is-on' : ''}">
            <span class="cn">古典视角</span><span class="en">CLASSICAL</span>
          </button>
          <button data-v="lygus" class="${view === 'lygus' ? 'is-on' : ''}">
            <span class="cn">来古士视角</span><span class="en">δ-ME13</span>
          </button>
        </div>
        <div class="amph-admin">
          <span class="dot"></span>
          <div>
            <div class="who">来古士 · Administrator</div>
            <div class="sub">scepter δ-me13 · privileged</div>
          </div>
        </div>
      </div>
    `;
    document.body.prepend(aside);

    aside.querySelectorAll('[data-v]').forEach(btn => {
      btn.addEventListener('click', () => {
        setView(btn.dataset.v);
        aside.querySelectorAll('[data-v]').forEach(b => b.classList.toggle('is-on', b.dataset.v === btn.dataset.v));
      });
    });
  }

  window.AMPH_CHROME = { mountChrome, getView, setView };
})();
