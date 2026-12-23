
from flask import Flask, request, session, redirect, url_for, render_template, jsonify, Response, abort
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from pathlib import Path
from datetime import datetime
import sqlite3, secrets, os, csv, io, json, re, random

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

ROOT = Path(__file__).parent
app = Flask(__name__)

keyfile = ROOT / '.session-key'
if not keyfile.exists():
    keyfile.write_text(secrets.token_hex(32))

app.secret_key = keyfile.read_text()
app.config.update(
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax'
)

DB = ROOT / 'mdb.sqlite3'
DATASET = ROOT / 'dataset.csv'


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def query(sql, args=()):
    with db() as c:
        return c.execute(sql, args).fetchall()


def execute(sql, args=()):
    with db() as c:
        return c.execute(sql, args).lastrowid


with db() as c:
    c.executescript('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        blocked INTEGER DEFAULT 0,
        keywords TEXT DEFAULT '[]'
    );

    CREATE TABLE IF NOT EXISTS posts(
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        message TEXT NOT NULL,
        reply TEXT DEFAULT '',
        status TEXT DEFAULT 'new'
    );

    CREATE TABLE IF NOT EXISTS settings(
        id INTEGER PRIMARY KEY,
        value TEXT NOT NULL
    );
    ''')

    c.execute(
        'INSERT OR IGNORE INTO settings VALUES(1,?)',
        (json.dumps({
            'keywords': [
                'good', 'done', 'present', 'sir', 'okay', 'ok',
                'thanks', 'noted', 'yes', 'hello', 'nice', 'thank you',
                'received'
            ],
            'mode': 'ai',
            'threshold': 0.5
        }),)
    )

    if not c.execute('SELECT 1 FROM users WHERE role="admin"').fetchone():
        c.execute(
            'INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',
            (
                'Administrator',
                'admin@local.test',
                generate_password_hash(
                    os.environ.get('MDB_ADMIN_PASSWORD', 'AdminDemo123!')
                ),
                'admin'
            )
        )

    if not c.execute('SELECT 1 FROM posts').fetchone():
        for m in [
            'Good',
            'Sir, please explain database normalization with an example.',
            '03001234567',
            'How does a linked list work?',
            'Present',
            'Okay sir',
            'Can you clarify the assignment deadline?'
        ]:
            c.execute(
                'INSERT INTO posts(user_id,message) VALUES(NULL,?)',
                (m,)
            )


def settings():
    return json.loads(query('SELECT value FROM settings WHERE id=1')[0]['value'])


def save_settings(s):
    execute(
        'UPDATE settings SET value=? WHERE id=1',
        (json.dumps(s),)
    )


# --------------------------------------------------
# Synthetic dataset generation
# Generate only if dataset.csv does not already exist.
# --------------------------------------------------

def generate_dataset():
    topics = [
        'database normalization', 'operating systems', 'linked lists',
        'cloud computing', 'binary search', 'software testing', 'TCP/IP',
        'machine learning', 'linear algebra', 'web development',
        'algorithms', 'computer architecture', 'statistics',
        'compiler design', 'distributed systems', 'information systems',
        'calculus', 'programming languages', 'computer graphics',
        'research methods', 'project management', 'data analysis',
        'parallel computing', 'human computer interaction',
        'software engineering', 'data structures', 'network protocols',
        'relational databases', 'recursion', 'probability',
        'virtual memory', 'object oriented programming',
        'sorting algorithms', 'decision trees',
        'operating system scheduling', 'software requirements',
        'transaction isolation', 'graph traversal', 'database indexing',
        'web architecture'
    ]

    academic = [
        'Can you explain {}?',
        'What is the definition of {}?',
        'Please give an example of {}.',
        'How does {} work?',
        'I need help understanding {}.',
        'What are the advantages of {}?',
        'Could you clarify the concept of {}?',
        'How is {} used in practice?',
        'Please explain the main steps of {}.',
        'Can you share lecture notes about {}?',
        'How do we apply {} in an assignment?',
        'Sir, could you explain {} in the lecture?',
        'I have a question about {}.',
        'What is the purpose of {}?',
        'Please clarify the formula for {}.',
        'How can I solve a problem involving {}?'
    ]

    non = [
        'good', 'done', 'present', 'sir', 'okay', 'ok', 'thanks',
        'nice', 'great', 'noted', 'yes sir', 'thank you sir',
        'done sir', 'good job', 'I am here', 'attendance', 'received',
        'hello everyone', 'please add me to the WhatsApp group',
        'my number is 03001234567', 'I have submitted',
        'I am present today', 'good morning sir', 'respected sir',
        'send me a message', 'yes', 'fine', 'alright', 'thank you',
        'hmm', 'ok sir', 'okay sir', 'present sir', 'done thank you',
        'check inbox', 'same here', 'completed', 'submitted',
        'good evening', 'hi', 'please add me',
        'my WhatsApp number 03111234567', 'I am available',
        'mark my attendance', 'thanks for sharing', 'okay noted',
        'sir please add me', 'join group', 'group please',
        'done teacher', 'all done', 'good work', 'yes mam',
        'ok madam', 'present today', 'received sir', 'thanks a lot',
        'sure', 'ok thank you', 'I have joined',
        'my number 03211234567', 'hello sir', 'please contact me',
        'nice sir', 'thank you mam', 'okay teacher', 'done mam',
        'noted sir', 'present mam', 'I am present', 'good morning',
        'yes madam', 'ok thanks', 'fine sir', 'thanks sir',
        'I am student', 'please add in group', 'check my message',
        'yes done', 'submitted sir', 'received mam', 'good lecture',
        'nice lecture', 'thanks teacher', 'attendance please',
        'sir', 'okay', 'good', 'done', 'present'
    ]

    rows = (
        [(a.format(t), 0) for t in topics for a in academic]
        + [(m, 1) for m in non]
    )

    for i in range(80):
        rows.append((f'My WhatsApp number is 0300{i:07d}', 1))

    rows = list(dict.fromkeys(rows))
    random.Random(42).shuffle(rows)

    with DATASET.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['message', 'label'])
        writer.writerows(
            (m, 'non-academic' if y else 'academic')
            for m, y in rows
        )


if not DATASET.exists():
    generate_dataset()


# --------------------------------------------------
# Dataset loading and model training
# --------------------------------------------------

def load_dataset():
    rows = []

    with DATASET.open('r', newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        if not reader.fieldnames:
            raise ValueError('Dataset CSV is empty.')

        if not {'message', 'label'}.issubset(reader.fieldnames):
            raise ValueError(
                'CSV must contain message and label columns.'
            )

        for row in reader:
            message = (row.get('message') or '').strip()
            raw_label = (row.get('label') or '').strip().lower()

            if not message:
                continue

            if raw_label in ['academic', '0']:
                label_value = 0
            elif raw_label in ['non-academic', 'non_academic', '1']:
                label_value = 1
            else:
                raise ValueError(
                    f'Invalid label found: {raw_label}'
                )

            rows.append((message, label_value))

    if len(rows) < 500:
        raise ValueError(
            f'Dataset contains only {len(rows)} valid rows. '
            'At least 500 rows are required.'
        )

    if len(rows) > 10000:
        raise ValueError('Dataset exceeds the 10,000-row safety limit.')

    counts = {
        0: sum(1 for _, y in rows if y == 0),
        1: sum(1 for _, y in rows if y == 1)
    }

    if counts[0] < 2 or counts[1] < 2:
        raise ValueError(
            'Both academic and non-academic classes need at least 2 rows.'
        )

    return rows


def train_candidate(rows):
    new_train, new_test = train_test_split(
        rows,
        test_size=0.25,
        random_state=42,
        stratify=[y for _, y in rows]
    )

    candidate = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2)),
        LogisticRegression(
            max_iter=1000,
            class_weight='balanced',
            random_state=42
        )
    )

    candidate.fit(
        [m for m, y in new_train],
        [y for m, y in new_train]
    )

    return candidate, new_train, new_test


# Initial training from the existing CSV.
train, test = train_test_split(
    load_dataset(),
    test_size=0.25,
    random_state=42,
    stratify=[y for _, y in load_dataset()]
)

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2)),
    LogisticRegression(
        max_iter=1000,
        class_weight='balanced',
        random_state=42
    )
)

model.fit(
    [m for m, y in train],
    [y for m, y in train]
)

training_info = {
    'trained_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'dataset_size': len(train) + len(test),
    'train_size': len(train),
    'test_size': len(test)
}


def label(n):
    return 'Non-academic' if n else 'Academic'


def rule(m, words):
    s = m.strip().lower().strip(' .!?,')
    return int(
        bool(re.search(r'\b(?:\+?92|0)\d{9,12}\b', s))
        or s in {w.lower().strip(' .!?,') for w in words}
    )


def predict(m, words):
    p = float(model.predict_proba([m])[0, 1])

    return {
        'message': m,
        'keyword': label(rule(m, words)),
        'ai': label(p >= settings()['threshold']),
        'confidence': round(p * 100, 1)
    }


def evaluation(words):
    x = [m for m, y in test]
    y = [y for m, y in test]

    kp = [rule(m, words) for m in x]
    ap = [
        int(p >= settings()['threshold'])
        for p in model.predict_proba(x)[:, 1]
    ]

    def metrics(p):
        a, b, c, _ = precision_recall_fscore_support(
            y,
            p,
            average='binary',
            zero_division=0
        )

        return {
            'accuracy': round(100 * accuracy_score(y, p), 1),
            'precision': round(100 * a, 1),
            'recall': round(100 * b, 1),
            'f1': round(100 * c, 1),
            'matrix': confusion_matrix(
                y, p, labels=[0, 1]
            ).tolist()
        }

    return {
        'keyword': metrics(kp),
        'ai': metrics(ap),
        'test_size': len(y),
        'errors': [
            {
                'message': m,
                'actual': label(a),
                'keyword': label(k),
                'ai': label(p)
            }
            for m, a, k, p in zip(x, y, kp, ap)
            if a != k or a != p
        ]
    }


def current():
    if not session.get('uid'):
        return None

    r = query(
        'SELECT * FROM users WHERE id=? AND blocked=0',
        (session['uid'],)
    )

    return r[0] if r else None


def roles(*allowed):
    def deco(fn):
        @wraps(fn)
        def wrapped(*a, **kw):
            u = current()

            if not u:
                return (
                    redirect(url_for('login'))
                    if not request.path.startswith('/api/')
                    else (jsonify(error='Login required'), 401)
                )

            if u['role'] not in allowed:
                return jsonify(error='Forbidden'), 403

            return fn(*a, **kw)

        return wrapped
    return deco


def words_for(u):
    return settings()['keywords'] + json.loads(u['keywords'])


def csrf():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(24)

    return session['csrf']


app.jinja_env.globals['csrf'] = csrf


@app.before_request
def check_csrf():
    if request.method == 'POST':
        supplied = (
            request.headers.get('X-CSRF-Token')
            or request.form.get('csrf', '')
        )

        if not secrets.compare_digest(
            supplied,
            session.get('csrf', '!')
        ):
            abort(400)


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''

    if request.method == 'POST':
        r = query(
            'SELECT * FROM users WHERE email=?',
            (request.form.get('email', '').lower().strip(),)
        )

        if (
            r
            and not r[0]['blocked']
            and check_password_hash(
                r[0]['password'],
                request.form.get('password', '')
            )
        ):
            session.clear()
            session['uid'] = r[0]['id']
            return redirect('/')

        error = 'Invalid credentials or blocked account.'

    return render_template('auth.html', error=error, register=False)


@app.route('/register', methods=['GET', 'POST'])
def register():
    error = ''

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        pw = request.form.get('password', '')
        role = request.form.get('role', 'student')

        if (
            not name
            or len(name) > 80
            or '@' not in email
            or len(pw) < 8
            or role not in ['student', 'instructor']
        ):
            error = 'Enter valid details (password: 8+ characters).'
        else:
            try:
                execute(
                    'INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',
                    (name, email, generate_password_hash(pw), role)
                )
                return redirect('/login')
            except sqlite3.IntegrityError:
                error = 'Email already registered.'

    return render_template('auth.html', error=error, register=True)


@app.post('/logout')
def logout():
    session.clear()
    return redirect('/login')


@app.get('/')
def home():
    u = current()

    if not u:
        return redirect('/login')

    return render_template('index.html', u=u)


@app.get('/api/data')
@roles('student', 'instructor', 'admin')
def data():
    u = current()

    sql = '''
        SELECT p.*, COALESCE(u.name,"Demo student") AS name
        FROM posts p
        LEFT JOIN users u ON p.user_id=u.id
    '''

    posts = query(
        sql + (
            ' WHERE p.user_id=?'
            if u['role'] == 'student'
            else ''
        ) + ' ORDER BY p.id DESC',
        (u['id'],) if u['role'] == 'student' else ()
    )

    return jsonify(
        posts=[dict(p) for p in posts],
        keywords=json.loads(u['keywords']),
        settings=(
            settings()
            if u['role'] == 'admin'
            else {'mode': settings()['mode']}
        ),
        users=(
            [
                dict(r)
                for r in query(
                    'SELECT id,name,email,role,blocked FROM users'
                )
            ]
            if u['role'] == 'admin'
            else []
        )
    )


@app.post('/api/post')
@roles('student')
def post():
    m = (request.json or {}).get('message', '').strip()

    if not m or len(m) > 2000:
        return jsonify(error='Invalid message'), 400

    execute(
        'INSERT INTO posts(user_id,message) VALUES(?,?)',
        (current()['id'], m)
    )

    return jsonify(ok=True)


@app.post('/api/classify')
@roles('instructor', 'admin')
def classify():
    d = request.json or {}
    ms = d.get('messages', [])

    if (
        not isinstance(ms, list)
        or len(ms) > 1000
        or any(
            not isinstance(m, str) or len(m) > 2000
            for m in ms
        )
    ):
        return jsonify(error='Invalid messages'), 400

    return jsonify(
        results=[
            predict(m, words_for(current()))
            for m in ms
        ]
    )


@app.get('/api/metrics')
@roles('instructor', 'admin')
def metrics():
    return jsonify(evaluation(words_for(current())))


# --------------------------------------------------
# NEW: Admin-only AI model retraining endpoint
# --------------------------------------------------

@app.post('/api/retrain')
@roles('admin')
def retrain():
    global model, train, test, training_info

    try:
        rows = load_dataset()

        candidate, new_train, new_test = train_candidate(rows)

        # Replace the active model only after successful training.
        model = candidate
        train = new_train
        test = new_test

        training_info = {
            'trained_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'dataset_size': len(rows),
            'train_size': len(new_train),
            'test_size': len(new_test)
        }

        return jsonify(
            ok=True,
            message='AI model retrained successfully.',
            **training_info,
            metrics=evaluation(words_for(current()))
        )

    except Exception as e:
        app.logger.exception('AI model retraining failed')

        return jsonify(
            ok=False,
            error=str(e)
        ), 400


@app.post('/api/keywords')
@roles('instructor', 'admin')
def keywords():
    d = request.json or {}
    w = d.get('keywords', [])

    if (
        not isinstance(w, list)
        or len(w) > 100
        or any(
            not isinstance(x, str)
            or not x.strip()
            or len(x) > 80
            for x in w
        )
    ):
        return jsonify(error='Invalid keywords'), 400

    w = list(dict.fromkeys(x.strip() for x in w))

    if current()['role'] == 'admin':
        s = settings()
        s['keywords'] = w
        save_settings(s)
    else:
        execute(
            'UPDATE users SET keywords=? WHERE id=?',
            (json.dumps(w), current()['id'])
        )

    return jsonify(ok=True)


@app.post('/api/settings')
@roles('admin')
def update_settings():
    d = request.json or {}
    s = settings()

    try:
        t = float(d.get('threshold', 0.5))
    except (ValueError, TypeError):
        return jsonify(error='Invalid threshold'), 400

    if (
        not 0.1 <= t <= 0.9
        or d.get('mode') not in ['ai', 'keyword']
    ):
        return jsonify(error='Invalid settings'), 400

    s.update(threshold=t, mode=d['mode'])
    save_settings(s)

    return jsonify(ok=True)


@app.post('/api/user')
@roles('admin')
def user_action():
    d = request.json or {}
    uid = d.get('id')
    action = d.get('action')

    if uid == current()['id']:
        return jsonify(error='Cannot modify own account'), 400

    r = query('SELECT role FROM users WHERE id=?', (uid,))

    if not r or r[0]['role'] == 'admin':
        return jsonify(error='User not available'), 400

    if action in ['block', 'unblock']:
        execute(
            'UPDATE users SET blocked=? WHERE id=?',
            (int(action == 'block'), uid)
        )
    elif action == 'delete':
        execute('DELETE FROM posts WHERE user_id=?', (uid,))
        execute('DELETE FROM users WHERE id=?', (uid,))
    else:
        return jsonify(error='Invalid action'), 400

    return jsonify(ok=True)


@app.post('/api/review')
@roles('instructor', 'admin')
def review():
    d = request.json or {}
    status = d.get('status')
    reply = d.get('reply', '')

    if (
        status not in ['new', 'reviewed', 'hidden']
        or not isinstance(reply, str)
        or len(reply) > 2000
    ):
        return jsonify(error='Invalid review'), 400

    execute(
        'UPDATE posts SET status=?,reply=? WHERE id=?',
        (status, reply, d.get('id'))
    )

    return jsonify(ok=True)


@app.post('/api/export')
@roles('instructor', 'admin')
def export():
    d = request.json or {}
    fmt = d.get('format', 'csv')
    mode = d.get('mode', 'ai')

    if fmt not in ['csv', 'txt'] or mode not in ['ai', 'keyword']:
        return jsonify(error='Invalid format'), 400

    msgs = [
        r['message']
        for r in query('SELECT message FROM posts ORDER BY id')
    ]

    selected = [
        m for m in msgs
        if predict(m, words_for(current()))[mode] == 'Academic'
    ]

    out = io.StringIO()

    if fmt == 'csv':
        w = csv.writer(out)
        w.writerow(['Academic message'])
        w.writerows([
            (
                "'" + m
                if m.lstrip().startswith(('=', '+', '-', '@'))
                else m,
            )
            for m in selected
        ])
    else:
        out.write('\n'.join(selected))

    return Response(
        out.getvalue(),
        mimetype='text/csv' if fmt == 'csv' else 'text/plain',
        headers={
            'Content-Disposition':
            f'attachment; filename=academic.{fmt}'
        }
    )


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
