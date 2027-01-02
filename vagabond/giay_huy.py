# -*- coding: utf-8 -*-
"""Giấy báo huỷ bếp gửi nhóm Zalo thành phiếu Xuất huỷ soạn sẵn.

Anh Việt chọn 02/01/2027: "Bếp chụp giấy, máy soạn phiếu". Bếp ghi món, số lượng, lý do lên giấy rồi chụp gửi nhóm như
đang làm. Máy đọc, soạn sẵn kho, lý do, hàng, ảnh ở tab "Từ giấy" của màn Xuất huỷ; bếp trưởng xem rồi bấm ghi.

Đường đi giống giấy thử món (thu_mon.py): giay_bep_zalo thấy giấy báo huỷ thì gọi `nhan_anh` (chỉ cất ảnh), cùng lượt chạy
gọi `doc_cho` đọc kỹ. Máy KHÔNG tự ghi sổ: chỉ `xuat_kho.luu_xuat_huy` do người bấm mới trừ kho. Ghi xong thì giấy đóng
trong cùng giao dịch; phiếu bị huỷ thì giấy mở lại để ghi cho đúng."""

import json

import frappe
from frappe.utils import add_to_date, cint, flt, getdate, now_datetime

from vagabond import giay_huy_thuan as T

DT = "Vagabond Giay Huy"
VIEC_AI = "doc_giay_huy"
TRAN_THANG = 400
LO_MOI_LUOT = 2
LAN_THU = 3
GIU_XONG, GIU_CHO = 14, 60  # ngày
KHO_RIENG = {"Lab": "Kho Lab - TV", "D1": "Kho D1 - TV"}


def _json(s):
	try:
		v = json.loads(s or "[]")
	except (TypeError, ValueError):
		return []
	return v if isinstance(v, list) else []


def _ghi(x):
	return json.dumps(x, ensure_ascii=False)


# ---------------------------------------------------------------- nhận ảnh, đọc

def _gan_anh(ten, tep):
	"""tep: [(byte, khoá ảnh)]. Mỗi giấy giữ bản ghi tệp riêng; cùng nội dung thì Frappe dùng chung một tệp trên đĩa."""
	anh = []
	for i, (b, khoa) in enumerate(tep, 1):
		f = frappe.get_doc({"doctype": "File", "file_name": "giay-huy-%s-%d.jpg" % (ten, i), "content": b, "is_private": 1,
			"attached_to_doctype": DT, "attached_to_name": ten})
		f.save(ignore_permissions=True)
		anh.append({"tep": f.name, "khoa": khoa})
	frappe.db.set_value(DT, ten, "anh", _ghi(anh), update_modified=False)


def _moi(**o):
	d = frappe.get_doc(dict(o, doctype=DT))
	d.insert(ignore_permissions=True)
	return d.name


def nhan_anh(tep, luc, nhom=""):
	"""Cất một lô ảnh giấy báo huỷ. tep: [(byte, loại, khoá ảnh)]. Chỉ lưu tên bếp suy từ tên nhóm, không lưu tên nhóm.

	Cùng giao dịch với lượt đọc giấy bếp, không commit."""
	ten = _moi(luc=luc, trang_thai=T.CHO_DOC, so_lan_doc=0, bep=T.bep_cua(nhom), anh="[]", dong="[]")
	_gan_anh(ten, [(b, k) for b, _l, k in tep])
	return ten


def _het_luot():
	k = "vgb:%s:%s" % (VIEC_AI, frappe.utils.nowdate()[:7])
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) > TRAN_THANG


def _goi_ai(anh):
	import base64

	import requests

	from vagabond import doc_so_cong_thuc as dsc, mo_hinh_ai

	khoa = dsc._khoa()
	if not khoa:
		raise RuntimeError("Hệ thống chưa bật phần đọc ảnh.")
	noi = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b).decode()}} for b in anh]
	noi.append({"type": "text", "text": T.HOI % len(anh)})
	r, _mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH, lambda m: mo_hinh_ai.than_yeu_cau(m, T.HE_THONG, noi, 6000, 0), 80, viec=VIEC_AI)
	if r.status_code >= 400:
		raise RuntimeError("Máy đọc trả lỗi %s" % r.status_code)
	v = dsc.lay_json(mo_hinh_ai.doc_chu(r.json()))
	if v is None:
		raise RuntimeError("Máy chưa đọc được giấy này.")
	return v


def doc_cho(cac=None):
	"""Đọc các lô ảnh đang chờ, gọi trong lượt 10 phút của giay_bep_zalo. cac: chỉ các lô này (ca bench)."""
	loc = {"trang_thai": T.CHO_DOC}
	if cac is not None:
		loc["name"] = ["in", cac]
	n = 0
	for ten in frappe.get_all(DT, filters=loc, pluck="name", order_by="luc asc, creation asc", limit_page_length=LO_MOI_LUOT):
		if _het_luot():
			break
		n += 1
		_doc_mot_lo(ten)
	return n


def _doc_mot_lo(ten):
	try:
		d = frappe.get_doc(DT, ten)
		cac_anh = _json(d.anh)
		tep = [frappe.get_doc("File", x["tep"]).get_content(encodings=[]) for x in cac_anh]
		_luu_to(d, T.doc_tra_loi(_goi_ai(tep), len(tep), getdate(d.luc)), [(b, x["khoa"]) for b, x in zip(tep, cac_anh)])
		frappe.db.commit()
	except Exception as e:
		frappe.db.rollback()
		if not isinstance(e, RuntimeError):
			frappe.log_error(frappe.get_traceback(), "Giấy báo huỷ: đọc giấy")
		so = cint(frappe.db.get_value(DT, ten, "so_lan_doc")) + 1
		frappe.db.set_value(DT, ten, {"so_lan_doc": so, "loi": (str(e) if isinstance(e, RuntimeError) else "Lỗi khi lưu giấy báo huỷ.")[:300],
			"trang_thai": T.HONG if so >= LAN_THU else T.CHO_DOC})
		frappe.db.commit()


def _luu_to(d, cac_to, tep):
	"""Mỗi (tờ, kho, lý do) thành một giấy chờ ghi. Giấy đầu dùng lại bản ghi của lô ảnh."""
	dm, ra = _DanhMuc(), []
	for t in cac_to:
		bep = t["bep"] or d.bep or ""
		for p in T.chia_phieu([dm.dong(x, bep) for x in t["dong"]]):
			ra.append((t, dict(bep=bep, kho=p["kho"] or None, ly_do=p["ly_do"], ngay=t["ngay"], nguoi_ghi=t["nguoi"], dong=_ghi(p["dong"]), trang_thai=T.CHO_GHI, loi="")))
	if not ra:
		frappe.db.set_value(DT, d.name, {"trang_thai": T.KHONG_CO, "loi": ""})
		return []
	ten = []
	for i, (t, o) in enumerate(ra):
		if i:
			moi = _moi(luc=d.luc, so_lan_doc=0, anh="[]", **o)
			_gan_anh(moi, [tep[n - 1] for n in t["anh"]])
		else:
			moi = d.name
			cu = _json(d.anh)
			frappe.db.set_value(DT, moi, dict(o, anh=_ghi([cu[n - 1] for n in t["anh"]])))
		ten.append(moi)
	return ten


class _DanhMuc:
	"""Tra tên viết tay ra mã cho một lượt đọc. Bán thành phẩm trước, rồi mọi mặt hàng kho."""

	def __init__(self):
		from vagabond import giay_nop_thuan as N

		self.tim = N.tim_mon
		ds = [i for i in frappe.get_all("Item", filters={"disabled": 0, "is_fixed_asset": 0, "has_variants": 0},
			fields=["name", "item_name", "stock_uom", "is_stock_item"], limit_page_length=0)]
		self.dvt = {i.name.upper(): (i.name, i.stock_uom) for i in ds}
		btp = [i for i in ds if i.name.upper().startswith("BTP")]
		self.btp = N.danh_muc([{"ma": i.name, "ten": i.item_name or i.name} for i in btp])
		self.het = self.btp + N.danh_muc([{"ma": i.name, "ten": i.item_name or i.name} for i in ds if i.is_stock_item and i not in btp])

	def mon(self, ma, ten):
		m = ma and self.tim(ma, "", self.het)
		theo_ten = self.tim("", ten, self.btp) or self.tim("", ten, self.het)
		nhac = ["Mã và tên trên giấy không khớp nhau"] if m and theo_ten and theo_ten["ma"] != m["ma"] else []
		return m or theo_ten, nhac

	def dong(self, x, bep):
		m, nhac = self.mon(x["ma"], x["ten"])
		o = {"viet": x["viet"], "giay": T.chu_giay(x), "ghi": x["ghi"], "ly_do": x["ly_do"], "ma": "", "ten": "", "dvt": "", "sl": None,
			"nhac": ["Chưa rõ món nào: chọn lại"], "kho": kho_cua("", bep)}
		if m:
			ma, dvt = self.dvt[m["ma"]]
			sl, them = T.quy_so(x["viet"], x["dvt_giay"], dvt, bool(x["chac"]))
			o.update(ma=ma, ten=m["ten"], dvt=dvt, sl=sl, nhac=nhac + them, kho=kho_cua(ma, bep))
		return o


def kho_cua(ma, bep):
	"""Kho để trừ: kho nguyên liệu của bếp; món chỉ còn tồn ở kho thành phẩm của bếp đó thì kho thành phẩm. Không rõ bếp thì rỗng."""
	from vagabond import kho_san_xuat as K

	if not bep:
		return ""
	if bep in KHO_RIENG:
		cac = [KHO_RIENG[bep]]
	else:
		cac = [K.ten_kho_cua(bep, K.NGUYEN_LIEU), K.ten_kho_cua(bep, K.THANH_PHAM)]
	cac = [k for k in cac if k and _kho_dung(k)]
	if ma:
		for k in cac:
			if flt(frappe.db.get_value("Bin", {"item_code": ma, "warehouse": k}, "actual_qty")) > 0:
				return k
	return cac[0] if cac else ""


def _kho_dung(kho):
	k = frappe.db.get_value("Warehouse", kho, ["is_group", "disabled"], as_dict=True)
	return bool(k and not cint(k.is_group) and not cint(k.disabled))


def don_cu(cac=None):
	"""Giấy đã xử quá 14 ngày, giấy bỏ quên quá 60 ngày thì xoá cùng ảnh. Phiếu Xuất huỷ giữ ảnh riêng của nó."""
	nay = now_datetime()
	for tt, ngay in (([T.DA_GHI, T.DA_BO, T.KHONG_CO, T.HONG], GIU_XONG), ([T.CHO_GHI, T.CHO_DOC], GIU_CHO)):
		loc = {"trang_thai": ["in", tt], "modified": ["<", add_to_date(nay, days=-ngay)]}
		if cac is not None:
			loc["name"] = ["in", cac]
		for ten in frappe.get_all(DT, filters=loc, pluck="name", limit_page_length=20):
			for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": ten}, pluck="name", limit_page_length=0):
				frappe.delete_doc("File", f, ignore_permissions=True, force=True)
			frappe.db.delete(DT, {"name": ten})
	frappe.db.commit()


# ---------------------------------------------------------------- màn Xuất huỷ

def _cho_ghi(cac=None):
	"""Giấy còn phải ghi: chưa ghi, hoặc phiếu đã ghi bị huỷ. Cũ trước."""
	return frappe.db.sql("""select g.name ten, g.luc, g.ngay, g.bep, g.kho, g.ly_do, g.nguoi_ghi, g.dong, g.anh, g.phieu
		from `tab%s` g left join `tabStock Entry` e on e.name = g.phieu
		where (g.trang_thai = %%(cho)s or (g.trang_thai = %%(ghi)s and e.docstatus = 2)) %s
		order by g.luc asc, g.creation asc""" % (DT, "and g.name in %(cac)s" if cac is not None else ""),
		{"cho": T.CHO_GHI, "ghi": T.DA_GHI, "cac": tuple(cac or ("",))}, as_dict=True)


def _cua_kho(ds):
	"""Người chỉ giữ vài kho thì thấy giấy của kho mình và giấy chưa rõ kho."""
	from vagabond import viec_can_lam, xuat_kho

	kho = viec_can_lam._kho_cua()
	return ds if not kho or xuat_kho.duoc_duyet() else [x for x in ds if not x.kho or x.kho in kho]


@frappe.whitelist()
def cho():
	"""Các giấy báo huỷ đang chờ ghi và số lô ảnh máy chưa đọc được. Chỉ đọc."""
	from vagabond import xuat_kho

	xuat_kho._duoc_xuat()
	return _cho()


def _cho(cac=None):
	"""Phần đọc của `cho`. cac: chỉ các giấy này (ca bench), không đọc giấy thật của bếp."""
	rieng = {} if cac is None else {"name": ["in", list(cac) or [""]]}
	tat = _cho_ghi(cac)
	# So với cả giấy vừa ghi và giấy chỉ ghi nhận tiền: bếp chụp lại tờ hôm qua thì nhắc, kẻo huỷ hai lần.
	gan = frappe.get_all(DT, filters=dict(rieng, trang_thai=["in", [T.CHO_GHI, T.DA_GHI, T.KHONG_TRU]], luc=[">=", add_to_date(now_datetime(), days=-GIU_CHO)]),
		fields=["name as ten", "luc", "dong"], order_by="luc asc, creation asc", limit_page_length=0)
	lap = T.giong([{"ten": x.ten, "luc": x.luc, "dong": _json(x.dong)} for x in gan])
	ra = []
	for x in _cua_kho(tat):
		dong = _json(x.dong)
		ra.append({"ten": x.ten, "luc": str(x.luc), "ngay": str(x.ngay or ""), "bep": x.bep or "", "kho": x.kho or "", "ly_do": x.ly_do or "",
			"nguoi": x.nguoi_ghi or "", "mon": [d["ten"] or d["giay"] for d in dong], "can_xem": sum(1 for d in dong if d["nhac"]),
			"lap": lap.get(x.ten, 0), "phieu_cu": x.phieu or ""})
	hong = frappe.get_all(DT, filters=dict(rieng, trang_thai=T.HONG), fields=["name as ten", "luc", "loi", "anh"], order_by="luc desc", limit_page_length=20)
	return {"ds": ra, "hong": [{"ten": x.ten, "luc": str(x.luc), "loi": x.loi or "", "so_anh": len(_json(x.anh))} for x in hong]}


@frappe.whitelist()
def mo(ten=None):
	"""Một giấy, đủ để điền phiếu Xuất huỷ: kho, lý do, ảnh, từng dòng kèm tồn và câu nhắc."""
	from vagabond import xuat_kho

	xuat_kho._duoc_xuat()
	x = next(iter(_cho_ghi([str(ten or "")])), None)
	if not x:
		frappe.throw("Giấy này đã có người ghi phiếu hoặc đã bỏ. Tải lại danh sách.")
	dong = _json(x.dong)
	anh = xuat_kho.anh_theo_ma([d["ma"] for d in dong if d["ma"]]) if any(d["ma"] for d in dong) else {}
	for d in dong:
		d["ton"] = flt(frappe.db.get_value("Bin", {"item_code": d["ma"], "warehouse": x.kho}, "actual_qty")) if d["ma"] and x.kho else 0
		d["anh"] = (anh or {}).get(d["ma"]) or ""
	return {"ten": x.ten, "ngay": str(x.ngay or ""), "bep": x.bep or "", "kho": x.kho or "", "ly_do": x.ly_do or "", "nguoi": x.nguoi_ghi or "",
		"so_anh": len(_json(x.anh)), "dong": dong}


@frappe.whitelist()
def anh(ten=None, i=1):
	"""Ảnh tờ giấy để người xem so số."""
	from vagabond import xuat_kho

	xuat_kho._duoc_xuat()
	ds, n = _json(frappe.db.get_value(DT, str(ten or ""), "anh")), cint(i)
	if not 1 <= n <= len(ds):
		frappe.throw("Không còn ảnh này.", frappe.DoesNotExistError)
	r = frappe.local.response
	r.filename, r.filecontent = "giay-huy.jpg", frappe.get_doc("File", ds[n - 1]["tep"]).get_content(encodings=[])
	r.type, r.display_content_as = "download", "inline"


@frappe.whitelist(methods=["POST"])
def bo(ten=None, ly_do=None):
	"""Bỏ một giấy không cần ghi: gửi trùng, máy đọc nhầm. Giữ lý do và người bỏ."""
	from vagabond import xuat_kho

	xuat_kho._duoc_xuat()
	ly_do = str(ly_do or "").strip()
	if not ly_do:
		frappe.throw("Ghi lý do bỏ giấy này.")
	khoa(ten, hong=True)
	frappe.db.set_value(DT, ten, {"trang_thai": T.DA_BO, "ly_do_bo": ly_do[:140], "nguoi_xu": frappe.session.user})
	return {"ten": ten}


def khoa(ten, hong=False):
	"""Khoá giấy rồi mới đọc trạng thái: hai người cùng bấm ghi một giấy thì người sau bị báo, không trừ kho hai lần."""
	r = frappe.db.sql("select trang_thai, phieu, anh from `tab%s` where name = %%s for update" % DT, (str(ten or ""),), as_dict=True)
	if r:
		x = r[0]
		mo_lai = x.trang_thai == T.DA_GHI and frappe.db.get_value("Stock Entry", x.phieu, "docstatus") == 2
		if x.trang_thai == T.CHO_GHI or mo_lai or (hong and x.trang_thai == T.HONG):
			return x
	frappe.throw("Giấy này đã có người ghi phiếu hoặc đã bỏ. Tải lại danh sách.")


def gan_phieu(ten, x, doc):
	"""Phiếu Xuất huỷ vừa ghi sổ: chép ảnh giấy làm ảnh chứng minh nếu người ghi không chụp thêm, rồi đóng giấy."""
	if not doc.get("vgb_anh_xuat"):
		for a in _json(x.anh):
			g = frappe.get_doc("File", a["tep"])
			f = frappe.get_doc({"doctype": "File", "file_name": g.file_name, "content": g.get_content(encodings=[]), "is_private": 1,
				"attached_to_doctype": "Stock Entry", "attached_to_name": doc.name})
			f.save(ignore_permissions=True)
			if not doc.get("vgb_anh_xuat"):
				doc.db_set("vgb_anh_xuat", f.file_url, update_modified=False)
	frappe.db.set_value(DT, ten, {"trang_thai": T.DA_GHI, "phieu": doc.name, "nguoi_xu": frappe.session.user})


def ghi_khong_tru(ten, kho, ly_do, chua, anh=None, ghi_chu=None):
	"""Mẻ huỷ không còn gì để trừ kho (đã nằm trong kiểm kê, hoặc kho không có): không có phiếu kho nào để ghi, nhưng tiền
	tạm tính vẫn phải vào tổng kết tháng (anh Việt 02/01/2027: "ghi nhận hết mấy cái hàng hủy"). Không ghi sổ, không đổi tồn.

	Ảnh chứng minh và ghi chú người lập gửi kèm vẫn giữ như trên phiếu kho."""
	lan = frappe.flags.get("vgb_lan_gui") or {}
	# Ngày vào tổng kết là ngày ghi, như ngày của phiếu kho; tờ giấy không có ngày cũng không lọt khỏi tháng.
	o = {"trang_thai": T.KHONG_TRU, "ngay": getdate(), "ma_gui": lan.get("ma"), "dau_gui": lan.get("dau"), "kho": kho, "ly_do": ly_do, "chua_tru": _ghi(chua), "anh_chung_minh": anh or None, "ghi_chu": ghi_chu or None, "nguoi_xu": frappe.session.user}
	if ten:
		frappe.db.set_value(DT, ten, o)
		return ten
	return _moi(luc=now_datetime(), anh="[]", dong="[]", **o)


def ket_qua_ghi_nhan(ten):
	return {"ok": 1, "name": "", "ghi_nhan": ten, "trang_thai": "Ghi nhận, không trừ kho"}


def lan_cu(ma_gui, dau):
	"""Lần gửi này trước đó đã thành một mẻ chỉ ghi nhận: trả đúng kết quả đó, không tính lại theo tồn kho mới."""
	r = frappe.db.sql("select name, nguoi_xu, dau_gui from `tab%s` where ma_gui = %%s for update" % DT, (ma_gui,), as_dict=True)
	if not r:
		return None
	if r[0].nguoi_xu != frappe.session.user:
		frappe.throw("Mã lần gửi này thuộc người khác. Tải lại trang rồi lập phiếu.")
	if r[0].dau_gui != dau:
		frappe.throw("Lần bấm trước đã ghi nhận mẻ huỷ, màn chưa báo kịp vì rớt mạng. Vẫn cần thêm phiếu đang soạn thì bấm lưu lại.")
	return dict(ket_qua_ghi_nhan(r[0].name), da_co=1)


def viec(cac=None):
	"""Việc cần làm: giấy báo huỷ của kho mình đang chờ ghi. cac: chỉ các giấy này (ca bench)."""
	return [{"loai": "giay_huy", "ma": x.ten, "nhom": "Giấy báo huỷ chờ ghi phiếu", "tieu": "Báo huỷ %s" % (", ".join(d["ten"] or d["giay"] for d in _json(x.dong)[:2]) or "hàng"),
		"phu": " · ".join(y for y in (x.kho or x.bep, x.ly_do) if y), "ngay": str(x.ngay or ""), "tt": "cho_lam"} for x in _cua_kho(_cho_ghi(cac))]
