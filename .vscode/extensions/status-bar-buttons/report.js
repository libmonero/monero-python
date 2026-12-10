// The popups of the end of a task: the one of a failure, with a button that shows the terminal and the ones of the caller, and the one
// of a success that took long.

const vscode = require('vscode');

// a shorter task that succeeds shows no popup
const LONG_MS = 30000;

const showTerminal = () => vscode.commands.executeCommand('workbench.action.terminal.focus');

function formatTime(milliseconds) {
    const seconds = Math.round(milliseconds / 1000);
    return seconds < 60 ? `${seconds} s` : `${Math.floor(seconds / 60)} min ${seconds % 60} s`;
}

// detail: a sentence after the result, as what the build found about the cache of the compiler and the memory
const withDetail = (message, detail) => (detail ? `${message}. ${detail}` : message);

// actions: [{ label, run }], the buttons after "Show Terminal"
function reportFailure(name, time, actions = [], detail = undefined) {
    const after = time === undefined ? '' : ` after ${formatTime(time)}`;
    const buttons = [{ label: 'Show Terminal', run: showTerminal }, ...actions];
    vscode.window.showErrorMessage(withDetail(`${name} failed${after}`, detail), ...buttons.map(button => button.label)).then(choice => {
        buttons.find(button => button.label === choice)?.run();
    });
}

function reportSuccess(name, time, detail = undefined) {
    if (time === undefined || time >= LONG_MS) {
        const took = time === undefined ? '' : ` in ${formatTime(time)}`;
        vscode.window.showInformationMessage(withDetail(`${name} succeeded${took}`, detail));
    }
}

module.exports = { reportFailure, reportSuccess, showTerminal, formatTime };
