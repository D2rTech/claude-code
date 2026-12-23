"use strict";
const app = document.getElementById("app");
const KEY = "mock-attempt";
let topics = [], state = null, ticking = null;

// All text goes in through textContent, so question content is never parsed as HTML.
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter(c => c !== null && c !== false));
  return node;
}
const button = (text, onclick, className = "") => el("button", { type: "button", textContent: text, onclick, className });
const save = () => localStorage.setItem(KEY, JSON.stringify(state));
const session = () => state.exam.sessions[state.s];

async function api(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

function fail(error) {
  app.replaceChildren(el("div", { className: "card" },
    el("p", { className: "bad", textContent: error.message || "The server did not respond." }),
    button("Back to home", home)));
}

async function home() {
  clearInterval(ticking);
  const saved = JSON.parse(localStorage.getItem(KEY) || "null");
  topics = (await api("/api/meta")).topics;
  const topicSelect = el("select", { id: "topic" }, ...topics.map(t => el("option", { value: t.id, textContent: t.name })));
  const countSelect = el("select", { id: "count" }, ...[10, 20, 30].map(n => el("option", { value: n, textContent: `${n} questions` })));
  app.replaceChildren(
    el("h1", { textContent: "CFA Level I mock exams" }),
    saved && el("div", { className: "card" },
      el("p", { textContent: "You have an unfinished attempt. Its timer kept running." }),
      el("div", { className: "row" },
        button("Resume attempt", () => { state = saved; state.onBreak ? breakScreen() : run(); }, "primary"),
        button("Discard attempt", () => { if (confirm("Discard your unfinished attempt and its answers?")) { localStorage.removeItem(KEY); home(); } }))),
    el("div", { className: "card" },
      el("h2", { textContent: "Full mock exam" }),
      el("p", { textContent: "180 questions in two sessions of 90, 135 minutes each, with an optional break. No penalty for wrong answers." }),
      button("Start full mock", () => start("mode=full"), "primary")),
    el("div", { className: "card" },
      el("h2", { textContent: "Topic test" }),
      el("p", { className: "muted", textContent: "Random questions from one topic, 90 seconds each. Shorter if the topic has fewer questions than you ask for." }),
      el("div", { className: "row" },
        el("label", { htmlFor: "topic", textContent: "Topic" }), topicSelect,
        el("label", { htmlFor: "count", textContent: "Length" }), countSelect,
        button("Start topic test", () => start(`mode=topic&topic=${topicSelect.value}&count=${countSelect.value}`), "primary"))));
}

async function start(query) {
  if (localStorage.getItem(KEY) && !confirm("Starting a new test discards your unfinished attempt. Start anyway?")) return;
  try {
    const exam = await api(`/api/exam?${query}`);
    state = { exam, s: 0, q: 0, answers: {}, flags: {}, deadline: Date.now() + exam.sessions[0].minutes * 60000 };
    save();
    run();
  } catch (e) { fail(e); }
}

function run() {
  clearInterval(ticking);
  render();
  ticking = setInterval(tick, 1000);
  tick();
}

function tick() {
  const timer = document.getElementById("timer");
  const left = Math.max(0, Math.ceil((state.deadline - Date.now()) / 1000));
  if (timer) {
    timer.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left`;
    timer.classList.toggle("low", left < 300);
  }
  if (!left) endSession();
}

function go(i) { state.q = i; save(); render(); tick(); }

function render() {
  const s = session(), q = s.questions[state.q], n = s.questions.length;
  const options = q.options.map((text, i) => el("label", { className: "option" },
    el("input", { type: "radio", name: "answer", checked: state.answers[q.id] === i,
      onchange: () => { state.answers[q.id] = i; save(); paintGrid(); } }),
    el("span", { textContent: `${"ABC"[i]}. ${text}` })));
  app.replaceChildren(
    el("div", { className: "bar row between" },
      el("strong", { textContent: `${s.name}: question ${state.q + 1} of ${n}` }),
      el("span", { id: "timer", className: "timer" })),
    el("fieldset", { className: "card" }, el("legend", { textContent: q.stem }), ...options),
    el("div", { className: "row between card" },
      button("Previous question", () => go(Math.max(0, state.q - 1))),
      button(state.flags[q.id] ? "Remove flag" : "Flag for review", () => { state.flags[q.id] = !state.flags[q.id]; go(state.q); }),
      button("Next question", () => go(Math.min(n - 1, state.q + 1)), "primary")),
    el("div", { className: "card" }, el("div", { className: "grid", id: "grid" }),
      el("p", { className: "muted", textContent: "Shaded: answered. Amber border: flagged." }),
      button(state.s < state.exam.sessions.length - 1 ? "End session 1" : "Finish and grade", () => {
        const blank = s.questions.filter(x => state.answers[x.id] === undefined).length;
        if (confirm(`${blank} unanswered. You cannot return to these questions. Continue?`)) endSession();
      })));
  paintGrid();
}

function paintGrid() {
  document.getElementById("grid").replaceChildren(...session().questions.map((q, i) => {
    const classes = [state.answers[q.id] !== undefined && "answered", state.flags[q.id] && "flagged", i === state.q && "current"];
    const b = button(String(i + 1), () => go(i), classes.filter(Boolean).join(" "));
    b.ariaLabel = `Question ${i + 1}${state.answers[q.id] !== undefined ? ", answered" : ""}${state.flags[q.id] ? ", flagged" : ""}`;
    return b;
  }));
}

function endSession() {
  clearInterval(ticking);
  if (state.s < state.exam.sessions.length - 1) {
    state.s++; state.q = 0; state.onBreak = true; save();
    breakScreen();
  } else finish();
}

function breakScreen() {
  app.replaceChildren(el("div", { className: "card" },
    el("h1", { textContent: "Break" }),
    el("p", { textContent: "Session 1 is locked. The session 2 timer starts when you press the button." }),
    button("Start session 2", () => {
      state.onBreak = false;
      state.deadline = Date.now() + session().minutes * 60000;
      save(); run();
    }, "primary")));
}

async function finish() {
  const ids = state.exam.sessions.flatMap(s => s.questions.map(q => q.id));
  app.replaceChildren(el("p", { textContent: "Grading…" }));
  try {
    results(await api("/api/grade", { method: "POST", body: JSON.stringify({ ids, answers: state.answers }) }));
    localStorage.removeItem(KEY);
  } catch (e) {
    app.replaceChildren(el("div", { className: "card" },
      el("p", { className: "bad", textContent: `${e.message || "Grading failed."} Your answers are saved.` }),
      button("Try grading again", finish, "primary")));
  }
}

function results(r) {
  app.replaceChildren(
    el("h1", { textContent: `${r.score} of ${r.total} correct (${Math.round(100 * r.score / r.total)}%)` }),
    el("p", { className: "muted", textContent: "CFA Institute does not publish a pass mark, so no pass or fail is shown." }),
    el("div", { className: "card" }, el("table", {},
      el("tr", {}, el("th", { textContent: "Topic" }), el("th", { textContent: "Score" })),
      ...Object.values(r.topics).map(t => el("tr", {}, el("td", { textContent: t.name }),
        el("td", { textContent: `${t.correct}/${t.total} (${Math.round(100 * t.correct / t.total)}%)` }))))),
    button("Back to home", home, "primary"),
    el("h2", { textContent: "Review" }),
    ...r.review.map((q, n) => el("div", { className: "card" },
      el("p", { textContent: `${n + 1}. ${q.stem}` }),
      el("p", { className: q.given === q.correct ? "good" : "bad",
        textContent: q.given === q.correct ? "Correct" : q.given === null ? "Not answered" : "Incorrect" }),
      el("ul", {}, ...q.options.map((o, i) => el("li", {
        textContent: `${"ABC"[i]}. ${o}${i === q.correct ? "  ← correct answer" : ""}${i === q.given ? "  (your answer)" : ""}` }))),
      el("p", { textContent: q.explanation }),
      q.source && el("p", { className: "muted", textContent: `Source: ${q.source}` }))));
  window.scrollTo(0, 0);
}

home().catch(fail);
