"""Audit the frozen narrative against recorded tools; never rewrite either.

Exit 1 means draft claims need editorial review, not that tool replay failed.
Proposed roster/cut-off times and clause identifiers are not measured outcomes.
"""
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def audit():
    load = lambda name: json.loads((HERE / 'recorded' / name).read_text(encoding='utf-8'))
    narrative = load('narratives.json')
    planner, watch, review = [load(f'{agent}_tools.json') for agent in ('planner', 'watch', 'review')]
    rows = []

    def check(path, claim, actual, source):
        rows.append((path, claim, actual, source, claim == actual))

    bookings = planner[0]['output']
    status = planner[1]['output']
    options = [t['output'] for t in planner if t['tool'] == 'run_twin']
    for i, (claim, result) in enumerate(zip(narrative['planner']['options'], options)):
        actual = [result['kpis']['mean'], result['kpis']['p90'], result['kpis']['held'], result['drivers_waiting_for_operator']]
        for j, (c, a) in enumerate(zip(claim[1:], actual)):
            check(f'planner.options[{i}][{j+1}]', c, a, f'planner_tools run_twin #{i+1}')
    moved = options[-1]['moved_bookings']
    carriers = {b['id']: b['carrier'] for b in bookings}
    check('planner.moves count', len(narrative['planner']['moves']), len(moved), 'planner_tools moved_bookings')
    for i, (claim, actual) in enumerate(zip(narrative['planner']['moves'], moved)):
        for j, value in enumerate([actual['id'], actual['from'], actual['to'], carriers[actual['id']]]):
            check(f'planner.moves[{i}][{j}]', claim[j], value, 'planner_tools moved_bookings + get_bookings')
    for path, c, a in [('bookings', 52, len(bookings)), ('pickups', 32, len(status)),
                      ('staged', 29, sum(v['known_tonight'] for v in status)),
                      ('unstaged', 3, sum(not v['known_tonight'] for v in status)),
                      ('early moves', 2, sum(m['from'].startswith('05:') for m in moved)),
                      ('noon moves', 6, sum(m['from'].startswith('12:') for m in moved))]:
        check('planner prose: ' + path, c, a, 'planner_tools bookings, asset_status, moved_bookings')
    # Assert every named check/fuel unit, rather than only the number of units.
    for heading, flag in [('Check before staging', 'check'), ('Fuel tonight from the fuel cell', 'needs fuel')]:
        text = next(s['p'] for s in narrative['planner']['sections'] if s['h'] == heading)
        ids = re.findall(r'FRI-\d{3}', text)
        actual = [s['id'] for s in status if any(flag in f for f in s['flags'])]
        check('planner prose: ' + heading, ids, actual, 'planner_tools get_asset_status')
    ops = next(s['p'] for s in narrative['planner']['sections'] if s['h'] == 'Operators')
    gain = re.search(r'Three operators gain (\d+(?:\.\d+)?) minutes', ops)
    check('planner prose: third operator gain', float(gain[1]) if gain else None, round(options[1]['kpis']['mean'] - options[2]['kpis']['mean'], 1), 'planner_tools run_twin')
    draft = narrative['planner']['draft']
    draft_id = re.search(r'FRI-\d{3}', draft)[0]
    draft_times = re.findall(r'\d{2}:\d{2}', draft)
    actual = next(m for m in moved if m['id'] == draft_id)
    check('planner.draft times', draft_times, [actual['from'], actual['to']], 'planner_tools moved_bookings')

    detections = [t['output'] for t in watch if t['tool'] == 'detect']
    for kind, count in [('luez_breach', 32), ('gate_queue', 9)]:
        check('watch.Asummary ' + kind, count, sum(e['kind'] == kind for e in detections[0]), 'watch_tools detect A')
    for i, alert in enumerate(narrative['watch']['B']):
        actual = next((a for a in detections[1] if a['t'] == alert['t'] and a['kind'] == alert['kind']), None)
        check(f'watch.B[{i}] timestamp/kind', [alert['t'], alert['kind']],
              [actual['t'], actual['kind']] if actual else None, 'watch_tools detect B')
        bay = re.search(r'bay (\d+)', alert['title'] + ' ' + alert['p'])
        if bay and actual:
            check(f'watch.B[{i}] bay', int(bay[1]), actual['bay'], 'watch_tools detect B')

    before = next(t['output'] for t in review if t['tool'] == 'run_twin' and t['input'].get('mode') == 'A')
    after = next(t['output'] for t in review if t['tool'] == 'run_twin' and t['input'].get('offer_later_slots'))
    safety = next(t['output'] for t in review if t['tool'] == 'check_luez' and t['input']['mode'] == 'A')
    actual_kpis = [[after['kpis']['mean'], before['kpis']['mean']],
                   [after['kpis']['p90'], before['kpis']['p90']],
                   [after['kpis']['held'], before['kpis']['held']],
                   [after['driver_minutes_in_exclusion_zones'], safety['driver_minutes_in_exclusion_zones']],
                   [after['drivers_waiting_for_operator'], None]]
    for i, claim in enumerate(narrative['review']['kpis']):
        for j, text in enumerate(claim[1:]):
            number = re.search(r'\d+(?:\.\d+)?', text)
            if number:
                check(f'review.kpis[{i}][{j+1}]', float(number[0]), actual_kpis[i][j], 'review_tools run_twin + check_luez')
    events = next(t['output'] for t in review if t['tool'] == 'get_events')
    longest = sorted((e for e in events if e['type'] == 'gate_out'), key=lambda e: -e['turn_min'])[:6]
    for i, (claim, actual) in enumerate(zip(narrative['review']['long'], longest)):
        check(f'review.long[{i}] id/minutes', [claim[0], int(re.search(r'\d+', claim[1])[0])],
              [actual['id'], round(actual['turn_min'])], 'review_tools get_events gate_out')
    start = next(e['t'] for e in events if e['id'] == 'FRI-015' and e['type'] == 'safeZone_start')
    operator = next(e['t'] for e in events if e['id'] == 'FRI-015' and e['type'] == 'operator_start')
    claim = next(r[2] for r in narrative['review']['long'] if r[0] == 'FRI-015')
    wait = re.search(r'(\d+(?:\.\d+)?) min waiting for an operator', claim)
    check('review.long FRI-015 actual operator wait', float(wait[1]) if wait else None, round((operator - start) / 60, 1), 'review_tools get_events operator_start - safeZone_start')
    return rows


if __name__ == '__main__':
    rows = audit()
    print('| Claim | Narrative | Recorded tools | Match |')
    print('|---|---|---|---|')
    for path, claim, actual, source, ok in rows:
        print(f'| {path} | {claim} | {actual} | {"yes" if ok else "NO"} |')
    failed = sum(not row[-1] for row in rows)
    print(f'\n{len(rows)} checks; {failed} mismatches. Tool sources: planner_tools.json, watch_tools.json, review_tools.json.')
    sys.exit(1 if failed else 0)
