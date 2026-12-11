// The coverage report that "tests: unit (coverage)" makes in coverage_html/ (bin/pytest_coverage.sh): the button "Coverage" of the status bar, which
// shows once there is one and opens it in VS Code, and the buttons of the popup at the end of the task. VS Code opens a report with the
// Simple Browser, from a server that this extension runs on the loopback address, since the pages link each other and a webview does not follow them.

const fs = require('fs');
const path = require('path');
const vscode = require('vscode');
const { createButton } = require('./button');
const { createServer } = require('./coverage-server');
const running = require('./running');

// the task that makes the report
const TASK = 'tests: unit (coverage)';
const FOLDER = 'coverage_html';
const COMMAND = 'moneroPython.openCoverage';

let index;
let server;

// when the report was made, or undefined if there is none
function madeAt() {
    try {
        return index ? fs.statSync(index).mtimeMs : undefined;
    } catch {
        return undefined;
    }
}

// whether a report was made in the last run of the task, which lasted the time: the one of an earlier run is not what it says
function madeBy(time) {
    const made = madeAt();
    return made !== undefined && (time === undefined || made >= Date.now() - time - 1000);
}

// external: in the browser of the system, not in VS Code
async function open(external = false) {
    if (madeAt() === undefined) {
        vscode.window.showWarningMessage(`There is no coverage report yet: the task "${TASK}" makes it, on the module of build-coverage/`);
        return;
    }
    let address;
    try {
        // the address of the machine that the window shows, which is not this one in a remote window
        address = await vscode.env.asExternalUri(vscode.Uri.parse(await server.start()));
    } catch (error) {
        vscode.window.showErrorMessage(`The server of the coverage report did not start: ${error.message}`);
        return;
    }
    if (!external) {
        try {
            await vscode.commands.executeCommand('simpleBrowser.show', address.toString());
            return;
        } catch {
            // the Simple Browser is a built-in extension that can be disabled
        }
    }
    await vscode.env.openExternal(address);
}

// the buttons of the popup of the end of the task, if it made the report
const actions = time => (madeBy(time)
    ? [
        { label: 'Open Coverage', run: () => open() },
        { label: 'Open in Browser', run: () => open(true) },
    ]
    : []);

function activate(context) {
    const folder = vscode.workspace.workspaceFolders?.[0];
    if (!folder) {
        return;
    }
    index = path.join(folder.uri.fsPath, FOLDER, 'index.html');
    server = createServer(path.join(folder.uri.fsPath, FOLDER));

    const show = createButton(context, 49.8, 'Coverage');
    function render() {
        const made = madeAt();
        show({
            visible: made !== undefined,
            text: '$(graph) Coverage',
            tooltip: `Open the coverage report of ${new Date(made ?? 0).toLocaleString()} in VS Code`,
            command: COMMAND,
            // it is made again, which a page of the old one would not show
            waitsFor: running.isRunning(TASK) ? TASK : undefined,
        });
    }

    running.onChange(render);
    // also when a terminal makes it, or removes it
    const watcher = vscode.workspace.createFileSystemWatcher(new vscode.RelativePattern(folder, `${FOLDER}/index.html`));
    context.subscriptions.push(
        vscode.commands.registerCommand(COMMAND, () => open()),
        watcher,
        watcher.onDidCreate(render),
        watcher.onDidChange(render),
        watcher.onDidDelete(render),
        { dispose: () => server.stop() },
    );
    render();
}

module.exports = { activate, actions, madeBy, open, TASK };
