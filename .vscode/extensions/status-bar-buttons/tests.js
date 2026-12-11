// The Unit Tests and Integration Tests buttons of the status bar, each with a menu of the test areas, and the popups of the end of their
// tasks: with the time, a button that runs again the tests that failed, and the ones of the coverage report after the coverage.

const vscode = require('vscode');
const coverage = require('./coverage');
const { createMenuButton } = require('./menu');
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
// pytest --lf, the tests that failed in the last run of pytest, of whichever of the two buttons
const RERUN = 'tests: rerun failed';
// the button whose failure is run again, whose result is then the one of the button
let rerunOf;

const UNIT_TASKS = UNITS.map(test => test.task);
const INTEGRATION_TASKS = INTEGRATIONS.map(test => test.task);

function rerunFailed() {
    const blocker = running.blocker([]);
    if (blocker) {
        vscode.window.showWarningMessage(`Rerun failed waits for "${blocker}" to end`);
        return;
    }
    running.runTask(RERUN);
}

// the button of a task, if it is of one: not the ones of docker. The rerun is of the button whose failure it runs again
function groupOf(name) {
    if (name === RERUN) {
        return rerunOf;
    }
    return UNIT_TASKS.includes(name) ? 'unit' : INTEGRATION_TASKS.includes(name) ? 'integration' : undefined;
}

// the task that failed last for a button: its own, and the rerun if it is of the button
const failureOf = (tasks, group) => () => running.failure(rerunOf === group ? [...tasks, RERUN] : tasks);

// after a run of the coverage, even if some tests failed: they leave the coverage of the ones that ran
function showCoverage(name, exitCode) {
    if (name === COVERAGE_TASK && exitCode <= 1 && vscode.extensions.getExtension(COVERAGE_EXTENSION)) {
        vscode.commands.executeCommand('coverage-gutters.displayCoverage');
    }
}

function activate(context) {
    createMenuButton(context, {
        priority: 50.0,
        name: 'Unit Tests',
        key: 'unit',
        command: 'moneroPython.chooseUnitTests',
        icon: 'beaker',
        placeHolder: 'Which unit tests to run',
        items: UNITS,
        tooltip: 'run the monero-python unit tests',
        failed: failureOf(UNIT_TASKS, 'unit'),
    });
    createMenuButton(context, {
        priority: 49.9,
        name: 'Integration Tests',
        key: 'integration',
        command: 'moneroPython.chooseIntegrationTests',
        icon: 'beaker',
        placeHolder: 'Which integration tests to run',
        items: INTEGRATIONS,
        tooltip: 'run all integration tests or a selected area',
        failed: failureOf(INTEGRATION_TASKS, 'integration'),
    });

    running.onResult(/^tests: /, ({ name, exitCode, time }) => {
        const group = groupOf(name);
        // no exit code: the task was stopped
        if (exitCode === undefined || !group) {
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
        const test = [...UNITS, ...INTEGRATIONS].find(test => test.task === name);
        const rerun = {
            label: 'Rerun failed',
            run: () => {
                rerunOf = group;
                rerunFailed();
            },
        };
        reportFailure(name, time, [...(exitCode === 1 && !test?.noRerun ? [rerun] : []), ...report]);
    });
}

module.exports = { activate };
