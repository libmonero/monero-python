// The button "Build", whose menu runs one of the builds of the module of .vscode/tasks.json, and the end of every build: a popup with the
// result and the time of the ones that failed or that were long, and the tests of the Testing panel read again after a build of the
// module, which they can not import while it is linked.

const vscode = require('vscode');
const { createButton } = require('./button');
const running = require('./running');

const BUILD = /^build: /;
// the build of the module that the tests import
const MODULE = 'build: monero-python';
// The builds of the button, the first is the one of the tests. Each build of the module runs one of monero-cpp first, which is not in
// the menu ("hidden"): it is here so that the button shows it while it runs, and does not wait for it, and so that no second build starts
const BUILDS = [
    { task: MODULE, name: 'Module', icon: 'gear', description: 'monero-cpp, then the module that the tests import, in build/' },
    {
        task: 'build: monero-python module (debug)',
        name: 'Module (debug)',
        icon: 'bug',
        description: 'monero-cpp, then the module with the symbols and no optimization, in build-debug/',
    },
    {
        task: 'build: monero-python module (coverage)',
        name: 'Module (coverage)',
        icon: 'graph',
        description: 'monero-cpp and the module with gcov, in build-coverage/, for the coverage',
    },
    {
        task: 'build: monero-python module (thread sanitizer)',
        name: 'Module (thread sanitizer)',
        icon: 'pulse',
        description: 'monero-cpp and the module with ThreadSanitizer, in build-tsan/, for the races between threads',
    },
    { task: 'build: monero-cpp', name: 'monero-cpp', description: 'monero-project and monero-cpp', hidden: true },
    { task: 'build: monero-cpp (coverage)', name: 'monero-cpp (coverage)', description: 'monero-cpp with gcov', hidden: true },
    { task: 'build: monero-cpp (thread sanitizer)', name: 'monero-cpp (thread sanitizer)', description: 'monero-cpp with ThreadSanitizer', hidden: true },
    {
        task: 'build: monero-cpp with debug info',
        name: 'monero-cpp (debug info)',
        description: 'monero-cpp optimized and with the symbols',
        hidden: true,
    },
];
const COMMAND = 'moneroPython.build';
// a shorter build that succeeds shows no popup, as the ones before each debug session
const LONG_MS = 30000;

function formatTime(milliseconds) {
    const seconds = Math.round(milliseconds / 1000);
    return seconds < 60 ? `${seconds} s` : `${Math.floor(seconds / 60)} min ${seconds % 60} s`;
}

const runTask = task => vscode.commands.executeCommand('workbench.action.tasks.runTask', task);

async function choose() {
    const items = BUILDS.filter(build => !build.hidden).map(build => ({ label: `$(${build.icon}) ${build.name}`, description: build.description, task: build.task }));
    const choice = await vscode.window.showQuickPick(items, { placeHolder: 'What to build' });
    if (!choice) {
        return;
    }
    // a task may have started while the menu was open, and two builds at once take up the memory of the machine
    const blocker = running.blocker(BUILDS.map(build => build.task)) ?? BUILDS.find(build => running.isRunning(build.task))?.task;
    if (blocker) {
        vscode.window.showWarningMessage(`Build waits for "${blocker}" to end`);
        return;
    }
    runTask(choice.task);
}

function createBuildButton(context) {
    const show = createButton(context, 50.4, 'Build');
    const render = () => {
        const busy = BUILDS.find(build => running.isRunning(build.task));
        show({
            text: busy ? `$(sync~spin) Build ${busy.name}` : '$(gear) Build',
            tooltip: busy ? busy.description : 'build monero-cpp and the module, the module for the debugger, with the coverage or with the thread sanitizer',
            // while one runs, as the other buttons: VS Code asks whether to stop it
            command: busy ? { title: 'Build', command: 'workbench.action.tasks.runTask', arguments: [busy.task] } : COMMAND,
            waitsFor: busy ? undefined : running.blocker(BUILDS.map(build => build.task)),
        });
    };
    running.onChange(render);
    context.subscriptions.push(vscode.commands.registerCommand(COMMAND, choose));
    render();
}

function activate(context) {
    createBuildButton(context);
    // when each build started, by the name of its task
    const starts = new Map();

    function end(name, exitCode) {
        const start = starts.get(name);
        starts.delete(name);
        // no exit code: the task was stopped
        if (exitCode === undefined) {
            return;
        }
        // not known for a build that started before a reload of the window
        const time = start === undefined ? undefined : Date.now() - start;
        if (exitCode !== 0) {
            const after = time === undefined ? '' : ` after ${formatTime(time)}`;
            vscode.window.showErrorMessage(`${name} failed${after}`, 'Show Terminal', 'Show Problems').then(choice => {
                if (choice === 'Show Terminal') {
                    vscode.commands.executeCommand('workbench.action.terminal.focus');
                } else if (choice === 'Show Problems') {
                    vscode.commands.executeCommand('workbench.actions.view.problems');
                }
            });
            return;
        }
        if (name === MODULE) {
            vscode.commands.executeCommand('testing.refreshTests');
        }
        if (time === undefined || time >= LONG_MS) {
            const took = time === undefined ? '' : ` in ${formatTime(time)}`;
            vscode.window.showInformationMessage(`${name} succeeded${took}`);
        }
    }

    context.subscriptions.push(
        vscode.tasks.onDidStartTask(event => {
            if (BUILD.test(event.execution.task.name)) {
                starts.set(event.execution.task.name, Date.now());
            }
        }),
        vscode.tasks.onDidEndTaskProcess(event => {
            if (BUILD.test(event.execution.task.name)) {
                end(event.execution.task.name, event.exitCode);
            }
        }),
    );
}

module.exports = { activate };
