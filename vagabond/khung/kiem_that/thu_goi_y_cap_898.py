"""v898 Máy gợi ý cấp trên phiếu Đề xuất công thức: ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được: câu SQL
đọc lịch sử công thức chạy được trên ERPNext thật, phiếu Chờ Kế toán mở ra có cấp
máy điền, dòng chưa chắc chặn Tạo mã, bấm chọn (lưu) rồi Tạo mã được.

Ô chặng của công thức (BOM.custom_chang) là Custom Field khai trên Desk của site,
không nằm trong mã nguồn: bench cài mới không có thì chỉ kiểm đường đoán theo tên.
Chỉ dùng mã thử ngẫu nhiên của ca; câu đọc lịch sử lọc đúng các mã đó, không đọc
hay sửa bản ghi thật. Điểm lưu của nen.py.
"""

import json
import unittest.mock as um

import frappe

from vagabond import de_xuat_cong_thuc as dx
from vagabond import goi_y_cap as gyc
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _the_gioi
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _bom_ghi_so(ma, dong, chang):
	b = frappe.get_doc("BOM", dx._tao_bom(ma, 1, None, dong, chang))
	b.submit()
	return b.name


@ca("v898 phiếu Chờ Kế toán: máy điền cấp theo công thức cũ, dòng chưa chắc chặn Tạo mã, chọn lại thì tạo được")
def _goi_y():
	w = _the_gioi()
	co_chang = frappe.get_meta("BOM").has_field("custom_chang")
	dvt = frappe.db.get_value("Item", w["bo"], "stock_uom")
	# Lịch sử: mã Bơ thử nằm ở ruột trong HAI công thức đang dùng.
	for i in (1, 2):
		cha = _mon_thu("KT898-RUOT%d-%s" % (i, w["tag"]))
		_bom_ghi_so(cha, [(w["bo"], 10, dvt)], dx.CHANG_BOM[dx.CAP1])
	ls = gyc._lich_su_ma([w["bo"], w["hoa"]])
	if co_chang:
		la("SQL đọc lịch sử đúng mã của ca", ls, {w["bo"]: {dx.CAP1: 2}})
	else:
		la("bench không có ô chặng: không lịch sử", ls, {})
	d = w["du_lieu"]
	for x in d["dong"]:
		x.pop("dich", None)
	d["dong"][2]["ten"] = "Hoa trang trí"
	with um.patch.object(dx, "_bao_khai", lambda doc: None):
		r = dx.luu(None, "Bánh thử " + w["tag"], json.dumps(d), dx.LOAI_MOI)
		r = dx.gui(r["name"])
	la("Bếp gửi không cần cấp", r["trang_thai"], dx.TT_CHO)
	r = dx.chi_tiet(r["name"])
	a, b, c = r["du_lieu"]["dong"]
	if co_chang:
		la("Bơ: chắc vào ruột, không cờ", (a["dich"], a.get("xem_cap")), (dx.CAP1, None))
	else:
		la("Bơ: không lịch sử, không đoán được, có cờ", (a.get("dich"), a.get("xem_cap")), (None, 1))
	la("Mousse mới: đoán vào khuôn, có cờ", (b["dich"], b.get("xem_cap")), (dx.CAP2, 1))
	la("Hoa trang trí: đoán vào thành phẩm, có cờ", (c["dich"], c.get("xem_cap")), (dx.THANH_PHAM, 1))
	luu = frappe.db.get_value(dx.DT, r["name"], "du_lieu")
	dung("mở phiếu chưa ghi gợi ý vào sổ", "dich_may" not in luu)
	# App bấm Tạo thì lưu dữ liệu đang hiện trước (dxGoi luuTruoc), rồi mới Tạo.
	r = dx.luu(r["name"], r["ten_banh"], json.dumps(r["du_lieu"]), dx.LOAI_MOI)
	dung("lưu xong cờ chưa chắc còn nguyên", r["du_lieu"]["dong"][1].get("xem_cap") == 1)
	chan = ""
	try:
		dx.tao_nhap(r["name"], json.dumps(w["tp"]))
	except frappe.ValidationError as e:
		chan = str(e)
	dung("dòng chưa chắc chặn Tạo mã", "chưa chắc" in chan)
	# Người duyệt bấm chip từng dòng vàng (máy chủ nhận dữ liệu đã gỡ cờ), app lưu trước rồi Tạo.
	a, b, c = r["du_lieu"]["dong"]
	for x, dich in ((a, dx.CAP1), (b, dx.CAP2)):
		x["dich"] = dich
		x.pop("xem_cap", None)
	# App bản cũ không gỡ cờ: đổi sang cấp khác máy đoán vẫn tính là đã chọn.
	c["dich"] = dx.CAP2
	r = dx.luu(r["name"], r["ten_banh"], json.dumps(r["du_lieu"]), dx.LOAI_MOI)
	r = dx.tao_nhap(r["name"], json.dumps(w["tp"]))
	la("chọn xong thì tạo được", r["trang_thai"], dx.TT_DA_TAO)
