const $$ = (s) => [...document.querySelectorAll(s)];
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem("learnai." + k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("learnai." + k, JSON.stringify(v)); } catch { /* storage is optional */ } },
};
let done = store.get("done", []);
const paintDone = () => $$("li[data-id]").forEach((li) => li.classList.toggle("is-done", done.includes(li.dataset.id)));
paintDone();

// Mark a lesson as done
const button = document.querySelector("[data-done]");
if (button) {
  const paint = () => {
    const on = done.includes(button.dataset.done);
    button.setAttribute("aria-pressed", on);
    button.textContent = on ? "Done ✓" : "Mark as done";
    paintDone();
  };
  button.addEventListener("click", () => {
    const id = button.dataset.done;
    done = done.includes(id) ? done.filter((x) => x !== id) : [...done, id];
    store.set("done", done);
    paint();
  });
  paint();
}

// Open the lesson list beside the text on wide screens
const side = document.querySelector(".side");
if (side && matchMedia("(min-width: 1000px)").matches) side.open = true;

// Role filter on the home page
const picker = document.querySelector(".picker");
if (picker) {
  const foci = JSON.parse(document.getElementById("foci").textContent);
  const items = $$(".group li");
  const choose = (role) => {
    picker.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.role === role));
    const shown = items.filter((li) => {
      const core = li.dataset.core.split(" ").includes(role), support = li.dataset.support.split(" ").includes(role);
      const tag = li.querySelector(".tag");
      li.hidden = Boolean(role) && !core && !support;
      tag.hidden = !role || li.hidden;
      tag.textContent = core ? "Core" : "Useful";
      tag.classList.toggle("core", core);
      return !li.hidden;
    });
    $$(".group").forEach((g) => { g.hidden = !g.querySelector("li:not([hidden])"); });
    const n = shown.filter((li) => done.includes(li.dataset.id)).length;
    document.getElementById("status").textContent =
      (role ? foci[role] + " " : "") + `${n} of ${shown.length} lessons done.`;
    store.set("role", role);
  };
  picker.addEventListener("click", (e) => { if (e.target.dataset.role !== undefined) choose(e.target.dataset.role); });
  const saved = store.get("role", "");
  choose(saved in foci ? saved : "");
}

// Random interview question
document.getElementById("random")?.addEventListener("click", () => {
  const all = $$(".qa"), pick = all[Math.floor(Math.random() * all.length)];
  all.forEach((d) => { d.open = false; });
  pick.scrollIntoView({ block: "center" });
  pick.querySelector("summary").focus();
});

// GPU calculator: same formula as labs/gpu_sizing.py
const calc = document.getElementById("calc");
if (calc) {
  const el = (id) => document.getElementById(id), num = (id) => Number(el(id).value), GIB = 1024 ** 3;
  const update = () => {
    const out = el("result");
    if (!calc.checkValidity() || !num("params")) { out.innerHTML = "<p>Enter a positive number in every field.</p>"; return; }
    const weights = num("params") * 1e9 * num("bits") / 8 / GIB;
    const free = num("gpus") * (num("mem") * 0.9 - 2) - weights;
    const perSeq = 2 * num("layers") * num("heads") * num("dim") * 2 * num("tokens") / GIB;
    const seqs = Math.max(0, Math.floor(free / perSeq));
    const verdict = free <= 0 ? "The weights do not fit. Add GPUs or lower the precision."
      : seqs === 0 ? "The weights fit, but one full-length sequence does not."
      : `Room for about ${seqs.toLocaleString("en")} full-length sequence${seqs === 1 ? "" : "s"} at once.`;
    out.innerHTML = `<p class="verdict">${verdict}</p><dl><div><dt>Weights</dt><dd>${weights.toFixed(1)} GiB</dd></div>
      <div><dt>Left for KV cache</dt><dd>${Math.max(0, free).toFixed(1)} GiB</dd></div>
      <div><dt>Cache per sequence</dt><dd>${perSeq.toFixed(2)} GiB</dd></div></dl>`;
  };
  calc.addEventListener("submit", (e) => e.preventDefault());
  calc.addEventListener("input", (e) => {
    if (e.target.id === "preset" && e.target.value) {
      const v = e.target.value.split(",");
      ["params", "layers", "heads", "dim"].forEach((id, i) => { el(id).value = v[i]; });
    } else if (["params", "layers", "heads", "dim"].includes(e.target.id)) el("preset").value = "";
    update();
  });
  update();
}

// Pause and play animations. The still and the animation share a name, so only the extension changes.
$$(".anim").forEach((fig) => {
  const button = fig.querySelector(".play");
  let playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const paint = () => { button.textContent = playing ? "Pause" : "Play"; };
  button.addEventListener("click", () => {
    playing = !playing;
    const [from, to] = playing ? [/\.png$/, ".gif"] : [/\.gif$/, ".png"];
    fig.querySelectorAll("source").forEach((s) => { s.srcset = s.srcset.replace(from, to); });
    const img = fig.querySelector("img");
    img.src = img.getAttribute("src").replace(from, to);
    paint();
  });
  button.hidden = false;
  paint();
});
