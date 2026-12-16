import io
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlencode
from unittest.mock import patch
from . import core
from .__main__ import application, HOST


class Browser:
    def __init__(self):
        self.cookie = ''
        self.csrf = ''
        self.get()

    def request(self, path, data=None, expected=200, origin='http://' + HOST):
        payload = urlencode(data or {}).encode()
        env = dict(REQUEST_METHOD='GET' if data is None else 'POST', PATH_INFO=path,
                   HTTP_COOKIE=self.cookie, HTTP_HOST=HOST, HTTP_ORIGIN=origin,
                   CONTENT_LENGTH=str(len(payload)), CONTENT_TYPE='application/x-www-form-urlencoded')
        env['wsgi.input'] = io.BytesIO(payload)
        response = []
        body = b''.join(application(env, lambda status, headers: response.extend([status, dict(headers)]))).decode()
        status, headers = response
        assert int(status[:3]) == expected, (path, status, body[body.find('<aside'):][:150])
        if 'Set-Cookie' in headers:
            self.cookie = headers['Set-Cookie'].split(';')[0]
        if expected == 200:
            self.csrf = re.search('name="csrf" value="(.*?)"', body)[1]
        return body

    def get(self):
        return self.request('/')

    def post(self, path, id=0, expected=303, **fields):
        self.request('/' + path, dict(csrf=self.csrf, id=id, **fields), expected)
        return self.get()

    def login(self, name):
        self.get()
        return self.post('login', username=name, password='test password for ' + name)


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        data = patch.object(core, 'DATA', Path(temp.name))
        data.start()
        self.addCleanup(data.stop)
        core.initialize()
        db = core.connect()
        with db:
            core.account(db, dict(username='editor', password='test password for editor'), owner=True)
        db.close()
        self.editor = Browser()
        self.editor.login('editor')

    def test_workflow(self):
        public = Browser()
        public.post('ask', question='Private name in question', consent='yes')
        self.assertIn('Private name', self.editor.get())
        self.assertNotIn('Private name', public.get())
        student = Browser()
        student.post('signup', username='student', password='test password for student',
                     background='Student', role='owner')
        self.assertIn('awaiting editor', student.login('student'))
        student.post('access', 2, role='provider', verified='yes', expected=400)
        self.editor.post('access', 2, role='contributor', verified='yes')
        self.assertNotIn('Private name', student.login('student'))
        self.editor.post('release', 1, **{'edited question':'Screened question <script>'})
        self.assertIn('&lt;script&gt;', student.get())
        self.assertNotIn('Screened question', public.get())
        work = dict(kind='Response', title='Sample reply', body='A private draft with enough text to be submitted.',
                    sources='Example reference', share='yes', faith='yes')
        student.post('submit', 1, **work)
        self.assertIn('Sample reply', self.editor.get())
        self.editor.post('route', 1)
        approve = dict(decision='approve', notes='Checked sources')
        self.editor.post('publish', 1, expected=400)
        self.editor.post('access', 2, role='provider', verified='yes')
        student.login('student')
        student.post('review', 1, expected=400, **approve)
        for i, role in enumerate(('provider','pharmacist','islamic'), 3):
            reviewer = Browser()
            reviewer.post('signup', username=role, background=role, password='test password for ' + role)
            self.editor.post('access', i, role=role, verified='yes')
            self.assertIn('Sample reply', reviewer.login(role))
            reviewer.post('review', 1, **approve)
            reviewer.post('review', 1, expected=400, **approve)
            if i < 5:
                self.editor.post('publish', 1, expected=400)
        self.assertNotIn('Sample reply', public.get())
        self.editor.post('publish', 1)
        page = public.get()
        self.assertIn('Sample reply', page)
        self.assertNotIn('Checked sources', page)
        self.assertNotIn('Private name', page)
        self.editor.post('withdraw', 1, feedback='Correction')
        self.assertNotIn('Sample reply', public.get())
        work.update(kind='Paper', title='New paper')
        student.post('submit', **work)
        self.editor.post('route', 2)
        reviewer.post('review', 2, decision='revise', notes='Please revise references')
        self.assertIn('Please revise references', student.get())
        self.editor.post('publish', 2, expected=400)
        self.editor.post('access', 2, role='disabled', verified='yes')
        self.assertNotIn('New paper', student.get())

    def test_session(self):
        user = Browser()
        user.request('/ask', {'csrf':'bad'}, 403)
        user.request('/ask', {'csrf':user.csrf}, 403, 'https://example.org')
        user.post('ask', question='Question lacking consent', expected=400)
        user.post('login', username='editor', password='wrong', expected=400)
        user.post('signup', username='new', password='weak', background='student', expected=400)
        old = self.editor.cookie
        self.editor.post('logout')
        user.cookie = old
        self.assertNotIn('Private intake', user.get())
        for i in range(7):
            user.post('ask', question='Another question', consent='yes')
        user.post('ask', question='Rate limited question', consent='yes', expected=429)

    def test_independent_paper(self):
        author = Browser()
        author.post('signup', username='writer', password='test password for writer', background='student')
        self.editor.post('access', 2, role='contributor', verified='yes')
        author.login('writer')
        paper = dict(kind='Paper', title='Independent paper', body='Full text with enough content for testing.',
                     sources='Reference', share='yes')
        author.post('submit', **paper)
        self.editor.post('return', 1, feedback='Please clarify the methods')
        self.assertIn('Please clarify the methods', author.get())
        author.post('submit', **paper)
        self.editor.post('route', 2)
        for i, role in enumerate(('pharmacist', 'provider'), 3):
            reviewer = Browser()
            reviewer.post('signup', username=role, password='test password for ' + role, background=role)
            self.editor.post('access', i, role=role, verified='yes')
            reviewer.login(role)
            reviewer.post('review', 2, decision='approve', notes='Approved')
            if i == 3:
                self.editor.post('access', i, role='provider', verified='yes')
                reviewer.login(role)
                reviewer.post('review', 2, decision='approve', notes='Duplicate', expected=400)
        self.editor.post('publish', 2)
        self.assertIn('Independent paper', Browser().get())

    def test_revision_chain_and_packets(self):
        writer = Browser()
        writer.post('signup', username='writer', password='test password for writer', background='Student')
        self.editor.post('access',2,role='contributor',verified='yes')
        writer.login('writer')
        self.assertIn('Reviewer packets', self.editor.get())
        self.assertNotIn('Reviewer packets', writer.get())
        with patch.object(core,'packets',return_value={'example.pdf':Path(__file__)}):
            writer.request('/packets/example.pdf',expected=404)
            self.assertIn('test_revision_chain',self.editor.request('/packets/example.pdf'))
        self.editor.get()
        Browser().post('ask',question='How do labels work?',consent='yes')
        self.editor.post('release',1,**{'edited question':'Understanding medicine labels'})
        data=dict(kind='Guide',title='Labels',body='General discussion about understanding labels.',sources='Source',share='yes')
        writer.post('submit',1,**data)
        writer.post('submit',1,previous='1',expected=400,**data)
        self.editor.post('return',1,feedback='Revise')
        writer.post('submit',1,previous='1',**data)
        writer.post('submit',1,previous='1',expected=400,**data)
        page=self.editor.post('route',2)
        self.assertIn('v2 · replaces #1',page)
        with core.connect() as db:
            current=db.execute('SELECT * FROM submissions WHERE id=2').fetchone()
            self.assertIn('islamic',core.needed(current))
            self.assertFalse(core.reviews(db,2))
        db.close()
