// Answers, citations and docstring text are all rendered via
// innerHTML -- escaped first. See Aria (Day 21) onward for why this
// matters even for content this project generated itself.
function escapeHtml(str) {
  return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

const EXAMPLES = [
  'Which project uses a CRDT for offline sync?',
  'Which project finds equivalent mutants?',
  'Which project scans for post-quantum crypto risk?',
];

let PROJECT_PORTS = {};

document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
  });
});

async function init() {
  const meta = await (await fetch('/api/meta')).json();
  document.getElementById('qwenNote').textContent = meta.qwen_key_set
    ? `QWEN_API_KEY is set — answers will be synthesized prose grounded in ${meta.chunk_count} indexed sections across ${meta.project_count} projects.`
    : `QWEN_API_KEY is not set — answers are the extractive fallback, over ${meta.chunk_count} indexed sections across ${meta.project_count} projects.`;

  const examples = document.getElementById('examples');
  examples.innerHTML = EXAMPLES.map((ex) =>
    `<button class="example-btn" type="button" data-text="${escapeHtml(ex)}">${escapeHtml(ex)}</button>`
  ).join('');
  examples.querySelectorAll('.example-btn').forEach((b) => {
    b.addEventListener('click', () => {
      document.getElementById('questionInput').value = b.dataset.text;
      runAsk();
    });
  });

  const projects = await (await fetch('/api/projects')).json();
  document.getElementById('projectsHeading').textContent = `Portfolio (${projects.length} projects)`;
  PROJECT_PORTS = Object.fromEntries(projects.map((p) => [p.name, p.port]));
  const rows = projects.map((p) => `
    <tr>
      <td>${escapeHtml(p.name)}</td>
      <td><a class="launch-link" href="http://127.0.0.1:${p.port}/web/index.html" target="_blank">:${p.port}</a></td>
    </tr>
  `).join('');
  document.getElementById('projectsOut').innerHTML = `<table><tbody>${rows}</tbody></table>`;
}

function renderCitation(c) {
  const port = PROJECT_PORTS[c.project_name];
  const launch = port
    ? `<a class="launch-link" href="http://127.0.0.1:${port}/web/index.html" target="_blank">open :${port}</a>`
    : '';
  return `<div class="citation"><strong>${escapeHtml(c.project_name)}</strong> / ${escapeHtml(c.file)} — "${escapeHtml(c.heading)}" ${launch}</div>`;
}

async function runAsk() {
  const question = document.getElementById('questionInput').value.trim();
  if (!question) return;
  const out = document.getElementById('answerOut');
  out.innerHTML = '<p class="hint">Retrieving…</p>';

  const data = await (await fetch('/api/ask', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, use_llm: true }),
  })).json();

  const sourceTag = `<span class="tag ${data.source}">${escapeHtml(data.source)}</span>`;
  const note = data.note ? `<p class="hint">Note: ${escapeHtml(data.note)}</p>` : '';
  const citations = data.citations.map(renderCitation).join('') || '<p class="hint">No citations.</p>';

  out.innerHTML = `
    <div class="card">
      <h2>Answer ${sourceTag}</h2>
      <pre>${escapeHtml(data.answer)}</pre>
      ${note}
    </div>
    <div class="card">
      <h2>Citations</h2>
      ${citations}
    </div>
  `;
}

document.getElementById('btnSweep').addEventListener('click', async () => {
  const out = document.getElementById('sweepOut');
  out.innerHTML = '<p class="hint">Running…</p>';
  const data = await (await fetch('/api/sweep')).json();
  const rows = data.results.map((r) => `
    <tr>
      <td class="${r.correct ? 'status-ok' : 'status-bad'}">${r.correct ? 'correct' : 'wrong'}</td>
      <td>${escapeHtml(r.question)}</td>
      <td>${escapeHtml(r.expected)}</td>
      <td>${escapeHtml(r.got || '-')}</td>
    </tr>
  `).join('');
  out.innerHTML = `
    <div class="metric-row">
      <div class="metric ${data.accuracy >= 0.85 ? 'good' : 'bad'}"><div class="v">${Math.round(data.accuracy * 100)}%</div><div class="k">accuracy</div></div>
      <div class="metric"><div class="v">${data.correct} / ${data.total}</div><div class="k">correct</div></div>
    </div>
    <table><thead><tr><th>Result</th><th>Question</th><th>Expected</th><th>Got</th></tr></thead><tbody>${rows}</tbody></table>
  `;
});

document.getElementById('btnAsk').addEventListener('click', runAsk);
init();
