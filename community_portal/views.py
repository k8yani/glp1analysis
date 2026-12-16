from html import escape as e
from .core import KINDS, LABELS, ROLES, needed, reviews, version_label, packets

STYLE = """
*{box-sizing:border-box}body{margin:0;color:#18374e;background:#f4f8fa;font:17px/1.55 system-ui}
header{background:#123958;color:white;padding:20px 5%;font: bold 24px Georgia}
main{width:min(900px,92%);margin:30px auto 80px}h1,h2,h3{font-family:Georgia;line-height:1.15}
h1{font-size:clamp(30px,6vw,48px);margin:14px 0}h2{margin-top:38px}
article,details{background:white;padding:20px;margin:14px 0;border:1px solid #d3e1e7;border-radius:8px;overflow-wrap:anywhere}
summary{cursor:pointer;font-weight:650;color:#095978}label{display:block;margin:14px 0}
input:not([type=checkbox]),textarea,select{display:block;padding:10px;width:100%;font:inherit;border:1px solid #8aa1ad;border-radius:4px}
button{cursor:pointer;background:#00675f;color:white;font:bold 16px system-ui;border:none;padding:11px 17px;border-radius:5px;margin:5px 6px 5px 0}
small{color:#395d72}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}
aside{padding:14px;background:#e1f2ee;border-left:4px solid #00675f}form{margin-top:12px}
a{color:#065c80}nav{display:flex;gap:18px;flex-wrap:wrap}hr{border:0;border-top:1px solid #d3e1e7}
"""


def box(name, label, size, rows=4):
    return f'<label>{label}<textarea name="{name}" rows="{rows}" maxlength="{size}" required></textarea></label>'


def check(name, label, required=False):
    return f'<label><input type="checkbox" name="{name}" value="yes" {"required" if required else ""}> {label}</label>'


def select(name, label, options):
    choices = ''.join(f'<option value="{k}">{e(v)}</option>' for k, v in options)
    return f'<label>{label}<select name="{name}">{choices}</select></label>'


def page(db, session, message=''):
    role, uid = session['role'], session['uid']
    editor = role == 'owner'
    member = role in ROLES

    def form(action, button, fields='', target=0):
        return f"""<form method="post" action="/{action}">
        <input type="hidden" name="csrf" value="{session['csrf']}">
        <input type="hidden" name="id" value="{target}">{fields}<button>{button}</button></form>"""

    out = ['''<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Community | Science in Service</title><style>''' + STYLE + '''</style>
    <header>Science in Service · Local testing only · Use fictional examples</header><main><nav><a href="/">Community</a>
    <a href="#ask">Ask a question</a><a href="#answers">Published work</a>
    <a href="https://scienceinservice.com/">Research library</a></nav>''']
    add = out.append
    if message:
        add(f'<aside role="status">{e(message)}</aside>')
    if not uid:
        add('<h1>Community questions</h1><p>Ask a general question about health, medicines or Islamic practice. Read answers after editorial and specialist review.</p>')
        credentials = '''<label>Username<input name="username" autocomplete="username" maxlength="40" required></label>
        <label>Password<input name="password" type="password" maxlength="256" required></label>'''
        add('<details><summary>Contributor sign in</summary>' + form('login', 'Sign in', credentials) + '</details>')
        add('<details><summary>Apply as a student, provider or reviewer</summary><p>Use a password of at least 15 characters. The editor checks applications separately. Arrange verification directly with the editor.</p>' +
            form('signup', 'Create account', credentials + box('background', 'Role, affiliation and area of interest. Omit private documents and ID numbers.', 400)) + '</details>')
    else:
        add(f'<h1>{LABELS[role]} dashboard</h1>Signed in as {e(session["username"])}' + form('logout', 'Sign out'))
        if role == 'pending':
            add('<aside>Your application is awaiting editor verification. Sign in again after approval.</aside>')
    if editor:
        add('<h2>Private intake</h2><p>Rewrite each question without names, dates, locations or identifying details. Releasing or discarding removes the original from the queue.</p>')
        for q in db.execute('SELECT * FROM questions WHERE original IS NOT NULL ORDER BY id'):
            add(f'<article><small>Question #{q["id"]} · {q["created"]} UTC</small><pre>{e(q["original"])}</pre>' +
                form('release', 'Share with contributors', box('edited question', 'De-identified version', 1500), q['id']) +
                form('discard', 'Discard original', '', q['id']) + '</article>')
        add('<details><summary>Applications and access</summary><p>Verify identity, current licensure and board certification for pharmacists and clinicians. For a sheikh or mufti, independently verify completed Islamic studies and qualifications relevant to the topic. Changing access signs the user out.</p>')
        for u in db.execute("SELECT * FROM users WHERE role!='owner' ORDER BY role='pending' DESC,id DESC"):
            options = [(r, LABELS[r]) for r in ROLES + ('disabled',) if r != u['role']]
            add(f'<hr><b>{e(u["username"])}</b> · {LABELS[u["role"]]}<pre>{e(u["background"])}</pre>' +
                form('access', 'Update access', select('role', 'New role', options) +
                     check('verified', 'I verified the qualifications for this role or am disabling access.', True), u['id']))
        add('</details>')
    if editor or role in ('pharmacist','provider','islamic'):
        add('<h2>Reviewer packets</h2>')
        available = packets()
        if not available:
            add('<p>No standardized packets available yet.</p>')
        for name in available:
            add(f'<p><a download href="/packets/{name}">{name}</a></p>')
    if member:
        add('<h2>Question board</h2><p>Select a screened question or submit independent work. Paste the full text and references. For revisions, submit a new version and enter the previous submission number below.</p>')
        questions = [(0, 'Independent work')] + [(q['id'], q['sanitized']) for q in
            db.execute('SELECT * FROM questions WHERE sanitized IS NOT NULL ORDER BY id DESC')]
        for number, question in questions:
            kinds = KINDS if number else KINDS[1:]
            fields = (select('kind', 'Format', [(k, k) for k in kinds]) +
                      '<label>Title<input name="title" maxlength="160" required></label>' +
                      '<label>Previous submission # (revisions only)<input name="previous" inputmode="numeric" maxlength="15"></label>' +
                      box('body', 'Full text (at least 30 characters)', 60000, 12) +
                      box('sources', 'References and links', 5000) +
                      check('faith', 'Includes Islamic guidance') +
                      check('share', 'I have permission to publish this work and removed identifying details.', True))
            add(f'<details><summary>{e(question)}</summary>' + form('submit', 'Send to editor', fields, number) + '</details>')
    if member or editor:
        add('<h2>Submissions and reviews</h2>')
        for item in db.execute('''SELECT s.*,u.username,q.sanitized FROM submissions s JOIN users u ON u.id=s.author
                LEFT JOIN questions q ON q.id=s.question ORDER BY s.id DESC'''):
            sid, state = item['id'], item['state']
            own = item['author'] == uid
            records = reviews(db, sid)
            eligible = (role in needed(item) and not own and state == 'review' and
                        not any(r['reviewer'] == uid or r['role'] == role for r in records))
            if not (editor or own or eligible):
                continue
            add(f'<details><summary>#{sid} · {version_label(db,sid)} · {e(item["title"])} · {state}</summary>')
            add('<p>Required reviews · ' + ' / '.join(LABELS[k] for k in needed(item)) + '</p>')
            if editor:
                add(f'<small>By {e(item["username"])} · {item["created"]} UTC</small>')
                for r in records:
                    reviewer = db.execute('SELECT username FROM users WHERE id=?', (r['reviewer'],)).fetchone()
                    add(f'<p>{LABELS[r["role"]]} · {e(reviewer[0])} · {r["decision"]} · {r["created"]} UTC</p><pre>{e(r["notes"])}</pre>')
            add(content(item))
            if item['feedback']:
                add('<aside>Feedback<pre>' + e(item['feedback']) + '</pre></aside>')
            if editor:
                if state == 'inbox':
                    extra = 'Islamic review required' if item['faith'] or item['question'] else check('faith', 'Also require Islamic guidance review')
                    add(form('route', 'Request pharmacist and provider reviews', extra, sid))
                if state == 'ready':
                    add(form('publish', 'Publish on community page', '', sid))
                actions = [('return', 'Request changes'), ('reject', 'Reject')] if state in ('inbox','review','ready') else []
                if state == 'published':
                    actions = [('withdraw', 'Withdraw from publication')]
                for action, label in actions:
                    add(form(action, label, box('feedback', 'Reason shared with author', 2000, 2), sid))
            if eligible:
                add(form('review', 'Submit ' + LABELS[role] + ' review',
                         select('decision', 'Decision', [('revise','Request changes'),('approve','Approve this version')]) +
                         box('notes', 'Review notes (revision requests go to the author)', 3000), sid))
            add('</details>')
    add('''<h2 id="ask">Ask a question</h2><article>For general education only. This inbox is not monitored for emergencies.
    For urgent help, contact local emergency services. Leave out names, contact details, records and personal medical histories.
    The editor screens your text. A rewritten question may be shared with contributors and published alongside an answer. We will work on general topics. Before publishing an answer we require review by a board-certified pharmacist and clinician and a sheikh or mufti with verified training. We do not provide private replies.''')
    add(form('ask', 'Send privately', box('question', 'Your question (10–1,500 characters)', 1500) +
             check('consent', 'I understand and agree to this use of my question.', True)) + '</article>')
    add('<h2 id="answers">Published work</h2>')
    published = db.execute("""SELECT s.*,q.sanitized FROM submissions s LEFT JOIN questions q
        ON s.question=q.id WHERE state='published' ORDER BY s.id DESC""").fetchall()
    if not published:
        add('<p>No reviewed work has been published yet.</p>')
    for item in published:
        labels = [LABELS[r['role']] + ' · ' + r['created'][:10] for r in reviews(db, item['id'])]
        add('<article><h3>' + e(item['title']) + '</h3>' + content(item) +
            '<small>#' + str(item['id']) + ' · ' + version_label(db,item['id']) + ' · Approved by ' + ' / '.join(labels) + '</small></article>')
    return ''.join(out) + '</main></html>'


def content(item):
    question = '<b>' + e(item['sanitized']) + '</b>' if item['sanitized'] else ''
    return f'<p>{item["kind"]}</p>{question}<pre>{e(item["body"])}</pre><b>References</b><pre>{e(item["sources"])}</pre>'
