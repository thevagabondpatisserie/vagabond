"""v1060 Phần của Thu mua: nhà cung cấp trả lời đơn mua, báo lịch nghỉ trên Cổng nhà cung cấp.

Anh Việt chọn 25/12/2026. Mở rộng màn Đơn mua hàng đang có, không có màn mới.
- Nhà cung cấp trả lời thì đơn mua KHÔNG tự đổi. Thu mua đồng ý ngày giao thì ghi hẹn lại qua don_mua_cho.hen_lai;
  thiếu món thì Thu mua tự quyết bằng nút Huỷ phần chưa giao sẵn có.
- Lịch nghỉ chỉ nhắc khi ghi sổ đơn mới, không chặn.
"""
import json

import frappe
from frappe.utils import cint, now_datetime, nowdate

from vagabond import cong_ncc_muc_thuan as m
from vagabond import don_mua_cho

DT = "Vagabond Tra Loi Don Mua"
DT_CONG = "Vagabond Cong NCC"
COT = ["name", "don", "ncc", "cong_ty", "loai", "dau", "ngay", "mon", "ghi_chu", "ten_nguoi", "email", "luc", "trang_thai", "phan_hoi", "xu_luc"]


def luu(doc, them=False):
	doc.flags.vgb_cong_ncc = True
	return doc.insert(ignore_permissions=True) if them else doc.save(ignore_permissions=True)


def moi_nhat(cac_don):
	"""{đơn: câu trả lời mới nhất}. Câu bị thay bằng câu sau thì bỏ."""
	ra = {}
	for r in frappe.get_all(DT, filters={"don": ["in", list(cac_don) or [""]], "trang_thai": ["!=", m.DA_THAY]}, fields=COT, order_by="luc asc, creation asc", limit_page_length=0):
		ra[r.don] = r
	return ra


def hien(r):
	"""Câu trả lời cho màn, không lộ mã nội bộ."""
	if not r:
		return None
	mon = json.loads(r.mon or "[]")
	return {"ma": r.name, "loai": r.loai, "ngay": str(r.ngay or ""), "mon": mon, "cau": m.cau_tra_loi(r.loai, r.ngay, mon), "ghi_chu": r.ghi_chu or "", "ten_nguoi": r.ten_nguoi or "",
		"luc": str(r.luc or "")[:16], "trang_thai": r.trang_thai, "phan_hoi": r.phan_hoi or "", "xu_luc": str(r.xu_luc or "")[:16]}


def don_cho_xu(cac_don):
	return {k for k, r in moi_nhat(cac_don).items() if r.trang_thai == m.CHO_TM}


def lich_nghi(ncc, cong_ty):
	"""Kỳ nghỉ đang có hiệu lực (chưa qua) của nhà cung cấp, None nếu không có."""
	r = frappe.db.get_value(DT_CONG, {"ncc": ncc, "cong_ty": cong_ty}, ["nghi_tu", "nghi_den", "nghi_chot", "nghi_ghi", "nghi_luc", "nghi_nguoi"], as_dict=True)
	if not r or not r.nghi_den or str(r.nghi_den) < nowdate():
		return None
	return {"tu": str(r.nghi_tu), "den": str(r.nghi_den), "chot": str(r.nghi_chot or ""), "ghi": r.nghi_ghi or "", "luc": str(r.nghi_luc or "")[:16], "nguoi": r.nghi_nguoi or ""}


def bao(tieu, ncc, dong, khoa, don="", nguoi=""):
	"""Tin Zalo cho Thu mua. Có đơn thì gửi riêng người lập đơn, link mở thẳng đơn đó."""
	from vagabond import kenh_zalo
	from vagabond.nhan_su import link_app
	ten = frappe.db.get_value("Supplier", ncc, "supplier_name") or ncc
	kenh_zalo.bao("viec", "cong_no", "%s: %s" % (tieu, ten), dong, link="%s/don-mua-hang%s" % (link_app(), "?mo=" + don if don else ""), khoa=khoa, nguoi="Thu mua",
		nguon=don or ncc, ma_tin="tm_ncc_don_mua", nguoi_giu=[[nguoi]] if nguoi else None)


@frappe.whitelist(methods=["POST"])
def xu(ma=None, dong_y=1, phan_hoi=""):
	"""Thu mua đồng ý hoặc không đồng ý với đề nghị của nhà cung cấp trên đơn mua."""
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua
	chan_neu_khong_thu_mua("trả lời nhà cung cấp về đơn mua")
	don = frappe.db.get_value(DT, ma or "", "don")
	if not don:
		frappe.throw("Không thấy câu trả lời này. Tải lại màn.")
	don_mua_cho._khoa_don(don)  # khoá đơn trước, câu trả lời sau: cùng thứ tự với lúc nhà cung cấp gửi
	d = frappe.get_doc(DT, ma, for_update=True)
	if d.trang_thai != m.CHO_TM:
		frappe.throw("Câu trả lời này đã được xử lý hoặc nhà cung cấp vừa gửi câu mới. Tải lại màn.")
	dong_y, phan_hoi = cint(dong_y), str(phan_hoi or "").strip()[:500]
	if not dong_y and not phan_hoi:
		frappe.throw("Ghi lý do để nhà cung cấp biết phải làm gì.")
	d.update({"trang_thai": m.DONG_Y if dong_y else m.KHONG, "phan_hoi": phan_hoi, "nguoi_xu": frappe.session.user, "xu_luc": now_datetime()})
	luu(d)
	cau = m.cau_tra_loi(d.loai, d.ngay, json.loads(d.mon or "[]"))
	po = frappe.get_doc("Purchase Order", don)
	po.add_comment("Comment", frappe.utils.escape_html("%s với nhà cung cấp: %s.%s" % (d.trang_thai, cau, " " + phan_hoi if phan_hoi else "")))
	if d.email:
		_thu_ket_qua(d, cau)
	if dong_y and d.loai == m.NGAY:
		don_mua_cho.hen_lai(don, str(d.ngay), "nhà cung cấp %s đề nghị trên Cổng nhà cung cấp" % (d.ten_nguoi or ""))
	return {"ok": 1, "trang_thai": d.trang_thai}


def _thu_ket_qua(d, cau):
	from vagabond import thu_khung as k
	from vagabond.ten_mien import MIEN_NCC
	ten = frappe.db.get_value("Supplier", d.ncc, "supplier_name") or "quý công ty"
	kq = "đồng ý" if d.trang_thai == m.DONG_Y else "chưa đồng ý"
	tieu = "Đơn mua %s: The Vagabond %s" % (d.don, kq)
	than = k.doan("Kính gửi <b>%s</b>," % k.h(ten)) + k.doan("Quý công ty đã báo về đơn mua <b>%s</b>: %s." % (k.h(d.don), k.h(cau))) + k.doan("The Vagabond <b>%s</b> với đề nghị này." % kq)
	if d.phan_hoi:
		than += k.o_kem("<b>Bộ phận Thu mua trả lời:</b><br>" + k.h(d.phan_hoi).replace("\n", "<br>"))
	than += k.nut("https://%s/" % MIEN_NCC, "Mở Cổng nhà cung cấp")
	frappe.sendmail(recipients=[d.email], subject="[THE VAGABOND] " + tieu, message=k.khung(tieu, than, chan="ncc", nhan="Đơn mua hàng", banner="doi_chieu_cong_no"),
		reference_doctype="Purchase Order", reference_name=d.don)


def nhac_nghi(doc, method=None):
	"""Hook Purchase Order before_submit: ngày giao rơi vào kỳ nghỉ, hoặc đã qua ngày nhận đơn cuối, thì nhắc. KHÔNG chặn."""
	try:
		n = lich_nghi(doc.supplier, doc.company)
		if not n:
			return
		vn = lambda x: "/".join(reversed(x.split("-")))
		if m.cham_nghi(doc.schedule_date, n["tu"], n["den"]):
			cau = "%s nghỉ từ %s đến hết %s, đúng ngày giao của đơn này. Gọi nhà cung cấp để chốt lại ngày giao." % (doc.supplier_name or doc.supplier, vn(n["tu"]), vn(n["den"]))
		elif n["chot"] and n["chot"] < nowdate() and nowdate() <= n["den"]:
			cau = "%s chỉ nhận đơn đến hết %s trước kỳ nghỉ (%s đến hết %s). Gọi nhà cung cấp để chắc đơn này được nhận." % (doc.supplier_name or doc.supplier, vn(n["chot"]), vn(n["tu"]), vn(n["den"]))
		else:
			return
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ncc_tra_loi: nhắc lịch nghỉ nhà cung cấp")
		return
	frappe.msgprint(frappe.utils.escape_html(cau), title="Nhà cung cấp nghỉ", indicator="orange")
