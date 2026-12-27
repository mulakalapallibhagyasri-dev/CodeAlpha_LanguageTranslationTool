const $ = (id) => document.getElementById(id);
const input = $("input"), output = $("output"), source = $("source"), target = $("target");
const translateBtn = $("translate"), swapBtn = $("swap"), copyBtn = $("copy");
const speakIn = $("speak-in"), speakOut = $("speak-out"), clearBtn = $("clear");
const statusEl = $("status"), count = $("count");
const MAX = input.maxLength;
let lastTranslation = "";

function setStatus(msg, isError = false) {
  statusEl.textContent = msg;
  statusEl.classList.toggle("error", isError);
}

function syncControls() {
  const hasText = input.value.trim().length > 0;
  count.textContent = `${input.value.length} / ${MAX}`;
  clearBtn.hidden = !hasText;
  speakIn.disabled = !hasText || !("speechSynthesis" in window);
  swapBtn.disabled = source.value === "auto";
}

function showOutput(text) {
  lastTranslation = text;
  output.textContent = text;
  copyBtn.disabled = !text;
  speakOut.disabled = !text || !("speechSynthesis" in window);
}

async function translate() {
  const text = input.value.trim();
  if (!text) { setStatus("Enter some text to translate.", true); input.focus(); return; }
  translateBtn.disabled = true;
  translateBtn.textContent = "Translating…";
  setStatus("");
  try {
    const res = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, source: source.value, target: target.value }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Translation failed.");
    showOutput(data.translation);
  } catch (err) {
    setStatus(err.message || "Translation failed. Try again.", true);
  } finally {
    translateBtn.disabled = false;
    translateBtn.textContent = "Translate";
  }
}

function speak(text, lang) {
  if (!text || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  if (lang && lang !== "auto") u.lang = lang;
  u.onerror = () => setStatus("Your browser has no voice installed for this language.", true);
  window.speechSynthesis.speak(u);
}

translateBtn.addEventListener("click", translate);
input.addEventListener("input", syncControls);
input.addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.key === "Enter") translate();
});
source.addEventListener("change", syncControls);

swapBtn.addEventListener("click", () => {
  const oldSource = source.value;
  source.value = target.value;
  target.value = oldSource;
  if (lastTranslation) {
    input.value = lastTranslation;
    showOutput("");
    output.innerHTML = '<span class="muted">The translation appears here.</span>';
  }
  syncControls();
  if (input.value.trim()) translate();
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(lastTranslation);
    copyBtn.textContent = "Copied";
  } catch {
    setStatus("Copy failed. Select the text and copy it manually.", true);
  }
  setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
});

speakIn.addEventListener("click", () => speak(input.value, source.value));
speakOut.addEventListener("click", () => speak(lastTranslation, target.value));

clearBtn.addEventListener("click", () => {
  input.value = "";
  showOutput("");
  output.innerHTML = '<span class="muted">The translation appears here.</span>';
  setStatus("");
  syncControls();
  input.focus();
});

syncControls();
