// 화면 상태 관리 · 이벤트 처리 · DOM 렌더링
import { api } from "./api.js";
import { renderCategoryChart, renderDailyChart } from "./charts.js";

const $ = (sel) => document.querySelector(sel);
const won = (v) => `${Number(v).toLocaleString("ko-KR")}원`;
const today = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const state = {
  month: new URLSearchParams(location.search).get("month") || today().slice(0, 7),
  categories: { expense: [], income: [] },
  totalKey: "전체",
  items: [],
  editingId: null,
};

/* ---------- 초기화 ---------- */
async function init() {
  const meta = await api.categories();
  state.categories = meta.categories;
  state.totalKey = meta.total_budget_key;

  fillSelect($("#budgetForm select"), [state.totalKey, ...state.categories.expense]);
  fillSelect($("#filterCategory"), [...state.categories.expense, ...state.categories.income], "모든 카테고리");
  updateFormCategories();
  $("#txForm [name=date]").value = today();

  bindEvents();
  await refresh();
}

function fillSelect(select, options, emptyLabel) {
  select.innerHTML = (emptyLabel ? `<option value="">${emptyLabel}</option>` : "") +
    options.map((o) => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join("");
}

function updateFormCategories(selected) {
  const type = $("#txForm [name=type]:checked").value;
  fillSelect($("#txForm [name=category]"), state.categories[type]);
  if (selected) $("#txForm [name=category]").value = selected;
}

/* ---------- 데이터 갱신 ---------- */
function filterParams() {
  const p = { month: state.month };
  if ($("#filterType").value) p.type = $("#filterType").value;
  if ($("#filterCategory").value) p.category = $("#filterCategory").value;
  if ($("#filterQ").value.trim()) p.q = $("#filterQ").value.trim();
  return p;
}

async function refresh() {
  $("#monthPicker").value = state.month;
  const [stats, list] = await Promise.all([api.stats(state.month), api.listTransactions(filterParams())]);
  state.items = list.items;
  renderSummary(stats);
  renderInsights(stats.insights);
  renderBudgets(stats.by_category);
  renderCategoryChart($("#categoryChart"), stats.by_category);
  renderDailyChart($("#dailyChart"), stats.daily);
  renderTable();
  $("#exportBtn").href = api.exportUrl(filterParams());
}

async function refreshList() {
  const list = await api.listTransactions(filterParams());
  state.items = list.items;
  renderTable();
  $("#exportBtn").href = api.exportUrl(filterParams());
}

/* ---------- 렌더링 ---------- */
function renderSummary(s) {
  $("#sumIncome").textContent = won(s.income);
  $("#sumExpense").textContent = won(s.expense);
  $("#sumBalance").textContent = won(s.balance);
  $("#sumBalance").style.color = s.balance < 0 ? "var(--expense)" : "var(--text)";
  $("#sumPrev").textContent = s.prev_expense
    ? `${s.prev_is_partial ? "지난달 같은 기간" : "지난달"} ${won(s.prev_expense)}` : "";

  const bar = $("#sumBudgetBar");
  if (s.budget_usage == null) {
    $("#sumBudget").textContent = "예산 미설정";
    bar.style.width = "0";
  } else {
    $("#sumBudget").textContent = `${s.budget_usage}%`;
    bar.style.width = `${Math.min(s.budget_usage, 100)}%`;
    bar.className = s.budget_usage > 100 ? "over" : s.budget_usage > 80 ? "near" : "";
  }
}

function renderInsights(list) {
  $("#insights").innerHTML = list
    .map((t) => `<li class="${t.level}">${escapeHtml(t.text)}</li>`)
    .join("");
}

function renderBudgets(byCategory) {
  const withBudget = byCategory.filter((c) => c.budget);
  if (!withBudget.length) {
    $("#budgetList").innerHTML = `<p class="muted">설정된 카테고리 예산이 없어요. 오른쪽 위에서 예산을 추가해 보세요.</p>`;
    return;
  }
  $("#budgetList").innerHTML = withBudget
    .map((c) => {
      const pct = Math.round((c.total / c.budget) * 100);
      const cls = pct > 100 ? "over" : pct > 80 ? "near" : "";
      const left = c.budget - c.total;
      return `<div class="budget-item">
        <div class="row"><b>${escapeHtml(c.category)}</b><span>${won(c.total)} / ${won(c.budget)}</span></div>
        <div class="bar"><div class="${cls}" style="width:${Math.min(pct, 100)}%"></div></div>
        <div class="sub ${pct > 100 ? "over" : ""}">${pct}% 사용 · ${left >= 0 ? `${won(left)} 남음` : `${won(-left)} 초과`}</div>
      </div>`;
    })
    .join("");
}

function renderTable() {
  $("#txCount").textContent = `${state.items.length}건`;
  if (!state.items.length) {
    $("#txBody").innerHTML = `<tr><td colspan="6" class="empty">조건에 맞는 거래가 없어요.</td></tr>`;
    return;
  }
  $("#txBody").innerHTML = state.items
    .map((t) => `<tr data-id="${t.id}" class="${t.id === state.editingId ? "editing" : ""}">
      <td>${t.date.slice(5).replace("-", ".")}</td>
      <td><span class="tag ${t.type}">${t.type === "income" ? "수입" : "지출"}</span></td>
      <td>${escapeHtml(t.category)}</td>
      <td class="memo">${escapeHtml(t.memo)}</td>
      <td class="num amount ${t.type}">${t.type === "income" ? "+" : "-"}${won(t.amount)}</td>
      <td class="num">
        <button class="btn link" data-action="edit">수정</button>
        <button class="btn link danger" data-action="delete">삭제</button>
      </td>
    </tr>`)
    .join("");
}

/* ---------- 폼 ---------- */
function showMsg(text, kind = "ok") {
  const el = $("#formMsg");
  el.textContent = text;
  el.className = `form-msg ${kind}`;
  if (kind === "ok") setTimeout(() => (el.textContent = ""), 2500);
}

function startEdit(tx) {
  state.editingId = tx.id;
  const form = $("#txForm");
  form.querySelector(`[name=type][value=${tx.type}]`).checked = true;
  updateFormCategories(tx.category);
  form.amount.value = tx.amount.toLocaleString("ko-KR");
  form.date.value = tx.date;
  form.memo.value = tx.memo;
  $("#formTitle").textContent = "거래 수정하기";
  $("#submitBtn").textContent = "수정 저장";
  $("#cancelEdit").classList.remove("hidden");
  renderTable();
  $("#formCard").scrollIntoView({ behavior: "smooth" });
}

function resetForm() {
  state.editingId = null;
  const form = $("#txForm");
  form.amount.value = "";
  form.memo.value = "";
  form.date.value = today();
  $("#formTitle").textContent = "거래 기록하기";
  $("#submitBtn").textContent = "저장";
  $("#cancelEdit").classList.add("hidden");
}

function formatAmountInput(e) {
  const digits = e.target.value.replace(/[^\d]/g, "");
  e.target.value = digits ? Number(digits).toLocaleString("ko-KR") : "";
}

/* ---------- 이벤트 ---------- */
function changeMonth(delta) {
  const [y, m] = state.month.split("-").map(Number);
  const d = new Date(y, m - 1 + delta, 1);
  state.month = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
  refresh();
}

function bindEvents() {
  $("#prevMonth").onclick = () => changeMonth(-1);
  $("#nextMonth").onclick = () => changeMonth(1);
  $("#monthPicker").onchange = (e) => { if (e.target.value) { state.month = e.target.value; refresh(); } };

  document.querySelectorAll("#txForm [name=type]").forEach((r) => (r.onchange = () => updateFormCategories()));
  $("#txForm [name=amount]").oninput = formatAmountInput;
  $("#budgetForm [name=amount]").oninput = formatAmountInput;
  $("#cancelEdit").onclick = () => { resetForm(); renderTable(); };

  $("#txForm").onsubmit = async (e) => {
    e.preventDefault();
    const f = e.target;
    const data = {
      type: f.querySelector("[name=type]:checked").value,
      amount: f.amount.value.replace(/,/g, ""),
      category: f.category.value,
      date: f.date.value,
      memo: f.memo.value,
    };
    try {
      if (state.editingId) await api.updateTransaction(state.editingId, data);
      else await api.createTransaction(data);
      showMsg(state.editingId ? "수정했어요." : "기록했어요!");
      resetForm();
      // 다른 달 날짜로 기록했다면 그 달로 이동
      if (data.date.slice(0, 7) !== state.month) state.month = data.date.slice(0, 7);
      await refresh();
    } catch (err) {
      showMsg(err.message, "error");
    }
  };

  $("#budgetForm").onsubmit = async (e) => {
    e.preventDefault();
    const f = e.target;
    try {
      await api.saveBudget({ category: f.category.value, amount: f.amount.value.replace(/,/g, "") });
      f.amount.value = "";
      await refresh();
    } catch (err) {
      alert(err.message);
    }
  };

  $("#txBody").onclick = async (e) => {
    const btn = e.target.closest("button[data-action]");
    if (!btn) return;
    const id = Number(btn.closest("tr").dataset.id);
    const tx = state.items.find((t) => t.id === id);
    if (btn.dataset.action === "edit") startEdit(tx);
    if (btn.dataset.action === "delete" && confirm(`'${tx.memo || tx.category}' ${won(tx.amount)} 거래를 삭제할까요?`)) {
      await api.deleteTransaction(id);
      if (state.editingId === id) resetForm();
      await refresh();
    }
  };

  let timer;
  $("#filterQ").oninput = () => { clearTimeout(timer); timer = setTimeout(refreshList, 250); };
  $("#filterType").onchange = refreshList;
  $("#filterCategory").onchange = refreshList;
}

init().catch((err) => {
  document.querySelector(".container").insertAdjacentHTML(
    "afterbegin", `<p class="card" style="color:var(--expense)">불러오기 실패: ${escapeHtml(err.message)}</p>`);
});
