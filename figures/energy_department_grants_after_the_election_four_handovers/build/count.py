"""python3 -IB build/count.py --check   counts every number, day and quotation of this page again from data/, tables/ and pages/. No network, nothing else needed."""
import csv, hashlib, json, re
from datetime import date, timedelta
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8'); text = R + '\n' + L
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
M = 'January February March April May June July August September October November December'.split(); N = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4]); usd = lambda v: '${:,.0f}'.format(v); flat = lambda t: ' '.join(t.split())
known, days = set(), set()
def has(t, *v):
    for w in v: known.update(x.rstrip('.,') for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', w)); days.update(re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', w))
    return all(w in t for w in v)
S = rd('sources.tsv')
for s in S:
    ok(s['address'].startswith('https://') and re.fullmatch('[0-9a-f]{64}', s['sha256']), 'source ' + s['source_id'])
    if s['file'] != 'not kept here': ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
ok({s['file'] for s in S if s['file'].startswith('data/')} == {'data/' + p.name for p in (P / 'data').iterdir()}, 'the list of the files')
for x in re.findall(r'\]\((https://[^)]*)\)', text): ok(any(x == s['address'] for s in S) or x.startswith('https://www.usaspending.gov/award/ASST_NON_DE'), 'an address that is in no list: ' + x)
# the grants
E, A0, S0 = '2024-11-05', '2024-11-06', '2025-01-20'; G = json.loads((P / 'data/office_grants.json').read_text(encoding='utf-8')); I = {g['award']: g for g in G}
ok(len(I) == len(G), 'a grant twice')
for g in G: ok(sum(D(e[2]) for e in g['entries']) == D(g['amount']) and min(e[0] for e in g['entries']) == g['first_signed'] and max(e[0] for e in g['entries']) == g['last_entry'] and g['address'].endswith('_' + g['award'] + '_089') and g['office_when_signed'] == 'OFFICE OF MANUFACTURING AND ENERGY SUPPLY CHAINS (MESC)', 'the grant ' + g['award'])
win = lambda q, a, b: sum(D(e[2]) for g in q for e in g['entries'] if a <= e[0] <= b); old = [g for g in G if g['first_signed'] <= E]; new = [g for g in G if E < g['first_signed'] < S0]; late = [g for g in G if g['first_signed'] >= S0]
f = sorted(g['first_signed'] for g in old); n = sorted(g['first_signed'] for g in new); wb, wn, wa = win(G, '0', E), win(G, A0, '2025-01-19'), win(G, S0, '9')
ok(not late and not [g for g in G if '2024-10-01' <= g['first_signed'] <= '2024-11-25'] and win(G, '2024-10-01', '2024-11-25') == 0, 'the empty weeks')
pm = lambda a, b: (sum(D(e[2]) for g in G for e in g['entries'] if a <= e[0] <= b and D(e[2]) > 0), -sum(D(e[2]) for g in G for e in g['entries'] if a <= e[0] <= b and D(e[2]) < 0))
row = lambda a, b: '{} | {}'.format(*map(usd, pm(a, b)))
ok(has(R, '| {}, to {} | {} | {} | {} |'.format(day(f[0]), day(f[-1]), len(old), row('0', E), usd(wb)), '| October 1 to November 25, 2024 | 0 | $0 | $0 | $0 |', '| {}, to {} | {} | {} | {} |'.format(day(n[0]), day(n[-1]), len(new), row(A0, '2025-01-19'), usd(wn)), '| Since January 20, 2025 | 0 | {} | {}, all on older grants |'.format(row(S0, '9'), usd(wa))), 'the first table of the office')
ok('## One office of it: {} grants in seventeen months, then {} in eight weeks'.format(len(old), len(new)) in R.splitlines() and (date.fromisoformat(n[-1]) - date.fromisoformat(n[0])).days + 1 == 53 and f[0][:7] == '2023-05', 'the heading of the office')
am = [(e[0], g['recipient'], -D(e[2])) for g in old for e in g['entries'] if D(e[2]) < 0 and e[0] <= E]; top1 = max(am, key=lambda x: x[2]); ok(has(R, 'Of the {} taken back before the election, {} is Applied Materials, on {}.'.format(usd(pm('0', E)[1]), usd(top1[2]), day(top1[0]))) and top1[1].startswith('APPLIED MATERIALS'), 'what was taken back before the election')
by69 = {z['award']: z for z in rd('tables/the_69.tsv')}
# from the announcement to the signature
DY = rd('tables/days_to_signature.tsv'); dd = {k: sorted(int(x['days']) for x in DY if x['announced'] == k) for k in ('2022-10-19', '2024-09-20')}
for x in DY: ok(I[x['award']]['first_signed'] == x['first_signed'] and (date.fromisoformat(x['first_signed']) - date.fromisoformat(x['announced'])).days == int(x['days']), 'the days of ' + x['award'])
ok(len({x['award'] for x in DY}) == len(DY) == sum(map(len, dd.values())), 'the table of the days')
for k, t, w in (('2022-10-19', 21, ''), ('2024-09-20', 25, ', all before January 20, 2025')): q = dd[k]; ok(has(R, '| [{}]('.format(day(k)), ') | {} | {}{} | {} to {} | {} |'.format(t, len(q), w, q[0], q[-1], q[len(q) // 2])), 'the days of the round of ' + k)
ok(all(x['first_signed'] < S0 for x in DY) and 21 - len(dd['2022-10-19']) == len(re.split(r', (?=[A-Z])| and ', re.search(r'without a grant are (.*?)\. No other', R)[1])) == 6 and 'The six of the first list' in R and 'DE-FOA-0002678, stands on {} grants'.format(len(dd['2022-10-19'])) in L, 'the six')
# the whole department
def eday(y):
    d = date(y, 11, 1)
    while d.weekday(): d += timedelta(1)
    return d + timedelta(1)
DN, seen = [], set()
for r in rd('data/department_new_grants.tsv'):
    e = [(x[:10], D(x[11:])) for x in r['day_and_sum_of_each_entry'].split(';') if x]; ok(r['award'] not in seen and all(x[0] >= r['first_signed'] for x in e), 'the grant ' + r['award']); seen.add(r['award']); DN.append((r['first_signed'], r['award'], r['for_whom'], e))
def nw(a, b): q = [g for g in DN if a <= g[0] <= b]; return len(q), sum(v for g in q for x, v in g[3] if x <= b)
WI = rd('tables/winters.tsv'); HA = {'2008/09': 'Bush to Obama', '2016/17': 'Obama to Trump', '2020/21': 'Trump to Biden', '2024/25': 'Biden to Trump'}; ok([w['winter'] for w in WI] == ['{}/{:02d}'.format(y, y - 1999) for y in range(2008, 2026)], 'the list of the winters')
for w in WI:
    y = int(w['winter'][:4]); e = eday(y); a, b = nw(str(e), '%d-01-19' % (y + 1)); c, d = nw(str(e.replace(year=y - 1)), str(e - timedelta(1)))
    ok((w['from_election_day'], w['to'], int(w['new_grants']), D(w['signed_for']), int(w['new_grants_of_the_twelve_months_before']), D(w['signed_for_in_them']), w['percent'], w['handover']) == (str(e), '%d-01-19' % (y + 1), a, b, c, d, '{:.1f}'.format(100 * b / d), HA.get(w['winter'], '')), 'the winter ' + w['winter'])
    ok(has(R, '| {} | {}{} | {} | {} percent |'.format(w['winter'], w['handover'] + ' | ' if w['handover'] else '', a, usd(b), w['percent'])), 'the row of the winter ' + w['winter'])
ok(sum(bool(re.match(r'\| \d{4}/\d\d \|', l)) for l in R.splitlines()) == 18, 'the rows of the winters')
wi = {w['winter']: (int(w['new_grants']), D(w['signed_for'])) for w in WI}; n5, s5 = wi['2024/25']
ok(R.splitlines()[0] == '# After the election of 2024 the Energy Department signed {} new grants in {} days, for ${:.1f} billion. After the election of 2020 it was {}, for ${:.0f} million.'.format(n5, (date(2025, 1, 19) - eday(2024)).days + 1, s5 / 10 ** 9, wi['2020/21'][0], wi['2020/21'][1] / 10 ** 6), 'the title'); known |= {'$15.1', '$41'}
c, d = nw('2023-11-05', '2024-11-04'); ok(has(R, 'it had signed {:,}, for {}.'.format(c, usd(d))), 'the twelve months before')
od = [v for k, v in wi.items() if k not in HA and k not in ('2009/10', '2010/11')]; ok(len(od) == 12 and has(R, 'in twelve of them, from {} to {} new grants, for {} to {}.'.format(min(v[0] for v in od), max(v[0] for v in od), usd(min(v[1] for v in od)), usd(max(v[1] for v in od)))), 'the rule')
ok(wi['2009/10'][0] > n5 and D('.31') < wi['2009/10'][1] / s5 < D('.35') and 'more new grants than in 2024/25, for a third of the sum' in R and has(R, '{} of it is one entry, a loan for the wind farm Shepherds Flat'.format(usd(max(v for g in DN if g[1] == 'DELP0000013' for x, v in g[3])))), 'the two exceptions')
# the 500
F5 = rd('tables/the_500.tsv'); gb = {g[1]: g for g in DN}; q5 = [g for g in DN if '2024-11-05' <= g[0] <= '2025-01-19']; ok({r['award'] for r in F5} == {g[1] for g in q5} and len(F5) == n5, 'the list of the 500')
j19 = 'signed_for_up_to_january_19_2025'; now = 'in_the_file_of_september_26_2026'; en = 'on_a_list_of_ended_grants'; pk = 'picked_in_public'; v5 = lambda q: sum(D(r[j19]) for r in q)
for r in F5:
    g = gb[r['award']]; ok(r['first_signed'] == g[0] and r['for_whom'] == g[2] and D(r[j19]) == sum(v for x, v in g[3] if x <= '2025-01-19') and D(r[now]) == sum(v for x, v in g[3]) and r['address'].startswith('https://www.usaspending.gov/award/ASST_NON_') and r['award'] in r['address'] and bool(r[pk]) == bool(r['list']) == bool(r['words_on_the_list']) and r[en] in ('', 'May 2025', 'October 2025', 'May 2025 and October 2025'), 'the row of ' + r['award'])
    if r['award'] in by69: ok(r[pk] == by69[r['award']]['picked_in_public'] and D(r[j19]) == D(by69[r['award']][j19]) and r['what_for'] == 'factories', 'the row of ' + r['award'] + ' in both tables')
ok(set(by69) - {r['award'] for r in F5} == {'DEMS0000152'} and has(L, 'for Kentucky, with {}, is a grant by formula'.format(usd(D(by69['DEMS0000152'][j19]))), 'the whole department has {}.'.format(sum(r['what_for'] == 'factories' for r in F5))), 'the one that is missing')
be, af, no = [r for r in F5 if r[pk] and r[pk] < E], [r for r in F5 if r[pk] > E], [r for r in F5 if not r[pk]]
ok(has(R, '**At least {} of the {} grants, with {}, {:.1f} percent of the money, had been announced before November 5, 2024.**'.format(len(be), len(F5), usd(v5(be)), 100 * v5(be) / s5), '| **Before the election, together** | | {} | {} | |'.format(len(be), usd(v5(be))), '| **After the election, together** | | {} | {} | |'.format(len(af), usd(v5(af))), '| Not looked up, or no day found | | {} | {} | |'.format(len(no), usd(v5(no)))) and has(L, 'At least {} of the {} had been announced'.format(len(be), len(F5)), 'For {} grants we did not look'.format(len(no)), 'Among them are {} for building codes'.format(sum(r['what_for'] == 'codes' for r in no))) and any(r['for_whom'].startswith('NIPPON') for r in no), 'what had been announced')
fa = [r for r in be if r['what_for'] == 'factories']; ok(has(R, '| from November 27, 2023, to October 22, 2024 | factories, see below | {} | {} | |'.format(len(fa), usd(v5(fa)))) and min(r[pk] for r in fa) == '2023-11-27' and max(r[pk] for r in fa) == '2024-10-22', 'the factories among them')
gr = {}
for r in be + af:
    if r not in fa: gr.setdefault((r[pk], r['list']), []).append(r)
for (d, l), q in gr.items(): x = [z for z in R.splitlines() if z.startswith('| {} | '.format('August 6 and October 18, 2024' if ' or ' in d else day(d))) and z.endswith(' | {} | {} | [list]({}) |'.format(len(q), usd(v5(q)), l))]; ok(len(x) == 1, 'the announcement of ' + d); has(R, x[0])
ok(sum(l.endswith(') |') and '| [list](' in l for l in R.split('### Most of them')[0].splitlines()) == len(gr), 'the rows of the announcements')
WH = dict(zip('factories grid industry methane trials towns puertorico codes hydrogen schools others'.split(), ('factories for batteries and cars, and in coal towns', 'the power grid', 'heavy industry: metals, cement, chemicals, food, glass', 'less methane from oil and gas wells', 'other large trials: carbon capture, hydrogen hubs, rural places', 'towns along new power lines', 'solar power in Puerto Rico', 'building codes', 'equipment for hydrogen', 'energy in schools', 'all others')))
ok({r['what_for'] for r in F5} == set(WH), 'the kinds')
for k, w in WH.items(): q = [r for r in F5 if r['what_for'] == k]; ok(has(R, '| {} | {} | {} | {:.1f} |'.format(w, len(q), usd(v5(q)), 100 * v5(q) / s5)), 'the kind ' + k)
of = {}
for r in F5: of[r['office']] = of.get(r['office'], 0) + D(r[j19])
t3 = sorted(of.items(), key=lambda t: -t[1])[:3]; ok(has(R, 'Three offices signed for {:.0f} percent of it'.format(100 * sum(v for _, v in t3) / s5)) and [k.split()[0] + k.split()[1] for k, _ in t3] == ['OFFICEOF', 'GRIDDEPLOYMENT', 'OFFICEOF'], 'the three offices')
T10 = re.findall(r'^\| \[([^\]]*)\]\((\S*)\) \| ([^|]*) \| (\w+ \d+, \d{4}) \| (\$[\d,]*) \| (\$[\d,]*) \| ([^|]*) \| ([^|]*) \|$', R, re.M); s10 = sorted(F5, key=lambda r: -D(r[j19]))[:10]; ok(len(T10) == 10 and {t[1] for t in T10} == {r['address'] for r in s10}, 'the ten largest'); ad = {r['address']: r for r in F5}
for w, a, _, d, x, y, p, z in T10: r = ad[a]; ok((d, x, y, p, z) == (day(r['first_signed']), usd(D(r[j19])), usd(D(r[now])), usd(D(r['paid_out_in_the_file'])) if r['paid_out_in_the_file'] else 'none', r[en] or 'no'), 'the row of ' + w); known |= {x, y, p}; days.add(d)
ok([D(t[4].replace('$', '').replace(',', '')) for t in T10] == sorted((D(t[4].replace('$', '').replace(',', '')) for t in T10), reverse=True), 'the order of the ten')
el = [r for r in F5 if r[en]]; ok(has(R, 'At least {} of these {}, signed for {}, are on the lists of [May 29, 2025]'.format(len(el), len(F5), usd(v5(el)))) and sum(D(r[now]) for r in el) / v5(el) > D('.9'), 'the ended grants')
YR = rd('tables/years.tsv'); done = all(y['the_same_sum_by_the_site'] and D(y['the_same_sum_by_the_site']) == D(y['sum_of_all_entries_old_and_new_grants']) for y in YR); ok(done or not any(y['the_same_sum_by_the_site'] for y in YR), 'the sums by the site'); ok(len(YR) == 19 and done == ('compared with those of the site: equal' in L) and done != ('have not been compared yet' in L), 'the sums of the years')
ok('files, {} of them, by the name of the office'.format(len(G)) in R, 'all of them')
ok('{} of these grants carry the new name now'.format(N[sum('MESC' not in g['office_now'] for g in G)].capitalize()) in L and {g['office_now'] for g in G} == {'OFFICE OF MANUFACTURING AND ENERGY SUPPLY CHAINS (MESC)', 'CRITICAL MINERALS AND ENERGY INNOVATION (CMEI)'}, 'the new name'); has(L, 'after September 26, 2026')
# weeks
mon = lambda s: str(date.fromisoformat(s) - timedelta(date.fromisoformat(s).weekday())); K = {}
for g in G:
    K.setdefault(mon(g['first_signed']), [0, D(0)])[0] += 1
    for e in g['entries']:
        if e[0] < S0: K.setdefault(mon(e[0]), [0, D(0)])[1] += D(e[2])
T = rd('tables/by_week.tsv'); ok([t['week_from_monday'] for t in T] == [str(date(2023, 5, 22) + timedelta(7 * i)) for i in range(len(T))] and T[-1]['week_from_monday'] == '2025-01-13' and all((int(t['new_grants']), D(t['signed_for_less_what_was_taken_back'])) == tuple(K.get(t['week_from_monday'], [0, D(0)])) for t in T) and set(K) <= {t['week_from_monday'] for t in T}, 'the table of the weeks')
Wk = [t['week_from_monday'] for t in T if t['week_from_monday'] >= '2024-11-04']; ok(has(R, '\n'.join('| {} | {} | {} |'.format(day(w), *(lambda v: (v[0], usd(v[1])))(K.get(w, [0, D(0)]))) for w in Wk)), 'the weeks on the page')
top = max((v[1], w) for w, v in K.items() if w < '2024-11-04'); ok(has(R, '{}, in the week of {}.'.format(usd(top[0]), day(top[1]))) and 3 < K['2025-01-13'][1] / top[0] < 4 and 'more than three times as much' in R, 'the busiest week')
ok(has(R, 'from October 1 to November 25, 2023, the office signed {} new grants'.format(N[sum('2023-10-01' <= x <= '2023-11-25' for x in f)])), 'the year before')
# picked in public
Z = rd('tables/the_69.tsv'); s19 = lambda q: sum(D(z['signed_for_up_to_january_19_2025']) for z in q)
ok([z['award'] for z in Z] == [g['award'] for g in new], 'the list of the grants')
for z in Z:
    g = I[z['award']]; ok((z['first_signed'], z['name_on_the_grant'], z['address']) == (g['first_signed'], g['recipient'], g['address']) and D(z['signed_for_up_to_january_19_2025']) == win([g], '0', '2025-01-19') and D(z['since_then']) == win([g], S0, '9') and (z['paid_out_on_record'] == '' if g['paid_out'] is None else D(z['paid_out_on_record']) == D(g['paid_out'])) and bool(z['picked_in_public']) == bool(z['list']) == bool(z['name_on_the_list']), 'the row of ' + z['award'])
pub, aft, non = [z for z in Z if z['picked_in_public'] and z['picked_in_public'] < E], [z for z in Z if z['picked_in_public'] > E], [z for z in Z if not z['picked_in_public']]
ok(has(R, 'Of the {} grants, **{} were picked in public before November 5, 2024**. They have {}, {:.0f} percent of the money.'.format(len(Z), len(pub), usd(s19(pub)), s19(pub) / wn * 100)) and has(L, 'Of the grants of the office for factories, {} of the {} were announced before the election, {} on November 22, 2024.'.format(len(pub), len(Z), len(aft))), 'the picks')
for d in sorted({z['picked_in_public'] for z in Z} - {''}):
    q = [z for z in Z if z['picked_in_public'] == d]; ok(has(R, '| {} | '.format(day(d))) and has(R, ' | {} | {} | [list]({})'.format(len(q), usd(s19(q)), q[0]['list'])) and len({z['list'] for z in q}) == 1 and any(l.startswith('| ' + day(d) + ' | ') and ' | {} | {} | [list]'.format(len(q), usd(s19(q))) in l for l in R.splitlines()), 'the pick of ' + d)
ok(has(R, '| no day found | Mercedes-Benz Vans and Paccar | {} | {} | |'.format(len(non), usd(s19(non)))) and [z['for_whom'].split(',')[0] for z in non] == ['Mercedes-Benz Vans', 'Paccar'] and R.split('### Most of them')[1].count('| [list](') == 6, 'the two without a day')
# since then
pay = [g for g in new if g['paid_out'] is not None]; ok(has(R, '{} to {} of the {}, by the site. For the other {} it has no payment.'.format(usd(sum(D(g['paid_out']) for g in pay)), len(pay), len(new), len(new) - len(pay))), 'the payments')
minus = sorted(((sum(D(e[2]) for e in g['entries'] if D(e[2]) < 0), g['recipient']) for g in new if any(D(e[2]) < 0 for e in g['entries']))); zero = N[sum(D(g['amount']) == 0 for g in new)].capitalize(); line = [l for l in R.splitlines() if l.startswith('- **Taken back:**')][0]
ok(has(line, '{} have lost money, together {}:'.format(N[len(minus)], usd(-sum(v for v, _ in minus))), zero + ' of them stand at zero.') and [x.split() for x in re.findall(r'(\w+)[^,:$]* \$', line.split(':', 2)[2])] and re.findall(r'\$[\d,]+\d', line.split(':', 2)[2]) == [usd(-v) for v, _ in minus] and all(a.lower() in b.lower() for a, b in zip([x.strip().split()[0] for x in re.split(r' \$[\d,]*\d(?:, |\.)', line.split(':', 2)[2].lstrip('* '))], [r for _, r in minus])) and has(L, zero + ' of the {} stand at zero.'.format(len(new))), 'what was taken back')
known.update(usd(-v) for v, _ in minus)
plus = sorted(((sum(D(e[2]) for e in g['entries'] if e[0] >= S0 and D(e[2]) > 0), g['recipient']) for g in G if any(e[0] >= S0 and D(e[2]) > 0 for e in g['entries'])), reverse=True); pl = [l for l in R.splitlines() if l.startswith('- **More money')][0]; tail = pl.split('grants:')[1]
ok(has(pl, 'in September 2026 the office put another {} into {} of these same grants:'.format(usd(sum(v for v, _ in plus)), N[len(plus)])) and re.findall(r'\$[\d,]+\d', tail) == [usd(v) for v, _ in plus] and all(x.strip().split()[0].lower() in r.lower() for x, (_, r) in zip(re.split(r' \$[\d,]*\d(?:, |\.)', tail), plus)) and all(e[0][:7] == '2026-09' for g in G for e in g['entries'] if e[0] >= S0 and D(e[2]) > 0) and {r for _, r in plus} <= {g['recipient'] for g in new}, 'what was added')
known.update(usd(v) for v, _ in plus); ok(max(I)[-3:] == '156' and 'numbered higher than DE-MS0000156' in R and has(R, 'end on September 26, 2026, and on December 23, 2026'), 'the last number')
# the car plants
i = -1; C = re.findall(r'^\| (\w+ \d+, \d{4}) \| \[([^\]]*)\]\((\S*)\) \| (\$[\d,]*) \| (yes|no) \| ([^|]*) \|$', R, re.M); by = {z['address']: z for z in Z}; ok(len(C) == 10 and all(c[2] in by for c in C), 'the ten')
for d, w, a, v, y, p in C:
    z = by[a]; g = I[z['award']]; ok(d == day(g['first_signed']) and w == z['for_whom'] and v == usd(D(g['amount'])) and (y == 'yes') == (z['picked_in_public'] == '2024-07-11') and p == ('none on record' if g['paid_out'] is None else usd(D(g['paid_out']))), 'the car plant ' + w); known |= {v, p}; days.add(d)
c = [I[by[x[2]]['award']] for x in C]; add = lambda q: sum(D(g['amount']) for g in q); jy = [g for g, x in zip(c, C) if x[4] == 'yes']; ok([g['first_signed'] for g in c] == sorted(g['first_signed'] for g in c) and {z['award'] for z in Z if z['picked_in_public'] == '2024-07-11'} == {g['award'] for g in jy}, 'their order')
ok(has(R, '| | Together | {} | | {} |'.format(usd(add(c)), usd(sum(D(g['paid_out'] or 0) for g in c))), '{} of the ten were on it, {}.'.format(N[len(jy)], usd(add(jy)))) and not any('ZF' in g['recipient'].split() for g in G), 'their sums')
f5 = win(c, '2025-01-15', '2025-01-19'); ok(has(R, '{}, about half, was signed for from January 15 to 19, 2025.'.format(usd(f5))) and D('.45') < f5 / add(c) < D('.55') and max(new, key=lambda g: D(g['amount']))['recipient'].startswith('GENERAL MOTORS'), 'their last five days')
st = [I['DEMS0000%d' % x] for x in range(150, 155)]; ok(has(L, 'Five states have {} from it, picked on November 22, 2024'.format(usd(add(st)))) and all(z['picked_in_public'] == '2024-11-22' for z in Z if z['award'] in {g['award'] for g in st}), 'the states')
# the older grants
O = rd('data/older_grants.tsv'); k = ('signed_for_up_to_november_5_2024', 'november_6_2024_to_january_19_2025', 'from_january_20_2025'); w = [sum(D(o[x]) for o in O) for x in k]
ok(has(L, 'It also pays for {} grants that began before October 2022'.format(len(O)), 'They got {} more from October 2022 to the election, {} in the weeks after it and {} since.'.format(*map(usd, w))) and not {o['award'] for o in O} & set(I) and has(L, '44,226 entries from October 3, 2022, to September 26, 2026'), 'the older grants')
# owners
H = {(h['company'], h['holder'].split(',')[0]): h for h in rd('tables/owners.tsv')}; v = lambda c, n, x: H[(c, n)][x]; V, B = 'AB Volvo', 'Mercedes-Benz Group'
ok('BAIC Group {} percent, Li Shufu, the founder of the Chinese carmaker Geely, {} percent, the Kuwait Investment Authority {} percent'.format(*(v(B, n, 'percent_of_capital') for n in ('BAIC Group', 'Li Shufu', 'Kuwait Investment Authority'))) in R and 'Industrivärden {} percent of the votes and {} of the capital, Geely Holding {} percent of the votes and {} of the capital'.format(*(v(V, n, x) for n in ('Industrivärden', 'Geely Holding') for x in ('percent_of_votes', 'percent_of_capital'))) in R and len(H) == 5 and has(R, 'as of June 30, 2026', '2025]({}), December 31, 2025'.format([s['address'] for s in S if 'Volvo' in s['what']][0])), 'the owners')
# quotations, sums, days, links
Q = rd('tables/quotations.tsv')
for q in Q:
    ok('"' + q['words'] + '"' in (R if q['where_used'] == 'README.md' else L), 'the quotation {} on the page'.format(q['id']))
    if q['file'] != 'read at the address': ok(flat(q['words']) in flat((P / q['file']).read_text(encoding='utf-8')), 'the quotation {} in {}'.format(q['id'], q['file']))
rest = text
for q in Q: rest = rest.replace('"' + q['words'] + '"', '')
ok(not re.search(r'"[^"\n]{3,}?"', rest), 'words in quotation marks that are in no table')
rp = lambda n: (P / 'pages' / n).read_text(encoding='utf-8'); ok('07/11/2024' in rp('energy_department_bulletin_july_11_2024.txt') and has(R, 'On July 11, 2024, the department', 'On May 30, 2025, it ended 24 grants', 'On October 1, 2025, it ended 321 more') and 'Of the 24 awards' in rp('energy_department_may_30_2025.txt') and 'Of the 321' in rp('energy_department_october_1_2025.txt'), 'the notices')
ok(has(R, 'The election of 2024 was on November 5, 2024, and the new president took office on January 20, 2025.', 'from January 20, 2025, on', 'May 21, 2026). General Motors said on October 27, 2026') and 'with about $157 million for a plant in Michigan' in R, 'the days of the story')
known |= {'$157', '$1.7', '$630,000,000'}; days |= {'January 19, 2025', 'November 25, 2024', 'November 22, 2024', 'November 25, 2023', 'December 23, 2026'}
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text): ok(x.rstrip('.,') in known, 'a sum that no record has: ' + x)
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', text): ok(x in days, 'a day that no record has: ' + x)
for x in re.findall(r'\]\(((?:pages|data|tables)/[^)]*|LIMITS\.md|sources\.tsv|CARD\.png)\)', text): ok((P / x).exists(), 'the link ' + x)
print('{} new grants of the department, {} winters, {} after the election of 2024'.format(len(DN), len(WI), len(F5))); print('{} grants of the office before, {} after, {} car plants, {} quotations'.format(len(old), len(new), len(C), len(Q))); print('count: PASS')
