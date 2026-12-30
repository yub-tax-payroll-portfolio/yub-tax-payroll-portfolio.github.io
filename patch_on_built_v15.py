import pathlib, gzip, base64, hashlib

h = pathlib.Path('index.html').read_text(encoding='utf-8')
assert hashlib.sha256(h.encode('utf-8')).hexdigest() == 'e5080596ed87d0aa475800aa7ce2a781ba47cd14eceeba9676a5a131d0cda36a', 'unexpected base index.html'

OLD_TITLE = "<section class=\"step\" id=\"sales\"><h2>이번 달 총매출 비교 <span class=\"smut\" id=\"salessub\">(대표님 참고)</span></h2><div id=\"scmp\"></div></section>"
NEW_TITLE = "<section class=\"step\" id=\"sales\"><h2>이번 달 총매출 비교</h2><div id=\"scmp\"></div></section>"
assert h.count(OLD_TITLE) == 1, 'title anchor'
h = h.replace(OLD_TITLE, NEW_TITLE, 1)

HINT_CSS = '\n#salesHint[hidden]{display:none!important}'
assert h.count(HINT_CSS) == 1, 'salesHint css anchor'
h = h.replace(HINT_CSS, '', 1)

CSS10 = "\n/* 10) 이번 달 총매출 비교 — 월 전환 스위처 · 순백 가로선 요약 · 평면 계산 기준 */\n.sym{display:flex;align-items:center;gap:8px;margin-bottom:16px}\n.sym-b{flex:none;width:44px;height:44px;min-height:0;padding:0;border:0;border-radius:12px;background:#edf7fc;color:#1f74a6;font-size:20px;font-weight:800;line-height:1;display:flex;align-items:center;justify-content:center}\n.sym-cur{flex:1;height:44px;display:flex;align-items:center;justify-content:center;background:#1f74a6;color:#fff;border-radius:12px;font-size:16.5px;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}\n#sales .sfld b{color:#1f74a6}\n#sales .sbreak{background:transparent!important;border:0!important;border-radius:0!important;padding:8px 0!important;margin-top:12px!important;border-top:1px solid #cbe1ed!important;border-bottom:1px solid #cbe1ed!important}\n#sales .sbreak .ln.nwk{gap:10px;white-space:nowrap}\n#sales .sneg{color:#c0392b}\n#sales .sbreak .ln.tot{color:#1f74a6}\n#sales .sbreak .ln.tot .tot-v{color:#1f74a6;font-weight:800}\n#sales .sbasisbtn{width:100%;margin-top:12px;min-height:0;border:0!important;background:transparent!important;color:#1f74a6!important;font-size:14px!important;font-weight:700!important;padding:10px!important}\n#sales .sbasis{background:transparent!important;border:0!important;border-radius:0!important;padding:10px 0 0!important;margin-top:0!important}\n#sales .sbasis .sbd{border-top:1px solid #cbe1ed;margin:12px 0 10px}\n"
i = h.index('<style id="preview-noto-divider">')
j = h.index('</style>', i)
assert '.sym{' not in h[i:j], 'css10 already present'
h = h[:j] + CSS10 + h[j:]

parts = sorted(pathlib.Path('.').glob('_pf_v15_app_*.txt'))
assert len(parts) == 2, [p.name for p in parts]
raw = ''.join(p.read_text(encoding='ascii') for p in parts)
app = gzip.decompress(base64.b64decode(raw)).decode('utf-8')

start_tag = h.index('<script>', h.index('id="seed"'))
cs = start_tag + len('<script>')
ce = h.index('</script>', cs)
assert ce - cs > 100000, ce - cs
h = h[:cs] + '\n' + app + '\n' + h[ce:]

digest = hashlib.sha256(h.encode('utf-8')).hexdigest()
assert digest == 'eb8f382b3b8feb27177ef0fefbb6f965ea3e545296bd61f5f1fafb23135128e8', digest
pathlib.Path('index.html').write_text(h, encoding='utf-8')
print('reconstructed index.html sha256', digest, 'chars', len(h))
