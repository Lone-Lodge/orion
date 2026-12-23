// The page's side of runtime/orion_wasm.c. `orionHost(write)` gives the
// imports a compiled program needs; `write(text, isError)` gets what it
// prints. Set `host.memory` to the instance's exported memory before calling
// into it. A program that ends itself throws an OrionExit with its code.
class OrionExit extends Error {
  constructor(code) {
    super(`exit ${code}`);
    this.code = code;
  }
}

// C's `%.*g`: `precision` significant digits, ties to even, no trailing zeros.
function realText(v, precision) {
  if (Number.isNaN(v)) return 'nan';
  if (!Number.isFinite(v)) return v < 0 ? '-inf' : 'inf';
  const sign = v < 0 || Object.is(v, -0) ? '-' : '';
  if (v === 0) return sign + '0';
  const size = Math.abs(v), count = Math.max(precision, 1);
  let [digits, power] = size.toExponential(count - 1).split('e');
  const exact = size.toExponential(100).split('e')[0].replace('.', '');
  if (/^50*$/.test(exact.slice(count)) && '02468'.includes(exact[count - 1])) {
    digits = exact.slice(0, count);
    power = size.toExponential(100).split('e')[1];
  }
  digits = digits.replace('.', '').replace(/0+$/, '');
  power = Number(power);
  const pointed = (whole, rest) => (rest ? `${whole}.${rest}` : whole);
  if (power < -4 || power >= count) {
    const e = String(Math.abs(power)).padStart(2, '0');
    return `${sign}${pointed(digits[0], digits.slice(1))}e${power < 0 ? '-' : '+'}${e}`;
  }
  if (power < 0) return `${sign}0.${'0'.repeat(-power - 1)}${digits}`;
  return sign + pointed(digits.slice(0, power + 1).padEnd(power + 1, '0'), digits.slice(power + 1));
}

function textReal(text) {
  const word = /^\s*([+-]?)(inf|nan)/i.exec(text);
  if (word) return (word[1] === '-' ? -1 : 1) * (word[2].toLowerCase() === 'inf' ? Infinity : NaN);
  return parseFloat(text) || (/^\s*-/.test(text) ? -0 : 0);
}

function orionHost(write) {
  const host = { memory: null };
  // Bytes, not text: a character can be split between two writes.
  const decoders = [new TextDecoder(), new TextDecoder()];
  const bytes = (at, n) => new Uint8Array(host.memory.buffer, at, n);
  host.env = {
    host_write: (isError, at, n) => write(decoders[isError].decode(bytes(at, n), { stream: true }), !!isError),
    host_exit: (code) => { throw new OrionExit(code); },
    host_now_ms: () => Date.now(),
    host_monotonic_ms: () => performance.now(),
    host_real_text: (at, precision, v) => {
      const text = realText(v, precision);
      for (let i = 0; i < text.length; i++) bytes(at, text.length)[i] = text.charCodeAt(i);
      return text.length;
    },
    host_text_real: (at, n) => textReal(new TextDecoder().decode(bytes(at, n))),
    sin: Math.sin, cos: Math.cos, tan: Math.tan, asin: Math.asin, acos: Math.acos, atan: Math.atan,
    atan2: Math.atan2, exp: Math.exp, log: Math.log, log2: Math.log2, log10: Math.log10, pow: Math.pow,
    fmod: (a, b) => a % b,
  };
  return host;
}

if (typeof module !== 'undefined') module.exports = { orionHost, OrionExit, realText };
