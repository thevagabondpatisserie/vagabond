# -*- coding: utf-8 -*-
"""Link gửi nhà in xin báo giá: supplier.thevagabondpatisserie.com/bao-gia-in/<mã>.

Anh Việt 29/12/2026: "làm tính năng để gửi cho bên nhà in, như kiểu là share ra một cái link rồi gửi vào Zalo.
Trong đó sẽ có brief, có chất liệu, có quy cách để cho họ báo giá."

  - Người làm brief, người giao, Thu mua bấm Gửi nhà in trên màn brief: máy tạo link và soạn sẵn lời nhắn.
  - Nhà in mở link không cần tài khoản: xem quy cách, tải file in, điền giá rồi gửi. Giá vào thẳng brief ở bước
    Chờ duyệt giá, Thu mua duyệt như báo giá ghi tay.
  - Trang CHỈ có các ô ở `cong_khai`: không giá cũ, không báo giá nhà khác, không mục đích in, không đơn khách,
    không tên người. Thêm ô vào trang là thêm vào đúng hàm đó.
  - Link sống HAN_NGAY ngày, tắt được bất kỳ lúc nào; việc in đóng lại (Không in) thì link cũng thôi mở.
  - Một link gửi được nhiều nhà in. Nhà in tự ghi tên nên tên đó KHÔNG được nối vào hồ sơ nhà cung cấp.
  - Cửa này không ghi sổ, không lập đơn. Trang đối chiếu công nợ (cong_ncc.py) vẫn phải đăng nhập như cũ.

Phần thuần, gồm danh sách ô công khai, ở trang_nha_in_thuan.py.
"""

import re

import frappe
from frappe.rate_limiter import rate_limit

from vagabond.trang_nha_in_thuan import (CAU_DOI, CAU_HET, CAU_SUA, CAU_TEP, DAI_MA, DUOI_XEM, DUONG, HAN_NGAY, TOI_DA_CHO, con_mo, cong_khai, dau_trang, dung_html,
	link, nhan_gia, tach_duong, ten_tep_an_toan, tep_in)


def _b():
	from vagabond import brief_thiet_ke
	return brief_thiet_ke


def _bay_gio():
	return _b()._bay_gio()


def tao(doc):
	"""dat_in.gui_nha_in gọi khi brief đã khoá. Link còn sống thì giữ nguyên mã và gia hạn; đã tắt, hết hạn thì mã mới."""
	from vagabond.link_ngan import BANG_CHU
	import secrets
	if not con_mo(doc.as_dict(), _bay_gio()):
		doc.link_ma = "".join(secrets.choice(BANG_CHU) for _ in range(DAI_MA))
	doc.link_het = frappe.utils.add_to_date(_bay_gio(), days=HAN_NGAY)


def cho_man(doc):
	"""Phần link trong khối Đặt in của màn brief."""
	d = doc.as_dict()
	return {"url": link(doc.link_ma), "het": str(doc.link_het)} if con_mo(d, _bay_gio()) else None


def _doc(ma, khoa=False):
	"""Brief của link còn mở, không thì None. khoa: khoá dòng rồi mới đọc để tắt link, duyệt giá cùng lúc không lọt."""
	if not tach_duong("/%s/%s" % (DUONG, ma)):
		return None
	b = _b()
	ten = frappe.db.get_value(b.DT, {"link_ma": ma}, "name")
	if not ten:
		return None
	doc = b._doc_khoa(ten) if khoa else frappe.get_doc(b.DT, ten)
	return doc if doc.link_ma == ma and con_mo(doc.as_dict(), _bay_gio()) else None


def _tep(ma, so):
	"""(nội dung, kiểu, tên, xem ngay được) của tệp thứ so trên trang; không có thì None."""
	doc = _doc(ma)
	ds = tep_in(doc.as_dict()) if doc else []
	if not 1 <= so <= len(ds) or not ds[so - 1].get("file_url"):
		return None
	b, r = _b(), ds[so - 1]
	f = frappe.db.get_value("File", {"file_url": r["file_url"], "attached_to_doctype": b.DT, "attached_to_name": doc.name}, "name")
	if not f:
		return None
	noi = frappe.get_doc("File", f).get_content(encodings=[])
	kieu = DUOI_XEM.get(b.duoi(r.get("ten_tep")))
	return noi, kieu or "application/octet-stream", ten_tep_an_toan(r.get("ten_tep")), bool(kieu)


def _loi(cau):
	return {"ok": 0, "cau": cau}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=3600)
def gui_gia(ma=None, khoa=None, ten_nha_in=None, so_luong=None, tong=None, ngay_giao=None, ghi_chu=None, ban=None):
	"""Nhà in gửi báo giá qua link. khoa do trang sinh một lần: bấm hai lần, mạng gửi lại vẫn một báo giá.
	ban là dấu của quy cách và file trên trang nhà in đang xem (dau_trang): giá theo bản cũ thì không nhận."""
	from vagabond import cong_ncc, dat_in
	if not cong_ncc._dung_mien():
		return _loi(CAU_HET)
	khoa = str(khoa or "")
	if not re.match(r"^[a-z0-9]{12,40}$", khoa):
		return _loi("Trang này đã cũ. Quý đơn vị vui lòng tải lại trang rồi gửi lại.")
	doc = _doc(str(ma or ""), khoa=True)
	if not doc:
		return _loi(CAU_HET)
	if any(r.khoa_gui == khoa for r in doc.bao_gia):
		return {"ok": 1}
	if dat_in.dang_sua_mau(doc.as_dict()):
		return _loi(CAU_SUA)
	if not nhan_gia(doc.as_dict()):
		return _loi("The Vagabond đã chọn xong báo giá cho yêu cầu này. Trân trọng cảm ơn Quý đơn vị.")
	if str(ban or "") != dau_trang(doc.as_dict()):
		return _loi(CAU_DOI)
	d, thieu = dat_in.chuan_gia({"ten_nha_in": ten_nha_in, "so_luong": so_luong, "tong": tong, "ngay_giao": ngay_giao, "ghi_chu": ghi_chu})
	if not d["ten_nha_in"]:
		return _loi("Vui lòng ghi tên nhà in.")
	if thieu:
		return _loi(thieu)
	if not d["so_luong"]:
		return _loi("Vui lòng ghi số lượng của mức giá này.")
	if len(doc.bao_gia) >= dat_in.TOI_DA_GIA or sum(1 for r in doc.bao_gia if r.tu_link and r.trang_thai == dat_in.BG_CHO) >= TOI_DA_CHO:
		return _loi("Yêu cầu này đã nhận đủ số báo giá. Quý đơn vị vui lòng gửi trực tiếp cho người đã gửi link.")
	noi, ten_goc = cong_ncc._tep_gui()
	if noi:
		tep, cau = _cat_tep(doc, noi, ten_goc)
		if cau:
			return _loi(cau)
		d.update(tep)
	dat_in.nhan_tu_link(doc, dict(d, khoa_gui=khoa))
	return {"ok": 1}


def _cat_tep(doc, noi, ten_goc):
	"""Cất tệp báo giá của nhà in vào brief đã khoá. Kiểu tệp đọc theo nội dung, không theo tên."""
	from vagabond import cong_ncc
	from vagabond import doi_chieu_ncc_thuan as t
	duoi = t.duoi_tep(noi) if len(noi) <= t.MAX_TEP else ""
	if duoi not in ("pdf", "jpg", "png") or (duoi != "pdf" and not cong_ncc._anh_doc_duoc(noi)):
		return None, CAU_TEP
	f = frappe.get_doc({"doctype": "File", "file_name": "bao-gia-%s-%d.%s" % (doc.name, len(doc.bao_gia) + 1, duoi), "content": noi, "is_private": 1,
		"attached_to_doctype": doc.doctype, "attached_to_name": doc.name})
	frappe.db.savepoint("vgb_gia_in")
	try:
		f.insert(ignore_permissions=True)
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		# Frappe đọc thử mọi PDF trước khi cất: tệp hỏng thì dừng. Tệp khác thì là lỗi hệ thống.
		if duoi != "pdf":
			raise
		frappe.db.rollback(save_point="vgb_gia_in")
		frappe.clear_messages()
		return None, "Tệp PDF này không mở được. Quý đơn vị vui lòng xuất lại PDF hoặc gửi ảnh chụp."
	goc = re.sub(r"[^\w .-]", "", str(ten_goc or "").rsplit(".", 1)[0]).strip(" .")[:60] or "bao-gia"
	return {"file_url": f.file_url, "ten_tep": "%s.%s" % (goc, duoi)}, ""


try:
	from frappe.website.page_renderers.base_renderer import BaseRenderer
except Exception:  # bộ kiểm khung không có Frappe
	BaseRenderer = object


class TrangNhaIn(BaseRenderer):
	"""Phát trang và tệp của link trên tên miền supplier. Đường khác, tên miền khác thì không đọc gì."""

	def __init__(self, path=None, http_status_code=None):
		self.path = str(path or "").strip("/ ")
		self.http_status_code = http_status_code or 200
		self.headers = None
		self.kq = None
		try:
			from vagabond.ten_mien import MIEN_NCC, _mien
			req = getattr(frappe.local, "request", None)
			if req and _mien(req.host) == MIEN_NCC:
				self.kq = tach_duong(req.path)
		except Exception:
			self.kq = None

	def can_render(self):
		return bool(self.kq)

	def render(self):
		from urllib.parse import quote

		from werkzeug.wrappers import Response
		ma, so = self.kq
		if so is not None:
			try:
				t = _tep(ma, so)
			except Exception:
				frappe.log_error(title="Link gửi nhà in: tệp", message=frappe.get_traceback())
				t = None
			if not t:
				return Response("", status=404)
			r = Response(t[0], mimetype=t[1])
			r.headers["Content-Disposition"] = "%s; filename*=UTF-8''%s" % ("inline" if t[3] else "attachment", quote(t[2]))
			r.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
			r.headers["Cache-Control"] = "private, max-age=600"
		else:
			try:
				doc = _doc(ma)
				x = cong_khai(doc.as_dict()) if doc else None
			except Exception:
				frappe.log_error(title="Link gửi nhà in", message=frappe.get_traceback())
				x = None
			r = Response(dung_html(x), mimetype="text/html", status=200 if x else 404)
			r.headers["Cache-Control"] = "no-store"
			r.headers["X-Frame-Options"] = "DENY"
		r.headers["X-Content-Type-Options"] = "nosniff"
		r.headers["X-Robots-Tag"] = "noindex, nofollow"
		r.headers["Referrer-Policy"] = "no-referrer"
		return r
