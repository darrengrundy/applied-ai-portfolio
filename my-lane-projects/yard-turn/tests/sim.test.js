'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const S = require('../sim.js');

function capacity(usage, n) {
  for (let unit = 0; unit < n; unit++) {
    const jobs = usage.filter(j => j.unit === unit).sort((a, b) => a.t0 - b.t0);
    jobs.forEach((j, i) => {
      assert.ok(Number.isFinite(j.t1) && j.t1 >= j.t0, 'reservation must finish');
      if (i) assert.ok(j.t0 >= jobs[i - 1].t1, 'resource cannot be double booked');
    });
  }
  assert.ok(usage.every(j => Number.isInteger(j.unit) && j.unit >= 0 && j.unit < n));
}

function fixture(n, overrides = {}) {
  const k = S.makeDay(4, 7)[0];
  return Array.from({ length: n }, (_, i) => ({ ...k, id: 'TEST-' + i, t: 18000,
    job: 'Pickup', gateIn: 0, toBay: 1, toExit: 1, load: 100, fetch: 1,
    office: 100, putaway: 1000, uKnown: 0, uFuel: 0, uWash: 1, uFault: 1,
    uChange: 1, uBreak: 1, ...overrides }));
}

test('common draws and visits survive option changes and reversed run order', () => {
  const trucks = S.makeDay(4, 7);
  trucks.forEach(Object.freeze); Object.freeze(trucks);
  const before = JSON.stringify(trucks);
  const a = S.runDay(trucks, 'A');
  const b = S.runDay(trucks, 'B', { smooth: true });
  assert.deepEqual(S.runDay(trucks, 'A'), a);
  assert.deepEqual(S.runDay(trucks, 'B', { smooth: true }), b);
  assert.equal(JSON.stringify(trucks), before);
  assert.deepEqual(a.visits.map(v => v.id), b.visits.map(v => v.id));
  b.visits.forEach((v, i) => assert.equal(v.arrive - trucks[i].t, v.moved ? 3600 : 0));
  assert.deepEqual(S.makeDay(4, 7), trucks);
});

test('resources balance and never overlap across staffing, staging, fuel and docket options', () => {
  for (const seed of [0, 1, 7, 19]) for (const day of [0, 4]) {
    const trucks = S.makeDay(day, seed);
    for (const mode of ['A', 'B']) for (const yardStaff of [1, 2, 3]) for (const preStaged of [0, 80, 100]) {
      const r = S.runDay(trucks, mode, { yardStaff, preStaged, fuelCell: seed % 2 === 0,
        digital: seed % 2 !== 0, smooth: true });
      for (const [name, n] of Object.entries({ bays: 6, counter: 1, bowser: 1, fuelCell: 1, staff: yardStaff }))
        capacity(r.resourceUsage[name], n);
      for (const v of r.visits) {
        assert.ok(v.leave >= v.arrive && v.bayOut >= v.truckBayOut);
        assert.equal(v.segs[0].t0, Math.round(v.arrive));
        for (let i = 1; i < v.segs.length; i++) assert.equal(v.segs[i - 1].t1, v.segs[i].t0, 'no hidden queue gaps');
      }
      assert.equal(r.staffJobs.length, r.resourceUsage.staff.length);
      r.staffJobs.forEach(j => assert.ok(r.resourceUsage.staff.some(u => u.unit === j.who && u.t0 === j.t0 && u.t1 === j.t1)));
      assert.ok(Object.values(S.stats(r.visits, r.staffJobs)).every(Number.isFinite));
      if (mode === 'B') assert.equal(S.luezCheck(r.visits).plantYardMin, 0);
    }
  }
});

test('both staged and unstaged refuelling reserve one bowser and a staff member', () => {
  for (const preStaged of [0, 100]) {
    const r = S.runDay(fixture(3), 'B', { yardStaff: 3, preStaged, fuelCell: false });
    assert.equal(r.resourceUsage.bowser.length, 3);
    capacity(r.resourceUsage.bowser, 1);
    r.resourceUsage.bowser.forEach(b => assert.ok(r.resourceUsage.staff.some(s => s.t0 <= b.t0 && s.t1 >= b.t1)));
    assert.ok(r.resourceUsage.bowser[2].t1 - r.resourceUsage.bowser[0].t0 >= 1800);
  }
});

test('put-away holds the bay after the truck leaves, without holding the driver', () => {
  const r = S.runDay(fixture(7, { job: 'Delivery' }), 'B', { yardStaff: 1 });
  assert.ok(r.visits.some(v => v.bayOut > v.leave));
  for (const j of r.staffJobs.filter(j => j.kind === 'putaway')) {
    const v = r.visits.find(v => v.id === j.id);
    assert.ok(v.bayOut >= j.t1);
  }
  capacity(r.resourceUsage.bays, 6);
});

test('exact maximum gate queue does not miss spikes between five-minute samples', () => {
  const r = S.runDay(fixture(7, { t: 18001 }), 'B', { yardStaff: 3, preStaged: 100 });
  assert.equal(Math.max(...r.queue), 0);
  assert.equal(r.maxGateQueue, 1);
  assert.equal(S.runDay(fixture(1), 'B').maxGateQueue, 0, 'instant grants are not gate waits');
});

test('exposure ignores office walks, driving, fuel and approved stationary restraint', () => {
  const segs = [{ a: 'walkYard', t0: 0, t1: 90, foot: 1, exclusion: 1 },
    { a: 'wait', t0: 90, t1: 120, foot: 1, exclusion: 1 },
    { a: 'driveAsset', t0: 120, t1: 240 }, { a: 'walkOffice', t0: 240, t1: 370, foot: 1 },
    { a: 'fuel', t0: 370, t1: 970, foot: 1 }, { a: 'restrain', t0: 970, t1: 1070 },
    { a: 'safeZone', t0: 1070, t1: 1800, operatorStart: 1100 }];
  const result = S.luezCheck([{ id: 'TEST', bay: 0, segs }]);
  assert.equal(result.plantYardMin, 2);
  assert.equal(result.plantYardEntries, 1);
  assert.equal(result.waitsForOperator, 0, 'loading duration is not operator waiting');
  assert.equal(result.breaches[0].min, 2);
});

test('invalid settings fail and empty days produce finite zero KPIs', () => {
  for (const opt of [{ yardStaff: 0 }, { yardStaff: 1.5 }, { preStaged: -1 }, { digital: 'false' }])
    assert.throws(() => S.runDay([], 'B', opt));
  assert.throws(() => S.makeDay(5, 7));
  assert.throws(() => S.makeDay(4, -1));
  assert.throws(() => S.runDay([], 'C'));
  assert.ok(Object.values(S.stats([], [])).every(x => x === 0));
});
