// The menu of a button that runs one of its tasks: the last one chosen is the first of the list, so that Enter repeats it, and the
// button shows it in its tooltip. And the button of Build, Lint and the tests, which is made of a menu and of the state of its tasks.

const vscode = require('vscode');
const { createButton } = require('./button');
const running = require('./running');

// items: [{ task, name, description, icon }]. title: the name of the button
function createMenu(context, { key, title, placeHolder, items }) {
    const stateKey = `lastChoice.${key}`;
    const last = () => items.find(item => item.task === context.workspaceState.get(stateKey));

    async function choose() {
        const previous = last();
        const picks = items
            .map(item => ({
                label: `$(${item.icon}) ${item.name}`,
                description: item === previous ? `${item.description} (last)` : item.description,
                task: item.task,
            }))
            .sort((a, b) => Number(b.task === previous?.task) - Number(a.task === previous?.task));
        const choice = await vscode.window.showQuickPick(picks, { placeHolder });
        if (!choice) {
            return;
        }
        // a task may have started while the menu was open, and two at once take up the memory of the machine
        const tasks = items.map(item => item.task);
        const blocker = running.blocker(tasks) ?? tasks.find(task => running.isRunning(task));
        if (blocker) {
            vscode.window.showWarningMessage(`${title} waits for "${blocker}" to end`);
            return;
        }
        await context.workspaceState.update(stateKey, choice.task);
        running.runTask(choice.task);
    }

    // for a tooltip
    const hint = () => (last() ? ` (last: ${last().name})` : '');

    return { choose, hint };
}

// A menu of two steps, as the one of Build, Rebuild and Clean in Visual Studio: what to do, and then to which variant. The actions are
// always in the same order, so that the first is the one that Enter chooses; the targets have the last one chosen first, for any action,
// as the configuration of an IDE. The tasks of a target are by action.
//   actions  [{ id, name, description, icon }]
//   targets  [{ name, description, icon, tasks: { <action id>: task } }]
//   tasks    the tasks of the button, which a task of another button may not wait for
//   extras   a function of the entries that follow the actions, for what is not an action on a variant: [{ label, description, run }]
function createActionMenu(context, { key, title, actions, targets, tasks, extras }) {
    const stateKey = `lastTarget.${key}`;
    const last = () => targets.find(target => target.name === context.workspaceState.get(stateKey));

    async function choose() {
        const entries = extras?.() ?? [];
        const first = await vscode.window.showQuickPick(
            [
                ...actions.map(action => ({ label: `$(${action.icon}) ${action.name}`, description: action.description, action })),
                ...(entries.length > 0 ? [{ label: '', kind: vscode.QuickPickItemKind.Separator }] : []),
                ...entries.map(entry => ({ label: entry.label, description: entry.description, entry })),
            ],
            { title, placeHolder: 'What to do' },
        );
        if (first?.entry) {
            await first.entry.run();
            return;
        }
        const action = first?.action;
        if (!action) {
            return;
        }
        const previous = last();
        const picks = targets
            .map(target => ({
                label: `$(${target.icon}) ${target.name}`,
                description: target === previous ? `${target.description} (last)` : target.description,
                target,
            }))
            .sort((a, b) => Number(b.target === previous) - Number(a.target === previous));
        const target = (await vscode.window.showQuickPick(picks, { title: action.name, placeHolder: `Which variant to ${action.name.toLowerCase()}` }))?.target;
        if (!target) {
            return;
        }
        // a task may have started while the menu was open, and two at once take up the memory of the machine
        const blocker = running.blocker(tasks) ?? tasks.find(task => running.isRunning(task));
        if (blocker) {
            vscode.window.showWarningMessage(`${title} waits for "${blocker}" to end`);
            return;
        }
        await context.workspaceState.update(stateKey, target.name);
        running.runTask(target.tasks[action.id]);
    }

    // for a tooltip
    const hint = () => (last() ? ` (last: ${last().name})` : '');

    return { choose, hint };
}

// A button of the status bar with a menu of tasks: its icon spins while one of them runs, and a click then asks whether to stop it. It
// waits, gray, while a task of another button runs, and it is red after a task of its own failed.
//   name       its name in the status bar, its text, and what it is called in the popups
//   command    the id of the command of its menu
//   tooltip    what it does, to which the last choice is added; footer() adds more
//   busyText   the text next to the spinning icon, by default the name and the one of the task, but not "All"
//   otherBusy  a function of what the button shows while something that is not one of its tasks runs, as the docs that are built:
//              { text, tooltip, command }, or nothing
//   failed     the task that failed, by default the last of its tasks that ended if it failed
//   menu       its menu, by default the one of createMenu on the items
// Returns the function that renders it, for what changes with no task that starts or ends.
function createMenuButton(context, { priority, name, key, command, icon, placeHolder, items, tooltip, footer, busyText, busyTooltip, failed, otherBusy, menu: customMenu }) {
    const show = createButton(context, priority, name);
    const menu = customMenu ?? createMenu(context, { key, title: name, placeHolder, items });
    const tasks = items.map(item => item.task);

    const render = () => {
        const busy = items.find(item => running.isRunning(item.task));
        const text = busyText ?? (item => (item.name === 'All' ? name : `${name} ${item.name}`));
        const other = busy ? undefined : otherBusy?.();
        show({
            text: busy ? `$(sync~spin) ${text(busy)}` : other ? other.text : `$(${icon}) ${name}`,
            tooltip: busy ? (busyTooltip ?? (item => item.description))(busy) : other ? other.tooltip : `${tooltip}${menu.hint()}${footer?.() ?? ''}`,
            command: busy ? running.runCommand(name, busy.task) : other ? other.command : command,
            waitsFor: busy || other ? undefined : running.blocker(tasks),
            failed: failed ? failed() : running.failure(tasks),
        });
    };

    running.onChange(render);
    context.subscriptions.push(vscode.commands.registerCommand(command, async () => {
        await menu.choose();
        render();
    }));
    render();
    return render;
}

module.exports = { createMenu, createActionMenu, createMenuButton };
