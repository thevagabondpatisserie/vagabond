"""v944 Lịch sử sửa hồ sơ nhân sự và đường nhân viên tự cập nhật sau khi hồ sơ đã duyệt.

Anh Việt 22/12/2026: nhân viên điền hay đổi thông tin thì trang của Phòng Nhân sự tự có, không ai phải
báo ai; mỗi lần sửa có lịch sử; cuối tháng rà soát rồi chốt theo thông tin đó.

- MỌI đường ghi hồ sơ đi qua controller (sau_luu) nên không đường nào sửa mà không có lịch sử. Riêng
  màn Bộ phận ghi thẳng ô (bo_phan_ns._dat_bo_phan) thì gọi ghi_mot ngay tại đó.
- Chỉ ghi khi hồ sơ đã thành Nhân viên: lúc người mới còn đang điền thì chưa phải "sửa".
- Email, nơi ở, thường trú, mã số thuế, người phụ thuộc: nhân viên sửa là áp ngay.
- Tài khoản nhận lương: chờ Kế toán xác nhận rồi mới áp, vì máy ở quầy dùng chung, ai mở được app của
  người khác mà đổi được chỗ nhận lương là mất tiền.
- Số căn cước, số tài khoản trong lịch sử chỉ giữ 4 số cuối.
"""

import json
import re

DA_DOI = "Đã đổi"
CHO = "Chờ Kế toán"
TU_CHOI = "Không xác nhận"
DA_THAY = "Đã thay bằng yêu cầu khác"

MUC = (("ho_ten", "Họ tên"), ("email", "Email"), ("sdt", "Số điện thoại"), ("ngay_sinh", "Ngày sinh"), ("gioi_tinh", "Giới tính"),
	("so_cccd", "Số căn cước"), ("ngay_cap", "Ngày cấp căn cước"), ("thuong_tru", "Nơi thường trú"), ("noi_o", "Nơi ở hiện tại"),
	("tai_khoan", "Tài khoản nhận lương"), ("ma_so_thue", "Mã số thuế"), ("nguoi_phu_thuoc", "Người phụ thuộc"),
	("ten_bo_phan", "Bộ phận"), ("chi_nhanh", "Địa điểm"), ("chuc_vu", "Cấp quản lý"), ("loai_nv", "Loại nhân viên"),
	("ngay_bat_dau", "Ngày vào làm"), ("het_thu_viec", "Hết thử việc"))
# chuc_danh nằm ở hồ sơ Nhân viên (chuc_danh_ns), không phải ô của hồ sơ nhân sự nên không nằm trong MUC.
TEN_MUC = dict(MUC, chuc_danh="Chức danh", luong="Lương", phu_cap="Phụ cấp")
O_TK = ("ngan_hang", "so_tai_khoan", "chu_tai_khoan")
O_NGAY = ("ngay_sinh", "ngay_cap", "ngay_bat_dau", "het_thu_viec")
# Ô chính chủ sửa được sau khi hồ sơ đã duyệt, áp ngay.
O_TU_SUA = ("email", "noi_o", "thuong_tru", "ma_so_thue", "nguoi_phu_thuoc")
NGUON_PHIEU = "Phiếu biến động"


# ------------------------------------------------------------- thuần

def _chu(v):
	return re.sub(r"\s+", " ", str(v if v is not None else "")).strip()


def so_cuoi(so):
	"""THUẦN: "079000000071" thành "số cuối 0071"; ngắn hơn 4 số thì không để lộ."""
	s = re.sub(r"\D", "", str(so or ""))
	return "số cuối %s" % s[-4:] if len(s) >= 4 else ("đã có" if s else "")


def ngay_vn(v):
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(v or ""))
	return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else ""


def chu_tk(d):
	"""THUẦN: tài khoản nhận lương trên lịch sử: ngân hàng, 4 số cuối, chủ tài khoản."""
	return " · ".join(x for x in (_chu(d.get("ngan_hang")), so_cuoi(d.get("so_tai_khoan")), _chu(d.get("chu_tai_khoan"))) if x)


def chu_muc(muc, d):
	"""THUẦN: chữ của một mục trên lịch sử."""
	if muc == "tai_khoan":
		return chu_tk(d)
	if muc == "so_cccd":
		return so_cuoi(d.get(muc))
	if muc in O_NGAY:
		return ngay_vn(d.get(muc))
	return _chu(d.get(muc))


def so_sanh(cu, moi, bo_qua=()):
	"""THUẦN: [(mục, trước, sau)] các mục khác nhau. So bằng GIÁ TRỊ THẬT, không so bằng chữ đã che:
	hai số tài khoản khác nhau trùng 4 số cuối vẫn là một lần đổi."""
	ra = []
	for k, _t in MUC:
		if k in bo_qua:
			continue
		if k == "tai_khoan":
			khac = any(_chu(cu.get(o)) != _chu(moi.get(o)) for o in O_TK)
		elif k in O_NGAY:
			khac = str(cu.get(k) or "")[:10] != str(moi.get(k) or "")[:10]
		else:
			khac = _chu(cu.get(k)) != _chu(moi.get(k))
		if khac:
			ra.append((k, chu_muc(k, cu), chu_muc(k, moi)))
	return ra


def ten_nguon(la_chu, vai, may):
	"""THUẦN: người đổi trên lịch sử. Trang này người ngoài xem nên ghi vai, không ghi tên nhân viên nội bộ."""
	from vagabond.ho_so_nhan_su import VAI_GIAM_DOC, VAI_KE_TOAN
	vai = set(vai or ())
	if may:
		return "Máy"
	if la_chu:
		return "Nhân viên tự sửa"
	if vai & VAI_KE_TOAN:
		return "Kế toán"
	if vai & VAI_GIAM_DOC:
		return "Giám đốc"
	return "Quản lý"


def kiem_tu_sua(du, cu, hom_nay=None):
	"""THUẦN: kiểm ô nhân viên tự sửa. Trả (câu lỗi, giá trị các ô thật sự đổi). Ô không gửi lên giữ
	nguyên; ô đang có giá trị thì không được xoá trống (trang của Phòng Nhân sự sẽ mất thông tin)."""
	from vagabond import ho_so_nhan_su as hs
	du = du if isinstance(du, dict) else {}
	ra = {}
	for o in O_TU_SUA:
		if o not in du:
			continue
		v = _chu(du.get(o))
		if o == "email":
			v = v.lower()
			if v and (not hs.RE_EMAIL_CV.match(v) or len(v) > 140):
				return "Email chưa đúng. Ví dụ đúng: ten@gmail.com.", {}
		elif o == "ma_so_thue":
			loi, x = hs.chuan_phan("them", {"ma_so_thue": v}, hom_nay)
			if loi:
				return loi, {}
			v = x["ma_so_thue"]
		else:
			v = v[:500 if o == "nguoi_phu_thuoc" else 300]
		if v == _chu(cu.get(o)):
			continue
		if not v and o != "nguoi_phu_thuoc":
			return "%s đang có rồi, không để trống được. Ghi thông tin mới." % TEN_MUC[o], {}
		ra[o] = v
	return ("" if ra else "Chưa có ô nào thay đổi."), ra


def kiem_tai_khoan(du, cu):
	"""THUẦN: kiểm tài khoản nhận lương mới: đủ ba ô, đúng dạng, khác tài khoản đang dùng."""
	from vagabond import ho_so_nhan_su as hs
	loi, x = hs.chuan_phan("ngan_hang", du if isinstance(du, dict) else {})
	if loi:
		return loi, {}
	if not all(x.get(o) for o in O_TK):
		return "Chọn ngân hàng, ghi số tài khoản và tên chủ tài khoản.", {}
	if all(_chu(x[o]) == _chu(cu.get(o)) for o in O_TK):
		return "Tài khoản này đang là tài khoản nhận lương của bạn.", {}
	return "", {o: x[o] for o in O_TK}


def luu_y_tai_khoan(ho_ten, chu):
	"""THUẦN: câu nhắc Kế toán khi tên chủ tài khoản khác tên nhân viên."""
	from vagabond.ho_so_nhan_su import khong_dau
	a, b = _chu(khong_dau(ho_ten)).upper(), _chu(khong_dau(chu)).upper()
	return "" if a == b else "Tên chủ tài khoản khác tên nhân viên. Hỏi lại nhân viên trước khi xác nhận."


def kiem_xu_ly(tt, la_kt_gd, la_gd, la_chu, dong_y, ly_do):
	"""THUẦN: câu lỗi khi Kế toán xử lý yêu cầu đổi tài khoản, "" là được. Kế toán không tự xác nhận
	tài khoản của chính mình (giám đốc thì được)."""
	if not la_kt_gd:
		return "Chỉ Kế toán và giám đốc xác nhận tài khoản nhận lương."
	if tt != CHO:
		return "Yêu cầu này đã được xử lý."
	if la_chu and not la_gd:
		return "Bạn không tự xác nhận tài khoản nhận lương của mình. Nhờ người khác ở Kế toán hoặc giám đốc."
	if not dong_y and len(_chu(ly_do)) < 3:
		return "Ghi lý do để nhân viên biết sửa gì."
	return ""


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

DT = "Vagabond Lich Su NS"
F = ["name", "ho_so", "nhan_vien", "ho_ten", "muc", "ten_muc", "cu", "moi", "nguon", "luc", "hieu_luc", "trang_thai", "ly_do"]


def _hs():
	from vagabond import ho_so_nhan_su
	return ho_so_nhan_su


def _cc():
	from vagabond import cham_cong
	return cham_cong


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _la_may():
	return frappe.session.user in ("Administrator", "Guest", None, "")


def ghi_mot(hs, muc, cu, moi, nguon=None, trang_thai=DA_DOI, gia_tri=None, hieu_luc=None):
	"""MỘT nơi thêm dòng lịch sử. hs: hồ sơ (doc hoặc dict có name, nhan_vien, ho_ten, nguoi_dung).
	hieu_luc: ngày hiệu lực của phiếu biến động, có thể khác ngày duyệt; sửa hồ sơ thường thì để trống."""
	u = frappe.session.user
	doc = frappe.get_doc({"doctype": DT, "ho_so": hs.get("name"), "nhan_vien": hs.get("nhan_vien"), "ho_ten": hs.get("ho_ten"),
		"muc": muc, "ten_muc": TEN_MUC.get(muc, muc), "cu": cu or "", "moi": moi or "", "nguoi": u,
		"nguon": nguon or ten_nguon(bool(hs.get("nguoi_dung")) and hs.get("nguoi_dung") == u, frappe.get_roles(u), _la_may()),
		"luc": _bay_gio(), "hieu_luc": hieu_luc or None, "trang_thai": trang_thai, "gia_tri": json.dumps(gia_tri, ensure_ascii=False) if gia_tri else ""})
	doc.flags.vgb_lich_su = True
	doc.insert(ignore_permissions=True)
	return doc.name


def sau_luu(doc):
	"""Controller hồ sơ gọi sau mỗi lần lưu. Hồ sơ chưa thành Nhân viên thì chưa ghi."""
	cu = doc.get_doc_before_save()
	if not cu or not cu.get("nhan_vien") or not doc.get("nhan_vien"):
		return
	for muc, a, b in so_sanh(cu, doc, doc.flags.get("vgb_bo_lich_su") or ()):
		ghi_mot(doc, muc, a, b, doc.flags.get("vgb_nguon"), hieu_luc=doc.flags.get("vgb_hieu_luc"))


def ghi_luong(hs, cu, moi, hieu_luc=None):
	"""Phiếu biến động vừa áp có đổi lương hoặc phụ cấp."""
	from vagabond.luong_ky import chu_luong, so_tien
	sau = dict(cu or {}, **(moi or {}))
	if "luong" in moi or "cach_luong" in moi:
		ghi_mot(hs, "luong", chu_luong((cu or {}).get("cach_luong"), (cu or {}).get("luong")), chu_luong(sau.get("cach_luong"), sau.get("luong")),
			NGUON_PHIEU, hieu_luc=hieu_luc)
	if "phu_cap" in moi or "ten_phu_cap" in moi:
		def chu(d):
			return ("%s %s đ" % (d.get("ten_phu_cap") or "", so_tien(d.get("phu_cap")))).strip() if d.get("phu_cap") else ""
		ghi_mot(hs, "phu_cap", chu(cu or {}), chu(sau), NGUON_PHIEU, hieu_luc=hieu_luc)


def _mo(ma, ban_luu):
	"""Hồ sơ đã duyệt của chính người đang đăng nhập, đã khoá dòng. Trả (doc, màn mới khi xung đột)."""
	hs = _hs()
	doc = hs._doc_khoa(ma)
	if not hs._la_chu(doc):
		frappe.throw("Chỉ chính bạn sửa được thông tin của mình.", frappe.PermissionError)
	if doc.trang_thai != hs.DA_DUYET:
		frappe.throw("Hồ sơ chưa duyệt: sửa ngay ở từng phần của hồ sơ.")
	if hs._xung_dot(doc, ban_luu):
		return doc, hs._ket_qua(doc, "xung_dot")
	return doc, None


def _doc_du(du):
	try:
		return json.loads(du or "{}") if isinstance(du, str) else (du or {})
	except ValueError:
		frappe.throw("Thông tin gửi lên chưa đúng dạng.")


@frappe.whitelist(methods=["POST"])
def tu_sua(ma=None, du_lieu=None, ban_luu=None):
	"""Nhân viên tự sửa email, nơi ở, thường trú, mã số thuế, người phụ thuộc sau khi hồ sơ đã duyệt."""
	hs = _hs()
	doc, ra = _mo(ma, ban_luu)
	if ra:
		return ra
	loi, gt = kiem_tu_sua(_doc_du(du_lieu), doc, hs._hom_nay())
	if loi:
		frappe.throw(loi)
	for k, v in gt.items():
		doc.set(k, v)
	hs._ghi_nk(doc, "Tự sửa: %s" % ", ".join(TEN_MUC[k].lower() for k in gt))
	hs._luu(doc)
	return hs._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def doi_tai_khoan(ma=None, du_lieu=None, ban_luu=None):
	"""Nhân viên gửi tài khoản nhận lương mới, chờ Kế toán xác nhận. Gửi lại thì yêu cầu cũ hết hiệu lực."""
	hs = _hs()
	doc, ra = _mo(ma, ban_luu)
	if ra:
		return ra
	# v963: hồ sơ iPOS còn tên ngân hàng cũ ("TPBank") thì so theo tên trong danh mục, không coi là số mới.
	dang = dict({o: doc.get(o) for o in O_TK}, ngan_hang=hs._ten_nh(doc.get("ngan_hang")))
	loi, gt = kiem_tai_khoan(_doc_du(du_lieu), dang)
	if loi:
		frappe.throw(loi)
	if not frappe.db.exists("Bank", gt["ngan_hang"]):
		frappe.throw("Ngân hàng này không có trong danh mục. Chọn lại trong danh sách.")
	for r in frappe.get_all(DT, filters={"ho_so": doc.name, "muc": "tai_khoan", "trang_thai": CHO}, pluck="name", limit_page_length=0):
		_xong(r, {"trang_thai": DA_THAY})
	ten = ghi_mot(doc, "tai_khoan", chu_tk(doc), chu_tk(gt), trang_thai=CHO, gia_tri=gt)
	hs._ghi_nk(doc, "Gửi tài khoản nhận lương mới, chờ Kế toán xác nhận")
	hs._luu(doc)
	_bao(doc, ten)
	return hs._cho_man(doc)


def _xong(ten, gt):
	doc = frappe.get_doc(DT, ten)
	doc.update(dict(gt, gia_tri=""))
	doc.flags.vgb_lich_su = True
	doc.save(ignore_permissions=True)


def _bao(doc, ten):
	from vagabond import kenh_zalo
	from frappe.utils import get_url
	kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", "Tài khoản nhận lương mới chờ Kế toán xác nhận: %s" % doc.ho_ten,
		["Bộ phận: %s" % (doc.ten_bo_phan or ""), "Mở Việc cần làm trên app để xem và xác nhận."], link=get_url("/bep/bang-cham-cong"),
		khoa="ns-doi-tk:%s" % ten, ma_tin="ns_bien_dong")


@frappe.whitelist(methods=["POST"])
def xu_ly_tai_khoan(ma=None, dong_y=0, ly_do=None):
	"""Kế toán xác nhận hoặc không xác nhận tài khoản mới. Khoá HỒ SƠ trước rồi mới đọc yêu cầu, cùng thứ
	tự với doi_tai_khoan, để nhân viên gửi số khác đúng lúc Kế toán bấm thì không áp nhầm số cũ."""
	hs = _hs()
	vai = hs._vai()
	if not _cc().la_ke_toan_gd(vai):
		frappe.throw("Chỉ Kế toán và giám đốc xác nhận tài khoản nhận lương.", frappe.PermissionError)
	ho_so = frappe.db.get_value(DT, ma, "ho_so") if ma else None
	if not ho_so:
		frappe.throw("Không thấy yêu cầu đổi tài khoản.")
	doc = hs._doc_khoa(ho_so)
	r = frappe.db.sql("select name, trang_thai, gia_tri, muc from `tab%s` where name=%%s for update" % DT, (ma,), as_dict=True)[0]
	dong_y = str(dong_y) in ("1", "true", "True")
	loi = kiem_xu_ly(r.trang_thai, True, bool(vai & hs.VAI_GIAM_DOC), hs._la_chu(doc), dong_y, ly_do)
	if loi:
		frappe.throw(loi)
	xl = {"nguoi_xu_ly": frappe.session.user, "luc_xu_ly": _bay_gio()}
	if not dong_y:
		_xong(ma, dict(xl, trang_thai=TU_CHOI, ly_do=_chu(ly_do)[:300]))
		hs._ghi_nk(doc, "Kế toán không xác nhận tài khoản nhận lương mới", ly_do)
		hs._luu(doc)
		return {"ok": 1, "tt": TU_CHOI}
	gt = json.loads(r.gia_tri or "{}")
	if not all(gt.get(o) for o in O_TK):
		frappe.throw("Yêu cầu thiếu số tài khoản. Nhờ nhân viên gửi lại.")
	cu = chu_tk(doc)
	for o in O_TK:
		doc.set(o, gt[o])
	doc.flags.vgb_bo_lich_su = ("tai_khoan",)
	hs._ghi_nk(doc, "Xác nhận tài khoản nhận lương mới")
	hs._luu(doc)
	_xong(ma, dict(xl, trang_thai=DA_DOI, cu=cu, luc=xl["luc_xu_ly"], nguon="Nhân viên sửa, Kế toán xác nhận"))
	return {"ok": 1, "tt": DA_DOI}


def cho_xac_nhan(chi_hs=None):
	"""Yêu cầu đổi tài khoản đang chờ, đủ số để Kế toán so với hồ sơ. chi_hs: hồ sơ của ca bench."""
	loc = {"trang_thai": CHO}
	if chi_hs is not None:
		loc["ho_so"] = ["in", list(chi_hs) or [""]]
	ra = []
	for r in frappe.get_all(DT, filters=loc, fields=F + ["gia_tri"], order_by="luc asc", limit_page_length=0):
		gt = json.loads(r.gia_tri or "{}")
		ra.append({"ma": r.name, "ho_so": r.ho_so, "ho_ten": r.ho_ten, "cu": r.cu, "ngan_hang": gt.get("ngan_hang") or "",
			"so_tai_khoan": gt.get("so_tai_khoan") or "", "chu_tai_khoan": gt.get("chu_tai_khoan") or "", "luc": str(r.luc)[:16],
			"luu_y": luu_y_tai_khoan(r.ho_ten, gt.get("chu_tai_khoan"))})
	return ra


def tai_khoan_cho(ho_so):
	"""Yêu cầu đổi tài khoản mới nhất của một hồ sơ cho chính nhân viên xem (chờ, hoặc không được xác nhận)."""
	r = frappe.get_all(DT, filters={"ho_so": ho_so, "muc": "tai_khoan"}, fields=["moi", "trang_thai", "ly_do", "luc"],
		order_by="creation desc", limit_page_length=1)
	if not r or r[0].trang_thai not in (CHO, TU_CHOI):
		return None
	return {"moi": r[0].moi, "tt": r[0].trang_thai, "mau": "y" if r[0].trang_thai == CHO else "r", "ly_do": r[0].ly_do or "",
		"luc": str(r[0].luc)[:16]}


def viec(vai):
	"""Việc cần làm của Kế toán: tài khoản nhận lương chờ xác nhận (gom một dòng)."""
	if not _cc().la_ke_toan_gd(vai):
		return []
	ds = frappe.get_all(DT, filters={"trang_thai": CHO}, fields=["luc"], limit_page_length=0)
	if not ds:
		return []
	from vagabond import viec_tu_dong as vtd
	d = vtd.dong_viec("yeu_cau_ns", "doi_tai_khoan", "Tài khoản nhận lương chờ xác nhận", "%d nhân viên gửi số mới" % len(ds),
		min(r.luc for r in ds).date(), False)
	d.update({"mo": "trang_ns", "tieu_de": "Tài khoản nhận lương", "ben_cho": "Kế toán"})
	return [d]


def mot_dong(x, ma=""):
	"""THUẦN: MỘT khuôn dòng lịch sử cho danh sách, hồ sơ từng người và tệp tính lương (Codex #925: hai nơi tự
	dựng thì hồ sơ thiếu ngày hiệu lực)."""
	return {"luc": str(x["luc"])[:16], "nhan_vien": x["nhan_vien"], "ma": ma, "ho_ten": x["ho_ten"], "muc": x["muc"], "ten_muc": x["ten_muc"],
		"cu": x["cu"] or "", "moi": x["moi"] or "", "nguon": x["nguon"], "hieu_luc": str(x["hieu_luc"] or "")[:10]}


def ds(tu=None, den=None, nhan_vien=None, chi_nv=None, gioi_han=0):
	"""Dòng lịch sử ĐÃ ĐỔI, mới trước. tu, den: ngày (gồm cả hai đầu)."""
	loc = [[DT, "trang_thai", "=", DA_DOI]]
	if tu:
		loc.append([DT, "luc", ">=", "%s 00:00:00" % str(tu)[:10]])
	if den:
		loc.append([DT, "luc", "<=", "%s 23:59:59" % str(den)[:10]])
	if nhan_vien:
		loc.append([DT, "nhan_vien", "=", nhan_vien])
	if chi_nv is not None:
		loc.append([DT, "nhan_vien", "in", list(chi_nv) or [""]])
	return frappe.get_all(DT, filters=loc, fields=F, order_by="luc desc, creation desc", limit_page_length=gioi_han)
