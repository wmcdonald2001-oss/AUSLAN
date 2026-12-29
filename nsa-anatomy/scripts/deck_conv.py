import sys, json, re, os, glob
qdir = sys.argv[1]
SUFFIX = os.environ.get('SUFFIX','t2'); DIFF = int(os.environ.get('DIFF','0')); SRC=os.environ.get('SRC',"Last's text")
KEY = {'TFFF':'A','FTFT':'B','TTTF':'C','FFFT':'D','TTTT':'E'}
names = {}
for f in glob.glob(os.path.join(qdir, '*.json')):
    j = json.load(open(f)); names[j['code']] = j['region']
tally = {}; errs = []; bycode = {}
for path in sys.argv[2:]:
    code = None; cur = None
    for line in open(path):
        line = line.rstrip('\n')
        if not line.strip(): continue
        if line.startswith('## '): code = line[3:].strip(); bycode.setdefault(code, []); continue
        if line.startswith('# '):
            parts = [x.strip() for x in line[2:].split('|')]
            y = int(parts[2]) if len(parts) > 2 and parts[2] else 2
            cur = {'t': parts[0], 'y': y, 's': parts[1], 'o': []}
            if DIFF: cur['d'] = DIFF; cur['src'] = SRC
            bycode[code].append(cur); continue
        tf, st, ex = [x.strip() for x in line.split('|', 2)]
        paras = [p.strip() for p in ex.split('//') if p.strip()]
        if len(paras) > 1 and re.fullmatch(r"\(Last's[^)]*\)", paras[-1]): paras = paras[:-2] + [paras[-2] + ' ' + paras[-1]]
        cur['o'].append([st, 1 if tf == 'T' else 0, '\n'.join(paras)])
for code, qs in bycode.items():
    for q in qs:
        pat = ''.join('T' if o[1] else 'F' for o in q['o'])
        if len(q['o']) != 4 or (q['y']==2 and pat not in KEY): errs.append(f"{code}: {q['s']} {pat}")
        k = 'T1' if q['y']==1 else KEY.get(pat,'?'); tally[k]=tally.get(k,0)+1
    out = os.path.join(qdir, f'{code}-{SUFFIX}.json')
    json.dump({'code': code, 'region': names[code], 'questions': qs}, open(out, 'w'), indent=1, ensure_ascii=False)
    print(code, len(qs))
print('keys', dict(sorted(tally.items())), 'errors', errs)
