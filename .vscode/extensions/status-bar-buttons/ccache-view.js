// The button ccache and its view: whether ccache is used, and what it does. The button shows the share of hits of the last build, and while
// a build runs what it has done until now; yellow if ccache is missing, off, almost full, or a folder of the builds does not use it. The
// view opens with a click: the folders of the builds that use it, the state of the cache, the last builds, and the actions on the cache.

const vscode = require('vscode');
const { createButton } = require('./button');
const ccache = require('./ccache');
const { formatTime } = require('./report');
const running = require('./running');

const COMMAND = 'moneroPython.ccache';
const BUILD = /^build: /;
// between two readings of the counters while a build runs
const LIVE_MS = 3000;
// the share of the cache that is full, from which it is warned: ccache then removes the oldest files at every build
const FULL = 0.9;
const KIB_PER_GB = 1024 * 1024;

const escape = text => String(text).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);

function size(kibibytes) {
    return kibibytes >= KIB_PER_GB / 10 ? `${(kibibytes / KIB_PER_GB).toFixed(1)} GB` : `${Math.round(kibibytes / 1024)} MB`;
}

// the problems of the state, one sentence each, which the button and the view show
function problems(model) {
    if (!model.installed) {
        return ['ccache is not installed: the builds run the compiler as it is'];
    }
    const found = [];
    if (model.settings.get('disable') === 'true') {
        found.push('ccache is disabled in its configuration (disable = true)');
    }
    const unused = model.usage.filter(item => item.state === 'unused');
    for (const item of unused) {
        found.push(`${item.name} (${item.folder}/) is built without ccache: ${item.reason}`);
    }
    const counters = model.counters;
    if (counters && counters.get('max_cache_size_kibibyte') > 0 && counters.get('cache_size_kibibyte') / counters.get('max_cache_size_kibibyte') >= FULL) {
        found.push(`the cache is ${Math.round(100 * counters.get('cache_size_kibibyte') / counters.get('max_cache_size_kibibyte'))}% full: raise it with ccache --max-size`);
    }
    return found;
}

// ---- the page

function bar(entry) {
    const parts = [['hits', entry.hits, 'hits'], ['misses', entry.misses, 'misses'], ['not-cached', entry.notCached, 'not cached']].filter(part => part[1] > 0);
    const label = parts.map(([, count, name]) => `${count} ${name}`).join(', ');
    const segments = parts.map(([kind, count, name]) => `<span class="segment ${kind}" style="flex:${count} 1 0%" title="${count} ${name}"></span>`).join('');
    return `<div class="bar" role="img" aria-label="${escape(label)}">${segments}</div>`;
}

function renderHistory(history) {
    if (history.length === 0) {
        return '<p class="muted">No build has compiled anything since the view was added: the builds that do will be here.</p>';
    }
    const rows = history.map(entry => {
        const rate = ccache.hitRate(entry);
        return `<tr>
            <td>${escape(entry.name.replace(BUILD, ''))}${entry.exitCode === 0 ? '' : ' <span class="failed">failed</span>'}</td>
            <td class="bar-cell">${bar(entry)}</td>
            <td class="number">${entry.hits}</td><td class="number">${entry.misses}</td><td class="number">${entry.notCached}</td>
            <td class="number">${rate === undefined ? '–' : `${rate}%`}</td>
            <td class="number">${entry.time === undefined ? '–' : formatTime(entry.time)}</td>
            <td class="muted nowrap">${escape(new Date(entry.at).toLocaleString())}</td>
        </tr>`;
    }).join('');
    return `<table>
        <thead><tr><th>Build</th><th></th><th class="number">Hits</th><th class="number">Misses</th><th class="number">Not cached</th><th class="number">Hit rate</th><th class="number">Time</th><th>When</th></tr></thead>
        <tbody>${rows}</tbody></table>`;
}

function renderUsage(usage) {
    const labels = { used: ['✓', 'used', 'ok'], unused: ['✕', 'not used', 'bad'], missing: ['–', 'not built', 'muted'], unknown: ['?', 'unknown', 'muted'] };
    const rows = usage.map(item => {
        const [icon, text, kind] = labels[item.state];
        return `<tr><td class="nowrap">${escape(item.name)}</td><td class="muted"><code>${escape(item.folder)}/</code></td>
            <td class="${kind} nowrap"><span aria-hidden="true">${icon}</span> ${text}</td><td class="muted">${escape(item.reason)}</td></tr>`;
    }).join('');
    return `<table><thead><tr><th>Build</th><th>Folder</th><th>ccache</th><th>Note</th></tr></thead><tbody>${rows}</tbody></table>`;
}

function renderTiles(model) {
    const counters = model.counters;
    if (!counters) {
        return '<p class="muted">The statistics need ccache 4.5 or newer.</p>';
    }
    const hits = (counters.get('direct_cache_hit') ?? 0) + (counters.get('preprocessed_cache_hit') ?? 0);
    const misses = counters.get('cache_miss') ?? 0;
    const rate = ccache.hitRate({ hits, misses });
    const used = counters.get('cache_size_kibibyte') ?? 0;
    const max = counters.get('max_cache_size_kibibyte') ?? 0;
    const share = max > 0 ? used / max : 0;
    const zeroed = counters.get('stats_zeroed_timestamp') ?? 0;
    const since = zeroed > 0 ? `since ${escape(new Date(zeroed * 1000).toLocaleDateString())}` : 'since the cache was made';
    const notCached = ccache.NOT_CACHED.reduce((sum, key) => sum + (counters.get(key) ?? 0), 0);
    return `<div class="tiles">
        <div class="tile"><div class="figure">${rate === undefined ? '–' : `${rate}%`}</div><div class="caption">hit rate, ${since}</div>
            <div class="detail">${hits} hits, ${misses} misses</div></div>
        <div class="tile"><div class="figure">${size(used)}</div><div class="caption">of ${max > 0 ? size(max) : '?'} used</div>
            <div class="meter ${share >= FULL ? 'full' : ''}" role="img" aria-label="${Math.round(100 * share)}% full"><span style="width:${Math.min(100, Math.round(100 * share))}%"></span></div></div>
        <div class="tile"><div class="figure">${counters.get('files_in_cache') ?? 0}</div><div class="caption">files in the cache</div></div>
        <div class="tile"><div class="figure">${notCached}</div><div class="caption">sources not cached</div>
            <div class="detail">the precompiled header, options that ccache does not know</div></div>
    </div>`;
}

function renderPage(model, building, nonce) {
    const found = problems(model);
    const notices = found.length === 0
        ? '<p class="ok"><span aria-hidden="true">✓</span> ccache is installed, on, and every folder of the builds that exists uses it.</p>'
        : `<ul class="notices">${found.map(text => `<li><span aria-hidden="true">⚠</span> ${escape(text)}</li>`).join('')}</ul>`;
    const subtitle = model.installed
        ? `${escape(model.version)} · cache in <code>${escape(model.settings.get('cache_dir') ?? '?')}</code> · ${escape(model.settings.get('max_size') ?? '?')} at most`
        : 'not installed';
    const disabled = !model.installed || building ? 'disabled' : '';
    const button = (command, label, title) => `<button data-command="${command}" title="${escape(title)}" ${disabled}>${label}</button>`;
    return `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<!-- the widths of the bars are style attributes, which a nonce does not allow -->
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'nonce-${nonce}'; style-src-attr 'unsafe-inline'; script-src 'nonce-${nonce}';">
<title>ccache</title>
<style nonce="${nonce}">
  body { --hits: #338ced; --misses: #e76624; --not-cached: #8a8a8a; --good: var(--vscode-testing-iconPassed, #3fb950); --warn: var(--vscode-editorWarning-foreground, #d29922); --bad: var(--vscode-errorForeground, #f85149);
         font-family: var(--vscode-font-family); font-size: var(--vscode-font-size); color: var(--vscode-foreground); padding: 1rem 1.5rem; max-width: 64rem; }
  body.vscode-light, body.vscode-high-contrast-light { --hits: #257de0; --misses: #f47230; --not-cached: #8a8a8a; }
  h1 { font-size: 1.6em; margin: 0 0 .2em; font-weight: 600; }
  h2 { font-size: 1.1em; margin: 1.8em 0 .6em; font-weight: 600; }
  code { font-family: var(--vscode-editor-font-family); }
  .muted { color: var(--vscode-descriptionForeground); }
  .ok { color: var(--good); } .bad { color: var(--bad); } .failed { color: var(--bad); font-size: .85em; }
  .notices { list-style: none; padding: 0; margin: 1em 0; } .notices li { color: var(--warn); margin: .3em 0; }
  .actions { margin: 1em 0; display: flex; gap: .5rem; flex-wrap: wrap; }
  button { background: var(--vscode-button-secondaryBackground); color: var(--vscode-button-secondaryForeground); border: 0; padding: .35rem .8rem; cursor: pointer; border-radius: 2px; font: inherit; }
  button:hover:not([disabled]) { background: var(--vscode-button-secondaryHoverBackground); }
  button[disabled] { opacity: .5; cursor: default; }
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr)); gap: 1rem; margin: 1em 0; }
  .tile { background: var(--vscode-editorWidget-background, transparent); border: 1px solid var(--vscode-editorWidget-border, var(--vscode-panel-border)); border-radius: 4px; padding: .8rem 1rem; }
  .figure { font-size: 2em; font-weight: 600; line-height: 1.1; } .caption { color: var(--vscode-descriptionForeground); margin-top: .2em; } .detail { color: var(--vscode-descriptionForeground); font-size: .85em; margin-top: .4em; }
  .meter { height: 8px; margin-top: .6em; background: var(--vscode-editorWidget-border, var(--vscode-panel-border)); border-radius: 4px; overflow: hidden; }
  .meter span { display: block; height: 100%; background: var(--hits); border-radius: 4px; } .meter.full span { background: var(--warn); }
  table { border-collapse: collapse; width: 100%; } th, td { text-align: left; padding: .35rem .6rem .35rem 0; vertical-align: middle; border-bottom: 1px solid var(--vscode-panel-border); }
  th { font-weight: 600; color: var(--vscode-descriptionForeground); } .number { text-align: right; font-variant-numeric: tabular-nums; }
  .bar-cell { width: 28%; }
  .bar { display: flex; gap: 2px; height: 8px; width: 100%; min-width: 8rem; } .segment { min-width: 2px; }
  .nowrap, .number { white-space: nowrap; } code { overflow-wrap: anywhere; }
  .segment:first-child { border-radius: 4px 0 0 4px; } .segment:last-child { border-radius: 0 4px 4px 0; } .segment:only-child { border-radius: 4px; }
  .hits { background: var(--hits); } .misses { background: var(--misses); } .not-cached { background: var(--not-cached); }
  .legend { display: flex; gap: 1.2rem; margin: .4rem 0 .8rem; color: var(--vscode-descriptionForeground); } .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: .4em; }
  @media (forced-colors: active) { .segment { background: CanvasText; } .misses { background-image: repeating-linear-gradient(45deg, Canvas 0 2px, transparent 2px 4px); } .not-cached { background-image: repeating-linear-gradient(135deg, Canvas 0 2px, transparent 2px 4px); } }
</style></head>
<body>
<h1>ccache</h1>
<div class="muted">${subtitle}</div>
${notices}
<div class="actions">
  <button data-command="refresh">Refresh</button>
  ${button('cleanup', 'Clean up', 'remove what the cache does not need (ccache --cleanup)')}
  ${button('zero', 'Zero statistics', 'start the counters again (ccache --zero-stats)')}
  ${button('clear', 'Clear cache', 'remove every file of the cache (ccache --clear)')}
  ${model.installed ? '<button data-command="report" title="the whole of ccache --show-stats -vv, in the Output">Full report</button>' : ''}
</div>
${building ? '<p class="muted">The actions wait while a build runs.</p>' : ''}
${model.installed ? `<h2>The cache</h2>${renderTiles(model)}` : ''}
${model.installed ? `<h2>Where it is used</h2>${renderUsage(model.usage)}` : ''}
<h2>The last builds</h2>
<div class="legend"><span><i class="hits"></i>hits</span><span><i class="misses"></i>misses</span><span><i class="not-cached"></i>not cached</span></div>
${renderHistory(model.history)}
<script nonce="${nonce}">
  const vscode = acquireVsCodeApi();
  document.addEventListener('click', event => {
    const button = event.target.closest('button[data-command]');
    if (button && !button.disabled) { vscode.postMessage({ command: button.dataset.command }); }
  });
</script>
</body></html>`;
}

// ---- the button and the panel

function activate(context) {
    const root = vscode.workspace.workspaceFolders[0].uri.fsPath;
    const show = createButton(context, 50.36, 'ccache');
    const output = vscode.window.createOutputChannel('ccache');
    let model;
    let live;
    let panel;
    let timer;
    let reading = false;
    let again = false;

    const building = () => running.runningMatching(BUILD)[0];

    function render() {
        if (!model) {
            return;
        }
        const found = problems(model);
        const last = model.history[0];
        let text;
        let tooltip;
        if (!model.installed) {
            text = '$(warning) ccache';
            tooltip = found[0];
        } else if (live) {
            text = `$(database) ccache ${live.hits}/${live.hits + live.misses}`;
            tooltip = `${live.hits} hits of ${live.hits + live.misses} sources that could be cached in this build${live.notCached > 0 ? `, ${live.notCached} not cached` : ''}`;
        } else {
            const rate = last && ccache.hitRate(last);
            const used = model.counters?.get('cache_size_kibibyte');
            text = `$(database) ccache ${rate !== undefined ? `${rate}%` : used === undefined ? '' : size(used)}`.trim();
            tooltip = last ? `Last build: ${last.name.replace(BUILD, '')}, ${ccache.describe(last)}` : 'ccache';
        }
        show({
            text,
            tooltip: [tooltip, ...found.map(item => `⚠ ${item}`), 'Click for the details.'].join('\n'),
            command: COMMAND,
            highlight: found.length > 0 ? 'warning' : undefined,
        });
    }

    // a refresh that is asked while another one reads is done after it: what the first read may be older than what was asked
    async function refresh() {
        if (reading) {
            again = true;
            return;
        }
        reading = true;
        try {
            do {
                again = false;
                const [status, usage] = await Promise.all([ccache.status(), ccache.usage(root)]);
                model = { ...status, usage, history: ccache.history() };
            } while (again);
        } finally {
            reading = false;
        }
        render();
        if (panel) {
            panel.webview.html = renderPage(model, Boolean(building()), nonce());
        }
    }

    const nonce = () => Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2);

    // while a build runs, what ccache does for it
    function sync() {
        const name = building();
        if (name && !timer) {
            timer = setInterval(async () => {
                const current = building();
                live = current ? await ccache.live(current) : undefined;
                render();
            }, LIVE_MS);
        } else if (!name && timer) {
            clearInterval(timer);
            timer = undefined;
            live = undefined;
            refresh();
        }
        if (panel && model) {
            panel.webview.html = renderPage(model, Boolean(name), nonce());
        }
    }

    // what a button of the page asks
    async function act(command) {
        if (command === 'refresh') {
            return refresh();
        }
        if (building()) {
            return undefined;
        }
        if (command === 'report') {
            output.replace((await ccache.act('report')) ?? 'ccache did not answer');
            output.show(true);
            return undefined;
        }
        const warning = {
            zero: ['Zero the statistics of ccache?', 'The counters of the whole cache, also of the other projects that use it, start again from 0.'],
            clear: ['Clear the cache of ccache?', 'Every file of the cache is removed, also the ones of the other projects that use it: the next builds compile everything.'],
        }[command];
        if (warning && await vscode.window.showWarningMessage(warning[0], { modal: true, detail: warning[1] }, 'Continue') !== 'Continue') {
            return undefined;
        }
        await ccache.act(command);
        return refresh();
    }

    function open() {
        if (panel) {
            panel.reveal();
        } else {
            panel = vscode.window.createWebviewPanel('moneroPythonCcache', 'ccache', vscode.ViewColumn.Active, { enableScripts: true });
            panel.onDidDispose(() => {
                panel = undefined;
            }, undefined, context.subscriptions);
            panel.webview.onDidReceiveMessage(message => act(message.command), undefined, context.subscriptions);
        }
        refresh();
    }

    ccache.onChange(refresh);
    running.onChange(sync);
    context.subscriptions.push(
        vscode.commands.registerCommand(COMMAND, open),
        output,
        { dispose: () => clearInterval(timer) },
    );
    refresh();
}

module.exports = { activate };
