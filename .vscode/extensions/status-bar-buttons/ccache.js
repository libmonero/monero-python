// ccache, for the builds and for the view of it: what it did during each build (the counters of `ccache --print-stats` when the task starts
// and when it ends, and the difference), its state and its settings, whether the folders of the builds use it, and the actions on it. The
// cache is the one of the user, not of the project, so the counters are only reset by the action that asks for it.

const childProcess = require('child_process');
const fs = require('fs');
const path = require('path');

const TIMEOUT_MS = 5000;
// the counters that tell what was not cached: the sources that use the precompiled header of the bindings, and the options that ccache
// does not know
const NOT_CACHED = ['could_not_use_precompiled_header', 'unsupported_compiler_option', 'unsupported_code_directive'];
const HISTORY_KEY = 'ccache.history';
const MAX_HISTORY = 20;
// the folders of the builds, from the root of the workspace. monero-cpp has one folder for all its variants but the sanitizer, monero-project
// one for each variant
const FOLDERS = [
    { name: 'Module', folder: 'build/release' },
    { name: 'Module (debug)', folder: 'build/debug' },
    { name: 'Module (coverage)', folder: 'build/coverage' },
    { name: 'Module (thread sanitizer)', folder: 'build/tsan' },
    { name: 'Module (wheel)', folder: 'build/wheel' },
    { name: 'monero-cpp', folder: 'external/monero-cpp/build' },
    { name: 'monero-cpp (thread sanitizer)', folder: 'build/tsan-monero-cpp' },
    { name: 'monero-project', folder: 'external/monero-cpp/external/monero-project/build/release' },
    { name: 'monero-project (debug)', folder: 'external/monero-cpp/external/monero-project/build/debug' },
    { name: 'monero-project (thread sanitizer)', folder: 'external/monero-cpp/external/monero-project/build/tsan' },
];
// the most folders that the search of a compile rule looks into
const MAX_FOLDERS_SEARCHED = 300;

// the promises of the counters at the start of the tasks that run, by name
const snapshots = new Map();
const listeners = [];
// where the history of the builds is kept
let storage;

// what the command writes, or undefined if it failed or is not there
function run(args) {
    return new Promise(resolve => {
        childProcess.execFile('ccache', args, { timeout: TIMEOUT_MS, maxBuffer: 4 * 1024 * 1024 }, (error, stdout) => resolve(error ? undefined : stdout));
    });
}

// the counters, or undefined without ccache, or with a version before 4.5, which has no --print-stats
async function read() {
    const output = await run(['--print-stats']);
    if (output === undefined) {
        return undefined;
    }
    const counters = new Map();
    for (const line of output.split('\n')) {
        const [key, value] = line.split('\t');
        if (key && /^\d+$/.test(value)) {
            counters.set(key, Number(value));
        }
    }
    return counters.size > 0 ? counters : undefined;
}

// what happened between two readings of the counters
function difference(before, after) {
    const change = key => (after.get(key) ?? 0) - (before.get(key) ?? 0);
    return {
        hits: change('direct_cache_hit') + change('preprocessed_cache_hit'),
        misses: change('cache_miss'),
        notCached: NOT_CACHED.reduce((sum, key) => sum + change(key), 0),
    };
}

const isEmpty = result => result.hits + result.misses + result.notCached === 0;

// the share of the sources that could be cached and were, in percent, or undefined if there were none
const hitRate = ({ hits, misses }) => (hits + misses > 0 ? Math.round(100 * hits / (hits + misses)) : undefined);

// a sentence, as "92 hits, 8 misses (92%), 6 not cached"
function describe(result) {
    const { hits, misses, notCached } = result;
    const parts = [];
    if (hits + misses > 0) {
        parts.push(`${hits} hit${hits === 1 ? '' : 's'}, ${misses} miss${misses === 1 ? '' : 'es'} (${hitRate(result)}%)`);
    }
    if (notCached > 0) {
        parts.push(`${notCached} not cached`);
    }
    return parts.join(', ');
}

function start(name) {
    snapshots.set(name, read());
}

// no counters for a task that was stopped
function forget(name) {
    snapshots.delete(name);
}

// what the task that runs did until now, or undefined if it started before ccache was read
async function live(name) {
    const before = await snapshots.get(name);
    const after = before && await read();
    return after ? difference(before, after) : undefined;
}

// what the task that ended did, or undefined if it compiled nothing or ccache did not answer
async function finish(name) {
    const result = await live(name);
    snapshots.delete(name);
    return result && !isEmpty(result) ? result : undefined;
}

function init(context) {
    storage = context.workspaceState;
}

const onChange = listener => listeners.push(listener);
const notify = () => listeners.forEach(listener => listener());

// the last builds that compiled something, the newest first: [{ name, at, time, exitCode, hits, misses, notCached }]
const history = () => storage?.get(HISTORY_KEY) ?? [];

async function record(entry) {
    await storage?.update(HISTORY_KEY, [entry, ...history()].slice(0, MAX_HISTORY));
    notify();
}

// its version, its settings and the counters of the whole cache, or { installed: false }
async function status() {
    const [version, config, counters] = await Promise.all([run(['--version']), run(['--show-config']), read()]);
    if (version === undefined) {
        return { installed: false };
    }
    const settings = new Map();
    for (const line of (config ?? '').split('\n')) {
        const match = /^\([^)]*\) (\w+) = (.*)$/.exec(line);
        if (match) {
            settings.set(match[1], match[2]);
        }
    }
    return { installed: true, version: version.split('\n')[0], settings, counters };
}

async function readText(file) {
    try {
        return await fs.promises.readFile(file, 'utf8');
    } catch {
        return undefined;
    }
}

// whether the first rule that compiles a source of the folder runs ccache, or undefined if there is none: the rules are in the
// build.make of the targets, in the folders CMakeFiles/<target>.dir, near the top
async function compilesWithCcache(root) {
    const queue = [root];
    for (let seen = 0; queue.length > 0 && seen < MAX_FOLDERS_SEARCHED; seen++) {
        const folder = queue.shift();
        let entries;
        try {
            entries = await fs.promises.readdir(folder, { withFileTypes: true });
        } catch {
            continue;
        }
        for (const entry of entries.filter(entry => entry.isDirectory())) {
            const full = path.join(folder, entry.name);
            if (path.basename(folder) === 'CMakeFiles' && entry.name.endsWith('.dir')) {
                const rule = (await readText(path.join(full, 'build.make')))?.split('\n').find(line => /\$\(C(XX)?_FLAGS\).*-MD -MT/.test(line));
                if (rule) {
                    return /\bccache\b/.test(rule);
                }
            } else if (!['.git', 'Testing', '_deps'].includes(entry.name)) {
                queue.push(full);
            }
        }
    }
    return undefined;
}

// a value of CMakeCache.txt
const cacheValue = (text, name) => new RegExp(`^${name}:[A-Z]+=(.*)$`, 'm').exec(text)?.[1];

// for each folder of the builds: { name, folder, state: 'missing' | 'used' | 'unused' | 'unknown', reason }
async function usage(root) {
    return Promise.all(FOLDERS.map(async ({ name, folder }) => {
        const cache = await readText(path.join(root, folder, 'CMakeCache.txt'));
        if (cache === undefined) {
            return { name, folder, state: 'missing', reason: 'not built' };
        }
        const used = await compilesWithCcache(path.join(root, folder));
        if (used === undefined) {
            return { name, folder, state: 'unknown', reason: 'no rule that compiles a source was found' };
        }
        if (used) {
            const reason = cacheValue(cache, 'USE_PCH') === 'ON' ? 'the sources that use the precompiled header are not cached' : '';
            return { name, folder, state: 'used', reason };
        }
        const reason = cacheValue(cache, 'USE_CCACHE') === 'OFF'
            ? `USE_CCACHE is OFF in ${folder}/CMakeCache.txt: configure with -DUSE_CCACHE=ON`
            : 'the compile commands do not run ccache';
        return { name, folder, state: 'unused', reason };
    }));
}

// the actions on the whole cache, each true if ccache did it
const actions = {
    zero: () => run(['--zero-stats']),
    cleanup: () => run(['--cleanup']),
    clear: () => run(['--clear']),
    report: () => run(['--show-stats', '-vv']),
};

async function act(name) {
    const output = await actions[name]();
    notify();
    return output;
}

module.exports = { NOT_CACHED, start, forget, live, finish, init, onChange, history, record, status, usage, act, describe, hitRate };
