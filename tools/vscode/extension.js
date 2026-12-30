// Orion VS Code extension - launches the orion-lsp Language Server on
// activation and registers Orbit CLI commands (build/run/test/fmt/new/add).
// The format key is the server's, so it gives the same layout as `orbit fmt`.
//
// Server is `orion-lsp`, written in ORION and living in this repo
// (orion/tools/orion_lsp.or + orion/orbs/orion_lsp). Build it with:
//   bash orion/tools/build_lsp.sh      ->  orion/dist/orion-lsp.exe
// and either bundle it under bin/, leave it in the workspace's dist/, put it on
// PATH, or set orion.server.path.
//
// It used to be a Rust binary from a crate that no longer exists in the tree,
// so nobody could rebuild it: an editor confidently underlining correct code
// with a year-old idea of the grammar. Diagnostics now come from the compiler
// itself, which is why the server needs to know where orion.exe and the orbs
// root are - that is what initializationOptions carries below.

const path = require("path");
const fs = require("fs");
const { execFile } = require("child_process");
const vscode = require("vscode");
const { LanguageClient, TransportKind } = require("vscode-languageclient/node");

let client;

function findServer(context) {
  // 1. Explicit override via settings.
  const configured = vscode.workspace
    .getConfiguration("orion")
    .get("server.path");
  if (configured && fs.existsSync(configured)) {
    return configured;
  }
  // 2. Bundled binary inside the extension.
  const platformBin = process.platform === "win32" ? "orion-lsp.exe" : "orion-lsp";
  const bundled = path.join(context.extensionPath, "bin", platformBin);
  if (fs.existsSync(bundled)) {
    return bundled;
  }
  // 3. Workspace builds (handy when iterating on the server itself). `dist/` is
  //    where build_lsp.sh puts it; the orion tree may be the workspace root or
  //    a folder inside it.
  for (const folder of vscode.workspace.workspaceFolders || []) {
    const roots = [folder.uri.fsPath, path.join(folder.uri.fsPath, "orion")];
    for (const root of roots) {
      const candidate = path.join(root, "dist", platformBin);
      if (fs.existsSync(candidate)) {
        return candidate;
      }
    }
  }
  // 4. Last resort - assume on PATH.
  return platformBin;
}

// Every orb root the workspace can see: each folder's own orbs/ plus the
// parent directory of every `path:` dependency in its Orbit.toml. Without
// these the server only sees the stdlib and paints the project's own types
// (Binding, Intent, Scene) as unknown over a green build.
function workspaceOrbRoots() {
  const roots = [];
  for (const folder of vscode.workspace.workspaceFolders || []) {
    const base = folder.uri.fsPath;
    const own = path.join(base, "orbs");
    if (fs.existsSync(own) && !roots.includes(own)) roots.push(own);
    const toml = path.join(base, "Orbit.toml");
    if (!fs.existsSync(toml)) continue;
    const text = fs.readFileSync(toml, "utf8");
    for (const match of text.matchAll(/=\s*"path:([^"]+)"/g)) {
      const parent = path.dirname(path.resolve(base, match[1]));
      if (fs.existsSync(parent) && !roots.includes(parent)) roots.push(parent);
    }
  }
  return roots;
}

// Where the compiler and the stdlib orbs live, next to the server binary. The
// server shells out to the compiler for diagnostics, so a wrong guess here is
// the difference between real errors and none at all.
function toolchainOptions(serverPath) {
  const exe = process.platform === "win32" ? "orion.exe" : "orion";
  const near = path.dirname(serverPath);                    // …/dist
  const treeRoot = path.dirname(near);                      // …/orion
  const candidates = [
    { compiler: path.join(near, exe), orbs: path.join(treeRoot, "orbs") },
  ];
  for (const folder of vscode.workspace.workspaceFolders || []) {
    for (const root of [folder.uri.fsPath, path.join(folder.uri.fsPath, "orion")]) {
      candidates.push({
        compiler: path.join(root, "dist", exe),
        orbs: path.join(root, "orbs"),
      });
    }
  }
  for (const c of candidates) {
    if (fs.existsSync(c.compiler)) {
      const stdlib = fs.existsSync(c.orbs) ? [c.orbs] : [];
      const roots = stdlib.concat(workspaceOrbRoots().filter((r) => !stdlib.includes(r)));
      return { compiler: c.compiler, orbs: roots.join(";") };
    }
  }
  return { compiler: exe, orbs: workspaceOrbRoots().join(";") };
}

// ---- the Orion panel ----
// One activity-bar webview: what this project is (from Orbit.toml) and every
// orbit action as a click. The panel is a remote control for the CLI, not a
// second implementation of it - each row runs the command a terminal user
// would type, in a terminal, and shows that command dimmed on the right so
// the muscle memory transfers. Styled entirely with VS Code's own theme
// variables: native in every theme, light or dark.
const PANEL_SECTIONS = [
  { title: "Develop", rows: [
    { label: "Play", cli: "native / web", icon: "play", command: "orion.play", tip: "Run the project on the chosen target (Orion: choose play target switches)" },
    { label: "Run", cli: "orbit run", icon: "play", command: "orion.run", tip: "Compile and run the project" },
    { label: "Test", cli: "orbit test", icon: "beaker", command: "orion.test", tip: "Every test_* in the entry file, fail-fast" },
    { label: "Debug", cli: "orbit debug", icon: "bug", command: "orion.debug", tip: "Stop at a line, go on step by step, and see what every name is" },
    { label: "Format", cli: "orbit fmt", icon: "braces", command: "orion.fmt", tip: "Format the sources in place" },
  ]},
  { title: "Verify", rows: [
    { label: "Gates", cli: "gates.sh", icon: "shield", command: "orion.gates", tip: "The one command: green or red" },
    { label: "Shot", cli: "orbit shot", icon: "camera", command: "orion.shot", tip: "Headless one-frame render to BMP" },
  ]},
  { title: "Ship", rows: [
    { label: "Dev build + launch", cli: "orbit dev", icon: "rocket", command: "orion.dev", tip: "Fresh native build, launch" },
    { label: "Package installer", cli: "orbit package", icon: "box", command: "orion.package", tip: "dist folder, zip and setup exe" },
  ]},
  { title: "Project", rows: [
    { label: "New project", cli: "orbit new", icon: "plus", command: "orion.new", tip: "Scaffold a project" },
    { label: "Add orb", cli: "orbit add", icon: "puzzle", command: "orion.addOrb", tip: "Add a library to Orbit.toml" },
    { label: "Restart language server", cli: "orion-lsp", icon: "refresh", command: "orion.restartServer", tip: "Restart orion-lsp" },
  ]},
];

// 14px stroke icons, currentColor so they follow the theme.
const PANEL_ICONS = {
  play: '<path d="M4 2.5l9 4.5-9 4.5z"/>',
  beaker: '<path d="M5.5 1.5h3M6 1.5v4L2.8 11a1.2 1.2 0 0 0 1.1 1.7h6.2a1.2 1.2 0 0 0 1.1-1.7L8 5.5v-4M4.2 9h5.6"/>',
  bug: '<circle cx="7" cy="8" r="3.2"/><path d="M7 4.8V3.2M3.9 6l-1.7-1M10.1 6l1.7-1M3.8 9.5H2M10.2 9.5H12M4.5 11.5l-1.3 1.2M9.5 11.5l1.3 1.2"/>',
  braces: '<path d="M5 2C3.8 2 3.5 2.7 3.5 3.8v1.4c0 .9-.5 1.3-1.3 1.3.8 0 1.3.4 1.3 1.3v1.4C3.5 10.3 3.8 11 5 11M9 2c1.2 0 1.5.7 1.5 1.8v1.4c0 .9.5 1.3 1.3 1.3-.8 0-1.3.4-1.3 1.3v1.4c0 1.1-.3 1.8-1.5 1.8"/>',
  shield: '<path d="M7 1.5l4.7 1.7v3.4c0 3-2 5.2-4.7 6.2-2.7-1-4.7-3.2-4.7-6.2V3.2z"/><path d="M5 7l1.4 1.4L9.2 5.6"/>',
  camera: '<rect x="1.8" y="4" width="10.4" height="7.2" rx="1.2"/><path d="M5 4l.8-1.5h2.4L9 4"/><circle cx="7" cy="7.5" r="2"/>',
  rocket: '<path d="M7 9.5c3.5-2 4.6-5 4.5-7-2-.1-5 1-7 4.5L3 8.5 5.5 11zM3.5 10.5c-1 .3-1.7 1.5-1.8 2.8 1.3-.1 2.5-.8 2.8-1.8"/>',
  box: '<path d="M7 1.8l5 2.6v5.2l-5 2.6-5-2.6V4.4zM2 4.4l5 2.6 5-2.6M7 7v5.2"/>',
  plus: '<path d="M7 3.5v7M3.5 7h7"/>',
  puzzle: '<path d="M5.5 2.5h3v2a1.25 1.25 0 1 0 2.5 0h.5v3h-2a1.25 1.25 0 1 0 0 2.5v1.5h-3v-2a1.25 1.25 0 1 0-2.5 0h-1.5v-3h2a1.25 1.25 0 1 0 0-2.5z"/>',
  refresh: '<path d="M11.5 7A4.5 4.5 0 1 1 7 2.5c1.8 0 3.2.9 4 2.2M11.5 2v3h-3"/>',
};

function panelProject() {
  for (const folder of vscode.workspace.workspaceFolders || []) {
    const tomlPath = path.join(folder.uri.fsPath, "Orbit.toml");
    if (!fs.existsSync(tomlPath)) continue;
    const toml = fs.readFileSync(tomlPath, "utf8");
    const name = (toml.match(/^name *= *"([^"]*)"/m) || [])[1];
    const version = (toml.match(/^version *= *"([^"]*)"/m) || [])[1];
    const orbs = (toml.match(/^\w[\w.]* *= *"/gm) || []).length - (name ? 1 : 0) - (version ? 1 : 0);
    if (name) return { name, version: version || "", folder: folder.name, orbs: Math.max(0, orbs) };
  }
  return null;
}

function panelHtml() {
  const proj = panelProject();
  const icon = (k) =>
    `<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round">${PANEL_ICONS[k] || PANEL_ICONS.play}</svg>`;
  const rows = (s) => s.rows.map((r) => `
    <div class="row" data-cmd="${r.command}" title="${r.tip}">
      <span class="ic">${icon(r.icon)}</span>
      <span class="lbl">${r.label}</span>
      <span class="cli">${r.cli}</span>
    </div>`).join("");
  const sections = PANEL_SECTIONS.map((s) => `
    <div class="section">
      <div class="head">${s.title}</div>
      ${rows(s)}
    </div>`).join("");
  const projCard = proj ? `
    <div class="proj">
      <div class="proj-name">${proj.name}<span class="proj-ver">${proj.version}</span></div>
      <div class="proj-sub">${proj.orbs} orb${proj.orbs === 1 ? "" : "s"} · Orbit.toml</div>
    </div>` : `
    <div class="proj">
      <div class="proj-name">Orion</div>
      <div class="proj-sub">no Orbit.toml in this workspace</div>
    </div>`;
  return `<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline';">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: var(--vscode-font-family);
    color: var(--vscode-foreground);
    padding: 10px 8px 16px;
    user-select: none;
  }
  .proj {
    padding: 10px 12px;
    border: 1px solid var(--vscode-widget-border, rgba(128,128,128,.25));
    border-radius: 6px;
    margin-bottom: 14px;
    background: var(--vscode-editorWidget-background, transparent);
  }
  .proj-name { font-size: 13px; font-weight: 600; letter-spacing: .2px; }
  .proj-ver {
    font-weight: 400; margin-left: 7px; font-size: 11px;
    color: var(--vscode-descriptionForeground);
    font-family: var(--vscode-editor-font-family);
  }
  .proj-sub { margin-top: 3px; font-size: 11px; color: var(--vscode-descriptionForeground); }
  .section { margin-bottom: 12px; }
  .head {
    font-size: 10px; font-weight: 600; text-transform: uppercase; letter-spacing: .12em;
    color: var(--vscode-descriptionForeground);
    padding: 4px 6px 5px;
  }
  .row {
    display: flex; align-items: center; gap: 8px;
    padding: 5px 8px; border-radius: 5px; cursor: pointer;
    line-height: 1;
  }
  .row:hover { background: var(--vscode-list-hoverBackground); }
  .row:active { background: var(--vscode-list-activeSelectionBackground); color: var(--vscode-list-activeSelectionForeground); }
  .ic { width: 14px; height: 14px; flex: none; display: flex; opacity: .9; }
  .ic svg { width: 14px; height: 14px; }
  .lbl { font-size: 12.5px; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .cli {
    font-size: 10px; color: var(--vscode-descriptionForeground);
    font-family: var(--vscode-editor-font-family);
    opacity: 0; transition: opacity .12s;
  }
  .row:hover .cli { opacity: .85; }
</style></head>
<body>
  ${projCard}
  ${sections}
  <script>
    const vsapi = acquireVsCodeApi();
    for (const el of document.querySelectorAll(".row"))
      el.addEventListener("click", () => vsapi.postMessage({ cmd: el.dataset.cmd }));
  </script>
</body></html>`;
}

class OrionPanelProvider {
  resolveWebviewView(view) {
    view.webview.options = { enableScripts: true };
    view.webview.html = panelHtml();
    view.webview.onDidReceiveMessage((m) => {
      if (m && m.cmd) vscode.commands.executeCommand(m.cmd);
    });
    // Re-read Orbit.toml whenever the panel comes back into view.
    view.onDidChangeVisibility(() => {
      if (view.visible) view.webview.html = panelHtml();
    });
  }
}

// ---- play targets ----
// A project declares its play targets by what it HAS, the same convention the
// repos already follow: src/main.or = the native window (orbit dev), and
// tools/build_web.sh = the browser (build + open dist/*.html). New platforms
// join by adding a tools/build_<target>.sh - no new extension concepts.
// Every project the workspace can see: the active file's project first,
// then each workspace root, then the roots' direct children (the
// llstudios shape: one parent folder, game projects inside it).
function projectCandidates() {
  const seen = new Set();
  const out = [];
  const add = (dir) => {
    if (dir && !seen.has(dir) && fs.existsSync(path.join(dir, "Orbit.toml"))) {
      seen.add(dir);
      out.push(dir);
    }
  };
  const editor = vscode.window.activeTextEditor;
  if (editor) {
    let dir = path.dirname(editor.document.uri.fsPath);
    for (let i = 0; i < 8; i++) {
      if (fs.existsSync(path.join(dir, "Orbit.toml"))) { add(dir); break; }
      const up = path.dirname(dir);
      if (up === dir) break;
      dir = up;
    }
  }
  for (const folder of vscode.workspace.workspaceFolders || []) {
    const root = folder.uri.fsPath;
    add(root);
    try {
      for (const entry of fs.readdirSync(root, { withFileTypes: true }))
        if (entry.isDirectory() && !entry.name.startsWith(".")) add(path.join(root, entry.name));
    } catch { /* an unreadable root just contributes nothing */ }
  }
  return out;
}

// The project play acts on: the first candidate that HAS targets, the
// remembered pick winning when several do.
function playProjectFolder(context) {
  const armed = projectCandidates().filter((dir) => playTargets(dir).length);
  if (!armed.length) return null;
  const saved = context && context.workspaceState.get("orion.playProject");
  return armed.find((dir) => dir === saved) || armed[0];
}

function playTargets(folder) {
  const targets = [];
  if (fs.existsSync(path.join(folder, "src", "main.or")))
    targets.push({ id: "native", label: "native window", description: "orbit dev" });
  if (fs.existsSync(path.join(folder, "tools", "build_web.sh")))
    targets.push({ id: "web", label: "web browser", description: "tools/build_web.sh + open dist html" });
  return targets;
}

function playWeb(folder, output, scriptArgs) {
  return vscode.window.withProgress(
    { location: vscode.ProgressLocation.Window, title: "Orion: building..." },
    () => new Promise((resolve) => {
      execFile("bash", scriptArgs, { cwd: folder, maxBuffer: 16 * 1024 * 1024 },
        (error, stdout, stderr) => {
          output.appendLine(stdout || "");
          if (stderr) output.appendLine(stderr);
          if (error) {
            output.show(true);
            vscode.window.showErrorMessage("Orion: web build failed - see the Orion play output.");
            return resolve();
          }
          const dist = path.join(folder, "dist");
          const pages = fs.existsSync(dist)
            ? fs.readdirSync(dist).filter((f) => f.endsWith(".html"))
                .map((f) => path.join(dist, f))
                .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)
            : [];
          if (!pages.length) {
            vscode.window.showErrorMessage("Orion: web build made no dist/*.html.");
            return resolve();
          }
          vscode.env.openExternal(vscode.Uri.file(pages[0]));
          resolve();
        });
    })
  );
}

function activate(context) {
  require("./debug.js").start(vscode, context, () => vscode.workspace.getConfiguration("orion").get("orbit.path") || "orbit");
  const command = findServer(context);

  const serverOptions = {
    run: { command, transport: TransportKind.stdio },
    debug: { command, transport: TransportKind.stdio },
  };

  const clientOptions = {
    documentSelector: [
      { scheme: "file", language: "orion" },
    ],
    synchronize: {
      fileEvents: vscode.workspace.createFileSystemWatcher("**/*.or"),
    },
    initializationOptions: toolchainOptions(command),
  };

  client = new LanguageClient(
    "orion-lsp",
    "Orion Language Server",
    serverOptions,
    clientOptions
  );

  client.start();
  context.subscriptions.push({
    dispose: () => client && client.stop(),
  });

  // ---- play: one button, target chosen per workspace ----
  const playOutput = vscode.window.createOutputChannel("Orion play");
  const playStatus = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 90);
  playStatus.command = "orion.play";
  const updatePlayStatus = () => {
    const folder = playProjectFolder(context);
    const targets = folder ? playTargets(folder) : [];
    if (!targets.length) {
      playStatus.hide();
      return;
    }
    const saved = context.workspaceState.get("orion.playTarget");
    const target = targets.find((t) => t.id === saved) || (targets.length === 1 ? targets[0] : null);
    playStatus.text = target ? `$(play) ${path.basename(folder)} ${target.id}` : `$(play) ${path.basename(folder)}`;
    playStatus.tooltip = "Orion: play " + path.basename(folder) + (target ? ` on ${target.label}` : "") +
      " - switch with the command Orion: choose play target";
    playStatus.show();
  };
  updatePlayStatus();
  context.subscriptions.push(playOutput, playStatus,
    vscode.window.onDidChangeActiveTextEditor(updatePlayStatus));

  // ---- orbit CLI commands ----
  const runOrbit = (name, subcmd, extraArgs = "") => {
    const orbitBin = vscode.workspace.getConfiguration("orion").get("orbit.path") || "orbit";
    let term = vscode.window.terminals.find((t) => t.name === name);
    if (!term) term = vscode.window.createTerminal({ name });
    term.show();
    term.sendText(`${orbitBin} ${subcmd}${extraArgs ? " " + extraArgs : ""}`);
  };

  context.subscriptions.push(
    vscode.commands.registerCommand("orion.build", () => runOrbit("Orbit", "build")),
    vscode.commands.registerCommand("orion.run", () => runOrbit("Orbit", "run")),
    vscode.commands.registerCommand("orion.test", () => runOrbit("Orbit tests", "test")),
    vscode.commands.registerCommand("orion.fmt", () => runOrbit("Orbit", "fmt")),
    vscode.commands.registerCommand("orion.runCurrentFile", () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) {
        vscode.window.showInformationMessage("Orion: no active file to run.");
        return;
      }
      const fsPath = editor.document.uri.fsPath;
      runOrbit("Orbit", "run", `"${fsPath}"`);
    }),
    vscode.commands.registerCommand("orion.new", async () => {
      const name = await vscode.window.showInputBox({
        prompt: "Name of the new Orion project",
        placeHolder: "my_project",
      });
      if (!name) return;
      runOrbit("Orbit", "new", name);
    }),
    vscode.commands.registerCommand("orion.addOrb", async () => {
      const orb = await vscode.window.showInputBox({
        prompt: "Name of the orb to add",
        placeHolder: "bytes",
      });
      if (!orb) return;
      runOrbit("Orbit", "add", orb);
    }),
    vscode.commands.registerCommand("orion.restartServer", async () => {
      if (!client) return;
      await client.stop();
      client.start();
      vscode.window.showInformationMessage("Orion language server restarted.");
    }),
    vscode.commands.registerCommand("orion.play", async () => {
      const candidates = projectCandidates();
      if (!candidates.length) {
        vscode.window.showInformationMessage("Orion: no Orbit.toml in this workspace.");
        return;
      }
      const armed = candidates.filter((dir) => playTargets(dir).length);
      if (!armed.length) {
        vscode.window.showInformationMessage(
          "Orion: no play target in " + candidates.map((d) => path.basename(d)).join(", ") +
          " (src/main.or or tools/build_web.sh).");
        return;
      }
      let folder = armed.find((dir) => dir === context.workspaceState.get("orion.playProject")) || armed[0];
      if (armed.length > 1 && !armed.includes(context.workspaceState.get("orion.playProject"))) {
        const picked = await vscode.window.showQuickPick(
          armed.map((dir) => ({ label: path.basename(dir), description: dir, dir })),
          { placeHolder: "Play which project?" });
        if (!picked) return;
        folder = picked.dir;
        await context.workspaceState.update("orion.playProject", folder);
        updatePlayStatus();
      }
      const targets = playTargets(folder);
      let target = targets.find((t) => t.id === context.workspaceState.get("orion.playTarget"));
      if (!target && targets.length === 1) target = targets[0];
      if (!target) {
        target = await vscode.window.showQuickPick(targets, { placeHolder: "Play on which target?" });
        if (!target) return;
        await context.workspaceState.update("orion.playTarget", target.id);
        updatePlayStatus();
      }
      if (target.id === "web") {
        playWeb(folder, playOutput, ["tools/build_web.sh"]);
      } else {
        let term = vscode.window.terminals.find((t) => t.name === "Play");
        if (!term) term = vscode.window.createTerminal({ name: "Play", cwd: folder });
        term.show();
        term.sendText("orbit dev");
      }
    }),
    vscode.commands.registerCommand("orion.playTarget", async () => {
      const armed = projectCandidates().filter((dir) => playTargets(dir).length);
      if (!armed.length) {
        vscode.window.showInformationMessage("Orion: no play target (src/main.or or tools/build_web.sh).");
        return;
      }
      let folder = armed[0];
      if (armed.length > 1) {
        const picked = await vscode.window.showQuickPick(
          armed.map((dir) => ({ label: path.basename(dir), description: dir, dir })),
          { placeHolder: "Play which project?" });
        if (!picked) return;
        folder = picked.dir;
      }
      await context.workspaceState.update("orion.playProject", folder);
      const target = await vscode.window.showQuickPick(playTargets(folder), { placeHolder: "Play on which target?" });
      if (!target) return;
      await context.workspaceState.update("orion.playTarget", target.id);
      updatePlayStatus();
    }),
    vscode.commands.registerCommand("orion.debug", () => vscode.commands.executeCommand("workbench.action.debug.start")),
    vscode.commands.registerCommand("orion.shot", () => runOrbit("Orbit", "shot")),
    vscode.commands.registerCommand("orion.dev", () => runOrbit("Orbit", "dev")),
    vscode.commands.registerCommand("orion.package", () => runOrbit("Orbit", "package")),
    vscode.commands.registerCommand("orion.gates", () => {
      for (const folder of vscode.workspace.workspaceFolders || []) {
        if (fs.existsSync(path.join(folder.uri.fsPath, "tools", "gates.sh"))) {
          let term = vscode.window.terminals.find((t) => t.name === "Gates");
          if (!term) term = vscode.window.createTerminal({ name: "Gates", cwd: folder.uri.fsPath });
          term.show();
          term.sendText("bash tools/gates.sh");
          return;
        }
      }
      vscode.window.showInformationMessage("Orion: no tools/gates.sh in this workspace.");
    })
  );

  // ---- the Orion panel ----
  context.subscriptions.push(
    vscode.window.registerWebviewViewProvider("orionActions", new OrionPanelProvider())
  );
}

function deactivate() {
  if (!client) return undefined;
  return client.stop();
}

module.exports = { activate, deactivate, panelHtml };
