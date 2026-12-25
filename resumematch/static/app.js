const $ = id => document.getElementById(id);
$('resume_file').addEventListener('change', e => { $('fname').textContent = e.target.files[0]?.name || ''; });
$('sample').addEventListener('click', async () => {
  const d = await (await fetch('/api/sample')).json();
  $('resume').value = d.resume; $('job').value = d.job; analyse();
});
async function analyse() {
  $('error').textContent = '';
  const fd = new FormData();
  fd.append('resume', $('resume').value); fd.append('job', $('job').value);
  const f = $('resume_file').files[0]; if (f) fd.append('resume_file', f);
  const r = await fetch('/api/analyse', {method: 'POST', body: fd});
  const d = await r.json();
  if (!r.ok) { $('error').textContent = d.error || 'Something went wrong.'; return; }
  $('results').classList.remove('hidden');
  $('score').textContent = d.score + '%';
  $('ringbar').style.strokeDashoffset = 326.7 * (1 - d.score / 100);
  $('grade').textContent = d.grade;
  $('summary').textContent = `You match ${d.matched_count} of ${d.job_skill_count} skills in this job post · resume ${d.resume_words} words · ${d.quantified_count} quantified result(s)`;
  $('weighted').textContent = `Weighted by how often the job repeats each skill: ${d.weighted_score}%`;
  $('matched').innerHTML = d.matched.map(m => `<span class="chip ok">${m.skill} <small>×${m.job_mentions} in job</small></span>`).join('') || '<span class="muted">None yet</span>';
  $('missing').innerHTML = d.missing.map(m => `<span class="chip miss">${m.skill} <small>×${m.job_mentions} in job</small></span>`).join('') || '<span class="muted">Nothing missing 🎉</span>';
  $('checkcount').textContent = `— ${d.checks_passed}/${d.checks.length} passed`;
  $('checks').innerHTML = d.checks.map(c => `<li>${c.ok ? '✅' : '⬜'} ${c.label}</li>`).join('');
  $('suggestions').innerHTML = d.suggestions.map(s => `<li>${s}</li>`).join('');
  $('results').scrollIntoView({behavior: 'smooth'});
}
$('go').addEventListener('click', analyse);
$('report').addEventListener('click', async () => {
  const r = await fetch('/api/report', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({resume: $('resume').value, job: $('job').value})});
  const blob = await r.blob(); const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = 'resumematch-report.md'; a.click();
});
