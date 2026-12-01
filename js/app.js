(() => {
  const RF = window.RF, MAP = window.RF_MAP || null, root = document.body.dataset.root || "";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const money = v => "$" + (Math.round(v * 100) / 100).toLocaleString("en-US", {minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2});
  const DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
  const isoToday = () => { const d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); };
  const weekday = iso => (new Date(iso + "T12:00:00").getDay() + 6) % 7;
  const nice = iso => new Date(iso + "T12:00:00").toLocaleDateString("en-GB", {weekday: "short", day: "numeric", month: "short", year: "numeric"});
  const wa = text => `https://wa.me/${RF.wa}?text=${encodeURIComponent(text)}`;
  const url = p => `${root}${p.kind === "tour" ? "tour" : "rent"}/${p.slug}.html`;
  const bySlug = Object.fromEntries(RF.products.map(p => [p.slug, p]));
  const toH = t => { const [h, m] = t.split(":").map(Number); return h + m / 60; };
  const fmt = h => `${String(Math.floor(h)).padStart(2, "0")}:${String(Math.round((h % 1) * 60)).padStart(2, "0")}`;
  const span = h => { const m = Math.round(h * 60); return `${Math.floor(m / 60)}h${m % 60 ? " " + (m % 60) + "m" : ""}`; };
  const SVGNS = "http://www.w3.org/2000/svg";

  // remember the port day across pages
  const store = {
    get() { try { return JSON.parse(localStorage.getItem("rf-port") || "null"); } catch { return null; } },
    set(v) { try { localStorage.setItem("rf-port", JSON.stringify(v)); } catch {} },
  };

  // ---------- fit logic (shared) ----------
  function fitFor(p, iso, dock, board) {
    const day = weekday(iso);
    if (p.days && !p.days.includes(day)) return {rank: 3, cls: "no", label: `Not on ${DAYS[day]}`, why: `Runs ${p.days.map(d => DAYS[d]).join(", ")}.`};
    if (p.slug === "cruise-day-scooter") {
      const out = Math.max(9, dock + 0.5);
      return board >= 16.5 && out < 16 ? {rank: 0, cls: "ok", label: "Fits", why: `Pick up from ${fmt(out)}, return by 16:00.`}
                                       : {rank: 3, cls: "no", label: "Too short", why: "Scooters return by 16:00."};
    }
    const clock = p.times.filter(t => t.includes(":"));
    if (!clock.length) return {rank: 0, cls: "ok", label: "Fits", why: p.times[0].includes("ship") ? "Timed to your ship. Pickup and drop-off at the terminal." : "Private, so we plan it around your ship."};
    const usable = clock.map(toH).filter(t => t >= dock + 0.5);
    if (!usable.length) return {rank: 3, cls: "no", label: "Too early", why: `Departs ${clock.join(" or ")}, before you're ashore.`};
    if (!p.dur) return {rank: 1, cls: "tight", label: "Ask us", why: `Departs ${fmt(usable[0])}. We confirm the return time for your ship.`};
    const best = usable.find(t => t + p.dur + 1 <= board);
    if (best !== undefined) return {rank: 0, cls: "ok", label: "Fits", why: `Depart ${fmt(best)}, back about ${fmt(best + p.dur)}. ${span(board - best - p.dur)} to spare.`};
    const tight = usable.find(t => t + p.dur + 0.5 <= board);
    if (tight !== undefined) return {rank: 1, cls: "tight", label: "Tight", why: `Depart ${fmt(tight)}, back about ${fmt(tight + p.dur)}. Under an hour to spare.`};
    return {rank: 3, cls: "no", label: "Too long", why: `Takes ${p.durtxt.toLowerCase()}, more than your port time allows.`};
  }

  // ---------- menu ----------
  const burger = $(".burger"), nav = $("#nav");
  burger && burger.addEventListener("click", () => burger.setAttribute("aria-expanded", nav.classList.toggle("open")));

  // ---------- reveal ----------
  const io = "IntersectionObserver" in window && new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), {threshold: .15});
  $$(".reveal").forEach(el => io ? io.observe(el) : el.classList.add("in"));

  // ---------- map helpers ----------
  const el = (tag, attrs = {}, parent) => { const n = document.createElementNS(SVGNS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); parent && parent.appendChild(n); return n; };
  function baseMap(svg) {
    if (MAP.land) MAP.land.forEach(d => el("path", {d, class: "land"}, svg));
    if (MAP.water) MAP.water.forEach(d => el("path", {d, class: "water"}, svg));
  }
  function bbox(ids, pad) {
    const pts = ids.map(i => MAP.stops[i]).filter(Boolean);
    const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
    let x0 = Math.min(...xs) - pad, x1 = Math.max(...xs) + pad, y0 = Math.min(...ys) - pad, y1 = Math.max(...ys) + pad;
    const w = Math.max(x1 - x0, y1 - y0); const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    return `${cx - w / 2} ${cy - w / 2} ${w} ${w}`;
  }
  const stopName = id => (MAP && MAP.stops[id] && MAP.stops[id].name) || id;

  // mini maps on cards
  if (MAP) $$(".mini-map[data-route]").forEach(box => {
    const r = MAP.routes[box.dataset.route];
    if (!r) return;
    const svg = el("svg", {viewBox: MAP.viewBox, "aria-hidden": "true"}, box);
    baseMap(svg); el("path", {d: r.d, class: "route"}, svg);
    box.hidden = false;
  });

  // big route map on product page
  const big = $("[data-bigroute]");
  if (big && MAP) {
    const r = MAP.routes[big.dataset.bigroute];
    if (r) {
      const svg = el("svg", {viewBox: bbox(r.stops, 90), role: "img", "aria-label": "Route map"}, big);
      baseMap(svg);
      el("path", {d: r.d, class: "route"}, svg);
      [...new Set(r.stops)].forEach((id, i) => { const s = MAP.stops[id]; if (s) el("circle", {cx: s.x, cy: s.y, r: id.includes("pier") ? 9 : 7, class: id.includes("pier") ? "p" : ""}, svg); });
    } else big.parentElement.style.gridTemplateColumns = "1fr", big.remove();
  } else if (big) { big.parentElement.style.gridTemplateColumns = "1fr"; big.remove(); }

  // scene coordinates
  if (MAP) $$("[data-stop]").forEach(c => {
    const s = MAP.stops[c.dataset.stop];
    if (c.dataset.area) $("span", c).textContent = c.dataset.area;
    else if (s && s.lat) $("span", c).textContent = `${stopName(c.dataset.stop)} · ${Math.abs(s.lat).toFixed(3)}° N, ${Math.abs(s.lon).toFixed(3)}° W`;
    else c.remove();
  });
  if (!MAP) $$("[data-stop]").forEach(c => c.remove());

  // ---------- hero map ----------
  const card = $("#mapcard");
  if (card) {
    if (!MAP) {
      card.insertAdjacentHTML("beforeend", `<img src="img/341374.jpg" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.85">`);
    } else {
      const svg = el("svg", {viewBox: MAP.viewBox, class: "map", role: "img", "aria-label": "Map of Bonaire with Rento Fun tour routes"});
      card.prepend(svg);
      const defs = el("defs", {}, svg), pat = el("pattern", {id: "grid", width: 28, height: 28, patternUnits: "userSpaceOnUse"}, defs);
      el("circle", {cx: 2, cy: 2, r: 1.2, fill: "rgba(243,236,223,.16)"}, pat);
      el("rect", {x: -5000, y: -5000, width: 10000, height: 10000, class: "sea-grid"}, svg);
      baseMap(svg);
      const [vx, vy, vw, vh] = MAP.viewBox.split(/\s+/).map(Number);
      const nT = el("text", {x: vx + vw - 34, y: vy + vh - 26, class: "compass"}, svg); nT.textContent = "N ↑";
      const routes = {};
      for (const slug in MAP.routes) routes[slug] = el("path", {d: MAP.routes[slug].d, class: "route ghost"}, svg);
      const stopsOnRoute = {};
      for (const slug in MAP.routes) MAP.routes[slug].stops.forEach(id => (stopsOnRoute[id] = stopsOnRoute[id] || new Set()).add(slug));
      const stopEls = {};
      const pierId = Object.keys(MAP.stops).find(id => id.includes("pier"));
      for (const id in MAP.stops) {
        if (!stopsOnRoute[id] && id !== pierId) continue;
        const s = MAP.stops[id], isPier = id === pierId;
        const g = el("g", {class: "stop" + (isPier ? " pier label" : ""), tabindex: 0, role: "button", "aria-label": s.name}, svg);
        if (isPier) el("circle", {cx: s.x, cy: s.y, r: 14, class: "pulse"}, g);
        el("circle", {cx: s.x, cy: s.y, r: isPier ? 14 : 10}, g);
        const left = s.x > vx + vw * .62;
        const t = el("text", {x: s.x + (left ? -20 : 20), y: s.y + 8, "text-anchor": left ? "end" : "start"}, g);
        t.textContent = isPier ? "Cruise pier · start here" : s.name;
        stopEls[id] = g;
        g.addEventListener("click", e => { e.stopPropagation(); showStop(id); });
        g.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); showStop(id); } });
      }
      // photos per stop, from the scenes + product cards
      const SP = window.RF_STOP_PHOTOS || {};
      const pop = document.createElement("div"); pop.className = "popup"; card.appendChild(pop);
      function showStop(id) {
        const s = MAP.stops[id], on = [...(stopsOnRoute[id] || [])].map(sl => bySlug[sl]).filter(Boolean);
        const photo = SP[id];
        pop.innerHTML = `<button type="button" aria-label="Close">×</button>${photo ? `<img src="${root}img/${photo}" alt="">` : ""}<div><h4>${esc(s.name)}</h4><p>${on.length ? "On: " + on.map(p => esc(p.name)).join(", ") : "Where every tour starts. Turn left out of the terminal."}</p></div>`;
        $("button", pop).onclick = () => pop.classList.remove("show");
        const rect = card.getBoundingClientRect(), pt = svg.createSVGPoint(); pt.x = s.x; pt.y = s.y;
        const sp = pt.matrixTransform(svg.getScreenCTM());
        let x = sp.x - rect.left - 125, y = sp.y - rect.top - (photo ? 250 : 110);
        x = Math.max(10, Math.min(rect.width - 260, x)); if (y < 10) y = sp.y - rect.top + 18;
        pop.style.left = x + "px"; pop.style.top = y + "px";
        pop.classList.add("show");
        if (on.length && !on.some(p => p.slug === active)) select(on[0].slug, true);
      }
      card.addEventListener("click", () => pop.classList.remove("show"));
      let active = null;
      const pick = $("#picker");
      function select(slug, keepPop) {
        active = slug;
        if (!keepPop) pop.classList.remove("show");
        for (const s in routes) routes[s].setAttribute("class", "route " + (s === slug ? "on" : "ghost"));
        const r = MAP.routes[slug];
        if (routes[slug]) svg.appendChild(routes[slug]), Object.values(stopEls).forEach(g => svg.appendChild(g));
        for (const id in stopEls) stopEls[id].classList.toggle("on", !!r && r.stops.includes(id));
        $$("button", pick).forEach(b => b.setAttribute("aria-pressed", b.dataset.route === slug));
        const p = bySlug[slug];
        if (p) {
          $("#maptitle").firstChild.textContent = p.name;
          $("#mapsub").textContent = `${p.durtxt} · from ${p.price ? money(p.price) : "ask"} · ${r ? [...new Set(r.stops)].length - 1 + " stops" : ""}`;
          $("#mapnote").textContent = r ? [...new Set(r.stops)].map(stopName).join(" → ") : p.short;
          $("#maplink").href = url(p); $("#maplink").textContent = "Book this tour →";
        }
      }
      pick.addEventListener("click", e => { const b = e.target.closest("button"); if (b) select(b.dataset.route); });
      // gentle autoplay until the visitor touches it
      const order = $$("button", pick).map(b => b.dataset.route).filter(s => MAP.routes[s]);
      let i = 0, auto = setInterval(() => select(order[i++ % order.length]), 3800);
      const stop = () => clearInterval(auto);
      ["pointerdown", "keydown", "focusin"].forEach(ev => card.parentElement.addEventListener(ev, stop, {once: true}));
      select(order[0]); i = 1;
    }
  }

  // ---------- stops: pinned map follows the cards ----------
  const sm = $("#stopmap");
  if (sm && MAP) {
    const full = MAP.viewBox.split(/\s+/).map(Number);
    const svg = el("svg", {viewBox: MAP.viewBox, role: "img", "aria-label": "Map of the stop you are reading about"}, sm);
    baseMap(svg);
    const routeEls = {};
    for (const slug in MAP.routes) routeEls[slug] = el("path", {d: MAP.routes[slug].d, class: "route"}, svg);
    const cards = $$("[data-stopcard]");
    const ids = cards.map(c => c.dataset.stopcard).filter(id => MAP.stops[id]);
    const dots = {};
    ids.forEach(id => { const s = MAP.stops[id]; dots[id] = el("circle", {cx: s.x, cy: s.y, r: 11, class: "dot"}, svg); });
    const pier = Object.keys(MAP.stops).find(id => id.includes("pier"));
    if (pier) { const s = MAP.stops[pier]; el("circle", {cx: s.x, cy: s.y, r: 12, class: "here"}, svg); const t = el("text", {x: s.x - 22, y: s.y + 8, "text-anchor": "end"}, svg); t.textContent = "Cruise pier"; }
    const ring = el("circle", {r: 16, class: "ring"}, svg), here = el("circle", {r: 13, class: "here"}, svg);
    const label = el("text", {}, svg);
    let vb = full.slice(), target = full.slice(), raf = null;
    const tick = () => {
      vb = vb.map((v, i) => v + (target[i] - v) * 0.12);
      svg.setAttribute("viewBox", vb.map(v => v.toFixed(1)).join(" "));
      if (vb.some((v, i) => Math.abs(v - target[i]) > 0.5)) raf = requestAnimationFrame(tick); else raf = null;
    };
    const fly = (cx, cy, w) => {
      const ratio = sm.clientHeight / Math.max(1, sm.clientWidth), h = w * ratio;
      target = [cx - w / 2, cy - h / 2, w, h];
      if (!raf) raf = requestAnimationFrame(tick);
    };
    const show = id => {
      const s = MAP.stops[id]; if (!s) return;
      cards.forEach(c => c.classList.toggle("on", c.dataset.stopcard === id));
      for (const sl in routeEls) routeEls[sl].classList.toggle("hit", MAP.routes[sl].stops.includes(id));
      for (const d in dots) dots[d].classList.toggle("dim", d === id);
      [ring, here].forEach(c => { c.setAttribute("cx", s.x); c.setAttribute("cy", s.y); });
      const left = s.x > full[0] + full[2] * 0.6;
      label.setAttribute("x", s.x + (left ? -26 : 26)); label.setAttribute("y", s.y + 8);
      const area = (cards.find(c => c.dataset.stopcard === id) || {}).querySelector?.("[data-area]")?.dataset.area;
      label.setAttribute("text-anchor", left ? "end" : "start"); label.textContent = area || s.name;
      fly(s.x + (left ? -full[2] * 0.1 : full[2] * 0.1), s.y, full[2] * 0.62);
    };
    const obs = new IntersectionObserver(es => {
      const vis = es.filter(e => e.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (vis) show(vis.target.dataset.stopcard);
    }, {rootMargin: "-40% 0px -40% 0px", threshold: [0, .25, .5, 1]});
    cards.forEach(c => obs.observe(c));
    cards.forEach(c => c.addEventListener("mouseenter", () => show(c.dataset.stopcard)));
    if (ids[0]) show(ids[0]);
    addEventListener("resize", () => ids[0] && show(($(".stopcard.on") || cards[0]).dataset.stopcard));
  } else if (sm) { sm.remove(); }

  // ---------- hero port-day ----------
  const dock = $("#dock");
  if (dock) {
    const saved = store.get();
    $("#dd").min = isoToday(); $("#dd").value = saved && saved.d >= isoToday() ? saved.d : isoToday();
    if (saved) { $("#da").value = saved.a; $("#db").value = saved.b; }
    const run = () => {
      const d = $("#dd").value, a = toH($("#da").value || "08:00"), b = toH($("#db").value || "17:00");
      if (!d || b <= a) return;
      store.set({d, a: $("#da").value, b: $("#db").value});
      const tours = RF.products.filter(p => p.kind === "tour");
      let n = 0;
      tours.forEach(p => {
        const f = fitFor(p, d, a, b), btn = $(`#picker [data-route="${p.slug}"]`);
        if (f.rank < 3) n++;
        if (btn) { const m = $(".fitmark", btn); m.hidden = false; m.className = "fitmark " + f.cls; m.textContent = f.label; btn.classList.toggle("nofit", f.rank === 3); }
      });
      $("#fitcount").textContent = n;
      $("#fittext").textContent = ` of ${tours.length} tours fit ${nice(d).replace(/ \d{4}$/, "")}, ${span(b - a)} ashore`;
      $("#fitlink").href = `cruise-passengers.html?d=${d}`;
    };
    dock.addEventListener("input", run); dock.addEventListener("submit", e => { e.preventDefault(); location.href = $("#fitlink").href; });
    run();
  }

  // ---------- booking card ----------
  const box = $("#book");
  const p = box && bySlug[document.body.dataset.slug];
  if (box && p) {
    const params = new URLSearchParams(location.search), saved = store.get();
    const min = p.minq || 1, max = p.maxq || 20;
    const state = {time: p.times.length === 1 ? p.times[0] : null, model: p.models ? p.models[0] : null, qty: min};
    const verb = p.kind === "tour" ? "Book this tour" : (p.kind === "transport" ? "Request a ride" : "Reserve");
    const chip = (g, v) => `<button type="button" data-g="${g}" data-v="${esc(v)}" aria-pressed="false">${esc(v)}</button>`;
    box.innerHTML = `
<form novalidate>
  <h3>${verb}</h3>
  <p class="from">${p.price ? `From <b>${money(p.price)}</b> ${esc(p.unit)}` : "Rates on request"}</p>
  <div class="fld"><span class="lbl">Date</span><input type="hidden" id="bd"><div class="cal" id="cal"></div><div class="hint" id="dh"></div></div>
  <div class="fld"><span class="lbl">Departure</span><div class="chips">${p.times.map(t => chip("time", t)).join("")}</div></div>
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
    const pre = params.get("date") || (saved && saved.d);
    if (pre && pre >= isoToday()) dateEl.value = pre;
    // ---- availability calendar ----
    const cal = $("#cal", box);
    const today = isoToday();
    const runs = iso => !p.days || p.days.includes(weekday(iso));
    let view = (dateEl.value || today).slice(0, 7);
    const isoOf = (y, m, d) => `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const drawCal = () => {
      const [y, m] = view.split("-").map(Number);
      const first = new Date(y, m - 1, 1), lead = (first.getDay() + 6) % 7, n = new Date(y, m, 0).getDate();
      const canBack = view > today.slice(0, 7);
      let cells = "";
      for (let i = 0; i < lead; i++) cells += `<span></span>`;
      for (let d = 1; d <= n; d++) {
        const iso = isoOf(y, m, d), past = iso < today, on = runs(iso), sel = iso === dateEl.value, ship = saved && saved.d === iso;
        const cls = ["day", past ? "past" : on ? "run" : "off", sel ? "sel" : "", ship ? "ship" : "", iso === today ? "today" : ""].join(" ");
        const why = past ? "Past" : on ? `Runs ${p.times.join(", ")}` : "Not running this day";
        cells += `<button type="button" class="${cls}" data-day="${iso}" ${past ? "disabled" : ""} aria-pressed="${sel}" aria-label="${nice(iso)}: ${why}${ship ? ", your port day" : ""}" title="${why}">${d}</button>`;
      }
      cal.innerHTML = `<div class="cal-h"><button type="button" class="nav-b" data-nav="-1" ${canBack ? "" : "disabled"} aria-label="Previous month">‹</button>
        <b>${first.toLocaleDateString("en-GB", {month: "long", year: "numeric"})}</b>
        <button type="button" class="nav-b" data-nav="1" aria-label="Next month">›</button></div>
        <div class="cal-w">${["M","T","W","T","F","S","S"].map(x => `<span>${x}</span>`).join("")}</div>
        <div class="cal-g">${cells}</div>
        <div class="cal-k"><span><i class="k run"></i>Runs</span><span><i class="k off"></i>Not running</span>${saved ? `<span><i class="k ship"></i>Your port day</span>` : ""}</div>`;
    };
    cal.addEventListener("click", e => {
      const nb = e.target.closest("[data-nav]");
      if (nb) { const [y, m] = view.split("-").map(Number); const d = new Date(y, m - 1 + Number(nb.dataset.nav), 1); view = isoOf(d.getFullYear(), d.getMonth() + 1, 1).slice(0, 7); drawCal(); return; }
      const b = e.target.closest("[data-day]");
      if (b && !b.disabled) { dateEl.value = b.dataset.day; drawCal(); draw(); }
    });
    // jump to the first running day if nothing chosen
    if (!dateEl.value) { const d = new Date(today + "T12:00:00"); for (let i = 0; i < 60; i++) { const iso = isoOf(d.getFullYear(), d.getMonth() + 1, d.getDate()); if (runs(iso)) { view = iso.slice(0, 7); break; } d.setDate(d.getDate() + 1); } }
    drawCal();
    const draw = () => {
      q.textContent = state.qty;
      $("#minus", box).disabled = state.qty <= min; $("#plus", box).disabled = state.qty >= max;
      tot.textContent = p.price ? money(p.price * state.qty) : "On request";
      $$("[data-g]", box).forEach(b => b.setAttribute("aria-pressed", b.dataset.g === "addon" ? addons.has(b.dataset.v) : state[b.dataset.g] === b.dataset.v));
      hint.textContent = "";
      if (dateEl.value && p.days && !p.days.includes(weekday(dateEl.value)))
        hint.textContent = `This one runs ${p.days.length === 1 ? DAYS[p.days[0]] + "days" : p.days.map(d => DAYS[d]).join(", ")}. Pick another date, or send it anyway and we'll try to arrange it.`;
      else if (dateEl.value && saved && saved.d === dateEl.value && p.kind === "tour") {
        const f = fitFor(p, dateEl.value, toH(saved.a), toH(saved.b));
        hint.textContent = `Your ship: ${saved.a} to ${saved.b}. ${f.label}. ${f.why}`;
      }
    };
    box.addEventListener("click", e => {
      const b = e.target.closest("[data-g]"); if (!b) return;
      const g = b.dataset.g, v = b.dataset.v;
      if (g === "addon") addons.has(v) ? addons.delete(v) : addons.add(v); else state[g] = v;
      draw();
    });
    $("#minus", box).onclick = () => { state.qty = Math.max(min, state.qty - 1); draw(); };
    $("#plus", box).onclick = () => { state.qty = Math.min(max, state.qty + 1); draw(); };
    dateEl.addEventListener("change", draw);
    form.addEventListener("submit", e => {
      e.preventDefault();
      const name = $("#bn", box).value.trim(), contact = $("#bp", box).value.trim(), miss = [];
      if (!dateEl.value) miss.push("a date");
      if (!state.time) miss.push("a departure");
      if (!name) miss.push("your name");
      if (!contact) miss.push("a way to reach you");
      if (miss.length) { err.textContent = "Please add " + miss.join(", ") + "."; err.style.display = "block"; return; }
      err.style.display = "none";
      const text = [
        `Hi Rento Fun! I'd like to book: ${p.name}`, `Date: ${nice(dateEl.value)}`, `Departure: ${state.time}`,
        state.model && `Model: ${state.model}`, `${p.qty}: ${state.qty}`, addons.size && `Add-ons: ${[...addons].join(", ")}`,
        p.price && `Estimated total: ${money(p.price * state.qty)}`, `Name: ${name}`, `Contact: ${contact}`,
        $("#bs", box).value.trim() && `Ship or hotel: ${$("#bs", box).value.trim()}`, $("#bx", box).value.trim() && `Notes: ${$("#bx", box).value.trim()}`,
      ].filter(Boolean).join("\n");
      $("#sum", box).textContent = `${p.name}, ${nice(dateEl.value)} at ${state.time}. ${p.qty}: ${state.qty}${p.price ? ", about " + money(p.price * state.qty) : ""}. Send it and we confirm on WhatsApp.`;
      $("#again", box).href = wa(text);
      $("#mail", box).href = `mailto:reservation@rentofun.com?subject=${encodeURIComponent("Booking request: " + p.name)}&body=${encodeURIComponent(text)}`;
      box.classList.add("done");
      window.open(wa(text), "_blank", "noopener");
    });
    $("#edit", box).addEventListener("click", e => { e.preventDefault(); box.classList.remove("done"); });
    draw();
  }

  // ---------- planner page ----------
  const planner = $("#planner");
  if (planner) {
    const pd = $("#pd"), fit = $("#fit"), saved = store.get(), qd = new URLSearchParams(location.search).get("d");
    pd.min = isoToday();
    pd.value = (qd && qd >= isoToday() && qd) || (saved && saved.d >= isoToday() && saved.d) || isoToday();
    if (saved) { $("#pa").value = saved.a; $("#pb").value = saved.b; }
    const run = () => {
      const dock = toH($("#pa").value), board = toH($("#pb").value);
      if (board <= dock) { fit.innerHTML = `<p class="note">All aboard has to be later than docking.</p>`; return; }
      store.set({d: pd.value, a: $("#pa").value, b: $("#pb").value});
      fit.innerHTML = RF.products.filter(p => p.kind === "tour" || p.slug === "cruise-day-scooter")
        .map(p => ({p, ...fitFor(p, pd.value, dock, board)})).sort((a, b) => a.rank - b.rank)
        .map(r => `<a class="fitrow${r.rank === 3 ? " dim" : ""}" href="${url(r.p)}?date=${pd.value}">
          <div class="thumb">${r.p.img ? `<img src="${root}img/${r.p.img}" alt="" loading="lazy">` : ""}</div>
          <div><h3>${esc(r.p.name)}</h3><p>${esc(r.why)}</p></div>
          <span class="price"><small>From</small>${r.p.price ? money(r.p.price) : "Ask"}</span>
          <span class="badge ${r.cls}">${r.label}</span></a>`).join("");
    };
    planner.addEventListener("submit", e => { e.preventDefault(); run(); });
    planner.addEventListener("change", run);
    run();
  }

  // ---------- contact ----------
  const cf = $("#contactform");
  cf && cf.addEventListener("submit", e => {
    e.preventDefault();
    const n = $("#cn").value.trim(), m = $("#cm").value.trim();
    if (!n || !m) return cf.reportValidity();
    window.open(wa(`Hi Rento Fun, this is ${n}.\n${m}`), "_blank", "noopener");
  });
})();
