// F5 without VS Code: builds a program, talks with lldb's adapter as VS Code does, and sees that a stop on a line has the
// names and what they are.   node debug.test.js <orbit> <file.or> <line> <name> <what it is>
const { spawn } = require("child_process");
const path = require("path");
const { build, handed } = require("./debug.js");

const [orbit, file, line, name, wanted] = process.argv.slice(2);
const cwd = path.dirname(path.resolve(file));

function talk(adapter) {
  const child = spawn(adapter, [], { stdio: ["pipe", "pipe", "inherit"] });
  const waits = new Map(), heard = [];
  let held = Buffer.alloc(0), count = 0;
  child.stdout.on("data", (more) => {
    held = Buffer.concat([held, more]);
    for (;;) {
      const head = held.indexOf("\r\n\r\n");
      if (head < 0) return;
      const size = +/Content-Length: (\d+)/.exec(held.toString("utf8", 0, head))[1];
      if (held.length < head + 4 + size) return;
      const said = JSON.parse(held.toString("utf8", head + 4, head + 4 + size));
      held = held.subarray(head + 4 + size);
      if (said.type === "response") waits.get(said.request_seq)(said);
      if (said.type === "event") heard.splice(0).forEach((one) => (one.event === said.event ? one.done(said) : heard.push(one)));
    }
  });
  return {
    ask: (command, args) => new Promise((done, fail) => {
      const text = JSON.stringify({ seq: ++count, type: "request", command, arguments: args });
      waits.set(count, (said) => (said.success ? done(said.body) : fail(new Error(`${command}: ${said.message || JSON.stringify(said.body)}`))));
      child.stdin.write(`Content-Length: ${Buffer.byteLength(text)}\r\n\r\n${text}`);
    }),
    event: (event) => new Promise((done) => heard.push({ event, done })),
    over: () => child.kill(),
  };
}

(async () => {
  const windows = handed({ cwd }, { exe: "a.exe", words: "", adapter: "" }, true, "win32");
  if (windows.type !== "cppvsdbg") throw new Error("on Windows the C++ extension is to take it");
  const made = await build(orbit, { program: path.resolve(file), cwd });
  if (!made.adapter) return console.log("  no lldb-dap here: only what is handed to it was looked at");
  const asked = handed({ cwd, args: [] }, made, false, process.platform);
  const dap = talk(asked.adapter);
  try {
    const ready = dap.event("initialized"), stopped = dap.event("stopped");
    await dap.ask("initialize", { adapterID: "orion", linesStartAt1: true, columnsStartAt1: true, pathFormat: "path" });
    const launched = dap.ask("launch", asked);
    await ready;
    const set = await dap.ask("setBreakpoints", { source: { path: path.resolve(file) }, breakpoints: [{ line: +line }] });
    if (!set.breakpoints[0].verified) throw new Error("the line has nothing to stop at");
    await dap.ask("configurationDone", {});
    await launched;
    const threadId = (await stopped).body.threadId;
    const { stackFrames } = await dap.ask("stackTrace", { threadId, startFrame: 0, levels: 5 });
    if (stackFrames[0].line !== +line) throw new Error(`it stopped at line ${stackFrames[0].line}`);
    const { scopes } = await dap.ask("scopes", { frameId: stackFrames[0].id });
    const { variables } = await dap.ask("variables", { variablesReference: scopes[0].variablesReference });
    const found = variables.find((one) => one.name.split(" ")[0] === name);
    if (!found || !found.value.includes(wanted)) throw new Error(`${name} is ${found && found.value}, and there are ${variables.map((one) => one.name)}`);
    const step = dap.event("stopped");
    await dap.ask("next", { threadId });
    await step;
    const after = (await dap.ask("stackTrace", { threadId, startFrame: 0, levels: 1 })).stackFrames[0];
    if (after.line <= +line) throw new Error(`a step went to line ${after.line}`);
    console.log(`  F5: stops at line ${line}, ${name} = ${found.value}, and a step goes on to line ${after.line}`);
  } finally {
    dap.over();
  }
})().catch((error) => { console.log(`debug.test: FAIL - ${error.message}`); process.exit(1); });
