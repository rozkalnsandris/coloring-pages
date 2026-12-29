import { ico } from '../assets/shared.mjs';
const svg = (body, name, size = 22) =>
  '<svg class="icon i-' +
  name +
  '" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">' +
  body +
  '</svg>';
const art = {
  leaf: '<path fill="#ace9a5" stroke="#226b52" d="M4 13C5 6 13 6 21 3c0 11-2 17-11 17-4 0-7-3-6-7Z"/><path stroke="#226b52" d="M3 22 16 9M9 16v-5m1 4h6"/>',
  letters:
    '<rect x="3" y="3" width="18" height="18" rx="4" fill="#b9ddff" stroke="#295498"/><path d="m8 17 4-10 4 10m-7-3h6" stroke="#244370" stroke-width="2"/>',
  season:
    '<g stroke="#ad5b13"><circle cx="12" cy="12" r="6" fill="#ffce53"/><path d="M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4" stroke-width="1.8"/></g>',
  animals:
    '<g fill="#ff9867" stroke="#a54920"><ellipse rx="2.55" ry="3.2" cx="4.3" cy="11" transform="rotate(-20 4 11)"/><ellipse rx="2.55" ry="3.35" cx="9.5" cy="5.6" transform="rotate(-10 9 6)"/><ellipse rx="2.55" ry="3.35" cx="16.3" cy="6.1" transform="rotate(15 16 6)"/><ellipse rx="2.35" ry="3" cx="20" cy="12" transform="rotate(20 20 12)"/><path d="M7.8 14.4c3-5.7 6.7-4.8 8.7.7 4.8 5.8.5 7.5-3.2 5.5-2.9-1.5-4 .7-6.3.4-3.9-.5-2.1-4.8.8-6.6Z"/></g>',
  dino: '<path fill="#ffb452" stroke="#9e5533" d="M9.8 6 7 4 6 8 3 7l1 5-3 1 2.2 4"/><path stroke="#206e54" fill="#7bda93" d="M3 21c1.6-4.1.8-9 4-13.6 4-6.5 14-4.7 14.8 1.7.6 5-4 6.4-9.2 5.3L12 21H3Z"/><circle cx="13.8" cy="8" r="1.35" stroke="none" fill="#213c35"/><path stroke="#215642" d="M16 11.4q2 1.5 5 .4"/><circle cx="7" cy="16" r="1.5" fill="#2b9f72" stroke="none"/>',
  unicorn:
    '<g stroke-width="1.25" stroke="#953579"><path d="M9 7 6 1l6 4" fill="#ffcd54"/><path fill="#ffd7f3" d="M11 5q-7 2-9 9 1 3 5 3l4-2q2 3-1 6h9l-3-13-1-5z"/><path d="M15 5q8 1 7 9l-2-1 1 7-5 1q-3-2-1-9c2-6-5-3-7-2l3-5 3-2.5z" fill="#f58fc4"/><path d="M7 13h.1" stroke-width="2.6" stroke="#492643"/><path d="M14 5q5-1 6 5" stroke="white"/></g>',
  car: '<g stroke="#215394" fill="#7bc9ff"><path d="m5 10 2-5h8l3 5 3 1 1 6H2l1-6Z"/><path fill="#fff" d="m6 10 2-4h3v4zm5 0V6h3l3 4z"/><circle cx="6" cy="17" r="2.6" fill="#445486"/><circle cx="17.5" cy="17" r="2.6" fill="#445486"/><path stroke="#fff" d="M19 13h1"/></g>',
  winter:
    '<path d="M12 1v22M2.5 6.5l19 11M2.5 17.5l19-11M9 3l3 3 3-3M9 21l3-3 3 3M3 10l4-1-1-4M18 19l-1-4 4-1M3 14l4 1-1 4M18 5l-1 4 4 1" stroke="#2986c5" stroke-width="1.85"/>',
  learn:
    '<path stroke="#945a20" fill="#ffcc5e" d="M2 5q5-2 10 1 5-3 10-1v15q-6-2-10 0-5-2-10 0Z"/><path d="M12 6v14M5 9h4m-4 4h4m6-4h4m-4 4h3" stroke="#945a20"/>',
  space:
    '<path fill="#a896fa" stroke="#5b3eae" d="m4 10 3-3 3 1 5 5 1 4-3 3L11 15Z"/><path fill="#e1dcff" stroke="#5b3eae" d="M6 12Q12 2 22 2q-1 10-11 15Z"/><circle cx="15" cy="9" r="2.2" fill="#8969f9" stroke="#5c42ae"/><path d="M5 16 2 20m6-2-2 3" stroke="#f38224" stroke-width="2"/>',
  dragon:
    '<path d="M3 18 6 7l4 3L12 3l4 7 6-4-1 12Z" stroke="#b17400" fill="#ffcc48"/><path d="M5 21h15" stroke="#b17400"/>',
  craft:
    '<g stroke="#ad4155"><circle cx="6" cy="17" r="3.5" fill="#ffc5c8"/><circle cx="18" cy="17" r="3.5" fill="#ffc5c8"/><path d="M8 14 19 2M16 14 5 2" stroke-width="2.5"/></g>',
  sport:
    '<circle cx="12" cy="12" r="10" fill="#f0ebff" stroke="#42326f"/><path fill="#534683" stroke="none" d="m12 7 5 4-2 6H9l-2-6zm0-5 3 1-3 3-3-3zM2 10l4 1-3 4zm20 0-4 1 3 4zM6 20l3-2 1 3zm12 0-3-2-1 3z"/>',
};
export function categoryIcon(key: string, size: number = 24): string {
  return art[key]
    ? svg('<g stroke-width="1.25">' + art[key] + '</g>', key, size)
    : ico(key === 'all' ? 'grid' : 'dots', size);
}
export const line =
  '<svg class="underline" viewBox="0 0 360 17" preserveAspectRatio="none" aria-hidden="true"><path fill="#ffc545" d="M3 13Q144-12 345 8Q360 9 357 15Q158 4 9 17Q0 17 3 13Z"/></svg>';
export const flight =
  '<svg class="flight" viewBox="0 0 175 190" fill="none" aria-hidden="true"><path d="M8 175C92 183 122 95 70 106C29 117 66 172 114 100L144 44" stroke="#9984d1" stroke-width="2.5" stroke-dasharray="6 8" stroke-linecap="round"/><g stroke="#8262c3" stroke-linejoin="round" stroke-width="2.7" transform="rotate(8 140 32)"><path d="M106 15 165 5 148 56 136 34 119 42 122 29Z" fill="#fff"/><path d="m122 29 43-24-29 29-17 8Z" fill="#b9a1f3"/></g></svg>';

export const brand =
  '<span class="brand-paw" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span><span class="brand-word">Ausmal<span class="brand-wiese"><b>w</b><b>i</b><b>e</b><b>s</b><b>e</b></span></span>';
