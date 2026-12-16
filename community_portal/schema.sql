CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
 background TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'pending'
 CHECK(role IN ('owner','pending','disabled','contributor','pharmacist','provider','islamic'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_owner ON users(role) WHERE role='owner';
CREATE TABLE IF NOT EXISTS sessions(
 digest TEXT PRIMARY KEY, uid INTEGER REFERENCES users, csrf TEXT NOT NULL, expires INTEGER NOT NULL, flash TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS limits(bucket TEXT PRIMARY KEY, hits INTEGER NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS questions(
 id INTEGER PRIMARY KEY, original TEXT, sanitized TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS submissions(
 id INTEGER PRIMARY KEY, author INTEGER NOT NULL REFERENCES users, question INTEGER REFERENCES questions,
 kind TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, sources TEXT NOT NULL,
 faith INTEGER NOT NULL, state TEXT DEFAULT 'inbox', feedback TEXT DEFAULT '',
 created TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS reviews(
 submission INTEGER REFERENCES submissions, reviewer INTEGER REFERENCES users,
 role TEXT NOT NULL, decision TEXT NOT NULL, notes TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(submission,role), UNIQUE(submission,reviewer)
);
CREATE TABLE IF NOT EXISTS audit(
 id INTEGER PRIMARY KEY, actor INTEGER REFERENCES users, event TEXT, target INTEGER,
 created TEXT DEFAULT CURRENT_TIMESTAMP
);

-- One successor per version. Existing submissions are version one.
CREATE TABLE IF NOT EXISTS revisions(
 submission INTEGER PRIMARY KEY REFERENCES submissions,
 previous INTEGER UNIQUE NOT NULL REFERENCES submissions,
 version INTEGER NOT NULL CHECK(version>1),
 CHECK(previous < submission)
);
