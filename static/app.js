document.querySelector('.mobile-toggle')?.addEventListener('click', function () {
  const expanded = this.getAttribute('aria-expanded') === 'true';
  this.setAttribute('aria-expanded', String(!expanded));
  document.body.classList.toggle('nav-open', !expanded);
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    document.body.classList.remove('nav-open');
    document.querySelector('.mobile-toggle')?.setAttribute('aria-expanded', 'false');
  }
});
document.querySelectorAll('form[data-confirm]').forEach((form) => {
  form.addEventListener('submit', (event) => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});
document.querySelectorAll('form').forEach((form) => {
  form.addEventListener('submit', () => {
    if (!form.checkValidity()) return;
    // Preserve the clicked submitter's name/value while guarding repeated clicks.
    window.setTimeout(() => form.querySelectorAll('button[type="submit"]').forEach((button) => {
      button.disabled = true;
      button.setAttribute('aria-busy', 'true');
    }), 0);
  });
});
const start = document.querySelector('#id_start_date');
const end = document.querySelector('#id_end_date');
if (start && end) {
  const holidays = new Set(JSON.parse(document.querySelector('#holiday-dates').textContent));
  const estimate = () => {
    const label = document.querySelector('#day-estimate span');
    if (!start.value || !end.value) { label.textContent = 'Select dates to calculate working days.'; return; }
    const from = new Date(start.value + 'T00:00:00Z');
    const to = new Date(end.value + 'T00:00:00Z');
    if (to < from) { label.textContent = 'End date must be on or after the start date.'; return; }
    if (to.getUTCFullYear() !== from.getUTCFullYear()) { label.textContent = 'Please submit a separate request for each year.'; return; }
    let days = 0;
    for (let d = new Date(from); d <= to; d.setUTCDate(d.getUTCDate() + 1)) {
      if (d.getUTCDay() !== 0 && d.getUTCDay() !== 6 && !holidays.has(d.toISOString().slice(0, 10))) days++;
    }
    label.textContent = `${days} working day${days === 1 ? '' : 's'} · Weekends and holidays excluded`;
  };
  start.addEventListener('change', estimate);
  end.addEventListener('change', estimate);
  estimate();
}
