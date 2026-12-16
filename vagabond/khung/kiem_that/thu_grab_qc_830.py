"""v830 bench (#760 M06b): lập nháp phương án quảng cáo GrabFood trên ERPNext thật trong điểm lưu.

Tầng khung đã kiểm phép thuần (chọn món, cổng chặn, mô phỏng gửi lệnh). Tầng này hỏi điều
bản giả không trả lời được: giá vốn từng món đọc từ Stock Ledger Entry thật theo dòng hoá
đơn, tồn ở kho bán đọc từ Bin thật, doctype Vagabond Grab QC Nhap thật (khoá duy nhất, số
bản, bản cũ thành Đã thay, sửa tay bị chặn), và không đụng bản ghi thật ngoài ca.

Dữ liệu giả, riêng của ca: mã cửa hàng Grab bịa, kho, món, hoá đơn, nguồn và dòng đối soát
do ca tạo. Lượt tính chỉ nhận danh sách nguồn và dòng số ngày của ca.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, getdate, today

from vagabond import grab_lai as GL
from vagabond import grab_qc as G
from vagabond import grab_qc_thuan as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_grab_lai_829 import _dong, _giu, _nguon
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _nen
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _nhap


@ca("830 lập nháp: giá vốn món từ sổ kho thật, tồn từ Bin thật; bản 2 thay bản 1; còn chặn tạo vì không có API và trần 0 đ")
@_giu
def _lap_nhap():
	ct, kho, *_ = _nen("KT830-")
	a = _mon_thu("KT830-A-" + frappe.generate_hash(length=8))
	_nhap(ct, kho, a, 30)
	hd = _hoa_don(ct, a, 2)
	hd.submit()
	hd.reload()
	la("hoá đơn tự trừ kho", hd.update_stock, 1)
	mc = "5-KIEM830" + frappe.generate_hash(length=8).upper()
	ngay = add_days(today(), -1)
	n = _nguon(ct, mc, ngay)
	# Đơn gộp (Codex #794): hai dòng Grab nối chung một hoá đơn, thực nhận phải cộng đủ.
	_dong(ct, n, mc, ngay, "ban", hd.name, tien_hang=120000, giam_gia=0, phi=24000, thuc_nhan=96000)
	_dong(ct, n, mc, ngay, "ban", hd.name, tien_hang=96000, giam_gia=0, phi=19200, thuc_nhan=76800)
	GL.quet({"nguon": [n]})
	lai = [r.name for r in frappe.get_all(GL.DT, filters={"merchant": mc}, fields=["name"])]
	ngoai = frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant!=%%s" % G.DT, mc)[0]
	chi = {"nguon": [n], "lai": lai}
	tu = add_days(today(), 2)
	with patch.object(GL, "_ngay_le", lambda: set()):
		b1 = G._lap_nhap(mc, tu, 3, 50000, chi=chi)
		b2 = G._lap_nhap(mc, tu, 5, 40000, nguong_kiem=500000, chi=chi)
	sle = -sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Sales Invoice",
		"voucher_no": hd.name, "is_cancelled": 0}, fields=["stock_value_difference"]))
	dung("giá vốn thật khác 0", sle > 0)
	thue = float(hd.total_taxes_and_charges or 0)
	m = [x for x in b1["noi_dung"]["mon"] + b1["noi_dung"]["mon_loai"] if x["item"] == a]
	la("món của hoá đơn có trong phương án", len(m), 1)
	la("lãi mỗi phần = (thực nhận - thuế - giá vốn sổ kho) / số phần", m[0].get("lai_moi_phan"),
		int(round((172800 - thue - sle) / 2.0)))
	ton = frappe.db.get_value("Bin", {"item_code": a, "warehouse": kho}, "actual_qty")
	la("tồn đọc từ Bin thật", m[0].get("ton_kho"), float(ton))
	la("bản số và trạng thái", (b1["phien_ban"], b2["phien_ban"], b2["trang_thai"]), (1, 2, T.TT_NHAP))
	la("bản 1 thành Đã thay", frappe.db.get_value(G.DT, b1["name"], "trang_thai"), T.TT_THAY)
	la("ngày kết thúc cố định", str(b2["den_ngay"]), str(getdate(add_days(tu, 4))))
	dung("còn chặn: không có API", T.KHONG_API in b2["chan"])
	dung("còn chặn: trần 0 đ", "Trần chi thật đang là 0 đ." in b2["chan"])
	la("trần thật lưu trên bản", float(b2["tran_that"]), 0.0)
	la("ngưỡng chưa đặt đọc lại vẫn Chưa đặt, không thành 0", (b1["nguong_so_du"], b1["nguong_kiem"]), (None, None))
	la("ngưỡng đã đặt giữ đúng", b2["nguong_kiem"], 500000)
	ds = G._ds_nhap(mc)
	la("danh sách mới nhất trước", [x["phien_ban"] for x in ds["ban"]], [2, 1])
	la("đọc lại qua danh sách vẫn Chưa đặt", ds["ban"][1]["nguong_so_du"], None)
	doc = frappe.get_doc(G.DT, b2["name"])
	doc.ngan_sach_ngay = 999
	try:
		doc.save(ignore_permissions=True)
		dung("sửa tay bị chặn", False)
	except frappe.PermissionError:
		dung("sửa tay bị chặn", True)
	la("bản thật ngoài ca giữ nguyên", frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant!=%%s" % G.DT, mc)[0], ngoai)
	la("không tạo chứng từ quảng cáo nào", frappe.db.count("Journal Entry", {"user_remark": ["like", "%" + mc + "%"]}), 0)
