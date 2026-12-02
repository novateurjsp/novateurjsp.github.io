(function () {
  'use strict';

  var configElement = document.getElementById('scholar-config');
  if (!configElement) return;
  var config = JSON.parse(configElement.textContent);
  var cacheKey = 'scholar-stats:' + config.scholarId;
  var latestTimestamp = 0;
  var numberFormat = new Intl.NumberFormat('en-US');
  var dateFormat = new Intl.DateTimeFormat('en-US', {
    year: 'numeric', month: 'short', day: '2-digit', timeZone: 'UTC'
  });

  function isCount(value) {
    return Number.isSafeInteger(value) && value >= 0;
  }

  function updatedAt(data) {
    // The original crawler saved naive UTC timestamps with microseconds.
    var value = String(data.updated || '').replace(' ', 'T').replace(/(\.\d{3})\d+/, '$1');
    if (!/(Z|[+-]\d{2}:\d{2})$/.test(value)) value += 'Z';
    return Date.parse(value);
  }

  function render(data) {
    if (!data || data.scholar_id !== config.scholarId || !isCount(data.citedby)) return false;
    // A manually confirmed total need not include other Scholar indices.
    if (data.hindex != null && !isCount(data.hindex)) return false;
    if (data.i10index != null && !isCount(data.i10index)) return false;
    if (!data.cites_per_year || typeof data.cites_per_year !== 'object' || Array.isArray(data.cites_per_year)) return false;
    if (Object.keys(data.cites_per_year).some(function (year) {
      return !/^\d{4}$/.test(year) || !isCount(data.cites_per_year[year]);
    })) return false;
    var timestamp = updatedAt(data);
    if (!Number.isFinite(timestamp) || timestamp > Date.now() + 86400000) return false;
    if (timestamp < latestTimestamp) return true;
    latestTimestamp = timestamp;

    document.querySelectorAll('[data-scholar-metric]').forEach(function (element) {
      var value = data[element.getAttribute('data-scholar-metric')];
      element.textContent = isCount(value) ? numberFormat.format(value) : '\u2014';
    });
    document.querySelectorAll('[data-scholar-date]').forEach(function (element) {
      element.dateTime = new Date(timestamp).toISOString();
      element.textContent = dateFormat.format(timestamp);
    });
    document.querySelectorAll('.scholar-citation').forEach(function (element) {
      element.title = 'Google Scholar citations as of ' + dateFormat.format(timestamp);
    });
    document.querySelectorAll('.show_paper_citations').forEach(function (element) {
      var paper = (data.publications || {})[element.getAttribute('data')];
      element.textContent = paper && isCount(paper.num_citations) ? '| Citations: ' + numberFormat.format(paper.num_citations) : '';
    });

    var chart = document.querySelector('[data-scholar-chart]');
    if (chart) {
      var years = Object.keys(data.cites_per_year || {}).filter(function (year) {
        return /^\d{4}$/.test(year) && isCount(data.cites_per_year[year]);
      }).sort().slice(-6);
      var max = Math.max.apply(null, [1].concat(years.map(function (year) { return data.cites_per_year[year]; })));
      chart.textContent = '';
      years.forEach(function (year) {
        var count = data.cites_per_year[year];
        var item = document.createElement('li');
        item.className = 'citation-history__year';
        var value = document.createElement('span');
        value.className = 'citation-history__value';
        value.textContent = numberFormat.format(count);
        var track = document.createElement('span');
        track.className = 'citation-history__track';
        track.setAttribute('aria-hidden', 'true');
        var bar = document.createElement('span');
        bar.className = 'citation-history__bar';
        bar.style.height = (count / max * 100) + '%';
        track.appendChild(bar);
        var label = document.createElement('span');
        label.className = 'citation-history__label';
        label.textContent = year;
        item.append(value, track, label);
        chart.appendChild(item);
      });
      chart.parentElement.hidden = years.length === 0;
    }
    try { localStorage.setItem(cacheKey, JSON.stringify(data)); } catch (error) { /* Storage may be disabled. */ }
    return true;
  }

  var cached;
  try { cached = JSON.parse(localStorage.getItem(cacheKey)); } catch (error) { /* Use the embedded snapshot. */ }
  render(config.snapshot);
  render(cached);

  var refreshing = false;
  async function refresh() {
    if (refreshing || document.hidden || !window.fetch || !window.AbortController) return;
    refreshing = true;
    // Check both hosts: a successful CDN response can still contain old data.
    await Promise.all(config.sources.map(async function (url) {
      var controller = new AbortController();
      var timeout = setTimeout(function () { controller.abort(); }, 6000);
      try {
        var response = await fetch(url, { signal: controller.signal, cache: 'no-store', credentials: 'omit' });
        if (response.ok) render(await response.json());
      } catch (error) {
        // A failed refresh must not replace the last verified snapshot.
      } finally {
        clearTimeout(timeout);
      }
    }));
    refreshing = false;
  }
  refresh();
  // Pick up a newly published snapshot without requiring a full page reload.
  setInterval(refresh, 5 * 60 * 1000);
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('focus', refresh);
})();
