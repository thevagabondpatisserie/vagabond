# -*- coding: utf-8 -*-
"""v1372 (anh Việt 01/01/2027: tin trả lời story, tin ở mục Yêu cầu, mọi trường hợp có thể mất tin khách "phải xử lý thật triệt để").

Facebook, Instagram, Zalo OA đẩy tin sang bằng webhook. Gói nào rớt (site đang cập nhật, lỗi lúc ghi, kênh tự ngưng đẩy) thì không ai
biết: kênh không có nhật ký để hỏi lại gói cũ. Nên máy tự đọc lại các cuộc chat gần đây ngay trên kênh, tin nào chưa có trong Madeleine thì
ghi bù qua đúng cửa hop_thu_khach.ghi_tin. TikTok, Zalo cá nhân đi qua Pancake, pancake_tin.quet đã đọc lại mỗi phút.

Chỉ ĐỌC kênh, không gửi gì cho khách, không đánh dấu đã xem. Một tin coi là đã có khi trùng mã; mã của hai đường khác nhau thì xét cùng
cuộc chat, cùng chiều, cùng chữ, lệch không quá TRUNG_GIAY giây (tin khách TRUNG_GIAY_KHACH), và dòng đó không mang mã của tin khác.
Không đọc được: cuộc chat ở mục Yêu cầu đã im quá 30 ngày, tin Facebook xếp vào Spam, quá 20 tin gần nhất của một cuộc chat (giới hạn của Meta).
"""

import datetime
import json

CHO_GIAY = 60  # Tin mới hơn mốc này để webhook ghi trước.
TRUNG_GIAY = 120
TRUNG_GIAY_KHACH = 10  # tin khách: hai đường của kênh ghi cùng một giờ, chỉ lệch phần lẻ
TRANG_TIN = 50  # số trang tin tối đa của một cuộc chat trong một lượt
NHIEU = 5  # Một lượt 2 giờ mà bù từng này tin khách ở một kênh thì nhiều khả năng kênh đã ngưng đẩy tin.
MOI_TRANG, TIN_MOI_CHAT = 20, 20
TRANG_TOI_DA = 60
GIO_GAN, GIO_NGAY, GIO_TUAN = 2, 26, 24 * 7
TRUONG = "id,created_time,from,to,message,attachments"
TRUONG_THEM = {"facebook": ",shares,sticker", "instagram": ",shares,story"}
NEN_TANG = {"facebook": "messenger", "instagram": "instagram"}
# Mục ngoài hộp thư chính của Trang: Tin nhắn chờ (pending) và Khác (other). Instagram trả chung một danh sách.
MUC_THEM = {"facebook": ("pending", "other")}
DOC_DO = "doi_chieu_tin: đang đọc lại thì đứt, đã giữ phần đọc được từ %s"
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


def phan_thieu(co, khoa, tin):
	"""THUẦN: các phần của MỘT tin (chữ, từng ảnh, từng tệp) chưa có trong sổ. co: {khoá đã ghi: loại}; khoa: cac_khoa của tin; tin: [(khoá, phần)].
	Tệp nhận theo vị trí trong tin: tin không chữ thì tệp đầu mang mã trần, có chữ thì mang mã#0, hai cách là một tệp. Kênh gọi tên tệp mỗi nơi
	một kiểu nên đủ số tệp là thôi. Tin đã có một phần thì chỉ bù tệp khách gửi mở xem được."""
	vi = {k: max(i, 1) for i, k in enumerate(khoa)}
	da = {vi[k] for k in khoa if co.get(k, "Chữ") != "Chữ"}
	co_phan = any(k in co for k in khoa)
	thieu = len([1 for _, x in tin if x["loai"] != "Chữ"]) - len(da)
	ra = []
	for k, x in tin:
		if k in co:
			continue
		if co_phan and x["loai"] != "Chữ":
			if vi[k] in da or thieu <= 0 or x["chieu"] != "Vào" or not x["tep"]:
				continue
			thieu -= 1
		ra.append(x)
	return ra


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
	if isinstance(st.get("mention"), dict) and not tep:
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


def cac_khoa(kenh, ma, so=3):
	"""THUẦN: mọi khoá mà doc_meta có thể đã ghi cho một tin (tin nhiều ảnh: mã#0, mã#1...)."""
	from vagabond.hop_thu_thuan import khoa_tin

	return [khoa_tin(kenh, ma)] + [khoa_tin(kenh, "%s#%d" % (ma, i)) for i in range(so)]


def khach_zalo(x, oa):
	"""THUẦN: mã khách của một dòng Zalo OA, không cần biết dòng đó có gì để ghi hay không."""
	tu, den = str(x.get("from_id") or ""), str(x.get("to_id") or "")
	if str(oa) in (tu, den):
		return den if tu == str(oa) else tu
	return tu if str(x.get("src")) == "1" else den


def _cu_nhat(ds, doc_gio):
	"""THUẦN: giờ cũ nhất trong một trang, bỏ qua dòng kênh không cho giờ. Không dòng nào có giờ thì 0."""
	return min([g for g in map(doc_gio, ds) if g] or [0])


def tin_zalo(x, oa):
	"""THUẦN: một tin trong danh sách gần đây của Zalo OA -> tin cho ghi_tin. None: không có gì để ghi."""
	from vagabond import hop_thu_thuan as t

	khach = khach_zalo(x, oa)
	vao = khach == str(x.get("from_id") or "")
	loai = "Chữ" if str(x.get("type") or "text") in ("text", "nosupport") else t._loai_tep(x.get("type"))
	chu, tep = str(x.get("message") or ""), str(x.get("url") or x.get("thumb") or "")
	if not chu and not tep and not vao:
		return None
	if not chu:
		chu = t._chu_tep(loai) if loai != "Chữ" else CHU_KHONG_DOC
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
			try:
				if gon:
					raise
				gon = True
				j = _trang_meta(H, kenh, nen, sau, muc, gon)
			except H.LoiGui as loi:
				if not ra:
					raise
				_bao(DOC_DO % H.t.TEN_KENH[kenh], "Đã đọc %d cuộc chat thì kênh báo: %s" % (len(ra), loi))
				return ra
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


def _da_co(H, kenh, ma_kenh, tin, biet, da_khop):
	"""Tin chưa trùng mã nhưng đã nằm trong cuộc chat (câu app vừa gửi chưa kịp ghi mã, hay hai đường của kênh dùng hai mã).
	Dòng trong sổ mang mã mà kênh vừa trả (biet) là của một tin khác: khách hỏi lại đúng câu cũ, gửi ảnh thứ hai thì vẫn là tin mới.
	Mỗi dòng chỉ khớp một lần (da_khop)."""
	ht = frappe.db.get_value(H.DT_HT, {"kenh": kenh, "ma_kenh": ma_kenh, "ma_khach_kenh": tin["ma_khach"]}, "name")
	if not ht:
		return False
	luc, lech = H._luc(tin["luc_ms"]), TRUNG_GIAY if tin["chieu"] == "Ra" else TRUNG_GIAY_KHACH
	for r in frappe.get_all(H.DT_TIN, filters=[["hoi_thoai", "=", ht], ["chieu", "=", tin["chieu"]], ["noi_dung", "=", tin["noi_dung"]],
		["trang_thai", "not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]], ["luc", ">=", add_to_date(luc, seconds=-lech)],
		["luc", "<=", add_to_date(luc, seconds=lech)]], fields=["name", "ma_tin"], order_by="luc asc", limit_page_length=0):
		if r.name not in da_khop and (r.ma_tin or "") not in biet:
			da_khop.add(r.name)
			return True
	return False


def ghi_bu(kenh, ma_kenh, cap, ma_ds):
	"""cap: [(các khoá có thể đã ghi, [tin])], cũ trước. ma_ds: mã mọi tin kênh vừa trả, kể cả tin không xét. Ghi tin chưa có. Trả số tin KHÁCH vừa bù."""
	H = _hk()
	if not cap:
		return 0
	# Mở giao dịch mới: lúc gọi kênh webhook có thể đã ghi thêm, đọc bằng ảnh cũ sẽ tưởng là thiếu.
	if not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.commit()
	khoa = [k for ks, _ in cap for k in ks]
	co, da_khop = {}, set()
	biet = {k for ma in ma_ds for k in cac_khoa(kenh, ma, 30)}
	for i in range(0, len(khoa), 400):
		co.update({r.ma_tin: r.loai for r in frappe.get_all(H.DT_TIN, filters={"ma_tin": ["in", khoa[i:i + 400]]}, fields=["ma_tin", "loai"], limit_page_length=0)})
	n = 0
	for ks, ds in cap:
		for tin in phan_thieu(co, ks, [(H.t.khoa_tin(kenh, x["ma_tin"]), x) for x in ds]):
			if not _da_co(H, kenh, ma_kenh, tin, biet, da_khop) and H.nhan_tin(tin) and tin["chieu"] == "Vào":
				n += 1
	return n


def _tin_meta(H, kenh, chat, moc):
	"""Mọi tin của một cuộc chat tới mốc, mới trước. Trả (tin, đã đọc hết chưa). Meta có lúc chỉ cho đọc 20 tin gần nhất: giữ phần đã đọc."""
	goi = chat.get("messages") or {}
	ra = _ds(goi)
	for _ in range(TRANG_TIN):
		trang = (goi.get("paging") or {}) if isinstance(goi, dict) else {}
		sau = (trang.get("cursors") or {}).get("after")
		if not trang.get("next") or not sau or not chat.get("id") or _cu_nhat(_ds(goi), lambda m: ms(m.get("created_time"))) < moc:
			return ra, True
		for them in (TRUONG_THEM[H.SO.goc(kenh)], ""):
			try:
				goi = H._graph_trang("GET", "%s/messages" % chat["id"], kenh=kenh, params={"fields": TRUONG + them, "limit": TIN_MOI_CHAT, "after": sau})
				break
			except H.LoiGui:
				if not them:
					return ra, False
		ra += _ds(goi)
	return ra, False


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
	cap, ma_ds, do = [], [], 0
	for x in chat:
		khach = khach_cua(x, minh)
		if not khach:
			continue
		ds, het = _tin_meta(H, kenh, x, moc)
		do += not het
		ma_ds += [m["id"] for m in ds if m.get("id")]
		for m in ds:
			if m.get("id") and moc <= ms(m.get("created_time")) <= han:
				goi = goi_webhook(nen, ma_kenh, khach, m)
				if goi:
					phan = H.t.doc_meta(goi, bang_so)
					cap.append((cac_khoa(kenh, m["id"], max(3, len(phan))), phan))
	cap.sort(key=lambda a: a[1][0]["luc_ms"] if a[1] else 0)
	if do and gio == GIO_GAN:
		# Lượt 26 giờ, 7 ngày đọc dở là thường vì các lượt 10 phút đã đi qua từng đoạn.
		_bao("doi_chieu_tin: có cuộc chat nhiều tin quá, kênh không cho đọc hết", "%s: %d cuộc chat." % (kenh, do))
	return ghi_bu(kenh, ma_kenh, cap, ma_ds)


def _zalo(H, kenh, gio):
	from vagabond.lib import giau_khoa
	from vagabond.zalo_oa import OA_API_DOC_TIN

	loi = []
	oa, tu = _tu_luc(H, kenh, gio)
	if not oa:
		return 0
	moc, han = _ms_site(H, tu), _ms_site(H, now_datetime()) - CHO_GIAY * 1000

	def doc(duong, **them):
		ok, chu, j = H._zalo_get(duong, {"data": json.dumps(them)}, goc=OA_API_DOC_TIN)
		if not ok:
			raise H.LoiGui(chu or "Zalo không trả lời")
		return _ds(j)

	def doc_toi_moc(duong, toi_da, **them):
		ra = []
		for i in range(toi_da):
			try:
				ds = doc(duong, offset=i * 10, count=10, **them)
			except Exception as e:
				# Trang sau hỏng thì giữ trang trước. Một cuộc chat hỏng không được làm mất các cuộc còn lại. Danh sách hỏng ngay từ đầu thì báo cả kênh.
				if not ra and duong == "listrecentchat":
					raise
				loi.append(giau_khoa(str(e))[:300])
				return ra
			ra += ds
			if len(ds) < 10 or _cu_nhat(ds, lambda x: int(x.get("time") or 0)) < moc:
				return ra
		_bao("doi_chieu_tin: kênh có quá nhiều tin, chưa đọc hết", "%s: đã đọc %d dòng." % (kenh, len(ra)))
		return ra

	# Danh sách gần đây chỉ cho tin cuối của mỗi cuộc chat. Cuộc nào có hoạt động từ mốc thì đọc lịch sử, kể cả khi tin cuối là tin rỗng hay vừa tới.
	khach = []
	for x in doc_toi_moc("listrecentchat", TRANG_TOI_DA):
		k = khach_zalo(x, oa)
		if k and k not in khach and int(x.get("time") or 0) >= moc:
			khach.append(k)
	n, lien = 0, 0
	for k in khach:
		truoc = len(loi)
		ds = doc_toi_moc("conversation", TRANG_TIN, user_id=int(k) if k.isdigit() else k)
		lien = lien + 1 if len(loi) > truoc and not ds else 0
		if lien >= 3:
			break  # Ba cuộc liền không đọc được là Zalo đang hỏng: dừng, lượt 10 phút sau đọc lại từ đầu.
		tin = sorted((y for y in (tin_zalo(z, oa) for z in ds) if y and moc <= y["luc_ms"] <= han), key=lambda y: y["luc_ms"])
		n += ghi_bu(kenh, oa, [([H.t.khoa_tin(kenh, y["ma_tin"])], [y]) for y in tin], [str(z["message_id"]) for z in ds if z.get("message_id")])
	if loi:
		_bao(DOC_DO % H.t.TEN_KENH[kenh], "%d chỗ đọc dở. Zalo báo: %s" % (len(loi), loi[0]))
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
