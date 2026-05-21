const situationEl = document.getElementById("situation");
const contextEl = document.getElementById("context");
const generateBtn = document.getElementById("generate");
const resultSection = document.getElementById("result");
const excuseTextEl = document.getElementById("excuse-text");
const reasonTextEl = document.getElementById("reason-text");
const scoreFillEl = document.getElementById("score-fill");
const scoreValueEl = document.getElementById("score-value");
const copyBtn = document.getElementById("copy");
const copyToastEl = document.getElementById("copy-toast");
const errorEl = document.getElementById("error");

let lastExcuse = "";

function showError(message) {
  errorEl.textContent = message;
  errorEl.classList.remove("hidden");
}

function hideError() {
  errorEl.classList.add("hidden");
}

async function loadSituations() {
  const res = await fetch("/api/situations");
  if (!res.ok) throw new Error("Не удалось загрузить ситуации");
  const items = await res.json();

  situationEl.innerHTML = items
    .map((s) => `<option value="${s.id}">${s.label}</option>`)
    .join("");
}

async function generateExcuse() {
  hideError();
  generateBtn.disabled = true;
  generateBtn.textContent = "Генерируем правдоподобность…";

  try {
    const res = await fetch("/api/excuse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        situation: situationEl.value,
        context: contextEl.value.trim() || null,
      }),
    });

    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      throw new Error(data.detail || `Ошибка ${res.status}`);
    }

    lastExcuse = data.excuse;
    excuseTextEl.textContent = data.excuse;
    reasonTextEl.textContent = data.reason;
    scoreValueEl.textContent = `${data.plausibility_score}/10`;
    scoreFillEl.style.width = `${data.plausibility_score * 10}%`;

    resultSection.classList.remove("hidden");
    copyToastEl.classList.add("hidden");
  } catch (err) {
    showError(err.message || "Что-то пошло не так");
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = "Сгенерировать отмазку";
  }
}

async function copyExcuse() {
  if (!lastExcuse) return;
  try {
    await navigator.clipboard.writeText(lastExcuse);
    copyToastEl.classList.remove("hidden");
    setTimeout(() => copyToastEl.classList.add("hidden"), 2500);
  } catch {
    showError("Не удалось скопировать — разрешите доступ к буферу");
  }
}

generateBtn.addEventListener("click", generateExcuse);
copyBtn.addEventListener("click", copyExcuse);

loadSituations().catch((err) => showError(err.message));
