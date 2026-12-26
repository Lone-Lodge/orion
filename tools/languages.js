// Writes orbs/language/assets/languages.txt: how each language counts, and how it writes
// numbers and dates. The facts are Unicode's own (CLDR): the plural rules from the npm
// package cldr-core, and the rest from the Intl that is in node.
//
//   npm pack cldr-core@48.0.0 && tar xzf cldr-core-*.tgz     (the version of node's own, `process.versions.cldr`)
//   node tools/languages.js package/supplemental/plurals.json
//
// With `check` first it writes, for the tests, what Intl answers for a row of numbers.
const fs = require('fs');
const tags = ('sv en da nb nn fi is et lv lt de nl fr es pt it ca pl cs sk sl hr sr bs hu ro bg mk el sq ' +
  'ru uk be tr az kk ka hy he ar fa ur id ms vi th ja ko zh zh-Hant fil sw cy ga eu gl af').split(' ');
const names = ['zero', 'one', 'two', 'few', 'many', 'other'];

if (process.argv[2] === 'check') {
  const tried = ['0', '1', '2', '3', '4', '5', '7', '11', '12', '14', '19', '21', '22', '25', '71', '100', '101', '102', '103', '111', '1000', '1000000', '0.5', '1.0', '1.5', '2.1', '10.11'];
  console.log(tried.join(' '));
  for (const t of tags) {
    const said = tried.map(n => {
      const d = (n.split('.')[1] || '').length;
      return new Intl.PluralRules(t, { minimumFractionDigits: d, maximumFractionDigits: d }).select(Number(n));
    });
    console.log(t + ' ' + said.map(s => names.indexOf(s)).join(''));
  }
  process.exit(0);
}

const rules = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).supplemental['plurals-type-cardinal'];
const day = (y, m, d) => Date.UTC(y, m, d, 13, 5);
// A date as a pattern: D, DD, M, MM, Y and YY for the numbers, MMMM for the name of the month.
function pattern(t, how) {
  return new Intl.DateTimeFormat(t, { ...how, calendar: 'gregory', timeZone: 'UTC' }).formatToParts(day(2026, 2, 5)).map(p => {
    if (p.type === 'day') return '{' + (p.value.length > 1 ? 'DD' : 'D') + '}';
    if (p.type === 'year') return '{' + (p.value.length > 2 ? 'Y' : 'YY') + '}';
    if (p.type === 'month') return /^\p{Nd}+$/u.test(p.value) ? '{' + (p.value.length > 1 ? 'MM' : 'M') + '}' : '{MMMM}';
    if (p.type === 'hour') return '{' + (p.value.length > 1 ? 'hh' : 'h') + '}';
    if (p.type === 'minute') return '{mm}';
    if (p.type === 'dayPeriod') return '{half}';
    return p.value;
  }).join('');
}
const out = ['# Made by tools/languages.js from Unicode CLDR ' + process.versions.cldr + ' (Unicode License). Do not change it by hand.',
  '# tag, direction, first digit, decimal sign, thousands sign, least digits before it, minus, percent, long date, short date, time, halves of the day, months, weekdays, plurals'];
for (const t of tags) {
  const n = x => new Intl.NumberFormat(t).formatToParts(x);
  const part = (parts, type) => (parts.find(p => p.type === type) || { value: '' }).value;
  const zero = new Intl.NumberFormat(t).format(0);
  const months = [], days = [], halves = [];
  for (let m = 0; m < 12; m++) months.push(new Intl.DateTimeFormat(t, { dateStyle: 'long', calendar: 'gregory', timeZone: 'UTC' }).formatToParts(day(2026, m, 5)).find(p => p.type === 'month').value);
  for (let d = 0; d < 7; d++) days.push(new Intl.DateTimeFormat(t, { weekday: 'long', timeZone: 'UTC' }).format(day(2026, 5, 1 + d)));
  for (const h of [3, 15]) halves.push(part(new Intl.DateTimeFormat(t, { timeStyle: 'short', timeZone: 'UTC' }).formatToParts(Date.UTC(2026, 0, 1, h)), 'dayPeriod'));
  const share = new Intl.NumberFormat(t, { style: 'percent' }).formatToParts(0.5).map(p => p.type === 'integer' ? '{n}' : p.value).join('');
  const base = rules[t] || rules[t.split('-')[0]];
  const plurals = Object.entries(base).map(([k, v]) => [k.slice(17), v.split('@')[0].trim()]).filter(([k]) => k !== 'other').map(([k, v]) => k + ': ' + v).join('; ');
  const row = [t, new Intl.Locale(t).getTextInfo ? new Intl.Locale(t).getTextInfo().direction : new Intl.Locale(t).textInfo.direction, zero, part(n(1.5), 'decimal'), part(n(1234567), 'group'),
    n(1234).some(p => p.type === 'group') ? '4' : '5', part(n(-1), 'minusSign').replace(/[\u200e\u200f\u061c]/g, ''), share, pattern(t, { dateStyle: 'long' }), pattern(t, { dateStyle: 'short' }), pattern(t, { timeStyle: 'short' }),
    halves.join(','), months.join(','), days.join(','), plurals];
  if (row.some(c => c.includes('|'))) throw new Error(t);
  out.push(row.join('|'));
}
fs.writeFileSync('orbs/language/assets/languages.txt', out.join('\n') + '\n');
