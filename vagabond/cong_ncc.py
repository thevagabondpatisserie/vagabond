"""v977 Cổng nhà cung cấp, mục đối chiếu công nợ: supplier.thevagabondpatisserie.com.

Anh Việt 22/12/2026: nhà cung cấp xem số, xác nhận hoặc báo lệch trên một trang web, số đồng bộ với app
ngay lúc đó, thay cho thư qua lại.

- v1060 (anh Việt 25/12/2026: "bắt buộc phải đăng nhập bằng mã thì mới vào được đúng công ty của họ"): link KHÔNG
  mở được số liệu nào, chỉ nhắc trang mở đúng kỳ sau khi đăng nhập. Muốn xem gì cũng phải có phiên đăng nhập.
- Phiên có được bằng email trên hồ sơ (hoặc email Kế toán đã duyệt) và mã 6 số. Mỗi phiên gắn cứng MỘT nhà cung cấp
  và MỘT công ty; máy chủ kiểm lại quyền ở từng lần gọi, nên đổi email trên hồ sơ là phiên cũ hết dùng ngay.
- Email khai ở hai nhà cung cấp khác mã số thuế thì không vào được cả hai, tới khi Kế toán duyệt.
- Chỉ nhận lượt gọi từ chính tên miền supplier.
- XÁC NHẬN công nợ thì phải có thêm mã gửi tới email, Zalo đã duyệt (xac_minh_ncc.py).
- Không có hàm nào ghi sổ. Xác nhận chỉ lưu lời xác nhận kèm bản chụp số lúc đó.
"""
import hashlib
import json
import os
import re

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import getdate, now_datetime, nowdate

from vagabond import doi_chieu_ncc as dc
from vagabond import doi_chieu_ncc_thuan as t
from vagabond import xac_minh_ncc as xm

RE_MA = re.compile(r"^([a-z0-9]{6,20})-([a-f0-9]{40})$")
LINK_SAI = {"ok": 0, "ly_do": "link_sai"}
KHONG_THAY = {"ok": 0, "ly_do": "khong_thay"}
PHIEN_NGAY = 7
CAU_VAO = "Nếu email này có trên hồ sơ nhà cung cấp, mã 6 số đã được gửi tới hộp thư. Mã dùng trong 10 phút."
CAU_TEP = "Chỉ nhận tệp PDF, ảnh JPG, PNG hoặc Excel (xlsx), tối đa 8 MB."
CAU_PDF = "Tệp PDF này không mở được. Xuất lại PDF, hoặc chụp ảnh rồi gửi."


def _dung_mien():
	"""Lượt gọi tới từ tên miền supplier. Trang khách, app, ERP không gọi được các hàm này."""
	from vagabond.ten_mien import MIEN_NCC, _mien
	req = getattr(getattr(frappe, "local", None), "request", None)
	return not req or _mien(req.host) == MIEN_NCC


def _khoa_phien(ma):
	return frappe.cache().make_key("vgb_ncc_phien:%s" % hashlib.sha256(str(ma).encode()).hexdigest())


def mo_phien(c, email):
	"""Mã phiên mới cho đúng một dòng cổng (một nhà cung cấp, một công ty). Máy chủ chỉ cất bản băm."""
	import secrets
	ma = "%s-%s" % (c.name, secrets.token_hex(20))
	frappe.cache().set(_khoa_phien(ma), json.dumps({"cong": c.name, "lan": int(c.lan_link or 0), "email": email}), ex=PHIEN_NGAY * 86400)
	return ma


def _cong(ma):
	"""Dòng cổng của phiên đăng nhập, None nếu mã sai, hết hạn, bị đăng xuất, hoặc email không còn quyền vào."""
	m = RE_MA.match(str(ma or ""))
	if not m or not _dung_mien():
		return None
	tho = frappe.cache().get(_khoa_phien(ma))
	p = json.loads(tho) if tho else None
	if not p or p["cong"] != m.group(1):
		return None
	c = frappe.db.get_value(dc.DT_CONG, p["cong"], ["name", "ncc", "cong_ty", "email", "lan_link"], as_dict=True)
	if not c or int(c.lan_link or 0) != p["lan"] or not _duoc_vao(p["email"], c):
		return None
	c.nguoi = p["email"]
	return c


def _duoc_vao(email, c):
	return any((x.ncc, x.cong_ty) == (c.ncc, c.cong_ty) for x in cac_cong_cua(email))


def _bb(c, bb, khoa=False):
	"""Bản đối chiếu ĐÚNG của nhà cung cấp và công ty này và đã được gửi, không thì None."""
	r = frappe.db.sql("select name from `tab%s` where name=%%s and ncc=%%s and cong_ty=%%s and trang_thai!=%%s%s" % (dc.DT, " for update" if khoa else ""),
		(str(bb or "")[:40], c.ncc, c.cong_ty, t.LAP))
	return frappe.get_doc(dc.DT, r[0][0], for_update=khoa) if r else None


def _chu(v, dai):
	return " ".join(str(v or "").split())[:dai]


def _tra(bb):
	"""Nội dung một kỳ cho trang. Đã xác nhận thì đúng bản lúc xác nhận."""
	xong = bb.trang_thai == t.XONG
	khoi = json.loads(bb.ban_chup or "[]") if xong else dc.so_mot(bb)
	hn = getdate(nowdate())
	return {"ma": bb.name, "ten_ky": t.doc_ky(bb.ky, bb.den_ngay)[2], "tu": str(bb.tu_ngay), "den": str(bb.den_ngay), "han": str(bb.han or ""), "tt": bb.trang_thai,
		"cong_ty": frappe.db.get_value("Company", bb.cong_ty, "company_name") or bb.cong_ty, "phan_hoi": bb.phan_hoi or "", "het_ky": int(t.het_ky(bb.den_ngay, hn)),
		"khoi": khoi, "dau": t.dau_so(khoi), "luc": str(now_datetime())[:16], "tra_loi_luc": str(bb.tra_loi_luc or "")[:16], "ten_nguoi": bb.ten_nguoi or "",
		"chuc_vu": bb.chuc_vu or "", "so_ncc": bb.so_ncc or "", "ghi_chu": bb.ghi_chu or "", "tep": [{"ten": f["ten"], "luc": f["luc"]} for f in dc._doc_tep(bb)]}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=300, seconds=600)
def du_lieu(ma=None, bb=None):
	"""Các kỳ đã gửi cho nhà cung cấp này và nội dung một kỳ. bb trống: kỳ mới nhất còn chờ trả lời."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	ds = frappe.get_all(dc.DT, filters={"ncc": c.ncc, "cong_ty": c.cong_ty, "trang_thai": ["!=", t.LAP]}, fields=["name", "ky", "den_ngay", "trang_thai"],
		order_by="den_ngay desc, creation desc", limit_page_length=0)
	if not ds:
		return {"ok": 1, "ten": frappe.db.get_value("Supplier", c.ncc, "supplier_name") or "", "bb": None, "ds": []}
	chon = next((r.name for r in ds if r.name == bb), None) or next((r.name for r in ds if r.trang_thai != t.XONG), ds[0].name)
	doc = _bb(c, chon)
	luc = now_datetime()
	frappe.db.set_value(dc.DT, chon, "xem_luc", luc, update_modified=False)
	frappe.db.set_value(dc.DT_CONG, c.name, "lan_cuoi", luc, update_modified=False)
	return {"ok": 1, "ten": frappe.db.get_value("Supplier", c.ncc, "supplier_name") or "", "kenh": xm.kenh_cua(c), "bb": _tra(doc),
		"ds": [{"ma": r.name, "ten": t.doc_ky(r.ky, r.den_ngay)[2], "tt": r.trang_thai} for r in ds]}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def gui_ma(ma=None, bb=None, dau=None, kenh=None):
	"""Gửi mã xác nhận tới email hoặc Zalo đã duyệt. Người bấm không tự chọn được địa chỉ nhận."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	doc = _bb(c, bb)
	if not doc:
		return KHONG_THAY
	if doc.trang_thai == t.XONG:
		return {"ok": 0, "ly_do": "da_xac_nhan", "bb": _tra(doc)}
	if not t.het_ky(doc.den_ngay, nowdate()):
		return {"ok": 0, "ly_do": "chua_het_ky"}
	if not dau or t.dau_so(dc.so_mot(doc)) != str(dau):
		return {"ok": 0, "ly_do": "so_doi", "bb": _tra(doc)}
	return xm.phat_ma(c.name, doc.name, str(dau), str(kenh or ""))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def xac_nhan(ma=None, bb=None, dau=None, ten_nguoi=None, chuc_vu=None, kenh=None, ma_so=None):
	"""Nhà cung cấp xác nhận đúng số đang thấy, bằng mã vừa nhận. Khoá dòng, đọc lại sổ, số vừa đổi thì không nhận."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	kd = xm.khoa_dong(c.name)
	doc = _bb(c, bb, khoa=True)
	if not doc:
		return KHONG_THAY
	if doc.trang_thai == t.XONG:
		return {"ok": 1, "bb": _tra(doc)}
	if not t.het_ky(doc.den_ngay, nowdate()):
		return {"ok": 0, "ly_do": "chua_het_ky"}
	ten = _chu(ten_nguoi, 100)
	if len(ten) < 2:
		return {"ok": 0, "ly_do": "thieu_ten"}
	khoi = dc.so_mot(doc)
	if not dau or t.dau_so(khoi) != str(dau):
		return {"ok": 0, "ly_do": "so_doi", "bb": _tra(doc)}
	ly = xm.doi_ma(kd, doc.name, str(dau), str(kenh or ""), ma_so)
	if ly:
		return {"ok": 0, "ly_do": ly}
	doc.update({"trang_thai": t.XONG, "tra_loi_luc": now_datetime(), "ten_nguoi": ten, "chuc_vu": _chu(chuc_vu, 100), "ban_chup": json.dumps(khoi, ensure_ascii=False)})
	doc.update(xm.dau_vet(kd, str(kenh)))
	dc.luu(doc)
	if not getattr(frappe.flags, "vagabond_kiem_that", False):
		frappe.enqueue("vagabond.xac_minh_ncc.gui_bien_nhan", queue="short", enqueue_after_commit=True, **xm.ban_xac_nhan(doc, kd))
	so = ", ".join(t.tien(k["cuoi"], k["tien_te"]) for k in khoi) or "0 đ"
	doc.add_comment("Comment", frappe.utils.escape_html("Nhà cung cấp xác nhận còn lại %s. Người xác nhận: %s. Mã gửi tới %s." % (so, ten, doc.xn_noi)))
	dc.bao_thu_mua(doc, "Nhà cung cấp đã xác nhận công nợ", ["Còn lại đến %s: %s" % (t.ngay_vn(doc.den_ngay), so), "Người xác nhận: %s" % ten],
		"ncc_dc_xong:%s:%s" % (doc.name, doc.so_lan_gui))
	return {"ok": 1, "bb": _tra(doc)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=10, seconds=600)
def khong_phai_toi(ma=None, bb=None):
	"""Nhà cung cấp nhận biên bản mà không phải họ bấm: mở lại thành Có lệch, báo cả Thu mua lẫn Kế toán đã duyệt người nhận mã."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	doc = _bb(c, bb, khoa=True)
	if not doc:
		return KHONG_THAY
	if doc.trang_thai != t.XONG:
		return {"ok": 1, "bb": _tra(doc)}
	vet = "%s Lần xác nhận bị báo: %s, lúc %s, mã gửi tới %s, địa chỉ mạng %s." % (xm.CAU_KHONG_PHAI, doc.ten_nguoi, str(doc.tra_loi_luc)[:16], doc.xn_noi or "", doc.xn_ip or "")
	doc.update({"trang_thai": t.LECH, "tra_loi_luc": now_datetime(), "ghi_chu": xm.CAU_KHONG_PHAI, "so_ncc": ""})
	dc.luu(doc)
	doc.add_comment("Comment", frappe.utils.escape_html(vet))
	nguoi = frappe.db.get_value(dc.DT_CONG, c.name, "xm_duyet")
	for i, u in enumerate([None] + ([nguoi] if nguoi else [])):  # cả nhóm Thu mua, và đúng Kế toán đã duyệt
		dc.bao_thu_mua(doc, "Báo động: nhà cung cấp nói không phải họ xác nhận", ["Gọi nhà cung cấp theo số trên hồ sơ, không theo số trong tin nhắn."],
			"ncc_dc_gia:%s:%s:%d" % (doc.name, doc.tra_loi_luc, i), giu=u)
	return {"ok": 1, "bb": _tra(doc)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def bao_lech(ma=None, bb=None, ten_nguoi=None, so_ncc=None, ghi_chu=None):
	"""Nhà cung cấp báo số của họ và chỗ lệch, kèm được một tệp (biên bản đối chiếu, bảng kê) trong cùng lần gửi. Báo lại
	nhiều lần được, lần sau thay lần trước, có vết. Tệp hỏng thì cả lần báo chưa ghi gì, để người gửi chọn lại tệp."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	doc = _bb(c, bb, khoa=True)
	if not doc:
		return KHONG_THAY
	if doc.trang_thai == t.XONG:
		return {"ok": 0, "ly_do": "da_xac_nhan", "bb": _tra(doc)}
	ten, ghi = _chu(ten_nguoi, 100), str(ghi_chu or "").strip()[:2000]
	so = t.doc_so(so_ncc)
	if str(so_ncc or "").strip() and so is None:
		return {"ok": 0, "ly_do": "so_sai"}
	if len(ten) < 2:
		return {"ok": 0, "ly_do": "thieu_ten"}
	b, ten_goc = _tep_gui()
	if so is None and len(ghi) < 5 and not ten_goc:
		return {"ok": 0, "ly_do": "thieu_lech"}
	tep = ""
	if ten_goc:
		tep, loi = _cat_tep(doc, b, ten_goc)
		if loi:
			return loi
	doc.update({"trang_thai": t.LECH, "tra_loi_luc": now_datetime(), "ten_nguoi": ten, "so_ncc": "" if so is None else str(so), "ghi_chu": ghi})
	dc.luu(doc)
	dong = ["Số của họ: %s" % t.tien(so)] if so is not None else []
	dong += [ghi[:200]] if ghi else []
	dong += ["Tệp kèm: %s" % tep] if tep else []
	doc.add_comment("Comment", frappe.utils.escape_html("Nhà cung cấp báo lệch. Người báo: %s. %s" % (ten, " ".join(dong))))
	dc.bao_thu_mua(doc, "Nhà cung cấp báo lệch công nợ", dong + ["Người báo: %s" % ten], "ncc_dc_lech:%s:%s" % (doc.name, doc.tra_loi_luc))
	return {"ok": 1, "bb": _tra(doc)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def nop_tep(ma=None, bb=None):
	"""Bảng kê hoặc biên bản đã ký, đóng dấu. Tệp riêng tư, chỉ Thu mua, Kế toán tải được trong app."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	return _nhan_tep(c, bb, *_tep_gui())


def _tep_gui():
	"""(nội dung, tên) của tệp đi kèm lần gọi này. Không kèm tệp thì (b"", "")."""
	f = frappe.request.files.get("tep") if getattr(frappe, "request", None) else None
	return (f.stream.read(t.MAX_TEP + 1), f.filename or "tep") if f else (b"", "")


def _nhan_tep(c, bb, b, ten_goc):
	doc = _bb(c, bb, khoa=True)
	if not doc:
		return KHONG_THAY
	ten, loi = _cat_tep(doc, b, ten_goc)
	if loi:
		return loi
	dc.luu(doc)
	dc.bao_thu_mua(doc, "Nhà cung cấp gửi tệp đối chiếu", [ten], "ncc_dc_tep:%s:%d" % (doc.name, len(dc._doc_tep(doc))))
	return {"ok": 1, "bb": _tra(doc)}


def _cat_tep(doc, b, ten_goc):
	"""Kiểm rồi cất một tệp vào biên bản ĐÃ KHOÁ, người gọi tự lưu doc. Trả (tên tệp, None), hỏng thì ("", câu trả lời)."""
	duoi = t.duoi_tep(b) if len(b) <= t.MAX_TEP else ""
	if duoi in ("jpg", "png") and not _anh_doc_duoc(b):
		duoi = ""
	if not duoi:
		return "", {"ok": 0, "ly_do": "tep_sai", "cau": CAU_TEP}
	ds = dc._doc_tep(doc)
	if len(ds) >= t.SO_TEP:
		return "", {"ok": 0, "ly_do": "du_tep", "cau": "Đã đủ %d tệp cho kỳ này. Gửi thêm qua email cho bộ phận Thu mua." % t.SO_TEP}
	ten = (re.sub(r"[^\w .-]", "", str(ten_goc or "").rsplit(".", 1)[0]).strip(" .")[:60] or "tep-%d" % (len(ds) + 1)) + "." + duoi
	f = frappe.get_doc({"doctype": "File", "file_name": "doi-chieu-%s-%d.%s" % (doc.name, len(ds) + 1, duoi), "content": b, "is_private": 1,
		"attached_to_doctype": dc.DT, "attached_to_name": doc.name, "attached_to_field": "tep"})
	frappe.db.savepoint("vgb_ncc_tep")
	try:
		f.insert(ignore_permissions=True)
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		# Frappe đọc thử mọi PDF trước khi cất: tệp hỏng hoặc có mã chạy ngầm thì nó dừng. Tệp khác thì là lỗi hệ thống.
		if duoi != "pdf":
			raise
		frappe.db.rollback(save_point="vgb_ncc_tep")
		frappe.clear_messages()
		return "", {"ok": 0, "ly_do": "tep_sai", "cau": CAU_PDF}
	doc.tep = json.dumps(ds + [{"ma": f.name, "ten": ten, "luc": str(now_datetime())[:16]}], ensure_ascii=False)
	return ten, None


def _anh_doc_duoc(b):
	from io import BytesIO

	from PIL import Image
	try:
		with Image.open(BytesIO(b)) as a:
			if a.width * a.height > 60000000:
				return False
			a.verify()
		return True
	except Exception:
		return False


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def tai_bien_ban(ma=None, bb=None):
	"""Biên bản PDF để in, ký, đóng dấu."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	doc = _bb(c, bb)
	if not doc:
		return KHONG_THAY
	import base64
	ten, noi = dc.bien_ban_pdf(doc)
	return {"ok": 1, "ten": ten, "tep": base64.b64encode(noi).decode()}


# ------------------------------------------------------------- đăng nhập bằng email và mã 6 số

def _khoa_vao(viec, email):
	return "vgb_ncc_vao:%s:%s" % (viec, email)


def _dem_vao(viec, email, giay):
	"""Cộng một rồi trả số mới. Redis cộng nguyên tử nên bấm dồn cùng lúc vẫn đếm đủ."""
	r = frappe.cache()
	k = r.make_key(_khoa_vao(viec, email))
	n = int(r.incrby(k, 1))
	if n == 1 or r.ttl(k) < 0:  # lượt đầu đứt giữa chừng thì lượt sau đặt hạn bù, không khoá email mãi
		r.expire(k, giay)
	return n


def _bam_vao(email, ma):
	from vagabond.dang_nhap import _bam
	return _bam("vao-ncc:%s:%s" % (email, ma))


def _khoa_ma(email, bam):
	return frappe.cache().make_key(_khoa_vao("ma", "%s:%s" % (email, bam)))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=12, seconds=600)
def gui_ma_vao(email=None):
	"""Đăng nhập bước 1: gửi mã 6 số về email. Tra và gửi đều chạy nền, luôn trả cùng một câu, nên không dò được ai là nhà cung cấp."""
	from vagabond.trang_doi_tac_ns import chuan_email
	e = chuan_email(email) if _dung_mien() else ""
	if e and not getattr(frappe.flags, "vagabond_kiem_that", False):
		frappe.enqueue("vagabond.cong_ncc.phat_ma_vao", queue="short", email=e, enqueue_after_commit=True)
	return {"ok": 1, "cau": CAU_VAO}


def phat_ma_vao(email):
	"""Email có cổng để vào thì sinh mã, cất bản băm, gửi thư. Tối đa MA_MOI_30_PHUT mã mỗi 30 phút. Mã mới thay mã cũ."""
	import secrets
	ds = cac_cong_cua(email)
	if not ds or _dem_vao("dem", email, 1800) > xm.MA_MOI_30_PHUT:
		return 0
	ma = "".join(secrets.choice("0123456789") for _ in range(6))
	r = frappe.cache()
	moi, giu, giay = _bam_vao(email, ma), r.make_key(_khoa_vao("giu", email)), xm.MA_SONG_PHUT * 60
	r.delete(r.make_key(_khoa_vao("sai", email)))
	# Mỗi mã một khoá riêng. Đổi chỗ giữ bằng một lệnh nên hai lượt xin cùng lúc cũng chỉ còn một mã sống.
	r.set(_khoa_ma(email, moi), "1", ex=giay)
	cu = r.getset(giu, moi)
	r.expire(giu, giay)
	if cu and cu.decode() != moi:
		r.delete(_khoa_ma(email, cu.decode()))
	xm.thu_ma(email, frappe.db.get_value("Supplier", ds[0].ncc, "supplier_name"), ma, "Mã đăng nhập Cổng nhà cung cấp của The Vagabond Pâtisserie:", "Mã đăng nhập Cổng nhà cung cấp", True)
	return 1


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def vao(email=None, ma_so=None):
	"""Đăng nhập bước 2: mã đúng thì mở cho mỗi công ty email này được vào một phiên riêng. Mọi lý do sai đều trả một câu."""
	from vagabond.trang_doi_tac_ns import chuan_email
	e, so = chuan_email(email) if _dung_mien() else "", re.sub(r"\D", "", str(ma_so or ""))
	if not e or len(so) != 6:
		return {"ok": 0, "ly_do": "vao_sai"}
	# Đếm TRƯỚC khi đối: thử dồn cùng lúc cũng không quá số lần cho phép.
	if _dem_vao("sai", e, xm.MA_SONG_PHUT * 60) > xm.MA_SAI_TOI_DA:
		return {"ok": 0, "ly_do": "vao_sai"}
	# Đối và dùng mã là MỘT lệnh xoá: hai người gõ cùng lúc chỉ một người vào, và không chạm mã khác vừa gửi.
	if not frappe.cache().delete(_khoa_ma(e, _bam_vao(e, so))):
		return {"ok": 0, "ly_do": "vao_sai"}
	ds = cac_cong_cua(e)
	if not ds:
		return {"ok": 0, "ly_do": "vao_sai"}
	ra = []
	for x in ds:
		c = dc.cong(x.ncc, x.cong_ty)  # có đơn mua mà chưa từng đối chiếu thì lúc này mới có dòng cổng
		ra.append({"ma": mo_phien(c, e), "cong": c.name, "ten": frappe.db.get_value("Supplier", c.ncc, "supplier_name") or "",
			"cong_ty": frappe.db.get_value("Company", c.cong_ty, "company_name") or c.cong_ty})
	return {"ok": 1, "ds": ra}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def dang_xuat(ma=None):
	c = _cong(ma)
	if not c:
		return LINK_SAI
	frappe.cache().delete(_khoa_phien(ma))
	return {"ok": 1}


def phap_nhan(ncc):
	"""Khoá gom các hồ sơ của CÙNG một nhà cung cấp: 10 số đầu mã số thuế, không có thì chính hồ sơ đó."""
	return t.khoa_mst(frappe.db.get_value("Supplier", ncc, "tax_id")) or "ncc:%s" % ncc


def ncc_theo_ho_so(email):
	"""(các nhà cung cấp có ĐÚNG email này trên hồ sơ, có bị trùng không). Trùng là email khai ở hai pháp nhân khác nhau:
	vào được thì công ty này xem được công ty kia, nên coi như chưa có email nào."""
	from vagabond.thu_ncc import ncc_co_email
	ds = {n for n in ncc_co_email(email) if email in [e for e, _ok in xm.email_ho_so(n)]}
	trung = len({phap_nhan(n) for n in ds}) > 1
	return ds, trung


def _quan_tri(email):
	"""Tài khoản quản trị hệ thống: vào xem thử được cổng đã gửi thư tới chính email này."""
	return "System Manager" in frappe.get_roles(email) if frappe.db.exists("User", {"name": email, "enabled": 1}) else False


def cac_cong_cua(email):
	"""Các cặp nhà cung cấp, công ty mà email này được vào: email trên hồ sơ, hoặc email Kế toán đã duyệt cho đúng cặp đó.
	Phải có kỳ đối chiếu đã gửi hoặc đơn mua đã duyệt (kể cả đơn huỷ sau đó, để họ thấy đơn đã huỷ). Email gõ tay lúc gửi thư KHÔNG mở được cổng, vì gõ nhầm là lộ."""
	ho_so, trung = ncc_theo_ho_so(email)
	ho_so = set() if trung else ho_so
	cot = ["name", "ncc", "cong_ty", "email", "xm_email", "xm_duyet"]
	loc = [{"xm_email": email, "xm_duyet": ["is", "set"]}] + ([{"ncc": ["in", list(ho_so)]}] if ho_so else [])
	if _quan_tri(email):
		loc.append({"email": email})
	ds = {(c.ncc, c.cong_ty): c for f in loc for c in frappe.get_all(dc.DT_CONG, filters=f, fields=cot, limit_page_length=0)}
	co_don = {(r.supplier, r.company) for r in frappe.get_all("Purchase Order", filters={"supplier": ["in", list({k[0] for k in ds} | ho_so) or [""]], "docstatus": [">", 0]},
		fields=["supplier", "company"], distinct=True, limit_page_length=0)}
	for k in co_don:
		if k[0] in ho_so and k not in ds:
			ds[k] = frappe._dict(name="", ncc=k[0], cong_ty=k[1])
	return [c for k, c in sorted(ds.items()) if k in co_don or frappe.db.exists(dc.DT, {"ncc": c.ncc, "cong_ty": c.cong_ty, "trang_thai": ["!=", t.LAP]})]


# ------------------------------------------------------------- dựng trang

def dung_html():
	from vagabond import xem_truoc_link
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "cong_ncc.html"), encoding="utf-8") as f:
		return xem_truoc_link.chen(f.read(), "ncc")


try:
	from frappe.website.page_renderers.base_renderer import BaseRenderer
except Exception:  # bộ kiểm khung không có Frappe
	BaseRenderer = object


class TrangCongNCC(BaseRenderer):
	"""Phát trang ở "/" của tên miền supplier. Trang rỗng, số liệu chỉ tải khi có mã đúng."""

	def __init__(self, path=None, http_status_code=None):
		self.path = str(path or "").strip("/ ")
		self.http_status_code = http_status_code or 200
		self.headers = None
		self.dung_trang = False
		try:
			from vagabond.ten_mien import MIEN_NCC
			req = getattr(frappe.local, "request", None)
			self.dung_trang = bool(req) and t.la_trang(req.host, req.path, MIEN_NCC)
		except Exception:
			self.dung_trang = False

	def can_render(self):
		return self.dung_trang

	def render(self):
		from werkzeug.wrappers import Response
		r = Response(dung_html(), mimetype="text/html")
		r.headers["Cache-Control"] = "no-store"
		r.headers["X-Robots-Tag"] = "noindex, nofollow"
		r.headers["X-Frame-Options"] = "DENY"
		r.headers["Referrer-Policy"] = "no-referrer"
		return r
