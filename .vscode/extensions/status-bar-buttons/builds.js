// The button "Build", whose menu builds, rebuilds or cleans one of the variants of the module of .vscode/tasks.json, and has the number of jobs and the docs, and the end of every build: a popup with the
// result and the time of the ones that failed or that were long, and the tests of the Testing panel read again after a build of the
// module, which they can not import while it is linked.

const vscode = require('vscode');
const ccache = require('./ccache');
const docs = require('./docs');
const jobs = require('./jobs');
const memory = require('./memory');
const { createActionMenu, createMenuButton } = require('./menu');
const { reportFailure, reportSuccess } = require('./report');
const running = require('./running');

const BUILD = /^build: /;
// the build of the module that the tests import
const MODULE = 'build: monero-python';
// What the menu does, as Build, Rebuild and Clean of Visual Studio, and to which variant of the module, as the configurations of an IDE. A rebuild is a task that only
// runs the clean and the build in sequence; the clean takes the module of the folder and not monero-cpp, which the build of the module
// builds first and only if it changed. "rebuild: monero-cpp" and "clean: monero-cpp" are for Run Task: it is long, and not often needed
const ACTIONS = [
    { id: 'build', name: 'Build', description: 'build monero-cpp if it changed, then the module', icon: 'gear', busy: 'Building' },
    { id: 'rebuild', name: 'Rebuild', description: 'clean the module, then build it again', icon: 'refresh', busy: 'Rebuilding' },
    { id: 'clean', name: 'Clean', description: 'remove the objects and the module of its folder, not monero-cpp', icon: 'trash', busy: 'Cleaning' },
];
const TARGETS = [
    {
        name: 'Release',
        variant: '',
        icon: 'gear',
        description: 'optimized, the module that the tests import, in build/',
        tasks: { build: MODULE, rebuild: 'rebuild: monero-python', clean: 'clean: monero-python module' },
    },
    {
        name: 'Debug',
        variant: ' (debug)',
        icon: 'bug',
        description: 'with the symbols and no optimization, and monero-cpp and monero-project with their symbols, in build/debug/, for the debugger',
        tasks: {
            build: 'build: monero-python module (debug)',
            rebuild: 'rebuild: monero-python module (debug)',
            clean: 'clean: monero-python module (debug)',
        },
    },
    {
        name: 'Coverage',
        variant: ' (coverage)',
        icon: 'graph',
        description: 'with gcov, and monero-cpp with it, in build/coverage/, for the coverage',
        tasks: {
            build: 'build: monero-python module (coverage)',
            rebuild: 'rebuild: monero-python module (coverage)',
            clean: 'clean: monero-python module (coverage)',
        },
    },
    {
        name: 'Thread sanitizer',
        variant: ' (thread sanitizer)',
        icon: 'pulse',
        description: 'with ThreadSanitizer, and monero-cpp and monero-project with it, in build/tsan/, for the races between threads',
        tasks: {
            build: 'build: monero-python module (thread sanitizer)',
            rebuild: 'rebuild: monero-python module (thread sanitizer)',
            clean: 'clean: monero-python module (thread sanitizer)',
        },
    },
    {
        name: 'Wheel',
        variant: ' (wheel)',
        icon: 'package',
        description: 'the wheel for the Python of the environment, repaired for the system (auditwheel, delocate or delvewheel), in wheelhouse/; clean removes it too',
        tasks: {
            build: 'build: monero-python wheel',
            rebuild: 'rebuild: monero-python wheel',
            clean: 'clean: monero-python wheel',
        },
    },
];
// The tasks that the button follows, so that it spins while one runs, waits for the ones of the others and not for its own, and is red when
// one fails: each action on each target, in the order that the rebuild comes before the clean and the build that it runs, and the steps
// that the builds run first, which are not in the menu. "busy" is the text while it runs: the step of monero-cpp has the one of its variant
// of the module, and the plain monero-cpp, which the build of the module for the debugger runs first too, is "Building" until the next
// step says what it is
const BUILDS = [
    ...['rebuild', 'clean', 'build'].flatMap(id => {
        const action = ACTIONS.find(action => action.id === id);
        return TARGETS.map(target => ({
            task: target.tasks[id],
            name: `${action.name} ${target.name}`,
            busy: `${action.busy}${target.variant}`,
            description: target.description,
        }));
    }),
    { task: 'rebuild: monero-cpp', name: 'Rebuild monero-cpp', busy: 'Rebuilding', description: 'monero-project and monero-cpp from scratch' },
    { task: 'clean: monero-cpp', name: 'Clean monero-cpp', busy: 'Cleaning', description: 'clean monero-project and monero-cpp' },
    { task: 'build: monero-cpp', name: 'monero-cpp', busy: 'Building', description: 'monero-project and monero-cpp' },
    { task: 'build: monero-cpp (coverage)', name: 'monero-cpp (coverage)', busy: 'Building (coverage)', description: 'monero-cpp with gcov' },
    {
        task: 'build: monero-cpp (thread sanitizer)',
        name: 'monero-cpp (thread sanitizer)',
        busy: 'Building (thread sanitizer)',
        description: 'monero-project and monero-cpp with ThreadSanitizer',
    },
    { task: 'build: monero-project (debug)', name: 'monero-project (debug info)', busy: 'Building (debug)', description: 'monero-project optimized and with the symbols' },
    { task: 'build: monero-cpp with debug info', name: 'monero-cpp (debug info)', busy: 'Building (debug)', description: 'monero-cpp optimized and with the symbols' },
];
// what ccache did in the last build that compiled something, for the tooltip of the button
let lastCcache;

function activate(context) {
    const render = createMenuButton(context, {
        priority: 50.4,
        name: 'Build',
        command: 'moneroPython.build',
        icon: 'gear',
        items: BUILDS,
        menu: createActionMenu(context, {
            key: 'build',
            title: 'Build',
            actions: ACTIONS,
            targets: TARGETS,
            tasks: BUILDS.map(build => build.task),
            // after the actions: the number of compilers, and the docs
            extras: () => [jobs.entry(), docs.entry()].filter(Boolean),
        }),
        tooltip: 'build, rebuild or clean the module, for the tests, the debugger, the coverage or the thread sanitizer; the menu also has the number of jobs and the docs',
        footer: () => `${lastCcache ? `\n\nLast build: ${lastCcache}` : ''}${jobs.footer()}${docs.footer()}`,
        busyText: build => build.busy,
        busyTooltip: build => `${build.name}: ${build.description}`,
        // the docs that are built, which the button stops with a click
        otherBusy: docs.busy,
    });
    // a new number of jobs
    jobs.onChange(render);

    // a clean is quick: only a failure is worth a popup
    running.onResult(/^clean: /, ({ name, exitCode, time }) => {
        if (exitCode !== undefined && exitCode !== 0) {
            reportFailure(name, time);
        }
    });
    running.onStart(BUILD, ({ name }) => ccache.start(name));
    running.onResult(BUILD, async ({ name, exitCode, time }) => {
        // no exit code: the task was stopped
        if (exitCode === undefined) {
            ccache.forget(name);
            memory.forget(name);
            return;
        }
        if (exitCode === 0 && name === MODULE) {
            vscode.commands.executeCommand('testing.refreshTests');
        }
        // before the wait for ccache: the monitor of the memory may stop with the end of the task
        const lowest = memory.takeLowest(name);
        const result = await ccache.finish(name);
        const cache = result && `ccache: ${ccache.describe(result)}`;
        if (result) {
            lastCcache = `${name.replace(BUILD, '')}, ${ccache.describe(result)}`;
            // the tooltip, and the view of ccache
            running.notify();
            ccache.record({ name, at: Date.now(), time, exitCode, ...result });
        }
        const detail = [cache, lowest].filter(Boolean).join('. ');
        if (exitCode !== 0) {
            reportFailure(name, time, [
                { label: 'Show Problems', run: () => vscode.commands.executeCommand('workbench.actions.view.problems') },
            ], detail);
            return;
        }
        reportSuccess(name, time, detail);
    });
}

module.exports = { activate };
