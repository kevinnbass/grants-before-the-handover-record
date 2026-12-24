"""python3 -IB build/ask_site.py          asks USAspending.gov for the 69 grants of the office, today. About two minutes.
python3 -IB build/ask_site.py years    asks for the sums of all grants of the whole department for each year, in one request.
Needs the network, nothing else. The site refuses when it is asked too much. Then this stops: try again some hours later."""
import csv, json, sys, urllib.error, urllib.request
from pathlib import Path
A, P = 'https://api.usaspending.gov/api/v2/', Path(__file__).resolve().parents[1]
def ask(path, body):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(A + path, json.dumps(body).encode(), {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}), timeout=120))['results']
    except urllib.error.HTTPError as e: raise SystemExit('The site refuses at the moment (%d). Nothing is shown to be wrong. Try again some hours later.' % e.code)
if sys.argv[1:] == ['years']:
    R = ask('search/spending_over_time/', {'group': 'fiscal_year', 'filters': {'award_type_codes': ['04', '05'], 'time_period': [{'start_date': '2007-10-01', 'end_date': '2026-09-26'}], 'agencies': [{'type': 'awarding', 'tier': 'toptier', 'name': 'Department of Energy'}]}})
    S = {str(x['time_period']['fiscal_year']): round(100 * float(x['aggregated_amount'])) for x in R}; bad = 0
    for y in csv.DictReader(open(P / 'tables/years.tsv', encoding='utf-8'), delimiter='\t'):
        a, b = round(100 * float(y['sum_of_all_entries_old_and_new_grants'])), S.get(y['fiscal_year']); bad += a != b; print(y['fiscal_year'], '${:,.2f}'.format(a / 100), 'equal' if a == b else 'the site has ' + ('nothing' if b is None else '${:,.2f}'.format(b / 100)))
    raise SystemExit(print('every year equal' if not bad else '%d years differ' % bad))
G = [g for g in json.loads((P / 'data/office_grants.json').read_text(encoding='utf-8')) if '2024-11-05' < g['first_signed'] < '2025-01-20']; bad = 0
for g in G:
    t = ask('transactions/', {'award_id': g['address'].rsplit('/', 1)[1], 'page': 1, 'limit': 500, 'sort': 'action_date', 'order': 'asc'}); first = min(x['action_date'] for x in t); total = sum(round(100 * float(x['federal_action_obligation'] or 0)) for x in t)
    ok = first == g['first_signed'] and total == round(100 * float(g['amount'])); bad += not ok; print('{} {} ${:,.2f} {}{}'.format(g['award'], first, total / 100, g['recipient'], '' if ok else '  CHANGED'), flush=True)
print(len(G), 'grants,', 'first days and sums as on this page' if not bad else '%d changed' % bad)
