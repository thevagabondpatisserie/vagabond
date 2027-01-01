"""v1369 ca TÍCH HỢP: bàn tự tính tiền. Khách (Guest) khai hoá đơn công ty lên bill tạm tính thật, số tiền và
trạng thái bill không đổi; chuyển khoản đủ thì bill tự chốt, lời Xin tính tiền của bàn tự xong, lời khác còn chờ.

Bill, sao kê, lời gọi đều của riêng ca và lùi lại; không gửi tin thật, không tra mã số thuế ra ngoài."""

import inspect
from unittest.mock import patch

import frappe

from vagabond import api, ck_ban, diem_ban, tai_khoan as tkh
from vagabond import goi_mon_ban as g
from vagabond import tu_chot_ck as T
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_can_phan_cong_1159 import tai_khoan
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_hai_ma_bill_1190 import _bill

BAN = "97"
MST, TEN = "0100000001", "CÔNG TY TNHH MẪU 1369"


def _loi_goi(quay, ban, ly):
	d = frappe.get_doc({"doctype": g.DT_TG, "diem": quay, "ban": ban, "ly_do": ly, "trang_thai": g.TG_CHO,
		"luc": frappe.utils.now_datetime(), "nonce": "KT1369" + frappe.generate_hash(length=24)})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


@ca("v1369 thật: khách tại bàn khai hoá đơn công ty rồi tự chuyển khoản; bill đủ bốn ô, tổng không đổi, không đè thông tin đã có; chốt xong chỉ lời Xin tính tiền của đúng bàn tự xong; không bút toán")
def _tu_tra():
	quay = next((d for d in diem_ban.ds(chi_bat=True) if d["ma"] == "TCV"), None)
	dung("có điểm TCV", quay)
	if not quay:
		return
	ba, (ten, ma) = tai_khoan(), _bill()
	frappe.db.set_value(T.SI, ten, "vgb_so_ban", BAN, update_modified=False)
	tong = frappe.db.get_value(T.SI, ten, "grand_total")
	tinh, nuoc, khac = _loi_goi("TCV", BAN, g.LY_DO_GOI[1]), _loi_goi("TCV", BAN, g.LY_DO_GOI[2]), _loi_goi("TCV", "98", g.LY_DO_GOI[1])
	k = g.khoa_ban(g._bi_mat(), "TCV", BAN)

	def khach(**them):
		truoc = frappe.session.user
		try:
			frappe.set_user("Guest")
			return inspect.unwrap(ck_ban.thong_tin)("TCV", BAN, k, **them)  # bỏ lớp đếm lượt: ca không có một lượt gọi web
		finally:
			frappe.set_user(truoc)
	try:
		with patch.object(api, "tra_mst", lambda mst=None, **x: {"ok": 1, "ten": TEN, "dia_chi": "1 Đường Mẫu, TP HCM"}), \
				patch.object(tkh, "tk_cho", lambda n, d: {"bank": "MB", "bin": "970422", "stk": "0000000000", "ten": "TAI KHOAN MAU"}), \
				patch.object(T, "_bao_quay", lambda *x: None), patch.object(frappe.db, "commit", lambda *x, **y: None):
			r = khach(hd=MST, mail="ketoan@congty.vn")
			la("lưu được (%s)" % r.get("hd_cau"), (r.get("ok"), r.get("hd_luu"), r.get("tien")), (1, 1, int(round(tong))))
			la("món trừ giảm bằng số phải trả", sum(x["tien"] for x in r["mon"]) - r["giam"], r["tien"])
			b = frappe.db.get_value(T.SI, ten, ["vgb_xhd_mst", "vgb_xhd_ten", "vgb_xhd_email", "grand_total", "docstatus", "vgb_tam_tinh"])
			la("bill đủ thông tin, tiền không đổi, còn tạm tính", b, (MST, TEN, "ketoan@congty.vn", tong, 0, 1))
			frappe.db.set_value(T.SI, ten, {"vgb_xhd_mst": "0100000009", "vgb_xhd_ten": "THU NGÂN NHẬP"}, update_modified=False)
			r = khach(hd=MST)
			la("không đè thông tin thu ngân", (r["hd_luu"], frappe.db.get_value(T.SI, ten, "vgb_xhd_ten")), (0, "THU NGÂN NHẬP"))
			r = khach(mail="khach@congty.vn", xoa="cty")
			la("email ghi trước đó là của khách nên sửa được, công ty thu ngân còn nguyên", (r["hd_luu"], *frappe.db.get_value(T.SI, ten, ["vgb_xhd_email", "vgb_xhd_mst", "vgb_xhd_ten"])),
				(1, "khach@congty.vn", "0100000009", "THU NGÂN NHẬP"))
			la("sau đó vẫn không đổi được công ty", (khach(hd=MST)["hd_luu"], frappe.db.get_value(T.SI, ten, "vgb_xhd_mst")), (0, "0100000009"))
			frappe.db.set_value(T.SI, ten, {"vgb_xhd_mst": "", "vgb_xhd_ten": "", "vgb_xhd_dia_chi": ""}, update_modified=False)
			la("khách ghi công ty", khach(hd=MST)["hd_luu"], 1)
			la("khách bỏ công ty", khach(xoa="cty,mail")["hd_luu"], 1)
			b = frappe.db.get_value(T.SI, ten, ["vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email", "grand_total"])
			la("bill sạch, tiền không đổi", [b[0] or "", b[1] or "", b[2] or "", b[3]], ["", "", "", tong])
			la("chưa trả tiền thì lời gọi còn nguyên", frappe.db.get_value(g.DT_TG, tinh, "trang_thai"), g.TG_CHO)
			_sao_ke(ba, tong, "QR " + ma)
			c = T.thu_chot(ten)
			la("tự chốt", (c.get("ok"), c.get("ly_do")), (1, None))
			la("chỉ Xin tính tiền của đúng bàn tự xong", [frappe.db.get_value(g.DT_TG, x, "trang_thai") for x in (tinh, nuoc, khac)], [g.TG_XONG, g.TG_CHO, g.TG_CHO])
			dung("có giờ xong", frappe.db.get_value(g.DT_TG, tinh, "xong_luc"))
			la("vẫn nháp, mang mã bill, tổng không đổi", frappe.db.get_value(T.SI, ten, ["docstatus", "vgb_tam_tinh", "vgb_ma_tham_chieu", "grand_total"]), (0, 0, ma, tong))
		dung("không bút toán", not frappe.db.count("GL Entry", {"voucher_no": ten}))
	finally:
		frappe.cache().delete_value("ck_ban:khach_ghi_hd:" + ten)
