"""Local editorial workflow. All mutations run inside a serialized transaction."""
import hashlib
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / '.community-data'
ROLES = ('contributor', 'pharmacist', 'provider', 'islamic')
LABELS = dict(contributor='Contributor', pharmacist='Pharmacist', provider='Clinical provider',
              islamic='Islamic guidance', disabled='Disabled', pending='Pending', owner='Editor')
KINDS = ('Response', 'Paper', 'Evidence brief', 'Guide')


class Invalid(Exception):
    pass


def require(condition, message='This action is unavailable. Refresh the page and check your permissions.'):
    if not condition:
        raise Invalid(message)


def connect():
    DATA.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(DATA / 'portal.sqlite3', timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def initialize():
    with connect() as db:
        db.executescript(Path(__file__).with_name('schema.sql').read_text())
    db.close()


def field(form, key, maximum, minimum=1):
    value = form.get(key, '').strip()
    require(minimum <= len(value) <= maximum and '\0' not in value,
            f'{key.capitalize()} must contain {minimum}–{maximum} characters.')
    return value


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000)
    return salt + ':' + digest.hex()


def account(db, form, owner=False):
    name = field(form, 'username', 40, 3).lower()
    require(re.fullmatch('[a-z0-9_.-]+', name), 'Use letters, numbers, periods, hyphens or underscores.')
    password = form.get('password', '')
    require(15 <= len(password) <= 256 and password.strip(), 'Use a password of 15–256 characters.')
    background = 'Editor' if owner else field(form, 'background', 400)
    try:
        db.execute('INSERT INTO users(username,password,background,role) VALUES(?,?,?,?)',
                   (name, password_hash(password), background, 'owner' if owner else 'pending'))
    except sqlite3.IntegrityError:
        raise Invalid('Username unavailable or an editor already exists.')


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def session(db, token):
    return db.execute('''SELECT s.*,u.role,u.username FROM sessions s
        LEFT JOIN users u ON u.id=s.uid WHERE digest=? AND expires>?''',
                      (digest(token), int(time.time()))).fetchone()


def rotate(db, token, uid=None):
    now = int(time.time())
    db.execute('DELETE FROM sessions WHERE digest=? OR expires<=?', (digest(token), now))
    new = secrets.token_hex(32)
    db.execute('INSERT INTO sessions(digest,uid,csrf,expires) VALUES(?,?,?,?)',
               (digest(new), uid, secrets.token_hex(32), now + (28800 if uid else 1800)))
    return new


def throttle(db, ip, action):
    now = int(time.time())
    action = action if action in ('login', 'signup', 'ask', 'session') else 'write'
    key = digest(ip + '/' + action)
    db.execute('DELETE FROM limits WHERE expires<=?', (now,))
    db.execute('''INSERT INTO limits VALUES(?,1,?) ON CONFLICT(bucket)
                  DO UPDATE SET hits=hits+1''', (key, now + 600))
    count = db.execute('SELECT hits FROM limits WHERE bucket=?', (key,)).fetchone()[0]
    return count <= dict(login=20, signup=8, ask=8, session=100, write=100)[action]


def needed(item):
    return ('pharmacist', 'provider') + (('islamic',) if item['faith'] or item['question'] else ())


def reviews(db, sid):
    return db.execute('SELECT * FROM reviews WHERE submission=? ORDER BY created', (sid,)).fetchall()


def perform(db, s, action, f, token):
    uid, role = s['uid'], s['role']
    editor = role == 'owner'
    member = role in ROLES
    if action == 'ask':
        require(f.get('consent') == 'yes', 'Please confirm the sharing terms.')
        db.execute('INSERT INTO questions(original) VALUES(?)', (field(f, 'question', 1500, 10),))
        return 'Question received for screening. We will work on the topic as general education. Before publication we require a board-certified pharmacist, a board-certified clinician and a sheikh or mufti with verified training. This is not personal care.', token
    if action == 'signup':
        account(db, f)
        return 'Account created. Sign in to check your application.', token
    if action == 'login':
        name = field(f, 'username', 40).lower()
        u = db.execute('SELECT * FROM users WHERE username=?', (name,)).fetchone()
        candidate = password_hash(f.get('password', '')[:257], u['password'].split(':')[0] if u else None)
        require(u and secrets.compare_digest(candidate, u['password']) and u['role'] != 'disabled',
                'Sign-in failed.')
        return 'Signed in.', rotate(db, token, u['id'])
    if action == 'logout':
        return 'Signed out.', rotate(db, token)
    require(editor or member)
    target = field(f, 'id', 15)
    require(target.isascii() and target.isdecimal())
    target = int(target)
    event = action
    if action == 'access':
        grant = f.get('role')
        require(editor and grant in ROLES + ('disabled',) and f.get('verified') == 'yes')
        require(db.execute("UPDATE users SET role=? WHERE id=? AND role NOT IN ('owner',?)",
                           (grant, target, grant)).rowcount)
        db.execute('DELETE FROM sessions WHERE uid=?', (target,))
        event += '/' + grant
    elif action in ('release', 'discard'):
        require(editor)
        clean = field(f, 'edited question', 1500, 10) if action == 'release' else None
        require(db.execute('UPDATE questions SET original=NULL,sanitized=? WHERE id=? AND original IS NOT NULL',
                           (clean, target)).rowcount)
    elif action == 'submit':
        kind = f.get('kind')
        require(f.get('share') == 'yes', 'Confirm permission to publish.')
        require(member and kind in KINDS and (target or kind != 'Response'))
        if target:
            require(db.execute('SELECT 1 FROM questions WHERE id=? AND sanitized IS NOT NULL', (target,)).fetchone())
        previous = f.get('previous', '').strip()
        if previous:
            require(previous.isascii() and previous.isdecimal() and len(previous)<=15)
            prior = db.execute('''SELECT s.*,coalesce(r.version,1) AS version FROM submissions s
                LEFT JOIN revisions r ON r.submission=s.id WHERE s.id=?''',(int(previous),)).fetchone()
            require(prior and prior['author']==uid and prior['state'] in ('returned','published','withdrawn')
                    and prior['question']==(target or None) and prior['kind']==kind and
                    not db.execute('SELECT 1 FROM revisions WHERE previous=?',(prior['id'],)).fetchone(),
                    'Choose your latest returned, published or withdrawn version with the same topic and format.')
        target = db.execute('''INSERT INTO submissions(author,question,kind,title,body,sources,faith)
            VALUES(?,?,?,?,?,?,?)''', (uid, target or None, kind, field(f, 'title', 160),
            field(f, 'body', 60000, 30), field(f, 'sources', 5000), bool(target or f.get('faith') == 'yes' or
            (previous and prior['faith'])))).lastrowid
        if previous:
            db.execute('INSERT INTO revisions VALUES(?,?,?)',(target,prior['id'],prior['version']+1))
    else:
        item = db.execute('SELECT * FROM submissions WHERE id=?', (target,)).fetchone()
        require(item and uid != item['author'])
        state = item['state']
        notes = ''
        faith = item['faith']
        if action == 'route':
            require(editor and state == 'inbox')
            faith = faith or f.get('faith') == 'yes'
            state = 'review'
        elif action in ('return', 'reject'):
            require(editor and state in ('inbox', 'review', 'ready'))
            state = 'returned' if action == 'return' else 'rejected'
            notes = field(f, 'feedback', 2000)
        elif action == 'review':
            require(state == 'review' and role in needed(item))
            decision = f.get('decision')
            require(decision in ('approve', 'revise'))
            require(not any(r['role'] == role or r['reviewer'] == uid for r in reviews(db, target)))
            notes = field(f, 'notes', 3000)
            db.execute('INSERT INTO reviews(submission,reviewer,role,decision,notes) VALUES(?,?,?,?,?)',
                       (target, uid, role, decision, notes))
            event += '/' + role + '/' + decision
            if decision == 'revise':
                state = 'returned'
            else:
                notes = ''
                if len(reviews(db, target)) == len(needed(item)):
                    state = 'ready'
        elif action == 'publish':
            require(editor and state == 'ready')
            require({r['role'] for r in reviews(db, target) if r['decision'] == 'approve'} == set(needed(item)))
            ancestor = target
            while True:
                link = db.execute('SELECT previous FROM revisions WHERE submission=?',(ancestor,)).fetchone()
                if not link:
                    break
                ancestor = link[0]
                if db.execute("UPDATE submissions SET state='superseded' WHERE id=? AND state='published'",(ancestor,)).rowcount:
                    db.execute("INSERT INTO audit(actor,event,target) VALUES(?,'superseded',?)",(uid,ancestor))
            state = 'published'
        elif action == 'withdraw':
            require(editor and state == 'published')
            state, notes = 'withdrawn', field(f, 'feedback', 2000)
        else:
            raise Invalid('Unknown action.')
        db.execute('UPDATE submissions SET state=?,feedback=?,faith=? WHERE id=?', (state, notes, faith, target))
    db.execute('INSERT INTO audit(actor,event,target) VALUES(?,?,?)', (uid, event, target))
    return 'Saved.', token


def version_label(db, sid):
    link = db.execute('SELECT version,previous FROM revisions WHERE submission=?',(sid,)).fetchone()
    return f'v{link[0]} · replaces #{link[1]}' if link else 'v1'


def packets():
    folder = Path(__file__).with_name('packets')
    return {p.name:p for p in sorted(folder.glob('*')) if p.is_file() and not p.is_symlink()
            and re.fullmatch(r'[a-zA-Z0-9_-]+[.](pdf|docx)',p.name)}
