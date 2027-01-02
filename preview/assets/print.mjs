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

/** Footer copy mirrors the live print footer (js/print.js); the English
 *  strings are the tools/en.json translations of the same entries.
 * @param {string} lang @returns {{ question: string, scan: string, fallback: string, url: string, alt: string }} */
export function printFooterCopy(lang) {
  return lang === 'en'
    ? {
        question: 'More coloring pages?',
        scan: 'Scan here!',
        fallback: 'at ausmalwiese.de/en/',
        url: 'ausmalwiese.de',
        alt: 'QR-Code: https://ausmalwiese.de/en/q',
      }
    : {
        question: 'Noch mehr Ausmalbilder?',
        scan: 'Einfach scannen!',
        fallback: 'auf ausmalwiese.de',
        url: 'ausmalwiese.de',
        alt: 'QR-Code: https://ausmalwiese.de/q',
      };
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
  const copy = printFooterCopy(lang);
  const footer = document.createElement('footer');
  footer.className = 'paperFooter';
  const brand = document.querySelector('header .brand');
  const identity = document.createElement('div');
  identity.className = 'printBrand';
  const paw = brand?.querySelector('.brand-paw')?.cloneNode(true);
  if (paw) identity.append(paw);
  const brandCopy = document.createElement('div');
  brandCopy.className = 'printBrandCopy';
  const word = brand?.querySelector('.brand-word')?.cloneNode(true);
  if (word) brandCopy.append(word);
  const url = document.createElement('span');
  url.className = 'printBrandUrl';
  url.textContent = copy.url;
  brandCopy.append(url);
  identity.append(brandCopy);
  const prompt = document.createElement('div');
  prompt.className = 'printPrompt';
  prompt.append(document.createTextNode(copy.question));
  const action = document.createElement('strong');
  action.className = 'printPromptAction';
  action.textContent = qr ? copy.scan : copy.fallback;
  prompt.append(action);
  footer.append(identity, prompt);
  if (qr) {
    qr.alt = copy.alt;
    footer.append(qr);
  }
  page.append(art, footer);
  return page;
}

let finishPrevious;
/** @param {Array<{ preview: string, print: string }>} pages @param {string} lang
 * @param {() => void} [onReady] called once the job is fully staged, right
 * before the print dialog opens; its errors never affect printing.
 * @returns {Promise<void>} */
export async function printSheets(pages, lang, onReady) {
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
        return code?.decode().catch(() => {
          code.remove();
          const action = footer.querySelector('.printPromptAction');
          if (action) action.textContent = printFooterCopy(lang).fallback;
        });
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
    onReady?.();
  } catch {
    // Counting must never prevent the print dialog from opening.
  }
  try {
    window.print();
  } catch (error) {
    finish();
    throw error;
  }
}
