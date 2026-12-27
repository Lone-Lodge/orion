const n = 20000000, open = [];
for (let i = 0; i <= n; i++) open.push(true);
let count = 0;
for (let i = 2; i <= n; i++)
  if (open[i]) {
    count++;
    for (let j = i * i; j <= n; j += i) open[j] = false;
  }
console.log(count);
