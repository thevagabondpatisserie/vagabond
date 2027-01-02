# -*- coding: utf-8 -*-
"""v1399 Mục "Cách nói với khách" trong màn Trợ lý trả lời khách (anh Việt 02/01/2027 chọn "Làm, có cả tải tài liệu").

Quản lý Sales, Giám đốc sửa từng ý ngay trên app, trợ lý dùng từ tin khách kế tiếp, không cần deploy. Mỗi lần lưu là
một bản mới trong Vagabond Cach Noi Khach nên quay lại bản nào cũng được. Tải Word, PDF lên thì máy đọc ở việc nền,
rút ý, NGƯỜI duyệt từng ý rồi mới dùng. Phần cấm (rượu, dị ứng, tiền, giảm giá, giục khách) nằm trong tệp skill,
không sửa được ở đây. Chưa lưu bản nào thì dùng ý gốc trong tệp."""

import json

import frappe
from frappe.utils import cint, now_datetime

from vagabond import cach_noi_thuan as C
from vagabond import hop_thu_khach as hop_thu
from vagabond import skill_tra_loi as SK
from vagabond import tro_ly_tu_lieu_thuan as T

DT = "Vagabond Cach Noi Khach"
BAN, TAI_LIEU = "Bản dùng", "Tài liệu"
DANG_DOC, CHO, XEM_XONG, LOI = "Đang đọc", "Chờ duyệt", "Đã xem", "Lỗi"
PHUT_TREO = 20
SO_LICH_SU, SO_TAI_LIEU = 30, 10
CAU_CU = "Có người vừa đổi Cách nói với khách. Màn đã tải bản mới, xem lại rồi sửa tiếp."


def _ma():
	return frappe.generate_hash(length=10)


def _goc():
	return [{"ma": "goc-%d" % i, "chu": c} for i, c in enumerate(SK.muc_d()[1], 1)]


def _doc_y(v):
	try:
		ds = json.loads(v or "[]")
	except ValueError:
		ds = []
	return [x for x in ds if isinstance(x, dict) and x.get("ma") and x.get("chu")] if isinstance(ds, list) else []


def _ban_moi(khoa=False):
	"""Bản đang dùng: số bản lớn nhất. khoa=True đọc có khoá để hai người lưu cùng lúc không đè nhau."""
	r = frappe.db.sql("select name, so, y, owner, creation from `tab%s` where loai = %%s order by so desc limit 1%s"
		% (DT, " for update" if khoa else ""), (BAN,), as_dict=True)
	return r[0] if r else None


def dang_dung():
	"""Danh sách chữ các ý cho skill_tra_loi.skill. None: chưa ai sửa, dùng ý gốc. Đọc lỗi cũng dùng ý gốc, để
	trợ lý không đứng vì phần này."""
	try:
		b = _ban_moi()
		return None if not b else [x["chu"] for x in _doc_y(b.y)]
	except Exception:
		frappe.log_error(title="Cách nói với khách: chưa đọc được, dùng ý gốc", message=frappe.get_traceback())
		return None


def _kiem_sua():
	hop_thu._kiem()
	if not hop_thu._co(hop_thu.VAI_CAI):
		frappe.throw("Chỉ giám đốc, quản lý Sales và quản trị hệ thống sửa được Cách nói với khách.", frappe.PermissionError)


def _ten_nguoi(ds):
	ds = list({x for x in ds if x})
	return {u.name: u.full_name or u.name for u in frappe.get_all("User", filters={"name": ["in", ds]}, fields=["name", "full_name"])} if ds else {}


def _tai_lieu():
	ds = frappe.get_all(DT, filters={"loai": TAI_LIEU}, fields=["name", "tep_ten", "trang_thai", "loi", "ghi_chu", "y", "creation"],
		order_by="creation desc", limit_page_length=SO_TAI_LIEU)
	# Tài liệu còn ý chưa duyệt không bao giờ rơi khỏi màn vì có tài liệu mới hơn.
	co = {x.name for x in ds}
	ds += [x for x in frappe.get_all(DT, filters={"loai": TAI_LIEU, "trang_thai": ["in", [CHO, DANG_DOC]]},
		fields=["name", "tep_ten", "trang_thai", "loi", "ghi_chu", "y", "creation"], order_by="creation desc", limit_page_length=0) if x.name not in co]
	return ds


@frappe.whitelist()
def xem():
	"""Mục Cách nói với khách: các ý đang dùng, tài liệu đang đọc và ý chờ duyệt."""
	hop_thu._kiem()
	b = _ban_moi()
	y = _doc_y(b.y) if b else _goc()
	ten = {x["ma"]: C.ten_y(x["chu"]) for x in y}
	tl = []
	for x in _tai_lieu():
		treo = x.trang_thai == DANG_DOC and (now_datetime() - frappe.utils.get_datetime(x.creation)).total_seconds() > PHUT_TREO * 60
		tl.append({"ten": x.name, "tep": x.tep_ten, "trang_thai": LOI if treo else x.trang_thai, "luc": str(x.creation), "ghi_chu": x.ghi_chu or "",
			"loi": "Máy đọc quá lâu. Tải lại tài liệu." if treo else (x.loi or ""),
			"y": [dict(p, thay_ten=ten.get(p.get("thay"), "")) for p in _doc_y(x.y) if not p.get("tt")] if x.trang_thai == CHO else []})
	return {"y": [dict(x, ten=C.ten_y(x["chu"])) for x in y], "ban": b.name if b else "", "goc": 0 if b else 1,
		"luc": str(b.creation) if b else "", "nguoi": _ten_nguoi([b.owner]).get(b.owner, "") if b else "",
		"tai_lieu": tl, "duoc_sua": 1 if hop_thu._co(hop_thu.VAI_CAI) else 0, "dai_y": C.DAI_Y}


def _ghi_ban(y, ghi_chu, b):
	so = (cint(b.so) if b else 0) + 1
	d = frappe.get_doc({"doctype": DT, "loai": BAN, "so": so, "khoa": "ban-%d" % so, "ghi_chu": ghi_chu[:300],
		"y": json.dumps([{"ma": x["ma"], "chu": x["chu"]} for x in y], ensure_ascii=False)})
	try:
		d.insert(ignore_permissions=True)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		frappe.throw(CAU_CU)
	return d


def _sach_ds(y):
	ds = json.loads(y) if isinstance(y, str) else y
	if not isinstance(ds, list):
		frappe.throw("Dữ liệu gửi lên không đúng, tải lại màn rồi thử lại.")
	ra, co = [], set()
	for x in ds:
		if not isinstance(x, dict):
			continue
		ma = str(x.get("ma") or "")[:20]
		if not ma or ma in co:
			ma = _ma()
		co.add(ma)
		ra.append({"ma": ma, "chu": T.che(C.sach(x.get("chu")))})
	return ra


def _dung_ban(ban):
	"""Khoá bản mới nhất, chặn lưu từ màn mở trước khi người khác sửa."""
	b = _ban_moi(khoa=True)
	if (b.name if b else "") != str(ban or ""):
		frappe.throw(CAU_CU)
	return b


@frappe.whitelist(methods=["POST"])
def luu(y=None, ban=None):
	"""Lưu cả danh sách ý thành bản mới, dùng từ tin khách kế tiếp. ban: bản mà màn đang hiện."""
	_kiem_sua()
	moi = _sach_ds(y)
	loi = C.kiem(moi)
	if loi:
		frappe.throw(loi)
	b = _dung_ban(ban)
	cu = _doc_y(b.y) if b else _goc()
	ghi = C.doi_gi(cu, moi)
	if ghi:
		_ghi_ban(moi, ghi, b)
		frappe.db.commit()
	co = {x["ma"]: x["chu"] for x in cu}
	return dict(xem(), doi=1 if ghi else 0, nhac=next((n for n in (C.nhac(x["chu"]) for x in moi if co.get(x["ma"]) != x["chu"]) if n), ""))


@frappe.whitelist()
def lich_su():
	"""Các bản đã dùng, mới trước, cuối cùng là bản gốc đi kèm app."""
	hop_thu._kiem()
	ds = frappe.get_all(DT, filters={"loai": BAN}, fields=["name", "so", "ghi_chu", "owner", "creation", "y"], order_by="so desc",
		limit_page_length=SO_LICH_SU)
	ten = _ten_nguoi([x.owner for x in ds])
	ra = [{"ten": x.name, "luc": str(x.creation), "nguoi": ten.get(x.owner, x.owner), "ghi_chu": x.ghi_chu or "", "y": [p["chu"] for p in _doc_y(x.y)],
		"dang": 1 if i == 0 else 0} for i, x in enumerate(ds)]
	return ra + [{"ten": "goc", "luc": "", "nguoi": "", "ghi_chu": "Bản gốc đi kèm app", "y": [x["chu"] for x in _goc()], "dang": 0 if ds else 1}]


@frappe.whitelist(methods=["POST"])
def ve_ban(ten=None, ban=None):
	"""Dùng lại một bản cũ: chép thành bản mới nhất, không xoá bản nào."""
	_kiem_sua()
	b = _dung_ban(ban)
	if ten == "goc":
		y, ghi = _goc(), "Dùng lại bản gốc đi kèm app"
	else:
		x = frappe.db.get_value(DT, {"name": str(ten or ""), "loai": BAN}, ["y", "creation"], as_dict=True)
		if not x:
			frappe.throw("Không thấy bản này. Tải lại màn rồi chọn lại.")
		y, ghi = _doc_y(x.y), "Dùng lại bản lúc %s" % frappe.utils.get_datetime(x.creation).strftime("%H:%M %d/%m/%Y")
	_ghi_ban(y, ghi, b)
	frappe.db.commit()
	return xem()


# ---------------------------------------------------------------- tài liệu

def _chu_pdf(b):
	from vagabond.ho_so_tt import _nap_pymupdf

	mu = _nap_pymupdf()
	if mu is None:
		frappe.throw("Máy chủ chưa đọc được PDF. Lưu tài liệu thành Word (.docx) rồi tải lại.")
	try:
		tl = mu.open(stream=b, filetype="pdf")
	except Exception:
		frappe.throw("Không mở được tệp PDF này. Mở thử trên máy rồi lưu lại.")
	try:
		if tl.needs_pass:
			frappe.throw("Tệp PDF có mật khẩu. Lưu bản không mật khẩu rồi tải lại.")
		ra, dai = [], 0
		for i, trang in enumerate(tl, 1):
			ra.append(trang.get_text())
			dai += len(ra[-1])
			if dai > C.TRAN_CHU:
				break
		return "\n\n".join(ra), (i if dai > C.TRAN_CHU and i < len(tl) else 0)
	finally:
		tl.close()


def chu_tai_lieu(ten, b):
	"""(chữ, câu ghi chú nếu chỉ đọc được phần đầu). Không đọc được thì ném câu nói rõ phải làm gì."""
	loi = C.loi_tep(ten, b)
	if loi:
		frappe.throw(loi)
	d, trang = C.duoi_tep(ten), 0
	if d == "pdf":
		chu, trang = _chu_pdf(b)
	elif d == "docx":
		from vagabond.bai_dang import chu_docx

		chu = None if C.docx_qua_lon(b) else chu_docx(b)
		if chu is None:
			frappe.throw("Không mở được tệp Word này. Mở thử trên máy rồi lưu lại thành .docx.")
	else:
		chu = b.decode("utf-8-sig", "replace")
	chu, cat = C.cat_chu(chu)
	if len(chu) < 200:
		frappe.throw("Tài liệu gần như không có chữ đọc được. Tệp chụp ảnh, quét giấy thì chép phần chữ vào Word rồi tải lại.")
	return chu, ("Tài liệu dài, máy đọc %s." % ("%d trang đầu" % trang if trang else "phần đầu")) if (cat or trang) else ""


@frappe.whitelist(methods=["POST"])
def tai_tai_lieu():
	"""Nút Tải tài liệu (tệp gửi kèm tên "tep"). Chỉ giữ phần chữ để máy đọc, không giữ tệp trên máy chủ."""
	_kiem_sua()
	f = frappe.request.files.get("tep") if getattr(frappe, "request", None) and frappe.request.files else None
	if not f:
		frappe.throw("Chưa chọn tài liệu.")
	return nhan_tai_lieu(f.filename or "", f.stream.read(C.TRAN_TEP + 1))


def nhan_tai_lieu(ten, b):
	from vagabond.bai_dang import ten_tep_sach

	chu, ghi = chu_tai_lieu(ten, b)
	d = frappe.get_doc({"doctype": DT, "loai": TAI_LIEU, "khoa": "tl-" + _ma(), "trang_thai": DANG_DOC, "tep_ten": ten_tep_sach(ten) or "Tài liệu",
		"chu_tep": T.che(chu), "ghi_chu": ghi, "y": "[]"})
	d.insert(ignore_permissions=True)
	frappe.db.commit()
	frappe.enqueue("vagabond.cach_noi.rut", queue="long", timeout=900, ten=d.name, enqueue_after_commit=True)
	return dict(xem(), ten=d.name)


def rut(ten):
	"""Việc nền: nhờ mô hình rút ý từ chữ của tài liệu. Ý chỉ nằm chờ duyệt, không tự vào trợ lý."""
	from vagabond import hop_thu_tro_ly as TLY
	from vagabond.lib import cfg

	d = frappe.get_doc(DT, ten)
	if d.trang_thai != DANG_DOC:
		return
	b = _ban_moi()
	y = _doc_y(b.y) if b else _goc()
	try:
		ds = C.doc_rut(TLY._goi(cfg(), C.LUAT_RUT_CACH_NOI, C.hoi_rut(y, d.chu_tep or ""), dai=4000, viec="rut_cach_noi", cho=240), y, _ma)
		if ds is None:
			raise ValueError("Mô hình trả sai định dạng")
		kq = {"trang_thai": CHO if ds else XEM_XONG, "y": json.dumps(ds, ensure_ascii=False), "loi": "", "chu_tep": ""}
		if not ds:
			kq["ghi_chu"] = ((d.ghi_chu or "") + " Không có ý nào mới hơn cách nói đang dùng.").strip()
	except TLY.AiTamDung as e:
		kq = {"trang_thai": LOI, "loi": e.ngan[:200]}
	except Exception:
		frappe.log_error(title="Cách nói với khách: đọc tài liệu lỗi", message=frappe.get_traceback())
		kq = {"trang_thai": LOI, "loi": "Máy chưa đọc xong tài liệu. Tải lại, vẫn lỗi thì báo quản trị."}
	frappe.db.set_value(DT, ten, kq)
	frappe.db.commit()


@frappe.whitelist(methods=["POST"])
def xu_ly(ten=None, viec=None, ma=None, chu=None, ban=None):
	"""Duyệt hay bỏ ý rút từ tài liệu. ma: một mã, hoặc để trống là mọi ý còn lại. chu: chữ đã sửa (khi duyệt một ý)."""
	_kiem_sua()
	if viec not in ("duyet", "bo"):
		frappe.throw("Thao tác không hợp lệ.")
	b = _dung_ban(ban)
	r = frappe.db.sql("select name, tep_ten, trang_thai, y from `tab%s` where name = %%s and loai = %%s for update" % DT, (str(ten or ""), TAI_LIEU), as_dict=True)
	if not r or r[0].trang_thai != CHO:
		frappe.throw("Tài liệu này không còn ý chờ duyệt. Màn đã tải lại.")
	ds = _doc_y(r[0].y)
	chon = [x for x in ds if not x.get("tt") and (not ma or x["ma"] == ma)]
	if not chon:
		frappe.throw("Ý này đã được xử lý rồi. Màn đã tải lại.")
	if viec == "duyet":
		if ma and chu is not None:
			chon[0]["chu"] = T.che(C.sach(chu))
		cu = _doc_y(b.y) if b else _goc()
		moi = C.ap(cu, chon)
		loi = C.kiem(moi)
		if loi:
			frappe.throw(loi)
		_ghi_ban(moi, "Từ tài liệu %s. %s" % (r[0].tep_ten, C.doi_gi(cu, moi)), b)
	for x in chon:
		x["tt"] = viec
	frappe.db.set_value(DT, r[0].name, {"y": json.dumps(ds, ensure_ascii=False), "trang_thai": CHO if any(not x.get("tt") for x in ds) else XEM_XONG})
	frappe.db.commit()
	return xem()
