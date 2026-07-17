const form = document.getElementById("searchForm");
const input = document.getElementById("query");
const submitBtn = document.getElementById("submitBtn");
const errorMsg = document.getElementById("errorMsg");
const result = document.getElementById("result");

const aboutToggle = document.getElementById("aboutToggle");
const aboutPanel = document.getElementById("aboutPanel");
aboutToggle.addEventListener("click", () => {
  aboutPanel.hidden = !aboutPanel.hidden;
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => (p.hidden = true));
    tab.classList.add("active");
    document.getElementById(`panel-${tab.dataset.tab}`).hidden = false;
  });
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const query = input.value.trim();
  if (!query) return;

  errorMsg.hidden = true;
  submitBtn.disabled = true;
  submitBtn.textContent = "Extracting…";

  try {
    const res = await fetch("/api/scrape", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || "That didn't work. Try again.");
    }

    render(data);
  } catch (err) {
    errorMsg.textContent = err.message;
    errorMsg.hidden = false;
    result.hidden = true;
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Extract";
  }
});

function render(data) {
  document.getElementById("resultTitle").textContent = data.title;
  const urlEl = document.getElementById("resultUrl");
  urlEl.textContent = data.url.replace("https://", "");
  urlEl.href = data.url;
  document.getElementById("stampTime").textContent = data.scraped_at;

  document.getElementById("summaryText").textContent =
    data.summary || "No summary paragraph found on this page.";

  const cats = data.categories || [];
  document.getElementById("categories").textContent = cats.length
    ? "Categories: " + cats.join(" · ")
    : "";

  const stats = document.getElementById("stats");
  const entries = [
    ["words", data.stats.word_count.toLocaleString()],
    ["sections", data.stats.sections],
    ["refs", data.stats.references],
    ["links", data.stats.internal_links],
    ["images", data.stats.images],
  ];
  stats.innerHTML = entries
    .map(([label, val]) => `<div><dt>${label}</dt><dd>${val}</dd></div>`)
    .join("");

  const infoboxList = document.getElementById("infoboxList");
  const infoboxEntries = Object.entries(data.infobox || {});
  infoboxList.innerHTML = infoboxEntries.length
    ? infoboxEntries.map(([k, v]) => `<dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd>`).join("")
    : '<p class="empty">This article has no infobox.</p>';

  const outline = document.getElementById("outlineList");
  outline.innerHTML = (data.sections || [])
    .map((s) => `<li class="${s.level === 3 ? "sub" : ""}">${escapeHtml(s.text)}</li>`)
    .join("") || '<p class="empty">No sections detected.</p>';

  const linkList = document.getElementById("linkList");
  linkList.innerHTML = (data.links || [])
    .map((l) => `<li><a href="${l.href}" target="_blank" rel="noopener">${escapeHtml(l.text)}</a></li>`)
    .join("") || '<p class="empty">No internal links found.</p>';

  const imageGrid = document.getElementById("imageGrid");
  imageGrid.innerHTML = (data.images || [])
    .map(
      (img) =>
        `<figure><img src="${img.src}" alt="${escapeHtml(img.alt)}" loading="lazy">
         <figcaption>${escapeHtml(img.alt || "untitled")}</figcaption></figure>`
    )
    .join("") || '<p class="empty">No article images found.</p>';

  result.hidden = false;
  result.scrollIntoView({ behavior: "smooth", block: "start" });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}
