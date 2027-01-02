#!/usr/bin/env python3
"""Xem thử web bản Vue bằng dữ liệu giả, không cần Frappe, không chạm site thật.

    python3 cong_cu/xem_thu_web_vue.py [cổng]

Mở http://127.0.0.1:8790/web_moi/banh (bản Vue) và http://127.0.0.1:8790/banh
(bản cũ) để so ảnh cùng một bộ dữ liệu. Chỉ nghe localhost.

- Tồn bánh, hàng mùa, quầy, cấu hình, phí giao, ưu đãi là FIXTURE cố định.
- POST chỉ có hai đường giả lập: xem_uu_dai (mã GIAM10 giảm 10%) và tao_don
  (trả đường dẫn biên nhận giả). Không gửi gì ra ngoài.
- Ảnh Pancake (content.pancake.vn) không tải từ máy này: trang tự thay ảnh nền.
- VGB_BAN_CU=<tệp html> để so với một bản cũ khác vagabond/trang/banh.html.
- VGB_TAI_SAN_CU=<thư mục web_order> để phục vụ tài sản của bản cũ đó.
"""
import ast
import json
import mimetypes
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

GOC = Path(os.environ.get('VGB_GOC') or Path(__file__).resolve().parents[1]).resolve()


def the_ga_thu():
	# Cây gốc cũ (bước chụp ảnh của main làm mốc) chưa có do_luong_ga: không có thẻ GA.
	if str(GOC) not in sys.path:
		sys.path.insert(0, str(GOC))
	try:
		from vagabond.do_luong_ga import the_ga
	except Exception:
		return ''
	return the_ga('G-THU12345')
CONG = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
BAN_CU = Path(os.environ.get('VGB_BAN_CU') or GOC / 'vagabond/trang/banh.html')
TAI_SAN_CU = Path(os.environ.get('VGB_TAI_SAN_CU') or GOC / 'vagabond/public/web_order')


def _hang(ten):
	cay = ast.parse((GOC / 'vagabond/noi_dung_web.py').read_text())
	for n in cay.body:
		if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == ten for t in n.targets):
			try:
				return ast.literal_eval(n.value)
			except Exception:
				return None
	return None


def _tuyen_dung():
	"""v625: thẻ tuyển dụng và form ứng tuyển dựng bằng ĐÚNG phép thuần của app
	(tuyen_dung.the_web, tuyen_dung_form), vị trí mẫu ở cong_cu/tuyen_dung_mau.json."""
	import types
	if 'frappe' not in sys.modules:
		try:
			import frappe  # noqa: F401
		except ImportError:
			f = types.ModuleType('frappe')
			f.whitelist = lambda *a, **k: (lambda g: g)
			f._ = lambda s: s
			sys.modules['frappe'] = f
	if str(GOC) not in sys.path:
		sys.path.insert(0, str(GOC))
	from vagabond import tuyen_dung, tuyen_dung_form
	ds = json.loads((GOC / 'cong_cu/tuyen_dung_mau.json').read_text())
	# v704: vị trí mẫu dựng ngày 31/10, hạn 30/11. Trang khách ẩn vị trí quá hạn theo ngày Việt Nam thật, nên từ
	# 01/12 trang thử trắng và ca kiem_tuyen_dung_dom.cjs đỏ dù trang không đổi. Dời mọi mốc ngày theo khoảng cách
	# từ 31/10 tới hôm nay, giữ đúng khoảng còn lại như lúc dựng mẫu.
	import datetime as _d
	hn = _hom_nay_vn()
	lech = hn - _d.date(2026, 10, 31)
	for v in ds:
		for k in ('ket_thuc', 'bat_dau'):
			if v.get(k):
				v[k] = (_d.date.fromisoformat(v[k]) + lech).isoformat()
	the = [x for x in (tuyen_dung.the_web(v, hn.isoformat()) for v in ds) if x]
	form = tuyen_dung_form.form_hien({})
	return tuyen_dung, tuyen_dung_form, the, form


def _dot_mau():
	"""v667: đợt Đặc biệt tuần này mẫu, theo biến VGB_DBT: mot (1 món), hai (2 món),
	chot (đã chốt đơn), chua_mo (chưa mở đơn), het (món có giới hạn đã đủ suất),
	stollen (v671: món chỉ làm cho đợt, máy chủ trả trong dac_biet).
	Không đặt biến thì không có đợt (tab ẩn), giữ nguyên các ảnh mốc cũ."""
	import datetime as _dt
	kieu = os.environ.get('VGB_DBT') or ''
	if not kieu:
		return None
	hn = _hom_nay_vn()
	n = lambda d: (hn + _dt.timedelta(days=d)).isoformat()
	thu = lambda d: ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'][(hn + _dt.timedelta(days=d)).weekday()] + ' ' + (hn + _dt.timedelta(days=d)).strftime('%d/%m')
	mo, chot = (1, 4) if kieu == 'chua_mo' else ((-4, -1) if kieu == 'chot' else (-1, 3))
	mon = [{'khoa': 'candle', 'mo_ta': 'Vani Tahiti, caramel muối, lớp giòn hạnh nhân.', 'anh': '', 'nhan_goc': '', 'toi_da': '3' if kieu == 'het' else ''}]
	if kieu == 'stollen':
		# v671 (Minh Vũ 18/11): món chỉ làm cho đợt, không có trên tủ, chưa có Đủ decor.
		mon = [{'khoa': 'bánh stollen cookie, hũ 200 gr', 'mo_ta': 'Bơ, quế, hạnh nhân, trái cây ngâm rượu.', 'anh': '', 'nhan_goc': '', 'toi_da': '30'}]
	elif kieu != 'mot':
		mon.append({'khoa': 'phi tử tiếu', 'mo_ta': 'Vải thiều, hoa hồng, kem phô mai.', 'anh': '', 'nhan_goc': 'Số lượng có hạn', 'toi_da': ''})
	return {'id': 'dbt-mau', 'loai': 'dac_biet_tuan', 'vi_tri': 'dac_biet_tuan', 'hien': True, 'nhan': 'CHỈ CUỐI TUẦN',
		'tieu_de': 'CUỐI TUẦN\n' + (hn + _dt.timedelta(days=chot + 1)).strftime('%d') + ' · ' + (hn + _dt.timedelta(days=chot + 2)).strftime('%d/%m'),
		'noi_dung': 'Món đặc biệt của tuần này. Đặt trước với số lượng giới hạn.', 'bat_dau': n(-7), 'ket_thuc': n(10),
		'mo_don': n(mo) + 'T08:00', 'chot_don': n(chot) + 'T20:00', 'dem_nguoc': '1', 'dem_chu_1': 'còn lại để đặt',
		'dem_chu_2': 'Chốt hết ' + thu(chot), 'ngay_giao': [n(chot + 1), n(chot + 2)],
		'moc': [{'nhan': 'MỞ ĐƠN', 'chu_ngay': thu(mo), 'luc': n(mo) + 'T08:00'}, {'nhan': 'CHỐT ĐƠN', 'chu_ngay': thu(chot), 'luc': n(chot) + 'T20:00'},
			{'nhan': 'BẾP LÀM', 'chu_ngay': thu(chot + 1)[:2] + ' · ' + thu(chot + 2)[:2], 'luc': n(chot) + 'T20:01'},
			{'nhan': 'GIAO NHẬN', 'chu_ngay': thu(chot + 1)[:2] + ' · ' + thu(chot + 2)[:2], 'luc': n(chot + 1) + 'T08:00'}],
		'mon_dt': mon}


def noi_dung():
	nd = _hang('MAC_DINH') or {'khoi': []}
	nhan = dict(_hang('NHAN') or {})
	so_tay = json.loads((GOC / 'vagabond/public/web_order/chu-mac-dinh.json').read_text())
	for k, v in so_tay.items():
		nhan.setdefault(k, v.get('mac_dinh', '') if isinstance(v, dict) else v)
	nhan = {k: (v.get('mac_dinh', '') if isinstance(v, dict) else v) for k, v in nhan.items()}
	_, _, the, form = _tuyen_dung()
	khoi = [k for k in nd.get('khoi', []) if k.get('loai') != 'tuyen_dung'] + the
	# v630: tác phẩm thiết kế riêng mẫu (đúng khối máy chủ gieo).
	tkr = _hang('TKR_MAU')
	if tkr:
		khoi.append(tkr)
	dot = _dot_mau()
	thong_tin = nd.get('thong_tin', {})
	if dot:
		khoi.append(dot)
		# Ảnh chụp v667: có một cửa hàng để chân trang đủ cột như site thật.
		thong_tin = {'cua_hang': [{'id': 'cua-hang-sai-gon', 'ten': 'Cửa hàng Sài Gòn', 'dia_chi': '9 Trần Cao Vân, P. Sài Gòn',
			'gio_mo_cua': '7:00 - 22:00', 'hien': True, 'chi_duong': 'https://maps.app.goo.gl/vagabond'}]}
	return {'dac_biet_da_dat': {'candle': 3} if os.environ.get('VGB_DBT') == 'het' else {}, 'khoi': khoi, 'tuyen_dung_chung': {'phuc_loi': form['phuc_loi'], 'gioi_thieu': form['gioi_thieu']}, 'nhan': nhan, 'lien_he': {'dien_thoai': '0931 224 334', 'dien_thoai_so': '0931224334',
		'messenger': 'https://m.me/thevagabond.saigon'}, 'thong_tin': thong_tin, 'san_pham': {},
		'diem_nhan': [{'id': 'bep-tan-son-hoa', 'n': 'Bếp Tân Sơn Hoà', 'a': '307/1 Nguyễn Văn Trỗi, P. Tân Sơn Hoà'},
			{'id': 'cua-hang-sai-gon', 'n': 'Cửa hàng Sài Gòn', 'a': '9 Trần Cao Vân, P. Sài Gòn'}]}


TON = {'banh': {'BAWC00139': 4, 'BAWC00140': 2, 'BAWC00122': 12}, 'nhom': [],
	'dat_truoc': {'nhom': [{'ten': 'CANDLE', 'sizes': [{'cm': 12, 'ma': 'BAWC00139', 'gia': 650000, 'con': 6}, {'cm': 16, 'ma': 'BAWC00140', 'gia': 880000, 'con': 3}]},
		{'ten': 'Kankin', 'sizes': [{'cm': 16, 'ma': 'BAWC00123', 'gia': 910000, 'con': 5}]},
		{'ten': 'Phi Tử Tiếu', 'sizes': [{'cm': 12, 'ma': 'BAWC00135', 'gia': 660000, 'con': 8}, {'cm': 16, 'ma': 'BAWC00136', 'gia': 880000, 'con': 8}]}]}}
# v728: bánh có bộ nội dung web GIẢ (thẻ Bánh) để chụp ảnh và so trang một bánh in sẵn. Bật bằng ?ct=mau.
# CANDLE có sẵn hôm nay (bảng chi tiết mở trên màn Có sẵn hôm nay); Phi Tử Tiếu chỉ nhận đặt trước.
_CT = {'tu_web': 1, 'di_ung': 'Sữa, trứng, gluten, hạt hạnh nhân.', 'bao_quan': 'Giữ lạnh 2 đến 6 độ C, dùng trong ngày.', 'kem_theo': None,
	'anhs': ['/assets/vagabond/web_order/og-banh.jpg', '/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg']}
TON_CT = dict(TON, nhom=[dict(_CT, ten='CANDLE', mo_ta='Bánh mẫu sô cô la và hạt dẻ cười để chụp ảnh xem thử trang một bánh.', tang=['Mousse sô cô la: lớp kem nhẹ', 'Cốt bánh ca cao'],
		sizes=[{'cm': 12, 'ma': 'BAWC00139', 'gia': 650000, 'con': 4}, {'cm': 16, 'ma': 'BAWC00140', 'gia': 880000, 'con': 2}])],
	dat_truoc={'nhom': [dict(_CT, ten='CANDLE', mo_ta='Bánh mẫu sô cô la và hạt dẻ cười để chụp ảnh xem thử trang một bánh.', tang=['Mousse sô cô la: lớp kem nhẹ', 'Cốt bánh ca cao'],
			sizes=[{'cm': 12, 'ma': 'BAWC00139', 'gia': 650000, 'con': 6}, {'cm': 16, 'ma': 'BAWC00140', 'gia': 880000, 'con': 3}]),
		{'ten': 'Kankin', 'sizes': [{'cm': 16, 'ma': 'BAWC00123', 'gia': 910000, 'con': 5}]},
		dict(_CT, ten='Phi Tử Tiếu', mo_ta='Bánh mẫu vải và hoa hồng để chụp ảnh xem thử trang một bánh chỉ nhận đặt trước.', tang=['Mousse vải', 'Thạch hoa hồng - lớp thạch mỏng'], di_ung='',
			sizes=[{'cm': 12, 'ma': 'BAWC00135', 'gia': 660000, 'con': 8, 'con_mai': 0, 'con_xa': 8}, {'cm': 16, 'ma': 'BAWC00136', 'gia': 880000, 'con': 8, 'con_mai': 2, 'con_xa': 0}])]})
MUA = {'co': 1, 'ten_mua': 'Trung thu 2026', 'den_ngay': '2026-10-20', 'mon': [
	{'ma': 'TTHOP01', 'ten': 'Hộp Trăng Rằm', 'gia': 890000, 'con': 24, 'het': 0, 'anh': '/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg',
		'ruot': '1 x Dừa Bưởi Xí Muội, 80gram, 1 x Đậu Xanh Trà Xanh, 80gram'},
	{'ma': 'TTHOP02', 'ten': 'Hộp Sương Thu', 'gia': 650000, 'con': 0, 'het': 1, 'anh': ''}]}


def _hom_nay_vn():
	"""v704: "hôm nay" theo giờ Việt Nam, như trang khách (ngayVN) và trình duyệt kiểm (timezoneId Asia/Ho_Chi_Minh).
	date.today() theo giờ máy chạy (CI là UTC): từ 17:00 tới 24:00 UTC hai bên lệch một ngày, ca lịch mùa đếm thiếu
	một ô (40 thay vì 41) dù trang không đổi gì."""
	import datetime as _d
	from zoneinfo import ZoneInfo
	return _d.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()


def noi_dung_uu_dai():
	"""v715: nội dung thử kèm ba ưu đãi GIẢ (hai thẻ kiểu ERP, một thẻ Marketing soạn) để
	chụp ảnh và so màn Ưu đãi in sẵn. Ngày tính từ hôm nay để ca kiểm không hết hạn."""
	import datetime
	from zoneinfo import ZoneInfo
	hn = datetime.datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).date()
	d = lambda n: (hn + datetime.timedelta(days=n)).isoformat()
	nd = noi_dung()
	# v728: liên hệ và cửa hàng GIẢ để chân trang in sẵn có link mạng xã hội, giờ mở cửa, chỉ đường.
	nd['lien_he'] = dict(nd.get('lien_he') or {}, email='chao@vagabond-thu.example', instagram='https://instagram.com/vagabond.thu', facebook='https://facebook.com/vagabond.thu',
		zalo='https://zalo.me/vagabondthu', tiktok='https://www.tiktok.com/@vagabond.thu')
	nd['thong_tin'] = {'cua_hang': [{'id': 'cua-hang-sai-gon', 'ten': 'Cửa hàng Sài Gòn', 'dia_chi': '9 Trần Cao Vân, P. Sài Gòn',
		'gio_mo_cua': '7:00 - 22:00', 'hien': True, 'chi_duong': 'https://maps.app.goo.gl/vagabond'}]}
	nd['khoi'] = [k for k in nd['khoi'] if k.get('loai') != 'uu_dai'] + [
		{'id': 'erp-THU10', 'loai': 'uu_dai', 'vi_tri': 'uu_dai', 'hien': True, 'nguon': 'erp', 'tieu_de': 'Giảm 10% sinh nhật (thử)', 'noi_dung': 'Mừng sinh nhật cùng tiệm.',
			'anh': '/assets/vagabond/web_order/og-banh.jpg', 'mo_ta_anh': 'Giảm 10% sinh nhật', 'nhom': 'Mã giảm giá', 'ma_uu_dai': 'THU10', 'don_toi_thieu': 500000,
			'bat_dau': d(-7), 'ket_thuc': d(3), 'dieu_kien': 'Giảm 10%\nĐặt bánh trên web: nhập mã ở bước thanh toán.', 'dung_web': 1},
		{'id': 'erp-QUA-THU', 'loai': 'uu_dai', 'vi_tri': 'uu_dai', 'hien': True, 'nguon': 'erp', 'tieu_de': 'Quà sinh nhật thành viên (thử)', 'noi_dung': 'Tặng 1 bánh trong tháng sinh nhật.',
			'anh': '', 'nhom': 'Thành viên', 'ma_uu_dai': '', 'bat_dau': d(-7), 'ket_thuc': '', 'dieu_kien': 'Giảm 100%, tối đa 185.000đ\nMã dùng một lần.', 'dung_web': 0},
		{'id': 'ud-tay-thu', 'loai': 'uu_dai', 'vi_tri': 'uu_dai', 'hien': True, 'tieu_de': 'Trà chiều cuối tuần (thử)', 'noi_dung': 'Combo trà và bánh.', 'anh': '', 'nhan': 'Tại quầy',
			'ma_uu_dai': 'TRA2', 'bat_dau': d(2), 'ket_thuc': d(20), 'dieu_kien': 'Áp dụng thứ 7, Chủ nhật.'},
		{'id': 'ud-het-thu', 'loai': 'uu_dai', 'vi_tri': 'uu_dai', 'hien': True, 'tieu_de': 'Ưu đãi đã hết (thử)', 'ket_thuc': d(-1)}]
	return nd


# v769 (#704): ?si_anh=1 thì hai ô ảnh trang Bánh sỉ có ảnh (tệp /files/ giả của máy thử, lấy tạm ảnh có sẵn
# của web), để chụp và so phần mở đầu có ảnh. Không có ?si_anh=1 thì hai ô trống như site chưa tải ảnh.
ANH_SI_THU = {'/files/si-croissant-mau.jpg': 'og-banh.jpg', '/files/si-mat-cat-mau.jpg': 'tay-lam-banh-minh-hoa.jpg'}


def _nd_si(q, ham):
	if 'si_anh=1' not in (q or ''):
		return ham
	def co_anh():
		nd = ham()
		nd['nhan'] = dict(nd.get('nhan') or {}, anh_si_croissant='/files/si-croissant-mau.jpg', anh_si_mat_cat='/files/si-mat-cat-mau.jpg')
		return nd
	return co_anh


def in_san_thu(q, duong=''):
	"""v715: HTML in sẵn của một màn trên dữ liệu giả của trang thử (đúng hàm máy chủ)."""
	import datetime
	from urllib.parse import parse_qs
	if str(GOC) not in sys.path:
		sys.path.insert(0, str(GOC))
	from vagabond import in_san_web
	th = parse_qs(q or '')
	man = duong or (th.get('man') or ['/in-season'])[0]
	from zoneinfo import ZoneInfo
	bay = datetime.datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).replace(tzinfo=None)
	if th.get('gio'):
		bay = bay.replace(hour=int(th['gio'][0]), minute=0)
	noel = os.environ.get('VGB_MUA') == 'noel' or 'vgb_mua=noel' in (q or '')
	nguon = {'ch': lambda: tra_loi_get('cau_hinh_web', q), 'ton': lambda: tra_loi_get('co_the_ban_hom_nay', q), 'mua': lambda: (mua_noel() if noel else MUA), 'nd': _nd_si(q, noi_dung_uu_dai if 'ud=mau' in (q or '') else noi_dung)}
	return in_san_web.html_trang(man, nguon, bay, lambda khoa: '/mon/' + khoa)


def mua_noel():
	"""v693: mùa Giáng sinh GIẢ (mã, giá, tồn, nội dung đều bịa cùng dạng) để chụp ảnh và
	chạy ca DOM tab In season. Bật bằng VGB_MUA=noel hoặc gọi hang_theo_mua?vgb_mua=noel.
	Ngày kết thúc mùa tính từ hôm nay để ca kiểm không hết hạn. Nhóm dựng bằng ĐÚNG
	phép gộp của máy chủ (mua_vu_web.gom_nhom)."""
	import datetime
	if str(GOC) not in sys.path:
		sys.path.insert(0, str(GOC))
	from vagabond import mua_vu_web
	anh = '/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg'
	def m(ma, ten, gia, con, nhom='', nhan='', loai=''):
		return {'ma': ma, 'ten': ten, 'gia': gia, 'con': con, 'het': 0 if con > 0 else 1, 'anh': anh, 'la_hop': 0, 'ruot': '',
			'nhom': nhom, 'nhan_size': nhan, 'loai': loai}
	mon = [
		m('NOELBU01', 'Bûche Rừng Thông', 1600000, 12, loai='buche'),
		m('NOELPA01', 'Classic Panettone 680gr', 780000, 40, 'Classic Panettone', 'Bánh lớn 680gr', 'panettone'),
		m('NOELPA02', 'Classic Panettone Mini 250gr', 320000, 3, 'Classic Panettone', 'Bánh Mini 250gr', 'panettone'),
		m('NOELPA03', 'Saigonettone 680gr', 780000, 25, 'Saigonettone', 'Bánh lớn 680gr', 'panettone'),
		m('NOELPA04', 'Saigonettone Mini 250gr', 320000, 0, 'Saigonettone', 'Bánh Mini 250gr', 'panettone'),
		m('NOELKH01', 'Hộp quà Giáng sinh', 450000, 8)]
	nhom = mua_vu_web.gom_nhom(mon)
	for g in nhom:
		if g['ten'] == 'Classic Panettone':
			g.update(mo_ta='Panettone ủ men tự nhiên nhiều ngày, thớ bánh xé sợi, ẩm và thơm bơ. Vỏ cam ngâm vani cùng nho khô rải đều trong ruột bánh.',
				tang=['Men tự nhiên', 'Bơ lạt', 'Vỏ cam ngâm vani', 'Nho khô'], di_ung='Gluten (bột mì), sữa, trứng, hạnh nhân.',
				bao_quan='Để nơi khô mát, dùng trong 7 ngày kể từ ngày nhận.')
	return {'co': 1, 'ten_mua': 'Giáng sinh (thử)', 'den_ngay': str(_hom_nay_vn() + datetime.timedelta(days=40)),
		'mon': mon, 'nhom': nhom, 'luat': mua_vu_web.luat_mua({}),
		'sot': [{'ma': 'NOELSO01', 'ten': 'Sốt Trứng Muối', 'gia': 45000, 'anh': ''}, {'ma': 'NOELSO02', 'ten': 'Sốt Pastry Cream', 'gia': 45000, 'anh': ''},
			{'ma': 'NOELSO03', 'ten': 'Sốt Panettone', 'gia': 0, 'anh': ''}],
		'sot_moi_banh': mua_vu_web.SOT_MOI_BANH}


MP_HOP = {'ma': 'TETHOP01', 'tu': 5, 'ten': 'Hộp Tết Thử', 'km': 7}


def mua_tet():
	"""v1043: mùa Tết GIẢ, hộp quà mượn lịch nhận của loại Panettone. Gọi hang_theo_mua?vgb_mua=tet."""
	d = mua_noel()
	from vagabond import mua_vu_web
	mon = [{'ma': 'TETHOP01', 'ten': 'Hộp Tết Thử', 'gia': 820000, 'con': 40, 'het': 0, 'anh': d['mon'][0]['anh'], 'la_hop': 0, 'ruot': '',
		'nhom': 'Hộp Tết Thử', 'nhan_size': 'Hộp 9 bánh', 'loai': 'panettone'}]
	nhom = mua_vu_web.gom_nhom(mon)
	nhom[0]['kem_theo'] = []  # Marketing chọn không ghi đồ kèm, như site
	# v1135: nhiều ảnh, thẻ vị có hình, mô tả nhiều dòng, miễn phí giao theo số hộp.
	A = '/assets/vagabond/web_order/'
	nhom[0].update(anhs=[d['mon'][0]['anh'], A + 'og-banh.jpg', A + 'croquembouche.jpg'], mo_ta='Dòng một.\nDòng hai.\n\nĐoạn hai.',
		tang=['Vị thử một', 'Vị thử hai'], vi_hinh=[
			{'ten': 'Bánh Thử Một', 'luong': '2 bánh, 35 g mỗi bánh', 'mo_ta': 'Vỏ vàng, nhân thử', 'anh': A + 'vi-hop-tet/dua.webp'},
			{'ten': 'Bánh Thử Hai', 'luong': '1 bánh, 40 g', 'mo_ta': '', 'anh': A + 'vi-hop-tet/sakura.webp'}])
	return dict(d, ten_mua='Tết (thử)', mien_phi_hop=MP_HOP, mon=mon, nhom=nhom, sot=[], ten_loai=mua_vu_web.ten_loai_mua(mon))


QUAY = {'cap_nhat': '2026-10-11 09:41:00', 'quay': [
	{'ma': 'TCV', 'ten': 'Trần Cao Vân', 'dia_chi': '9 Trần Cao Vân', 'mon': [
		{'ma': 'TEST1', 'ten': 'Biscotti', 'nhom': 'Bánh nhẹ', 'con': 12, 'gia': 90000, 'anh': '/assets/vagabond/web_order/anh-bia.png'}]},
	{'ma': 'NVHTN', 'ten': 'Nhà Văn hoá Thanh Niên', 'dia_chi': '21 Phạm Ngọc Thạch', 'mon': []}]}
def _phuong_giao():
	"""Bảng phường của cây đang chụp. Cây chưa có phuong_giao (main trước v684, ảnh mốc
	của CI chụp main bằng công cụ của PR) thì trả rỗng, máy chủ fixture vẫn mở."""
	sys.path.insert(0, str(GOC))
	try:
		return __import__('vagabond.phuong_giao', fromlist=['x']).danh_sach()
	except ImportError:
		return []


CAU_HINH = {'mien_phi_tu': 0, 'pixel_id': '', 'lien_he': {'dien_thoai': '0931 224 334', 'dien_thoai_so': '0931224334'},
	'chinh_sach': [{'duong': '/chinh-sach', 'ten': 'Chính sách bảo mật', 'khoa': 'chinh_sach_bao_mat'}],
	'quan': [{'ma': 'Q1', 'ten': 'Quận 1 cũ', 'lat': 10.776, 'lng': 106.700}, {'ma': 'BT', 'ten': 'Bình Thạnh', 'lat': 10.81, 'lng': 106.71}],
	# v684: bảng phường mới THẬT (mô đun thuần), cho ô Phường giao.
	'phuong': _phuong_giao()}


# v668 ảnh chụp Gợi ý mua thêm (VGB_GY=1): món gợi ý, cặp quầy, mốc miễn phí giao như site.
A = '/assets/vagabond/web_order/'
GY = {'bat': 1, 'toi_da': 4, 'thanh_mien_phi': 1, 'mon': [
	{'ma': 'BACF00028', 'ten': 'Biscotti Cocoa, Hũ 200 gr', 'anh': A + 'og-banh.jpg', 'gia': 190000, 'ly_do_vn': 'Cacao đắng hợp sô cô la 70%', 'ghim': 1},
	{'ma': 'BANU00016', 'ten': 'Bánh Triple Chocolatine, Full size', 'anh': A + 'croquembouche.jpg', 'gia': 80000, 'ly_do_vn': 'Ba lớp sô cô la cho người mê', 'ghim': 0},
	{'ma': 'BANU00004', 'ten': 'Croissant Nhân Kem Tiramisu Cà Phê', 'anh': A + 'tay-lam-banh-minh-hoa.jpg', 'gia': 90000, 'ly_do_vn': 'Tiramisu cà phê hợp mocha', 'ghim': 0},
	{'ma': 'BACF00008', 'ten': 'Bánh Canelé', 'anh': A + 'anh-bia.png', 'gia': 65000, 'ly_do_vn': 'Giòn thơm, để được nhiều ngày', 'ghim': 0},
	{'ma': 'BANU00015', 'ten': 'Bánh Plain Croissant, Full size', 'anh': A + 'og-banh.jpg', 'gia': 60000, 'ly_do_vn': 'Croissant bơ cho bữa sáng', 'ghim': 0}]}
CAP_QUAY = {'bat': 1, 'toi_da': 4, 'nguong': 3, 'thanh_mien_phi': 1, 'mien_phi_tu': 500000, 'ghim': [], 'hom_nay': '2026-11-17',
	'ly_do_nhom': {'Đồ uống': ['Dùng chung nâng vị', ''], 'Bánh trên tủ': ['Bánh còn trên tủ hôm nay', '']},
	'cap': [{'mon_goc': '', 'nhom_goc': 'Bánh lạnh', 'mon_goi_y': 'NUCF00007', 'ly_do_vn': 'Caramel muối hợp kem béo', 'uu_tien': 10},
		{'mon_goc': '', 'nhom_goc': 'Bánh lạnh', 'mon_goi_y': 'NUTR00017', 'ly_do_vn': 'Trà lài thanh vị bánh kem', 'uu_tien': 20},
		{'mon_goc': '', 'nhom_goc': 'Bánh lạnh', 'mon_goi_y': 'NUMC00008', 'ly_do_vn': 'Matcha đắng nhẹ cân vị ngọt', 'uu_tien': 30}]}
QUAY_GY = {'cap_nhat': '2026-11-17 16:41:00', 'quay': [{'ma': 'TCV', 'ten': 'The Vagabond Quận 1', 'dia_chi': '9 Trần Cao Vân', 'mon': [
	{'ma': 'BL01', 'ten': 'Very Berry Mini', 'nhom': 'Bánh lạnh', 'con': 6, 'gia': 95000, 'anh': A + 'croquembouche.jpg', 'giao': 1, 'tai_ban': 1},
	{'ma': 'BL02', 'ten': 'Tart Chanh Dây', 'nhom': 'Bánh lạnh', 'con': 4, 'gia': 85000, 'anh': A + 'og-banh.jpg', 'giao': 1, 'tai_ban': 1}],
	'do_uong': [{'ma': 'NUCF00007', 'ten': 'Cà Phê Caramel Muối, Đá/Iced', 'nhom_goc': 'Cà phê', 'gia': 95000, 'anh': '/assets/vagabond/images/quay-tcv.jpg', 'giao': 1},
		{'ma': 'NUTR00017', 'ten': 'Tách trà Xanh Hoa Lài, Nóng/Hot', 'nhom_goc': 'Trà', 'gia': 75000, 'anh': '/assets/vagabond/images/quay-nvhtn.jpg', 'giao': 1},
		{'ma': 'NUMC00008', 'ten': 'Matcha Latte, Size M, Đá/Iced', 'nhom_goc': 'Matcha', 'gia': 95000, 'anh': '/assets/vagabond/images/quay-sales.jpg', 'giao': 1}],
	'topping': []}]}


def _mau_thu(co, phi):
	return [{'ma': 'MAU%d-%d' % (co, i), 'mau': ten, 'gia': 0 if i == 0 else phi}
		for i, ten in enumerate(['Xanh Dương', 'Đỏ', 'Hồng', 'Xanh Lá', 'Vàng', 'Đen', 'Tím'])]


MAU_BANH = {'BAWC00139': _mau_thu(12, 100000), 'BAWC00140': _mau_thu(16, 120000), 'BAWC00141': _mau_thu(18, 150000)}


def tra_loi_get(phuong, q):
	gy = os.environ.get('VGB_GY') == '1'
	if gy and phuong == 'goi_y_dat_truoc':
		return GY
	if gy and phuong == 'cap_quay':
		return CAP_QUAY
	if gy and phuong == 'con_tren_quay_web':
		return QUAY_GY
	if gy and phuong == 'cau_hinh_web':
		return dict(CAU_HINH, mien_phi_tu=1000000)
	if phuong == 'cong_khai':
		return _nd_si(q, noi_dung_uu_dai if 'ud=mau' in (q or '') else noi_dung)()
	if phuong == 'vi_tri_cong_khai':
		td, tf, the, form = _tuyen_dung()
		return {'vi_tri': the, 'cau_dong_y': td.CAU_DONG_Y, 'thang_luu': td.THANG_LUU, 'cau_hoi': form['cau_hoi'],
			'phuc_loi': form['phuc_loi'], 'gioi_thieu': form['gioi_thieu'], 'buoc': tf.BUOC, 'cv_toi_da_mb': 8}
	if phuong == 'co_the_ban_hom_nay':
		if 'ct=mau' in (q or ''):
			return TON_CT
		if os.environ.get('VGB_DBT') == 'stollen':
			# v671: máy chủ trả món của đợt riêng (kiem_banh._mon_dac_biet), không qua tồn hay Đủ decor.
			return dict(TON, dac_biet=[{'ten': 'Bánh Stollen Cookie, Hũ 200 gr', 'anh': '/assets/vagabond/web_order/og-banh.jpg',
				'anhs': ['/assets/vagabond/web_order/og-banh.jpg'], 'mo_ta': 'Bánh quy Stollen giòn bơ.', 'tang': [], 'tu_web': 1,
				'sizes': [{'ma': 'BACF00051', 'cm': 0, 'gia': 180000}]}])
		if os.environ.get('VGB_DT') == '675':
			# v675: ngày mai theo phiếu (con_mai), ngày kia và ngày thứ ba theo BTP sẵn (con_xa, v677).
			return dict(TON, dat_truoc={'nhom': [{'ten': 'CANDLE', 'tu_web': 1, 'mo_ta': 'Bánh mẫu để chụp ảnh xem thử.', 'tang': ['Mousse - lớp kem'],
				'di_ung': 'Sữa, trứng, gluten, hạt hạnh nhân.', 'bao_quan': 'Giữ lạnh 2 đến 6 độ C, dùng trong ngày.', 'sizes': [
				{'cm': 12, 'ma': 'BAWC00139', 'gia': 650000, 'con': 2, 'con_mai': 2, 'con_xa': 6},
				{'cm': 16, 'ma': 'BAWC00140', 'gia': 880000, 'con': 3, 'con_mai': 0, 'con_xa': 3}]}]})
		return TON
	if phuong == 'hang_theo_mua':
		if 'vgb_mua=tet' in (q or ''):
			return mua_tet()
		return mua_noel() if (os.environ.get('VGB_MUA') == 'noel' or 'vgb_mua=noel' in (q or '')) else MUA
	if phuong == 'con_tren_quay_web':
		return QUAY
	if phuong == 'cau_hinh_web':
		# v731 (VGB_MAU=1): bảng màu bánh Candle như máy chủ trả, để chụp hàng Màu bánh.
		return dict(CAU_HINH, mau_banh=MAU_BANH) if os.environ.get('VGB_MAU') == '1' else CAU_HINH
	if phuong == 'phi_giao':
		return {'ok': True, 'total_fee': 42000, 'distance': 5.2, 'diem_lay': 'Bep Vagabond', 'theo_gio': True}
	if phuong == 'goi_y_dia_chi':
		return {'suggestions': [{'mo_ta': '12 Nguyễn Huệ, Bến Nghé, Quận 1', 'place_id': 'p1'}]}
	if phuong == 'chi_tiet_dia_chi':
		return {'lat': 10.774, 'lng': 106.703, 'dia_chi': '12 Nguyễn Huệ, Phường Sài Gòn, TP. Hồ Chí Minh'}
	if phuong == 'tra_khach':
		return {'addresses': []}
	if phuong == 'tra_mst':
		return {'ok': True, 'ten': 'CÔNG TY TNHH MẪU', 'dia_chi': '1 Lê Lợi, Quận 1'}
	return {}


def tra_loi_post(phuong, than):
	try:
		don = json.loads((than or {}).get('don') or '{}')
	except Exception:
		don = {}
	if phuong == 'xem_uu_dai':
		ma = str(don.get('ma_uu_dai') or '').upper()
		if ma and ma != 'GIAM10':
			return {'ok': False, 'ly_do': 'ma_uu_dai', 'chi_tiet': 'Mã ưu đãi không đúng hoặc đã hết hạn.'}
		if ma == 'GIAM10':
			return {'ok': True, 'giam': 100000, 'ap': [{'ten': 'Giảm 100.000 đ cho đơn bánh'}]}
		return {'ok': True, 'giam': 0, 'ap': []}
	if phuong == 'ung_tuyen':
		return {'ok': True, 'ma': 'UV-THU-0001'}
	if phuong == 'tao_don':
		return {'ok': True, 'ma_yeu_cau': 'YC-THU-0001', 'duong_dan': '/banh/xong/thu0001'}
	if phuong == 'dat':
		# v630: đơn thiết kế riêng giả, QR dựng bằng ĐÚNG chuỗi VietQR của máy chủ.
		return {'ok': 1, 'ma': 'TKR26110001', 'khoa': 'a' * 24, 'tong': 7560000, 'coc': 3780000, 'con_lai': 3780000,
			'ngay': '2026-11-14', 'qr': {'ngan_hang': 'MB', 'stk': 'VQRQ00033k5p6', 'ten_tk': 'PATISSERIE VAGABOND COMPANY LIMITED',
			'so_tien': 3780000, 'noi_dung': 'TKR26110001', 'anh': _anh_qr('TKR26110001', 3780000)}}
	if phuong == 'trang_thai_don':
		return {'trang_thai': 'cho_coc', 'nhan': 'Chờ cọc'}
	if phuong == 'nho_tu_van':
		return {'ok': 1}
	return {}


def _anh_qr(nd, tien):
	"""Ảnh QR cho bản xem thử. Máy thật dựng bằng pyqrcode; ở đây dùng thư viện
	qrcode nếu có, không thì trả rỗng (trang hiện số tài khoản để chuyển tay)."""
	try:
		import base64
		import io
		import qrcode
		import qrcode.image.svg
		if str(GOC) not in sys.path:
			sys.path.insert(0, str(GOC))
		from vagabond.qr_chuyen_khoan import chuoi
		bo = io.BytesIO()
		qrcode.make(chuoi('970422', 'VQRQ00033k5p6', tien, nd), image_factory=qrcode.image.svg.SvgPathImage).save(bo)
		return 'data:image/svg+xml;base64,' + base64.b64encode(bo.getvalue()).decode()
	except Exception:
		return ''


class Xu(BaseHTTPRequestHandler):
	def gui(self, ma, kieu, than):
		self.send_response(ma)
		self.send_header('Content-Type', kieu)
		self.send_header('Cache-Control', 'no-store')
		self.end_headers()
		self.wfile.write(than if isinstance(than, bytes) else than.encode())

	def do_GET(self):
		duong, _, q = self.path.partition('?')
		if duong.startswith('/api/method/'):
			kq = tra_loi_get(duong.rsplit('.', 1)[-1], q)
			return self.gui(200, 'application/json', json.dumps({'message': kq}, ensure_ascii=False))
		if duong in ANH_SI_THU:
			return self.gui(200, 'image/jpeg', (GOC / 'vagabond/public/web_order' / ANH_SI_THU[duong]).read_bytes())
		if duong.startswith('/assets/vagabond/'):
			con = duong[len('/assets/vagabond/'):]
			goc = TAI_SAN_CU if con.startswith('web_order/') else GOC / 'vagabond/public'
			tep = ((goc / con[len('web_order/'):]) if con.startswith('web_order/') else (goc / con)).resolve()
			if not tep.exists() and con.startswith('web_order/'):
				tep = (GOC / 'vagabond/public' / con).resolve()
			if not tep.exists() or not (tep.is_relative_to(goc.resolve()) or tep.is_relative_to((GOC / 'vagabond/public').resolve())):
				return self.gui(404, 'text/plain', 'khong co')
			kieu = mimetypes.guess_type(str(tep))[0] or 'application/octet-stream'
			if tep.suffix == '.js':
				kieu = 'text/javascript; charset=utf-8'
			return self.gui(200, kieu, tep.read_bytes())
		# v692 (Codex #619): giả tên miền khách bằng đầu X-Vgb-Host (ca DOM chuyển tiếp
		# http://thevagabondpatisserie.com về máy thử). Máy chủ thật quyết màn bằng đúng
		# hàm ten_mien.la_trang_dat_banh_khach nên đường gọn phát trang đặt bánh bản Vue.
		mien = self.headers.get('X-Vgb-Host') or ''
		if mien:
			from vagabond.ten_mien import la_trang_dat_banh_khach
			if la_trang_dat_banh_khach(mien, duong):
				duong = '/web_moi/banh'
		if duong == '/web_moi/banh':
			s = (GOC / 'vagabond/www/web_moi/banh.html').read_text().replace('{{ csrf_token }}', 'thu')
			# v664: thẻ Google Analytics THẬT do máy chủ dựng (mã thử); gtag.js ngoài mạng bị chặn,
			# sự kiện vẫn nằm trong window.dataLayer để ca DOM đọc.
			s = s.replace('{{ vgb_ga_head or "" }}', the_ga_thu())
			# v712: dòng H1 máy chủ in sẵn trong #app; trang thử để trống như trước.
			# v714, v715: thêm ?in_san=1 thì trang thử in sẵn bằng ĐÚNG hàm của máy chủ
			# (in_san_web.html_trang) trên dữ liệu giả, để chụp ảnh và ca DOM so trước, sau khi
			# Vue dựng. Màn lấy từ ?man=/dat-truoc (mặc định /in-season); giờ cố định bằng ?gio=10.
			san = ''
			if 'in_san=1' in (q or ''):
				san = in_san_thu(q, duong if mien else '')
			s = s.replace('{{ seo.h1_html or "" }}', san)
			return self.gui(200, 'text/html; charset=utf-8', s)
		if duong == '/web_moi/banh-si':
			# v715: trang Bánh sỉ trên máy thử; ?in_san=1 thì in sẵn màn hợp tác công khai.
			s = (GOC / 'vagabond/www/web_moi/banh-si.html').read_text().replace('{{ csrf_token }}', 'thu').replace('{{ vgb_ga_head or "" }}', '')
			s = s.replace('{{ in_san or "" }}', in_san_thu(q, '/banh-si') if 'in_san=1' in (q or '') else '')
			return self.gui(200, 'text/html; charset=utf-8', s)
		if duong == '/ung-tuyen':
			s = (GOC / 'vagabond/www/ung-tuyen.html').read_text().replace('{{ csrf_token }}', 'thu')
			return self.gui(200, 'text/html; charset=utf-8', s)
		if duong == '/banh':
			return self.gui(200, 'text/html; charset=utf-8', BAN_CU.read_text())
		return self.gui(404, 'text/plain', 'khong co')

	def do_POST(self):
		duong = self.path.split('?')[0]
		dai = int(self.headers.get('Content-Length') or 0)
		if duong.endswith('.tai_cv'):
			self.rfile.read(dai)
			return self.gui(200, 'application/json', json.dumps({'message': {'ma_cv': 'cv-thu-1', 'ten': 'cv-mau.pdf', 'kb': 120}}))
		try:
			than = json.loads(self.rfile.read(dai) or b'{}')
		except Exception:
			than = {}
		if not duong.startswith('/api/method/'):
			return self.gui(404, 'text/plain', 'khong co')
		kq = tra_loi_post(duong.rsplit('.', 1)[-1], than)
		return self.gui(200, 'application/json', json.dumps({'message': kq}, ensure_ascii=False))

	def log_message(self, *a):
		pass


if __name__ == '__main__':
	print('Xem thử web Vue: http://127.0.0.1:%d/web_moi/banh  (bản cũ: /banh)' % CONG, flush=True)
	ThreadingHTTPServer(('127.0.0.1', CONG), Xu).serve_forever()
