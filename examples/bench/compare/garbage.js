let total = 0;
for (let i = 0; i < 10000000; i++) {
  const xs = [i, i + 1, i + 2, i + 3];
  const name = `item ${i}`;
  total += xs[i % 4] + name.length;
}
console.log(total);
