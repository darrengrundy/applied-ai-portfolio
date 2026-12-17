// Yard Turn simulator. Seeded, deterministic, runs in the browser and in Node.
// Same trucks, same random draws, two processes: A (as it was) and B (after the kaizen).
// Times are in seconds from midnight. Patterns are fitted to a 2022 yard study; all names are made up.
(function (root) {
  'use strict';

  // ---- seeded random -------------------------------------------------------
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function normal(r) { let u = 0, v = 0; while (!u) u = r(); while (!v) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  // lognormal with a given mean and shape
  function logn(r, mean, sigma) { const mu = Math.log(mean) - sigma * sigma / 2; return Math.exp(mu + sigma * normal(r)); }
  function poisson(r, lam) { const L = Math.exp(-lam); let k = 0, p = 1; do { k++; p *= r(); } while (p > L); return k - 1; }
  function pick(r, table) { let x = r() * table.reduce((s, t) => s + t[1], 0); for (const t of table) { x -= t[1]; if (x <= 0) return t[0]; } return table[table.length - 1][0]; }

  // ---- calibration (from the 2022 yard log and time study) -----------------
  // Arrivals per hour over a 5-day week (244 visits).
  const ARRIVALS = { 5: 31, 6: 19, 7: 21, 8: 13, 9: 17, 10: 23, 11: 14, 12: 31, 13: 20, 14: 25, 15: 20, 16: 7, 17: 3 };
  // Vehicle mix and base load-and-restrain seconds.
  const VEHICLES = [
    ['Bogie tray', 62, 760], ['4–6 t tilt tray', 54, 620], ['Twin steer', 48, 700], ['Float', 36, 1020],
    ['Crane truck', 18, 520], ['Hook lift', 11, 420], ['Ute or van', 4, 260]
  ];
  const ASSETS = [['Boom lift', 30], ['Scissor lift', 22], ['Forklift', 12], ['Excavator', 10], ['Telehandler', 8], ['Roller', 6], ['Light tower', 7], ['Generator', 5]];
  const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
  const BAYS = 6, SLOTS = 64;

  const DEFAULTS = { yardStaff: 2, preStaged: 80, digital: true, fuelCell: true, smooth: false };

  // ---- trucks for one day: everything random is drawn here, once ------------
  function makeDay(day, seed) {
    if (!Number.isInteger(day) || day < 0 || day >= DAYS.length) throw new Error('day must be 0 to 4');
    if (!Number.isInteger(seed) || seed < 0 || seed > 4294967295) throw new Error('seed must be an unsigned 32-bit integer');
    const r = rng(seed * 1000 + day * 77 + 13);
    const trucks = [];
    for (const h in ARRIVALS) {
      const n = poisson(r, ARRIVALS[h] / 5);
      for (let i = 0; i < n; i++) trucks.push({ t: (+h) * 3600 + Math.floor(r() * 3600) });
    }
    trucks.sort((a, b) => a.t - b.t);
    const carriers = ['Own fleet', 'Own fleet', 'Contractor A', 'Contractor A', 'Contractor B', 'Customer'];
    trucks.forEach((k, i) => {
      const v = pick(r, VEHICLES.map(x => [x, x[1]]));
      k.id = DAYS[day].toUpperCase() + '-' + String(i + 1).padStart(3, '0');
      k.job = r() < 0.51 ? 'Pickup' : 'Delivery';
      k.vehicle = v[0];
      k.asset = pick(r, ASSETS);
      if (v[0] === 'Ute or van') k.asset = 'Generator'; // small gear only on a ute
      k.carrier = carriers[Math.floor(r() * carriers.length)];
      k.slot = Math.floor(r() * SLOTS);
      // common random draws, shared by both processes
      k.load = logn(r, v[2], 0.32);           // load and restrain (or unload) at the bay
      k.locate = logn(r, 400, 0.55);           // driver finds the asset on foot (A)
      k.driveAsset = logn(r, 200, 0.25);       // asset driven between yard slot and bay
      k.walkBack = logn(r, 150, 0.3);
      k.office = logn(r, 230, 0.45);           // counter service for a paper docket
      k.fetch = logn(r, 560, 0.4);             // yard staff fetch time for an asset not staged (B)
      k.putaway = logn(r, 420, 0.35);          // yard staff put-away after a delivery (B)
      k.uKnown = r();                          // known the day before? (compared with preStaged %)
      k.uFuel = r(); k.uWash = r(); k.uFault = r(); k.uChange = r(); k.uBreak = r();
      k.delay = logn(r, 1100, 0.4);
      k.gateIn = 20; k.toBay = logn(r, 135, 0.15); k.toExit = logn(r, 120, 0.15);
    });
    return trucks;
  }

  // ---- tiny discrete-event engine ------------------------------------------
  function Env() {
    const heap = []; let seq = 0;
    const env = { now: 0 };
    function push(t, fn) { heap.push([t, seq++, fn]); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (cmp(heap[i], heap[p]) >= 0) break; [heap[i], heap[p]] = [heap[p], heap[i]]; i = p; } }
    function pop() { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, rr = l + 1; let m = i; if (l < heap.length && cmp(heap[l], heap[m]) < 0) m = l; if (rr < heap.length && cmp(heap[rr], heap[m]) < 0) m = rr; if (m === i) break; [heap[i], heap[m]] = [heap[m], heap[i]]; i = m; } } return top; }
    function cmp(a, b) { return a[0] - b[0] || a[1] - b[1]; }
    env.at = push;
    env.process = function (gen) {
      function step(val) {
        const res = gen.next(val);
        if (res.done) return;
        const y = res.value;
        if (typeof y === 'number') push(env.now + Math.max(0, y), () => step());
        else if (y && y.req) y.req.request(id => step(id));
      }
      push(env.now, () => step());
    };
    env.run = function () { while (heap.length) { const e = pop(); env.now = e[0]; e[2](); } };
    return env;
  }
  // Resource with numbered units (bays 0..n-1), FIFO queue.
  function Resource(env, n) {
    if (!Number.isInteger(n) || n < 1) throw new Error('Resource capacity must be a positive integer');
    const free = Array.from({ length: n }, (_, i) => i), q = [];
    const active = new Map();
    const R = { busy: 0, usage: [] };
    function grant(id, cb) { const use = { unit: id, t0: env.now, t1: null }; active.set(id, use); R.usage.push(use); cb(id); }
    R.request = function (cb) { if (free.length) { R.busy++; grant(free.shift(), cb); } else q.push(cb); };
    R.release = function (id) {
      const use = active.get(id);
      if (!use) throw new Error('Resource released without an active reservation');
      use.t1 = env.now; active.delete(id);
      if (q.length) { const cb = q.shift(); env.at(env.now, () => grant(id, cb)); }
      else { R.busy--; free.push(id); free.sort((a, b) => a - b); }
    };
    R.queued = () => q.length;
    return R;
  }

  // ---- run one process over one day ---------------------------------------
  // Returns visits (with stage segments), yard staff jobs and a queue series.
  function runDay(trucks, mode, opt) {
    const o = Object.assign({}, DEFAULTS, opt || {});
    if (!['A', 'B'].includes(mode)) throw new Error('mode must be A or B');
    if (!Number.isInteger(o.yardStaff) || o.yardStaff < 1 || o.yardStaff > 3) throw new Error('yardStaff must be 1 to 3');
    if (!Number.isFinite(o.preStaged) || o.preStaged < 0 || o.preStaged > 100) throw new Error('preStaged must be 0 to 100');
    for (const key of ['digital', 'fuelCell', 'smooth']) if (typeof o[key] !== 'boolean') throw new Error(key + ' must be boolean');
    const env = Env();
    const bays = Resource(env, BAYS);
    const counter = Resource(env, 1);
    const bowser = Resource(env, 1);
    const fuelCell = Resource(env, 1);
    const staff = Resource(env, o.yardStaff);
    const staffJobs = [];
    const visits = [];
    const queueEvents = []; // [t, +1/-1] trucks waiting at the gate

    trucks.forEach(k0 => {
      const k = k0;
      let arrive = k.t;
      let moved = false;
      // Arrival smoothing (B option): booked slots move part of each peak to the quieter hour after.
      if (mode === 'B' && o.smooth) {
        const h = Math.floor(k.t / 3600);
        if ((h === 5 || h === 12) && k.uKnown < 0.35) { arrive += 3600; moved = true; }
      }
      const v = { moved, booked: k.t, id: k.id, job: k.job, vehicle: k.vehicle, asset: k.asset, carrier: k.carrier, slot: k.slot, arrive, segs: [], notes: [] };
      visits.push(v);
      const seg = (act, t0, t1, extra) => { if (Math.round(t1) > Math.round(t0)) v.segs.push(Object.assign({ a: act, t0: Math.round(t0), t1: Math.round(t1) }, extra || {})); };

      env.at(arrive, () => env.process((function* () {
        const t0 = env.now;
        queueEvents.push([env.now, 1]);
        const bay = yield { req: bays };
        queueEvents.push([env.now, -1]);
        v.bay = bay;
        v.bayIn = env.now;
        let truckClear = false, putawayDone = true;
        const releaseBay = () => {
          if (truckClear && putawayDone) { v.bayOut = env.now; bays.release(bay); }
        };
        seg('queue', t0, env.now);
        if (env.now - t0 > 60) v.notes.push('Held at the gate: all bays full');
        let t = env.now;
        seg('gate', t, t + k.gateIn); t += k.gateIn;
        seg('toBay', t, t + k.toBay); t += k.toBay;
        yield t - env.now;

        const needFuel = k.job === 'Pickup' && k.uFuel < 0.14;
        const wash = k.job === 'Pickup' && k.uWash < 0.04;
        const fault = k.job === 'Pickup' && k.uFault < 0.03;
        const changed = k.uChange < 0.012;
        const brk = k.uBreak < 0.03;
        v.fuel = needFuel; v.check = wash || fault;

        if (mode === 'A') {
          if (k.job === 'Pickup') {
            seg('walkYard', env.now, env.now + k.locate, { foot: 1, exclusion: 1 }); yield k.locate;
            if (wash) { seg('wait', env.now, env.now + k.delay * 0.8, { why: 'Asset still at the wash bay', foot: 1, exclusion: 1 }); v.notes.push('Asset still at the wash bay'); yield k.delay * 0.8; }
            if (fault) { seg('wait', env.now, env.now + k.delay * 0.7, { why: 'Flat battery, asset would not start', foot: 1, exclusion: 1 }); v.notes.push('Flat battery, asset would not start'); yield k.delay * 0.7; }
            if (needFuel) {
              const w0 = env.now; const b = yield { req: bowser };
              seg('wait', w0, env.now, { why: 'Queue at the fuel bowser', foot: 1 });
              seg('fuel', env.now, env.now + 600, { foot: 1 }); yield 600; bowser.release(b);
              v.notes.push('Refuelled the asset at the bowser');
            }
            seg('driveAsset', env.now, env.now + k.driveAsset); yield k.driveAsset;
            seg('load', env.now, env.now + k.load); yield k.load;
          } else {
            seg('unload', env.now, env.now + k.load * 0.7); yield k.load * 0.7;
            seg('driveAsset', env.now, env.now + k.driveAsset, { out: 1 }); yield k.driveAsset;
            seg('walkBack', env.now, env.now + k.walkBack, { foot: 1, exclusion: 1 }); yield k.walkBack;
          }
          if (changed) { seg('wait', env.now, env.now + k.delay, { why: 'Load changed at the last minute' }); v.notes.push('Load changed at the last minute'); yield k.delay; }
          // paper docket at the office
          seg('walkOffice', env.now, env.now + 130, { foot: 1 }); yield 130;
          const w0 = env.now; const c = yield { req: counter };
          seg('officeQ', w0, env.now);
          seg('office', env.now, env.now + k.office); yield k.office; counter.release(c);
          seg('walkTruck', env.now, env.now + 130, { foot: 1 }); yield 130;
        } else {
          if (k.job === 'Pickup') {
            const staged = k.uKnown * 100 < o.preStaged;
            if (staged) {
              v.staged = true;
              // Faults and wash-bay holds are mostly caught the afternoon before.
              if (wash && k.uWash < 0.01) { seg('wait', env.now, env.now + k.delay * 0.6, { why: 'Asset still at the wash bay' }); v.notes.push('Asset still at the wash bay'); yield k.delay * 0.6; }
              if (needFuel && !o.fuelCell) {
                const w0 = env.now; const s = yield { req: staff }; const start = env.now;
                const b = yield { req: bowser };
                seg('wait', w0, env.now + 600, { why: 'Yard staff refuelling at the bowser' });
                yield 600; bowser.release(b);
                staffJobs.push({ who: s, t0: start, t1: env.now, slot: k.slot, bay, kind: 'fuel', id: k.id });
                staff.release(s);
              }
              v.notes.push('Asset staged at the bay the afternoon before');
            } else {
              const w0 = env.now; const s = yield { req: staff };
              const start = env.now;
              const why = env.now - w0 > 30 ? 'Waiting for yard staff, then the fetch' : 'Yard staff fetching the asset';
              const fetchT = k.fetch + (wash ? k.delay * 0.8 : 0) + (fault ? k.delay * 0.5 : 0);
              if (wash) v.notes.push('Asset still at the wash bay');
              if (fault) v.notes.push('Flat battery, yard staff jump-started it');
              yield fetchT;
              if (needFuel) {
                const pump = o.fuelCell ? fuelCell : bowser;
                const b = yield { req: pump }; yield o.fuelCell ? 150 : 600; pump.release(b);
              }
              staffJobs.push({ who: s, t0: start, t1: env.now, slot: k.slot, bay, kind: 'fetch', id: k.id });
              seg('waitStaff', w0, env.now, { why }); staff.release(s);
              v.notes.push('Asset not staged, yard staff fetched it');
            }
            // LUEZ: a trained operator drives the gear on; the driver waits in the green safety zone
            { const w0 = env.now; const s = yield { req: staff }; const lt = k.load * 0.3;
              staffJobs.push({ who: s, t0: env.now, t1: env.now + lt, slot: k.slot, bay, kind: 'plantLoad', id: k.id });
              seg('safeZone', w0, env.now + lt, { why: env.now - w0 > 30 ? 'In the safety zone, waiting for the operator' : 'In the safety zone while the operator loads', operatorStart: Math.round(env.now), lz: 1 });
              yield lt; staff.release(s); }
            seg('restrain', env.now, env.now + k.load * 0.45); yield k.load * 0.45; // plant stationary, operator has cleared the driver back in
          } else {
            seg('restrain', env.now, env.now + k.load * 0.25); yield k.load * 0.25; // driver releases chains, plant stationary
            { const w0 = env.now; const s = yield { req: staff }; const lt = k.load * 0.3;
              staffJobs.push({ who: s, t0: env.now, t1: env.now + lt, slot: k.slot, bay, kind: 'plantUnload', id: k.id });
              seg('safeZone', w0, env.now + lt, { why: env.now - w0 > 30 ? 'In the safety zone, waiting for the operator' : 'In the safety zone while the operator unloads', operatorStart: Math.round(env.now), lz: 1 });
              yield lt; staff.release(s); }
            // Driver can leave; keep the bay allocated until the returned asset is clear.
            const kk = k, bb = bay;
            putawayDone = false;
            env.process((function* () { const s = yield { req: staff }; staffJobs.push({ who: s, t0: env.now, t1: env.now + kk.putaway, slot: kk.slot, bay: bb, kind: 'putaway', id: kk.id }); yield kk.putaway; staff.release(s); putawayDone = true; releaseBay(); })());
          }
          if (changed) { seg('wait', env.now, env.now + k.delay, { why: 'Load changed at the last minute' }); v.notes.push('Load changed at the last minute'); yield k.delay; }
          const doc = o.digital ? 90 : 130 + k.office + 130;
          if (o.digital) { seg('docket', env.now, env.now + doc); yield doc; }
          else {
            seg('walkOffice', env.now, env.now + 130, { foot: 1 }); yield 130;
            const w0 = env.now; const c = yield { req: counter };
            seg('officeQ', w0, env.now);
            seg('office', env.now, env.now + k.office); yield k.office; counter.release(c);
            seg('walkTruck', env.now, env.now + 130, { foot: 1 }); yield 130;
          }
        }
        if (brk) { seg('wait', env.now, env.now + k.delay, { why: 'Driver break in the truck' }); v.notes.push('Driver took a break before leaving'); yield k.delay; }
        v.truckBayOut = env.now; truckClear = true; releaseBay();
        seg('toExit', env.now, env.now + k.toExit); yield k.toExit;
        v.leave = Math.round(env.now);
        v.turn = v.leave - v.arrive;
        v.foot = v.segs.filter(s => s.foot).reduce((a, s) => a + (s.t1 - s.t0), 0);
        v.exposure = v.segs.filter(s => s.exclusion && s.foot).reduce((a, s) => a + s.t1 - s.t0, 0);
      })()));
    });
    env.run();

    // gate queue length over the day, sampled every 5 minutes
    queueEvents.sort((a, b) => a[0] - b[0]);
    let exactQueue = 0, maxGateQueue = 0;
    for (let e = 0; e < queueEvents.length;) {
      const time = queueEvents[e][0];
      while (e < queueEvents.length && queueEvents[e][0] === time) exactQueue += queueEvents[e++][1];
      maxGateQueue = Math.max(maxGateQueue, exactQueue);
    }
    const q = []; let cur = 0, i = 0;
    for (let t = 4.5 * 3600; t <= 19 * 3600; t += 300) { while (i < queueEvents.length && queueEvents[i][0] <= t) cur += queueEvents[i++][1]; q.push(cur); }
    const resourceUsage = Object.fromEntries(Object.entries({ bays, counter, bowser, fuelCell, staff }).map(([name, resource]) => {
      if (resource.busy || resource.queued()) throw new Error('Resource leaked: ' + name);
      return [name, resource.usage];
    }));
    return { visits, staffJobs, queue: q, maxGateQueue, resourceUsage };
  }

  function stats(visits, staffJobs, yardStaff) {
    const t = visits.map(v => v.turn / 60).sort((a, b) => a - b);
    const pct = p => t.length ? t[Math.min(t.length - 1, Math.floor(p * (t.length - 1)))] : 0;
    const mean = a => a.reduce((s, x) => s + x, 0) / (a.length || 1);
    const staffBusy = staffJobs.reduce((s, j) => s + (j.t1 - j.t0), 0) / 3600;
    return {
      n: visits.length,
      mean: mean(t), p50: pct(0.5), p90: pct(0.9), max: t.length ? t[t.length - 1] : 0,
      pickup: mean(visits.filter(v => v.job === 'Pickup').map(v => v.turn / 60)),
      delivery: mean(visits.filter(v => v.job === 'Delivery').map(v => v.turn / 60)),
      footMin: visits.reduce((s, v) => s + v.foot, 0) / 60,
      exclusionMin: visits.reduce((s, v) => s + v.exposure, 0) / 60,
      truckHours: visits.reduce((s, v) => s + v.turn, 0) / 3600,
      held: visits.filter(v => v.bayIn - v.arrive > 60).length,
      staffHours: staffBusy
    };
  }

  function runWeek(seed, opt) {
    const days = DAYS.map((d, i) => {
      const trucks = makeDay(i, seed);
      const A = runDay(trucks, 'A', opt), B = runDay(trucks, 'B', opt);
      return { day: d, A, B };
    });
    return days;
  }

  // LUEZ rules, checked in code (clause ids from the Loading, Unloading Exclusion Zones guidelines)
  function luezCheck(visits) {
    const out = { breaches: [], plantYardEntries: 0, plantYardMin: 0, waitsForOperator: 0, safeZoneMin: 0 };
    for (const v of visits) {
      // Explicit exposure stages, not every pedestrian movement or plant-driving stage.
      // Office walks and fuel stops are outside the permanent plant yard in this model.
      const inYard = v.segs.filter(s => s.exclusion && s.foot);
      if (inYard.length) {
        out.plantYardEntries++;
        const m = inYard.reduce((a, s) => a + s.t1 - s.t0, 0) / 60; out.plantYardMin += m;
        const first = inYard[0];
        out.breaches.push({ id: v.id, t: first.t0, bay: v.bay, min: Math.round(m), rule: 'Driver on foot in the plant yard exclusion zone', clauses: ['EZ-8i', 'EZ-8vi', '4-P1'] });
      }
      for (const s of v.segs) if (s.a === 'safeZone') { out.safeZoneMin += (s.t1 - s.t0) / 60; if (s.operatorStart - s.t0 > 30) out.waitsForOperator++; }
    }
    out.plantYardMin = Math.round(out.plantYardMin); out.safeZoneMin = Math.round(out.safeZoneMin);
    return out;
  }

  const api = { runWeek, runDay, makeDay, stats, luezCheck, DAYS, BAYS, SLOTS, DEFAULTS, ARRIVALS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YardSim = api;
})(typeof window !== 'undefined' ? window : globalThis);
