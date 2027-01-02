# -*- coding: utf-8 -*-
"""Máy đọc hoá đơn, quảng cáo rồi tự lập phiếu hoa hồng cho Sales, Marketing, Quản lý cửa hàng (v1384).

Công thức nằm ở hoa_hong_may.py (thuần). Phiếu vẫn là Vagabond KPI Phieu, đi đúng chuỗi duyệt của kpi.py: máy lập
ngày 1, tới hết ngày 5 người nhận góp ý, sang ngày 6 chuyển kế toán soát rồi giám đốc duyệt. Máy không tự duyệt.
Cài đặt (ai giữ vị trí, mức nào, từ ngày nào) nằm chung ô cấu hình KPI, khoá "may".
"""
import datetime
import hashlib
import json

import frappe
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

from vagabond import hoa_hong_may as m

NGAY_GOP_Y = 5
DUONG_TOI = "/kpi-cua-toi"
DUONG_KPI = "/kpi"


def _cf():
	from vagabond import kpi

	x = kpi.cau_hinh().get("may")
	return x if isinstance(x, dict) else {}


def nguoi_giu():
	return _cf().get("nguoi") or []


def ds_ban():
	return _cf().get("muc") or []


def vai_cua(nguoi, ky):
	"""Vị trí người này giữ trong tháng, từ tháng máy bắt đầu tính. Rỗng là không."""
	if str(ky or "") < m.KY_DAU:
		return ""
	return next((v for u, v, _g in m.nguoi_cua_ky(nguoi_giu(), ky) if u == nguoi), "")


# ------------------------------------------------------------- đọc số

def _co(dt, o):
	return [x for x in o if x in ("name", "docstatus") or frappe.get_meta(dt).has_field(x)]


O_HD = ("name", "posting_date", "custom_nguon", "custom_pancake_id", "discount_amount", "is_return", "return_against",
	"vgb_tam_tinh", "vgb_huy", "vgb_noi_bo", "vgb_qua_tang", "vgb_tang_loai", "custom_hop_dong")


def _diem_lay(pids):
	"""{mã đơn: điểm khách tới lấy, "" là giao tận nơi}. Đơn không có trong sổ đơn thì không có khoá."""
	from vagabond import so_don, so_don_thuan as t

	ra, ds = {}, None
	for i in range(0, len(pids), 500):
		for r in frappe.get_all("Vagabond So Don", filters={"name": ["in", pids[i:i + 500]]}, fields=["name", "du_lieu"],
				limit_page_length=0, ignore_permissions=True):
			try:
				o = json.loads(r.du_lieu or "{}")
			except ValueError:
				continue
			ra[r.name] = ""
			if str(o.get("received_at_shop") or "").lower() in ("true", "1"):
				ds = so_don._ds_diem() if ds is None else ds
				ra[r.name] = t.diem_theo_ghi_chu(o.get("note"), ds) or t.diem_theo_dia_chi(
					(o.get("shipping_address") or {}).get("address"), ds)
	return ra


def doc_hoa_don(tu, den):
	"""(dòng cho m.gom, {ngày: số tiền bánh ổ của đơn không rõ nơi nhận}). Theo ngày ghi sổ, chỉ hoá đơn đã ghi sổ."""
	o = _co("Sales Invoice", O_HD)
	nguon = [m.NGUON_DAT] + list(m.NGUON_APP)
	hd = frappe.get_all("Sales Invoice", filters={"docstatus": 1, "posting_date": ["between", [str(tu), str(den)]],
		"custom_nguon": ["in", nguon]}, fields=o, limit_page_length=0, ignore_permissions=True)
	# Tờ trả hàng không mang mã đơn: đọc nơi nhận, loại đơn của tờ gốc.
	goc_ma = list({h.return_against for h in hd if cint(h.is_return) and h.return_against})
	goc = {}
	for i in range(0, len(goc_ma), 500):
		for g in frappe.get_all("Sales Invoice", filters={"name": ["in", goc_ma[i:i + 500]]}, fields=o, limit_page_length=0,
				ignore_permissions=True):
			goc[g.name] = g
	mon = {}
	# Đơn gốc và tờ trả cùng kỳ thì mã gốc có ở cả hai danh sách: bỏ trùng, không thì hai lô đọc cộng dòng hàng hai lần.
	ten = list(dict.fromkeys([h.name for h in hd] + goc_ma))
	for i in range(0, len(ten), 500):
		for x in frappe.get_all("Sales Invoice Item", filters={"parent": ["in", ten[i:i + 500]], "parenttype": "Sales Invoice"},
				fields=["parent", "item_code", "item_group", "amount"], limit_page_length=0, ignore_permissions=True):
			mon.setdefault(x.parent, []).append(x)
	diem = _diem_lay(list({str(h.custom_pancake_id) for h in hd + list(goc.values()) if h.custom_pancake_id}))
	ra, khong_ro = [], {}
	for h in hd:
		g = goc.get(h.return_against) if cint(h.is_return) else None
		# Đơn bán trước khi áp luật mới đã trả hoa hồng theo luật cũ, hoàn về sau không trừ theo luật mới.
		if m.bi_loai(h) or (g and (m.bi_loai(g) or str(g.posting_date)[:7] < m.KY_DAU)):
			continue
		ma = str((g or h).custom_pancake_id or "")
		co_bo = any(x.item_group == m.NHOM_BO and flt(x.amount) for x in mon.get(g.name, [])) if g else None
		d = m.xep_hoa_don(h, mon.get(h.name), diem.get(ma, ""), co_bo)
		if cint(h.is_return):
			d["goc"] = str((g or h).posting_date)[:10]
		ra.append(d)
		if d["kenh"] == "dat" and d["bo"] and ma not in diem:
			khong_ro[d["ngay"]] = khong_ro.get(d["ngay"], 0) + d["bo"]
	return ra, khong_ro


def doc_quang_cao(tu, den):
	ra = {}
	for r in frappe.get_all("Vagabond Chi Phi Quang Cao Ngay", filters={"ngay": ["between", [str(tu), str(den)]], "tien_te": "VND"},
			fields=["ngay", "so_tien"], limit_page_length=0, ignore_permissions=True):
		ra[str(r.ngay)[:10]] = ra.get(str(r.ngay)[:10], 0) + flt(r.so_tien)
	return ra


class So:
	"""Số của một tháng và cả quý chứa nó, đọc một lần cho mọi người. Hàng trả sau khi hết tháng mà phiếu còn đang tính
	thì trừ luôn vào phiếu (F2a): hoan_den là hôm qua, vì hôm nay còn có thể thêm tờ trả, và không sớm hơn cuối tháng."""

	def __init__(self, ky, hom_nay=None):
		self.tu, self.den = m.dau_cuoi(m.dau_mua(ky))[0], m.dau_cuoi(ky)[1]
		self.hoan_den = max(self.den, getdate(hom_nay or nowdate()) - datetime.timedelta(days=1))
		self.hd, self.khong_ro = doc_hoa_don(self.tu, self.hoan_den)
		self.qc = doc_quang_cao(self.tu, self.den)

	def gom(self, tu, den, bo_app=()):
		return m.gom(self.hd, self.qc, tu, den, bo_app, self.hoan_den)

	def nhac(self, vai, tu, den):
		"""Chỗ số liệu của tháng còn thiếu, ghi lên phiếu để kế toán thấy."""
		ra = []
		den = min(den, getdate(nowdate()))
		if vai in (m.SALES, m.CUA_HANG):
			kr = sum(v for d, v in self.khong_ro.items() if str(tu) <= d <= str(den))
			if kr:
				ra.append("Bánh ổ %s đ của đơn không có trong sổ đơn nên máy không biết khách nhận ở đâu, đang tính là đơn online." % m.tien(kr))
		if vai == m.MARKETING:
			thieu = [x for x in _cac_ngay(tu, den) if x not in self.qc and x < nowdate()]
			if thieu:
				ra.append("Chưa có chi phí quảng cáo %d ngày (%s%s). Ngày nào không chạy quảng cáo thì bỏ qua." % (len(thieu),
					", ".join(x[8:10] + "/" + x[5:7] for x in thieu[:5]), "..." if len(thieu) > 5 else ""))
		n = frappe.db.count("Sales Invoice", {"docstatus": 0, "posting_date": ["between", [str(tu), str(den)]],
			"custom_nguon": ["in", [m.NGUON_DAT] + list(m.NGUON_APP)], "vgb_huy": 0})
		if n:
			ra.append("Còn %d hoá đơn của tháng chưa ghi sổ nên chưa được tính." % n)
		return ra


def _cac_ngay(tu, den):
	return [str(m.datetime.date.fromordinal(i)) for i in range(tu.toordinal(), den.toordinal() + 1)]


# ------------------------------------------------------------- tính một người

def _truoc(nguoi, ky, vai):
	"""Phiếu các kỳ trước của người này. Phiếu tự khai trong quý cũng là tiền đã tạm tính."""
	from vagabond import kpi

	ra = []
	for p in frappe.get_all(kpi.DT, filters={"nguoi": nguoi, "ky": ["between", [m.KY_DAU, m.ky_truoc(ky)]],
			"trang_thai": ["!=", kpi.TT_HUY]}, fields=["ky", "bo", "tu_khai", "hoa_hong", "so_lieu", "dong_bang"], order_by="ky asc",
			limit_page_length=0, ignore_permissions=True) if ky > m.KY_DAU else []:
		k = doc_kq(p)
		if k:
			ra.append(dict({x: k.get(x) or 0 for x in ("ky", "vai", "thuong", "mua", "gt", "no_sau", "app_bo", "hoan_den")}, mo=not cint(p.dong_bang)))
		elif cint(p.tu_khai):
			ra.append({"ky": p.ky, "vai": vai, "thuong": int(flt(p.hoa_hong)), "mua": 0, "gt": 0, "no_sau": 0, "mo": not cint(p.dong_bang)})
	return ra


def doc_kq(p):
	"""Bảng tính máy ghi trên phiếu, None nếu phiếu không do máy tính."""
	if (p.get("bo") or "") not in m.VAI:
		return None
	try:
		return (json.loads(p.get("so_lieu") or "{}") or {}).get("may")
	except ValueError:
		return None


def _gioi_thieu(nguoi, ky):
	"""(tổng, [[hoá đơn, số]]) hoa hồng giới thiệu đã ghi sổ trong tháng, đúng số gioi_thieu.dua_vao_kpi sẽ ghi."""
	from vagabond import gioi_thieu as g

	_ky, rows = g._dong_thang(ky, nguoi)
	don = [[r["ma"], int(r["hoa_hong"] or 0)] for r in rows if r["tt"] == "ghi_so"]
	return sum(x[1] for x in don), don


def _cac_giu(nguoi, vai, giu):
	"""Lần giữ vị trí đang tính và mọi lần đã thôi giữ trước đó: [(vai, (từ, tới))]."""
	return [(vai, giu)] + [(x["vai"], (m.ngay(x["tu"]), m.ngay(x["den"]))) for x in nguoi_giu()
		if x["nguoi"] == nguoi and x.get("den") and m.ngay(x["den"]) < giu[0]]


def _thu_hoi(nguoi, vai, giu, ky, truoc, den):
	"""Tiền thu lại vì đơn của các kỳ đã quyết toán bị trả hàng, tính từ sau các tờ mà phiếu gần
	nhất đã trừ tới hết ngày `den`. Gồm kỳ trước của chính vị trí đang giữ và các lần giữ vị trí trước."""
	if not truoc:
		return 0
	cac, tu = _cac_giu(nguoi, vai, giu), m.hoan_toi(truoc[-1])
	viec = [(vai, (giu[0], m.dau_ky_tinh(vai, ky) - datetime.timedelta(days=1)))] + cac[1:]
	# Chỉ đọc lại cả kỳ cũ khi thật có tờ trả hàng của kỳ đó.
	goc = [h["goc"] for h in doc_hoa_don(tu, den)[0] if h.get("goc") and h["ngay"] > str(tu) and (any(m.trong(h["goc"], g) for _v, g in viec)
		or (h["mua"] and m.mua_cua(h["goc"]) != m.mua_cua(ky) and any(m.trong(h["goc"], g) for _v, g in cac)))]
	if not goc:
		return 0
	dau = m.dau_cuoi(m.dau_mua(min(goc)[:7]))[0]
	hd, _kr = doc_hoa_don(dau, den)
	qc = doc_quang_cao(dau, den)
	muc = lambda k: m.muc_cua(ds_ban(), k)
	return sum(m.thu_hoi(v, g, hd, qc, muc, truoc, tu, den) for v, g in viec) + m.thu_hoi_mua(cac, hd, muc, truoc, tu, den, m.mua_cua(ky))


def ly_do_cho(doc, khoa=False):
	"""Vì sao phiếu máy chưa được chuyển bước, rỗng là được. Phiếu này trừ số đã tính ở các kỳ trước, nên các kỳ đó
	phải chốt xong và không đổi từ lúc máy tính."""
	from vagabond import kpi

	kq = doc_kq(doc)
	if not kq or doc.ky <= m.KY_DAU:
		return ""
	if khoa:
		frappe.db.sql("select name from `tab%s` where nguoi=%%s and ky>=%%s for update" % kpi.DT, (doc.nguoi, m.KY_DAU))
	cho = frappe.get_all(kpi.DT, filters={"nguoi": doc.nguoi, "ky": ["between", [m.KY_DAU, m.ky_truoc(doc.ky)]],
		"trang_thai": ["!=", kpi.TT_HUY], "dong_bang": 0}, pluck="ky", order_by="ky asc", ignore_permissions=True)
	if cho:
		return "Phiếu kỳ %s của người này chưa duyệt xong. Duyệt phiếu đó trước vì phiếu này trừ phần đã tính ở đó." % ", ".join(
			x[5:7] + "/" + x[:4] for x in cho)
	if kq.get("dau_van") != m.dau_van(_truoc(doc.nguoi, doc.ky, kq["vai"])):
		return "Số của phiếu kỳ trước đã đổi sau khi máy tính phiếu này. Trả phiếu về bước đầu để máy tính lại."
	return ""


def _nghi_viec(nguoi):
	from vagabond import kpi

	nv = kpi._nhan_vien_cua(nguoi)
	return bool(nv) and frappe.db.get_value("Employee", nv, "status") == "Left"


def tinh(nguoi, vai, giu, ky, so=None, app_bo=0):
	"""Kết quả m.tinh_phieu của một người, kèm khoản giới thiệu và nhắc thiếu số liệu.

	app_bo: kế toán xác nhận app giao hàng tháng này không đạt điều kiện. Tháng đã bỏ thì quyết toán quý cũng không tính."""
	so = so or So(ky)
	truoc = _truoc(nguoi, ky, vai)
	bo = {p["ky"] for p in truoc if p.get("app_bo")} | ({ky} if app_bo else set())
	gt, don = _gioi_thieu(nguoi, ky)
	kq = m.tinh_phieu(vai, ky, giu, lambda a, b: so.gom(a, b, bo), m.muc_cua(ds_ban(), ky), truoc, gt, _nghi_viec(nguoi),
		thu=_thu_hoi(nguoi, vai, giu, ky, truoc, so.hoan_den), mua_ca=m.mua_duoc(_cac_giu(nguoi, vai, giu), so.hd, lambda k: m.muc_cua(ds_ban(), k), m.mua_cua(ky), so.hoan_den, so.den))
	if kq:
		kq["app_bo"] = 1 if app_bo else 0
		kq["hoan_den"] = str(so.hoan_den)
		if app_bo:
			kq["nhac"].append("Kế toán đã bỏ khoản app giao hàng của tháng này vì không đạt điều kiện huỷ đơn, điểm đánh giá.")
		kq["nhac"] += so.nhac(vai, *m.giao(*m.dau_cuoi(ky), *giu))
		kq["gt_don"] = don
		cho = [p["ky"] for p in truoc if p.get("mo")]
		if cho:
			kq["nhac"].append("Phiếu kỳ %s chưa duyệt xong, phiếu này chờ phiếu đó rồi mới chuyển bước được." % ", ".join(x[5:7] + "/" + x[:4] for x in cho))
	return kq


# ------------------------------------------------------------- lập phiếu

def _ghi(doc, vai, kq):
	from vagabond import kpi

	s = kq["so"]
	doc.bo = vai
	doc.xep_loai, doc.he_so, doc.diem_tong, doc.con_thieu = "Máy tính", 1, 0, 0
	doc.doanh_thu = {m.SALES: s["bo_online"], m.MARKETING: s["bo_online"] + s["bo_d1"], m.CUA_HANG: s["bo_d1"] + s["mua_d1"]}[vai]
	doc.hoa_hong_tho, doc.hoa_hong = kq["truoc_tran"], kq["hoa_hong"]
	doc.bi_tran = 1 if any(d["ten"].startswith("Vượt trần") for d in kq["dong"]) else 0
	doc.set("cac_dong", [])
	doc.so_lieu = json.dumps({"may": {k: v for k, v in kq.items() if k != "gt_don"}, "luc": str(now_datetime())[:16]}, ensure_ascii=False)
	if frappe.get_meta(kpi.DT).has_field("vgb_hh_gioi_thieu"):
		doc.vgb_hh_gioi_thieu = kq["gt_tra"]
		doc.vgb_hh_gioi_thieu_don = json.dumps(kq["gt_don"], ensure_ascii=False)


def _luu(doc):
	doc.flags.ignore_permissions = doc.flags.vgb_kpi_buoc = True
	doc.save(ignore_permissions=True)


def tinh_vao(doc, app_bo=None):
	"""Tính lại phiếu máy, không lưu. Trả về False nếu người này không còn giữ vị trí trong tháng. app_bo None là giữ như
	phiếu đang ghi."""
	if app_bo is None:
		app_bo = (doc_kq(doc) or {}).get("app_bo")
	giu = next(((v, g) for u, v, g in m.nguoi_cua_ky(nguoi_giu(), doc.ky) if u == doc.nguoi), None)
	kq = giu and tinh(doc.nguoi, giu[0], giu[1], doc.ky, None, app_bo)
	if not kq:
		return False
	_ghi(doc, giu[0], kq)
	return True


def lap(ky, nguoi, vai, giu, so=None):
	"""Lập hoặc tính lại phiếu của một người. Chỉ đụng phiếu còn ở bước đầu. Trả (mã phiếu, việc đã làm)."""
	from vagabond import kpi

	ten = frappe.db.get_value(kpi.DT, {"ky": ky, "nguoi": nguoi}, "name")
	if ten:
		doc = frappe.get_doc(kpi.DT, ten, for_update=True)
		if cint(doc.tu_khai) or doc.trang_thai != kpi.TT_QUAN_LY or cint(doc.dong_bang) or doc.bo not in list(m.VAI) + ["gioi_thieu"]:
			return ten, "giu"
		viec = "cap_nhat" if doc.bo in m.VAI else "tao"
	else:
		doc, viec = frappe.new_doc(kpi.DT), "tao"
		doc.update({"ky": ky, "nguoi": nguoi, "ten_nguoi": kpi._ten_nguoi(nguoi), "trang_thai": kpi.TT_QUAN_LY})
		doc.tu_ngay, doc.den_ngay = m.dau_cuoi(ky)
	kq = tinh(nguoi, vai, giu, ky, so, (doc_kq(doc) or {}).get("app_bo"))
	if not kq:
		return ten, "giu"
	_ghi(doc, vai, kq)
	if viec == "tao":
		doc.vao_buoc_luc = now_datetime()
	_luu(doc)
	return doc.name, viec


def chay(chi_nguoi=None, hom_nay=None):
	"""Mỗi sáng: lập phiếu tháng trước, tính lại phiếu còn chờ góp ý, từ ngày 6 chuyển kế toán soát.

	chi_nguoi: chỉ làm cho những người này (ca kiểm trên site). Phiếu đã có người trả lại thì để người bấm tiếp."""
	from vagabond import kpi

	hn = getdate(hom_nay or nowdate())
	ky = m.ky_truoc(hn.strftime("%Y-%m"))
	ds = [x for x in m.nguoi_cua_ky(nguoi_giu(), ky) if chi_nguoi is None or x[0] in chi_nguoi] if ky >= m.KY_DAU else []
	ra = {"ky": ky, "tao": [], "chuyen": [], "giu": [], "loi": []}
	if not ds:
		return ra
	so = So(ky, hn)
	for nguoi, vai, giu in ds:
		frappe.db.savepoint("vgb_hh_may")
		try:
			ten, viec = lap(ky, nguoi, vai, giu, so)
			if viec == "tao":
				ra["tao"].append(ten)
			if viec == "giu":
				ra["giu"].append(ten)
			elif hn.day > NGAY_GOP_Y:
				doc = frappe.get_doc(kpi.DT, ten)
				if not doc.tra_lai_boi and not ly_do_cho(doc):
					doc.trang_thai, doc.vao_buoc_luc = kpi.TT_KE_TOAN, now_datetime()
					_luu(doc)
					ra["chuyen"].append(ten)
		except Exception:
			frappe.db.rollback(save_point="vgb_hh_may")
			frappe.log_error(title="Máy lập phiếu hoa hồng %s" % ky, message=frappe.get_traceback())
			ra["loi"].append(nguoi)
	frappe.db.commit()
	_bao(ra)
	return ra


def _bao(ra):
	"""Chuông app, không ghi số tiền: màn khoá điện thoại ai cũng nhìn thấy."""
	from vagabond import kpi, thong_bao

	thang = ra["ky"][5:7] + "/" + ra["ky"][:4]
	for ten in ra["tao"]:
		if ten not in ra["chuyen"]:
			thong_bao.gui(frappe.db.get_value(kpi.DT, ten, "nguoi"), "Phiếu hoa hồng tháng " + thang,
				"Máy đã tính xong. Mở ra xem từng khoản, thấy chưa đúng thì ghi ý kiến trước hết ngày %d." % NGAY_GOP_Y, DUONG_TOI, "hoa-hong-" + ten)
	if ra["chuyen"]:
		thong_bao.bao_cho_vai(["AP Kiểm soát (FIN)"], "%d phiếu hoa hồng chờ soát" % len(ra["chuyen"]),
			"Phiếu tháng %s đã hết hạn góp ý." % thang, DUONG_KPI, "hoa-hong-soat-" + ra["ky"])
	if ra["loi"]:
		thong_bao.bao_cho_vai(["AP Kiểm soát (FIN)"], "Máy chưa lập được %d phiếu hoa hồng" % len(ra["loi"]),
			"Tháng %s. Sáng mai máy thử lại." % thang, DUONG_KPI, "hoa-hong-loi-" + ra["ky"])


# ------------------------------------------------------------- màn hình (kpi.py gọi)

def dang_chay(nguoi, ky):
	"""Số đang chạy của tháng chưa có phiếu, cho chính người đó xem. None nếu không giữ vị trí."""
	if str(ky) < m.KY_DAU or str(ky) > nowdate()[:7]:
		return None
	x = next(((v, g) for u, v, g in m.nguoi_cua_ky(nguoi_giu(), ky) if u == nguoi), None)
	if not x:
		return None
	# Đọc cả quý hoá đơn: mở lại trong 10 phút thì dùng số vừa tính.
	khoa = "vgb_hh_dang_chay:%s:%s:%s" % (nguoi, ky, hashlib.sha1((json.dumps(ds_ban(), sort_keys=True) + str(x)).encode()).hexdigest()[:10])
	kq = frappe.cache().get_value(khoa)
	if not kq:
		kq = tinh(nguoi, x[0], x[1], ky)
		if not kq:
			return None
		kq = dict(kq, ten_vai=m.VAI[x[0]], luc=str(now_datetime())[:16])
		frappe.cache().set_value(khoa, kq, expires_in_sec=600)
	return kq


def _nhom_o(muc):
	ten = dict(m.VAI, chung="Trần chung")
	return [{"nhom": n, "ten": ten[n], "o": [{"k": k, "ten": t, "don_vi": d, "gt": muc[k]} for k, t, _v, d, g in m.O if g == n]}
		for n in ("chung", m.SALES, m.MARKETING, m.CUA_HANG)]


def cai_dat_may():
	"""Khối "máy tự tính" của màn Bảng chỉ tiêu: mức sẽ có hiệu lực tiếp theo, mức đang dùng, người giữ, nhật ký."""
	from vagabond import kpi

	nay = nowdate()
	cf = _cf()
	ban = cf.get("muc") or []
	dung = m.muc_cua(ban, max(nay[:7], m.KY_DAU))
	moi = {}
	for k in m.MUC:
		moi[k] = m.muc_cua(ban, m.hieu_luc_som_nhat(m.NHOM_O[k], nay).strftime("%Y-%m"))[k]
	cho = [{"ten": t, "tu": b["tu"], "gt": b["muc"][k], "don_vi": d} for b in ban if b["tu"] > nay for k, t, _v, d, _n in m.O if k in b["muc"]]
	return {
		"nhom": _nhom_o(moi), "dang_dung": dung, "cho": cho,
		"hieu_luc": {n: str(m.hieu_luc_som_nhat(n, nay)) for n in ("chung",) + tuple(m.VAI)},
		"vai": [{"k": k, "ten": v} for k, v in m.VAI.items()],
		"nguoi": [dict(x, ten=kpi._ten_nguoi(x.get("nguoi"))) for x in cf.get("nguoi") or []],
		"nhat_ky": [dict(x, ten=kpi._ten_nguoi(x.get("ai"))) for x in (cf.get("nhat_ky") or [])[-20:][::-1]],
		"thieu": [t for k, t, _v, _d, _n in m.O if dung[k] is None], "ky_dau": m.KY_DAU,
	}


def _doc_muc(d):
	"""Mức gửi từ màn: số, hoặc None khi ô để trống."""
	ra = {}
	for k in m.MUC:
		if k in (d or {}):
			v = d[k]
			if v in (None, ""):
				ra[k] = None
				continue
			try:
				ra[k] = float(v)
			except (TypeError, ValueError):
				frappe.throw("Ô %s phải là số." % next(t for x, t, _v, _d, _n in m.O if x == k))
	return ra


def luu(muc=None, nguoi=None):
	"""Lưu mức và người giữ vị trí. Người gọi đã kiểm quyền giám đốc."""
	from vagabond import kpi

	# Hai giám đốc lưu cùng lúc: giữ dòng cấu hình rồi mới đọc.
	frappe.db.sql("select value from tabSingles where doctype='Vagabond Settings' and field=%s for update", kpi.TRUONG_CAU_HINH)
	tho = frappe.db.sql("select value from tabSingles where doctype='Vagabond Settings' and field=%s", kpi.TRUONG_CAU_HINH)
	try:
		goc = json.loads((tho and tho[0][0]) or "{}")
	except ValueError:
		frappe.throw("Cấu hình KPI đang hỏng nên chưa lưu được. Báo kỹ thuật xem ô Cấu hình KPI trong Vagabond Settings.")
	cf = dict(goc.get("may") or {})
	nk = list(cf.get("nhat_ky") or [])
	toi, luc = frappe.session.user, str(now_datetime())[:16]
	if muc is not None:
		muc = _doc_muc(muc)
		day_du = {k: m.muc_cua(cf.get("muc"), m.hieu_luc_som_nhat(m.NHOM_O[k], nowdate()).strftime("%Y-%m"))[k] for k in m.MUC}
		loi = m.loi_muc(dict(day_du, **muc))
		if loi:
			frappe.throw("<br>".join(loi))
		cf["muc"], doi = m.doi_muc(cf.get("muc"), muc, nowdate())
		ten = {k: (t, d) for k, t, _v, d, _n in m.O}
		for k, cu, v, tu in doi:
			hien = lambda x: "chưa khai" if x is None else m.pt(x) if ten[k][1] == "%" else m.tien(x) + " đ"
			nk.append({"ai": toi, "luc": luc, "viec": "%s: %s thành %s, áp từ %s" % (ten[k][0], hien(cu), hien(v), _vn(tu))})
	if nguoi is not None:
		ds = [{"nguoi": str(x.get("nguoi") or ""), "vai": x.get("vai"), "tu": str(x.get("tu") or "")[:10],
			"den": str(x.get("den") or "")[:10]} for x in nguoi if isinstance(x, dict)]
		loi = m.loi_nguoi(ds)
		for x in ds:
			if x["nguoi"] and not frappe.db.exists("User", x["nguoi"]):
				loi.append("Không có tài khoản %s." % x["nguoi"])
		if loi:
			frappe.throw("<br>".join(loi))
		cu = cf.get("nguoi") or []
		for x in ds:
			if x not in cu:
				nk.append({"ai": toi, "luc": luc, "viec": "%s: %s, từ %s%s" % (m.VAI[x["vai"]], kpi._ten_nguoi(x["nguoi"]),
					_vn(x["tu"]), " tới " + _vn(x["den"]) if x["den"] else "")})
		for x in cu:
			if not any(y["nguoi"] == x["nguoi"] and y["vai"] == x["vai"] for y in ds):
				nk.append({"ai": toi, "luc": luc, "viec": "Bỏ %s khỏi vị trí %s" % (kpi._ten_nguoi(x["nguoi"]), m.VAI.get(x["vai"], ""))})
		cf["nguoi"] = ds
	cf["nhat_ky"] = nk[-200:]
	goc["may"] = cf
	frappe.db.set_single_value("Vagabond Settings", kpi.TRUONG_CAU_HINH, json.dumps(goc, ensure_ascii=False, indent=1))
	frappe.db.commit()


def _vn(d):
	return "/".join(reversed(str(d).split("-")))


def thu(ky, muc):
	"""Thử tính: lấy số thật của tháng đã chọn, tính bằng mức trên màn, so với mức đang dùng. Không lưu gì."""
	ky = str(ky or "")[:7]
	if not ("2026-09" <= ky <= nowdate()[:7]):
		frappe.throw("Chọn một tháng từ 09/2026 tới tháng này.")
	nay = m.muc_cua(ds_ban(), max(ky, m.KY_DAU))
	moi = dict(nay, **_doc_muc(muc))
	loi = m.loi_muc(moi)
	if loi:
		frappe.throw("<br>".join(loi))
	so = So(ky)
	giu = (m.dau_cuoi(ky)[0], None)
	ra = []
	for v in m.VAI:
		# Thử trên một tháng trọn: bỏ quyết toán quý để hai cột so được với nhau.
		a, b = (_thu_mot(v, ky, giu, so, x) for x in (nay, moi))
		ra.append({"vai": v, "ten": m.VAI[v], "nay": a["hoa_hong"], "moi": b["hoa_hong"], "dong": b["dong"]})
	return {"ky": ky, "ds": ra, "tong_nay": sum(x["nay"] for x in ra), "tong_moi": sum(x["moi"] for x in ra),
		"khong_ro": int(sum(v for d, v in so.khong_ro.items() if d[:7] == ky))}


def _thu_mot(vai, ky, giu, so, muc):
	return m.tinh_phieu(vai, ky, giu, so.gom, muc, (), 0, thang_le=True)
