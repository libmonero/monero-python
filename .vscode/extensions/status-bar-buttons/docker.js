// The button of the network of the integration tests: "Setup Docker" when it is down, "Stop Docker" when it is up, with a warning icon
// when some of its services do not run. A click opens a menu of that and of the cleanup of the test environment. The commands are the
// ones of the tasks of .vscode/tasks.json, which the button runs.

const childProcess = require('child_process');
const vscode = require('vscode');
const { createButton } = require('./button');
const running = require('./running');

const SETUP = {
    task: 'tests: setup docker',
    label: 'Setup Docker',
    icon: 'play',
    tooltip: 'setup docker environment for integration tests',
};
const STOP = {
    task: 'tests: stop docker',
    label: 'Stop Docker',
    icon: 'stop-circle',
    tooltip: 'stop the Docker environment for integration tests',
};
const CLEANUP = {
    task: 'tests: cleanup environment',
    label: 'Cleanup Test Environment',
    icon: 'trash',
    tooltip: 'remove test containers, wallets, logs and caches',
};
const MENU_COMMAND = 'moneroPython.dockerMenu';
const CLEANUP_COMMAND = 'moneroPython.cleanupTestEnvironment';
// the services that the task of the setup starts
const SERVICES = ['node_1', 'node_2', 'xmr_wallet_1', 'xmr_wallet_2', 'xmr_wallet_3'];
// the names of the services that run, one for each line
const PS_ARGS = ['compose', '-f', 'tests/docker-compose.yml', 'ps', '--services', '--status', 'running'];
// between two checks, while the window has the focus. A check is a process that ends on its own: one that waits for the events of docker
// would stay when the extensions of VS Code crash
const CHECK_MS = 5000;
// a check that does not answer is given up
const TIMEOUT_MS = 10000;

function activate(context) {
    const cwd = vscode.workspace.workspaceFolders[0].uri.fsPath;
    const show = createButton(context, 50.1, 'Docker Test Network');
    let shown = SETUP;
    // the services that run
    let services = [];
    let checks = 0;
    let pending = 0;
    let disposed = false;

    function render() {
        const cleanupRunning = running.isRunning(CLEANUP.task);
        // while one of its tasks runs, the button shows it, with a spinning icon, and a click asks whether to stop it
        const busy = cleanupRunning ? CLEANUP : [SETUP, STOP].find(button => running.isRunning(button.task));
        shown = busy || (services.length > 0 ? STOP : SETUP);
        const missing = SERVICES.filter(service => !services.includes(service));
        const partial = !busy && shown === STOP && missing.length > 0;
        const icon = busy ? 'sync~spin' : partial ? 'warning' : shown.icon;
        const menuHint = `\n\nThe menu also cleans up the test environment: ${CLEANUP.tooltip}`;
        show({
            text: `$(${icon}) ${shown.label}`,
            tooltip: busy ? shown.tooltip : `${partial ? `Not running: ${missing.join(', ')}. Click to ${shown.tooltip}` : shown.tooltip}${menuHint}`,
            command: busy ? running.runCommand(shown.label, shown.task) : MENU_COMMAND,
            waitsFor: busy ? undefined : running.blocker([SETUP.task, STOP.task, CLEANUP.task]),
        });
    }

    function check() {
        const current = ++checks;
        pending++;
        childProcess.execFile('docker', PS_ARGS, { cwd, timeout: TIMEOUT_MS }, (error, stdout) => {
            pending--;
            // an older check that ends late does not replace the result of a newer one
            if (disposed || current !== checks) {
                return;
            }
            // without docker the button is the one of the setup, whose task says what is wrong
            services = error ? [] : stdout.split('\n').map(line => line.trim()).filter(Boolean);
            render();
        });
    }

    // for the changes made from a terminal
    const timer = setInterval(() => {
        if (vscode.window.state.focused && pending === 0) {
            check();
        }
    }, CHECK_MS);

    running.onChange(render);
    context.subscriptions.push(
        // Enter repeats the first one: the setup or the stop, what the button does
        vscode.commands.registerCommand(MENU_COMMAND, async () => {
            const choice = await vscode.window.showQuickPick([
                { label: `$(${shown.icon}) ${shown.label}`, description: shown.tooltip, cleanup: false },
                { label: `$(${CLEANUP.icon}) ${CLEANUP.label}`, description: CLEANUP.tooltip, cleanup: true },
            ], { title: 'Docker Test Network', placeHolder: 'What to do' });
            if (!choice) {
                return;
            }
            // a task may have started while the menu was open
            const blocker = running.blocker([SETUP.task, STOP.task, CLEANUP.task]);
            if (blocker) {
                vscode.window.showWarningMessage(`Docker waits for "${blocker}" to end`);
                return;
            }
            if (choice.cleanup) {
                vscode.commands.executeCommand(CLEANUP_COMMAND);
            } else {
                running.runTask(shown.task);
            }
        }),
        vscode.commands.registerCommand(CLEANUP_COMMAND, () => running.confirmAndRun(
            CLEANUP.task,
            'Clean up the test environment?',
            'It removes the test containers with their volumes, test_wallets/, test_logs/, the coverage files and the caches of pytest and python.',
        )),
        vscode.tasks.onDidEndTask(() => check()),
        vscode.window.onDidChangeWindowState(state => {
            if (state.focused) {
                check();
            }
        }),
        {
            dispose() {
                disposed = true;
                clearInterval(timer);
            },
        },
    );

    render();
    check();
}

module.exports = { activate, SERVICES };
