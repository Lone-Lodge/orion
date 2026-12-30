// F5 on an Orion file: orbit builds it for a debugger (`orbit debug --build`), and one that is there takes over.
// On Windows that is the C++ extension's own when it is installed, since it reads the .pdb without more to
// install, and else lldb of the LLVM that clang came with. lldb writes values as Orion does (runtime/orion_lldb.py).

const { execFile } = require("child_process");
const path = require("path");

/** What `orbit debug --build` made: { exe, words, adapter }. */
function build(orbit, asked, said) {
  const args = ["debug", "--build", ...(asked.deep ? ["--deep"] : []), asked.program];
  return new Promise((done, fail) => {
    execFile(orbit, args, { cwd: asked.cwd, maxBuffer: 64 << 20 }, (error, out, err) => {
      if (said) said(out + err);
      const line = out.trim().split("\n").pop();
      try {
        const made = JSON.parse(line);
        made.exe = path.resolve(asked.cwd, made.exe);
        done(made);
      } catch (_) {
        fail(new Error(error ? "it was not built: see the output of Orion" : "orbit said nothing of what it made; is it an older one?"));
      }
    });
  });
}

/** What is asked for in launch.json, as the debugger that takes it wants it. */
function handed(asked, made, hasCpp, platform) {
  const same = { name: asked.name || "Orion", request: "launch", program: made.exe, args: asked.args || [], cwd: asked.cwd };
  if (platform === "win32" && hasCpp) return { ...same, type: "cppvsdbg", stopAtEntry: !!asked.stopOnEntry, console: "integratedTerminal" };
  return {
    ...same,
    type: "orion",
    adapter: made.adapter,
    stopOnEntry: !!asked.stopOnEntry,
    initCommands: [`command script import "${made.words.replace(/\\/g, "/")}"`],
    // It says why it stops, and then the way there is still to be seen.
    preRunCommands: ["breakpoint set --name orion_trail_note_trap"],
  };
}

function start(vscode, context, orbit) {
  const output = vscode.window.createOutputChannel("Orion debug");
  const configured = {
    provideDebugConfigurations: () => [{ type: "orion", request: "launch", name: "Orion: this file", program: "${file}" }],
    // After `${file}` has become a path.
    async resolveDebugConfigurationWithSubstitutedVariables(folder, asked) {
      const file = asked.program || (vscode.window.activeTextEditor || { document: { fileName: "" } }).document.fileName;
      if (!file.endsWith(".or")) {
        vscode.window.showErrorMessage("Orion: open the .or file that the program begins in, or name it as `program` in launch.json.");
        return undefined;
      }
      const cwd = asked.cwd || (folder ? folder.uri.fsPath : path.dirname(file));
      try {
        const made = await vscode.window.withProgress(
          { location: vscode.ProgressLocation.Window, title: "Orion: building for the debugger" },
          () => build(orbit(), { ...asked, program: file, cwd }, (text) => output.append(text)));
        const next = handed({ ...asked, cwd }, made, !!vscode.extensions.getExtension("ms-vscode.cpptools"), process.platform);
        if (next.type === "orion" && !next.adapter) {
          vscode.window.showErrorMessage("Orion: no debugger here. Install the C/C++ extension on Windows, or LLVM with lldb.");
          return undefined;
        }
        return next;
      } catch (error) {
        output.show(true);
        vscode.window.showErrorMessage(`Orion: ${error.message}`);
        return undefined;
      }
    },
  };
  context.subscriptions.push(
    output,
    vscode.debug.registerDebugConfigurationProvider("orion", {
      ...configured,
      // F5 with no launch.json at all.
      resolveDebugConfiguration: (_folder, asked) => (asked.type ? asked : { type: "orion", request: "launch", name: "Orion: this file", program: "${file}" }),
    }),
    vscode.debug.registerDebugAdapterDescriptorFactory("orion", {
      createDebugAdapterDescriptor: (session) => new vscode.DebugAdapterExecutable(session.configuration.adapter, []),
    }));
}

module.exports = { build, handed, start };
