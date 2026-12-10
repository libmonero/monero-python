// A button of the status bar that can wait for the task of another one.

const vscode = require('vscode');

// the higher the priority, the more to the left
function createButton(context, priority, name) {
    const item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, priority);
    item.name = name;
    context.subscriptions.push(item);

    // failed: the task that failed last, which colors the button until another of its tasks ends or one of them starts. highlight:
    // 'warning' or 'error', the color of a button that is not about a task
    return function show({ text, tooltip, command, waitsFor, failed, highlight, visible = true }) {
        if (!visible) {
            item.hide();
            return;
        }
        item.text = text;
        const hint = failed && typeof tooltip === 'string' ? `${tooltip}\n\nFailed: "${failed}"` : tooltip;
        item.tooltip = waitsFor ? `Waits for "${waitsFor}" to end` : hint;
        const level = failed ? 'error' : highlight;
        item.backgroundColor = level ? new vscode.ThemeColor(`statusBarItem.${level}Background`) : undefined;
        // a button that waits is gray, and a click on it does nothing
        item.color = waitsFor ? new vscode.ThemeColor('disabledForeground') : undefined;
        item.command = waitsFor ? undefined : command;
        item.show();
    };
}

module.exports = { createButton };
