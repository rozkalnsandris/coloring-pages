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
const icons = {
  calendar:
    '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7.5 3v4m9-4v4M3 10h18M8 14h1m3 0h1m3 0h1M8 17h1m3 0h1"/>',
  book: '<path d="M12 7c-2-2-6-2-10-2v14c4 0 8 0 10 2 2-2 6-2 10-2V5c-4 0-8 0-10 2Zm0 0v14"/>',
  image:
    '<rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="9" cy="9" r="2"/><path d="m3 18 5-4 3 2 5-6 5 5"/>',
  star: '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9Z"/>',
  undo: '<path d="m9 5-6 6 6 6m-6-6h10c5 0 7 3 7 8"/>',
  search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  down: '<path d="m6.5 9.5 5.5 5.5 5.5-5.5"/>',
  back: '<path d="M20 12H4m7-7-7 7 7 7"/>',
  right: '<path d="M4 12h16m-7-7 7 7-7 7"/>',
  next: '<path d="m9 6 6 6-6 6"/>',
  menu: '<path d="M3 5.5h18M3 12h18M3 18.5h18" stroke-width="2.3"/>',
  bookmark:
    '<path d="M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-5-7 5z"/><path class="plus" d="M9 9.5h6M12 6.5v6"/><path class="checked" d="m8.6 10 2.2 2.2L15.6 7.5"/>',
  up: '<path d="m6 15 6-6 6 6"/>',
  globe: '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4" ry="9.5"/><path d="M2.5 12h19"/>',
  filter:
    '<path d="M3 7h3m5 0h10M3 17h10m5 0h3"/><circle cx="8.5" cy="7" r="2.5"/><circle cx="15.5" cy="17" r="2.5"/>',
  dice: '<g transform="rotate(-13 12 12)"><rect x="3" y="3" width="18" height="18" rx="4"/><path stroke-width="3" d="M8 8h.1M16 8h.1M12 12h.1M8 16h.1M16 16h.1"/></g>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
  dots: '<path stroke-width="3.9" d="M4 12h.05m7.95 0h.05M20 12h.05"/>',
  print:
    '<path d="M6 8V3h12v5M6 17H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2M6 14h12v7H6zM17.5 11h.5"/>',
  share:
    '<circle cx="18" cy="5" r="3"/><circle cx="18" cy="19" r="3"/><circle cx="5" cy="12" r="3"/><path d="m8 10.5 7-4M8 13.5l7 4"/>',
  zoom: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5M7 10.5h7m-3.5-3.5v7"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
  level: '<path d="M5 19v-5m7 5V9m7 10V4" stroke-width="3.4"/>',
  age: '<circle cx="12" cy="12" r="9.5"/><path d="M8 14.5q4 5 8 0M9 10h.1M15 10h.1"/>',
  page: '<path d="M15 2H5v20h14V6zM14 2v5h5"/>',
  tick: '<path d="m5 12 4.5 4.5L19 7" stroke-width="2.5"/>',
  copy: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>',
  external: '<path d="M14 3h7v7m0-7L10 14m0-9H4v15h15v-6"/>',
  spark:
    '<path d="M9 4q.8 7.5 7 9-6.2.9-7 8-.8-7-7-8 6.2-1.5 7-9Z" fill="#ffcd3c" stroke="#df8d15" stroke-width="1.3"/><path fill="#f3a12f" stroke="none" d="M18 0q1 5 5.5 6-4.5.6-5.5 6-1-5.4-5.5-6Q17 5 18 0M19 15q1 3.2 3.8 4-2.8.8-3.8 4-1-3.2-3.8-4 2.8-.8 3.8-4"/>',
  dino: '<circle cx="18.8" cy="5" r="1.8"/><path d="M17.4 6.4c-.4 2.3-1.3 4.3-2.8 5.8M5.2 14.2 2.8 11c2 .8 3.4 2.1 4.2 3.8M8.6 21.5v-2.7m6.8 2.7v-2.7"/><rect x="5.4" y="12.4" width="11.2" height="6.6" rx="3.3"/>',
  barn: '<path d="M4 21V9.8L12 4l8 5.8V21M3 21h18"/><path d="M9.5 21v-6.2h5V21M9.5 14.8l5 6.2m0-6.2-5 6.2"/>',
  paw: '<ellipse cx="12" cy="15.8" rx="4.3" ry="3.5"/><circle cx="5.6" cy="11" r="1.8"/><circle cx="9.2" cy="7.9" r="1.8"/><circle cx="14.8" cy="7.9" r="1.8"/><circle cx="18.4" cy="11" r="1.8"/>',
  fish: '<path d="M7.2 12c2-3.4 4.9-5.2 7.9-5.2 2.5 0 4.7 1.2 6.3 3.2.4.4.4 1.6 0 2-1.6 2-3.8 3.2-6.3 3.2-3 0-5.9-1.8-7.9-4.2Z"/><path d="M7.2 12 3.2 8.6v6.8Z"/><path stroke-width="3" d="M17.2 10.7h.1"/>',
  lion: '<circle cx="12" cy="12" r="9.2"/><circle cx="12" cy="12.6" r="5.6"/><path stroke-width="2.6" d="M9.7 12.2h.1m4.4 0h.1"/><path d="M10.6 15.4c.8.7 2 .7 2.8 0"/>',
  car: '<path d="M3.5 16.8 5.3 10.6A2 2 0 0 1 7.2 9.2h9.6a2 2 0 0 1 1.9 1.4l1.8 6.2M3.5 16.8h17M3.5 16.8v2.4h1.7m13.6 0h1.7v-2.4"/><circle cx="7.6" cy="17.4" r="1.9"/><circle cx="16.4" cy="17.4" r="1.9"/><path d="M9.5 17.4h5M12 9.2v4.3M5.9 13.5h12.2"/>',
  crane: '<path d="M4 21v-4.5h9.5V21M6.8 16.5V9L19.5 3.8M19.5 3.8v5.7"/><path d="M19.5 9.5c0 1.9 2.1 1.7 2.1 3.3 0 1.3-1.1 2.2-2.4 2.2"/><circle cx="6.8" cy="21" r="1.7"/><circle cx="11.5" cy="21" r="1.7"/>',
  ambulance: '<path d="M3 18.3V8.6A1.6 1.6 0 0 1 4.6 7h9.8A1.6 1.6 0 0 1 16 8.6v9.7M16 10.2h1.6a2 2 0 0 1 1.7.9l1.9 2.7a2 2 0 0 1 .4 1.2v3.3"/><path d="M5.2 18.3h.6m3.6 0h4.9m3.9 0h.8"/><circle cx="7.5" cy="18.3" r="1.8"/><circle cx="16.5" cy="18.3" r="1.8"/><path d="M9.5 9.6v4.8M7.1 12h4.8"/>',
  bus: '<rect x="4" y="4" width="16" height="13.5" rx="2.5"/><path d="M4 10.8h16M9 7.4h6"/><path stroke-width="2.6" d="M7.6 14.2h.1m8.6 0h.1"/><path d="M8 20.8 9.2 17.5m7.6 3.3-1.2-3.3"/>',
  letter: '<path d="M4.5 19.5 12 4l7.5 15.5M7.3 13.8h9.4M4 21.8h16"/>',
  owl: '<path d="M7 4.6C5.5 5.9 4.7 7.8 4.7 10.4v3.4a7.3 7.3 0 0 0 14.6 0v-3.4c0-2.6-.8-4.5-2.3-5.8-1.5 1-3.2 1.5-5 1.5s-3.5-.5-5-1.5Z"/><circle cx="9.2" cy="10.6" r="1.8"/><circle cx="14.8" cy="10.6" r="1.8"/><path d="M12 13.2l-1.1 1.5h2.2Z"/>',
  cube: '<path d="M12 3 20.5 7.7v8.6L12 21l-8.5-4.7V7.7Z"/><path d="M3.5 7.7 12 12.4l8.5-4.7M12 12.4V21"/>',
  church: '<path d="M12 2.2v3.4M10.4 3.9h3.2"/><path d="M12 5.6 5 10.2V21.5h14V10.2Z"/><circle cx="12" cy="12.6" r="1.7"/><path d="M10.2 21.5v-3.6a1.8 1.8 0 0 1 3.6 0v3.6"/>',
  palette: '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.3 0 1.9-.9 1.9-1.9 0-.8-.6-1.3-.6-2 0-1 .8-1.7 1.9-1.7h1.6a4.7 4.7 0 0 0 4.7-4.7C21.5 6.6 17.2 3.5 12 3.5Z"/><path stroke-width="2.7" d="M7.7 10.3h.1m4.1-3.4h.1m4.3 2.4h.1M8.2 15.3h.1"/>',
  scissors: '<circle cx="6.4" cy="6.8" r="2.7"/><circle cx="6.4" cy="17.2" r="2.7"/><path d="M8.7 8.7 20.5 17M8.7 15.3 20.5 7"/>',
  house: '<path d="M4 11.3 12 4l8 7.3"/><path d="M6.3 9.6V20h11.4V9.6"/><path d="M10 20v-4.6h4V20"/>',
  castle: '<path d="M4 21V5h3.2v3h2.6V5h4.4v3h2.6V5H20v16"/><path d="M4 21h16"/><path d="M10.3 21v-3.4a1.7 1.7 0 0 1 3.4 0V21"/>',
  flower: '<circle cx="12" cy="9.5" r="1.9"/><circle cx="12" cy="5" r="2"/><circle cx="16" cy="7.8" r="2"/><circle cx="14.9" cy="12.3" r="2"/><circle cx="9.1" cy="12.3" r="2"/><circle cx="8" cy="7.8" r="2"/><path d="M12 14v7M12 17.8c-2.3.2-3.9-.8-4.6-2.8 2.3-.2 3.9.8 4.6 2.8Z"/>',
  apple: '<path d="M12 7.6c-1.1-1.2-2.8-1.9-4.5-1.5C5 6.6 3.9 9.1 4.5 12.1c.5 2.6 1.9 5.3 3.3 6.8.8.9 2 1.1 3.1.4.4-.2.8-.2 1.2 0 1.1.7 2.3.5 3.1-.4 1.4-1.5 2.8-4.2 3.3-6.8.6-3-.5-5.5-3-6-1.7-.4-3.4.3-4.5 1.5Z"/><path d="M12 7.6c0-2.1.9-3.6 2.7-4.5"/>',
  flag: '<path d="M6 21.5V2.8"/><path d="M6 3.6c2.3-1.2 4.2 1 6.5.2 1.3-.5 2.4-.5 3.5.2v6.6c-1.1-.7-2.2-.7-3.5-.2-2.3.8-4.2-1.4-6.5-.2"/>',
  peaks: '<path d="M7.5 20 14.5 9.8l2.7 3.5 1.6-1.8L21.5 20Z"/><path d="M14.5 9.8 13.2 12m1.3-2.2 1.3 2.2"/><path d="M5 20v-2.6M3.4 15.4 5 12.6l1.6 2.8M2.9 17.6 5 14.4l2.1 3.2"/>',
  briefcase: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.5"/><path d="M9 7.5V6A2.5 2.5 0 0 1 11.5 3.5h1A2.5 2.5 0 0 1 15 6v1.5M3.5 12.8h17"/><rect x="10.4" y="11.4" width="3.2" height="2.8" rx="1"/>',
  abacus: '<rect x="4" y="3.5" width="16" height="17" rx="2"/><path d="M4 8h16M4 12.7h16M4 17.4h16"/><circle cx="8.2" cy="8" r="1.4"/><circle cx="13" cy="8" r="1.4"/><circle cx="16.5" cy="12.7" r="1.4"/><circle cx="10" cy="17.4" r="1.4"/><circle cx="15" cy="17.4" r="1.4"/>',
  rocket: '<path d="M12 2.8c2.7 2.2 4.2 5.3 4.2 9l-4.2 3.6-4.2-3.6c0-3.7 1.5-6.8 4.2-9Z"/><circle cx="12" cy="9.2" r="1.8"/><path d="M7.8 11.8 5.2 16.4c1.7.1 3.2-.3 4.4-1.2m4.8 0c1.2.9 2.7 1.3 4.4 1.2l-2.6-4.6M10.4 18.2c.4 1.3.9 2.3 1.6 3.1.7-.8 1.2-1.8 1.6-3.1"/>',
  ball: '<circle cx="12" cy="12" r="9"/><path d="M12 7.6 15.1 9.9 13.9 13.4h-3.8L8.9 9.9Z"/><path d="M12 3.1v4.5m7.5 1.5-4.4.8m1.7 8-2.9-4.5m-7.7 4.5 2.9-4.5M4.5 9.1l4.4.8"/>',
  carrot: '<path d="M13.8 10.2c.9 2.9-.4 6.2-2.8 9.1-1.4 1.7-3.3 2.9-4.9 3.4-.4-1.6.3-3.8 1.6-5.7 1.9-2.9 4.2-4.9 6.1-4.8Z"/><path d="M13.8 10.2c-.4-2.4.1-4.4 1.6-6.2M13.8 10.2c-1.9-1.4-2.9-3.3-2.9-5.9M13.8 10.2c.9-2.2 2.4-3.7 4.6-4.4M9.8 15h2.8M8.3 18.2h2.6"/>',
  pacifier: '<path d="M10.2 3.6a1.8 1.8 0 0 1 3.6 0v2.6a1.8 1.8 0 0 1-3.6 0Z"/><path d="M4.8 10.2c2.1 1.7 4.5 2.6 7.2 2.6s5.1-.9 7.2-2.6"/><path d="M8.3 13.4c0 3.4 1.7 5.4 3.7 5.4s3.7-2 3.7-5.4"/>',
  note: '<path d="M9.3 18.3V6.2L19.5 4v11.8"/><circle cx="6.8" cy="18.3" r="2.7"/><circle cx="17" cy="15.8" r="2.7"/>',
  dragon: '<path d="M8.2 8.2C7.2 5.8 5.3 4.4 3 4.1c.7 1.9.9 3.8.5 5.7M15.8 8.2c1-2.4 2.9-3.8 5.2-4.1-.7 1.9-.9 3.8-.5 5.7"/><path d="M6.2 13.2V9.8a5.8 5.8 0 0 1 11.6 0v3.4c0 1.4-.7 2.2-1.7 3-.9.8-1.4 1.7-1.6 3H9.5c-.2-1.3-.7-2.2-1.6-3-1-.8-1.7-1.6-1.7-3Z"/><path stroke-width="2.5" d="M9.4 11.3h.1m5.1 0h.1M10.2 16.6h.1m3.5 0h.1"/>',
  person: '<circle cx="12" cy="8" r="3.7"/><path d="M5.2 20.6c.9-3.5 3.6-5.3 6.8-5.3s5.9 1.8 6.8 5.3"/>',
  unicorn: '<path d="M12 6.2 13.4 1.8h-2.8Z"/><path d="M8 6.4 6.2 3.2l3.4 1M16 6.4l1.8-3.2-3.4 1"/><path d="M7.6 6.2C6.7 9 6.3 11.8 6.6 14.7l.4 3.4c.1 1.1 1 1.9 2.1 1.9h5.8c1.1 0 2-.8 2.1-1.9l.4-3.4c.3-2.9-.1-5.7-1-8.5"/><path stroke-width="2.5" d="M9.6 11h.1m4.6 0h.1M10.3 16.8h.1m3.2 0h.1"/>',
  candle: '<path d="M12 2.8c1 1.2 1.6 2.3 1.6 3.3a1.6 1.6 0 0 1-3.2 0c0-1 .6-2.1 1.6-3.3Z"/><path d="M12 8.6v2.2"/><path d="M9 10.8h6V21H9z"/><path d="M9 14.2c1 .7 2 .7 3 0 1 .7 2 .7 3 0"/>',
  leaf: '<path d="M5.5 18.5C5.5 10.5 10.5 5.5 19.5 4.5c0 9-5 14.5-14 14Z"/><path d="M5.5 18.5C8 13.5 12 9.5 16.5 7.5M9.2 14.2l-.3 3M12.7 10.7l-.3 3"/>',
  backpack: '<path d="M9.8 6.6V5.4A2.4 2.4 0 0 1 12.2 3a2.4 2.4 0 0 1 2.4 2.4v1.2"/><rect x="6" y="6.6" width="12.4" height="13.9" rx="4"/><path d="M6.2 11.5h12"/><rect x="9.2" y="14.6" width="6" height="4.4" rx="1.8"/>',
  mask: '<path d="M3 8.3c3-1.4 6-2 9-2s6 .6 9 2c-.3 3.6-1.9 6.2-4.2 7.3-1.6.7-3.3.5-4.8-.4-1.5.9-3.2 1.1-4.8.4C4.9 14.5 3.3 11.9 3 8.3Z"/><path d="M6.1 11.1c1.3-1.1 2.9-1.1 4.2 0-1.3 1.1-2.9 1.1-4.2 0Zm7.6 0c1.3-1.1 2.9-1.1 4.2 0-1.3 1.1-2.9 1.1-4.2 0Z"/>',
  pine: '<path d="M12 3 7.2 9.8h2.8L6 15.8h4.2V21h3.6v-5.2H18l-4-6h2.8Z"/>',
  egg: '<path d="M12 3c2.9 0 5.6 4.4 5.6 9.4 0 5-2.5 8.6-5.6 8.6s-5.6-3.6-5.6-8.6C6.4 7.4 9.1 3 12 3Z"/><path d="M6.9 10.6 9.5 8.8l2.5 1.8 2.5-1.8 2.6 1.8"/><path stroke-width="2.5" d="M8.6 15.8h.1m3.3 1.6h.1m3.3-1.6h.1"/>',
  pumpkin: '<path d="M12 6.8c.8-1.9 2.3-3 4.3-3.3"/><path d="M7.6 6.6C4.8 8 3.2 10.8 3.2 13.9a6.4 6.4 0 0 0 5.9 6.4c1 .3 1.9.4 2.9.4s1.9-.1 2.9-.4a6.4 6.4 0 0 0 5.9-6.4c0-3.1-1.6-5.9-4.4-7.3"/><path d="M8.7 12.2 9.9 14H7.5Zm6.6 0 1.2 1.8h-2.4Z"/><path d="M8.2 17.2 9.7 16l1.5 1.2L12.7 16l1.5 1.2 1.5-1.2"/>',
  heart: '<path d="M12 20.6S3.8 15.4 3.8 9.9C3.8 7 6.1 5 8.6 5c1.4 0 2.7.7 3.4 1.8C12.7 5.7 14 5 15.4 5c2.5 0 4.8 2 4.8 4.9 0 5.5-8.2 10.7-8.2 10.7Z"/>',
  firework: '<path d="M12 3.5V7M6.9 5.4l1.7 2.3M17.1 5.4l-1.7 2.3M4.5 10l2.8-.3M19.5 10l-2.8-.3"/><circle cx="12" cy="12.2" r="1.3"/><path d="M7.5 21c-.3-3.2.6-5.7 2.7-7.7M16.5 21c.3-3.2-.6-5.7-2.7-7.7M12 21v-5.5"/>',
  sprout: '<path d="M12 21.5V11.5"/><path d="M12 13.5C12 10.3 9.8 8.3 6.3 8.3c0 3.5 2.1 5.5 5.7 5.2Z"/><path d="M12 11.5c0-3.2 2.2-5.2 5.7-5.2 0 3.5-2.1 5.5-5.7 5.2Z"/><path d="M5 21.5h14"/>',
  lantern: '<path d="M9.8 3.5h4.4M12 3.5V6"/><rect x="8" y="6" width="8" height="12" rx="2.5"/><path d="M8 10h8M8 14h8"/><path d="M12 10.6c.7.6 1.1 1.3 1.1 2a1.1 1.1 0 0 1-2.2 0c0-.7.4-1.4 1.1-2Z"/><path d="M10 21h4M12 18v3"/>',
  boot: '<path d="M8.5 3.5h7V12l4.9 3.5c.9.6 1.3 1.5 1.1 2.5-.2 1.1-1.1 1.9-2.3 1.9H8.5Z"/><path d="M8.5 7.6h7"/>',
  sun: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.3 5.3l1.7 1.7M17 17l1.7 1.7M18.7 5.3 17 7M7 17l-1.7 1.7"/>',
  snow: '<path d="M12 3v18M4.8 8l14.4 8M19.2 8 4.8 16"/><path d="M12 3 9.8 5.2M12 3l2.2 2.2M12 21l-2.2-2.2M12 21l2.2-2.2M4.8 8l2.9-.3M4.8 8l.3 2.9M19.2 16l-2.9.3m2.9-.3-.3-2.9M19.2 8l-2.9-.3M19.2 8l-.3 2.9M4.8 16l2.9.3M4.8 16l.3-2.9"/>',
  cupcake: '<circle cx="12" cy="3.4" r="1.3"/><path d="M5 14.2c-1-2.3.3-4.4 2.4-4.9C8 6.9 9.8 5.4 12 5.4s4 1.5 4.6 3.9c2.1.5 3.4 2.6 2.4 4.9Z"/><path d="M6.2 14.2h11.6l-1.4 6a2 2 0 0 1-2 1.6H9.6a2 2 0 0 1-2-1.6Z"/><path d="M10 17v2.8m4-2.8v2.8"/>',
  weather: '<circle cx="7.8" cy="7.8" r="2.9"/><path d="M7.8 2.4v1.4M2.4 7.8h1.4M4 4l1 1M11.6 4l-1 1"/><path d="M9.8 20.5h8.7a4.1 4.1 0 0 0 .8-8.1 5.8 5.8 0 0 0-11.3 1.3 4 4 0 0 0 1.8 6.8Z"/>',
};
/** @param {string} key @param {number} [size] @returns {string} inline SVG markup */
export const ico = (key, size) => svg(icons[key], key, size);
const colorSvg = (body, name, size = 26) =>
  '<svg class="cicon i-' +
  name +
  '" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">' +
  body +
  '</svg>';
/** Filled duotone icons for topics and categories: natural fills, dark outline via currentColor. */
export const colorIcons = {
  dino: '<path fill="#93e28a" d="M15.9 3.2c1-.3 2 .3 2.3 1.3.3 1-.3 2.1-1.2 2.4l-1.7.5c-.1 1.9-.7 3.6-1.7 5.1 1 .5 1.7 1.5 2 2.7l.7 3.1h-3l-.8-2.6c-1.1.4-2.3.5-3.5.3l-.7 2.3H5.1l.6-3.1C4.6 16.1 4.1 14.8 4.1 13.4c0-2.8 1.9-5 4.6-5.7l-.5-2.5 2.5.2c1.3-1.2 3-2 4.6-2.2Z"/><circle cx="16.2" cy="5" r=".9" fill="#252147" stroke="none"/><path fill="#43a85c" d="M5.7 18.2c1.6.9 3.6 1.3 5.7 1.2l-.3 1.9H8l-.5-2.4c-.7-.1-1.3-.4-1.8-.7Z"/>',
  barn: '<path fill="#ff9a8a" d="M4 21v-11L12 4l8 6v11h-5.4v-6.4H9.4V21Z"/><path fill="#ef5b4d" d="M12 3.6 3.4 10.2l1.5 1.9L12 6.5l7.1 5.6 1.5-1.9Z"/><path fill="#fff1cf" d="M9.4 21v-6.4h5.2V21Z"/><path d="M9.4 14.6l5.2 6.4m0-6.4-5.2 6.4" stroke="#a06a35" fill="none"/>',
  paw: '<g fill="#ffa26b"><ellipse rx="2.5" ry="3.1" cx="4.4" cy="11" transform="rotate(-20 4.4 11)"/><ellipse rx="2.5" ry="3.3" cx="9.5" cy="5.7" transform="rotate(-10 9.5 5.7)"/><ellipse rx="2.5" ry="3.3" cx="16.2" cy="6.2" transform="rotate(15 16.2 6.2)"/><ellipse rx="2.3" ry="3" cx="19.9" cy="12" transform="rotate(20 19.9 12)"/></g><path fill="#f97f45" d="M7.8 14.3c3-5.6 6.7-4.7 8.7.7 4.8 5.7.5 7.4-3.2 5.4-2.9-1.5-4 .7-6.3.4-3.9-.5-2.1-4.7.8-6.5Z"/>',
  fish: '<path fill="#7fe3d8" d="M7.2 12c2-3.3 4.9-5 8-5 2.4 0 4.5 1.1 6 3 .4.5.4 1.1 0 1.6-1.5 1.9-3.6 3-6 3-3.1 0-6-1.7-8-3.6Z"/><path fill="#25b3a7" d="M7.6 12 3.4 8.4v7.2Z"/><circle cx="17" cy="10.6" r="1" fill="#252147" stroke="none"/><path d="M12.5 8.2c.8 1.2.8 6.4 0 7.6" fill="none" stroke="#25b3a7"/>',
  lion: '<circle cx="12" cy="12" r="9.2" fill="#f97f45"/><circle cx="7.9" cy="6.6" r="1.9" fill="#f97f45"/><circle cx="16.1" cy="6.6" r="1.9" fill="#f97f45"/><circle cx="12" cy="12.4" r="5.8" fill="#ffd94d"/><circle cx="10" cy="11.6" r=".95" fill="#252147" stroke="none"/><circle cx="14" cy="11.6" r=".95" fill="#252147" stroke="none"/><path fill="#f77fb0" stroke="none" d="M12 13.1l-1 1.2h2Z"/><path d="M10.9 15.6c.6.5 1.6.5 2.2 0" fill="none"/>',
  car: '<path fill="#8fd0ff" d="m5 10 2-5h8l3 5 3 1 1 6H2l1-6Z"/><path fill="#ffffff" d="m6.2 10 1.9-4h2.9v4zm4.8 0V6h2.9l2.9 4Z"/><circle cx="6.2" cy="17" r="2.5" fill="#8ea3bd"/><circle cx="17.6" cy="17" r="2.5" fill="#8ea3bd"/><circle cx="6.2" cy="17" r="1" fill="#dbe4f0" stroke="none"/><circle cx="17.6" cy="17" r="1" fill="#dbe4f0" stroke="none"/>',
  crane:
    '<path fill="#ffd94d" d="M3.2 16.6v-6.8h7.6v6.8Z"/><path fill="#8fd0ff" d="M5 11.4h4.2v3H5Z"/><path fill="#ffb020" d="m10.8 9.8 9-5.2.9 1.5-9.9 5.7Z"/><path d="M19.9 6v3.4c0 1.8 2 1.6 2 3.1 0 1.2-1 2.1-2.2 2.1" fill="none"/><path fill="#ffb020" d="M12.8 16.6h5.4l2.4 2h-7.8Z"/><circle cx="6.8" cy="18.4" r="2" fill="#8ea3bd"/><circle cx="16.4" cy="18.4" r="2" fill="#8ea3bd"/>',
  ambulance:
    '<path fill="#ffffff" d="M3 18V8.8A1.8 1.8 0 0 1 4.8 7h9.4A1.8 1.8 0 0 1 16 8.8V18Z"/><path fill="#ffffff" d="M16 10.4h1.7c.7 0 1.3.3 1.7.9l1.8 2.6c.3.4.4.8.4 1.3V18H16Z"/><path fill="#8fd0ff" d="M16.9 11.5h.5c.3 0 .6.1.8.4l1.2 1.7h-2.5Z"/><path fill="#ef5b4d" stroke="none" d="M8.1 9.3h2.7v2.1h2.1v2.7h-2.1v2.1H8.1v-2.1H6v-2.7h2.1Z"/><circle cx="7.4" cy="18.2" r="1.9" fill="#8ea3bd"/><circle cx="16.6" cy="18.2" r="1.9" fill="#8ea3bd"/>',
  bus: '<rect x="4" y="4" width="16" height="13.5" rx="2.5" fill="#ffd94d"/><path fill="#8fd0ff" d="M6.2 6.4h11.6v3.8H6.2Z"/><path d="M4 11.6h16" fill="none"/><circle cx="7.6" cy="14.6" r="1.1" fill="#ffffff"/><circle cx="16.4" cy="14.6" r="1.1" fill="#ffffff"/><path d="M8 20.6l1-3.1m7 3.1-1-3.1" fill="none"/>',
  letter:
    '<rect x="3.5" y="3.5" width="17" height="17" rx="4" fill="#8fd0ff"/><path d="m8 17.2 4-9.7 4 9.7m-6.7-3.1h5.4" fill="none" stroke="#4a90d9" stroke-width="2.1"/>',
  owl: '<path fill="#cdbcff" d="M7 4.4C5.4 5.8 4.6 7.9 4.6 10.6v3.2a7.4 7.4 0 0 0 14.8 0v-3.2c0-2.7-.8-4.8-2.4-6.2-1.5 1-3.2 1.5-5 1.5s-3.5-.5-5-1.5Z"/><ellipse cx="12" cy="16" rx="3.3" ry="2.9" fill="#fff1cf"/><circle cx="9.3" cy="10.4" r="2" fill="#ffffff"/><circle cx="14.7" cy="10.4" r="2" fill="#ffffff"/><circle cx="9.3" cy="10.4" r=".95" fill="#252147" stroke="none"/><circle cx="14.7" cy="10.4" r=".95" fill="#252147" stroke="none"/><path fill="#ffb020" stroke="none" d="M12 12.7l-1.2 1.5h2.4Z"/>',
  cube: '<path fill="#c8f2c0" d="M12 3 20.5 7.7 12 12.4 3.5 7.7Z"/><path fill="#93e28a" d="M3.5 7.7 12 12.4V21l-8.5-4.7Z"/><path fill="#43a85c" d="M20.5 7.7 12 12.4V21l8.5-4.7Z"/>',
  church:
    '<path fill="#dbe4f0" d="M12 5.6 5 10.2V21.5h14V10.2Z"/><path fill="#ef5b4d" d="M12 4.8 3.8 10.6l1.4 1.9L12 7.9l6.8 4.6 1.4-1.9Z"/><path fill="#ffb020" stroke="none" d="M11.3 1h1.4v1.2h1.2v1.4h-1.2v1.6h-1.4V3.6H10.1V2.2h1.2Z"/><circle cx="12" cy="12.6" r="1.7" fill="#8fd0ff"/><path fill="#8ea3bd" d="M10.2 21.5v-3.4a1.8 1.8 0 0 1 3.6 0v3.4Z"/>',
  palette:
    '<path fill="#fff1cf" d="M12 3.5a8.5 8.5 0 1 0 0 17c1.3 0 1.9-.9 1.9-1.9 0-.8-.6-1.3-.6-2 0-1 .8-1.7 1.9-1.7h1.6a4.7 4.7 0 0 0 4.7-4.7C21.5 6.6 17.2 3.5 12 3.5Z"/><circle cx="7.7" cy="10.3" r="1.5" fill="#ef5b4d" stroke="none"/><circle cx="11.9" cy="6.9" r="1.5" fill="#4a90d9" stroke="none"/><circle cx="16.3" cy="9.3" r="1.5" fill="#43a85c" stroke="none"/><circle cx="8.2" cy="15.3" r="1.5" fill="#ffb020" stroke="none"/>',
  scissors:
    '<path d="M8.4 14.2 19.5 3.2M15.6 14.2 4.5 3.2" fill="none" stroke="#8ea3bd" stroke-width="2.4"/><circle cx="6.2" cy="17.2" r="3.1" fill="#ffc2dd"/><circle cx="17.8" cy="17.2" r="3.1" fill="#ffc2dd"/><circle cx="6.2" cy="17.2" r="1.2" fill="#ffffff" stroke="none"/><circle cx="17.8" cy="17.2" r="1.2" fill="#ffffff" stroke="none"/>',
  house:
    '<path fill="#fff1cf" d="M6.2 9.8V20h11.6V9.8Z"/><path fill="#ef5b4d" d="M12 3.8 3.6 11l1.6 1.8L12 7.2l6.8 5.6L20.4 11Z"/><path fill="#d9a066" d="M10 20v-4.8h4V20Z"/><circle cx="12" cy="11.8" r="1.3" fill="#8fd0ff"/>',
  castle:
    '<path fill="#cdbcff" d="M4 21V5.4h3v2.8h2.4V5.4h5.2v2.8h2.4V5.4h3V21Z"/><path d="M12 5.4V2.6" fill="none"/><path fill="#ffb020" stroke="none" d="M12 2.6l2.7.9-2.7.9Z"/><path fill="#8b6fe8" d="M10.3 21v-3.6a1.7 1.7 0 0 1 3.4 0V21Z"/><circle cx="6.9" cy="13" r="1.1" fill="#ffffff"/><circle cx="17.1" cy="13" r="1.1" fill="#ffffff"/>',
  flower:
    '<g fill="#ffc2dd"><circle cx="12" cy="5" r="2.1"/><circle cx="16" cy="7.8" r="2.1"/><circle cx="14.9" cy="12.3" r="2.1"/><circle cx="9.1" cy="12.3" r="2.1"/><circle cx="8" cy="7.8" r="2.1"/></g><circle cx="12" cy="9.3" r="2" fill="#ffd94d"/><path d="M12 13.6V21" fill="none" stroke="#43a85c" stroke-width="2"/><path fill="#93e28a" d="M12 17.8c-2.3.2-3.9-.8-4.6-2.8 2.3-.2 3.9.8 4.6 2.8Z"/>',
  apple:
    '<path fill="#ff9a8a" d="M12 7.8c-1.1-1.3-2.9-2-4.6-1.6C4.9 6.7 3.8 9.3 4.4 12.3c.5 2.6 2 5.3 3.4 6.8.8.9 2 1.1 3.1.4.4-.2.8-.2 1.2 0 1.1.7 2.3.5 3.1-.4 1.4-1.5 2.9-4.2 3.4-6.8.6-3-.5-5.6-3-6.1-1.7-.4-3.5.3-4.6 1.6Z"/><path fill="#ef5b4d" d="M4.7 13.8c.7 2.2 1.9 4.3 3.1 5.5.8.9 2 1.1 3.1.4.4-.2.8-.2 1.2 0 1.1.7 2.3.5 3.1-.4 1.2-1.2 2.4-3.3 3.1-5.5-2 1.2-4.6 1.9-7.3 1.9s-5.3-.7-7.3-1.9Z"/><path d="M12 7.8c0-2 .8-3.5 2.5-4.4" fill="none" stroke="#a06a35"/><path fill="#93e28a" d="M12.6 5c.4-1.9 1.8-3 3.9-3.1.1 2-1 3.5-2.9 4.1Z"/>',
  flag: '<path d="M6 21.5V3" fill="none" stroke="#a06a35" stroke-width="2"/><path fill="#3c3c44" d="M6 3.8c2.3-1.2 4.2 1 6.5.2 1.3-.5 2.4-.5 3.5.2v2.3c-1.1-.7-2.2-.7-3.5-.2-2.3.8-4.2-1.4-6.5-.2Z"/><path fill="#ef5b4d" d="M6 6.1c2.3-1.2 4.2 1 6.5.2 1.3-.5 2.4-.5 3.5.2v2.3c-1.1-.7-2.2-.7-3.5-.2-2.3.8-4.2-1.4-6.5-.2Z"/><path fill="#ffd94d" d="M6 8.4c2.3-1.2 4.2 1 6.5.2 1.3-.5 2.4-.5 3.5.2v2.3c-1.1-.7-2.2-.7-3.5-.2-2.3.8-4.2-1.4-6.5-.2Z"/>',
  peaks:
    '<path fill="#8fd0ff" d="M8.6 20 15 10.3l2.6 3.3 1.5-1.8L21.6 20Z"/><path fill="#ffffff" stroke="none" d="M15 10.3l-1.5 2.4h3Z"/><path fill="#43a85c" d="M5 10.6 7.8 15.4H6.4l2.4 3.4H1.2l2.4-3.4H2.2Z"/><path fill="#a06a35" d="M4.4 18.8h1.2V20H4.4Z"/>',
  briefcase:
    '<path fill="none" d="M9 7.5V6A2.5 2.5 0 0 1 11.5 3.5h1A2.5 2.5 0 0 1 15 6v1.5"/><rect x="3.5" y="7.5" width="17" height="12" rx="2.5" fill="#d9a066"/><path fill="#a06a35" d="M3.5 11.9h17v2.4H3.5Z"/><rect x="10.4" y="11.1" width="3.2" height="3" rx="1" fill="#ffd94d"/>',
  abacus:
    '<rect x="4" y="3.5" width="16" height="17" rx="2" fill="#fff1cf"/><path d="M4 8h16M4 12.7h16M4 17.4h16" fill="none"/><circle cx="8.2" cy="8" r="1.5" fill="#ef5b4d" stroke="none"/><circle cx="13" cy="8" r="1.5" fill="#4a90d9" stroke="none"/><circle cx="16.5" cy="12.7" r="1.5" fill="#43a85c" stroke="none"/><circle cx="9.6" cy="12.7" r="1.5" fill="#ffb020" stroke="none"/><circle cx="10.2" cy="17.4" r="1.5" fill="#4a90d9" stroke="none"/><circle cx="15" cy="17.4" r="1.5" fill="#ef5b4d" stroke="none"/>',
  book: '<path fill="#ffb020" d="M12 7C10 5 6 5 2 5v14c4 0 8 0 10 2 2-2 6-2 10-2V5c-4 0-8 0-10 2Z"/><path fill="#fff1cf" d="M12 8.4C10.3 6.8 6.9 6.5 3.8 6.8v11c3.1-.3 6.5 0 8.2 1.6 1.7-1.6 5.1-1.9 8.2-1.6v-11c-3.1-.3-6.5 0-8.2 1.6Z"/><path d="M12 8.4v11" fill="none"/><path d="M5.5 9.8h3.4m-3.4 3h3.4m6.2-3h3.4m-3.4 3h3" fill="none" stroke="#f97f45"/>',
  rocket:
    '<path fill="#ffffff" d="M12 2.8c2.7 2.2 4.2 5.3 4.2 9l-4.2 3.6-4.2-3.6c0-3.7 1.5-6.8 4.2-9Z"/><circle cx="12" cy="9.2" r="1.9" fill="#8fd0ff"/><path fill="#8b6fe8" d="M7.8 11.6 5 16.6c1.8.1 3.4-.3 4.7-1.3Zm8.4 0 2.8 5c-1.8.1-3.4-.3-4.7-1.3Z"/><path fill="#ffb020" d="M10.2 17.9c.4 1.5 1 2.7 1.8 3.5.8-.8 1.4-2 1.8-3.5-1.2.6-2.4.6-3.6 0Z"/><path fill="#ef5b4d" stroke="none" d="M11 19.2c.3.8.6 1.4 1 1.9.4-.5.7-1.1 1-1.9-.7.3-1.3.3-2 0Z"/>',
  ball: '<circle cx="12" cy="12" r="9" fill="#ffffff"/><path fill="#cdbcff" stroke="none" d="M12 3.1a9 9 0 0 1 3.2.6L12 6.4 8.8 3.7a9 9 0 0 1 3.2-.6Z"/><path fill="#8b6fe8" stroke="none" d="m12 7.4 3 2.2-1.1 3.5h-3.8L9 9.6Z"/><path d="M12 3.2v4.2m7.5 1.6-4.5.9m1.8 7.9-2.9-4.7m-7.7 4.7 2.9-4.7M4.5 9l4.5.9" fill="none"/>',
  carrot:
    '<path fill="#93e28a" d="M13.4 10.2c-.4-2.2.2-4.2 1.6-5.9.6 1.9.3 3.9-.7 5.7Zm.2.1c-1.7-1.5-2.6-3.4-2.6-5.8 1.5 1.2 2.4 3 2.6 5.8Zm.1-.1c.9-2.1 2.4-3.5 4.5-4.2-.5 2-1.8 3.5-3.7 4.4Z"/><path fill="#ffa26b" d="M13.7 10.2c.8 2.8-.5 6-2.8 8.8-1.4 1.7-3.2 2.9-4.8 3.4-.4-1.6.3-3.7 1.5-5.6 1.9-2.8 4.1-4.7 6.1-4.6Z"/><path d="M9.7 14.7h2.5M8.3 17.7h2.3" fill="none" stroke="#f97f45"/>',
  pacifier:
    '<path fill="#ffd94d" d="M10.1 2.9a1.9 1.9 0 0 1 3.8 0v2.9a1.9 1.9 0 0 1-3.8 0Z"/><ellipse cx="12" cy="11.3" rx="7.6" ry="4.1" fill="#ffc2dd"/><circle cx="12" cy="11.3" r="1.6" fill="#f77fb0"/><path d="M8.4 14.8c0 3.1 1.6 5 3.6 5s3.6-1.9 3.6-5" fill="none" stroke="#f77fb0" stroke-width="2"/>',
  note: '<path fill="#cdbcff" d="M9.5 17.9V5.7L19.5 3.5v12h-2V6.1l-8 1.8Z"/><ellipse cx="6.8" cy="18.1" rx="2.8" ry="2.2" fill="#8b6fe8"/><ellipse cx="17" cy="15.7" rx="2.8" ry="2.2" fill="#8b6fe8"/>',
  dragon:
    '<path fill="#ffd94d" d="M8.2 8.4C7.2 6 5.3 4.6 3 4.3c.7 1.9.9 3.8.5 5.7Zm7.6 0c1-2.4 2.9-3.8 5.2-4.1-.7 1.9-.9 3.8-.5 5.7Z"/><path fill="#93e28a" d="M6.2 13.4V10a5.8 5.8 0 0 1 11.6 0v3.4c0 1.4-.7 2.2-1.7 3-.9.8-1.4 1.7-1.6 3H9.5c-.2-1.3-.7-2.2-1.6-3-1-.8-1.7-1.6-1.7-3Z"/><ellipse cx="12" cy="15.4" rx="3.3" ry="2.1" fill="#c8f2c0"/><circle cx="9.5" cy="11.2" r=".95" fill="#252147" stroke="none"/><circle cx="14.5" cy="11.2" r=".95" fill="#252147" stroke="none"/><circle cx="10.9" cy="15.4" r=".6" fill="#252147" stroke="none"/><circle cx="13.1" cy="15.4" r=".6" fill="#252147" stroke="none"/>',
  person:
    '<circle cx="12" cy="8" r="3.7" fill="#ffc98f"/><path fill="#a06a35" d="M8.3 8.2C7.9 5.8 9.6 4 12 4s4.1 1.8 3.7 4.2C14.8 6.8 13.5 6.1 12 6.1s-2.8.7-3.7 2.1Z"/><path fill="#8fd0ff" d="M5.2 20.6c.9-3.5 3.6-5.3 6.8-5.3s5.9 1.8 6.8 5.3Z"/>',
  unicorn:
    '<path fill="#ffd94d" d="M12 6.4 13.5 1.6h-3Z"/><path fill="#ffc2dd" d="M8.2 6.8 6.2 3.4l3.5 1.1Zm7.6 0 2-3.4-3.5 1.1Z"/><path fill="#ffffff" d="M7.6 6.4C6.7 9.2 6.3 12 6.6 14.9l.4 3.2c.1 1.1 1 1.9 2.1 1.9h5.8c1.1 0 2-.8 2.1-1.9l.4-3.2c.3-2.9-.1-5.7-1-8.5Z"/><ellipse cx="12" cy="16.7" rx="3.2" ry="2.3" fill="#ffc2dd"/><circle cx="9.4" cy="11.2" r=".9" fill="#252147" stroke="none"/><circle cx="14.6" cy="11.2" r=".9" fill="#252147" stroke="none"/><circle cx="10.9" cy="16.7" r=".55" fill="#f77fb0" stroke="none"/><circle cx="13.1" cy="16.7" r=".55" fill="#f77fb0" stroke="none"/>',
  candle:
    '<path fill="#ffb020" d="M12 2.6c1 1.3 1.6 2.4 1.6 3.5a1.6 1.6 0 0 1-3.2 0c0-1.1.6-2.2 1.6-3.5Z"/><path fill="#ffd94d" stroke="none" d="M12 5c.5.7.8 1.2.8 1.8a.8.8 0 0 1-1.6 0c0-.6.3-1.1.8-1.8Z"/><path d="M12 8.4v2.4" fill="none"/><rect x="9" y="10.8" width="6" height="10.2" rx="1.2" fill="#ef5b4d"/><path fill="#ffffff" d="M9 12.4c1 .8 2 .8 3 0 1 .8 2 .8 3 0v-1.6H9Z"/>',
  leaf: '<path fill="#ffa26b" d="M5.5 18.5C5.5 10.5 10.5 5.5 19.5 4.5c0 9-5 14.5-14 14Z"/><path fill="#f97f45" d="M5.5 18.5C8 13.5 12 9.5 16.5 7.5c-1.7 6.1-5.5 10.1-11 11Z"/><path d="M5.5 18.5C8 13.5 12 9.5 16.5 7.5" fill="none" stroke="#252147" stroke-width="1.1"/>',
  backpack:
    '<path fill="none" d="M9.8 6.6V5.4A2.4 2.4 0 0 1 12.2 3a2.4 2.4 0 0 1 2.4 2.4v1.2"/><rect x="6" y="6.6" width="12.4" height="13.9" rx="4" fill="#8fd0ff"/><path fill="#4a90d9" d="M6 11.6h12.4v4.9a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4Z"/><rect x="9.2" y="14.2" width="6" height="4.4" rx="1.8" fill="#ffd94d"/>',
  mask: '<path fill="#cdbcff" d="M3 8.3c3-1.4 6-2 9-2s6 .6 9 2c-.3 3.6-1.9 6.2-4.2 7.3-1.6.7-3.3.5-4.8-.4-1.5.9-3.2 1.1-4.8.4C4.9 14.5 3.3 11.9 3 8.3Z"/><path fill="#ffffff" d="M6.1 11.1c1.3-1.1 2.9-1.1 4.2 0-1.3 1.1-2.9 1.1-4.2 0Zm7.6 0c1.3-1.1 2.9-1.1 4.2 0-1.3 1.1-2.9 1.1-4.2 0Z"/><circle cx="5.4" cy="7.6" r=".9" fill="#ffb020" stroke="none"/><circle cx="18.6" cy="7.6" r=".9" fill="#ffb020" stroke="none"/><circle cx="12" cy="8.6" r=".9" fill="#f77fb0" stroke="none"/>',
  pine: '<path fill="#ffd94d" stroke="none" d="m12 1.4.7 1.5 1.6.2-1.2 1.1.3 1.6L12 5l-1.4.8.3-1.6-1.2-1.1 1.6-.2Z"/><path fill="#43a85c" d="M12 5.2 7.4 10.4h2.4L6 15.8h4.1v2.4h3.8v-2.4H18l-3.8-5.4h2.4Z"/><path fill="#a06a35" d="M10.9 18.2h2.2V21h-2.2Z"/><circle cx="9.8" cy="13.4" r="1" fill="#ef5b4d" stroke="none"/><circle cx="14.4" cy="14.6" r="1" fill="#ffd94d" stroke="none"/><circle cx="12.2" cy="11" r=".9" fill="#8fd0ff" stroke="none"/>',
  egg: '<path fill="#ffc2dd" d="M12 3c2.9 0 5.6 4.4 5.6 9.4 0 5-2.5 8.6-5.6 8.6s-5.6-3.6-5.6-8.6C6.4 7.4 9.1 3 12 3Z"/><path fill="#cdbcff" d="M6.5 12.4v-2.7l2.7-1.8 2.8 1.9 2.8-1.9 2.7 1.8v2.7l-2.7 1.7-2.8-1.8-2.8 1.8Z"/><circle cx="9" cy="16.6" r="1" fill="#f77fb0" stroke="none"/><circle cx="12.4" cy="17.8" r="1" fill="#ffb020" stroke="none"/><circle cx="15" cy="16.4" r="1" fill="#4a90d9" stroke="none"/>',
  pumpkin:
    '<path fill="#a06a35" d="M12 6.9c.7-2 2.2-3.1 4.2-3.5-.2 1.3-.8 2.4-1.7 3.3Z"/><path fill="#ffa26b" d="M7.6 6.6C4.8 8 3.2 10.8 3.2 13.9a6.4 6.4 0 0 0 5.9 6.4c1 .3 1.9.4 2.9.4s1.9-.1 2.9-.4a6.4 6.4 0 0 0 5.9-6.4c0-3.1-1.6-5.9-4.4-7.3-1.4-.7-2.9-1-4.4-1s-3 .3-4.4 1Z"/><path d="M8.7 7.6c-1 1.9-1.5 4-1.5 6.1 0 2.3.5 4.5 1.6 6.4m6.5-12.5c1 1.9 1.5 4 1.5 6.1 0 2.3-.5 4.5-1.6 6.4" fill="none" stroke="#f97f45"/><path fill="#7a3b12" stroke="none" d="M8.6 12.1 9.9 14H7.4Zm6.8 0 1.2 1.9h-2.5Z"/><path fill="#7a3b12" stroke="none" d="M8.3 17.2l1.4-1.1 1.4 1.1 1.4-1.1 1.4 1.1 1.4-1.1 1.2 1.1c-.7 1.1-2 1.8-3.6 1.9-2 .1-3.8-.6-4.6-1.9Z"/>',
  heart:
    '<path fill="#ff9a8a" d="M12 20.6S3.8 15.4 3.8 9.9C3.8 7 6.1 5 8.6 5c1.4 0 2.7.7 3.4 1.8C12.7 5.7 14 5 15.4 5c2.5 0 4.8 2 4.8 4.9 0 5.5-8.2 10.7-8.2 10.7Z"/><path fill="#ef5b4d" d="M12 20.6S5.9 16.8 4.4 12.8c2 1.8 4.6 2.7 7.6 2.7s5.6-.9 7.6-2.7C18.1 16.8 12 20.6 12 20.6Z"/><ellipse cx="8" cy="8.7" rx="1.7" ry="1.1" fill="#ffffff" stroke="none" opacity=".6" transform="rotate(-24 8 8.7)"/>',
  firework:
    '<g fill="none" stroke-width="2.2"><path stroke="#ef5b4d" d="M12 3.4V6.8M7 5.3l1.6 2.2M17 5.3l-1.6 2.2"/><path stroke="#4a90d9" d="M4.6 9.9l2.7-.3M19.4 9.9l-2.7-.3"/><path stroke="#43a85c" d="M6.9 15.3l2-1.7m8.2 1.7-2-1.7"/></g><circle cx="12" cy="11.6" r="1.7" fill="#ffd94d"/><path d="M8.2 21c-.2-2.7.5-4.9 2.1-6.6M15.8 21c.2-2.7-.5-4.9-2.1-6.6M12 21v-4.8" fill="none" stroke="#8b6fe8" stroke-width="1.8"/>',
  sprout:
    '<path fill="#93e28a" d="M12 13.5C12 10.3 9.8 8.3 6.3 8.3c0 3.5 2.1 5.5 5.7 5.2Z"/><path fill="#43a85c" d="M12 11.5c0-3.2 2.2-5.2 5.7-5.2 0 3.5-2.1 5.5-5.7 5.2Z"/><path d="M12 21.5v-8.2" fill="none" stroke="#43a85c" stroke-width="2"/><path d="M5 21.5h14" fill="none" stroke="#a06a35" stroke-width="2"/>',
  lantern:
    '<path d="M9.8 3.5h4.4M12 3.5V6" fill="none"/><rect x="8" y="6" width="8" height="12" rx="2.5" fill="#ffd94d"/><path fill="#ffb020" d="M8 9.8h8v4.4H8Z"/><path fill="#ffffff" stroke="none" d="M12 10.3c.7.7 1.1 1.4 1.1 2.1a1.1 1.1 0 0 1-2.2 0c0-.7.4-1.4 1.1-2.1Z"/><path d="M10 21h4M12 18v3" fill="none"/>',
  boot: '<rect x="7.8" y="3.2" width="8.4" height="4.6" rx="1.8" fill="#ffffff"/><path fill="#ef5b4d" d="M8.5 7.8h7V12l4.9 3.5c.9.6 1.3 1.5 1.1 2.5-.2 1.1-1.1 1.9-2.3 1.9H8.5Z"/><path fill="#a06a35" d="M8.5 18.4h13c-.3.9-1.1 1.5-2.3 1.5H8.5Z"/>',
  sun: '<g stroke="#f97f45" stroke-width="2.4" fill="none"><path d="M12 2.8v2.2M12 19v2.2M2.8 12h2.2M19 12h2.2M5.2 5.2l1.6 1.6M17.2 17.2l1.6 1.6M18.8 5.2l-1.6 1.6M6.8 17.2l-1.6 1.6"/></g><circle cx="12" cy="12" r="4.6" fill="#ffd94d"/><circle cx="10.4" cy="11.4" r=".8" fill="#252147" stroke="none"/><circle cx="13.6" cy="11.4" r=".8" fill="#252147" stroke="none"/><path d="M10.2 13.9c.9.8 2.7.8 3.6 0" fill="none" stroke="#252147" stroke-width="1.2"/>',
  snow: '<g fill="none" stroke="#4a90d9" stroke-width="1.9"><path d="M12 3v18M4.8 8l14.4 8M19.2 8 4.8 16"/><path d="M12 3 9.9 5.1M12 3l2.1 2.1M12 21l-2.1-2.1M12 21l2.1-2.1M4.8 8l2.9-.3M4.8 8l.3 2.9M19.2 16l-2.9.3m2.9-.3-.3-2.9M19.2 8l-2.9-.3M19.2 8l-.3 2.9M4.8 16l2.9.3M4.8 16l.3-2.9"/></g><circle cx="12" cy="12" r="1.4" fill="#8fd0ff"/>',
  cupcake:
    '<path d="M12 4.9c.2-1 .8-1.8 1.7-2.3" fill="none" stroke="#43a85c"/><circle cx="12" cy="3.4" r="1.5" fill="#ef5b4d"/><path fill="#ffc2dd" d="M5 14.2c-1-2.3.3-4.4 2.4-4.9C8 6.9 9.8 5.4 12 5.4s4 1.5 4.6 3.9c2.1.5 3.4 2.6 2.4 4.9Z"/><path fill="#cdbcff" d="M6.2 14.2h11.6l-1.4 6a2 2 0 0 1-2 1.6H9.6a2 2 0 0 1-2-1.6Z"/><path d="M10 16.8v3m4-3v3" fill="none" stroke="#8b6fe8"/><path d="M8.6 9.4l1.2 1m3.4-1.8 1.2 1m1.8 1.6 1.2.9" fill="none" stroke="#f77fb0" stroke-width="1.3"/>',
  weather:
    '<circle cx="7.8" cy="7.8" r="2.9" fill="#ffd94d"/><g fill="none" stroke="#f97f45" stroke-width="1.9"><path d="M7.8 2.6v1.3M2.6 7.8h1.3M4.1 4.1l.9.9M11.5 4.1l-.9.9"/></g><path fill="#dbe4f0" d="M9.8 20.5h8.7a4.1 4.1 0 0 0 .8-8.1 5.8 5.8 0 0 0-11.3 1.3 4 4 0 0 0 1.8 6.8Z"/><path fill="#b9cbe4" d="M8.9 17.6c.5 1.4 1.7 2.5 3.2 2.9h6.4c1.3-.1 2.4-.8 3-1.9-2.1 1-4.6 1.5-7.2 1.4-2-.1-3.9-.9-5.4-2.4Z"/>',
};
/** @param {string} key @param {number} [size] @returns {string} inline colored SVG markup */
export const colorIcon = (key, size) => colorSvg(colorIcons[key], 'c-' + key, size);
/** Mini icon per topic, keyed by the language-independent catalog taxon id. @type {Record<string, string>} */
export const topicIcons = {
  dinosaurier: 'dino',
  bauernhof: 'barn',
  haustiere: 'paw',
  meerestiere: 'fish',
  wildtiere: 'lion',
  autos: 'car',
  baufahrzeuge: 'crane',
  einsatzfahrzeuge: 'ambulance',
  verkehrsmittel: 'bus',
  buchstaben: 'letter',
  tierwissen: 'owl',
  blockwelt: 'cube',
  kirche: 'church',
  farben: 'palette',
  ausschneiden: 'scissors',
  alltag: 'house',
  maerchen: 'castle',
  blumen: 'flower',
  obst: 'apple',
  deutschland: 'flag',
  lebensraeume: 'peaks',
  berufe: 'briefcase',
  'zahlen-lernen': 'abacus',
  lesen: 'book',
  weltraum: 'rocket',
  sport: 'ball',
  gemuese: 'carrot',
  babys: 'pacifier',
  tanzen: 'note',
  drachen: 'dragon',
  menschen: 'person',
  einhoerner: 'unicorn',
  advent: 'candle',
  herbst: 'leaf',
  schulanfang: 'backpack',
  fasching: 'mask',
  weihnachten: 'pine',
  ostern: 'egg',
  halloween: 'pumpkin',
  muttertag: 'heart',
  silvester: 'firework',
  fruehling: 'sprout',
  'sankt-martin': 'lantern',
  nikolaus: 'boot',
  sommer: 'sun',
  winter: 'snow',
  'kuchen-suesses': 'cupcake',
  wetter: 'weather',
};
/** Colored directory icon for a taxon id, rendered at 26px in the topic chip. @param {string} id @returns {string} */
export const topicIcon = (id) => colorIcon(topicIcons[id], 26);

/** @param {string} s @returns {string} HTML-escaped text */
export const esc = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (x) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[x],
  );

export const LIMIT = 5;
export const INITIAL = 12;
export const STEP = 24;
export const root = (lang) => (lang === 'en' ? '/en/' : '/');
/** @param {'de'|'en'} lang @param {string} id @returns {string} */
export const detailPath = (lang, id) => root(lang) + 'detail?id=' + encodeURIComponent(id);
/** @param {URL} url @param {number} count @returns {number} One-based sheet number. */
export function detailPage(url, count) {
  const legacy = url.searchParams.getAll('page');
  const selected = /^#p([1-9]\d*)$/.exec(url.hash)?.[1] ?? (legacy.length === 1 ? legacy[0] : '');
  return /^[1-9]\d*$/.test(selected) && Number(selected) <= count ? Number(selected) : 1;
}
/** Share just the active sheet, without any unrelated query parameters.
 * @param {string} origin @param {'de'|'en'} lang @param {string} id @param {number} page */
export function pictureLink(origin, lang, id, page) {
  const url = new URL(detailPath(lang, id), origin);
  if (page > 1) url.hash = 'p' + page;
  return url.href;
}
/** @param {'de'|'en'} lang @returns {(de: string, en: string) => string} */
export const translate = (lang) => (de, en) => (lang === 'en' ? en : de);

/** @param {'de'|'en'} lang @returns {object} UI label bundle for the language */
export function labels(lang) {
  const t = translate(lang);
  return {
    age: (range) => t(range.replace('-', '–') + ' Jahre', 'Ages ' + range.replace('-', '–')),
    level: (key) =>
      ({
        easy: t('Einfach', 'Easy'),
        normal: t('Mittel', 'Medium'),
        detailed: t('Detailliert', 'Detailed'),
      })[key],
    count: (n) => (n === 1 ? t('1 Seite', '1 page') : n + t(' Seiten', ' pages')),
    results: (n) => n + t(' Treffer', n === 1 ? ' result' : ' results'),
    page: (n) => t('Seite ', 'Page ') + n,
    save: (active) =>
      active
        ? t('Aus der Sammlung entfernen', 'Remove from collection')
        : t('Zur Sammlung hinzufügen', 'Add to collection'),
  };
}

/** @param {'de'|'en'} lang @param {{ id: string, title: string, n: number }} item @param {string} [kind] @returns {string} */
export function saveButton(lang, item, kind = '') {
  const label = labels(lang).save(false);
  return `<button type="button" class="save ${kind}" data-save="${item.id}" data-title="${esc(item.title)}"
    data-count="${item.n}" title="${label}" aria-pressed="false" aria-label="${label} · ${esc(item.title)}">
    ${ico('bookmark', 21)}${kind === 'saveLong' ? `<span>${label}</span>` : ''}</button>`;
}

/** @param {'de'|'en'} lang @param {object} item @param {number} [index] @returns {string} gallery card HTML */
export function card(lang, item, index = 99) {
  const { age, level, count } = labels(lang);
  const title = esc(item.title);
  const alt = translate(lang)('Malvorlage', 'Coloring sheet') + ' – ' + title;
  return `<article class="card">
    <a class="cardLink" href="${detailPath(lang, item.id)}">
      <div class="picture">
        ${item.n > 1 ? `<span class="badge">${ico('page', 15)}${count(item.n)}</span>` : ''}
        <img loading="${index < 4 ? 'eager' : 'lazy'}" decoding="async" src="${item.thumb}" alt="${alt}" aria-hidden="true" width="420" height="594">
      </div>
      <div class="cardText"><h3>${title}</h3>
        <span class="cardinfo"><span>${age(item.age)}</span><i></i><span>${level(item.level)}</span></span>
      </div>
    </a>${saveButton(lang, item)}
  </article>`;
}

// Ignore short drags and vertical scrolling. Tapping the page buttons always works.
export function swipePage(current, count, dx, dy) {
  if (Math.abs(dx) < 44 || Math.abs(dx) < Math.abs(dy) * 1.6) return current;
  return Math.max(0, Math.min(count - 1, current + (dx < 0 ? 1 : -1)));
}

// A collection holds paper sheets, never a count of the activities they came from.
/** @param {{ id: string, n: number }} item @returns {string[]} one key per physical sheet */
export function sheetKeys(item) {
  return Array.from({ length: item.n }, (_, i) => item.id + '.' + i);
}

/** @param {string[]} selection @param {{ id: string, n: number }} item @returns {string[] | null} null when the change would exceed the sheet limit */
export function changeSelection(selection, item) {
  const group = sheetKeys(item);
  const rest = selection.filter((k) => !group.includes(k));
  if (rest.length < selection.length) return rest;
  return selection.length + group.length <= LIMIT ? selection.concat(group) : null;
}

/** @param {string[]} selection @param {number} index @param {number} step @returns {string[]} */
export function move(selection, index, step) {
  const copy = [...selection];
  const to = index + step;
  if (index >= 0 && index < copy.length && to >= 0 && to < copy.length) {
    [copy[index], copy[to]] = [copy[to], copy[index]];
  }
  return copy;
}

/** @param {string} text @returns {string} search-normalized text (umlaut transliteration) */
export function normalize(text) {
  return text
    .toLowerCase()
    .replace(/ä|ae/g, 'a')
    .replace(/ö|oe/g, 'o')
    .replace(/ü|ue/g, 'u')
    .replace(/ß/g, 'ss')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/[^\p{L}\d]+/gu, ' ')
    .trim();
}

/** @param {object[]} items @param {{ group?: string, age?: string, level?: string, q?: string }} filters @returns {object[]} */
export function queryItems(items, { group, age, level, q }) {
  const terms = normalize(q || '')
    .split(' ')
    .filter(Boolean);
  return items.filter(
    (x) =>
      (!group || x.groups.includes(group)) &&
      (!age || x.age === age) &&
      (!level || x.level === level) &&
      terms.every((term) => (term.length < 3 ? x.words.split(' ').includes(term) : x.words.includes(term))),
  );
}

// Rebuild local paths from checked segments before assigning a URL property.
// Never turn unrestricted text from a page payload into a navigation target.
/** @param {string} value @param {string} role @param {string} [expectedId] @returns {string} */
export function mediaPath(value, role, expectedId) {
  if (typeof value !== 'string' || value.length > 200) throw Error('Invalid media reference');
  const match =
    /^\/media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/((thumb|preview|print)(?:[.-][a-z0-9-]+)?\.(png|webp))$/.exec(
      value,
    );
  if (
    !match ||
    match[1].length > 80 ||
    (expectedId !== undefined && match[1] !== expectedId) ||
    match[3] !== role ||
    match[4] !== (role === 'print' ? 'png' : 'webp')
  ) {
    throw Error('Invalid local media path');
  }
  return '/media/' + encodeURIComponent(match[1]) + '/' + encodeURIComponent(match[2]);
}

/** @param {string} value @returns {string} */
export function topicPath(value) {
  if (value === '/' || value === '/en/') return value === '/' ? '/' : '/en/';
  const match = typeof value === 'string' && /^\/(en\/)?([a-z0-9]+(?:-[a-z0-9]+)*)$/.exec(value);
  if (!match) throw Error('Invalid topic route');
  return (match[1] ? '/en/' : '/') + encodeURIComponent(match[2]);
}

// Error reporting keeps the legacy detail page contract: the same reason
// values and wording as detail.html (English from tools/en.json) and the
// same POST /api/report exchange as js/report.js.
/** @type {{ value: string, de: string, en: string }[]} */
export const reportReasons = [
  { value: 'print', de: 'Drucken funktioniert nicht', en: 'Printing does not work' },
  { value: 'image', de: 'Bild ist abgeschnitten oder fehlerhaft', en: 'The image is cropped or incorrect' },
  { value: 'craft', de: 'Ausschneiden/Kleben passt nicht', en: 'The cut and paste pieces do not fit' },
  { value: 'wrong', de: 'Falsche oder unpassende Vorlage', en: 'Wrong or inappropriate coloring page' },
  { value: 'other', de: 'Anderer Fehler', en: 'Another problem' },
];

/** @param {'de'|'en'} lang @returns {string} report form HTML for the detail dialog */
export function reportForm(lang) {
  const t = translate(lang);
  return `<form data-report-form autocomplete="off"><fieldset class="reportReasons">
    <legend>${t('Was ist das Problem?', 'What went wrong?')}</legend>
    ${reportReasons
      .map(
        (reason, index) =>
          `<label><input type="radio" name="reason" value="${reason.value}"${index === 0 ? ' required' : ''}><span>${esc(t(reason.de, reason.en))}</span></label>`,
      )
      .join('\n    ')}
    </fieldset>
    <p class="reportText" data-report-text hidden>
      <label>${t('Was genau ist das Problem? (optional)', 'What exactly is the problem? (optional)')}
        <textarea name="text" rows="3" maxlength="200" aria-describedby="report-note report-count"></textarea>
      </label>
      <span class="reportHint">
        <span id="report-note">${t('Bitte keine persönlichen Daten angeben.', 'Please leave out personal information.')}</span>
        <span id="report-count">0 / 200</span>
      </span>
    </p>
    <p class="reportStatus" data-report-form-status role="status" aria-live="polite"></p>
    <button type="submit" class="primary" data-report-submit>${t('Melden', 'Report')}</button>
  </form>`;
}

/** @param {string} origin @param {boolean} preview */
export function canSendReport(origin, preview) {
  return !preview && ['https://ausmalwiese.de', 'https://www.ausmalwiese.de'].includes(origin);
}

/** @param {'de'|'en'} lang @returns {{ success: string, error: string }} status lines after a report attempt */
export function reportMessages(lang) {
  const t = translate(lang);
  return {
    success: t('✓ Danke! Deine Meldung wurde gesendet.', '✓ Thank you! Your report was sent.'),
    error: t(
      'Die Meldung konnte nicht gesendet werden. Bitte versuche es später erneut.',
      'Could not send your report. Please try again later.',
    ),
  };
}

/**
 * POST one report exactly like the legacy client; true only when the
 * endpoint answers ok with { ok: true }, false on every failure.
 * @param {(url: string, init: object) => Promise<{ ok: boolean, json: () => Promise<any> }>} send
 * @param {string} id @param {number} page @param {string} reason
 * @param {string} [text] free-text note for the "other" reason; included
 * only when non-empty after trimming, so every other payload stays
 * identical to the legacy one. @returns {Promise<boolean>}
 */
export async function sendReport(send, id, page, reason, text) {
  const note = reason === 'other' && typeof text === 'string' ? text.trim() : '';
  const payload = note ? { id, page, reason, text: note } : { id, page, reason };
  try {
    const response = await send('/api/report', {
      method: 'POST',
      headers: { 'content-type': 'application/json', accept: 'application/json' },
      credentials: 'same-origin',
      cache: 'no-store',
      redirect: 'error',
      referrerPolicy: 'origin',
      signal: AbortSignal.timeout(20000),
      body: JSON.stringify(payload),
    });
    const result = await response.json().catch(() => null);
    return Boolean(response.ok && result?.ok === true);
  } catch {
    return false;
  }
}
