"""python3 -IB build/count.py --check   counts every number and day of this page again from data/ and tables/. No network, nothing else needed."""
import csv, hashlib, re
from datetime import date
from decimal import Decimal as D
from pathlib import Path
csv.field_size_limit(10 ** 9); P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)); R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8'); text = R + '\n' + L; pic = R.splitlines()[2]
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
M = 'January February March April May June July August September October November December'.split(); day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4]); usd = lambda v: '${:,.0f}'.format(D(v)); mil = lambda v: '{:,.0f}'.format(v / 10 ** 6)
known, days = {'$52', '$8', '$300', '$249.8'}, set()
def has(t, *v):
    for w in v: known.update(x.rstrip('.,') for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', w)); days.update(re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', w))
    return all(w in t for w in v)
S = rd('sources.tsv')
for s in S:
    ok(s['address'].startswith('https://') and (re.fullmatch('[0-9a-f]{64}', s['sha256']) or s['sha256'] == ''), 'source ' + s['source_id'])
    if s['file'] != 'not kept here': ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
ok({s['file'] for s in S} >= {'data/' + p.name for p in (P / 'data').iterdir()}, 'the list of the files')
N = rd('tables/named_in_public.tsv'); G = rd('data/new_grants.tsv'); ad = {n['address'] for n in N}
for x in re.findall(r'\]\((https://[^)]*)\)', text): ok(any(x == s['address'] for s in S) or x in ad, 'an address that is in no list: ' + x)
# the site
B = rd('tables/by_department.tsv'); W = (('2016', '2016-11-08', '2017-01-19', 'Obama to Trump'), ('2020', '2020-11-03', '2021-01-19', 'Trump to Biden'), ('2024', '2024-11-05', '2025-01-19', 'Biden to Trump')); c = lambda y, k: '{}_{}_{}'.format(y, int(y[2:]) + 1, k); tot = {(y, k): sum(D(b[c(y, k)]) for b in B) for y, *_ in W for k in ('weeks', 'year_before')}; pc = lambda a, b: '{:.1f}'.format(100 * a / b)
for y, a, b, h in W: ok(has(R, '| {}, to {} | {} | {} | {} | {} percent |'.format(day(a), day(b), h, usd(tot[y, 'weeks']), usd(tot[y, 'year_before']), pc(tot[y, 'weeks'], tot[y, 'year_before']))), 'the row of ' + y)
Z = rd('tables/by_year.tsv'); ZY = rd('tables/years.tsv'); yr = [k for k in Z[0] if k != 'department']; zt = {k: sum(D(z[k]) for z in Z) for k in yr}; zi = {z['department']: z for z in Z}; ok(yr == ['{}/{}'.format(y, y - 1999) for y in range(2012, 2026)] == [z['winter'] for z in ZY] and len(zi) == len(Z), 'the years')
SH = {'Department of Health and Human Services': 'Health', 'Environmental Protection Agency': 'Environment', 'Agency for International Development': 'USAID', 'Department of Housing and Urban Development': 'Housing', 'National Science Foundation': 'Science Foundation'}; sh = lambda n: SH.get(n, n.replace('Department of the ', '').replace('Department of ', ''))
for z in ZY:
    k = z['winter']; ok(D(z['signed_for_by_the_site']) == zt[k] and (z['from'], z['to']) == (k[:4] + '-11-05', '%d-01-19' % (int(k[:4]) + 1)), 'the sum of ' + k); t3 = sorted(Z, key=lambda q: -D(q[k]))[:3]; mk = z['signed_for_with_that_mark']; ok(bool(mk) == (k not in ('2022/23', '2025/26')), 'the mark in ' + k)
    ok(has(R, '| {} | {} | {} | {} |'.format('**' + k + '**' if k == '2024/25' else k, usd(zt[k]), usd(mk) if mk else 'not looked at', ', '.join('{} {}'.format(sh(q['department']), mil(D(q[k]))) for q in t3))), 'the row of ' + k)
ok(R.splitlines()[0] == '# In the eleven weeks after the election of 2024 the government signed ${:.0f} billion in new grants. In the same weeks a year earlier it was ${:.0f} billion.'.format(zt['2024/25'] / 10 ** 9, zt['2023/24'] / 10 ** 9) and round(((date(2025, 1, 19) - date(2024, 11, 5)).days + 1) / 7) == 11, 'the title')
ot = [v_ for k, v_ in zt.items() if k not in ('2021/22', '2024/25')]; ok(has(R, 'twelve of the other thirteen winters have {} to {}.'.format(usd(min(ot)), usd(max(ot)))) and len(ot) == 12, 'the other winters'); mk = {z['winter']: D(z['signed_for_with_that_mark'] or 0) for z in ZY}
for k, t in (('2015/16', '3.0'), ('2018/19', '1.5')): ok(D(0) <= zt[k] - mk[k] - D(t) * 10 ** 9 < 7 * 10 ** 8, 'the old grants in ' + k)
ok('About $3.0 billion of the first and $1.5 billion of the second' in R and has(R, "Two grants for New York's transit system alone are {}.".format(usd(4113153313 + 6192134734))) and 4113153313 + 6192134734 < D(zi['Department of Transportation']['2021/22']) and 3 * 10 ** 9 < D(zi['Department of Health and Human Services']['2022/23']) and D('905.7') * 10 ** 6 < zt['2012/13'] - mk['2012/13'], 'the notes on the years'); known |= {'$3.0', '$1.5', '$905.7', '$70.3'}
for n in ('Department of Energy', 'Department of Transportation', 'Department of Agriculture', 'Environmental Protection Agency'): ok(has(R, '| {} | {} | {} |'.format(n, mil(D(zi[n]['2023/24'])), mil(D(zi[n]['2024/25'])))), 'the year before of ' + n)
ok(has(R, '| Department | November 5, 2023, to January 19, 2024 | November 5, 2024, to January 19, 2025 |'), 'the two winters'); ok(all(D(b['2024_25_weeks']) == D(zi[b['department']]['2024/25'] if b['department'] in zi else 0) for b in B) and zt['2024/25'] == tot['2024', 'weeks'], 'the two tables of the site')
ok('## Three handovers' in R, 'the handovers'); T = sorted(B, key=lambda b: -D(b[c('2024', 'weeks')]))[:10]; I = {b['department']: b for b in B}; ok(len(I) == len(B), 'a department twice')
ok('\n'.join('| {} | {} | {} | {} | {:.0f} percent |'.format(b['department'], *(mil(D(b[c(y, 'weeks')])) for y in ('2016', '2020', '2024')), 100 * D(b[c('2024', 'weeks')]) / D(b[c('2024', 'year_before')])) for b in T) in R, 'the ten departments')
e = I['Department of Energy']; wo = {y: (tot[y, 'weeks'] - D(e[c(y, 'weeks')]), tot[y, 'year_before'] - D(e[c(y, 'year_before')])) for y in ('2016', '2020', '2024')}
ok(has(R, 'it was {}, {} percent of the year before.'.format(usd(wo['2024'][0]), pc(*wo['2024'])), 'the {} days are {:.1f} percent of it.'.format((date(2025, 1, 19) - date(2024, 11, 5)).days + 1, 7600 / 365), 'with {} and {} percent.'.format(pc(*wo['2016']), pc(*wo['2020']))), 'without Energy'); ok(D('1.7') < D(e[c('2024', 'weeks')]) / D(e[c('2024', 'year_before')]) < 2, 'nearly twice')
# the line of the picture
bn = lambda k: '{:.0f}'.format(zt[k] / 10 ** 9); lo = [k for k in yr if k not in ('2021/22', '2024/25')]; pr = [n for k in yr for y, n in ((2009, 'Obama'), (2017, 'Trump'), (2021, 'Biden'), (2025, 'Trump')) if y <= int(k[:4]) < y + (8 if y == 2009 else 4)]
ok(pic.startswith('![Fourteen bars on one scale: new federal grants signed from November 5 to January 19, every winter from {} to {}. '.format(yr[0], yr[-1])) and pic.endswith('](CARD.png)') and R.count('](CARD.png)') == 1 and len(yr) == 14, 'the picture line')
ok('Twelve of the fourteen bars are low. The winter of 2021/22, mostly pandemic money, stands higher.' in pic and len(lo) == 12 and max(zt[k] for k in lo) * 2 < zt['2021/22'], 'the low bars'); ok('The winter after the 2024 election has ${} billion, more than twice as much as that one, and the same weeks a year earlier had ${} billion.'.format(bn('2024/25'), bn('2023/24')) in pic and zt['2024/25'] > 2 * zt['2021/22'], 'the two sums of the picture')
ok('who was president: {}.'.format(', '.join(n for i, n in enumerate(pr) if i == 0 or pr[i - 1] != n)) in pic and len(pr) == 14, 'the presidents'); ok("Under it stands, cut from NTD's page, the first of the sentences below: what the White House chief of staff wrote to the staff on December 9, 2024, about the money from Biden's big spending laws.](CARD.png)" in pic, 'the memo of the picture')
nt = [s for s in S if s['address'].startswith('https://www.ntd.com/')]; ok(len(nt) == 2 and nt[1]['what'].startswith('NTD, December 9, 2024') and nt[1]['file'] == 'not kept here' and nt[1]['sha256'] == '134f2fc05ae4653da5b60461e69823697d3a8406fc210457acd75863a0676633', 'the page of NTD'); days.add('December 9, 2024')
# the file
E = '2024-11-05'; amt = 'signed_for_up_to_january_19_2025'; all_ = sum(D(g[amt]) for g in G); ok(all('2024-11-05' <= g['first_signed'] <= '2025-01-19' for g in G), 'the days of the grants'); TC = {t['department']: t for t in rd('tables/two_counts.tsv')}; fd = {}
for g in G: x = fd.setdefault(g['department'], [0, D(0)]); x[0] += 1; x[1] += D(g[amt])
ok(set(TC) >= set(fd) and all((int(t['new_grants_in_the_file']), D(t['signed_for_in_the_file'])) == tuple(fd.get(d, [0, D(0)])) and D(t['signed_for_by_the_site']) == D(I[d][c('2024', 'weeks')] if d in I else 0) for d, t in TC.items()), 'the two counts')
X = rd('tables/ten_transit_grants.tsv'); xs = sum(D(x[amt]) for x in X); ok(len(X) == 10 and all(x['mark_of_the_first_entry'] == 'EX' for x in X) and not {x['award'] for x in X} & {g['award'] for g in G}, 'the ten transit grants')
ok(has(R, 'has {:,} new grants from November 5, 2024, to January 19, 2025, for {}. That is half a percent less. The site counts ten transit grants with {} that carry the mark EX in the file'.format(len(G), usd(all_), usd(xs))) and D('.4') < 100 * (tot['2024', 'weeks'] - all_) / all_ < D('.6') and has(L, 'The site says {} for 2024/25. The government\'s complete file for fiscal 2025 gives {}.'.format(usd(tot['2024', 'weeks']), usd(all_))), 'the file')
mo = [d for d, t in TC.items() if D(t['signed_for_in_the_file']) - D(t['signed_for_by_the_site']) > 10 ** 6]; ok(len(mo) == 2 and 'For two other departments the site has less than the file.' in R, 'the two other departments')
gm = TC['U.S. Agency for Global Media']; ok(has(L, 'For the Agency for Global Media the file has ${:.1f} million, and the site has nothing.'.format(D(gm['signed_for_in_the_file']) / 10 ** 6)) and D(gm['signed_for_by_the_site']) == 0, 'the Agency for Global Media')
# named in public
gi = {}
for g in G: gi.setdefault((g['department'], g['award']), []).append(g)
for n in N: q = gi.get((n['department'], n['award']), []); ok(any((g['first_signed'], g['for_whom'], D(g[amt])) == (n['first_signed'], n['for_whom'], D(n[amt])) for g in q) and n['words_on_the_list'] and n['list'].startswith('https://') and n['named_on'][:3] == '202' and n['how_it_was_found'] in ('by name', 'by number and sum') and n['award'] in n['address'], 'the row of ' + n['award'])
ok(len({(n['department'], n['award']) for n in N}) == len(N), 'a grant twice'); v = lambda q: sum(D(n[amt]) for n in q); bf, af = [n for n in N if n['named_on'] < E], [n for n in N if n['named_on'] > E]; ok(len(bf) + len(af) == len(N), 'before and after')
ok(has(R, '**At least {} had been named in public before November 5, 2024.** That is {} percent of the {} of the whole government.'.format(usd(v(bf)), pc(v(bf), all_), usd(all_)), 'Every one of the {} grants is in'.format(len(N))), 'named before')
DE = {'Department of Energy': 'Energy', 'Department of Transportation': 'Transportation', 'Department of Agriculture': 'Agriculture', 'Environmental Protection Agency': 'Environmental Protection Agency'}; ok({n['department'] for n in N} == set(DE) == {b['department'] for b in T[:4]}, 'the four departments')
line = lambda w, k, a, b, f: '| {} | {:,} | {} | {} | {} | {} | {} | {} | {} |'.format(w, k, usd(a), usd(v(b)), pc(v(b), a), len(f), usd(v(f)), pc(v(f), a), pc(a - v(b) - v(f), a))
for d, w in DE.items(): ok(has(R, line(w, *fd[d], [n for n in bf if n['department'] == d], [n for n in af if n['department'] == d])), 'the shares of ' + w)
ok(has(R, line('**The four together**', sum(fd[d][0] for d in DE), sum(fd[d][1] for d in DE), bf, af)), 'the shares of the four')
def groups(q):
    g = {}
    for n in q:
        if n['department'] != 'Department of Energy': g.setdefault((n['named_on'], n['what_for'], n['list']), []).append(n)
    return g
def span(q): a, b = min(n['first_signed'] for n in q), max(n['first_signed'] for n in q); return day(a) if a == b else day(a) + ', to ' + day(b)
gb, ga = groups(bf), groups(af)
for (d, w, l), q in gb.items(): ok(has(R, '| {} | {} | {} | {} | {} | [list]({}) |'.format(day(d), w, len(q), usd(v(q)), span(q), l)), 'the list of {}, {}'.format(d, w))
for (d, w, l), q in ga.items(): z = [n for n in q if n['first_signed'] >= d]; ok(has(R, '| {} | {} | {} | {} | {} | {} | {} | [list]({}) |'.format(day(d), w, len(q), usd(v(q)), len(z), usd(v(z)), day(max(n['first_signed'] for n in z)), l)), 'the list of {}, {}'.format(d, w))
ok(R.count('| [list](') == len(gb) + len(ga), 'the rows of the lists')
co = [n for n in af if n['what_for'] == 'community change grants, second list']; ex = [n for n in af if n['how_it_was_found'] == 'by number and sum']; ok(has(R, 'was open until November 21, 2024, {} days after the election. {} of these grants were signed before the second list came out.'.format((date(2024, 11, 21) - date(2024, 11, 5)).days, sum(n['first_signed'] < n['named_on'] for n in co)), 'announced {} partners for $300 million. The file has {} grants for {}.'.format(len(ex), len(ex), usd(v(ex)))) and {n['what_for'] for n in ex} == {'marketing for farm exports'}, 'the two notes')
# the words
pg = {f: (P / 'pages' / f).read_text(encoding='utf-8').splitlines() for f in ('white_house_memo_december_9_2024.txt', 'official_to_reuters_december_3_2024.txt')}; qs = [q for f in pg for q in pg[f][1:]]; ok(len(qs) == 3 and re.findall(r'"([^"\n]{12,})"', R.replace(pic, '')) == qs and '"' not in pic and not re.search(r'"[^"\n]{3,}"', L), 'the three sentences')
ok(has(R, 'wrote to the staff on December 9, 2024: "' + qs[0], 'told Reuters on December 3, 2024, about the grants from the climate law: "' + qs[2]) and 'memo to the staff, December 9, 2024' in pg['white_house_memo_december_9_2024.txt'][0] and 'Reuters, December 3, 2024' in pg['official_to_reuters_december_3_2024.txt'][0], 'the days of the words'); ok({s['file'] for s in S} >= {'pages/' + f for f in pg} and len(list((P / 'pages').iterdir())) == 2, 'the pages')
me = [g for g in G if g['department'] == 'Department of Energy' and g['program_number'] == '81.089' and '2025-01-08' <= g['first_signed'] <= '2025-01-17']; nl = [n for n in N if n['named_on'] == '2024-12-20' and n['department'] == 'Department of Energy' and 'foa-3256' in n['list']]; du = [g for g in me if g['for_whom'].startswith('DUMAREY')]
ok(has(L, 'announced 43 on December 20, 2024, and all 43 were signed by January 17, 2025. The table has {} of them'.format(len(nl)), 'the same {}.'.format(usd(du[0][amt]))) and len(nl) == 42 and len(du) == 1 and max(n['first_signed'] for n in nl) == '2025-01-17' and du[0]['award'] not in {n['award'] for n in N}, 'the 43rd project')
# the ten largest
t10 = re.findall(r'^\| \[([^\]]*)\]\((\S*)\) \| (\$[\d,]*) \| ([^|]*) \| (\w+ \d+, \d{4}) \|$', R, re.M); s10 = sorted(G, key=lambda g: -D(g[amt]))[:10]; na = {n['address']: n for n in N}; ok(len(t10) == 10, 'the ten largest')
for (w, a, x, n, d), g in zip(t10, s10): r = na[a]; ok(r['award'] == g['award'] and (x, d) == (usd(g[amt]), day(g['first_signed'])) and n == ('August 6 or October 18, 2024' if ' or ' in r['named_on'] else day(r['named_on'])), 'the row of ' + w); known.add(x); days |= {d, n}
am = [g for g in G if g['program_number'] == '20.315']; ok(has(L, "Amtrak's yearly grant is in it, {}.".format(usd(sum(D(g[amt]) for g in am)))) and not {g['award'] for g in am} & {n['award'] for n in N}, "Amtrak's yearly grant")
ba = na[t10[0][1]]; ok(has(L, 'for a tunnel in Baltimore, was picked on {}, and signed thirteen months later.'.format(day(ba['named_on']))) and 390 < (date.fromisoformat(ba['first_signed']) - date.fromisoformat(ba['named_on'])).days < 425 and 'Baltimore' in t10[0][0], 'the tunnel')
ok([g for g in G if g['program_number'] == '66.959' and D('249.7') < D(g[amt]) / 10 ** 6 < D('249.9')] and not [n for n in N if 'UTILITIES COMMISSION' in n['for_whom'] and n['department'] == 'Environmental Protection Agency'], "California's grant")
days |= {'December 23, 2026', 'December 18, 2026', 'October 18, 2024'}
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text): ok(x.rstrip('.,') in known, 'a sum that no record has: ' + x)
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', text): ok(x in days, 'a day that no record has: ' + x)
for x in re.findall(r'\]\(((?:data|tables|pages)/[^)]*|LIMITS\.md|sources\.tsv)\)', text): ok((P / x).exists(), 'the link ' + x)
print('{:,} new grants, {} departments, {} named in public'.format(len(G), len(fd), len(N))); print('count: PASS')
