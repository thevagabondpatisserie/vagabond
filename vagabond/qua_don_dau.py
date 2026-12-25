"""Quà cho những đơn đặt đầu tiên của một mùa (v1043, anh Việt 25/12/2026).

Marketing xin: "Đếm chung đơn web và Pancake theo giờ đặt, tính cả đơn đã có, bỏ đơn huỷ. Đơn nào trong
150 thì tự ghi chú Tặng khăn bandana để Sales và đóng gói thấy. Đủ 150 hoặc hết hạn thì web tự ẩn phần quà."

Khai ở bản ghi Vagabond Mua Vu, mục Quà cho đơn đầu tiên: tên quà, mã bánh, số đơn, đặt trước ngày.

Cách chạy, đi nhờ lượt đồng bộ đơn của mùa (mua_vu._keo_that, 5 phút một lần), không kéo thêm lượt nào:
  1. chon(): xếp đơn theo giờ đặt, chia suất. Đơn đã giữ suất thì giữ tới khi huỷ hoặc bỏ bánh ra khỏi đơn;
     suất trả lại sang đơn đặt sớm nhất còn chờ. Sổ suất là doctype Vagabond Suat Qua, mỗi đơn một dòng.
  2. ghi_chu(): việc nền viết dòng "Tặng <tên quà>" vào ghi chú và ghi chú in của đơn. Vận đơn đọc hai ô
     này nên Sales và đóng gói thấy cùng một chữ. Viết xong một lần thì thôi, Sales xoá tay không bị viết lại.
  3. bo_qua_het(): trang khách bỏ câu nhắc tên quà khi đủ suất hoặc hết hạn.

Đơn web cũng nằm trong danh sách đơn của mùa (web đẩy đơn sang nơi giữ đơn ngay lúc khách gửi), nên không
đếm hai lần; giờ đặt của đơn web lấy giờ khách bấm gửi. Không chạm sổ cái, kho hay tiền."""

import hashlib
import re
import time
import unicodedata

import frappe
from frappe.utils import cint, get_datetime

from vagabond import cua_don, so_don_erp_thuan
from vagabond.ngay_pancake import unix_tu_iso

DT = "Vagabond Suat Qua"
MUA = "Vagabond Mua Vu"
GIU, TRA = "Đang giữ suất", "Đã trả suất"
CHO_GHI, DA_GHI, CHO_GO, DA_GO, KHONG_CAN = "Chờ ghi", "Đã ghi", "Chờ gỡ", "Đã gỡ", "Không cần ghi"
# Đơn huỷ mà ghi chú còn dòng quà: mở lại đơn thì phải gỡ, vì suất đã sang đơn khác.
CON_DONG = "Đơn huỷ, còn dòng quà"
# Đơn khách đã nhận hoặc đang trả về: ghi chú không còn ai đọc để gói hàng.
DA_GIAO = {3, 4, 5}
# Một lượt nền ghi tối đa ngần này đơn hoặc ngần này giây rồi nhường lượt sau, để không dồn lượt gọi Pancake.
MOI_LUOT, GIAY = 25, 60
LAN_LOI_TOI_DA = 10
SOAT_VANG = 10
# Pancake không có lệnh nối thêm chữ, chỉ thay cả ô ghi chú. Đơn vừa có người sửa thì chờ yên ngần này giây rồi mới viết.
YEN = 600


# ---------------------------------------------------------------- phần thuần

def _gon(s):
	return " ".join(unicodedata.normalize("NFC", str(s or "")).split())


def dong_ghi(ten_qua):
	return "Tặng " + _gon(ten_qua)


def co_qua(don, ma_hang):
	"""THUẦN. Đơn còn hiệu lực và có mã bánh được tặng."""
	from vagabond.mua_vu import BO_QUA_TT

	if cint(don.get("status")) in BO_QUA_TT:
		return False
	for it in don.get("items") or []:
		vi = it.get("variation_info") or {}
		if str(vi.get("display_id") or it.get("variation_id") or "").strip() == ma_hang and cint(it.get("quantity")) > 0:
			return True
	return False


def chon(dons, giu, ma_hang, so_don, han, gio_web=None):
	"""THUẦN. Chia suất quà.

	dons: đơn dạng Pancake; giu: tập mã đơn đang giữ suất; han: mốc unix, đặt từ mốc này trở đi là trễ
	(None là không hạn); gio_web: {mã đơn: mốc unix khách bấm gửi trên web}.
	Trả {"moi": [(mã, mốc đặt)], "tra": [mã], "vang": [mã đang giữ mà lượt này không thấy đơn]}."""
	gio_web, giu = gio_web or {}, set(giu or ())
	theo = {str(o.get("id") or "").strip(): o for o in dons or []}
	theo.pop("", None)
	tra = sorted(p for p in giu if p in theo and not co_qua(theo[p], ma_hang))
	vang = sorted(giu - set(theo))
	con = cint(so_don) - (len(giu) - len(tra))
	cho = []
	for p, o in theo.items():
		if p in giu or not co_qua(o, ma_hang):
			continue
		luc = gio_web.get(p) or unix_tu_iso(o.get("inserted_at"))
		# Không đọc được giờ đặt thì không dám hứa quà.
		if luc and (han is None or luc < han):
			cho.append((luc, p))
	return {"moi": [(p, luc) for luc, p in sorted(cho)[:max(0, con)]], "tra": tra, "vang": vang}


def them_dong(chu, dong):
	"""THUẦN. Thêm dòng quà, đã có câu đó (kể cả người gõ tay) thì để nguyên."""
	cu = str(chu or "")
	if _gon(dong).lower() in _gon(cu).lower():
		return cu
	return (cu.rstrip() + "\n" + dong) if cu.strip() else dong


def go_dong(chu, dong):
	"""THUẦN. Chỉ gỡ đúng dòng máy đã viết, câu người gõ giữ nguyên."""
	cu = str(chu or "")
	con = [d for d in cu.split("\n") if _gon(d).lower() != _gon(dong).lower()]
	return cu if len(con) == len(cu.split("\n")) else "\n".join(con).strip()


def than_ghi(o, giu, dong):
	"""THUẦN. Hai ô ghi chú cần sửa để đơn có (giu) hoặc không còn dòng quà. Rỗng là đã đúng."""
	ham, ra = them_dong if giu else go_dong, {}
	for cot in ("note", "note_print"):
		cu = str(o.get(cot) or "")
		moi = ham(cu, dong)
		if moi != cu:
			ra[cot] = moi
	return ra


def mo_lai(dons, con_dong, vua_cap):
	"""THUẦN. Đơn đã trả suất vì huỷ, nay có hiệu lực trở lại mà không được cấp lại suất."""
	from vagabond.mua_vu import BO_QUA_TT

	return sorted({str(o.get("id") or "").strip() for o in dons or [] if cint(o.get("status")) not in BO_QUA_TT} & set(con_dong) - set(vua_cap))


def dang_sua(o, bay_gio):
	"""THUẦN. Đơn vừa có người sửa trong YEN giây. Không đọc được giờ thì coi là không."""
	luc = unix_tu_iso(o.get("updated_at"))
	return bool(luc) and abs(bay_gio - luc) < YEN


def con_qua(so_don, da_giu, han, bay_gio):
	"""THUẦN. Web còn nói tới quà không."""
	return cint(da_giu) < cint(so_don) and (han is None or bay_gio < han)


def bo_cau(chu, ten_qua):
	"""THUẦN. Bỏ các câu có tên quà, câu khác giữ nguyên."""
	ten = _gon(ten_qua).lower()
	if not ten or ten not in _gon(chu).lower():
		return chu
	ra = []
	for dong in str(chu).split("\n"):
		if ten in _gon(dong).lower():
			dong = " ".join(c for c in re.split(r"(?<=[.!?])\s+", dong) if ten not in _gon(c).lower())
			if not dong.strip():
				continue
		ra.append(dong)
	return "\n".join(ra)


def bo_qua_het(khoi, ten_het):
	"""THUẦN. Khối trên trang khách sau khi quà đã hết: bỏ câu nhắc quà; khối mà cả tiêu đề chỉ nói về quà
	thì ẩn luôn. Không sửa danh sách đưa vào."""
	if not ten_het:
		return khoi
	ra = []
	for k in khoi or []:
		m = dict(k)
		for ten in ten_het:
			for o in ("nhan", "tieu_de", "noi_dung"):
				if isinstance(m.get(o), str):
					m[o] = bo_cau(m[o], ten)
		if str(k.get("tieu_de") or "").strip() and not str(m.get("tieu_de") or "").strip():
			continue
		ra.append(m)
	return ra


def loi_khai(ten_qua, ma_hang, so_don, ma_trong_mua):
	"""THUẦN. Câu lỗi khi khai quà thiếu, rỗng là được."""
	if not _gon(ten_qua):
		return ""
	if not str(ma_hang or "").strip():
		return "Quà cho đơn đầu tiên: chọn Bánh được tặng quà."
	if ma_hang not in set(ma_trong_mua or ()):
		return "Quà cho đơn đầu tiên: mã %s chưa có trong bảng sản phẩm của mùa này." % ma_hang
	if cint(so_don) <= 0:
		return "Quà cho đơn đầu tiên: điền Số đơn được tặng, lớn hơn 0. Muốn ngừng tặng thì xoá Tên quà."
	return ""


# ---------------------------------------------------------------- phần chạm hệ

def _unix(luc):
	"""Giờ lưu trong ERP (theo múi giờ của site) thành mốc unix."""
	from zoneinfo import ZoneInfo

	return int(get_datetime(luc).replace(tzinfo=ZoneInfo(frappe.utils.get_system_timezone())).timestamp()) if luc else None


def _han(ngay):
	"""Đầu ngày "Đặt trước ngày", giờ Việt Nam. Trống là không hạn."""
	from vagabond.mua_vu import _khoang_unix

	return _khoang_unix(ngay, ngay)[0] if ngay else None


def _dang_giu(mua):
	return set(frappe.get_all(DT, filters={"mua": mua, "trang_thai": GIU}, pluck="pancake_id", limit_page_length=0))


def _gio_web(pids):
	if not pids:
		return {}
	return {r.pancake_id: _unix(r.creation) for r in frappe.get_all("Vagabond Don Web",
		filters={"pancake_id": ["in", pids]}, fields=["pancake_id", "creation"], limit_page_length=0)}


def chia_suat(mua, dons):
	"""Gọi sau mỗi lượt đồng bộ đơn của mùa. Lỗi ở đây không được làm hỏng lượt đồng bộ."""
	# Khoá dòng mùa rồi mới đọc sổ suất: hai lượt đồng bộ chồng nhau không chia quá số.
	r = frappe.db.sql("select qua_ten, qua_ma_hang, qua_so_don, qua_truoc_ngay from `tab%s` where name=%%s for update" % MUA,
		(mua,), as_dict=True)
	if not r or not _gon(r[0].qua_ten) or not r[0].qua_ma_hang:
		frappe.db.commit()
		return {}
	c = r[0]
	giu = {x[0] for x in frappe.db.sql("select pancake_id from `tab%s` where mua=%%s and trang_thai=%%s for update" % DT, (mua, GIU))}
	pids = [str(o.get("id")) for o in dons or [] if o.get("id") and co_qua(o, c.qua_ma_hang)]
	web = _gio_web(pids)
	kq = chon(dons, giu, c.qua_ma_hang, c.qua_so_don, _han(c.qua_truoc_ngay), web)
	theo = {str(o.get("id")): o for o in dons or [] if o.get("id")}
	con_dong = {x[0] for x in frappe.db.sql("select pancake_id from `tab%s` where mua=%%s and ghi_chu=%%s for update" % DT, (mua, CON_DONG))}
	for p in mo_lai(dons, con_dong, [x[0] for x in kq["moi"]]):
		_xep_go(mua, p)
	# Đơn huỷ còn dòng quà mà rời danh sách mùa thì cũng soát riêng: mở lại kèm dời ngày vẫn phải gỡ.
	kq["vang"] = sorted(set(kq["vang"]) | (con_dong - set(theo)))
	for p in kq["tra"]:
		_tra_suat(mua, p, theo[p])
	for p, luc in kq["moi"]:
		_giu_suat(mua, theo[p], luc, p in web)
	frappe.db.commit()
	if kq["vang"] or frappe.db.exists(DT, {"mua": mua, "ghi_chu": ["in", [CHO_GHI, CHO_GO]], "lan_loi": ["<", LAN_LOI_TOI_DA]}):
		frappe.enqueue("vagabond.qua_don_dau.ghi_chu", queue="short", timeout=300, enqueue_after_commit=False,
			job_id="vgb_qua_don_dau_" + hashlib.md5(mua.encode()).hexdigest()[:12], deduplicate=True, mua=mua, vang=kq["vang"])
	return kq


def _lay(mua, p):
	"""Dòng suất của một đơn, đọc bằng chính lượt khoá để không thấy bản cũ. None là chưa có."""
	ten = frappe.db.get_value(DT, {"mua": mua, "pancake_id": p}, "name")
	return frappe.get_doc(DT, ten, for_update=True) if ten else None


def _xep_go(mua, p):
	d = _lay(mua, p)
	if d and d.ghi_chu == CON_DONG:
		d.db_set({"ghi_chu": CHO_GO, "lan_loi": 0})


def _giu_suat(mua, o, luc, la_web):
	p = str(o["id"])
	d = _lay(mua, p) or frappe.new_doc(DT)
	d.update({"mua": mua, "pancake_id": p, "ma_don": str(o.get("display_id") or p), "gio_dat": so_don_erp_thuan.tu_unix_vn(luc),
		"nguon": "Web" if la_web else "Sales", "trang_thai": GIU, "lan_loi": 0,
		"ghi_chu": KHONG_CAN if cint(o.get("status")) in DA_GIAO else CHO_GHI})
	d.save(ignore_permissions=True)


def _tra_suat(mua, p, o):
	"""Đơn huỷ thì để nguyên ghi chú, nhớ là còn dòng quà; đơn còn mà bỏ bánh ra thì gỡ dòng quà."""
	from vagabond.mua_vu import BO_QUA_TT

	d = _lay(mua, p)
	if not d or d.trang_thai != GIU:
		return
	d.trang_thai = TRA
	d.lan_loi = 0
	if o is None:
		d.ghi_chu = KHONG_CAN
	elif d.ghi_chu in (CHO_GHI, DA_GHI):
		# Chờ ghi cũng có thể đã lên đơn rồi mới hỏng ở bước đọc lại, nên vẫn coi như có dòng quà.
		d.ghi_chu = CON_DONG if cint(o.get("status")) in BO_QUA_TT else CHO_GO
	d.save(ignore_permissions=True)


def _mang():
	import requests

	from vagabond.lib import cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		raise ValueError("Chưa điền khoá Pancake trong Cài đặt.")
	return cua_don.qua(requests), c, k


def _doc(p):
	"""Đơn hiện tại, None là đơn không còn (404)."""
	from vagabond.lib import PANCAKE, TIMEOUT

	m, c, k = _mang()
	r = m.get("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, p), params={"api_key": k}, timeout=TIMEOUT)
	if r.status_code == 404:
		return None
	o = (r.json() or {}).get("data") if r.status_code == 200 else None
	if not isinstance(o, dict) or str(o.get("id") or "") != str(p) or not isinstance(o.get("items"), list):
		raise ValueError("Đọc đơn %s chưa được (HTTP %s)." % (p, r.status_code))
	return o


def _viet(p, than):
	from vagabond.lib import PANCAKE, TIMEOUT

	m, c, k = _mang()
	r = m.put("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, p), params={"api_key": k}, json=than, timeout=TIMEOUT)
	if r.status_code not in (200, 201):
		raise ValueError("Ghi đơn %s chưa được (HTTP %s)." % (p, r.status_code))


def _sua_ghi_chu(p, o, giu, dong):
	"""Đưa hai ô ghi chú về đúng. Trả False là đơn đang có người sửa, để lượt sau.

	Đơn ERP: đọc và ghi trong một lần khoá, không mất chữ của ai. Đơn Pancake: API chỉ thay cả ô, không khoá
	được, nên chờ đơn yên, đọc sát lúc ghi, ghi xong đọc lại; bị ghi đè mất dòng quà thì lượt sau làm lại."""
	if cua_don.la_ma(p):
		cua_don.sua(p, lambda moi: than_ghi(moi, giu, dong))
		return True
	than = than_ghi(o, giu, dong)
	if not than:
		return True
	if dang_sua(o, time.time()):
		return False
	_viet(p, than)
	sau = _doc(p)
	if sau is not None and than_ghi(sau, giu, dong):
		raise ValueError("Đơn %s đọc lại chưa đúng dòng quà." % p)
	return True


def _mot_don(d, dong, ma_hang):
	"""Viết hoặc gỡ dòng quà của một suất. Đọc bản mới nhất rồi mới sửa để giữ chữ Sales vừa gõ."""
	from vagabond.mua_vu import BO_QUA_TT

	o, giu = _doc(d.pancake_id), d.trang_thai == GIU
	if giu and (o is None or not co_qua(o, ma_hang)):
		_tra_suat(d.mua, d.pancake_id, o)
		return
	if o is None or cint(o.get("status")) in DA_GIAO:
		d.db_set("ghi_chu", KHONG_CAN)
		return
	if not giu and cint(o.get("status")) in BO_QUA_TT:
		d.db_set("ghi_chu", CON_DONG)
		return
	if _sua_ghi_chu(d.pancake_id, o, giu, dong):
		d.db_set({"ghi_chu": DA_GHI if giu else DA_GO, "lan_loi": 0})


def _soat_vang(mua, p, ma_hang):
	"""Đơn không còn trong danh sách mùa: đọc riêng rồi trả suất hoặc gỡ dòng quà. Khoá dòng suất trước khi đọc đơn."""
	from vagabond.mua_vu import BO_QUA_TT

	d = _lay(mua, p)
	if not d or (d.trang_thai != GIU and d.ghi_chu != CON_DONG):
		return
	o = _doc(p)
	if d.trang_thai == GIU:
		if o is None or not co_qua(o, ma_hang):
			_tra_suat(mua, p, o)
	elif o is None:
		d.db_set("ghi_chu", KHONG_CAN)
	elif cint(o.get("status")) not in BO_QUA_TT:
		d.db_set({"ghi_chu": CHO_GO, "lan_loi": 0})


def ghi_chu(mua, vang=None):
	"""Việc nền: soát suất của đơn không còn trong danh sách mùa, rồi viết dòng quà lên đơn."""
	import random

	from vagabond import pancake_nhip
	from vagabond.lib import giau_khoa

	c = frappe.db.get_value(MUA, mua, ["qua_ten", "qua_ma_hang"], as_dict=True)
	if not c or not _gon(c.qua_ten) or not c.qua_ma_hang or pancake_nhip.con_nghi():
		return
	het = time.monotonic() + GIAY
	# Bốc ngẫu nhiên để danh sách dài thì lượt nào cũng tới lượt đơn khác nhau.
	for p in random.sample(list(vang or []), min(SOAT_VANG, len(vang or []))):
		try:
			_soat_vang(mua, p, c.qua_ma_hang)
			frappe.db.commit()
		except Exception:
			# Chưa đọc được đơn thì chưa trả suất, lượt sau soát lại.
			frappe.db.rollback()
	for ten in frappe.get_all(DT, filters={"mua": mua, "ghi_chu": ["in", [CHO_GHI, CHO_GO]], "lan_loi": ["<", LAN_LOI_TOI_DA]},
		order_by="lan_loi asc, gio_dat asc", pluck="name", limit_page_length=MOI_LUOT):
		if time.monotonic() > het:
			break
		try:
			d = frappe.get_doc(DT, ten, for_update=True)
			if d.ghi_chu in (CHO_GHI, CHO_GO):
				_mot_don(d, dong_ghi(c.qua_ten), c.qua_ma_hang)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			lan = cint(frappe.db.get_value(DT, ten, "lan_loi")) + 1
			frappe.db.set_value(DT, ten, "lan_loi", lan)
			if lan == LAN_LOI_TOI_DA:
				frappe.log_error(title="Vagabond: chưa ghi được dòng quà lên đơn",
					message=giau_khoa("%s\n%s" % (ten, frappe.get_traceback())))
			frappe.db.commit()


def tinh_trang(doc):
	"""Dòng quà ở đầu màn Kiểm bánh theo mùa. None là mùa không khai quà."""
	if not _gon(doc.get("qua_ten")) or not doc.get("qua_ma_hang"):
		return None
	da, han = len(_dang_giu(doc.name)), _han(doc.get("qua_truoc_ngay"))
	return {"ten": _gon(doc.qua_ten), "so": cint(doc.qua_so_don), "da": da, "truoc_ngay": str(doc.get("qua_truoc_ngay") or ""),
		"con": 1 if con_qua(doc.qua_so_don, da, han, time.time()) else 0,
		"loi": frappe.db.count(DT, {"mua": doc.name, "trang_thai": GIU, "ghi_chu": CHO_GHI, "lan_loi": [">=", LAN_LOI_TOI_DA]})}


def ten_qua_het(cac_mua=None):
	"""Tên các món quà đã hết suất hoặc hết hạn, để trang khách bỏ câu nhắc. Mùa khác còn tặng món cùng tên thì giữ."""
	loc = {"qua_ten": ["is", "set"], "qua_ma_hang": ["is", "set"]}
	if cac_mua is not None:
		loc["name"] = ["in", cac_mua]
	con, het = set(), {}
	for m in frappe.get_all(MUA, filters=loc, fields=["name", "qua_ten", "qua_so_don", "qua_truoc_ngay"], limit_page_length=0):
		ten = _gon(m.qua_ten)
		if con_qua(m.qua_so_don, len(_dang_giu(m.name)), _han(m.qua_truoc_ngay), time.time()):
			con.add(ten.lower())
		else:
			het[ten.lower()] = ten
	return [ten for k, ten in het.items() if k not in con]


def khoi_cho_web(khoi):
	"""Dùng ở noi_dung_web.cong_khai. Hỏng thì giữ nguyên khối, trang khách không được trắng vì phần quà."""
	try:
		return bo_qua_het(khoi, ten_qua_het())
	except Exception:
		frappe.log_error(title="Vagabond: không đọc được suất quà của mùa", message=frappe.get_traceback())
		return khoi
