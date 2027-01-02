# -*- coding: utf-8 -*-
"""v1229 Đếm bánh mùa cuối ngày: phần chạm hệ. Phép tính ở mua_vu_dem_thuan.py.

Không có màn riêng: bánh mùa nằm chung tấm Đếm bánh của tab Sales (kiem_cuoi_ngay), nên người đếm chỉ mở
một chỗ. Số đếm ghi vào bảng chot_ton của mùa, dòng của ngày hôm sau. Lưu là có hiệu lực ngay,
kể cả khi lệch: không ai phải duyệt (anh Việt 26/12/2026 và 01/01/2027, v1368). Lệch hẳn thì hỏi lại chính người đếm
một câu. KHÔNG ghi sổ kho, không chặn bán hàng hay hoá đơn (QT-35).
"""

import json
from datetime import timedelta

import frappe
from frappe.utils import cint, getdate, now_datetime

from vagabond import mua_vu_dem_thuan as T

VAI_CHOT = frozenset(("Sales Manager", "Giám đốc", "AP Giám đốc", "System Manager"))
NGAY_CAT = 14  # nhịp đặt và ngày mở bán giữ lại chừng này ngày
MAX_KHACH = 40


def la_quan_ly():
	return bool(VAI_CHOT & set(frappe.get_roles()))


def _moc_dem(doc):
	"""Mọi thứ quyết định số còn bán theo lần đếm: từng dòng có hiệu lực hay chưa, và bản đơn đã cất để tính lại."""
	if not doc:
		return [], "", ""
	return sorted((x.ma_hang, str(getdate(x.ngay)), str(x.dem_ngay or "")[:10], cint(x.so_luong), cint(x.dem_tu), cint(x.dem_quay), cint(x.dem_may), cint(x.dem_sx), cint(x.cho_chot), x.chot_boi or "",
		x.giu or "", str(x.moc_don or "")[:19], str(x.luc_chot or "")[:19]) for x in doc.get("chot_ton") or [] if x.ma_hang and x.ngay and cint(x.ap_mua)), doc.get("don_mua") or "", str(doc.get("don_doc_luc") or "")[:19]


def chan_sua_dem(doc):
	"""Số đếm chỉ đổi qua tấm Đếm bánh hoặc bởi quản lý Sales. Gọi khi lưu mùa nên chặn cả Desk (Codex #1253).
	Máy tính lại theo đơn mới (đồng bộ) và lưu đếm thì tự đặt cờ vgb_dem trên bản ghi vừa mở ở máy chủ; cờ không gửi được từ trình duyệt."""
	if getattr(doc.flags, "vgb_dem", 0) or la_quan_ly() or _moc_dem(doc) == _moc_dem(doc.get_doc_before_save()):
		return
	frappe.throw(CAU_CHAN_SUA, frappe.PermissionError)


CAU_CHAN_SUA = "Số này lấy từ lần đếm bánh cuối ngày, chỉ quản lý Sales sửa tay được. Đếm sai thì mở Kiểm bánh, tab Sales, tấm Đếm bánh rồi lưu số đúng."


# ------------------------------------------------ đơn, đọc lúc đồng bộ

def gio_vn(v):
	"""Giờ Pancake (UTC) thành chuỗi giờ của hệ thống, cùng kiểu với creation của hoá đơn."""
	from vagabond.ngay_pancake import unix_tu_iso

	u = unix_tu_iso(v)
	if u is None:
		return ""
	from datetime import datetime, timezone
	from zoneinfo import ZoneInfo

	return datetime.fromtimestamp(u, tz=timezone.utc).astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d %H:%M:%S")


def dong_don(dons, bill):
	"""Mọi đơn còn hiệu lực của khoảng mùa. Cùng luật bỏ đơn, luật ngày với mua_vu._dem."""
	from vagabond.mua_vu import BO_QUA_TT, TIEN_TO_MA, _ngay_giao

	ra = []
	for o in dons:
		if o.get("status") in BO_QUA_TT:
			continue
		mon = {}
		for it in o.get("items") or []:
			vi = it.get("variation_info") or {}
			ma = str(vi.get("display_id") or it.get("variation_id") or "").strip()
			if ma.upper().startswith(TIEN_TO_MA):
				mon[ma] = mon.get(ma, 0) + cint(it.get("quantity"))
		ra.append({"id": str(o.get("id") or ""), "tao": gio_vn(o.get("inserted_at")), "tt": o.get("status"), "ngay": _ngay_giao(o), "mon": mon, "bill": 0})
	theo = {}
	for d in bill:
		x = theo.setdefault(d["id"], {"id": d["id"], "tao": d["tao"], "tt": 0, "ngay": d["ngay"], "mon": {}, "bill": 1})
		x["mon"][d["ma"]] = x["mon"].get(d["ma"], 0) + d["sl"]
	return [x for x in ra if x["id"] and x["ngay"]] + list(theo.values())


def _doc_cat(doc):
	try:
		v = json.loads(doc.get("don_mua") or "{}")
	except (TypeError, ValueError):
		v = {}
	return v if isinstance(v, dict) else {}


def sau_dong_bo(doc, don, luc_doc):
	"""Gọi trong lượt đồng bộ, TRƯỚC khi lưu mùa: cất đơn gần đây, nhịp đặt, và tính lại tồn đầu theo số đếm.

	don: mọi đơn của mùa vừa đọc; luc_doc: giờ bắt đầu đọc. KHÔNG tự lưu."""
	hom_nay = str(getdate())
	cat = str(getdate() - timedelta(days=NGAY_CAT))
	gan = str(getdate() - timedelta(days=T.QUA_HEN_NGAY + 1))
	ma_mua = {d.ma_hang for d in doc.dong}
	dat = {}
	for x in don:
		ngay = x["ngay"] if x["bill"] else str(x["tao"])[:10]
		for ma, sl in x["mon"].items():
			if ma in ma_mua and ngay >= cat:
				o = dat.setdefault(ma, {})
				o[ngay] = o.get(ngay, 0) + cint(sl)
	cu = _doc_cat(doc)
	mo = {n: v for n, v in (cu.get("mo") or {}).items() if n >= cat}
	mo[hom_nay] = sorted(set(mo.get(hom_nay) or []) | _dang_mo_ban(doc))
	doc.don_mua = json.dumps({"don": [T.don_goi(x) for x in don if x["ngay"] >= gan], "dat": dat, "mo": mo}, ensure_ascii=False, separators=(",", ":"))
	doc.don_doc_luc = luc_doc
	doc.flags.vgb_dem = True
	tinh_lai(doc, don)


def _dang_mo_ban(doc):
	"""Món đang thật sự bán được lúc này: còn hàng, không bị tạm ngưng trên web, không phải ruột chỉ làm theo hộp."""
	from vagabond import tat_ban_web

	ds = [d.ma_hang for d in doc.dong if cint(d.con_thuc_te) > 0 and not cint(d.khong_tran)]
	tat = tat_ban_web.bang(ds) if ds else {}
	return {m for m in ds if not cint((tat.get(m) or {}).get("tat"))}


def _khai(doc):
	return [m.as_dict() for m in doc.get("dinh_muc") or []], [x.as_dict() for x in doc.get("doi_ruot") or []]


def tinh_lai(doc, don):
	"""Tính lại tồn đầu của các dòng có số đếm gốc theo đơn mới nhất."""
	dm, doi = _khai(doc)
	for x in doc.get("chot_ton") or []:
		giu = T.doc_giu(x.get("giu"))
		if giu is None or not x.get("dem_ngay"):
			continue
		x.so_luong = T.ton_sang_mai(cint(x.dem_tu) + cint(x.dem_quay), str(getdate(x.dem_ngay)), x.ma_hang, don, giu, x.moc_don, x.luc_chot, dm, doi)


# --------------------------------------------- số đếm vào số của cả mùa

def bu_theo_dem(doc):
	"""{món: phần chỉnh để số còn bán của cả mùa đi theo lần đếm hay chốt tay gần nhất}. Món chưa đếm thì không có.

	Lấy hiệu giữa phép cuốn theo ngày (đã cắt ở lần đếm) và số vừa tính theo tổng cả mùa, nên mọi nơi đọc số cả mùa
	(web, cảnh báo, gợi ý sản xuất) đi theo mà không phải tự tính lần nữa."""
	from vagabond import mua_vu as M

	co = [x for x in doc.get("chot_ton") or [] if cint(x.get("ap_mua")) and not cint(x.get("cho_chot")) and x.ma_hang and x.ngay]
	if not co:
		return {}
	ngay = M.day_ngay(doc.tu_ngay, max([getdate(doc.den_ngay)] + [getdate(x.ngay) for x in co]))
	if not ngay:
		return {}
	khoang, (dm, doi) = set(ngay), _khai(doc)
	mo_so, them = M._mo_so_va_them(doc, ngay)
	chot = {(x.ma_hang, str(getdate(x.ngay))): cint(x.so_luong) for x in co if str(getdate(x.ngay)) in khoang}
	cuoi = M.cuon_ton_theo_ngay(ngay, mo_so, them, M._cam_tu_lich(doc, khoang), dm, chot, doi)[ngay[-1]]
	ma = {k[0] for k in chot}
	return {d.ma_hang: cuoi[d.ma_hang]["co_the_ban"] - cint(d.co_the_ban) for d in doc.dong if d.ma_hang in ma}


def sx_toi(doc, ngay):
	"""{món: tổng đã vào từ đầu mùa tới hết ngày này}."""
	from vagabond import mua_vu as M

	mo_so, them = M._mo_so_va_them(doc, [str(ngay)])
	return {ma: cint(mo_so.get(ma)) + cint(them.get((ma, str(ngay)))) for ma in set(mo_so) | {k[0] for k in them}}


def dem_moi_nhat(doc):
	"""{món: dòng đếm gần nhất}, gồm cả dòng cũ chưa được tính (trước v1368 số lệch phải chờ quản lý nhận)."""
	ra = {}
	for x in doc.get("chot_ton") or []:
		if x.get("dem_ngay") and (x.ma_hang not in ra or str(ra[x.ma_hang].luc_chot) <= str(x.luc_chot)):
			ra[x.ma_hang] = x
	return ra


# --------------------------------------------------------- tấm Đếm bánh

def mua_nay(ngay):
	"""Bản ghi các mùa đang bán của ngày này."""
	from vagabond import mua_vu as M

	return [frappe.get_doc(M.DT, m) for m in M.mua_dang_chay(ngay)]


def cac_hop(doc):
	"""Hộp quà của mùa. v1418: KHÔNG đếm trong tủ mỗi tối. Hộp còn ở nhà in hay trong kho nên tủ luôn thiếu; tối 02/01/2027 Sales ghi 0
	là web đóng hộp Tết dù còn gần 400. Số còn bán = số nhà in giao trừ số khách đặt; hỏng, mất thì quản lý Sales sửa ô Tồn đầu."""
	from vagabond import mua_vu as M

	return M.ma_la_hop(_khai(doc)[0])


def hop_nay(ngay):
	"""Mã hộp quà của mọi mùa đang chạy. Hộp thêm tay vào bảng Kiểm bánh ngày cũng không phải đếm (Codex #1515)."""
	return {ma for doc in mua_nay(ngay) for ma in cac_hop(doc)}


def ma_dem(doc, hop):
	"""Món nào của mùa phải đếm: món đã có hàng vào, và món chưa ai ghi số làm mà vẫn có người mua (v1270: Panettone, khúc cây
	làm cho Noel còn bán sang mùa Tết). Món chỉ có trong danh mục, chưa làm, chưa bán thì không bắt đếm.
	Đã đếm lần nào trong mùa thì giữ lại, kể cả khi đơn cuối cùng bị huỷ: bánh vẫn nằm trong tủ (Codex #1318).
	hop: hop_nay(ngay), hộp của MỌI mùa đang chạy. Hai mùa trùng ngày mà chỉ một mùa khai hộp thì mùa kia cũng không đếm hộp đó."""
	da = {x.ma_hang for x in doc.get("chot_ton") or [] if cint(x.get("ap_mua"))}
	return {d.ma_hang for d in doc.dong if d.ma_hang in da or T.phai_dem(d)} - set(hop)


def _da_co_so(doc, ma):
	"""Món đã có số đếm hay số chốt tay đang có hiệu lực cho cả mùa chưa."""
	return any(x.ma_hang == ma and cint(x.get("ap_mua")) and not cint(x.get("cho_chot")) for x in doc.get("chot_ton") or [])


def _ban_het(doc, d):
	"""Bánh mùa trước còn sót lại nay đã đếm hết sạch: thôi nhắc đếm mỗi ngày. Có số làm mới thì nhắc lại như thường."""
	return not T.co_nguon(d) and _da_co_so(doc, d.ma_hang) and cint(d.co_the_ban) <= 0


def con_phai_dem(ngay):
	"""(món mùa chưa đếm, món đã đếm) của ngày này."""
	con, xong, hop = [], [], hop_nay(ngay)
	for doc in mua_nay(ngay):
		het = {d.ma_hang for d in doc.dong if _ban_het(doc, d)}
		for ma in sorted(ma_dem(doc, hop)):
			if _dong_dem(doc, ma, ngay) is not None:
				xong.append(ma)
			elif ma not in het:
				con.append(ma)
	return con, xong


def _dong_dem(doc, ma, ngay):
	"""Lần đếm đang xem của ngày này. Dòng cũ chưa được tính (trước v1368) đứng trước để người đếm thấy mà đếm lại."""
	ds = [x for x in doc.get("chot_ton") or [] if x.ma_hang == ma and x.get("dem_ngay") and str(getdate(x.dem_ngay)) == str(ngay)]
	return next((x for x in ds if cint(x.cho_chot)), ds[-1] if ds else None)


def _ket(x):
	if x is None:
		return None
	dem, dau = cint(x.dem_tu) + cint(x.dem_quay), T.DAU_CHUA_SO in (x.get("dem_ghi") or "")
	k = {"dem": dem, "may": cint(x.dem_may), "lech": 0 if dau else dem - cint(x.dem_may), "dau": int(dau), "sau": 0, "ly_do": x.get("ly_do_lech") or "",
		"luc": str(x.luc_chot or "")[11:16], "boi": x.nguoi_chot or "", "cho": cint(x.cho_chot),
		"con_ban": None if cint(x.cho_chot) else cint(x.so_luong)}
	if x.get("dem_ghi"):
		k["phu"] = x.dem_ghi
	return k


def phieu(ngay):
	"""Các dòng bánh mùa của tấm Đếm bánh, cùng khuôn với kiem_cuoi_ngay._dong. Món chưa đếm không có số máy."""
	from vagabond import kiem_cuoi_ngay_thuan as K

	ra, hop = {}, hop_nay(ngay)
	for doc in mua_nay(ngay):
		dem = ma_dem(doc, hop)
		for d in doc.dong:
			if d.ma_hang in ra or d.ma_hang not in dem:
				continue
			x = _dong_dem(doc, d.ma_hang, ngay)
			ten, size = K.tach_size(d.ten_banh or d.ma_hang)
			ra[d.ma_hang] = {"ma": d.ma_hang, "ten": ten, "size": size, "hinh": d.hinh or "", "co": 1, "mua": 1,
				"lo": [{"o": "mua", "nhan": "", "so": cint(x.dem_tu) if x else None}], "ket": _ket(x)}
	return ra


def _so_quay(cac_ma, ngay):
	"""Bánh mùa đang nằm ở các quầy: {món: số} và {món: câu ghi rõ từng quầy}. Quầy đã đếm thì lấy số đếm."""
	from vagabond import kiem_kho

	so, ghi = {}, {}
	for q in kiem_kho._diem_co_quay():
		doc = kiem_kho._lay_hoac_tao(q["ma"], ngay)
		kiem_kho._tinh_lai(doc)
		for r in doc.dong:
			if r.ma_hang not in cac_ma:
				continue
			n = max(0, cint(kiem_kho.ton_sang_mai(r)))
			if not n:
				continue
			so[r.ma_hang] = so.get(r.ma_hang, 0) + n
			ghi.setdefault(r.ma_hang, []).append("%s %d%s" % (q.get("ten_ngan") or q["ma"], n, "" if cint(r.get("da_kiem")) else " (quầy chưa đếm, theo số máy)"))
	return so, {m: "Cộng bánh ở quầy: " + ", ".join(v) for m, v in ghi.items()}


def _van_don(cac_ma):
	from vagabond import kiem_cuoi_ngay_thuan as K

	vd, ds = [], sorted(set(cac_ma))
	for i in range(0, len(ds), 200):
		vd += frappe.get_all("Van Don", filters={"pancake_id": ["in", ds[i:i + 200]]},
			fields=["pancake_id", "trang_thai", "roi_bep_luc", "kenh", "tracking_url"], order_by="modified asc", limit_page_length=0, ignore_permissions=True)
	return K.chon_van_don(vd)


def _bill_nay(doc):
	from vagabond import mua_vu as M

	bill = []
	M._dem_kenh_khac_ngay(doc.tu_ngay, doc.den_ngay, bill)
	if any(x.get("loi") for x in bill):
		frappe.throw("Chưa đọc được hoá đơn bán bánh mùa. Đợi một phút rồi lưu lại số đếm.")
	return bill


def luu(ngay, cac_dong, chac=()):
	"""Ghi số đếm bánh mùa, có hiệu lực ngay. cac_dong: {món: số} hoặc None để xoá lần đếm. KHÔNG tự commit.

	Trả (tập món đã ghi, [món lệch hẳn cần hỏi lại người đếm]). Món cần hỏi thì CHƯA ghi; người đếm đáp đúng thì màn gửi lại
	với tên món trong `chac` và số vào luôn. Câu hỏi không kèm số hệ thống, để người đếm không chép theo."""
	from vagabond import kiem_cuoi_ngay_thuan as K, mua_vu as M
	from vagabond.trang_don_thuan import dang_giao

	ngay, xong, luc, hoi = str(getdate(ngay)), set(), now_datetime().replace(microsecond=0), []
	so_quay, ghi_quay = _so_quay(set(cac_dong), ngay)
	hop = hop_nay(ngay)
	for ten in M.mua_dang_chay(ngay):
		# Hai người đếm cùng lúc, hay đang có lượt đồng bộ: giữ khoá rồi mới đọc.
		doc = frappe.get_doc(M.DT, ten, for_update=True)
		cua = {m: n for m, n in cac_dong.items() if m in ma_dem(doc, hop) and m not in xong and not any(h["ma"] == m for h in hoi)}
		if not cua:
			continue
		cat, dm_doi = _doc_cat(doc), _khai(doc)
		don = T.don_mo(json.dumps(cat.get("don"))) if "don" in cat else None
		if don is None or not doc.get("don_doc_luc"):
			frappe.throw("Mùa này chưa đọc đơn lần nào. Mở Kiểm bánh theo mùa, bấm Đồng bộ rồi đếm.")
		bill = _bill_nay(doc)
		khac = {}
		for b in bill:
			khac[b["ma"]] = khac.get(b["ma"], 0) + b["sl"]
		# Đơn đọc từ lần đồng bộ gần nhất, hoá đơn quầy thì đọc thẳng lúc này.
		don = [x for x in don if not x["bill"]] + dong_don([], bill)
		vd = _van_don([x["id"] for x in don if not x["bill"]])
		moc_cu = str(getdate(ngay) - timedelta(days=T.QUA_HEN_NGAY))
		giu = T.chua_roi(don, vd, ngay, moc_cu, lambda v, tt: K.da_roi_tu(v, tt, dang_giao))
		dang_giu, sx = T.so_giu(don, giu, *dm_doi), sx_toi(doc, ngay)
		mai = str(getdate(ngay) + timedelta(days=1))
		for ma, n in cua.items():
			d = next(x for x in doc.dong if x.ma_hang == ma)
			o = [x for x in doc.get("chot_ton") or [] if x.ma_hang == ma and str(getdate(x.ngay)) == mai]
			if n is None:
				xong.add(ma)
				for x in [x for x in o if x.get("dem_ngay")]:
					doc.remove(x)
				continue
			tong_sx = cint(d.san_xuat) + cint(d.nha_in_giao)
			may = cint(d.co_the_ban) - (tong_sx - sx.get(ma, 0)) - (khac.get(ma, 0) - cint(d.don_khac)) + dang_giu.get(ma, 0)
			dem = cint(n) + so_quay.get(ma, 0)
			# Lần đếm đầu của món chưa ai ghi số làm: số máy chỉ là số đã bán đổi dấu, không đem ra so.
			truoc = next((x for x in o if x.get("dem_ngay") and not cint(x.cho_chot)), None)
			lan_dau = T.DAU_CHUA_SO in (truoc.dem_ghi or "") if truoc else not T.co_nguon(d) and not _da_co_so(doc, ma)
			if lan_dau:
				may = dem
			elif truoc:
				# Đếm lại trong ngày: số máy lúc này đã theo lần đếm trước. Trả về số máy gốc, không thì lần hai tự so với lần một.
				may += cint(truoc.dem_may) - cint(truoc.dem_tu) - cint(truoc.dem_quay)
			if T.lech_han(dem, may) and ma not in chac:
				hoi.append({"ma": ma, "ten": d.ten_banh or ma, "dem": cint(n)})
				continue
			xong.add(ma)
			for x in o:
				doc.remove(x)
			doc.append("chot_ton", {"ngay": mai, "ma_hang": ma, "ten_banh": d.ten_banh or "", "dem_ngay": ngay, "dem_tu": cint(n), "dem_quay": so_quay.get(ma, 0),
				"dem_ghi": ". ".join(c for c in (ghi_quay.get(ma, ""), T.CAU_CHUA_SO if lan_dau else "") if c)[:500], "dem_may": may, "dem_sx": sx.get(ma, 0), "giu": json.dumps(sorted(giu)), "moc_don": doc.don_doc_luc,
				"nguoi_chot": frappe.session.user, "luc_chot": luc, "ap_mua": 1, "cho_chot": 0, "chot_boi": "",
				"so_luong": T.ton_sang_mai(dem, ngay, ma, don, giu, doc.don_doc_luc, luc, *dm_doi)})
			_bo_anh_chup_cu(doc, ma, mai)
		doc.flags.vgb_dem = True
		doc.save(ignore_permissions=True)
	return xong, hoi


def _bo_anh_chup_cu(doc, ma, tru_ngay):
	"""Lần đếm mới đã có hiệu lực thì các lần cũ thôi tính lại, bỏ danh sách đơn cho bản ghi nhẹ."""
	for x in doc.get("chot_ton") or []:
		if x.ma_hang == ma and x.get("giu") and str(getdate(x.ngay)) < tru_ngay:
			x.giu = ""


def _tim(ngay, ma):
	from vagabond import mua_vu as M

	for ten in M.mua_dang_chay(ngay):
		doc = frappe.get_doc(M.DT, ten, for_update=True)
		x = _dong_dem(doc, ma, getdate(ngay))
		if x is not None:
			return doc, x
	frappe.throw("Món này chưa có số đếm của ngày đang xem. Tải lại rồi thử tiếp.")


def _chan_quan_ly():
	if not la_quan_ly():
		frappe.throw("Chỉ quản lý Sales hoặc Giám đốc xác nhận được đơn đã giao trước lúc đếm.", frappe.PermissionError)


def nhan_so_cho(doc):
	"""Bản vá v1368: số đếm đang nằm chờ quản lý nhận của mùa này cho vào số luôn. Chỉ lần đếm gần nhất của từng món; lệch hẳn thì
	để nguyên, món đó báo cần đếm lại (hộp Tết đếm 0 mà hệ thống còn nhiều: nhận bừa là web ngưng bán). Trả tên món đã nhận."""
	xong, don = [], T.don_mo(json.dumps(_doc_cat(doc).get("don")))
	for ma, x in dem_moi_nhat(doc).items():
		if not cint(x.cho_chot) or don is None or (not _ket(x)["dau"] and T.lech_han(_ket(x)["dem"], x.dem_may)):
			continue
		for y in [y for y in doc.chot_ton if y is not x and y.ma_hang == ma and getdate(y.ngay) == getdate(x.ngay)]:
			doc.remove(y)
		x.cho_chot = 0
		_bo_anh_chup_cu(doc, ma, str(getdate(x.ngay)))
		_tinh_mot(doc, x, don)
		xong.append(ma)
	if xong:
		doc.flags.vgb_dem = True
		doc.save(ignore_permissions=True)
	return xong


def _tinh_mot(doc, x, don):
	giu = T.doc_giu(x.get("giu"))
	if giu is not None:
		x.so_luong = T.ton_sang_mai(cint(x.dem_tu) + cint(x.dem_quay), str(getdate(x.dem_ngay)), x.ma_hang, don, giu, x.moc_don, x.luc_chot, *_khai(doc))


def ghi_ly_do(ngay, ma, ly_do):
	doc, x = _tim(ngay, ma)
	x.ly_do_lech = ly_do or ""
	doc.save(ignore_permissions=True)


def don_dang_giu(doc, x):
	"""Đơn hẹn tới ngày đếm mà máy tính là còn giữ bánh của món này: [{ma, ngay, sl}]."""
	giu, don = T.doc_giu(x.get("giu")), T.don_mo(json.dumps(_doc_cat(doc).get("don")))
	if giu is None or don is None:
		return []
	dm, ngay, ma = _khai(doc)[0], str(getdate(x.dem_ngay)), x.ma_hang
	hop = {m["ma_hop"] for m in dm if m.get("ma_banh") == ma}
	ra = []
	for o in don:
		sl = sum(cint(v) for k, v in o["mon"].items() if k == ma or k in hop)
		if sl and o["ngay"] <= ngay and not o["bill"] and T.con_giu(o, giu, x.moc_don, x.luc_chot):
			ra.append({"ma": o["id"], "ngay": o["ngay"], "sl": sl})
	return sorted(ra, key=lambda o: (o["ngay"], o["ma"]))


def cho_lech(ngay, ma):
	"""Chỗ nên xem của một món mùa đang lệch, và các đơn máy đang giữ bánh."""
	from vagabond import mua_vu as M

	for ten in M.mua_dang_chay(ngay):
		doc = frappe.get_doc(M.DT, ten)
		x = _dong_dem(doc, ma, getdate(ngay))
		if x is None:
			continue
		ra, giu = [], don_dang_giu(doc, x)
		if giu:
			vd = {v.pancake_id: v.ma_don or v.pancake_id for v in frappe.get_all("Van Don", filters={"pancake_id": ["in", [o["ma"] for o in giu]]},
				fields=["pancake_id", "ma_don"], limit_page_length=0, ignore_permissions=True)}
			ra.append({"chu": "Đơn tới hẹn mà chưa bấm giao, máy coi như bánh còn trong tủ (%d đơn). Đơn nào khách đã lấy rồi thì quản lý bấm Đã giao" % len(giu),
				"don": [{"ma": vd.get(o["ma"], o["ma"]), "ngay": o["ngay"], "sl": o["sl"], "bo": o["ma"] if la_quan_ly() else ""} for o in giu[:MAX_KHACH]]})
		sx = sx_toi(doc, str(getdate(ngay))).get(ma, 0)
		if sx > cint(x.dem_sx):
			ra.append({"chu": "Sau lúc đếm bếp ghi thêm %d cái cho ngày này. Đếm lại món này." % (sx - cint(x.dem_sx))})
		if "chưa đếm" in (x.dem_ghi or ""):
			ra.append({"chu": "Có quầy chưa đếm nên máy lấy số máy của quầy. Quầy đếm xong thì lưu lại món này."})
		if cint(x.dem_tu) + cint(x.dem_quay) < cint(x.dem_may):
			ra.append({"chu": "Xem bánh còn ở kho, ở bếp hay đã đem chụp hình, mời thử mà chưa ghi."})
		else:
			ra.append({"chu": "Xem bếp có làm thêm mà chưa ghi ở Kiểm bánh theo mùa không."})
		return ra
	frappe.throw("Món này chưa có số đếm.")


def bo_giu(ngay, ma, don):
	"""Quản lý xác nhận bánh của đơn này đã đi trước lúc đếm: thôi giữ, ở mọi món của lần đếm đó. KHÔNG tự commit."""
	_chan_quan_ly()
	doc, x = _tim(ngay, ma)
	if str(don) not in {o["ma"] for o in don_dang_giu(doc, x)}:
		frappe.throw("Đơn này không còn trong danh sách đang giữ. Tải lại rồi xem số mới.")
	cat = T.don_mo(json.dumps(_doc_cat(doc).get("don")))
	for y in doc.get("chot_ton") or []:
		giu = T.doc_giu(y.get("giu"))
		if giu and str(don) in giu and str(getdate(y.dem_ngay)) == str(getdate(ngay)):
			y.giu = json.dumps(sorted(giu - {str(don)}))
			_tinh_mot(doc, y, cat)
	doc.add_comment("Info", "%s xác nhận đơn %s đã giao trước lúc đếm ngày %s." % (frappe.utils.get_fullname(frappe.session.user), don, getdate(ngay).strftime("%d/%m")))
	doc.save(ignore_permissions=True)


# ------------------------------------ còn bán bao nhiêu, cho mọi màn khác

@frappe.whitelist()
def nhac_xin(ma=None):
	"""Trước khi gửi phiếu xin sản xuất: bánh mùa nào nên đếm lại đã. Chỉ đọc, không chặn."""
	if not frappe.has_permission("Material Request", "create"):
		frappe.throw("Bạn chưa có quyền lập phiếu yêu cầu.", frappe.PermissionError)
	ds = frappe.parse_json(ma) if isinstance(ma, str) else ma
	return {"ds": T.cau_truoc_xin(tinh_hinh(), [str(x) for x in ds or []])}


def ten_nguoi(u):
	return frappe.db.get_value("User", u, "full_name") or "" if u else ""

def tinh_hinh(doc=None):
	"""Một bản số cho Việc hôm nay, Kế hoạch marketing, xin sản xuất, báo cáo tối:
	[{mua, ma, ten, hinh, con, da_ban, da_giao_tinh, dem_luc, dem_boi, dem_cu, thua, nhip, ngay_con, tren_web}]. Chỉ đọc."""
	from vagabond import mua_vu_web, tat_ban_web

	ra, hom_nay = [], getdate()
	hop_ngay = hop_nay(hom_nay)
	for doc in [doc] if doc is not None else mua_nay(hom_nay):
		cat, moi, sx = _doc_cat(doc), dem_moi_nhat(doc), sx_toi(doc, str(hom_nay))
		la_hop = cac_hop(doc)
		khong_dem = hop_ngay | la_hop
		dem = ma_dem(doc, khong_dem)
		tat, loai = tat_ban_web.bang([d.ma_hang for d in doc.dong]), mua_vu_web.loai_cua_mua(doc)
		mo = {}
		for n, ds in (cat.get("mo") or {}).items():
			for ma in ds:
				if n < str(hom_nay):
					mo.setdefault(ma, []).append(n)
		for d in doc.dong:
			hop = d.ma_hang in khong_dem
			if not (T.phai_dem(d) if hop else d.ma_hang in dem) or cint(d.khong_tran):
				continue
			x, dat = None if hop else moi.get(d.ma_hang), (cat.get("dat") or {}).get(d.ma_hang) or {}
			k = _ket(x)
			nhip, con_ngay = T.nhip_ban(dat, mo.get(d.ma_hang) or []), max(0, (getdate(doc.den_ngay) - hom_nay).days + 1)
			so_ngay = (hom_nay - getdate(x.dem_ngay)).days if x else 0
			# Chưa ghi số làm, chưa đếm: số máy chỉ là số đã bán đổi dấu, không phải số còn.
			chua_so = 0 if T.co_nguon(d) or _da_co_so(doc, d.ma_hang) else 1
			con = 0 if chua_so else cint(d.con_thuc_te)
			sx_dem = sx_toi(doc, str(getdate(x.dem_ngay))).get(d.ma_hang, 0) if x else sx.get(d.ma_hang, 0)
			ra.append({"mua": doc.name, "ten_mua": doc.ten_mua, "ma": d.ma_hang, "ten": d.ten_banh or d.ma_hang, "hinh": d.hinh or "", "la_hop": 1 if d.ma_hang in la_hop else 0,
				"con": con, "chua_so": chua_so, "da_ban": cint(d.da_dat) + cint(d.cho_chot) + cint(d.don_khac), "den_ngay": str(doc.den_ngay),
				"dem_ngay": str(x.dem_ngay) if x else "", "dem_luc": str(x.luc_chot or "")[:16] if x else "", "dem_boi": ten_nguoi(x.nguoi_chot) if x else "", "lech_han": int(bool(k and not k["cho"] and not k["dau"] and T.lech_han(k["dem"], k["may"]))),
				"dem_cu": "lần đếm %s chưa được tính" % getdate(x.dem_ngay).strftime("%d/%m") if k and k["cho"] else "" if hop or _ban_het(doc, d) else T.dem_cu(x and x.dem_ngay, x and x.dem_sx, sx_dem, hom_nay, so_ngay),
				"nhip": round(nhip, 1) if nhip is not None else None, "ngay_con": con_ngay, "thua": T.du_kien_thua(con, nhip, con_ngay),
				"tren_web": 1 if not cint((tat.get(d.ma_hang) or {}).get("tat")) and mua_vu_web.co_ban_tren_web(d.as_dict(), d.ma_hang in la_hop, loai.get(d.ma_hang)) else 0})
	return ra
