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
/** Compact directory icon for a taxon id; size and stroke styling live in .topicIco CSS. @param {string} id @returns {string} */
export const topicIcon = (id) =>
  '<svg viewBox="0 0 24 24" aria-hidden="true">' + (icons[topicIcons[id]] ?? '') + '</svg>';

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
