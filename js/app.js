(() => {
  const RF = window.RF, root = document.body.dataset.root || "";
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const money = v => "$" + (Math.round(v * 100) / 100).toLocaleString("en-US", {minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2});
  const DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
  const isoToday = () => { const d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); };
  const weekday = iso => (new Date(iso + "T12:00:00").getDay() + 6) % 7; // 0 = Mon
  const nice = iso => new Date(iso + "T12:00:00").toLocaleDateString("en-GB", {weekday: "short", day: "numeric", month: "short", year: "numeric"});
  const wa = text => `https://wa.me/${RF.wa}?text=${encodeURIComponent(text)}`;
  const url = p => `${root}${p.kind === "tour" ? "tour" : "rent"}/${p.slug}.html`;

  // mobile menu
  const burger = $(".burger"), nav = $("#nav");
  burger && burger.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    burger.setAttribute("aria-expanded", open);
  });

  // ---------- booking card ----------
  const box = $("#book");
  const p = box && RF.products.find(x => x.slug === document.body.dataset.slug);
  if (box && p) {
    const params = new URLSearchParams(location.search);
    const min = p.minq || 1, max = p.maxq || 20;
    const state = {time: p.times.length === 1 ? p.times[0] : null, model: p.models ? p.models[0] : null, qty: min};
    const verb = p.kind === "tour" ? "Book this tour" : (p.kind === "transport" ? "Request a ride" : "Reserve");
    const chip = (group, v) => `<button type="button" data-g="${group}" data-v="${esc(v)}" aria-pressed="false">${esc(v)}</button>`;
    box.innerHTML = `
<form novalidate>
  <h3>${verb}</h3>
  <p class="from">${p.price ? `From <b>${money(p.price)}</b> ${esc(p.unit)}` : "Rates on request"}</p>
  <div class="fld"><label for="bd">Date</label><input type="date" id="bd" min="${isoToday()}" required><div class="hint" id="dh"></div></div>
  <div class="fld"><span class="lbl">Departure</span><div class="chips" id="times">${p.times.map(t => chip("time", t)).join("")}</div></div>
  ${p.models ? `<div class="fld"><span class="lbl">Model</span><div class="chips">${p.models.map(m => chip("model", m)).join("")}</div></div>` : ""}
  <div class="fld"><span class="lbl">${esc(p.qty)}</span>
    <div class="stepper"><span>${esc(p.qty)}<small>${p.minq ? `Minimum ${p.minq}` : ""}${p.maxq && p.maxq > 1 ? ` · maximum ${p.maxq}` : ""}</small></span>
    <div><button type="button" id="minus" aria-label="Fewer">−</button><output id="q">${min}</output><button type="button" id="plus" aria-label="More">+</button></div></div></div>
  ${p.addons ? `<div class="fld"><span class="lbl">Add-ons</span><div class="chips">${p.addons.map(a => chip("addon", a)).join("")}</div></div>` : ""}
  <div class="fld"><label for="bn">Your name</label><input id="bn" autocomplete="name" required></div>
  <div class="fld"><label for="bp">WhatsApp or email</label><input id="bp" autocomplete="tel" required></div>
  <div class="fld"><label for="bs">Cruise ship or hotel</label><input id="bs" placeholder="So we know where to meet you"></div>
  <div class="fld"><label for="bx">Notes</label><textarea id="bx" rows="2" placeholder="Anything we should know"></textarea></div>
  <div class="total"><span>${p.price ? "Estimated total" : "Price"}<br><span>We confirm before you pay</span></span><b id="tot"></b></div>
  <p class="err" id="err"></p>
  <button class="btn" type="submit">Send booking request</button>
  <a class="alt" href="mailto:reservation@rentofun.com">Prefer email? reservation@rentofun.com</a>
</form>
<div class="sent" role="status">
  <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="m7 12.5 3.2 3L17 9"/></svg>
  <h3>Request ready</h3><p id="sum"></p>
  <a class="btn" id="again" target="_blank" rel="noopener">Open WhatsApp</a>
  <a class="alt" id="mail">Send by email instead</a>
  <a class="alt" href="#" id="edit">Change details</a>
</div>`;

    const form = $("form", box), q = $("#q", box), tot = $("#tot", box), dateEl = $("#bd", box), hint = $("#dh", box), err = $("#err", box);
    const addons = new Set();
    if (params.get("date") && params.get("date") >= isoToday()) dateEl.value = params.get("date");
    const draw = () => {
      q.textContent = state.qty;
      $("#minus", box).disabled = state.qty <= min;
      $("#plus", box).disabled = state.qty >= max;
      tot.textContent = p.price ? money(p.price * state.qty) : "On request";
      box.querySelectorAll("[data-g]").forEach(b => {
        const g = b.dataset.g, v = b.dataset.v;
        b.setAttribute("aria-pressed", g === "addon" ? addons.has(v) : state[g] === v);
      });
      hint.textContent = "";
      if (dateEl.value && p.days && !p.days.includes(weekday(dateEl.value)))
        hint.textContent = `This one runs ${p.days.length === 1 ? DAYS[p.days[0]] + "days" : p.days.map(d => DAYS[d]).join(", ")}. Pick another date or send it anyway and we'll try to arrange it.`;
    };
    box.addEventListener("click", e => {
      const b = e.target.closest("[data-g]");
      if (!b) return;
      const g = b.dataset.g, v = b.dataset.v;
      if (g === "addon") addons.has(v) ? addons.delete(v) : addons.add(v); else state[g] = v;
      draw();
    });
    $("#minus", box).onclick = () => { state.qty = Math.max(min, state.qty - 1); draw(); };
    $("#plus", box).onclick = () => { state.qty = Math.min(max, state.qty + 1); draw(); };
    dateEl.addEventListener("change", draw);

    form.addEventListener("submit", e => {
      e.preventDefault();
      const name = $("#bn", box).value.trim(), contact = $("#bp", box).value.trim();
      const miss = [];
      if (!dateEl.value) miss.push("a date");
      if (!state.time) miss.push("a departure");
      if (!name) miss.push("your name");
      if (!contact) miss.push("a way to reach you");
      if (miss.length) { err.textContent = "Please add " + miss.join(", ") + "."; err.style.display = "block"; return; }
      err.style.display = "none";
      const lines = [
        `Hi Rento Fun! I'd like to book: ${p.name}`,
        `Date: ${nice(dateEl.value)}`,
        `Departure: ${state.time}`,
        state.model && `Model: ${state.model}`,
        `${p.qty}: ${state.qty}`,
        addons.size && `Add-ons: ${[...addons].join(", ")}`,
        p.price && `Estimated total: ${money(p.price * state.qty)}`,
        `Name: ${name}`,
        `Contact: ${contact}`,
        $("#bs", box).value.trim() && `Ship or hotel: ${$("#bs", box).value.trim()}`,
        $("#bx", box).value.trim() && `Notes: ${$("#bx", box).value.trim()}`,
      ].filter(Boolean);
      const text = lines.join("\n");
      $("#sum", box).textContent = `${p.name}, ${nice(dateEl.value)} at ${state.time}. ${p.qty}: ${state.qty}${p.price ? ", about " + money(p.price * state.qty) : ""}. Send it and we confirm on WhatsApp.`;
      $("#again", box).href = wa(text);
      $("#mail", box).href = `mailto:reservation@rentofun.com?subject=${encodeURIComponent("Booking request: " + p.name)}&body=${encodeURIComponent(text)}`;
      box.classList.add("done");
      window.open(wa(text), "_blank", "noopener");
    });
    $("#edit", box).addEventListener("click", e => { e.preventDefault(); box.classList.remove("done"); });
    draw();
  }

  // ---------- cruise planner ----------
  const planner = $("#planner");
  if (planner) {
    const pd = $("#pd"), fit = $("#fit");
    pd.min = isoToday(); pd.value = isoToday();
    const toH = t => { const [h, m] = t.split(":").map(Number); return h + m / 60; };
    const dur = h => { const m = Math.round(h * 60); return `${Math.floor(m / 60)}h${m % 60 ? " " + (m % 60) + "m" : ""}`; };
    const fmt = h => `${String(Math.floor(h)).padStart(2, "0")}:${String(Math.round((h % 1) * 60)).padStart(2, "0")}`;
    const run = () => {
      const day = weekday(pd.value), dock = toH($("#pa").value), board = toH($("#pb").value);
      if (board <= dock) { fit.innerHTML = `<p class="note">All aboard has to be later than docking.</p>`; return; }
      const rows = RF.products.filter(p => p.kind === "tour" || p.slug === "cruise-day-scooter").map(p => {
        if (p.days && !p.days.includes(day)) return {p, rank: 3, cls: "no", label: `Not on ${DAYS[day]}`, why: `Runs ${p.days.map(d => DAYS[d]).join(", ")}.`};
        if (p.slug === "cruise-day-scooter") {
          const out = Math.max(9, dock + 0.5);
          return board >= 16.5 && out < 16 ? {p, rank: 0, cls: "ok", label: "Fits", why: `Pick up from ${fmt(out)}, return by 16:00.`}
                                           : {p, rank: 3, cls: "no", label: "Too short", why: "Scooters return by 16:00."};
        }
        const clock = p.times.filter(t => t.includes(":"));
        if (!clock.length) return {p, rank: 0, cls: "ok", label: "Fits", why: p.times[0].includes("ship") ? "Timed to your ship. Pickup and drop-off at the terminal." : "Private, so we plan it around your ship."};
        const usable = clock.map(toH).filter(t => t >= dock + 0.5);
        if (!usable.length) return {p, rank: 3, cls: "no", label: "Too early", why: `Departs ${clock.join(" or ")}, before you're ashore.`};
        if (!p.dur) return {p, rank: 1, cls: "tight", label: "Ask us", why: `Departs ${fmt(usable[0])}. We confirm the return time for your ship.`};
        const best = usable.find(t => t + p.dur + 1 <= board);
        if (best !== undefined) return {p, rank: 0, cls: "ok", label: "Fits", why: `Depart ${fmt(best)}, back about ${fmt(best + p.dur)}. ${dur(board - best - p.dur)} to spare.`};
        const tight = usable.find(t => t + p.dur + 0.5 <= board);
        if (tight !== undefined) return {p, rank: 1, cls: "tight", label: "Tight", why: `Depart ${fmt(tight)}, back about ${fmt(tight + p.dur)}. Under an hour to spare.`};
        return {p, rank: 3, cls: "no", label: "Too long", why: `Takes ${p.durtxt.toLowerCase()}, more than your port time allows.`};
      }).sort((a, b) => a.rank - b.rank);
      fit.innerHTML = rows.map(r => `<a class="fitrow${r.rank === 3 ? " dim" : ""}" href="${url(r.p)}?date=${pd.value}">
        <div><h3>${esc(r.p.name)}</h3><p>${esc(r.why)}</p></div>
        <span class="price"><small>From</small>${r.p.price ? money(r.p.price) : "Ask"}</span>
        <span class="badge ${r.cls}">${r.label}</span></a>`).join("");
    };
    planner.addEventListener("submit", e => { e.preventDefault(); run(); });
    run();
  }

  // ---------- contact form ----------
  const cf = $("#contactform");
  cf && cf.addEventListener("submit", e => {
    e.preventDefault();
    const n = $("#cn").value.trim(), m = $("#cm").value.trim();
    if (!n || !m) return cf.reportValidity();
    window.open(wa(`Hi Rento Fun, this is ${n}.\n${m}`), "_blank", "noopener");
  });
})();
