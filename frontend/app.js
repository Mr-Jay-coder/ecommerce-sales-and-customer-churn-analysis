const state = { rows: [], filtered: [] };

const rupees = new Intl.NumberFormat("en-IN", {
  style: "currency", currency: "INR", maximumFractionDigits: 0
});
const compact = new Intl.NumberFormat("en-IN", { notation: "compact", maximumFractionDigits: 1 });

function parseCsv(text) {
  const lines = text.trim().split(/\r?\n/);
  const headers = lines.shift().split(",");
  return lines.map(line => {
    const values = line.match(/(?:^|,)(?:"([^"]*)"|([^",]*))/g).map(value =>
      value.replace(/^,/, "").replace(/^"|"$/g, "")
    );
    return Object.fromEntries(headers.map((header, index) => [header, values[index] ?? ""]));
  });
}

function uniqueSorted(rows, key) {
  return [...new Set(rows.map(row => row[key]).filter(Boolean))].sort();
}

function fillSelect(id, values) {
  const select = document.getElementById(id);
  values.forEach(value => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    select.appendChild(option);
  });
}

function getFilteredRows() {
  const month = document.getElementById("monthFilter").value;
  const category = document.getElementById("categoryFilter").value;
  const city = document.getElementById("cityFilter").value;
  return state.rows.filter(row =>
    (month === "All" || row.Order_Month === month) &&
    (category === "All" || row.Category === category) &&
    (city === "All" || row.City === city)
  );
}

function sum(rows, key) {
  return rows.reduce((total, row) => total + (Number(row[key]) || 0), 0);
}

function percentage(part, whole) {
  return whole ? (part / whole * 100) : 0;
}

function renderKpis(rows) {
  const revenue = sum(rows, "Net_Revenue");
  const returns = rows.filter(row => row.Is_Returned === "Yes").length;
  document.getElementById("revenueKpi").textContent = rupees.format(revenue);
  document.getElementById("ordersKpi").textContent = compact.format(rows.length);
  document.getElementById("aovKpi").textContent = rupees.format(rows.length ? revenue / rows.length : 0);
  document.getElementById("returnKpi").textContent = `${percentage(returns, rows.length).toFixed(1)}%`;
  document.getElementById("revenueSub").textContent = rows.length ? "Filtered net revenue" : "No matching orders";
  document.getElementById("ordersSub").textContent = `${rows.length.toLocaleString("en-IN")} orders`;
  document.getElementById("returnSub").textContent = `${returns.toLocaleString("en-IN")} returned orders`;
}

function renderRevenueChart(rows) {
  const monthly = new Map();
  rows.forEach(row => {
    const month = row.Order_Month || "Unknown";
    monthly.set(month, (monthly.get(month) || 0) + (Number(row.Net_Revenue) || 0));
  });
  const points = [...monthly.entries()].sort((a, b) => a[0].localeCompare(b[0]));
  const chart = document.getElementById("revenueChart");
  chart.innerHTML = "";
  if (!points.length) {
    chart.textContent = "No data for the selected filters";
    return;
  }

  const width = 700, height = 236, pad = { top: 12, right: 14, bottom: 34, left: 58 };
  const max = Math.max(...points.map(([, value]) => value)) * 1.08;
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;
  const x = index => pad.left + (points.length === 1 ? plotW / 2 : index * plotW / (points.length - 1));
  const y = value => pad.top + plotH - value / max * plotH;

  let svg = `<svg viewBox="0 0 ${width} ${height}" width="100%" height="100%" role="img">`;
  for (let i = 0; i <= 4; i++) {
    const gy = pad.top + i * plotH / 4;
    const value = max * (1 - i / 4);
    svg += `<line x1="${pad.left}" y1="${gy}" x2="${width - pad.right}" y2="${gy}" stroke="#edf0f5" />`;
    svg += `<text x="${pad.left - 9}" y="${gy + 3}" text-anchor="end" fill="#9aa2af" font-size="9">₹${compact.format(value)}</text>`;
  }
  const line = points.map(([, value], index) => `${index ? "L" : "M"} ${x(index)} ${y(value)}`).join(" ");
  const area = `${line} L ${x(points.length - 1)} ${pad.top + plotH} L ${x(0)} ${pad.top + plotH} Z`;
  svg += `<path d="${area}" fill="#5576df" opacity=".08"/><path d="${line}" fill="none" stroke="#5576df" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  points.forEach(([month, value], index) => {
    svg += `<circle cx="${x(index)}" cy="${y(value)}" r="3.5" fill="#fff" stroke="#5576df" stroke-width="2"/>`;
    if (points.length <= 12 || index % 2 === 0) {
      svg += `<text x="${x(index)}" y="${height - 9}" text-anchor="middle" fill="#9aa2af" font-size="9">${month.slice(5)}</text>`;
    }
  });
  svg += "</svg>";
  chart.innerHTML = svg;
}

function renderCategories(rows) {
  const totals = new Map();
  rows.forEach(row => totals.set(row.Category, (totals.get(row.Category) || 0) + (Number(row.Net_Revenue) || 0)));
  const points = [...totals.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5);
  const max = Math.max(...points.map(([, value]) => value), 1);
  document.getElementById("categoryChart").innerHTML = points.map(([name, value]) => `
    <div class="category-row">
      <span class="category-name">${name}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${value / max * 100}%"></div></div>
      <span class="category-value">${rupees.format(value)}</span>
    </div>
  `).join("") || "<span>No category data</span>";
}

function renderCities(rows) {
  const cities = new Map();
  rows.forEach(row => {
    if (!row.City) return;
    const current = cities.get(row.City) || { orders: 0, revenue: 0, delayed: 0, returned: 0 };
    current.orders++;
    current.revenue += Number(row.Net_Revenue) || 0;
    if (row.Delivery_Status === "Delayed") current.delayed++;
    if (row.Is_Returned === "Yes") current.returned++;
    cities.set(row.City, current);
  });
  const points = [...cities.entries()].sort((a, b) => b[1].revenue - a[1].revenue).slice(0, 8);
  document.getElementById("cityTable").innerHTML = points.map(([city, data]) => `
    <tr>
      <td>${city}</td>
      <td>${data.orders.toLocaleString("en-IN")}</td>
      <td>${rupees.format(data.revenue)}</td>
      <td>${percentage(data.delayed, data.orders).toFixed(1)}%</td>
      <td>${percentage(data.returned, data.orders).toFixed(1)}%</td>
    </tr>
  `).join("") || '<tr><td colspan="5">No city data</td></tr>';
}

function renderReturns(rows) {
  const returned = rows.filter(row => row.Is_Returned === "Yes").length;
  const kept = rows.length - returned;
  const percent = percentage(returned, rows.length);
  document.getElementById("returnDonut").style.background =
    `conic-gradient(#e09a43 0 ${percent}%, #5576df ${percent}% 100%)`;
  document.getElementById("returnedCount").textContent = returned.toLocaleString("en-IN");
  document.getElementById("keptCount").textContent = kept.toLocaleString("en-IN");
}

function render() {
  state.filtered = getFilteredRows();
  renderKpis(state.filtered);
  renderRevenueChart(state.filtered);
  renderCategories(state.filtered);
  renderCities(state.filtered);
  renderReturns(state.filtered);
}

function downloadCsv() {
  const header = Object.keys(state.filtered[0] || state.rows[0] || {});
  if (!header.length) return;
  const csv = [header.join(","), ...state.filtered.map(row =>
    header.map(key => `"${String(row[key] ?? "").replace(/"/g, '""')}"`).join(",")
  )].join("\n");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  link.download = "ecommerce_filtered_orders.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

async function init() {
  const response = await fetch("../DATA/cleaned_ecommerce_data.csv");
  if (!response.ok) throw new Error(`Could not load data (${response.status})`);
  state.rows = parseCsv(await response.text());
  fillSelect("monthFilter", uniqueSorted(state.rows, "Order_Month"));
  fillSelect("categoryFilter", uniqueSorted(state.rows, "Category"));
  fillSelect("cityFilter", uniqueSorted(state.rows, "City"));
  ["monthFilter", "categoryFilter", "cityFilter"].forEach(id =>
    document.getElementById(id).addEventListener("change", render)
  );
  document.getElementById("resetFilters").addEventListener("click", () => {
    ["monthFilter", "categoryFilter", "cityFilter"].forEach(id =>
      document.getElementById(id).value = "All"
    );
    render();
  });
  document.getElementById("downloadCsv").addEventListener("click", downloadCsv);
  render();
  document.getElementById("loading").classList.add("hidden");
}

init().catch(error => {
  document.getElementById("loading").textContent = error.message;
});
