/**
 * Interactive Chart.js visualizations with automatic Dark/Light theme synchronization.
 */
(function () {
  const instances = {};

  function getPalette() {
    const isLight = document.documentElement.getAttribute("data-theme") === "light";
    return {
      text: isLight ? "#334155" : "#cbd5e1",
      muted: isLight ? "#64748b" : "#94a3b8",
      grid: isLight ? "rgba(15, 23, 42, 0.08)" : "rgba(148, 163, 184, 0.12)",
      indigo: isLight ? "#4f46e5" : "#6366f1",
      cyan: isLight ? "#0891b2" : "#22d3ee",
      violet: isLight ? "#7c3aed" : "#8b5cf6",
      emerald: isLight ? "#059669" : "#10b981",
      rose: isLight ? "#e11d48" : "#f43f5e",
      amber: isLight ? "#d97706" : "#f59e0b"
    };
  }

  function destroy(id) {
    if (instances[id]) {
      instances[id].destroy();
      delete instances[id];
    }
  }

  function renderRoleMatchChart(roleMatches) {
    const canvas = document.getElementById("chart-role-matches");
    if (!canvas || typeof Chart === "undefined") return;
    destroy("roles");

    const top = roleMatches.slice(0, 6);
    const p = getPalette();

    instances.roles = new Chart(canvas, {
      type: "bar",
      data: {
        labels: top.map((r) => r.role),
        datasets: [
          {
            label: "Combined Match %",
            data: top.map((r) => r.combined_match),
            backgroundColor: top.map((_, i) =>
              i === 0 ? p.cyan : i === 1 ? p.indigo : "rgba(99, 102, 241, 0.55)"
            ),
            borderRadius: 8,
            barThickness: 18
          },
          {
            label: "Classifier Prob %",
            data: top.map((r) => r.classifier_probability),
            backgroundColor: "rgba(139, 92, 246, 0.45)",
            borderRadius: 8,
            barThickness: 12
          }
        ]
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: p.text, boxWidth: 12, font: { size: 11 } } },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.dataset.label}: ${ctx.raw}%`
            }
          }
        },
        scales: {
          x: {
            min: 0,
            max: 100,
            ticks: { color: p.muted, callback: (v) => `${v}%` },
            grid: { color: p.grid }
          },
          y: {
            ticks: { color: p.text, font: { size: 11, weight: "500" } },
            grid: { display: false }
          }
        }
      }
    });
  }

  function renderSkillDoughnut(result) {
    const canvas = document.getElementById("chart-skill-coverage");
    if (!canvas || typeof Chart === "undefined") return;
    destroy("skills");

    const p = getPalette();
    const matchedCore = result.matched_core_skills.length;
    const missingCore = result.missing_core_skills.length;
    const matchedPref = result.matched_preferred_skills.length;
    const missingPref = result.missing_preferred_skills.length;

    instances.skills = new Chart(canvas, {
      type: "doughnut",
      data: {
        labels: ["Matched Core", "Missing Core", "Matched Preferred", "Missing Preferred"],
        datasets: [
          {
            data: [matchedCore, missingCore, matchedPref, missingPref],
            backgroundColor: [p.emerald, p.rose, p.cyan, p.amber],
            borderWidth: 0,
            hoverOffset: 8
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "66%",
        plugins: {
          legend: {
            position: "bottom",
            labels: { color: p.text, padding: 12, boxWidth: 11, font: { size: 11 } }
          }
        }
      }
    });
  }

  function renderScoreBreakdownChart(breakdown) {
    const canvas = document.getElementById("chart-score-breakdown");
    if (!canvas || typeof Chart === "undefined") return;
    destroy("breakdown");

    const p = getPalette();
    instances.breakdown = new Chart(canvas, {
      type: "radar",
      data: {
        labels: breakdown.map((b) => b.label.replace(" (TF-IDF)", "")),
        datasets: [
          {
            label: "Score (0–100)",
            data: breakdown.map((b) => b.score),
            backgroundColor: "rgba(99, 102, 241, 0.24)",
            borderColor: p.cyan,
            pointBackgroundColor: p.indigo,
            pointBorderColor: "#fff",
            borderWidth: 2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            min: 0,
            max: 100,
            angleLines: { color: p.grid },
            grid: { color: p.grid },
            pointLabels: { color: p.text, font: { size: 10.5 } },
            ticks: { display: false }
          }
        },
        plugins: {
          legend: { display: false }
        }
      }
    });
  }

  function renderModelMetricsChart(perClass) {
    const canvas = document.getElementById("chart-model-f1");
    if (!canvas || typeof Chart === "undefined" || !perClass?.length) return;
    destroy("modelF1");

    const p = getPalette();
    instances.modelF1 = new Chart(canvas, {
      type: "bar",
      data: {
        labels: perClass.map((item) => item.role),
        datasets: [
          {
            label: "Precision",
            data: perClass.map((item) => +(item.precision * 100).toFixed(1)),
            backgroundColor: p.indigo,
            borderRadius: 6
          },
          {
            label: "Recall",
            data: perClass.map((item) => +(item.recall * 100).toFixed(1)),
            backgroundColor: p.cyan,
            borderRadius: 6
          },
          {
            label: "F1-Score",
            data: perClass.map((item) => +(item.f1_score * 100).toFixed(1)),
            backgroundColor: p.emerald,
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: p.text, boxWidth: 12 } }
        },
        scales: {
          y: {
            min: 0,
            max: 105,
            ticks: { color: p.muted, callback: (v) => `${v}%` },
            grid: { color: p.grid }
          },
          x: {
            ticks: { color: p.text, font: { size: 10 }, maxRotation: 30, minRotation: 18 },
            grid: { display: false }
          }
        }
      }
    });
  }

  window.Charts = {
    renderRoleMatchChart,
    renderSkillDoughnut,
    renderScoreBreakdownChart,
    renderModelMetricsChart,
    refreshTheme(lastResult, lastModelInfo) {
      if (lastResult) {
        renderRoleMatchChart(lastResult.role_matches);
        renderSkillDoughnut(lastResult);
        renderScoreBreakdownChart(lastResult.score_breakdown);
      }
      if (lastModelInfo?.per_class_metrics) {
        renderModelMetricsChart(lastModelInfo.per_class_metrics);
      }
    }
  };
})();
