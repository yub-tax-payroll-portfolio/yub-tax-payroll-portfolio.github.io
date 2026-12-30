import pathlib, gzip, base64, hashlib

h = pathlib.Path('index.html').read_text(encoding='utf-8')
assert hashlib.sha256(h.encode('utf-8')).hexdigest() == '012f4def5c60ff40cb2410eb455e31d90ea46ef6a02b8e69c0af318e14880dec', 'unexpected base index.html'

CSS = '\n/* 9) 연도별 보기 — 모바일(≤600px) 카드형 / 데스크톱(>600px) 기존 표 그대로 */\n.ymo,.ygmo{display:none}\n@media(max-width:600px){\n  #ysalesbox .ystbl-wrap,#ysum .ystbl-wrap{display:none}\n  .ymo,.ygmo{display:block}\n  .ymc{background:#edf7fc;border-radius:14px;padding:14px 16px;margin-bottom:12px}\n  .ymc.tot{background:#e3f2fa}\n  .ymc-h{display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding-bottom:8px;margin-bottom:8px;border-bottom:1px solid #cbe1ed}\n  .ymc-h b{font-size:15.5px;font-weight:700;color:#14293a}\n  .ymc-h span{font-size:12px;color:#5b7282;font-variant-numeric:tabular-nums;white-space:nowrap}\n  .ymc-r{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:13.5px;line-height:1.55;padding:3px 0;font-variant-numeric:tabular-nums;color:#14293a}\n  .ymc-r>span:first-child{color:#4f6777}\n  .ymc-r b{font-weight:700}\n  .ymc-r.red b{color:#c0392b}\n  .ymc-r.big{font-size:15px;font-weight:800;color:#1f74a6;border-top:1px solid #cbe1ed;margin-top:6px;padding-top:8px}\n  .ymc-r.big>span:first-child{color:#1f74a6}\n  .ygmrow{padding:12px 2px;border-top:1px solid #cbe1ed}\n  .ygmo>.ygmrow:first-child{border-top:0}\n  .ygmh{display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin-bottom:6px}\n  .ygmh b{font-size:15px;font-weight:700;color:#14293a}\n  .ygmh .mo{color:#1f74a6;font-weight:800;margin-right:6px}\n  .ygmh .net{font-size:15px;font-weight:800;color:#1f74a6;font-variant-numeric:tabular-nums;white-space:nowrap}\n  .ygmg{display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;font-size:12.5px;line-height:1.5;color:#4f6777;font-variant-numeric:tabular-nums}\n  .ygmg>div{display:flex;justify-content:space-between;gap:8px}\n  .ygmg b{color:#14293a;font-weight:700}\n  .ygtot{background:#e3f2fa;border-radius:14px;padding:14px 16px;margin-top:8px}\n  .ygtot .ygmh{padding-bottom:8px;margin-bottom:8px;border-bottom:1px solid #cbe1ed}\n  .ygtot .ygmh span{font-size:12px;font-weight:400;color:#5b7282}\n}\n'

anchor = '@media(max-width:480px){.step .ysub{font-size:14.5px}}\n</style>'
assert h.count(anchor) == 1, h.count(anchor)
h = h.replace(anchor, '@media(max-width:480px){.step .ysub{font-size:14.5px}}\n' + CSS + '</style>', 1)

parts = sorted(pathlib.Path('.').glob('_pf_mc_app_*.txt'))
assert len(parts) == 2, [p.name for p in parts]
raw = ''.join(p.read_text(encoding='ascii') for p in parts)
app = gzip.decompress(base64.b64decode(raw)).decode('utf-8')

start_tag = h.index('<script>', h.index('id="seed"'))
cs = start_tag + len('<script>')
ce = h.index('</script>', cs)
assert ce - cs > 100000, ce - cs
h = h[:cs] + '\n' + app + '\n' + h[ce:]

digest = hashlib.sha256(h.encode('utf-8')).hexdigest()
assert digest == '9c25e9f49e4c7b4418590118f72f0428935978c7f4510a982b60109cbd93ea72', digest
pathlib.Path('index.html').write_text(h, encoding='utf-8')
print('reconstructed index.html sha256', digest, 'chars', len(h))
