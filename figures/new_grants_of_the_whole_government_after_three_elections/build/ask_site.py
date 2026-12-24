"""python3 -IB build/ask_site.py   asks USAspending.gov for the three handovers, six requests, some minutes.
python3 -IB build/ask_site.py years   asks for the same weeks of the fourteen winters, fourteen requests.
Needs the network, nothing else. The site refuses when it is asked too much. Then this stops: try again some hours later."""
import csv, json, sys, time, urllib.error, urllib.request
from pathlib import Path
Y = sys.argv[1:] == ['years']; T = {r['department']: r for r in csv.DictReader(open(Path(__file__).resolve().parents[1] / ('tables/by_year.tsv' if Y else 'tables/by_department.tsv'), encoding='utf-8'), delimiter='\t')}; bad = 0
for c, a, b in [('%d/%d' % (y, y - 1999), '%d-11-05' % y, '%d-01-19' % (y + 1)) for y in range(2012, 2026)] if Y else (('2024_25_weeks', '2024-11-05', '2025-01-19'), ('2020_21_weeks', '2020-11-03', '2021-01-19'), ('2016_17_weeks', '2016-11-08', '2017-01-19'), ('2024_25_year_before', '2023-11-05', '2024-11-04'), ('2020_21_year_before', '2019-11-03', '2020-11-02'), ('2016_17_year_before', '2015-11-08', '2016-11-07')):
    q = {'filters': {'award_type_codes': ['04', '05'], 'time_period': [{'start_date': a, 'end_date': b, 'date_type': 'new_awards_only'}]}, 'limit': 100, 'page': 1}
    try: r = json.load(urllib.request.urlopen(urllib.request.Request('https://api.usaspending.gov/api/v2/search/spending_by_category/awarding_agency/', json.dumps(q).encode(), {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}), timeout=170))['results']
    except urllib.error.HTTPError as e: raise SystemExit('The site refuses at the moment (%d). Nothing is shown to be wrong. Try again some hours later.' % e.code)
    s = {x['name']: round(100 * float(x['amount'])) for x in r}; d = [n for n in set(s) | set(T) if s.get(n, 0) != round(100 * float(T[n][c] if n in T else -1))]; bad += len(d); print(a, 'to', b, '${:,.0f}'.format(sum(s.values()) / 100), 'as on this page' if not d else 'CHANGED: ' + ', '.join(sorted(d)), flush=True); time.sleep(15)
print('all as on this page' if not bad else '%d numbers have changed' % bad)
