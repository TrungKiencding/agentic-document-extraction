const api = "/api/v1";
let documentId = null;
let pollTimer = null;

const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const processBtn = document.getElementById("processBtn");
const statusEl = document.getElementById("status");
const markdownEl = document.getElementById("markdown");
const jsonEl = document.getElementById("json");
const docIdLabel = document.getElementById("docIdLabel");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");

uploadBtn.onclick = async () => {
  if (!fileInput.files.length) return alert("Vui long chon file.");
  const form = new FormData();
  form.append("file", fileInput.files[0]);
  statusEl.textContent = "dang upload...";
  const res = await fetch(`${api}/upload`, { method: "POST", body: form });
  const data = await res.json();
  if (!res.ok) {
    statusEl.textContent = data.detail || "Upload that bai";
    return;
  }
  documentId = data.document_id;
  docIdLabel.textContent = `document_id: ${documentId}`;
  statusEl.textContent = "upload thanh cong";
  processBtn.disabled = false;
};

processBtn.onclick = async () => {
  if (!documentId) return;
  statusEl.textContent = "dang queue pipeline...";
  await fetch(`${api}/process/${documentId}`, { method: "POST" });
  startPolling();
};

function startPolling() {
  clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    const res = await fetch(`${api}/status/${documentId}`);
    const data = await res.json();
    statusEl.textContent = `${data.status} / step: ${data.current_step || "-"}`;
    if (data.status === "completed" || data.status === "failed") {
      clearInterval(pollTimer);
      await loadResult();
      await drawOverlay();
    }
  }, 2000);
}

async function loadResult() {
  const res = await fetch(`${api}/result/${documentId}`);
  const data = await res.json();
  markdownEl.textContent = data.markdown || "Khong co markdown";
  jsonEl.textContent = JSON.stringify(data.data || {}, null, 2);
}

async function drawOverlay() {
  const res = await fetch(`${api}/visualize/${documentId}`);
  const data = await res.json();
  if (!data.pages || !data.pages.length) return;
  const img = new Image();
  img.crossOrigin = "anonymous";
  img.src = data.pages[0];
  img.onload = () => {
    canvas.width = img.width;
    canvas.height = img.height;
    ctx.drawImage(img, 0, 0);
    ctx.lineWidth = 2;
    data.overlays.filter((o) => o.page === 1).forEach((o) => {
      const b = o.bbox || [];
      if (b.length < 4) return;
      ctx.strokeStyle = colorByCategory(o.category);
      ctx.strokeRect(
        b[0].x,
        b[0].y,
        Math.max(1, b[1].x - b[0].x),
        Math.max(1, b[2].y - b[1].y)
      );
      ctx.fillStyle = ctx.strokeStyle;
      ctx.fillText(o.category, b[0].x + 2, Math.max(10, b[0].y - 4));
    });
  };
}

function colorByCategory(category) {
  const map = {
    logo: "#e11d48",
    header: "#2563eb",
    paragraph: "#16a34a",
    table: "#f59e0b",
    signature: "#7c3aed",
  };
  return map[category] || "#0f172a";
}
