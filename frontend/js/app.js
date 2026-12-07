/* SmartCart AI Beauty & Cosmetics Frontend Application */

(() => {
  "use strict";

  const state = {
    token: localStorage.getItem("smartcart_token") || "",
    sessionId: localStorage.getItem("smartcart_session_id") || createSessionId(),
    user: null,
    meta: { brands: [], categories: [], total_products: 0 },
    filters: {
      q: "",
      brands: [],
      category: "",
      skin_type: "",
      min_price: "",
      max_price: "",
      min_rating: "",
      on_sale: false,
      sort: "featured",
      page: 1,
      per_page: 24,
    },
    products: [],
    pagination: { total: 0, page: 1, per_page: 24, total_pages: 1 },
    cart: { items: [], count: 0, subtotal: 0, savings: 0, estimated_shipping: 0, free_shipping_threshold: 50, amount_to_free_shipping: 50 },
    wishlist: { items: [], count: 0, ids: [] },
    adminData: null,
    adminProductsCache: [],
  };

  function createSessionId() {
    const id = `sc_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem("smartcart_session_id", id);
    return id;
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatPrice(val) {
    return `$${Number(val || 0).toFixed(2)}`;
  }

  function renderStars(rating) {
    const full = Math.round(Number(rating || 4.5));
    return "★".repeat(Math.min(5, Math.max(1, full))) + "☆".repeat(Math.max(0, 5 - full));
  }

  function formatAiMarkdown(text) {
    return escapeHtml(text)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\n/g, "<br>");
  }

  function showToast(message, isError = false) {
    const region = document.getElementById("toastRegion");
    const toast = document.createElement("div");
    toast.className = `toast${isError ? " error" : ""}`;
    toast.textContent = message;
    region.appendChild(toast);
    setTimeout(() => toast.remove(), 3400);
  }

  async function api(path, options = {}) {
    const headers = {
      "X-Session-Id": state.sessionId,
      ...(options.headers || {}),
    };
    if (options.body && !(options.body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
    }
    if (state.token) {
      headers.Authorization = `Bearer ${state.token}`;
    }

    const res = await fetch(path, { ...options, headers });
    const contentType = res.headers.get("content-type") || "";
    const payload = contentType.includes("application/json") ? await res.json() : await res.text();
    if (!res.ok) {
      throw new Error((payload && payload.error) || `Request failed (${res.status})`);
    }
    return payload;
  }

  /* Dialog Helpers (Modern <dialog> compliance + closedby fallback) */
  function setupDialogs() {
    document.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dlg = document.getElementById(btn.dataset.closeDialog);
        if (dlg && dlg.open) dlg.close();
      });
    });

    document.querySelectorAll("dialog").forEach((dlg) => {
      dlg.addEventListener("close", () => {
        dlg.returnValue = "";
      });
    });

    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (e, dialog) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      for (const dialog of document.querySelectorAll('dialog[closedby="any"]')) {
        let pressedOutside = false;
        dialog.addEventListener("pointerdown", (e) => {
          pressedOutside = outside(e, dialog);
        });
        dialog.addEventListener("pointerup", (e) => {
          if (pressedOutside && outside(e, dialog)) dialog.close();
        });
      }
    }
  }

  function openDialog(id) {
    const dlg = document.getElementById(id);
    if (dlg && !dlg.open) dlg.showModal();
  }

  function closeDialog(id) {
    const dlg = document.getElementById(id);
    if (dlg && dlg.open) dlg.close();
  }

  /* Initialization */
  async function init() {
    setupDialogs();
    bindStaticEvents();
    await restoreAuth();
    await Promise.all([loadMetadata(), loadCart(), loadWishlist(), loadAiHistory()]);
    await loadProducts();
  }

  async function restoreAuth() {
    if (!state.token) {
      updateAuthUi();
      return;
    }
    try {
      const data = await api("/api/auth/me");
      state.user = data.user;
    } catch {
      state.token = "";
      state.user = null;
      localStorage.removeItem("smartcart_token");
    }
    updateAuthUi();
  }

  function updateAuthUi() {
    const label = document.getElementById("accountBtnLabel");
    const adminBtn = document.getElementById("toggleAdminViewBtn");
    if (state.user) {
      label.textContent = state.user.name.split(" ")[0];
      if (state.user.role === "admin") {
        adminBtn.classList.remove("hidden");
      } else {
        adminBtn.classList.add("hidden");
        showStorefrontView();
      }
    } else {
      label.textContent = "Sign In";
      adminBtn.classList.add("hidden");
      showStorefrontView();
    }
  }

  /* Metadata & Brands Strip */
  async function loadMetadata() {
    const meta = await api("/api/products/meta");
    state.meta = meta;
    document.getElementById("heroProductCount").textContent = meta.total_products;
    document.getElementById("heroBrandCount").textContent = meta.brands.length;
    document.getElementById("announcementCount").textContent = `${meta.total_products} Curated Beauty Essentials`;
    renderFilterControls();
    renderBrandsRail();
  }

  function renderBrandsRail() {
    const rail = document.getElementById("brandsRail");
    rail.innerHTML = state.meta.brands
      .map((b) => {
        const active = state.filters.brands.includes(b.brand) ? "active" : "";
        return `
          <button type="button" class="brand-pill-card ${active}" data-rail-brand="${escapeHtml(b.brand)}">
            <span class="brand-pill-left">
              <span class="brand-dot" style="background:${escapeHtml(b.accent_color || "#9E324C")}"></span>
              <span class="brand-pill-name">${escapeHtml(b.brand)}</span>
            </span>
            <span class="brand-pill-count">${b.count}</span>
          </button>
        `;
      })
      .join("");

    rail.querySelectorAll("[data-rail-brand]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const brand = btn.dataset.railBrand;
        state.filters.brands =
          state.filters.brands.length === 1 && state.filters.brands[0] === brand ? [] : [brand];
        state.filters.page = 1;
        syncBrandCheckboxes();
        renderBrandsRail();
        loadProducts();
        document.getElementById("catalogSection").scrollIntoView({ behavior: "smooth" });
      });
    });
  }

  function renderFilterControls() {
    const catWrap = document.getElementById("filterCategories");
    const allCount = state.meta.total_products;
    const catButtons = [
      { category: "", count: allCount, label: "All Categories" },
      ...state.meta.categories.map((c) => ({ ...c, label: c.category })),
    ];

    catWrap.innerHTML = catButtons
      .map(
        (c) => `
      <button type="button" class="cat-filter-btn ${state.filters.category === c.category ? "active" : ""}" data-filter-cat="${escapeHtml(c.category)}">
        <span>${escapeHtml(c.label)}</span>
        <span class="check-row-count">${c.count}</span>
      </button>
    `
      )
      .join("");

    catWrap.querySelectorAll("[data-filter-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.filters.category = btn.dataset.filterCat;
        state.filters.page = 1;
        syncTopNavActive();
        renderFilterControls();
        loadProducts();
      });
    });

    const brandWrap = document.getElementById("filterBrands");
    brandWrap.innerHTML = state.meta.brands
      .map(
        (b) => `
      <label class="check-row">
        <input type="checkbox" value="${escapeHtml(b.brand)}" ${state.filters.brands.includes(b.brand) ? "checked" : ""}>
        <span>${escapeHtml(b.brand)}</span>
        <span class="check-row-count">${b.count}</span>
      </label>
    `
      )
      .join("");

    brandWrap.querySelectorAll('input[type="checkbox"]').forEach((cb) => {
      cb.addEventListener("change", () => {
        state.filters.brands = Array.from(
          brandWrap.querySelectorAll('input[type="checkbox"]:checked')
        ).map((el) => el.value);
        state.filters.page = 1;
        renderBrandsRail();
        loadProducts();
      });
    });
  }

  function syncBrandCheckboxes() {
    document
      .querySelectorAll('#filterBrands input[type="checkbox"]')
      .forEach((cb) => {
        cb.checked = state.filters.brands.includes(cb.value);
      });
  }

  function syncTopNavActive() {
    document.querySelectorAll("#topCategoryLinks .nav-cat").forEach((btn) => {
      if (btn.dataset.sale === "true") {
        btn.classList.toggle("active", Boolean(state.filters.on_sale));
      } else {
        btn.classList.toggle(
          "active",
          !state.filters.on_sale && (btn.dataset.category || "") === state.filters.category
        );
      }
    });
  }

  /* Product Fetching & Grid Rendering */
  async function loadProducts() {
    const params = new URLSearchParams();
    const f = state.filters;
    if (f.q) params.set("q", f.q);
    if (f.brands.length) params.set("brand", f.brands.join(","));
    if (f.category) params.set("category", f.category);
    if (f.skin_type) params.set("skin_type", f.skin_type);
    if (f.min_price !== "") params.set("min_price", f.min_price);
    if (f.max_price !== "") params.set("max_price", f.max_price);
    if (f.min_rating) params.set("min_rating", f.min_rating);
    if (f.on_sale) params.set("on_sale", "true");
    params.set("sort", f.sort);
    params.set("page", String(f.page));
    params.set("per_page", String(f.per_page));

    const grid = document.getElementById("productGrid");
    grid.innerHTML = `<p class="results-summary">Loading beauty collection...</p>`;

    try {
      const data = await api(`/api/products?${params.toString()}`);
      state.products = data.products;
      state.pagination = data.pagination;
      renderProducts();
      renderPagination();
      renderActiveChips();
    } catch (err) {
      grid.innerHTML = `<p class="results-summary">Could not load products: ${escapeHtml(err.message)}</p>`;
    }
  }

  function renderProducts() {
    const grid = document.getElementById("productGrid");
    const summary = document.getElementById("resultsSummary");
    const { total, page, per_page } = state.pagination;

    if (total === 0) {
      summary.textContent = "No matching products found";
      grid.innerHTML = `
        <div class="admin-card" style="grid-column:1/-1;text-align:center;padding:2.5rem;">
          <h3>No Beauty Formulas Matched Your Filters</h3>
          <p>Try clearing a brand or price filter, or ask our AI Beauty Concierge for personalized matches.</p>
          <button type="button" class="btn btn-primary" id="emptyResetBtn">Reset All Filters</button>
        </div>
      `;
      document.getElementById("emptyResetBtn").addEventListener("click", resetAllFilters);
      return;
    }

    const start = (page - 1) * per_page + 1;
    const end = Math.min(total, page * per_page);
    summary.textContent = `Showing ${start}–${end} of ${total} products`;

    grid.innerHTML = state.products
      .map((p) => {
        const isWish = state.wishlist.ids.includes(p.id);
        return `
          <article class="product-card" data-product-id="${p.id}">
            <div class="product-media">
              <img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.brand)} ${escapeHtml(p.name)}" loading="lazy" data-open-product="${p.id}">
              <div class="media-badges">
                ${p.discount_percent > 0 ? `<span class="pill-discount">-${p.discount_percent}%</span>` : ""}
                ${p.is_bestseller ? `<span class="pill-bestseller">Bestseller</span>` : ""}
              </div>
              <button type="button" class="wish-float-btn ${isWish ? "active" : ""}" data-toggle-wish="${p.id}" aria-label="Toggle wishlist for ${escapeHtml(p.name)}">
                ${isWish ? "♥" : "♡"}
              </button>
            </div>
            <div class="product-body">
              <span class="product-brand">${escapeHtml(p.brand)}</span>
              <h3 class="product-title" data-open-product="${p.id}">${escapeHtml(p.name)}</h3>
              <span class="product-meta">${escapeHtml(p.subcategory)} • ${escapeHtml(p.shade_or_size)}</span>
              <div class="product-rating">
                <span class="stars" aria-hidden="true">${renderStars(p.rating)}</span>
                <span>${Number(p.rating).toFixed(1)} (${p.review_count})</span>
              </div>
              <div class="product-price-row">
                <span class="price-now">${formatPrice(p.price)}</span>
                ${p.discount_percent > 0 ? `<span class="price-was">${formatPrice(p.original_price)}</span>` : ""}
              </div>
              <div class="product-card-actions">
                <button type="button" class="btn btn-primary" data-add-cart="${p.id}" ${p.stock <= 0 ? "disabled" : ""}>
                  ${p.stock > 0 ? "Add to Bag" : "Sold Out"}
                </button>
                <button type="button" class="btn btn-secondary btn-sm" data-open-product="${p.id}">Details</button>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll("[data-open-product]").forEach((el) => {
      el.addEventListener("click", () => openProductDetail(Number(el.dataset.openProduct)));
    });
    grid.querySelectorAll("[data-add-cart]").forEach((btn) => {
      btn.addEventListener("click", () => addToCart(Number(btn.dataset.addCart), 1));
    });
    grid.querySelectorAll("[data-toggle-wish]").forEach((btn) => {
      btn.addEventListener("click", () => toggleWishlist(Number(btn.dataset.toggleWish)));
    });
  }

  function renderPagination() {
    const bar = document.getElementById("paginationBar");
    const { page, total_pages } = state.pagination;
    if (total_pages <= 1) {
      bar.innerHTML = "";
      return;
    }

    const pages = [];
    for (let i = 1; i <= total_pages; i++) {
      if (i === 1 || i === total_pages || Math.abs(i - page) <= 2) {
        pages.push(i);
      } else if (pages[pages.length - 1] !== "...") {
        pages.push("...");
      }
    }

    bar.innerHTML = `
      <button type="button" class="page-btn" ${page <= 1 ? "disabled" : ""} data-page="${page - 1}">Prev</button>
      ${pages
        .map((p) =>
          p === "..."
            ? `<span style="padding-inline:4px">…</span>`
            : `<button type="button" class="page-btn ${p === page ? "active" : ""}" data-page="${p}">${p}</button>`
        )
        .join("")}
      <button type="button" class="page-btn" ${page >= total_pages ? "disabled" : ""} data-page="${page + 1}">Next</button>
    `;

    bar.querySelectorAll("[data-page]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.filters.page = Number(btn.dataset.page);
        loadProducts();
        document.getElementById("catalogSection").scrollIntoView({ behavior: "smooth" });
      });
    });
  }

  function renderActiveChips() {
    const wrap = document.getElementById("activeFilterChips");
    const chips = [];
    const f = state.filters;

    if (f.q) chips.push({ key: "q", label: `Search: "${f.q}"` });
    if (f.category) chips.push({ key: "category", label: `Category: ${f.category}` });
    f.brands.forEach((b) => chips.push({ key: `brand:${b}`, label: `Brand: ${b}` }));
    if (f.skin_type) chips.push({ key: "skin_type", label: `Skin: ${f.skin_type}` });
    if (f.min_price !== "") chips.push({ key: "min_price", label: `Min $${f.min_price}` });
    if (f.max_price !== "") chips.push({ key: "max_price", label: `Max $${f.max_price}` });
    if (f.min_rating) chips.push({ key: "min_rating", label: `${f.min_rating}★+` });
    if (f.on_sale) chips.push({ key: "on_sale", label: "Deals Only" });

    wrap.innerHTML = chips
      .map(
        (c) => `<button type="button" class="active-chip" data-clear-chip="${escapeHtml(c.key)}">${escapeHtml(c.label)} ✕</button>`
      )
      .join("");

    wrap.querySelectorAll("[data-clear-chip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.clearChip;
        if (key === "q") {
          state.filters.q = "";
          document.getElementById("searchInput").value = "";
        } else if (key === "category") {
          state.filters.category = "";
          syncTopNavActive();
          renderFilterControls();
        } else if (key.startsWith("brand:")) {
          const b = key.slice(6);
          state.filters.brands = state.filters.brands.filter((x) => x !== b);
          syncBrandCheckboxes();
          renderBrandsRail();
        } else if (key === "skin_type") {
          state.filters.skin_type = "";
          document.getElementById("skinTypeSelect").value = "";
        } else if (key === "min_price") {
          state.filters.min_price = "";
          document.getElementById("minPriceInput").value = "";
        } else if (key === "max_price") {
          state.filters.max_price = "";
          document.getElementById("maxPriceInput").value = "";
        } else if (key === "min_rating") {
          state.filters.min_rating = "";
          document.getElementById("minRatingSelect").value = "";
        } else if (key === "on_sale") {
          state.filters.on_sale = false;
          document.getElementById("onSaleCheckbox").checked = false;
          syncTopNavActive();
        }
        state.filters.page = 1;
        loadProducts();
      });
    });
  }

  function resetAllFilters() {
    state.filters = {
      ...state.filters,
      q: "",
      brands: [],
      category: "",
      skin_type: "",
      min_price: "",
      max_price: "",
      min_rating: "",
      on_sale: false,
      page: 1,
    };
    document.getElementById("searchInput").value = "";
    document.getElementById("minPriceInput").value = "";
    document.getElementById("maxPriceInput").value = "";
    document.getElementById("skinTypeSelect").value = "";
    document.getElementById("minRatingSelect").value = "";
    document.getElementById("onSaleCheckbox").checked = false;
    syncTopNavActive();
    renderFilterControls();
    renderBrandsRail();
    loadProducts();
  }

  /* Product Details & Reviews */
  async function openProductDetail(productId) {
    const body = document.getElementById("productDialogBody");
    body.innerHTML = "<p>Loading product details...</p>";
    openDialog("productDialog");

    try {
      const data = await api(`/api/products/${productId}`);
      const p = data.product;
      const isWish = state.wishlist.ids.includes(p.id);
      const savings = p.discount_percent > 0 ? (p.original_price - p.price).toFixed(2) : null;

      body.innerHTML = `
        <div class="pd-layout">
          <img class="pd-image" src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}">
          <div class="pd-info">
            <span class="product-brand">${escapeHtml(p.brand)} • SKU ${escapeHtml(p.sku)}</span>
            <h1 id="pdTitle">${escapeHtml(p.name)}</h1>
            <div class="product-rating">
              <span class="stars">${renderStars(p.rating)}</span>
              <strong>${Number(p.rating).toFixed(1)}</strong>
              <span>(${p.review_count} verified reviews)</span>
            </div>
            <div class="product-price-row" style="margin-block:0.85rem;">
              <span class="price-now" style="font-size:1.55rem;">${formatPrice(p.price)}</span>
              ${p.discount_percent > 0 ? `<span class="price-was">${formatPrice(p.original_price)}</span>` : ""}
              ${savings ? `<span class="pill-discount">Save $${savings} (${p.discount_percent}% Off)</span>` : ""}
            </div>
            <p>${escapeHtml(p.description)}</p>
            <div class="pd-tags">
              <span class="pd-tag">Category: ${escapeHtml(p.category)} / ${escapeHtml(p.subcategory)}</span>
              <span class="pd-tag">Size/Shade: ${escapeHtml(p.shade_or_size)}</span>
              <span class="pd-tag">Skin Type: ${escapeHtml(p.skin_type)}</span>
              <span class="pd-tag">Concerns: ${escapeHtml(p.concerns)}</span>
              <span class="pd-tag">${p.stock > 0 ? `${p.stock} in stock` : "Out of stock"}</span>
            </div>
            <p style="font-size:0.86rem;color:var(--ink-secondary);">
              <strong>Key Ingredients:</strong> ${escapeHtml(p.ingredients)}
            </p>
            <div class="pd-actions">
              <div class="qty-controls">
                <button type="button" id="pdQtyMinus">-</button>
                <span id="pdQtyVal">1</span>
                <button type="button" id="pdQtyPlus">+</button>
              </div>
              <button type="button" class="btn btn-primary" id="pdAddCartBtn" ${p.stock <= 0 ? "disabled" : ""}>
                Add to Bag
              </button>
              <button type="button" class="btn btn-secondary" id="pdWishBtn">
                ${isWish ? "♥ Saved" : "♡ Wishlist"}
              </button>
              <button type="button" class="btn btn-secondary" id="pdAskAiBtn">
                ✨ Ask AI About This
              </button>
            </div>
          </div>
        </div>

        <div class="pd-reviews">
          <h3>Customer Reviews</h3>
          <div id="pdReviewsList">
            ${
              data.reviews.length
                ? data.reviews
                    .map(
                      (r) => `
                <div class="review-card">
                  <div style="display:flex;justify-content:space-between;gap:1rem;">
                    <strong>${escapeHtml(r.title)}</strong>
                    <span class="stars">${renderStars(r.rating)}</span>
                  </div>
                  <p style="margin:0.35rem 0;font-size:0.88rem;">${escapeHtml(r.comment)}</p>
                  <small style="color:var(--ink-muted);">By ${escapeHtml(r.author_name)}</small>
                </div>`
                    )
                    .join("")
                : `<p style="color:var(--ink-muted);font-size:0.88rem;">Be the first to review this formula.</p>`
            }
          </div>

          <form id="pdReviewForm" class="stack-form" style="margin-top:1rem;">
            <h4>Write a Review</h4>
            <div class="form-row-2">
              <label>Rating
                <select id="revRating">
                  <option value="5">5 Stars — Obsessed</option>
                  <option value="4">4 Stars — Love it</option>
                  <option value="3">3 Stars — Good</option>
                  <option value="2">2 Stars — Fair</option>
                  <option value="1">1 Star — Not for me</option>
                </select>
              </label>
              <label>Headline *<input type="text" id="revTitle" placeholder="Sum up your experience" required></label>
            </div>
            <label>Your Review *<textarea id="revComment" rows="2" placeholder="How did it feel on your skin?" required></textarea></label>
            <div>
              <button type="submit" class="btn btn-secondary btn-sm">Post Review</button>
            </div>
          </form>
        </div>
      `;

      let qty = 1;
      const qtySpan = document.getElementById("pdQtyVal");
      document.getElementById("pdQtyMinus").addEventListener("click", () => {
        qty = Math.max(1, qty - 1);
        qtySpan.textContent = String(qty);
      });
      document.getElementById("pdQtyPlus").addEventListener("click", () => {
        qty = Math.min(p.stock, qty + 1);
        qtySpan.textContent = String(qty);
      });
      document.getElementById("pdAddCartBtn").addEventListener("click", async () => {
        await addToCart(p.id, qty);
      });
      document.getElementById("pdWishBtn").addEventListener("click", async (e) => {
        const res = await toggleWishlist(p.id);
        e.currentTarget.textContent = res.wishlisted ? "♥ Saved" : "♡ Wishlist";
      });
      document.getElementById("pdAskAiBtn").addEventListener("click", () => {
        closeDialog("productDialog");
        openDialog("aiDialog");
        sendAiMessage(`Tell me how to use ${p.brand} ${p.name} and what pairs well with it.`, p.id);
      });
      document.getElementById("pdReviewForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!state.user) {
          showToast("Please sign in to post a verified review.", true);
          openAuthDialog();
          return;
        }
        try {
          await api(`/api/products/${p.id}/reviews`, {
            method: "POST",
            body: JSON.stringify({
              rating: Number(document.getElementById("revRating").value),
              title: document.getElementById("revTitle").value,
              comment: document.getElementById("revComment").value,
            }),
          });
          showToast("Thank you! Your review has been published.");
          openProductDetail(p.id);
          loadProducts();
        } catch (err) {
          showToast(err.message, true);
        }
      });
    } catch (err) {
      body.innerHTML = `<p>${escapeHtml(err.message)}</p>`;
    }
  }

  /* Shopping Cart */
  async function loadCart() {
    try {
      state.cart = await api("/api/cart");
      renderCartUi();
    } catch {
      // ignore initial error
    }
  }

  async function addToCart(productId, quantity = 1) {
    try {
      state.cart = await api("/api/cart", {
        method: "POST",
        body: JSON.stringify({ product_id: productId, quantity }),
      });
      renderCartUi();
      showToast("Added to your shopping bag.");
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function updateCartQty(productId, quantity) {
    try {
      state.cart = await api(`/api/cart/${productId}`, {
        method: "PUT",
        body: JSON.stringify({ quantity }),
      });
      renderCartUi();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderCartUi() {
    document.getElementById("cartBadge").textContent = String(state.cart.count || 0);
    const prog = document.getElementById("shippingProgress");
    const itemsWrap = document.getElementById("cartItemsContainer");
    const footer = document.getElementById("cartFooter");

    const pct = Math.min(100, Math.round((state.cart.subtotal / state.cart.free_shipping_threshold) * 100));
    prog.innerHTML =
      state.cart.amount_to_free_shipping > 0
        ? `Add <strong>${formatPrice(state.cart.amount_to_free_shipping)}</strong> more for complimentary Standard Shipping
           <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>`
        : `<strong>✓ You unlocked complimentary Standard Shipping!</strong>
           <div class="progress-track"><div class="progress-fill" style="width:100%"></div></div>`;

    if (!state.cart.items.length) {
      itemsWrap.innerHTML = `<p style="color:var(--ink-muted);text-align:center;margin-top:2rem;">Your beauty bag is currently empty.</p>`;
      footer.innerHTML = "";
      return;
    }

    itemsWrap.innerHTML = state.cart.items
      .map(
        (item) => `
      <div class="bag-item">
        <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}">
        <div>
          <span class="product-brand">${escapeHtml(item.brand)}</span>
          <div style="font-weight:700;font-size:0.9rem;">${escapeHtml(item.name)}</div>
          <div style="font-size:0.78rem;color:var(--ink-muted);margin-bottom:0.45rem;">${escapeHtml(item.shade_or_size)} • ${formatPrice(item.price)} each</div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:0.5rem;">
            <div class="qty-controls">
              <button type="button" data-cart-dec="${item.id}" data-qty="${item.quantity - 1}">-</button>
              <span>${item.quantity}</span>
              <button type="button" data-cart-inc="${item.id}" data-qty="${item.quantity + 1}">+</button>
            </div>
            <strong>${formatPrice(item.line_total)}</strong>
            <button type="button" class="link-btn" data-cart-rem="${item.id}">Remove</button>
          </div>
        </div>
      </div>
    `
      )
      .join("");

    itemsWrap.querySelectorAll("[data-cart-dec],[data-cart-inc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = Number(btn.dataset.cartDec || btn.dataset.cartInc);
        updateCartQty(pid, Number(btn.dataset.qty));
      });
    });
    itemsWrap.querySelectorAll("[data-cart-rem]").forEach((btn) => {
      btn.addEventListener("click", () => updateCartQty(Number(btn.dataset.cartRem), 0));
    });

    footer.innerHTML = `
      <div style="display:grid;gap:0.35rem;margin-bottom:0.9rem;font-size:0.9rem;">
        <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><strong>${formatPrice(state.cart.subtotal)}</strong></div>
        ${state.cart.savings > 0 ? `<div style="display:flex;justify-content:space-between;color:var(--success);"><span>Discount Savings</span><strong>-${formatPrice(state.cart.savings)}</strong></div>` : ""}
        <div style="display:flex;justify-content:space-between;"><span>Est. Shipping</span><strong>${state.cart.estimated_shipping === 0 ? "FREE" : formatPrice(state.cart.estimated_shipping)}</strong></div>
      </div>
      <button type="button" class="btn btn-primary" style="inline-size:100%;" id="proceedCheckoutBtn">Proceed to Checkout</button>
    `;
    document.getElementById("proceedCheckoutBtn").addEventListener("click", () => {
      closeDialog("cartDialog");
      openCheckoutDialog();
    });
  }

  /* Wishlist */
  async function loadWishlist() {
    try {
      state.wishlist = await api("/api/wishlist");
      renderWishlistUi();
    } catch {
      // ignore
    }
  }

  async function toggleWishlist(productId) {
    try {
      const res = await api("/api/wishlist/toggle", {
        method: "POST",
        body: JSON.stringify({ product_id: productId }),
      });
      state.wishlist = { items: res.items, count: res.count, ids: res.ids };
      renderWishlistUi();
      renderProducts();
      showToast(res.wishlisted ? "Saved to your wishlist." : "Removed from wishlist.");
      return res;
    } catch (err) {
      showToast(err.message, true);
      return { wishlisted: false };
    }
  }

  function renderWishlistUi() {
    document.getElementById("wishlistBadge").textContent = String(state.wishlist.count || 0);
    const wrap = document.getElementById("wishlistItemsContainer");
    if (!state.wishlist.items.length) {
      wrap.innerHTML = `<p style="color:var(--ink-muted);text-align:center;margin-top:2rem;">No saved beauty items yet. Tap ♡ on any product to save it here.</p>`;
      return;
    }
    wrap.innerHTML = state.wishlist.items
      .map(
        (item) => `
      <div class="bag-item">
        <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}">
        <div>
          <span class="product-brand">${escapeHtml(item.brand)}</span>
          <div style="font-weight:700;font-size:0.9rem;">${escapeHtml(item.name)}</div>
          <div style="font-size:0.85rem;font-weight:700;margin-block:0.35rem;">${formatPrice(item.price)}</div>
          <div style="display:flex;gap:0.65rem;align-items:center;">
            <button type="button" class="btn btn-primary btn-sm" data-wish-move="${item.id}">Move to Bag</button>
            <button type="button" class="link-btn" data-wish-del="${item.id}">Remove</button>
          </div>
        </div>
      </div>
    `
      )
      .join("");

    wrap.querySelectorAll("[data-wish-move]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const pid = Number(btn.dataset.wishMove);
        await addToCart(pid, 1);
        await toggleWishlist(pid);
      });
    });
    wrap.querySelectorAll("[data-wish-del]").forEach((btn) => {
      btn.addEventListener("click", () => toggleWishlist(Number(btn.dataset.wishDel)));
    });
  }

  /* Auth, Profile & My Orders */
  async function openAuthDialog() {
    const body = document.getElementById("authDialogBody");
    if (!state.user) {
      body.innerHTML = `
        <h1 id="authDialogTitle" style="font-family:var(--font-display);margin-top:0;">Welcome to SmartCart AI</h1>
        <div class="tab-strip">
          <button type="button" class="tab-btn active" id="tabLoginBtn">Sign In</button>
          <button type="button" class="tab-btn" id="tabSignupBtn">Create Account</button>
        </div>

        <form id="loginForm" class="stack-form">
          <label>Email Address *<input type="email" id="loginEmail" required autofocus></label>
          <label>Password *<input type="password" id="loginPassword" required></label>
          <button type="submit" class="btn btn-primary">Sign In</button>
          <div style="display:flex;flex-wrap:wrap;gap:0.5rem;padding-top:0.4rem;">
            <button type="button" class="chip-btn" id="fillDemoCustomerBtn">Demo Customer (Sophia)</button>
            <button type="button" class="chip-btn" id="fillDemoAdminBtn">Demo Admin</button>
          </div>
        </form>

        <form id="signupForm" class="stack-form hidden">
          <label>Full Name *<input type="text" id="signupName" required></label>
          <label>Email Address *<input type="email" id="signupEmail" required></label>
          <label>Password (min 6 chars) *<input type="password" id="signupPassword" minlength="6" required></label>
          <label>Skin Profile
            <select id="signupSkin">
              <option value="Combination">Combination</option>
              <option value="Dry">Dry</option>
              <option value="Oily">Oily</option>
              <option value="Sensitive">Sensitive</option>
              <option value="Acne-Prone">Acne-Prone</option>
            </select>
          </label>
          <button type="submit" class="btn btn-primary">Create Account</button>
        </form>
      `;

      const loginForm = document.getElementById("loginForm");
      const signupForm = document.getElementById("signupForm");
      const tabLogin = document.getElementById("tabLoginBtn");
      const tabSignup = document.getElementById("tabSignupBtn");

      tabLogin.addEventListener("click", () => {
        tabLogin.classList.add("active");
        tabSignup.classList.remove("active");
        loginForm.classList.remove("hidden");
        signupForm.classList.add("hidden");
      });
      tabSignup.addEventListener("click", () => {
        tabSignup.classList.add("active");
        tabLogin.classList.remove("active");
        signupForm.classList.remove("hidden");
        loginForm.classList.add("hidden");
      });

      document.getElementById("fillDemoCustomerBtn").addEventListener("click", () => {
        document.getElementById("loginEmail").value = "sophia@smartcart.ai";
        document.getElementById("loginPassword").value = "Beauty@2026";
      });
      document.getElementById("fillDemoAdminBtn").addEventListener("click", () => {
        document.getElementById("loginEmail").value = "admin@smartcart.ai";
        document.getElementById("loginPassword").value = "Admin@2026";
      });

      loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          const data = await api("/api/auth/login", {
            method: "POST",
            body: JSON.stringify({
              email: document.getElementById("loginEmail").value,
              password: document.getElementById("loginPassword").value,
            }),
          });
          handleAuthSuccess(data);
        } catch (err) {
          showToast(err.message, true);
        }
      });

      signupForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          const data = await api("/api/auth/register", {
            method: "POST",
            body: JSON.stringify({
              name: document.getElementById("signupName").value,
              email: document.getElementById("signupEmail").value,
              password: document.getElementById("signupPassword").value,
              skin_profile: document.getElementById("signupSkin").value,
            }),
          });
          handleAuthSuccess(data);
        } catch (err) {
          showToast(err.message, true);
        }
      });

      openDialog("authDialog");
      return;
    }

    // Logged-in account + order history
    let ordersHtml = "<p>Loading orders...</p>";
    body.innerHTML = `<h1 id="authDialogTitle" style="font-family:var(--font-display);margin-top:0;">My Beauty Profile</h1>${ordersHtml}`;
    openDialog("authDialog");

    let orders = [];
    try {
      const ordRes = await api("/api/orders/my");
      orders = ordRes.orders || [];
    } catch {
      orders = [];
    }

    body.innerHTML = `
      <h1 id="authDialogTitle" style="font-family:var(--font-display);margin-top:0;">Hello, ${escapeHtml(state.user.name)}</h1>
      <p style="color:var(--ink-secondary);margin-top:-0.4rem;">
        ${escapeHtml(state.user.email)} • Role: <strong>${escapeHtml(state.user.role.toUpperCase())}</strong> • Skin: <strong>${escapeHtml(state.user.skin_profile)}</strong>
      </p>
      <div style="display:flex;flex-wrap:wrap;gap:0.65rem;margin-bottom:1.25rem;">
        ${state.user.role === "admin" ? `<button type="button" class="btn btn-primary btn-sm" id="accountOpenAdminBtn">Open Admin Dashboard</button>` : ""}
        <button type="button" class="btn btn-secondary btn-sm" id="logoutBtn">Sign Out</button>
      </div>
      <h3>Order History (${orders.length})</h3>
      <div style="display:grid;gap:0.75rem;">
        ${
          orders.length
            ? orders
                .map(
                  (o) => `
              <div class="review-card">
                <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
                  <strong>${escapeHtml(o.order_number)}</strong>
                  <span class="status-pill">${escapeHtml(o.status)}</span>
                </div>
                <div style="font-size:0.82rem;color:var(--ink-secondary);margin-block:0.3rem;">
                  Total: <strong>${formatPrice(o.total)}</strong> • ${o.items.length} item(s) • ${escapeHtml(o.created_at)}
                </div>
                <div style="font-size:0.8rem;color:var(--ink-muted);">
                  ${o.items.map((i) => `${escapeHtml(i.product_name)} ×${i.quantity}`).join(", ")}
                </div>
              </div>
            `
                )
                .join("")
            : `<p style="color:var(--ink-muted);">You haven't placed any orders yet.</p>`
        }
      </div>
    `;

    const admBtn = document.getElementById("accountOpenAdminBtn");
    if (admBtn) {
      admBtn.addEventListener("click", () => {
        closeDialog("authDialog");
        showAdminView();
      });
    }
    document.getElementById("logoutBtn").addEventListener("click", () => {
      state.token = "";
      state.user = null;
      localStorage.removeItem("smartcart_token");
      updateAuthUi();
      closeDialog("authDialog");
      loadCart();
      loadWishlist();
      showToast("Signed out.");
    });
  }

  async function handleAuthSuccess(data) {
    state.token = data.token;
    state.user = data.user;
    localStorage.setItem("smartcart_token", data.token);
    updateAuthUi();
    closeDialog("authDialog");
    await Promise.all([loadCart(), loadWishlist(), loadAiHistory()]);
    showToast(`Welcome, ${data.user.name}!`);
  }

  /* Checkout Flow */
  function openCheckoutDialog() {
    if (!state.cart.items.length) {
      showToast("Your bag is empty. Add products before checking out.", true);
      return;
    }

    const body = document.getElementById("checkoutDialogBody");
    let promoCode = "";
    let discountRate = 0;

    const renderSummary = () => {
      const subtotal = state.cart.subtotal;
      const discAmt = Number((subtotal * discountRate).toFixed(2));
      const shippingMethod = document.getElementById("coShipping")?.value || "Standard";
      const afterDisc = Math.max(0, subtotal - discAmt);
      const shippingCost = shippingMethod === "Express" ? 14.95 : afterDisc >= 50 ? 0 : 6.95;
      const total = afterDisc + shippingCost;

      document.getElementById("coSummaryBox").innerHTML = `
        <h3>Order Summary</h3>
        <div style="display:grid;gap:0.4rem;font-size:0.88rem;margin-bottom:0.85rem;">
          ${state.cart.items
            .map(
              (i) => `<div style="display:flex;justify-content:space-between;gap:0.5rem;">
                <span>${escapeHtml(i.name)} ×${i.quantity}</span>
                <strong>${formatPrice(i.line_total)}</strong>
              </div>`
            )
            .join("")}
        </div>
        <hr style="border:none;border-top:1px solid var(--border);margin-block:0.75rem;">
        <div style="display:grid;gap:0.35rem;font-size:0.9rem;">
          <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><span>${formatPrice(subtotal)}</span></div>
          ${discAmt > 0 ? `<div style="display:flex;justify-content:space-between;color:var(--success);"><span>Promo (${escapeHtml(promoCode)})</span><span>-${formatPrice(discAmt)}</span></div>` : ""}
          <div style="display:flex;justify-content:space-between;"><span>Shipping (${escapeHtml(shippingMethod)})</span><span>${shippingCost === 0 ? "FREE" : formatPrice(shippingCost)}</span></div>
          <div style="display:flex;justify-content:space-between;font-size:1.1rem;margin-top:0.35rem;"><strong>Total</strong><strong>${formatPrice(total)}</strong></div>
        </div>
      `;
    };

    body.innerHTML = `
      <h1 id="checkoutDialogTitle" style="font-family:var(--font-display);margin-top:0;">Secure Beauty Checkout</h1>
      <div class="pd-layout">
        <form id="checkoutForm" class="stack-form">
          <div class="form-row-2">
            <label>Full Name *<input type="text" id="coName" value="${escapeHtml(state.user?.name || "")}" required autofocus></label>
            <label>Email *<input type="email" id="coEmail" value="${escapeHtml(state.user?.email || "")}" required></label>
          </div>
          <label>Shipping Address *<input type="text" id="coAddress" placeholder="420 Madison Ave, Apt 8B" required></label>
          <div class="form-row-3">
            <label>City *<input type="text" id="coCity" placeholder="New York" required></label>
            <label>Postal Code *<input type="text" id="coPostal" placeholder="10017" required></label>
            <label>Country<input type="text" id="coCountry" value="United States"></label>
          </div>
          <div class="form-row-2">
            <label>Shipping Method
              <select id="coShipping">
                <option value="Standard">Standard (Free over $50)</option>
                <option value="Express">Express ($14.95)</option>
              </select>
            </label>
            <label>Payment Method
              <select id="coPayment">
                <option value="Credit Card">Credit / Debit Card</option>
                <option value="Digital Wallet">Apple Pay / Google Pay</option>
                <option value="Cash on Delivery">Cash on Delivery</option>
              </select>
            </label>
          </div>
          <div style="display:flex;gap:0.5rem;align-items:flex-end;">
            <label style="flex:1;">Promo Code (Try GLOW15 or WELCOME10)<input type="text" id="coPromoInput" placeholder="GLOW15"></label>
            <button type="button" class="btn btn-secondary" id="coApplyPromoBtn">Apply</button>
          </div>
          <button type="submit" class="btn btn-primary">Place Order</button>
        </form>
        <div class="admin-card" id="coSummaryBox"></div>
      </div>
    `;

    openDialog("checkoutDialog");
    renderSummary();

    document.getElementById("coShipping").addEventListener("change", renderSummary);
    document.getElementById("coApplyPromoBtn").addEventListener("click", async () => {
      const code = document.getElementById("coPromoInput").value.trim().toUpperCase();
      if (!code) return;
      try {
        const res = await api("/api/orders/validate-promo", {
          method: "POST",
          body: JSON.stringify({ code }),
        });
        promoCode = res.code;
        discountRate = res.discount_rate;
        renderSummary();
        showToast(`Promo ${res.code} applied (${res.percent}% off)!`);
      } catch (err) {
        promoCode = "";
        discountRate = 0;
        renderSummary();
        showToast(err.message, true);
      }
    });

    document.getElementById("checkoutForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await api("/api/orders", {
          method: "POST",
          body: JSON.stringify({
            customer_name: document.getElementById("coName").value,
            customer_email: document.getElementById("coEmail").value,
            shipping_address: document.getElementById("coAddress").value,
            city: document.getElementById("coCity").value,
            postal_code: document.getElementById("coPostal").value,
            country: document.getElementById("coCountry").value,
            shipping_method: document.getElementById("coShipping").value,
            payment_method: document.getElementById("coPayment").value,
            promo_code: promoCode,
          }),
        });
        const ord = res.order;
        await Promise.all([loadCart(), loadProducts()]);
        body.innerHTML = `
          <div style="text-align:center;padding:1.5rem 0.5rem;">
            <span class="mini-tag">Order Confirmed</span>
            <h1 id="checkoutDialogTitle" style="font-family:var(--font-display);margin:0.5rem 0;">Thank You, ${escapeHtml(ord.customer_name)}!</h1>
            <p>Order Number: <strong>${escapeHtml(ord.order_number)}</strong></p>
            <p style="color:var(--ink-secondary);">Total Charged: <strong>${formatPrice(ord.total)}</strong> • Status: <strong>${escapeHtml(ord.status)}</strong></p>
            <button type="button" class="btn btn-primary" data-done-checkout>Continue Shopping</button>
          </div>
        `;
        body.querySelector("[data-done-checkout]").addEventListener("click", () => closeDialog("checkoutDialog"));
        showToast(`Order ${ord.order_number} placed successfully!`);
      } catch (err) {
        showToast(err.message, true);
      }
    });
  }

  /* AI Beauty Assistant */
  async function loadAiHistory() {
    const wrap = document.getElementById("aiMessages");
    try {
      const data = await api("/api/ai/history");
      if (!data.history.length) {
        renderAiWelcome();
        return;
      }
      wrap.innerHTML = "";
      data.history.forEach((msg) => appendAiBubble(msg.role, msg.message, msg.recommended_products || []));
    } catch {
      renderAiWelcome();
    }
  }

  function renderAiWelcome() {
    const wrap = document.getElementById("aiMessages");
    wrap.innerHTML = `
      <div class="ai-bubble assistant">
        <strong>Welcome to Veloura AI Beauty Concierge!</strong><br>
        I'm connected directly to our <strong>264-product catalog</strong> across 12 iconic brands.
        Tell me your skin type, concerns, favorite brands, or budget—and I'll curate real products you can inspect or add straight to your bag.
      </div>
    `;
  }

  function appendAiBubble(role, text, products = [], provider = "") {
    const wrap = document.getElementById("aiMessages");
    const bubble = document.createElement("div");
    bubble.className = `ai-bubble ${role}`;
    bubble.innerHTML = `
      ${provider ? `<div style="font-size:0.7rem;color:var(--accent);font-weight:700;margin-bottom:0.25rem;">${escapeHtml(provider)}</div>` : ""}
      <div>${role === "assistant" ? formatAiMarkdown(text) : escapeHtml(text)}</div>
      ${
        products.length
          ? `<div class="ai-rec-list">
              ${products
                .map(
                  (p) => `
                <div class="ai-rec-card">
                  <img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}">
                  <div style="min-inline-size:0;">
                    <div style="font-size:0.7rem;color:var(--accent);font-weight:700;">${escapeHtml(p.brand)}</div>
                    <div style="font-size:0.82rem;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${escapeHtml(p.name)}</div>
                    <div style="font-size:0.78rem;color:var(--ink-secondary);">${formatPrice(p.price)} • ★ ${Number(p.rating).toFixed(1)}</div>
                  </div>
                  <div style="display:flex;flex-direction:column;gap:0.25rem;">
                    <button type="button" class="btn btn-primary btn-sm" data-ai-add="${p.id}">+ Bag</button>
                    <button type="button" class="btn btn-secondary btn-sm" data-ai-view="${p.id}">View</button>
                  </div>
                </div>`
                )
                .join("")}
            </div>`
          : ""
      }
    `;

    bubble.querySelectorAll("[data-ai-add]").forEach((btn) => {
      btn.addEventListener("click", () => addToCart(Number(btn.dataset.aiAdd), 1));
    });
    bubble.querySelectorAll("[data-ai-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        closeDialog("aiDialog");
        openProductDetail(Number(btn.dataset.aiView));
      });
    });

    wrap.appendChild(bubble);
    wrap.scrollTop = wrap.scrollHeight;
  }

  async function sendAiMessage(message, productId = null) {
    const trimmed = message.trim();
    if (!trimmed) return;
    appendAiBubble("user", trimmed);
    const sendBtn = document.getElementById("aiSendBtn");
    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    try {
      const res = await api("/api/ai/chat", {
        method: "POST",
        body: JSON.stringify({
          message: trimmed,
          product_id: productId,
          skin_profile: state.user?.skin_profile || "Combination",
        }),
      });
      appendAiBubble("assistant", res.reply, res.recommended_products || [], res.provider);
    } catch (err) {
      appendAiBubble("assistant", `Sorry, I ran into an issue: ${err.message}`);
    } finally {
      sendBtn.disabled = false;
      sendBtn.textContent = "Ask";
    }
  }

  /* Admin Dashboard */
  function showStorefrontView() {
    document.getElementById("storefrontMain").classList.remove("hidden");
    document.getElementById("adminSection").classList.add("hidden");
  }

  async function showAdminView() {
    if (!state.user || state.user.role !== "admin") {
      showToast("Admin privileges required.", true);
      return;
    }
    document.getElementById("storefrontMain").classList.add("hidden");
    document.getElementById("adminSection").classList.remove("hidden");
    await loadAdminDashboard();
  }

  async function loadAdminDashboard() {
    try {
      const [dash, prodRes] = await Promise.all([
        api("/api/admin/dashboard"),
        api("/api/products?per_page=60&sort=newest"),
      ]);
      state.adminData = dash;
      state.adminProductsCache = prodRes.products;
      renderAdminDashboard();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderAdminDashboard() {
    const d = state.adminData;
    const k = d.kpis;
    document.getElementById("adminKpis").innerHTML = `
      <div class="kpi-card"><span>Total Revenue</span><strong>${formatPrice(k.total_revenue)}</strong></div>
      <div class="kpi-card"><span>Active Orders</span><strong>${k.total_orders}</strong></div>
      <div class="kpi-card"><span>Catalog Products</span><strong>${k.total_products}</strong></div>
      <div class="kpi-card"><span>Beauty Brands</span><strong>${k.total_brands}</strong></div>
      <div class="kpi-card"><span>Low Stock Alerts</span><strong>${k.low_stock_count}</strong></div>
      <div class="kpi-card"><span>Avg Product Rating</span><strong>${k.avg_rating} ★</strong></div>
    `;

    const maxCat = Math.max(...d.category_stats.map((c) => c.product_count), 1);
    document.getElementById("adminCategoryChart").innerHTML = d.category_stats
      .map(
        (c) => `
      <div class="bar-row">
        <strong>${escapeHtml(c.category)}</strong>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round((c.product_count / maxCat) * 100)}%"></div></div>
        <span>${c.product_count} items</span>
      </div>
    `
      )
      .join("");

    const maxBrand = Math.max(...d.brand_stats.map((b) => b.product_count), 1);
    document.getElementById("adminBrandChart").innerHTML = d.brand_stats
      .slice(0, 6)
      .map(
        (b) => `
      <div class="bar-row">
        <strong>${escapeHtml(b.brand)}</strong>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round((b.product_count / maxBrand) * 100)}%"></div></div>
        <span>${b.product_count} (${b.avg_rating}★)</span>
      </div>
    `
      )
      .join("");

    renderAdminProductsTable();

    document.getElementById("adminOrdersBody").innerHTML = d.orders
      .map(
        (o) => `
      <tr>
        <td><strong>${escapeHtml(o.order_number)}</strong></td>
        <td>${escapeHtml(o.customer_name)}<br><small>${escapeHtml(o.customer_email)}</small></td>
        <td>${o.item_count}</td>
        <td>${escapeHtml(o.promo_code || "—")}</td>
        <td><strong>${formatPrice(o.total)}</strong></td>
        <td>${escapeHtml(o.created_at)}</td>
        <td>
          <select class="select-input" data-order-status="${o.id}">
            ${["Pending", "Processing", "Shipped", "Delivered", "Cancelled"]
              .map((st) => `<option value="${st}" ${o.status === st ? "selected" : ""}>${st}</option>`)
              .join("")}
          </select>
        </td>
      </tr>
    `
      )
      .join("");

    document.querySelectorAll("[data-order-status]").forEach((sel) => {
      sel.addEventListener("change", async () => {
        try {
          await api(`/api/admin/orders/${sel.dataset.orderStatus}/status`, {
            method: "PATCH",
            body: JSON.stringify({ status: sel.value }),
          });
          showToast(`Order status updated to ${sel.value}.`);
          loadAdminDashboard();
        } catch (err) {
          showToast(err.message, true);
        }
      });
    });

    document.getElementById("adminLowStockBody").innerHTML = d.low_stock_products
      .map(
        (p) => `<tr><td>${escapeHtml(p.sku)}</td><td>${escapeHtml(p.name)}</td><td>${escapeHtml(p.brand)}</td><td><strong>${p.stock}</strong></td></tr>`
      )
      .join("");

    document.getElementById("adminUsersBody").innerHTML = d.users
      .map(
        (u) => `<tr><td>${escapeHtml(u.name)}</td><td>${escapeHtml(u.email)}</td><td><span class="status-pill">${escapeHtml(u.role)}</span></td><td>${escapeHtml(u.skin_profile)}</td></tr>`
      )
      .join("");
  }

  function renderAdminProductsTable() {
    const q = (document.getElementById("adminProductSearch").value || "").trim().toLowerCase();
    const list = q
      ? state.adminProductsCache.filter(
          (p) =>
            p.name.toLowerCase().includes(q) ||
            p.brand.toLowerCase().includes(q) ||
            p.sku.toLowerCase().includes(q)
        )
      : state.adminProductsCache;

    document.getElementById("adminProductsBody").innerHTML = list
      .slice(0, 40)
      .map(
        (p) => `
      <tr>
        <td><code>${escapeHtml(p.sku)}</code></td>
        <td><strong>${escapeHtml(p.name)}</strong></td>
        <td>${escapeHtml(p.brand)}</td>
        <td>${escapeHtml(p.category)}</td>
        <td>${formatPrice(p.price)}</td>
        <td>${p.discount_percent}%</td>
        <td>${p.stock}</td>
        <td>
          <div style="display:flex;gap:0.4rem;">
            <button type="button" class="btn btn-secondary btn-sm" data-adm-edit="${p.id}">Edit</button>
            <button type="button" class="btn btn-danger btn-sm" data-adm-del="${p.id}">Delete</button>
          </div>
        </td>
      </tr>
    `
      )
      .join("");

    document.querySelectorAll("[data-adm-edit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = state.adminProductsCache.find((x) => x.id === Number(btn.dataset.admEdit));
        if (p) openAdminProductEditor(p);
      });
    });
    document.querySelectorAll("[data-adm-del]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this product from the catalog?")) return;
        try {
          await api(`/api/admin/products/${btn.dataset.admDel}`, { method: "DELETE" });
          showToast("Product deleted.");
          await Promise.all([loadAdminDashboard(), loadMetadata(), loadProducts()]);
        } catch (err) {
          showToast(err.message, true);
        }
      });
    });
  }

  function openAdminProductEditor(prod = null) {
    document.getElementById("adminProductDialogTitle").textContent = prod ? "Edit Product" : "Add New Beauty Product";
    document.getElementById("adminProdId").value = prod ? prod.id : "";
    document.getElementById("adminProdName").value = prod ? prod.name : "";
    document.getElementById("adminProdBrand").value = prod ? prod.brand : "Fenty Beauty";
    document.getElementById("adminProdCategory").value = prod ? prod.category : "Skincare";
    document.getElementById("adminProdSubcategory").value = prod ? prod.subcategory : "Serum";
    document.getElementById("adminProdPrice").value = prod ? prod.original_price : "38.00";
    document.getElementById("adminProdDiscount").value = prod ? prod.discount_percent : "0";
    document.getElementById("adminProdStock").value = prod ? prod.stock : "25";
    document.getElementById("adminProdSkinType").value = prod ? prod.skin_type : "All";
    document.getElementById("adminProdSize").value = prod ? prod.shade_or_size : "30 ml";
    document.getElementById("adminProdIngredients").value = prod ? prod.ingredients : "Hyaluronic Acid, Niacinamide";
    document.getElementById("adminProdDescription").value = prod ? prod.description : "";
    openDialog("adminProductDialog");
  }

  /* Event Bindings */
  function bindStaticEvents() {
    // Search debounce & form submit
    let searchTimer;
    const searchInput = document.getElementById("searchInput");
    searchInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.filters.q = searchInput.value.trim();
        state.filters.page = 1;
        loadProducts();
      }, 280);
    });
    document.getElementById("searchForm").addEventListener("submit", (e) => {
      e.preventDefault();
      state.filters.q = searchInput.value.trim();
      state.filters.page = 1;
      loadProducts();
      document.getElementById("catalogSection").scrollIntoView({ behavior: "smooth" });
    });

    // Top Category Nav
    document.querySelectorAll("#topCategoryLinks .nav-cat").forEach((btn) => {
      btn.addEventListener("click", () => {
        showStorefrontView();
        if (btn.dataset.sale === "true") {
          state.filters.on_sale = true;
          state.filters.category = "";
          document.getElementById("onSaleCheckbox").checked = true;
        } else {
          state.filters.on_sale = false;
          state.filters.category = btn.dataset.category || "";
          document.getElementById("onSaleCheckbox").checked = false;
        }
        state.filters.page = 1;
        syncTopNavActive();
        renderFilterControls();
        loadProducts();
        document.getElementById("catalogSection").scrollIntoView({ behavior: "smooth" });
      });
    });

    // Price, Skin Type, Rating, Sale, Sort
    const minPrice = document.getElementById("minPriceInput");
    const maxPrice = document.getElementById("maxPriceInput");
    const applyPrice = () => {
      state.filters.min_price = minPrice.value;
      state.filters.max_price = maxPrice.value;
      state.filters.page = 1;
      loadProducts();
    };
    minPrice.addEventListener("change", applyPrice);
    maxPrice.addEventListener("change", applyPrice);

    document.querySelectorAll(".price-presets [data-min]").forEach((btn) => {
      btn.addEventListener("click", () => {
        minPrice.value = btn.dataset.min;
        maxPrice.value = btn.dataset.max;
        applyPrice();
      });
    });

    document.getElementById("skinTypeSelect").addEventListener("change", (e) => {
      state.filters.skin_type = e.target.value;
      state.filters.page = 1;
      loadProducts();
    });
    document.getElementById("minRatingSelect").addEventListener("change", (e) => {
      state.filters.min_rating = e.target.value;
      state.filters.page = 1;
      loadProducts();
    });
    document.getElementById("onSaleCheckbox").addEventListener("change", (e) => {
      state.filters.on_sale = e.target.checked;
      state.filters.page = 1;
      syncTopNavActive();
      loadProducts();
    });
    document.getElementById("sortSelect").addEventListener("change", (e) => {
      state.filters.sort = e.target.value;
      state.filters.page = 1;
      loadProducts();
    });

    document.getElementById("clearAllFiltersBtn").addEventListener("click", resetAllFilters);
    document.getElementById("resetBrandStripBtn").addEventListener("click", () => {
      state.filters.brands = [];
      state.filters.page = 1;
      syncBrandCheckboxes();
      renderBrandsRail();
      loadProducts();
    });

    // Mobile filters drawer
    const panel = document.getElementById("filtersPanel");
    document.getElementById("openMobileFiltersBtn").addEventListener("click", () => panel.classList.add("open"));
    document.getElementById("closeMobileFiltersBtn").addEventListener("click", () => panel.classList.remove("open"));

    // Header & Footer dialog triggers
    document.getElementById("openCartBtn").addEventListener("click", () => openDialog("cartDialog"));
    document.getElementById("openWishlistBtn").addEventListener("click", () => openDialog("wishlistDialog"));
    document.getElementById("openAccountBtn").addEventListener("click", openAuthDialog);
    document.getElementById("footerAccountBtn").addEventListener("click", openAuthDialog);

    const openAi = () => openDialog("aiDialog");
    document.getElementById("openAiBtn").addEventListener("click", openAi);
    document.getElementById("heroAskAiBtn").addEventListener("click", openAi);
    document.getElementById("floatingAiBtn").addEventListener("click", openAi);
    document.getElementById("footerAiBtn").addEventListener("click", openAi);

    // AI Chat form & prompt chips
    document.getElementById("aiChatForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("aiMessageInput");
      const msg = input.value;
      input.value = "";
      sendAiMessage(msg);
    });
    document.querySelectorAll("#aiPromptChips [data-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => sendAiMessage(btn.dataset.prompt));
    });
    document.getElementById("clearAiChatBtn").addEventListener("click", async () => {
      await api("/api/ai/history", { method: "DELETE" });
      renderAiWelcome();
    });

    // Admin view & tabs
    document.getElementById("toggleAdminViewBtn").addEventListener("click", showAdminView);
    document.getElementById("backToStorefrontBtn").addEventListener("click", showStorefrontView);
    document.getElementById("logoHomeLink").addEventListener("click", showStorefrontView);
    document.getElementById("adminOpenAddProductBtn").addEventListener("click", () => openAdminProductEditor(null));
    document.getElementById("adminProductSearch").addEventListener("input", renderAdminProductsTable);

    document.querySelectorAll("[data-admin-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-admin-tab]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const tab = btn.dataset.adminTab;
        document.getElementById("adminTabProducts").classList.toggle("hidden", tab !== "products");
        document.getElementById("adminTabOrders").classList.toggle("hidden", tab !== "orders");
        document.getElementById("adminTabAlerts").classList.toggle("hidden", tab !== "alerts");
      });
    });

    document.getElementById("adminProductForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = document.getElementById("adminProdId").value;
      const payload = {
        name: document.getElementById("adminProdName").value,
        brand: document.getElementById("adminProdBrand").value,
        category: document.getElementById("adminProdCategory").value,
        subcategory: document.getElementById("adminProdSubcategory").value,
        original_price: Number(document.getElementById("adminProdPrice").value),
        discount_percent: Number(document.getElementById("adminProdDiscount").value || 0),
        stock: Number(document.getElementById("adminProdStock").value || 0),
        skin_type: document.getElementById("adminProdSkinType").value,
        shade_or_size: document.getElementById("adminProdSize").value,
        ingredients: document.getElementById("adminProdIngredients").value,
        description: document.getElementById("adminProdDescription").value,
      };
      try {
        if (id) {
          await api(`/api/admin/products/${id}`, { method: "PUT", body: JSON.stringify(payload) });
          showToast("Product updated.");
        } else {
          await api("/api/admin/products", { method: "POST", body: JSON.stringify(payload) });
          showToast("New product added to catalog.");
        }
        closeDialog("adminProductDialog");
        await Promise.all([loadAdminDashboard(), loadMetadata(), loadProducts()]);
      } catch (err) {
        showToast(err.message, true);
      }
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
