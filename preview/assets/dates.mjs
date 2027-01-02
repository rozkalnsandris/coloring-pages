// Same Berlin dates and seasonal rules as js/calendar.js. Shared by pre-rendering and the client.
/** @param {Date} [instant] @returns {object} Berlin calendar day parts */
export function berlinToday(instant = new Date()) {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Europe/Berlin',
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
  }).formatToParts(instant);
  const value = (type) => Number(parts.find((part) => part.type === type).value);
  return { year: value('year'), month: value('month'), day: value('day') };
}

function easterUtc(year) {
  const a = year % 19,
    b = Math.floor(year / 100),
    c = year % 100;
  const d = Math.floor(b / 4),
    e = b % 4,
    f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4),
    k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const month = Math.floor((h + l - 7 * m + 114) / 31);
  const day = ((h + l - 7 * m + 114) % 31) + 1;
  return new Date(Date.UTC(year, month - 1, day));
}

function utcMidnight(year, month, day) {
  return new Date(Date.UTC(year, month - 1, day));
}

function addUtcDays(date, days) {
  const next = new Date(date);
  next.setUTCDate(next.getUTCDate() + days);
  return next;
}

function nthSundayOfMonth(year, month, n) {
  const first = utcMidnight(year, month, 1);
  const offset = (7 - first.getUTCDay()) % 7;
  return addUtcDays(first, offset + (n - 1) * 7);
}

function firstAdvent(year) {
  const start = utcMidnight(year, 11, 27);
  return addUtcDays(start, (7 - start.getUTCDay()) % 7);
}

const ADVENT_NAMES = ['1. Advent', '2. Advent', '3. Advent', '4. Advent'];

function occasionsForYear(year) {
  const easter = easterUtc(year);
  const advent = firstAdvent(year);
  const list = [
    { name: 'Neujahr', topic: 'silvester', date: utcMidnight(year, 1, 1) },
    { name: 'Valentinstag', topic: 'blumen', date: utcMidnight(year, 2, 14) },
    { name: 'Rosenmontag', topic: 'fasching', date: addUtcDays(easter, -48) },
    { name: 'Karfreitag', topic: 'ostern', date: addUtcDays(easter, -2) },
    { name: 'Ostern', topic: 'ostern', date: easter },
    { name: 'Ostermontag', topic: 'ostern', date: addUtcDays(easter, 1) },
    { name: 'Muttertag', topic: 'muttertag', date: nthSundayOfMonth(year, 5, 2) },
    { name: 'Christi Himmelfahrt', topic: 'fruehling', date: addUtcDays(easter, 39) },
    { name: 'Pfingsten', topic: 'fruehling', date: addUtcDays(easter, 49) },
    { name: 'Kindertag', topic: 'sommer', date: utcMidnight(year, 6, 1) },
    { name: 'Erntedankfest', topic: 'herbst', date: nthSundayOfMonth(year, 10, 1) },
    { name: 'Halloween', topic: 'halloween', date: utcMidnight(year, 10, 31) },
    { name: 'St. Martin', topic: 'sankt-martin', date: utcMidnight(year, 11, 11) },
    { name: 'Nikolaus', topic: 'nikolaus', date: utcMidnight(year, 12, 6) },
    { name: 'Weihnachten', topic: 'weihnachten', date: utcMidnight(year, 12, 24) },
    { name: 'Silvester', topic: 'silvester', date: utcMidnight(year, 12, 31) },
  ];
  for (let i = 0; i < 4; i += 1) {
    list.push({ name: ADVENT_NAMES[i], topic: 'advent', date: addUtcDays(advent, i * 7) });
  }
  return list;
}

// Editorial windows, in calendar days before and after each occasion.
// This uses the same Berlin day and movable feasts as the calendar.
const windows = new Map([
  ['Rosenmontag', [14, 1]],
  ['Valentinstag', [4, 0]],
  ['Ostern', [14, 1]],
  ['Muttertag', [7, 0]],
  ['Halloween', [14, 0]],
  ['St. Martin', [10, 0]],
  ['Nikolaus', [4, 0]],
  ['Weihnachten', [14, 2]],
  ['1. Advent', [7, 14]],
  ['Silvester', [4, 0]],
]);

// Outside holiday windows, pair the season with a suitable activity.
const companions = {
  winter: 'ausschneiden',
  fruehling: 'blumen',
  sommer: 'sport',
  herbst: 'wetter',
};

/** @param {Date} [instant] @returns {string[]} First two choices and a fallback for missing holiday art. */
export function seasonalTopics(instant = new Date()) {
  const { year, month, day } = berlinToday(instant);
  const today = utcMidnight(year, month, day);
  const dates = occasionsForYear(year);
  const season = ['winter', 'fruehling', 'sommer', 'herbst'][Math.floor((month % 12) / 3)];
  const pair = [season, companions[season]];
  for (const [name, [lead, after]] of windows) {
    const event = dates.find((item) => item.name === name);
    if (today >= addUtcDays(event.date, -lead) && today <= addUtcDays(event.date, after))
      return [event.topic, ...pair];
  }
  return pair;
}

const english = {
  Neujahr: 'New Year’s Day',
  Valentinstag: 'Valentine’s Day',
  Rosenmontag: 'Carnival Monday',
  Karfreitag: 'Good Friday',
  Ostern: 'Easter',
  Ostermontag: 'Easter Monday',
  Muttertag: 'Mother’s Day',
  'Christi Himmelfahrt': 'Ascension Day',
  Pfingsten: 'Pentecost',
  Kindertag: 'Children’s Day',
  Erntedankfest: 'Harvest Festival',
  Halloween: 'Halloween',
  'St. Martin': 'St. Martin’s Day',
  Nikolaus: 'St. Nicholas Day',
  Weihnachten: 'Christmas Eve',
  Silvester: 'New Year’s Eve',
  '1. Advent': 'First Sunday of Advent',
  '2. Advent': 'Second Sunday of Advent',
  '3. Advent': 'Third Sunday of Advent',
  '4. Advent': 'Fourth Sunday of Advent',
};

/** @param {string} lang @param {Date} [instant] @returns {{year: number, month: number, next: Array<{topic: string, date: string, label: string, name: string}>, moving: Record<string, number>}} */
export function schedule(lang, instant = new Date()) {
  const { year, month, day } = berlinToday(instant);
  const today = utcMidnight(year, month, day);
  const format = new Intl.DateTimeFormat(lang, { month: 'short', day: 'numeric', timeZone: 'UTC' });
  const dates = occasionsForYear(year);
  const moving = Object.fromEntries(
    ['Rosenmontag', 'Ostern'].map((name) => {
      const event = dates.find((d) => d.name === name);
      return [event.topic, event.date.getUTCMonth() + 1];
    }),
  );
  const next = [...dates, ...occasionsForYear(year + 1)]
    .filter((x) => x.date >= today)
    .sort((a, b) => a.date.getTime() - b.date.getTime())
    .slice(0, 3)
    .map((d) => ({
      topic: d.topic,
      date: d.date.toISOString().slice(0, 10),
      label: format.format(d.date),
      name: lang === 'de' ? d.name : english[d.name],
    }));
  return { year, month, next, moving };
}

/** @param {string} lang @param {number} n @returns {string} */
export function monthName(lang, n) {
  return new Intl.DateTimeFormat(lang, { month: 'long', timeZone: 'UTC' }).format(Date.UTC(2020, n - 1, 1));
}
