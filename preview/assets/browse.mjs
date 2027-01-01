import {
  HOME_GRID, INITIAL, STEP, card, detailPath, homeOrder, homePicks, ico,
  labels, mediaPath, queryItems, root, translate,
} from './shared.mjs';
import { bindFilters, directorySearch, filterPath, readTopics, removable, validTopics } from './topics.mjs';

// A fresh visit gets eight different cards. A back navigation restores the
// exact history entry, even after another visit in the same tab.
function firstGrid(lang, restore, reload) {
  const block = document.getElementById('home-pool');
  if (!block) return [];
  const key = 'ausmalwiese.home.picks.v1';
  /** @type {Array<{ id: string, title: string, thumb: string, age: string, level: string, n: number }>} */
  const pool = JSON.parse(block.textContent);
  let previous = [];
  try {
    const saved = JSON.parse(sessionStorage.getItem(key) || '[]');
    if (Array.isArray(saved)) previous = saved.slice(0, HOME_GRID);
  } catch {
    // Random picks still work when storage is disabled.
  }
  const from = document.referrer && new URL(document.referrer);
  const switched =
    !reload && !!from && from.origin === location.origin && from.pathname === root(lang === 'en' ? 'de' : 'en');
  const current = restore && Array.isArray(history.state?.picks) ? history.state.picks : previous;
  const picks = homePicks(pool, current, restore || switched);
  const ids = picks.map((item) => item.id);
  try {
    sessionStorage.setItem(key, JSON.stringify(ids));
  } catch {
    // History remains enough for the Back button.
  }
  return picks;
}

/** @param {{ lang: 'de'|'en', index: Function, refresh: Function, alertError: Function, updateLanguage: Function }} deps */
export function browse({ lang, index, refresh, alertError, updateLanguage }) {
  const panel = document.getElementById('gallery');
  const groups = readTopics();
  if (!panel) {
    directorySearch(groups);
    bindFilters({
      lang, groups, index,
      current: () => ({ topics: [], age: '', level: '', q: '' }),
      apply: (values) => location.assign(filterPath(lang, groups, values)),
    });
    return;
  }
  const search = document.querySelector('.search');
  const input = search.querySelector('input');
  const erase = search.querySelector('.erase');
  const updateErase = () => {
    erase.toggleAttribute('hidden', !input.value);
  };
  const top = document.querySelector('.home') ? document.body : search;
  const options = /** @type {HTMLFormElement|null} */ (document.getElementById('options'));
  const heading = document.getElementById('results');
  const original = heading.querySelector('span').textContent;
  const t = translate(lang),
    text = labels(lang);
  const { group } = panel.dataset;
  const button = /** @type {HTMLButtonElement} */ (panel.querySelector('.filterBtn'));
  const grid = panel.querySelector('.cards');
  const tokens = panel.querySelector('.tokens');
  const more = /** @type {HTMLAnchorElement} */ (panel.querySelector('[data-more]'));
  const total = panel.querySelector('.load').querySelector('small');
  const nothing = panel.querySelector('.nothing');
  const features = document.getElementById('features');
  const latest = document.getElementById('latest');
  const choice = document.querySelector('.home > [data-analytics-consent]');
  const recentIds = Array.from(
    latest?.querySelectorAll('[data-save]') ?? [],
    (el) => el.getAttribute('data-save'),
  );
  const details = latest?.querySelector('button[aria-controls="latest-cards"]');
  const first = Number(panel.dataset.page) === 1;
  let revision = 0;
  let state = readState();
  const filtered = () => !!(state.q || state.age || state.level || (!group && state.topics.length));
  const reload = /** @type {PerformanceNavigationTiming} */ (performance.getEntriesByType('navigation')[0])?.type === 'reload';
  const fresh = reload && !filtered() && state.show === INITIAL;
  const picks = latest ? firstGrid(lang, !fresh && !!history.state?.picks, reload) : [];
  const pickIds = picks.map((item) => item.id);
  if (details) {
    const saved = fresh ? {} : history.state;
    const expanded = !!saved?.latestOpen;
    history.replaceState({ ...saved, picks: pickIds }, '');
    details.setAttribute('aria-expanded', String(expanded));
    details.removeAttribute('hidden');
    details.addEventListener('click', () => {
      const latestOpen = details.getAttribute('aria-expanded') !== 'true';
      details.setAttribute('aria-expanded', String(latestOpen));
      history.replaceState({ ...history.state, latestOpen }, '');
    });
  }

  function readState() {
    const params = new URLSearchParams(location.search);
    const allowed = (name) => {
      const field = options.querySelector('select[name="' + name + '"]');
      const value = params.get(name);
      return field instanceof HTMLSelectElement && [...field.options].some((option) => option.value === value) ? value : '';
    };
    const n = Number(params.get('show'));
    return {
      topics: validTopics(groups, group ? [group] : params.getAll('topic')),
      q: (params.get('q') || '').trim().slice(0, 80),
      age: allowed('age'),
      level: allowed('level'),
      show: Number.isInteger(n) && n > INITIAL ? Math.min(n, 20000) : INITIAL,
    };
  }

  function store() {
    const url = new URL(filterPath(lang, groups, state), location.origin);
    if (state.show > INITIAL) url.searchParams.set('show', String(state.show));
    history.replaceState(latest ? {
      picks: pickIds,
      latestOpen: details?.getAttribute('aria-expanded') === 'true',
    } : null, '', url);
    updateLanguage();
  }

  function showTokens() {
    const remove = t('Entfernen', 'Remove');
    const active = state.topics.map((id) => removable(groups.get(id).label, remove, 'topic:' + id));
    if (state.age) active.push(removable(text.age(state.age), remove, 'age'));
    if (state.level) active.push(removable(text.level(state.level), remove, 'level'));
    const filters = active.length;
    if (filters > 3) {
      const expand = document.createElement('button');
      expand.type = 'button';
      expand.className = 'chip';
      expand.textContent = '+' + (filters - 3);
      expand.setAttribute('aria-label', t('Alle Filter anzeigen', 'Show all filters') + ' · ' + filters);
      expand.addEventListener('click', () => {
        button.focus({ preventScroll: true });
        button.click();
      });
      active.splice(3, filters - 3, expand);
    }
    const filtered = filters > 0 || !!state.q;
    panel.toggleAttribute('data-filtered', filtered);
    if (filters > 1 || (filters && state.q)) {
      const clear = document.createElement('button');
      clear.type = 'button';
      clear.className = 'plain';
      clear.dataset.clear = 'all';
      clear.textContent = t('Alle löschen', 'Clear all');
      active.push(clear);
    }
    tokens.replaceChildren(...active);
    tokens.toggleAttribute('hidden', !active.length);
    button.classList.toggle('chosen', filters > 0);
    button.querySelector('.filterCount').textContent = filters ? String(filters) : '';
    if (features) features.hidden = filtered;
    if (latest) {
      latest.hidden = filtered;
      // When the strip is hidden, keep the first matches close to search.
      const anchor = filtered ? panel : latest;
      if (choice && choice.previousElementSibling !== anchor) anchor.after(choice);
    }
    return filtered;
  }

  function showPicks() {
    if (!picks.length) return;
    // Reuse the pre-rendered links. Text from the embedded pool must never
    // be parsed as HTML, and a thumbnail must belong to its own activity.
    for (const [i, item] of picks.entries()) {
      const tile = grid.children[i];
      const picture = tile.querySelector('.picture');
      const img = new Image(420, 594);
      img.loading = 'lazy';
      img.decoding = 'async';
      img.alt = t('Malvorlage', 'Coloring sheet') + ' – ' + item.title;
      img.setAttribute('aria-hidden', 'true');
      img.src = mediaPath(item.thumb, 'thumb', item.id);
      picture.replaceChildren(img);
      if (item.n > 1) {
        const badge = document.createElement('span');
        badge.className = 'badge';
        badge.innerHTML = ico('page', 15);
        badge.append(text.count(item.n));
        picture.prepend(badge);
      }
      tile.querySelector('.cardLink').setAttribute('href', detailPath(lang, item.id));
      tile.querySelector('h3').textContent = item.title;
      const info = tile.querySelector('.cardinfo');
      info.firstElementChild.textContent = text.age(item.age);
      info.lastElementChild.textContent = text.level(item.level);
      const save = tile.querySelector('[data-save]');
      save.setAttribute('data-save', item.id);
      save.setAttribute('data-title', item.title);
      save.setAttribute('data-count', String(item.n));
    }
    refresh();
  }

  async function render(mode) {
    const iteration = ++revision;
    const restore = mode === 'restore';
    const oldCount = mode === 'more' ? grid.children.length : 0;
    panel.setAttribute('aria-busy', 'true');
    try {
      const items = await index();
      if (iteration !== revision) return;
      const { latest: recent, ordered } = homeOrder(queryItems(items, state), recentIds);
      if (!restore) store();
      const active = showTokens();
      // Keep ?show=36 links working: four previews plus a grid of 32.
      // The gallery counter only counts its own cards, independent of Details.
      const home = !!latest && !active;
      const matches = home ? homeOrder(ordered.slice(recent.length), pickIds).ordered : ordered;
      const limit = home ? state.show - (INITIAL - HOME_GRID) : state.show;
      const next = matches
        .slice(oldCount, limit)
        .map((x, i) => card(lang, x, i + oldCount))
        .join('');
      if (oldCount) grid.insertAdjacentHTML('beforeend', next);
      else grid.innerHTML = next;
      if (mode !== 'typing') input.value = state.q;
      updateErase();
      const label = text.results(matches.length);
      heading.querySelector('span').textContent = active ? label : original;
      panel.querySelector('#match-count').textContent = label;
      nothing.toggleAttribute('hidden', !!matches.length);
      const narrowed = !!(state.age || state.level || state.topics.length);
      nothing.querySelector('[data-action="clearFilters"]').toggleAttribute('hidden', !narrowed);
      nothing.querySelector('[data-hint]').textContent = narrowed
        ? t(
            'Versuche es ohne Filter oder mit einem anderen Suchwort.',
            'Try removing the filters or changing your search.',
          )
        : t('Versuche ein kurzes Wort wie „Katze“ oder „Dino“.', 'Try a short word like “cat” or “dino”.');
      const all = new URL(root(lang), location.origin);
      if (state.q) all.searchParams.set('q', state.q);
      const searchAll = nothing.querySelector('a');
      searchAll.hidden = !group;
      searchAll.href = all.href;
      more.hidden = matches.length <= limit;
      total.hidden = !matches.length;
      total.textContent = Math.min(matches.length, limit) + t(' von ', ' of ') + matches.length;
      const extended = new URL(location.href);
      extended.searchParams.set('show', String(state.show + STEP));
      more.href = extended.href;
      refresh();
      if (restore) {
        if (!restoreCard() && active) top.scrollIntoView({ block: 'start' });
      } else if (mode === 'typing') {
        input.focus({ preventScroll: true });
      } else if (oldCount) {
        grid.children[oldCount]?.querySelector('a').focus({ preventScroll: true });
        grid.children[oldCount]?.scrollIntoView({ block: 'nearest' });
      } else {
        heading.focus({ preventScroll: true });
        top.scrollIntoView({ block: 'start' });
      }
    } catch (error) {
      if (restore) showPicks();
      if (
        mode === 'more' &&
        more.getAttribute('href') &&
        !state.q &&
        !state.age &&
        !state.level &&
        (!state.topics.length || !!group) &&
        !more.href.includes('show=')
      )
        location.assign(more.href);
      else alertError(error);
    } finally {
      if (iteration === revision) panel.removeAttribute('aria-busy');
    }
  }

  function apply(values) {
    state = { ...state, ...values, show: INITIAL };
    input.blur();
    const destination = filterPath(lang, groups, state);
    if (!first || new URL(destination, location.origin).pathname !== location.pathname) {
      // Changing scope must also change the title, breadcrumbs and language
      // equivalents. Navigate to the appropriate pre-rendered page.
      location.assign(destination);
      return;
    }
    render('filter');
  }

  search.addEventListener('submit', (event) => {
    event.preventDefault();
    apply({ q: input.value.trim() });
  });
  erase.addEventListener('click', () => {
    input.value = '';
    updateErase();
    input.focus({ preventScroll: true });
    if (state.q) {
      state = { ...state, q: '', show: INITIAL };
      render('typing');
    }
  });
  input.addEventListener('input', () => {
    updateErase();
    if (!input.value && state.q) {
      state = { ...state, q: '', show: INITIAL };
      render('typing');
    }
  });
  bindFilters({ lang, groups, index, current: () => ({ ...state, q: input.value.trim() }), apply });
  tokens.addEventListener('click', (event) => {
    if (!(event.target instanceof Element)) return;
    const key = event.target.closest('button')?.dataset.clear;
    if (key === 'all') apply({ q: '', age: '', level: '', topics: [] });
    else if (key === 'age' || key === 'level') apply({ [key]: '' });
    else if (key?.startsWith('topic:')) apply({ topics: state.topics.filter((id) => id !== key.slice(6)) });
  });
  nothing.querySelector('[data-action="clearFilters"]').addEventListener('click', () => {
    apply({ age: '', level: '', topics: [] });
  });
  nothing.querySelector('[data-action="edit"]').addEventListener('click', () => {
    input.focus();
    input.select();
  });
  more.addEventListener('click', (event) => {
    if (!first || event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    if (panel.getAttribute('aria-busy') === 'true') return;
    state.show += STEP;
    render('more');
  });
  function rememberCard(event) {
    const link = event.target instanceof Element && event.target.closest('.cardLink');
    if (!link) return;
    history.replaceState({
      ...(latest ? { picks: pickIds } : {}),
      scrollY: window.scrollY,
      card: link.getAttribute('href'),
      latestOpen: details?.getAttribute('aria-expanded') === 'true',
    }, '');
  }
  function restoreCard() {
    const saved = history.state;
    if (!saved?.card) return false;
    const link = [...document.querySelectorAll('#gallery .cardLink, #latest:not([hidden]) .cardLink')].find(
      (a) => a.getAttribute('href') === saved.card,
    );
    if (!(link instanceof HTMLAnchorElement)) return false;
    link.focus({ preventScroll: true });
    if (typeof saved.scrollY === 'number') scrollTo({ top: saved.scrollY, behavior: 'instant' });
    return true;
  }
  grid.addEventListener('click', rememberCard);
  latest?.addEventListener('click', rememberCard);
  input.value = state.q;
  updateErase();
  if (first && (filtered() || state.show > INITIAL)) render('restore');
  else {
    showTokens();
    showPicks();
    restoreCard();
  }
}
