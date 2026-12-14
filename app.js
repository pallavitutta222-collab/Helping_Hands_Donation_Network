(() => {
  const STORAGE_KEY = "helping_hands_demo_state_v1";

  const DEFAULT_FIELD_ANALYTICS = {
    outlets: [
      { outlet_name: "F3 Family Restaurant", outlet_type: "Restaurant", total_edible_kg: 55.5, total_spoiled_kg: 13.0, estimated_meals_rescued: 123 },
      { outlet_name: "Suhana Dhaba", outlet_type: "Dhaba", total_edible_kg: 39.5, total_spoiled_kg: 10.0, estimated_meals_rescued: 88 },
      { outlet_name: "Campus Banquet Hall", outlet_type: "Event", total_edible_kg: 28.0, total_spoiled_kg: 6.0, estimated_meals_rescued: 62 },
      { outlet_name: "Kamkole Highway Hotel", outlet_type: "Hotel", total_edible_kg: 20.0, total_spoiled_kg: 5.0, estimated_meals_rescued: 44 },
      { outlet_name: "Green Valley Mess", outlet_type: "Hostel Mess", total_edible_kg: 19.0, total_spoiled_kg: 6.0, estimated_meals_rescued: 42 }
    ]
  };

  function simulateBiogasLocal(wasteKg, methanePct = 62) {
    const w = Math.max(0, Number(wasteKg) || 0);
    const mPct = Math.min(75, Math.max(50, Number(methanePct) || 62));
    const waterLiters = +(w * 1.0).toFixed(2);
    const slurryTotal = +(w + waterLiters).toFixed(2);
    const biogasM3 = +(w * 0.12).toFixed(3);
    const co2Pct = +Math.min(45, Math.max(25, 97 - mPct)).toFixed(1);
    const tracePct = +(100 - mPct - co2Pct).toFixed(1);
    const methaneM3 = +(biogasM3 * (mPct / 100)).toFixed(3);
    const energyKwh = +(methaneM3 * 9.97).toFixed(2);
    const cookingHours = +(biogasM3 * 2.2).toFixed(2);
    const fertilizerKg = +(w * 0.28).toFixed(2);
    const co2AvoidedKg = +(w * 1.9).toFixed(2);
    return {
      waste_kg: w,
      water_liters: waterLiters,
      slurry_total_liters: slurryTotal,
      biogas_m3: biogasM3,
      methane_pct: mPct,
      co2_pct: co2Pct,
      trace_gas_pct: tracePct,
      methane_m3: methaneM3,
      energy_kwh: energyKwh,
      cooking_hours: cookingHours,
      organic_fertilizer_kg: fertilizerKg,
      landfill_co2e_avoided_kg: co2AvoidedKg
    };
  }

  function createDefaultLocalState() {
    const now = new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC";
    const s1 = simulateBiogasLocal(15);
    const s2 = simulateBiogasLocal(12.5);
    const s3 = simulateBiogasLocal(22);

    return {
      volunteers: [
        { id: 1, name: "Aarav Sharma", phone: "+91-9876543210", vehicle_type: "Two-Wheeler", partner_network: "Community Volunteer", zone: "Kamkole & Sadashivpet", availability: "Available", deliveries_completed: 14, created_at: now },
        { id: 2, name: "Kiran Reddy", phone: "+91-9848011223", vehicle_type: "Delivery Van", partner_network: "Zomato Feeding Partner", zone: "Patancheru Corridor", availability: "On Route", deliveries_completed: 29, created_at: now },
        { id: 3, name: "Sneha Nair", phone: "+91-9123456780", vehicle_type: "Scooter", partner_network: "Swiggy Rescue Link", zone: "Sangareddy Zone", availability: "Available", deliveries_completed: 19, created_at: now },
        { id: 4, name: "Vikram Patel", phone: "+91-9988776655", vehicle_type: "Cargo E-Bike", partner_network: "Community Volunteer", zone: "Woxsen Campus & F3 Hub", availability: "Available", deliveries_completed: 11, created_at: now }
      ],
      donations: [
        { id: 1, donor_name: "F3 Family Restaurant", donor_type: "Restaurant", food_item: "Steamed Rice, Dal Fry & Paneer Curry", category: "Prepared Meals", quantity_kg: 18.5, servings: 42, prepared_at: "14:00", expires_at: "21:30", location: "NH-65 Near Kamkole", condition_type: "edible", status: "Available", ngo_verified: 1, verified_by: "Hope Children's Orphanage Audit", created_at: now },
        { id: 2, donor_name: "Suhana Dhaba", donor_type: "Dhaba", food_item: "Tandoori Roti, Veg Handi & Mixed Rice", category: "Prepared Meals", quantity_kg: 14.0, servings: 32, prepared_at: "15:30", expires_at: "22:00", location: "Suhana Highway Junction", condition_type: "edible", status: "In Transit", ngo_verified: 1, verified_by: "Seva NGO Verification", created_at: now },
        { id: 3, donor_name: "Kamkole Highway Hotel", donor_type: "Hotel", food_item: "South Indian Breakfast Pack (Idli & Vada)", category: "Prepared Meals", quantity_kg: 11.0, servings: 28, prepared_at: "09:00", expires_at: "13:30", location: "Kamkole Main Road", condition_type: "edible", status: "Delivered", ngo_verified: 1, verified_by: "Aashray Old-Age Home", created_at: now },
        { id: 4, donor_name: "Campus Banquet Hall", donor_type: "Event Organizer", food_item: "Veg Biryani & Sweet Pongal Trays", category: "Event Surplus", quantity_kg: 26.0, servings: 60, prepared_at: "13:00", expires_at: "20:00", location: "Woxsen University Gate 2", condition_type: "edible", status: "Available", ngo_verified: 1, verified_by: "Seva NGO Verification", created_at: now },
        { id: 5, donor_name: "F3 Family Restaurant", donor_type: "Restaurant", food_item: "Expired Vegetable Peelings & Leftover Gravy", category: "Organic Kitchen Waste", quantity_kg: 15.0, servings: 0, prepared_at: "Yesterday", expires_at: "Non-Edible", location: "NH-65 Near Kamkole", condition_type: "spoiled", status: "Diverted to Biogas", ngo_verified: 1, verified_by: "EcoEnergy Biogas Unit", created_at: now },
        { id: 6, donor_name: "Suhana Dhaba", donor_type: "Dhaba", food_item: "Spoiled Dough & Overripe Produce", category: "Organic Kitchen Waste", quantity_kg: 12.5, servings: 0, prepared_at: "Yesterday", expires_at: "Non-Edible", location: "Suhana Highway Junction", condition_type: "spoiled", status: "Diverted to Biogas", ngo_verified: 1, verified_by: "EcoEnergy Biogas Unit", created_at: now }
      ],
      requests: [
        { id: 1, donation_id: 2, organization_name: "Shanti Niketan Old-Age Home", organization_type: "Old-Age Home", requested_servings: 32, contact_person: "Meera Devi", delivery_address: "Sadashivpet Ward 4", volunteer_id: 2, volunteer_name: "Kiran Reddy", partner_network: "Zomato Feeding Partner", delivery_status: "In Transit", notes: "Hot containers ready for dinner", donor_name: "Suhana Dhaba", food_item: "Tandoori Roti, Veg Handi & Mixed Rice", quantity_kg: 14.0, location: "Suhana Highway Junction", created_at: now, updated_at: now },
        { id: 2, donation_id: 3, organization_name: "Hope Children's Orphanage", organization_type: "Orphanage", requested_servings: 28, contact_person: "Ramesh Babu", delivery_address: "Sangareddy Town", volunteer_id: 1, volunteer_name: "Aarav Sharma", partner_network: "Community Volunteer", delivery_status: "Delivered", notes: "Verified and distributed on time", donor_name: "Kamkole Highway Hotel", food_item: "South Indian Breakfast Pack (Idli & Vada)", quantity_kg: 11.0, location: "Kamkole Main Road", created_at: now, updated_at: now }
      ],
      biogas_batches: [
        { id: 1, source_name: "F3 Family Restaurant", donation_id: 5, ...s1, plant_name: "Kamkole Community Biogas Plant", stage: "Gas Formation", recorded_at: now },
        { id: 2, source_name: "Suhana Dhaba", donation_id: 6, ...s2, plant_name: "Sangareddy Bio-Energy Digester", stage: "Slurry Outlet", recorded_at: now },
        { id: 3, source_name: "Green Valley Mess", donation_id: null, ...s3, plant_name: "Kamkole Community Biogas Plant", stage: "Digester Decomposition", recorded_at: now }
      ],
      support_tickets: [
        { id: 1, name: "Ananya Rao", email: "ananya@sevango.org", role: "NGO Coordinator", subject: "Weekend Banquet Pickup Coordination", message: "Requesting two additional volunteers for Saturday evening surplus pickups near Sadashivpet.", status: "Reviewed", created_at: now }
      ]
    };
  }

  let backendOnline = false;
  let state = null;
  let fieldAnalytics = DEFAULT_FIELD_ANALYTICS;

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(message, isError = false) {
    const el = document.getElementById("toastBanner");
    el.textContent = message;
    el.classList.remove("hidden", "error");
    if (isError) el.classList.add("error");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => el.classList.add("hidden"), 4000);
  }

  function loadLocalState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) {}
    const fresh = createDefaultLocalState();
    saveLocalState(fresh);
    return fresh;
  }

  function saveLocalState(nextState) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(nextState));
    } catch (_) {}
  }

  function computeLocalStats(s) {
    const edible = s.donations.filter((d) => d.condition_type === "edible");
    const active = edible.filter((d) => d.status === "Available").length;
    const delivered = edible.filter((d) => d.status === "Delivered").length;
    const mealsRescued = edible
      .filter((d) => ["Assigned", "In Transit", "Delivered"].includes(d.status))
      .reduce((acc, d) => acc + Number(d.servings || 0), 0);

    const spoiledKg = +s.biogas_batches.reduce((acc, b) => acc + Number(b.waste_kg || 0), 0).toFixed(2);
    const biogasM3 = +s.biogas_batches.reduce((acc, b) => acc + Number(b.biogas_m3 || 0), 0).toFixed(3);
    const energyKwh = +s.biogas_batches.reduce((acc, b) => acc + Number(b.energy_kwh || 0), 0).toFixed(2);
    const fertilizerKg = +s.biogas_batches.reduce((acc, b) => acc + Number(b.organic_fertilizer_kg || 0), 0).toFixed(2);

    return {
      total_donations: s.donations.length,
      active_edible_listings: active,
      delivered_donations: delivered,
      meals_rescued: mealsRescued,
      spoiled_kg_diverted: spoiledKg,
      biogas_m3_generated: biogasM3,
      energy_kwh_generated: energyKwh,
      organic_fertilizer_kg: fertilizerKg,
      active_volunteers: s.volunteers.length
    };
  }

  async function apiRequest(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Request failed");
    }
    return data;
  }

  async function refreshData() {
    const badge = document.getElementById("modeBadge");
    const modeText = document.getElementById("modeText");
    try {
      const snapshot = await apiRequest("/api/dashboard");
      backendOnline = true;
      state = snapshot;
      badge.classList.add("online");
      modeText.textContent = "Live SQLite API";

      try {
        fieldAnalytics = await apiRequest("/api/analytics/field-research");
      } catch (_) {
        fieldAnalytics = DEFAULT_FIELD_ANALYTICS;
      }
    } catch (_) {
      backendOnline = false;
      const local = loadLocalState();
      state = {
        stats: computeLocalStats(local),
        ...local
      };
      badge.classList.remove("online");
      modeText.textContent = "GitHub Pages Demo Mode";
      fieldAnalytics = DEFAULT_FIELD_ANALYTICS;
    }
    renderAll();
  }

  function statusBadgeClass(status) {
    const s = String(status || "").toLowerCase();
    if (s === "available") return "badge-available";
    if (s === "requested") return "badge-requested";
    if (s === "assigned" || s === "in transit") return "badge-transit";
    if (s === "delivered") return "badge-delivered";
    return "badge-biogas";
  }

  function renderStats() {
    const st = state.stats;
    document.getElementById("statMeals").textContent = st.meals_rescued;
    document.getElementById("statActive").textContent = st.active_edible_listings;
    document.getElementById("statSpoiledKg").textContent = `${st.spoiled_kg_diverted} kg`;
    document.getElementById("statBiogasM3").textContent = `${st.biogas_m3_generated} m\u00B3`;
    document.getElementById("statEnergyNote").textContent = `${st.energy_kwh_generated} kWh clean energy potential`;
    document.getElementById("statFertilizerKg").textContent = `${st.organic_fertilizer_kg} kg`;
    document.getElementById("statVolunteers").textContent = st.active_volunteers;
  }

  function renderFieldAnalytics() {
    const container = document.getElementById("fieldAnalyticsContainer");
    const outlets = fieldAnalytics.outlets || [];
    const maxTotal = Math.max(...outlets.map((o) => o.total_edible_kg + o.total_spoiled_kg), 1);
    container.innerHTML = outlets
      .map((o) => {
        const total = +(o.total_edible_kg + o.total_spoiled_kg).toFixed(1);
        const ediblePct = ((o.total_edible_kg / maxTotal) * 100).toFixed(1);
        const spoiledPct = ((o.total_spoiled_kg / maxTotal) * 100).toFixed(1);
        return `
          <div class="bar-row">
            <div class="bar-meta">
              <span>${escapeHtml(o.outlet_name)} <small class="muted">(${escapeHtml(o.outlet_type)})</small></span>
              <span>${o.total_edible_kg} kg edible (${o.estimated_meals_rescued} meals) &bull; ${o.total_spoiled_kg} kg biogas</span>
            </div>
            <div class="bar-track" title="Total surplus tracked: ${total} kg">
              <div class="bar-edible" style="width:${ediblePct}%"></div>
              <div class="bar-spoiled" style="width:${spoiledPct}%"></div>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderRecentUploads() {
    const el = document.getElementById("recentUploadsList");
    const list = state.donations.slice(0, 6);
    el.innerHTML = list
      .map(
        (d) => `
      <article class="item-card">
        <div class="item-top">
          <div>
            <h4>${escapeHtml(d.food_item)}</h4>
            <div class="item-meta">${escapeHtml(d.donor_name)} (${escapeHtml(d.donor_type)}) &bull; ${escapeHtml(d.location)}</div>
          </div>
          <span class="badge ${statusBadgeClass(d.status)}">${escapeHtml(d.status)}</span>
        </div>
        <div class="item-meta">
          <strong>${d.quantity_kg} kg</strong>
          ${d.condition_type === "edible" ? `&bull; ~${d.servings} servings &bull; Best before ${escapeHtml(d.expires_at)}` : "&bull; Non-edible &rarr; Biogas Plant"}
        </div>
      </article>
    `
      )
      .join("");
  }

  function renderEdibleListings() {
    const filter = document.getElementById("statusFilter").value;
    const grid = document.getElementById("edibleListingsGrid");
    const select = document.getElementById("requestDonationSelect");

    const edible = state.donations.filter((d) => d.condition_type === "edible");
    const filtered = filter === "all" ? edible : edible.filter((d) => d.status === filter);

    grid.innerHTML = filtered.length
      ? filtered
          .map(
            (d) => `
          <article class="item-card">
            <div class="item-top">
              <h4>${escapeHtml(d.food_item)}</h4>
              <span class="badge ${statusBadgeClass(d.status)}">${escapeHtml(d.status)}</span>
            </div>
            <div class="item-meta"><strong>Donor:</strong> ${escapeHtml(d.donor_name)} (${escapeHtml(d.donor_type)})</div>
            <div class="item-meta"><strong>Quantity:</strong> ${d.quantity_kg} kg (~${d.servings} servings)</div>
            <div class="item-meta"><strong>Location:</strong> ${escapeHtml(d.location)}</div>
            <div class="item-meta"><strong>Prepared:</strong> ${escapeHtml(d.prepared_at)} &bull; <strong>Expiry:</strong> ${escapeHtml(d.expires_at)}</div>
            ${
              d.status === "Available"
                ? `<button class="btn btn-secondary btn-sm" data-pick-donation="${d.id}">Select to Request</button>`
                : ""
            }
          </article>
        `
          )
          .join("")
      : `<p class="muted">No edible listings match this filter.</p>`;

    const available = edible.filter((d) => d.status === "Available");
    select.innerHTML = available.length
      ? available
          .map(
            (d) =>
              `<option value="${d.id}">#${d.id} — ${escapeHtml(d.food_item)} (${d.quantity_kg} kg, ${escapeHtml(d.donor_name)})</option>`
          )
          .join("")
      : `<option value="">No available edible donations right now</option>`;
  }

  function renderRequestsAndDelivery() {
    const reqList = document.getElementById("requestsList");
    const queue = document.getElementById("deliveryQueue");

    reqList.innerHTML = state.requests.length
      ? state.requests
          .map(
            (r) => `
          <article class="item-card">
            <div class="item-top">
              <div>
                <h4>${escapeHtml(r.organization_name)} (${escapeHtml(r.organization_type)})</h4>
                <div class="item-meta">${escapeHtml(r.food_item)} from ${escapeHtml(r.donor_name)}</div>
              </div>
              <span class="badge ${statusBadgeClass(r.delivery_status)}">${escapeHtml(r.delivery_status)}</span>
            </div>
            <div class="item-meta">Servings: ${r.requested_servings} &bull; Drop-off: ${escapeHtml(r.delivery_address)}</div>
            <div class="item-meta">Rider: ${r.volunteer_name ? `${escapeHtml(r.volunteer_name)} (${escapeHtml(r.partner_network)})` : "Pending assignment"}</div>
          </article>
        `
          )
          .join("")
      : `<p class="muted">No food requests submitted yet.</p>`;

    queue.innerHTML = state.requests.length
      ? state.requests
          .map((r) => {
            const volunteerOptions = state.volunteers
              .map(
                (v) =>
                  `<option value="${v.id}" ${Number(r.volunteer_id) === Number(v.id) ? "selected" : ""}>${escapeHtml(v.name)} (${escapeHtml(v.partner_network)})</option>`
              )
              .join("");

            return `
          <article class="item-card">
            <div class="item-top">
              <div>
                <h4>Pickup #${r.id}: ${escapeHtml(r.donor_name)} &rarr; ${escapeHtml(r.organization_name)}</h4>
                <div class="item-meta">${escapeHtml(r.food_item)} (${r.quantity_kg} kg) &bull; ${escapeHtml(r.location)} &rarr; ${escapeHtml(r.delivery_address)}</div>
              </div>
              <span class="badge ${statusBadgeClass(r.delivery_status)}">${escapeHtml(r.delivery_status)}</span>
            </div>
            <div class="form-row">
              <select data-vol-select="${r.id}" aria-label="Assign volunteer for request ${r.id}">
                <option value="">-- Select Volunteer / Partner --</option>
                ${volunteerOptions}
              </select>
              <select data-status-select="${r.id}" aria-label="Update delivery status for request ${r.id}">
                ${["Requested", "Assigned", "In Transit", "Delivered"]
                  .map((st) => `<option value="${st}" ${r.delivery_status === st ? "selected" : ""}>${st}</option>`)
                  .join("")}
              </select>
            </div>
            <button class="btn btn-primary btn-sm" data-update-delivery="${r.id}">Update Dispatch Status</button>
          </article>
        `;
          })
          .join("")
      : `<p class="muted">No deliveries queued.</p>`;

    document.getElementById("volunteersList").innerHTML = state.volunteers
      .map(
        (v) => `
      <article class="item-card">
        <div class="item-top">
          <strong>${escapeHtml(v.name)}</strong>
          <span class="badge badge-available">${escapeHtml(v.partner_network)}</span>
        </div>
        <div class="item-meta">${escapeHtml(v.vehicle_type)} &bull; Zone: ${escapeHtml(v.zone)} &bull; ${v.deliveries_completed} deliveries</div>
      </article>
    `
      )
      .join("");
  }

  function renderNgoAudit() {
    const tbody = document.getElementById("ngoAuditTableBody");
    tbody.innerHTML = state.donations
      .map(
        (d) => `
      <tr>
        <td>#${d.id}</td>
        <td>${escapeHtml(d.donor_name)}</td>
        <td>${escapeHtml(d.food_item)}</td>
        <td>${d.quantity_kg}</td>
        <td>${d.condition_type === "edible" ? "Community Food" : "Biogas Plant"}</td>
        <td><span class="badge ${statusBadgeClass(d.status)}">${escapeHtml(d.status)}</span></td>
        <td>${d.ngo_verified ? `Verified (${escapeHtml(d.verified_by)})` : "Pending Audit"}</td>
        <td>
          ${
            d.ngo_verified
              ? `<span class="muted">Locked</span>`
              : `<button class="btn btn-secondary btn-sm" data-verify-donation="${d.id}">Verify</button>`
          }
        </td>
      </tr>
    `
      )
      .join("");
  }

  function renderBiogasBatches() {
    const container = document.getElementById("biogasBatchesList");
    container.innerHTML = state.biogas_batches
      .map(
        (b) => `
      <article class="item-card">
        <div class="item-top">
          <div>
            <h4>${escapeHtml(b.source_name)} &rarr; ${escapeHtml(b.plant_name)}</h4>
            <div class="item-meta">${b.waste_kg} kg spoiled food + ${b.water_liters} L water slurry</div>
          </div>
          <span class="badge badge-biogas">${escapeHtml(b.stage)}</span>
        </div>
        <div class="item-meta">
          <strong>${b.biogas_m3} m&sup3;</strong> biogas (${b.methane_pct}% CH&#8324;) &bull;
          <strong>${b.energy_kwh} kWh</strong> &bull;
          <strong>${b.organic_fertilizer_kg} kg</strong> organic manure
        </div>
      </article>
    `
      )
      .join("");
  }

  function renderSupportTickets() {
    const el = document.getElementById("supportTicketsList");
    el.innerHTML = state.support_tickets.length
      ? state.support_tickets
          .map(
            (t) => `
          <article class="item-card">
            <div class="item-top">
              <strong>${escapeHtml(t.subject)}</strong>
              <span class="badge badge-requested">${escapeHtml(t.status)}</span>
            </div>
            <div class="item-meta">${escapeHtml(t.name)} (${escapeHtml(t.role)}) &bull; ${escapeHtml(t.email)}</div>
            <p class="item-meta" style="margin:0.25rem 0 0">${escapeHtml(t.message)}</p>
          </article>
        `
          )
          .join("")
      : `<p class="muted">No support tickets logged.</p>`;
  }

  function updateBiogasSimulatorUI() {
    const wasteKg = Number(document.getElementById("simWasteRange").value);
    const methanePct = Number(document.getElementById("simMethaneRange").value);
    document.getElementById("simWasteLabel").textContent = `${wasteKg} kg`;
    document.getElementById("simMethaneLabel").textContent = `${methanePct}%`;

    const sim = simulateBiogasLocal(wasteKg, methanePct);
    document.getElementById("simResultsGrid").innerHTML = `
      <div class="sim-box"><span>Slurry Volume (1:1)</span><strong>${sim.slurry_total_liters} L</strong></div>
      <div class="sim-box"><span>Total Biogas</span><strong>${sim.biogas_m3} m&sup3;</strong></div>
      <div class="sim-box"><span>Methane (CH&#8324;)</span><strong>${sim.methane_m3} m&sup3;</strong></div>
      <div class="sim-box"><span>Gas Composition</span><strong>${sim.methane_pct}% CH&#8324; / ${sim.co2_pct}% CO&#8322;</strong></div>
      <div class="sim-box"><span>Energy Equivalent</span><strong>${sim.energy_kwh} kWh</strong></div>
      <div class="sim-box"><span>Cooking Fuel</span><strong>${sim.cooking_hours} hrs</strong></div>
      <div class="sim-box"><span>Organic Manure</span><strong>${sim.organic_fertilizer_kg} kg</strong></div>
      <div class="sim-box"><span>Landfill CO&#8322;e Saved</span><strong>${sim.landfill_co2e_avoided_kg} kg</strong></div>
    `;
  }

  function renderAll() {
    renderStats();
    renderFieldAnalytics();
    renderRecentUploads();
    renderEdibleListings();
    renderRequestsAndDelivery();
    renderNgoAudit();
    renderBiogasBatches();
    renderSupportTickets();
    updateBiogasSimulatorUI();
  }

  function switchTab(tabId) {
    document.querySelectorAll(".nav-link").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabId);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${tabId}`);
    });
    document.getElementById("mainNav").classList.remove("open");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function setupEvents() {
    document.querySelectorAll("[data-tab]").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.jump));
    });

    document.getElementById("navToggle").addEventListener("click", () => {
      const nav = document.getElementById("mainNav");
      const open = nav.classList.toggle("open");
      document.getElementById("navToggle").setAttribute("aria-expanded", String(open));
    });

    document.getElementById("conditionSelect").addEventListener("change", (e) => {
      document.getElementById("biogasPlantField").classList.toggle("hidden", e.target.value !== "spoiled");
    });

    document.getElementById("statusFilter").addEventListener("change", renderEdibleListings);
    document.getElementById("simWasteRange").addEventListener("input", updateBiogasSimulatorUI);
    document.getElementById("simMethaneRange").addEventListener("input", updateBiogasSimulatorUI);

    // Upload Food Form
    document.getElementById("donationForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());
      payload.quantity_kg = Number(payload.quantity_kg);
      if (payload.servings) payload.servings = Number(payload.servings);

      try {
        if (backendOnline) {
          await apiRequest("/api/donations", { method: "POST", body: JSON.stringify(payload) });
        } else {
          const local = loadLocalState();
          const nextId = Math.max(0, ...local.donations.map((d) => d.id)) + 1;
          const isEdible = payload.condition_type === "edible";
          const servings = isEdible ? (payload.servings || Math.round(payload.quantity_kg / 0.45)) : 0;
          const now = new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC";
          local.donations.unshift({
            id: nextId,
            donor_name: payload.donor_name,
            donor_type: payload.donor_type,
            food_item: payload.food_item,
            category: payload.category,
            quantity_kg: payload.quantity_kg,
            servings,
            prepared_at: payload.prepared_at || "Just now",
            expires_at: isEdible ? (payload.expires_at || "6 hours") : "Non-Edible",
            location: payload.location,
            condition_type: payload.condition_type,
            status: isEdible ? "Available" : "Diverted to Biogas",
            ngo_verified: 0,
            verified_by: "",
            created_at: now
          });
          if (!isEdible) {
            const sim = simulateBiogasLocal(payload.quantity_kg);
            local.biogas_batches.unshift({
              id: Math.max(0, ...local.biogas_batches.map((b) => b.id)) + 1,
              source_name: payload.donor_name,
              donation_id: nextId,
              ...sim,
              plant_name: payload.plant_name || "Kamkole Community Biogas Plant",
              stage: "Input Slurry Formation",
              recorded_at: now
            });
          }
          saveLocalState(local);
        }
        e.target.reset();
        document.getElementById("biogasPlantField").classList.add("hidden");
        showToast(
          payload.condition_type === "spoiled"
            ? "Spoiled food routed automatically to the Biogas Plant module."
            : "Edible surplus uploaded and published to NGOs!"
        );
        await refreshData();
      } catch (err) {
        showToast(err.message, true);
      }
    });

    // Food Request Form
    document.getElementById("requestForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());
      if (!payload.donation_id) {
        showToast("No available edible donation selected.", true);
        return;
      }
      payload.donation_id = Number(payload.donation_id);
      if (payload.requested_servings) payload.requested_servings = Number(payload.requested_servings);

      try {
        if (backendOnline) {
          await apiRequest("/api/requests", { method: "POST", body: JSON.stringify(payload) });
        } else {
          const local = loadLocalState();
          const donation = local.donations.find((d) => d.id === payload.donation_id);
          if (!donation || donation.status !== "Available") throw new Error("Selected donation is no longer available.");
          const now = new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC";
          local.requests.unshift({
            id: Math.max(0, ...local.requests.map((r) => r.id)) + 1,
            donation_id: donation.id,
            organization_name: payload.organization_name,
            organization_type: payload.organization_type,
            requested_servings: payload.requested_servings || donation.servings,
            contact_person: payload.contact_person,
            delivery_address: payload.delivery_address,
            volunteer_id: null,
            volunteer_name: null,
            partner_network: null,
            delivery_status: "Requested",
            notes: payload.notes || "",
            donor_name: donation.donor_name,
            food_item: donation.food_item,
            quantity_kg: donation.quantity_kg,
            location: donation.location,
            created_at: now,
            updated_at: now
          });
          donation.status = "Requested";
          saveLocalState(local);
        }
        e.target.reset();
        showToast("Food request submitted! Volunteers can now accept pickup.");
        await refreshData();
      } catch (err) {
        showToast(err.message, true);
      }
    });

    // Volunteer Registration Form
    document.getElementById("volunteerForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = Object.fromEntries(new FormData(e.target).entries());
      try {
        if (backendOnline) {
          await apiRequest("/api/volunteers", { method: "POST", body: JSON.stringify(payload) });
        } else {
          const local = loadLocalState();
          local.volunteers.unshift({
            id: Math.max(0, ...local.volunteers.map((v) => v.id)) + 1,
            ...payload,
            availability: "Available",
            deliveries_completed: 0,
            created_at: new Date().toISOString()
          });
          saveLocalState(local);
        }
        e.target.reset();
        showToast("Volunteer registered to the delivery network!");
        await refreshData();
      } catch (err) {
        showToast(err.message, true);
      }
    });

    // Support Form
    document.getElementById("supportForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = Object.fromEntries(new FormData(e.target).entries());
      try {
        if (backendOnline) {
          await apiRequest("/api/support", { method: "POST", body: JSON.stringify(payload) });
        } else {
          const local = loadLocalState();
          local.support_tickets.unshift({
            id: Math.max(0, ...local.support_tickets.map((t) => t.id)) + 1,
            ...payload,
            status: "Open",
            created_at: new Date().toISOString()
          });
          saveLocalState(local);
        }
        e.target.reset();
        showToast("Support ticket received. Thank you for reaching out!");
        await refreshData();
      } catch (err) {
        showToast(err.message, true);
      }
    });

    // Delegated Click Actions
    document.body.addEventListener("click", async (e) => {
      const pickBtn = e.target.closest("[data-pick-donation]");
      if (pickBtn) {
        document.getElementById("requestDonationSelect").value = pickBtn.dataset.pickDonation;
        document.getElementById("requestForm").scrollIntoView({ behavior: "smooth" });
        return;
      }

      const updateBtn = e.target.closest("[data-update-delivery]");
      if (updateBtn) {
        const reqId = Number(updateBtn.dataset.updateDelivery);
        const volIdVal = document.querySelector(`[data-vol-select="${reqId}"]`).value;
        const statusVal = document.querySelector(`[data-status-select="${reqId}"]`).value;
        try {
          if (backendOnline) {
            await apiRequest(`/api/requests/${reqId}/delivery`, {
              method: "PATCH",
              body: JSON.stringify({
                delivery_status: statusVal,
                volunteer_id: volIdVal ? Number(volIdVal) : null
              })
            });
          } else {
            const local = loadLocalState();
            const req = local.requests.find((r) => r.id === reqId);
            if (!req) throw new Error("Request not found");
            const vol = volIdVal ? local.volunteers.find((v) => v.id === Number(volIdVal)) : null;
            req.delivery_status = statusVal;
            req.volunteer_id = vol ? vol.id : null;
            req.volunteer_name = vol ? vol.name : null;
            req.partner_network = vol ? vol.partner_network : null;
            const donation = local.donations.find((d) => d.id === req.donation_id);
            if (donation) donation.status = statusVal;
            if (statusVal === "Delivered" && vol) vol.deliveries_completed += 1;
            saveLocalState(local);
          }
          showToast(`Delivery #${reqId} updated to '${statusVal}'.`);
          await refreshData();
        } catch (err) {
          showToast(err.message, true);
        }
        return;
      }

      const verifyBtn = e.target.closest("[data-verify-donation]");
      if (verifyBtn) {
        const donationId = Number(verifyBtn.dataset.verifyDonation);
        try {
          if (backendOnline) {
            await apiRequest(`/api/donations/${donationId}/verify`, {
              method: "PATCH",
              body: JSON.stringify({ verified_by: "NGO Monitoring Officer" })
            });
          } else {
            const local = loadLocalState();
            const donation = local.donations.find((d) => d.id === donationId);
            if (donation) {
              donation.ngo_verified = 1;
              donation.verified_by = "NGO Monitoring Officer";
            }
            saveLocalState(local);
          }
          showToast(`Donation #${donationId} verified by NGO monitor.`);
          await refreshData();
        } catch (err) {
          showToast(err.message, true);
        }
      }
    });

    // Export CSV
    document.getElementById("exportCsvBtn").addEventListener("click", () => {
      if (backendOnline) {
        window.location.href = "/api/export/ngo-report.csv";
        return;
      }
      const headers = ["ID", "Donor", "Food Item", "Qty (kg)", "Condition", "Status", "NGO Verified", "Location"];
      const rows = state.donations.map((d) => [
        d.id,
        d.donor_name,
        d.food_item,
        d.quantity_kg,
        d.condition_type,
        d.status,
        d.ngo_verified ? "Yes" : "Pending",
        d.location
      ]);
      const csvText = [headers, ...rows]
        .map((row) => row.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","))
        .join("\n");
      const blob = new Blob([csvText], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "ngo_monitoring_report.csv";
      a.click();
      URL.revokeObjectURL(url);
    });

    // Reset Demo Data
    document.getElementById("resetDemoBtn").addEventListener("click", async () => {
      try {
        if (backendOnline) {
          await apiRequest("/api/admin/reset", { method: "POST", body: "{}" });
        } else {
          localStorage.removeItem(STORAGE_KEY);
        }
        showToast("Demo database restored to initial SIP sample records.");
        await refreshData();
      } catch (err) {
        showToast(err.message, true);
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    setupEvents();
    refreshData();
  });
})();
