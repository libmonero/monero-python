// The mutually visible Setup Venv and Cleanup Venv buttons of the status bar. They follow the .venv also when a terminal makes or removes
// it, and Cleanup Venv asks before it removes it.

const fs = require('fs');
const path = require('path');
const vscode = require('vscode');
const { createButton } = require('./button');
const running = require('./running');

const SETUP = {
    task: 'setup: venv',
    label: 'Setup Venv',
    icon: 'tools',
    tooltip: 'create or update the .venv for development',
};
const CLEANUP = {
    task: 'cleanup: venv',
    label: 'Cleanup Venv',
    icon: 'trash',
    tooltip: 'remove the .venv',
};
const SETUP_COMMAND = 'moneroPython.setupVenv';
const CLEANUP_COMMAND = 'moneroPython.cleanupVenv';

function activate(context) {
    const cwd = vscode.workspace.workspaceFolders[0].uri.fsPath;
    const venv = path.join(cwd, '.venv');
    const showSetup = createButton(context, 50.8, 'Setup Venv');
    const showCleanup = createButton(context, 50.7, 'Cleanup Venv');

    const watcher = vscode.workspace.createFileSystemWatcher(new vscode.RelativePattern(cwd, '.venv/pyvenv.cfg'));

    const render = () => {
        const exists = fs.existsSync(venv);
        const setupRunning = running.isRunning(SETUP.task);
        const cleanupRunning = running.isRunning(CLEANUP.task);
        showSetup({
            visible: setupRunning || (!cleanupRunning && !exists),
            text: `$(${setupRunning ? 'sync~spin' : SETUP.icon}) ${SETUP.label}`,
            tooltip: SETUP.tooltip,
            command: setupRunning ? undefined : SETUP_COMMAND,
            waitsFor: setupRunning ? undefined : running.blocker([SETUP.task, CLEANUP.task]),
        });
        showCleanup({
            visible: cleanupRunning || (!setupRunning && exists),
            text: `$(${cleanupRunning ? 'sync~spin' : CLEANUP.icon}) ${CLEANUP.label}`,
            tooltip: CLEANUP.tooltip,
            command: cleanupRunning ? undefined : CLEANUP_COMMAND,
            waitsFor: cleanupRunning ? undefined : running.blocker([SETUP.task, CLEANUP.task]),
        });
    };

    running.onChange(render);
    context.subscriptions.push(
        vscode.commands.registerCommand(SETUP_COMMAND, () => running.runTask(SETUP.task)),
        vscode.commands.registerCommand(CLEANUP_COMMAND, () => running.confirmAndRun(CLEANUP.task, 'Remove the .venv?', 'It is made again by Setup Venv.')),
        // the file that a venv always has: the folder itself has too many events while pip installs
        watcher,
        watcher.onDidCreate(render),
        watcher.onDidDelete(render),
    );
    render();
}

module.exports = { activate };
