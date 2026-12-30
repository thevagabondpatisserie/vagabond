"""Bench: Điểm sáng trong tuần đọc đúng cột, đúng bảng THẬT, trong điểm lưu.

Tầng khung đã kiểm phép tính. Tầng này hỏi: câu đọc có chạy trên bảng thật không, tạm tính, huỷ, hàng tặng có bị bỏ
không, khách quen có đúng là khách từng mua trước kỳ không, chat riêng có lọt vào số đếm không. Dữ liệu giả của ca,
mọi câu đọc bị giới hạn vào bản ghi của ca. Khối này chỉ đọc nên ca không ghi sổ: hoá đơn, khách giả ghi thẳng vào bảng,
không chạm Cài đặt, tài khoản hay khách có sẵn trên site."""
import json

import frappe

from vagabond import cong_viec, hang_tang
from vagabond import danh_gia_google as G
from vagabond import diem_sang_tuan as D
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _tho(dt, **o):
	"""Dòng giả ghi thẳng bảng, không qua hook gửi tin, giao hàng. Điểm lưu của ca lùi lại sau."""
	d = frappe.get_doc(dict({"doctype": dt}, **o))
	d.name = "KT1264-" + frappe.generate_hash(length=12)
	d.db_insert()
	nen._DA_TAO.append((dt, d.name))
	return d.name


def _khach():
	ten = "Khách giả 1264 " + frappe.generate_hash(length=8)
	return _tho("Customer", customer_name=ten, customer_type="Individual")


def _hd(ngay, khach, tien, sl=1, **o):
	"""Hoá đơn giả đã ghi sổ, một dòng món."""
	ten = _tho("Sales Invoice", **dict({"docstatus": 1, "posting_date": ngay, "customer": khach, "base_grand_total": tien, "vgb_khach_no": ""}, **o))
	_tho("Sales Invoice Item", docstatus=1, parent=ten, parenttype="Sales Invoice", parentfield="items", idx=1, item_code="KT1264-BANH",
		item_name="Bánh mẫu", stock_qty=sl, base_net_amount=tien)
	return ten


@ca("điểm sáng tuần: tiền từng ngày khớp hoá đơn đã ghi sổ; tạm tính, huỷ, hàng tặng không tính; khách quen là khách từng mua trước kỳ")
def _hoa_don_that():
	tu, den = "2001-03-02", "2001-03-08"
	khach, khac = _khach(), _khach()
	a, b, tra = _hd("2001-03-03", khach, 500000), _hd("2001-03-08", khach, 300000), _hd("2001-03-08", khach, -100000, sl=-1, is_return=1)
	nhap = _hd(tu, khach, 700000, docstatus=0)
	ten, dat = [a, b, tra, nhap], lambda n, **o: frappe.db.set_value("Sales Invoice", n, o, update_modified=False)
	doc = lambda: sorted(D.hoa_don(tu, den, chi_hd=ten))
	du = [("2001-03-03", 500000.0), ("2001-03-08", -100000.0), ("2001-03-08", 300000.0)]
	la("đúng ngày, đúng tiền sau thuế, tờ trả hàng trừ ra, bản nháp không tính", doc(), du)
	for o, v in (("vgb_tam_tinh", 1), ("vgb_huy", 1), ("vgb_pt_thanh_toan", hang_tang.PT_TANG)):
		cu = frappe.db.get_value("Sales Invoice", b, o)
		dat(b, **{o: v})
		la("bỏ tờ có " + o, doc(), du[:2])
		dat(b, **{o: cu})
	la("ngoài kỳ thì không", D.hoa_don("2001-03-09", "2001-03-15", chi_hd=ten), [])
	la("một khách, lần đầu mua", D.khach_mua(tu, den, chi_hd=ten), (1, 0))
	dat(b, posting_date="2001-01-20")
	la("từng mua trước kỳ: khách quen", D.khach_mua(tu, den, chi_hd=ten), (1, 1))
	dat(b, customer=khac, vgb_khach_no=khach)
	la("lần trước mua bằng ô khách thành viên vẫn nhận ra", D.khach_mua(tu, den, chi_hd=ten), (1, 1))
	dat(b, vgb_huy=1)
	la("lần trước đã huỷ thì không tính là quen", D.khach_mua(tu, den, chi_hd=ten), (1, 0))


@ca("điểm sáng tuần: đơn giao, tin Sales, việc ca, đánh giá đọc trên bảng thật; chat riêng, khách tự lấy, chuyển kho không lọt vào")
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
def _ca_luot():
	noi, dem = "__kt1264_" + frappe.generate_hash(length=8), lambda n: frappe.db.sql("select count(*) from `tabDefaultValue` where parent=%s", n)[0][0]
	that = frappe.db.sql("select name, modified, md5(defvalue) from `tabDefaultValue` where parent=%s", D.NOI_LUU)
	khach = _khach()
	a, b = _hd("2001-03-03", khach, 5000000, sl=2), _hd("2001-02-25", khach, 2000000)
	luc = "2001-03-02 09:00:00"
	pv = {"hd": [a, b], "mon": ["KT1264-BANH"],
		"dg": [_tho(G.DT, khoa=frappe.generate_hash(length=16), sao=5, trang_thai=G.T.CHUA, tao_luc=luc, noi_dung="Bánh siêu ngon")],
		"giao": [_tho("Van Don", ma_don="KT", trang_thai="Đã giao", ngay_giao="2001-03-02", giao_luc=luc)],
		"tin": [_tho("Vagabond Tin Nhan", chieu="Ra", nguon="Sales", trang_thai="Đã gửi", loai="Chữ", luc=luc)]}
	kq = D.tinh_va_luu("2001-03-09", pv, noi)
	d = kq["d"] or {}
	la("đúng tuần, đếm đúng bản ghi của ca", [d.get(k) for k in ("tu", "den", "dt", "so_voi", "khach", "quen10", "khach_cu", "sao", "giao", "giao_cu", "tin", "tin_cu", "viec")],
		["2001-03-02", "2001-03-08", "5", "Tăng 150% so với tuần trước", 1, 10, 1, 1, 1, 0, 1, 0, []])
	la("bánh tăng", [(x["ma"], x["sl"], x["cu"]) for x in d.get("banh") or []], [("KT1264-BANH", 2, 1)])
	la("doanh thu nằm đúng ngày", [o["t"] for o in d.get("ngay") or []], [0, 5, 0, 0, 0, 0, 0])
	la("tin gửi nhóm giám đốc soạn từ đúng kết quả này", D.T.soan_nhom(d, D.khen(d["tu"], d["den"], chi=pv["dg"]))[1][:1] if d else None, ["Doanh thu 5 triệu, tăng 150% so với tuần trước"])
	la("đọc lại đúng thứ vừa ghi", D._doc(noi), json.loads(json.dumps(kq, ensure_ascii=False)))
	D.tinh_va_luu("2001-03-09", pv, noi)
	la("ghi đè, không chồng dòng", dem(noi), 1)
	la("không kê bản ghi nào thì không đọc gì", D.tinh("2001-03-09", {}), None)
	la("kết quả thật của màn giữ nguyên", frappe.db.sql("select name, modified, md5(defvalue) from `tabDefaultValue` where parent=%s", D.NOI_LUU), that)
	dung("không nằm trong defaults chung", D.KHOA not in (frappe.defaults.get_defaults() or {}))
