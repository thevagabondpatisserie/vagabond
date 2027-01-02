# -*- coding: utf-8 -*-
"""Bán thành phẩm chỉ cân 3 lần: đọc số cân trên giấy bếp, đếm số lần, thôi in món đã đủ (anh Việt 01/01/2027). Phép tính ở can_ba_lan_thuan.py.

- Ảnh giấy bếp gửi nhóm Zalo đã nằm ở `Vagabond Giay Bep` (giay_bep_zalo.py). Tờ nào có phiếu cân của món CHƯA đủ 3 lần thì đọc thêm số ô ★.
- Mỗi phiếu thành một dòng `Vagabond Lan Can`, giữ lâu dài vì ảnh chỉ giữ 14 ngày. Phiếu thiếu số vẫn ghi, kèm lý do chưa tính.
- Nơi dùng: giay_bep.py (in phiếu rời, in bộ, Sổ kho), giay_nop.py (món phải ghi giấy). Đều hỏi `da_can`.
- KHÔNG ghi số trung bình vào công thức. Người có quyền soạn công thức xem rồi tự lập phiếu.
"""
import json

import frappe
from frappe.utils import add_days, cint, get_datetime, getdate, now_datetime

from vagabond import can_ba_lan_thuan as T

DT, DT_GIAY = "Vagabond Lan Can", "Vagabond Giay Bep"
VIEC_AI = "doc_can_me"
LO_MOI_LUOT, LAN_THU, TRAN_THANG = 2, 3, 400


def da_can(cac_ma=None):
	"""{mã: {so, du, tb, lan, chua}} các món đã có giấy cân. cac_ma: chỉ các mã này."""
	loc = {"huy": 0}
	if cac_ma is not None:
		loc["ma"] = ["in", list(cac_ma) or [""]]
	return T.gom(frappe.get_all(DT, filters=loc, fields=["ma", "ngay", "mot_me", "chua"], order_by="modified asc, name asc", limit_page_length=0))


def so_lan(cac_ma=None):
	"""{mã: số lần đã cân}."""
	return {m: x["so"] for m, x in da_can(cac_ma).items()}


def da_du(cac_ma=None):
	"""Các mã đã cân đủ, không in và không đòi giấy nữa."""
	return {m for m, x in da_can(cac_ma).items() if x["du"]}


def _them(d):
	"""Một khoá một dòng. Đã có thì thay số, kể cả dòng đã bỏ."""
	cu = frappe.db.sql("select name from `tab%s` where khoa=%%s for update" % DT, (d["khoa"],))
	doc = frappe.get_doc(DT, cu[0][0]) if cu else frappe.new_doc(DT)
	doc.update(dict(d, huy=0))
	doc.flags.vgb_lan_can = True
	doc.save(ignore_permissions=True)
	return doc.name


# ---------------------------------------------------------------- đọc giấy, gọi trong lượt chạy 10 phút của giay_nop.quet

def doc_giay(chi_giay=None):
	"""Đọc số ô ★ trên các lượt ảnh chưa đọc. chi_giay: ca bench chỉ đọc các lượt ảnh của ca."""
	from vagabond import giay_bep_zalo, giay_nop

	loc = {"trang_thai": giay_bep_zalo.XONG, "can_doc": ["in", [0, -1, -2]], "luc": [">=", add_days(getdate(), -giay_bep_zalo.GIU_NGAY)]}
	if chi_giay is not None:
		loc["name"] = ["in", chi_giay]
	cac = frappe.get_all(DT_GIAY, filters=loc, fields=["name", "luc", "kq", "anh", "can_doc"], order_by="luc asc", limit_page_length=0)
	if not cac:
		return 0
	dm, n = giay_nop._danh_muc([]), 0
	for g in cac:
		if n >= LO_MOI_LUOT:
			break
		tep = _anh_can_doc(g, dm)
		if not tep:
			_xong(g.name, 1)
			continue
		if _het_luot():
			break
		n += 1
		try:
			_ghi_phieu(g, T.doc_tra_loi(_goi_ai(tep)), dm)
			_xong(g.name, 1)
		except Exception:
			frappe.db.rollback()
			_xong(g.name, cint(g.can_doc) - 1)
			frappe.log_error(frappe.get_traceback(), "Cân 3 lần: chưa đọc được số trên giấy")
	return n


def _xong(ten, v):
	frappe.db.set_value(DT_GIAY, ten, "can_doc", v, update_modified=False)
	frappe.db.commit()


def _anh_can_doc(g, dm):
	"""Tên tệp ảnh có phiếu cân bán thành phẩm viết tay của món chưa đủ 3 lần. Rỗng là không cần gọi máy đọc."""
	from vagabond import giay_nop_thuan as N
	from vagabond.giay_bep_thuan import la_thanh_pham

	du, can = da_du(), set()
	anh = json.loads(g.anh or "{}")
	for t in json.loads(g.kq or "[]"):
		if not isinstance(t, dict) or t.get("loai") != "can_me" or t.get("viet") is False or str(t.get("thanh_pham")).lower() == "true":
			continue
		ma = str(t.get("ma_btp") or "").strip().upper()
		m = N.tim_mon(ma, t.get("ten"), dm)
		if (m and m["ma"] in du) or (not m and ma and (la_thanh_pham(ma) or ma.startswith("NBTP"))):
			continue
		can.add(str(cint(t.get("anh"))))
	# Một tờ có thể nằm trên hai ảnh liền nhau, máy đọc trước chỉ nhớ ảnh có số: gửi cả lượt.
	return [anh[k] for k in sorted(anh, key=cint)] if can else []


def _het_luot():
	k = "vgb:doc_can_me:%s" % frappe.utils.nowdate()[:7]
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) > TRAN_THANG


def _goi_ai(cac_tep):
	import base64

	import requests

	from vagabond import doc_so_cong_thuc as dsc, mo_hinh_ai

	khoa = dsc._khoa()
	if not khoa:
		raise RuntimeError("Hệ thống chưa bật phần đọc ảnh.")
	noi = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
		"data": base64.b64encode(frappe.get_doc("File", f).get_content(encodings=[])).decode()}} for f in cac_tep]
	noi.append({"type": "text", "text": T.HOI % len(cac_tep)})
	r, _mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH, lambda m: mo_hinh_ai.than_yeu_cau(m, T.HE_THONG, noi, 8000, 0), 80, viec=VIEC_AI)
	if r.status_code >= 400:
		raise RuntimeError("Máy đọc trả lỗi %s" % r.status_code)
	v = dsc.lay_json(mo_hinh_ai.doc_chu(r.json()))
	if v is None:
		raise RuntimeError("Máy chưa đọc được giấy này.")
	return v


def _me_cong_thuc(cac_ma):
	"""{mã: số một mẻ ra} của công thức đang dùng."""
	return {b.item: b.quantity for b in frappe.get_all("BOM", filters={"item": ["in", list(cac_ma) or [""]], "is_default": 1, "is_active": 1, "docstatus": 1},
		fields=["item", "quantity"], limit_page_length=0)}


def _khong_them_ngay(ma, ngay):
	"""Món đã đủ thì số đã chốt: ngày cân mới không cộng vào nữa, chỉ sửa được số của ngày đã có."""
	x = da_can([ma]).get(ma)
	return bool(x and x["du"] and getdate(ngay) not in {getdate(k["ngay"]) for k in x["lan"]})


def _ghi_phieu(g, phieu, dm):
	"""Ghi các phiếu của một lượt ảnh. Món không chắc là món nào thì bỏ qua, không đoán."""
	import datetime

	from vagabond import giay_nop_thuan as N

	hom = (get_datetime(g.luc) - datetime.timedelta(hours=6)).date()
	# Ngày ở lượt phân loại, theo món. Món có hai phiếu khác ngày trong một lượt thì không biết phiếu nào, bỏ.
	dau = {}
	for t in json.loads(getattr(g, "kq", None) or "[]"):
		m = isinstance(t, dict) and t.get("loai") == "can_me" and N.tim_mon(str(t.get("ma_btp") or "").strip().upper(), t.get("ten"), dm)
		if m:
			dau.setdefault(m["ma"], set()).add(N.doc_ngay(t.get("ngay"), hom))
	hop = []
	for p in phieu:
		m = N.tim_mon(p["ma"], p["ten"], dm) or (N.tim_mon("", p["ten"], dm) if p["ma"] else None)
		if m:
			hop.append((m, p))
	me_ct, n = _me_cong_thuc({m["ma"] for m, _p in hop}), 0
	for i, (m, p) in enumerate(hop):
		d = dau.get(m["ma"]) or ()
		ngay = T.chon_ngay(N.doc_ngay(p["ngay"], hom), next(iter(d)) if len(d) == 1 else None, hom)
		if _khong_them_ngay(m["ma"], ngay):
			continue
		n += 1
		x = T.xet(p["me"], p["ra"], me_ct.get(m["ma"]), p["dong"])
		_them(dict(x, ma=m["ma"], ten=m["ten"][:140], ngay=ngay, dong=json.dumps(p["dong"], ensure_ascii=False), giay=g.name, khoa="%s|%s|%d" % (g.name, m["ma"], i)))
	return n


# ---------------------------------------------------------------- màn In giấy cho bếp, Tiến độ cân 3 lần

def _duoc_sua():
	from vagabond import cong_thuc

	return 1 if cong_thuc._vai_soan() & set(frappe.get_roles()) else 0


@frappe.whitelist()
def tien_do():
	"""Mọi bán thành phẩm cân mẻ và số lần đã cân. Món đang cân dở đứng trước, rồi món đã đủ, món chưa cân."""
	from vagabond import giay_bep
	from vagabond.giay_bep_thuan import ten_gon

	giay_bep._kiem_quyen()
	co = giay_bep._btp_dang_dung()
	can, me = da_can(), _me_cong_thuc(co)
	trong = {"so": 0, "du": 0, "tb": 0, "lan": [], "chua": []}
	ds = [dict(can.get(m) or trong, ma=m, ten=ten_gon(d["ten"]), anh=d.get("anh") or "", me=float(me.get(m) or 0)) for m, d in co.items()]
	ds.sort(key=lambda x: (2 if x["du"] else 1 if x["so"] else 0 if x["chua"] else 3, x["ten"].lower()))
	return {"ds": ds, "du": sum(x["du"] for x in ds), "dang": sum(1 for x in ds if x["so"] and not x["du"]), "can": T.SO_LAN, "sua": _duoc_sua()}


def _kiem_sua(ma):
	from vagabond import cong_thuc, giay_bep

	cong_thuc._kiem_soan()
	d = giay_bep._btp_dang_dung().get(str(ma or ""))
	if not d:
		frappe.throw("Món này không có công thức đang dùng. Chọn lại trong danh sách.")
	return d


@frappe.whitelist(methods=["POST"])
def ghi_tay(ma=None, ngay=None, mot_me=None):
	"""Ghi một lần cân từ tờ giấy máy chưa đọc được. Mỗi ngày một số, ghi lại là thay số cũ."""
	d = _kiem_sua(ma)
	try:
		ngay = getdate(ngay) if ngay else None
	except Exception:
		ngay = None
	if not ngay or ngay > getdate():
		frappe.throw("Chọn ngày cân trên giấy, không chọn ngày chưa tới.")
	if _khong_them_ngay(d["ma"], ngay):
		frappe.throw("Món này đã đủ 3 lần cân. Muốn cân thêm thì chọn Cân lại từ đầu.")
	x = T.xet(1, mot_me, _me_cong_thuc([d["ma"]]).get(d["ma"]))
	if x["chua"]:
		frappe.throw("Số gram một mẻ ra được %s. Xem lại giấy rồi ghi lại." % (x["chua"] if x["ra"] else "phải lớn hơn 0"))
	_them(dict(x, ma=d["ma"], ten=d["ten"][:140], ngay=ngay, giay="", dong="[]", nguoi=frappe.session.user, khoa="tay|%s|%s" % (d["ma"], ngay)))
	return tien_do()


@frappe.whitelist(methods=["POST"])
def can_lai(ma=None):
	"""Đổi công thức hay số đọc sai: bỏ các lần đã cân của một món để đếm lại từ đầu. Dòng cũ vẫn còn, chỉ không tính nữa."""
	d = _kiem_sua(ma)
	frappe.db.sql("update `tab%s` set huy=1, modified=%%s, modified_by=%%s where ma=%%s and huy=0" % DT, (now_datetime(), frappe.session.user, d["ma"]))
	return tien_do()
