// Read-only LAN preview. Never serve a directory listing, arbitrary public files
// or a path inferred from a raw request. Only the build's allowlist is routable.
import { createServer } from 'node:http';
import { isIPv4 } from 'node:net';
import { join, resolve, extname } from 'node:path';
import { readFileSync, realpathSync } from 'node:fs';
import { stat, readFile, realpath } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { gzip } from 'node:zlib';
import { parseArgs, promisify } from 'node:util';
import { protection, routeDetail } from './lib/route.ts';

const compress = promisify(gzip);
const types = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.woff2': 'font/woff2',
};

export function allowedHost(host: string): boolean {
  return isIPv4(host) && (host === '127.0.0.1' || /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host));
}

export function preview({
  root,
  content,
  host = '127.0.0.1',
  port = '18765',
}: {
  root?: string;
  content?: string;
  host?: string;
  port?: string;
}): import('node:http').Server {
  if (!root || !allowedHost(host) || !/^\d+$/.test(port) || Number(port) < 1024 || Number(port) > 65535) {
    throw Error('A build root, a private IPv4 address and an unprivileged port are required');
  }
  const base = realpathSync(root);
  const manifest = JSON.parse(readFileSync(base + '.manifest.json', 'utf8'));
  const storage = manifest.report.embedded ? base : realpathSync(content);
  const media = new Set(manifest.media);
  const files = new Set(manifest.files.filter((path) => !path.startsWith('/_')));
  const ids = new Set(manifest.ids);
  const address = host + ':' + port;
  const subnet = host.slice(0, host.lastIndexOf('.') + 1);
  const server = createServer(async (req, res) => {
    const end = (status, headers = {}) => res.writeHead(status, { ...protection, ...headers }).end();
    try {
      if (req.headers.host !== address || !req.socket.remoteAddress?.startsWith(subnet)) return end(403);
      if (!['GET', 'HEAD'].includes(req.method)) return end(405, { Allow: 'GET, HEAD' });
      if (!/^\/(?!\/)/.test(req.url) || req.url.includes('\\')) return end(400);
      const url = new URL(req.url, 'http://' + address);
      const path = url.pathname;
      if (Object.hasOwn(manifest.legacyPaths, path))
        return end(301, { Location: manifest.legacyPaths[path] + url.search });
      if (path.endsWith('/') && files.has(path.slice(0, -1) + '.html')) {
        return end(308, { Location: path.slice(0, -1) + url.search });
      }
      const route = routeDetail(url, ids, manifest.aliases);
      const isMedia = media.has(path);
      let file,
        status = 200;
      if (route) {
        if ('location' in route) return end(route.status, { Location: route.location });
        file = route.path + '.html';
        status = route.status;
      } else if (isMedia) file = path;
      else if (files.has(path) && path.endsWith('.html')) {
        return end(308, { Location: path.replace(/(?:index)?\.html$/, '') + url.search });
      } else if (path === '/en') return end(308, { Location: '/en/' + url.search });
      else if (files.has(path)) file = path;
      else {
        const html = path + (path.endsWith('/') ? 'index' : '') + '.html';
        if (files.has(html)) file = html;
        else {
          status = 404;
          file = path.startsWith('/en/') ? '/en/404.html' : '/404.html';
        }
      }
      const filename = join(isMedia ? storage : base, file);
      if ((await realpath(filename)) !== filename) return end(404);
      const info = await stat(filename),
        ext = extname(filename);
      if (!types[ext] || !info.isFile() || !info.size || info.size > 25 * 1024 * 1024) return end(404);
      const etag = 'W/"' + info.size + '-' + Math.floor(info.mtimeMs) + '"';
      const headers = { ...protection, 'Content-Type': types[ext], ETag: etag, Vary: 'Accept-Encoding' };
      if (ext === '.woff2') headers['Cache-Control'] = 'public, max-age=31536000, immutable';
      if (isMedia) headers['Cache-Control'] = 'private, max-age=3600';
      if (status === 200 && req.headers['if-none-match'] === etag) return res.writeHead(304, headers).end();
      const zip =
        ['.html', '.css', '.mjs', '.json', '.svg'].includes(ext) &&
        /\bgzip\b/.test(req.headers['accept-encoding'] || '');
      if (zip) headers['Content-Encoding'] = 'gzip';
      else headers['Content-Length'] = info.size;
      if (req.method === 'HEAD') return res.writeHead(status, headers).end();
      const bytes = await readFile(filename);
      const body = zip ? await compress(bytes) : bytes;
      res.writeHead(status, { ...headers, 'Content-Length': body.length });
      res.end(body);
    } catch (error) {
      if (!res.headersSent) end(error.code === 'ENOENT' ? 404 : 500);
      else res.destroy();
    }
  });
  return server;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const options = Object.fromEntries(
    ['host', 'port', 'content', 'root'].map((k) => [k, { type: 'string' as const }]),
  );
  const args = parseArgs({ options }).values;
  const host = args.host || '127.0.0.1',
    port = Number(args.port || 18765);
  preview(args).listen({ host, port, exclusive: true }, () => console.log('Private preview ready'));
}
