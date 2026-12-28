/* Portfolio app: renders every page from data/portfolio.json.
   Pages are hash routes: #home #career #skills #achievements #projects #contact
   and #project-<id> for each project's own page.
   To add a project, add an entry to "projects" in data/portfolio.json. */
{
  const app = document.getElementById('app');
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const fmtDate = d => {
    if (!d) return '';
    const [y, m, day] = String(d).split('-');
    if (!m) return y;
    return day ? `${MONTHS[+m - 1]} ${+day}, ${y}` : `${MONTHS[+m - 1]} ${y}`;
  };
  const sortKey = s => { // "Apr 2025" -> "2025-04"
    const [mon, yr] = String(s).split(' ');
    const i = MONTHS.indexOf(mon);
    return i < 0 ? String(s) : `${yr}-${String(i + 1).padStart(2, '0')}`;
  };

  /* icons (Lucide-style, stroke) */
  const P = {
    arrow: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    back: '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
    download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    mail: '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    briefcase: '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
    grad: '<path d="M22 10 12 5 2 10l10 5 10-5Z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/><path d="M22 10v6"/>',
    trophy: '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    folder: '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    code: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    github: '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>',
    linkedin: '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
    pin: '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    calendar: '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
    close: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    chevron: '<path d="m6 9 6 6 6-6"/>',
    sparkles: '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    cpu: '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/>',
    chart: '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    zap: '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    terminal: '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
    flask: '<path d="M10 2v7.5a2 2 0 0 1-.2.9L4.7 20.6a1 1 0 0 0 .9 1.4h12.8a1 1 0 0 0 .9-1.4l-5.1-10.2a2 2 0 0 1-.2-.9V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
    nodes: '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M9 6h6"/><path d="M6 9v3a3 3 0 0 0 3 3h6"/>',
    check: '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m9 12 2 2 4-4"/>',
    users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    globe: '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    building: '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
    target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    pulse: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    image: '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    file: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M16 13H8M16 17H8M10 9H8"/>'
  };
  const icon = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${P[n] || ''}</svg>`;

  const CAT = { // project category -> icon
    'Generative AI': 'sparkles', 'Machine learning': 'cpu', 'Research': 'flask',
    'AI & algorithms': 'nodes', 'Healthcare': 'pulse', 'Analytics': 'chart', 'Business intelligence': 'chart', 'Data engineering': 'database'
  };
  const SKILL = { // skill group -> [icon, colour]
    'Machine learning': ['cpu', 'purple'], 'Generative AI': ['sparkles', 'pink'], 'Programming': ['code', 'blue'],
    'Business intelligence': ['chart', 'amber'], 'Data and platforms': ['database', 'cyan'],
    'Automation': ['zap', 'green'], 'Engineering tools': ['terminal', 'blue']
  };
  const ACH = { // achievement type -> [icon, colour, card class, tab label]
    'Award': ['trophy', 'amber', 'award', 'Awards'], 'Certification': ['check', 'green', 'cert', 'Certifications'],
    'Leadership': ['users', 'pink', 'lead', 'Leadership']
  };
  const CEFR = { A1: 15, A2: 32, B1: 50, B2: 68, C1: 86, C2: 100 };

  let D = null;
  const state = { career: 'All', projects: 'All', achievements: 'All' };

  const pageHead = (kicker, title, desc) => `
    <header class="page-head"><p class="kicker">${esc(kicker)}</p><h1>${esc(title)}</h1>${desc ? `<p class="sec-desc">${esc(desc)}</p>` : ''}</header>`;
  const tabs = (key, opts) => `<div class="tabs" role="group" aria-label="Filter">${opts.map(([v, label]) =>
    `<button type="button" data-tab="${esc(key)}" data-val="${esc(v)}" aria-pressed="${state[key] === v}">${esc(label)}</button>`).join('')}</div>`;
  const tagList = arr => arr?.length ? `<div class="tags">${arr.map(t => `<span class="tag">${esc(t)}</span>`).join('')}</div>` : '';

  /* ---------------- HOME ---------------- */
  function feedItems() {
    return [
      ...D.projects.filter(p => p.date).map(p => ({ date: p.date, type: 'Project', title: p.title, text: p.summary, link: `#project-${p.id}`, ic: CAT[p.categories?.[0]] || 'folder', col: 'purple' })),
      ...D.achievements.filter(a => a.date).map(a => ({ date: a.date, type: a.type, title: a.title, text: a.org, link: '#achievements', ic: (ACH[a.type] || ACH.Award)[0], col: (ACH[a.type] || ACH.Award)[1] })),
      ...(D.updates || []).map(u => ({ ic: 'sparkles', col: 'blue', ...u }))
    ].sort((a, b) => String(b.date).localeCompare(String(a.date))).slice(0, 6);
  }
  function home() {
    const p = D.profile;
    const photo = p.photo ? `<div class="photo"><img src="${esc(p.photo)}" alt="Photo of ${esc(p.name)}"></div>` : '';
    const explore = [
      ['#career', 'briefcase', 'blue', 'Career', 'Experience and education timeline'],
      ['#skills', 'code', 'purple', 'Skills', 'ML, generative AI, BI and data platforms'],
      ['#achievements', 'trophy', 'amber', 'Achievements', 'Awards, certifications and leadership'],
      ['#publications', 'file', 'green', 'Publications', 'Thesis and research writing'],
      ['#projects', 'folder', 'cyan', 'Projects', 'Data and AI projects, with measured results'],
      ['#contact', 'mail', 'pink', 'Contact', 'Email, LinkedIn and GitHub'],
      [p.cv, 'download', 'blue', 'Download CV', 'My latest CV as a PDF', true]
    ];
    return `<div class="view">
      <section class="hero">
        <div class="hero-in">
          ${photo}
          <span class="avail"><i aria-hidden="true"></i>${esc(p.availability)}</span>
          <p class="eyebrow-name">${esc(p.name)}</p>
          <h1>${esc(p.headline[0])} <span class="grad-text">${esc(p.headline[1])}</span></h1>
          <p class="hero-sub">${esc(p.subtitle)}</p>
          <p class="hero-desc">${esc(p.summary)}</p>
          <div class="hero-cta">
            <a class="btn btn-grad" href="#projects">View Projects ${icon('arrow')}</a>
            <a class="btn btn-glass" href="${esc(p.cv)}" download="Frederick_Theodore_CV.pdf">${icon('download')} Download CV</a>
            <a class="btn btn-ghost" href="#contact">${icon('mail')} Contact</a>
          </div>
          <div class="hero-facts">${p.heroFacts.map(f => `<span>${icon(f.icon)}${esc(f.text)}</span>`).join('')}</div>
          <div class="marquee" role="region" aria-label="Skills">
            <div class="track">${p.heroTech.map(t => `<span>${esc(t)}</span>`).join('')}${p.heroTech.map(t => `<span aria-hidden="true">${esc(t)}</span>`).join('')}</div>
          </div>
        </div>
      </section>
      <section class="section section-soft"><div class="wrap">
        <div class="sec-head"><div><p class="kicker">Explore</p><h2 class="sec-title">Everything in one place</h2></div></div>
        <div class="explore">${explore.map(([href, ic, col, t, s, dl]) => `
          <a class="xcard" href="${esc(href)}"${dl ? ' download="Frederick_Theodore_CV.pdf"' : ''}>
            <span class="tile t-${col}">${icon(ic)}</span>
            <h3>${esc(t)}</h3><p>${esc(s)}</p>
            <span class="go">${dl ? 'Download' : 'Open'} ${icon(dl ? 'download' : 'arrow')}</span>
          </a>`).join('')}</div>
      </div></section>
      <section class="section"><div class="wrap">
        <div class="sec-head">
          <div><p class="kicker">Live feed</p><h2 class="sec-title">Latest updates</h2><p class="sec-desc">New projects, awards and certificates, newest first.</p></div>
          <span class="live"><i aria-hidden="true"></i>Updated ${esc(fmtDate(D.updated))}</span>
        </div>
        <div class="feed">${feedItems().map(u => `
          <a class="fitem" href="${esc(u.link || '#home')}">
            <span class="tile t-${u.col}">${icon(u.ic)}</span>
            <div class="fbody">
              <div class="fmeta"><span class="badge b-${u.col}">${esc(u.type)}</span><span>${esc(fmtDate(u.date))}</span></div>
              <h3>${esc(u.title)}</h3>
              ${u.text ? `<p>${esc(u.text)}</p>` : ''}
            </div>
            <span class="farrow">${icon('arrow')}</span>
          </a>`).join('')}</div>
      </div></section>
    </div>`;
  }

  /* ---------------- CAREER ---------------- */
  function careerList() {
    const items = [
      ...D.experience.map(e => ({ kind: 'exp', title: e.role, org: e.org, start: e.start, end: e.end, loc: e.location, desc: e.summary, more: e.highlights, tags: e.tags })),
      ...D.education.map(e => ({ kind: 'edu', title: e.degree, org: e.school, start: e.start, end: e.end, loc: e.location, desc: e.detail, more: e.highlights, tags: e.tags }))
    ].filter(i => state.career === 'All' || (state.career === 'Experience') === (i.kind === 'exp'))
     .sort((a, b) => sortKey(b.start).localeCompare(sortKey(a.start)));
    return `<ol class="timeline">${items.map(i => `
      <li class="tl ${i.kind}">
        <article class="tcard">
          <div class="ttop">
            <span class="tile ${i.kind === 'exp' ? 't-purple' : 't-blue'}">${icon(i.kind === 'exp' ? 'briefcase' : 'grad')}</span>
            <div class="ttitle"><h3>${esc(i.title)}</h3><p class="org">${esc(i.org)}</p></div>
            <div class="twhen"><span>${icon('calendar')}${esc(i.start)} – ${esc(i.end)}</span><span>${icon('pin')}${esc(i.loc)}</span></div>
          </div>
          ${i.desc ? `<p class="tdesc">${esc(i.desc)}</p>` : ''}
          ${i.more?.length ? `<details class="more"><summary>${icon('chevron')}Show ${i.more.length} key contributions</summary><ul>${i.more.map(m => `<li>${esc(m)}</li>`).join('')}</ul></details>` : ''}
          ${tagList(i.tags)}
        </article>
      </li>`).join('')}</ol>`;
  }
  const career = () => `<div class="view"><div class="wrap">
      ${pageHead('Career', 'Professional Journey', 'From AI and data science in Chennai to analytics and machine learning in Erlangen.')}
      ${tabs('career', [['All', 'All'], ['Experience', 'Experience'], ['Education', 'Education']])}
      <div class="legend"><span><i style="background:#8b5cf6"></i>Experience</span><span><i style="background:#3b82f6"></i>Education</span></div>
      <div data-list="career">${careerList()}</div>
      <div style="height:64px"></div>
    </div></div>`;

  /* ---------------- SKILLS ---------------- */
  function skills() {
    const total = D.skills.reduce((n, s) => n + s.items.length, 0);
    const first = Math.min(...D.experience.map(e => Number(sortKey(e.start).slice(0, 4))));
    const years = new Date().getFullYear() - first;
    const langs = D.languages.map(l => {
      const lvl = String(l.level).match(/[ABC][12]/)?.[0] || 'B1';
      return `<div><div class="lang"><b>${esc(l.name)}</b><span class="badge b-blue">${esc(l.level)}</span></div><div class="bar"><i style="width:${CEFR[lvl]}%"></i></div></div>`;
    }).join('');
    return `<div class="view"><div class="wrap">
      ${pageHead('Skills', 'Technical Toolkit', 'The tools I use for analytics, machine learning and generative AI, grouped by area.')}
      <div class="stats">
        <div><b class="c-blue">${total}</b><span>Total skills</span></div>
        <div><b class="c-purple">${D.skills.length}</b><span>Categories</span></div>
        <div><b class="c-green">${years}+</b><span>Years in data & AI</span></div>
      </div>
      <div class="skillgrid">
        ${D.skills.map(s => { const [ic, col] = SKILL[s.group] || ['code', 'blue']; return `
          <article class="scard">
            <div class="scard-head"><span class="tile t-${col}">${icon(ic)}</span><div><h3>${esc(s.group)}</h3><p>${s.items.length} skills</p></div></div>
            ${tagList(s.items)}
          </article>`; }).join('')}
        <article class="scard">
          <div class="scard-head"><span class="tile t-green">${icon('globe')}</span><div><h3>Languages</h3><p>CEFR levels</p></div></div>
          <div class="langrow">${langs}</div>
        </article>
      </div>
      <div style="height:72px"></div>
    </div></div>`;
  }

  /* ---------------- ACHIEVEMENTS ---------------- */
  function achList() {
    const rank = t => ({ Award: 0, Leadership: 1, Certification: 2 }[t] ?? 3);
    const list = D.achievements.filter(a => state.achievements === 'All' || a.type === state.achievements)
      .sort((a, b) => rank(a.type) - rank(b.type) || String(b.date || '0').localeCompare(String(a.date || '0')));
    return `<div class="agrid">${list.map(a => { const [ic, col, cls] = ACH[a.type] || ACH.Award; return `
      <article class="acard ${cls}">
        <span class="tile t-${col}">${icon(ic)}</span>
        <div>
          <h3>${esc(a.title)}</h3>
          <div class="ameta"><span>${icon('building')}${esc(a.org)}</span>${a.date ? `<span>${icon('calendar')}${esc(fmtDate(a.date))}</span>` : ''}<span class="badge b-${col}">${esc(a.type)}</span></div>
          ${a.detail ? `<p class="adesc">${esc(a.detail)}</p>` : ''}
          ${a.project ? `<a class="alink" href="#project-${esc(a.project)}">See the project ${icon('arrow')}</a>` : ''}
        </div>
      </article>`; }).join('')}</div>`;
  }
  function achievements() {
    const types = [...new Set(D.achievements.map(a => a.type))];
    const opts = [['All', `All (${D.achievements.length})`], ...types.map(t => [t, `${(ACH[t] || [])[3] || t} (${D.achievements.filter(a => a.type === t).length})`])];
    return `<div class="view"><div class="wrap">
      ${pageHead('Achievements', 'Awards, Certifications & Recognition', 'Competition results, certificates and leadership roles.')}
      ${tabs('achievements', opts)}
      <div data-list="achievements">${achList()}</div>
      <div style="height:72px"></div>
    </div></div>`;
  }

  /* ---------------- PUBLICATIONS ---------------- */
  function publications() {
    const list = (D.publications || []).slice().sort((a, b) => String(b.date).localeCompare(String(a.date)));
    return `<div class="view"><div class="wrap">
      ${pageHead('Publications', 'Research & Publications', 'My thesis and research writing.')}
      ${list.length ? `<div class="pubs">${list.map(x => `
        <article class="pub">
          <span class="tile t-green">${icon('file')}</span>
          <div class="pub-body">
            <div class="fmeta"><span class="badge b-green">${esc(x.type)}</span><span>${icon('calendar')} ${esc(fmtDate(x.date))}</span></div>
            <h3>${esc(x.title)}</h3>
            <p class="pub-venue">${icon('building')} ${esc(x.venue)}</p>
            ${x.supervisor || x.pages ? `<p class="pub-extra">${[x.supervisor ? `Supervisor: ${esc(x.supervisor)}` : '', x.pages ? `${esc(x.pages)} pages` : ''].filter(Boolean).join(' · ')}</p>` : ''}
            ${x.summary ? `<p class="pub-sum">${esc(x.summary)}</p>` : ''}
            ${tagList(x.keywords)}
            <div class="pactions">
              ${x.project ? `<a class="btn btn-line btn-sm" href="#project-${esc(x.project)}">Read the project ${icon('arrow')}</a>` : ''}
              ${x.link ? `<a class="btn btn-line btn-sm" href="${esc(x.link)}" target="_blank" rel="noopener">${icon('external')} Full text</a>` : ''}
            </div>
          </div>
        </article>`).join('')}</div>` : '<p class="empty">Publications will appear here.</p>'}
      <div style="height:72px"></div>
    </div></div>`;
  }

  /* ---------------- PROJECTS ---------------- */
  const statusBadge = s => `<span class="badge ${/active|progress/i.test(s) ? 'b-green' : 'b-slate'}">${esc(s)}</span>`;
  function cover(p) {
    if (p.image) return `<div class="cover cover-img">
      <img src="${esc(p.image)}" alt="${esc(p.imageAlt || p.title)}" loading="lazy">
      ${p.metrics?.length ? `<div class="cover-m">${p.metrics.map(m => `<div class="cm"><b>${esc(m.value)}</b><span>${esc(m.label)}</span></div>`).join('')}</div>` : ''}
    </div>`;
    return `<div class="cover">
      <p class="cover-k">${esc((p.categories || []).join(' · '))}</p>
      <p class="cover-t">${esc(p.coverTitle || p.summary)}</p>
      ${p.metrics?.length ? `<div class="cover-m">${p.metrics.map(m => `<div class="cm"><b>${esc(m.value)}</b><span>${esc(m.label)}</span></div>`).join('')}</div>` : ''}
    </div>`;
  }
  function projList() {
    const list = D.projects
      .filter(p => state.projects === 'All' || (p.categories || []).includes(state.projects))
      .sort((a, b) => (b.featured - a.featured) || String(b.date).localeCompare(String(a.date)));
    if (!list.length) return '<p class="empty">No projects in this category yet.</p>';
    return `<div class="plist">${list.map(p => `
      <article class="pcard${p.featured ? ' featured' : ''}">
        <div class="ptop">
          <span class="tile t-grad">${icon(CAT[p.categories?.[0]] || 'folder')}</span>
          <div class="ptitle">
            <h3>${esc(p.title)}</h3>
            <p>${esc(p.summary)}</p>
            <div class="pmeta"><span>${icon('calendar')}${esc(p.period)}</span>${(p.categories || []).map(c => `<span>${icon(CAT[c] || 'folder')}${esc(c)}</span>`).join('')}${p.award ? `<span class="badge b-amber">${icon('trophy')}${esc(p.award)}</span>` : ''}</div>
          </div>
          ${statusBadge(p.status)}
        </div>
        ${cover(p)}
        ${tagList(p.tags)}
        <div class="pactions">
          <a class="btn btn-line btn-sm" href="#project-${esc(p.id)}">View Project ${icon('arrow')}</a>
          ${p.github ? `<a class="btn btn-line btn-sm" href="${esc(p.github)}" target="_blank" rel="noopener">${icon('github')} GitHub</a>` : ''}
        </div>
      </article>`).join('')}</div>`;
  }
  function projects() {
    const cats = [...new Set(D.projects.flatMap(p => p.categories || []))];
    const opts = [['All', `All Projects (${D.projects.length})`], ...cats.map(c => [c, `${c} (${D.projects.filter(p => p.categories?.includes(c)).length})`])];
    return `<div class="view"><div class="wrap">
      ${pageHead('Projects', 'Data & AI Projects', 'Analytics, machine learning and generative AI projects, each with how I measured whether it worked.')}
      ${tabs('projects', opts)}
      <div data-list="projects">${projList()}</div>
      <div style="height:72px"></div>
    </div></div>`;
  }
  function project(id) {
    const p = D.projects.find(x => x.id === id);
    if (!p) return projects();
    const block = (ic, title, body) => body ? `<section class="dblock"><h2><span class="tile t-blue" style="width:34px;height:34px;font-size:17px;border-radius:9px">${icon(ic)}</span>${esc(title)}</h2>${body}</section>` : '';
    const ul = arr => arr?.length ? `<ul>${arr.map(i => `<li>${esc(i)}</li>`).join('')}</ul>` : '';
    return `<div class="view"><div class="wrap">
      <div style="padding-top:36px"><a class="back" href="#projects">${icon('back')} All projects</a></div>
      <header class="page-head" style="padding-top:22px">
        <div class="ptop">
          <span class="tile t-grad">${icon(CAT[p.categories?.[0]] || 'folder')}</span>
          <div class="ptitle">
            <h1 style="font-size:clamp(28px,3.6vw,40px)">${esc(p.title)}</h1>
            <p class="sec-desc">${esc(p.summary)}</p>
          </div>
        </div>
        ${cover(p)}
      </header>
      <div class="detail">
        <div>
          ${block('target', 'The problem', p.problem ? `<p>${esc(p.problem)}</p>` : '')}
          ${block('list', 'What I built', ul(p.approach))}
          ${block('chart', 'Results', ul(p.results))}
          ${p.gallery?.length ? block('image', 'Figures', `<p class="g-note">Figures from the thesis report. Click a figure to enlarge it.</p><div class="gallery">${p.gallery.map((g, i) => `
            <figure class="gfig${g.wide ? ' wide' : ''}">
              <button type="button" class="gbtn" data-zoom="${i}" aria-label="Enlarge ${esc(g.fig)}"><img src="${esc(g.src)}" alt="${esc(g.caption)}" loading="lazy"></button>
              <figcaption><b>${esc(g.fig)}.</b> ${esc(g.caption)}</figcaption>
            </figure>`).join('')}</div>`) : ''}
        </div>
        <aside class="dside">
          <section class="dblock">
            <h2>At a glance</h2>
            <div class="kv">
              <div><span>Period</span><b>${esc(p.period)}</b></div>
              <div><span>Status</span><b>${esc(p.status)}</b></div>
              <div><span>Area</span><b>${esc((p.categories || []).join(', '))}</b></div>
              ${p.award ? `<div><span>Award</span><b>${esc(p.award)}</b></div>` : ''}
              ${(p.facts || []).map(f => `<div><span>${esc(f.k)}</span><b>${esc(f.v)}</b></div>`).join('')}
            </div>
          </section>
          <section class="dblock"><h2>Tech stack</h2>${tagList(p.tags)}</section>
          ${p.github ? `<a class="btn btn-grad" style="width:100%" href="${esc(p.github)}" target="_blank" rel="noopener">${icon('github')} View code on GitHub</a>` : ''}
        </aside>
      </div>
      <div style="height:56px"></div>
    </div></div>`;
  }

  /* ---------------- CONTACT ---------------- */
  function contact() {
    const p = D.profile;
    const host = u => String(u).replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
    const card = (href, ic, col, label, value) => `
      <${href ? `a href="${esc(href)}"${/^http/.test(href) ? ' target="_blank" rel="noopener"' : ''}` : 'div'} class="ccard">
        <span class="tile t-${col}">${icon(ic)}</span>
        <div><p>${esc(label)}</p><b>${esc(value)}</b></div>
      </${href ? 'a' : 'div'}>`;
    return `<div class="view"><div class="wrap">
      ${pageHead('Contact', "Let's work together", "I'm looking for a full-time role as a data analyst, data scientist, ML or AI engineer in Germany. Email is the quickest way to reach me.")}
      <div class="cgrid">
        ${card(`mailto:${p.email}`, 'mail', 'blue', 'Email', p.email)}
        ${card(p.linkedin, 'linkedin', 'blue', 'LinkedIn', host(p.linkedin))}
        ${card(p.github, 'github', 'purple', 'GitHub', host(p.github))}
        ${card('', 'pin', 'green', 'Location', `${p.location}, ${p.relocation.toLowerCase()}`)}
      </div>
      <div class="cta">
        <div><h2>Hiring for a data role?</h2><p>My CV has the full picture: experience, projects, education and skills.</p></div>
        <div class="hero-cta" style="margin-top:0">
          <a class="btn btn-grad" href="${esc(p.cv)}" download="Frederick_Theodore_CV.pdf">${icon('download')} Download CV</a>
          <a class="btn btn-glass" href="mailto:${esc(p.email)}">${icon('mail')} Email me</a>
        </div>
      </div>
      <div style="height:72px"></div>
    </div></div>`;
  }

  /* ---------------- router ---------------- */
  const VIEWS = { home, career, skills, achievements, publications, projects, contact };
  const TITLES = { home: '', career: 'Career', skills: 'Skills', achievements: 'Achievements', publications: 'Publications', projects: 'Projects', contact: 'Contact' };
  const LISTS = { career: careerList, projects: projList, achievements: achList };

  function route() {
    if (!D) return;
    let h;
    try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { h = ''; }
    if (h === 'app') { app.focus(); return; }
    let name = VIEWS[h] ? h : 'home', html, title;
    if (h.startsWith('project-')) {
      const id = h.slice(8), p = D.projects.find(x => x.id === id);
      name = 'projects'; html = project(id); title = p ? p.title : 'Projects';
    } else {
      html = VIEWS[name](); title = TITLES[name];
    }
    app.innerHTML = html;
    document.querySelectorAll('[data-route]').forEach(a => { if (a.dataset.route === name) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    document.title = title ? `${title} | ${D.profile.name}` : `${D.profile.name}, ${D.profile.role.toLowerCase()}`;
    setMenu(false);
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  /* figure lightbox */
  const box = document.createElement('dialog');
  box.className = 'lightbox';
  box.innerHTML = '<button type="button" class="close-lb" aria-label="Close">' + icon('close') + '</button><img alt=""><p></p>';
  document.body.appendChild(box);
  box.addEventListener('click', e => { if (e.target === box || e.target.closest('.close-lb')) box.close(); });
  document.addEventListener('click', e => {
    const z = e.target.closest('[data-zoom]');
    if (!z) return;
    const id = decodeURIComponent(location.hash.slice(1)).replace(/^project-/, '');
    const g = D.projects.find(x => x.id === id)?.gallery?.[+z.dataset.zoom];
    if (!g) return;
    box.querySelector('img').src = g.src;
    box.querySelector('img').alt = g.caption;
    box.querySelector('p').textContent = `${g.fig}. ${g.caption}`;
    box.showModal();
  });

  /* tabs, menu, theme */
  document.addEventListener('click', e => {
    const t = e.target.closest('[data-tab]');
    if (!t) return;
    const key = t.dataset.tab;
    state[key] = t.dataset.val;
    t.parentElement.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === t)));
    const box = app.querySelector(`[data-list="${key}"]`);
    if (box) box.innerHTML = LISTS[key]();
  });
  const menuBtn = document.getElementById('menu'), links = document.getElementById('links');
  function setMenu(open) {
    links.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    menuBtn.innerHTML = icon(open ? 'close' : 'menu');
  }
  menuBtn.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  const themeBtn = document.getElementById('theme');
  function paintTheme() {
    const dark = document.documentElement.dataset.mode === 'dark';
    themeBtn.innerHTML = icon(dark ? 'sun' : 'moon');
    themeBtn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
  }
  themeBtn.addEventListener('click', () => {
    const next = document.documentElement.dataset.mode === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.mode = next;
    try { localStorage.setItem('site-theme', next); } catch (e) {}
    paintTheme();
  });
  paintTheme(); setMenu(false);
  window.addEventListener('hashchange', route);
  document.getElementById('year').textContent = new Date().getFullYear();

  fetch('data/portfolio.json', { cache: 'no-cache' })
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => {
      D = d;
      document.getElementById('brand').textContent = d.profile.brand || d.profile.shortName;
      const u = document.getElementById('updated'); u.textContent = fmtDate(d.updated); u.dateTime = d.updated;
      document.getElementById('foot-loc').innerHTML = `${icon('pin')}<span>${esc(d.profile.location)}</span>`;
      document.getElementById('foot-bio').textContent = d.profile.footerBio || d.profile.summary;
      document.getElementById('foot-social').innerHTML = [
        [d.profile.github, 'github', 'GitHub'], [d.profile.linkedin, 'linkedin', 'LinkedIn'], [`mailto:${d.profile.email}`, 'mail', 'Email']
      ].map(([h, ic, l]) => `<a href="${esc(h)}" aria-label="${l}"${/^http/.test(h) ? ' target="_blank" rel="noopener"' : ''}>${icon(ic)}</a>`).join('');
      route();
    })
    .catch(() => { app.innerHTML = '<div class="wrap"><p class="empty" style="margin:60px 0">The page could not load its content. Please refresh.</p></div>'; });
}
