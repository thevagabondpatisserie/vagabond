# -*- coding: utf-8 -*-
"""v964 Chat tư vấn khách nhận và trả lời tin Facebook, Instagram, TikTok qua Pancake (phần chạm hệ).

Đọc pancake_tin_thuan.py trước. Kênh nào chọn nguồn Pancake thì: mỗi phút máy hỏi
Pancake hội thoại vừa đổi (thêm một lượt khi Sales đang mở màn chat), ghi tin qua đúng
cửa hop_thu_khach.ghi_tin, và Sales trả lời qua Pancake. Sự kiện Meta của kênh đó bị bỏ
qua để không ghi hai lần. Chọn lại Meta là quay về đường cũ, hội thoại giữ nguyên.

v979: mỗi lần đọc tin thì ghi luôn tên, ảnh, giới tính, ngày sinh Pancake có. Hội thoại có từ
trước (khách còn mang tên "Khách Facebook") được hỏi bù dần, mỗi lượt vài hội thoại.
"""

import time

from urllib.parse import quote

import frappe
from frappe.utils import add_to_date, cint, now_datetime

from vagabond import chat_rieng, pancake_tin_thuan as P

GOC = "https://pages.fm/api/public_api"
KHOA = "vgb_pancake_tin"
KHOA_TT = "vgb_pancake_tin_tt:"
KHOA_XONG = "vgb_pancake_tin_ht:"
KHOA_BU = "vgb_pancake_tin_bu:"
CHO_MAN = 8
# Zalo cá nhân: người mới nhắn lần đầu thì đọc lùi thêm câu tiệm đã nhắn họ trước đó.
LUI_KHACH_MOI = 7 * 86400
# Một lượt quét tối đa chừng này giây; mốc đứng yên, lượt sau làm tiếp các hội thoại chưa xong.
TRAN_GIAY = 45
# Lật danh sách, lật tin tới hết. Chỉ dừng vì hết giờ, và khi đó báo lỗi chứ không coi là đã đọc đủ.
TRAN_GIAY_LAT = 90
# Mỗi lượt quét hỏi bù hồ sơ tối đa chừng này hội thoại cũ, trong chừng này giây, để tin mới không phải chờ.
BU_HO_SO = 10
# v1080: khách nhắn thẳng qua Meta, chờ chừng này giây cho Pancake kịp có hội thoại rồi mới hỏi tên.
CHO_TEN = 60
# Pancake chưa có tên thì hỏi lại sau chừng này giây, mỗi hội thoại một hạn riêng, giãn dần.
HOI_LAI = (60, 120, 300, 900, 3600, 21600)
TRAN_GIAY_BU = 10


class LoiPancakeTin(Exception):
	pass


class LoiTuChoi(LoiPancakeTin):
	"""Pancake từ chối riêng yêu cầu này: hỏi lại cũng vậy."""


class LoiMang(LoiPancakeTin):
	"""Mất phản hồi: không biết Pancake đã nhận yêu cầu chưa."""


class LoiMayChu(LoiPancakeTin):
	"""Lệnh gửi (POST) đã tới máy chủ Pancake mà máy chủ trả lỗi hoặc trả lạ: có thể tin đã đi."""


def _goi(phuong_thuc, duong, tok, params=None, than=None, phien="v1", tep=None):
	import requests

	try:
		r = requests.request(phuong_thuc, "%s/%s/%s" % (GOC, phien, duong), timeout=60 if tep else 20, json=than,
			params=dict(params or {}, page_access_token=tok), **({"files": tep} if tep else {}))
	except requests.exceptions.ConnectTimeout:
		raise LoiPancakeTin("Chưa gọi được Pancake (mất kết nối). Bấm gửi lại sau ít phút.")
	except Exception as e:
		# Không ném nguyên lỗi: câu của thư viện mang cả đường dẫn kèm mã truy cập.
		raise LoiMang("Mất phản hồi từ Pancake (%s)." % type(e).__name__)
	try:
		j = r.json() if r.content else {}
	except ValueError:
		if r.status_code < 400:
			raise LoiMang("Pancake trả lời không đọc được.")
		j = {}
	loi = P.loi_pancake(r.status_code, j)
	if loi:
		if phuong_thuc == "POST" and (r.status_code >= 500 or r.status_code == 408 or 200 < r.status_code < 400):
			raise LoiMayChu(loi)
		raise (LoiTuChoi if P.tu_choi_rieng(r.status_code, j) else LoiPancakeTin)(loi)
	return j


def _khai(c, kenh):
	from vagabond.hop_thu_khach import _khoa_cd

	return str(c.get(P.O[kenh]["trang"]) or "").strip(), _khoa_cd(c, P.O[kenh]["ma"])


def _ghi_o(o, v):
	frappe.db.set_single_value("Vagabond Cai Dat Hop Thu", o, v, update_modified=False)


def _bao(kenh, ok, chu=""):
	try:
		frappe.cache().set_value(KHOA_TT + kenh, {"luc": str(now_datetime())[:19], "ok": 1 if ok else 0, "chu": chu},
			expires_in_sec=7 * 86400)
	except Exception:
		pass


def tinh_trang(kenh):
	"""Lần hỏi Pancake gần nhất của kênh, cho mục Kết nối kênh."""
	try:
		return frappe.cache().get_value(KHOA_TT + kenh) or {}
	except Exception:
		return {}


def _con_gio(han, viec):
	if time.monotonic() > han:
		raise LoiPancakeTin("Pancake trả %s quá chậm nên chưa đọc hết. Hệ thống đọc lại ở lượt sau." % viec)


def _hoi_thoai_moi(trang, tok, tu):
	"""Mọi hội thoại tin nhắn đổi từ mốc tu, cũ trước. Chưa lật hết mà hết giờ thì ném lỗi."""
	ra, cuoi, han = {}, None, time.monotonic() + TRAN_GIAY_LAT
	while True:
		_con_gio(han, "danh sách hội thoại")
		ts = {"type": "INBOX", "since": int(tu), "until": int(time.time()) + 60, "order_by": "updated_at"}
		if cuoi:
			ts["last_conversation_id"] = cuoi
		ds = _goi("GET", "pages/%s/conversations" % trang, tok, ts, phien="v2").get("conversations") or []
		moi = [h for h in ds if h.get("id") and h["id"] not in ra]
		for h in moi:
			ra[h["id"]] = h
		if len(ds) < P.TRANG_HT or not moi:
			break
		cuoi = ds[-1]["id"]
	return sorted((h for h in ra.values() if str(h.get("type") or "INBOX") == "INBOX"), key=lambda h: P.giay_utc(h.get("updated_at")))


def _duong_tin(trang, ma):
	return "pages/%s/conversations/%s/messages" % (quote(str(trang), safe=""), quote(str(ma), safe="="))


def _tin_cua(trang, tok, ma, tu):
	"""Tin của một hội thoại từ mốc tu: lật trang tới khi gặp tin cũ hơn mốc. Trả (tin, lời trả đầu tiên);
	lời trả mang cả hồ sơ khách."""
	ra, co, dau, han = [], set(), None, time.monotonic() + TRAN_GIAY_LAT
	while True:
		_con_gio(han, "tin của một hội thoại")
		ts = {"current_count": len(ra)} if ra else {}
		j = _goi("GET", _duong_tin(trang, ma), tok, ts)
		dau = j if dau is None else dau
		ds = j.get("messages") or []
		moi = [m for m in ds if m.get("id") not in co]
		co |= {m.get("id") for m in ds}
		ra += ds
		if len(ds) < P.TRANG_TIN or not moi or min(P.giay_utc(m.get("inserted_at")) for m in ds) < tu:
			break
	return ra, dau


def _ghi_hoi_thoai(H, kenh, trang, tok, h, doc_tu, tu):
	"""Đọc và ghi tin của một hội thoại. Trả số tin mới."""
	lan_dau = False
	if kenh in ("zalo_cn", P.RIENG):
		cu = frappe.db.get_value(H.DT_HT, {"khoa": chat_rieng.khoa_ht(kenh, P.ma_kenh(trang), P.ma_khach(h, trang))}, ["name", "khong_nhan", "khach_nhan_cuoi"], as_dict=True)
		if (cu and cint(cu.khong_nhan)) or _la_nhan_vien(P.so_zalo(h)):
			return 0
		lan_dau = not cu
		if lan_dau:
			doc_tu = max(tu, min(doc_tu, int(time.time()) - LUI_KHACH_MOI))
		elif cu.khach_nhan_cuoi:
			# Bấm nhầm Không phải khách rồi nhận lại: mốc quét chung đã trôi qua lúc bị bỏ, nên đọc lùi tới tin cuối đã ghi.
			# Trừ theo giờ hệ thống, không đổi thẳng ra giây (máy chủ và hệ thống có thể khác múi giờ).
			doc_tu = max(tu, min(doc_tu, int(time.time() - (now_datetime() - cu.khach_nhan_cuoi).total_seconds())))
	tin_pc, dau = _tin_cua(trang, tok, h["id"], doc_tu)
	ds = P.doc_tin(kenh, trang, h, tin_pc, tu)
	if lan_dau and not any(x["chieu"] == "Vào" for x in ds):
		# Zalo tiệm nhắn đi mà chưa ai nhắn lại (gửi cho mình, Cloud của tôi): chưa phải khách hỏi.
		return 0
	n = sum(1 for tin in ds if H.ghi_tin(tin, "Pancake"))
	if ds:
		ten = frappe.db.get_value(H.DT_HT, {"khoa": chat_rieng.khoa_ht(kenh, ds[0]["ma_kenh"], ds[0]["ma_khach"])})
		if ten:
			frappe.db.set_value(H.DT_HT, ten, "pc_hoi_thoai", str(h["id"])[:140], update_modified=False)
			_ghi_ho_so(H, ten, P.ho_so(h, dau, trang))
	return n


def _la_nhan_vien(so):
	"""Zalo tiệm còn dùng nhắn việc nội bộ: người nhắn trùng số nhân viên đang làm thì không đưa vào chat khách."""
	from vagabond.lib import sdt_so

	s9 = sdt_so(so)
	return bool(s9) and s9 in {sdt_so(x) for x in frappe.get_all("Employee", filters={"status": "Active", "cell_number": ["is", "set"]}, pluck="cell_number")}


O_HO_SO = {"ten": "ten_kenh_khach", "anh": "anh_dai_dien", "gioi_tinh": "gioi_tinh_kenh", "ngay_sinh": "ngay_sinh_kenh"}


def _ghi_ho_so(H, ten, hs):
	"""Ghi phần hồ sơ Pancake có vào hội thoại; phần Pancake không trả thì giữ cái đang có. Hội thoại đã
	nối hồ sơ khách thì tên hiển thị theo hồ sơ, không đổi. Không ghi sang Khách hàng: giới tính, ngày
	sinh trên mạng xã hội khách tự khai, Sales hỏi lại rồi mới nhập (ngày sinh kéo theo quà sinh nhật)."""
	h = frappe.db.get_value(H.DT_HT, ten, ["khach", "sdt", "ten_hien", "ho_so_luc"] + list(O_HO_SO.values()), as_dict=True, for_update=True)
	if not h:
		return
	cap = {o: hs[k] for k, o in O_HO_SO.items() if hs.get(k) and hs[k] != h.get(o)}
	if hs.get("ten") and not h.khach and h.ten_hien != hs["ten"]:
		cap["ten_hien"] = hs["ten"]
	if hs.get("sdt") and not h.khach and not h.get("sdt"):
		cap["sdt"] = hs["sdt"]
	if not cap and h.ho_so_luc:
		return
	frappe.db.set_value(H.DT_HT, ten, dict(cap, ho_so_luc=now_datetime()), update_modified=False)
	if cap:
		H.bao_man(ten, sau_commit=True)


def _bu_ho_so(c, kenh, han, qua_meta=False):
	"""Hỏi hồ sơ cho hội thoại có từ trước, mới nhất trước. Hội thoại Pancake từ chối hẳn thì đánh dấu đã
	hỏi. Lỗi khác (mất mạng, máy chủ lỗi, sai khoá) thì để dành hội thoại đó vài giờ rồi hỏi lại, ba lần
	liền thì dừng lượt: một hội thoại hỏng không chặn các hội thoại sau.

	qua_meta (v1080): tin vào thẳng từ Meta, chỉ mượn Pancake để lấy tên. Pancake có thể nhận khách mới chậm
	hơn mình, nên chờ hội thoại đủ CHO_TEN giây rồi mới hỏi, và chưa có tên thì hỏi lại sau ít phút (HOI_LAI), không đánh dấu."""
	from vagabond import hop_thu_khach as H

	trang, tok = _khai(c, kenh)
	if not (trang and tok):
		return 0
	n, lien, khoa = 0, 0, KHOA_BU + kenh
	cho = {}
	if qua_meta:
		khoa += ":ten"
		cho = {k: v for k, v in dict(frappe.cache().get_value(khoa) or {}).items() if v[0] > time.time() - 86400}
		hong = [k for k, v in cho.items() if v[0] > time.time()]
	else:
		hong = list(frappe.cache().get_value(khoa) or [])

	def de_danh(ten):
		if qua_meta:
			lan = cho[ten][1] if ten in cho else 0
			cho[ten] = [time.time() + HOI_LAI[min(lan, len(HOI_LAI) - 1)], lan + 1]
			frappe.cache().set_value(khoa, cho, expires_in_sec=2 * 86400)
		else:
			hong.append(ten)
			frappe.cache().set_value(khoa, hong, expires_in_sec=6 * 3600)

	loc = {"kenh": kenh, "ma_kenh": P.ma_kenh(trang), "ho_so_luc": ["is", "not set"]}
	if hong:
		loc["name"] = ["not in", hong]
	if qua_meta:
		loc["creation"] = ["<", add_to_date(now_datetime(), seconds=-CHO_TEN)]
	for h in frappe.get_all(H.DT_HT, filters=loc,
			fields=["name", "ma_khach_kenh", "pc_hoi_thoai"], order_by="tin_cuoi_luc desc", limit_page_length=BU_HO_SO):
		if time.monotonic() > han:
			break
		ma, hs = h.pc_hoi_thoai or _ma_ghep(kenh, trang, h.ma_khach_kenh), {}
		if ma:
			try:
				hs = P.ho_so(None, _goi("GET", _duong_tin(trang, ma), tok), trang, h.ma_khach_kenh)
			except LoiTuChoi:
				pass
			except LoiPancakeTin:
				lien += 1
				de_danh(h.name)
				if lien >= 3:
					raise
				continue
		lien = 0
		if qua_meta and not hs.get("ten"):
			de_danh(h.name)
			continue
		_ghi_ho_so(H, h.name, hs)
		frappe.db.commit()
		n += 1
	return n


def _ma_ghep(kenh, trang, khach):
	"""Mã hội thoại Pancake suy từ mã trang và mã khách. TikTok, Zalo cá nhân không suy."""
	return "%s_%s" % (trang, khach) if kenh in ("facebook", "instagram") and khach else ""


def _quet_kenh(c, kenh, han):
	from vagabond import hop_thu_khach as H
	from vagabond import loi_gian

	trang, tok = _khai(c, kenh)
	if not (trang and tok):
		return 0
	o = P.O[kenh]
	bat_dau = int(time.time())
	tu = cint(c.get(o["tu"]))
	if not tu:
		tu = bat_dau
		_ghi_o(o["tu"], tu)
		frappe.db.commit()
	moc = max(tu, cint(c.get(o["moc"])))
	# Mốc chỉ dời khi đã đọc hết mọi hội thoại của lượt: dời giữa chừng thì tin cũ hơn mốc của hội thoại
	# chưa tới lượt bị bỏ sót. Hội thoại đã xong nhớ ở bộ đệm nên lượt sau không đọc lại.
	# giu: có hội thoại chưa đọc được thì mốc đứng lại, các hội thoại khác vẫn chạy.
	n, xong_het, giu, lien = 0, True, False, 0
	doc_tu = moc - P.LUI_GIAY
	ds_ht = _hoi_thoai_moi(trang, tok, doc_tu)
	# Lật danh sách lâu vẫn còn giờ xử lý: không thì lượt nào cũng chỉ lật mà không ghi.
	han = max(han, time.monotonic() + 20)
	for h in ds_ht:
		if time.monotonic() > han:
			xong_het = False
			break
		doi = str(h.get("updated_at") or "")
		khoa_ht = "%s%s:%s" % (KHOA_XONG, trang, h["id"])
		if P.bo_hoi_thoai(kenh, h, trang):
			continue
		if doi and frappe.cache().get_value(khoa_ht) == doi:
			continue
		try:
			n += _ghi_hoi_thoai(H, kenh, trang, tok, h, max(tu, doc_tu), tu)
			lien = 0
		except Exception as e:
			frappe.db.rollback()
			giu, lien = True, lien + 1
			if lien >= 3:
				raise
			if not isinstance(e, LoiPancakeTin):
				loi_gian.ghi("pancake_tin: lỗi xử lý tin %s" % kenh, _vet_loi(kenh, e), gio=1, fr=frappe)
			continue
		frappe.db.commit()
		frappe.cache().set_value(khoa_ht, doi, expires_in_sec=86400)
	if xong_het and not giu and bat_dau > moc:
		_ghi_o(o["moc"], bat_dau)
		frappe.db.commit()
	return n


def _vet_loi(kenh, e):
	"""Vết lỗi cho Error Log. Zalo riêng chỉ ghi loại lỗi: vết đầy đủ có thể mang chữ trong tin."""
	return "Loại lỗi: %s" % type(e).__name__ if kenh == P.RIENG else frappe.get_traceback()


def _kenh_dang_nhan(c):
	from vagabond import hop_thu_khach as H

	return [k for k in P.KENH if P.qua_pancake(c, k) and H.nhan_bat(c, k)]


def _kenh_muon_ten(c):
	"""v1080: Facebook nhận thẳng từ Meta thì Meta không cho đọc tên khách nhắn lần đầu (quyền Business Asset
	User Profile Access chưa có), màn chat chỉ hiện "Khách Facebook". Trang còn nối Pancake thì lấy tên, ảnh ở đó."""
	from vagabond import hop_thu_khach as H

	return ["facebook"] if H.nhan_bat(c, "facebook") and not P.qua_pancake(c, "facebook") and all(_khai(c, "facebook")) else []


def quet():
	"""Cron mỗi phút, và khi Sales mở màn chat. Hai lượt chồng nhau thì lượt sau bỏ."""
	if frappe.flags.get("vagabond_kiem_that"):
		return 0
	from vagabond import hop_thu_khach as H
	from vagabond import loi_gian

	c = H.cd()
	ds, muon = _kenh_dang_nhan(c), _kenh_muon_ten(c)
	if not ds and not muon:
		return 0
	khoa = "%s:%s" % (KHOA, frappe.local.site)
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa[:64],)) or [[0]])[0][0]):
		return 0
	n = 0
	try:
		# Đọc lại dưới khoá: lượt trước vừa dời mốc.
		c = H.cd()
		han = time.monotonic() + TRAN_GIAY
		for k in ds:
			try:
				n += _quet_kenh(c, k, han)
				_bao(k, True)
			except LoiPancakeTin as e:
				frappe.db.rollback()
				_bao(k, False, str(e))
				loi_gian.ghi("pancake_tin: chưa lấy được tin %s" % k, str(e), gio=1, fr=frappe)
			except Exception as e:
				frappe.db.rollback()
				_bao(k, False, "Hệ thống chưa xử lý được tin Pancake. Báo quản trị hệ thống.")
				loi_gian.ghi("pancake_tin: lỗi xử lý tin %s" % k, _vet_loi(k, e), gio=1, fr=frappe)
		han_bu = time.monotonic() + TRAN_GIAY_BU
		for k in ds + muon:
			try:
				_bu_ho_so(c, k, han_bu, qua_meta=k in muon)
			except Exception as e:
				# Hồ sơ là phần thêm: hỏng thì tin vẫn vào bình thường.
				frappe.db.rollback()
				loi_gian.ghi("pancake_tin: chưa lấy được tên khách %s" % k,
					str(e) if isinstance(e, LoiPancakeTin) else _vet_loi(k, e), gio=6, fr=frappe)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa[:64],))
	return n


def nhac_quet():
	"""Màn chat đang mở thì hỏi Pancake sớm hơn nhịp một phút, giãn CHO_MAN giây."""
	try:
		ca = frappe.cache()
		if ca.get_value(KHOA + ":nhac"):
			return
		from vagabond import hop_thu_khach as H

		if not _kenh_dang_nhan(H.cd()):
			ca.set_value(KHOA + ":nhac", 1, expires_in_sec=CHO_MAN)
			return
		ca.set_value(KHOA + ":nhac", 1, expires_in_sec=CHO_MAN)
		frappe.enqueue("vagabond.pancake_tin.quet", queue="short", job_id="pancake_tin_quet", deduplicate=True)
	except Exception:
		pass


def gui(h, chu, tep=None):
	"""Trả lời một hội thoại qua Pancake. Trả mã tin; lỗi ném đúng lớp của cửa gửi.
	tep (v1093): (tên, nội dung, kiểu). Pancake nhận tệp hai bước, và một tin chỉ mang chữ HOẶC tệp."""
	from vagabond import hop_thu_khach as H

	trang, tok = _khai(H.cd(), h.kenh)
	if not (trang and tok):
		raise H.LoiGui("Chưa khai Mã trang hoặc Mã truy cập trang của Pancake ở mục Kết nối kênh.")
	ma = h.get("pc_hoi_thoai") or _ma_ghep(h.kenh, trang, h.ma_khach_kenh)
	if not ma:
		raise H.LoiGui("Hội thoại này chưa có tin nào qua Pancake nên chưa trả lời được từ đây. Trả lời trên Pancake.")
	than = {"action": "reply_inbox", "message": chu}
	if tep:
		try:
			ma_tep = _goi("POST", "pages/%s/upload_contents" % quote(trang, safe=""), tok, tep={"file": tep}).get("id")
		except LoiPancakeTin as e:
			# Mới đưa tệp lên Pancake, tin chưa đi: chắc chắn khách chưa nhận, được bấm gửi lại.
			raise H.LoiGui(str(e))
		if not ma_tep:
			raise H.LoiGui("Pancake chưa nhận tệp này. Thử lại hoặc gửi trên Pancake.")
		than = {"action": "reply_inbox", "content_ids": [ma_tep]}
	try:
		j = _goi("POST", _duong_tin(trang, ma), tok, than=than)
	except LoiMang:
		raise H.LoiChuaRo(H.CHU_CHUA_RO)
	except LoiPancakeTin as e:
		raise H.LoiGui(str(e))
	return str(j.get("id") or "")


@frappe.whitelist(methods=["POST"])
def thu_ket_noi(kenh=None):
	"""Nút Thử kết nối Pancake: hỏi hội thoại một ngày qua, không ghi gì. Quản trị hệ thống; Zalo riêng thì thêm chủ số Zalo."""
	from vagabond import hop_thu_khach as H

	H._kiem()
	if not (H._co(H.VAI_KET_NOI) or (kenh == P.RIENG and chat_rieng.la_chu(H.cd()))):
		frappe.throw("Chỉ quản trị hệ thống thử kết nối kênh được.", frappe.PermissionError)
	if kenh not in P.KENH:
		frappe.throw("Kênh này không nhận tin qua Pancake.")
	trang, tok = _khai(H.cd(), kenh)
	if not (trang and tok):
		frappe.throw("Điền Mã trang, Mã truy cập trang rồi bấm Lưu kết nối trước.")
	try:
		ds = _goi("GET", "pages/%s/conversations" % trang, tok, {"type": "INBOX", "since": int(time.time()) - 86400,
			"until": int(time.time()), "order_by": "updated_at"}, phien="v2").get("conversations") or []
	except LoiPancakeTin as e:
		frappe.throw(str(e), title="Chưa nối được Pancake")
	if kenh == P.RIENG and not chat_rieng.la_chu(H.cd()):
		return {"ok": 1, "rieng": 1}  # số cuộc chat riêng cũng chỉ chủ biết (Codex #1132)
	return {"ok": 1, "so": len(ds), "du": 1 if len(ds) >= P.TRANG_HT else 0}
