// The buttons of the status bar of the tasks of .vscode/tasks.json, which wait for each other and change with the state of what their
// task starts, the menus of the builds, of the tests and of the lint, the popups of the problems that a task found and of the end of the
// builds, what ccache does and the memory that is left while one runs, the refresh of the tests after one, and the coverage report.

const builds = require('./builds');
const ccache = require('./ccache');
const coverage = require('./coverage');
const ccacheView = require('./ccache-view');
const docker = require('./docker');
const docs = require('./docs');
const jobs = require('./jobs');
const lint = require('./lint');
const memory = require('./memory');
const running = require('./running');
const tests = require('./tests');
const venv = require('./venv');

function activate(context) {
    // first: the buttons ask it what runs
    running.activate(context);
    ccache.init(context);
    docker.activate(context);
    // before Build, whose button shows the jobs and the docs
    jobs.activate(context);
    docs.activate(context);
    lint.activate(context);
    tests.activate(context);
    coverage.activate(context);
    venv.activate(context);
    builds.activate(context);
    ccacheView.activate(context);
    memory.activate(context);
}

module.exports = { activate };
