# -*- coding: utf-8 -*-
"""v1085 Chat tư vấn khách: khách đang trả lời cho tin nào (anh Việt 27/12/2026, "không hiển thị luôn là đang reply cho tin nào").

Cửa đọc tin của từng kênh gọi `trich(...)`, ô Vagabond Tin Nhan.trich giữ một JSON ngắn:
  goc: khoá tin gốc (hop_thu_thuan.khoa_tin), để tìm lại dòng tin trong app;
  chieu: "Vào" hay "Ra" của tin gốc, rỗng khi kênh không cho biết;
  ten: tên người nhắn tin gốc trong nhóm chat; chu, anh, so_anh: phần xem trước kênh gửi kèm.
Pancake gửi kèm cả chữ và ảnh. Meta, Zalo OA, WhatsApp chỉ gửi mã tin gốc, nên lúc mở hội thoại `gan` lấy chữ và ảnh
từ dòng tin đã lưu."""

import json

DAI = 160
CHU_STORY = "Tin story của The Vagabond"


def trich(goc="", chieu="", ten="", chu="", anh="", so_anh=0):
	"""THUẦN. Rỗng khi không có gì để chỉ tới tin gốc."""
	chu = " ".join(str(chu or "").split())
	ra = {"goc": str(goc or ""), "chieu": chieu if chieu in ("Vào", "Ra") else "", "ten": str(ten or "")[:80],
		"chu": chu[:DAI] + ("..." if len(chu) > DAI else ""), "anh": _http(anh), "so_anh": int(so_anh or 0)}
	return {k: v for k, v in ra.items() if v} if ra["goc"] or ra["chu"] or ra["anh"] else {}


def _http(u):
	u = str(u or "")
	return u if u.startswith(("https://", "http://")) and len(u) <= 1000 else ""


def cua_meta(kenh, msg):
	"""Messenger, Instagram: message.reply_to là {mid} hoặc {story: {url, id}}. THUẦN."""
	from vagabond.hop_thu_thuan import khoa_tin

	r = msg.get("reply_to")
	if not isinstance(r, dict):
		return {}
	if isinstance(r.get("story"), dict):
		return trich(chieu="Ra", chu=CHU_STORY, anh=r["story"].get("url"))
	return trich(khoa_tin(kenh, r["mid"])) if r.get("mid") else {}


def theo_ma(kenh, ma):
	"""Kênh chỉ cho mã tin gốc (Zalo OA quote_msg_id, WhatsApp context.id). THUẦN."""
	from vagabond.hop_thu_thuan import khoa_tin

	return trich(khoa_tin(kenh, ma)) if ma else {}


def gop(tr, goc):
	"""Ghép phần kênh gửi kèm với dòng tin gốc trong app (None khi app không có). THUẦN."""
	ra = {"tin": "", "chieu": tr.get("chieu") or "", "ten": tr.get("ten") or "", "chu": tr.get("chu") or "",
		"anh": tr.get("anh") or "", "so_anh": int(tr.get("so_anh") or 0)}
	if goc:
		ra.update(tin=goc.get("name") or "", chieu=goc.get("chieu") or ra["chieu"], ten=ra["ten"] or goc.get("nguoi_gui") or "")
		if not ra["anh"] and goc.get("loai") == "Ảnh":
			ra["anh"] = _http(goc.get("tep"))
		if not ra["chu"] and not ra["anh"]:
			ra["chu"] = trich(chu=goc.get("noi_dung")).get("chu") or ""
	if ra["anh"] and not ra["chu"]:
		ra["chu"] = "Ảnh"
	ra["chu"] = ra["chu"] or "Tin trước đó"
	return ra


def doc_o(o):
	"""Ô trich -> dict, hỏng thì rỗng. THUẦN."""
	try:
		tr = json.loads(o or "{}")
	except ValueError:
		return {}
	return tr if isinstance(tr, dict) else {}


def gan(ds):
	"""Màn hội thoại: đổi ô trich của từng tin thành phần xem trước, tìm dòng tin gốc bằng MỘT câu hỏi."""
	import frappe

	from vagabond.hop_thu_khach import DT_TIN

	from vagabond import chat_rieng

	doc = [(x, doc_o(x.get("trich"))) for x in ds]
	khoa = list({tr["goc"] for _x, tr in doc if tr.get("goc")})
	goc = {r.ma_tin: r for r in chat_rieng.mo_dong(frappe.get_all(DT_TIN, filters={"ma_tin": ["in", khoa]}, limit_page_length=len(khoa),
		fields=["name", "ma_tin", "hoi_thoai", "chieu", "loai", "noi_dung", "tep", "nguoi_gui"]))} if khoa else {}
	for x, tr in doc:
		x["trich"] = gop(tr, goc.get(tr.get("goc"))) if tr else None


def bu(ma_tin, tr):
	"""Tin đã ghi trước v1085 đọc lại qua Pancake: bù phần trích còn trống, không động tới ô khác."""
	import frappe

	from vagabond.hop_thu_khach import DT_TIN

	if tr:
		frappe.db.set_value(DT_TIN, {"ma_tin": ma_tin, "trich": ["is", "not set"]}, "trich", json.dumps(tr, ensure_ascii=False), update_modified=False)
