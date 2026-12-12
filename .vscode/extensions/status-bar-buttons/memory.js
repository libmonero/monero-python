// The memory that is left while a build runs, on Linux: a button next to Build that shows it every 2 seconds, yellow when it is low and
// red when it is very low. A click does nothing: when it is very low, once for each time, a popup asks whether to stop the build or to
// change the jobs, before the machine swaps until it freezes or earlyoom kills a compiler. The lowest value of each build goes to the
// popup of its end, to choose the number of jobs of the menu of the button Build.

const fs = require('fs');
const vscode = require('vscode');
const { createButton } = require('./button');
const running = require('./running');

const BUILD = /^build: /;
const INTERVAL_MS = 2000;
// the share of the memory of the machine that is still available, under which the button is yellow and red. earlyoom of the machines of
// the project stops a compiler at 6%
const WARNING = 0.2;
const LOW = 0.1;
const KIB_PER_GIB = 1024 * 1024;

const gib = kib => (kib / KIB_PER_GIB).toFixed(1);

// in KiB; the memory that is available is the free one plus the one of the caches that the kernel gives back
async function read() {
    const text = await fs.promises.readFile('/proc/meminfo', 'utf8');
    const field = name => Number(new RegExp(`^${name}:\\s+(\\d+) kB`, 'm').exec(text)?.[1]);
    return { total: field('MemTotal'), available: field('MemAvailable'), swapTotal: field('SwapTotal'), swapFree: field('SwapFree') };
}

// the lowest memory that was available while each build ran, by name of the task
const lowest = new Map();

// the sentence of the build that ended, once, or undefined if the button did not see it
function takeLowest(name) {
    const kib = lowest.get(name);
    lowest.delete(name);
    return kib === undefined ? undefined : `Lowest free memory: ${gib(kib)} GB`;
}

function stopBuilds() {
    vscode.tasks.taskExecutions.filter(execution => BUILD.test(execution.task.name)).forEach(execution => execution.terminate());
}

function activate(context) {
    if (process.platform !== 'linux') {
        return;
    }
    const show = createButton(context, 50.35, 'Build Memory');
    let timer;
    let reading = false;
    // the popup of the low memory is once for each time that it gets low
    let warned = false;
    // /proc/meminfo can not be read
    let unsupported = false;

    async function sample() {
        if (reading) {
            return;
        }
        reading = true;
        let memory;
        try {
            memory = await read();
        } catch {
            unsupported = true;
        } finally {
            reading = false;
        }
        const names = running.runningMatching(BUILD);
        // the build may have ended while the file was read
        if (!memory || !(memory.total > 0) || names.length === 0) {
            sync();
            return;
        }
        names.forEach(name => lowest.set(name, Math.min(lowest.get(name) ?? Infinity, memory.available)));
        const share = memory.available / memory.total;
        const level = share < LOW ? 'error' : share < WARNING ? 'warning' : undefined;
        show({
            text: `$(pulse) ${gib(memory.available)} GB free`,
            tooltip: [
                `${gib(memory.available)} of ${gib(memory.total)} GB of memory are available (${Math.round(100 * share)}%), ` +
                    `${gib(memory.swapTotal - memory.swapFree)} of ${gib(memory.swapTotal)} GB of swap are used.`,
                `Yellow under ${WARNING * 100}%, red under ${LOW * 100}%.`,
            ].join('\n'),
            highlight: level,
        });
        if (level === 'error' && !warned) {
            warned = true;
            vscode.window.showWarningMessage(
                `Memory is low during the build: ${gib(memory.available)} GB free. The machine may freeze or earlyoom may stop a compiler.`,
                'Stop Build',
                'Set Jobs',
            ).then(choice => {
                if (choice === 'Stop Build') {
                    stopBuilds();
                } else if (choice === 'Set Jobs') {
                    vscode.commands.executeCommand('moneroPython.setJobs');
                }
            });
        } else if (!level) {
            warned = false;
        }
    }

    // while a build runs
    function sync() {
        const building = running.runningMatching(BUILD).length > 0 && !unsupported;
        if (building && !timer) {
            timer = setInterval(sample, INTERVAL_MS);
            sample();
        } else if (!building && timer) {
            clearInterval(timer);
            timer = undefined;
            warned = false;
            lowest.clear();
            show({ visible: false });
        }
    }

    running.onChange(sync);
    context.subscriptions.push(
        { dispose: () => clearInterval(timer) },
    );
    sync();
}

module.exports = { activate, takeLowest, forget: name => lowest.delete(name) };
