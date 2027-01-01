# -*- coding: utf-8 -*-
"""v766: nút Gửi món của Chat tư vấn khách gửi thẻ có ảnh (anh Việt duyệt 09/12/2026, chọn hai nút).

Sales tick một hoặc nhiều món, xem trước, gửi. Mỗi thẻ: ảnh, tên, giá, hai dòng mô tả, nút
"Xem và đặt trên web" và "Đặt qua tin nhắn". Ca chốt:
  - khuôn tin từng kênh (Messenger, Instagram băng chuyền; Zalo ảnh kèm chữ rồi tin có nút;
    WhatsApp tin ảnh có nút trả lời), giới hạn chữ, số nút của từng kênh;
  - khách bấm "Đặt qua tin nhắn": chat hiện tên món (Messenger, Instagram, WhatsApp);
  - tin vọng của băng chuyền khớp đúng chữ dòng đã gửi, không ra "[Tin khác]";
  - cửa gui_mon: kiểm quyền, kiểm lại mã món ở cửa ghi, mỗi tin một khoá riêng, lỗi giữa chừng báo
    đã gửi mấy tin và bấm lại giữ đúng khoá;
  - gui_trong_khoa ghi loại Thẻ món và dữ liệu thẻ, gửi đúng thân tin của kênh;
  - màn hình chạy thật trong node (hanh_vi/gui_mon_766.js).

Mọi tên món, giá, đường link, mã trong ca là dữ liệu giả.
"""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import gop_kenh  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402

M1 = {"ma": "M1", "ten": "Bánh Thử Một", "gia": 30000, "anh": "https://vd.thu/files/a.jpg", "mo_ta": "Bánh mì sữa mềm, nướng mỗi sáng.",
	"link": "https://vd.thu/mon/M1"}
M2 = {"ma": "M2", "ten": "Bánh Thử Hai", "gia": 55000, "anh": "", "mo_ta": "", "link": "https://vd.thu/banh"}


def _nut(msg):
	return msg["attachment"]["payload"]["elements"]


@ca("v766 Messenger: câu kèm rồi MỘT băng chuyền, mỗi thẻ tiêu đề tên giá, mô tả, ảnh, hai nút; món không ảnh thì thẻ không ảnh")
def _messenger():
	g = t.goi_the_mon("facebook", [M1, M2], "Dạ tiệm gửi chị 2 món ạ.")
	la("hai tin: chữ rồi thẻ", [x["loai"] for x in g], ["Chữ", "Thẻ món"])
	la("tin chữ", g[0]["msg"], {"text": "Dạ tiệm gửi chị 2 món ạ."})
	el = _nut(g[1]["msg"])
	la("khuôn generic", g[1]["msg"]["attachment"]["payload"]["template_type"], "generic")
	la("tiêu đề", [e["title"] for e in el], ["Bánh Thử Một · 30.000 đ", "Bánh Thử Hai · 55.000 đ"])
	la("mô tả", el[0]["subtitle"], "Bánh mì sữa mềm, nướng mỗi sáng.")
	dung("món không mô tả: không có dòng phụ", "subtitle" not in el[1])
	la("ảnh", el[0]["image_url"], M1["anh"])
	dung("món không ảnh: thẻ không ảnh", "image_url" not in el[1])
	la("hai nút", el[0]["buttons"], [{"type": "web_url", "url": M1["link"], "title": "Xem và đặt trên web"},
		{"type": "postback", "title": "Đặt qua tin nhắn", "payload": "Đặt qua tin nhắn: Bánh Thử Một"}])
	la("chạm thẻ mở web", el[0]["default_action"], {"type": "web_url", "url": M1["link"]})
	dung("chữ trên nút tối đa 20 ký tự", all(len(b["title"]) <= t.TRAN_NUT_TEN for e in el for b in e["buttons"]))
	la("chữ lưu sổ", g[1]["chu"], "[Thẻ món] Bánh Thử Một · 30.000 đ; Bánh Thử Hai · 55.000 đ")
	la("thẻ để app vẽ lại", g[1]["the"][0], {"ma": "M1", "ten": "Bánh Thử Một", "gia": 30000, "anh": M1["anh"],
		"mo_ta": M1["mo_ta"], "link": M1["link"]})
	la("không câu kèm: chỉ có thẻ", [x["loai"] for x in t.goi_the_mon("facebook", [M1], "  ")], ["Thẻ món"])
	ig = _nut(t.goi_the_mon("instagram", [M1], "")[0]["msg"])
	dung("Instagram: cùng khuôn, không có default_action", "default_action" not in ig[0] and len(ig[0]["buttons"]) == 2)


@ca("v766 giới hạn chữ: tên dài thì cắt tên giữ giá, tiêu đề và mô tả tối đa 80 ký tự")
def _gioi_han():
	m = dict(M1, ten="Bánh " + "rất dài " * 20, mo_ta="Mô tả " + "dài " * 40)
	g = t.goi_the_mon("facebook", [m], "")
	e = _nut(g[0]["msg"])[0]
	dung("tiêu đề tối đa 80", len(e["title"]) <= 80)
	dung("giữ giá cuối tiêu đề", e["title"].endswith(" · 30.000 đ"))
	dung("mô tả tối đa 80", len(e["subtitle"]) <= 80 and e["subtitle"].endswith("..."))
	la("tiền", [t.chu_tien(x) for x in (0, 1000, 1234567, "x", None, 29999.6)], ["0 đ", "1.000 đ", "1.234.567 đ", "0 đ", "0 đ", "30.000 đ"])


@ca("v766 Zalo: mỗi món một tin ảnh kèm chữ (không ảnh thì chữ), rồi một tin có nút web từng món và nút Đặt qua tin nhắn, tối đa 5 nút")
def _zalo():
	g = t.goi_the_mon("zalo", [M1, M2], "Dạ tiệm gửi ạ.")
	la("ba tin", [x["loai"] for x in g], ["Thẻ món", "Thẻ món", "Chữ"])
	la("tin ảnh", g[0]["msg"], {"text": "Bánh Thử Một · 30.000 đ\nBánh mì sữa mềm, nướng mỗi sáng.", "attachment": {"type": "template",
		"payload": {"template_type": "media", "elements": [{"media_type": "image", "url": M1["anh"]}]}}})
	la("món không ảnh: tin chữ", g[1]["msg"], {"text": "Bánh Thử Hai · 55.000 đ"})
	la("chữ lưu sổ là đúng chữ đã gửi (tin vọng Zalo khớp)", g[0]["chu"], g[0]["msg"]["text"])
	nut = g[2]["msg"]["attachment"]["payload"]["buttons"]
	la("nút", nut, [{"title": "Xem Bánh Thử Một trên web", "type": "oa.open.url", "payload": {"url": M1["link"]}},
		{"title": "Xem Bánh Thử Hai trên web", "type": "oa.open.url", "payload": {"url": M2["link"]}},
		{"title": "Đặt qua tin nhắn", "type": "oa.query.show", "payload": "Đặt qua tin nhắn: Bánh Thử Một, Bánh Thử Hai"}])
	la("câu kèm ở tin nút", g[2]["msg"]["text"], "Dạ tiệm gửi ạ.")
	sau = [dict(M1, ma="M%d" % i, ten="Bánh %d" % i) for i in range(6)]
	g = t.goi_the_mon("zalo", sau, "")
	nut = g[-1]["msg"]["attachment"]["payload"]["buttons"]
	la("6 món: 4 nút web + 1 nút đặt", (len(nut), nut[-1]["type"]), (5, "oa.query.show"))
	la("không câu kèm: câu mặc định", g[-1]["msg"]["text"], "Dạ The Vagabond gửi 6 món ạ.")


@ca("v766 WhatsApp: câu kèm, rồi mỗi món một tin ảnh có nút trả lời Đặt qua tin nhắn, link web trong thân tin")
def _whatsapp():
	g = t.goi_the_mon("whatsapp", [M1, M2], "Dạ tiệm gửi ạ.")
	la("ba tin", [x["loai"] for x in g], ["Chữ", "Thẻ món", "Thẻ món"])
	la("tin chữ", g[0]["msg"], {"type": "text", "text": {"body": "Dạ tiệm gửi ạ."}})
	it = g[1]["msg"]["interactive"]
	la("khuôn nút trả lời", (g[1]["msg"]["type"], it["type"]), ("interactive", "button"))
	la("ảnh đầu tin", it["header"], {"type": "image", "image": {"link": M1["anh"]}})
	la("thân tin", it["body"]["text"], "*Bánh Thử Một · 30.000 đ*\nBánh mì sữa mềm, nướng mỗi sáng.\nXem và đặt trên web: " + M1["link"])
	la("nút", it["action"]["buttons"], [{"type": "reply", "reply": {"id": "Đặt qua tin nhắn: Bánh Thử Một", "title": "Đặt qua tin nhắn"}}])
	dung("món không ảnh: không có đầu ảnh", "header" not in g[2]["msg"]["interactive"])
	la("kênh lạ: không gửi gì", t.goi_the_mon("tiktok", [M1], "x"), [])


@ca("v766 chọn món: bỏ rỗng, bỏ trùng, giữ thứ tự; chưa chọn hay quá 10 món thì báo")
def _chon():
	la("trùng, rỗng", t.chon_mon_hop_le(["M2", " M1 ", "", "M2", None]), (["M2", "M1"], ""))
	la("một mã dạng chữ", t.chon_mon_hop_le("M1"), (["M1"], ""))
	la("rỗng", t.chon_mon_hop_le([]), ([], "Chưa chọn món nào."))
	la("11 món", t.chon_mon_hop_le(["M%d" % i for i in range(11)]), ([], "Mỗi lần gửi tối đa 10 món."))
	la("đúng 10", len(t.chon_mon_hop_le(["M%d" % i for i in range(10)])[0]), 10)


@ca("v766 khách bấm Đặt qua tin nhắn: Messenger, Instagram (postback) và WhatsApp (nút trả lời) hiện tên món; nút khác giữ chữ nút")
def _bam_nut():
	for vat, kenh in (("page", "facebook"), ("instagram", "instagram")):
		goi = {"object": vat, "entry": [{"id": "TRANG", "messaging": [{"sender": {"id": "KH"}, "recipient": {"id": "TRANG"}, "timestamp": 1,
			"postback": {"mid": "pb1", "title": "Đặt qua tin nhắn", "payload": "Đặt qua tin nhắn: Bánh Thử Một"}}]}]}
		tin = t.doc_meta(goi)
		la("%s: chữ hiện trong chat" % kenh, (tin[0]["noi_dung"], tin[0]["chieu"], tin[0]["kenh"]), ("Đặt qua tin nhắn: Bánh Thử Một", "Vào", kenh))
	goi = {"object": "page", "entry": [{"id": "TRANG", "messaging": [{"sender": {"id": "KH"}, "recipient": {"id": "TRANG"}, "timestamp": 1,
		"postback": {"mid": "pb2", "title": "Bắt đầu", "payload": "GET_STARTED"}}]}]}
	la("nút khác: chữ trên nút", t.doc_meta(goi)[0]["noi_dung"], "Bắt đầu")
	wa = {"entry": [{"changes": [{"value": {"metadata": {"phone_number_id": "P"}, "messages": [{"from": "84900000001", "id": "w1", "timestamp": "1",
		"type": "interactive", "interactive": {"type": "button_reply", "button_reply": {"id": "Đặt qua tin nhắn: Bánh Thử Hai", "title": "Đặt qua tin nhắn"}}}]}}]}]}
	la("WhatsApp nút trả lời", t.doc_whatsapp(wa)[0]["noi_dung"], "Đặt qua tin nhắn: Bánh Thử Hai")
	wa["entry"][0]["changes"][0]["value"]["messages"][0]["interactive"] = {"type": "list_reply", "list_reply": {"id": "x", "title": "Mục A"}}
	la("WhatsApp danh sách: chữ mục", t.doc_whatsapp(wa)[0]["noi_dung"], "Mục A")


@ca("v766 tin vọng băng chuyền của Trang: chữ khớp đúng dòng đã gửi, loại Thẻ món; ảnh vọng thường không đổi")
def _vong():
	g = t.goi_the_mon("facebook", [M1, M2], "")[0]
	goi = {"object": "page", "entry": [{"id": "TRANG", "messaging": [{"sender": {"id": "TRANG"}, "recipient": {"id": "KH"}, "timestamp": 1,
		"message": {"mid": "m1", "is_echo": True, "app_id": 1, "attachments": [{"type": "template", "payload": g["msg"]["attachment"]["payload"]}]}}]}]}
	tin = t.doc_meta(goi)
	la("một tin, chữ khớp", [(x["noi_dung"], x["loai"], x["chieu"]) for x in tin], [(g["chu"], "Thẻ món", "Ra")])
	goi["entry"][0]["messaging"][0]["message"]["attachments"] = [{"type": "image", "payload": {"url": "https://vd.thu/a.jpg"}}]
	la("ảnh vọng: như cũ", [(x["noi_dung"], x["loai"]) for x in t.doc_meta(goi)], [("[Ảnh]", "Ảnh")])
	dung("loại Thẻ món có trong danh sách loại tin", "Thẻ món" in t.LOAI_TIN)
	dt = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "vagabond", "doctype", "vagabond_tin_nhan", "vagabond_tin_nhan.json")))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("doctype: lựa chọn loại khớp LOAI_TIN", tuple(o["loai"]["options"].split("\n")), t.LOAI_TIN)
	dung("doctype: có ô the_mon", o.get("the_mon", {}).get("fieldtype") == "Long Text" and "the_mon" in dt["field_order"])


def _nem(msg, exc=None, *a, **k):
	raise (exc or frappe.ValidationError)(msg)


def _gui_mon(mon, kenh="facebook", hong=None, chu_kem="Dạ tiệm gửi ạ.", khoa="K1", the=None):
	"""Gọi hop_thu_khach.gui_mon với nguồn giả. hong: chỉ số tin mà kênh từ chối. Trả (kết quả hay lỗi, ghi)."""
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_khach as hk

	ghi = {"kiem": 0, "gui": [], "da_toi": set()}
	the = the if the is not None else [M1, M2]

	def gtk(ht, chu, nguon, nguoi, khoa_gui, du_thao=None, tin_khach_cuoi=None, goi=None):
		ghi["gui"].append((ht, chu, nguon, khoa_gui, goi["loai"]))
		if hong is not None and len(ghi["gui"]) - 1 == hong:
			return {"ok": 0, "tin": "T", "loi": "Kênh từ chối."}
		ghi["da_toi"].add(khoa_gui)
		return {"ok": 1, "tin": "T", "loi": ""}

	va = [um.patch.object(hk, "_kiem", lambda *a, **k: ghi.__setitem__("kiem", ghi["kiem"] + 1)),
		um.patch.object(hk, "gui_trong_khoa", gtk), um.patch.object(frappe, "throw", _nem),
		um.patch.object(hd, "the_mon_cua", lambda ds: [m for m in the if m["ma"] in ds]),
		um.patch.object(gop_kenh, "da_tra_loi", lambda *a: None),
		um.patch.object(frappe.db, "get_value", lambda *a, **k: kenh, create=True)]
	for v in va:
		v.start()
	try:
		try:
			kq = hk.gui_mon("HT-1", mon, chu_kem, khoa)
		except Exception as e:
			kq = "LỖI: " + str(e)
	finally:
		for v in reversed(va):
			v.stop()
	return kq, ghi


@ca("v766 cửa gui_mon: kiểm quyền, kiểm lại mã món, mỗi tin một khoá riêng theo thứ tự; lỗi giữa chừng báo đã gửi mấy tin")
def _cua():
	kq, g = _gui_mon(json.dumps(["M1", "M2"]))
	la("kết quả", kq, {"ok": 1, "so_tin": 2, "so_mon": 2})
	la("đã kiểm quyền", g["kiem"], 1)
	la("gửi đúng thứ tự, khoá riêng theo vai tin", [(x[3], x[4]) for x in g["gui"]], [("K1:chu", "Chữ"), ("K1:the", "Thẻ món")])
	la("người gửi là Sales", g["gui"][0][2], "Sales")
	kq, g = _gui_mon(["M1", "M2"], kenh="zalo")
	la("Zalo ba tin", [(x[3], x[4]) for x in g["gui"]], [("K1:mon:0", "Thẻ món"), ("K1:mon:1", "Thẻ món"), ("K1:nut", "Chữ")])
	kq, g = _gui_mon(["M1", "M9"])
	dung("mã không còn bán: báo, không gửi gì", "M9 không còn bán" in str(kq) and not g["gui"])
	kq, g = _gui_mon("[]")
	dung("chưa chọn: báo", "Chưa chọn món" in str(kq) and not g["gui"])
	kq, g = _gui_mon(["M%d" % i for i in range(11)])
	dung("quá 10 món: báo", "tối đa 10" in str(kq) and not g["gui"])
	kq, g = _gui_mon(["M1", "M2"], hong=1)
	dung("lỗi tin thứ hai: báo đã gửi 1 trên 2, bảo bấm lại", "Đã gửi 1 trên 2 tin" in str(kq) and "Bấm gửi lại" in str(kq))
	kq, g2 = _gui_mon(["M1", "M2"])
	la("bấm lại cùng khoá: khoá từng tin giữ nguyên (cửa gửi bỏ tin đã tới)", [x[3] for x in g2["gui"]], [x[3] for x in g["gui"]] )
	kq, g = _gui_mon(["M1"], hong=0, chu_kem="")
	dung("lỗi ngay tin đầu: không nói đã gửi", str(kq).startswith("LỖI: Kênh từ chối") and "Đã gửi" not in str(kq))
	kq, g = _gui_mon(["M1"], kenh=None)
	dung("hội thoại không có", "Không tìm thấy hội thoại" in str(kq))


def _gui_trong_khoa(kenh, goi):
	"""Chạy hop_thu_khach.gui_trong_khoa với nguồn giả; trả (dòng đã ghi, thân tin đưa kênh, kết quả)."""
	from vagabond import hop_thu_khach as hk

	ghi = {"doc": None, "msg": "chua-goi"}
	h = Doi(name="HT-1", kenh=kenh, khach_nhan_cuoi="2026-12-09 10:00:00", ma_khach_kenh="KH")

	def get_value(dt, ten, cot=None, as_dict=False, **k):
		if dt == hk.DT_HT and cot == "*":
			return h
		if dt == hk.DT_HT:
			return Doi()
		return None

	def get_doc(d):
		ghi["doc"] = d
		return Doi(d, name="TIN-1", insert=lambda **k: None)

	def gk(hh, chu, msg=None):
		ghi["msg"] = msg
		return "mid-1"

	va = [um.patch.object(frappe.db, "sql", lambda *a, **k: [], create=True), um.patch.object(frappe.db, "get_value", get_value, create=True),
		um.patch.object(frappe.db, "commit", lambda: None, create=True), um.patch.object(frappe.db, "exists", lambda *a, **k: False, create=True),
		um.patch.object(frappe.db, "set_value", lambda *a, **k: None, create=True), um.patch.object(frappe, "get_doc", get_doc),
		um.patch.object(frappe, "publish_realtime", lambda *a, **k: None, create=True), um.patch.object(hk, "cd", lambda: Doi()),
		um.patch.object(hk, "kiem_truoc_gui", lambda *a: ""), um.patch.object(hk, "_gui_kenh", gk),
		um.patch.object(hk, "_tinh_du_thao", lambda ht: None), um.patch.object(t, "cap_sau_gui", lambda *a, **k: {})]
	for v in va:
		v.start()
	try:
		kq = hk.gui_trong_khoa("HT-1", goi["chu"] if goi else "Chào", "Sales", "s@vd", "K:0", goi=goi)
	finally:
		for v in reversed(va):
			v.stop()
	return ghi["doc"], ghi["msg"], kq



@ca("v766 Codex #702: câu kèm đã tới, thẻ lỗi, Sales xoá câu kèm rồi gửi lại: thẻ vẫn có khoá riêng, không bị coi là đã gửi")
def _xoa_cau_kem_gui_lai():
	for kenh in ("facebook", "instagram", "whatsapp", "zalo"):
		kq1, g1 = _gui_mon(["M1", "M2"], kenh=kenh, hong=1, chu_kem="Dạ tiệm gửi ạ.")
		dung(kenh + ": lần đầu lỗi giữa chừng", str(kq1).startswith("LỖI"))
		kq2, g2 = _gui_mon(["M1", "M2"], kenh=kenh, chu_kem="")
		the2 = [x[3] for x in g2["gui"] if x[4] == "Thẻ món"]
		chua = [x[3] for x in g1["gui"] if x[4] == "Thẻ món" and x[3] not in g1["da_toi"]]
		dung(kenh + ": thẻ chưa tới lần đầu vẫn được gửi ở lần sau (khoá không trùng tin đã tới)",
			bool(chua) and all(k in the2 and k not in g1["da_toi"] for k in chua))
		dung(kenh + ": thẻ lần sau không dùng khoá của câu kèm đã tới", not (set(the2) & {x[3] for x in g1["gui"] if x[4] == "Chữ"}))

@ca("v766 gui_trong_khoa: tin thẻ ghi loại Thẻ món, dữ liệu thẻ, gửi đúng thân tin của kênh; tin chữ như cũ")
def _ghi():
	g = t.goi_the_mon("facebook", [M1], "")[0]
	d, msg, kq = _gui_trong_khoa("facebook", g)
	la("kết quả", kq["ok"], 1)
	la("loại", d["loai"], "Thẻ món")
	la("dữ liệu thẻ", json.loads(d["the_mon"]), g["the"])
	la("chữ lưu sổ", d["noi_dung"], g["chu"])
	la("thân tin đưa kênh", msg, g["msg"])
	d, msg, kq = _gui_trong_khoa("facebook", None)
	la("tin chữ: loại Chữ, không thẻ, kênh tự dựng tin chữ", (d["loai"], d["the_mon"], msg), ("Chữ", "", None))


def _gui_kenh(kenh, msg):
	from vagabond import hop_thu_khach as hk
	from vagabond import whatsapp, zalo_oa
	from vagabond import lib

	ghi = {}
	h = Doi(kenh=kenh, ma_khach_kenh="KH84900000001")
	va = [um.patch.object(hk, "_token_trang", lambda **k: "tok"),
		um.patch.object(hk, "_graph", lambda pt, d, tok, than=None, **k: ghi.update(than=than) or {"message_id": "m1"}),
		um.patch.object(zalo_oa, "_post", lambda d, than: ghi.update(than=than) or (True, "", {"data": {"message_id": "z1"}})),
		um.patch.object(whatsapp, "_goi", lambda pt, d, tok, than=None, **k: ghi.update(than=than) or (200, {"messages": [{"id": "w1"}]})),
		um.patch.object(lib, "cfg", lambda: Doi(wa_phone_id="123")), um.patch.object(lib, "key", lambda c, f: "tok")]
	for v in va:
		v.start()
	try:
		ma = hk._gui_kenh(h, "Chào", msg)
	finally:
		for v in reversed(va):
			v.stop()
	return ma, ghi.get("than")


@ca("v766 _gui_kenh: có thân tin của kênh thì gửi đúng thân đó, không có thì gửi chữ như cũ (cả bốn kênh)")
def _kenh():
	for kenh in ("facebook", "instagram"):
		msg = t.goi_the_mon(kenh, [M1], "")[0]["msg"]
		la(kenh + " thẻ", _gui_kenh(kenh, msg)[1]["message"], msg)
		la(kenh + " chữ", _gui_kenh(kenh, None)[1]["message"], {"text": "Chào"})
	msg = t.goi_the_mon("zalo", [M1], "")[0]["msg"]
	la("zalo thẻ", _gui_kenh("zalo", msg)[1]["message"], msg)
	la("zalo chữ", _gui_kenh("zalo", None)[1]["message"], {"text": "Chào"})
	msg = t.goi_the_mon("whatsapp", [M1], "")[0]["msg"]
	ma, than = _gui_kenh("whatsapp", msg)
	la("whatsapp thẻ", (ma, than["type"], than["interactive"], than["messaging_product"]), ("w1", "interactive", msg["interactive"], "whatsapp"))
	dung("whatsapp thẻ: không kèm tin chữ", "text" not in than)
	la("whatsapp chữ", _gui_kenh("whatsapp", None)[1]["text"], {"body": "Chào"})


@ca("v766 màn Gửi món chạy thật trong node: tick nhiều món, xem trước, gửi đúng mã và khoá, thẻ hiện lại trong khung chat")
def _man():
	tep = os.path.join(os.path.dirname(__file__), "hanh_vi", "gui_mon_766.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + (r.stderr or "")[-300:], r.returncode == 0)
	if r.returncode != 0:
		return
	kq = json.loads(r.stdout.strip().splitlines()[-1])
	for k, v in kq.items():
		la("màn: " + k, v, True)
