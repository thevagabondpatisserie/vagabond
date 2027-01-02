# -*- coding: utf-8 -*-
"""v1192 Zalo của giám đốc qua Pancake: đọc mỗi phút, soạn sẵn câu trả lời; nhân viên hỏi thì máy tự trả lời (phần chạm hệ).

Anh Việt 29/12/2026: nối Zalo cá nhân của giám đốc vào Pancake để máy tính không phải mở, KHÔNG đưa vào Madeleine. Vì vậy phần này
không ghi gì vào Vagabond Hoi Thoai hay Vagabond Tin Nhan, chỉ mượn cửa gọi Pancake và phép đọc tin.

KHOÁ RIÊNG TƯ (trong Zalo này có tin gia đình)
1. Chỉ chủ số Zalo, tức tài khoản có vai Giám đốc đã khai mã, thấy phần này. Người khác hỏi thì hệ thống trả về rỗng.
2. Hai bảng không cấp quyền cho vai nào. Nội dung, tên người nhắn, mã cuộc chat lưu dạng MÃ HOÁ kèm tên chủ (chat_rieng.dong).
3. Cuộc chat đã xong hay đã tắt đọc thì xoá nội dung ngay, chỉ giữ dấu băm.
4. Nhật ký lỗi chỉ ghi loại lỗi. Từ v1310 không còn chuông điện thoại và không còn danh sách chờ duyệt trên màn Hôm nay (anh Việt
   31/12/2026: "anh không vào duyệt đâu"): cuộc máy không tự trả lời được nằm lại cho người soạn, chủ trả lời thẳng trên Zalo.
5. Tin đi bằng hai đường. Chủ bấm Gửi. Hoặc máy TỰ GỬI (v1222, anh Việt 30/12/2026: "anh chỉ cần em tự gửi tin đi trao đổi mỗi khi có
   nhân viên nhắn đến"), khi đủ cả: khung chat nằm trong danh sách Chat nhân viên chủ đã chọn, chữ không chạm tiền, lương, nhân sự, duyệt
   (T.cau_nhay), trong giờ, chưa quá T.TRAN_TU_GUI tin một ngày. Thiếu một điều thì nằm lại chờ chủ. Danh sách trống là không tự gửi gì.
6. _dang() là chỗ duy nhất gọi Pancake để gửi. Trước khi gọi luôn ghi Đang gửi và lưu; mất phản hồi thì dừng ở Chưa rõ, không gửi lại.
Không chặn được: người giữ khoá site trên máy chủ, người có quyền trang này bên Pancake. Nội dung có gửi cho mô hình AI để soạn."""

import functools
import json
import time

import frappe
from frappe.utils import add_to_date, cint, now_datetime

from vagabond import chat_rieng, pancake_tin as PT, pancake_tin_thuan as P, zalo_gd_thuan as T

DT = "Vagabond Zalo Giam Doc"
DT_TIN = "Vagabond Zalo Giam Doc Tin"
KHOA = "vgb_zalo_gd"
KHOA_TT = "vgb_zalo_gd_tt"
# Dấu "cuộc này đã đọc". Đổi tên khi cần đọc lại mọi cuộc (v1358).
KHOA_DOC = "vgb_zalo_gd_doc2"
KHOA_DEM = "vgb_zalo_gd_dem"
VAI = "Giám đốc"
TRAN_GIAY = 40
SOAN_MOI_LUOT = 5
LAN_LOI = 3
# Đọc lùi để câu soạn có ngữ cảnh; tin trước lúc bật không tự thành việc chờ.
LUI_NGU_CANH = 3 * 86400
# Chat được đọc mà một ngày qua giám đốc chưa nhắn gì: đọc lùi thêm để ra đủ các tin chưa trả lời.
LUI_CHO = 7 * 86400
TREO_GUI = 5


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
		frappe.log_error(title="Zalo giám đốc: thao tác bị lỗi", message="%s: %s" % (ham.__name__, loai))
		frappe.db.commit()
		frappe.throw("Hệ thống chưa làm được việc này. Thử lại sau ít phút.")
	return chay


def _cd():
	return frappe.get_doc(DT)


def _duoc_khai(u):
	return bool(u) and VAI in frappe.get_roles(u)


def _chu_con_dung(u):
	return bool(u) and bool(cint(frappe.db.get_value("User", u, "enabled"))) and _duoc_khai(u)


def _la_chu(c):
	return bool(c.get("chu")) and c.get("chu") == chat_rieng.nguoi_xem() and _duoc_khai(c.get("chu"))


def _kiem(c):
	if not _la_chu(c):
		frappe.throw("Phần này chỉ chủ số Zalo mở được.", frappe.PermissionError)


def _tok(c):
	from vagabond.lib import key

	return chat_rieng.mo_chu(key(c, "ma"), chat_rieng.CHU_KHOA) or ""


def _dong(d, chu):
	return chat_rieng.dong(json.dumps(d, ensure_ascii=False), chu)


def _mo(v, chu):
	try:
		d = json.loads(chat_rieng.mo_chu(v, chu) or "{}")
	except ValueError:
		return {}
	return d if isinstance(d, dict) else {}


def nhan_vien(c):
	"""Các khung chat chủ cho máy tự gửi: {k: {ma, ten, nhom}}."""
	return {k: v for k, v in _mo(c.get("nhan_vien"), c.chu).items() if isinstance(v, dict)}


def duoc_doc(c, k, ten):
	"""Chat được đưa vào bản tổng hợp: Chat nhân viên đã chọn, và mọi chat có chữ VGB trong tên, chat mới cũng vậy. Tự gửi thì vẫn chỉ nhan_vien()."""
	return T.chat_vgb(ten) or k in nhan_vien(c)


def doi_gio():
	"""Hàm đổi mili giây của tin sang giờ hệ thống, bằng khoảng cách tới bây giờ nên không phụ thuộc múi giờ máy chủ."""
	nay, gio = now_datetime(), time.time()
	return lambda ms: add_to_date(nay, seconds=-max(0, int(gio - ms / 1000)))


def goi_chi(c):
	"""Tên những người giám đốc gọi là chị, học từ chính câu giám đốc nhắn trong chat riêng."""
	return _mo(c.get("goi_chi"), c.chu)


def _hoc_goi(c, ten, tin):
	"""Nhớ hay bỏ nhớ người này. Chỉ ghi khi đổi. Hai lượt đọc không chạy cùng lúc (get_lock), nhưng chủ có thể vừa đổi số nên đọc sau khoá."""
	moi, k = T.hoc_goi_chi(tin), T.gon_ten(ten)
	if moi is None or not k or (k in goi_chi(c)) == bool(moi):
		return
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	if frappe.db.get_single_value(DT, "chu", cache=False) != c.chu or frappe.db.get_single_value(DT, "trang", cache=False) != c.trang:
		return
	d = _mo(frappe.db.get_single_value(DT, "goi_chi", cache=False), c.chu)
	if moi:
		d[k] = 1
	else:
		d.pop(k, None)
	c.goi_chi = _dong(d, c.chu)
	frappe.db.set_single_value(DT, "goi_chi", c.goi_chi, update_modified=False)


def con_luot(k):
	return cint(frappe.cache().get_value(_khoa_dem(k))) < T.TRAN_TU_GUI


def _khoa_dem(k):
	return "%s:%s:%s" % (KHOA_DEM, k, str(now_datetime())[:10])


def ghi_nhat_ky(c, ten, cau, k):
	"""Tin máy tự gửi: giữ một ngày gần nhất (đã mã hoá) cho bản tổng hợp. k là khung chat. Gọi sau khi tin đã đi."""
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	cu = _mo(frappe.db.get_single_value(DT, "nhat_ky"), c.chu).get("ds") or []
	nay = now_datetime()
	ds = T.ghep_nhat_ky(cu, {"luc": str(nay)[:19], "ten": ten, "chu": cau, "k": k}, nay)
	frappe.db.set_single_value(DT, "nhat_ky", _dong({"ds": ds}, c.chu), update_modified=False)


def _luu(ten, cap):
	frappe.db.set_value(DT_TIN, ten, cap)


def _khoa_dong(ten, chu):
	"""Đọc dòng SAU khi khoá: hai lần bấm, hay lượt đọc tin chạy cùng lúc, phải chờ nhau."""
	d = frappe.db.sql("select * from `tab%s` where name = %%s and chu = %%s for update" % DT_TIN, (ten, chu), as_dict=True)
	return d[0] if d else None


def _don(trang_thai=T.XONG):
	return {"trang_thai": trang_thai, "kin": "", "muc": "", "da_bao": 0, "lan_loi": 0, "gui_luc": None}


# ---------------------------------------------------------------- lượt chạy mỗi phút

def quet():
	"""Cron mỗi phút. Chưa bật thì dừng sau một lần đọc cài đặt."""
	if frappe.flags.get("vagabond_kiem_that") or not cint(frappe.db.get_single_value(DT, "bat")):
		return 0
	khoa = "%s:%s" % (KHOA, frappe.local.site)
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa[:64],)) or [[0]])[0][0]):
		return 0
	try:
		return _mot_luot()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa[:64],))


def _mot_luot():
	from vagabond import loi_gian

	c = _cd()
	if not cint(c.bat) or not _chu_con_dung(c.chu):
		return 0
	# Lượt gửi chết giữa chừng (máy chủ khởi động lại): không ai biết tin đã đi chưa, để chủ tự kiểm.
	for x in frappe.get_all(DT_TIN, filters={"chu": c.chu, "trang_thai": T.DANG_GUI, "gui_luc": ["<", add_to_date(now_datetime(), minutes=-TREO_GUI)]}, pluck="name"):
		_luu(x, {"trang_thai": T.CHUA_RO})
	frappe.db.commit()
	n = 0
	from vagabond import zalo_gd_goi as G, zalo_gd_hen as H

	for viec, ham in (("gửi tin hẹn", lambda: H.gui_den_gio(c)), ("đọc tin", lambda: _doc(c)), ("soạn câu trả lời", lambda: _soan(c)), ("tự trả lời nhân viên", lambda: _tu_gui(c)), ("gọi người soạn", lambda: G.goi(c))):
		try:
			so = ham()
			n += so if viec == "đọc tin" else 0
			if viec == "đọc tin":
				_tinh_trang(True)
		except Exception as e:
			frappe.db.rollback()
			quen = isinstance(e, PT.LoiPancakeTin)
			if viec == "đọc tin":
				_tinh_trang(False, _loi(e) if quen else "Hệ thống chưa đọc được tin. Báo quản trị hệ thống.")
			loi_gian.ghi("Zalo giám đốc: chưa %s" % viec, str(e) if quen else "Loại lỗi: %s" % type(e).__name__, gio=6, fr=frappe)
	return n


def _loi(e):
	"""Câu của cửa Pancake chỉ sang Kết nối kênh của Madeleine; mã của số này khai ở nút Cài đặt cạnh đây."""
	return str(e).replace("Kết nối kênh", "Cài đặt của phần Tin Zalo")


def _tinh_trang(ok, chu=""):
	frappe.cache().set_value(KHOA_TT, {"luc": str(now_datetime())[:16], "ok": 1 if ok else 0, "chu": chu}, expires_in_sec=7 * 86400)


def _doc(c):
	"""Đọc cuộc chat vừa đổi. Mốc chỉ dời khi đã đọc hết, để không sót tin."""
	from vagabond import loi_gian

	trang, tok = c.trang, _tok(c)
	if not (trang and tok):
		raise PT.LoiPancakeTin("Thiếu mã trang hoặc mã truy cập trang.")
	bat_dau, han = int(time.time()), time.monotonic() + TRAN_GIAY
	moc = max(cint(c.tu), cint(c.moc))
	n, het, lien = 0, True, 0
	for h in PT._hoi_thoai_moi(trang, tok, moc - P.LUI_GIAY):
		if time.monotonic() > han:
			het = False
			break
		if P.bo_hoi_thoai(P.RIENG, h, trang):
			continue
		ten = T.ten_dong(c.chu, h["id"])
		doi, khoa_ht = str(h.get("updated_at") or ""), "%s:%s" % (KHOA_DOC, ten)
		if doi and frappe.cache().get_value(khoa_ht) == doi:
			continue
		if cint(frappe.db.get_value(DT_TIN, ten, "khong_doc")):
			continue
		try:
			xong = _ghi_cuoc(c, trang, tok, h, ten)
		except PT.LoiTuChoi:
			# Pancake từ chối riêng cuộc này, hỏi lại cũng vậy: bỏ qua để không giữ các cuộc khác.
			xong = True
		except Exception as e:
			# Một cuộc hỏng không chặn các cuộc sau; mốc đứng lại để lượt sau đọc lại cuộc đó.
			frappe.db.rollback()
			het, lien = False, lien + 1
			if lien >= 3:
				raise
			if not isinstance(e, PT.LoiPancakeTin):
				loi_gian.ghi("Zalo giám đốc: chưa đọc được một cuộc chat", "Loại lỗi: %s" % type(e).__name__, gio=6, fr=frappe)
			continue
		lien = 0
		frappe.db.commit()
		if xong is None:
			het = False
			continue
		n += 1
		frappe.cache().set_value(khoa_ht, doi, expires_in_sec=86400)
	if het and bat_dau > moc:
		frappe.db.set_single_value(DT, "moc", bat_dau, update_modified=False)
		frappe.db.commit()
	return n


def _doc_cuoc(c, trang, tok, h, ten):
	"""(tin gần đây làm ngữ cảnh, các tin chưa trả lời, có thể còn tin cũ hơn). Phần thứ hai chỉ có ở chat được đọc (duoc_doc)."""
	nay, tu = int(time.time()), cint(c.tu)
	doc = duoc_doc(c, ten, P.ten_khach(h, trang))
	nho = _mo(frappe.db.get_value(DT_TIN, ten, "kin"), c.chu) if doc else {}
	cu, xa = nho.get("cho") or None, max(tu, nay - LUI_CHO)
	# Đã nhớ phần trước thì đọc lùi tới tin cuối đã nhớ, để máy chủ nghỉ hơn một ngày không để lại khoảng hở.
	cuoi_cu = cu[-1]["ms"] // 1000 if cu else nay
	lui = max(xa, min(nay - 86400, cuoi_cu))
	# Có tin mới chen vào lúc đang lật trang thì Pancake trả lặp tin: mỗi mã chỉ tính một lần.
	lay = lambda moc: list({m.get("id"): m for m in PT._tin_cua(trang, tok, h["id"], moc)[0]}.values())  # noqa: E731
	ds = lay(lui)
	tin = lambda moc: P.doc_tin(P.RIENG, trang, h, ds, moc)  # noqa: E731

	def gan():
		"""Ba ngày gần nhất. Tin chờ đã cũ hơn thì lấy từ lúc bật, không thì đọc lại một cuộc cũ lại tưởng đã trả lời."""
		ra = T.rut_tin(tin(nay - LUI_NGU_CANH))
		return ra if T.chua_dap(ra) else T.rut_tin(tin(tu))
	if not doc:
		return gan(), None, 0
	thieu, moi = 0, T.gon_tin(tin(tu))
	if cu is None and xa < lui and not any(x["ra"] for x in moi):
		try:
			ds = lay(xa)
			moi = T.gon_tin(tin(tu))
		except PT.LoiPancakeTin:
			# Nhóm nhắn quá dày, lật không kịp: giữ phần đã đọc, ghi rõ là có thể còn nữa. Không để một nhóm giữ mốc đọc của mọi cuộc.
			thieu = 1
	dau = min([P.giay_utc(m.get("inserted_at")) for m in ds] or [nay])
	cho = T.gop_cho(cu, moi, dau * 1000)
	# Lượt đọc dừng giữa chừng (chưa tới câu giám đốc đáp, lúc bật, đầu chat, hay tin đã nhớ) thì ghi là có thể thiếu. Đã thiếu thì vẫn thiếu tới khi
	# giám đốc nhắn vào chat đó.
	do_dang = tu < dau <= xa and (cu is None or dau > cuoi_cu)
	thieu = thieu or len(cho) > T.SO_CHO or ((do_dang or cint(nho.get("thieu"))) and not any(x["ra"] for x in moi))
	return gan(), cho[-T.SO_CHO:], 1 if thieu else 0


def _lam_moi(c, cu, ten, cho, thieu):
	"""Không có tin mới nhưng tên chat có thể đã đổi, hay dòng của bản cũ chưa có phần cho: cập nhật phần ĐỌC, giữ nguyên trạng thái soạn và gửi.
	Tên là căn cứ quyền đọc nên không được để tên cũ. Người gọi đang giữ khoá dòng."""
	nd = _mo(cu.kin, c.chu)
	if not nd:
		return
	moi = {a: b for a, b in nd.items() if a not in ("cho", "thieu")}
	moi.update({"ten": ten or nd.get("ten")}, **({} if cho is None else {"cho": cho, "thieu": thieu}))
	if moi != nd:
		_luu(cu.name, {"kin": _dong(moi, c.chu)})


def _ghi_cuoc(c, trang, tok, h, ten):
	"""None khi cuộc đang được gửi dở: để lượt sau đọc lại."""
	tin, cho, thieu = _doc_cuoc(c, trang, tok, h, ten)
	nhom = 1 if P.ma_nhom(h) else 0
	if not nhom:
		_hoc_goi(c, P.ten_khach(h, trang), tin)
	cu = _khoa_dong(ten, c.chu)
	if cu and cint(cu.khong_doc):
		return True
	if cu and cu.trang_thai == T.DANG_GUI:
		return None
	if not T.can_xem(tin, cint(c.tu) * 1000):
		if cu and cu.trang_thai != T.XONG:
			_luu(ten, _don())
		return True
	cuoi = T.chua_dap(tin)[-1]
	dau = T.dau(cuoi["ma"])
	lai = bool(cu) and cu.tin_cuoi == dau
	# Dòng đã khép mà tin vẫn chưa được đáp (bản cũ bỏ tin "để biết"): chỉ giữ để tổng hợp, không soạn, không gửi lại.
	if lai and not ((cho or thieu) and cu.trang_thai == T.XONG and cu.muc != T.BO_QUA):
		_lam_moi(c, cu, P.ten_khach(h, trang), cho, thieu)
		return True
	# Ranh giới đọc chốt NGAY khi nhận tin, giờ nào cũng vậy: chat chưa chọn, hay tin gửi trước lúc chọn chat, thì chỉ của giám đốc.
	chon = nhan_vien(c).get(ten)
	duoc = chon is not None and cuoi["ms"] >= cint(chon.get("tu"))
	if duoc:
		tin = [x for x in tin if x["ms"] >= cint(chon.get("tu"))]
	luc = doi_gio()
	cap = {"trang_thai": T.CHO_SOAN if duoc else T.CHO_DUYET, "muc": "" if duoc else T.QUYET, "la_nhom": nhom, "da_bao": 0, "lan_loi": 0, "gui_luc": None, "tin_cuoi": dau,
		"luc": luc(cuoi["ms"]), "cho_tu": luc(T.cho_tu_ms(tin)),
		"kin": _dong(dict({"ma": h["id"], "ten": P.ten_khach(h, trang) or ("Nhóm chat" if nhom else "Người nhắn"), "tin": tin}, **({} if cho is None else {"cho": cho, "thieu": thieu})), c.chu)}
	# Câu đã quá một ngày (vừa đọc lùi, máy chủ vừa nghỉ lâu) thì máy cũng không tự đáp nữa, chỉ báo là còn chờ.
	if lai or (duoc and cuoi["ms"] < (time.time() - 86400) * 1000):
		cap.update({"trang_thai": T.CHUA_DAP, "muc": T.DE_BIET})
	if cu:
		_luu(ten, cap)
	else:
		d = frappe.get_doc(dict(cap, doctype=DT_TIN, chu=c.chu))
		d.name = ten
		d.flags.vgb_zalo_gd = True
		d.insert(ignore_permissions=True, set_name=ten)
	return True


def _ai(mo_hinh, luat, nd, dai):
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import cfg, key

	khoa = key(cfg(), "tro_ly_khoa")
	if not khoa:
		return ""
	try:
		r, _m = mo_hinh_ai.goi(requests, khoa, mo_hinh, lambda m: mo_hinh_ai.than_yeu_cau(m, luat, nd, dai), 40, tro_ly.API, viec="zalo_giam_doc")
		return mo_hinh_ai.doc_chu(r.json()) if r.status_code < 400 else ""
	except Exception:
		# Không ghi vết: vết lỗi có thể mang nội dung tin. Người gọi đếm số lần hỏng.
		return ""


def _soan(c):
	"""Mô hình rẻ xếp mức trước; chỉ cuộc cần giám đốc mới gọi mô hình soạn. Hỏng ba lần thì vẫn hiện, để giám đốc tự viết.
	v1310 (anh Việt 31/12/2026, hỏi tốn token): chỉ chạy trong giờ, và chỉ Chat nhân viên đã chọn mới gửi cho AI."""
	from vagabond import mo_hinh_ai

	n, han, nv = 0, time.monotonic() + TRAN_GIAY, nhan_vien(c)
	# Tin nhận từ bản cũ, hay chat vừa bỏ chọn: chốt là của giám đốc trước khi xét giờ, để chọn lại về sau không mở tin cũ.
	for x in frappe.get_all(DT_TIN, filters={"chu": c.chu, "trang_thai": T.CHO_SOAN, "khong_doc": 0}, fields=["name"], limit_page_length=0):
		if x.name not in nv:
			de_chu(c, x.name)
	frappe.db.commit()
	if not T.trong_gio(now_datetime()):
		return 0
	for x in frappe.get_all(DT_TIN, filters={"chu": c.chu, "trang_thai": T.CHO_SOAN, "khong_doc": 0},
			fields=["name", "tin_cuoi", "luc", "cho_tu", "lan_loi", "la_nhom", "kin"], order_by="lan_loi asc, cho_tu asc", limit_page_length=0):
		if n >= SOAN_MOI_LUOT or time.monotonic() > han:
			break
		if not T.toi_luot(x.luc, x.cho_tu, now_datetime()):
			continue
		if x.name not in nv:
			continue
		n += 1
		d = _mo(x.kin, c.chu)
		tin = d.get("tin") or []
		nd, vai = T.loi_nguoi(d.get("ten"), x.la_nhom, tin), T.xung_ho(tin, d.get("ten"), cint(x.la_nhom), goi_chi(c), x.name in nv)
		chon = T.doc_chon(_ai(mo_hinh_ai.MO_HINH_DOC_ANH, T.LUAT_CHON, nd, 300))
		lk = _lien_ket(tin)
		nd += T.khoi_lien_ket(lk)
		tu = _soan_tu_gui(nd, chon, vai, tin, lk) if chon and chon["muc"] == T.TRA_LOI and T.dang_hoi(tin) and T.tu_gui_duoc(tin) else ""
		soan = tu or (_soan_cho_chu(nd, vai, tin) if chon and chon["muc"] != T.DE_BIET else "")
		# Gọi mô hình mất chừng chục giây: đọc lại dưới khoá, có tin mới hay đã xử lý thì bỏ bản vừa soạn.
		nay = _khoa_dong(x.name, c.chu)
		if not nay or nay.trang_thai != T.CHO_SOAN or nay.tin_cuoi != x.tin_cuoi or cint(nay.khong_doc):
			frappe.db.commit()
			continue
		if chon and chon["muc"] == T.DE_BIET:
			_luu(x.name, {"trang_thai": T.CHUA_DAP, "muc": T.DE_BIET} if d.get("cho") or cint(d.get("thieu")) else _don())
		elif (chon and soan) or cint(nay.lan_loi) + 1 >= LAN_LOI:
			chon = chon or {"muc": T.TRA_LOI, "tom_tat": ""}
			_luu(x.name, {"trang_thai": T.CHO_DUYET, "muc": chon["muc"], "kin": _dong(dict(d, tom_tat=chon["tom_tat"], soan=soan, tu=1 if tu else 0), c.chu)})
		else:
			_luu(x.name, {"lan_loi": cint(nay.lan_loi) + 1})
		frappe.db.commit()
	return n


def de_chu(c, ten):
	"""Chốt cuộc này chỉ của giám đốc: AI không đọc, chọn chat này về sau thì tài khoản soạn cũng không đọc được tin cũ. Người gọi tự commit."""
	nay = _khoa_dong(ten, c.chu)
	if nay and nay.trang_thai in (T.CHO_SOAN, T.CHO_DUYET):
		_luu(ten, {"trang_thai": T.CHO_DUYET, "muc": T.QUYET})


def _soan_cho_chu(nd, vai, tin):
	"""Câu để chủ đọc rồi bấm Gửi. Sai vai, nói thay chuyện tiền hay duyệt, chép lại tin thì soạn lại một lần, vẫn sai thì dùng câu hẹn."""
	from vagabond import mo_hinh_ai

	them = "\n" + T.LOI_XUNG[vai] if vai else ""
	for _i in range(2):
		s = T.doc_soan(_ai(mo_hinh_ai.MO_HINH_MAC_DINH, T.LUAT_SOAN_ZALO, nd + them, 600))
		loi = T.loi_cau(s, vai, tin) if s else ""
		if not loi:
			return s
		them = "%s\nCâu soạn trước bị loại vì %s. Soạn lại câu khác." % ("\n" + T.LOI_XUNG[vai] if vai else "", loi)
	return T.CAU_HEN[vai or T.XUNG_ANH]


def _lien_ket(tin):
	"""{mã phiếu: link mở thẳng phiếu đó} cho các mã có trong cuộc chat, phiếu có thật và màn mở thẳng được. Không ra link thì câu đáp không kèm link."""
	from vagabond import lien_ket_app

	ra = {}
	for ma in T.ma_phieu("\n".join(x["chu"] for x in reversed(tin or [])))[:T.TRAN_PHIEU]:
		loai, man = T.MAN_PHIEU.get(ma.split("-")[0], ("", ""))
		if loai and frappe.db.exists(loai, ma):
			d = lien_ket_app.link("%s?mo=%s" % (man, ma))
			if d.startswith("http"):  # chưa có địa chỉ app thì link() trả đường cụt, bấm trong Zalo không mở được
				ra[ma] = d
	return ra


def _soan_tu_gui(nd, chon, vai, tin, lk):
	"""Câu máy gửi thẳng cho nhân viên, một hai câu, link khi cần. Dài hay đặt link sai chỗ thì soạn lại một lần. "" khi không chắc: cuộc đó nằm lại chờ người."""
	from vagabond import mo_hinh_ai

	tl, them = _tu_lieu(chon["hoi_app"]) if chon.get("hoi_app") else "", ""
	nd += ("\n<tu_lieu>\n%s\n</tu_lieu>" % tl if tl else "") + ("\n" + T.LOI_XUNG[vai] if vai else "")
	for _i in range(2):
		s, loi = T.doc_tu_gui(_ai(mo_hinh_ai.MO_HINH_MAC_DINH, T.LUAT_TU_GUI, nd + them, 900), vai, tin, lk, tl)
		if not loi:
			return s
		them = "\nCâu soạn trước bị loại vì %s. Soạn lại một câu ngắn; không rút gọn được mà vẫn đủ ý thì du là false." % loi
	return ""


def _tu_lieu(cau):
	"""Câu trả lời theo sổ tay của trợ lý trong app. Sổ tay chưa có, hay là việc giám đốc quyết, thì trả rỗng."""
	from vagabond import lien_ket_app, tro_ly, zalo_tro_ly_thuan as ZT

	if T.nhay_cam(cau):
		return ""
	try:
		r = tro_ly.tra_cuu(cau, kenh="Zalo", rieng=1)
		if r["loai"] == "so_tay" and not ZT.nen_chuyen(r["tra_loi"]):
			return ZT.thanh_chu(r["tra_loi"], lien_ket_app.goc_app()).replace("<", " ").replace(">", " ")
	except Exception:
		# Trợ lý tắt, hết hạn mức, mô hình bận: tro_ly đã tự ghi. Cuộc này chờ người trả lời.
		frappe.clear_messages()
	return ""


def _tu_gui(c):
	"""Gửi các câu đã xếp tự gửi. Kiểm lại mọi điều kiện ngay trước khi gửi: chủ có thể vừa bỏ chọn khung chat này."""
	n, han = 0, time.monotonic() + TRAN_GIAY
	for x in frappe.get_all(DT_TIN, filters={"chu": c.chu, "trang_thai": T.CHO_DUYET, "muc": T.TRA_LOI, "khong_doc": 0}, fields=["name", "kin"], order_by="luc asc", limit_page_length=0):
		if time.monotonic() > han or not T.trong_gio(now_datetime()):
			break
		if not cint(_mo(x.kin, c.chu).get("tu")):
			continue
		d = _khoa_dong(x.name, c.chu)
		nd = _mo(d.kin, c.chu) if d else {}
		if not d or d.trang_thai != T.CHO_DUYET or cint(d.khong_doc) or not cint(nd.get("tu")):
			frappe.db.commit()
			continue
		cd, (cau, loi) = _cd(), T.kiem_gui(nd.get("soan"))
		if not cint(cd.bat):
			frappe.db.commit()
			break
		if loi or T.loi_khuon(cau) or d.name not in nhan_vien(cd) or not con_luot(d.name) or T.cau_nhay(cau) or not T.tu_gui_duoc(nd.get("tin")):
			_luu(d.name, {"kin": _dong(dict(nd, tu=0), c.chu)})
			frappe.db.commit()
			continue
		kq, _b = _gui_dong(c, d, cau)
		if kq == T.XONG:
			frappe.cache().set_value(_khoa_dem(d.name), cint(frappe.cache().get_value(_khoa_dem(d.name))) + 1, expires_in_sec=2 * 86400)
			ghi_nhat_ky(c, nd.get("ten"), cau, d.name)
			frappe.db.commit()
			n += 1
	return n


# ---------------------------------------------------------------- màn Hôm nay của giám đốc

def _mot(x, chu):
	d = _mo(x.kin, chu)
	return {"ma": x.name, "dau": x.tin_cuoi, "ten": d.get("ten") or "Người nhắn", "nhom": cint(x.la_nhom), "muc": x.muc, "tt": x.trang_thai, "luc": str(x.luc or "")[:16],
		"tom_tat": d.get("tom_tat") or "", "soan": d.get("soan") or "", "loi": d.get("loi") or "", "tu": cint(d.get("tu")),
		"tin": [{"ra": t["ra"], "ai": t["ai"], "chu": t["chu"]} for t in (d.get("tin") or [])[-6:]]}


def _goi_man(c):
	if not _la_chu(c):
		# Chưa ai khai, hay chủ cũ đã nghỉ: giám đốc thì được mời khai; mọi người khác không biết phần này có tồn tại.
		return {"khai": 1} if not _chu_con_dung(c.get("chu")) and _duoc_khai(chat_rieng.nguoi_xem()) else None
	ds = frappe.get_all(DT_TIN, filters={"chu": c.chu, "trang_thai": ["in", T.DANG_MO], "khong_doc": 0},
		fields=["name", "tin_cuoi", "la_nhom", "muc", "trang_thai", "luc", "kin"], order_by="luc desc", limit_page_length=0)
	from vagabond import zalo_gd_goi as G, zalo_gd_hen as H

	# Dòng bản cũ đã xếp chờ chỉ vì tin của bot: không hiện nữa.
	ds = [x for x in ds if x.trang_thai != T.CHO_DUYET or T.chua_dap(_mo(x.kin, c.chu).get("tin"))]
	ds.sort(key=lambda x: 0 if x.muc == T.QUYET else 1)
	bo = frappe.get_all(DT_TIN, filters={"chu": c.chu, "khong_doc": 1}, fields=["name", "kin"], order_by="modified desc", limit_page_length=0)
	return {"bat": cint(c.bat), "trang": c.trang or "", "co_ma": 1 if _tok(c) else 0, "tt": frappe.cache().get_value(KHOA_TT) or {}, "goi": G.cho_man(c),
		"hen": H.ds(c), "nv": len(nhan_vien(c)), "giay": len(_mo(c.get("giay_nhom"), c.chu)), "da_gui": _mo(c.get("nhat_ky"), c.chu).get("ds") or [], "ds": [_mot(x, c.chu) for x in ds], "bo": [{"ma": x.name, "ten": _mo(x.kin, c.chu).get("ten") or "Người nhắn"} for x in bo]}


@frappe.whitelist()
@_kin
def cho_man():
	"""Khối Tin Zalo của màn Hôm nay. None khi người xem không phải chủ số Zalo."""
	return _goi_man(_cd())


@frappe.whitelist(methods=["POST"])
@_kin
def luu(trang=None, ma=None, bat=None, goi_dia_chi=None, goi_ma=None, goi_bo=None):
	"""Khai mã Pancake, bật tắt. Người khai đầu tiên là chủ; chủ còn làm thì người khác không giành được."""
	u = chat_rieng.nguoi_xem()
	if not _duoc_khai(u):
		frappe.throw("Phần này chỉ dành cho giám đốc.", frappe.PermissionError)
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	d = _cd()
	if d.chu and d.chu != u and _chu_con_dung(d.chu):
		frappe.throw("Phần này chỉ chủ số Zalo mở được.", frappe.PermissionError)
	trang, ma, truoc = str(trang or "").strip(), str(ma or "").strip(), cint(d.bat)
	doi = d.chu != u or bool(trang and trang != d.trang)
	if doi:
		# Số Zalo khác hay chủ khác: mã cũ và mốc cũ không còn đúng.
		if d.trang or d.chu:
			# Người nhận, tin hẹn của số cũ cũng bỏ: gửi từ số khác là sai người gửi.
			for bang in (DT_TIN, "Vagabond Zalo Giam Doc Hen"):
				frappe.db.delete(bang, {"chu": d.chu or u})
			d.danh_ba = d.nhan_vien = d.nhat_ky = d.goi_chi = d.giay_nhom = d.giay_nho = d.goi_dia_chi = d.goi_ma = d.goi_tt = ""
		d.trang, d.ma, d.moc = "" if d.chu != u else d.trang, "", 0
	if trang:
		if not P.RE_TRANG_ZCN.match(trang):
			frappe.throw("Mã trang Zalo trên Pancake gồm pzl_ và dãy số, chép nguyên từ địa chỉ trang Pancake.")
		_khong_trung_chat_khach(trang)
		d.trang = trang
	if ma and ma.strip("*"):
		d.ma = chat_rieng.dong(ma, chat_rieng.CHU_KHOA)
	d.chu = u
	if bat is not None:
		d.bat = 1 if cint(bat) else 0
	if d.bat and not (d.trang and (ma or (not doi and _tok(d)))):
		frappe.throw("Điền Mã trang và Mã truy cập trang của Pancake trước khi bật.")
	if d.bat and (doi or not truoc):
		# Bật lại thì chỉ nhận tin từ lúc này, không dội tin của mấy ngày tắt.
		d.tu, d.moc = int(time.time()), 0
	from vagabond import zalo_gd_goi

	zalo_gd_goi.dat(d, goi_dia_chi, goi_ma, goi_bo)
	d.flags.vgb_zalo_gd = True
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return _goi_man(_cd())


def _khong_trung_chat_khach(trang):
	"""Số này đã khai ở Kết nối kênh thì tin đang vào Madeleine: hai nơi cùng đọc là sai ý giám đốc."""
	c = frappe.get_doc(chat_rieng.DT_CD)
	if trang in [str(c.get(o) or "").strip() for o in P.O_TRANG]:
		frappe.throw("Số Zalo này đang nối vào Madeleine ở Kết nối kênh. Gỡ ở đó trước rồi khai lại ở đây.")


@frappe.whitelist(methods=["POST"])
@_kin
def thu():
	"""Nút Thử kết nối: hỏi Pancake một lượt, không ghi gì."""
	c = _cd()
	_kiem(c)
	try:
		ds = PT._goi("GET", "pages/%s/conversations" % c.trang, _tok(c), {"type": "INBOX", "since": int(time.time()) - 86400,
			"until": int(time.time()), "order_by": "updated_at"}, phien="v2").get("conversations") or []
	except PT.LoiPancakeTin as e:
		frappe.throw(str(e), title="Chưa nối được Pancake")
	return {"so": len(ds), "du": 1 if len(ds) >= P.TRANG_HT else 0}


def _lay(ma, dau):
	c = _cd()
	_kiem(c)
	d = _khoa_dong(ma, c.chu) if isinstance(ma, str) else None
	if not d or d.trang_thai == T.XONG:
		frappe.throw("Cuộc chat này đã xử lý xong.")
	if d.tin_cuoi != dau:
		frappe.throw("Vừa có tin mới trong cuộc chat này. Tải lại màn để đọc trước khi trả lời.")
	return c, d


def _con_dung(c, nd, dau):
	"""Hỏi Pancake ngay trước khi gửi: tin cuối vẫn là tin đang thấy, và chủ chưa trả lời từ điện thoại."""
	trang = c.trang
	ds, _d = PT._tin_cua(trang, _tok(c), nd["ma"], int(time.time()) - 3600)
	ms = [m for m in ds if not m.get("is_removed") and not P.khong_phai_tin(m)]
	# Bot nhắn chen sau câu người hỏi thì câu đó vẫn đang chờ, vẫn trả lời được.
	ten = lambda m: (m.get("from") or {}).get("name") or (m.get("from") or {}).get("displayName") if isinstance(m.get("from"), dict) else ""  # noqa: E731
	rieng = "" if P.la_nhom(nd["ma"]) else nd.get("ten")
	ms = [m for m in ms if P.la_tin_trang(m, trang) or not T.la_may({"ai": ten(m) or rieng, "chu": P.chu_tin(m)})]
	cuoi = max(ms, key=lambda m: P.giay_utc(m.get("inserted_at")), default=None)
	if not cuoi or P.la_tin_trang(cuoi, trang):
		return False
	return dau in {T.dau(cuoi.get("id"))} | {T.dau("%s#%d" % (cuoi.get("id"), i)) for i in range(len(cuoi.get("attachments") or []) + 1)}


def _dang(c, ma_ht, cau):
	"""Chỗ DUY NHẤT gửi tin đi. Người gọi đã ghi Đang gửi và lưu trước."""
	PT._goi("POST", PT._duong_tin(c.trang, ma_ht), _tok(c), than={"action": "reply_inbox", "message": cau})


@frappe.whitelist(methods=["POST"])
@_kin
def gui(ma=None, dau=None, chu=None):
	"""Chủ bấm Gửi: gửi đúng câu đang thấy. Ghi Đang gửi trước khi gọi Pancake nên bấm hai lần chỉ đi một tin."""
	cau, loi = T.kiem_gui(chu)
	if loi:
		frappe.throw(loi)
	c, d = _lay(ma, dau)
	if d.trang_thai != T.CHO_DUYET:
		frappe.throw("Câu trả lời này đang gửi hoặc chưa rõ đã tới chưa. Mở Zalo kiểm lại trước khi gửi nữa.")
	kq, bao = _gui_dong(c, d, cau)
	return {"ok": 1 if kq == T.XONG else 0, "bao": bao, "man": _goi_man(c)}


def _gui_dong(c, d, cau):
	"""Gửi một câu vào cuộc của dòng d (người gọi đang giữ khoá dòng, đã kiểm được phép gửi). Trả (trạng thái, câu báo)."""
	nd = dict(_mo(d.kin, c.chu), tu=0)
	_luu(d.name, {"trang_thai": T.DANG_GUI, "gui_luc": now_datetime(), "kin": _dong(dict(nd, soan=cau, loi=""), c.chu)})
	frappe.db.commit()
	kq, bao = T.XONG, ""
	try:
		try:
			con = _con_dung(c, nd, d.tin_cuoi)
		except PT.LoiMang:
			# Mới hỏi, chưa gửi gì: chắc chắn chưa đi, được bấm gửi lại.
			raise PT.LoiPancakeTin("Pancake chưa trả lời nên tin chưa gửi. Thử lại sau ít phút.")
		if not con:
			raise PT.LoiPancakeTin("Cuộc chat này vừa có tin mới hoặc đã được trả lời trên Zalo. Chờ một phút rồi tải lại màn.")
		_dang(c, nd["ma"], cau)
	except (PT.LoiMang, PT.LoiMayChu):
		kq, bao = T.CHUA_RO, "Mất phản hồi từ Pancake nên chưa rõ tin đã tới chưa. Mở Zalo kiểm lại, đừng gửi lần nữa ngay."
	except PT.LoiPancakeTin as e:
		kq, bao = T.CHO_DUYET, _loi(e)
	nay = _khoa_dong(d.name, c.chu)
	if nay and nay.trang_thai == T.DANG_GUI:
		_luu(d.name, _don() if kq == T.XONG else {"trang_thai": kq, "gui_luc": None, "kin": _dong(dict(nd, soan=cau, loi=bao), c.chu)})
	frappe.db.commit()
	return kq, bao


@frappe.whitelist(methods=["POST"])
@_kin
def bo_qua(ma=None, dau=None, khong_doc=0):
	"""Không trả lời cuộc này. khong_doc: từ nay hệ thống không đọc cuộc này nữa, xoá nội dung, chỉ giữ tên để mở lại."""
	c, d = _lay(ma, dau)
	cap = dict(_don(), muc=T.BO_QUA)
	if cint(khong_doc):
		cap.update({"khong_doc": 1, "kin": _dong({"ten": _mo(d.kin, c.chu).get("ten")}, c.chu)})
	_luu(d.name, cap)
	frappe.db.commit()
	return _goi_man(c)


@frappe.whitelist(methods=["POST"])
@_kin
def doc_lai(ma=None):
	"""Mở lại một cuộc đã tắt đọc."""
	c = _cd()
	_kiem(c)
	d = _khoa_dong(ma, c.chu) if isinstance(ma, str) else None
	if d and cint(d.khong_doc):
		_luu(d.name, dict(_don(), khong_doc=0))
	frappe.db.commit()
	return _goi_man(c)
