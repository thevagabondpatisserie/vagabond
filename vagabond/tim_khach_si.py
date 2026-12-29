"""v956 Tìm khách sỉ: phần bốn của app Marketing (anh Việt 22/12/2026, đề xuất của Marketing).

Theo dõi các quán đang chào bánh sỉ và nhắc ngày gọi lại, từ lúc mới biết tên quán tới lúc quán đặt.

    Chưa gọi -> Đã liên hệ -> Dùng thử -> Đã đặt
         \\___________|____________|____-> Không hợp     (gọi lại được: ghi lần liên hệ mới)

  - Quán đang theo luôn có MỘT người phụ trách và MỘT ngày hẹn. Đổi trạng thái chỉ bằng cách ghi lần
    liên hệ, nên quán nào cũng đọc được đã nói gì, ai nói, lúc nào.
  - Đây là sổ theo dõi trước khi thành khách. Mở đặt sỉ, giá, công nợ vẫn ở màn Khách sỉ web
    (banh_si.py); ở đây chỉ đọc số điện thoại để báo quán đã đăng ký hay đã là khách, không ghi sang.
  - Marketing và Sales cùng thấy hết để không chào trùng một quán.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import re
from datetime import timedelta

import frappe

from vagabond.bo_loc_thuan import tri, tri_sach
from vagabond.brief_thiet_ke import ngay

DT = "Vagabond Tim Khach Si"
TT_CHUA, TT_LH, TT_THU, TT_DAT, TT_KHONG = "Chưa gọi", "Đã liên hệ", "Dùng thử", "Đã đặt", "Không hợp"
TT_MO = (TT_CHUA, TT_LH, TT_THU)
TRANG_THAI = TT_MO + (TT_DAT, TT_KHONG)
KET_QUA = (TT_LH, TT_THU, TT_DAT, TT_KHONG)
KIEU = ("Quán cà phê", "Specialty coffee", "Sân vườn", "Brunch", "Tiệm trà", "Nhà hàng, khách sạn", "Khác")
MOT_TRANG = 30
TRAN_TIEN = 10 ** 9
HEN_XA = 365
TOI_DA_NK = 200


def chuan_so(s):
	"""THUẦN: số điện thoại về dạng so được: di động theo lib.sdt, số bàn giữ chữ số, bỏ mã nước."""
	from vagabond.lib import sdt
	di_dong = sdt(s)
	if di_dong:
		return di_dong
	so = re.sub(r"\D", "", str(s or ""))
	if so.startswith("84") and len(so) >= 10:
		so = "0" + so[2:]
	return so


def _gon(v, tran):
	return " ".join(str(v or "").split())[:tran]


def chuan(d):
	"""THUẦN: các ô người gõ về dạng lưu được."""
	from vagabond.ke_hoach_marketing import tien
	d = d if isinstance(d, dict) else {}
	h = ngay(d.get("ngay_hen"))
	return {"ten": _gon(d.get("ten"), 140), "khu_vuc": _gon(d.get("khu_vuc"), 140), "kieu": d.get("kieu") if d.get("kieu") in KIEU else "",
		"sdt": chuan_so(d.get("sdt")), "nguoi_lien_he": _gon(d.get("nguoi_lien_he"), 140), "ban_do": str(d.get("ban_do") or "").strip()[:500],
		"uoc_mua": tien(d.get("uoc_mua")), "ngay_hen": h.isoformat() if h else None, "phu_trach": str(d.get("phu_trach") or "").strip()}


def thieu(d, hom_nay, tt=TT_CHUA, hen_cu=None):
	"""THUẦN: ô còn thiếu hay sai. Hẹn cũ đã qua mà không đổi thì vẫn sửa được ô khác."""
	hn, h, ra = ngay(hom_nay), ngay(d.get("ngay_hen")), []
	if len(d["ten"]) < 2:
		ra.append("Tên quán")
	if not d["kieu"]:
		ra.append("Kiểu quán")
	if d["sdt"] and not 8 <= len(d["sdt"]) <= 12:
		ra.append("Số điện thoại (chưa đúng)")
	if d["ban_do"] and not re.match(r"https?://[^\s<>\"']+$", d["ban_do"]):
		ra.append("Link bản đồ (dán link bắt đầu bằng https://)")
	if d["uoc_mua"] is None or d["uoc_mua"] > TRAN_TIEN:
		ra.append("Ước mua mỗi tháng (ghi số tiền đồng)")
	if tt in TT_MO:
		if not h:
			ra.append("Ngày hẹn liên hệ")
		elif h != ngay(hen_cu) and not hn <= h <= hn + timedelta(days=HEN_XA):
			ra.append("Ngày hẹn liên hệ (từ hôm nay tới một năm)")
	if not d["phu_trach"]:
		ra.append("Người phụ trách")
	return ra


def sai_lan_goi(kq, chu, hen, hom_nay):
	"""THUẦN: câu báo khi lần liên hệ ghi chưa đủ, đủ thì rỗng."""
	hn, h = ngay(hom_nay), ngay(hen)
	if kq not in KET_QUA:
		return "Chọn kết quả của lần liên hệ."
	if len(_gon(chu, 1000)) < 3:
		return "Ghi quán không hợp vì sao, để lần sau không chào lại nhầm." if kq == TT_KHONG else "Ghi ngắn quán nói gì."
	if kq in TT_MO and not (h and hn <= h <= hn + timedelta(days=HEN_XA)):
		return "Chọn ngày hẹn gọi lại, từ hôm nay trở đi."
	return ""


def tin_nhac(ds, hom_nay):
	"""THUẦN: (tiêu đề, dòng) tin 08:20 gom mọi quán tới hẹn của MỘT người."""
	hn, dong = ngay(hom_nay), []
	for r in ds[:6]:
		tre = (hn - ngay(r["ngay_hen"])).days
		dong.append("%s%s: %s" % (r["ten"], ", " + r["khu_vuc"] if r.get("khu_vuc") else "", "trễ %d ngày" % tre if tre > 0 else "hẹn hôm nay"))
	if len(ds) > 6:
		dong.append("và %d quán nữa" % (len(ds) - 6))
	return "%d quán sỉ tới hẹn liên hệ" % len(ds), dong


# ==================================================================== PHẦN CHẠM HỆ


def _b():
	from vagabond import brief_thiet_ke
	return brief_thiet_ke


def _vai_duoc():
	from vagabond import bai_dang, banh_si
	return set(bai_dang.QUYEN_SOAN) | set(banh_si.QUYEN_SALES_SI)


def duoc_dung(user=None, vai=None):
	return bool(_vai_duoc() & set(vai if vai is not None else frappe.get_roles(user or frappe.session.user)))


def _kiem():
	if not duoc_dung():
		frappe.throw("Tìm khách sỉ dành cho Marketing, Sales, quản lý và giám đốc.", frappe.PermissionError)


def _nguoi():
	"""Người giao được: nhân viên có tài khoản và mở được màn này."""
	co = {r[0] for r in frappe.db.sql("select parent from `tabHas Role` where parenttype='User' and role in %s", (tuple(_vai_duoc()),))}
	return [r for r in _b()._nguoi_chon() if r["user"] in co]


def _kiem_phu_trach(user):
	if user not in {r["user"] for r in _nguoi()}:
		frappe.throw("Chọn người phụ trách trong danh sách Marketing, Sales và quản lý đang có tài khoản.")


def _doc_khoa(ma):
	"""Đọc SAU khi khoá dòng: hai người bấm cùng lúc thì người sau thấy bản mới."""
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy quán %s." % (ma or ""))
	return frappe.get_doc(DT, ma, for_update=True)


def _doc_nk(doc):
	try:
		ds = json.loads(doc.nhat_ky or "[]")
	except ValueError:
		ds = []
	return ds if isinstance(ds, list) else []


def _ghi_nk(doc, chu, **them):
	ds = _doc_nk(doc)
	ds.append(dict({"luc": str(_b()._bay_gio()), "nguoi": frappe.session.user, "chu": chu}, **them))
	doc.nhat_ky = json.dumps(ds[-TOI_DA_NK:], ensure_ascii=False)


def _luu(doc):
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_tim_khach_si = True
	doc.save(ignore_permissions=True)


def _link(ma=""):
	from vagabond import lien_ket_app
	return lien_ket_app.link("/tim-khach-si" + ("?mo=%s" % ma if ma else ""))


def _ben_khach_si(so):
	"""Số này đã ở màn Khách sỉ web chưa: {"khach": tên} hay {"dang_ky": trạng thái}. Chỉ đọc."""
	if not so:
		return {}
	from vagabond import banh_si
	ds = banh_si.khach_mang_so(so)
	if ds:
		return {"khach": ds[0].customer_name or ds[0].name}
	tt = frappe.db.get_value(banh_si.DT_DK, {"sdt": so}, "trang_thai", order_by="creation desc")
	return {"dang_ky": tt} if tt else {}


def _cho_man(doc, **them):
	b = _b()
	hn = b._hom_nay()
	ra = {k: doc.get(k) or "" for k in ("name", "ten", "khu_vuc", "kieu", "sdt", "nguoi_lien_he", "ban_do", "trang_thai", "phu_trach")}
	ra.update(uoc_mua=int(doc.uoc_mua or 0), ngay_hen=str(ngay(doc.ngay_hen) or ""), ban_luu=int(doc.ban_luu or 0), ten_phu_trach=b._ten(doc.phu_trach),
		tre=max(0, (hn - ngay(doc.ngay_hen)).days) if doc.ngay_hen else 0, si=_ben_khach_si(doc.sdt),
		nhat_ky=[{"luc": x.get("luc"), "nguoi": b._ten(x.get("nguoi")), "chu": x.get("chu") or "", "kq": x.get("kq") or "", "hen": x.get("hen") or ""} for x in reversed(_doc_nk(doc))])
	ra.update(them)
	return ra


def _bao_giao(doc):
	if doc.phu_trach == frappe.session.user:
		return
	from vagabond import kenh_zalo
	kenh_zalo.bao("viec", "don_web", "Quán sỉ giao cho bạn: %s" % doc.ten,
		[x for x in (doc.khu_vuc, "Hẹn liên hệ: %s" % ngay(doc.ngay_hen).strftime("%d/%m") if doc.ngay_hen else "") if x],
		ma_tin="mkt_khach_si_hen", link=_link(doc.name), khoa="tim_khach_si:giao:%s:%s" % (doc.name, doc.ban_luu),
		nguoi_giu=[[doc.phu_trach]], kiem="tim_khach_si_con_mo", nguon="%s|%s" % (doc.name, doc.phu_trach))


def con_mo(nguon):
	"""kenh_zalo.DIEU_KIEN. "mã|người": quán đang theo và vẫn của người đó. "hen:<tài khoản>": còn quán tới hẹn."""
	nguon = str(nguon or "")
	if nguon.startswith("hen:"):
		return bool(_toi_hen(nguon[4:]))
	ma, _x, u = nguon.partition("|")
	r = frappe.db.get_value(DT, ma, ["trang_thai", "phu_trach"], as_dict=True)
	return bool(r and r.trang_thai in TT_MO and r.phu_trach == u)


@frappe.whitelist()
def cai_dat():
	_kiem()
	return {"kieu": list(KIEU), "trang_thai": list(TRANG_THAI), "nguoi": _nguoi()}


@frappe.whitelist()
def danh_sach(trang_thai=None, ai=None, hen=None, tim=None, trang=1):
	"""Danh sách quán, quán đang theo xếp theo ngày hẹn gần nhất."""
	_kiem()
	hn = _b()._hom_nay()
	dk, gt = {}, {"hn": hn, "toi": frappe.session.user, "den": hn + timedelta(days=7)}
	mo = "k.trang_thai in ('%s')" % "','".join(TT_MO)
	if ai == "toi":
		dk["ai"] = "k.phu_trach = %(toi)s"
	if hen == "toi_hen":
		dk["hen"] = mo + " and k.ngay_hen <= %(hn)s"
	elif hen == "7_ngay":
		dk["hen"] = mo + " and k.ngay_hen > %(hn)s and k.ngay_hen <= %(den)s"
	tim = _gon(tim, 80)
	if tim:
		thoat = lambda s: "%" + s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
		cot = ["k.%s like %%(tim)s" % c for c in ("ten", "khu_vuc", "kieu", "nguoi_lien_he", "name")]
		gt["tim"] = thoat(tim)
		if len(re.sub(r"\D", "", tim)) >= 4:
			cot.append("k.sdt like %(so)s")
			gt["so"] = thoat(chuan_so(tim))
		dk["tim"] = " or ".join(cot)
	# "mo" là nhóm các trạng thái đang theo, đổi ra tên trạng thái trước rồi mới ghép một điều kiện.
	tru, chon = tri(tri_sach(trang_thai, ("mo",) + tuple(TRANG_THAI)))
	if chon:
		cac = {t for k in chon for t in (TT_MO if k == "mo" else (k,))}
		dk["tt"] = "ifnull(k.trang_thai, '') %s %%(tt)s" % ("not in" if tru else "in")
		gt["tt"] = tuple(sorted(cac))

	def _tu(bo=""):
		return " from `tab%s` k where " % DT + (" and ".join("(%s)" % v for k, v in dk.items() if k != bo) or "1=1")

	dem_tt = {"tat_ca": 0, "mo": 0}
	for r in frappe.db.sql("select k.trang_thai as tt, count(*) as n" + _tu("tt") + " group by k.trang_thai", gt, as_dict=True):
		dem_tt[r.tt] = int(r.n)
		dem_tt["tat_ca"] += int(r.n)
		dem_tt["mo"] += int(r.n) if r.tt in TT_MO else 0

	def _dem(bo, ds):
		cot = ", ".join("sum(%s)" % d for _k, d in ds)
		so = frappe.db.sql("select count(*), " + cot + _tu(bo), gt)[0]
		return dict([("tat_ca", int(so[0]))] + [(k, int(so[i + 1] or 0)) for i, (k, _d) in enumerate(ds)])
	dem_ai = _dem("ai", [("toi", "k.phu_trach = %(toi)s")])
	dem_hen = _dem("hen", [("toi_hen", "%s and k.ngay_hen <= %%(hn)s" % mo), ("7_ngay", "%s and k.ngay_hen > %%(hn)s and k.ngay_hen <= %%(den)s" % mo)])
	uoc = frappe.db.sql("select sum(k.uoc_mua)" + _tu() + " and " + mo, gt)[0][0]
	try:
		trang = max(1, int(trang or 1))
	except (TypeError, ValueError):
		trang = 1
	ds = frappe.db.sql("select k.name, k.ten, k.khu_vuc, k.kieu, k.trang_thai, k.ngay_hen, k.phu_trach, k.uoc_mua, k.lien_he_cuoi" + _tu()
		+ " order by (" + mo + ") desc, if(" + mo + ", k.ngay_hen, null) asc, k.modified desc, k.name desc limit %(lay)s offset %(bo)s",
		dict(gt, lay=MOT_TRANG + 1, bo=(trang - 1) * MOT_TRANG), as_dict=True)
	con_nua = len(ds) > MOT_TRANG
	b, ra = _b(), []
	for r in ds[:MOT_TRANG]:
		theo = r.trang_thai in TT_MO
		ra.append({"name": r.name, "ten": r.ten, "khu_vuc": r.khu_vuc or "", "kieu": r.kieu, "trang_thai": r.trang_thai, "ngay_hen": str(r.ngay_hen or "") if theo else "",
			"con_ngay": (ngay(r.ngay_hen) - hn).days if theo and r.ngay_hen else None, "ten_phu_trach": b._ten(r.phu_trach), "uoc_mua": int(r.uoc_mua or 0),
			"lien_he_cuoi": str(r.lien_he_cuoi or "")[:10]})
	return {"ds": ra, "dem_tt": dem_tt, "dem_ai": dem_ai, "dem_hen": dem_hen, "uoc": int(uoc or 0), "trang": trang, "con_nua": int(con_nua)}


@frappe.whitelist()
def chi_tiet(ma=None):
	_kiem()
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy quán %s." % (ma or ""))
	return _cho_man(frappe.get_doc(DT, ma))


def _chan_trung(so, tru=""):
	"""Một số điện thoại một quán: nói rõ quán nào, ai giữ. Hai người thêm cùng lúc thì cột sdt duy nhất chặn, hàm này gọi lại để ra câu báo."""
	if not so:
		return
	r = frappe.db.sql("select name, ten, trang_thai, phu_trach from `tab%s` where sdt=%%s and name!=%%s limit 1 for update" % DT, (so, tru), as_dict=True)
	if r:
		frappe.throw("Số này đã có ở quán %s (%s), %s phụ trách. Mở quán đó rồi ghi lần liên hệ, không thêm mới." % (r[0].ten, r[0].trang_thai.lower(), _b()._ten(r[0].phu_trach)))


@frappe.whitelist()
def tao(du_lieu=None, khoa_tao=None):
	"""Thêm một quán. khoa_tao do màn sinh một lần cho mỗi form nên bấm hai lần vẫn một quán."""
	_kiem()
	b = _b()
	khoa_tao = str(khoa_tao or "").strip()[:60]
	if len(khoa_tao) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi thêm lại quán.")
	khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)

	def _co_roi(khoa=""):
		r = frappe.db.sql("select name from `tab%s` where khoa_tao=%%s%s" % (DT, khoa), (khoa_tao,))
		return _cho_man(frappe.get_doc(DT, r[0][0]), da_co=1) if r else None
	co = _co_roi()
	if co:
		return co
	d = chuan(b._doc_json(du_lieu, {}))
	loi = thieu(d, b._hom_nay())
	if loi:
		frappe.throw("Còn thiếu: %s." % "; ".join(loi))
	_kiem_phu_trach(d["phu_trach"])
	_chan_trung(d["sdt"])
	doc = frappe.get_doc(dict(d, doctype=DT, trang_thai=TT_CHUA, nguoi_lap=frappe.session.user, ban_luu=1, khoa_tao=khoa_tao))
	_ghi_nk(doc, "Thêm quán vào danh sách")
	doc.flags.vgb_tim_khach_si = True
	frappe.db.savepoint("vgb_tim_si")
	try:
		doc.insert(ignore_permissions=True)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		frappe.db.rollback(save_point="vgb_tim_si")
		co = _co_roi(" for update")
		if co:
			return co
		_chan_trung(d["sdt"])
		raise
	_bao_giao(doc)
	return _cho_man(doc)


@frappe.whitelist()
def sua(ma=None, ban_luu=None, du_lieu=None):
	"""Sửa thông tin quán, dời hẹn, đổi người phụ trách. Trạng thái đổi ở lien_he."""
	_kiem()
	b = _b()
	d = chuan(b._doc_json(du_lieu, {}))
	doc = _doc_khoa(ma)
	if str(ban_luu) != str(int(doc.ban_luu or 0)):
		return _cho_man(doc, xung_dot=1)
	theo = doc.trang_thai in TT_MO
	if not theo:
		d["ngay_hen"] = None
	loi = thieu(d, b._hom_nay(), doc.trang_thai, doc.ngay_hen)
	if loi:
		frappe.throw("Còn thiếu: %s." % "; ".join(loi))
	nguoi_cu, ten = doc.phu_trach, {"ten": "tên quán", "khu_vuc": "khu vực", "kieu": "kiểu quán", "sdt": "số điện thoại", "nguoi_lien_he": "người liên hệ",
		"ban_do": "link bản đồ", "uoc_mua": "ước mua", "ngay_hen": "ngày hẹn", "phu_trach": "người phụ trách"}
	doi = [k for k in ten if str(d[k] or "") != str((ngay(doc.ngay_hen) if k == "ngay_hen" else int(doc.uoc_mua or 0) if k == "uoc_mua" else doc.get(k)) or "")]
	if not doi:
		return _cho_man(doc)
	if d["phu_trach"] != nguoi_cu:
		_kiem_phu_trach(d["phu_trach"])
	if "sdt" in doi:
		_chan_trung(d["sdt"], doc.name)
	for k in doi:
		doc.set(k, d[k])
	chu = ", ".join("%s sang %s" % (ten[k], ngay(d[k]).strftime("%d/%m") if k == "ngay_hen" else b._ten(d[k])) if k in ("ngay_hen", "phu_trach") else ten[k] for k in doi)
	_ghi_nk(doc, "Đổi " + chu)
	frappe.db.savepoint("vgb_tim_si")
	try:
		_luu(doc)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		frappe.db.rollback(save_point="vgb_tim_si")
		_chan_trung(d["sdt"], doc.name)
		raise
	if d["phu_trach"] != nguoi_cu and theo:
		_bao_giao(doc)
	return _cho_man(doc)


@frappe.whitelist()
def lien_he(ma=None, ket_qua=None, noi_dung=None, ngay_hen=None, khoa=None):
	"""Ghi một lần liên hệ: quán nói gì, kết quả, hẹn lại ngày nào. Quán đã đóng ghi lần mới là mở lại."""
	_kiem()
	b = _b()
	khoa = str(khoa or "").strip()[:60]
	if len(khoa) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi ghi lại lần liên hệ.")
	doc = _doc_khoa(ma)
	if any(x.get("khoa") == khoa for x in _doc_nk(doc)):
		return _cho_man(doc)
	loi = sai_lan_goi(ket_qua, noi_dung, ngay_hen, b._hom_nay())
	if loi:
		frappe.throw(loi)
	hen = ngay(ngay_hen).isoformat() if ket_qua in TT_MO else None
	doc.trang_thai, doc.ngay_hen, doc.lien_he_cuoi = ket_qua, hen, b._bay_gio()
	_ghi_nk(doc, str(noi_dung).strip()[:1000], kq=ket_qua, hen=hen or "", khoa=khoa)
	_luu(doc)
	return _cho_man(doc)


def _toi_hen(user=None, chi_ma=None):
	"""Quán đang theo có ngày hẹn tới hôm nay hoặc đã trễ."""
	loc = {"trang_thai": ["in", TT_MO], "ngay_hen": ["<=", _b()._hom_nay()]}
	if user:
		loc["phu_trach"] = user
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	return frappe.get_all(DT, filters=loc, fields=["name", "ten", "khu_vuc", "ngay_hen", "phu_trach", "trang_thai"], order_by="ngay_hen asc, name asc", limit_page_length=0)


def viec(nguoi, vai):
	"""Dòng Việc cần làm: quán tới hẹn của đúng người này."""
	from vagabond import viec_tu_dong as vtd
	if not _vai_duoc() & set(vai or ()):
		return []
	hn, ra = _b()._hom_nay(), []
	for r in _toi_hen(nguoi):
		tre = ngay(r.ngay_hen) < hn
		d = vtd.dong_viec("tim_khach_si", r.name, "Quán sỉ tới hẹn liên hệ", " · ".join(x for x in (r.ten, r.khu_vuc, r.trang_thai) if x), str(r.ngay_hen), tre)
		if not tre:
			d["tt"] = "cho_lam"
		ra.append(d)
	return ra


def nhac_hen(chi_ma=None):
	"""08:20 mỗi sáng: mỗi người một tin gom mọi quán tới hẹn. chi_ma: chỉ xét các quán này (ca kiểm tích hợp)."""
	from vagabond import kenh_zalo
	hn, theo = _b()._hom_nay(), {}
	for r in _toi_hen(chi_ma=chi_ma):
		theo.setdefault(r.phu_trach, []).append(r)
	for u, ds in theo.items():
		td, dong = tin_nhac(ds, hn)
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="mkt_khach_si_hen", link=_link(ds[0].name if len(ds) == 1 else ""), khoa="tim_khach_si_nhac:%s:%s" % (u, hn),
			nguoi_giu=[[u]], kiem="tim_khach_si_con_mo", nguon="hen:%s" % u)
	return len(theo)
