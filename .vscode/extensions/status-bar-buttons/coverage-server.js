// A server of the files of a folder, for the HTML reports of the coverage: the pages of a report are many files that link each other, which a
// webview does not follow, and the Simple Browser of VS Code opens an address. It listens on the loopback address only, and never leaves the folder.

const fs = require('fs');
const http = require('http');
const path = require('path');

const HOST = '127.0.0.1';
const TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.txt': 'text/plain; charset=utf-8',
    '.png': 'image/png',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
};

function send(response, status, message, headers = {}) {
    response.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', ...headers });
    response.end(message);
}

// the file of an address, inside the folder, or undefined
function fileOf(root, pathname) {
    let relative;
    try {
        relative = decodeURIComponent(pathname);
    } catch {
        return undefined;
    }
    if (relative.includes('\0')) {
        return undefined;
    }
    // path.join takes the .. out: what is left outside of the folder is refused
    const file = path.join(root, relative);
    return file === root || file.startsWith(root + path.sep) ? file : undefined;
}

async function handle(root, request, response) {
    if (request.method !== 'GET' && request.method !== 'HEAD') {
        send(response, 405, 'Method not allowed', { Allow: 'GET, HEAD' });
        return;
    }
    const { pathname } = new URL(request.url, `http://${HOST}`);
    let file = fileOf(root, pathname);
    try {
        if (!file) {
            throw new Error('outside of the folder');
        }
        let stat = await fs.promises.stat(file);
        if (stat.isDirectory()) {
            // the links of the page are relative to the folder, which is the address with a slash
            if (!pathname.endsWith('/')) {
                send(response, 301, 'Moved', { Location: `${pathname}/` });
                return;
            }
            file = path.join(file, 'index.html');
            stat = await fs.promises.stat(file);
        }
        // a link that leaves the folder is not followed
        const real = await fs.promises.realpath(file);
        const realRoot = await fs.promises.realpath(root);
        if (!real.startsWith(realRoot + path.sep)) {
            throw new Error('outside of the folder');
        }
        response.writeHead(200, {
            'Content-Type': TYPES[path.extname(file).toLowerCase()] ?? 'application/octet-stream',
            'Content-Length': stat.size,
            // a new report has the same addresses as the old one
            'Cache-Control': 'no-store',
        });
        if (request.method === 'HEAD') {
            response.end();
            return;
        }
        fs.createReadStream(real).on('error', () => response.destroy()).pipe(response);
    } catch {
        send(response, 404, 'Not found');
    }
}

// The server of a folder, which listens on the first start and on a port that the system gives, until stop. The folder is read at each
// request, so it can be made again, or not exist yet, while the server runs.
function createServer(folder) {
    const root = path.resolve(folder);
    let server;
    let starting;

    // the address of the folder, with the slash at the end
    function start() {
        starting ??= new Promise((resolve, reject) => {
            server = http.createServer((request, response) => {
                handle(root, request, response).catch(() => response.destroy());
            });
            server.once('error', error => {
                starting = undefined;
                reject(error);
            });
            server.listen(0, HOST, () => resolve(`http://${HOST}:${server.address().port}/`));
        });
        return starting;
    }

    function stop() {
        starting = undefined;
        server?.close();
        server?.closeAllConnections();
        server = undefined;
    }

    return { start, stop };
}

module.exports = { createServer, fileOf };
