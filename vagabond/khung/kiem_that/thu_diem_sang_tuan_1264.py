"""Bench: Điểm sáng trong tuần đọc đúng cột, đúng bảng THẬT, trong điểm lưu.

Tầng khung đã kiểm phép tính. Tầng này hỏi: câu đọc có chạy trên bảng thật không, tạm tính, huỷ, hàng tặng có bị bỏ
không, khách quen có đúng là khách từng mua trước kỳ không, chat riêng có lọt vào số đếm không. Dữ liệu giả của ca,
mọi câu đọc bị giới hạn vào bản ghi của ca."""
import json

import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import cong_viec, hang_tang
from vagabond import danh_gia_google as G
from vagabond import diem_sang_tuan as D
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _nen, _sach
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _tho(dt, **o):
	"""Dòng giả ghi thẳng bảng, không qua hook gửi tin, giao hàng. Điểm lưu của ca lùi lại sau."""
	d = frappe.get_doc(dict({"doctype": dt}, **o))
	d.name = "KT1264-" + frappe.generate_hash(length=12)
	d.db_insert()
	nen._DA_TAO.append((dt, d.name))
	return d.name


@ca("điểm sáng tuần: tiền từng ngày khớp hoá đơn đã ghi sổ; tạm tính, huỷ, hàng tặng không tính; khách quen là khách từng mua trước kỳ")
@_sach
def _hoa_don_that():
	ct, *_ = _nen("KT1264-")
	mon = _mon_thu("KT1264B" + nen.chu_thu(6).upper())
	khach = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả 1264 " + frappe.generate_hash(length=8), "customer_type": "Individual",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"), "territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})
	khach.insert(ignore_permissions=True)
	nen._DA_TAO.append((khach.doctype, khach.name))
	a, b = _hoa_don(ct, mon, 2), _hoa_don(ct, mon, 1)
	if not khong_nem("ghi sổ hai hoá đơn", lambda: (a.submit(), b.submit()) and True):
		return
	ten, dat = [a.name, b.name], lambda n, **o: frappe.db.set_value("Sales Invoice", n, o, update_modified=False)
	for n in ten:
		dat(n, customer=khach.name, vgb_khach_no="")
	tu, den = getdate(today()), getdate(add_days(today(), 6))
	doc = lambda: sorted(t for _n, t in D.hoa_don(tu, den, chi_hd=ten))
	tien = sorted(flt(x.base_grand_total) for x in (a, b))
	la("đúng ngày, đúng tiền sau thuế", (doc(), D.hoa_don(tu, den, chi_hd=[a.name])[0][0]), (tien, str(tu)))
	for o, v in (("vgb_tam_tinh", 1), ("vgb_huy", 1), ("vgb_pt_thanh_toan", hang_tang.PT_TANG)):
		cu = frappe.db.get_value("Sales Invoice", b.name, o)
		dat(b.name, **{o: v})
		la("bỏ tờ có " + o, doc(), [flt(a.base_grand_total)])
		dat(b.name, **{o: cu})
	la("ngoài kỳ thì không", D.hoa_don(add_days(tu, 1), den, chi_hd=ten), [])
	la("một khách, lần đầu mua", D.khach_mua(tu, den, chi_hd=ten), (1, 0))
	dat(b.name, posting_date=add_days(today(), -40))
	la("từng mua 40 ngày trước: khách quen", D.khach_mua(tu, den, chi_hd=ten), (1, 1))
	dat(b.name, customer=a.customer, vgb_khach_no=khach.name)
	la("lần trước mua bằng ô khách thành viên vẫn nhận ra", D.khach_mua(tu, den, chi_hd=ten), (1, 1))
	dat(b.name, vgb_huy=1)
	la("lần trước đã huỷ thì không tính là quen", D.khach_mua(tu, den, chi_hd=ten), (1, 0))


@ca("điểm sáng tuần: đơn giao, tin Sales, việc ca, đánh giá đọc trên bảng thật; chat riêng, khách tự lấy, chuyển kho không lọt vào")
@_sach
def _bang_khac():
	n1, n2, ngoai = "2001-03-02 09:00:00", "2001-03-03 23:30:00", "2001-03-09 00:00:00"
	tu, den = "2001-03-02", "2001-03-08"
	vd = lambda **o: _tho("Van Don", **dict({"ma_don": "KT", "trang_thai": "Đã giao", "ngay_giao": tu, "giao_luc": n1}, **o))
	ds = [vd(), vd(giao_luc=n2), vd(giao_luc=n2), vd(giao_luc=None, ngay_giao="2001-03-08"), vd(la_dieu_chuyen=1), vd(kenh="Khách tự lấy"), vd(cach_nhan="Tự lấy"),
		vd(trang_thai="Huỷ"), vd(giao_luc=ngoai)]
	la("đơn giao theo ngày", D.giao_xong(tu, den, chi=ds), {"2001-03-02": 1, "2001-03-03": 2, "2001-03-08": 1})
	tn = lambda **o: _tho("Vagabond Tin Nhan", **dict({"chieu": "Ra", "nguon": "Sales", "trang_thai": "Đã gửi", "loai": "Chữ", "luc": n1}, **o))
	ds = [tn(), tn(luc=n2), tn(chu_rieng="Administrator"), tn(nguon="Trợ lý"), tn(chieu="Vào", nguon="Khách"), tn(trang_thai="Lỗi"), tn(luc=ngoai)]
	la("tin Sales, không đếm chat riêng", D.tin_sales(tu, den, chi=ds), 2)
	vc = lambda **o: _tho(cong_viec.DT, **dict({"khoa": frappe.generate_hash(length=16), "ngay": tu, "bo_phan": "Phục vụ mẫu - KT", "trang_thai": cong_viec.XONG}, **o))
	ds = [vc(), vc(trang_thai=cong_viec.XONG_MUON), vc(trang_thai=cong_viec.CHUA), vc(ngay="2001-03-09")]
	la("việc ca", D.viec_ca(tu, den, chi=ds), [{"bo_phan": "Phục vụ mẫu", "xong": 2, "tong": 3}])
	dg = lambda **o: _tho(G.DT, **dict({"khoa": frappe.generate_hash(length=16), "sao": 5, "trang_thai": G.T.CHUA, "tao_luc": n1, "noi_dung": "Bánh siêu ngon"}, **o))
	ds = [dg(tra_loi="Cảm ơn Quý khách"), dg(sao=4, noi_dung=""), dg(trang_thai=G.T.GO), dg(tao_luc=ngoai)]
	la("đánh giá", D.danh_gia(tu, den, chi=ds), (2, 1, 1))
	la("câu khen", (D.khen(tu, den, chi=ds), D.khen(tu, den, chi=[ds[2]])), ("Bánh siêu ngon", ""))


@ca("điểm sáng tuần: cả lượt tính trên bản ghi giả của ca, ghi vào chỗ lưu riêng rồi đọc lại đúng; kết quả thật của màn giữ nguyên")
@_sach
def _ca_luot():
	noi, dem = "__kt1264_" + frappe.generate_hash(length=8), lambda n: frappe.db.sql("select count(*) from `tabDefaultValue` where parent=%s", n)[0][0]
	that = frappe.db.sql("select name, modified, md5(defvalue) from `tabDefaultValue` where parent=%s", D.NOI_LUU)
	ct, *_ = _nen("KT1264-")
	mon = _mon_thu("KT1264C" + nen.chu_thu(6).upper())
	a, b = _hoa_don(ct, mon, 2), _hoa_don(ct, mon, 1)
	if not khong_nem("ghi sổ hai hoá đơn", lambda: (a.submit(), b.submit()) and True):
		return
	# Dời ngày về năm 2001: tuần 02/03 tới 08/03, không trùng ngày bán thật nào.
	for x, n in ((a, "2001-03-03"), (b, "2001-02-25")):
		frappe.db.set_value("Sales Invoice", x.name, "posting_date", n, update_modified=False)
	luc = "2001-03-02 09:00:00"
	pv = {"hd": [a.name, b.name], "mon": [mon],
		"dg": [_tho(G.DT, khoa=frappe.generate_hash(length=16), sao=5, trang_thai=G.T.CHUA, tao_luc=luc, noi_dung="Bánh siêu ngon")],
		"giao": [_tho("Van Don", ma_don="KT", trang_thai="Đã giao", ngay_giao="2001-03-02", giao_luc=luc)],
		"tin": [_tho("Vagabond Tin Nhan", chieu="Ra", nguon="Sales", trang_thai="Đã gửi", loai="Chữ", luc=luc)]}
	kq = D.tinh_va_luu("2001-03-09", pv, noi)
	d = kq["d"] or {}
	la("đúng tuần, đếm đúng bản ghi của ca", [d.get(k) for k in ("tu", "den", "sao", "giao", "giao_cu", "tin", "tin_cu", "viec")],
		["2001-03-02", "2001-03-08", 1, 1, 0, 1, 0, []])
	la("doanh thu nằm đúng ngày", [round(o["t"] * 1e6, -4) for o in d.get("ngay") or []], [0, round(flt(a.base_grand_total), -4), 0, 0, 0, 0, 0])
	la("đọc lại đúng thứ vừa ghi", D._doc(noi), json.loads(json.dumps(kq, ensure_ascii=False)))
	D.tinh_va_luu("2001-03-09", pv, noi)
	la("ghi đè, không chồng dòng", dem(noi), 1)
	la("không kê bản ghi nào thì không đọc gì", D.tinh("2001-03-09", {}), None)
	la("kết quả thật của màn giữ nguyên", frappe.db.sql("select name, modified, md5(defvalue) from `tabDefaultValue` where parent=%s", D.NOI_LUU), that)
	dung("không nằm trong defaults chung", D.KHOA not in (frappe.defaults.get_defaults() or {}))
