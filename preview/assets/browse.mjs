import { INITIAL, STEP, card, esc, ico, labels, queryItems, root, translate } from './shared.mjs';

/** @param {{ lang: 'de'|'en', index: Function, refresh: Function, alertError: Function, updateLanguage: Function }} deps */
export function browse({ lang, index, refresh, alertError, updateLanguage }) {
  const panel = document.getElementById('gallery');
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
  // Catch a late back/forward navigation after the results have been rebuilt.
  const leaving = () => {
    const focus = document.activeElement?.closest?.('.cardLink');
    history.replaceState({ scrollY: window.scrollY, card: focus?.getAttribute('href') || null }, '');
  };
  const t = translate(lang),
    text = labels(lang);
  const { group, parent } = panel.dataset;
  const button = panel.querySelector('.filterBtn');
  const grid = panel.querySelector('.cards');
  const tokens = panel.querySelector('.tokens');
  const more = /** @type {HTMLAnchorElement} */ (panel.querySelector('[data-more]'));
  const total = panel.querySelector('.load').querySelector('small');
  const nothing = panel.querySelector('.nothing');
  const features = document.getElementById('features');
  const first = Number(panel.dataset.page) === 1;
  let revision = 0;
  let state = readState();

  function readState() {
    const params = new URLSearchParams(location.search);
    const allowed = (name) =>
      [...(options?.querySelectorAll('input') || [])].find(
        (el) => el.name === name && el.value === params.get(name),
      )?.value || '';
    const n = Number(params.get('show'));
    return {
      group,
      q: (params.get('q') || '').trim().slice(0, 80),
      age: allowed('age'),
      level: allowed('level'),
      show: Number.isInteger(n) && n > INITIAL ? Math.min(n, 20000) : INITIAL,
    };
  }

  function store() {
    const url = new URL(parent, location.origin);
    for (const key of ['q', 'age', 'level', 'show']) {
      if (state[key] && (key !== 'show' || state.show > INITIAL)) url.searchParams.set(key, state[key]);
    }
    history.replaceState(null, '', url);
    updateLanguage();
  }

  function syncOptions() {
    if (!options) return;
    for (const field of options.querySelectorAll('input')) field.checked = field.value === state[field.name];
  }

  function showTokens() {
    const tags = {
      age: state.age && text.age(state.age),
      level: state.level && text.level(state.level),
    };
    const active = Object.entries(tags).filter(([, label]) => label);
    tokens.toggleAttribute('hidden', active.length === 0);
    const filtered = !!state.q || !!active.length;
    panel.toggleAttribute('data-filtered', filtered);
    tokens.innerHTML =
      active
        .map(
          ([key, label]) =>
            `<button type="button" class="chip" data-clear="${key}" aria-label="${t('Entfernen', 'Remove')} · ${esc(label)}">${esc(label)}${ico('close', 17)}</button>`,
        )
        .join('') +
      (active.length > 1 || state.q
        ? `<button type="button" class="plain" data-clear="all">${t('Alle löschen', 'Clear all')}</button>`
        : '');
    const filters = Number(!!state.age) + Number(!!state.level);
    if (button) {
      button.classList.toggle('chosen', filters > 0);
      button.querySelector('span').textContent = filters ? '(' + filters + ')' : '';
    }
    if (features) features.hidden = filtered;
    return filtered;
  }

  async function render(mode) {
    const iteration = ++revision;
    const restore = mode === 'restore';
    const oldCount = mode === 'more' ? grid.children.length : 0;
    panel.setAttribute('aria-busy', 'true');
    try {
      const items = await index();
      if (iteration !== revision) return;
      const matches = queryItems(items, state);
      if (!restore) store();
      const active = showTokens();
      const next = matches
        .slice(oldCount, state.show)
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
      const narrowed = !!(state.age || state.level);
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
      more.hidden = matches.length <= state.show;
      total.hidden = !matches.length;
      total.textContent = Math.min(matches.length, state.show) + t(' von ', ' of ') + matches.length;
      const extended = new URL(location.href);
      extended.searchParams.set('show', String(state.show + STEP));
      more.href = extended.href;
      syncOptions();
      refresh();
      if (restore) {
        const y = history.state?.scrollY;
        const link = [...grid.querySelectorAll('.cardLink')].find(
          (a) => a.getAttribute('href') === history.state?.card,
        );
        if (link instanceof HTMLAnchorElement) link.focus({ preventScroll: true });
        if (typeof y === 'number') scrollTo({ top: y, behavior: 'instant' });
        else if (active) top.scrollIntoView({ block: 'start' });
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
      if (
        mode === 'more' &&
        more.getAttribute('href') &&
        !state.q &&
        !state.age &&
        !state.level &&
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
    if (!first) {
      const url = new URL(parent, location.origin);
      for (const key of ['q', 'age', 'level']) if (state[key]) url.searchParams.set(key, state[key]);
      location.assign(url);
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
  if (options) {
    const applyButton = /** @type {HTMLButtonElement} */ (options.querySelector('[type=submit]'));
    const note = options.querySelector('.filterNote');
    const pending = () => ({ ...Object.fromEntries(new FormData(options)), q: input.value.trim() });
    let countRequest = 0;
    async function countMatches() {
      const current = ++countRequest;
      const values = pending();
      const fallback = t('Bilder anzeigen', 'Show pictures');
      applyButton.textContent = fallback;
      applyButton.disabled = false;
      note.setAttribute('hidden', '');
      try {
        const data = await index();
        if (current !== countRequest || !options.closest('dialog').open) return;
        const n = queryItems(data, { group, ...values }).length;
        if (n) {
          applyButton.textContent = t(
            n === 1 ? '1 Bild anzeigen' : n + ' Bilder anzeigen',
            n === 1 ? 'Show 1 picture' : 'Show ' + n + ' pictures',
          );
        } else {
          note.textContent = t(
            'Kein Treffer. Ändere einen Filter oder den Suchbegriff.',
            'No matches. Change a filter or the search term.',
          );
          note.removeAttribute('hidden');
          applyButton.textContent = text.results(0);
          applyButton.disabled = true;
        }
      } catch {
        // Submitting the form can retry the index request.
        if (current === countRequest) applyButton.textContent = fallback;
      }
    }
    button.addEventListener('click', () => {
      syncOptions();
      queueMicrotask(countMatches);
    });
    options.addEventListener('change', countMatches);
    options.addEventListener('submit', (event) => {
      event.preventDefault();
      if (applyButton.disabled) return;
      options.closest('dialog').close();
      apply(pending());
    });
    options.querySelector('[data-action="resetFilters"]').addEventListener('click', () => {
      options.closest('dialog').close();
      apply({ age: '', level: '', q: input.value.trim() });
    });
  }
  tokens.addEventListener('click', (event) => {
    if (!(event.target instanceof Element)) return;
    const key = event.target.closest('button')?.dataset.clear;
    if (key) apply(key === 'all' ? { q: '', age: '', level: '' } : { [key]: '' });
  });
  nothing.querySelector('[data-action="clearFilters"]').addEventListener('click', () => {
    apply({ age: '', level: '' });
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
  grid.addEventListener('click', (event) => {
    if (event.target instanceof Element && event.target.closest('.cardLink')) leaving();
  });
  input.value = state.q;
  updateErase();
  if (first && (state.q || state.age || state.level || state.show > INITIAL)) render('restore');
}
