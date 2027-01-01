/* Progressive enhancement for the kometa_files searchable catalog. */
(() => {
  const PAGE_SIZE = 100;

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function makeBadge(label, modifier, title) {
    const badge = el("span", `kf-badge kf-badge--${modifier}`);
    if (title) badge.title = title;
    const dot = el("span", "kf-badge-dot");
    dot.setAttribute("aria-hidden", "true");
    badge.append(dot, document.createTextNode(label));
    return badge;
  }

  function initDirectory() {
    const root = document.querySelector("[data-kf-directory]");
    if (!root || root.dataset.kfReady === "true") return;
    root.dataset.kfReady = "true";

    const catalogUrl = root.dataset.catalogUrl || "data/catalog.json";
    const resolvedCatalogUrl = new URL(catalogUrl, window.location.href);
    const siteRootUrl = new URL("../", resolvedCatalogUrl);

    const statsEl = document.querySelector("[data-kf-stats]");
    const catsEl = document.querySelector("[data-kf-categories]");
    const listEl = root.querySelector("[data-kf-list]");
    const searchEl = root.querySelector("[data-kf-search]");
    const studioEl = root.querySelector("[data-kf-studio]");
    const statusEl = root.querySelector("[data-kf-status]");
    const countEl = root.querySelector("[data-kf-count]");
    const moreWrap = root.querySelector("[data-kf-more-wrap]");
    const moreBtn = root.querySelector("[data-kf-more]");
    const emptyEl = root.querySelector("[data-kf-empty]");
    const errorEl = root.querySelector("[data-kf-error]");
    const resetBtn = root.querySelector("[data-kf-reset]");
    const chips = Array.from(root.querySelectorAll("[data-kf-filter]"));

    let entries = [];
    let activeSection = "all";
    let showAll = false;

    function siteHref(rel) {
      return new URL(rel, siteRootUrl).href;
    }

    function renderStats(stats) {
      if (!statsEl) return;
      statsEl.replaceChildren();
      const pills = [
        [stats.total_entries, "files"],
        [stats.active_entries, "active in config.yml"],
        [stats.commented_entries, "commented out"],
        [stats.total_studios, "studios / networks"],
        [stats.overlay_files, "overlay files"],
      ];
      for (const [value, label] of pills) {
        const pill = el("span", "kf-stat");
        pill.append(el("strong", "", String(value)), document.createTextNode(` ${label}`));
        statsEl.appendChild(pill);
      }
    }

    function renderCategories(categories) {
      if (!catsEl) return;
      catsEl.replaceChildren();
      for (const cat of categories) {
        const card = el("div", "kf-cat-card");
        const top = el("div", "kf-cat-top");
        const link = el("a", "kf-cat-title", cat.title);
        link.href = siteHref(cat.url);
        const count = el("span", "kf-count-pill", String(cat.count));
        top.append(link, count);
        card.append(top, el("p", "kf-cat-desc", cat.description));
        catsEl.appendChild(card);
      }
    }

    function renderStudios(studios) {
      if (!studioEl) return;
      for (const s of studios) {
        const opt = document.createElement("option");
        opt.value = s.name;
        opt.textContent = `${s.name} (${s.count})`;
        studioEl.appendChild(opt);
      }
    }

    function buildItem(entry) {
      const li = el("li", "kf-dir-item");

      const main = el("div", "kf-dir-main");
      const heading = el("div", "kf-dir-heading");
      const link = el("a", "kf-dir-link", entry.title);
      link.href = siteHref(entry.url);
      heading.append(link, el("span", "kf-dir-studio", entry.studio));

      const desc = el("p", "kf-dir-desc", `${entry.summary} \u00b7 ${entry.path}`);
      main.append(heading, desc);

      const meta = el("div", "kf-dir-meta");
      const badges = el("div", "kf-badge-group");
      badges.append(
        makeBadge(entry.section_label, entry.section),
        entry.status === "active"
          ? makeBadge("Active", "active", "Loaded in config.yml")
          : makeBadge("Commented", "commented", "Folder is commented out in config.yml")
      );
      meta.appendChild(badges);

      li.append(main, meta);
      return li;
    }

    function applyFilters() {
      const rawQuery = (searchEl?.value || "").trim().toLowerCase();
      const tokens = rawQuery ? rawQuery.split(/\s+/) : [];
      const studio = studioEl?.value || "all";
      const status = statusEl?.value || "all";

      const matched = entries.filter((entry) => {
        if (activeSection !== "all" && entry.section !== activeSection) return false;
        if (studio !== "all" && entry.studio !== studio) return false;
        if (status !== "all" && entry.status !== status) return false;
        if (tokens.length > 0 && !tokens.every((t) => entry.search.includes(t))) return false;
        return true;
      });

      const visibleSlice = showAll ? matched : matched.slice(0, PAGE_SIZE);
      const frag = document.createDocumentFragment();
      for (const entry of visibleSlice) {
        frag.appendChild(buildItem(entry));
      }
      listEl.replaceChildren(frag);

      const hasMatches = matched.length > 0;
      listEl.hidden = !hasMatches;
      if (emptyEl) emptyEl.hidden = hasMatches;

      if (countEl) {
        countEl.textContent =
          matched.length === entries.length
            ? `${matched.length} entries`
            : `${matched.length} of ${entries.length}`;
      }

      if (moreWrap && moreBtn) {
        const hiddenCount = matched.length - visibleSlice.length;
        moreWrap.hidden = hiddenCount <= 0;
        if (hiddenCount > 0) {
          moreBtn.textContent = `Show all ${matched.length} matching entries (+${hiddenCount})`;
        }
      }
    }

    for (const chip of chips) {
      chip.addEventListener("click", () => {
        activeSection = chip.dataset.kfFilter || "all";
        showAll = false;
        for (const c of chips) {
          const isSelected = c === chip;
          c.classList.toggle("is-active", isSelected);
          c.setAttribute("aria-pressed", String(isSelected));
        }
        applyFilters();
      });
    }

    searchEl?.addEventListener("input", () => {
      showAll = false;
      applyFilters();
    });
    studioEl?.addEventListener("change", () => {
      showAll = false;
      applyFilters();
    });
    statusEl?.addEventListener("change", () => {
      showAll = false;
      applyFilters();
    });
    moreBtn?.addEventListener("click", () => {
      showAll = true;
      applyFilters();
    });
    resetBtn?.addEventListener("click", () => {
      activeSection = "all";
      showAll = false;
      if (searchEl) searchEl.value = "";
      if (studioEl) studioEl.value = "all";
      if (statusEl) statusEl.value = "all";
      for (const c of chips) {
        const isAll = c.dataset.kfFilter === "all";
        c.classList.toggle("is-active", isAll);
        c.setAttribute("aria-pressed", String(isAll));
      }
      applyFilters();
      searchEl?.focus();
    });

    fetch(resolvedCatalogUrl)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        entries = Array.isArray(data.entries) ? data.entries : [];
        renderStats(data.stats || {});
        renderCategories(Array.isArray(data.categories) ? data.categories : []);
        renderStudios(Array.isArray(data.studios) ? data.studios : []);
        applyFilters();
      })
      .catch(() => {
        if (errorEl) errorEl.hidden = false;
        if (statsEl) statsEl.replaceChildren();
        listEl.hidden = true;
      });
  }

  if (typeof document$ !== "undefined" && document$.subscribe) {
    document$.subscribe(initDirectory);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initDirectory);
  } else {
    initDirectory();
  }
})();
