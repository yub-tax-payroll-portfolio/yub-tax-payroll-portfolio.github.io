import pathlib, hashlib

p = pathlib.Path('index.html')
h = p.read_text(encoding='utf-8')
assert hashlib.sha256(h.encode('utf-8')).hexdigest() == 'eb8f382b3b8feb27177ef0fefbb6f965ea3e545296bd61f5f1fafb23135128e8', 'unexpected base index.html'


def rep(old, new, count=1):
    global h
    c = h.count(old)
    assert c == count, (c, old[:160])
    h = h.replace(old, new)


# 1) 카드수수료 안내 1줄 · 경고 문구
OLD_HINT = '<p class="mut" id="sfeehint" style="margin:-4px 0 0">기본 1.0% — 금융위원회 「2026년 하반기 영세·중소가맹점 우대수수료율」(2026-08-11)의 연매출 3억 초과~5억 이하 중소 가맹점 신용카드 우대수수료율 1.00%를 반영했습니다. 사업장마다 실제 수수료율은 다를 수 있어요.</p>'
NEW_HINT = '<p class="mut" id="sfeehint">기본 1.0% (금융위 중소가맹점 우대율 2026-08-11 기준 · 사업장별 상이)</p>'
rep(OLD_HINT, NEW_HINT)
rep('<details id="taxset"><summary>급여일 · 세율 설정 (수정 시 눌러서 변경)</summary>',
    '<details id="taxset"><summary>⚠️ 급여일 · 세율 설정 (수정 시 주의 · 눌러서 변경)</summary>')

# 2) 백업 박스 순백 정리용 id + 1줄 안내 + 버튼/파일 입력 정돈
OLD_BK = '<div class="box"><h3>백업</h3><p class="mut" style="margin:4px 0 12px">입력한 자료는 이 브라우저(localStorage)에 자동 저장됩니다. 브라우저를 바꾸거나 캐시를 지우면 사라질 수 있어요. 백업 파일로도 저장해 둘 수 있습니다.</p><div class="row"><button id="bkp" class="go">백업 파일 저장</button><label class="row" style="color:var(--ink)"><span>백업 불러오기</span><input id="bki" type="file" accept=".json" style="width:auto;max-width:100%;padding-top:8px"></label></div><p id="bkm" class="mut" style="margin-top:10px" role="status"></p></div>'
NEW_BK = '<div class="setdiv" aria-hidden="true"></div>\n  <div class="box" id="bkbox"><h3>백업</h3><p class="mut" id="bkdesc">이 브라우저에만 저장돼요. 캐시를 지우기 전에 파일로 백업해 두세요.</p><button id="bkp" class="go">백업 파일 저장</button><label for="bki" id="bklbl">백업 불러오기</label><input id="bki" type="file" accept=".json"><p id="bkm" class="mut" role="status"></p></div>'
rep(OLD_BK, NEW_BK)

# 3) CSS block 11 inside <style id="preview-noto-divider">
CSS11 = """
/* 11) 설정 — 기본 설정·백업 순백 가로선 정리 · 카드수수료 안내 1줄 · 급여일·세율 경고 강조 */
#v-set #sf,#v-set #bkbox{background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;padding:0!important}
#v-set #sf input:not([type=checkbox],[type=radio]),#v-set #sf select{background-color:#f4f8fb!important}
#v-set #sf .g>label{font-size:13px;font-weight:700;color:#4f6777}
#sfeehint{margin:8px 0 14px!important;font-size:11.5px!important;line-height:1.45!important;color:#5b7282!important}
#taxset{margin:0!important;padding:13px 0!important;border-top:1px solid #cbe1ed!important;border-bottom:1px solid #cbe1ed!important}
#taxset>summary{min-height:0!important;padding:0!important;font-size:14.5px!important;font-weight:700!important;line-height:1.4!important;color:#b45309!important;gap:6px}
#taxset>summary::before{color:#b45309!important}
#taxset[open]>summary{padding-bottom:12px!important}
#v-set .setdiv{border-top:1px solid #cbe1ed;margin:20px 0 18px}
#v-set #bkdesc{margin:0 0 14px!important}
#v-set #bkbox>h3{margin:0 0 8px}
#v-set #bkbox #bkp{display:block;margin:0 0 14px}
#v-set #bkbox>label{display:block;font-size:13px;font-weight:700;color:#4f6777;margin:0 0 6px}
#v-set #bkbox #bki{display:block;width:100%;height:auto!important;min-height:44px;background:#f4f8fb!important;border-radius:10px!important;padding:10px 12px!important;font-size:14px!important;line-height:1.4;color:#4f6777!important}
#v-set #bkbox #bki::file-selector-button{background:#fff;border:1px solid #cbe1ed;border-radius:7px;padding:4px 10px;margin-right:10px;font:inherit;font-size:12.5px;font-weight:700;color:#14293a;cursor:pointer}
#v-set #bkbox #bkm{margin:8px 0 0!important;font-size:12px!important;line-height:1.45;color:#6b8190!important}
"""
i = h.index('<style id="preview-noto-divider">')
j = h.index('</style>', i)
assert '.setdiv{' not in h[i:j], 'css11 already present'
h = h[:j] + CSS11 + h[j:]

digest = hashlib.sha256(h.encode('utf-8')).hexdigest()
assert digest == 'ddd0213a868bf206d65ade7db7942c95952f4b3f9f57034f412c18aa25ef9a0e', digest
p.write_text(h, encoding='utf-8')
print('reconstructed index.html sha256', digest, 'chars', len(h))
