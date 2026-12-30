import pathlib, sys

# Reconstruct the role-split build on top of the deployed index.html:
#  1) apply the shell HTML/CSS/copy patch, 2) swap the app <script> block with the new obfuscated app.
html_path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
app_path = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'app.final.js')
h = html_path.read_text(encoding='utf-8')


def rep(text, old, new, count=1):
    got = text.count(old)
    assert got == count, (got, count, repr(old[:160]))
    return text.replace(old, new)


# ============================================================
# shell HTML
# ============================================================

# 1) v-year: sales comparison at top + 3 collapsed accordions
a = h.index('<main class="w one" id="v-year" hidden>')
b = h.index('</main>', a) + len('</main>')
old_year = h[a:b]
assert 'id="ysales"' in old_year and 'id="yfoot"' in old_year and 'id="q"' in old_year

new_year = '''<main class="w one" id="v-year" hidden>
<section class="step" id="sales"><h2>이번 달 총매출 비교 <span class="smut" id="salessub">(대표님 참고)</span></h2><div id="scmp"></div></section>
<section class="step"><h2>1. 귀속연도와 월</h2><select id="yy" aria-label="귀속연도" style="font-weight:700;font-size:18px;margin-bottom:10px"></select><div class="mos" id="mos"></div></section>
<section class="step"><h2>2. 강사</h2><div class="pick" id="yts"></div></section>
<section class="step" id="ysales"><h2 id="ytitle"></h2>
<button type="button" class="pfacc" data-acc="y1" aria-expanded="false" aria-controls="acc-y1" data-closed="펼치기 ▾" data-open="접기 ▴"><span>연간 총매출 · 대표님 남는 돈</span><span class="pfacc-r">펼치기 ▾</span></button>
<div id="acc-y1" class="accbody" hidden><div id="ysalesbox"></div></div>
<button type="button" class="pfacc" data-acc="y2" aria-expanded="false" aria-controls="acc-y2" data-closed="펼치기 ▾" data-open="접기 ▴"><span>월별 흐름 · 강사별 연간 요약</span><span class="pfacc-r">펼치기 ▾</span></button>
<div id="acc-y2" class="accbody" hidden><h3 class="ysub" id="ysub2">강사별 연간 사업소득 급여 · 원천세 요약</h3><div id="ysum"></div><p class="yselline yfoot" id="yfoot">일반과세자 기준(간이과세자 예외) · 주요 경비(매입세액 포함) 차감 전, 총매출 입력은 위 ‘이번 달 총매출 비교’에서 수정하세요.</p></div>
<button type="button" class="pfacc" data-acc="y3" aria-expanded="false" aria-controls="acc-y3" data-closed="펼치기 ▾" data-open="접기 ▴"><span>회원 찾기</span><span class="pfacc-r">펼치기 ▾</span></button>
<div id="acc-y3" class="accbody" hidden><label>회원명(전체 기간)<input id="q" type="search"></label><div id="rows" style="margin-top:10px"></div></div>
</section>
</main>'''
h = h[:a] + new_year + h[b:]

# 2) v-tax: remove the moved sales section
sales_sec = '<section class="step" id="sales"><h2>이번 달 총매출 비교 <span class="smut">(대표님 참고용)</span></h2><div id="scmp"></div></section>\n'
assert h.count(sales_sec) == 1, h.count(sales_sec)
h = h.replace(sales_sec, '')
assert h.count('id="sales"') == 1

# 3) accordion CSS
css_anchor = '#pdfpick .pall{display:block;width:100%;min-height:0;margin-top:12px;background:#fff;color:#1f74a6;border:0;border-radius:10px;padding:12px 14px;font-weight:700;font-size:14px;line-height:1.4}\n'
assert h.count(css_anchor) == 1
css_add = '''
/* 8) 접힘 아코디언 — 지급대장 작성(입력 내역·상세내역), 연도별 보기(연간 요약·회원 찾기) */
.pfacc{display:flex;justify-content:space-between;align-items:center;gap:10px;width:100%;min-height:0;background:#edf7fc;border:0;border-radius:12px;padding:13px 15px;font-weight:700;font-size:14.5px;line-height:1.4;color:#14293a;text-align:left;font-variant-numeric:tabular-nums}
.pfacc .pfacc-r{flex:none;color:#1f74a6;font-size:13.5px;font-weight:700;white-space:nowrap}
.pfacc[aria-expanded="true"]{background:#e2f1fa}
.accbody{margin:10px 0 12px}
.pfacc + .pfacc{margin-top:8px}
.step .ysub{font-size:15.5px;font-weight:800;line-height:1.45;margin:0 0 10px;color:var(--ink);letter-spacing:-.01em}
.accbody > .ysub:first-child{margin-top:2px}
@media(max-width:480px){.step .ysub{font-size:14.5px}}
'''
h = h.replace(css_anchor, css_anchor + css_add)

# 4) copy updates
old = '<br>원천세 확인 탭 맨 아래 총매출 비교에서 대표님 포함 총매출을 입력하면 강사 vs 대표 매출 비율과'
new = '<br>연도별 보기 탭 맨 위 ‘이번 달 총매출 비교’에서 대표님 포함 총매출을 입력하면 강사 vs 대표 매출 비율과'
h = rep(h, old, new)

old = '‘원천세 확인’ 탭 맨 아래 ‘이번 달 총매출 비교’에 대표님 포함 총매출을 입력하면 강사 매출과 대표 본인 매출 비율, 매출부가세(÷ 1.1) 분리, 강사료를 뺀 대표님 남는 돈이 바로 계산됩니다.'
new = '‘연도별 보기’ 탭 맨 위 ‘이번 달 총매출 비교’에 대표님 포함 총매출을 입력하면 강사 매출과 대표 본인 매출 비율, 매출부가세(÷ 1.1) 분리, 강사료를 뺀 대표님 남는 돈이 바로 계산됩니다.'
h = rep(h, old, new)

old = '‘원천세 확인’ 탭에서 총매출을 고치면 이 표와 합계도 바로 다시 계산됩니다.'
new = '‘연도별 보기’ 탭 맨 위 ‘이번 달 총매출 비교’에서 총매출을 고치면 이 표와 합계도 바로 다시 계산됩니다.'
h = rep(h, old, new)

old = '‘원천세 확인’ 탭에서 총매출을 바꾸면 표와 합계도 즉시 다시 계산됩니다.'
new = '맨 위 ‘이번 달 총매출 비교’에서 총매출을 바꾸면 표와 합계도 즉시 다시 계산됩니다.'
h = rep(h, old, new)

old = '‘지급대장 작성’ 탭에서 ‘수업 등록’과 ‘OT’ 버튼을 오가며 입력해도 이 달 전체 내역과 수업 등록·OT·지급액 합계가 목록 아래에 한눈에 함께 보입니다.'
new = '‘지급대장 작성’ 탭에서 ‘수업 등록’과 ‘OT’ 버튼을 오가며 입력할 수 있고, ‘N월 입력 내역 보기’를 펼치면 이 달 전체 내역과 수업 등록·OT·지급액 합계가 함께 보입니다.'
h = rep(h, old, new)

old = '‘수업 등록’·‘OT’ 버튼을 전환하며 입력해도 이 달 · 이 강사의 전체 목록과 수업 등록 합계·OT 합계·지급액(세전급여) 전체 합계가 함께 한눈에 보입니다.'
new = '‘수업 등록’·‘OT’ 버튼을 전환하며 입력할 수 있고, ‘N월 입력 내역 보기’를 펼치면 이 달 · 이 강사의 전체 목록과 수업 등록 합계·OT 합계·지급액(세전급여) 전체 합계가 함께 보입니다.'
h = rep(h, old, new)

old = '세전 지급액·소득세·지방소득세·차인지급액이 자동 산출되며, 강사별 지급대장 PDF 보내기'
new = '세전 지급액·소득세·지방소득세·차인지급액이 항상 표시되고, ‘상세내역 펼쳐 보기’를 누르면 이 달 항목별 목록이 펼쳐집니다. 강사별 지급대장 PDF 보내기'
h = rep(h, old, new)

# move the 사용법 “총매출 비교 · 매출부가세 분리” block from 02(원천세 확인) to 03(연도별 보기)
i = h.index('<div class="gi"><b>총매출 비교 · 매출부가세 분리</b>')
j = h.index('</div>', i) + len('</div>')
gi = h[i:j]
assert gi.count('맨 아래 ‘이번 달 총매출 비교’에') == 1
gi_new = gi.replace('맨 아래 ‘이번 달 총매출 비교’에', '맨 위 ‘이번 달 총매출 비교’에')
# remove original (and the 4 spaces of indentation before it, plus trailing newline)
prefix = '    '
assert h[i - len(prefix):i] == prefix
assert h[j:j + 1] == '\n'
h = h[:i - len(prefix)] + h[j + 1:]
# insert into 03 article after the 한눈에 보기 gi block
anchor = '<div class="gi"><b>한눈에 보기 — 총매출 · 사업소득 급여</b>'
k = h.index(anchor)
k2 = h.index('</div>', k) + len('</div>')
assert h.count(anchor) == 1
h = h[:k2] + '\n    ' + gi_new + h[k2:]



# swap the app script block (first plain <script> after the seed json block)
app = app_path.read_text(encoding='utf-8')
start_tag = h.index('<script>', h.index('id="seed"'))
cs = start_tag + len('<script>')
ce = h.index('</script>', cs)
assert ce - cs > 100000, ce - cs
h = h[:cs] + '\n' + app + '\n' + h[ce:]
html_path.write_text(h, encoding='utf-8')
import hashlib
print('reconstructed', len(h), hashlib.sha256(h.encode('utf-8')).hexdigest())
