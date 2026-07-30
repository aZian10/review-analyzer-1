(function () {
  'use strict';

  const els = {
    statusDot: document.getElementById('status-dot'),
    statusLabel: document.getElementById('status-label'),
    tabs: document.querySelectorAll('.tab'),
    panels: document.querySelectorAll('.panel'),
    dropZone: document.getElementById('drop-zone'),
    fileInput: document.getElementById('file-input'),
    fileInfo: document.getElementById('file-info'),
    fileName: document.getElementById('file-name'),
    fileRemove: document.getElementById('file-remove'),
    folderInput: document.getElementById('folder-input'),
    translateToggle: document.getElementById('translate-toggle'),
    analyzeBtn: document.getElementById('analyze-btn'),
    result: document.getElementById('result'),
    error: document.getElementById('error'),
    errorDesc: document.getElementById('error-desc'),
    summaryCards: document.getElementById('summary-cards'),
    costGrid: document.getElementById('cost-grid'),
    breakdowns: document.getElementById('breakdowns'),
    reviewsBody: document.getElementById('reviews-body'),
    reviewsCount: document.getElementById('reviews-count'),
    downloadBtn: document.getElementById('download-btn'),
    resultTimestamp: document.getElementById('result-timestamp'),
    resultFilename: document.getElementById('result-filename'),
  };

  let selectedFile = null;
  let activeTab = 'file';
  let lastResult = null;
  let lastFilename = null;

  // --- Health check ---

  async function checkHealth() {
    try {
      const res = await fetch('/api/health', { signal: AbortSignal.timeout(4000) });
      if (res.ok) {
        els.statusDot.className = 'status-dot connected';
        els.statusLabel.textContent = 'Connected';
      } else {
        throw new Error('Not OK');
      }
    } catch {
      els.statusDot.className = 'status-dot disconnected';
      els.statusLabel.textContent = 'Disconnected';
    }
  }
  checkHealth();
  setInterval(checkHealth, 15000);

  // --- Tabs ---

  els.tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      els.tabs.forEach(function (t) { t.classList.remove('active'); });
      els.panels.forEach(function (p) { p.classList.remove('active'); });
      tab.classList.add('active');
      activeTab = tab.dataset.tab;
      document.getElementById('panel-' + activeTab).classList.add('active');
      updateButtonState();
    });
  });

  // --- File drag & drop ---

  els.dropZone.addEventListener('click', function () {
    if (!selectedFile) els.fileInput.click();
  });

  els.fileInput.addEventListener('change', function () {
    if (this.files.length) selectFile(this.files[0]);
  });

  els.dropZone.addEventListener('dragover', function (e) {
    e.preventDefault();
    els.dropZone.classList.add('drag-over');
  });

  els.dropZone.addEventListener('dragleave', function () {
    els.dropZone.classList.remove('drag-over');
  });

  els.dropZone.addEventListener('drop', function (e) {
    e.preventDefault();
    els.dropZone.classList.remove('drag-over');
    if (e.dataTransfer.files.length) selectFile(e.dataTransfer.files[0]);
  });

  els.fileRemove.addEventListener('click', function (e) {
    e.stopPropagation();
    clearFile();
  });

  function selectFile(file) {
    if (!file.name.endsWith('.xlsx')) {
      showError('Please select a .xlsx file.');
      return;
    }
    selectedFile = file;
    els.dropZone.classList.add('has-file');
    els.dropZone.querySelector('.drop-zone-content').hidden = true;
    els.fileInfo.hidden = false;
    els.fileName.textContent = file.name;
    updateButtonState();
  }

  function clearFile() {
    selectedFile = null;
    els.fileInput.value = '';
    els.dropZone.classList.remove('has-file');
    els.dropZone.querySelector('.drop-zone-content').hidden = false;
    els.fileInfo.hidden = true;
    els.fileName.textContent = '';
    updateButtonState();
  }

  // --- Folder input ---

  els.folderInput.addEventListener('input', updateButtonState);

  // --- Button state ---

  function updateButtonState() {
    var ready = false;
    if (activeTab === 'file') {
      ready = !!selectedFile;
    } else {
      ready = els.folderInput.value.trim().length > 0;
    }
    els.analyzeBtn.disabled = !ready;
  }

  // --- Download button ---

  els.downloadBtn.addEventListener('click', function () {
    if (lastFilename) {
      window.open('/download/' + lastFilename, '_blank');
    }
  });

  // --- Analyze ---

  els.analyzeBtn.addEventListener('click', async function () {
    if (els.analyzeBtn.disabled) return;
    hideMessages();

    els.analyzeBtn.classList.add('loading');
    els.analyzeBtn.disabled = true;

    try {
      var endpoint, body;

      if (activeTab === 'file') {
        endpoint = '/analyze-file/';
        var formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('translate', String(els.translateToggle.checked));
        body = formData;
      } else {
        endpoint = '/analyze-folder/';
        var params = new URLSearchParams();
        params.append('folder_path', els.folderInput.value.trim());
        params.append('translate', String(els.translateToggle.checked));
        body = params;
      }

      var res = await fetch(endpoint, { method: 'POST', body: body });

      if (!res.ok) {
        var errData;
        try { errData = await res.json(); } catch { errData = null; }
        throw new Error((errData && errData.detail) || 'Request failed (' + res.status + ')');
      }

      var data = await res.json();
      lastResult = data;
      lastFilename = data.output_file;
      renderResults(data);
    } catch (err) {
      showError(err.message);
    } finally {
      els.analyzeBtn.classList.remove('loading');
      els.analyzeBtn.disabled = false;
      updateButtonState();
    }
  });

  // --- Render results ---

  function renderResults(data) {
    var summary = data.summary;
    var cost = data.cost_report;
    var reviews = data.reviews;

    // Summary cards
    renderSummaryCards(summary);

    // Cost overview
    renderCostGrid(cost);

    // Breakdowns
    renderBreakdowns(summary);

    // Reviews table
    renderReviewsTable(reviews);
    els.reviewsCount.textContent = '(' + reviews.length + ')';

    // Footer
    var now = new Date();
    els.resultTimestamp.textContent = now.toLocaleString();
    els.resultFilename.textContent = data.output_file;

    els.result.hidden = false;
    els.error.hidden = true;
  }

  function renderSummaryCards(summary) {
    var cards = [
      { value: summary.total_reviews, label: 'Total Reviews' },
      { value: summary.high_severity, label: 'High Severity', cls: 'high' },
      { value: summary.medium_severity, label: 'Medium Severity', cls: 'medium' },
      { value: summary.low_severity, label: 'Low Severity', cls: 'low' },
      { value: Object.keys(summary.error_types).length, label: 'Error Types' },
      { value: Object.keys(summary.components).length, label: 'Components' },
    ];

    els.summaryCards.innerHTML = cards.map(function (c) {
      return '<div class="summary-card' + (c.cls ? ' ' + c.cls : '') + '">' +
        '<div class="summary-card-value">' + c.value + '</div>' +
        '<div class="summary-card-label">' + c.label + '</div>' +
        '</div>';
    }).join('');
  }

  function renderCostGrid(cost) {
    var items = [
      { value: cost.total_original_tokens.toLocaleString(), label: 'Original Tokens' },
      { value: cost.total_translated_tokens.toLocaleString(), label: 'Translated Tokens' },
      { value: cost.saved_tokens.toLocaleString(), label: 'Tokens Saved', cls: 'savings' },
      { value: '$' + cost.estimated_cost_without_translation, label: 'Cost w/o Translation' },
      { value: '$' + cost.estimated_cost_with_translation, label: 'Cost w/ Translation' },
      { value: '$' + cost.total_savings, label: 'Total Savings', cls: 'savings' },
    ];

    els.costGrid.innerHTML = items.map(function (item) {
      return '<div class="cost-item' + (item.cls ? ' ' + item.cls : '') + '">' +
        '<div class="cost-item-value">' + item.value + '</div>' +
        '<div class="cost-item-label">' + item.label + '</div>' +
        '</div>';
    }).join('');
  }

  function renderBreakdowns(summary) {
    var groups = [
      { label: 'Severity', chips: [
        { text: 'High', count: summary.high_severity, cls: 'chip-high' },
        { text: 'Medium', count: summary.medium_severity, cls: 'chip-medium' },
        { text: 'Low', count: summary.low_severity, cls: 'chip-low' },
      ]},
      { label: 'Error Types', chips: Object.entries(summary.error_types).map(function (e) {
        return { text: e[0], count: e[1] };
      })},
      { label: 'Components', chips: Object.entries(summary.components).map(function (e) {
        return { text: e[0], count: e[1] };
      })},
    ];

    els.breakdowns.innerHTML = groups.map(function (g) {
      var chipsHtml = g.chips.map(function (c) {
        return '<span class="chip' + (c.cls ? ' ' + c.cls : '') + '">' +
          esc(c.text) + ' <span class="chip-count">' + c.count + '</span></span>';
      }).join('');
      return '<div>' +
        '<div class="breakdown-group-label">' + esc(g.label) + '</div>' +
        '<div class="breakdown-chips">' + chipsHtml + '</div>' +
        '</div>';
    }).join('');
  }

  function renderReviewsTable(reviews) {
    els.reviewsBody.innerHTML = reviews.map(function (r) {
      return '<tr>' +
        '<td class="cell-file">' + esc(r.source_file) + '</td>' +
        '<td class="cell-review" title="' + escAttr(r.original_review) + '">' + esc(r.original_review) + '</td>' +
        '<td><span class="severity-badge ' + r.severity.toLowerCase() + '">' + esc(r.severity) + '</span></td>' +
        '<td>' + esc(r.error_type) + '</td>' +
        '<td>' + esc(r.component) + '</td>' +
        '<td class="cell-summary" title="' + escAttr(r.summary) + '">' + esc(r.summary) + '</td>' +
        '</tr>';
    }).join('');
  }

  // --- Helpers ---

  function esc(s) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(s));
    return div.innerHTML;
  }

  function escAttr(s) {
    return esc(s).replace(/"/g, '&quot;');
  }

  // --- Messages ---

  function showError(msg) {
    els.error.hidden = false;
    els.result.hidden = true;
    els.errorDesc.textContent = msg;
  }

  function hideMessages() {
    els.result.hidden = true;
    els.error.hidden = true;
  }
})();
