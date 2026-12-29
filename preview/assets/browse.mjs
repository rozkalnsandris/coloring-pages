import { INITIAL, STEP, card, esc, ico, labels, queryItems, root, translate } from './shared.mjs';

/** @param {{ lang: string, index: Function, refresh: Function, alertError: Function, updateLanguage: Function }} deps */
export function browse({ lang, index, refresh, alertError, updateLanguage }) {
  const panel = document.querySelector('#gallery');
  const search = document.querySelector('.search');
  const input = search.elements.q;
  const options = document.querySelector('#options');
  const heading = panel.querySelector('#results');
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
  const more = panel.querySelector('[data-more]');
  const total = panel.querySelector('.load small');
  const nothing = panel.querySelector('.nothing');
  const features = document.querySelector('#features');
  const first = Number(panel.dataset.page) === 1;
  let revision = 0;
  let state = readState();

  function readState() {
    const params = new URLSearchParams(location.search);
    const allowed = (name) =>
      [...(options?.querySelectorAll('input[name="' + name + '"]') || [])].find(
        (el) => el.value === params.get(name),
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
      q: state.q && '“' + state.q + '”',
      age: state.age && text.age(state.age),
      level: state.level && text.level(state.level),
    };
    const active = Object.entries(tags).filter(([, label]) => label);
    tokens.hidden = active.length === 0;
    tokens.innerHTML =
      active
        .map(
          ([key, label]) =>
            `<button type="button" class="chip" data-clear="${key}" aria-label="${t('Entfernen', 'Remove')} · ${esc(label)}">${esc(label)}${ico('close', 17)}</button>`,
        )
        .join('') +
      `<button type="button" class="plain" data-clear="all">${t('Alle löschen', 'Clear all')}</button>`;
    const filters = Number(!!state.age) + Number(!!state.level);
    if (button) {
      button.classList.toggle('chosen', filters > 0);
      button.querySelector('span').textContent = filters ? '(' + filters + ')' : '';
    }
    if (features) features.hidden = active.length > 0;
    return active.length > 0;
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
      const label = text.results(matches.length);
      heading.querySelector('span').textContent = active ? label : original;
      panel.querySelector('#match-count').textContent = label;
      nothing.hidden = !!matches.length;
      const all = new URL(root(lang), location.origin);
      if (state.q) all.searchParams.set('q', state.q);
      nothing.querySelector('[data-all]').hidden = !group;
      nothing.querySelector('[data-all]').href = all.href;
      more.hidden = matches.length <= state.show;
      total.hidden = !matches.length;
      total.textContent = Math.min(matches.length, state.show) + t(' von ', ' of ') + matches.length;
      const extended = new URL(location.href);
      extended.searchParams.set('show', state.show + STEP);
      more.href = extended.href;
      syncOptions();
      refresh();
      if (restore) {
        const y = history.state?.scrollY;
        const link = [...grid.querySelectorAll('.cardLink')].find(
          (a) => a.getAttribute('href') === history.state?.card,
        );
        link?.focus({ preventScroll: true });
        if (typeof y === 'number') scrollTo({ top: y, behavior: 'instant' });
        else if (active) heading.scrollIntoView({ block: 'start' });
      } else if (mode === 'typing') {
        input.focus({ preventScroll: true });
      } else if (oldCount) {
        grid.children[oldCount]?.querySelector('a').focus({ preventScroll: true });
        grid.children[oldCount]?.scrollIntoView({ block: 'nearest' });
      } else {
        heading.focus({ preventScroll: true });
        heading.scrollIntoView({ block: 'start' });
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
  input.addEventListener('input', () => {
    if (!input.value && state.q) {
      state = { ...state, q: '', show: INITIAL };
      render('typing');
    }
  });
  if (options) {
    button.addEventListener('click', syncOptions);
    options.addEventListener('submit', (event) => {
      event.preventDefault();
      options.closest('dialog').close();
      apply(Object.fromEntries(new FormData(options)));
    });
    options.querySelector('[data-action="resetFilters"]').addEventListener('click', () => {
      options.closest('dialog').close();
      apply({ age: '', level: '' });
    });
  }
  tokens.addEventListener('click', (event) => {
    const key = event.target.closest('[data-clear]')?.dataset.clear;
    if (key) apply(key === 'all' ? { q: '', age: '', level: '' } : { [key]: '' });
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
    if (event.target.closest('.cardLink')) leaving();
  });
  input.value = state.q;
  if (first && (state.q || state.age || state.level || state.show > INITIAL)) render('restore');
}
