#!/usr/bin/env python3
"""Rà mọi nút trên các trang khách bằng Chromium thật, ở 390 px và 1440 px.

v598 (16/10/2026): nút "Gửi yêu cầu đặt bánh" bị co thành viên tròn khi có
dòng báo lỗi, vì dòng báo nằm chung hàng flex với nút. Công cụ này tìm đúng
kiểu lỗi đó ở MỌI nút, không chỉ nút gửi:

  - nút hẹp hơn bề rộng chữ của chính nó (bị flex ép co);
  - vùng bấm dưới 44 px (AGENTS.md điều 13);
  - chữ tràn khỏi nút;
  - trang cuộn ngang;
  - nút nằm ngoài khung nhìn theo chiều ngang (v734, Codex #674: thanh tab dưới
    của trang Thành viên trượt nửa ra ngoài màn máy tính);
  - nút có viên vẽ bằng ::before lùi vào trong hiện vòng thứ hai khi rê chuột
    hay chọn bằng bàn phím (v762, ảnh anh Việt 09/12/2026: nút Khách sỉ);
  - nhãn sửa ở Biên tập web không áp lên trang (v734, Codex #674: trang Ứng
    tuyển có nhãn đầu trang nhưng chưa nạp chu.js).

Mỗi trang chụp hai lần: bình thường, và sau khi nhét một câu báo lỗi dài vào
mọi ô thông báo ([role=status], [aria-live], các ô *Hint, .thong-bao) để giả
lập lúc trang báo lỗi. Đây là phép thử chịu tải bố cục, không phải chuỗi thao
tác của khách; chuỗi thao tác thật nằm ở ca kiểm riêng.

Chỉ dùng fixture localhost (cong_cu/xem_thu_web_vue.py), chặn mọi mạng ngoài,
không đọc dữ liệu khách thật. Trả mã 1 nếu có vi phạm.

    python3 cong_cu/ra_nut_web.py [--anh /tmp/anh-nut] [--json /tmp/ra-nut.json]
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chup_web_vue import ban_nhap, cho_may_chu  # noqa: E402

GOC = Path(__file__).resolve().parents[1]

LOI_DAI = ("Chưa gửi được đơn. Hệ thống bán hàng của chúng tôi từ chối đơn này. Quý khách "
	"nhắn qua Messenger, hoặc bấm gửi lại sau ít phút.")

# Trang dựng bằng Jinja ở máy chủ: dựng tạm bằng jinja2, giá trị trống thành
# chữ mẫu để có độ dài thật.
TRANG_WWW = {
	'/dat-ban': ('vagabond/www/dat-ban.html', ['#dat-ban']),
	'/thanh-vien': ('vagabond/www/thanh-vien.html', ['#dang-nhap', '#ho-so', '#xac-thuc']),
	'/ung-tuyen': ('vagabond/www/ung-tuyen.html', []),
	'/chinh-sach-bao-mat': ('vagabond/www/chinh-sach.html', []),
	'/bang-gia-si': ('vagabond/www/bang-gia-si.html', []),
	'/banh/xong/thu': ('vagabond/www/banh/xong.html', []),
}

# v734: khách đã đăng nhập trang Thành viên (dữ liệu GIẢ), cho cảnh www:/thanh-vien#club.
THANH_VIEN_MAU = json.loads((GOC / 'cong_cu/thanh_vien_mau.json').read_text())

CAU_HINH_DAT_BAN = {'bat': 1, 'ten_co_so': 'Cửa hàng Sài Gòn', 'dia_chi': '9 Trần Cao Vân, P. Sài Gòn', 'hom_nay': '2026-10-17',
	'toi_da_khach': 20, 'dip': ['Sinh nhật', 'Kỷ niệm', 'Gặp gỡ công việc'], 'khu_vuc': ['Trong nhà', 'Ngoài trời', 'Bàn ghế cao'],
	'khung_gio': ['09:00', '10:00', '11:00', '14:00', '15:00', '16:00', '17:00', '18:00', '19:00']}

JS_DO = r"""(nguong) => {
  const ra = [];
  const hien = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const ten = e => (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0,2).join('.') : '') + ' "' + (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g,' ').slice(0,40) + '"';
  const ds = [...document.querySelectorAll('button, a.btn, a.tab, nav a, [role=button], input[type=submit]')].filter(hien);
  for (const e of ds) {
    const r = e.getBoundingClientRect();
    // Nút nằm khuất ngoài khung đang xem theo chiều ngang (băng cuộn ngang có chủ ý) thì bỏ qua đo co.
    const chu = (e.innerText || '').trim();
    if (chu && e.parentElement) {
      // Bị ép co: cho nút rộng bằng hàng chứa nó thì chữ nằm gọn (thấp hơn hẳn),
      // còn hiện tại nút hẹp và cao vọt vì chữ phải xuống dòng từng chữ một.
      // Đo tại chỗ để giữ nguyên ngữ cảnh CSS, đo xong trả lại kiểu cũ.
      const cha = e.parentElement.getBoundingClientRect().width;
      const cu = e.getAttribute('style');
      e.style.setProperty('flex', 'none', 'important'); e.style.setProperty('width', cha + 'px', 'important');
      e.style.setProperty('max-width', 'none', 'important'); e.style.setProperty('align-self', 'flex-start', 'important');
      e.style.setProperty('height', 'auto', 'important');
      const cao_rong = e.getBoundingClientRect().height;
      if (cu === null) e.removeAttribute('style'); else e.setAttribute('style', cu);
      if (r.height > cao_rong * 1.5 + 2 && r.width < cha * 0.6)
        ra.push({loai: 'nut_bi_ep', nut: ten(e), rong: Math.round(r.width), cao: Math.round(r.height), cao_khi_du_rong: Math.round(cao_rong)});
    }
    if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX !== 'auto') ra.push({loai: 'chu_tran', nut: ten(e)});
    const nho = Math.min(r.width, r.height);
    if (nho < nguong - 0.5 && !e.closest('[data-cho-phep-nho]')) ra.push({loai: 'vung_bam_nho', nut: ten(e), rong: Math.round(r.width), cao: Math.round(r.height)});
    // v734: nút trượt ra ngoài khung nhìn (trừ khi nằm trong băng cuộn ngang hay khung cắt có chủ ý).
    let cuonNgang = false;
    for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) {
      const ox = getComputedStyle(a).overflowX; if (ox === 'auto' || ox === 'scroll' || ox === 'hidden' || ox === 'clip') { cuonNgang = true; break; } }
    if (!cuonNgang && (r.left < -1 || r.right > innerWidth + 1))
      ra.push({loai: 'nut_ngoai_khung', nut: ten(e), trai: Math.round(r.left), phai: Math.round(r.right), khung: innerWidth});
  }
  const tt = document.getElementById('trang-thai');
  if (tt && tt.classList.contains('loi')) { const r = tt.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) ra.push({loai: 'bao_loi_ngoai_khung_nhin', top: Math.round(r.top), cao_khung: innerHeight}); }
  const cuon = document.documentElement.scrollWidth - document.documentElement.clientWidth;
  if (cuon > 1) ra.push({loai: 'trang_cuon_ngang', du: cuon});
  return {so_nut: ds.length, loi: ra};
}"""

JS_BAO_LOI = r"""(loi) => {
  const o = new Set([...document.querySelectorAll('[role=status], [aria-live], [id$=Hint], [id$=hint], .thong-bao, #sendHint')]);
  o.forEach(e => { e.hidden = false; e.innerHTML = '<b>' + loi.split('.')[0] + '.</b> ' + loi.split('.').slice(1).join('.'); });
  return o.size;
}"""


# v1171 (ảnh anh Việt 28/12/2026 hộp Chọn cỡ bánh: "chứng tỏ chưa sửa hoàn chỉnh"): dấu vết của bản giao diện
# cũ còn sót. Đo trên màn đã dựng, không dò chữ trong CSS, vì lần này luật mới có đủ mà bị luật cũ ưu tiên
# cao hơn đè mất. Bốn dấu vết: nút, ô nhập, hộp còn góc vuông; dấu X, dấu ? là ký tự chữ; chữ cam trên nền
# đen (anh Việt 28/12: chữ dùng xanh Robin); mục hỏi đáp còn hình tam giác của trình duyệt.
JS_BAN_CU = r"""() => {
  const ra = new Map();
  const mau = s => { const m = (s.match(/[\d.]+/g) || [0, 0, 0, 0]).map(Number); return {r: m[0], g: m[1], b: m[2], a: m[3] === undefined ? 1 : m[3]}; };
  const ten = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const them = (loai, e, them_) => { const k = loai + ten(e); if (!ra.has(k)) ra.set(k, {loai, nut: ten(e), ...them_}); };
  for (const e of document.querySelectorAll('body *')) {
    if (e.closest('svg') || e.tabIndex === -1 && e.closest('[aria-hidden=true]')) continue;
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (r.width < 24 || r.height < 20 || s.visibility === 'hidden') continue;
    const vien = ['Top', 'Right', 'Bottom', 'Left'].every(x => parseFloat(s['border' + x + 'Width']) > 0 && s['border' + x + 'Style'] !== 'none' && mau(s['border' + x + 'Color']).a > 0.03);
    const nut = e.matches('button, a') && r.height >= 36 && mau(s.backgroundColor).a > 0.5;
    if ((vien || nut) && parseFloat(s.borderTopLeftRadius) < 6 && s.borderTopLeftRadius.indexOf('%') < 0) them('goc_vuong_ban_cu', e, {bo: s.borderTopLeftRadius});
    const chu = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join('');
    if (chu && /^[\u00d7\u2715\u2716?]$/.test(chu) && e.closest('button, a')) them('bieu_tuong_la_chu', e, {chu});
    const c = mau(s.color);
    if (chu && c.r > 200 && c.g > 90 && c.g < 205 && c.g - c.b > 50) them('chu_cam', e, {mau: s.color, chu: chu.slice(0, 30)});
    if (e.tagName === 'SUMMARY' && s.display === 'list-item' && s.listStyleType !== 'none') them('tam_giac_trinh_duyet', e, {});
  }
  return [...ra.values()];
}"""

# v1188 (anh Việt 29/12/2026, trang Bánh sỉ: "chữ không được đồng bộ với toàn bộ web, có mấy chỗ có phông
# khác"): cả web chỉ có Qualy (chữ đọc, ô nhập, giá) và Vagabond Sans (tiêu đề, tên). Phông hệ thống chỉ
# dành cho nhãn, nút IN HOA. Đo phông trình duyệt thật sự dùng ở từng chỗ có chữ, kể cả chữ trong ô nhập.
JS_PHONG = r"""() => {
  const ra = new Map();
  for (const e of document.querySelectorAll('body *')) {
    if (e.closest('svg, noscript, script, style') || !e.getClientRects().length) continue;
    const s = getComputedStyle(e), o = e.matches('input:not([type=checkbox]):not([type=radio]), textarea, select');
    if (e.matches('.rail .day b')) continue; // số ngày: cùng phông số với màn Đặt bánh trước
    if (!o && ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const p = s.fontFamily.split(',')[0].replace(/["']/g, '').trim();
    if (p === 'Qualy Text' || p === 'Vagabond Sans' || (!o && s.textTransform === 'uppercase')) continue;
    const ten = e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : '');
    if (!ra.has(ten)) ra.set(ten, {loai: 'phong_la', nut: ten, phong: p, chu: (e.innerText || '').trim().slice(0, 30)});
  }
  return [...ra.values()];
}"""

# v762 (ảnh anh Việt 09/12/2026): nút có viên nhìn thấy vẽ bằng ::before lùi vào trong vùng
# bấm 44 px (Đặt bàn, Khách sỉ, Thành viên). Khi rê chuột hay chọn bằng bàn phím, nếu chính
# vùng bấm hiện viền, vòng sáng hay bóng thì thành hai vòng lồng nhau. Tìm mọi nút như vậy.
JS_VIEN_LUI = r"""() => {
  const ra = [];
  let i = 0;
  for (const e of document.querySelectorAll('a[href], button, [role=button], summary')) {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (r.width < 4 || r.height < 4 || s.visibility === 'hidden' || s.display === 'none') continue;
    const b = getComputedStyle(e, '::before');
    if (b.content === 'none' || b.content === 'normal' || b.display === 'none' || b.position !== 'absolute') continue;
    if (b.borderTopStyle === 'none' || b.borderTopWidth === '0px') continue;
    if ([b.top, b.right, b.bottom, b.left].every(x => x === '0px')) continue;
    e.setAttribute('data-ra-vien', ++i);
    ra.push(i);
  }
  return ra;
}"""

JS_VONG = r"""(i) => {
  const e = document.querySelector('[data-ra-vien="' + i + '"]');
  const s = getComputedStyle(e);
  const trong = c => c === 'rgba(0, 0, 0, 0)' || c === 'transparent';
  const ten = (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  return {ten, vien: s.borderTopStyle !== 'none' && s.borderTopWidth !== '0px' && !trong(s.borderTopColor) ? s.borderTopWidth + ' ' + s.borderTopColor : '',
    vong: s.outlineStyle !== 'none' && s.outlineWidth !== '0px' ? s.outlineStyle + ' ' + s.outlineWidth : '',
    bong: s.boxShadow !== 'none' ? s.boxShadow : ''};
}"""


def kiem_vong_lech(page):
	"""v762: nút có viên ::before lùi vào trong không được hiện vòng của chính vùng bấm khi
	rê chuột hay khi chọn bằng bàn phím (vòng thứ hai lệch khỏi viên)."""
	loi = []
	for i in page.evaluate(JS_VIEN_LUI):
		yen = page.evaluate(JS_VONG, i)
		nut = page.locator('[data-ra-vien="%d"]' % i)
		for tt in ('re_chuot', 'ban_phim'):
			if tt == 're_chuot':
				nut.hover(force=True, timeout=2000)
			else:
				page.keyboard.press('Shift')
				nut.evaluate('e => e.focus()')
			page.wait_for_timeout(50)
			co = page.evaluate(JS_VONG, i)
			for k in ('vien', 'vong', 'bong'):
				if co[k] and co[k] != yen[k]:
					loi.append({'loai': 'vong_lech', 'nut': yen['ten'], 'trang_thai': tt, k: co[k]})
			page.mouse.move(0, 0)
			page.evaluate('() => document.activeElement && document.activeElement.blur()')
	return loi


def dung_www(tep, hien):
	from jinja2 import ChainableUndefined, Environment
	moi = Environment(undefined=ChainableUndefined, autoescape=False)
	s = (GOC / tep).read_text()
	mau = {'csrf_token': 'thu', 'tieu_de': 'Chính sách bảo mật', 'than': '<h1>Chính sách bảo mật thông tin</h1>' + '<p>Nội dung mẫu.</p>' * 6,
		'doi_ngon_ngu': '<a href="#">English</a>', 'chan_trang': '', 'du_lieu': '{}',
		'nhan': {'dat_ban_nhan': 'ĐẶT BÀN', 'dat_ban_tieu_de': 'Đặt bàn tại Vagabond', 'dat_ban_mo_ta': 'Chọn chi nhánh, ngày và giờ.',
			'dat_ban_dong': 'Tạm ngưng nhận đặt bàn.', 'dat_ban_nut': 'Gửi yêu cầu đặt bàn', 'dat_ban_ho_tro': 'Cần hỗ trợ?'}}
	if tep.endswith('bang-gia-si.html'):
		nhan = json.loads((GOC / 'vagabond/public/web_order/chu-mac-dinh.json').read_text())
		def chu(khoa, **bien):
			c = (nhan.get(khoa) or {}).get('mac_dinh') or khoa
			for k, v in bien.items():
				c = c.replace('{%s}' % k, str(v))
			return c
		moi.globals['frappe'] = {'utils': {'formatdate': lambda ngay, khuon=None: ngay}}
		mau.update(chu=chu, bang=BANG_GIA_SI, phi_nguong=3000000, ten_quan='Café Thử Nghiệm', nut_zalo='Zalo', gia=lambda x: '{:,}'.format(x).replace(',', '.'))
	html = moi.from_string(s).render(**mau)
	for sel in hien:
		html = html.replace('id="%s" ' % sel[1:], 'id="%s" data-ra-hien ' % sel[1:])
	return html


def mo_canh(page, url, canh, nhan=None):
	page.unroute_all()
	page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
	if canh.startswith('www:'):
		duong, _, buoc = canh[4:].partition('#')
		tep, hien = TRANG_WWW[duong]
		html = dung_www(tep, hien)
		page.route(url + duong, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
		page.route('**/api/method/vagabond.dat_ban.cau_hinh*', lambda r: r.fulfill(status=200, content_type='application/json',
			body=json.dumps({'message': CAU_HINH_DAT_BAN}, ensure_ascii=False)))
		if buoc == 'club':
			page.route('**/api/method/vagabond.thanh_vien.*', lambda r: r.fulfill(status=200, content_type='application/json',
				body=json.dumps({'message': THANH_VIEN_MAU.get(r.request.url.split('?')[0].rsplit('.', 1)[-1], {'ok': 1})}, ensure_ascii=False)))
		if nhan:
			page.route('**/api/method/vagabond.noi_dung_web.cong_khai*', lambda r: r.fulfill(status=200, content_type='application/json',
				body=json.dumps({'message': {'nhan': nhan, 'lien_he': {}}}, ensure_ascii=False)))
		page.goto(url + duong, wait_until='networkidle')
		page.wait_for_timeout(300)
		if buoc == 'club':
			page.wait_for_selector('body.tv-club')
		elif buoc == 'loi':
			# Khách điền tên, số rồi bấm Gửi ở cuối trang mà quên chọn giờ: dòng báo phải lọt vào khung nhìn.
			page.locator('#ten').fill('Khách fixture')
			page.locator('#sdt').fill('0900000000')
			page.locator('#gui').scroll_into_view_if_needed()
			page.locator('#gui').click()
			page.wait_for_timeout(900)
		else:
			page.evaluate("() => document.querySelectorAll('[data-ra-hien]').forEach(e => e.hidden = false)")
		return
	ban, con = canh.split(':', 1)
	if ban == 'si':
		return mo_canh_si(page, url, con)
	duong = '/web_moi/banh' if ban == 'vue' else '/banh'
	if con == 'gui-loi':
		page.route('**/api/method/vagabond.don_hang.tao_don*', lambda r: r.fulfill(status=200, content_type='application/json',
			body=json.dumps({'message': {'ok': 0, 'ly_do': 'pancake_tu_choi'}})))
	if con.startswith('gio') or con == 'gui-loi':
		page.add_init_script('sessionStorage.setItem("vgb-gio-v1", ' + json.dumps(ban_nhap('pick' if con in ('gio-tu-lay', 'gui-loi') else 'ship')) + ');')
		duong += '#/gio-hang'
	page.goto(url + duong, wait_until='networkidle')
	page.wait_for_timeout(350)
	if con == 'chi-tiet':
		page.evaluate("location.hash='#/banh/candle'")
		page.wait_for_timeout(300)
	elif con == 'in-store':
		page.evaluate("location.hash='#/in-store'")
		page.wait_for_timeout(400)
	elif con == 'gui-loi':
		# Đúng chuỗi khách gặp ngày 16/10: chọn ngày, giờ, đồng ý, bấm gửi; máy chủ trả "chưa gửi được".
		# Chọn theo vị trí, không theo chữ ngày: CI chạy ngày nào cũng có ngày thứ ba và một khung giờ còn mở.
		page.locator('#c-days button').nth(2).click()
		page.locator('#c-slots button:not([disabled])').first.click()
		page.locator('#c-dongy').scroll_into_view_if_needed()
		page.locator('#c-dongy').click()
		page.locator('#btnSend').click()
		page.wait_for_function("document.querySelector('#sendHint').innerText.length > 10")
	elif con == 'huong-size':
		page.evaluate("location.hash='#/banh/candle'")
		page.wait_for_timeout(300)
		if page.locator('#s-huongsize').count():
			page.locator('#s-huongsize').click()
			page.wait_for_timeout(200)


# Trang Bánh sỉ (/banh-si), dữ liệu GIẢ: màn ngoài, đăng nhập, nhập mã và các màn sau đăng nhập.
def si_mau(**them):
	gia = lambda ma, ten, muc: {'ma': ma, 'ten': ten, 'nhom': 'Bánh mặn', 'gia': muc[0][1], 'muc': muc, 'anh': '', 'dvt': 'Cái'}
	don = lambda ma, **d: dict({'ma': ma, 'ngay': '2027-01-05', 'so_cai': 80, 'tong': 2560000, 'con_lai': 2560000, 'trang_thai': 'cho_giao',
		'nhan': 'Chờ giao', 'lich_khach': 'chờ Sales chốt ngày', 'tra_truoc': 1}, **d)
	return dict({'ok': 1, 'ten': 'Café Thử Nghiệm', 'cuoi_ky': 0, 'ky_no': 15, 'phi_nguong': 3000000, 'hom_nay': '2026-12-29', 'ngay_som': '2026-12-31', 'so_ngay': 2,
		'mon': [gia('A1', 'Croissant bơ Échiré', [[1, 32000], [50, 30000], [200, 28000]]), gia('A2', 'Kouign amann caramel muối biển Guérande', [[1, 42000]])],
		'sap_giao': [don('SI-001', trang_thai='cho_tt', nhan='Chờ chuyển khoản'), don('SI-002', lich='cho_khach', ngay_muon='2027-01-05', ngay_xn='2027-01-06')],
		'lich_su': [don('SI-000', trang_thai='da_giao', nhan='Đã giao')], 'don_truoc': {'ma': 'SI-000', 'ngay': '2026-12-20', 'dong': [{'ma': 'A1', 'sl': 50}], 'bo': 0},
		'giao': {'nguoi_nhan': 'Người Thử', 'sdt_nhan': '0900000000', 'dia_chi': '12 Đường Thử, Phường Sài Gòn', 'duong': '12 Đường Thử', 'phuong_ma': '84_VN12901'}, 'no': None}, **them)


SI_NO = {'cuoi_ky': 1, 'sap_giao': [], 'no': {'tong': 5120000, 'han_gan': '2027-01-10', 'so_qua_han': 1,
	'dong': [{'hoa_don': 'HD-0001', 'han': '2026-12-20', 'tien': 2560000}, {'hoa_don': 'HD-0002', 'han': '2027-01-10', 'tien': 2560000}]}}
SI_KQ = {'ma': 'SI-003', 'ngay_muon': '2027-01-05', 'tra_truoc': 1, 'dong': [{'ten': 'Croissant bơ Échiré', 'sl': 60, 'tien': 1800000}], 'chua_vat': 1708333,
	'vat': 136667, 'tong': 1845000, 'phi_tt': 'co_phi', 'phi_giao': 45000, 'qr': {'anh': '', 'so_tien': 1845000, 'noi_dung': 'SI003', 'ngan_hang': 'Ngân hàng thử', 'stk': '0000000000', 'ten_tk': 'CONG TY THU'}}
BANG_GIA_SI = {'ap_tu': '01/01/2027', 'ba_muc': 1, 'cot': [[1, 49], [50, 199], [200, 0]], 'mon': [
	{'ten': 'Croissant bơ Échiré', 'nhom': 'Bánh mặn', 'anh': '', 'gia': [32000, 30000, 28000]},
	{'ten': 'Kouign amann caramel muối biển Guérande', 'nhom': 'Bánh khô', 'anh': '', 'gia': [42000, 40000, None]}]}


def mo_canh_si(page, url, con):
	toi = {'ok': 0} if con in ('ngoai', 'dang-nhap', 'ma', 'da-gui') else si_mau(**(SI_NO if con == 'no' else {'mon': [], 'sap_giao': [], 'lich_su': [], 'don_truoc': None} if con == 'rong' else {}))
	tra = {'toi': toi, 'san_sang': {'otp': 1, 'kenh_ma': {'zalo': 1, 'whatsapp': 1}}, 'gui_ma': {'ok': 1, 'song_giay': 300}, 'dang_ky': {'ok': 1, 'ma': 'X'}}
	page.route('**/api/method/vagabond.banh_si.*', lambda r: r.fulfill(status=200, content_type='application/json',
		body=json.dumps({'message': tra.get(r.request.url.split('?')[0].rsplit('.', 1)[-1], {'ok': 0})}, ensure_ascii=False)))
	page.route('**/api/method/vagabond.si_phi_giao.bao_phi', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'message': {'ok': 1, 'phi': 45000}})))
	page.goto(url + '/web_moi/banh-si', wait_until='networkidle')
	if con in ('dang-nhap', 'ma'):
		page.locator('[data-si-the=dn]').click()
	if con == 'ma':
		page.locator('[name=si_dn_sdt]').fill('0900000000')
		page.locator('[data-si-gui-ma=whatsapp]').click()
		page.wait_for_selector('[name=si_dn_ma]')
	if con == 'da-gui':
		page.locator('[name=si_dk_ten_quan]').fill('Café Thử')
		page.locator('[name=si_dk_sdt]').fill('0900000000')
		page.locator('[data-si-loai=cafe]').click()
		page.locator('[data-si-luong]').first.click()
		page.locator('[data-si-gui-dk]').click()
		page.wait_for_selector('#siDangKyXong')
	if con in ('tai-khoan', 'no'):
		page.locator('[data-si-tab=tai_khoan]').click()
		page.wait_for_selector('#siTaiKhoan')
	if con in ('dat', 'rong'):
		page.wait_for_selector('#siDat')
	if con in ('xong', 'xong-cu'):
		page.wait_for_selector('#siDat')
		page.evaluate("async kq => { const m = await import('/assets/vagabond/web_vue/si/kho-si.js'); m.SI.kq = kq; m.SI.trangThai = 'cho_tt'; m.SI.man = 'xong'; }", dict(SI_KQ, cu=1) if con == 'xong-cu' else SI_KQ)
		page.wait_for_selector('#siXong')
	page.wait_for_timeout(250)


CANH = ['si:ngoai', 'si:dang-nhap', 'si:ma', 'si:da-gui', 'si:dat', 'si:rong', 'si:tai-khoan', 'si:no', 'si:xong', 'si:xong-cu', 'www:/bang-gia-si',
	'cu:trang-chu', 'cu:chi-tiet', 'cu:huong-size', 'cu:in-store', 'cu:gio-giao', 'cu:gio-tu-lay', 'cu:gui-loi',
	'vue:trang-chu', 'vue:chi-tiet', 'vue:huong-size', 'vue:gio-giao', 'vue:gui-loi',
	'www:/dat-ban', 'www:/dat-ban#loi', 'www:/thanh-vien', 'www:/thanh-vien#club', 'www:/ung-tuyen', 'www:/chinh-sach-bao-mat',
	'www:/banh/xong/thu']

CHU_SUA = 'Nhãn sửa'


def kiem_nhan(page, url, duong):
	"""v734: trang Jinja có [data-vgb-chu] thì nhãn soạn ở Biên tập web phải hiện trên trang."""
	import re
	khoa = sorted(set(re.findall(r'data-vgb-chu="([^"]+)"', (GOC / TRANG_WWW[duong][0]).read_text())))
	if not khoa:
		return []
	mo_canh(page, url, 'www:' + duong, nhan={k: CHU_SUA for k in khoa})
	page.wait_for_timeout(300)
	sai = page.evaluate("(chu) => [...document.querySelectorAll('[data-vgb-chu]')].filter(e => e.textContent !== chu).map(e => e.dataset.vgbChu)", CHU_SUA)
	return [{'loai': 'nhan_khong_ap', 'khoa': k} for k in sai]


def chay(cong, anh, nguong=44, chi=None):
	env = dict(os.environ, VGB_GOC=str(GOC))
	may = subprocess.Popen([sys.executable, str(GOC / 'cong_cu/xem_thu_web_vue.py'), str(cong)], env=env,
		stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
	ket = []
	try:
		cho_may_chu(cong)
		url = 'http://127.0.0.1:%d' % cong
		with sync_playwright() as p:
			trinh = p.chromium.launch()
			for rong in (390, 1440):
				ctx = trinh.new_context(viewport={'width': rong, 'height': 844 if rong == 390 else 1000}, timezone_id='Asia/Ho_Chi_Minh')
				for canh in [c for c in CANH if not chi or any(c.startswith(x) for x in chi)]:
					for co_loi in (False, True):
						page = ctx.new_page()
						try:
							mo_canh(page, url, canh)
							so_o = page.evaluate(JS_BAO_LOI, LOI_DAI) if co_loi else 0
							page.wait_for_timeout(100)
							kq = page.evaluate(JS_DO, nguong)
							# Bản cũ (cu:, trang/banh.html) chỉ để so, không còn phát cho khách.
							if not co_loi and not canh.startswith('cu:'):
								kq['loi'] += page.evaluate(JS_BAN_CU)
								if canh.startswith('si:') or canh == 'www:/bang-gia-si':
									kq['loi'] += page.evaluate(JS_PHONG)
								kq['loi'] += kiem_vong_lech(page)
							ten = '%s-%s-%d' % (canh.replace(':', '_').replace('/', '_'), 'baoloi' if co_loi else 'thuong', rong)
							if anh:
								page.screenshot(path=str(Path(anh) / (ten + '.png')), full_page=True)
							ket.append({'canh': canh, 'rong': rong, 'bao_loi': co_loi, 'o_bao': so_o, **kq})
						except Exception as e:
							ket.append({'canh': canh, 'rong': rong, 'bao_loi': co_loi, 'so_nut': 0, 'loi': [{'loai': 'khong_mo_duoc', 'chi_tiet': str(e)[:200]}]})
						finally:
							page.close()
				if rong == 390:
					for duong in [d for d in TRANG_WWW if not chi or any(('www:' + d).startswith(x) for x in chi)]:
						page = ctx.new_page()
						try:
							ket.append({'canh': 'nhan:' + duong, 'rong': rong, 'bao_loi': False, 'so_nut': 0, 'loi': kiem_nhan(page, url, duong)})
						except Exception as e:
							ket.append({'canh': 'nhan:' + duong, 'rong': rong, 'bao_loi': False, 'so_nut': 0, 'loi': [{'loai': 'khong_mo_duoc', 'chi_tiet': str(e)[:200]}]})
						finally:
							page.close()
				ctx.close()
			trinh.close()
	finally:
		may.terminate()
		may.wait(timeout=5)
	return ket


if __name__ == '__main__':
	ap = argparse.ArgumentParser()
	ap.add_argument('--cong', type=int, default=8796)
	ap.add_argument('--anh', default='')
	ap.add_argument('--json', default='')
	ap.add_argument('--canh', action='append', help='chỉ chạy cảnh bắt đầu như vậy, ví dụ --canh vue:')
	a = ap.parse_args()
	if a.anh:
		Path(a.anh).mkdir(parents=True, exist_ok=True)
	ket = chay(a.cong, a.anh, chi=a.canh)
	tong = 0
	for k in ket:
		for l in k['loi']:
			tong += 1
			print('%-26s %4d %-6s %s' % (k['canh'], k['rong'], 'baoloi' if k['bao_loi'] else '', json.dumps(l, ensure_ascii=False)))
	print('Tổng: %d con, %d nút đã đo, %d vi phạm.' % (len(ket), sum(k['so_nut'] for k in ket), tong))
	if a.json:
		Path(a.json).write_text(json.dumps(ket, ensure_ascii=False, indent=1))
	sys.exit(1 if tong else 0)
