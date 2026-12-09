const SAMPLE_DEMAND = `Demand title: APAC Claims Straight-Through Processing Accelerator

The Claims business unit needs an initiative to automate low-complexity motor claims intake across APAC markets. Budget forecast is USD 450,000. We need a Project Manager, Business Analyst, Solution Architect and 2 Software Engineers. Aligns to Digital Transformation and Operational Excellence. Requested start: 15 March 2026. Benefit: reduce average cycle time by 30% and free adjuster capacity for complex claims. High priority for regional Ops leadership.`;

const SAMPLE_INCOMPLETE = `We should probably do something about the reporting dashboard for underwriters. It feels slow and people complain. Maybe next quarter if we have time.`;

function bandClass(band) {
  if (band === "Fast-Track") return "band-fast";
  if (band === "Standard Review") return "band-standard";
  return "band-enrich";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

class DemandIntakeApp extends HTMLElement {
  static get observedAttributes() {
    return ["api-base"];
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._result = null;
    this._error = null;
    this._loading = false;
  }

  get apiBase() {
    // Empty string = same-origin (served by FastAPI). Missing attr = local default.
    if (this.hasAttribute("api-base")) {
      return this.getAttribute("api-base") ?? "";
    }
    return "http://127.0.0.1:8000";
  }

  connectedCallback() {
    this.render();
    this.bind();
  }

  bind() {
    const root = this.shadowRoot;
    root.getElementById("process-btn").addEventListener("click", () => this.processDemand());
    root.getElementById("sample-btn").addEventListener("click", () => {
      root.getElementById("raw-text").value = SAMPLE_DEMAND;
    });
    root.getElementById("incomplete-btn").addEventListener("click", () => {
      root.getElementById("raw-text").value = SAMPLE_INCOMPLETE;
    });
    root.getElementById("copy-btn")?.addEventListener("click", () => this.copyPayload());
  }

  async processDemand() {
    const root = this.shadowRoot;
    const rawText = root.getElementById("raw-text").value.trim();
    const requesterName = root.getElementById("requester-name").value.trim();
    const requesterEmail = root.getElementById("requester-email").value.trim();

    this._error = null;
    this._result = null;

    if (!rawText) {
      this._error = "Please paste a demand request before processing.";
      this.render();
      this.bind();
      return;
    }

    this._loading = true;
    this.render();
    this.bind();

    try {
      const response = await fetch(`${this.apiBase}/api/v1/intake`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          raw_text: rawText,
          requester_name: requesterName || null,
          requester_email: requesterEmail || null,
        }),
      });

      if (!response.ok) {
        const detail = await response.json().catch(() => null);
        const message =
          detail?.detail?.[0]?.msg ||
          detail?.detail ||
          `Request failed with status ${response.status}`;
        throw new Error(typeof message === "string" ? message : JSON.stringify(message));
      }

      this._result = await response.json();
    } catch (err) {
      this._error =
        err instanceof TypeError
          ? "Backend unreachable. Start the API on port 8000, then try again."
          : err.message || "Unexpected error while processing demand.";
    } finally {
      this._loading = false;
      this.render();
      this.bind();
    }
  }

  async copyPayload() {
    if (!this._result?.clarity_payload) return;
    const text = JSON.stringify(this._result.clarity_payload, null, 2);
    try {
      await navigator.clipboard.writeText(text);
      const btn = this.shadowRoot.getElementById("copy-btn");
      btn.textContent = "Copied";
      setTimeout(() => {
        btn.textContent = "Copy Clarity JSON";
      }, 1500);
    } catch {
      this._error = "Clipboard copy failed — select the JSON manually.";
      this.render();
      this.bind();
    }
  }

  renderResult() {
    if (this._error) {
      return `<div class="banner error" role="alert">${escapeHtml(this._error)}</div>`;
    }
    if (!this._result) {
      return `<div class="banner muted">Results will appear here after processing.</div>`;
    }

    const { extraction, validation, triage, clarity_payload, intake_id } = this._result;
    const missing =
      validation.missing_fields?.length > 0
        ? validation.missing_fields.map((f) => `<li>${escapeHtml(f)}</li>`).join("")
        : "<li>None</li>";
    const warnings =
      validation.warnings?.length > 0
        ? validation.warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("")
        : "<li>None</li>";
    const rationale = (triage.rationale || [])
      .map(
        (r) =>
          `<li><strong>${escapeHtml(r.factor)}</strong> (+${r.points}) — ${escapeHtml(r.detail)}</li>`
      )
      .join("");

    const fields = [
      ["Title", extraction.title],
      ["Business unit", extraction.business_unit],
      ["Strategic objective", extraction.strategic_objective],
      ["Estimated cost (USD)", extraction.estimated_cost_usd],
      ["Resource roles", extraction.resource_roles],
      ["Requested start", extraction.requested_start],
      ["Benefit", extraction.benefit_summary],
    ]
      .map(([label, field]) => {
        const value =
          field?.value == null || field?.value === ""
            ? "—"
            : Array.isArray(field.value)
              ? field.value.join(", ")
              : String(field.value);
        const conf = field?.confidence != null ? Math.round(field.confidence * 100) : 0;
        return `<tr>
          <th>${escapeHtml(label)}</th>
          <td>${escapeHtml(value)}</td>
          <td>${conf}%</td>
        </tr>`;
      })
      .join("");

    return `
      <section class="result-grid">
        <article class="panel">
          <div class="panel-head">
            <h2>Triage</h2>
            <span class="band ${bandClass(triage.band)}">${escapeHtml(triage.band)}</span>
          </div>
          <p class="score"><span>${triage.score}</span> / 100</p>
          <p class="next">${escapeHtml(triage.recommended_next_step)}</p>
          <ul class="rationale">${rationale}</ul>
          <p class="meta">Intake ID: ${escapeHtml(intake_id)}</p>
        </article>

        <article class="panel">
          <div class="panel-head">
            <h2>Validation</h2>
            <span class="status ${validation.status}">${escapeHtml(validation.status)}</span>
          </div>
          <h3>Missing mandatory</h3>
          <ul>${missing}</ul>
          <h3>Warnings</h3>
          <ul>${warnings}</ul>
        </article>

        <article class="panel wide">
          <div class="panel-head">
            <h2>Extraction</h2>
          </div>
          <table>
            <thead>
              <tr><th>Field</th><th>Value</th><th>Confidence</th></tr>
            </thead>
            <tbody>${fields}</tbody>
          </table>
        </article>

        <article class="panel wide">
          <div class="panel-head">
            <h2>Clarity payload</h2>
            <button id="copy-btn" type="button" class="ghost">Copy Clarity JSON</button>
          </div>
          <pre class="json">${escapeHtml(JSON.stringify(clarity_payload, null, 2))}</pre>
        </article>
      </section>
    `;
  }

  render() {
    const priorText = this.shadowRoot?.getElementById("raw-text")?.value ?? SAMPLE_DEMAND;
    const priorName = this.shadowRoot?.getElementById("requester-name")?.value ?? "Aisha Rahman";
    const priorEmail =
      this.shadowRoot?.getElementById("requester-email")?.value ?? "aisha.rahman@example.com";

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          font-family: "Segoe UI", "Helvetica Neue", sans-serif;
          color: #132033;
        }
        .layout {
          display: grid;
          gap: 1rem;
        }
        .composer, .panel {
          background: #fff;
          border: 1px solid #d7dee8;
          border-radius: 14px;
          box-shadow: 0 10px 30px rgba(19, 32, 51, 0.08);
        }
        .composer {
          padding: 1.25rem;
        }
        .row {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 0.75rem;
        }
        label {
          display: grid;
          gap: 0.35rem;
          font-size: 0.85rem;
          font-weight: 600;
          margin-bottom: 0.85rem;
        }
        input, textarea {
          width: 100%;
          border: 1px solid #c9d3e0;
          border-radius: 10px;
          padding: 0.7rem 0.8rem;
          font: inherit;
          color: inherit;
          background: #fbfcfe;
        }
        textarea {
          min-height: 180px;
          resize: vertical;
          line-height: 1.45;
        }
        .actions {
          display: flex;
          flex-wrap: wrap;
          gap: 0.6rem;
          margin-top: 0.25rem;
        }
        button {
          border: 0;
          border-radius: 999px;
          padding: 0.7rem 1.1rem;
          font: inherit;
          font-weight: 600;
          cursor: pointer;
        }
        button.primary {
          background: #0b5fff;
          color: #fff;
        }
        button.primary:disabled {
          opacity: 0.65;
          cursor: wait;
        }
        button.secondary, button.ghost {
          background: #eef3fa;
          color: #132033;
        }
        button.ghost {
          border-radius: 8px;
          padding: 0.4rem 0.75rem;
          font-size: 0.85rem;
        }
        .banner {
          margin-top: 1rem;
          padding: 0.9rem 1rem;
          border-radius: 12px;
          background: #eef3fa;
        }
        .banner.error {
          background: #fdecec;
          color: #b42318;
        }
        .banner.muted {
          color: #5b6b7c;
        }
        .result-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 1rem;
          margin-top: 1rem;
        }
        .panel {
          padding: 1.1rem 1.2rem;
        }
        .panel.wide {
          grid-column: 1 / -1;
        }
        .panel-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 0.75rem;
          margin-bottom: 0.75rem;
        }
        h2, h3 {
          margin: 0;
        }
        h2 { font-size: 1.05rem; }
        h3 {
          margin: 0.75rem 0 0.35rem;
          font-size: 0.85rem;
          color: #5b6b7c;
          text-transform: uppercase;
          letter-spacing: 0.04em;
        }
        .score {
          margin: 0;
          font-size: 2rem;
          font-weight: 700;
        }
        .score span { color: #0b5fff; }
        .next { color: #5b6b7c; }
        .meta {
          margin-top: 1rem;
          font-size: 0.8rem;
          color: #5b6b7c;
          word-break: break-all;
        }
        ul {
          margin: 0;
          padding-left: 1.1rem;
        }
        .band, .status {
          display: inline-flex;
          align-items: center;
          border-radius: 999px;
          padding: 0.25rem 0.7rem;
          font-size: 0.78rem;
          font-weight: 700;
          color: #fff;
        }
        .band-fast, .status.ready { background: #0f7b4c; }
        .band-standard { background: #0b5fff; }
        .band-enrich, .status.incomplete { background: #9a6700; }
        table {
          width: 100%;
          border-collapse: collapse;
          font-size: 0.92rem;
        }
        th, td {
          text-align: left;
          padding: 0.55rem 0.35rem;
          border-bottom: 1px solid #e6ecf3;
          vertical-align: top;
        }
        th { width: 30%; color: #5b6b7c; font-weight: 600; }
        pre.json {
          margin: 0;
          max-height: 360px;
          overflow: auto;
          background: #0f1724;
          color: #e8eef8;
          border-radius: 10px;
          padding: 1rem;
          font-size: 0.82rem;
          line-height: 1.45;
        }
        @media (max-width: 800px) {
          .row, .result-grid { grid-template-columns: 1fr; }
          .panel.wide { grid-column: auto; }
        }
      </style>

      <div class="layout">
        <section class="composer">
          <div class="row">
            <label>
              Requester name
              <input id="requester-name" value="${escapeHtml(priorName)}" />
            </label>
            <label>
              Requester email
              <input id="requester-email" value="${escapeHtml(priorEmail)}" />
            </label>
          </div>
          <label>
            Natural-language demand
            <textarea id="raw-text">${escapeHtml(priorText)}</textarea>
          </label>
          <div class="actions">
            <button id="process-btn" class="primary" type="button" ${this._loading ? "disabled" : ""}>
              ${this._loading ? "Processing…" : "Process demand"}
            </button>
            <button id="sample-btn" class="secondary" type="button">Load complete sample</button>
            <button id="incomplete-btn" class="secondary" type="button">Load incomplete sample</button>
          </div>
        </section>

        ${this.renderResult()}
      </div>
    `;
  }
}

customElements.define("demand-intake-app", DemandIntakeApp);
