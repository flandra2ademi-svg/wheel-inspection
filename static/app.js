const fileInput = document.getElementById("file-input");
const analyzeBtn = document.getElementById("analyze-btn");
const statusEl = document.getElementById("status");
const reviewSection = document.getElementById("review-section");
const form = document.getElementById("review-form");
const preview = document.getElementById("preview");
const rawText = document.getElementById("raw-text");
const saveStatus = document.getElementById("save-status");
const saveBtn = document.getElementById("save-btn");

const NUMBER_FIELDS = ["width", "aspect_ratio", "rim_diameter", "load_index"];
const FIELDS = [...NUMBER_FIELDS, "speed_rating"];

let analysis = null; // rezultati i fundit nga /api/analyze

function setStatus(el, text, isError = false) {
  el.textContent = text;
  el.classList.toggle("error", isError);
}

function errorMessage(data) {
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail
      .map((d) => `${d.loc[d.loc.length - 1]}: ${d.msg}`)
      .join("; ");
  }
  return "Ndodhi një gabim";
}

function pickFields(obj) {
  const result = {};
  for (const f of FIELDS) result[f] = obj[f] ?? null;
  return result;
}

function readFormFields() {
  const result = {};
  for (const f of FIELDS) {
    const value = form.elements[f].value.trim();
    if (value === "") result[f] = null;
    else if (NUMBER_FIELDS.includes(f)) result[f] = Number(value);
    else result[f] = value.toUpperCase();
  }
  return result;
}

function showReview(data) {
  preview.src = `/uploads/${data.image_filename}`;
  for (const f of FIELDS) form.elements[f].value = data.fields[f] ?? "";
  rawText.textContent = data.fields.raw_text || "(OCR nuk lexoi tekst)";
  setStatus(saveStatus, "");
  saveBtn.disabled = false;
  reviewSection.hidden = false;
}

fileInput.addEventListener("change", () => {
  analyzeBtn.disabled = !fileInput.files.length;
});

analyzeBtn.addEventListener("click", async () => {
  const file = fileInput.files[0];
  if (!file) return;

  setStatus(statusEl, "Duke analizuar... (hera e parë mund të zgjasë 10-20 sekonda)");
  analyzeBtn.disabled = true;
  reviewSection.hidden = true;

  const body = new FormData();
  body.append("file", file);

  try {
    const res = await fetch("/api/analyze", { method: "POST", body });
    const data = await res.json();
    if (!res.ok) throw new Error(errorMessage(data));
    analysis = data;
    showReview(data);
    setStatus(statusEl, "Analiza përfundoi. Kontrollo rezultatet më poshtë.");
  } catch (err) {
    setStatus(statusEl, err.message, true);
  } finally {
    analyzeBtn.disabled = false;
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!analysis) return;

  const payload = {
    ...readFormFields(),
    image_filename: analysis.image_filename,
    ocr_raw_text: analysis.fields.raw_text,
    original: pickFields(analysis.fields),
  };

  saveBtn.disabled = true;
  try {
    const res = await fetch("/api/inspections", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const saved = await res.json();
    if (!res.ok) throw new Error(errorMessage(saved));

    saveStatus.classList.remove("error");
    saveStatus.textContent =
      `U ruajt inspektimi #${saved.id} (${saved.corrected_fields} fusha të korrigjuara). `;
    const link = document.createElement("a");
    link.href = "history.html";
    link.textContent = "Shiko historinë";
    saveStatus.append(link);
  } catch (err) {
    setStatus(saveStatus, err.message, true);
    saveBtn.disabled = false;
  }
});