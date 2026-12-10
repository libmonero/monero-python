// The tasks of .vscode/tasks.json that run, which the buttons share: while one runs, the buttons of the others wait, so that two of
// them do not work at once, as a build while the tests use the module. Also how the last run of each one ended.

const vscode = require('vscode');

// the names of the tasks that run
const running = new Set();
// the ones of them that make no button wait, as the server of the docs once it serves them
const idle = new Set();
// when each task that runs started, by name
const starts = new Map();
// how the last run of each task ended, by name: its exit code and the order of the ends. A task that was stopped has none
const results = new Map();
let ends = 0;
const listeners = [];
// { pattern, listener } of onResult and of onStart
const resultListeners = [];
const startListeners = [];

// not the tasks that the extensions make
const isOfWorkspace = execution => execution.task.source === 'Workspace';

function activate(context) {
    const change = (event, apply) => {
        if (isOfWorkspace(event.execution)) {
            apply(event.execution.task.name);
            listeners.forEach(listener => listener());
        }
    };
    // before the subscriptions of the buttons: their listeners of the same events find the tasks up to date
    context.subscriptions.push(
        vscode.tasks.onDidStartTask(event => change(event, name => {
            running.add(name);
            starts.set(name, Date.now());
            results.delete(name);
            startListeners.filter(({ pattern }) => pattern.test(name)).forEach(({ listener }) => listener({ name }));
        })),
        vscode.tasks.onDidEndTaskProcess(event => {
            if (!isOfWorkspace(event.execution)) {
                return;
            }
            const name = event.execution.task.name;
            const exitCode = event.exitCode;
            // not known for a task that started before a reload of the window
            const start = starts.get(name);
            const time = start === undefined ? undefined : Date.now() - start;
            starts.delete(name);
            // no exit code: the task was stopped
            if (exitCode === undefined) {
                results.delete(name);
            } else {
                results.set(name, { exitCode, order: ++ends });
            }
            resultListeners.filter(({ pattern }) => pattern.test(name)).forEach(({ listener }) => listener({ name, exitCode, time }));
            // the buttons of a task that failed, before the end of the task
            listeners.forEach(listener => listener());
        }),
        vscode.tasks.onDidEndTask(event => change(event, name => {
            running.delete(name);
            idle.delete(name);
            starts.delete(name);
        })),
    );
    // the ones that run already, after a reload of the window
    vscode.tasks.taskExecutions.filter(isOfWorkspace).forEach(execution => running.add(execution.task.name));
}

const isRunning = name => running.has(name);

const runTask = task => vscode.commands.executeCommand('workbench.action.tasks.runTask', task);

// the command of a button whose task runs: VS Code asks whether to stop it
const runCommand = (title, task) => ({ title, command: 'workbench.action.tasks.runTask', arguments: [task] });

// a modal asks first: for a task that removes what can not be had back
async function confirmAndRun(task, message, detail) {
    const choice = await vscode.window.showWarningMessage(message, { modal: true, detail }, 'Cleanup');
    if (choice === 'Cleanup') {
        runTask(task);
    }
}

// the names of the tasks that run and match the pattern
const runningMatching = pattern => [...running].filter(name => pattern.test(name));

// the task that a button waits for, if any: one that runs, is not idle and is not one of the tasks of the button
const blocker = own => [...running].find(name => !idle.has(name) && !own.includes(name));

// the task of the ones given that failed, if the last of them to end failed: a task of the same buttons that passes after it makes the
// failure old
function failure(tasks) {
    let last;
    for (const task of tasks) {
        const result = results.get(task);
        if (result && (!last || result.order > last.order)) {
            last = { task, ...result };
        }
    }
    return last && last.exitCode !== 0 ? last.task : undefined;
}

function setIdle(name) {
    idle.add(name);
    listeners.forEach(listener => listener());
}

const onChange = listener => listeners.push(listener);

// for a button whose text changed with no task that started or ended
const notify = () => listeners.forEach(listener => listener());

// listener({ name, exitCode, time }) when a task whose name matches the pattern ends; no exit code if it was stopped, no time if it
// started before a reload of the window
const onResult = (pattern, listener) => resultListeners.push({ pattern, listener });

// listener({ name }) when a task whose name matches the pattern starts
const onStart = (pattern, listener) => startListeners.push({ pattern, listener });

module.exports = { activate, isRunning, runTask, runCommand, confirmAndRun, runningMatching, blocker, failure, setIdle, onChange, notify, onStart, onResult };
