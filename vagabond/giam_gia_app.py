"""v958 Giảm giá Food App: phần năm của app Marketing (anh Việt 22/12/2026, đề xuất của Marketing).

Máy đọc 28 ngày bán của từng món trên GrabFood, ShopeeFood (grab_qc._mon, cùng số với màn Lãi và quảng
cáo Food App), tính lãi còn lại nếu giảm giá, đề xuất món nên giảm và mức giảm. Marketing chọn mức, số
ngày rồi gửi; đợt nào cũng phải giám đốc duyệt mới chạy.

    Chờ giám đốc duyệt -> Chờ cài trên sàn -> Đã cài -> Đã kết thúc (tự hết khi qua ngày cuối)
              \\-> Trả lại -> gửi lại

Sàn không mở đường cài khuyến mại cho hệ thống ngoài: sau khi duyệt, Marketing tự cài trên app của sàn rồi
bấm Đã cài. Màn này không gọi sàn, không đổi giá món, không ghi sổ.
"""

import json
from datetime import timedelta

import frappe
from vagabond.quyen_vao import kiem_doc_o

from vagabond import grab_lai as GL
from vagabond import grab_lai_thuan as TL
from vagabond import grab_qc as QC
from vagabond import giam_gia_app_thuan as T
from vagabond.brief_thiet_ke import ngay

from vagabond.bo_loc_luu import dk_sql

DT = "Vagabond Giam Gia App"
MOT_TRANG = 30
TRUOC_TOI_DA = 60
KHOA = "vgb_giam_gia_app"


def _b():
	from vagabond import brief_thiet_ke
	return brief_thiet_ke


def _bac():
	"""(lập được, giám đốc)."""
	from vagabond import bai_dang as bd
	vai = set(frappe.get_roles())
	return bool(vai & set(QC.LAP)), bd.la_giam_doc(vai)


def _kiem_xem():
	GL._kiem(GL.XEM, "xem giảm giá Food App")


def _tien(n):
	return "{:,}".format(int(round(n or 0))).replace(",", ".")


# ------------------------------------------------------------------ đọc số


def _tinh(merchant, chi=None):
	"""Số từng món 28 ngày gần nhất tới hôm qua. chi: {"nguon": [...], "lai": [...]} của ca bench."""
	den = _b()._hom_nay() - timedelta(days=1)
	tu = den - timedelta(days=T.NGAY_XEM - 1)
	kenh = GL.kenh_cua(merchant)
	theo = GL._theo_ngay(merchant, tu, den, None if chi is None else chi.get("lai"))
	co = [r for r in theo.values() if r.get("trang_thai") != TL.TT_THIEU]
	mon = [x for x in (T.so_mon(m, len(co)) for m in QC._mon(merchant, tu, den, chi, kenh)) if x]
	return {"kenh": kenh, "mon": mon, "so_ngay": len(co), "tu": tu, "den": max((r["ngay"] for r in co), default=None),
		"so_don": sum(int(r.get("so_don") or 0) for r in co), "so_don_du": sum(int(r.get("so_don_du") or 0) for r in co)}


def _mon_man(s, ban_ds):
	nhom, muc, ly = T.xet(s, ban_ds)
	r = {k: s[k] for k in ("item", "ten", "anh", "ban", "ban_du", "ton", "co_kho", "so_ngay", "du")}
	r.update(nhom=nhom, muc=muc, ly_do=ly, bang=T.bang(s))
	if s["du"]:
		r.update(gia=round(s["gia"]), tra=round(s["tra"]), lai_nay=round(s["lai_nay"]), dang_giam=round(s["dang_giam"]), tuan=round(s["ban"] / float(s["so_ngay"]) * 7, 1))
	return r


def _dang_co(merchant, item="", tru="", khoa=""):
	"""Đợt chưa xong của cửa hàng: đang chờ duyệt, chờ cài hoặc đang chạy."""
	return frappe.db.sql("""select name, item, trang_thai, muc, tu_ngay, den_ngay from `tab%s` where merchant=%%s %s and name!=%%s
		and (trang_thai=%%s or (trang_thai in (%%s, %%s) and den_ngay>=%%s))%s""" % (DT, "and item=%s" if item else "", khoa),
		[merchant] + ([item] if item else []) + [tru, T.TT_CHO, T.TT_CAI, T.TT_DA, _b()._hom_nay()], as_dict=True)


@frappe.whitelist()
def de_xuat(merchant="", kenh=""):
	"""Đề xuất theo món của một cửa hàng trên một sàn."""
	kiem_doc_o("GIAMGIA", lambda: _kiem_xem())
	return _de_xuat(merchant, kenh)


def _de_xuat(merchant="", kenh="", chi=None):
	tat_ca = GL._cua_hang(None if chi is None else chi.get("lai"))
	theo = {m: k for k, m in tat_ca}
	if merchant not in theo or (kenh and theo[merchant] != kenh):
		merchant = next((m for k, m in tat_ca if not kenh or k == kenh), "")
	kenh = theo.get(merchant) or GL.KENH_GRAB
	lap, gd = _bac()
	ra = {"merchant": merchant, "kenh": kenh, "kenh_ds": [k for k in GL.KENH_DS if k in theo.values()], "lap": int(lap or gd), "gd": int(gd),
		"cua_hang": [{"ma": m, "ten": GL.ten_cua_hang(m, k)} for k, m in tat_ca if k == kenh], "mon": [], "so_ngay": 0, "so_don": 0, "so_don_du": 0,
		"den": "", "tran": T.TRAN_GIAM, "san": T.LAI_TOI_THIEU, "cho_duyet": frappe.db.count(DT, {"trang_thai": T.TT_CHO}), "cho_cai": _dem_cai()}
	if not merchant:
		return ra
	d = _tinh(merchant, chi)
	ban = [s["ban"] for s in d["mon"]]
	dot = {r.item: r for r in _dang_co(merchant)}
	for s in d["mon"]:
		r = _mon_man(s, ban)
		if s["item"] in dot:
			x = dot[s["item"]]
			r["dot"] = {"ma": x.name, "tt": x.trang_thai, "muc": int(x.muc)}
		ra["mon"].append(r)
	ra["mon"].sort(key=lambda r: (T.NHOM.index(r["nhom"]), -r["ban"], r["ten"]))
	ra.update({k: d[k] for k in ("so_ngay", "so_don", "so_don_du")}, den=str(d["den"] or ""))
	return ra


def _dem_cai():
	return frappe.db.count(DT, {"trang_thai": T.TT_CAI, "den_ngay": [">=", _b()._hom_nay()]})


# ------------------------------------------------------------------ các đợt


def _tt(doc):
	return T.tt_xem(doc.trang_thai, ngay(doc.den_ngay), _b()._hom_nay())


def _quyen(doc):
	return T.quyen({"trang_thai": _tt(doc), "nguoi_lap": doc.nguoi_lap, "con": ngay(doc.den_ngay) > _b()._hom_nay()}, frappe.session.user, *_bac())


def _doc_khoa(ma):
	"""Đọc đợt SAU khi khoá dòng: hai người bấm cùng lúc thì người sau thấy bản mới."""
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy đợt giảm giá %s." % (ma or ""))
	return frappe.get_doc(DT, ma, for_update=True)


def _doi(doc, ban_luu):
	return str(ban_luu) != str(int(doc.ban_luu or 0))


def _luu(doc, chu, tt=None):
	if tt:
		doc.trang_thai = tt
	_b()._ghi_nk(doc, chu)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_giam_gia_app = True
	doc.save(ignore_permissions=True)


def _so_luu(doc):
	try:
		x = json.loads(doc.so or "{}")
	except ValueError:
		x = {}
	return x if isinstance(x, dict) else {}


def _khoang(tu, den):
	return "%s đến %s" % (ngay(tu).strftime("%d/%m"), ngay(den).strftime("%d/%m"))


def _link(ma=""):
	from vagabond import lien_ket_app
	return lien_ket_app.link("/giam-gia-food-app" + ("?mo=%s" % ma if ma else ""))


def con_mo(nguon):
	"""kenh_zalo.DIEU_KIEN. "mã|trạng thái": đợt còn ở bước đó."""
	ma, _x, tt = str(nguon or "").partition("|")
	return frappe.db.get_value(DT, ma, "trang_thai") == tt


def _bao(doc, viec, nguoi, them=""):
	"""Zalo riêng cho đúng người tới lượt. Không tự báo chính mình."""
	nguoi = [u for u in dict.fromkeys(nguoi or []) if u and u != frappe.session.user]
	if not nguoi:
		return
	from vagabond import kenh_zalo
	so = _so_luu(doc)
	td = {"gd": "Giảm giá Food App chờ giám đốc duyệt: %s giảm %d%%", "duyet": "Đã duyệt giảm giá, cài trên sàn: %s giảm %d%%", "tra": "Giảm giá bị trả lại: %s giảm %d%%"}[viec] % (doc.ten_mon, int(doc.muc))
	dong = ["%s %s, %s" % (doc.kenh, doc.ten_cua_hang, _khoang(doc.tu_ngay, doc.den_ngay))]
	if viec == "gd":
		dong.append("Lãi mỗi phần %s đ còn %s đ, cần bán thêm %d%% để tổng lãi không giảm." % (_tien(so.get("lai_nay")), _tien(so.get("lai")), int(so.get("them") or 0)))
	if them:
		dong.append(them)
	chung = dict(link=_link(doc.name), khoa="giam_gia_app:%s:%s:%s" % (viec, doc.name, doc.ban_luu), nguoi_giu=[nguoi], kiem="giam_gia_app_con_mo", nguon="%s|%s" % (doc.name, doc.trang_thai))
	if viec == "gd":
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="bgd_giam_gia_app", **chung)
	else:
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="mkt_giam_gia_app", **chung)


def _ket_qua(doc, chi=None):
	"""Số thật từ ngày cài: đang chạy thì tới báo cáo mới nhất, hết đợt thì cả đợt. None: chưa có báo cáo nào."""
	if doc.trang_thai != T.TT_DA or not doc.cai_luc:
		return None
	tu, den = max(ngay(doc.tu_ngay), ngay(doc.cai_luc)), min(ngay(doc.den_ngay), _b()._hom_nay() - timedelta(days=1))
	tong = (ngay(doc.den_ngay) - tu).days + 1
	if den < tu:
		return None
	co = [r["ngay"] for r in GL._theo_ngay(doc.merchant, tu, den, None if chi is None else chi.get("lai")).values() if r.get("trang_thai") != TL.TT_THIEU]
	if not co:
		return None
	mon = next((m for m in QC._mon(doc.merchant, tu, den, chi, doc.kenh) if m["item"] == doc.item), None)
	so = _so_luu(doc)
	r = T.ket_qua(T.so_mon(mon, len(co)) if mon else None, float(so.get("ban_ngay") or 0), float(so.get("lai_nay") or 0), len(co))
	return dict(r, tu=str(tu), den=str(max(co)), tong_ngay=tong)


def _cho_man(doc, chi=None, **them):
	b = _b()
	try:
		nk = json.loads(doc.nhat_ky or "[]")
	except ValueError:
		nk = []
	ra = {k: doc.get(k) or "" for k in ("name", "kenh", "merchant", "ten_cua_hang", "item", "ten_mon", "anh", "ghi_chu", "ly_do_tra", "ly_do_huy")}
	ra.update(muc=int(doc.muc or 0), tu_ngay=str(ngay(doc.tu_ngay)), den_ngay=str(ngay(doc.den_ngay)), so_ngay=(ngay(doc.den_ngay) - ngay(doc.tu_ngay)).days + 1,
		trang_thai=_tt(doc), so=_so_luu(doc), ban_luu=int(doc.ban_luu or 0), ten_lap=b._ten(doc.nguoi_lap), ten_duyet=b._ten(doc.nguoi_duyet), quyen=_quyen(doc),
		ket_qua=_ket_qua(doc, chi), nhat_ky=[dict(x, nguoi=b._ten(x.get("nguoi"))) for x in reversed(nk)])
	if doc.trang_thai in (T.TT_CHO, T.TT_TRA):
		# Số đọc lại lúc mở màn: giá vốn, tồn có thể đã đổi từ lúc gửi.
		d = _tinh(doc.merchant, chi)
		s = next((x for x in d["mon"] if x["item"] == doc.item), None)
		ra["nay"] = _mon_man(s, [x["ban"] for x in d["mon"]]) if s else None
	ra.update(them)
	return ra


@frappe.whitelist()
def danh_sach(trang_thai="", kenh="", khoang="", tim="", trang=1):
	"""Các đợt giảm giá, đợt đang cần người xử đứng trước."""
	kiem_doc_o("GIAMGIA", lambda: _kiem_xem())
	hn = _b()._hom_nay()
	tt = "(case when k.den_ngay < %%(hn)s and k.trang_thai='%s' then '%s' when k.den_ngay < %%(hn)s and k.trang_thai='%s' then '%s' else k.trang_thai end)" % (T.TT_DA, T.TT_XONG, T.TT_CAI, T.TT_LO)
	dk, gt = {}, {"hn": hn, "tt": trang_thai, "kenh": kenh, "d30": hn - timedelta(days=30), "d90": hn - timedelta(days=90)}
	m, v = dk_sql(tt, trang_thai, T.TRANG_THAI, "tt")
	if m:
		dk["tt"], gt["tt"] = m, v
	if kenh in GL.KENH_DS:
		dk["kenh"] = "k.kenh = %(kenh)s"
	if khoang in ("d30", "d90"):
		dk["khoang"] = "k.den_ngay >= %%(%s)s" % khoang
	tim = " ".join(str(tim or "").split())[:80]
	if tim:
		gt["tim"] = "%" + tim.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
		dk["tim"] = "k.ten_mon like %(tim)s or k.item like %(tim)s or k.ten_cua_hang like %(tim)s"

	def _tu(bo=""):
		return " from `tab%s` k where " % DT + (" and ".join("(%s)" % v for k, v in dk.items() if k != bo) or "1=1")

	def _dem(bo, cot):
		r = {str(x[0]): int(x[1]) for x in frappe.db.sql("select %s, count(*)" % cot + _tu(bo) + " group by 1", gt)}
		return dict(r, tat_ca=sum(r.values()))
	try:
		trang = max(1, int(trang or 1))
	except (TypeError, ValueError):
		trang = 1
	ds = frappe.db.sql("select k.name, k.kenh, k.ten_cua_hang, k.ten_mon, k.anh, k.muc, k.tu_ngay, k.den_ngay, k.so, k.nguoi_lap, " + tt + " as tt" + _tu()
		+ " order by field(" + tt + ", %(o1)s, %(o2)s, %(o3)s, %(o4)s) = 0, field(" + tt + ", %(o1)s, %(o2)s, %(o3)s, %(o4)s), k.den_ngay desc, k.name desc limit %(lay)s offset %(bo)s",
		dict(gt, o1=T.TT_CHO, o2=T.TT_CAI, o3=T.TT_TRA, o4=T.TT_DA, lay=MOT_TRANG + 1, bo=(trang - 1) * MOT_TRANG), as_dict=True)
	ra = []
	for r in ds[:MOT_TRANG]:
		so = _so_luu(r)
		ra.append({"name": r.name, "kenh": r.kenh, "ten_cua_hang": r.ten_cua_hang, "ten_mon": r.ten_mon, "anh": r.anh or "", "muc": int(r.muc), "tu_ngay": str(r.tu_ngay),
			"den_ngay": str(r.den_ngay), "trang_thai": r.tt, "lai": so.get("lai"), "them": so.get("them"), "ten_lap": _b()._ten(r.nguoi_lap)})
	return {"ds": ra, "dem_tt": _dem("tt", tt), "dem_kenh": _dem("kenh", "k.kenh"), "trang": trang, "con_nua": int(len(ds) > MOT_TRANG)}


@frappe.whitelist()
def chi_tiet(ma=None):
	kiem_doc_o("GIAMGIA", lambda: _kiem_xem())
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy đợt giảm giá %s." % (ma or ""))
	return _cho_man(frappe.get_doc(DT, ma))


def _nguyen(v):
	try:
		return int(v)
	except (TypeError, ValueError):
		return 0


@frappe.whitelist()
def gui(du_lieu=None, khoa_tao=None, ma=None, ban_luu=None):
	"""Gửi giám đốc duyệt: lập đợt mới, hoặc sửa đợt chờ duyệt hay bị trả lại rồi gửi lại. Số lãi tính lại ở máy chủ."""
	return _gui(du_lieu, khoa_tao, ma, ban_luu)


def _gui(du_lieu=None, khoa_tao=None, ma=None, ban_luu=None, chi=None):
	lap, gd = _bac()
	if not (lap or gd):
		frappe.throw("Lập đợt giảm giá dành cho Marketing và giám đốc.", frappe.PermissionError)
	# Khoá TRƯỚC khi đọc và khoá dòng: hai người gửi cùng lúc xếp hàng, không ai chờ chéo ai.
	if not frappe.db.sql("select get_lock(%s, 10)", KHOA)[0][0]:
		frappe.throw("Đang có người gửi đợt giảm giá khác, thử lại sau ít giây.")
	try:
		return _gui_trong_khoa(du_lieu, khoa_tao, ma, ban_luu, chi)
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA)


def _gui_trong_khoa(du_lieu, khoa_tao, ma, ban_luu, chi):
	b, d = _b(), _b()._doc_json(du_lieu, {})
	doc = None
	if ma:
		doc = _doc_khoa(ma)
		if _doi(doc, ban_luu) or doc.trang_thai not in (T.TT_CHO, T.TT_TRA):
			return _cho_man(doc, chi, xung_dot=1)
		if not _quyen(doc)["sua"]:
			frappe.throw("Chỉ người lập hoặc giám đốc sửa đợt này.", frappe.PermissionError)
		merchant, item = doc.merchant, doc.item
	else:
		khoa_tao = str(khoa_tao or "").strip()[:60]
		if len(khoa_tao) < 8:
			frappe.throw("Màn này đã cũ. Tải lại app rồi lập lại đợt.")
		khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)
		merchant, item = str(d.get("merchant") or ""), str(d.get("item") or "")
	muc, so_ngay, tu, hn = _nguyen(d.get("muc")), _nguyen(d.get("so_ngay")), ngay(d.get("tu_ngay")), b._hom_nay()
	if muc not in T.MUC:
		frappe.throw("Chọn mức giảm 5%, 10%, 15% hoặc 20%.")
	if so_ngay not in T.SO_NGAY:
		frappe.throw("Chọn chạy 3, 5 hoặc 7 ngày.")
	if not tu or not hn <= tu <= hn + timedelta(days=TRUOC_TOI_DA):
		frappe.throw("Chọn ngày bắt đầu từ hôm nay tới %d ngày nữa." % TRUOC_TOI_DA)
	if not doc:
		co = frappe.db.sql("select name from `tab%s` where khoa_tao=%%s for update" % DT, (khoa_tao,))
		if co:
			return _cho_man(frappe.get_doc(DT, co[0][0], for_update=True), chi)
	trung = _dang_co(merchant, item, doc.name if doc else "", " for update")
	if trung:
		frappe.throw("Món này đang có đợt giảm %d%% (%s, %s). Chờ đợt đó xong hoặc huỷ đợt đó rồi lập đợt mới." % (int(trung[0].muc), trung[0].trang_thai.lower(), _khoang(trung[0].tu_ngay, trung[0].den_ngay)))
	so = _tinh(merchant, chi)
	s = next((x for x in so["mon"] if x["item"] == item), None)
	if not s:
		frappe.throw("Món này chưa bán được phần nào ở cửa hàng này trong %d ngày qua nên chưa tính được lãi." % T.NGAY_XEM)
	if not s["du"]:
		frappe.throw("Món này chưa đủ giá vốn thật nên chưa tính được lãi. Nhờ Kế toán giá thành kiểm giá vốn trước.")
	if muc > T.toi_da(s):
		frappe.throw("Giảm %d%% thì lãi thấp hơn %d%% giá bán. Mức giảm cao nhất của món này là %d%%." % (muc, T.LAI_TOI_THIEU, T.toi_da(s)))
	r = next(x for x in T.bang(s) if x["muc"] == muc)
	luu = dict(r, gia_nay=round(s["tra"]), lai_nay=round(s["lai_nay"]), ban=s["ban"], ban_du=s["ban_du"], so_ngay_doc=s["so_ngay"], ban_ngay=s["ban"] / float(s["so_ngay"]), ton=s["ton"])
	moi = {"muc": muc, "tu_ngay": tu, "den_ngay": tu + timedelta(days=so_ngay - 1), "ghi_chu": str(d.get("ghi_chu") or "").strip()[:500], "so": json.dumps(luu)}
	chu = "Gửi giám đốc duyệt giảm %d%%, %s" % (muc, _khoang(moi["tu_ngay"], moi["den_ngay"]))
	if doc:
		doc.update(dict(moi, ly_do_tra=""))
		_luu(doc, chu, T.TT_CHO)
	else:
		doc = frappe.get_doc(dict(moi, doctype=DT, kenh=so["kenh"], merchant=merchant, ten_cua_hang=GL.ten_cua_hang(merchant, so["kenh"]), item=item, ten_mon=s["ten"], anh=s["anh"],
			trang_thai=T.TT_CHO, nguoi_lap=frappe.session.user, ban_luu=1, khoa_tao=khoa_tao))
		b._ghi_nk(doc, chu)
		doc.flags.vgb_giam_gia_app = True
		doc.insert(ignore_permissions=True)
	_bao(doc, "gd", b._nguoi_gd())
	return _cho_man(doc, chi)


def _buoc(ma, ban_luu, viec, cau, chi=None):
	"""Khoá đợt, kiểm còn đúng bản đang xem và đúng quyền. Trả (đợt, kết quả trả sớm)."""
	_kiem_xem()
	doc = _doc_khoa(ma)
	if _doi(doc, ban_luu):
		return doc, _cho_man(doc, chi, xung_dot=1)
	if not _quyen(doc)[viec]:
		frappe.throw(cau, frappe.PermissionError)
	return doc, None


@frappe.whitelist()
def duyet(ma=None, ban_luu=None):
	"""Giám đốc duyệt đúng số đang thấy. Ngày bắt đầu đã qua thì đợt dời sang chạy từ hôm nay, giữ số ngày."""
	return _duyet(ma, ban_luu)


def _duyet(ma, ban_luu, chi=None):
	doc, som = _buoc(ma, ban_luu, "duyet", "Chỉ giám đốc duyệt đợt giảm giá đang chờ duyệt.", chi)
	if som:
		return som
	hn, chu = _b()._hom_nay(), "Duyệt giảm %d%%" % int(doc.muc)
	if ngay(doc.tu_ngay) < hn:
		n = (ngay(doc.den_ngay) - ngay(doc.tu_ngay)).days
		doc.tu_ngay, doc.den_ngay = hn, hn + timedelta(days=n)
		chu += ", dời sang chạy %s" % _khoang(doc.tu_ngay, doc.den_ngay)
	doc.nguoi_duyet, doc.duyet_luc = frappe.session.user, _b()._bay_gio()
	_luu(doc, chu, T.TT_CAI)
	_bao(doc, "duyet", [doc.nguoi_lap])
	return _cho_man(doc, chi)


@frappe.whitelist()
def tra_lai(ma=None, ban_luu=None, ly_do=None):
	doc, som = _buoc(ma, ban_luu, "tra", "Chỉ giám đốc trả lại đợt giảm giá đang chờ duyệt.")
	if som:
		return som
	ly_do = str(ly_do or "").strip()[:500]
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để Marketing biết sửa gì.")
	doc.ly_do_tra = ly_do
	_luu(doc, "Trả lại: " + ly_do, T.TT_TRA)
	_bao(doc, "tra", [doc.nguoi_lap], "Lý do: " + ly_do)
	return _cho_man(doc)


@frappe.whitelist()
def da_cai(ma=None, ban_luu=None):
	"""Marketing đã tự cài mức giảm trên app của sàn."""
	doc, som = _buoc(ma, ban_luu, "cai", "Chỉ Marketing và giám đốc bấm Đã cài, khi đợt đã duyệt và còn trong ngày chạy.")
	if som:
		return som
	doc.nguoi_cai, doc.cai_luc = frappe.session.user, _b()._bay_gio()
	_luu(doc, "Đã cài trên %s" % doc.kenh, T.TT_DA)
	return _cho_man(doc)


@frappe.whitelist()
def huy(ma=None, ban_luu=None, ly_do=None):
	"""Huỷ đợt chưa chạy."""
	return _dong_dot(ma, ban_luu, ly_do, "huy", "Chỉ người lập hoặc giám đốc huỷ được đợt chưa chạy.")


@frappe.whitelist()
def dung_som(ma=None, ban_luu=None, ly_do=None):
	"""Tắt giảm giá trước hạn. Đợt chưa tới ngày chạy thì thành Đã huỷ, đang chạy thì ngày cuối là hôm nay."""
	return _dong_dot(ma, ban_luu, ly_do, "dung", "Chỉ Marketing và giám đốc dừng được đợt đang chạy.")


def _dong_dot(ma, ban_luu, ly_do, viec, cau):
	doc, som = _buoc(ma, ban_luu, viec, cau)
	if som:
		return som
	ly_do, hn = str(ly_do or "").strip()[:500], _b()._hom_nay()
	if len(ly_do) < 3:
		frappe.throw("Ghi ngắn vì sao %s đợt này." % ("huỷ" if viec == "huy" else "dừng"))
	doc.ly_do_huy = ly_do
	if viec == "dung" and ngay(doc.tu_ngay) <= hn:
		doc.den_ngay = min(ngay(doc.den_ngay), hn)
		_luu(doc, "Dừng sớm, ngày cuối %s: %s" % (hn.strftime("%d/%m"), ly_do))
	else:
		_luu(doc, "Huỷ: " + ly_do, T.TT_HUY)
	return _cho_man(doc)


def viec(nguoi, vai):
	"""Dòng Việc cần làm: giám đốc thấy đợt chờ duyệt; người lập thấy đợt bị trả lại và đợt đã duyệt chờ cài."""
	from vagabond import bai_dang as bd
	from vagabond import viec_tu_dong as vtd
	vai, hn, ra = set(vai or ()), _b()._hom_nay(), []

	def them(loc, nhom, tt):
		for r in frappe.get_all(DT, filters=loc, fields=["name", "ten_mon", "muc", "kenh", "ten_cua_hang", "tu_ngay"], order_by="tu_ngay asc, name asc", limit_page_length=0):
			tre = tt == "cho_lam" and ngay(r.tu_ngay) < hn
			d = vtd.dong_viec("giam_gia_app", r.name, nhom, "%s giảm %d%% · %s %s" % (r.ten_mon, int(r.muc), r.kenh, r.ten_cua_hang), str(r.tu_ngay), tre)
			if not tre:
				d["tt"] = tt
			ra.append(d)
	if bd.la_giam_doc(vai):
		them({"trang_thai": T.TT_CHO}, "Giảm giá Food App chờ duyệt", "cho_duyet")
	if vai & (set(QC.LAP) | set(bd.VAI_GIAM_DOC)):
		them({"trang_thai": T.TT_TRA, "nguoi_lap": nguoi}, "Giảm giá Food App bị trả lại", "tra_lai")
		them({"trang_thai": T.TT_CAI, "nguoi_lap": nguoi, "den_ngay": [">=", hn]}, "Giảm giá đã duyệt, chờ cài trên sàn", "cho_lam")
	return ra
