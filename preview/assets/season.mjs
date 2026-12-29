import { detailPath, mediaPath, topicPath } from './shared.mjs';

// The same Monday 00:10 Europe/Berlin boundary as the existing weekly feature.
/** @param {Date} instant @returns {string} Berlin week key */
export function weekKey(instant) {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Europe/Berlin',
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(instant);
  const p = Object.fromEntries(parts.map((x) => [x.type, Number(x.value)]));
  const day = new Date(Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute - 10));
  day.setUTCDate(day.getUTCDate() + 4 - (day.getUTCDay() || 7));
  const year = day.getUTCFullYear();
  const week = 1 + Math.floor((day.getTime() - Date.UTC(year, 0, 1)) / 604800000);
  return year + '-W' + String(week).padStart(2, '0');
}

/** @param {{ lang: 'de'|'en', updateLanguage: Function }} deps @returns {Promise<void>} */
export async function season({ lang, updateLanguage }) {
  const $ = (selector) => document.querySelector(selector);
  if ($('#weeks')) {
    const current = JSON.parse($('#weeks').textContent)[weekKey(new Date())];
    const section = $('#weekly');
    if (!current) {
      section.hidden = true;
      $('a[href$="#weekly"]').hidden = true;
      return;
    }
    if ($('#weekly img').getAttribute('src') !== current.thumb) {
      $('#weekly img').src = mediaPath(current.thumb, 'thumb', current.id);
      $('#weekly h3').textContent = current.title;
      $('#weekly a').href = detailPath(lang, current.id);
    }
    return;
  }
  const { schedule } = await import('./dates.mjs');
  const { year, month, next, moving } = schedule(lang);
  const routes = JSON.parse($('#calendar-map').textContent);
  $('[data-year]').textContent = year;
  $('[data-now]').href = '#m' + month;
  for (const [i, link] of [...document.querySelector('.events').querySelectorAll('a')].entries()) {
    const event = next[i];
    link.href = topicPath(routes[event.topic]);
    const time = link.querySelector('time');
    time.dateTime = event.date;
    time.textContent = event.label;
    link.querySelector('span').textContent = event.name;
  }
  for (const [key, index] of Object.entries(moving)) {
    const panel = $('#m' + index);
    const section = $('[data-season="' + key + '"]');
    if (section.parentElement !== panel) panel.querySelector('h2').after(section);
  }
  function show(focus) {
    const m = /^#m([1-9]|1[0-2])$/.test(location.hash) ? Number(location.hash.slice(2)) : month;
    const target = $('#m' + m);
    for (const panel of document.querySelectorAll('.monthPanel')) {
      panel.toggleAttribute('hidden', panel !== target);
    }
    for (const link of document.querySelector('.months').querySelectorAll('a')) {
      if (link.hash === '#m' + m) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    updateLanguage();
    if (focus) {
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: 'start' });
    }
  }
  window.addEventListener('hashchange', () => show(true));
  show(location.hash.startsWith('#m'));
}
