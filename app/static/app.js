const form = document.querySelector('#import-form');
const input = document.querySelector('#file');
const zone = document.querySelector('#drop-zone');
const fileName = document.querySelector('#file-name');
const alertBox = document.querySelector('#alert');
const successBox = document.querySelector('#success');
const submit = document.querySelector('#submit');
const allowedExtensions = new Set(['csv', 'xls', 'xlsx']);
const maxFileSize = 10 * 1024 * 1024;

const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[char]));

function setFile(file, updateInput = false) {
  if (!file) return;
  const extension = file.name.split('.').pop().toLowerCase();
  if (!allowedExtensions.has(extension)) {
    resetFile();
    showError('Please choose a CSV, XLS, or XLSX file.');
    return;
  }
  if (file.size > maxFileSize) {
    resetFile();
    showError('The selected file exceeds the 10 MB size limit.');
    return;
  }
  if (updateInput) {
    try {
      const transfer = new DataTransfer();
      transfer.items.add(file);
      input.files = transfer.files;
    } catch (_) {
      showError('Your browser could not attach the dropped file. Please use Browse files instead.');
      return;
    }
  }
  fileName.textContent = file.name;
  fileName.parentElement.classList.add('selected');
  clearMessages();
}

function resetFile() {
  input.value = '';
  fileName.textContent = 'No file selected';
  fileName.parentElement.classList.remove('selected');
}

function showError(message) {
  successBox.classList.add('hidden');
  alertBox.textContent = message;
  alertBox.classList.remove('hidden');
}

function showSuccess(message) {
  alertBox.classList.add('hidden');
  successBox.textContent = message;
  successBox.classList.remove('hidden');
}

function clearMessages() {
  alertBox.classList.add('hidden');
  successBox.classList.add('hidden');
}

zone.addEventListener('click', event => {
  if (event.target.closest('#browse')) return;
  input.click();
});
zone.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); input.click(); } });
input.addEventListener('change', () => setFile(input.files[0]));
['dragenter', 'dragover'].forEach(type => zone.addEventListener(type, event => { event.preventDefault(); zone.classList.add('drag'); }));
['dragleave', 'drop'].forEach(type => zone.addEventListener(type, event => { event.preventDefault(); zone.classList.remove('drag'); }));
zone.addEventListener('drop', event => setFile(event.dataTransfer.files[0], true));

form.addEventListener('submit', async event => {
  event.preventDefault();
  const file = input.files[0];
  clearMessages();
  if (!file) { showError('Please choose a file before uploading.'); return; }
  submit.disabled = true;
  submit.innerHTML = '<i class="spinner"></i>Validating records';
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 30000);
  try {
    const body = new FormData();
    body.append('file', file);
    const response = await fetch('/employees/import', { method: 'POST', body, signal: controller.signal });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || 'Unable to import this file. Please try again.');
    render(data);
    showSuccess('Import completed successfully.');
  } catch (error) {
    const message = error.name === 'AbortError'
      ? 'The upload took too long. Please try again.'
      : error instanceof TypeError
      ? 'We could not reach the server. Please check your connection and try again.'
      : error.message || 'Unable to import this file. Please try again.';
    showError(message);
  } finally {
    window.clearTimeout(timeout);
    submit.disabled = false;
    submit.textContent = 'Upload and validate';
  }
});

function render(data) {
  document.querySelector('#results').classList.remove('hidden');
  document.querySelector('#summary').innerHTML = [
    ['Total Records', data.total_records],
    ['Inserted Records', data.inserted_records],
    ['Valid Records', data.valid_records],
    ['Invalid Records', data.invalid_records],
  ].map(([label, value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`).join('');
  document.querySelector('#valid-count').textContent = `${data.valid_records} record${data.valid_records === 1 ? '' : 's'}`;
  document.querySelector('#invalid-count').textContent = `${data.invalid_records} record${data.invalid_records === 1 ? '' : 's'}`;
  document.querySelector('#valid-body').innerHTML = data.valid_data.map(row => `<tr><td>${esc(row.name)}</td><td>${esc(row.email)}</td><td>${esc(row.department)}</td><td>${esc(row.salary)}</td></tr>`).join('') || '<tr><td class="empty-cell" colspan="4">No valid records.</td></tr>';
  document.querySelector('#invalid-body').innerHTML = data.invalid_data.map(row => `<tr><td>${row.row_number}</td><td>${esc(row.reason)}</td><td><pre>${esc(JSON.stringify(row.data))}</pre></td></tr>`).join('') || '<tr><td class="empty-cell" colspan="3">No invalid records.</td></tr>';
}
