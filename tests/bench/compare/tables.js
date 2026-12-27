const seen = new Map();
for (let i = 0; i < 3000000; i++) {
  const k = `word${i * 7919 % 50000}`;
  seen.set(k, (seen.get(k) ?? 0) + 1);
}
let total = 0;
for (const [k, n] of seen) total += n * k.length;
console.log(seen.size, total);
