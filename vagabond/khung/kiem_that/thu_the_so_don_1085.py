"""v1085 ca TÍCH HỢP: khách trả thẻ OnePay cho đơn trong sổ đơn ERP, từ thẻ Tạo đơn tới hoá đơn nháp.

Trên ERPNext thật, công tắc của ca, khoá OnePay giả, không ra mạng:
  1. Lên đơn chọn Thẻ qua link, lấy link, khách mở trang của đơn: 24 giờ đếm ngược, nút trả thẻ đúng số.
  2. Khách tạo giao dịch bằng phiên khách; IPN chữ ký giả không ghi; IPN thật ghi đúng một lần; trang thành Đã thanh toán.
  3. H10.5: hoá đơn nháp mang phương thức OnePay đúng số tiền, về đúng tài khoản của phương thức; không bút toán, không phiếu thu.
  4. Đơn huỷ rồi thẻ mới về: không cộng tiền, kế toán nhận tin hoàn.

Dữ liệu giả, cách ly (H8 loại 15). Không commit."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import ban_hang
from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond import onepay as op
from vagabond import thanh_toan
from vagabond import thu_tien as tt
from vagabond import trang_don
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_the_751 import _cau_hinh_gia
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_onepay_633 import KHOA, _goi_ipn, _ket_qua, _pt_onepay
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _len, _p, _so_sach


def _khach_tao_gd(ma):
	truoc = frappe.session.user
	try:
		frappe.set_user("Guest")
		return khong_nem("khách bấm trả thẻ", lambda: op.tao_gd(ma, op.khoa_phieu(ma)))
	finally:
		frappe.set_user(truoc)


def _nk(ma):
	return op.doc_nhat_ky(frappe.db.get_value(C.DT, ma, "onepay_gd"))


@ca("v1085 trả thẻ cho đơn VGB: một link từ chờ trả tới đã trả, IPN lặp ghi một lần, chữ ký giả không ghi; hoá đơn nháp OnePay đúng tiền đúng tài khoản, không bút toán")
def _vong_doi():
	ma, ct = _banh(108000), nen.cong_ty()
	acc = frappe.db.get_value("Bank Account", _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name, "account")
	# _canh thay lib.cfg bằng Cài đặt giả chỉ có Pancake, nên khoá OnePay giả vào thẳng op.cau_hinh.
	with nen.singles_rieng("Vagabond Settings"), _canh(), patch.object(op, "cau_hinh", _cau_hinh_gia):
		_pt_onepay(ct, acc)
		la("thẻ Tạo đơn mở Thẻ qua link", D.the_dung(), 1)
		d = (_len(_p(ma, phi_giao=0, giam=16000, thanh_toan="the")) or {}).get("ma")
		r = khong_nem("link gửi khách", lambda: E.lay_qr(d)) or {}
		la("link thẻ đúng số, không có mã QR", (r.get("the"), r.get("so_tien"), r.get("anh")), (1, 200000, ""))
		duoi = str(r.get("link")).rsplit("/", 1)[1]
		dung("link mang mã đơn", duoi.startswith(d + "-") and "/don-hang/" in r["link"])
		x = khong_nem("trang chờ trả", lambda: thanh_toan.xem(duoi)) or {}
		h = x.get("hanh") or {}
		dung("chờ trả, đếm ngược 24 giờ, có nút thẻ", h.get("tieu") == "Đang chờ thanh toán" and 86300 < (h.get("con_giay") or 0) <= 86400 and "/tra-the/" in h["tra_the"]["link"])
		dung("không lộ địa chỉ", "Đường Giả" not in json.dumps(x, ensure_ascii=False))

		dung("sang cổng OnePay", str((_khach_tao_gd(d) or {}).get("url")).startswith("https://mtf.onepay.vn/paygate/vpcpay.op?"))
		gd = _nk(d)[0]
		la("giao dịch chờ", (gd["ma"], gd["so_tien"], gd["trang_thai"]), (d + "-1", 200000.0, "cho"))
		la("chữ ký giả bị từ chối", _goi_ipn(_ket_qua(d + "-1", 200000, khoa="FFFF" + KHOA[4:])), op.DAP_IPN_SAI)
		la("chưa cộng tiền", C.doc(d)["con_thu"], 200000)
		for i in range(2):
			la("IPN lượt %d" % i, _goi_ipn(_ket_qua(d + "-1", 200000)), op.DAP_IPN_OK)
		o = C.doc(d)
		la("cộng một lần, đúng ô OnePay", (o["charged_by_onepay"], o["prepaid"], o["con_thu"], _nk(d)[0]["trang_thai"]), (200000, 200000, 0, "da_ghi"))
		h = (khong_nem("cùng link, đã trả", lambda: thanh_toan.xem(duoi)) or {}).get("hanh") or {}
		la("trang đổi ngay", (h.get("tieu"), h.get("da_tra"), h.get("the"), h.get("tra_the")), ("Đã thanh toán thành công", 1, None, None))
		la("trang trả thẻ dẫn về đơn", (op.thong_tin_trang(d, op.khoa_phieu(d)) or {}).get("link_don"), r["link"])

		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		khach = _khach()
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, fields=["name", "docstatus", "grand_total", "rounded_total", "vgb_pt_thanh_toan"])
		la("hoá đơn nháp OnePay bằng số thẻ đã trả", [(s.docstatus, flt(s.rounded_total) or flt(s.grand_total), s.vgb_pt_thanh_toan) for s in ds], [(0, 200000.0, op.PT)])
		la("OnePay về đúng tài khoản", tt.tk_tien_thu(ct, op.PT)[0], acc)
		la("không bút toán, không phiếu thu", (frappe.db.count("GL Entry", {"voucher_no": ["in", [s.name for s in ds]]}), _so_sach(d)[2]), (0, 0))


@ca("v1085 thẻ về sau khi đơn VGB huỷ: không cộng tiền, kế toán nhận đúng một tin hoàn; hết 24 giờ thì trang ẩn nút trả, gửi lại link thì có 24 giờ mới")
def _huy_va_han():
	ma, bao = _banh(100000), []
	with nen.singles_rieng("Vagabond Settings"), _canh(), patch.object(op, "cau_hinh", _cau_hinh_gia), patch("vagabond.kenh_zalo.bao", lambda *a, **k: bao.append((a[2], k.get("khoa")))):
		d = (_len(_p(ma, phi_giao=0, giam=0, thanh_toan="the")) or {}).get("ma")
		duoi = khong_nem("link", lambda: E.lay_qr(d))["link"].rsplit("/", 1)[1]
		ten = frappe.db.get_value(D.DT, {"ma_don": d}, "name")
		frappe.db.set_value(D.DT, ten, "han_tra", frappe.utils.add_to_date(None, seconds=-5), update_modified=False)
		h = thanh_toan.xem(duoi)["hanh"]
		la("hết hạn: không còn cách trả", (h["tieu"], h["het_han"], h["tra_the"], h["con_tra"]), ("Link thanh toán đã hết hạn", 1, None, 0))
		khong_nem("gửi lại", lambda: E.lay_qr(d))
		dung("24 giờ mới, cùng link", thanh_toan.xem(duoi)["hanh"]["con_giay"] > 86300 and trang_don.link_cua_ma(d).endswith(duoi))
		_khach_tao_gd(d)
		khong_nem("huỷ đơn", lambda: C.sua(d, {"status": 6}))
		h = thanh_toan.xem(duoi)["hanh"]
		la("Sales vừa huỷ, chưa chờ nhịp đồng bộ: trang báo huỷ, hết đường trả", (h["tieu"], h["con_tra"], h["tra_the"]), ("Đơn hàng đã huỷ", 0, None))
		bao.clear()
		for i in range(2):
			la("IPN vẫn được xác nhận", _goi_ipn(_ket_qua(d + "-1", 200000)), op.DAP_IPN_OK)
		la("không cộng tiền", flt(C.doc(d).get("charged_by_onepay")), 0.0)
		tin = [b for b in bao if b[1] == "onepay:%s-1" % d]
		la("một tin hoàn đủ số", (len(tin), "200.000" in tin[0][0] if tin else None), (1, True))
		la("trang ghi đã huỷ", thanh_toan.xem(duoi)["hanh"]["tieu"], "Đơn hàng đã huỷ")
		la("không chứng từ", _so_sach(d), (0, 0, 0))
