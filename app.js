import { projects } from '/projects.js?v=brochures-20261204';
import { dictionary } from '/i18n.js';
import { clientCopy } from '/client-copy.js?v=11';

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const readPref = key => { try { return localStorage.getItem(key); } catch { return null; } };
const savePref = (key,value) => { try { localStorage.setItem(key,value); } catch { /* Optional preference storage. */ } };
const ease = 'cubic-bezier(.22,1,.36,1)';
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let language = readPref('natthawut-language') === 'en' ? 'en' : 'th';
let motionOff = readPref('natthawut-motion') === 'off' || reducedMotion.matches;
let filter = new URL(location.href).searchParams.get('type') || 'all';
if (!$$('[data-filter]').some(button => button.dataset.filter === filter)) filter = 'all';
let toastTimer;
const t = key => clientCopy[key]?.[language] || dictionary[language][key] || key;

function setText(element,text){element.replaceChildren(...text.split('\n').flatMap((line,index)=>index?[document.createElement('br'),document.createTextNode(line)]:[document.createTextNode(line)]));}
function translate(){
  document.documentElement.lang=language;
  $$('[data-i18n]').forEach(el=>setText(el,t(el.dataset.i18n)));
  $$('[data-lang]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.lang===language)));
  for(const project of projects){
    $$(`[data-project-subtitle="${project.id}"]`).forEach(el=>setText(el,project.subtitle[language]));
    $$(`[data-project-description="${project.id}"]`).forEach(el=>setText(el,project.description[language]));
    $$(`[data-project-focus="${project.id}"]`).forEach(el=>setText(el,project.focus[language]));
  }
  updateMotion();updateFilterState();
  $('#menu-toggle')?.setAttribute('aria-label',t($('#header').classList.contains('nav-open')?'closeMenu':'openMenu'));
  $('#filters')?.setAttribute('aria-label',language==='th'?'เลือกประเภทผลงาน':'Project categories');
}
const grid = $('#work-grid');
const search = $('#work-search');
const projectsById = new Map(projects.map(project => [project.id, project]));
const searchIndex = new Map(projects.map(project => [project.id,
  [project.title, project.subtitle.th, project.subtitle.en].join(' ').toLowerCase()]));
if (search) search.closest('label').hidden = false;

function updateFilterState() {
  if (!grid) return;
  const cards = [...grid.children];
  const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let matches = 0;
  for (const card of cards) {
    const categoryMatches = filter === 'all' || card.dataset.categories.split(' ').includes(filter);
    const title = searchIndex.get(card.dataset.project);
    card.hidden = !categoryMatches || !terms.every(term => title.includes(term));
    if (!card.hidden) matches++;
  }
  for (const button of $$('[data-filter]')) {
    button.setAttribute('aria-pressed', String(button.dataset.filter === filter));
  }
  $('#filter-status').textContent = `${t('showing')} ${matches} ${t('of')} ${cards.length}`;
}
search?.addEventListener('input', updateFilterState);
function withTransition(change) {
  if (motionOff || !grid || !grid.animate) {
    change();
    return;
  }
  const previouslyVisible = new Set([...grid.children].filter(card => !card.hidden));
  change();
  for (const card of grid.children) {
    if (!card.hidden && !previouslyVisible.has(card)) {
      card.animate([{opacity:.65}, {opacity:1}], {duration:260, easing:ease});
    }
  }
}
$('#filters')?.addEventListener('click',event=>{
  const button=event.target.closest('[data-filter]');if(!button||button.dataset.filter===filter)return;
  filter=button.dataset.filter;const url=new URL(location.href);if(filter==='all')url.searchParams.delete('type');else url.searchParams.set('type',filter);history.replaceState(null,'',url);withTransition(updateFilterState);
});
function updateMotion(){
  document.documentElement.classList.toggle('motion-off',motionOff);$('#motion-toggle')?.setAttribute('aria-pressed',String(motionOff));$('#motion-toggle')?.setAttribute('aria-label',t(motionOff?'playMotion':'pauseMotion'));
  if(motionOff){document.getAnimations?.().forEach(animation=>{try{animation.finish();}catch{animation.cancel();}});$('.portrait-frame')?.style.removeProperty('--portrait-shift');}
}
$('#motion-toggle')?.addEventListener('click',()=>{motionOff=!motionOff;savePref('natthawut-motion',motionOff?'off':'on');updateMotion();});
const onReducedMotion=event=>{if(event.matches){motionOff=true;updateMotion();}};
if(reducedMotion.addEventListener)reducedMotion.addEventListener('change',onReducedMotion);else reducedMotion.addListener?.(onReducedMotion);
$$('[data-lang]').forEach(button=>button.addEventListener('click',()=>{if(language===button.dataset.lang)return;language=button.dataset.lang;savePref('natthawut-language',language);translate();}));
const header = $('#header');
const menuToggle = $('#menu-toggle');
const mainNavigation = $('#main-nav');
const compactNavigation = matchMedia('(max-width: 980px), (max-width: 1440px) and (pointer: coarse)');

function setMenu(open) {
  const compact = compactNavigation.matches;
  const expanded = compact && open;
  header.classList.toggle('nav-open', expanded);
  mainNavigation.inert = compact && !expanded;
  menuToggle.setAttribute('aria-expanded', String(expanded));
  menuToggle.setAttribute('aria-label', t(expanded ? 'closeMenu' : 'openMenu'));
}

menuToggle.addEventListener('click', event => {
  const opening = !header.classList.contains('nav-open');
  setMenu(opening);
  if (opening && compactNavigation.matches && event.detail === 0) {
    mainNavigation.querySelector('a')?.focus({ preventScroll: true });
  }
});

function closeMenuFromOutside(event) {
  if (!header.contains(event.target) && header.classList.contains('nav-open')) setMenu(false);
}
document.addEventListener('click', closeMenuFromOutside);
document.addEventListener('focusin', closeMenuFromOutside);

document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && header.classList.contains('nav-open')) {
    setMenu(false);
    menuToggle.focus();
  }
});

function resetMenu() { setMenu(false); }
if (compactNavigation.addEventListener) compactNavigation.addEventListener('change', resetMenu);
else compactNavigation.addListener?.(resetMenu);
addEventListener('pageshow', resetMenu);
mainNavigation.querySelectorAll('a').forEach(link => link.addEventListener('click', resetMenu));
resetMenu();
function toast(message){clearTimeout(toastTimer);$('#toast').textContent=message;$('#toast').classList.add('visible');toastTimer=setTimeout(()=>$('#toast').classList.remove('visible'),4200);}
$('#copy-line')?.addEventListener('click',async()=>{
  try{if(navigator.clipboard?.writeText)await navigator.clipboard.writeText('farnfia1122');else{const input=document.createElement('textarea');input.value='farnfia1122';input.style.position='fixed';input.style.opacity='0';document.body.append(input);input.select();const success=document.execCommand('copy');input.remove();if(!success)throw new Error('Copy unavailable');}toast(t('copied'));}catch{toast(t('copyFailed'));}
});
if('IntersectionObserver' in window){
  const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;observer.unobserve(entry.target);if(!motionOff&&entry.target.animate)entry.target.animate([{opacity:.72,transform:'translateY(16px)'},{opacity:1,transform:'translateY(0)'}],{duration:780,easing:ease});}},{threshold:.08,rootMargin:'0px 0px 25px 0px'});
  $$('.reveal').forEach(el=>observer.observe(el));
}
const footer = $('#site-footer');
let ticking = false;
function updateScroll() {
  $('#header').classList.toggle('header-scrolled', scrollY > 12);
  const bounds = footer.getBoundingClientRect();
  const revealDistance = Math.min(bounds.height, innerHeight * .7);
  const progress = Math.max(0, Math.min(1, (innerHeight - bounds.top) / revealDistance));
  footer.style.setProperty('--footer-progress', motionOff ? 1 : progress);
  ticking = false;
}
function scheduleScrollUpdate() {
  if (!ticking) {
    ticking = true;
    requestAnimationFrame(updateScroll);
  }
}
addEventListener('scroll', scheduleScrollUpdate, {passive:true});
addEventListener('resize', scheduleScrollUpdate);
$('#motion-toggle').addEventListener('click', scheduleScrollUpdate);
const prefetched=new Set();
document.addEventListener('pointerover',event=>{
  const link=event.target.closest('a[href]');if(!link)return;const url=new URL(link.href,location.href);
  if(url.origin!==location.origin||url.hash||/\.(webp|jpg|png|svg)$/.test(url.pathname)||prefetched.has(url.href))return;
  prefetched.add(url.href);const hint=document.createElement('link');hint.rel='prefetch';hint.href=url.href;hint.as='document';document.head.append(hint);
  const card=link.closest('[data-project]');const project=card&&projectsById.get(card.dataset.project);if(project){const image=new Image();image.src=`/assets/${project.image}.webp`;}
},{passive:true});
translate();updateScroll();
const oldProject=new URL(location.href).searchParams.get('project');const legacyProject = oldProject && projects.find(project => project.id === oldProject);
if (legacyProject) location.replace(`/${legacyProject.video ? 'videos' : 'work'}/${legacyProject.id}/`);
else if (location.pathname === '/work/' && new URL(location.href).searchParams.get('type') === 'motion') location.replace('/videos/');


// Mobile browsers can defer images past the visible area in a multi-column gallery.
if (location.pathname === '/work/') {
  const mobileGallery = matchMedia('(max-width: 980px), (pointer: coarse)');
  const pendingCovers = new Set(document.querySelectorAll('.project-grid .work-image img[loading="lazy"]'));
  let coverFrame = 0;

  function loadNearbyCovers() {
    coverFrame = 0;
    if (!mobileGallery.matches) return;
    const preloadDistance = 300;
    const nearby = [];
    for (const image of pendingCovers) {
      if (image.complete && image.naturalWidth > 0) {
        pendingCovers.delete(image);
        continue;
      }
      const bounds = image.getBoundingClientRect();
      if (bounds.height > 0 && bounds.bottom >= -preloadDistance && bounds.top <= innerHeight + preloadDistance) {
        nearby.push(image);
      }
    }
    for (const image of nearby) {
      image.loading = 'eager';
      pendingCovers.delete(image);
    }
  }

  function scheduleCoverLoad() {
    if (!coverFrame && pendingCovers.size && mobileGallery.matches) {
      coverFrame = requestAnimationFrame(loadNearbyCovers);
    }
  }

  addEventListener('scroll', scheduleCoverLoad, { passive: true });
  addEventListener('resize', scheduleCoverLoad);
  addEventListener('pageshow', scheduleCoverLoad);
  scheduleCoverLoad();
}
