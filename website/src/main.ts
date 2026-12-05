import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Row { f: number[]; zero: boolean; model_expected: number; faithful: number; pyope: number; pyope_sep: number }
interface Cell { M: number; N: number; source: string; keys: number; functions: number; zero_set_size: number; uniform_expected: number; rows: Row[] }

const PREFS = "study-055-prefs";
const ARMS: { key: "faithful" | "pyope" | "pyope_sep"; label: string }[] = [
  { key: "faithful", label: "Figure 2 as written" },
  { key: "pyope", label: "pyope 0.2.2" },
  { key: "pyope_sep", label: "pyope with tapes labelled apart" },
];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

const tuple = (f: number[]) => `(${f.join(", ")})`;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text) e.textContent = text;
  return e;
}

function svgEl(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function render(data: StudyData): void {
  const cells = data.cells as Cell[];
  const saved = readPrefs(PREFS, { cell: 0, f: 0 });
  const state = { cell: 0, f: 0, pinned: null as number | null };
  if (Number.isInteger(saved.cell) && saved.cell >= 0 && saved.cell < cells.length) state.cell = saved.cell;
  if (Number.isInteger(saved.f) && saved.f >= 0 && saved.f < cells[state.cell].rows.length) state.f = saved.f;

  app.replaceChildren();
  const controls = el("div", { class: "controls" });
  const group = el("div", { class: "seg", role: "group", "aria-labelledby": "seg-label" });
  group.append(el("span", { id: "seg-label", class: "control-label" }, "Setting (M, N)"));
  const segButtons = cells.map((c, i) => {
    const b = el("button", { type: "button", "data-cell": String(i), "aria-pressed": "false" }, `(${c.M}, ${c.N})`);
    b.addEventListener("click", () => { playback.pause(); setCell(i, 0); });
    group.append(b);
    return b;
  });
  const fnWrap = el("div", { class: "field" });
  const fnLabel = el("label", { for: "fn", class: "control-label" }, "Function: code groups for plaintexts 1 to M");
  const fnSelect = el("select", { id: "fn" });
  fnSelect.addEventListener("change", () => { state.f = Number(fnSelect.value); update(); });
  fnWrap.append(fnLabel, fnSelect);
  const actions = el("div", { class: "actions" });
  const pinBtn = el("button", { type: "button", id: "pin", "aria-pressed": "false" }, "Pin for comparison");
  pinBtn.addEventListener("click", () => { state.pinned = state.pinned === null ? state.f : null; update(); });
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export evidence");
  const playBtn = el("button", { type: "button", id: "play" }, "Play the three settings");
  const playState = el("span", { id: "playstate", class: "note", "aria-live": "polite" }, "paused");
  if (reducedMotion.matches) playBtn.hidden = true;
  actions.append(pinBtn, exportBtn, playBtn, playState);
  controls.append(group, fnWrap, actions);

  const summary = el("p", { id: "summary", class: "summary" });
  const chartTitle = el("h3", { id: "chart-title" }, "Keys per function at the selected setting");
  const region = el("div", { class: "scroll-region chart-region", role: "region", "aria-labelledby": "chart-title", tabindex: "0" });
  const legend = el("p", { class: "legend note" });
  legend.innerHTML = '<span><span class="key key-faithful"></span>Figure 2 as written</span><span><span class="key key-pyope"></span>pyope 0.2.2</span><span><span class="key key-uniform"></span>uniform expectation</span><span><span class="key key-zero"></span>pyope zero set</span>';
  const inspect = el("div", { id: "inspect", class: "inspect" });
  app.append(controls, summary, chartTitle, legend, region, inspect);

  const playback = new Playback(cells.length, 1200, (i) => setCell(i, 0), (s) => { playState.textContent = s; });
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });

  exportBtn.addEventListener("click", () => {
    const c = cells[state.cell];
    const pack = (i: number) => { const r = c.rows[i]; return { function: r.f, in_zero_set: r.zero, counts: { faithful: r.faithful, pyope: r.pyope, pyope_sep: r.pyope_sep }, model_expected: r.model_expected }; };
    downloadJson(`opf-evidence-M${c.M}-N${c.N}-${c.rows[state.f].f.join("-")}.json`,
      { setting: { M: c.M, N: c.N, keys: c.keys, source: c.source }, uniform_expected: c.uniform_expected, selected: pack(state.f), pinned: state.pinned === null ? null : pack(state.pinned) },
      data, ["C1", "C2", "C6", "C7"]);
  });

  function setCell(i: number, f: number): void {
    state.cell = i; state.f = f; state.pinned = null;
    update();
  }

  function drawChart(c: Cell): void {
    const n = c.rows.length;
    const colW = Math.max(4, Math.floor(640 / n));
    const left = 44, top = 12, h = 180, bottom = 28;
    const width = left + n * colW + 12;
    const ymax = Math.max(...c.rows.map((r) => Math.max(r.faithful, r.pyope))) * 1.08;
    const y = (v: number) => top + h - (v / ymax) * h;
    const svg = svgEl("svg", { viewBox: `0 0 ${width} ${top + h + bottom}`, width, height: top + h + bottom, role: "img", "aria-label": `Counts of ${c.keys} keys for each of ${n} functions at (${c.M}, ${c.N}); pyope zero set hatched` }) as SVGSVGElement;
    const defs = svgEl("defs", {});
    const pat = svgEl("pattern", { id: "hatch", width: 4, height: 4, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
    pat.append(svgEl("line", { x1: 0, y1: 0, x2: 0, y2: 4, class: "hatch-line" }));
    defs.append(pat); svg.append(defs);
    c.rows.forEach((r, i) => {
      const x = left + i * colW;
      if (r.zero) svg.append(svgEl("rect", { x, y: top, width: colW, height: h, fill: "url(#hatch)" }));
      if (i === state.f) svg.append(svgEl("rect", { x, y: top, width: colW, height: h, class: "sel" }));
      if (state.pinned === i) svg.append(svgEl("rect", { x, y: top, width: colW, height: h, class: "pin" }));
    });
    svg.append(svgEl("line", { x1: left, x2: width - 12, y1: top + h, y2: top + h, class: "axis" }));
    svg.append(svgEl("line", { x1: left, x2: width - 12, y1: y(c.uniform_expected), y2: y(c.uniform_expected), class: "uniform" }));
    const lab = svgEl("text", { x: left - 6, y: y(c.uniform_expected) + 4, class: "tick", "text-anchor": "end" }); lab.textContent = String(c.uniform_expected); svg.append(lab);
    const z = svgEl("text", { x: left - 6, y: top + h + 4, class: "tick", "text-anchor": "end" }); z.textContent = "0"; svg.append(z);
    const xl = svgEl("text", { x: left, y: top + h + 20, class: "tick" }); xl.textContent = `${n} functions in lexicographic order`; svg.append(xl);
    const r0 = Math.max(1.5, Math.min(3, colW / 2.5));
    c.rows.forEach((r, i) => {
      const cx = left + i * colW + colW / 2;
      svg.append(svgEl("circle", { cx, cy: y(r.faithful), r: r0, class: "m-faithful" }));
      svg.append(svgEl("rect", { x: cx - r0, y: y(r.pyope) - r0, width: r0 * 2, height: r0 * 2, class: "m-pyope" }));
      const hit = svgEl("rect", { x: left + i * colW, y: top, width: colW, height: h, class: "hit" });
      hit.addEventListener("click", () => { state.f = i; update(); });
      svg.append(hit);
    });
    region.replaceChildren(svg);
  }

  function ladder(c: Cell, f: number[]): SVGElement {
    const row = 22, h = 24 + c.N * row;
    const svg = svgEl("svg", { viewBox: `0 0 180 ${h}`, width: 180, height: h, role: "img", "aria-label": `Codebook page: plaintexts 1 to ${c.M} sent to code groups ${f.join(", ")} of ${c.N}` });
    const off = ((c.N - c.M) * row) / 2;
    for (let j = 1; j <= c.N; j++) { const t = svgEl("text", { x: 150, y: 16 + j * row, class: f.includes(j) ? "ladder-num hit" : "ladder-num dim" }); t.textContent = String(j); svg.append(t); }
    f.forEach((code, i) => {
      const yy = 16 + off + (i + 1) * row;
      const t = svgEl("text", { x: 24, y: yy, class: "ladder-num" }); t.textContent = String(i + 1); svg.append(t);
      svg.append(svgEl("line", { x1: 38, y1: yy - 5, x2: 136, y2: 16 + code * row - 5, class: "ladder-line" }));
    });
    return svg;
  }

  function table(c: Cell, idx: number[]): HTMLTableElement {
    const t = el("table");
    t.append(el("caption", {}, `Keys out of ${c.keys} at (${c.M}, ${c.N}), from ${c.source}`));
    const head = el("tr"); head.append(el("th", { scope: "col" }, "Source"));
    idx.forEach((i, k) => head.append(el("th", { scope: "col" }, `${k === 0 ? "Selected" : "Pinned"} ${tuple(c.rows[i].f)}`)));
    const thead = el("thead"); thead.append(head); t.append(thead);
    const body = el("tbody");
    const line = (label: string, get: (r: Row) => string) => { const tr = el("tr"); tr.append(el("th", { scope: "row" }, label)); idx.forEach((i) => tr.append(el("td", {}, get(c.rows[i])))); body.append(tr); };
    ARMS.forEach((a) => line(a.label, (r) => String(r[a.key])));
    line("Uniform expectation", () => String(c.uniform_expected));
    line("Model of pyope's code with fresh coins", (r) => String(r.model_expected));
    line("In pyope's zero set", (r) => (r.zero ? "yes" : "no"));
    t.append(body);
    return t;
  }

  function update(): void {
    const c = cells[state.cell];
    segButtons.forEach((b, i) => b.setAttribute("aria-pressed", String(i === state.cell)));
    if (fnSelect.options.length !== c.rows.length || fnSelect.dataset.cell !== String(state.cell)) {
      fnSelect.replaceChildren(...c.rows.map((r, i) => el("option", { value: String(i) }, `${tuple(r.f)}${r.zero ? " zero set" : ""}`)));
      fnSelect.dataset.cell = String(state.cell);
    }
    fnSelect.value = String(state.f);
    pinBtn.setAttribute("aria-pressed", String(state.pinned !== null));
    pinBtn.textContent = state.pinned === null ? "Pin for comparison" : `Unpin ${tuple(c.rows[state.pinned].f)}`;
    const r = c.rows[state.f];
    summary.textContent = `(${c.M}, ${c.N}): ${c.functions} functions, ${c.zero_set_size} in pyope's zero set. Selected ${tuple(r.f)}: Figure 2 as written ${r.faithful}, pyope ${r.pyope} of ${c.keys} keys.`;
    drawChart(c);
    const idx = state.pinned !== null && state.pinned !== state.f ? [state.f, state.pinned] : [state.f];
    const lad = el("figure", { class: "ladder-fig" });
    lad.append(ladder(c, r.f), el("figcaption", {}, `Codebook page for ${tuple(r.f)}`));
    const wrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Counts table", tabindex: "0" });
    wrap.append(table(c, idx));
    inspect.replaceChildren(lad, wrap);
    writePrefs(PREFS, { cell: state.cell, f: state.f });
  }

  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cells)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
