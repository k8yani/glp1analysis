"""Run with python3 -m community_portal [init|serve]."""
import argparse
import getpass
import os
import secrets
from contextlib import closing
from http.cookies import SimpleCookie, CookieError
from urllib.parse import parse_qsl
from wsgiref.simple_server import make_server, WSGIRequestHandler

from . import core
from .views import page

HOST = '127.0.0.1:8765'
HEADERS = [('Content-Type', 'text/html; charset=utf-8'), ('Cache-Control', 'no-store'),
           ('Referrer-Policy', 'no-referrer'), ('X-Content-Type-Options', 'nosniff'),
           ('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")]


def application(env, start):
    def respond(status, body, extra=None):
        start(status, HEADERS + (extra or []))
        return [body.encode()]

    method = env['REQUEST_METHOD']
    path = env['PATH_INFO']
    if env.get('HTTP_HOST') != HOST or env.get('HTTP_ORIGIN', 'http://' + HOST) != 'http://' + HOST:
        return respond('403 Forbidden', 'Invalid origin.')
    if method not in ('GET', 'POST') or (method == 'GET' and path != '/' and not path.startswith('/packets/')):
        return respond('404 Not Found', 'Page not found.')
    cookies = SimpleCookie()
    try:
        cookies.load(env.get('HTTP_COOKIE', ''))
    except CookieError:
        return respond('400 Bad Request', 'Invalid cookie.')
    token = cookies['sis_session'].value if 'sis_session' in cookies else ''
    if method == 'POST':
        try:
            size = int(env.get('CONTENT_LENGTH') or '0')
            if not 0 < size <= 850000 or env.get('CONTENT_TYPE','').split(';')[0] != 'application/x-www-form-urlencoded':
                raise ValueError
            fields = parse_qsl(env['wsgi.input'].read(size).decode(), keep_blank_values=True,
                               max_num_fields=16, strict_parsing=True, errors='strict')
            form = dict(fields)
            if len(fields) != len(form):
                raise ValueError
        except ValueError:
            return respond('400 Bad Request', 'Invalid form or size.')
    with closing(core.connect()) as db:
        ip = env.get('REMOTE_ADDR', '')
        with db:
            db.execute('BEGIN IMMEDIATE')
            s = core.session(db, token)
            if method == 'GET' and path.startswith('/packets/'):
                packet = core.packets().get(path[len('/packets/'):])
                if not s or s['role'] not in ('owner','provider','pharmacist','islamic') or not packet:
                    return respond('404 Not Found','Unavailable')
                start('200 OK', HEADERS[1:] + [('Content-Type','application/octet-stream'),
                      ('Content-Disposition',f'attachment; filename="{packet.name}"')])
                return [packet.read_bytes()]
            if method == 'GET':
                if not s:
                    if not core.throttle(db, ip, 'session'):
                        return respond('429 Too Many Requests', 'Try again in ten minutes.')
                    token = core.rotate(db, token)
                message = db.execute('SELECT flash FROM sessions WHERE digest=?', (core.digest(token),)).fetchone()[0]
                if message:
                    db.execute("UPDATE sessions SET flash='' WHERE digest=?", (core.digest(token),))
                body = page(db, core.session(db, token), message)
                return respond('200 OK', body, cookie(token))
            if not s or not secrets.compare_digest(s['csrf'].encode(), form.get('csrf','').encode()):
                return respond('403 Forbidden', 'Session expired or invalid form. <a href="/">Return home</a>')
            action = path[1:]
            if not core.throttle(db, ip, action):
                return respond('429 Too Many Requests', 'Try again in ten minutes.')
            db.execute('SAVEPOINT operation')
            try:
                message, token = core.perform(db, s, action, form, token)
            except core.Invalid as error:
                db.execute('ROLLBACK TO operation')
                return respond('400 Bad Request', page(db, s, str(error)))
            db.execute('UPDATE sessions SET flash=? WHERE digest=?', (message, core.digest(token)))
        return respond('303 See Other', '', [('Location','/')] + cookie(token))


def cookie(token):
    return [('Set-Cookie', f'sis_session={token}; Path=/; HttpOnly; SameSite=Strict')]


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['init','serve'])
    args = parser.parse_args()
    os.umask(0o077)
    core.initialize()
    if args.command == 'init':
        username = input('Editor username: ')
        password = getpass.getpass('Editor password (15+ characters): ')
        if password != getpass.getpass('Repeat password: '):
            raise SystemExit('Passwords do not match.')
        try:
            with closing(core.connect()) as db, db:
                core.account(db, dict(username=username, password=password), owner=True)
        except core.Invalid as error:
            raise SystemExit(str(error))
        print('Editor created.')
    else:
        with make_server('127.0.0.1', 8765, application, handler_class=QuietHandler) as server:
            print('Community portal at http://' + HOST, flush=True)
            server.serve_forever()
