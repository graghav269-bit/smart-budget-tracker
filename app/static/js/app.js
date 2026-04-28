(() => {
  const THEME_KEY = "sb_theme";

  function getTheme() {
    const stored = window.localStorage ? window.localStorage.getItem(THEME_KEY) : null;
    return stored === "dark" ? "dark" : "light";
  }

  function setTheme(theme) {
    const t = theme === "dark" ? "dark" : "light";
    if (window.localStorage) window.localStorage.setItem(THEME_KEY, t);
    applyThemeClass(t);
  }

  function applyThemeClass(theme) {
    const root = document.documentElement;
    root.classList.toggle("theme-dark", theme === "dark");
    root.classList.toggle("theme-light", theme !== "dark");
  }

  function initThemeControl() {
    // Apply theme early on every page.
    applyThemeClass(getTheme());

    const select = document.getElementById("themeSelect");
    if (!select) return;

    select.value = getTheme();
    select.addEventListener("change", () => setTheme(select.value));
  }

  const CURRENCY_KEY = "sb_currency";
  const CURRENCIES = {
    INR: { code: "INR", symbol: "₹" },
    USD: { code: "USD", symbol: "$" },
    EUR: { code: "EUR", symbol: "€" },
  };

  function getCurrencyCode() {
    const stored = window.localStorage ? window.localStorage.getItem(CURRENCY_KEY) : null;
    return CURRENCIES[stored] ? stored : "INR";
  }

  function setCurrencyCode(code) {
    if (!CURRENCIES[code]) return;
    if (window.localStorage) window.localStorage.setItem(CURRENCY_KEY, code);
  }

  function formatNumber(n) {
    const num = Number(n);
    if (!Number.isFinite(num)) return "0.00";
    return num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function applyCurrencyToAmounts() {
    const code = getCurrencyCode();
    const symbol = CURRENCIES[code].symbol;

    document.querySelectorAll(".amount").forEach((node) => {
      const raw = node.getAttribute("data-amount");
      // Always format from a numeric source. Prefer data-amount; otherwise, parse text by stripping any symbols.
      const value = raw != null ? Number(raw) : Number(String(node.textContent || "").replace(/[^\d.-]/g, ""));
      if (!Number.isFinite(value)) return;
      node.setAttribute("data-amount", String(value));
      node.textContent = `${symbol}${formatNumber(value)}`;
    });

    // Let other scripts (e.g. charts) react if needed.
    window.dispatchEvent(new CustomEvent("sb:currency-changed", { detail: { code, symbol } }));
  }

  function initCurrencyDropdown() {
    const select = document.getElementById("currencySelect");
    if (!select) return;

    const code = getCurrencyCode();
    select.value = code;

    select.addEventListener("change", () => {
      setCurrencyCode(select.value);
      applyCurrencyToAmounts();
    });
  }

  


  function categoryColor(label) {
    const key = String(label || "").trim().toLowerCase();
    if (key === "food") return "#10b981"; // green
    if (key === "travel") return "#3b82f6"; // blue
    if (key === "shopping") return "#a855f7"; // purple
    return "#94a3b8"; // gray (others)
  }

  function renderCategoryPieChart() {
    const el = document.getElementById("spendingByCategoryChart");
    if (!el) return;
    if (typeof Chart === "undefined") return;

    const raw = Array.isArray(window.__SB_CATEGORY_BREAKDOWN__) ? window.__SB_CATEGORY_BREAKDOWN__ : [];
    const labels = raw.map(([cat]) => String(cat));
    const values = raw.map(([, amt]) => Number(amt));

    if (!labels.length) return;

    const bg = labels.map((l) => categoryColor(l));

    // eslint-disable-next-line no-new
    new Chart(el, {
      type: "pie",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: bg,
            borderColor: "rgba(255,255,255,0.9)",
            borderWidth: 2,
            hoverOffset: 8,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
          duration: 900,
          easing: "easeOutQuart",
        },
        plugins: {
          legend: {
            position: "bottom",
            labels: {
              boxWidth: 10,
              boxHeight: 10,
              usePointStyle: true,
              pointStyle: "circle",
              padding: 16,
            },
          },
          tooltip: {
            callbacks: {
              label: (ctx) => {
                const label = ctx.label || "";
                const value = Number(ctx.parsed || 0);
                const total = values.reduce((a, b) => a + b, 0) || 1;
                const pct = (value / total) * 100;
                const code = getCurrencyCode();
                const symbol = CURRENCIES[code].symbol;
                return `${label}: ${symbol}${formatNumber(value)} (${pct.toFixed(1)}%)`;
              },
            },
          },
        },
      },
    });
  }

  document.addEventListener("click", (e) => {
    const btn = e.target && e.target.closest ? e.target.closest(".js-confirm") : null;
    if (!btn) return;
    const msg = btn.getAttribute("data-confirm") || "Are you sure?";
    if (!window.confirm(msg)) {
      e.preventDefault();
      e.stopPropagation();
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    initThemeControl();
    initCurrencyDropdown();
    // Only apply dashboard currency formatting when the dashboard dropdown exists.
    if (document.getElementById("currencySelect")) {
      applyCurrencyToAmounts();
    }
    renderCategoryPieChart();
  });
})();

