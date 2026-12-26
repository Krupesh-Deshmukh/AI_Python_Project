/**
 * TalentLens AI — Main Frontend Controller
 */
(function () {
  const state = {
    inputMode: "text", // "text" | "file"
    selectedFile: null,
    samples: [],
    roles: [],
    modelInfo: null,
    lastResult: null,
    history: []
  };

  function renderSkillChips(containerId, items, badgeClass, emptyText = "None detected") {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!items || items.length === 0) {
      el.innerHTML = `<span class="text-xs" style="color:var(--text-muted)">${window.UI.escapeHtml(emptyText)}</span>`;
      return;
    }
    el.innerHTML = items
      .map((skill) => `<span class="skill-badge ${badgeClass}">${window.UI.escapeHtml(skill)}</span>`)
      .join("");
  }

  function setProcessingStep(stepIndex) {
    const steps = document.querySelectorAll(".proc-step");
    steps.forEach((step, idx) => {
      step.classList.remove("active", "done");
      if (idx < stepIndex) step.classList.add("done");
      else if (idx === stepIndex) step.classList.add("active");
    });
  }

  async function loadBackendMetadata() {
    const badgeText = document.getElementById("backend-status-text");
    try {
      const [health, roles, samples, modelInfo, stats] = await Promise.all([
        window.API.getHealth(),
        window.API.getRoles(),
        window.API.getSamples(),
        window.API.getModelInfo(),
        window.API.getStats()
      ]);

      state.roles = roles;
      state.samples = samples;
      state.modelInfo = modelInfo;

      if (badgeText) {
        badgeText.textContent = health.model_loaded
          ? `Live Python AI • ${health.roles_indexed} Roles Indexed`
          : "Backend Connected (Model Loading)";
      }

      populateRoleDropdown(roles);
      populateSampleButtons(samples);
      updateDashboardStats(stats, health);
      renderModelInsights(modelInfo);
      window.Report.hydrateModelMetrics(modelInfo);
    } catch (err) {
      if (badgeText) badgeText.textContent = "Backend Offline — Start FastAPI";
      window.UI.showToast(err.message, "error");
    }
  }

  function populateRoleDropdown(roles) {
    const select = document.getElementById("target-role-select");
    if (!select) return;
    select.innerHTML = `<option value="">Auto-detect best career track (Recommended)</option>` +
      roles.map((r) => `<option value="${window.UI.escapeHtml(r.role)}">${window.UI.escapeHtml(r.role)}</option>`).join("");
  }

  function populateSampleButtons(samples) {
    const wrap = document.getElementById("sample-chips");
    if (!wrap) return;
    wrap.innerHTML = samples
      .map(
        (s) => `
        <button type="button" class="btn-chip" data-sample-id="${window.UI.escapeHtml(s.id)}">
          <span>✦</span> ${window.UI.escapeHtml(s.label)}
        </button>`
      )
      .join("");

    wrap.querySelectorAll("[data-sample-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sample = state.samples.find((item) => item.id === btn.dataset.sampleId);
        if (!sample) return;
        setInputMode("text");
        document.getElementById("resume-text").value = sample.resume_text;
        document.getElementById("jd-text").value = sample.job_description || "";
        document.getElementById("candidate-label").value = sample.candidate_name || "";
        document.getElementById("target-role-select").value = sample.target_role || "";
        wrap.querySelectorAll(".btn-chip").forEach((c) => c.classList.remove("active"));
        btn.classList.add("active");
        window.UI.showToast(`Loaded sample: ${sample.label}`, "info");
      });
    });
  }

  function updateDashboardStats(stats, health) {
    const set = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    };
    set("stat-total-analyses", String(stats.total_analyses ?? 0));
    set("stat-roles-indexed", String(stats.roles_indexed ?? health?.roles_indexed ?? 10));
    set("stat-skills-indexed", String(stats.skills_indexed ?? health?.skills_indexed ?? 0));
    set(
      "stat-model-acc",
      stats.model_accuracy != null ? `${(stats.model_accuracy * 100).toFixed(1)}%` : "—"
    );
    set(
      "stat-avg-ats",
      stats.total_analyses > 0 ? `${stats.avg_ats_score}/100` : "—"
    );
  }

  function renderModelInsights(info) {
    if (!info || !info.total_samples) return;
    const set = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    };
    set("mi-accuracy", `${(info.holdout_accuracy * 100).toFixed(1)}%`);
    set("mi-f1", `${(info.holdout_f1_weighted * 100).toFixed(1)}%`);
    set("mi-top3", `${(info.holdout_top3_accuracy * 100).toFixed(1)}%`);
    set("mi-cv", `${(info.cv_f1_mean * 100).toFixed(1)}% ± ${(info.cv_f1_std * 100).toFixed(1)}%`);
    set("mi-model-name", info.model_name || "TF-IDF + Logistic Regression");
    set("mi-vocab", `${info.vocabulary_size} features • ${info.total_samples} labeled profiles`);
    set("mi-note", info.evaluation_note || "");

    const perClassBody = document.getElementById("mi-per-class-body");
    if (perClassBody && Array.isArray(info.per_class_metrics)) {
      perClassBody.innerHTML = info.per_class_metrics
        .map(
          (row) => `
          <tr>
            <td style="font-weight:500;color:var(--text-primary)">${window.UI.escapeHtml(row.role)}</td>
            <td class="font-mono">${(row.precision * 100).toFixed(1)}%</td>
            <td class="font-mono">${(row.recall * 100).toFixed(1)}%</td>
            <td class="font-mono" style="color:var(--accent-emerald)">${(row.f1_score * 100).toFixed(1)}%</td>
            <td class="font-mono">${row.support}</td>
          </tr>`
        )
        .join("");
    }

    // Confusion Matrix Heatmap
    const cmContainer = document.getElementById("mi-confusion-matrix");
    if (cmContainer && Array.isArray(info.confusion_matrix) && Array.isArray(info.labels)) {
      const shortLabels = info.labels.map((l) =>
        l.replace("Machine Learning Engineer", "ML Eng")
         .replace("Software Engineer", "SWE")
         .replace("Backend Developer", "Backend")
         .replace("Frontend Developer", "Frontend")
         .replace("Full-Stack Developer", "FullStack")
         .replace("Data Analyst", "Analyst")
         .replace("Data Scientist", "DataSci")
         .replace("DevOps Engineer", "DevOps")
         .replace("QA & Test Engineer", "QA")
         .replace("UI/UX Designer", "UI/UX")
      );
      const maxVal = Math.max(1, ...info.confusion_matrix.flat());

      let html = `<table class="text-xs border-separate border-spacing-1"><thead><tr><th class="p-1 text-left" style="color:var(--text-muted)">Actual \\ Pred</th>`;
      shortLabels.forEach((lbl) => {
        html += `<th class="p-1 font-mono text-center" style="color:var(--text-muted);font-weight:500">${window.UI.escapeHtml(lbl)}</th>`;
      });
      html += `</tr></thead><tbody>`;

      info.confusion_matrix.forEach((row, rIdx) => {
        html += `<tr><td class="pr-2 font-mono whitespace-nowrap" style="color:var(--text-secondary)">${window.UI.escapeHtml(shortLabels[rIdx])}</td>`;
        row.forEach((val, cIdx) => {
          const intensity = val / maxVal;
          const isDiag = rIdx === cIdx;
          const bg = val === 0
            ? "rgba(148,163,184,0.06)"
            : isDiag
              ? `rgba(16,185,129,${0.25 + intensity * 0.65})`
              : `rgba(244,63,94,${0.22 + intensity * 0.6})`;
          const color = val === 0 ? "var(--text-muted)" : "#ffffff";
          html += `<td class="cm-cell" style="background:${bg};color:${color}">${val}</td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table>`;
      cmContainer.innerHTML = html;
    }

    window.Charts.renderModelMetricsChart(info.per_class_metrics);
  }

  function setInputMode(mode) {
    state.inputMode = mode;
    document.querySelectorAll("[data-input-mode]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.inputMode === mode);
    });
    document.getElementById("panel-text-input").classList.toggle("hidden", mode !== "text");
    document.getElementById("panel-file-input").classList.toggle("hidden", mode !== "file");
  }

  function bindFileDropzone() {
    const dropzone = document.getElementById("file-dropzone");
    const fileInput = document.getElementById("resume-file");
    const fileNameEl = document.getElementById("selected-file-name");
    if (!dropzone || !fileInput) return;

    const handleFile = (file) => {
      if (!file) return;
      const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
      if (![".pdf", ".docx", ".txt"].includes(ext)) {
        window.UI.showToast("Please upload a .pdf, .docx, or .txt resume file.", "error");
        return;
      }
      if (file.size > 5 * 1024 * 1024) {
        window.UI.showToast("File exceeds 5 MB limit.", "error");
        return;
      }
      state.selectedFile = file;
      fileNameEl.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
      fileNameEl.classList.remove("hidden");
    };

    dropzone.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));
    ["dragenter", "dragover"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
      });
    });
    dropzone.addEventListener("drop", (e) => handleFile(e.dataTransfer.files[0]));
  }

  function renderResults(res) {
    state.lastResult = res;
    document.getElementById("results-empty").classList.add("hidden");
    const panel = document.getElementById("results-dashboard");
    panel.classList.remove("hidden");

    document.getElementById("res-candidate").textContent = res.candidate_label;
    document.getElementById("res-meta").textContent =
      `Predicted: ${res.predicted_role} (${res.prediction_confidence.toFixed(1)}% conf.) • Benchmark: ${res.effective_target_role} • ${res.processing_ms} ms`;
    document.getElementById("res-grade-badge").textContent = res.ats_grade;
    document.getElementById("res-explanation").textContent = res.ai_explanation;

    // Animated radial gauges
    window.UI.animateGauge("gauge-ats-circle", "gauge-ats-val", res.ats_score, "");
    window.UI.animateGauge("gauge-role-circle", "gauge-role-val", res.role_match_score, "%");
    window.UI.animateGauge("gauge-skill-circle", "gauge-skill-val", res.skill_coverage_score, "%");
    if (res.jd_similarity_score !== null && res.jd_similarity_score !== undefined) {
      window.UI.animateGauge("gauge-jd-circle", "gauge-jd-val", res.jd_similarity_score, "%");
      document.getElementById("gauge-jd-caption").textContent = "TF-IDF Cosine Match";
    } else {
      window.UI.animateGauge("gauge-jd-circle", "gauge-jd-val", 0, "");
      document.getElementById("gauge-jd-val").textContent = "N/A";
      document.getElementById("gauge-jd-caption").textContent = "Add a JD to score";
    }

    // Charts
    window.Charts.renderRoleMatchChart(res.role_matches);
    window.Charts.renderSkillDoughnut(res);
    window.Charts.renderScoreBreakdownChart(res.score_breakdown);

    // Skill badges
    renderSkillChips("res-matched-core", res.matched_core_skills, "skill-match", "No core skills matched yet");
    renderSkillChips("res-missing-core", res.missing_core_skills, "skill-miss", "All core skills covered!");
    renderSkillChips("res-matched-pref", res.matched_preferred_skills, "skill-neutral", "None matched");
    renderSkillChips("res-missing-pref", res.missing_preferred_skills, "skill-warn", "None missing");

    // JD Panel
    const jdWrap = document.getElementById("res-jd-panel");
    if (res.jd_similarity_score !== null && res.jd_similarity_score !== undefined) {
      jdWrap.classList.remove("hidden");
      renderSkillChips("res-jd-matched", res.jd_matched_skills, "skill-match", "No exact JD skills matched");
      renderSkillChips("res-jd-missing", res.jd_missing_skills, "skill-miss", "Zero JD skill gaps!");
      renderSkillChips("res-jd-keywords", res.jd_top_keywords_missing, "skill-warn", "Strong keyword alignment");
    } else {
      jdWrap.classList.add("hidden");
    }

    // Score Breakdown Bars
    document.getElementById("res-breakdown-bars").innerHTML = res.score_breakdown
      .map(
        (b) => `
        <div class="space-y-1.5">
          <div class="flex justify-between text-xs">
            <span style="font-weight:600;color:var(--text-primary)">${window.UI.escapeHtml(b.label)} <span style="color:var(--text-muted);font-weight:400">(${b.weight_percent}% weight)</span></span>
            <span class="font-mono" style="color:var(--accent-cyan)">${b.score.toFixed(1)}/100 → +${b.weighted_contribution.toFixed(1)} pts</span>
          </div>
          <div class="progress-track"><div class="progress-bar" style="width:${Math.max(2, b.score)}%"></div></div>
          <p class="text-xs" style="color:var(--text-muted)">${window.UI.escapeHtml(b.detail)}</p>
        </div>`
      )
      .join("");

    // Section Audit Checklist
    const secItems = [
      { label: "Email Address", ok: res.section_audit.contact_email },
      { label: "Phone Number", ok: res.section_audit.contact_phone },
      { label: "GitHub / LinkedIn", ok: res.section_audit.linkedin_or_github },
      { label: "Summary / Objective", ok: res.section_audit.summary },
      { label: "Technical Skills", ok: res.section_audit.skills },
      { label: "Experience", ok: res.section_audit.experience },
      { label: "Projects", ok: res.section_audit.projects },
      { label: "Education", ok: res.section_audit.education },
      { label: "Certifications", ok: res.section_audit.certifications }
    ];
    document.getElementById("res-section-audit").innerHTML = secItems
      .map(
        (s) => `
        <div class="flex items-center justify-between px-3 py-2 rounded-lg text-xs" style="background:var(--bg-input);border:1px solid var(--border-subtle)">
          <span style="color:var(--text-secondary)">${s.label}</span>
          <span style="font-weight:700;color:${s.ok ? "var(--accent-emerald)" : "var(--accent-rose)"}">${s.ok ? "✓ Found" : "✕ Missing"}</span>
        </div>`
      )
      .join("");

    // Writing Signals
    document.getElementById("res-word-count").textContent = String(res.signals.word_count);
    document.getElementById("res-bullets").textContent = String(res.signals.bullet_count);
    document.getElementById("res-metrics-count").textContent = String(res.signals.quantified_metrics_count);
    document.getElementById("res-readability-band").textContent = res.signals.readability_band;
    renderSkillChips("res-action-verbs", res.signals.action_verbs_found, "skill-neutral", "Add stronger action verbs");
    renderSkillChips("res-weak-phrases", res.signals.weak_phrases_found, "skill-warn", "No weak phrases detected!");

    // Prioritized Recommendations
    document.getElementById("res-recommendations").innerHTML = res.recommendations
      .map((rec) => {
        const badgeStyle =
          rec.priority === "high"
            ? "skill-miss"
            : rec.priority === "medium"
              ? "skill-warn"
              : "skill-neutral";
        return `
          <div class="p-4 rounded-xl" style="background:var(--bg-input);border:1px solid var(--border-subtle)">
            <div class="flex flex-wrap items-center gap-2 mb-1.5">
              <span class="skill-badge ${badgeStyle} uppercase text-[10px]">${window.UI.escapeHtml(rec.priority)} priority</span>
              <span class="text-xs font-mono" style="color:var(--text-muted)">${window.UI.escapeHtml(rec.category)}</span>
            </div>
            <h4 class="font-semibold text-sm mb-1" style="color:var(--text-primary)">${window.UI.escapeHtml(rec.title)}</h4>
            <p class="text-xs mb-1.5" style="color:var(--text-secondary)">${window.UI.escapeHtml(rec.detail)}</p>
            <p class="text-xs" style="color:var(--accent-cyan)"><strong>Action:</strong> ${window.UI.escapeHtml(rec.action)}</p>
          </div>`;
      })
      .join("");

    panel.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  async function handleAnalyzeSubmit(e) {
    e.preventDefault();
    const btn = document.getElementById("btn-analyze");
    const procCard = document.getElementById("processing-indicator");
    const jdText = document.getElementById("jd-text").value.trim();
    const targetRole = document.getElementById("target-role-select").value || "";
    const candidateLabel = document.getElementById("candidate-label").value.trim();

    if (state.inputMode === "text") {
      const resumeText = document.getElementById("resume-text").value.trim();
      if (resumeText.length < 40) {
        window.UI.showToast("Please paste at least 40 characters of resume text (or pick a sample).", "error");
        return;
      }
    } else if (!state.selectedFile) {
      window.UI.showToast("Please choose a PDF, DOCX, or TXT file to analyze.", "error");
      return;
    }

    btn.disabled = true;
    procCard.classList.remove("hidden");
    setProcessingStep(0);

    const stepTimers = [
      setTimeout(() => setProcessingStep(1), 160),
      setTimeout(() => setProcessingStep(2), 340),
      setTimeout(() => setProcessingStep(3), 520)
    ];

    try {
      let result;
      if (state.inputMode === "text") {
        result = await window.API.analyzeText({
          resume_text: document.getElementById("resume-text").value.trim(),
          job_description: jdText,
          target_role: targetRole || null,
          candidate_label: candidateLabel || null
        });
      } else {
        const fd = new FormData();
        fd.append("file", state.selectedFile);
        fd.append("job_description", jdText);
        fd.append("target_role", targetRole);
        fd.append("candidate_label", candidateLabel);
        result = await window.API.analyzeFile(fd);
      }

      setProcessingStep(4);
      renderResults(result);
      window.UI.showToast(`Analysis complete in ${result.processing_ms} ms!`, "success");
      loadStatsAndHistoryQuietly();
    } catch (err) {
      window.UI.showToast(err.message, "error");
    } finally {
      stepTimers.forEach(clearTimeout);
      btn.disabled = false;
      setTimeout(() => procCard.classList.add("hidden"), 450);
    }
  }

  async function loadStatsAndHistoryQuietly() {
    try {
      const [stats, history] = await Promise.all([window.API.getStats(), window.API.getHistory(30)]);
      state.history = history;
      updateDashboardStats(stats);
      renderHistoryTable(history);
    } catch (_) {
      // Ignore silent refresh failures
    }
  }

  function renderHistoryTable(rows) {
    const body = document.getElementById("history-table-body");
    const empty = document.getElementById("history-empty");
    if (!body || !empty) return;

    if (!rows || rows.length === 0) {
      body.innerHTML = "";
      empty.classList.remove("hidden");
      return;
    }

    empty.classList.add("hidden");
    body.innerHTML = rows
      .map(
        (r) => `
        <tr>
          <td>
            <div style="font-weight:600;color:var(--text-primary)">${window.UI.escapeHtml(r.candidate_label)}</div>
            <div class="text-xs font-mono" style="color:var(--text-muted)">${window.UI.escapeHtml(r.source_type.toUpperCase())}${r.filename ? " • " + window.UI.escapeHtml(r.filename) : ""}</div>
          </td>
          <td>${window.UI.escapeHtml(r.predicted_role)}</td>
          <td class="font-mono font-semibold" style="color:${r.ats_score >= 75 ? "var(--accent-emerald)" : r.ats_score >= 55 ? "var(--accent-cyan)" : "var(--accent-amber)"}">${r.ats_score.toFixed(1)}</td>
          <td class="font-mono">${r.skill_coverage.toFixed(1)}%</td>
          <td class="text-xs font-mono" style="color:var(--text-muted)">${window.UI.escapeHtml(r.created_at.replace("T", " ").slice(0, 16))}</td>
          <td>
            <div class="flex gap-2">
              <button type="button" class="btn-chip" data-open-history="${r.id}">View</button>
              <button type="button" class="btn-chip" style="color:var(--accent-rose)" data-delete-history="${r.id}">Delete</button>
            </div>
          </td>
        </tr>`
      )
      .join("");

    body.querySelectorAll("[data-open-history]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          const detail = await window.API.getHistoryDetail(btn.dataset.openHistory);
          window.UI.switchView("demo");
          setTimeout(() => renderResults(detail.result), 120);
        } catch (err) {
          window.UI.showToast(err.message, "error");
        }
      });
    });

    body.querySelectorAll("[data-delete-history]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = btn.dataset.deleteHistory;
        try {
          await window.API.deleteHistory(id);
          window.UI.showToast("Analysis record deleted.", "info");
          loadStatsAndHistoryQuietly();
        } catch (err) {
          window.UI.showToast(err.message, "error");
        }
      });
    });
  }

  function init() {
    window.Report.hydrateProjectMetadata();
    window.Report.initPrintButton();
    window.UI.initTheme(() => window.Charts.refreshTheme(state.lastResult, state.modelInfo));
    window.UI.initRevealObserver();

    // Navigation bindings
    document.querySelectorAll("[data-view-target]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        const target = el.dataset.viewTarget;
        window.UI.switchView(target);
        if (target === "history") loadStatsAndHistoryQuietly();
      });
    });

    const mobileMenuBtn = document.getElementById("mobile-menu-toggle");
    if (mobileMenuBtn) {
      mobileMenuBtn.addEventListener("click", () => {
        document.getElementById("mobile-drawer").classList.toggle("open");
      });
    }

    document.querySelectorAll("[data-input-mode]").forEach((btn) => {
      btn.addEventListener("click", () => setInputMode(btn.dataset.inputMode));
    });

    const form = document.getElementById("analyze-form");
    if (form) form.addEventListener("submit", handleAnalyzeSubmit);

    const refreshHistBtn = document.getElementById("btn-refresh-history");
    if (refreshHistBtn) refreshHistBtn.addEventListener("click", loadStatsAndHistoryQuietly);

    bindFileDropzone();
    loadBackendMetadata();
    loadStatsAndHistoryQuietly();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
