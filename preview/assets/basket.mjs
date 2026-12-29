import { detailPath, esc, ico, labels, LIMIT, move, translate } from './shared.mjs';

/** @param {{ lang: string, data: Function, selection: Function, select: Function, open: Function, print: Function, notice: Function }} deps */
export function collection({ lang, data, selection, select, open, print, notice }) {
  const t = translate(lang),
    text = labels(lang);
  const dialog = document.querySelector('#basket');
  const body = dialog.querySelector('.dialogBody');

  function row(key, index, all) {
    const [id, slot] = key.split('.');
    const item = data[id];
    const page = item.pages[Number(slot)];
    const suffix = item.pages.length > 1 ? ' · ' + text.page(Number(slot) + 1) : '';
    const title = esc(item.title + suffix);
    const action = (
      name,
      label,
      icon,
      disabled,
    ) => `<button type="button" class="iconbtn" data-index="${index}" data-shift="${name}"
      aria-label="${label} · ${title}" title="${label}" ${disabled ? 'disabled' : ''}>${ico(icon, 19)}</button>`;
    return `<li class="sheetRow">
      <a href="${detailPath(lang, id)}${Number(slot) ? '#p' + (Number(slot) + 1) : ''}">
        <img alt="" src="${item.pages.length > 1 ? page.preview : item.thumb}" width="40" height="52">
        <span>${title}</span></a>
      <div>${action('up', t('Nach oben', 'Move up'), 'up', index === 0)}
        ${action('down', t('Nach unten', 'Move down'), 'down', index === all.length - 1)}
        ${action('remove', t('Entfernen', 'Remove'), 'close', false)}</div>
    </li>`;
  }

  function paint() {
    const keys = selection();
    const available = keys.filter((k) => {
      const [id, slot] = k.split('.');
      return Object.hasOwn(data, id) && data[id].pages[Number(slot)];
    });
    if (available.length !== keys.length) select(available);
    const n = available.length;
    body.innerHTML = `<p class="capacity">${n}${t(' von ', ' of ')}${LIMIT} ${t('Seiten', 'pages')}
      <span class="meter" aria-hidden="true">${[1, 2, 3, 4, 5].map((i) => `<i class="${i <= n ? 'full' : ''}"></i>`).join('')}</span></p>`;
    if (n) {
      body.insertAdjacentHTML(
        'beforeend',
        `<ol class="sheetList">${available.map(row).join('')}</ol>
        <button class="primary" data-basket-print>${ico('print')}${t(text.count(n) + ' drucken', 'Print ' + text.count(n))}</button>
        <button class="plain" data-close>${t('Weiter auswählen', 'Keep browsing')}</button>`,
      );
      const primary = body.querySelector('[data-basket-print]');
      primary.addEventListener('click', () => {
        const pages = selection().map((k) => {
          const [id, slot] = k.split('.');
          return data[id].pages[Number(slot)];
        });
        print(primary, pages);
      });
    } else {
      body.insertAdjacentHTML(
        'beforeend',
        `<div class="emptyBasket">${ico('bookmark', 38)}
        <h3>${t('Noch keine Bilder gesammelt', 'No pictures saved yet')}</h3>
        <p>${t(
          'Tippe auf das Lesezeichen am Bild. Bis zu fünf Seiten lassen sich zusammen drucken.',
          'Tap the bookmark on a picture. You can print up to five pages together.',
        )}</p>
        <button data-close class="primary">${t('Bilder auswählen', 'Pick pictures')}</button></div>`,
      );
    }
    if (available.length !== keys.length)
      notice(t('Ein Bild ist nicht mehr verfügbar.', 'A picture is no longer available.'));
  }

  body.addEventListener('click', (event) => {
    const button = event.target.closest('[data-shift]');
    if (!button) return;
    const index = Number(button.dataset.index),
      action = button.dataset.shift;
    const delta = action === 'up' ? -1 : 1;
    const next =
      action === 'remove' ? selection().filter((_, i) => i !== index) : move(selection(), index, delta);
    select(next);
    paint();
    const position = action === 'remove' ? Math.min(index, next.length - 1) : index + delta;
    const row = body.querySelectorAll('.sheetRow')[position];
    (
      row?.querySelector('[data-shift="' + action + '"]:enabled') ||
      row?.querySelector('button:enabled') ||
      body.querySelector('[data-close]')
    ).focus();
    notice(
      action === 'remove'
        ? t('Seite entfernt', 'Page removed')
        : t('Neue Position ', 'New position ') + (position + 1),
    );
  });
  return () => {
    paint();
    open(dialog);
  };
}
