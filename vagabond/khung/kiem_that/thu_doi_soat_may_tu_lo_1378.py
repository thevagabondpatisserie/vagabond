"""v1383 bench: máy tự lo đối soát đối tác trên ERPNext thật (anh Việt 01/01/2027).

Khung chứng minh luật bằng kho trong bộ nhớ; ở đây chứng minh trên MariaDB thật: bộ lọc
"is set", "not set" chạy đúng, máy đọc lại đúng tệp đã lưu, máy xác nhận ghi được dấu, tiền
Shinhan hai máy thẻ cộng lại khớp, voucher Dine-Out làm lại thì nguồn khép. Mọi lời gọi
việc nền đều truyền danh sách nguồn của ca: không đọc lại, không xác nhận bản ghi thật.
Xong ca thì không thêm bút toán hay phiếu thu chi nào. Dữ liệu dưới đây là bịa.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond import doi_soat_doc as tep_doc
from vagabond import doi_soat_mau as mau_bc
from vagabond import doi_soat_thu as dst
from vagabond import doi_soat_vendor as dv
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_doi_soat_vendor_579 import (LY_DO_TAI_TAY, _THANG, _bao_cao_grab, _gd, _goi, _hd_grab, _ke_toan,
	_nguon_tay, _tai, _tep)
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _so_sach():
	return frappe.db.count("Journal Entry"), frappe.db.count("Payment Entry"), frappe.db.count("GL Entry")


@ca("v1383 bench: Shinhan trả hai khoản theo hai máy thẻ, máy cộng lại khớp báo cáo, giữ cả hai giao dịch")
def _():
	cty, _tk, _mau = _nen()
	truoc, ngay = _so_sach(), nowdate()
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cty)).name
	so = int(frappe.generate_hash(length=6), 16) % 9000000
	mid = ["77%08d" % so, "78%08d" % so]
	nd = "Shinhan thanh toan cho MID %%s ngay %s/%s/%s" % (ngay[8:10], ngay[5:7], ngay[:4])
	a = _gd(ba, 1200000, nd % mid[0], ngay)
	n = _nguon_tay(cty, "Shinhan POS", "shinhan_ngay", 3000000, ngay)
	n.db_set("du_lieu", json.dumps({"them": {"mid": mid}}))
	dv._tien_ve(n)
	n.reload()
	la("mới về một máy thẻ: chờ", (n.trang_thai_tien, n.giao_dich_ngan_hang or ""), ("Chưa thấy tiền về", ""))
	b = _gd(ba, 1800000, nd % mid[1], ngay)
	dv._tien_ve(n)
	n.reload()
	la("đủ hai khoản", (n.trang_thai_tien, sorted((n.giao_dich_ngan_hang or "").split("\n"))), ("Đã thấy tiền về", sorted([a.name, b.name])))
	la("không thêm bút toán, phiếu, sổ cái", _so_sach(), truoc)


def _bao_cao_voucher(ngay, ma1, ma2):
	y, m, d = ngay.split("-")
	dong = " %s PM      %s       Trả thẻ / Ví        200.000      0        -          0        -28.000             0   172.000"
	return ["Báo cáo kinh doanh hàng ngày",
		"%s tháng %s %s, thứ hai                                     https://grb.to/hotrodoitacnhahang" % (int(d), _THANG[int(m)], y),
		"The Vagabond Pâtisserie & Café - Trần Cao Vân", "Tóm tắt thông tin",
		"  Tổng thu nhập          Còn thiếu Grab          Tổng số đơn hàng",
		" VND 344.000              VND 0          2 đơn hàng", "Thu nhập",
		" 400.000   0   0   0   -56.000   0   0   0   344.000   0", "Đơn hàng từ ứng dụng và web", " Đơn hàng Delivery",
		dong % ("12:04", ma2), dong % ("12:00", ma1),
		"                                                                                              344.000",
		" Tổng cộng                                       VND 344.000", "Hướng dẫn đọc hiểu báo cáo"]


@ca("v1383 bench: voucher Dine-Out làm lại, Grab chỉ trả lượt sau: máy tự hiểu, nguồn đủ bước thì máy tự xác nhận, không ghi sổ gì")
def _():
	cty, tk, _mau = _nen()
	ngay = nowdate()
	so = frappe.generate_hash(length=6).upper()
	ma1, ma2 = "GD-A%s" % so, "GD-B%s" % so
	si = _hd_grab(tk, cty, ma2, 200000)
	ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(cty)).name
	g = _gd(ba, 172000, "Grab TT 1 KT1378 Tran Cao Van", add_days(ngay, 1))
	ai, sha = _ke_toan(), "kt1378-v-" + frappe.generate_hash(length=16)
	url = _tai(ai, "5-C4E1NPWGG2WZFA-%s.pdf" % ngay.replace("-", ""))
	truoc = _so_sach()
	with patch.object(tep_doc, "doc_tep", lambda ten, byte, **_k: _tep(ten, _bao_cao_voucher(ngay, ma1, ma2), sha)), \
			patch.object(dv, "_cong_ty", return_value=cty):
		ra = _goi(ai, lambda: dv.nhan(ly_do=LY_DO_TAI_TAY, file_url=url, cong_ty=cty))
	ten = ra[0]["name"]
	_DA_TAO.append((dv.DT_NGUON, ten))
	n = frappe.get_doc(dv.DT_NGUON, ten)
	dong = {d.ma_don: d for d in frappe.get_all(dv.DT_DONG, filters={"nguon": ten}, fields=["ma_don", "trang_thai_khop", "sales_invoice", "ghi_chu_khop"])}
	la("lượt sau nối đúng bill", (dong[ma2].trang_thai_khop, dong[ma2].sales_invoice), ("Đã nối", si.name))
	la("lượt trước: Không áp dụng", dong[ma1].trang_thai_khop, "Không áp dụng")
	dung("ghi chú nói lý do", "làm lại" in (dong[ma1].ghi_chu_khop or ""))
	la("nguồn thấy tiền, không còn dòng chưa nối", (n.trang_thai, n.trang_thai_tien, n.giao_dich_ngan_hang, int(n.so_chua_noi)),
		("Đã nhận", "Đã thấy tiền về", g.name, 0))
	la("tải tay chưa duyệt: máy chưa xác nhận", dst.may_xac_nhan(chi=[ten]), 0)
	frappe.db.set_value(dv.DT_NGUON, ten, "duong_vao", dst.DV_DA)
	la("giám đốc duyệt rồi: máy xác nhận một nguồn", dst.may_xac_nhan(chi=[ten]), 1)
	x = frappe.db.get_value(dv.DT_NGUON, ten, ["xac_nhan_boi", "xac_nhan_luc", "xac_nhan_dau"], as_dict=True)
	dung("ghi tên máy, giờ, dấu", x.xac_nhan_boi == dst.MAY and x.xac_nhan_luc and len(x.xac_nhan_dau or "") == 64)
	la("chạy lại không làm gì thêm", dst.may_xac_nhan(chi=[ten]), 0)
	_goi(ai, lambda: dv.doi_chieu_lai(name=ten))
	la("đối chiếu lại ra cùng kết quả: xác nhận còn nguyên", (frappe.db.get_value(dv.DT_NGUON, ten, "trang_thai_tien"),
		bool(frappe.db.get_value(dv.DT_NGUON, ten, "xac_nhan_luc"))), ("Đã thấy tiền về", True))
	# v1413: kế toán đã chọn tay đúng giao dịch lúc nguồn còn lệch, máy vẫn tự giải thích.
	dv._ghi_them(ten, tien_ve_chon=dict(gd=g.name, boi=ai, luc=str(frappe.utils.now_datetime())[:19]))
	frappe.db.set_value(dv.DT_NGUON, ten, {"trang_thai_tien": "Lệch tiền về"})
	_goi(ai, lambda: dv.doi_chieu_lai(name=ten))
	n = frappe.get_doc(dv.DT_NGUON, ten)
	la("chọn tay: vẫn hiểu voucher làm lại, giữ lựa chọn", (n.trang_thai_tien, n.giao_dich_ngan_hang,
		(dv._chon_tien_ve(n) or {}).get("gd")), ("Đã thấy tiền về", g.name, g.name))
	la("không thêm bút toán, phiếu, sổ cái", _so_sach(), truoc)


@ca("v1383 bench: máy đọc lại tệp đã lưu của nguồn lỗi, giữ đường duyệt; nguồn đọc bằng bộ đọc hiện tại hay ngoài danh sách thì không đụng")
def _():
	cty, _tk, _mau = _nen()
	ngay, ai, truoc = nowdate(), _ke_toan(), _so_sach()
	ten, sha = [], []
	for i in range(2):
		so = int(frappe.generate_hash(length=6), 16) % 9000000 + 1000000
		sha.append("kt1378-dl%s-%s" % (i, frappe.generate_hash(length=14)))
		url = _tai(ai, "5-C4E1NPWGG2WZFA-dl%s.pdf" % i)
		with patch.object(tep_doc, "doc_tep", lambda t, byte, so=so, s=sha[i], **_k: _tep(t, _bao_cao_grab(ngay, so), s)), \
				patch.object(dv, "_cong_ty", return_value=cty):
			ra = _goi(ai, lambda: dv.nhan(ly_do=LY_DO_TAI_TAY, file_url=url, cong_ty=cty))
			ten.append(ra[0]["name"])
			_DA_TAO.append((dv.DT_NGUON, ra[0]["name"]))
			frappe.db.set_value(dv.DT_NGUON, ra[0]["name"], {"trang_thai": "Cần xử lý", "phien_ban": "v0", "duong_vao": dst.DV_DA})
			if i == 0:
				la("máy đọc lại đúng một nguồn, đọc được", dv.may_doc_lai(chi=[ten[0]]), dict(so=1, tot=1))
				la("lượt sau không đọc lại", dv.may_doc_lai(chi=[ten[0]]), dict(so=0, tot=0))
	n = frappe.db.get_value(dv.DT_NGUON, ten[0], ["trang_thai", "duong_vao", "phien_ban", "so_dong"], as_dict=True)
	la("nguồn đọc lại", (n.trang_thai, n.duong_vao, n.phien_ban, int(n.so_dong)), ("Đã nhận", dst.DV_DA, mau_bc.PHIEN_BAN, 2))
	la("nguồn ngoài danh sách giữ nguyên", frappe.db.get_value(dv.DT_NGUON, ten[1], ["trang_thai", "phien_ban"]), ("Cần xử lý", "v0"))
	la("không thêm bút toán, phiếu, sổ cái", _so_sach(), truoc)
