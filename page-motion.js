(() => {
  const curtain = document.getElementById('page-curtain');
  if (!curtain) return;

  const label = curtain.querySelector('.curtain-label');
  const motionToggle = document.getElementById('motion-toggle');
  const soundToggle = document.getElementById('nav-sound-toggle');
  const AudioContextClass = window.AudioContext || window.webkitAudioContext;
  const soundKey = 'farnform-navigation-sound';
  const toneLength = .105;
  let audioContext;
  let soundEnabled = true;
  try { soundEnabled = localStorage.getItem(soundKey) !== 'off'; }
  catch { /* Sound can still be toggled for this page. */ }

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
    return typeof curtain.animate === 'function' && !reducedMotion.matches &&
      motionToggle?.getAttribute('aria-pressed') !== 'true';
  }

  function resetCurtain() {
    for (const animation of curtain.getAnimations?.() || []) animation.cancel();
    curtain.hidden = true;
  }

  function syncSoundButton() {
    const english = document.documentElement.lang === 'en';
    soundToggle.setAttribute('aria-pressed', String(soundEnabled));
    soundToggle.setAttribute('aria-label', english ? 'Navigation sound' : 'เสียงนำทาง');
    soundToggle.title = english
      ? (soundEnabled ? 'Mute navigation sound' : 'Enable navigation sound')
      : (soundEnabled ? 'ปิดเสียงนำทาง' : 'เปิดเสียงนำทาง');
  }

  if (soundToggle && AudioContextClass) {
    soundToggle.hidden = false;
    syncSoundButton();
    soundToggle.addEventListener('click', () => {
      soundEnabled = !soundEnabled;
      try { localStorage.setItem(soundKey, soundEnabled ? 'on' : 'off'); }
      catch { /* The current page still keeps the setting. */ }
      syncSoundButton();
    });
    new MutationObserver(syncSoundButton)
      .observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  }

  function playNavigationTone() {
    if (!soundEnabled || !AudioContextClass) return false;
    try {
      audioContext ||= new AudioContextClass({ latencyHint: 'interactive' });
      if (audioContext.state !== 'running') audioContext.resume().catch(() => {});
      const start = audioContext.currentTime;
      const tone = audioContext.createOscillator();
      const volume = audioContext.createGain();
      tone.type = 'sine';
      tone.frequency.setValueAtTime(530, start);
      tone.frequency.exponentialRampToValueAtTime(355, start + toneLength);
      volume.gain.setValueAtTime(.0001, start);
      volume.gain.exponentialRampToValueAtTime(.04, start + .011);
      volume.gain.exponentialRampToValueAtTime(.0001, start + toneLength);
      tone.connect(volume);
      volume.connect(audioContext.destination);
      tone.onended = () => {
        tone.disconnect();
        volume.disconnect();
      };
      tone.start(start);
      tone.stop(start + toneLength);
      return true;
    } catch {
      return false;
    }
  }

  function setupPortraitMotion() {
    const portrait = document.querySelector('[data-hero-portrait]');
    if (!portrait) return;
    const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
    let frame = 0;

    function resetDepth() {
      cancelAnimationFrame(frame);
      for (const property of ['--portrait-x', '--portrait-y', '--portrait-pitch', '--portrait-yaw']) {
        portrait.style.removeProperty(property);
      }
    }

    portrait.addEventListener('pointermove', event => {
      if (!finePointer.matches || !canAnimate() || event.pointerType === 'touch') return;
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const bounds = portrait.getBoundingClientRect();
        if (!bounds.width || !bounds.height) return;
        const x = (event.clientX - bounds.left) / bounds.width - .5;
        const y = (event.clientY - bounds.top) / bounds.height - .5;
        portrait.style.setProperty('--portrait-x', (x * 22) + 'px');
        portrait.style.setProperty('--portrait-y', (y * 16) + 'px');
        portrait.style.setProperty('--portrait-pitch', (-y * 3.4) + 'deg');
        portrait.style.setProperty('--portrait-yaw', (x * 4.4) + 'deg');
      });
    }, { passive: true });
    portrait.addEventListener('pointerleave', resetDepth);
    motionToggle?.addEventListener('click', resetDepth);
  }

  setupPortraitMotion();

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
    if (event.defaultPrevented || event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const link = event.target.closest('a[href]');
    if (!link || link.download || (link.target && link.target !== '_self')) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || url.pathname === location.pathname) return;
    if (!(url.pathname in routeLabels) && !/^\/(work|videos)\/[a-z0-9-]+\/$/.test(url.pathname)) return;

    if (navigationInProgress) {
      event.preventDefault();
      return;
    }

    const animate = canAnimate() && !url.hash;
    const hasTone = playNavigationTone();
    if (!animate && !hasTone) return;
    event.preventDefault();
    navigationInProgress = true;

    if (!animate) {
      // Give the quiet feedback enough time to finish before a direct page load.
      setTimeout(() => location.assign(url.href), Math.round(toneLength * 1000) + 15);
      return;
    }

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
