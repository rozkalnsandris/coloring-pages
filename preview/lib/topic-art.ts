// Original Ausmalwiese illustrations. Module-level SVG fragments are used
// by the static renderer only. All paths share a 40-unit grid, a rounded
// outline, a light from the upper left and the same small set of inks.
const ink = '#463154';
const berry = '#9b3566';
const rust = '#a94729';
const honey = '#ab5b16';
const teal = '#176354';
const navy = '#314783';
const plum = '#593788';
const cream = '#fff4d4';
const pink = '#ff99c0';
const coral = '#ff7069';
const orange = '#ff9d4c';
const gold = '#ffcf50';
const mint = '#73dda0';
const sky = '#76c9fe';
const violet = '#b79aff';
const white = '#fff';

const shape = (fill: string, d: string) => '<path fill="' + fill + '" d="' + d + '"/>';
const paint = (fill: string, d: string) =>
  '<path stroke="none" fill="' + fill + '" d="' + d + '"/>';
const line = (d: string, stroke?: string, width?: number) =>
  '<path' + (stroke ? ' stroke="' + stroke + '"' : '') +
  (width ? ' stroke-width="' + width + '"' : '') + ' d="' + d + '"/>';
const disc = (x: number, y: number, r: number, fill: string) =>
  '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + fill + '"/>';
const dot = (x: number, y: number, r: number, fill = ink) =>
  '<circle stroke="none" cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + fill + '"/>';
const box = (x: number, y: number, w: number, h: number, r: number, fill: string) =>
  '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + r +
  '" fill="' + fill + '"/>';
const eye = (x: number, y: number) => dot(x, y, 2.2) + dot(x - .6, y - .7, .8, white);
const wheel = (x: number, y: number) => disc(x, y, 4.6, '#52608d') + dot(x, y, 2, '#dff4ff');
const sparkle = (x: number, y: number, color = gold) =>
  paint(color, 'M' + x + ' ' + (y - 4) + 'q.6 3.4 4 4-3.4.6-4 4-.6-3.4-4-4 3.4-.6 4-4Z');

// The first value in each tuple is the outline. Interior shapes inherit it.
type Picture = readonly [outline: string, art: string];
export const topicIcons: Record<string, Picture> = {
  bauernhof: [rust,
    shape(coral, 'M5 18 10 9 20 4l10 5 5 9v16H5Z') +
    paint('#ec4f51', 'M6 22 20 9l14 13v-4L20 6 6 18Z') +
    shape('#79619d', 'M2 17 9 7 20 2l11 5 7 10-4 2-6-9-8-3-8 3-6 9Z') +
    box(13, 20, 14, 14, 1, cream) + line('m15 22 10 10m0-10L15 32', '#c35536', 2.5) +
    dot(20, 14, 3, cream) + line('M3 35h34', teal, 2.5)],
  dinosaurier: [teal,
    shape(gold, 'M4 29 2 22l6-1-3-7 7-1-1-7 8 2 3 12Z') +
    shape(mint, 'M5 34c4-7 2-17 8-24 5-7 18-7 22 1 4 8-1 14-9 14l-6-1q-2 6 1 10-8 4-16 0Z') +
    paint('#ffedac', 'M14 35q-1-7 5-12-2 8 .5 11Z') +
    line('M14 14q2-6 9-6', '#d2ffbc', 2.6) + eye(23, 14) + dot(32, 16, 1.1) +
    dot(18, 19, 2.6, '#ffab92') + line('M24 19q3 4 7 1', teal, 1.8) +
    dot(11, 27, 1.8, '#2da37c')],
  haustiere: [rust,
    shape(orange, 'M7 17 6 5q0-3 3-1l9 6h4l9-6q3-2 3 1l-1 12q5 6 1 13c-5 8-23 8-28 0q-4-7 1-13Z') +
    paint('#ffbdaf', 'm9 8 5 4-4 3Zm22 0-5 4 4 3Z') +
    paint(cream, 'M6 26q6-5 14 0 8-5 14 0 0 9-14 9T6 26Z') +
    line('m17 11 1 3m5-3-1 3', rust, 2.3) + eye(13, 21) + eye(27, 21) +
    paint(berry, 'M17 24q3-2 6 0l-3 3Z') + line('M15 28q3 3 5-1 2 4 5 1M9 25l-6-1m6 5-6 1m28-5 6-1m-6 5 6 1', ink, 1.6)],
  meerestiere: [navy,
    shape('#49ced9', 'M25 21q6-8 11-9 2 5-1 10 3 5 1 10-5-1-11-9Z') +
    shape(orange, 'M11 16Q12 6 24 6l-2 11Zm2 13q6 8 13 5l-3-7Z') +
    shape(sky, 'M3 22C6 8 24 8 30 22 24 36 6 36 3 22Z') +
    paint('#c5f4ff', 'M5 24q11 6 23-2-9 16-23 2Z') +
    line('M20 14q6 8 0 16', teal, 2.2) + eye(12, 19.5) +
    line('M7 24q3 3 6 0', navy, 1.6) + dot(5, 10, 2, '#75d9f9') + dot(2.5, 4, 1.4, sky)],
  wildtiere: [rust,
    shape('#ff8946', 'M14 6q6-8 12 0 10-2 9 8 7 6 0 12 1 10-9 9-6 6-12 0-10 1-9-9-7-6 0-12-1-10 9-8Z') +
    disc(10.5, 12.5, 4.2, gold) + disc(29.5, 12.5, 4.2, gold) +
    disc(20, 21, 12.6, gold) + dot(20, 25.5, 7.1, cream) +
    eye(14, 20) + eye(26, 20) + paint(ink, 'M16.5 23q3.5-2 7 0L20 27Z') +
    line('M16 27q2 3 4-.5 2 3.5 4 .5', ink, 1.5)],
  autos: [ink,
    shape(coral, 'M3 26v-5q0-4 5-5l4-6q2-3 5-3h6q4 0 6 4l3 6q5 1 5 5v6H6q-3 0-3-2Z') +
    shape('#b0eaff', 'm10 17 5-7h9l5 7Z') + line('M20 10v7') +
    paint('#d8455f', 'M4 24h32v3H4Z') + line('M5 21h2m26 0h2', cream, 3) +
    wheel(11, 28) + wheel(29, 28)],
  baufahrzeuge: [ink,
    box(3, 26, 26, 9, 4.5, '#66618c') + dot(9, 30.5, 2.1, cream) + dot(23, 30.5, 2.1, cream) +
    shape(gold, 'M4 25v-6l4-2V9q0-2 2-2h9l5 13v5Z') +
    shape('#b1e6ff', 'M11 11h6l3 7h-9Z') + line('M6 6h14', honey, 2.8) +
    shape(orange, 'M21 21 27 5q2-3 4 0l6 18-4 1-5-12-3 12Z') +
    shape(gold, 'M37 21q3 12-10 10l5-9Z') + dot(29, 7, 1.4)],
  einsatzfahrzeuge: [navy,
    box(10, 4, 7, 7, 2, '#5cb7ff') +
    shape(white, 'M3 28V12q0-3 3-3h17v6h7l7 9v5H4Z') +
    paint(coral, 'M4 24h32v4H4Z') + shape('#9ae3ff', 'M23 15h7l6 8H23Z') +
    paint('#297bc6', 'M11 12h4v3h3v4h-3v3h-4v-3H8v-4h3Z') +
    wheel(11, 29) + wheel(30, 29)],
  verkehrsmittel: [ink,
    box(6, 25, 6, 11, 2, '#655581') + box(28, 25, 6, 11, 2, '#655581') +
    box(5, 4, 30, 28, 6, gold) + box(8, 11, 24, 11, 2.5, '#8ad6ff') +
    paint('#e0f9ff', 'm11 21 7-9h5l-7 9Z') + line('M16 8h8M2 16v5m36-5v5') +
    disc(11, 27, 2, white) + disc(29, 27, 2, white) + line('M17 28h6')],
  buchstaben: [navy,
    '<g transform="rotate(10 25 21)">' + box(16, 11, 20, 23, 4, '#ffbe50') +
    line('M23 17v11h4q7 0 2-6 4-5-2-5h-4Zm0 5h6', '#9c4a26', 2.5) + '</g>' +
    '<g transform="rotate(-9 14 17)">' + box(3, 5, 21, 24, 4, sky) +
    line('m8 23 5.5-12L19 23M10 19h7', navy, 2.8) + line('M7 10V9h3', white) + '</g>'],
  alltag: [rust,
    box(26, 6, 6, 14, 1, orange) +
    shape('#ffdf9a', 'M6 17 20 6l14 11v17H6Z') +
    shape(coral, 'M2 17 18 4q2-2 4 0l16 13-3 4L20 9 5 21Z') +
    shape('#9b80e9', 'M11 34V23a4 4 0 0 1 8 0v11Z') + dot(16, 27, 1, white) +
    box(23, 20, 7, 7, 1, '#b8ecff') + line('M4 35h32', teal, 2.3)],
  ausschneiden: [plum,
    shape('#c4defd', 'M10 29 28 4q6 1 1 8L14 30Z') +
    shape('#e0eefc', 'M30 29 12 4q-6 1-1 8l15 18Z') +
    disc(10.5, 29, 6.5, coral) + disc(10.5, 29, 2.8, white) +
    disc(29.5, 29, 6.5, violet) + disc(29.5, 29, 2.8, white) +
    disc(20, 18.5, 2.4, gold)],
  berufe: [ink,
    line('M14 13V8q0-3 3-3h6q3 0 3 3v5', ink, 3) +
    box(4, 11, 32, 23, 4, '#cf8052') +
    shape('#ffbd65', 'M4 17v-2q0-4 4-4h24q4 0 4 4v2q-1 7-16 7T4 17Z') +
    line('M9 15h8', cream, 2.5) + box(16, 20, 8, 8, 2, gold) + dot(20, 24, 1.4)],
  blockwelt: [plum,
    shape('#8c73e4', 'M4 11 20 3l16 8v18L20 37 4 29Z') +
    shape(sky, 'm4 11 16 8v18L4 29Z') + shape('#9be896', 'm4 11 16-8 16 8-16 8Z') +
    paint('#4aa0de', 'm6 22 5 2v5l-5-2Zm7-4 5 2v5l-5-2Z') +
    paint('#c9aaff', 'm23 24 5-2v5l-5 2Zm6-7 5-2v5l-5 2Z') +
    line('m12 11 8-4', '#e7feb1', 2.4)],
  blumen: [berry,
    line('M19 21q4 9 0 16', teal, 2.5) +
    shape(mint, 'M20 35Q8 36 6 26q11 0 14 9Zm1-3q3-10 14-9-3 10-14 9Z') +
    shape(pink, 'M14 10a6 6 0 0 1 12 0c8-1 10 9 2 11 4 8-5 12-8 5-4 7-13 3-9-5-8-2-6-12 3-11Z') +
    disc(20, 16, 5.6, gold) + dot(18.5, 14.5, 1.8, cream)],
  deutschland: [ink,
    line('M7 36V7', ink, 3) +
    shape('#34314a', 'M7 8c9-7 19 6 29-1v20c-10 7-20-6-29 1Z') +
    paint('#ff565d', 'M8 14c9-6 18 6 27 1v12c-9 5-18-7-27-1Z') +
    paint(gold, 'M8 21c9-6 18 6 27 1v4.5c-9 5-18-6.5-27-.5Z') +
    disc(7, 5, 3, gold)],
  farben: [rust,
    shape('#ffdaa1', 'M4 19C6 3 26-1 35 13c5 9-1 15-9 13-5-1-6 1-5 5 3 10-20 5-17-12Z') +
    disc(12.5, 25, 3, white) + dot(11, 16, 3.2, '#ff625d') +
    dot(18.5, 11, 3.2, '#a278f8') + dot(27, 12.5, 3.2, '#4fa6fb') +
    dot(30.5, 20, 3, '#38c98b')],
  gemuese: [rust,
    '<g stroke="' + teal + '">' +
    shape(mint, 'M21 13Q18 2 23 3q4 1 3 7 6-10 9-6 2 4-6 9 10-1 8 4-2 4-12 1Z') + '</g>' +
    shape(orange, 'M4 32C7 20 14 8 21 11q12 4 7 13C24 30 0 42 4 32Z') +
    paint('#ffbf56', 'M5 33q7-19 15-19 3 1 0 3-7 5-15 16Z') +
    line('m12 16 5 4m5 7-3-3m-12 2 3 2')],
  kirche: [ink,
    line('M19 2v8m-3-5h6', honey, 2.4) +
    shape(cream, 'M11 35V17h16v4l8 6v8Z') + shape('#ffb359', 'M3 35v-8l8-6v14Z') +
    shape(coral, 'm8 18 11-10 11 10Zm19 2 10 7h-3l-7-4ZM2 27l9-7v4l-6 3Z') +
    disc(19, 22, 2.5, sky) + shape(violet, 'M15 35v-4a4 4 0 0 1 8 0v4Z') +
    line('M3 36h34', teal, 2.2)],
  lebensraeume: [navy,
    dot(30, 9.5, 6.5, gold) + shape('#91b1ec', 'M7 32 22 5l15 27Z') +
    shape(white, 'm15 17 7-12 7 12-5-2-3 4-3-4Z') +
    paint('#61cfaa', 'M10 30q13-9 24-1l1 2H10Z') +
    line('M10 27v8M4 35h32', teal, 2.5) +
    '<g stroke="' + teal + '">' + shape(mint, 'M2 29 7 22H4l6-11 7 11h-4l5 7Z') + '</g>'],
  lesen: [plum,
    shape(violet, 'M3 9q9-2 17 3 8-5 17-3v24q-9-3-17 1-8-4-17-1Z') +
    shape(cream, 'M6 6q8-1 14 4 6-5 14-4v22q-9-1-14 4-5-5-14-4Z') +
    line('M20 10v21M10 14l6 1m-6 5 6 1m8-1 6-1', '#85649b', 1.8) +
    paint(coral, 'M25 8q2-1 6-1v10l-3-2-3 3Z')],
  maerchen: [plum,
    line('M20 14V3') + shape(coral, 'M20 3h9l-3 3 3 3h-9Z') +
    box(9, 17, 22, 18, 1, '#ffb6dc') + shape(violet, 'm12 17 8-8 8 8Z') +
    box(4, 20, 9, 15, 1, '#d3baff') + box(27, 20, 9, 15, 1, '#d3baff') +
    shape('#ff8cbb', 'M2 20 8.5 9 15 20Zm23 0 6.5-11L38 20Z') +
    line('M8.5 24v3m23-3v3') + dot(20, 21, 1.8, plum) +
    shape(gold, 'M16 35v-6a4 4 0 1 1 8 0v6Z')],
  obst: [berry,
    line('M21 16q-1-7-6-11', '#86503d', 2.8) +
    '<g stroke="' + teal + '">' + shape(mint, 'M20 11Q21 2 32 3q-2 10-12 8Z') + '</g>' +
    shape('#ff666c', 'M20 13C8 5 0 19 9 32q5 7 11 3 6 4 11-3C40 19 32 5 20 13Z') +
    line('M11 22q0-5 5-6', '#ffcfbf', 3) + paint('#e4366a', 'M17 33q12-1 16-12-1 13-9 14Z')],
  sport: [navy,
    disc(20, 20, 16.5, white) +
    paint('#d0e6ff', 'M5 23q18 17 30-7 3 15-13 19T5 23Z') +
    line('M20 7v9m-6 3L6 15m20 4 8-4M16 25l-5 7m13-7 5 7', navy, 1.5) +
    paint(navy, 'm20 13 7 5-3 8h-8l-3-8Zm-7-7q7-4 14 0l-7 3ZM5 13l4 2-4 9q-3-4 0-11Zm30 0-4 2 4 9q3-4 0-11ZM7 29l6 1 3 5Zm26 0-6 1-3 5Z')],
  tierwissen: [ink,
    shape('#c5855f', 'M7 14 5 4l10 4q5-2 10 0l10-4-2 10q8 20-13 21Q-1 34 7 14Z') +
    paint(cream, 'M12 25q8-9 16 0-1 9-8 9t-8-9Z') +
    disc(13.5, 17, 6.8, cream) + disc(26.5, 17, 6.8, cream) +
    eye(14, 17) + eye(26, 17) + shape(gold, 'm20 20 3.5 3-3.5 4-3.5-4Z') +
    line('M11 36h5m8 0h5', honey, 2.6)],
  weltraum: [plum,
    shape(coral, 'M16 14Q6 13 4 24l9-1Zm10 10q1 10-10 12l1-9Z') +
    shape(gold, 'M10 25q-5 2-7 12 9-2 12-7Z') +
    shape('#eee6ff', 'M10 23Q17 4 36 4q0 19-19 26Z') +
    shape(coral, 'M25 6q6-2 11-2 0 5-2 11Z') +
    disc(22, 18, 4.1, sky) + dot(21, 17, 1.2, white) + sparkle(9, 6) + sparkle(34, 30, violet)],
  'zahlen-lernen': [plum,
    box(5, 4, 30, 32, 4, '#fff0d4') + line('M6 12h28M6 20h28M6 28h28', '#8e81b2', 1.6) +
    box(9, 9, 5, 6, 2, coral) + box(16, 9, 5, 6, 2, coral) + box(25, 17, 5, 6, 2, sky) +
    box(9, 25, 5, 6, 2, mint) + box(17, 25, 5, 6, 2, mint) + box(24, 25, 5, 6, 2, mint)],
  babys: [ink,
    disc(6, 22, 4, '#ffbe9f') + disc(34, 22, 4, '#ffbe9f') + disc(20, 20, 15, '#ffdab1') +
    line('M23 3q-10-2-9 5t8 3q2-4-3-4', '#91543d', 2.8) +
    eye(13, 20) + eye(27, 20) + dot(10, 25, 2.7, '#ff9885') + dot(30, 25, 2.7, '#ff9885') +
    shape('#68dfd4', 'M15 31q-4-6 5-6t5 6q-5 5-10 0Z') + disc(20, 33, 4.2, '#c0edff')],
  drachen: [plum,
    shape(gold, 'M12 14Q5 12 6 3l8 6Zm16 0q7-2 6-11l-8 6Z') +
    shape(violet, 'M12 14Q6 10 2 12l5 10 6-2Zm16 0q6-4 10-2l-5 10-6-2Z') +
    shape('#91deb0', 'M8 24q-2-8 4-13 8-7 16 0 6 5 4 13l-1 6H9Z') +
    shape(gold, 'm16 8 4-6 4 6-4 4Z') +
    eye(13, 18.5) + eye(27, 18.5) +
    shape('#c4f4bb', 'M20 23c-15-6-18 12 0 13 18-1 15-19 0-13Z') +
    dot(14, 27, 1.5, teal) + dot(26, 27, 1.5, teal) + line('M16 31q4 3 8 0')],
  einhoerner: [berry,
    shape(gold, 'M16 12 7 2l3 13Z') +
    shape('#ffe8f7', 'M12 11 22 5l1 7q9 6 8 21l-14 3q4-6 1-13l-7 5q-6 1-8-5l7-9Z') +
    shape(pink, 'M22 9Q29 5 34 15l-4-1q8 6 7 14l-5-3 2 8q-8 2-11-6t-3-10l-6-1q-5 0-7 3 2-10 12-10Z') +
    shape('#ffe7ff', 'M18 12q-1-6 4-9 4 7 1 11') +
    line('M26 16q0 7 4 10', '#ffe8f2', 2.7) +
    eye(14, 19.3) + dot(7, 23.5, 1.1, berry) + dot(18.5, 22, 1.9, '#ffa2b1') + sparkle(34, 5)],
  menschen: [ink,
    disc(26, 12, 8, '#b8734f') +
    paint('#513552', 'M18 12q0-9 8-9 9 0 8 11l-6-5Z') +
    shape(mint, 'M16 31q0-11 10-11t11 11Z') +
    disc(13, 16, 8.5, '#ffcf9a') +
    paint('#944837', 'M4 17q-1-10 9-10t9 11l-7-6q-3 4-11 5Z') +
    dot(10, 18, 1.2) + dot(16, 18, 1.2) + dot(23, 13, 1.2) + dot(29, 13, 1.2) +
    shape('#a894fa', 'M2 36q1-11 11-11t12 11Z') + line('M11 21q2 2 4 0M25 16q2 2 4 0', ink, 1.3)],
  monster: [plum,
    shape(gold, 'M13 10 10 4l7 3Z') +
    shape(gold, 'M27 10l3-6-7 3Z') +
    disc(20, 22, 12.5, mint) +
    disc(20, 16.5, 6.2, white) +
    dot(20, 16.5, 3.1) + dot(18.9, 15.4, 1.1, white) +
    line('M8 21q-4 3-3 7', plum, 2.6) + line('M32 21q4 3 3 7', plum, 2.6) +
    disc(5, 28.5, 2, mint) + disc(35, 28.5, 2, mint) +
    line('M14 25.5q6 5 12 0', ink, 2) +
    paint(white, 'M17 27.8l1.6 2.6 1.6-2.6Z') +
    paint(white, 'M21.5 27.8l1.6 2.6 1.6-2.6Z') +
    dot(12.5, 21, 1.5, teal) + dot(28, 22.5, 1.2, teal) +
    box(11.5, 33, 7, 3.4, 1.7, coral) + box(21.5, 33, 7, 3.4, 1.7, coral) +
    sparkle(34.5, 6.5)],
  tanzen: [plum,
    shape(violet, 'M12 28V10L33 4v21h-3V12l-15 4v12Z') +
    shape('#ff86b4', 'M15 27c0-6-12-4-12 3 0 8 12 6 12-3Z') +
    shape('#79d9ff', 'M33 23c0-6-12-4-12 3 0 8 12 6 12-3Z') +
    sparkle(5, 13) + sparkle(35, 33, coral)],
  advent: [rust,
    shape(gold, 'M20 2q-9 9-5 13t10 0Q28 10 20 2Z') +
    paint(orange, 'M20 9q-5 8 0 8 5-2 0-8Z') +
    box(12, 18, 16, 17, 3, coral) +
    shape(cream, 'M12 23v-5h16v6q-2 4-4 0v-2q-2-2-3 0v5q-2 3-4 0v-4Z') +
    '<g stroke="' + teal + '">' +
    shape(mint, 'M17 35Q7 38 3 29q9-2 14 6Zm6 0q5-8 14-6-4 9-14 6Z') + '</g>' +
    disc(20, 34, 3.2, '#fc4d66') + sparkle(8, 10) + sparkle(32, 10)],
  fasching: [plum,
    shape('#c7a2ff', 'M3 10q8-2 17 4 9-6 17-4 0 19-10 20-5 0-7-5-2 5-7 5Q3 29 3 10Z') +
    shape(cream, 'M8 16q7 0 9 6-7 3-9-6Zm24 0q-7 0-9 6 7 3 9-6Z') +
    shape(gold, 'm16 13 4-6 4 6-4 6Z') + line('m5 4 3 3m24 0 3-3', '#f34f82', 2.6) +
    dot(11, 34, 2, '#6dd5b7') + dot(30, 34, 2, coral)],
  fruehling: [teal,
    line('M20 34V17', teal, 2.5) +
    shape(mint, 'M20 35Q6 33 4 19q13 2 16 16Zm1-3q3-14 15-14-2 14-15 14Z') +
    '<g stroke="' + berry + '">' +
    shape(pink, 'M10 5q5 1 7 5l3-7 4 7q2-4 6-5 2 16-10 17T10 5Z') +
    paint(coral, 'M11 11q6 8 16 1-2 9-8 9-6 0-8-10Z') + '</g>' + sparkle(35, 7)],
  halloween: [rust,
    shape(mint, 'M17 14Q21 9 16 4l5-2q5 4 0 12Z') +
    shape(orange, 'M13 11q7-5 14 0c13-2 14 22 1 23q-8 4-16 0C0 36-2 9 13 11Z') +
    line('M13 12q-5 3-4 13m18-13q5 3 4 13', '#df652a', 2) +
    paint(ink, 'm10 22 4-6 4 6Zm12 0 4-6 4 6ZM11 25q3 2 6 2v3h4v-3q5 0 8-2-2 7-9 7t-9-7Z') +
    line('M8 15q-3 2-3 7', '#ffdc6b', 2.6)],
  herbst: [rust,
    shape(orange, 'm20 3 5 9 5-3-1 9 8-2-3 7 3 1-11 6 1 4-7-2-7 2 1-4-11-6 3-1-3-7 8 2-1-9 5 3Z') +
    paint('#ffcb5b', 'M19 8v20l-7-14 4 1Z') +
    line('M20 15v22m-9-15 9 6 9-6', rust, 2.2)],
  muttertag: [berry,
    shape('#ff7089', 'M20 35C15 32 3 24 3 14c0-11 12-13 17-5 5-8 17-6 17 5 0 10-12 18-17 21Z') +
    paint('#e54474', 'M9 24q13 8 26-9-2 10-15 19Z') +
    line('M8 15q0-6 6-6', '#ffd6da', 3) + sparkle(26, 16, cream)],
  nikolaus: [berry,
    shape(coral, 'M9 10h17v11l7 3q9 10-5 12l-14-4q-5-2-5-8Z') +
    paint(cream, 'M10 21q9 0 9 11l-7-3-2-3Zm16 13q1-7 6-9 8 9-6 9Z') +
    box(6, 5, 23, 9, 3, white) + sparkle(18, 20, cream) + sparkle(34, 11)],
  ostern: [plum,
    shape('#ffc9de', 'M20 3C10 3-2 35 20 36 42 35 30 3 20 3Z') +
    shape('#ffcf50', 'M8 20q4-4 8 0t8 0q4-4 8 0v7q-4-4-8 0t-8 0q-4-4-8 0Z') +
    dot(16, 13, 2.6, '#9974ec') + dot(24, 13, 2.6, '#9974ec') +
    dot(20, 31, 2.1, '#9974ec') + sparkle(33, 6, '#59d5a5')],
  'sankt-martin': [ink,
    line('M10 12q1-10 10-10t10 10') + box(8, 11, 24, 23, 4, gold) +
    box(6, 9, 28, 5, 2, '#9667db') + box(6, 31, 28, 5, 2, '#9667db') +
    paint('#fff9dc', 'm20 15 2 5 6 .5-4 4 1 5-5-2.5-5 2.5 1-5-4-4 6-.5Z') +
    line('M3 19v5m34-5v5', '#f39729', 2.8)],
  schulanfang: [navy,
    box(14, 3, 12, 8, 3, gold) + box(3, 20, 34, 13, 3, violet) +
    box(7, 7, 26, 29, 8, sky) + line('M12 17q8-11 16 0', '#e4faff', 2.7) +
    box(11, 21, 18, 12, 3, gold) + line('M12 25h16m-4 0v3') + dot(20, 16, 2.5, '#986deb')],
  silvester: [plum,
    line('M20 3v6m0 22v6M3 20h6m22 0h6', '#9364ed', 3.2) +
    line('m8 8 5 5m14 14 5 5M8 32l5-5m14-14 5-5', '#fc646b', 3.2) +
    shape(gold, 'm20 11 3 6 6 1-4.5 4.5 1 6-5.5-3-5.5 3 1-6L11 18l6-1Z') +
    dot(5, 14, 2, '#4fc9bd') + dot(26, 4, 2, orange) + dot(35, 26, 2, '#4fc9bd') + dot(14, 36, 2, orange)],
  sommer: [honey,
    line('M20 2v3m0 30v3M2 20h3m30 0h3M7 7l2 2m22 22 2 2M7 33l2-2M31 9l2-2', '#ff912e', 2.9) +
    disc(20, 20, 12.5, gold) +
    paint(ink, 'M8 16h24l-2 6q-5 3-8-1l-2-3-2 3q-3 4-8 1Z') +
    line('m12 19 2-1m9 2 2-2', white, 1.4) + line('M16 25q4 5 8 0', ink, 2)],
  weihnachten: [teal,
    box(16, 28, 8, 9, 1, '#e78b4b') +
    shape('#6bd598', 'M20 5 32 19h-5l7 7h-5l7 6H4l7-6H6l7-7H8Z') +
    line('M13 18q6 5 14 3', cream, 2.2) +
    dot(14, 26, 2.5, '#ff5463') + dot(26, 28, 2.6, gold) + dot(22, 16, 2, '#fb6c7f') +
    '<g stroke="' + honey + '" stroke-width="1.3">' +
    shape(gold, 'm20 1.5 2.2 4.5 5 .6-3.7 3.5.8 4.9-4.3-2.5-4.3 2.5.8-4.9-3.7-3.5 5-.6Z') + '</g>'],
  winter: [navy,
    '<g stroke="#348dd0" stroke-width="2.8">' +
    line('M20 3v34M5 11l30 18M5 29l30-18M15 6l5 5 5-5M15 34l5-5 5 5M5 17l7-2-2-7m20 24-2-7 7-2M5 23l7 2-2 7M30 8l-2 7 7 2') +
    '</g>' + shape('#98ecff', 'm20 13 6 3.5v7L20 27l-6-3.5v-7Z') + dot(20, 20, 2.5, white)],
  'kuchen-suesses': [berry,
    shape(gold, 'M7 21h26l-4 15H11Z') + line('m14 24 2 8m4-8v8m6-8-2 8', '#d97536', 2.3) +
    shape('#ffa8c6', 'M10 15q0-6 10-7 10 1 10 7 9 2 5 8-4 4-9 0-5 5-11 0-6 4-10 0-4-6 5-8Z') +
    line('M12 16q9 2 15-3', cream, 2.7) + disc(20, 6, 4.2, '#ff5764') +
    dot(19, 5, 1.2, cream) + dot(22, 20, 1.5, '#a35ac1') + dot(10, 20, 1.5, cream)],
  wetter: [navy,
    line('M14 2v3M2 14h2M5 5l2 2m14 0 2-2', '#ff962e', 2.7) +
    '<g stroke="' + honey + '">' + disc(14, 14, 7.5, gold) + '</g>' +
    shape('#caf0ff', 'M11 30c-10-1-8-13 0-13 4-10 18-10 20 1 9 0 8 12 0 12Z') +
    line('M15 19q3-6 9-5', white, 3.2) +
    line('m12 34-1 2m10-2-1 2m10-2-1 2', '#419deb', 3)],
};

const categories: Record<string, Picture> = {
  animals: [rust,
    shape('#ff9560', 'M10 22q4-8 10-7 6-1 10 7 11 11 0 14-4 1-10-2-6 3-10 2-11-3 0-14Z') +
    paint('#ff704f', 'M7 30q4 4 13 0 10 4 13-1 0 9-13 4-13 5-13-3Z') +
    '<g fill="#ffa464">' +
    '<ellipse cx="6" cy="15" rx="3.7" ry="5" transform="rotate(-25 6 15)"/>' +
    '<ellipse cx="15" cy="8" rx="4" ry="5.5" transform="rotate(-12 15 8)"/>' +
    '<ellipse cx="25" cy="8" rx="4" ry="5.5" transform="rotate(12 25 8)"/>' +
    '<ellipse cx="34" cy="15" rx="3.7" ry="5" transform="rotate(25 34 15)"/></g>' +
    line('M13 25q2-4 5-5', '#ffdda2', 2.8)],
  car: [navy,
    shape(sky, 'M4 28v-8l5-12q1-2 5-2h12q4 0 5 2l5 12v8q0 3-3 3H7q-3 0-3-3Z') +
    shape('#dcf7ff', 'm9 17 4-8h14l4 8Z') + line('M20 9v8') +
    line('M9 29v4m22-4v4', navy, 6) +
    box(3, 18, 34, 12, 4, '#74b6ff') +
    disc(10, 23.5, 2.8, cream) + disc(30, 23.5, 2.8, cream) +
    line('M17 25q3 3 6 0')],
  letters: [navy, box(4, 4, 32, 32, 7, '#95d8ff') +
    paint('#69a8f4', 'M5 26q2 4 9 4h13q6 0 8-7v6q0 6-6 6H11q-6 0-6-6Z') +
    line('M12 27l8-16 8 16M15 22h10', navy, 3.8) + line('M9 12q0-4 5-4', white, 2.4)],
  learn: [honey,
    shape(orange, 'M3 9q10-2 17 3 7-5 17-3v25q-8-3-17 1-9-4-17-1Z') +
    shape('#ffdb73', 'M5 6q10-1 15 3 5-4 15-3v24q-8-2-15 2-7-4-15-2Z') +
    line('M20 9v22M10 14l5 1m-5 5 5 1m10-6 5-1m-5 7 5-1', '#a65421', 2.3)],
  crown: [honey,
    shape(gold, 'M7 30 3 10l10 7 7-13 7 13 10-7-4 20Z') +
    paint('#ffac39', 'M7 21q12 6 27-1l-2 9H8Z') +
    box(6, 28, 28, 6, 2, '#ffc363') +
    shape('#ff7876', 'm20 16 4 4-4 5-4-5Z') + line('M11 31h9', cream, 2.3)],
  season: [honey,
    line('M20 2v3m0 30v3M2 20h3m30 0h3M7 7l2 2m22 22 2 2M7 33l2-2M31 9l2-2', '#ef9031', 3.2) +
    disc(20, 20, 11.8, gold) + line('M13 18q2-6 8-6', cream, 2.5) +
    paint('#ffac39', 'M12 26q13 4 18-9 2 9-8 13-6 1-10-4Z')],
  leaf: [teal,
    shape(mint, 'M8 31C2 20 9 8 21 8q9 0 14-5 5 30-21 31Z') +
    paint('#b3f292', 'M10 28C6 18 16 10 23 10q8 0 10-4Z') +
    line('M4 37 28 13M13 28v-9m4 5h9', teal, 2.4)],
};

function render([stroke, body]: Picture, name: string, size: number): string {
  return `<svg class="${name}" width="${size}" height="${size}" viewBox="0 0 40 40" fill="none" stroke="${stroke}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${body}</svg>`;
}

export function topicIcon(id: string): string {
  if (!Object.hasOwn(topicIcons, id)) throw Error('Missing topic illustration: ' + id);
  return render(topicIcons[id], 'cicon i-topic-' + id, 34);
}

// Keep the existing chip classes, and reuse the directory art for the
// shortcuts on the home page and the labels on individual activities.
const shortcuts: Record<string, Picture> = {
  ...categories,
  dino: topicIcons.dinosaurier,
  unicorn: topicIcons.einhoerner,
  winter: topicIcons.winter,
  space: topicIcons.weltraum,
  castle: topicIcons.maerchen,
  craft: topicIcons.ausschneiden,
  sport: topicIcons.sport,
};

export function categoryIcon(key: string, size = 24): string {
  if (!Object.hasOwn(shortcuts, key)) throw Error('Missing category illustration: ' + key);
  return render(shortcuts[key], 'icon i-' + key, size);
}

// One shared, same-origin sheet for the filter and the seasonal shortcut.
// The directory keeps its inline illustrations even without scripting.
export function topicSprite(categoryKeys: Record<string, string>): string {
  const pictures = { ...topicIcons };
  for (const [id, key] of Object.entries(categoryKeys)) {
    if (Object.hasOwn(categories, key)) pictures[id] = categories[key];
  }
  const symbols = Object.entries(pictures).map(([id, [stroke, art]]) =>
    `<symbol id="${id}" viewBox="0 0 40 40"><g fill="none" stroke="${stroke}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">${art}</g></symbol>`,
  );
  return `<svg xmlns="http://www.w3.org/2000/svg">${symbols.join('')}</svg>\n`;
}
