// The Tests button of the status bar, whose menu asks for the kind, unit or integration, and then for the test area, and the popups of the
// end of their tasks: with the time, a button that runs again the tests that failed, and the ones of the coverage report after the coverage.

const vscode = require('vscode');
const coverage = require('./coverage');
const { createMenu, createMenuButton } = require('./menu');
const { reportFailure, reportSuccess } = require('./report');
const running = require('./running');

const UNITS = [
    { task: 'tests: unit', name: 'All', description: 'all unit tests', icon: 'check-all' },
    { task: 'tests: unit (common)', name: 'Common', description: 'common unit tests', icon: 'layers' },
    { task: 'tests: unit (daemon)', name: 'Daemon', description: 'daemon unit tests', icon: 'server' },
    { task: 'tests: unit (daemon models)', name: 'Daemon Models', description: 'daemon model unit tests', icon: 'symbol-class' },
    { task: 'tests: unit (wallet)', name: 'Wallet', description: 'all wallet unit tests', icon: 'briefcase' },
    { task: 'tests: unit (wallet models)', name: 'Wallet Models', description: 'wallet model unit tests', icon: 'symbol-class' },
    { task: 'tests: unit (wallet rpc)', name: 'Wallet RPC', description: 'wallet RPC unit tests', icon: 'server-process' },
    { task: 'tests: unit (wallet full)', name: 'Wallet Full', description: 'full wallet unit tests', icon: 'database' },
    { task: 'tests: unit (wallet keys)', name: 'Wallet Keys', description: 'keys wallet unit tests', icon: 'key' },
    { task: 'tests: unit (monero utils)', name: 'Monero Utils', description: 'Monero utilities unit tests', icon: 'tools' },
    { task: 'tests: unit (rpc connection)', name: 'RPC Connection', description: 'RPC connection unit tests', icon: 'plug' },
    { task: 'tests: unit (rpc client)', name: 'RPC Client', description: 'daemon and wallet RPC client unit tests', icon: 'radio-tower' },
    {
        task: 'tests: unit (coverage)',
        name: 'Coverage',
        description: 'all unit tests on the module of build-coverage/, with the coverage report in HTML, which VS Code opens',
        icon: 'graph',
    },
    {
        task: 'tests: unit (thread sanitizer)',
        name: 'Thread Sanitizer',
        description: 'all unit tests on the module of build-tsan/, which fail on a race',
        icon: 'pulse',
        // what failed is a race of the sanitizer too, not a test that pytest can select again
        noRerun: true,
    },
];
const INTEGRATIONS = [
    { task: 'tests: integration', name: 'All', description: 'all integration tests', icon: 'check-all' },
    { task: 'tests: integration (daemon)', name: 'Daemon', description: 'daemon integration tests', icon: 'server' },
    { task: 'tests: integration (wallet)', name: 'Wallet', description: 'all wallet integration tests', icon: 'briefcase' },
    { task: 'tests: integration (wallet rpc)', name: 'Wallet RPC', description: 'wallet RPC integration tests', icon: 'server-process' },
    { task: 'tests: integration (wallet full)', name: 'Wallet Full', description: 'full wallet integration tests', icon: 'database' },
    { task: 'tests: integration (wallet keys)', name: 'Wallet Keys', description: 'keys wallet integration tests, without docker', icon: 'key' },
    { task: 'tests: integration (rpc connection)', name: 'RPC Connection', description: 'RPC connection integration tests', icon: 'plug' },
    {
        task: 'tests: integration (thread sanitizer)',
        name: 'Thread Sanitizer',
        description: 'builds the module with ThreadSanitizer, then all integration tests on it, which fail on a race',
        icon: 'pulse',
        noRerun: true,
    },
];
// the task of the coverage, and the extension that shows in the editor the file that it writes. It makes the report that coverage.js opens too
const COVERAGE_TASK = coverage.TASK;
const COVERAGE_EXTENSION = 'ryanluker.vscode-coverage-gutters';
// pytest --lf, the tests that failed in the last run of pytest, of whichever of the two kinds
const RERUN = 'tests: rerun failed';

// the kind of each item, for the text of the button while it runs
const ALL_TESTS = [
    ...UNITS.map(test => ({ ...test, kind: 'Unit' })),
    ...INTEGRATIONS.map(test => ({ ...test, kind: 'Integration' })),
];
const TEST_TASKS = ALL_TESTS.map(test => test.task);

function rerunFailed() {
    const blocker = running.blocker([]);
    if (blocker) {
        vscode.window.showWarningMessage(`Rerun failed waits for "${blocker}" to end`);
        return;
    }
    running.runTask(RERUN);
}

// a task of the button: not the ones of docker
const isTest = name => name === RERUN || TEST_TASKS.includes(name);

// after a run of the coverage, even if some tests failed: they leave the coverage of the ones that ran
function showCoverage(name, exitCode) {
    if (name === COVERAGE_TASK && exitCode <= 1 && vscode.extensions.getExtension(COVERAGE_EXTENSION)) {
        vscode.commands.executeCommand('coverage-gutters.displayCoverage');
    }
}

// The menu of the button: the kind, the last one chosen first so that Enter repeats it, and then the areas of the kind, whose menu has the
// last area first
function createTestsMenu(context) {
    const stateKey = 'lastKind.tests';
    const kinds = [
        {
            id: 'unit',
            label: '$(beaker) Unit Tests',
            description: 'the monero-python unit tests, which need no daemon or wallet RPC server',
            short: 'Unit',
            menu: createMenu(context, { key: 'unit', title: 'Unit Tests', placeHolder: 'Which unit tests to run', items: UNITS }),
        },
        {
            id: 'integration',
            label: '$(beaker) Integration Tests',
            description: 'all the integration tests or a selected area, on the docker network',
            short: 'Integration',
            menu: createMenu(context, { key: 'integration', title: 'Integration Tests', placeHolder: 'Which integration tests to run', items: INTEGRATIONS }),
        },
    ];
    const last = () => kinds.find(kind => kind.id === context.workspaceState.get(stateKey));

    async function choose() {
        const previous = last();
        const picks = kinds
            .map(kind => ({ ...kind, description: kind === previous ? `${kind.description} (last)` : kind.description }))
            .sort((a, b) => Number(b.id === previous?.id) - Number(a.id === previous?.id));
        const kind = await vscode.window.showQuickPick(picks, { title: 'Tests', placeHolder: 'Which kind of tests' });
        if (!kind) {
            return;
        }
        await context.workspaceState.update(stateKey, kind.id);
        await kinds.find(candidate => candidate.id === kind.id).menu.choose();
    }

    // " (last: Unit Wallet)"
    const hint = () => {
        const kind = last();
        const area = kind?.menu.hint().match(/^ \(last: (.*)\)$/)?.[1];
        return kind && area ? ` (last: ${kind.short} ${area})` : '';
    };

    return { choose, hint };
}

function activate(context) {
    createMenuButton(context, {
        priority: 50.3,
        name: 'Tests',
        command: 'moneroPython.chooseTests',
        icon: 'beaker',
        items: ALL_TESTS,
        menu: createTestsMenu(context),
        tooltip: 'run the unit tests, or the integration tests of all the areas or of one',
        // "Unit Tests" for all of them, else "Unit Wallet": the kind and the area
        busyText: test => (test.name === 'All' ? `${test.kind} Tests` : `${test.kind} ${test.name}`),
        busyTooltip: test => `${test.kind} ${test.name}: ${test.description}`,
        // its own tasks, and the rerun
        failed: () => running.failure([...TEST_TASKS, RERUN]),
    });

    running.onResult(/^tests: /, ({ name, exitCode, time }) => {
        // no exit code: the task was stopped
        if (exitCode === undefined || !isTest(name)) {
            return;
        }
        showCoverage(name, exitCode);
        // 1 too: the tests that failed leave the coverage of the ones that ran
        const report = name === COVERAGE_TASK && exitCode <= 1 ? coverage.actions(time) : [];
        if (exitCode === 0) {
            reportSuccess(name, time, report.length > 0 ? 'The coverage report is ready' : undefined, report);
            return;
        }
        // 1: some tests failed. Another code: pytest did not run them, as with no tests of the marker, and there is nothing to run again
        const test = ALL_TESTS.find(test => test.task === name);
        const rerun = { label: 'Rerun failed', run: rerunFailed };
        reportFailure(name, time, [...(exitCode === 1 && !test?.noRerun ? [rerun] : []), ...report]);
    });
}

module.exports = { activate };
