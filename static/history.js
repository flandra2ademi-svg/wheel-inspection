const rowsEl = document.getElementById("rows");
const table = document.getElementById("history-table");
const emptyEl = document.getElementById("empty");
const summaryEl = document.getElementById("summary");

function cell(text) {
  const td = document.createElement("td");
  td.textContent = text;
  return td;
}

function formatSize(r) {
  const w = r.width ?? "?";
  const a = r.aspect_ratio ?? "?";
  const rim = r.rim_diameter ?? "?";
  return `${w}/${a} R${rim}`;
}

function formatLoadSpeed(r) {
  if (r.load_index == null && !r.speed_rating) return "–";
  return `${r.load_index ?? "?"}${r.speed_rating ?? ""}`;
}

function renderRow(r) {
  const tr = document.createElement("tr");
  tr.append(cell(r.id));

  const photoTd = document.createElement("td");
  if (r.image_filename) {
    const img = document.createElement("img");
    img.src = `/uploads/${encodeURIComponent(r.image_filename)}`;
    img.alt = `Inspektimi ${r.id}`;
    photoTd.append(img);
  }
  tr.append(photoTd);

  tr.append(cell(new Date(r.created_at).toLocaleString()));
  tr.append(cell(formatSize(r)));
  tr.append(cell(formatLoadSpeed(r)));
  tr.append(cell(r.corrected_fields));
  return tr;
}

async function loadHistory() {
  try {
    const res = await fetch("/api/inspections");
    if (!res.ok) throw new Error("Gabim gjatë leximit të historisë");
    const items = await res.json();

    if (items.length === 0) {
      emptyEl.hidden = false;
      return;
    }

    items.forEach((r) => rowsEl.append(renderRow(r)));
    table.hidden = false;

    const totalCorrections = items.reduce((sum, r) => sum + r.corrected_fields, 0);
    const average = (totalCorrections / items.length).toFixed(1);
    summaryEl.textContent =
      `${items.length} inspektime. Mesatarisht ${average} nga 5 fusha janë korrigjuar nga njeriu.`;
  } catch (err) {
    summaryEl.textContent = err.message;
    summaryEl.className = "status error";
  }
}

loadHistory();