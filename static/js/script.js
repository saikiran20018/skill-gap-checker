const SAMPLE_RESUME = `React
JavaScript
TypeScript
Redux
HTML
CSS`;

const SAMPLE_JD = `React
TypeScript
Redux
AWS
Docker`;

const resumeEl = document.getElementById("resume");
const jdEl = document.getElementById("jd");
const analyzeBtn = document.getElementById("analyzeBtn");
const sampleBtn = document.getElementById("sampleBtn");
const errorBox = document.getElementById("errorBox");
const results = document.getElementById("results");

const gaugeFill = document.getElementById("gaugeFill");
const gaugeText = document.getElementById("gaugeText");
const summaryHeadline = document.getElementById("summaryHeadline");
const matchedChips = document.getElementById("matchedChips");
const missingChips = document.getElementById("missingChips");

const RADIUS = 74;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;
gaugeFill.style.strokeDasharray = `${CIRCUMFERENCE}`;
gaugeFill.style.strokeDashoffset = `${CIRCUMFERENCE}`;

sampleBtn.addEventListener("click", () => {
  resumeEl.value = SAMPLE_RESUME;
  jdEl.value = SAMPLE_JD;
  hideError();
  results.classList.add("hidden");
});

analyzeBtn.addEventListener("click", analyze);

async function analyze() {
  const resume_text = resumeEl.value.trim();
  const jd_text = jdEl.value.trim();

  if (!resume_text || !jd_text) {
    showError("Paste both the resume and the job description first.");
    return;
  }

  hideError();
  setLoading(true);
  results.classList.add("hidden");

  try {
    const response = await fetch("/api/analyze/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume_text, jd_text }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Analysis failed.");
    }

    renderResults(data);
  } catch (err) {
    showError(err.message || "Something went wrong. Please try again.");
  } finally {
    setLoading(false);
  }
}

function renderResults(data) {
  const { matched_skills, missing_skills, jd_skills, match_percentage } = data;

  // Gauge
  const offset = CIRCUMFERENCE - (Math.min(match_percentage, 100) / 100) * CIRCUMFERENCE;
  const color = match_percentage >= 70 ? "#4CAF7D" : match_percentage >= 40 ? "#E2A83A" : "#E2743A";
  gaugeFill.style.stroke = color;
  gaugeFill.style.strokeDashoffset = `${offset}`;
  gaugeText.textContent = `${Math.round(match_percentage)}%`;

  summaryHeadline.textContent = `${matched_skills.length} of ${jd_skills.length} required skills covered`;

  matchedChips.innerHTML = matched_skills.length
    ? matched_skills.map((s) => chipHtml(s, "matched")).join("")
    : `<span class="empty-note">No overlap found.</span>`;

  missingChips.innerHTML = missing_skills.length
    ? missing_skills.map((s) => chipHtml(s, "missing")).join("")
    : `<span class="empty-note">Nothing missing — full coverage.</span>`;

  results.classList.remove("hidden");
}

function chipHtml(label, kind) {
  const safeLabel = label
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
  return `<span class="chip chip-${kind}"><span class="dot"></span>${safeLabel}</span>`;
}

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  analyzeBtn.textContent = isLoading ? "Analyzing…" : "Run analysis";
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}
