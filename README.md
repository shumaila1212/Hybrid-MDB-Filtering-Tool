# MDB Filter Studio — local FYP demo

## Run (Windows PowerShell)
Install Python 3.11 or 3.12, then open this folder in VS Code:
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000 . Keep terminal running. Ctrl+C stops the server.
Demo admin: admin@local.test / AdminDemo123! (local demo only). Set MDB_ADMIN_PASSWORD before first run to override. The password is only used on initial database creation. Do not expose this demo to the internet. Student and instructor can register. Admin is provisioned on first run, not public signup. Instructor self-registration is for demo only; real deployments need approval and stronger account policies.

## Demo flow
1. Register a student and post a question. Logout.
2. Register an instructor, open Discussion board, classify, review/reply, and export academic posts as CSV or text. Local keywords supplement global exact-phrase rules. Phone detection is automatic.
3. Login as admin to block/unblock/delete users, edit global keywords, default mode and AI threshold. Deleting a user also deletes their posts.
4. Comparison shows held-out synthetic test metrics, confusion matrices and errors. Positive class = non-academic. Model: TF-IDF + logistic regression, trained at startup. Threshold changes predictions, not model weights. Dataset is synthetic, not actual VU student data; templates overlap between train and test, so scores are not real-world accuracy. Dataset CSV is regenerated at startup. Short ambiguous messages may still be misclassified; review manually. No claim of perfect accuracy.
5. Mock MDB: install Tampermonkey in Chrome, create a new userscript, paste mdb-filter.user.js and save. Login as instructor/admin, open Mock MDB and use the injected Extension button. It only works on this local simulation, not the real VU LMS. Reload or switch pages to reset filter.

SQLite database and session key are created locally. For a fresh demo stop the app and remove mdb.sqlite3 (all local accounts/posts/settings lost); keep .session-key or delete it to invalidate sessions. Back up first. No real LMS connection or automatic replies are enabled; instructor replies are manual. Hidden status is a review marker, not deletion. Student can see their own posts and replies. This is a local prototype, not production-ready.
