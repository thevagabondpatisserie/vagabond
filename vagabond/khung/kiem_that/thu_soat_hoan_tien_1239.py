"""v1239 ca TÍCH HỢP: soát phiếu hoàn tiền và tiền quẹt thẻ trong nút Chuyển lại tiền dư.

Hỏi điều bản giả không trả lời: câu lọc dòng máy cà thẻ, câu tìm chat theo số điện thoại, câu dò phiếu trùng có chạy
trên MariaDB thật không; ảnh đoạn chat có đính được vào phiếu không; soát có ghi sổ hay đổi phiếu không. Chứng từ, tên,
số trong ca là giả, mọi thứ lùi về điểm lưu (nen.py)."""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, now_datetime, today

from vagabond import hoan_tien, soat_hoan_tien
from vagabond import hop_thu_khach as H
from vagabond.doi_soat_vendor import DT_DONG
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon, _nen
from vagabond.khung.kiem_that.thu_tien_du_onepay_667 import _ngan_hang

SDT = "0900012399"
STK = "0011002200339"


def _luu(d, gui=0):
	d = frappe.get_doc(d)
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	if gui:
		d.flags.ignore_permissions = True
		d.submit()
		d.reload()
	return d


def _don(ma_the):
	ct, tk, _ = _nen()
	return _luu(dict(doctype="Sales Invoice", company=ct, currency="VND", conversion_rate=1,
		customer=frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name"),
		vgb_pt_thanh_toan="Thẻ - ShinhanBank", vgb_ma_tham_chieu=ma_the, remarks="Pancake #1239001 - Khách Thử Soát - " + SDT,
		items=[dict(item_code=_mon(tk), qty=1, rate=640000)]), gui=1)


def _dong_the(si, ma_the, tien, **doi):
	d = dict(doctype=DT_DONG, company=si.company, vendor="Shinhan POS", loai="ban", nhom="ban", ngay=today(), ma_tham_chieu=ma_the,
		ma_don=ma_the, tien_hang=tien, khoa="kiem-1239-" + frappe.generate_hash(length=10), trang_thai_khop="Lệch tiền", sales_invoice=si.name)
	return _luu(dict(d, **doi))


@ca("v1239 thật: quẹt thẻ dư 25.000 thì nút Chuyển lại tiền dư thấy đúng 25.000; dòng Đã thay, dòng máy đoán theo tiền không cộng; hoàn về thẻ rồi thì hết dư")
def _the():
	ma = frappe.generate_hash(length=6).upper()
	si = khong_nem("dựng đơn", lambda: _don(ma))
	if not si:
		return
	goc = flt(si.grand_total)
	khong_nem("dòng thẻ", lambda: _dong_the(si, ma, goc + 25000))
	khong_nem("dòng đã thay", lambda: _dong_the(si, ma, goc + 25000, trang_thai_khop="Đã thay"))
	khong_nem("dòng máy đoán", lambda: _dong_the(si, "KHACMA", goc, trang_thai_khop="Nối theo tiền"))
	with patch.object(frappe, "log_error", side_effect=AssertionError("đọc báo cáo thẻ hỏng")):
		t = khong_nem("xem tiền dư", lambda: hoan_tien.xem_tien_du(si.name)) or {}
		la("dư", (t.get("duoc"), flt(t.get("tran")), flt(t.get("da_nhan"))), (1, 25000.0, goc + 25000))
		la("form Hoàn tiền biết để nhắc", flt((khong_nem("tình trạng", lambda: hoan_tien.tinh_trang(si.name)) or {}).get("tien_du")), 25000.0)
		khong_nem("hoàn về thẻ, chưa nối", lambda: _dong_the(si, ma, -25000, loai="hoan", sales_invoice=None, trang_thai_khop="Chưa nối"))
		la("hết dư", (khong_nem("xem lại", lambda: hoan_tien.xem_tien_du(si.name)) or {}).get("duoc"), 0)


@ca("v1239 thật: một lần quẹt trả hai hoá đơn thì phần của hoá đơn kia không thành tiền dư")
def _hai_hd():
	ma = frappe.generate_hash(length=6).upper()
	a, b = khong_nem("đơn một", lambda: _don(ma)), khong_nem("đơn hai", lambda: _don(ma))
	if a and b:
		khong_nem("dòng thẻ", lambda: _dong_the(a, ma, flt(a.grand_total) + flt(b.grand_total)))
		la("không dư", (khong_nem("xem", lambda: hoan_tien.xem_tien_du(a.name)) or {}).get("duoc"), 0)


def _chat(kenh, tin, **doi):
	d = dict(doctype=H.DT_HT, kenh=kenh, ten_hien="Khách Thử Soát", sdt=SDT, khoa="kiem-1239-" + frappe.generate_hash(length=10),
		ma_khach_kenh="kiem1239" + frappe.generate_hash(length=6), tin_cuoi_luc=now_datetime())
	ht = _luu(dict(d, **doi))
	for i, (chieu, loai, chu) in enumerate(tin):
		_luu(dict(doctype=H.DT_TIN, hoi_thoai=ht.name, chieu=chieu, loai=loai, noi_dung=chu, luc=add_days(now_datetime(), -1).replace(minute=i, second=0),
			ma_tin="kiem-1239-" + frappe.generate_hash(length=12), trang_thai="Đã nhận" if chieu == "Vào" else "Đã gửi"))
	return ht


@ca("v1239 thật: phiếu tự tìm ra chat theo số điện thoại, đính ảnh đoạn chat một lần, báo nhầm nút; soát không ghi sổ, không đổi phiếu")
def _phieu():
	ma = frappe.generate_hash(length=6).upper()
	si, nh = khong_nem("đơn", lambda: _don(ma)), khong_nem("ngân hàng", _ngan_hang)
	if not (si and nh):
		return
	khong_nem("dòng thẻ", lambda: _dong_the(si, ma, flt(si.grand_total) + 25000))
	ht = khong_nem("chat", lambda: _chat("zalo", [("Vào", "Chữ", "Bánh giao mấy giờ"), ("Ra", "Chữ", "Dạ 10 giờ"), ("Vào", "Chữ", "hoàn tiền giúp mình phần thừa nhé"),
		("Vào", "Chữ", "stk %s chủ tk: KHACH THU SOAT" % STK), ("Ra", "Chữ", "Dạ hoàn 25.000 ạ")]))
	p = khong_nem("phiếu", lambda: _luu(dict(doctype=hoan_tien.DT, hoa_don=si.name, khach=si.customer, so_tien=25000, ly_do="Khac", dien_giai="Ca kiểm",
		trang_thai="Cho chi", ten_tk="KHACH THU SOAT", so_tk=STK, ngan_hang=nh, sdt=SDT)))
	if not (ht and p):
		return
	so = lambda: (frappe.db.count("GL Entry"), str(frappe.db.get_value(hoan_tien.DT, p.name, "modified")))
	truoc = so()
	with patch.object(frappe, "log_error", side_effect=AssertionError("soát hỏng")):
		r = (khong_nem("soát", lambda: soat_hoan_tien.mot(p.name)) or {}).get("row") or {}
		la("từng điểm", {d["ma"]: d["muc"] for d in r.get("dong") or []}, {"tien": "Dat", "loai": "Can xem", "chat": "Dat", "tk": "Dat", "trung": "Dat"})
		dung("đoạn chat có câu khách xin", any("hoàn tiền giúp mình" in x["chu"] for x in r.get("doan") or []))
		cau = khong_nem("lúc gửi", lambda: soat_hoan_tien.luc_gui(p.name)) or ""
		khong_nem("gọi lại", lambda: soat_hoan_tien.luc_gui(p.name))
		la("danh sách", (khong_nem("nhiều", lambda: soat_hoan_tien.nhieu(frappe.as_json([p.name]))) or {}).get("ds"), {p.name: {"muc": "Can xem", "cau": cau}})
	dung("câu báo", cau.startswith("Cần xem: chọn nhầm nút"))
	tep = frappe.get_all("File", filters={"attached_to_doctype": hoan_tien.DT, "attached_to_name": p.name}, fields=["name", "is_private", "file_size"])
	for f in tep:
		nen._DA_TAO.append(("File", f.name))
	la("một ảnh, riêng tư", [(f.is_private, f.file_size > 0) for f in tep], [(1, True)])
	la("sổ cái và phiếu đứng yên", so(), truoc)
	frappe.db.set_value(hoan_tien.DT, p.name, "trang_thai", "Da huy")
	la("phiếu đã từ chối thì không soát", khong_nem("soát lại", lambda: soat_hoan_tien.mot(p.name)), {"row": None})


@ca("v1239 thật: chat Zalo riêng của nhân viên không được nhắc tới, không chép vào phiếu")
def _rieng():
	si = khong_nem("đơn", lambda: _don(frappe.generate_hash(length=6).upper()))
	ht = khong_nem("chat riêng", lambda: _chat("zalo_rieng", [], chu_rieng=frappe.session.user))
	if si and ht:
		d = frappe._dict(sdt=SDT, khach=None, ma_don_pancake="")
		la("không thấy", khong_nem("tìm", lambda: soat_hoan_tien._hoi_thoai(d, si, {"sdt": SDT})), [])


@ca("v1239 thật: nhóm chat cùng hồ sơ khách không bị đọc; người chỉ xem không thấy, không tải được ảnh khung chat")
def _nhom_va_anh():
	from vagabond.khach_hang import la_khach_gop

	si, nh = khong_nem("đơn", lambda: _don(frappe.generate_hash(length=6).upper())), khong_nem("ngân hàng", _ngan_hang)
	if not (si and nh):
		return
	nhom = khong_nem("nhóm chat", lambda: _chat("zalo_cn", [("Vào", "Chữ", "hoàn tiền giúp mình nhé")], ma_khach_kenh="pzl_g_" + frappe.generate_hash(length=8),
		khach=None if la_khach_gop(si.customer) else si.customer))
	nguoi = khong_nem("chat khách", lambda: _chat("zalo", [("Vào", "Chữ", "hoàn tiền phần thừa giúp mình")], khach=None if la_khach_gop(si.customer) else si.customer))
	p = khong_nem("phiếu", lambda: _luu(dict(doctype=hoan_tien.DT, hoa_don=si.name, khach=si.customer, so_tien=25000, ly_do="Khac", dien_giai="Ca kiểm",
		trang_thai="Cho chi", ten_tk="KHACH THU SOAT", so_tk=STK, ngan_hang=nh, sdt=SDT)))
	if not (nhom and nguoi and p):
		return
	ht = khong_nem("tìm", lambda: soat_hoan_tien._hoi_thoai(p, si, {"sdt": SDT})) or []
	la("có khách, không nhóm", (nguoi.name in ht, nhom.name in ht), (True, False))
	khong_nem("đính ảnh", lambda: soat_hoan_tien.luc_gui(p.name))
	tep = frappe.get_all("File", filters={"attached_to_doctype": hoan_tien.DT, "attached_to_name": p.name}, pluck="name")
	for f in tep:
		nen._DA_TAO.append(("File", f))
	la("một ảnh", len(tep), 1)
	so = lambda ct: [x["tep"] for x in (khong_nem("chi tiết", lambda: hoan_tien._doc_chi_tiet(p.name, cong_ty=ct, chi_doc=bool(ct))) or {}).get("anh") or []]
	la("Kế toán thấy, người chỉ xem không", (so(None), so(si.company)), (tep, []))
	with patch.object(hoan_tien, "_cong_ty_doc", return_value=si.company):
		try:
			hoan_tien._tep_ht(p.name, tep[0])
			dung("người chỉ xem không tải được", False)
		except frappe.PermissionError:
			pass
