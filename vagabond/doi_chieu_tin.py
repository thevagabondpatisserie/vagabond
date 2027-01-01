# -*- coding: utf-8 -*-
"""v1372 (anh Việt 01/01/2027: tin trả lời story, tin ở mục Yêu cầu, mọi trường hợp có thể mất tin khách "phải xử lý thật triệt để").

Facebook, Instagram, Zalo OA đẩy tin sang bằng webhook. Gói nào rớt (site đang cập nhật, lỗi lúc ghi, kênh tự ngưng đẩy) thì không ai
biết: kênh không có nhật ký để hỏi lại gói cũ. Nên máy tự đọc lại các cuộc chat gần đây ngay trên kênh, tin nào chưa có trong Madeleine thì
ghi bù qua đúng cửa hop_thu_khach.ghi_tin. TikTok, Zalo cá nhân đi qua Pancake, pancake_tin.quet đã đọc lại mỗi phút.

Chỉ ĐỌC kênh, không gửi gì cho khách, không đánh dấu đã xem. Một tin coi là đã có khi trùng mã; mã của hai đường khác nhau thì xét cùng
cuộc chat, cùng chiều, cùng chữ, lệch không quá TRUNG_GIAY giây.
Không đọc được: cuộc chat ở mục Yêu cầu đã im quá 30 ngày, tin Facebook xếp vào Spam, quá 20 tin gần nhất của một cuộc chat (giới hạn của Meta).
"""

import datetime
import json

CHO_GIAY = 60  # Tin mới hơn mốc này để webhook ghi trước.
TRUNG_GIAY = 120
NHIEU = 5  # Một lượt 2 giờ mà bù từng này tin khách ở một kênh thì nhiều khả năng kênh đã ngưng đẩy tin.
MOI_TRANG, TIN_MOI_CHAT = 20, 20
TRANG_TOI_DA = 60
GIO_GAN, GIO_NGAY, GIO_TUAN = 2, 26, 24 * 7
TRUONG = "id,created_time,from,to,message,attachments"
TRUONG_THEM = {"facebook": ",shares,sticker", "instagram": ",shares,story"}
NEN_TANG = {"facebook": "messenger", "instagram": "instagram"}
# Mục ngoài hộp thư chính của Trang: Tin nhắn chờ (pending) và Khác (other). Instagram trả chung một danh sách.
MUC_THEM = {"facebook": ("pending", "other")}
CHU_KHONG_DOC = "[Khách gửi tin Madeleine không đọc được nội dung. Mở ứng dụng của kênh để xem.]"


# ------------------------------------------------------------------ THUẦN

def ms(chu):
	"""THUẦN: "2027-01-01T05:00:00+0000" -> mili giây. Không đọc được thì 0."""
	try:
		return int(datetime.datetime.strptime(str(chu or ""), "%Y-%m-%dT%H:%M:%S%z").timestamp() * 1000)
	except ValueError:
		return 0


def _ds(x):
	"""Meta gói danh sách trong {"data": [...]}."""
	d = x.get("data") if isinstance(x, dict) else x
	return [i for i in d if isinstance(i, dict)] if isinstance(d, list) else []


def ma_cua_minh(cac_chat, ma_kenh):
	"""THUẦN: các mã của chính Trang trong danh sách người tham gia. Instagram có khi dùng mã khác với mã trong webhook:
	người có mặt ở mọi cuộc chat (từ hai cuộc trở lên) là Trang."""
	tap = [{str(n.get("id") or "") for n in _ds(c.get("participants"))} - {""} for c in cac_chat]
	tap = [x for x in tap if x]
	return {str(ma_kenh)} | (set.intersection(*tap) if len(tap) > 1 else set())


def khach_cua(chat, minh):
	"""THUẦN: mã khách của cuộc chat, rỗng khi không chắc đúng một người."""
	ds = {str(n.get("id") or "") for n in _ds(chat.get("participants"))} - {""} - set(minh)
	return ds.pop() if len(ds) == 1 else ""


def _tep(a):
	"""Tệp theo cách viết của Conversations API -> cách viết của webhook."""
	kieu = str(a.get("mime_type") or "").split("/")[0]
	for o, loai in (("image_data", "image"), ("video_data", "video")):
		if isinstance(a.get(o), dict):
			return {"type": loai, "payload": {"url": a[o].get("url") or a[o].get("preview_url") or ""}}
	if a.get("file_url") or kieu:
		return {"type": kieu if kieu in ("image", "video", "audio") else "file", "payload": {"url": a.get("file_url") or ""}}
	return {"type": "template" if a.get("generic_template") else "fallback", "payload": {}}


def luc_chat(chat):
	"""THUẦN: lúc cuộc chat có tin gần nhất (mili giây). Kênh không cho updated_time thì lấy theo tin."""
	return ms(chat.get("updated_time")) or max([ms(m.get("created_time")) for m in _ds(chat.get("messages"))] or [0])


def con_thieu(co, khoa_chinh, khoa_khac, loai):
	"""THUẦN: tin này chưa có trong sổ. Gói vừa chữ vừa ảnh mà chỉ mất phần chữ thì vẫn phải bù phần chữ; phần ảnh, tệp thì kênh gọi tên mỗi
	nơi một kiểu nên đã có một phần của tin là thôi, không bày hai lần."""
	return khoa_chinh not in co and (loai == "Chữ" or not co & set(khoa_khac))


def goi_webhook(nen, ma_kenh, ma_khach, m):
	"""THUẦN: một tin đọc từ Conversations API -> đúng gói webhook, để hop_thu_thuan.doc_meta đọc bằng cùng một luật. None: không có gì để ghi
	(thẻ rỗng của trang)."""
	vao = str((m.get("from") or {}).get("id") or "") == str(ma_khach)
	tep = [_tep(a) for a in _ds(m.get("attachments"))]
	if m.get("sticker"):
		tep = [{"type": "sticker", "payload": {"url": m["sticker"]}}]
	chu = str(m.get("message") or "")
	msg = {"mid": m.get("id"), "is_echo": not vao}
	st = m.get("story") if isinstance(m.get("story"), dict) else {}
	if isinstance(st.get("reply_to"), dict):
		msg["reply_to"] = {"story": {"url": st["reply_to"].get("link"), "id": st["reply_to"].get("id")}}
	if isinstance(st.get("mention"), dict):
		tep.append({"type": "story_mention", "payload": {"url": st["mention"].get("link") or ""}})
	if not tep and not chu:
		tep = [{"type": "share", "payload": {"url": s.get("link") or ""}} for s in _ds(m.get("shares"))[:1]]
	if not chu and not tep:
		if not vao:
			return None
		chu = CHU_KHONG_DOC
	msg.update(text=chu, attachments=tep)
	gui, nhan = (ma_khach, ma_kenh) if vao else (ma_kenh, ma_khach)
	return {"object": "page" if nen == "facebook" else "instagram", "entry": [{"id": ma_kenh, "messaging": [
		{"sender": {"id": gui}, "recipient": {"id": nhan}, "timestamp": ms(m.get("created_time")), "message": msg}]}]}


def cac_khoa(kenh, ma):
	"""THUẦN: mọi khoá mà doc_meta có thể đã ghi cho một tin (tin nhiều ảnh: mã#0, mã#1...). Có một khoá là tin đã có."""
	from vagabond.hop_thu_thuan import khoa_tin

	return [khoa_tin(kenh, ma)] + [khoa_tin(kenh, "%s#%d" % (ma, i)) for i in range(3)]


def tin_zalo(x, oa):
	"""THUẦN: một tin trong danh sách gần đây của Zalo OA -> tin cho ghi_tin. None: không có gì để ghi."""
	from vagabond import hop_thu_thuan as t

	tu, den = str(x.get("from_id") or ""), str(x.get("to_id") or "")
	vao = den == str(oa) if str(oa) in (tu, den) else str(x.get("src")) == "1"
	loai = "Chữ" if str(x.get("type") or "text") in ("text", "nosupport") else t._loai_tep(x.get("type"))
	chu, tep = str(x.get("message") or ""), str(x.get("url") or x.get("thumb") or "")
	if not chu and not tep and not vao:
		return None
	if not chu:
		chu = t._chu_tep(loai) if loai != "Chữ" else CHU_KHONG_DOC
	khach = tu if vao else den
	if not khach or not x.get("message_id"):
		return None
	return t._tin("zalo", oa, khach, x["message_id"], "Vào" if vao else "Ra", x.get("time") or 0, chu, loai, tep,
		ten=(x.get("from_display_name") or "") if vao else "")


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import add_to_date, get_datetime, now_datetime


def _hk():
	from vagabond import hop_thu_khach

	return hop_thu_khach


def _tu_luc(H, kenh, gio):
	"""(mã trang, mốc đọc lại). Mã trang lấy đúng mã webhook đã ghi, để không đẻ cuộc chat thứ hai cho cùng khách. Không lùi quá ngày kênh
	bắt đầu về Madeleine: tin trước đó tiệm trả lời ở chỗ cũ, không phải tin mất. Kênh chưa có cuộc chat nào thì ("", None)."""
	cuoi = frappe.get_all(H.DT_HT, filters={"kenh": kenh}, fields=["ma_kenh"], order_by="creation desc", limit_page_length=1)
	if not cuoi or not cuoi[0].ma_kenh:
		return "", None
	dau = frappe.get_all(H.DT_HT, filters={"kenh": kenh, "ma_kenh": cuoi[0].ma_kenh}, fields=["creation"], order_by="creation asc", limit_page_length=1)
	return cuoi[0].ma_kenh, max(add_to_date(now_datetime(), hours=-gio), get_datetime(dau[0].creation))


def _trang_meta(H, kenh, nen, sau, muc, gon):
	p = {"platform": NEN_TANG[nen], "limit": 5 if gon else MOI_TRANG, "fields": "id,updated_time,participants,messages.limit(%d){%s}"
		% (TIN_MOI_CHAT, TRUONG + ("" if gon else TRUONG_THEM[nen]))}
	if sau:
		p["after"] = sau
	if muc:
		p["folder"] = muc
	return H._graph_trang("GET", "me/conversations", kenh=kenh, params=p)


def _chat_meta(H, kenh, tu, muc=None):
	"""Các cuộc chat có tin từ mốc tu, mới trước. Meta chê yêu cầu nặng hay không biết một ô thì đọc lại bản gọn."""
	nen = H.SO.goc(kenh)
	moc, ra, sau, gon = _ms_site(H, tu), [], "", False
	for _ in range(TRANG_TOI_DA):
		try:
			j = _trang_meta(H, kenh, nen, sau, muc, gon)
		except H.LoiGui:
			if gon:
				raise
			gon = True
			j = _trang_meta(H, kenh, nen, sau, muc, gon)
		ds = _ds(j)
		moi = [c for c in ds if luc_chat(c) >= moc]
		ra += moi
		sau = ((j.get("paging") or {}).get("cursors") or {}).get("after") or ""
		if not ds or not moi or not sau or not (j.get("paging") or {}).get("next"):
			return ra
	_bao("doi_chieu_tin: kênh có quá nhiều cuộc chat, chưa đọc hết", "%s: đã đọc %d cuộc chat." % (kenh, len(ra)))
	return ra


def _ms_site(H, luc):
	"""Giờ site -> mili giây UTC (ngược của hop_thu_khach._luc)."""
	from frappe.utils import get_system_timezone
	from zoneinfo import ZoneInfo

	return int(get_datetime(luc).replace(tzinfo=ZoneInfo(get_system_timezone())).timestamp() * 1000)


def _bao(tieu_de, noi_dung):
	from vagabond import loi_gian

	loi_gian.ghi(tieu_de, noi_dung, fr=frappe)


def _da_co(H, kenh, ma_kenh, tin):
	"""Tin chưa trùng mã nhưng đã nằm trong cuộc chat (câu app vừa gửi chưa kịp ghi mã, hay hai đường của kênh dùng hai mã)."""
	ht = frappe.db.get_value(H.DT_HT, {"kenh": kenh, "ma_kenh": ma_kenh, "ma_khach_kenh": tin["ma_khach"]}, "name")
	if not ht:
		return False
	luc = H._luc(tin["luc_ms"])
	return bool(frappe.get_all(H.DT_TIN, filters=[["hoi_thoai", "=", ht], ["chieu", "=", tin["chieu"]], ["noi_dung", "=", tin["noi_dung"]],
		["trang_thai", "not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]], ["luc", ">=", add_to_date(luc, seconds=-TRUNG_GIAY)],
		["luc", "<=", add_to_date(luc, seconds=TRUNG_GIAY)]], pluck="name", limit_page_length=1))


def ghi_bu(kenh, ma_kenh, cap):
	"""cap: [(các khoá có thể đã ghi, [tin])], cũ trước. Ghi tin chưa có. Trả số tin KHÁCH vừa bù."""
	H = _hk()
	if not cap:
		return 0
	# Mở giao dịch mới: lúc gọi kênh webhook có thể đã ghi thêm, đọc bằng ảnh cũ sẽ tưởng là thiếu.
	if not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.commit()
	khoa = [k for ks, _ in cap for k in ks]
	co = set()
	for i in range(0, len(khoa), 400):
		co |= set(frappe.get_all(H.DT_TIN, filters={"ma_tin": ["in", khoa[i:i + 400]]}, pluck="ma_tin", limit_page_length=0))
	n = 0
	for ks, ds in cap:
		for tin in ds:
			if con_thieu(co, H.t.khoa_tin(kenh, tin["ma_tin"]), ks, tin["loai"]) and not _da_co(H, kenh, ma_kenh, tin) and H.nhan_tin(tin) and tin["chieu"] == "Vào":
				n += 1
	return n


def _meta(H, kenh, gio, muc):
	ma_kenh, tu = _tu_luc(H, kenh, gio)
	if not ma_kenh:
		return 0
	nen = H.SO.goc(kenh)
	c = H.cd()
	bang_so = H.SO.bang_ma(c.get(H.SO.O_TRANG), c.get(H.SO.O_IG))
	chat = _chat_meta(H, kenh, tu, muc)
	minh = ma_cua_minh(chat, ma_kenh)
	moc, han = _ms_site(H, tu), _ms_site(H, now_datetime()) - CHO_GIAY * 1000
	cap = []
	for x in chat:
		khach = khach_cua(x, minh)
		if not khach:
			continue
		for m in _ds(x.get("messages")):
			if m.get("id") and moc <= ms(m.get("created_time")) <= han:
				goi = goi_webhook(nen, ma_kenh, khach, m)
				if goi:
					cap.append((cac_khoa(kenh, m["id"]), H.t.doc_meta(goi, bang_so)))
	cap.sort(key=lambda a: a[1][0]["luc_ms"] if a[1] else 0)
	return ghi_bu(kenh, ma_kenh, cap)


def _zalo(H, kenh, gio):
	from vagabond.zalo_oa import OA_API_DOC_TIN

	oa, tu = _tu_luc(H, kenh, gio)
	if not oa:
		return 0
	moc, han = _ms_site(H, tu), _ms_site(H, now_datetime()) - CHO_GIAY * 1000

	def doc(duong, **them):
		ok, loi, j = H._zalo_get(duong, {"data": json.dumps(them)}, goc=OA_API_DOC_TIN)
		if not ok:
			raise H.LoiGui(loi or "Zalo không trả lời")
		return _ds(j)

	gan = []
	for i in range(TRANG_TOI_DA):
		ds = doc("listrecentchat", offset=i * 10, count=10)
		gan += ds
		if len(ds) < 10 or min(int(x.get("time") or 0) for x in ds) < moc:
			break
	cap = lambda ds: [([H.t.khoa_tin(kenh, x["ma_tin"])], [x]) for x in sorted((y for y in (tin_zalo(z, oa) for z in ds) if y), key=lambda y: y["luc_ms"])
		if moc <= x["luc_ms"] <= han]
	# Danh sách gần đây chỉ cho tin cuối của mỗi cuộc chat: cuộc nào có tin trong khoảng xét thì đọc 10 tin gần nhất của cuộc đó.
	khach = []
	for _, ds in cap(gan):
		if ds[0]["ma_khach"] not in khach:
			khach.append(ds[0]["ma_khach"])
	n = 0
	for k in khach:
		n += ghi_bu(kenh, oa, cap(doc("conversation", user_id=int(k) if k.isdigit() else k, offset=0, count=10)))
	return n


def chay(gio):
	"""Đối chiếu mọi kênh đang nhận thẳng. Một kênh hỏng không làm dừng kênh khác. Trả {kênh: số tin khách vừa bù}."""
	H = _hk()
	if frappe.flags.get("vagabond_kiem_that"):
		return {}
	c, ra = H.cd(), {}
	for kenh in ("facebook", "instagram", H.SO.FB, H.SO.IG, "zalo"):
		if not H.nhan_bat(c, kenh) or H.P.qua_pancake(c, kenh):
			continue
		for muc in (None,) + (MUC_THEM.get(H.SO.goc(kenh), ()) if gio > GIO_GAN else ()):
			try:
				ra[kenh] = ra.get(kenh, 0) + (_zalo(H, kenh, gio) if kenh == "zalo" else _meta(H, kenh, gio, muc))
			except Exception:
				from vagabond.lib import giau_khoa

				frappe.db.rollback()
				if muc:
					# Mục phụ của Trang không có trong tài liệu chính thức của Meta: kênh không cho thì bỏ qua, hộp thư chính vẫn đã đọc.
					continue
				_bao("doi_chieu_tin: không đọc lại được tin từ %s" % H.t.TEN_KENH[kenh], giau_khoa(frappe.get_traceback()))
	if gio == GIO_GAN and max(ra.values() or [0]) >= NHIEU:
		_bao("doi_chieu_tin: kênh không tự đẩy tin sang, máy đang đọc bù", json.dumps(ra, ensure_ascii=False))
	frappe.db.commit()
	return ra


def quet():
	"""Lịch 10 phút một lần: đọc lại 2 giờ gần nhất."""
	return chay(GIO_GAN)


def quet_ngay():
	"""Lịch mỗi giờ: đọc lại 26 giờ gần nhất, kể cả mục Tin nhắn chờ, để còn kịp trả lời trong 24 giờ kênh cho nhắn."""
	return chay(GIO_NGAY)


def quet_tuan():
	"""Lịch 06:25 mỗi sáng: đọc lại 7 ngày, bù cho lúc site ngưng lâu hay mã kênh hết hạn."""
	return chay(GIO_TUAN)
