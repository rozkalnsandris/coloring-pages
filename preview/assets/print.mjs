// Match the existing print geometry from js/print.js. Original PNGs stay unchanged.
function isCanonicalA4Raster(width, height) {
  return (width === 2480 && height === 3508) || (width === 3508 && height === 2480);
}

/** @param {{ left: number, top: number, right: number, bottom: number }} bounds @param {number} width @param {number} height @returns {object} */
export function fitA4InkBounds(bounds, width, height) {
  if (!bounds || !isCanonicalA4Raster(width, height)) return null;
  const landscape = width > height;
  const pageWidth = landscape ? 297 : 210;
  const pageHeight = landscape ? 210 : 297;
  const mmX = pageWidth / width,
    mmY = pageHeight / height;
  const inkWidth = (bounds.right - bounds.left + 1) * mmX;
  const inkHeight = (bounds.bottom - bounds.top + 1) * mmY;
  if (inkWidth <= 0 || inkHeight <= 0) return null;

  // Preserve the 15mm safe edges, plus a 2mm contour guard. Leave the
  // 22mm branding band, 2mm gap and 15mm bottom paper margin untouched.
  const left = 17,
    right = pageWidth - 17;
  const top = 17,
    bottom = pageHeight - 41;
  const scale = Math.min(1, (right - left) / inkWidth, (bottom - top) / inkHeight);
  const centerX = ((bounds.left + bounds.right + 1) * mmX) / 2;
  const centerY = ((bounds.top + bounds.bottom + 1) * mmY) / 2;
  return {
    scale,
    offsetX: (left + right) / 2 - centerX * scale,
    offsetY: (top + bottom) / 2 - centerY * scale,
  };
}

// Scan small strips instead of retaining a second 35 MB canvas for every sheet.
// The print surface itself uses the full-resolution image, not the sampled canvas.
function bounds(image) {
  const { naturalWidth: w, naturalHeight: h } = image;
  if (!isCanonicalA4Raster(w, h)) return null;
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = 96;
  let left = w,
    top = h,
    right = -1,
    bottom = -1;
  try {
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    if (!ctx) return null;
    ctx.fillStyle = 'white';
    for (let start = 0; start < h; start += canvas.height) {
      const rows = Math.min(canvas.height, h - start);
      ctx.fillRect(0, 0, w, rows);
      ctx.drawImage(image, 0, start, w, rows, 0, 0, w, rows);
      const pixels = ctx.getImageData(0, 0, w, rows).data;
      for (let y = 0, i = 0; y < rows; y++) {
        for (let x = 0; x < w; x++, i += 4) {
          if (pixels[i] >= 250 && pixels[i + 1] >= 250 && pixels[i + 2] >= 250) continue;
          left = Math.min(left, x);
          top = Math.min(top, y + start);
          right = Math.max(right, x);
          bottom = Math.max(bottom, y + start);
        }
      }
    }
    return right < left ? null : { left, right, top, bottom };
  } catch {
    // When canvas access is unavailable, contain the whole PNG inside the safe area.
    return null;
  } finally {
    canvas.width = canvas.height = 0;
  }
}

async function imageFor(url) {
  const image = new Image();
  image.src = url;
  image.alt = '';
  await image.decode();
  if (!image.naturalWidth || !image.naturalHeight) throw Error('Empty image');
  return image;
}

function sheet(image, lang, qr) {
  const page = document.createElement('section');
  const w = image.naturalWidth,
    h = image.naturalHeight;
  page.className = 'sheet ' + (w > h ? 'landscape' : 'portrait');
  const art = document.createElement('div');
  art.className = 'printArt';
  const fit = fitA4InkBounds(bounds(image), w, h);
  if (fit) {
    art.classList.add('fit');
    image.style.transform = `translate(${fit.offsetX}mm,${fit.offsetY}mm) scale(${fit.scale})`;
  }
  art.append(image);
  const footer = document.createElement('div');
  footer.className = 'paperFooter';
  footer.append(document.querySelector('header .brand').cloneNode(true));
  const address = document.createElement('span');
  address.textContent = 'ausmalwiese.de' + (lang === 'en' ? '/en/' : '');
  footer.append(address);
  if (qr) footer.append(qr);
  page.append(art, footer);
  return page;
}

let finishPrevious;
/** @param {Array<{ preview: string, print: string }>} pages @param {string} lang @returns {Promise<void>} */
export async function printSheets(pages, lang) {
  finishPrevious?.(false);
  if (!pages.length || pages.length > 12) throw Error('Invalid job');
  const job = document.createElement('div');
  job.id = 'printJob';
  const qrUrl = '/assets/qr-' + lang + '.svg';
  const qr = imageFor(qrUrl).catch(() => null);
  const timeout = AbortSignal.timeout(45000);
  const ready = async () => {
    // Keep decode pressure bounded on phones. A failed page aborts the whole job.
    for (const { print } of pages) {
      timeout.throwIfAborted();
      if (!/^\/media\/[a-z0-9-]+\/print[a-z0-9.-]*\.png$/.test(print)) throw Error('Invalid print path');
      const image = await imageFor(print);
      const code = await qr;
      job.append(sheet(image, lang, code?.cloneNode()));
    }
    // Each sheet can have a small footer code. Its loss must not abort the artwork.
    await Promise.all(
      [...job.querySelectorAll('.paperFooter')].map((footer) => {
        const code = footer.querySelector('img');
        return code?.decode().catch(() => code.remove());
      }),
    );
    await document.fonts.ready;
  };
  await Promise.race([
    ready(),
    new Promise((_, reject) =>
      timeout.addEventListener('abort', () => reject(timeout.reason), { once: true }),
    ),
  ]);
  const dialog = [...document.querySelectorAll('dialog')].find((item) => item.open);
  dialog?.close();
  document.body.append(job);
  let timer;
  const afterPrint = () => finish();
  function finish(restore = true) {
    window.removeEventListener('afterprint', afterPrint);
    clearTimeout(timer);
    job.remove();
    finishPrevious = undefined;
    if (
      restore &&
      dialog &&
      document.visibilityState === 'visible' &&
      !document.querySelector('dialog[open]')
    )
      dialog.showModal();
  }
  finishPrevious = finish;
  window.addEventListener('afterprint', afterPrint, { once: true });
  // Some mobile browsers return from print() before the native sheet closes.
  timer = setTimeout(() => finish(false), 120000);
  try {
    window.print();
  } catch (error) {
    finish();
    throw error;
  }
}
