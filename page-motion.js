(() => {
  const curtain = document.getElementById('page-curtain');
  if (!curtain || !('animate' in curtain)) return;

  const label = curtain.querySelector('.curtain-label');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const transitionKey = 'natthawut-page-arrival';
  const visitKey = 'natthawut-hello';
  const routeLabels = {
    '/': ['หน้าหลัก', 'Home'],
    '/work/': ['ผลงานออกแบบ', 'Design work'],
    '/videos/': ['วิดีโอ', 'Video'],
    '/about/': ['เกี่ยวกับผม', 'About'],
    '/services/': ['บริการ', 'Services'],
    '/contact/': ['ติดต่อ', 'Contact'],
  };

  function read(key) {
    try { return sessionStorage.getItem(key); }
    catch { return null; }
  }

  function write(key, value) {
    try { sessionStorage.setItem(key, value); }
    catch { /* A direct visit still works without session storage. */ }
  }

  function canAnimate() {
    return !reducedMotion.matches && document.getElementById('motion-toggle')?.getAttribute('aria-pressed') !== 'true';
  }

  function resetCurtain() {
    curtain.getAnimations().forEach(animation => animation.cancel());
    curtain.hidden = true;
  }

  function display(text) {
    label.textContent = text;
    curtain.hidden = false;
  }

  async function uncover(text, greeting) {
    if (!canAnimate() || curtain.hidden === false) return;
    display(text);
    await Promise.race([document.fonts?.ready, new Promise(resolve => setTimeout(resolve, 450))]);
    if (!canAnimate() || curtain.hidden) { resetCurtain(); return; }
    const frames = greeting
      ? [{transform:'translateY(0)', offset:0}, {transform:'translateY(0)', offset:.28}, {transform:'translateY(-121%)', offset:1}]
      : [{transform:'translateY(0)'}, {transform:'translateY(-121%)'}];
    try {
      await curtain.animate(frames, {
        duration: greeting ? 850 : 520,
        easing: 'cubic-bezier(.66,0,.24,1)',
        fill: 'forwards',
      }).finished;
    } catch { /* The visitor returned via browser history. */ }
    resetCurtain();
  }

  const arrival = read(transitionKey);
  write(transitionKey, '');
  const language = () => Number(document.documentElement.lang === 'en');
  let navigationInProgress = false;

  addEventListener('pageshow', event => {
    if (!event.persisted) return;
    navigationInProgress = false;
    resetCurtain();
  });

  document.addEventListener('click', async event => {
    if (event.defaultPrevented || event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || !canAnimate()) return;
    const link = event.target.closest('a[href]');
    if (!link || link.download || (link.target && link.target !== '_self')) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || url.pathname === location.pathname || url.hash) return;
    if (!(url.pathname in routeLabels) && !/^\/(work|videos)\/[a-z0-9-]+\/$/.test(url.pathname)) return;

    event.preventDefault();
    if (navigationInProgress) return;
    navigationInProgress = true;
    resetCurtain();
    const destination = routeLabels[url.pathname]?.[language()] ||
      link.querySelector('h3, strong')?.textContent || (language() ? 'Project' : 'ผลงาน');
    display(destination);
    try {
      await curtain.animate(
        [{transform:'translateY(121%)'}, {transform:'translateY(0)'}],
        {duration:340, easing:'cubic-bezier(.65,0,.25,1)', fill:'forwards'}
      ).finished;
    } catch { /* Follow the original link even if the animation is interrupted. */ }
    write(transitionKey, JSON.stringify({path:url.pathname, label:destination, at:Date.now()}));
    location.assign(url.href);
  });

  // Wait for the document's saved motion and language settings to apply.
  document.addEventListener('DOMContentLoaded', () => {
    document.documentElement.classList.remove('motion-arrival');
    if (arrival) {
      try {
        const pending = JSON.parse(arrival);
        if (location.pathname === pending.path && Date.now() - pending.at < 15000) {
          uncover(pending.label, false);
          return;
        }
      } catch { /* A stale entry should not affect the page. */ }
    }
    if (location.pathname === '/' && !read(visitKey) && canAnimate()) {
      write(visitKey, '1');
      uncover(language() ? 'Hello.' : 'สวัสดีครับ', true);
    }
  }, {once:true});
})();
