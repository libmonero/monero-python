// The setting Jobs of the button Build: how many compilers the builds of .vscode/tasks.json run at once. The choice is written in
// .cache/monero-jobs, which bin/monero_jobs.sh reads before MONERO_JOBS and before 3, so it applies from the next build, with no
// reload and with no change of the settings. It can not be changed while a build runs. The tasks of Windows run 3 jobs, and have no
// setting.

const fs = require('fs');
const os = require('os');
const path = require('path');
const vscode = require('vscode');
const running = require('./running');

const COMMAND = 'moneroPython.setJobs';
const BUILD = /^build: /;
// the number of bin/monero_jobs.sh when nothing else says it
const DEFAULT = 3;
const MAX_JOBS = 64;
const CHOICES = [1, 2, 3, 4, 6, 8, 12, 16];
// the memory that a compiler takes at most, in GB: monero, and the builds of the module with the coverage and the thread sanitizer
const MONERO_GB = 1.5;
const HEAVY_GB = 3.6;
const GB = 1024 ** 3;

// a whole number above 0, or undefined
const whole = value => {
    const text = String(value ?? '').trim();
    return /^[1-9]\d*$/.test(text) ? Number(text) : undefined;
};
const jobsText = count => `${count} job${count === 1 ? '' : 's'}`;

// the items of the menu: the numbers that the machine has processors for and the current one, with the memory that they can take
function menuItems(now, hasChoice) {
    const processors = os.cpus().length;
    const memory = os.totalmem() / GB;
    const counts = [...new Set([...CHOICES.filter(count => count <= processors), now])].sort((a, b) => a - b);
    const items = counts.map(count => {
        // the worst case, when every compiler is at the most of the heaviest build
        const heavy = count * HEAVY_GB;
        return {
            label: `${heavy > memory ? '$(warning) ' : ''}${jobsText(count)}${count === now ? ' (current)' : ''}`,
            description: `up to ${(count * MONERO_GB).toFixed(1)} GB of memory for monero-cpp, ${heavy.toFixed(1)} GB for the coverage and the sanitizer`,
            jobs: count,
        };
    });
    items.push({ label: '$(edit) Other number…', description: `1 to ${MAX_JOBS}`, other: true });
    if (hasChoice) {
        items.push({ label: '$(discard) Default', description: 'MONERO_JOBS if it is set, else 3', reset: true });
    }
    return { items, placeholder: `${processors} processors, ${memory.toFixed(1)} GB of memory` };
}

async function askNumber(now) {
    const value = await vscode.window.showInputBox({
        prompt: 'Compilers at once in the builds',
        value: String(now),
        validateInput: text => (whole(text) && whole(text) <= MAX_JOBS ? undefined : `A whole number from 1 to ${MAX_JOBS}`),
    });
    return whole(value);
}

// the folder of the workspace and the file of the choice, once it is active; undefined on Windows
let file;
const listeners = [];

const available = () => file !== undefined;

const fromFile = () => {
    try {
        return whole(fs.readFileSync(file, 'utf8').split('\n')[0]);
    } catch {
        return undefined;
    }
};
// the one of the settings of the terminal, where the docs say to put it, or of the environment of VS Code
const fromEnvironment = () => {
    const key = process.platform === 'darwin' ? 'osx' : 'linux';
    return whole(vscode.workspace.getConfiguration('terminal.integrated.env').get(key)?.MONERO_JOBS) ?? whole(process.env.MONERO_JOBS);
};
// the same order as bin/monero_jobs.sh
function current() {
    const chosen = fromFile();
    if (chosen) {
        return { jobs: chosen, source: 'the button' };
    }
    const environment = fromEnvironment();
    return environment ? { jobs: environment, source: 'MONERO_JOBS' } : { jobs: DEFAULT, source: 'the default' };
}

const changed = () => listeners.forEach(listener => listener());

// the number that the choice says, to write; null to remove the file; undefined if there is none
async function resolve(choice, now) {
    if (choice.reset) {
        return null;
    }
    return choice.other ? askNumber(now) : choice.jobs;
}

function choose() {
    const { jobs: now } = current();
    const { items, placeholder } = menuItems(now, fromFile() !== undefined);
    const pick = vscode.window.createQuickPick();
    pick.title = 'Compilers at once in the builds';
    pick.placeholder = placeholder;
    pick.items = items;
    pick.activeItems = items.filter(item => item.jobs === now);
    pick.onDidAccept(async () => {
        const [choice] = pick.selectedItems;
        pick.hide();
        if (!choice) {
            return;
        }
        // a build may have started while the menu was open
        const building = running.runningMatching(BUILD)[0];
        if (building) {
            vscode.window.showWarningMessage(`Jobs waits for "${building}" to end`);
            return;
        }
        const jobs = await resolve(choice, now);
        if (jobs === undefined) {
            return;
        }
        if (jobs === null) {
            fs.rmSync(file, { force: true });
        } else {
            fs.mkdirSync(path.dirname(file), { recursive: true });
            fs.writeFileSync(file, `${jobs}\n`);
        }
        changed();
        vscode.window.setStatusBarMessage(`Builds run ${jobsText(current().jobs)} from the next one`, 4000);
    });
    pick.onDidHide(() => pick.dispose());
    pick.show();
}

// for the menu of Build: nothing on Windows
function entry() {
    if (!available()) {
        return undefined;
    }
    const { jobs, source } = current();
    return {
        label: `$(dashboard) Jobs: ${jobs}`,
        description: `compilers at once in the builds (${source}), from the next build`,
        run: choose,
    };
}

// for the tooltip of Build
function footer() {
    if (!available()) {
        return '';
    }
    const { jobs, source } = current();
    return `\n\nThe builds run ${jobs} ${jobs === 1 ? 'compiler' : 'compilers'} at once (${source}). Change it in the menu, from the next build.`;
}

const onChange = listener => listeners.push(listener);

function activate(context) {
    if (process.platform === 'win32') {
        return;
    }
    const cwd = vscode.workspace.workspaceFolders[0].uri.fsPath;
    file = path.join(cwd, '.cache', 'monero-jobs');

    // a terminal, or another window, may write it
    const watcher = vscode.workspace.createFileSystemWatcher(new vscode.RelativePattern(cwd, '.cache/monero-jobs'));
    context.subscriptions.push(
        vscode.commands.registerCommand(COMMAND, choose),
        watcher,
        watcher.onDidCreate(changed),
        watcher.onDidChange(changed),
        watcher.onDidDelete(changed),
        vscode.workspace.onDidChangeConfiguration(event => {
            if (event.affectsConfiguration('terminal.integrated.env')) {
                changed();
            }
        }),
    );
}

module.exports = { activate, entry, footer, onChange };
