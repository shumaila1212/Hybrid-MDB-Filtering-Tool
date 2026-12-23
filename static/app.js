
const role = document.body.dataset.role;
const token = document.querySelector('meta[name=csrf]').content;

const el = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[c]));

async function api(path, data) {
    const r = await fetch('/api/' + path, data === undefined ? {} : {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRF-Token': token
        },
        body: JSON.stringify(data)
    });

    const result = await r.json().catch(() => ({}));

    if (!r.ok) {
        throw Error(result.error || 'Request failed (' + r.status + ')');
    }

    return result;
}

let state, page, results = [], metric;
let activeCharts = [];

function clearCharts() {
    activeCharts.forEach(c => c.destroy());
    activeCharts = [];
}

function drawCharts() {
    if (!window.Chart || !metric) return;

    clearCharts();

    const m = metric;

    const common = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'bottom',
                labels: {
                    usePointStyle: true,
                    boxWidth: 8,
                    font: {
                        family: 'DM Sans',
                        size: 11
                    }
                }
            }
        }
    };

    const a = el('modelChart');
    const b = el('statusChart');

    if (a) {
        activeCharts.push(new Chart(a, {
            type: 'bar',
            data: {
                labels: ['Accuracy', 'Precision', 'Recall', 'F1 score'],
                datasets: [
                    {
                        label: 'AI classifier',
                        data: [
                            m.ai.accuracy,
                            m.ai.precision,
                            m.ai.recall,
                            m.ai.f1
                        ],
                        backgroundColor: '#4169e1',
                        borderRadius: 7
                    },
                    {
                        label: 'Keyword filter',
                        data: [
                            m.keyword.accuracy,
                            m.keyword.precision,
                            m.keyword.recall,
                            m.keyword.f1
                        ],
                        backgroundColor: '#9aa9c2',
                        borderRadius: 7
                    }
                ]
            },
            options: {
                ...common,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: v => v + '%'
                        },
                        grid: {
                            color: '#edf1f7'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        }));
    }

    if (b) {
        const counts = ['new', 'reviewed', 'hidden'].map(
            k => state.posts.filter(p => (p.status || 'new') === k).length
        );

        activeCharts.push(new Chart(b, {
            type: 'doughnut',
            data: {
                labels: ['Pending review', 'Reviewed', 'Hidden'],
                datasets: [{
                    data: counts,
                    backgroundColor: ['#e5a33c', '#20a47a', '#8795ad'],
                    borderWidth: 0,
                    hoverOffset: 5
                }]
            },
            options: {
                ...common,
                cutout: '68%'
            }
        }));
    }
}

const menus = role === 'student'
    ? ['My posts', 'New message']
    : role === 'admin'
        ? ['Overview', 'Discussion board', 'Comparison', 'Keywords', 'Users', 'Settings', 'Mock MDB']
        : ['Overview', 'Discussion board', 'Comparison', 'Keywords', 'Mock MDB'];

function notice(s) {
    el('notice').textContent = s;
    setTimeout(() => el('notice').textContent = '', 4000);
}

async function go(p) {
    page = p;
    el('heading').textContent = p;

    document.querySelectorAll('nav button').forEach(b => {
        b.classList.toggle('active', b.textContent === p);
    });

    try {
        state = await api('data');

        if (p === 'Overview' || p === 'Comparison') {
            metric = await api('metrics');
        }

        render();
    } catch (e) {
        notice(e.message);
    }
}

el('nav').innerHTML = menus.map(p => `<button>${p}</button>`).join('');

document.querySelectorAll('nav button').forEach(b => {
    b.onclick = () => go(b.textContent);
});

function tag(s) {
    return `<span class="tag ${s === 'Non-academic' ? 'non' : ''}">${esc(s)}</span>`;
}

function render() {
    clearCharts();

    let c = el('content');

    // STUDENT: NEW MESSAGE
    if (page === 'New message') {
        c.innerHTML = `
            <div class="panel">
                <h2>Post to discussion board</h2>
                <textarea id="msg" maxlength="2000"
                    placeholder="Write your course question..."></textarea>
                <button id="send">Post message</button>
            </div>`;

        el('send').onclick = async () => {
            try {
                await api('post', {
                    message: el('msg').value
                });

                notice('Message posted successfully.');
                go('My posts');
            } catch (e) {
                notice(e.message);
            }
        };

        return;
    }

    // STUDENT: MY POSTS
    if (page === 'My posts') {
        c.innerHTML = `
            <div class="panel">
                <h2>Your messages</h2>
                ${state.posts.map(p => `
                    <div class="post">
                        <p>${esc(p.message)}</p>
                        ${tag(p.status)}
                        ${p.reply ? `<p>Instructor reply: ${esc(p.reply)}</p>` : ''}
                    </div>
                `).join('') || 'No posts yet.'}
            </div>`;

        return;
    }

    // OVERVIEW AND COMPARISON
    if (page === 'Overview' || page === 'Comparison') {
        let m = metric;

        c.innerHTML = `
            <div class="stats">
                ${[
                    ['Total posts', state.posts.length],
                    ['Test samples', m.test_size],
                    ['AI accuracy', m.ai.accuracy + '%'],
                    ['Keyword accuracy', m.keyword.accuracy + '%']
                ].map(([a, b]) => `
                    <div class="stat">
                        ${a}
                        <strong>${b}</strong>
                    </div>
                `).join('')}
            </div>

            <div class="columns">
                <div class="panel">
                    <h2>Model performance comparison</h2>
                    <div class="chart-wrap">
                        <canvas id="modelChart"></canvas>
                    </div>
                </div>

                <div class="panel">
                    <h2>Post review status</h2>
                    <div class="chart-wrap">
                        <canvas id="statusChart"></canvas>
                    </div>
                </div>
            </div>

            <div class="columns">
                ${['keyword', 'ai'].map(k => `
                    <div class="panel">
                        <h2>${k === 'ai' ? 'AI classifier' : 'Keyword filter'}</h2>

                        ${['accuracy', 'precision', 'recall', 'f1'].map(n => `
                            <div class="metric">
                                ${n.toUpperCase()}
                                <span>${m[k][n]}%</span>
                                <div class="bar">
                                    <i style="width:${m[k][n]}%"></i>
                                </div>
                            </div>
                        `).join('')}

                        <h3>Confusion matrix</h3>
                        <p class="small">
                            Rows: actual · Columns: predicted ·
                            Positive: non-academic
                        </p>

                        <table>
                            <tr>
                                <th></th>
                                <th>Academic</th>
                                <th>Non-academic</th>
                            </tr>

                            ${m[k].matrix.map((r, i) => `
                                <tr>
                                    <th>${i ? 'Non-academic' : 'Academic'}</th>
                                    <td>${r[0]}</td>
                                    <td>${r[1]}</td>
                                </tr>
                            `).join('')}
                        </table>
                    </div>
                `).join('')}
            </div>

            <div class="panel">
                <h2>Misclassified examples</h2>

                <div class="scroll">
                    <table>
                        <tr>
                            <th>Message</th>
                            <th>Actual</th>
                            <th>Keyword</th>
                            <th>AI</th>
                        </tr>

                        ${m.errors.map(e => `
                            <tr>
                                <td>${esc(e.message)}</td>
                                <td>${tag(e.actual)}</td>
                                <td>${tag(e.keyword)}</td>
                                <td>${tag(e.ai)}</td>
                            </tr>
                        `).join('')}
                    </table>
                </div>
            </div>`;

        drawCharts();
        return;
    }

    // DISCUSSION BOARD AND MOCK MDB
    if (page === 'Discussion board' || page === 'Mock MDB') {
        c.innerHTML = `
            <div class="panel">
                <h2>${page === 'Mock MDB' ? 'Simulated LMS board' : 'Review discussion posts'}</h2>

                <div class="actions">
                    <button id="classify">Classify posts</button>

                    <select id="mode">
                        <option value="ai">AI filter</option>
                        <option value="keyword">Keyword filter</option>
                    </select>

                    <button class="secondary" id="csv">Export CSV</button>
                    <button class="secondary" id="txt">Export text</button>
                </div>

                <div id="posts">
                    ${state.posts.map((p, i) => `
                        <article class="post" data-mdb-post data-index="${i}">
                            <div class="small">
                                ${esc(p.name)} · #${p.id} · ${esc(p.status)}
                            </div>

                            <p class="message">${esc(p.message)}</p>

                            <div class="result"></div>

                            <div class="actions">
                                <button class="secondary" data-review="${p.id}">
                                    Review / reply
                                </button>
                            </div>

                            <div class="review" hidden>
                                <textarea placeholder="Reply to student">${esc(p.reply)}</textarea>

                                <select>
                                    <option value="reviewed">Reviewed</option>
                                    <option value="hidden">Hidden</option>
                                    <option value="new">New</option>
                                </select>

                                <button data-save="${p.id}">Save action</button>
                            </div>
                        </article>
                    `).join('')}
                </div>
            </div>`;

        if (page === 'Mock MDB') {
            c.insertAdjacentHTML(
                'afterbegin',
                '<p class="small">Local LMS simulation. Install the included Tampermonkey userscript to add the injected filter control.</p>'
            );
        }

        el('mode').value = state.settings.mode || 'ai';

        async function classify() {
            try {
                let r = await api('classify', {
                    messages: state.posts.map(p => p.message)
                });

                results = r.results;

                document.querySelectorAll('[data-mdb-post]').forEach((a, i) => {
                    a.querySelector('.result').innerHTML =
                        tag(results[i][el('mode').value]);
                });
            } catch (e) {
                notice(e.message);
            }
        }

        el('classify').onclick = classify;

        el('mode').onchange = () => {
            if (results.length === state.posts.length) {
                document.querySelectorAll('[data-mdb-post]').forEach((a, i) => {
                    a.querySelector('.result').innerHTML =
                        tag(results[i][el('mode').value]);
                });
            }
        };

        for (let f of ['csv', 'txt']) {
            el(f).onclick = async () => {
                try {
                    let r = await fetch('/api/export', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRF-Token': token
                        },
                        body: JSON.stringify({
                            format: f,
                            mode: el('mode').value
                        })
                    });

                    if (!r.ok) {
                        notice('Export failed');
                        return;
                    }

                    let a = document.createElement('a');
                    a.href = URL.createObjectURL(await r.blob());
                    a.download = 'academic.' + f;
                    a.click();

                    URL.revokeObjectURL(a.href);
                } catch (e) {
                    notice(e.message);
                }
            };
        }

        document.querySelectorAll('[data-review]').forEach(b => {
            b.onclick = () => {
                b.closest('article').querySelector('.review').hidden = false;
            };
        });

        document.querySelectorAll('[data-save]').forEach(b => {
            b.onclick = async () => {
                try {
                    let r = b.closest('.review');

                    await api('review', {
                        id: +b.dataset.save,
                        reply: r.querySelector('textarea').value,
                        status: r.querySelector('select').value
                    });

                    notice('Review saved.');
                    go(page);
                } catch (e) {
                    notice(e.message);
                }
            };
        });

        return;
    }

    // KEYWORDS
    if (page === 'Keywords') {
        let words = role === 'admin'
            ? state.settings.keywords
            : state.keywords;

        c.innerHTML = `
            <div class="panel">
                <h2>${role === 'admin' ? 'Global' : 'Local'} keywords</h2>

                <p>
                    One exact phrase per line. Phone-number detection is automatic.
                    Instructor keywords supplement global rules.
                </p>

                <textarea id="words">${esc(words.join('\n'))}</textarea>

                <button id="save">Save keywords</button>
            </div>`;

        el('save').onclick = async () => {
            try {
                await api('keywords', {
                    keywords: el('words').value
                        .split('\n')
                        .map(s => s.trim())
                        .filter(Boolean)
                });

                notice('Keywords saved successfully.');
            } catch (e) {
                notice(e.message);
            }
        };

        return;
    }

    // ADMIN: USER MANAGEMENT
    if (page === 'Users') {
        c.innerHTML = `
            <div class="panel">
                <h2>User management</h2>

                <div class="scroll">
                    <table>
                        <tr>
                            <th>User</th>
                            <th>Role</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>

                        ${state.users.map(u => `
                            <tr>
                                <td>
                                    ${esc(u.name)}
                                    <br>
                                    ${esc(u.email)}
                                </td>

                                <td>${esc(u.role)}</td>

                                <td>${u.blocked ? 'Blocked' : 'Active'}</td>

                                <td>
                                    ${u.role === 'admin' ? '—' : `
                                        <button
                                            class="secondary"
                                            data-user="${u.id}"
                                            data-act="${u.blocked ? 'unblock' : 'block'}">
                                            ${u.blocked ? 'Unblock' : 'Block'}
                                        </button>

                                        <button
                                            class="danger"
                                            data-user="${u.id}"
                                            data-act="delete">
                                            Delete
                                        </button>
                                    `}
                                </td>
                            </tr>
                        `).join('')}
                    </table>
                </div>
            </div>`;

        document.querySelectorAll('[data-user]').forEach(b => {
            b.onclick = async () => {
                if (
                    b.dataset.act === 'delete' &&
                    !confirm('Delete user and their posts permanently?')
                ) return;

                try {
                    await api('user', {
                        id: +b.dataset.user,
                        action: b.dataset.act
                    });

                    notice('User updated successfully.');
                    go('Users');
                } catch (e) {
                    notice(e.message);
                }
            };
        });

        return;
    }

    // ADMIN: SETTINGS AND AI MODEL TRAINING
    if (page === 'Settings') {
        let s = state.settings;

        c.innerHTML = `
            <div class="panel">
                <h2>Model & defaults</h2>

                <label>
                    Default filter

                    <select id="default">
                        <option value="ai">AI</option>
                        <option value="keyword">Keyword</option>
                    </select>
                </label>

                <label>
                    Non-academic probability threshold

                    <input
                        type="number"
                        min="0.1"
                        max="0.9"
                        step="0.05"
                        id="threshold"
                        value="${s.threshold}">
                </label>

                <p>
                    Model: TF-IDF + Logistic Regression.
                    Threshold changes predictions, not training weights.
                </p>

                <button id="save">Save settings</button>
            </div>

            <div class="panel" style="margin-top:20px">
                <h2>AI Model Training</h2>

                <p>
                    Retrain the AI classifier using the current dataset.csv file.
                    The new model will replace the active model only if training
                    completes successfully.
                </p>

                <div class="actions">
                    <button id="retrain">Retrain AI Model</button>
                </div>

                <p class="small" id="trainStatus">
                    Model training is ready.
                </p>

                <div id="trainingInfo"></div>

                <div id="trainMetrics"></div>
            </div>
        `;

        el('default').value = s.mode;

        el('save').onclick = async () => {
            try {
                await api('settings', {
                    mode: el('default').value,
                    threshold: +el('threshold').value
                });

                notice('Settings saved successfully.');
            } catch (e) {
                notice(e.message);
            }
        };

        // RETRAIN AI MODEL
        el('retrain').onclick = async () => {
            const btn = el('retrain');

            if (!confirm(
                'Are you sure you want to retrain the AI model using dataset.csv?'
            )) return;

            btn.disabled = true;
            btn.textContent = 'Training in progress...';

            el('trainStatus').textContent =
                'Please wait. The AI model is being retrained...';

            el('trainingInfo').innerHTML = '';
            el('trainMetrics').innerHTML = '';

            try {
                // Send retraining request to Flask
                const result = await api('retrain', {});

                // Fetch updated evaluation metrics
                const updatedMetrics = await api('metrics');

                const training = result.training_info || result.training || result;

                const datasetSize =
                    training.dataset_size ?? result.dataset_size ?? 'N/A';

                const trainSize =
                    training.train_size ?? result.train_size ?? 'N/A';

                const testSize =
                    training.test_size ?? result.test_size ?? updatedMetrics.test_size ?? 'N/A';

                const trainedAt =
                    training.trained_at ?? result.trained_at ?? 'Just now';

                el('trainStatus').textContent =
                    result.message || 'AI model retrained successfully!';

                el('trainingInfo').innerHTML = `
                    <h3>Training Information</h3>

                    <div class="stats">
                        <div class="stat">
                            Dataset Records
                            <strong>${esc(datasetSize)}</strong>
                        </div>

                        <div class="stat">
                            Training Records
                            <strong>${esc(trainSize)}</strong>
                        </div>

                        <div class="stat">
                            Testing Records
                            <strong>${esc(testSize)}</strong>
                        </div>
                    </div>

                    <p class="small">
                        Last trained: ${esc(trainedAt)}
                    </p>
                `;

                const ai = updatedMetrics.ai;

                el('trainMetrics').innerHTML = `
                    <h3>Updated AI Model Evaluation</h3>

                    ${[
                        ['Accuracy', ai.accuracy],
                        ['Precision', ai.precision],
                        ['Recall', ai.recall],
                        ['F1 Score', ai.f1]
                    ].map(([name, value]) => `
                        <div class="metric">
                            ${name}
                            <span>${value}%</span>

                            <div class="bar">
                                <i style="width:${value}%"></i>
                            </div>
                        </div>
                    `).join('')}
                `;

                // Update dashboard metrics if needed
                metric = updatedMetrics;

                notice('AI model retrained successfully.');

            } catch (e) {
                el('trainStatus').textContent =
                    'Training failed: ' + e.message;

                notice(e.message);

            } finally {
                btn.disabled = false;
                btn.textContent = 'Retrain AI Model';
            }
        };

        return;
    }
}

go(menus[0]);
