(function () {
  const TOKEN_KEY = "accessToken";
  const REFRESH_KEY = "refreshToken";
  const USER_KEY = "user";

  function getToken() {
    return localStorage.getItem(TOKEN_KEY);
  }

  async function apiFetch(url, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    };
    const token = getToken();
    if (token) headers.Authorization = `Bearer ${token}`;
    const response = await fetch(url, { ...options, headers });
    const text = await response.text();
    let data = {};
    try {
      data = text ? JSON.parse(text) : {};
    } catch (_) {
      data = { detail: text };
    }
    if (!response.ok) {
      const message = data.error || data.message || data.detail || "Erreur serveur";
      throw new Error(message);
    }
    return data;
  }

  function setError(form, message) {
    const node = form.querySelector("[data-form-error]");
    if (!node) return;
    node.textContent = message;
    node.classList.remove("hidden");
  }

  function setSuccess(form, message) {
    const node = form.querySelector("[data-form-success]");
    if (!node) return;
    node.textContent = message;
    node.classList.remove("hidden");
  }

  function bindAuthForms() {
    document.querySelectorAll("[data-auth-form]").forEach((form) => {
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        form.querySelector("[data-form-error]")?.classList.add("hidden");
        form.querySelector("[data-form-success]")?.classList.add("hidden");
        const kind = form.dataset.authForm;
        const button = form.querySelector("button[type=submit]");
        const original = button ? button.textContent : "";
        if (button) {
          button.disabled = true;
          button.textContent = "Veuillez patienter...";
        }
        try {
          if (kind === "login") {
            const payload = Object.fromEntries(new FormData(form).entries());
            const data = await apiFetch("/api/auth/login/", {
              method: "POST",
              body: JSON.stringify({ email: payload.login, password: payload.password }),
            });
            localStorage.setItem(TOKEN_KEY, data.tokens.access);
            localStorage.setItem(REFRESH_KEY, data.tokens.refresh);
            localStorage.setItem(USER_KEY, JSON.stringify(data.user));
            if (data.user.role === "ADMIN") window.location.href = "/admin/dashboard/";
            else if (data.user.role === "OWNER") window.location.href = "/owner/dashboard/";
            else setError(form, "Accès refusé.");
          }
          if (kind === "forgot") {
            const payload = Object.fromEntries(new FormData(form).entries());
            const data = await apiFetch("/api/auth/forgot-password/", {
              method: "POST",
              body: JSON.stringify(payload),
            });
            sessionStorage.setItem("resetEmail", payload.email);
            sessionStorage.setItem("resetUserId", String(data.user_id));
            setSuccess(form, "Code envoyé. Redirection...");
            window.setTimeout(() => (window.location.href = "/auth/verify-otp/"), 900);
          }
          if (kind === "otp") {
            const otp = Array.from(form.querySelectorAll(".otp-input")).map((input) => input.value).join("");
            const userId = sessionStorage.getItem("resetUserId");
            if (!userId || otp.length !== 6) throw new Error("Veuillez saisir les 6 chiffres du code");
            const data = await apiFetch("/api/auth/verify-otp/", {
              method: "POST",
              body: JSON.stringify({ user_id: Number(userId), otp }),
            });
            sessionStorage.setItem("resetToken", data.reset_token);
            window.location.href = "/auth/reset-password/";
          }
          if (kind === "reset") {
            const payload = Object.fromEntries(new FormData(form).entries());
            const userId = sessionStorage.getItem("resetUserId");
            const resetToken = sessionStorage.getItem("resetToken");
            if (!userId || !resetToken) throw new Error("Session expirée. Recommencez la procédure.");
            if (payload.password !== payload.confirm_password) throw new Error("Les mots de passe ne correspondent pas");
            await apiFetch("/api/auth/reset-password/", {
              method: "POST",
              body: JSON.stringify({
                user_id: Number(userId),
                reset_token: resetToken,
                new_password: payload.password,
                confirm_password: payload.confirm_password,
              }),
            });
            sessionStorage.clear();
            window.location.href = "/auth/login/";
          }
        } catch (error) {
          setError(form, error.message);
        } finally {
          if (button) {
            button.disabled = false;
            button.textContent = original;
          }
        }
      });
    });

    const otpInputs = Array.from(document.querySelectorAll(".otp-input"));
    otpInputs.forEach((input, index) => {
      input.addEventListener("input", () => {
        input.value = input.value.replace(/\D/g, "").slice(0, 1);
        if (input.value && otpInputs[index + 1]) otpInputs[index + 1].focus();
      });
      input.addEventListener("keydown", (event) => {
        if (event.key === "Backspace" && !input.value && otpInputs[index - 1]) otpInputs[index - 1].focus();
      });
    });
  }

  function normalizeList(data) {
    if (Array.isArray(data)) return data;
    if (Array.isArray(data.results)) return data.results;
    if (Array.isArray(data.data)) return data.data;
    return [];
  }

  function esc(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function money(value) {
    if (value === undefined || value === null || value === "") return "0 FC";
    if (typeof value === "string" && value.includes("FC")) return value;
    return `${Number(value || 0).toLocaleString("fr-FR")} FC`;
  }

  function statusBadge(status) {
    const text = String(status || "N/A").replaceAll("_", " ");
    const upper = text.toUpperCase();
    const cls = upper.includes("COMPLETE") || upper.includes("ACTIVE") || upper.includes("PAID")
      ? "bg-green-50 text-green-700"
      : upper.includes("CANCEL") || upper.includes("FAILED") || upper.includes("SOS")
        ? "bg-red-50 text-red-700"
        : "bg-neutral-100 text-neutral-700";
    return `<span class="badge ${cls}">${text}</span>`;
  }

  function card(title, value, icon, hint = "") {
    return `<article class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
      <div class="flex items-start justify-between gap-3">
        <div><p class="text-sm font-medium text-muted">${title}</p><p class="mt-2 text-2xl font-black">${value}</p>${hint ? `<p class="mt-1 text-xs text-muted">${hint}</p>` : ""}</div>
        <i data-lucide="${icon}" class="h-5 w-5 text-primary"></i>
      </div>
    </article>`;
  }

  function table(headers, rows) {
    return `<div class="overflow-x-auto rounded-lg border border-neutral-200 bg-white shadow-sm">
      <table class="data-table">
        <thead class="bg-neutral-50"><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
        <tbody>${rows.length ? rows.join("") : `<tr><td colspan="${headers.length}" class="text-center text-muted">Aucune donnée disponible</td></tr>`}</tbody>
      </table>
    </div>`;
  }

  function filtersHtml(filters = []) {
    if (!filters.length) return "";
    return `<section class="rounded-lg border border-neutral-200 bg-white p-4 shadow-sm">
      <div class="grid gap-3 md:grid-cols-${Math.min(filters.length, 4)}">
        ${filters.map((filter) => filter).join("")}
      </div>
    </section>`;
  }

  function searchInput(placeholder = "Rechercher...") {
    return `<label class="block text-sm font-medium text-neutral-700">Recherche
      <input data-filter-search class="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm outline-none focus:border-primary" placeholder="${placeholder}">
    </label>`;
  }

  function selectInput(name, label, options) {
    return `<label class="block text-sm font-medium text-neutral-700">${label}
      <select data-filter="${name}" class="mt-1 w-full rounded-md border border-neutral-300 bg-white px-3 py-2 text-sm outline-none focus:border-primary">
        ${options.map(([value, text]) => `<option value="${value}">${text}</option>`).join("")}
      </select>
    </label>`;
  }

  function bindClientFilters(scope, rows, render) {
    const apply = () => {
      const q = scope.querySelector("[data-filter-search]")?.value.toLowerCase().trim() || "";
      const filters = Array.from(scope.querySelectorAll("[data-filter]")).reduce((acc, node) => {
        acc[node.dataset.filter] = node.value;
        return acc;
      }, {});
      render(rows.filter((item) => {
        const text = JSON.stringify(item).toLowerCase();
        if (q && !text.includes(q)) return false;
        if (filters.role && filters.role !== "all" && item.role !== filters.role) return false;
        if (filters.status && filters.status !== "all") {
          const status = String(item.status ?? (item.is_active === false ? "inactive" : "active")).toLowerCase();
          if (status !== filters.status) return false;
        }
        return true;
      }));
      window.lucide && lucide.createIcons();
    };
    scope.querySelectorAll("[data-filter-search], [data-filter]").forEach((node) => {
      node.addEventListener("input", apply);
      node.addEventListener("change", apply);
    });
  }

  function showModal(title, bodyHtml) {
    document.querySelector("[data-modal-root]")?.remove();
    const wrapper = document.createElement("div");
    wrapper.dataset.modalRoot = "true";
    wrapper.className = "fixed inset-0 z-50 flex items-center justify-center bg-black/55 p-4";
    wrapper.innerHTML = `<section class="max-h-[92vh] w-full max-w-2xl overflow-auto rounded-lg bg-white shadow-2xl">
      <div class="flex items-center justify-between border-b border-neutral-200 p-4">
        <h2 class="text-lg font-black">${esc(title)}</h2>
        <button data-close-modal class="rounded-md p-2 hover:bg-neutral-100"><i data-lucide="x" class="h-5 w-5"></i></button>
      </div>
      <div class="p-4">${bodyHtml}</div>
    </section>`;
    document.body.appendChild(wrapper);
    wrapper.querySelector("[data-close-modal]").addEventListener("click", () => wrapper.remove());
    wrapper.addEventListener("click", (event) => {
      if (event.target === wrapper) wrapper.remove();
    });
    window.lucide && lucide.createIcons();
    return wrapper;
  }

  function fieldHtml(field) {
    if (field.type === "select") {
      return `<label class="block text-sm font-medium text-neutral-700">${field.label}
        <select name="${field.name}" ${field.required ? "required" : ""} class="mt-1 w-full rounded-md border border-neutral-300 bg-white px-3 py-2 text-sm outline-none focus:border-primary">
          ${(field.options || []).map(([value, text]) => `<option value="${value}">${text}</option>`).join("")}
        </select>
      </label>`;
    }
    if (field.type === "textarea") {
      return `<label class="block text-sm font-medium text-neutral-700">${field.label}
        <textarea name="${field.name}" ${field.required ? "required" : ""} class="mt-1 min-h-24 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm outline-none focus:border-primary">${esc(field.value || "")}</textarea>
      </label>`;
    }
    return `<label class="block text-sm font-medium text-neutral-700">${field.label}
      <input name="${field.name}" type="${field.type || "text"}" ${field.type === "number" ? "step=\"any\"" : ""} value="${esc(field.value || "")}" ${field.required ? "required" : ""} class="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm outline-none focus:border-primary">
    </label>`;
  }

  function openForm({ title, fields, submitText = "Enregistrer", onSubmit }) {
    const modal = showModal(title, `<form data-modal-form class="space-y-4">
      <p data-form-error class="hidden rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700"></p>
      <div class="grid gap-4 md:grid-cols-2">${fields.map(fieldHtml).join("")}</div>
      <div class="flex justify-end gap-2 border-t border-neutral-200 pt-4">
        <button type="button" data-close-modal class="rounded-md border border-neutral-300 px-4 py-2 text-sm font-semibold hover:bg-neutral-50">Annuler</button>
        <button type="submit" class="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-red-700">${submitText}</button>
      </div>
    </form>`);
    modal.querySelectorAll("[data-close-modal]").forEach((button) => {
      button.addEventListener("click", () => modal.remove());
    });
    modal.querySelector("[data-modal-form]").addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = event.currentTarget;
      const button = form.querySelector("button[type=submit]");
      button.disabled = true;
      try {
        const values = Object.fromEntries(new FormData(form).entries());
        await onSubmit(values);
        modal.remove();
      } catch (error) {
        setError(form, error.message);
      } finally {
        button.disabled = false;
      }
    });
  }

  function showDetails(title, item) {
    showModal(title, `<pre class="max-h-[70vh] overflow-auto rounded-md bg-neutral-950 p-4 text-xs text-white">${esc(JSON.stringify(item, null, 2))}</pre>`);
  }

  function renderDashboard(root, data) {
    const s = data.summary || {};
    const drivers = data.active_drivers || {};
    const stats = drivers.stats || {};
    root.innerHTML = `
      <div class="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        ${card("Courses aujourd'hui", s.rides_today?.count || 0, "bike", `${s.rides_today?.change || 0}% par rapport à hier`)}
        ${card("Chauffeurs actifs", s.drivers_active?.count || 0, "users", `${s.drivers_active?.change || 0}% par rapport à hier`)}
        ${card("Revenus du jour", s.revenue_today?.formatted || money(0), "credit-card", `${s.revenue_today?.change || 0}% par rapport à hier`)}
        ${card("Livraisons", s.deliveries?.count || 0, "package", `${s.deliveries?.change || 0}% par rapport à hier`)}
      </div>
      <div class="grid gap-6 xl:grid-cols-2">
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 flex items-center gap-2 font-bold"><i data-lucide="clock" class="h-5 w-5 text-primary"></i>Courses récentes</h2>
          ${renderRidesTable(data.recent_rides || [])}
        </section>
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 flex items-center gap-2 font-bold"><i data-lucide="map-pin" class="h-5 w-5 text-primary"></i>Chauffeurs actifs</h2>
          <div class="mb-4 rounded-lg bg-neutral-100 p-8 text-center text-muted">Carte remplacée par une liste dans la version template</div>
          ${renderDriversMap(drivers.drivers_map || [])}
        </section>
      </div>
      <div class="grid gap-4 md:grid-cols-3">
        ${card("Temps moyen de prise en charge", `${stats.avg_pickup_time?.value || 0} ${stats.avg_pickup_time?.unit || "min"}`, "clock")}
        ${card("Note moyenne", `${stats.avg_rating?.value || 0}/${stats.avg_rating?.max || 5}`, "star")}
        ${card("Taux d'acceptation", `${stats.acceptance_rate?.value || 0}${stats.acceptance_rate?.unit || "%"}`, "check-circle")}
      </div>`;
  }

  function renderRidesTable(list) {
    return table(["Client", "Chauffeur", "Trajet", "Prix", "Statut", ""], list.map((ride) => `<tr>
      <td>${ride.customer?.name || ride.customer_name || ride.customer || "-"}</td>
      <td>${ride.driver?.name || ride.driver_name || ride.driver || "-"}</td>
      <td>${ride.route ? `${ride.route.from || "-"} -> ${ride.route.to || "-"}` : `${ride.pickup_location?.address || ride.pickup_address || ride.pickup || "-"} -> ${ride.destination?.address || ride.destination_address || ride.dropoff || "-"}`}</td>
      <td>${ride.price?.formatted || ride.amount?.formatted || money(ride.price || ride.amount || ride.fare)}</td>
      <td>${statusBadge(ride.status_label || ride.status)}</td>
      <td><button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${ride.id}">Voir</button></td>
    </tr>`));
  }

  function renderDriversMap(list) {
    return table(["Chauffeur", "Note", "Courses", "Position"], list.map((driver) => `<tr>
      <td>${driver.name || driver.email || "-"}</td>
      <td>${driver.rating || "-"}</td>
      <td>${driver.total_rides || 0}</td>
      <td>${driver.latitude || "-"}, ${driver.longitude || "-"}</td>
    </tr>`));
  }

  function renderUsers(root, data, ownerOnly) {
    let users = normalizeList(data);
    if (ownerOnly) users = users.filter((u) => String(u.role).toUpperCase() === "DRIVER");
    const renderList = (items) => {
      const counts = users;
      root.querySelector("[data-list-root]").innerHTML = `
      <div class="grid gap-4 md:grid-cols-4">
        ${card("Total", counts.length, "users")}
        ${card("Admins", counts.filter((u) => u.role === "ADMIN").length, "shield")}
        ${card("Chauffeurs", counts.filter((u) => u.role === "DRIVER").length, "bike")}
        ${card("Propriétaires", counts.filter((u) => u.role === "OWNER").length, "building-2")}
      </div>
      ${table(["Utilisateur", "Email", "Téléphone", "Rôle", "Statut", ""], items.map((u) => `<tr>
        <td class="font-medium">${u.full_name || u.name || u.username || u.profile?.username || `#${u.id}`}</td>
        <td>${u.email || "-"}</td>
        <td>${u.phone || "-"}</td>
        <td>${statusBadge(u.role)}</td>
        <td>${statusBadge(u.is_active === false ? "Inactif" : "Actif")}</td>
        <td><button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${u.id}">Voir</button></td>
      </tr>`))}`;
    };
    root.innerHTML = `${filtersHtml([
      searchInput("Nom, email, téléphone..."),
      selectInput("role", "Rôle", [["all", "Tous"], ["ADMIN", "Admin"], ["OWNER", "Propriétaire"], ["DRIVER", "Chauffeur"], ["CUSTOMER", "Passager"]]),
      selectInput("status", "Statut", [["all", "Tous"], ["active", "Actif"], ["inactive", "Inactif"]]),
    ])}<div data-list-root class="space-y-6"></div>`;
    renderList(users);
    bindClientFilters(root, users, renderList);
  }

  function renderMotorcycles(root, data) {
    const items = normalizeList(data);
    const renderList = (rows) => {
      root.querySelector("[data-list-root]").innerHTML = `
      <div class="grid gap-4 md:grid-cols-4">
        ${card("Total Motos", items.length, "bike")}
        ${card("Actives", items.filter((m) => m.is_active !== false).length, "check-circle")}
        ${card("Inactives", items.filter((m) => m.is_active === false).length, "pause-circle")}
        ${card("Propriétaires", new Set(items.map((m) => m.owner_email || m.owner).filter(Boolean)).size, "users")}
      </div>
      ${table(["Plaque", "Marque", "Couleur", "Chauffeur", "Statut", ""], rows.map((m) => `<tr>
        <td class="font-medium">${m.plate_number || m.license_plate || "-"}</td>
        <td>${m.brand || "-"}</td>
        <td>${m.color || "-"}</td>
        <td>${m.driver_email || "Disponible"}</td>
        <td>${statusBadge(m.is_active === false ? "Inactive" : "Active")}</td>
        <td class="space-x-1">
          <button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${m.id}">Voir</button>
          <button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-edit-moto="${m.id}">Modifier</button>
          <button class="rounded-md border border-red-200 px-2 py-1 text-xs text-red-700 hover:bg-red-50" data-delete-moto="${m.id}">Supprimer</button>
        </td>
      </tr>`))}`;
    };
    root.innerHTML = `${filtersHtml([
      searchInput("Plaque, marque, chauffeur..."),
      selectInput("status", "Statut", [["all", "Tous"], ["active", "Active"], ["inactive", "Inactive"]]),
    ])}<div data-list-root class="space-y-6"></div>`;
    renderList(items);
    bindClientFilters(root, items, renderList);
  }

  function renderPayments(root, data) {
    const items = normalizeList(data);
    const total = items.reduce((sum, p) => sum + Number(p.amount || p.total || 0), 0);
    const renderList = (rows) => {
      root.querySelector("[data-list-root]").innerHTML = `
      <div class="grid gap-4 md:grid-cols-3">
        ${card("Transactions", items.length, "credit-card")}
        ${card("Montant total", money(total), "banknote")}
        ${card("Payés", items.filter((p) => ["PAID", "COMPLETED"].includes(String(p.status).toUpperCase())).length, "check-circle")}
      </div>
      ${table(["Référence", "Montant", "Méthode", "Statut", "Date", ""], rows.map((p) => `<tr>
        <td class="font-medium">#${p.id || p.reference || "-"}</td>
        <td>${money(p.amount || p.total)}</td>
        <td>${p.method || p.payment_method || "-"}</td>
        <td>${statusBadge(p.status)}</td>
        <td>${(p.created_at || p.date || "").slice(0, 16).replace("T", " ")}</td>
        <td class="space-x-1">
          <button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${p.id}">Voir</button>
          ${String(p.status).toUpperCase() !== "COMPLETED" ? `<button class="rounded-md border border-green-200 px-2 py-1 text-xs text-green-700 hover:bg-green-50" data-process-payment="${p.id}">Traiter</button>` : ""}
        </td>
      </tr>`))}`;
    };
    root.innerHTML = `${filtersHtml([searchInput("Référence, statut, méthode..."), selectInput("status", "Statut", [["all", "Tous"], ["pending", "Pending"], ["completed", "Completed"], ["failed", "Failed"]])])}<div data-list-root class="space-y-6"></div>`;
    renderList(items);
    bindClientFilters(root, items, renderList);
  }

  function renderDeliveries(root, data) {
    const items = normalizeList(data);
    const renderList = (rows) => {
      root.querySelector("[data-list-root]").innerHTML = table(["Client", "Pickup", "Destination", "Prix", "Statut", ""], rows.map((d) => `<tr>
      <td>${d.customer_name || d.customer || "-"}</td>
      <td>${d.pickup_point?.address || d.pickup_address || d.pickup || "-"}</td>
      <td>${d.delivery_point?.address || d.delivery_address || d.destination || d.dropoff || "-"}</td>
      <td>${money(d.cost || d.price || d.amount)}</td>
      <td>${statusBadge(d.status)}</td>
      <td><button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${d.id}">Voir</button></td>
    </tr>`));
    };
    root.innerHTML = `${filtersHtml([searchInput("Client, adresse, statut..."), selectInput("status", "Statut", [["all", "Tous"], ["pending", "Pending"], ["accepted", "Accepted"], ["picked_up", "Picked up"], ["delivered", "Delivered"], ["cancelled", "Cancelled"]])])}<div data-list-root></div>`;
    renderList(items);
    bindClientFilters(root, items, renderList);
  }

  function renderAnalytics(root, data) {
    const s = data.summary || {};
    root.innerHTML = `
      <div class="grid gap-4 md:grid-cols-4">
        ${card("Courses totales", s.total_rides?.count || 0, "car")}
        ${card("Revenus", s.total_revenue?.formatted || money(0), "credit-card")}
        ${card("Chauffeurs actifs", s.active_drivers?.count || 0, "users")}
        ${card("Note moyenne", s.avg_rating?.value || "0/5", "star")}
      </div>
      <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
        <h2 class="mb-4 font-bold">Données analytics</h2>
        <pre class="max-h-[520px] overflow-auto rounded-md bg-neutral-950 p-4 text-xs text-white">${JSON.stringify(data, null, 2)}</pre>
      </section>`;
  }

  function renderSupport(root, data) {
    const items = normalizeList(data);
    const active = items.filter((s) => String(s.status).toUpperCase() === "ACTIVE").length;
    const resolved = items.filter((s) => String(s.status).toUpperCase() === "RESOLVED").length;
    const renderList = (rows) => {
      root.querySelector("[data-list-root]").innerHTML = `
        <div class="grid gap-4 md:grid-cols-3">
          ${card("Alertes", items.length, "shield-alert")}
          ${card("Actives", active, "alert-circle")}
          ${card("Résolues", resolved, "check-circle")}
        </div>
        ${table(["Utilisateur", "Description", "Adresse", "Statut", "Date", ""], rows.map((s) => `<tr>
          <td>${s.user_email || s.user_name || "-"}</td>
          <td>${esc(s.description || "-")}</td>
          <td>${s.location_address || "-"}</td>
          <td>${statusBadge(s.status)}</td>
          <td>${(s.triggered_at || s.created_at || "").slice(0, 16).replace("T", " ")}</td>
          <td class="space-x-1">
            <button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${s.id}">Voir</button>
            ${String(s.status).toUpperCase() !== "RESOLVED" ? `<button class="rounded-md border border-green-200 px-2 py-1 text-xs text-green-700 hover:bg-green-50" data-resolve-sos="${s.id}">Résoudre</button>` : ""}
          </td>
        </tr>`))}
      `;
    };
    root.innerHTML = `${filtersHtml([searchInput("Utilisateur, description, adresse..."), selectInput("status", "Statut", [["all", "Tous"], ["active", "Active"], ["resolved", "Resolved"]])])}<div data-list-root class="space-y-6"></div>`;
    renderList(items);
    bindClientFilters(root, items, renderList);
  }

  function renderNotifications(root, data) {
    const items = normalizeList(data);
    const unread = items.filter((n) => !n.is_read).length;
    const renderList = (rows) => {
      root.querySelector("[data-list-root]").innerHTML = `
        <div class="grid gap-4 md:grid-cols-3">
          ${card("Notifications", items.length, "bell")}
          ${card("Non lues", unread, "mail")}
          ${card("Lues", items.length - unread, "check-circle")}
        </div>
        ${table(["Titre", "Message", "Type", "Statut", "Date", ""], rows.map((n) => `<tr>
          <td class="font-medium">${esc(n.title || "-")}</td>
          <td>${esc(n.message || "-")}</td>
          <td>${statusBadge(n.type)}</td>
          <td>${statusBadge(n.is_read ? "Lue" : "Non lue")}</td>
          <td>${(n.sent_at || n.created_at || "").slice(0, 16).replace("T", " ")}</td>
          <td class="space-x-1">
            <button class="rounded-md border border-neutral-200 px-2 py-1 text-xs hover:bg-neutral-50" data-detail="${n.id}">Voir</button>
            ${!n.is_read ? `<button class="rounded-md border border-green-200 px-2 py-1 text-xs text-green-700 hover:bg-green-50" data-mark-notification="${n.id}">Marquer lue</button>` : ""}
          </td>
        </tr>`))}
      `;
    };
    root.innerHTML = `${filtersHtml([searchInput("Titre, message, type...")])}<div data-list-root class="space-y-6"></div>`;
    renderList(items);
    bindClientFilters(root, items, renderList);
  }

  function renderSettings(root, data) {
    const user = data.data || data;
    root.innerHTML = `
      <div class="grid gap-6 xl:grid-cols-2">
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 font-bold">Profil</h2>
          <dl class="space-y-3 text-sm">
            <div class="flex justify-between gap-4"><dt class="text-muted">Nom</dt><dd class="font-medium">${user.username || "-"}</dd></div>
            <div class="flex justify-between gap-4"><dt class="text-muted">Email</dt><dd class="font-medium">${user.email || "-"}</dd></div>
            <div class="flex justify-between gap-4"><dt class="text-muted">Téléphone</dt><dd class="font-medium">${user.phone || "-"}</dd></div>
            <div class="flex justify-between gap-4"><dt class="text-muted">Rôle</dt><dd>${statusBadge(user.role)}</dd></div>
          </dl>
        </section>
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 font-bold">Sécurité</h2>
          <form data-change-password class="space-y-4">
            <p data-form-error class="hidden rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700"></p>
            <p data-form-success class="hidden rounded-md border border-green-200 bg-green-50 p-3 text-sm text-green-700"></p>
            <input name="old_password" type="password" required class="w-full rounded-md border border-neutral-300 px-3 py-2 text-sm" placeholder="Ancien mot de passe">
            <input name="new_password" type="password" required minlength="8" class="w-full rounded-md border border-neutral-300 px-3 py-2 text-sm" placeholder="Nouveau mot de passe">
            <input name="new_password_confirm" type="password" required minlength="8" class="w-full rounded-md border border-neutral-300 px-3 py-2 text-sm" placeholder="Confirmer">
            <button class="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-red-700">Changer le mot de passe</button>
          </form>
        </section>
      </div>`;
  }

  function renderOwnerDashboard(root, data) {
    const motos = normalizeList(data);
    const active = motos.filter((m) => m.is_active !== false).length;
    const assigned = motos.filter((m) => m.assigned_driver || m.driver_email).length;
    root.innerHTML = `
      <div class="grid gap-4 md:grid-cols-4">
        ${card("Mes Motos", motos.length, "bike")}
        ${card("Actives", active, "check-circle")}
        ${card("Assignées", assigned, "link")}
        ${card("Disponibles", motos.length - assigned, "circle")}
      </div>
      <div class="grid gap-6 xl:grid-cols-2">
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 font-bold">Aperçu motos</h2>
          ${table(["Plaque", "Marque", "Chauffeur", "Statut"], motos.slice(0, 8).map((m) => `<tr>
            <td>${m.plate_number || "-"}</td><td>${m.brand || "-"}</td><td>${m.driver_email || "Disponible"}</td><td>${statusBadge(m.is_active === false ? "Inactive" : "Active")}</td>
          </tr>`))}
        </section>
        <section class="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm">
          <h2 class="mb-4 font-bold">Prochaines actions</h2>
          <div class="grid gap-3">
            <a href="/owner/motorcycles/" class="rounded-md border border-neutral-200 p-4 hover:bg-neutral-50">Gérer mes motos</a>
            <a href="/owner/drivers/" class="rounded-md border border-neutral-200 p-4 hover:bg-neutral-50">Voir mes chauffeurs</a>
            <a href="/owner/rides/" class="rounded-md border border-neutral-200 p-4 hover:bg-neutral-50">Consulter les courses</a>
          </div>
        </section>
      </div>`;
  }

  function renderGeneric(root, data) {
    const items = normalizeList(data);
    if (!items.length) {
      root.innerHTML = `<section class="rounded-lg border border-neutral-200 bg-white p-8 text-center text-muted">Aucune donnée disponible pour cette page.</section>`;
      return;
    }
    const keys = Object.keys(items[0]).slice(0, 6);
    root.innerHTML = table(keys, items.map((item) => `<tr>${keys.map((key) => `<td>${typeof item[key] === "object" ? JSON.stringify(item[key]) : item[key] ?? "-"}</td>`).join("")}</tr>`));
  }

  function configureActions(page, area, reload) {
    const actions = document.getElementById("page-actions");
    if (!actions) return;
    const button = (id, icon, label) => `<button data-page-action="${id}" class="inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-red-700"><i data-lucide="${icon}" class="h-4 w-4"></i>${label}</button>`;
    const secondary = (id, icon, label) => `<button data-page-action="${id}" class="inline-flex items-center gap-2 rounded-md border border-neutral-300 bg-white px-4 py-2 text-sm font-semibold hover:bg-neutral-50"><i data-lucide="${icon}" class="h-4 w-4"></i>${label}</button>`;
    const html = {
      users: button("user-create", "user-plus", "Ajouter"),
      drivers: button("driver-create", "user-plus", "Ajouter"),
      motorcycles: button("motorcycle-create", "plus", "Ajouter"),
      rides: secondary("ride-create", "plus", "Nouvelle course"),
      deliveries: secondary("delivery-create", "plus", "Nouvelle livraison"),
      payments: button("payment-create", "plus", "Ajouter paiement"),
      notifications: secondary("notifications-read", "check-check", "Tout marquer lu"),
      support: secondary("support-refresh", "refresh-cw", "Actualiser"),
      settings: secondary("settings-refresh", "refresh-cw", "Actualiser"),
    }[page] || "";
    actions.innerHTML = html;
    actions.querySelectorAll("[data-page-action]").forEach((node) => {
      node.addEventListener("click", () => handlePageAction(node.dataset.pageAction, area, reload));
    });
    window.lucide && lucide.createIcons();
  }

  function handlePageAction(action, area, reload) {
    if (action === "support-refresh" || action === "settings-refresh") return reload();
    if (action === "notifications-read") {
      return apiFetch("/api/notifications/mark_all_read/", { method: "POST", body: JSON.stringify({}) }).then(reload);
    }
    if (action === "user-create" || action === "driver-create") {
      const driverOnly = action === "driver-create";
      return openForm({
        title: driverOnly ? "Ajouter un chauffeur" : "Ajouter un utilisateur",
        submitText: "Créer",
        fields: [
          { name: "username", label: "Nom", required: true },
          { name: "email", label: "Email", type: "email", required: !driverOnly },
          { name: "phone", label: "Téléphone", required: true },
          { name: "role", label: "Rôle", type: "select", options: driverOnly ? [["DRIVER", "Chauffeur"]] : [["CUSTOMER", "Passager"], ["DRIVER", "Chauffeur"], ["OWNER", "Propriétaire"], ["ADMIN", "Admin"]] },
          { name: "national_id", label: "ID national", required: true },
          { name: "driver_license", label: "Permis chauffeur" },
          { name: "company_name", label: "Société" },
          { name: "password", label: "Mot de passe", type: "password", required: true },
          { name: "password_confirm", label: "Confirmer", type: "password", required: true },
        ],
        onSubmit: async (values) => {
          if (driverOnly) values.role = "DRIVER";
          await apiFetch("/api/auth/register/", { method: "POST", body: JSON.stringify(values) });
          await reload();
        },
      });
    }
    if (action === "motorcycle-create") {
      return openForm({
        title: "Ajouter une moto",
        submitText: "Ajouter",
        fields: [
          { name: "plate_number", label: "Plaque", required: true },
          { name: "brand", label: "Marque", required: true },
          { name: "color", label: "Couleur" },
        ],
        onSubmit: async (values) => {
          await apiFetch("/api/motorcycles/", { method: "POST", body: JSON.stringify(values) });
          await reload();
        },
      });
    }
    if (action === "payment-create") {
      return openForm({
        title: "Ajouter un paiement",
        submitText: "Créer",
        fields: [
          { name: "ride", label: "ID course" },
          { name: "delivery", label: "ID livraison" },
          { name: "amount", label: "Montant", type: "number", required: true },
          { name: "method", label: "Méthode", type: "select", options: [["CASH", "Cash"], ["MOBILE_MONEY", "Mobile money"], ["CARD", "Carte"]] },
        ],
        onSubmit: async (values) => {
          if (!values.ride) delete values.ride;
          if (!values.delivery) delete values.delivery;
          await apiFetch("/api/payments/", { method: "POST", body: JSON.stringify(values) });
          await reload();
        },
      });
    }
    if (action === "ride-create") {
      return openForm({
        title: "Nouvelle course",
        submitText: "Créer",
        fields: [
          { name: "pickup_address", label: "Adresse départ", required: true },
          { name: "pickup_latitude", label: "Latitude départ", type: "number", value: "-4.3276", required: true },
          { name: "pickup_longitude", label: "Longitude départ", type: "number", value: "15.3136", required: true },
          { name: "destination_address", label: "Destination", required: true },
          { name: "destination_latitude", label: "Latitude destination", type: "number", value: "-4.3310", required: true },
          { name: "destination_longitude", label: "Longitude destination", type: "number", value: "15.3200", required: true },
          { name: "distance", label: "Distance km", type: "number", value: "3" },
          { name: "service_type", label: "Service", type: "select", options: [["standard", "Standard"], ["premium", "Premium"], ["economique", "Economique"]] },
        ],
        onSubmit: async (values) => {
          await apiFetch("/api/rides/", {
            method: "POST",
            body: JSON.stringify({
              pickup_location: { address: values.pickup_address, latitude: values.pickup_latitude, longitude: values.pickup_longitude },
              destination: { address: values.destination_address, latitude: values.destination_latitude, longitude: values.destination_longitude },
              distance: values.distance || null,
              service_type: values.service_type,
            }),
          });
          await reload();
        },
      });
    }
    if (action === "delivery-create") {
      return openForm({
        title: "Nouvelle livraison",
        submitText: "Créer",
        fields: [
          { name: "pickup_address", label: "Adresse pickup", required: true },
          { name: "pickup_latitude", label: "Latitude pickup", type: "number", value: "-4.3276", required: true },
          { name: "pickup_longitude", label: "Longitude pickup", type: "number", value: "15.3136", required: true },
          { name: "delivery_address", label: "Adresse livraison", required: true },
          { name: "delivery_latitude", label: "Latitude livraison", type: "number", value: "-4.3310", required: true },
          { name: "delivery_longitude", label: "Longitude livraison", type: "number", value: "15.3200", required: true },
          { name: "package_description", label: "Colis", required: true },
          { name: "recipient_name", label: "Destinataire", required: true },
          { name: "recipient_phone", label: "Téléphone destinataire", required: true },
          { name: "distance", label: "Distance km", type: "number", value: "3" },
        ],
        onSubmit: async (values) => {
          await apiFetch("/api/deliveries/", {
            method: "POST",
            body: JSON.stringify({
              pickup_point: { address: values.pickup_address, latitude: values.pickup_latitude, longitude: values.pickup_longitude },
              delivery_point: { address: values.delivery_address, latitude: values.delivery_latitude, longitude: values.delivery_longitude },
              package_description: values.package_description,
              recipient_name: values.recipient_name,
              recipient_phone: values.recipient_phone,
              distance: values.distance || null,
            }),
          });
          await reload();
        },
      });
    }
  }

  async function initConsole() {
    const app = document.getElementById("console-app");
    if (!app) return;
    if (!getToken()) {
      window.location.href = "/auth/login/";
      return;
    }
    const user = JSON.parse(localStorage.getItem(USER_KEY) || "{}");
    document.querySelector("[data-user-badge]").textContent = user.email || user.role || "";
    const area = app.dataset.area;
    const page = app.dataset.page;
    const root = document.getElementById("console-content");
    let currentItems = [];

    document.querySelector("[data-sidebar-open]")?.addEventListener("click", () => {
      document.getElementById("sidebar").classList.remove("-translate-x-full");
      document.querySelector("[data-sidebar-overlay]").classList.remove("hidden");
    });
    document.querySelector("[data-sidebar-close]")?.addEventListener("click", closeSidebar);
    document.querySelector("[data-sidebar-overlay]")?.addEventListener("click", closeSidebar);
    document.querySelector("[data-logout]")?.addEventListener("click", () => {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(REFRESH_KEY);
      localStorage.removeItem(USER_KEY);
      window.location.href = "/auth/login/";
    });
    function closeSidebar() {
      document.getElementById("sidebar").classList.add("-translate-x-full");
      document.querySelector("[data-sidebar-overlay]").classList.add("hidden");
    }

    root.addEventListener("click", async (event) => {
      const detailButton = event.target.closest("[data-detail]");
      const editMotoButton = event.target.closest("[data-edit-moto]");
      const deleteMotoButton = event.target.closest("[data-delete-moto]");
      const processPaymentButton = event.target.closest("[data-process-payment]");
      const resolveSosButton = event.target.closest("[data-resolve-sos]");
      const markNotificationButton = event.target.closest("[data-mark-notification]");
      try {
        if (detailButton) {
          const item = currentItems.find((row) => String(row.id) === String(detailButton.dataset.detail));
          return showDetails("Détails", item || {});
        }
        if (editMotoButton) {
          const moto = currentItems.find((row) => String(row.id) === String(editMotoButton.dataset.editMoto));
          return openForm({
            title: "Modifier la moto",
            submitText: "Modifier",
            fields: [
              { name: "plate_number", label: "Plaque", value: moto?.plate_number || "", required: true },
              { name: "brand", label: "Marque", value: moto?.brand || "", required: true },
              { name: "color", label: "Couleur", value: moto?.color || "" },
            ],
            onSubmit: async (values) => {
              await apiFetch(`/api/motorcycles/${moto.id}/`, { method: "PATCH", body: JSON.stringify(values) });
              await loadPage();
            },
          });
        }
        if (deleteMotoButton) {
          if (!confirm("Supprimer cette moto?")) return;
          await apiFetch(`/api/motorcycles/${deleteMotoButton.dataset.deleteMoto}/`, { method: "DELETE" });
          return loadPage();
        }
        if (processPaymentButton) {
          await apiFetch(`/api/payments/${processPaymentButton.dataset.processPayment}/process/`, {
            method: "POST",
            body: JSON.stringify({}),
          });
          return loadPage();
        }
        if (resolveSosButton) {
          return openForm({
            title: "Résoudre l'alerte SOS",
            submitText: "Résoudre",
            fields: [{ name: "notes", label: "Notes", type: "textarea" }],
            onSubmit: async (values) => {
              await apiFetch(`/api/sos/${resolveSosButton.dataset.resolveSos}/resolve/`, { method: "POST", body: JSON.stringify(values) });
              await loadPage();
            },
          });
        }
        if (markNotificationButton) {
          await apiFetch(`/api/notifications/${markNotificationButton.dataset.markNotification}/mark_read/`, {
            method: "POST",
            body: JSON.stringify({}),
          });
          return loadPage();
        }
      } catch (error) {
        showModal("Erreur", `<p class="text-sm text-red-700">${esc(error.message)}</p>`);
      }
    });

    async function loadPage() {
      root.innerHTML = `<div class="flex items-center justify-center py-20"><i data-lucide="loader-2" class="h-8 w-8 animate-spin text-primary"></i></div>`;
      window.lucide && lucide.createIcons();
      const url = page === "analytics" ? `${app.dataset.endpoint}?period=week` : app.dataset.endpoint;
      const data = await apiFetch(url);
      currentItems = normalizeList(data);
      if (page === "dashboard" && area === "admin") renderDashboard(root, data);
      else if (page === "dashboard" && area === "owner") renderOwnerDashboard(root, data);
      else if (page === "users") renderUsers(root, data, false);
      else if (page === "drivers") renderUsers(root, data, true);
      else if (page === "rides") root.innerHTML = renderRidesTable(normalizeList(data));
      else if (page === "deliveries") renderDeliveries(root, data);
      else if (page === "payments") renderPayments(root, data);
      else if (page === "analytics") renderAnalytics(root, data);
      else if (page === "motorcycles") renderMotorcycles(root, data);
      else if (page === "support") renderSupport(root, data);
      else if (page === "notifications") renderNotifications(root, data);
      else if (page === "settings") renderSettings(root, data);
      else renderGeneric(root, data);
      bindSettingsForm();
      window.lucide && lucide.createIcons();
    }

    function bindSettingsForm() {
      const form = root.querySelector("[data-change-password]");
      if (!form) return;
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        form.querySelector("[data-form-error]")?.classList.add("hidden");
        form.querySelector("[data-form-success]")?.classList.add("hidden");
        try {
          await apiFetch("/api/auth/change-password/", {
            method: "POST",
            body: JSON.stringify(Object.fromEntries(new FormData(form).entries())),
          });
          setSuccess(form, "Mot de passe modifié.");
          form.reset();
        } catch (error) {
          setError(form, error.message);
        }
      });
    }

    configureActions(page, area, loadPage);

    try {
      await loadPage();
    } catch (error) {
      root.innerHTML = `<section class="rounded-lg border border-red-200 bg-red-50 p-5 text-red-700">${error.message}</section>`;
      if (String(error.message).includes("token") || String(error.message).includes("credentials")) {
        window.setTimeout(() => (window.location.href = "/auth/login/"), 900);
      }
    } finally {
      window.lucide && lucide.createIcons();
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindAuthForms();
    initConsole();
  });
})();
