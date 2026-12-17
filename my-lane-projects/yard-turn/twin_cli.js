// Command-line door into the yard twin, used by the agents' run_twin tool.
// node twin_cli.js '{"day":0,"mode":"B","yardStaff":2,"preStaged":80,"smooth":false}'
const S = require('./sim.js');
const a = JSON.parse(process.argv[2] || '{}');
const day = a.day ?? 0, mode = a.mode ?? 'B';
const trucks = S.makeDay(day, a.seed ?? 7);
const r = S.runDay(trucks, mode, a);
const st = S.stats(r.visits, r.staffJobs);
const round = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, typeof v === 'number' ? Math.round(v * 10) / 10 : v]));
const peak = (() => { let best = [0, 0]; for (let t = 5 * 3600; t <= 18 * 3600; t += 300) { const n = r.visits.filter(v => v.arrive <= t && v.leave > t).length; if (n > best[1]) best = [t, n]; } return best; })();
const out = { day: S.DAYS[day], mode, options: a, kpis: round(st), peakOnSite: { time: peak[0], trucks: peak[1] }, maxGateQueue: r.maxGateQueue, luez: S.luezCheck(r.visits) };
if (a.visits) out.visits = r.visits.map(v => ({ moved: !!v.moved, booked: v.booked, id: v.id, job: v.job, vehicle: v.vehicle, asset: v.asset, carrier: v.carrier, slot: v.slot, bay: v.bay, bayIn: v.bayIn, bayOut: v.bayOut, truckBayOut: v.truckBayOut, arrive: v.arrive, leave: v.leave, turn: v.turn, staged: !!v.staged, fuel: !!v.fuel, check: !!v.check, notes: v.notes, segs: v.segs }));
if (a.staffJobs) out.staffJobs = r.staffJobs;
if (a.resourceUsage) out.resourceUsage = r.resourceUsage;
console.log(JSON.stringify(out));
