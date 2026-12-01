/* ==========================================================
   MyDay – charts.js
   Petit utilitaire autour de Chart.js : couleurs pastel,
   adaptation automatique au mode clair / sombre.
   Usage : MyDayCharts.create('id-du-canvas', { ...spec });
   ========================================================== */
(function () {
  var COLORS = {
    light: {
      ink: '#6b514a', muted: '#947e75', grid: '#eadbd4', card: '#fffdfb',
      c1: '#7f9479', c1f: 'rgba(168,183,160,.30)',   /* vert sauge */
      c2: '#a48fbd', c2f: 'rgba(201,185,216,.30)',   /* lavande   */
      c3: '#d1948f', c3f: 'rgba(235,199,197,.45)',   /* rose      */
      ref: '#947e75'
    },
    dark: {
      ink: '#f3e7e0', muted: '#b9a79e', grid: '#3d3331', card: '#2a2321',
      c1: '#86a481', c1f: 'rgba(134,164,129,.25)',
      c2: '#b8a2d6', c2f: 'rgba(184,162,214,.25)',
      c3: '#e3a8a2', c3f: 'rgba(227,168,162,.30)',
      ref: '#b9a79e'
    }
  };

  var registry = [];

  function palette() {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    return dark ? COLORS.dark : COLORS.light;
  }

  function buildConfig(spec, c) {
    var datasets = spec.series.map(function (s) {
      var key = s.color || 'c1';
      var type = s.type || spec.type || 'line';
      var isBar = type === 'bar';
      return {
        type: type,
        label: s.label,
        data: s.data,
        unit: s.unit || '',
        yAxisID: s.axis || 'y',
        borderColor: c[key],
        backgroundColor: isBar ? c[key] : (s.fill ? c[key + 'f'] : c[key]),
        borderWidth: isBar ? 0 : 2.5,
        borderDash: s.dashed ? [6, 5] : [],
        borderRadius: isBar ? 8 : 0,
        tension: 0.3,
        fill: !!s.fill,
        spanGaps: true,
        pointRadius: s.noPoints ? 0 : 4,
        pointHoverRadius: s.noPoints ? 0 : 6,
        pointBackgroundColor: c.card,
        pointBorderColor: c[key],
        pointBorderWidth: 2
      };
    });

    var scales = {
      x: { grid: { display: false }, border: { color: c.grid }, ticks: { color: c.muted } },
      y: {
        position: 'left',
        beginAtZero: !!spec.beginAtZero,
        grid: { color: c.grid },
        border: { display: false },
        ticks: { color: c.muted, precision: spec.integerY ? 0 : undefined },
        title: { display: !!spec.yTitle, text: spec.yTitle, color: c.muted }
      }
    };
    if (spec.y2) {
      scales.y2 = {
        position: 'right',
        grid: { drawOnChartArea: false },
        border: { display: false },
        ticks: { color: c.muted },
        title: { display: !!spec.y2.title, text: spec.y2.title, color: c.muted }
      };
    }

    return {
      type: spec.type || 'line',
      data: { labels: spec.labels, datasets: datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        scales: scales,
        plugins: {
          legend: {
            display: datasets.length > 1,
            labels: { color: c.ink, usePointStyle: true, boxWidth: 8 }
          },
          tooltip: {
            backgroundColor: c.card, titleColor: c.ink, bodyColor: c.ink,
            borderColor: c.grid, borderWidth: 1, padding: 10,
            callbacks: {
              title: function (items) {
                var i = items[0].dataIndex;
                return spec.titles ? spec.titles[i] : items[0].label;
              },
              label: function (ctx) {
                var u = ctx.dataset.unit ? ' ' + ctx.dataset.unit : '';
                return ' ' + ctx.dataset.label + ' : ' + ctx.formattedValue + u;
              }
            }
          }
        }
      }
    };
  }

  function render(item) {
    if (item.chart) item.chart.destroy();
    item.chart = new Chart(item.canvas, buildConfig(item.spec, palette()));
  }

  window.MyDayCharts = {
    create: function (id, spec) {
      var canvas = document.getElementById(id);
      if (!canvas) return;
      if (!window.Chart) {
        canvas.parentNode.textContent = "Graphique indisponible (Chart.js n'est pas chargé).";
        return;
      }
      Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
      var item = { canvas: canvas, spec: spec, chart: null };
      registry.push(item);
      render(item);
    }
  };

  /* Quand on bascule clair <-> sombre, on redessine les graphiques */
  new MutationObserver(function () {
    registry.forEach(render);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
