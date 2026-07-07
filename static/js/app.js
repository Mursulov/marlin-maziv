document.addEventListener('DOMContentLoaded', function(){
  const stateEl = document.getElementById('connection-state');
  const statusBarTempEl = document.getElementById('status-bar-temp');
  const statusBarModeEl = document.getElementById('status-bar-mode');
  const statusBarProgressEl = document.getElementById('status-bar-progress');
  const extruderTempEl = document.getElementById('extruder-temp');
  const extruderTargetEl = document.getElementById('extruder-target');
  const bedTempEl = document.getElementById('bed-temp');
  const bedTargetEl = document.getElementById('bed-target');
  const endstopsEl = document.getElementById('endstops');
  const printerStateEl = document.getElementById('printer-state');
  const progressLabelEl = document.getElementById('print-progress-label');
  const progressBarEl = document.getElementById('print-progress-bar');
  const printFileEl = document.getElementById('print-file');
  const printStateEl = document.getElementById('print-state');
  const uploadForm = document.getElementById('upload-form');
  const gcodeForm = document.getElementById('gcode-form');
  const gcodeInput = document.getElementById('gcode-command');
  const storageFilesSelect = document.getElementById('storage-files');
  const refreshFilesButton = document.getElementById('refresh-files');
  const printStorageFileButton = document.getElementById('print-storage-file');

  function renderStatus(data) {
    if (!data || data.error) {
      stateEl.textContent = 'Отключено';
      stateEl.style.background = '#7f1d1d';
      extruderTempEl.textContent = '--';
      extruderTargetEl.textContent = '--';
      bedTempEl.textContent = '--';
      bedTargetEl.textContent = '--';
      endstopsEl.textContent = '--';
      printerStateEl.textContent = 'нет связи';
      return;
    }

    stateEl.textContent = data.connected ? 'Подключено' : 'Отключено';
    stateEl.style.background = data.connected ? '#166534' : '#7f1d1d';
    const temp = data.temperature || {};
    statusBarTempEl.textContent = `Температура: ${temp.extruder ?? '--'}°C / ${temp.bed ?? '--'}°C`;
    statusBarModeEl.textContent = `Режим: ${data.state || 'готов'}`;
    statusBarProgressEl.textContent = `Прогресс: ${data.print_progress ?? 0}%`;
    extruderTempEl.textContent = `${temp.extruder ?? '--'}°C`;
    extruderTargetEl.textContent = `${temp.extruder_target ?? '--'}°C`;
    bedTempEl.textContent = `${temp.bed ?? '--'}°C`;
    bedTargetEl.textContent = `${temp.bed_target ?? '--'}°C`;
    const endstops = data.endstops || {};
    endstopsEl.textContent = `X:${endstops.x_min ?? '-'} Y:${endstops.y_min ?? '-'} Z:${endstops.z_min ?? '-'}`;
    printerStateEl.textContent = data.state || (data.connected ? 'готов' : 'нет связи');
    progressLabelEl.textContent = `Прогресс: ${data.print_progress ?? 0}%`;
    progressBarEl.style.width = `${data.print_progress ?? 0}%`;
    printFileEl.textContent = data.print_file || '—';
    printStateEl.textContent = data.is_printing ? 'печать' : 'готово';
  }

  async function refreshStatus() {
    try {
      const response = await fetch('/api/status');
      const data = await response.json();
      renderStatus(data);
    } catch (err) {
      renderStatus({ error: true });
    }
  }

  async function refreshStorageFiles() {
    if (!storageFilesSelect) return;
    try {
      const response = await fetch('/api/files');
      const data = await response.json();
      storageFilesSelect.innerHTML = '';
      const files = data.files || [];
      files.forEach((file) => {
        const option = document.createElement('option');
        option.value = file;
        option.textContent = file;
        storageFilesSelect.appendChild(option);
      });
      if (!files.length) {
        const option = document.createElement('option');
        option.textContent = 'Файлов не найдено';
        storageFilesSelect.appendChild(option);
      }
    } catch (err) {
      storageFilesSelect.innerHTML = '';
      const option = document.createElement('option');
      option.textContent = 'Ошибка получения списка';
      storageFilesSelect.appendChild(option);
    }
  }

  document.querySelectorAll('button[data-action]').forEach(button => {
    button.addEventListener('click', async () => {
      const action = button.getAttribute('data-action');
      if (action === 'connect') {
        await fetch('/api/connect', { method: 'POST' });
      } else if (action === 'disconnect') {
        await fetch('/api/disconnect', { method: 'POST' });
      } else if (action === 'home') {
        await fetch('/api/home', { method: 'POST' });
      } else if (action === 'heat') {
        await fetch('/api/heat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ temperature: 200, target: 'extruder' })
        });
      } else if (action === 'move') {
        const axis = button.getAttribute('data-axis');
        const distance = Number(button.getAttribute('data-distance'));
        await fetch('/api/move', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ axis, distance, speed: 1200 })
        });
      } else if (action === 'zero') {
        const axis = button.getAttribute('data-axis');
        await fetch('/api/zero', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ axis })
        });
      } else if (action === 'print-start') {
        await fetch('/api/print/start', { method: 'POST' });
      } else if (action === 'calibrate-bed') {
        await fetch('/api/calibrate/bed', { method: 'POST' });
      } else if (action === 'print-pause') {
        await fetch('/api/print/pause', { method: 'POST' });
      } else if (action === 'print-resume') {
        await fetch('/api/print/resume', { method: 'POST' });
      } else if (action === 'print-stop') {
        await fetch('/api/print/stop', { method: 'POST' });
      } else if (action === 'fan') {
        const speed = Number(button.getAttribute('data-speed') || 255);
        await fetch('/api/fan', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ speed })
        });
      }
      await refreshStatus();
    });
  });

  if (uploadForm) {
    uploadForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const formData = new FormData(uploadForm);
      const response = await fetch('/api/upload/stl', {
        method: 'POST',
        body: formData
      });
      await response.json();
      await refreshStatus();
    });
  }

  if (gcodeForm) {
    gcodeForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const command = gcodeInput.value.trim();
      if (!command) return;
      await fetch('/api/gcode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command })
      });
      gcodeInput.value = '';
      await refreshStatus();
    });
  }

  if (refreshFilesButton) {
    refreshFilesButton.addEventListener('click', refreshStorageFiles);
  }

  if (printStorageFileButton && storageFilesSelect) {
    printStorageFileButton.addEventListener('click', async () => {
      const filename = storageFilesSelect.value;
      if (!filename || filename === 'Файлов не найдено') return;
      await fetch('/api/files/print', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename })
      });
      await refreshStatus();
    });
  }

  refreshStatus();
  refreshStorageFiles();
  setInterval(refreshStatus, 2000);
});
