# -*- coding: utf-8 -*-
"""Tin Zalo nhà cung cấp: đọc chat đã chọn qua Pancake, soạn sẵn việc cho Thu mua, gửi chứng từ khi người bấm (phần chạm hệ).

Anh Việt chọn 01/01/2027 "Nối qua Pancake". Khối này nằm trong màn Đơn mua hàng. Khoá như Zalo của giám đốc (zalo_gd.py):
1. Chỉ tài khoản dùng số Zalo này đọc được tin. Giám đốc khai mã, bật tắt thay được nhưng không đọc được chat.
2. Chỉ đọc chat đã chọn, và chỉ tin gửi SAU lúc chọn. Nội dung cất dạng mã hoá kèm tên chủ; bảng không cấp quyền cho vai nào.
3. Nhật ký lỗi chỉ ghi tên hàm và loại lỗi. Việc đã xong giữ 30 ngày rồi xoá.
4. KHÔNG tự gửi. Mọi tin đi đều do chủ bấm, qua _dang() là chỗ duy nhất gọi Pancake để gửi. Trước khi gọi luôn ghi Đang gửi và lưu;
   mất phản hồi thì dừng ở Chưa rõ, không gửi lại.
5. Không ghi sổ. Việc duy nhất đổi chứng từ là ghi ngày hẹn giao lại (don_mua_cho.hen_lai) và lưu báo giá NHÁP, đều do chủ bấm.
Không chặn được: người có quyền trang này bên Pancake đọc được mọi tin. Tin của chat đã chọn có gửi cho mô hình AI để đọc."""

import functools
import hashlib
import json
import time

import frappe
from frappe.utils import add_days, add_to_date, cint, flt, get_datetime, getdate, now_datetime, nowdate

from vagabond import chat_rieng, pancake_tin as PT, pancake_tin_thuan as P, zalo_gd_thuan as G, zalo_tm_thuan as T

DT = "Vagabond Zalo Thu Mua"
DT_CHAT = "Vagabond Zalo Thu Mua Chat"
DT_VIEC = "Vagabond Zalo Thu Mua Viec"
KHOA = "vgb_zalo_tm"
TRAN_GIAY = 40
DOC_MOI_LUOT = 6
LAN_LOI = 3
GIU_NGAY = 30
TREO_GUI = 5
GUI_LUI_NGAY = 14
GUI = "gui"
DON, UNC, SAO_KE = "don", "unc", "sao_ke"


# ---------------------------------------------------------------- khoá

def _kin(ham):
	"""Lỗi lạ của Frappe ghi Error Log kèm giá trị biến, tức kèm tin nhắn. Ở đây chỉ ghi tên hàm và loại lỗi."""
	@functools.wraps(ham)
	def chay(*a, **k):
		k.pop("cmd", None)
		try:
			return ham(*a, **k)
		except Exception as e:
			if (getattr(e, "http_status_code", None) or 500) < 500:
				raise
			loai = type(e).__name__
		frappe.db.rollback()
		frappe.log_error(title="Zalo thu mua: thao tác bị lỗi", message="%s: %s" % (ham.__name__, loai))
		frappe.db.commit()
		frappe.throw("Hệ thống chưa làm được việc này. Thử lại sau ít phút.")
	return chay


def _cd():
	return frappe.get_doc(DT)


def _dung_duoc(u):
	"""Tài khoản làm việc mua hàng còn hoạt động."""
	from vagabond.quyen_phan_he import VAI_LAM_THU_MUA

	return bool(u) and bool(cint(frappe.db.get_value("User", u, "enabled"))) and bool(set(VAI_LAM_THU_MUA) & set(frappe.get_roles(u)))


def _la_gd(u):
	return bool(u) and "Giám đốc" in frappe.get_roles(u)


def _la_chu(c):
	return bool(c.get("chu")) and c.get("chu") == chat_rieng.nguoi_xem() and _dung_duoc(c.get("chu"))


def _kiem():
	c = _cd()
	if not _la_chu(c):
		frappe.throw("Phần này chỉ tài khoản đang dùng số Zalo thu mua mở được.", frappe.PermissionError)
	return c


def _tok(c):
	from vagabond.lib import key

	return chat_rieng.mo_chu(key(c, "ma"), chat_rieng.CHU_KHOA) or ""


def _dong(d, chu):
	return chat_rieng.dong(json.dumps(d, ensure_ascii=False, default=str), chu)


def _mo(v, chu):
	try:
		d = json.loads(chat_rieng.mo_chu(v, chu) or "{}")
	except ValueError:
		return {}
	return d if isinstance(d, dict) else {}


def _khoa_dong(bang, ten, chu):
	"""Đọc dòng SAU khi khoá: hai lần bấm, hay lượt đọc tin chạy cùng lúc, phải chờ nhau."""
	d = frappe.db.sql("select * from `tab%s` where name = %%s and chu = %%s for update" % bang, (ten, chu), as_dict=True) if isinstance(ten, str) else []
	return d[0] if d else None


def _bam(*x):
	return hashlib.sha256("|".join(str(y) for y in x).encode("utf-8")).hexdigest()[:40]


def _them(bang, ten, cap):
	d = frappe.get_doc(dict(cap, doctype=bang))
	d.flags.vgb_zalo_tm = True
	d.insert(ignore_permissions=True, set_name=ten)


def _luu(bang, ten, cap):
	frappe.db.set_value(bang, ten, cap)


def _chat(c, ten):
	d = _khoa_dong(DT_CHAT, ten, c.chu)
	return (d, _mo(d.kin, c.chu)) if d else (None, {})


def _viec(c, ma, mo=True):
	d = _khoa_dong(DT_VIEC, ma, c.chu)
	if not d or d.loai == GUI or (mo and d.trang_thai not in T.DANG_MO):
		frappe.throw("Việc này đã xử lý xong.")
	return d, _mo(d.kin, c.chu)


# ---------------------------------------------------------------- lượt chạy mỗi phút

def quet():
	"""Cron mỗi phút. Chưa bật thì dừng sau một lần đọc cài đặt."""
	if frappe.flags.get("vagabond_kiem_that") or not cint(frappe.db.get_single_value(DT, "bat")):
		return 0
	khoa = ("%s:%s" % (KHOA, frappe.local.site))[:64]
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa,)) or [[0]])[0][0]):
		return 0
	try:
		return _mot_luot()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _mot_luot():
	from vagabond import loi_gian

	c = _cd()
	if not cint(c.bat) or not _dung_duoc(c.chu):
		return 0
	# Lượt gửi chết giữa chừng (máy chủ khởi động lại): không ai biết tin đã đi chưa, để chủ tự kiểm.
	for x in frappe.get_all(DT_VIEC, filters={"chu": c.chu, "gui_tt": T.DANG_GUI, "gui_luc": ["<", add_to_date(now_datetime(), minutes=-TREO_GUI)]}, pluck="name"):
		_luu(DT_VIEC, x, {"gui_tt": T.CHUA_RO})
	_don_cu(c)
	frappe.db.commit()
	n = 0
	for viec, ham in (("đọc tin", lambda: _danh_dau(c)), ("tìm việc trong tin", lambda: _tim_viec(c))):
		try:
			n += ham()
			if viec == "đọc tin":
				_tinh_trang(True)
		except Exception as e:
			frappe.db.rollback()
			quen = isinstance(e, PT.LoiPancakeTin)
			if viec == "đọc tin":
				_tinh_trang(False, _loi(e) if quen else "Hệ thống chưa đọc được tin. Báo quản trị hệ thống.")
			loi_gian.ghi("Zalo thu mua: chưa %s" % viec, str(e) if quen else "Loại lỗi: %s" % type(e).__name__, gio=6, fr=frappe)
	return n


def _loi(e):
	return str(e).replace("Kết nối kênh", "Cài đặt của phần Tin Zalo")


def _tinh_trang(ok, chu=""):
	frappe.cache().set_value(KHOA + "_tt", {"luc": str(now_datetime())[:16], "ok": 1 if ok else 0, "chu": chu}, expires_in_sec=7 * 86400)


def _don_cu(c):
	"""Xoá việc đã xong, chứng từ đã gửi quá GIU_NGAY ngày. Việc còn mở giữ nguyên."""
	frappe.db.sql("delete from `tab%s` where chu = %%s and trang_thai not in %%s and modified < %%s" % DT_VIEC,
		(c.chu, tuple(T.DANG_MO), add_to_date(now_datetime(), days=-GIU_NGAY)))


def _danh_dau(c):
	"""Hỏi Pancake cuộc nào vừa đổi, đánh dấu những chat đã chọn. Mốc chỉ dời khi đã lật hết danh sách."""
	tok = _tok(c)
	if not (c.trang and tok):
		raise PT.LoiPancakeTin("Thiếu mã trang hoặc mã truy cập trang.")
	chon = {x.name: x for x in frappe.get_all(DT_CHAT, filters={"chu": c.chu, "bat": 1}, fields=["name", "doi"], limit_page_length=0)}
	if not chon:
		return 0
	bat_dau, moc, n = int(time.time()), max(cint(c.tu), cint(c.moc)), 0
	for h in PT._hoi_thoai_moi(c.trang, tok, moc - P.LUI_GIAY):
		x, doi = chon.get(G.ten_dong(c.chu, h["id"])), str(h.get("updated_at") or "")
		if x and (not doi or x.doi != doi):
			_luu(DT_CHAT, x.name, {"doi": doi, "cho": 1, "lan_loi": 0, "thu_lai": None})
			n += 1
	if bat_dau > moc:
		frappe.db.set_single_value(DT, "moc", bat_dau, update_modified=False)
	frappe.db.commit()
	return n


def _tim_viec(c):
	"""Đọc các chat có tin mới, cũ trước. Người ta hay nhắn liền mấy câu nên chờ ngừng nhắn mới đọc."""
	from vagabond import loi_gian

	n, han, tok = 0, time.monotonic() + TRAN_GIAY, _tok(c)
	for ten in frappe.get_all(DT_CHAT, filters={"chu": c.chu, "bat": 1, "cho": 1}, pluck="name", order_by="modified asc", limit_page_length=0):
		if n >= DOC_MOI_LUOT or time.monotonic() > han:
			break
		x, d = _chat(c, ten)
		if not x or not cint(x.bat) or (x.thu_lai and get_datetime(x.thu_lai) > now_datetime()):
			frappe.db.commit()
			continue
		frappe.db.commit()
		try:
			n += 1 if _mot_chat(c, tok, x, d) else 0
		except Exception as e:
			# Một chat hỏng không chặn các chat sau.
			frappe.db.rollback()
			_hong(x, "con")
			loi_gian.ghi("Zalo thu mua: chưa đọc được một chat", "Loại lỗi: %s" % type(e).__name__, gio=6, fr=frappe)
		frappe.db.commit()
	return n


def _mot_chat(c, tok, x, d):
	"""Tìm việc trong tin mới của một chat. Trả 1 khi đã đọc xong, 0 khi phải chờ."""
	# _tin_cua cần hồ sơ hội thoại để biết ai là khách: dựng từ mã đã cất, khỏi hỏi lại danh sách.
	h = {"id": d["ma"], "type": "INBOX", "from": {"id": d["ma"], "name": d["ten"], "is_group": bool(d.get("nhom"))}, "customers": []}
	tu = cint(x.tu)
	try:
		ds, _dau = PT._tin_cua(c.trang, tok, d["ma"], max(tu, cint(x.da_toi) - T.NHO_GIAY))
	except PT.LoiTuChoi:
		return _hong(x, "")
	except PT.LoiPancakeTin:
		return _hong(x, "con")
	tho = P.doc_tin(P.RIENG, c.trang, h, ds, tu)
	tin = [{"ma": G.dau(y["ma_tin"]), "ra": 1 if y["chieu"] == "Ra" else 0, "ai": y.get("nguoi_gui") or "", "loai": y.get("loai") or "", "duong": y.get("tep") or "",
		"chu": str(y.get("noi_dung") or "[%s]" % (y.get("loai") or "Tin"))[:G.DAI_TIN], "ms": y["luc_ms"]} for y in tho]
	moi = T.tin_moi(tin, d.get("da") or {}, cint(x.da_toi), G.la_may)
	vao = [y for y in moi if not y["ra"]]
	if vao:
		nay, gio = now_datetime(), time.time()
		luc = lambda ms: add_to_date(nay, seconds=-max(0, int(gio - ms / 1000)))  # noqa: E731
		if not G.toi_luot(luc(vao[-1]["ms"]), luc(vao[0]["ms"]), nay):
			return 0
		cu = [y for y in tin if y not in moi][-T.SO_NGU_CANH:]
		viec = _hoi_ai(d, cu, moi, nay)
		if viec is None:
			if cint(x.lan_loi) + 1 < LAN_LOI:
				return _hong(x, "con")
			# Đọc mãi không được thì vẫn hiện một dòng để người mở Zalo xem, không im lặng bỏ tin.
			viec = [{"loai": T.KHAC, "dong": moi.index(vao[-1]), "tom_tat": "Có tin mới hệ thống chưa đọc được, mở Zalo để xem", "ngay": "", "so_hd": "", "mon": [], "gom_thue": None}]
		for v in viec:
			_ghi_viec(c, x, d, v, moi, luc)
	nay_x, nd = _chat(c, x.name)
	if nay_x:
		toi, da = T.nho_tin(nd.get("da") or {}, tin, cint(nay_x.da_toi))
		cap = {"da_toi": toi, "lan_loi": 0, "thu_lai": None, "kin": _dong(dict(nd, da=da), c.chu)}
		if nay_x.doi == x.doi:
			cap["cho"] = 0
		_luu(DT_CHAT, x.name, cap)
	return 1


def _hong(x, con):
	"""Chưa đọc được: lùi giờ thử lại. con rỗng là Pancake từ chối riêng chat này: hết lần thử thì thôi tới khi có tin mới."""
	lan = cint(x.lan_loi) + 1
	_luu(DT_CHAT, x.name, {"lan_loi": lan, "thu_lai": add_to_date(now_datetime(), minutes=min(60, 10 * lan)), "cho": 0 if not con and lan >= LAN_LOI else 1})
	return 0


def _ghi_viec(c, x, d, v, moi, luc):
	goc = moi[v["dong"]]
	ten = _bam(c.chu, x.name, goc["ma"], v["loai"])
	if frappe.db.exists(DT_VIEC, ten):
		return
	# Vài tin quanh tin gốc để người đọc hiểu mà không phải mở Zalo.
	tin = [{"ra": y["ra"], "ai": y["ai"], "chu": y["chu"]} for y in moi[max(0, v["dong"] - 4):v["dong"] + 1]]
	_them(DT_VIEC, ten, {"chu": c.chu, "chat": x.name, "loai": v["loai"], "trang_thai": T.CHO_GIA if v["loai"] == T.NGUON else T.MOI, "luc": luc(goc["ms"]),
		"kin": _dong({"tom_tat": v["tom_tat"], "ngay": v["ngay"], "so_hd": v["so_hd"], "mon": v["mon"], "gom_thue": v["gom_thue"], "tin": tin}, c.chu)})


def _hoi_ai(d, cu, moi, nay):
	"""Danh sách việc, None khi mô hình không trả lời được."""
	import base64

	from vagabond import mo_hinh_ai
	from vagabond.giay_bep_zalo import _nho_lai, _tai

	anh, gui = [], [dict(y) for y in moi]
	for y in [z for z in gui if z["loai"] == "Ảnh" and z["duong"] and not z["ra"]][-T.SO_ANH:]:
		try:
			b, kieu = _nho_lai(_tai(y["duong"]))
		except Exception:
			# Ảnh hết hạn hay hỏng: dòng chữ [Ảnh] vẫn còn để mô hình và người biết có ảnh.
			continue
		anh.append({"type": "image", "source": {"type": "base64", "media_type": kieu, "data": base64.b64encode(b).decode()}})
		y.update({"chu": "[Ảnh %d]" % len(anh), "anh": 1})
	nd = T.loi_nguoi(d["ten"], cint(d.get("nhom")), cu, gui, nay)
	return T.doc_viec(_ai(mo_hinh_ai.MO_HINH_DOC_ANH, T.LUAT, anh + [{"type": "text", "text": nd}] if anh else nd, 1500), gui, nay)


def _ai(mo_hinh, luat, nd, dai):
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import cfg, key

	khoa = key(cfg(), "tro_ly_khoa")
	if not khoa:
		return ""
	try:
		r, _m = mo_hinh_ai.goi(requests, khoa, mo_hinh, lambda m: mo_hinh_ai.than_yeu_cau(m, luat, nd, dai), 40, tro_ly.API, viec="zalo_thu_mua")
		return mo_hinh_ai.doc_chu(r.json()) if r.status_code < 400 else ""
	except Exception:
		# Không ghi vết: vết lỗi có thể mang nội dung tin. Người gọi đếm số lần hỏng.
		return ""


# ---------------------------------------------------------------- khối trên màn Đơn mua hàng

def _ten_ncc(cac):
	return {s.name: s.supplier_name or s.name for s in frappe.get_all("Supplier", filters={"name": ["in", [x for x in cac if x] or [""]]},
		fields=["name", "supplier_name"], limit_page_length=0)}


def _ds_viec(c, loc=None):
	return frappe.get_all(DT_VIEC, filters=dict({"chu": c.chu, "loai": ["!=", GUI], "trang_thai": ["in", T.DANG_MO]}, **(loc or {})),
		fields=["name", "chat", "loai", "trang_thai", "luc", "nhac_ngay", "gui_tt", "kin"], order_by="luc desc", limit_page_length=0)


def _goi_man(c):
	u = chat_rieng.nguoi_xem()
	if not _la_chu(c):
		# Giám đốc khai mã thay được. Chưa ai dùng thì người mua hàng được mời khai. Người khác không biết phần này có tồn tại.
		if _la_gd(u):
			return {"gd": 1, "bat": cint(c.bat), "trang": c.trang or "", "co_ma": 1 if _tok(c) else 0, "chu": c.chu or "", "nguoi": _nguoi_mua(),
				"tt": frappe.cache().get_value(KHOA + "_tt") or {}}
		return {"khai": 1} if not _dung_duoc(c.get("chu")) and _dung_duoc(u) else None
	chat = {x.name: _mo(x.kin, c.chu) for x in frappe.get_all(DT_CHAT, filters={"chu": c.chu}, fields=["name", "kin"], limit_page_length=0)}
	ten, nay, ds = _ten_ncc({x.get("ncc") for x in chat.values()}), str(nowdate()), []
	for x in _ds_viec(c):
		d, ch = _mo(x.kin, c.chu), chat.get(x.chat) or {}
		ds.append({"ma": x.name, "loai": x.loai, "tt": x.trang_thai, "luc": str(x.luc or "")[:16], "nhac": str(x.nhac_ngay or ""),
			"den_hen": 1 if x.nhac_ngay and str(x.nhac_ngay) <= nay else 0, "ten": ten.get(ch.get("ncc")) or ch.get("ten") or "Nhà cung cấp",
			"moi": 0 if ch.get("ncc") else 1, "tom_tat": d.get("tom_tat") or "", "gui": x.gui_tt or ""})
	ds.sort(key=lambda x: 0 if x["den_hen"] else 1)
	return {"bat": cint(c.bat), "trang": c.trang or "", "co_ma": 1 if _tok(c) else 0, "tt": frappe.cache().get_value(KHOA + "_tt") or {},
		"so_chat": frappe.db.count(DT_CHAT, {"chu": c.chu, "bat": 1}), "ds": ds}


@frappe.whitelist()
@_kin
def cho_man():
	"""Khối Tin Zalo nhà cung cấp. None khi người xem không dùng phần này."""
	return _goi_man(_cd())


def viec_can_lam(nguoi):
	"""Một dòng ở Việc cần làm của chủ: chỉ số lượng, không mang tên ai hay chữ nào trong tin."""
	if frappe.db.get_single_value(DT, "chu") != nguoi or chat_rieng.nguoi_xem() != nguoi or not cint(frappe.db.get_single_value(DT, "bat")):
		return []
	n = frappe.db.count(DT_VIEC, {"chu": nguoi, "trang_thai": T.MOI, "loai": ["!=", GUI]}) + frappe.db.count(DT_VIEC,
		{"chu": nguoi, "trang_thai": ["in", [x for x in T.DANG_MO if x != T.MOI]], "nhac_ngay": ["<=", nowdate()]})
	return [{"loai": "zalo_tm", "ma": "zalo_tm", "nhom": "%d việc từ Zalo nhà cung cấp" % n, "phu": "Mở Đơn mua hàng để xử lý", "tt": "cho_lam", "ngay": str(nowdate())}] if n else []


def _nguoi_mua():
	from vagabond.quyen_phan_he import VAI_LAM_THU_MUA

	ten = frappe.get_all("Has Role", filters={"role": ["in", list(VAI_LAM_THU_MUA)], "parenttype": "User"}, pluck="parent", distinct=True, limit_page_length=0)
	return [{"k": u.name, "ten": u.full_name or u.name} for u in frappe.get_all("User", filters={"name": ["in", ten or [""]], "enabled": 1, "user_type": "System User"},
		fields=["name", "full_name"], order_by="full_name asc", limit_page_length=0) if u.name != "Administrator"]


@frappe.whitelist(methods=["POST"])
@_kin
def luu(trang=None, ma=None, bat=None, chu=None):
	"""Khai mã Pancake, bật tắt. Người mua hàng khai cho mình; giám đốc khai thay và chọn tài khoản dùng."""
	u = chat_rieng.nguoi_xem()
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	d = _cd()
	gd = _la_gd(u)
	chu = str(chu or "").strip() if gd else u
	chu = chu or (d.chu if gd else u)
	if not gd and not _dung_duoc(u):
		frappe.throw("Phần này dành cho bộ phận Thu mua.", frappe.PermissionError)
	if not gd and d.chu and d.chu != u and _dung_duoc(d.chu):
		frappe.throw("Số Zalo thu mua đang do tài khoản khác dùng. Nhờ giám đốc đổi nếu cần.", frappe.PermissionError)
	if cint(bat) and not _dung_duoc(chu):
		frappe.throw("Chọn tài khoản Thu mua sẽ dùng số Zalo này.")
	trang, ma, truoc = str(trang or "").strip(), str(ma or "").strip(), cint(d.bat)
	doi = (d.chu or "") != (chu or "") or bool(trang and trang != d.trang)
	if doi and (d.chu or d.trang):
		# Số Zalo khác hay người dùng khác: chat, việc, mã cũ không còn đúng người.
		for bang in (DT_VIEC, DT_CHAT):
			frappe.db.delete(bang, {"chu": d.chu or chu})
		if trang and trang != d.trang:
			d.ma = ""
		d.moc = 0
	if trang:
		if not P.RE_TRANG_ZCN.match(trang):
			frappe.throw("Mã trang Zalo trên Pancake gồm pzl_ và dãy số, chép nguyên từ địa chỉ trang Pancake.")
		_khong_trung(trang)
		d.trang = trang
	if ma and ma.strip("*"):
		d.ma = chat_rieng.dong(ma, chat_rieng.CHU_KHOA)
	d.chu = chu or None
	if bat is not None:
		d.bat = 1 if cint(bat) else 0
	if d.bat and not (d.trang and d.ma):
		frappe.throw("Điền Mã trang và Mã truy cập trang của Pancake trước khi bật.")
	if d.bat and (doi or not truoc):
		# Bật lại thì chỉ nhận tin từ lúc này, không dội tin của mấy ngày tắt.
		d.tu, d.moc = int(time.time()), 0
		for x in frappe.get_all(DT_CHAT, filters={"chu": d.chu}, pluck="name", limit_page_length=0):
			_luu(DT_CHAT, x, {"tu": d.tu, "da_toi": 0, "cho": 0})
	d.flags.vgb_zalo_tm = True
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return _goi_man(_cd())


def _khong_trung(trang):
	"""Một số Zalo chỉ nối một nơi: hai nơi cùng đọc thì chat khách hay chat riêng lọt sang đây."""
	c = frappe.get_doc(chat_rieng.DT_CD)
	if trang in [str(c.get(o) or "").strip() for o in P.O_TRANG] or trang == str(frappe.db.get_single_value("Vagabond Zalo Giam Doc", "trang") or "").strip():
		frappe.throw("Số Zalo này đang nối ở phần khác của hệ thống. Gỡ ở đó trước rồi khai lại ở đây.")


@frappe.whitelist(methods=["POST"])
@_kin
def thu():
	"""Nút Thử kết nối: hỏi Pancake một lượt, không ghi gì."""
	c = _cd()
	if not (_la_chu(c) or _la_gd(chat_rieng.nguoi_xem())):
		_kiem()
	try:
		ds = PT._goi("GET", "pages/%s/conversations" % c.trang, _tok(c), {"type": "INBOX", "since": int(time.time()) - 86400,
			"until": int(time.time()), "order_by": "updated_at"}, phien="v2").get("conversations") or []
	except PT.LoiPancakeTin as e:
		frappe.throw(_loi(e), title="Chưa nối được Pancake")
	return {"so": len(ds), "du": 1 if len(ds) >= P.TRANG_HT else 0}


# ---------------------------------------------------------------- chọn chat

@frappe.whitelist(methods=["POST"])
@_kin
def khung(moi=0):
	"""Danh sách chat để chọn, kèm nhà cung cấp gần giống tên chat. Chỉ tên chat, không có tin nào."""
	from vagabond import zalo_gd_hen as H
	from vagabond.bao_gia_mua import khop_ncc

	c = _kiem()
	try:
		ra, du = H._khung(c, moi)
	except PT.LoiPancakeTin as e:
		frappe.throw(_loi(e), title="Chưa đọc được danh sách chat")
	co = {x.name: dict(_mo(x.kin, c.chu), bat=cint(x.bat)) for x in frappe.get_all(DT_CHAT, filters={"chu": c.chu}, fields=["name", "bat", "kin"], limit_page_length=0)}
	thay = {x["k"] for x in ra}
	# Chat đã chọn mà Pancake lượt này không trả vẫn phải hiện, không thì không bỏ chọn được.
	ra = ra + [{"k": k, "ten": v.get("ten"), "nhom": cint(v.get("nhom"))} for k, v in co.items() if k not in thay and v["bat"]]
	ncc = frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "supplier_name", "tax_id"], order_by="supplier_name asc", limit_page_length=0)
	return {"du": du, "ncc": [{"k": s.name, "ten": s.supplier_name or s.name} for s in ncc], "ds": [{"k": x["k"], "ten": x["ten"], "nhom": cint(x["nhom"]),
		"chon": (co.get(x["k"]) or {}).get("bat", 0), "ncc": co[x["k"]].get("ncc") or "" if x["k"] in co else khop_ncc(x["ten"], "", ncc)["ma"]} for x in ra]}


@frappe.whitelist(methods=["POST"])
@_kin
def luu_chat(ds=None):
	"""Lưu các chat được đọc. ds: [{k, ncc}]; ncc trống là bên mới, chưa có trong hệ thống. Chat không có trong ds thì thôi đọc."""
	from vagabond import zalo_gd_hen as H

	c = _kiem()
	try:
		ds = json.loads(ds or "[]")
		chon = {str(x["k"]): str(x.get("ncc") or "") for x in ds}
	except (ValueError, TypeError, KeyError, AttributeError):
		frappe.throw("Danh sách chat không hợp lệ. Mở lại Cài đặt rồi chọn.")
	ncc = {x for x in chon.values() if x}
	if ncc - set(frappe.get_all("Supplier", filters={"name": ["in", list(ncc) or [""]], "disabled": 0}, pluck="name", limit_page_length=0)):
		frappe.throw("Có nhà cung cấp không còn dùng. Chọn lại nhà cung cấp.")
	# Khoá cài đặt: hai lần bấm Lưu chờ nhau; đổi chủ hay đổi số xen giữa thì bỏ.
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	co = {x: 1 for x in frappe.get_all(DT_CHAT, filters={"chu": c.chu}, pluck="name", limit_page_length=0)}
	khung_, tu = None, int(time.time())
	for k, n in chon.items():
		if k in co:
			x, d = _chat(c, k)
			cap = {"kin": _dong(dict(d, ncc=n), c.chu)}
			if not cint(x.bat):
				# Chọn lại: chỉ đọc tin từ lúc này, tin gửi trong lúc không đọc vẫn là riêng tư.
				cap.update({"bat": 1, "tu": tu, "da_toi": 0, "cho": 0, "doi": ""})
			_luu(DT_CHAT, k, cap)
			continue
		if khung_ is None:
			khung_ = {x["k"]: x for x in H._khung(c)[0]}
		if k not in khung_:
			frappe.throw("Có chat Pancake không còn trả về. Mở lại Cài đặt rồi chọn.")
		_them(DT_CHAT, k, {"chu": c.chu, "bat": 1, "cho": 0, "tu": tu, "da_toi": 0, "kin": _dong({"ma": khung_[k]["ma"], "ten": khung_[k]["ten"], "nhom": khung_[k]["nhom"], "ncc": n}, c.chu)})
	for k in co:
		if k not in chon:
			_luu(DT_CHAT, k, {"bat": 0, "cho": 0})
	frappe.db.commit()
	return _goi_man(c)


# ---------------------------------------------------------------- chi tiết một việc

def _don_mo(ncc):
	"""Đơn mua đã xác nhận còn chờ giao của nhà này, ngày hẹn gần trước."""
	from vagabond import don_mua_cho as M

	if not ncc:
		return []
	lai = M.co_o_hen_lai()
	ra = []
	for p in frappe.get_all("Purchase Order", filters={"supplier": ncc, "docstatus": 1, "status": ["not in", ["Closed", "Completed"]], "per_received": ["<", 99.99]},
			fields=["name", "transaction_date", "schedule_date", "grand_total", "per_received", "vgb_huy"] + ([M.O_HEN_LAI] if lai else []), limit_page_length=0):
		if cint(p.vgb_huy):
			continue
		ra.append({"ma": p.name, "ngay": str(p.transaction_date), "goc": str(p.schedule_date or ""), "hen": str(M.hen_hieu_luc(p.schedule_date, p.get(M.O_HEN_LAI) if lai else None) or ""),
			"tien": flt(p.grand_total), "nhan": flt(p.per_received)})
	return sorted(ra, key=lambda x: (x["hen"] or "9", x["ma"]))


def _hoa_don(ncc):
	"""Hoá đơn đã ghi sổ của nhà này kèm từng lần trả: mọi tờ còn nợ và 20 tờ gần nhất."""
	from vagabond import cong_ncc_muc_thuan as m
	from vagabond.cong_ncc_muc import tong_theo_so

	if not ncc:
		return []
	loc, cot = {"supplier": ncc, "docstatus": 1, "is_return": 0, "is_opening": ["!=", "Yes"]}, ["name", "bill_no", "bill_date", "posting_date", "grand_total",
		"rounded_total", "base_grand_total", "base_rounded_total", "outstanding_amount", "currency", "credit_to", "company"]
	hd = {}
	for them, so in (({"outstanding_amount": [">", 0]}, 0), ({}, 20)):
		for h in frappe.get_all("Purchase Invoice", filters=dict(loc, **them), fields=cot, order_by="posting_date desc, creation desc", limit_page_length=so):
			hd.setdefault(h.name, h)
	if not hd:
		return []
	tk = {a.name: a.account_currency for a in frappe.get_all("Account", filters={"name": ["in", list({h.credit_to for h in hd.values()})]}, fields=["name", "account_currency"], limit_page_length=0)}
	tra = frappe.db.sql("""select against_voucher_no hd, voucher_no ma, voucher_type loai_ct, min(posting_date) ngay, sum(amount_in_account_currency) tien
		from `tabPayment Ledger Entry` where party_type='Supplier' and party=%s and against_voucher_type='Purchase Invoice' and against_voucher_no in %s
		and delinked=0 and voucher_no!=against_voucher_no group by against_voucher_no, voucher_no, voucher_type""", (ncc, tuple(hd)), as_dict=True)
	theo, phieu = m.gom_tra(tra), {}
	for r in tra:
		if r.loai_ct == "Payment Entry":
			phieu.setdefault(r.hd, []).append(r.ma)
	tep = _tep_unc(ncc, {h: phieu.get(h) or [] for h in hd})
	ra = []
	for h in sorted(hd.values(), key=lambda x: str(x.posting_date), reverse=True):
		h.account_currency = tk.get(h.credit_to) or "VND"
		tong = flt(tong_theo_so(h))
		ra.append({"ma": h.name, "so": h.bill_no or "", "ngay": str(h.bill_date or h.posting_date), "tong": tong, "con": flt(h.outstanding_amount), "te": h.account_currency,
			"tt": m.tt_hd(tong, h.outstanding_amount), "tra": theo.get(h.name) or [], "unc": len(tep.get(h.name) or [])})
	return ra


def _tep_unc(ncc, theo_hd):
	"""{hoá đơn: [đường dẫn tệp uỷ nhiệm chi]}."""
	pe, hs = _nguon_unc(ncc, theo_hd)
	return {h: list(dict.fromkeys([u for p in v for u in pe.get(p) or []] + [u for x in hs if h in x["hd"] for u in x["tep"]])) for h, v in theo_hd.items()}


def _nguon_unc(ncc, theo_hd):
	"""({phiếu chi: [tệp]}, [hồ sơ thanh toán có tệp]). Chỉ phiếu chi của đúng nhà này, và hồ sơ chỉ gồm hoá đơn của nhà này:
	tờ chi chung cho nhiều nhà không được đưa cho một nhà xem."""
	from vagabond import tep_dinh_kem, tra_tien_app

	loc = lambda ds: [u for u in dict.fromkeys(ds) if str(u).startswith(("/private/files/", "/files/"))]  # noqa: E731
	cac = sorted({p for v in theo_hd.values() for p in v})
	pe = {p.name: loc(tep_dinh_kem.doc_ds(p.vgb_chi_unc)) for p in frappe.get_all("Payment Entry", filters={"name": ["in", cac or [""]], "docstatus": 1,
		"party_type": "Supplier", "party": ncc}, fields=["name", "vgb_chi_unc"], limit_page_length=0)}
	dong = frappe.db.sql("""select d.parent hs, d.hoa_don hd, h.ngay_thanh_toan, h.unc_luc, h.tong_tien, h.con_lai from `tabVagabond Ho So TT Dong` d join `tabVagabond Ho So TT` h on h.name=d.parent
		where d.hoa_don in %s and h.trang_thai='Da thanh toan' and ifnull(h.unc_tep,'')!=''""", (tuple(theo_hd) or ("",),), as_dict=True)
	hs = {r.hs for r in dong}
	khac = {r[0] for r in frappe.db.sql("""select distinct d.parent from `tabVagabond Ho So TT Dong` d left join `tabPurchase Invoice` p on p.name=d.hoa_don
		where d.parent in %s and ifnull(p.supplier,'')!=%s""", (tuple(hs) or ("",), ncc))}
	nho = {}
	for r in dong:
		if r.hs in khac:
			continue
		if r.hs not in nho:
			nho[r.hs] = {"hd": [], "tep": loc([f.file_url for f in tra_tien_app.ds_unc_tho(r.hs)]), "ngay": str(r.ngay_thanh_toan or "") or str(r.unc_luc or "")[:10], "tien": [flt(r.tong_tien), flt(r.con_lai)]}
		nho[r.hs]["hd"].append(r.hd)
	return pe, list(nho.values())


def _doi_dvt(cac_ma):
	return {(r.parent, r.uom): flt(r.conversion_factor) for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ["in", list(cac_ma) or [""]], "parenttype": "Item"},
		fields=["parent", "uom", "conversion_factor"], limit_page_length=0)}


def _gia_noi_khac(ma, ncc):
	"""Giá nhập gần nhất mỗi nhà khác trong một năm, tính trên đơn vị kho, rẻ trước."""
	co = {}
	for r in frappe.db.sql("""select pr.supplier, pr.supplier_name ten, pr.posting_date ngay, i.base_net_amount / i.stock_qty gia from `tabPurchase Receipt Item` i
			join `tabPurchase Receipt` pr on pr.name = i.parent where pr.docstatus = 1 and pr.is_return = 0 and i.item_code = %s and pr.supplier != %s
			and pr.posting_date >= %s and i.stock_qty > 0 and i.base_net_amount > 0 order by pr.posting_date desc, pr.creation desc""",
			(ma, ncc or "", add_days(nowdate(), -365)), as_dict=True):
		co.setdefault(r.supplier, {"ten": r.ten or r.supplier, "ngay": str(r.ngay), "gia": flt(r.gia, 2)})
	return sorted(co.values(), key=lambda x: x["gia"])[:3]


def _so_gia(ncc, mon):
	"""So từng dòng giá với giá đang mua. mon: [{viet, ma, ten, dvt, dvts, gia, anh, gia_viet}]."""
	from vagabond import gia_mua

	cac = [m["ma"] for m in mon if m.get("ma")]
	gia, hs = gia_mua.gia_kho(cac), _doi_dvt(cac)
	kho = {i.name: i.stock_uom for i in frappe.get_all("Item", filters={"name": ["in", cac or [""]]}, fields=["name", "stock_uom"], limit_page_length=0)}
	sl = {r[0]: flt(r[1]) / 3 for r in frappe.db.sql("""select i.item_code, sum(i.stock_qty) from `tabPurchase Receipt Item` i join `tabPurchase Receipt` pr on pr.name = i.parent
		where pr.docstatus = 1 and i.item_code in %s and pr.posting_date >= %s group by i.item_code""", (tuple(cac) or ("",), add_days(nowdate(), -90)))}
	for m in mon:
		if not m.get("ma"):
			continue
		f = 1.0 if m["dvt"] == kho.get(m["ma"]) else hs.get((m["ma"], m["dvt"])) or 0
		m.update({"dvt_kho": kho.get(m["ma"]) or "", "he_so": f, "cu": (gia.get(m["ma"]) or {}).get("gia"), "sl_thang": round(max(0, sl.get(m["ma"]) or 0), 2), "khac": _gia_noi_khac(m["ma"], ncc)})
		m["ss"] = T.so_sanh(m.get("gia"), f, m["cu"], m["sl_thang"])
	return mon


def _khop_gia(ncc, ds):
	from vagabond.bao_gia_mua import _khop_cac_mon

	ra = _khop_cac_mon([{"viet": x["ten"], "dvt_viet": x["dvt"], "sl": 1, "gia": x["gia"], "nhac": []} for x in ds], ncc)
	return [{"viet": m["viet"], "ma": m["ma"], "ten": m["ten"] or m["viet"], "dvt": m["dvt"], "dvts": m["dvts"], "nhac_dvt": m.get("nhac_dvt") or "", "gia": m["gia"],
		"gia_viet": x["viet"], "anh": cint(x.get("anh"))} for m, x in zip(ra, ds)]


@frappe.whitelist(methods=["POST"])
@_kin
def xem(ma=None):
	"""Một việc kèm số liệu đối chiếu lấy từ hệ thống lúc này, và câu trả lời soạn sẵn."""
	c = _kiem()
	x, d = _viec(c, ma, mo=False)
	_y, ch = _chat(c, x.chat)
	ncc = ch.get("ncc") or ""
	r = {"ma": x.name, "loai": x.loai, "tt": x.trang_thai, "luc": str(x.luc or "")[:16], "nhac": str(x.nhac_ngay or ""), "gui": x.gui_tt or "", "ncc": ncc,
		"ten": _ten_ncc([ncc]).get(ncc) or ch.get("ten") or "Nhà cung cấp", "ten_chat": ch.get("ten") or "", "tom_tat": d.get("tom_tat") or "", "tin": d.get("tin") or [],
		"ngay": d.get("ngay") or "", "gom_thue": d.get("gom_thue"), "da_luu": d.get("sq") or "", "ket_qua": d.get("ket_qua") or ""}
	if x.loai in (T.GIAO, T.NHAN, T.THIEU):
		r["don"] = _don_mo(ncc)
		r["chon"] = T.chon_don(r["don"], "\n".join(t["chu"] for t in r["tin"]))
		r["cau"] = T.cau_tra_loi(x.loai, {"don": r["chon"], "ngay": r["ngay"]})
		# Đổi đơn hay đổi ngày trên màn thì câu trả lời đổi theo, không để câu cũ ghi sai đơn, sai ngày.
		r["mau"] = [T.cau_tra_loi(x.loai, {"don": "@don", "ngay": n}) for n in ("", "@ngay")]
	elif x.loai == T.TIEN:
		r["hd"] = _hoa_don(ncc)
		r["chon"] = T.chon_hd(r["hd"], d.get("so_hd"))
		r["so_hd"] = d.get("so_hd") or ""
		for h in r["hd"]:
			h["cau"] = T.cau_tra_loi(T.TIEN, {"hd": h})
		r["cau"] = next((h["cau"] for h in r["hd"] if h["ma"] == r["chon"]), T.cau_tra_loi(T.TIEN, {}))
	elif x.loai == T.GIA:
		r["mon"] = _so_gia(ncc, d.get("mon_chon") or _khop_gia(ncc, d.get("mon") or []))
		r["cau"] = T.cau_tra_loi(T.GIA, r)
	else:
		r["cau"] = T.cau_tra_loi(x.loai, {})
	frappe.db.commit()
	return r


def _mon_gui(mon):
	"""Dòng giá người dùng đã chọn lại: kiểm mã, đơn vị, số ở máy chủ, không tin màn."""
	try:
		ds = json.loads(mon or "[]")
	except (ValueError, TypeError):
		ds = None
	if not isinstance(ds, list) or len(ds) > T.SO_MON or not all(isinstance(x, dict) for x in ds):
		frappe.throw("Danh sách món không hợp lệ. Tải lại màn.")
	ma = {str(x.get("ma") or "") for x in ds} - {""}
	mon_ = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", list(ma) or [""]], "is_purchase_item": 1, "disabled": 0, "has_variants": 0},
		fields=["name", "item_name", "stock_uom"], limit_page_length=0)}
	hs, ra = _doi_dvt(ma), []
	for x in ds:
		k, dv = str(x.get("ma") or ""), str(x.get("dvt") or "")
		if k and k not in mon_:
			frappe.throw("Có mã hàng không mua được nữa. Chọn lại mã.")
		dvts = list(dict.fromkeys([mon_[k].stock_uom] + [u for (m, u) in hs if m == k])) if k else []
		if k and dv not in dvts:
			dv = mon_[k].stock_uom
		gia = flt(x.get("gia"))
		ra.append({"viet": str(x.get("viet") or "")[:140], "ma": k, "ten": mon_[k].item_name or k if k else str(x.get("viet") or "")[:140], "dvt": dv, "dvts": dvts, "nhac_dvt": "",
			"gia": gia if 0 < gia < 1e12 else None, "gia_viet": str(x.get("gia_viet") or "")[:40], "anh": cint(x.get("anh"))})
	return ra


@frappe.whitelist(methods=["POST"])
@_kin
def so_gia(ma=None, mon=None):
	"""Người dùng chọn lại mã, đơn vị hay sửa giá: nhớ lại và so lại."""
	c = _kiem()
	x, d = _viec(c, ma)
	d["mon_chon"] = _mon_gui(mon)
	_luu(DT_VIEC, x.name, {"kin": _dong(d, c.chu)})
	frappe.db.commit()
	return xem(ma)


@frappe.whitelist(methods=["POST"])
@_kin
def luu_gia(ma=None, mon=None):
	"""Lưu thành một Báo giá nhà cung cấp NHÁP. Không đổi bảng giá, không ghi sổ. Bấm hai lần vẫn một báo giá."""
	c = _kiem()
	x, d = _viec(c, ma)
	if d.get("sq") and frappe.db.exists("Supplier Quotation", d["sq"]):
		return {"ma": d["sq"], "da_co": 1}
	_y, ch = _chat(c, x.chat)
	if not ch.get("ncc"):
		frappe.throw("Chat này chưa gắn nhà cung cấp. Gắn nhà cung cấp trước rồi lưu báo giá.")
	mon = _mon_gui(mon)
	dong = _so_gia(ch["ncc"], [m for m in mon if m["ma"] and m["gia"]])
	if not dong:
		frappe.throw("Chưa có món nào đủ mã hàng và giá để lưu.")
	if any(not m["he_so"] for m in dong):
		frappe.throw("Có món chưa khai đơn vị tính này. Chọn đơn vị khác.")
	from vagabond.atelier import _cong_ty

	sq = frappe.get_doc({"doctype": "Supplier Quotation", "supplier": ch["ncc"], "company": _cong_ty(), "transaction_date": nowdate(),
		"items": [{"item_code": m["ma"], "qty": 1, "uom": m["dvt"], "conversion_factor": m["he_so"], "rate": m["gia"]} for m in dong],
		"terms": "Giá nhà cung cấp báo qua Zalo ngày %s." % getdate(x.luc).strftime("%d/%m/%Y")})
	sq.insert(ignore_permissions=True)
	_luu(DT_VIEC, x.name, {"kin": _dong(dict(d, sq=sq.name, mon_chon=mon), c.chu)})
	frappe.db.commit()
	return {"ma": sq.name, "da_co": 0, "so": len(dong), "bo": len(mon) - len(dong)}


@frappe.whitelist(methods=["POST"])
@_kin
def lam(ma=None, viec=None, don=None, ngay=None, buoc=None, ncc=None):
	"""Ghi kết quả của một việc. hen: ngày giao mới của đơn; vet: ghi chú vào đơn; nguon: bước theo dõi; gan: gắn nhà cung cấp; xong, bo."""
	from vagabond import don_mua_cho as M, nhan_hang

	c = _kiem()
	x, d = _viec(c, ma)
	_y, ch = _chat(c, x.chat)
	bao = ""
	if viec in ("hen", "vet"):
		po = next((p for p in _don_mo(ch.get("ncc")) if p["ma"] == don), None)
		if not po:
			frappe.throw("Đơn này không còn chờ giao, hoặc không phải của nhà cung cấp này. Chọn lại đơn.")
		if viec == "vet":
			bao = "Đã ghi chú vào đơn %s" % don
			nhan_hang._ghi_vet("Purchase Order", don, "Nhà cung cấp nhắn qua Zalo: %s" % ({T.NHAN: "đã nhận đơn", T.THIEU: "báo thiếu hàng", T.GIAO: "giao đúng hẹn"}.get(x.loai) or "có tin mới"))
	elif viec == "nguon":
		if x.loai != T.NGUON or buoc not in T.BUOC_NGUON:
			frappe.throw("Chọn lại bước theo dõi.")
		n = str(getdate(ngay)) if ngay else None
		if n and n < nowdate():
			frappe.throw("Ngày nhắc phải từ hôm nay trở đi.")
		_luu(DT_VIEC, x.name, {"trang_thai": buoc, "nhac_ngay": n if buoc in T.DANG_MO else None})
		frappe.db.commit()
		return {"bao": "Đã ghi: %s" % buoc, "man": _goi_man(c)}
	elif viec == "gan":
		if ncc and not frappe.db.exists("Supplier", {"name": ncc, "disabled": 0}):
			frappe.throw("Nhà cung cấp này không còn dùng. Chọn lại nhà cung cấp.")
		_luu(DT_CHAT, x.chat, {"kin": _dong(dict(ch, ncc=ncc or ""), c.chu)})
		frappe.db.commit()
		return {"bao": "Đã gắn nhà cung cấp", "man": _goi_man(c)}
	elif viec not in ("xong", "bo"):
		frappe.throw("Thao tác không hợp lệ.")
	if viec == "hen":
		n = str(getdate(ngay)) if ngay else ""
		if not n:
			frappe.throw("Chọn ngày giao.")
		doi = n > po["goc"]
		bao = "Đơn %s giao ngày %s%s" % (don, T.ngay_vn(n), "" if doi else ". Ngày hẹn trên đơn giữ nguyên, đã ghi chú vào đơn")
	_luu(DT_VIEC, x.name, {"trang_thai": T.BO if viec == "bo" else T.XONG, "nhac_ngay": None, "kin": _dong(dict(d, ket_qua=bao), c.chu)})
	if viec == "hen":
		if doi:
			# Hàm này tự lưu, nên việc và ngày hẹn cùng vào một lượt lưu; đơn không hẹn được thì cả hai cùng không ghi.
			M.hen_lai(don, n, "nhà cung cấp báo qua Zalo")
		else:
			# Hẹn lại chỉ dùng để lùi ngày: giao sớm hay đúng ngày gốc thì chỉ ghi lại.
			nhan_hang._ghi_vet("Purchase Order", don, "Nhà cung cấp báo qua Zalo sẽ giao ngày %s" % T.ngay_vn(n))
	frappe.db.commit()
	return {"bao": bao or "Đã xong", "man": _goi_man(c)}


@frappe.whitelist()
@_kin
def tep_unc(ma=None, hd=None, so=0):
	"""Mở một tờ uỷ nhiệm chi. Chỉ tờ của hoá đơn thuộc đúng nhà cung cấp trong chat của việc này."""
	c = _kiem()
	x, _d = _viec(c, ma, mo=False)
	_y, ch = _chat(c, x.chat)
	ds = _tep_cua_hd(ch.get("ncc"), hd)
	frappe.db.commit()
	if not 0 <= cint(so) < len(ds):
		frappe.throw("Không thấy tệp này.")
	ten, b = _doc_file(ds[cint(so)])
	frappe.local.response.filename, frappe.local.response.filecontent, frappe.local.response.type = ten, b, "download"
	frappe.local.response.display_content_as = "inline"


def _tep_cua_hd(ncc, hd):
	if not (ncc and isinstance(hd, str) and frappe.db.exists("Purchase Invoice", {"name": hd, "supplier": ncc, "docstatus": 1})):
		return []
	p = frappe.db.sql_list("""select distinct voucher_no from `tabPayment Ledger Entry` where party_type='Supplier' and party=%s and against_voucher_type='Purchase Invoice'
		and against_voucher_no=%s and voucher_type='Payment Entry' and delinked=0""", (ncc, hd))
	return _tep_unc(ncc, {hd: p})[hd]


def _doc_file(url):
	f = frappe.get_doc("File", frappe.db.get_value("File", {"file_url": url}, "name"))
	b = f.get_content()
	return f.file_name, b if isinstance(b, bytes) else str(b).encode("utf-8")


# ---------------------------------------------------------------- chứng từ nên gửi

def _khoa_gui(c, kieu, ma):
	"""Khoá một chứng từ đã gửi: đơn, biên bản theo mã, uỷ nhiệm chi theo từng tệp."""
	return _bam(c.chu, GUI, kieu, ma)


def _cong_viec_gui(c):
	"""Chứng từ của các nhà đã nối chat mà chưa gửi qua Zalo: đơn mua vừa xác nhận, uỷ nhiệm chi, đối chiếu công nợ tháng trước.
	Chỉ tính chứng từ trong GUI_LUI_NGAY ngày gần đây và từ ngày chọn chat, để mở lần đầu không đổ ra chứng từ cũ đã gửi tay."""
	from vagabond.doi_chieu_ncc import DT as DT_BB

	theo = {}
	for x in frappe.get_all(DT_CHAT, filters={"chu": c.chu, "bat": 1}, fields=["name", "creation", "kin"], limit_page_length=0):
		d = _mo(x.kin, c.chu)
		if d.get("ncc"):
			theo.setdefault(d["ncc"], []).append({"chat": x.name, "ten": d["ten"], "nhom": cint(d.get("nhom")), "tu": str(getdate(x.creation))})
	if not theo:
		return []
	lui, ten, ra = str(add_days(nowdate(), -GUI_LUI_NGAY)), _ten_ncc(theo), []
	for p in frappe.get_all("Purchase Order", filters={"supplier": ["in", list(theo)], "docstatus": 1, "status": ["not in", ["Closed", "Completed"]], "transaction_date": [">=", lui]},
			fields=["name", "supplier", "transaction_date", "schedule_date", "grand_total", "vgb_huy"], order_by="creation desc", limit_page_length=0):
		if not cint(p.vgb_huy):
			ra.append({"kieu": DON, "ma": p.name, "ncc": p.supplier, "ngay": str(p.transaction_date), "chu": "Đơn %s, giao ngày %s" % (p.name, T.ngay_vn(p.schedule_date)), "tien": flt(p.grand_total)})
	tra = frappe.db.sql("""select l.against_voucher_no hd, l.party ncc, l.voucher_no pe, max(l.posting_date) ngay, -sum(l.amount_in_account_currency) tien, max(pi.bill_no) so, max(l.account_currency) te
		from `tabPayment Ledger Entry` l join `tabPurchase Invoice` pi on pi.name=l.against_voucher_no where l.party_type='Supplier' and l.party in %s
		and l.against_voucher_type='Purchase Invoice' and l.voucher_type='Payment Entry' and l.delinked=0 and l.posting_date>=%s group by 1, 2, 3""", (tuple(theo), lui), as_dict=True)
	for ncc in {r.ncc for r in tra}:
		cua = [r for r in tra if r.ncc == ncc]
		# Một tờ uỷ nhiệm chi trả nhiều hoá đơn thì gửi một lần, ghi đủ số hoá đơn. Tờ của lần trả cũ hơn khoảng này không hiện lại.
		for m in T.gom_unc([dict(r, tien=flt(r.tien)) for r in cua], *_nguon_unc(ncc, {h: [r.pe for r in cua if r.hd == h] for h in {r.hd for r in cua}})):
			so = m["so"]
			if m["ngay"] >= lui:
				ra.append({"kieu": UNC, "ma": m["hd"][0], "khoa": m["tep"], "tep": [m["tep"]], "ncc": ncc, "ngay": m["ngay"],
					"chu": "Uỷ nhiệm chi hoá đơn %s" % ", ".join(so[:6]) + (" và %d tờ khác" % (len(so) - 6) if len(so) > 6 else ""), "tien": m["tien"], "te": m["te"]})
	# Đối chiếu: chỉ kỳ Thu mua hay Kế toán đã lập bản ghi trên màn Đối chiếu công nợ, không tự phát số cho nhà cung cấp.
	for b in frappe.get_all(DT_BB, filters={"ncc": ["in", list(theo)], "den_ngay": [">=", add_days(nowdate(), -45)], "gui_luc": [">=", lui]},
			fields=["name", "ncc", "ky", "gui_luc"], limit_page_length=0):
		ra.append({"kieu": SAO_KE, "ma": b.name, "ncc": b.ncc, "ngay": str(getdate(b.gui_luc)), "chu": "Đối chiếu công nợ kỳ %s" % b.ky, "tien": None})
	kq = []
	for x in ra:
		# Một chứng từ đi một chat: nhóm chung trước, không có nhóm thì chat riêng. Khoá theo chứng từ nên đổi chat không gửi lại.
		ch = sorted(theo[x["ncc"]], key=lambda y: (-y["nhom"], y["ten"]))[0]
		if x["ngay"] >= ch["tu"]:
			kq.append(dict(x, k=_khoa_gui(c, x["kieu"], x.pop("khoa", "") or x["ma"]), chat=ch["chat"], ten=ten.get(x["ncc"]) or ch["ten"], ten_chat=ch["ten"], nhom=ch["nhom"]))
	return sorted(kq, key=lambda x: (x["ten"], x["kieu"], x["ma"]))


@frappe.whitelist(methods=["POST"])
@_kin
def ds_gui():
	"""Chứng từ nên gửi lúc này. Tờ đã gửi qua đây thì không hiện lại."""
	c = _kiem()
	ds = _cong_viec_gui(c)
	da = {x.name: x.gui_tt for x in frappe.get_all(DT_VIEC, filters={"chu": c.chu, "loai": GUI, "name": ["in", [x["k"] for x in ds] or [""]]}, fields=["name", "gui_tt"], limit_page_length=0)}
	return {"ds": [dict({o: v for o, v in x.items() if o != "tep"}, gui=da.get(x["k"]) or "") for x in ds if da.get(x["k"]) not in (T.DA_GUI, T.BO)]}


@frappe.whitelist(methods=["POST"])
@_kin
def gui_tep(k=None, bo=0):
	"""Gửi MỘT chứng từ vào đúng chat của nhà đó. bo: đã gửi tay rồi, khỏi nhắc. Khoá theo chứng từ nên bấm hai lần chỉ đi một tin."""
	c = _kiem()
	x = next((y for y in _cong_viec_gui(c) if y["k"] == k), None)
	if not x:
		frappe.throw("Chứng từ này không còn cần gửi. Tải lại màn.")
	cu = _khoa_dong(DT_VIEC, k, c.chu)
	if cu and cu.gui_tt == T.CHUA_RO and not cint(bo):
		frappe.throw("Lần trước chưa rõ tệp đã tới chưa. Mở Zalo kiểm lại. Đã tới rồi thì bấm Đã gửi tay.")
	if cu and cu.gui_tt in (T.DANG_GUI, T.DA_GUI, T.BO):
		return {"tt": cu.gui_tt, "bao": "Chứng từ này đã đánh dấu gửi tay." if cu.gui_tt == T.BO else "Chứng từ này đã gửi hoặc đang gửi."}
	cap = {"gui_tt": T.BO if cint(bo) else T.DANG_GUI, "gui_luc": now_datetime(), "trang_thai": T.XONG}
	if cu:
		_luu(DT_VIEC, k, cap)
	else:
		try:
			_them(DT_VIEC, k, dict(cap, chu=c.chu, chat=x["chat"], loai=GUI, luc=now_datetime(), kin=""))
		except frappe.DuplicateEntryError:
			# Hai lần bấm cùng lúc: dòng kia đã giữ việc gửi này.
			frappe.db.rollback()
			return {"tt": T.DANG_GUI, "bao": "Chứng từ này đang gửi."}
	frappe.db.commit()
	if cint(bo):
		return {"tt": T.BO, "bao": ""}
	_y, ch = _chat(c, x["chat"])
	frappe.db.commit()
	tt, bao = _gui(c, ch, _cau_kem(x), lambda: _dung_tep(x))
	_luu(DT_VIEC, k, {"gui_tt": tt if tt != T.MOI else ""})
	frappe.db.commit()
	return {"tt": tt, "bao": bao}


def _cau_kem(x):
	if x["kieu"] == DON:
		return "Gửi bên mình đơn đặt hàng %s. Nhờ bên mình xem và xác nhận ngày giao." % x["ma"]
	if x["kieu"] == UNC:
		return "Gửi bên mình %s%s. Nhờ bên mình kiểm tra lại." % (x["chu"][0].lower() + x["chu"][1:], ", số tiền %s" % T.tien_te(x["tien"], x["te"]) if x["tien"] is not None else "")
	return "Gửi bên mình biên bản %s. Nhờ bên mình kiểm tra và báo lại nếu có lệch." % (x["chu"][0].lower() + x["chu"][1:])


def _dung_tep(x):
	"""[(tên, nội dung, kiểu)] của chứng từ."""
	import mimetypes

	if x["kieu"] == DON:
		from vagabond.cong_ncc_muc import MAU_IN

		f = frappe.attach_print("Purchase Order", x["ma"], print_format=MAU_IN if frappe.db.exists("Print Format", MAU_IN) else None)
		return [("don-dat-hang-%s.pdf" % x["ma"], f["fcontent"], "application/pdf")]
	if x["kieu"] == SAO_KE:
		from vagabond import doi_chieu_ncc as dc

		ten, b = dc.bien_ban_pdf(frappe.db.get_value(dc.DT, x["ma"], "*", as_dict=True))
		return [(ten, b, "application/pdf")]
	return [(t, b, mimetypes.guess_type(t)[0] or "application/octet-stream") for t, b in (_doc_file(u) for u in x["tep"])]


# ---------------------------------------------------------------- gửi

def _dang(c, ma_ht, than):
	"""Chỗ DUY NHẤT gửi tin đi. Người gọi đã ghi Đang gửi và lưu trước."""
	PT._goi("POST", PT._duong_tin(c.trang, ma_ht), _tok(c), than=dict(than, action="reply_inbox"))


def _gui(c, ch, cau, tep=None):
	"""(trạng thái, câu báo). MOI là chắc chắn chưa đi, được bấm lại. Pancake nhận tệp hai bước, và một tin chỉ mang chữ HOẶC tệp."""
	from urllib.parse import quote

	da = False
	try:
		if tep:
			ma = []
			try:
				for t in tep():
					i = PT._goi("POST", "pages/%s/upload_contents" % quote(c.trang, safe=""), _tok(c), tep={"file": t}).get("id")
					if not i:
						raise PT.LoiPancakeTin("Pancake chưa nhận tệp này. Thử lại hoặc gửi tay trên Zalo.")
					ma.append(i)
			except PT.LoiPancakeTin as e:
				# Mới đưa tệp lên Pancake, tin chưa đi.
				return T.MOI, _loi(e)
			except Exception as e:
				frappe.log_error(title="Zalo thu mua: chưa dựng được tệp gửi", message="Loại lỗi: %s" % type(e).__name__)
				return T.MOI, "Hệ thống chưa dựng được tệp để gửi. Thử lại, hoặc gửi tay trên Zalo."
			if not ma:
				return T.MOI, "Chứng từ này không có tệp để gửi."
			_dang(c, ch["ma"], {"content_ids": ma})
			da = True
		_dang(c, ch["ma"], {"message": cau})
	except (PT.LoiMang, PT.LoiMayChu):
		return (T.DA_GUI, "Đã gửi tệp, câu nhắn kèm thì chưa rõ đã tới chưa.") if da else (T.CHUA_RO, "Mất phản hồi từ Pancake nên chưa rõ tin đã tới chưa. Mở Zalo kiểm lại, đừng gửi lại ngay.")
	except PT.LoiPancakeTin as e:
		return (T.DA_GUI, "Đã gửi tệp, chưa gửi được câu nhắn kèm.") if da else (T.MOI, _loi(e))
	return T.DA_GUI, ""


@frappe.whitelist(methods=["POST"])
@_kin
def gui(ma=None, chu=None, hd=None):
	"""Chủ bấm Gửi câu trả lời đang thấy. hd: gửi kèm uỷ nhiệm chi của hoá đơn này."""
	cau, loi = G.kiem_gui(chu)
	if loi:
		frappe.throw(loi)
	c = _kiem()
	# Ghi xong việc rồi vẫn trả lời được.
	x, _d = _viec(c, ma, mo=False)
	if x.gui_tt == T.DA_GUI and x.gui_luc and get_datetime(x.gui_luc) > add_to_date(now_datetime(), minutes=-1):
		frappe.throw("Vừa gửi câu trả lời xong. Chờ một phút rồi gửi câu tiếp.")
	if x.gui_tt in (T.DANG_GUI, T.CHUA_RO):
		frappe.throw("Câu trả lời này đang gửi hoặc chưa rõ đã tới chưa. Mở Zalo kiểm lại rồi trả lời tiếp trên Zalo.")
	_y, ch = _chat(c, x.chat)
	if not _y or not cint(_y.bat):
		frappe.throw("Chat này không còn nối với hệ thống. Trả lời trên Zalo.")
	tep, giu = None, []
	if hd:
		cac = _tep_cua_hd(ch.get("ncc"), hd)
		if not cac:
			frappe.throw("Hoá đơn này chưa có uỷ nhiệm chi để gửi kèm.")
		tep = lambda: _dung_tep({"kieu": UNC, "tep": cac})  # noqa: E731
		giu = _giu_unc(c, x.chat, cac)
	_luu(DT_VIEC, x.name, {"gui_tt": T.DANG_GUI, "gui_luc": now_datetime()})
	frappe.db.commit()
	tt, bao = _gui(c, ch, cau, tep)
	for k in [x.name] + giu:
		_luu(DT_VIEC, k, {"gui_tt": tt if tt != T.MOI else ""})
	frappe.db.commit()
	return {"tt": tt, "bao": bao}


def _giu_unc(c, chat, cac):
	"""Ghi Đang gửi cho từng tệp gửi kèm câu trả lời, để nút Gửi đơn, uỷ nhiệm chi không gửi lại. Trả khoá các dòng vừa giữ.
	Tệp đã gửi rồi thì vẫn kèm được: nhà cung cấp hay xin lại."""
	giu = []
	for k in sorted(_khoa_gui(c, UNC, u) for u in cac):
		cu, cap = _khoa_dong(DT_VIEC, k, c.chu), {"gui_tt": T.DANG_GUI, "gui_luc": now_datetime(), "trang_thai": T.XONG}
		if cu and cu.gui_tt in (T.DANG_GUI, T.CHUA_RO):
			frappe.throw("Uỷ nhiệm chi này đang gửi hoặc chưa rõ đã tới chưa. Mở Zalo kiểm lại, hoặc bỏ tích gửi kèm.")
		if cu and cu.gui_tt:
			continue
		if cu:
			_luu(DT_VIEC, k, cap)
		else:
			try:
				_them(DT_VIEC, k, dict(cap, chu=c.chu, chat=chat, loai=GUI, luc=now_datetime(), kin=""))
			except frappe.DuplicateEntryError:
				frappe.db.rollback()
				frappe.throw("Uỷ nhiệm chi này đang gửi.")
		giu.append(k)
	return giu
