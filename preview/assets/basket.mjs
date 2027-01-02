import { detailPath, esc, ico, labels, LIMIT, move, translate } from './shared.mjs';

/** @param {{ lang: 'de'|'en', data: Record<string, {title:string,thumb:string,pages:Array<{preview:string,print:string}>}>, selection: Function, select: Function, open: Function, print: Function, notice: Function }} deps */
export function collection({ lang, data, selection, select, open, print, notice }) {
  const t = translate(lang),
    text = labels(lang);
  const dialog = document.querySelector('#basket');
  const body = dialog.querySelector('.dialogBody');
  let lastRemoved;
  const feedback = document.createElement('div');
  feedback.className = 'sr';
  feedback.setAttribute('role', 'status');
  dialog.append(feedback);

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
    if (lastRemoved) {
      body.insertAdjacentHTML(
        'beforeend',
        `<div class="undoRow"><span>${t('Seite entfernt', 'Page removed')}</span>
          <button type="button" class="plain" data-undo>${ico('undo', 18)}${t('Rückgängig', 'Undo')}</button></div>`,
      );
    }
    if (n) {
      body.insertAdjacentHTML(
        'beforeend',
        `<ol class="sheetList">${available.map(row).join('')}</ol>
        <div class="basketFooter"><button class="primary" data-basket-print>${ico('print')}${t(text.count(n) + ' drucken', 'Print ' + text.count(n))}</button>
        <button class="plain" data-close>${t('Weiter auswählen', 'Keep browsing')}</button></div>`,
      );
      const primary = body.querySelector('[data-basket-print]');
      primary.addEventListener('click', () => {
        const ids = [];
        const pages = selection().map((k) => {
          const [id, slot] = k.split('.');
          ids.push(id);
          return data[id].pages[Number(slot)];
        });
        print(primary, pages, ids);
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
    if (!(event.target instanceof Element)) return;
    if (event.target.closest('[data-undo]') && lastRemoved) {
      const { key, position } = lastRemoved;
      const next = [...selection()];
      if (next.length >= LIMIT || next.includes(key)) return;
      next.splice(position, 0, key);
      select(next);
      lastRemoved = undefined;
      paint();
      body.querySelectorAll('.sheetRow')[position]?.querySelector('a')?.focus();
      feedback.textContent = t('Seite wiederhergestellt', 'Page restored');
      return;
    }
    const button = event.target.closest('[data-shift]');
    if (!(button instanceof HTMLButtonElement)) return;
    const index = Number(button.dataset.index),
      action = button.dataset.shift;
    const delta = action === 'up' ? -1 : 1;
    if (action === 'remove') lastRemoved = { key: selection()[index], position: index };
    const next =
      action === 'remove' ? selection().filter((_, i) => i !== index) : move(selection(), index, delta);
    select(next);
    paint();
    const position = action === 'remove' ? Math.min(index, next.length - 1) : index + delta;
    const row = body.querySelectorAll('.sheetRow')[position];
    const focusTarget =
      row?.querySelector('[data-shift="' + action + '"]:enabled') ||
      row?.querySelector('button:enabled') ||
      body.querySelector('[data-undo]') ||
      body.querySelector('[data-close]');
    if (focusTarget instanceof HTMLButtonElement) focusTarget.focus();
    feedback.textContent =
      action === 'remove'
        ? t('Seite entfernt', 'Page removed') + ' · ' + text.count(next.length)
        : t('Neue Position ', 'New position ') + (position + 1);
  });
  return () => {
    lastRemoved = undefined;
    feedback.textContent = '';
    paint();
    open(dialog);
  };
}
