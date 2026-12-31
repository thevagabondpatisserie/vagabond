# -*- coding: utf-8 -*-
"""v1288 Video của brief quay: nộp thẳng vào app, xem và góp ý theo giây, tự xoá (anh Việt 31/12/2026).

Anh Việt: "Nếu mà Vũ xuất luôn video rồi gửi lên đây cho anh duyệt thì có được hay không? ... chắc phải tầm 50 MB là tối đa.
Và cài đặt cho xóa nhanh để đỡ đầy bộ nhớ của phần mềm."

  - Tệp nặng hơn trần một yêu cầu của Frappe (25 MB) nên điện thoại gửi từng khúc. Khúc nằm ở tệp tạm ngoài private/files
    (không vào bản sao lưu), đủ byte mới thành File riêng tư. Rớt mạng thì hỏi lại đã nhận tới đâu rồi gửi tiếp.
  - Ai xem được brief thì xem được video, như mọi tệp khác của brief.
  - Mỗi đêm don_dem xoá video hết việc. Dòng bản nộp và góp ý ở lại, chỉ bỏ tệp. Người quay giữ bản gốc.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import hashlib
import os
import time

MB = 1024 * 1024
TRAN_MB = 50
TRAN = TRAN_MB * MB
TRAN_KHUC = 8 * MB
TOI_DA_VIDEO = 3
# Video của mọi brief cộng lại. Đầy ổ đĩa thì cả site dừng, nên chặn riêng phần này sớm.
TRAN_KHO = 4 * 1024 * MB
GIU_SAU_DUYET = 7
GIU_BO_DO = 30
GIO_TAM = 24
DUOI_VIDEO = ("mp4", "mov")
DAU = "video-brief-"


def la_video(ten):
	"""THUẦN: tên tệp là video app phát được."""
	return str(ten or "").lower().rsplit(".", 1)[-1] in DUOI_VIDEO if "." in str(ten or "") else False


def hen_xoa(tt, duyet_luc):
	"""THUẦN: ngày video của brief đã duyệt tự xoá (date), chưa duyệt thì None."""
	from datetime import timedelta

	from vagabond import brief_thiet_ke as B
	n = B.ngay(duyet_luc)
	return n + timedelta(days=GIU_SAU_DUYET) if tt == B.TT_XONG and n else None


def can_xoa(d, tep, gop_y, bay_gio):
	"""THUẦN: mã các dòng tệp có video hết việc trên brief d.

	Đã duyệt hay đã huỷ quá GIU_SAU_DUYET ngày: xoá hết. Đang chờ duyệt: không bao giờ đụng bản đang chờ và bản ngay trước.
	Brief còn mở: giữ thêm mọi bản có góp ý chưa sửa, hoặc mới sửa ở bản đang chờ hay bản sắp nộp (dấu còn bỏ được), để mở lại
	đúng giây mà so (#1306). Bị bỏ dở ở tay người quay
	quá GIU_BO_DO ngày thì xoá hết. Video gốc nộp thêm sau khi duyệt có hạn riêng: GIU_SAU_DUYET ngày từ lúc nộp."""
	from datetime import timedelta

	from vagabond import brief_thiet_ke as B
	co = [t for t in tep or [] if t.get("file_url") and int(t.get("vong") or 0) and la_video(t.get("ten_tep"))]
	tt, vong, hom = d.get("trang_thai"), int(d.get("vong") or 0), B.ngay(bay_gio)
	goc = [t["name"] for t in co if t.get("loai") == B.T_GOC and B.ngay(t.get("luc")) and hom >= hen_xoa(B.TT_XONG, t["luc"])]
	co = [t for t in co if t.get("loai") != B.T_GOC]
	moc, giu_ngay = B.ngay(d.get("doi_luc")), GIU_BO_DO
	if tt in (B.TT_XONG, B.TT_HUY):
		moc, giu_ngay = (B.ngay(d.get("duyet_luc")) if tt == B.TT_XONG else None) or moc, GIU_SAU_DUYET
	if tt not in (B.TT_DUYET, B.TT_GD) and moc and hom >= moc + timedelta(days=giu_ngay):
		return [t["name"] for t in co] + goc
	if tt in (B.TT_XONG, B.TT_HUY):
		return goc
	giu = {vong, vong - 1} | {int(g.get("vong") or 0) for g in gop_y or [] if not int(g.get("sua_vong") or 0) or int(g["sua_vong"]) >= vong}
	return [t["name"] for t in co if int(t["vong"]) not in giu] + goc


def url_xoa(tep, bo):
	"""THUẦN: đường dẫn được xoá khi bỏ các dòng `bo`. Nộp lại đúng video cũ thì Frappe cho hai bản dùng chung một đường dẫn, nên
	còn dòng nào giữ thì chưa xoá (Codex #1311); dòng cuối cùng bỏ đi thì xoá hết."""
	giu = {t.get("file_url") for t in tep or [] if t["name"] not in bo}
	return sorted({t["file_url"] for t in tep or [] if t["name"] in bo and t.get("file_url")} - giu)


def ghi_khuc(duong, vi_tri, b, tong):
	"""Nối một khúc vào tệp tạm. Trả (số byte đang có, đã nhận khúc này chưa). Khúc gửi lại hay tới lệch chỗ thì không ghi,
	chỉ báo đang có bao nhiêu để máy gửi tiếp từ đó. Khoá tệp nên hai lượt cùng khúc không nối hai lần."""
	import fcntl
	with open(duong, "ab") as f:
		fcntl.flock(f, fcntl.LOCK_EX)
		f.seek(0, os.SEEK_END)
		co = f.tell()
		if co != vi_tri or co + len(b) > tong:
			return co, False
		try:
			f.write(b)
			f.flush()
		except OSError:
			# Ghi dở (đầy đĩa): bỏ phần dở để lần sau nối đúng chỗ.
			f.truncate(co)
			raise
		return co + len(b), True


def don_tam(thu_muc, bay_gio=None):
	"""Xoá tệp tạm bỏ dở quá GIO_TAM giờ. Trả số tệp đã xoá."""
	so, moc = 0, (bay_gio or time.time()) - GIO_TAM * 3600
	if not os.path.isdir(thu_muc):
		return 0
	for t in os.listdir(thu_muc):
		p = os.path.join(thu_muc, t)
		try:
			if t.endswith(".khuc") and os.path.getmtime(p) < moc:
				os.remove(p)
				so += 1
		except OSError:
			pass
	return so


# ------------------------------------------------------------------ chạm hệ


def _thu_muc():
	import frappe
	p = frappe.get_site_path("private", "video_brief_tam")
	os.makedirs(p, exist_ok=True)
	return p


def _dang_giu():
	"""Số byte video của mọi brief đang nằm trên đĩa."""
	import frappe
	return int(frappe.db.sql("select coalesce(sum(file_size), 0) from `tabFile` where file_name like %s", (DAU + "%",))[0][0] or 0)


def tai_khuc(ma, khoa, vi_tri, tong, b):
	"""Nhận một khúc video cho brief `ma`. Trả {nhan} khi còn thiếu, thêm {ma, ten, url} khi đủ. Gọi lại với khúc trống là hỏi đã
	nhận tới đâu. Tệp chưa thuộc brief nào tới khi bấm Nộp (brief_thiet_ke._gan_tep kiểm đúng người tải)."""
	import re

	import frappe

	from vagabond import brief_thiet_ke as B
	from vagabond.tep_khach import doan
	if not isinstance(ma, str) or not frappe.db.exists(B.DT, ma):
		frappe.throw("Không thấy brief này.")
	doc = frappe.get_doc(B.DT, ma)
	q = B._quyen(doc)
	if doc.loai != B.L_VIDEO or not (q["nop"] or q["nop_goc"]):
		frappe.throw("Brief này không chờ bạn nộp video.", frappe.PermissionError)
	if not re.match(r"^[a-z0-9]{12,40}$", str(khoa or "")):
		frappe.throw("Lượt tải bị hỏng. Chọn lại video.")
	vi_tri, tong = frappe.utils.cint(vi_tri), frappe.utils.cint(tong)
	if tong <= 0 or vi_tri < 0:
		frappe.throw("Video trống. Chọn lại video.")
	if tong > TRAN:
		frappe.throw("Video nặng quá %d MB. Xuất lại 1080p rồi chọn lại, hoặc dán link." % TRAN_MB)
	dau = hashlib.sha256(("%s|%s|%s" % (frappe.session.user, ma, khoa)).encode()).hexdigest()
	o_xong = "vgb_video_brief:" + dau
	xong = frappe.cache.get_value(o_xong)
	if xong:
		# Khúc cuối đã nhận nhưng câu trả lời rớt giữa đường: trả lại đúng tệp đó, không tạo tệp thứ hai.
		return xong
	if len(b) > TRAN_KHUC:
		frappe.throw("Lượt tải bị hỏng. Chọn lại video.")
	duong = os.path.join(_thu_muc(), dau + ".khuc")
	if vi_tri == 0 and b:
		if doan(b)[0] != "video":
			frappe.throw("Tệp này không phải video MP4 hoặc MOV. Xuất lại dạng MP4 rồi chọn lại.")
		if _dang_giu() + tong > TRAN_KHO:
			frappe.throw("Chỗ chứa video đang đầy. Dán link video, hoặc duyệt bớt brief cũ để máy tự xoá.")
	nhan, _moi = ghi_khuc(duong, vi_tri, b, tong)
	if nhan < tong:
		return {"nhan": nhan}
	return _thanh_tep(doc, duong, tong, o_xong)


def _thanh_tep(doc, duong, tong, o_xong):
	"""Đủ byte thì thành File riêng tư, tên theo quy ước. Hai lượt cùng khúc cuối: chỉ lượt đầu tạo tệp."""
	import secrets

	import frappe
	from frappe.utils.synchronization import filelock

	from vagabond import brief_thiet_ke as B
	from vagabond.lo_chi import _bo_tran_tai_len
	from vagabond.tep_khach import doan
	with filelock("video_brief_" + os.path.basename(duong), timeout=60):
		xong = frappe.cache.get_value(o_xong)
		if xong:
			return xong
		with open(duong, "rb") as f:
			b = f.read()
		loai, duoi = doan(b)
		if len(b) != tong or loai != "video":
			os.remove(duong)
			frappe.throw("Video tải lên bị hỏng. Chọn lại video.")
		ban = "goc" if doc.trang_thai == B.TT_XONG else "ban-%d" % (int(doc.vong or 0) + 1)
		ten = "%s%s_%s_%s.%s" % (DAU, doc.name.lower(), ban, secrets.token_hex(4), duoi)
		f = frappe.get_doc({"doctype": "File", "file_name": ten, "content": b, "is_private": 1})
		_bo_tran_tai_len(f, tong)
		f.insert(ignore_permissions=True)
		frappe.db.commit()
		xong = {"nhan": tong, "ma": f.name, "ten": f.file_name, "url": f.file_url}
		frappe.cache.set_value(o_xong, xong, expires_in_sec=GIO_TAM * 3600)
		os.remove(duong)
		return xong


def _xoa_file(ten):
	import frappe
	if frappe.db.exists("File", ten):
		frappe.delete_doc("File", ten, ignore_permissions=True, force=True)


def don_dem(bay_gio=None, chi_ma=None, chi_tep=None):
	"""03:40 mỗi đêm: xoá video hết việc, video tải lên mà không nộp quá một ngày, khúc bỏ dở. Từng brief một, khoá dòng rồi mới
	đọc nên không giẫm lên người đang trả lại hay nộp. chi_ma, chi_tep: danh sách của ca kiểm, để ca không đụng tệp thật."""
	import frappe

	from vagabond import brief_thiet_ke as B
	bay_gio = bay_gio or frappe.utils.now_datetime()
	duoi = " or ".join("lower(t.ten_tep) like '%%." + x + "'" for x in DUOI_VIDEO)
	ds = frappe.db.sql("select distinct t.parent from `tabVagabond Brief Tep` t where t.parenttype = %s and coalesce(t.file_url, '') != '' and t.vong > 0 and (" + duoi + ")", (B.DT,))
	so = 0
	for (ma,) in ds:
		if chi_ma is not None and ma not in chi_ma:
			continue
		try:
			so += _don_brief(ma, bay_gio)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Dọn video brief %s" % ma, message=frappe.get_traceback())
	loc = {"file_name": ["like", DAU + "%"], "attached_to_name": ["is", "not set"], "creation": ["<", frappe.utils.add_to_date(bay_gio, hours=-GIO_TAM)]}
	for ten in frappe.get_all("File", filters=loc, pluck="name", limit_page_length=0):
		if chi_tep is None or ten in chi_tep:
			_xoa_file(ten)
			so += 1
	frappe.db.commit()
	if chi_ma is None:
		don_tam(_thu_muc())
	return so


def _don_brief(ma, bay_gio):
	import frappe

	from vagabond import brief_thiet_ke as B
	doc = B._doc_khoa(ma)
	bo = set(can_xoa(doc.as_dict(), [t.as_dict() for t in doc.tep], [g.as_dict() for g in doc.gop_y], bay_gio))
	for url in url_xoa([t.as_dict() for t in doc.tep], bo):
		for ten in frappe.get_all("File", filters={"attached_to_doctype": B.DT, "attached_to_name": ma, "file_url": url}, pluck="name"):
			_xoa_file(ten)
	for t in doc.tep:
		if t.name in bo:
			frappe.db.set_value("Vagabond Brief Tep", t.name, "file_url", "", update_modified=False)
	return len(bo)
