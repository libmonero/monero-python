// The docs, in the menu of the button Build: "Docs" runs the task "docs: serve" of .vscode/tasks.json. The button spins as "Building
// Docs" while the site is built, and a click stops the task; once it is served the button is the one of the builds again, and the entry
// of the menu asks whether to open the site or to stop it. The other buttons wait while the site is built, not while it is served.

const net = require('net');
const vscode = require('vscode');
const running = require('./running');

const TASK = 'docs: serve';
// the address of mkdocs serve, which listens on it only once the site is built
const HOST = '127.0.0.1';
const PORT = 8000;
const URL = `http://${HOST}:${PORT}`;
const COMMAND = 'moneroPython.toggleDocs';
// between two checks of the address while the site is built
const CHECK_MS = 1000;

let served = false;
let socket;
let checkTimer;

const executions = () => vscode.tasks.taskExecutions.filter(execution => execution.task.name === TASK);
const state = () => (!running.isRunning(TASK) ? 'idle' : served ? 'served' : 'building');

// what the button Build shows while the site is built
function busy() {
    return state() === 'building'
        ? { text: '$(sync~spin) Building Docs', tooltip: 'Building the docs, click to stop', command: COMMAND }
        : undefined;
}

// the entry of its menu
function entry() {
    return {
        label: '$(book) Docs',
        description: state() === 'served' ? `served at ${URL}, to open or to stop` : `build and serve at ${URL}`,
        run: () => vscode.commands.executeCommand(COMMAND),
    };
}

// for the tooltip of Build
const footer = () => (state() === 'served' ? `\n\nThe docs are served at ${URL}` : '');

function stopChecking() {
    clearTimeout(checkTimer);
    if (socket) {
        socket.removeAllListeners();
        // an error of a connection that is given up is of no use
        socket.on('error', () => {});
        socket.destroy();
        socket = undefined;
    }
}

// tries to connect to the address until it answers, which is when the build ended
function check() {
    socket = net.connect(PORT, HOST);
    socket.once('connect', () => {
        stopChecking();
        served = true;
        // which renders the buttons again
        running.setIdle(TASK);
    });
    socket.once('error', () => {
        checkTimer = setTimeout(check, CHECK_MS);
    });
}

// at the start and at the end of the task
function restart() {
    stopChecking();
    served = false;
    // the button shows it
    running.notify();
    if (running.isRunning(TASK)) {
        check();
    }
}

function activate(context) {
    context.subscriptions.push(
        vscode.commands.registerCommand(COMMAND, async () => {
            if (running.isRunning(TASK)) {
                if (served) {
                    const choice = await vscode.window.showQuickPick([
                        { label: '$(link-external) Open in browser', description: URL, open: true },
                        { label: '$(stop-circle) Stop', description: 'stop the server of the docs' },
                    ], { placeHolder: 'The docs are served' });
                    if (!choice) {
                        return;
                    }
                    if (choice.open) {
                        vscode.env.openExternal(vscode.Uri.parse(URL));
                        return;
                    }
                }
                executions().forEach(execution => execution.terminate());
            } else {
                running.runTask(TASK);
            }
        }),
        vscode.tasks.onDidStartTask(event => {
            if (event.execution.task.name === TASK) {
                restart();
            }
        }),
        vscode.tasks.onDidEndTask(event => {
            if (event.execution.task.name === TASK) {
                restart();
            }
        }),
        { dispose: stopChecking },
    );

    // the task may run already, after a reload of the window
    restart();
}

module.exports = { activate, busy, entry, footer, COMMAND };
