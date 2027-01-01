# -*- coding: utf-8 -*-
"""Khách tại bàn chuyển khoản ngay trên điện thoại (v678).

ANH VIỆT 20/11/2026
-------------------
*"khi mà khách nhấn vào nút chuyển khoản thì sẽ cho chọn ngân hàng, rồi nó
sẽ nhảy sang cái app ngân hàng ở trên điện thoại của khách luôn ... Máy sẽ tự
điền số tiền, nội dung chuyển khoản, khách chỉ việc quét Face ID là xong."*
rồi chốt *"hệ thống sẽ tự chốt luôn"*.

Bảng Thanh toán của trang gọi món tại bàn có thêm cách "Chuyển khoản ngay":
  - thong_tin: số tiền của hoá đơn tạm tính của bàn, tài khoản nhận (tài khoản
    ảo của điểm bán, như mã QR thu ngân đưa), nội dung là MÃ BILL, ảnh VietQR
    dựng tại máy chủ và đường mở từng app ngân hàng (pt_ck.link_app).
  - trang_thai: trang hỏi lại vài giây một lần; bill còn tạm tính thì thử tự
    chốt (tu_chot_ck.thu_chot, lưới an toàn khi hàng đợi webhook chậm).

v1369 (anh Việt 01/01/2027): "Xin tính tiền" trên trang bàn mở thẳng bảng này,
gọi nhân viên chỉ là lựa chọn phụ. Nên thong_tin trả thêm món trên hoá đơn để
khách xem thay tờ tạm tính in, và khách tự khai đủ thông tin hoá đơn công ty.
Cửa nhận theo BÀN, không theo máy đã gọi món: máy thứ hai của bàn, hay bàn do
quầy nhập món, vẫn tự trả được.

Không lộ mã hoá đơn nội bộ (HDB-...): trang chỉ biết mã bill in trên tờ tạm
tính, cũng là nội dung chuyển khoản.
"""

import re

import frappe
from frappe.utils import cint, flt

try:
	from frappe.rate_limiter import rate_limit
except ImportError:  # Frappe giả của bộ kiểm tầng khung
	def rate_limit(**_kw):
		return lambda f: f

from vagabond import ma_bill, pt_ck

SI = "Sales Invoice"
RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ------------------------------------------------------------------ THUẦN


def noi_dung_ck(ma, diem, rieng):
	"""Nội dung chuyển khoản của một bill. CÙNG LUẬT với posNoiDungCk của màn
	tính tiền (09-tinh-tien-quay.js): tài khoản riêng của điểm, hay mã đã mang
	tiền tố điểm, thì chỉ mã bill; mã cũ VGB trên tài khoản chung thì kèm mã
	điểm ở đầu. THUẦN."""
	b = str(ma or "").strip().upper()
	if rieng or not b:
		return b
	tt, _ = ma_bill.tach_tien_to(b)
	if tt and tt != ma_bill.TIEN_TO_CU:
		return b
	d = str(diem or "").strip().upper()
	return (d + " " + b) if d else b


def ds_app(tk, tien, noi_dung, ma_nh):
	"""Các nút mở app ngân hàng cho trang khách. THUẦN. Bỏ nút không dựng
	được đường dẫn (thiếu số tài khoản hay mã ngân hàng)."""
	ra = []
	for app, ten, tu_dien in pt_ck.APP_NGAN_HANG:
		link = pt_ck.link_app(app, (tk or {}).get("stk"), ma_nh, tien, noi_dung)
		if link:
			ra.append({"ma": app, "ten": ten, "tu_dien": tu_dien, "link": link})
	return ra


def app_theo_bin(bin_, stk, tien, noi_dung):
	"""v751 Nút mở app ngân hàng cho trang /tt từ BIN (hay mã, tên) ngân hàng của
	mã QR. THUẦN. Rỗng khi không biết ngân hàng: không đoán."""
	from vagabond.tai_khoan import ma_theo_ten_ngan_hang

	ma_nh = pt_ck.ma_nh_vietqr(ma_theo_ten_ngan_hang(bin_))
	if not ma_nh:
		return []
	return ds_app({"stk": stk}, tien, noi_dung, ma_nh)


def tt_cho_khach(b, ket_qua_chot=None):
	"""Trạng thái chuyển khoản gửi trang khách. THUẦN.

	b  dict bill: vgb_huy, vgb_tam_tinh, docstatus, vgb_pt_thanh_toan
	Trả "da_tra" (bill đã chốt bằng chuyển khoản, hay máy vừa tự chốt),
	"da_chot" (thu ngân chốt bằng cách khác), "huy", hoặc "cho"."""
	if cint(b.get("vgb_huy")) or cint(b.get("docstatus")) == 2:
		return "huy"
	if (ket_qua_chot or {}).get("ok"):
		return "da_tra"
	if cint(b.get("vgb_tam_tinh")) and cint(b.get("docstatus")) == 0:
		return "cho"
	return "da_tra" if pt_ck.la_ck(b.get("vgb_pt_thanh_toan")) else "da_chot"


def mon_cua_bill(items, tien):
	"""Các dòng món và số được giảm để khách xem trên điện thoại thay tờ tạm
	tính in. THUẦN. Trả (dòng [{ten, sl, tien}], giảm)."""
	from vagabond.uu_dai_ban import tong_dong

	ds = [{"ten": str(d.get("item_name") or d.get("item_code") or ""), "sl": flt(d.get("qty")),
		"tien": int(round(tong_dong([d])))} for d in items or []]
	return ds, max(0, sum(x["tien"] for x in ds) - int(round(flt(tien))))


def doc_hoa_don(hd, mail, ten, dia_chi, tra):
	"""Thông tin hoá đơn khách gõ thành bốn ô người mua của bill. THUẦN: `tra`
	là hàm tra mã số thuế. Trả (dict ô cần ghi, câu lỗi). Khách tự trả tiền thì
	thu ngân không còn hỏi tên công ty, nên có mã số thuế là phải đủ tên, địa chỉ."""
	from vagabond import hoa_don_vat as hv

	hd, mail = str(hd or "").strip()[:80], str(mail or "").strip()[:140]
	if RE_EMAIL.match(hd):
		hd, mail = "", mail or hd
	loi = hv.loi_email_hd(mail)
	if loi:
		return {}, loi
	mst, loi = hv.doc_mst(hd)
	if loi:
		return {}, loi
	ten, dia_chi = str(ten or "").strip()[:200], str(dia_chi or "").strip()[:300]
	o = {"vgb_xhd_email": mail} if mail else {}
	if not mst:
		return o, ""
	kq = (tra(mst) or {}) if tra else {}
	if kq.get("ok") and not kq.get("nghi_thieu"):
		ten, dia_chi = ten or kq.get("ten") or "", dia_chi or kq.get("dia_chi") or ""
	if hv.thieu_ten_rieng(ten) or not dia_chi:
		return {}, "Quý khách vui lòng điền đủ tên và địa chỉ công ty để xuất hoá đơn."
	o.update(vgb_xhd_mst=mst, vgb_xhd_ten=ten, vgb_xhd_dia_chi=hv.sach_dia_chi_xhd(dia_chi))
	return o, ""


O_CTY = ("vgb_xhd_mst", "vgb_xhd_ten", "vgb_xhd_dia_chi")
O_XHD = O_CTY + ("vgb_xhd_email",)
NHOM_XHD = {"cty": O_CTY, "mail": ("vgb_xhd_email",)}


def xep_hoa_don(cu, moi, khach_ghi, xoa=(), ten_mac_dinh=""):
	"""Khách gửi thông tin hoá đơn thì bill đổi ô nào. THUẦN. Trả (các ô cần ghi,
	các ô là của khách sau lượt này); (None, ...) là không được.

	Xét riêng hai nhóm: công ty và email. Nhóm còn trống thì khách ghi được.
	Nhóm đã có thì khách chỉ sửa, chỉ xoá khi MỌI ô đang đúng như khách đã ghi;
	ô thu ngân nhập hay sửa lại không bao giờ thành của khách. `xoa` là nhóm
	khách chủ động bỏ, khác với nhóm khách không gửi."""
	khach_ghi, ghi, cua_khach = khach_ghi or {}, {}, {}

	def gia(d, o):
		v = str(d.get(o) or "").strip()
		return "" if o == "vgb_xhd_ten" and v == ten_mac_dinh else v

	for nhom, o_nhom in NHOM_XHD.items():
		cua = all(o in khach_ghi and gia(cu, o) == gia(khach_ghi, o) for o in o_nhom)
		trong = not any(gia(cu, o) for o in o_nhom)
		can = {o: moi.get(o) or "" for o in o_nhom} if any(moi.get(o) for o in o_nhom) else None
		if can is None and nhom in xoa and not trong:
			if not cua and not moi:
				return None, khach_ghi
			if cua:
				ghi.update({o: ten_mac_dinh if o == "vgb_xhd_ten" else "" for o in o_nhom})
			continue
		if can and any(gia(cu, o) != gia(can, o) for o in o_nhom):
			if not (trong or cua):
				return None, khach_ghi
			ghi.update(can)
			cua = True
		if cua:
			cua_khach.update({o: ghi.get(o, cu.get(o)) for o in o_nhom})
	return ghi, cua_khach


# ------------------------------------------------------------ phần chạm hệ


def _bill_ban(d, n):
	from vagabond import uu_dai_ban

	return uu_dai_ban._hoa_don_ban(d, n)


def _ghi_hoa_don(si, hd, mail="", ten="", dia_chi="", xoa=""):
	"""Lưu thông tin hoá đơn khách gõ lên bill tạm tính. Trả (đã lưu, câu báo)."""
	from vagabond import api, ban_hang, uu_dai_ban

	xoa = [x for x in str(xoa or "").split(",") if x in NHOM_XHD]
	if not (str(hd or "").strip() or str(mail or "").strip() or xoa):
		return False, ""
	# Tra mã số thuế ra ngoài mạng TRƯỚC khi khoá bill.
	moi, loi = doc_hoa_don(hd, mail, ten, dia_chi, api.tra_mst)
	if loi or not (moi or xoa):
		return False, loi
	khoa = "ck_ban:khach_ghi_hd:" + si.name
	si = frappe.get_doc(SI, si.name, for_update=True)
	if si.docstatus != 0 or not cint(si.get("vgb_tam_tinh")):
		return False, "Hoá đơn của bàn đã tính xong. Quý khách báo nhân viên để ghi thông tin xuất hoá đơn."
	ghi, cua_khach = xep_hoa_don({o: si.get(o) for o in O_XHD}, moi, frappe.cache().get_value(khoa), xoa, ban_hang.XHD_MAC_DINH)
	if ghi is None:
		return False, "Hoá đơn của bàn đã có thông tin xuất hoá đơn. Cần đổi, quý khách báo nhân viên."
	if ghi:
		for o, gt in ghi.items():
			si.set(o, gt)
		with uu_dai_ban._luu_bang_quyen_he_thong():
			si.flags.ignore_permissions = True
			si.save(ignore_permissions=True)
	# Chỉ nhớ ô chính khách đã ghi, theo giá trị bill giữ sau khi lưu.
	frappe.cache().set_value(khoa, {o: si.get(o) for o in cua_khach}, expires_in_sec=43200)
	return True, ""


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(key="k", limit=60, seconds=600)
def thong_tin(diem=None, ban=None, k=None, hd="", mail="", ten="", dia_chi="", xoa=""):
	"""Thông tin để khách chuyển khoản hoá đơn tạm tính của bàn. Đếm lượt theo
	TỪNG BÀN (khoá k): cả tiệm dùng chung một wifi là chung một địa chỉ mạng.
	`xoa`: nhóm hoá đơn khách chủ động bỏ ("cty", "mail")."""
	from vagabond import goi_mon_ban, qr_chuyen_khoan, tai_khoan
	from vagabond import thanh_toan_nhieu as ttn

	d, n = goi_mon_ban._kiem_link(diem, ban, k)
	if not d:
		return {"ok": 0, "cau": "Link bàn không đúng, quý khách quét lại mã QR trên bàn."}
	si = _bill_ban(d, n)
	if not si:
		return {"ok": 0, "cau": "Bàn chưa có hoá đơn. Quý khách chờ quầy nhận món rồi chuyển khoản."}
	if ttn.dong_cua(si.name):
		return {"ok": 0, "cau": "Hoá đơn của bàn đang chia nhiều cách trả. Quý khách báo nhân viên để thanh toán."}
	tien = int(round(flt(si.grand_total)))
	ma = str(si.get("custom_pancake_display_id") or "").strip().upper()
	if tien <= 0 or not ma_bill.hop_le(ma):
		return {"ok": 0, "cau": "Hoá đơn chưa có số tiền. Quý khách báo nhân viên để thanh toán."}
	tk = tai_khoan.tk_cho(si.get("custom_nguon"), si.get("vgb_quay"))
	nd = noi_dung_ck(ma, si.get("vgb_quay"), cint(tk.get("rieng")))
	anh = qr_chuyen_khoan.anh_qr(tk, tien, nd)
	ma_nh = pt_ck.ma_nh_vietqr(tk.get("bank"))
	try:
		hd_luu, hd_cau = _ghi_hoa_don(si, hd, mail, ten, dia_chi, xoa)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ck_ban: lưu thông tin xuất hoá đơn lỗi")
		hd_luu, hd_cau = False, "Chưa lưu được thông tin hoá đơn. Quý khách thử lại hoặc báo nhân viên."
	mon, giam = mon_cua_bill(si.get("items"), tien)
	return {
		"ok": 1, "ma": ma, "tien": tien, "noi_dung": nd,
		"ngan_hang": tai_khoan._ten_ngan_hang(tk.get("bank")), "stk": tk.get("stk") or "",
		"chu_tk": tk.get("ten") or "", "anh": anh,
		"app": ds_app(tk, tien, nd, ma_nh), "mon": mon, "giam": giam,
		"hd_luu": cint(hd_luu), "hd_cau": hd_cau,
	}


@frappe.whitelist(allow_guest=True)
@rate_limit(key="k", limit=300, seconds=600)
def trang_thai(diem=None, ban=None, k=None, ma=None):
	"""Trang khách hỏi tiền đã về chưa. Bill còn tạm tính thì thử tự chốt."""
	from vagabond import goi_mon_ban, tu_chot_ck, uu_dai_ban

	d, n = goi_mon_ban._kiem_link(diem, ban, k)
	ma = str(ma or "").strip().upper()
	if not d or not ma_bill.hop_le(ma):
		return {"ok": 0}
	r = frappe.db.get_value(SI, {"custom_pancake_display_id": ma, "vgb_quay": d["ma"], "vgb_so_ban": str(n)},
		["name", "docstatus", "vgb_tam_tinh", "vgb_huy", "vgb_pt_thanh_toan"], as_dict=True)
	if not r:
		return {"ok": 0}
	kq = None
	if cint(r.get("vgb_tam_tinh")) and cint(r.get("docstatus")) == 0 and not cint(r.get("vgb_huy")):
		try:
			with uu_dai_ban._luu_bang_quyen_he_thong():
				kq = tu_chot_ck.thu_chot(r["name"])
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "ck_ban: tự chốt khi khách hỏi lỗi")
	tt = tt_cho_khach(r, kq)
	ra = {"ok": 1, "tt": tt}
	if tt == "cho":
		# Bàn gọi thêm món sau khi lấy mã: trang thấy số mới thì lấy mã mới.
		ra["tien"] = int(round(flt(frappe.db.get_value(SI, r["name"], "grand_total"))))
	return ra
