# -*- coding: utf-8 -*-
"""v1372 không để mất, không để sót tin khách: mỗi tin một giao dịch, đọc lại tin từ kênh để ghi bù, khách đã đọc mà chưa ai trả lời về lại
Chưa trả lời, chuông nhắc lại. Dữ liệu giả. Bảng thật: kiem_that/thu_khong_sot_tin_1372.py."""

import datetime as dt
import json
import random
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _tin_vao

from vagabond import chuong_chat as C
from vagabond import doi_chieu_tin as D
from vagabond import hop_thu_thuan as t
from vagabond import khach_bo_quen as Q

MA, K = "PAGE1", "U1"
UTC = dt.timezone.utc


def _gio(phut):
	"""Giờ kiểu Meta, phut phút trước BAY_GIO (giờ site là giờ VN)."""
	return (BAY_GIO - dt.timedelta(minutes=phut, hours=7)).replace(tzinfo=UTC).strftime("%Y-%m-%dT%H:%M:%S+0000")


def _m(ma, phut, chu="", tu=K, **k):
	return dict({"id": ma, "created_time": _gio(phut), "from": {"id": tu}, "message": chu}, **k)


def _chat(tin, khach=K, minh=MA, luc=None):
	return {"id": "t_" + khach, "updated_time": luc or tin[0]["created_time"], "participants": {"data": [{"id": khach, "name": "Khách Giả"}, {"id": minh}]},
		"messages": {"data": tin}}


def _doc(nen, m):
	g = D.goi_webhook(nen, MA, K, m)
	return [(x["chieu"], x["loai"], x["noi_dung"], x["tep"], x["ma_tin"], x["trich"].get("chu")) for x in t.doc_meta(g)] if g else None


@ca("v1372 tin đọc lại từ Meta ra đúng như webhook: chữ, trả lời story, nhắc tiệm trong story, ảnh, nhãn dán, tin chia sẻ, tin không đọc được; thẻ rỗng của trang thì bỏ")
def _hinh():
	from vagabond.trich_tin import CHU_STORY

	la("chữ", _doc("facebook", _m("a", 9, "Còn bánh không")), [("Vào", "Chữ", "Còn bánh không", "", "a", None)])
	la("trang trả lời", _doc("facebook", _m("a", 9, "Dạ còn ạ", tu=MA)), [("Ra", "Chữ", "Dạ còn ạ", "", "a", None)])
	la("trả lời story", _doc("instagram", _m("a", 9, "Bánh này giá sao", story={"reply_to": {"link": "https://vi-du.test/s", "id": "1"}})),
		[("Vào", "Chữ", "Bánh này giá sao", "", "a", CHU_STORY)])
	la("nhắc tiệm trong story", _doc("instagram", _m("a", 9, story={"mention": {"link": "https://vi-du.test/s", "id": "1"}})),
		[("Vào", "Khác", "[Tin khác]", "https://vi-du.test/s", "a", None)])
	la("chữ kèm ảnh", _doc("facebook", _m("a", 9, "Mẫu này", attachments={"data": [{"mime_type": "image/jpeg", "image_data": {"url": "https://vi-du.test/1"}}]})),
		[("Vào", "Chữ", "Mẫu này", "", "a", None), ("Vào", "Ảnh", "[Ảnh]", "https://vi-du.test/1", "a#0", None)])
	la("tin thoại", _doc("instagram", _m("a", 9, attachments={"data": [{"mime_type": "audio/mp4", "file_url": "https://vi-du.test/v"}]})),
		[("Vào", "Tệp", "[Tệp đính kèm]", "https://vi-du.test/v", "a", None)])
	la("nhãn dán", _doc("facebook", _m("a", 9, sticker="https://vi-du.test/n"))[0][1:3], ("Nhãn dán", "[Nhãn dán]"))
	la("bài chia sẻ", _doc("instagram", _m("a", 9, shares={"data": [{"link": "https://vi-du.test/p"}]}))[0][1:4], ("Khác", "[Tin khác]", "https://vi-du.test/p"))
	la("link trong câu không đẻ thêm tin", len(_doc("facebook", _m("a", 9, "xem https://vi-du.test", shares={"data": [{"link": "https://vi-du.test"}]}))), 1)
	la("khách gửi tin không đọc được vẫn hiện", _doc("facebook", _m("a", 9))[0][2], D.CHU_KHONG_DOC)
	la("thẻ rỗng của trang", _doc("facebook", _m("a", 9, tu=MA)), None)


@ca("v1372 nhận đúng khách trong cuộc chat, kể cả khi Instagram dùng mã khác cho tiệm; không chắc thì không đoán")
def _khach():
	hai = [_chat([_m("a", 9)], "U1", "IGKHAC"), _chat([_m("b", 9)], "U2", "IGKHAC")]
	minh = D.ma_cua_minh(hai, MA)
	la("hai cuộc", [D.khach_cua(x, minh) for x in hai], ["U1", "U2"])
	la("một cuộc, mã lạ", D.khach_cua(hai[0], D.ma_cua_minh(hai[:1], MA)), "")
	la("mã thường", D.khach_cua(_chat([_m("a", 9)]), {MA}), "U1")


class _KhoLoc(Kho):
	"""Kho giả đọc thêm được bộ lọc dạng danh sách."""

	@staticmethod
	def _khop(r, loc):
		if not isinstance(loc, list):
			return Kho._khop(r, loc)
		ss = {"=": lambda a, b: a == b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "not in": lambda a, b: a not in b}
		return all(ss[op](r.get(o), v) for o, op, v in loc)


def _chay(cac_chat, truoc=(), gio=D.GIO_GAN, trang=None, cd=CD_BAT, them=None, zalo=None):
	"""Webhook ghi `truoc`, rồi máy đọc lại cac_chat. Trả (kết quả, hội thoại, tin, kho, tham số từng lần gọi)."""
	kho, goi = _KhoLoc(cd), []
	kho.bao = []

	def graph(pp, duong, *, kenh, params):
		goi.append(params)
		if duong.endswith("/messages"):
			return them(duong, params, hk)
		if params.get("folder"):
			raise hk.LoiGui("không có mục này")
		return trang(params, hk) if trang else {"data": cac_chat}

	def doc_zalo(duong, params, goc=None):
		p = json.loads(params["data"])
		goi.append((duong, p))
		ds = zalo["gan"] if duong == "listrecentchat" else zalo["cuoc"][str(p["user_id"])]
		if isinstance(ds, Exception):
			raise ds
		ds = ds[p["offset"]:p["offset"] + p["count"]]
		return (False, ds[0], {}) if ds and isinstance(ds[0], str) else (True, "", {"data": ds})

	kenh_thu, ma_thu = ("zalo", "OA") if zalo else ("facebook", MA)
	with Moi(kho) as hk:
		for x in truoc:
			hk.ghi_tin(x)
		with patch.object(hk, "_graph_trang", graph), patch.object(hk, "_zalo_get", doc_zalo), patch.object(D, "_bao", lambda a, b: kho.bao.append(a)), patch.object(D, "now_datetime", lambda: BAY_GIO), \
				patch.object(D, "_ms_site", lambda H, d: int((d - dt.timedelta(hours=7)).replace(tzinfo=UTC).timestamp() * 1000)), \
				patch.object(D, "_tu_luc", lambda H, kenh, g: (ma_thu, BAY_GIO - dt.timedelta(hours=g)) if kenh == kenh_thu else ("", None)), \
				patch.object(D, "add_to_date", lambda d, **k: d + dt.timedelta(**k)):
			ra = D.chay(gio)
	return ra, list(kho.bang["Vagabond Hoi Thoai"].values()), list(kho.bang["Vagabond Tin Nhan"].values()), kho, goi


@ca("v1372 webhook rớt: máy đọc lại thì khách vào Chưa trả lời đúng giờ khách nhắn; tin mới dưới 1 phút để webhook ghi; đọc lần nữa không ghi hai lần")
def _bu():
	tin = [_m("moi", 0.5, "vừa nhắn"), _m("a", 20, "Cho hỏi bánh sinh nhật")]
	ra, ht, ds, kho, _ = _chay([_chat(tin)])
	la("bù một tin", ra["facebook"], 1)
	la("khách chờ", (ht[0]["cho_tra_loi"], ht[0]["so_chua_doc"], ht[0]["khach_nhan_cuoi"]), (1, 1, BAY_GIO - dt.timedelta(minutes=20)))
	la("nội dung", [x["noi_dung"] for x in ds], ["Cho hỏi bánh sinh nhật"])
	_, _, ds, _, _ = _chay([_chat(tin[1:])], [_tin_vao("a", "Cho hỏi bánh sinh nhật")])
	la("webhook đã ghi", len(ds), 1)
	_, _, ds, _, _ = _chay([_chat([_m("ma-khac", 1.1, "Cho hỏi bánh sinh nhật")])], [_tin_vao("a", "Cho hỏi bánh sinh nhật")])
	la("hai đường hai mã, cùng chữ cùng lúc: vẫn một tin", len(ds), 1)
	_, _, ds, _, _ = _chay([_chat([_m("ma-khac", 1.1, "Đổi sang 2 bánh")])], [_tin_vao("a", "Cho hỏi bánh sinh nhật")])
	la("khác chữ thì là tin khác", len(ds), 2)
	_, _, ds, _, _ = _chay([_chat([_m("k2", 0, "Cho hỏi bánh sinh nhật", created_time=_gio(1.05)), _m("k1", 1.1, "Cho hỏi bánh sinh nhật")])], [_tin_vao("a", "Cho hỏi bánh sinh nhật")])
	la("một dòng trong sổ chỉ khớp một tin", len(ds), 2)


@ca("v1372 đọc lại thấy tiệm đã trả lời trên trang thì khách không bị kéo về Chưa trả lời; mất riêng phần chữ của tin có ảnh thì bù phần chữ")
def _da_dap():
	_, ht, ds, _, _ = _chay([_chat([_m("b", 10, "Dạ còn ạ", tu=MA), _m("a", 20, "Còn bánh không")])])
	la("ghi đủ hai tin, hết chờ", (len(ds), ht[0]["cho_tra_loi"]), (2, 0))
	anh = {"data": [{"mime_type": "image/jpeg", "image_data": {"url": "https://vi-du.test/1"}}]}
	dau = t._tin("facebook", MA, K, "a#0", "Vào", D.ms(_gio(20)), "[Ảnh]", "Ảnh", "https://vi-du.test/1")
	_, _, ds, _, _ = _chay([_chat([_m("a", 20, "Giao 5 giờ nhé", attachments=anh)])], [dau])
	la("bù phần chữ, ảnh không lặp", sorted(x["noi_dung"] for x in ds), ["Giao 5 giờ nhé", "[Ảnh]"])
	dau = t._tin("facebook", MA, K, "a", "Vào", D.ms(_gio(20)), "[Tin khác]", "Khác")
	_, _, ds, _, _ = _chay([_chat([_m("a", 20, attachments={"data": [{"mime_type": "image/jpeg", "image_data": {"url": "u"}}]})])], [dau])
	la("kênh gọi tên tệp khác nhau: không bày hai lần", len(ds), 1)


@ca("v1372 tin nhiều ảnh mới ghi được một phần: đọc lại bù đúng phần thiếu, đủ rồi thì không thêm; tệp không mở được và tin của tiệm thì thôi")
def _mot_phan():
	anh = lambda *u: {"data": [{"mime_type": "image/jpeg", "image_data": {"url": x}} for x in u]}
	dau = lambda ma, loai="Ảnh", chieu="Vào": t._tin("facebook", MA, K, ma, chieu, D.ms(_gio(20)), "Mẫu này" if loai == "Chữ" else "[Ảnh]", loai, "" if loai == "Chữ" else "cũ")
	f = lambda m, truoc: sorted(x["tep"] or x["noi_dung"] for x in _chay([_chat([m])], truoc)[2])
	m = _m("a", 20, "Mẫu này", attachments=anh("u0", "u1"))
	chu = dau("a", "Chữ")
	la("thiếu ảnh đầu", f(m, [chu, dau("a#1")]), ["Mẫu này", "cũ", "u0"])
	la("thiếu ảnh sau", f(m, [chu, dau("a#0")]), ["Mẫu này", "cũ", "u1"])
	la("chỉ có chữ", f(m, [chu]), ["Mẫu này", "u0", "u1"])
	la("đủ", f(m, [chu, dau("a#0"), dau("a#1")]), ["Mẫu này", "cũ", "cũ"])
	nam = ["u%d" % i for i in range(6)]
	la("sáu ảnh không chữ, mất ảnh đầu", f(_m("a", 20, attachments=anh(*nam)), [dau("a#%d" % i) for i in range(1, 6)]), ["cũ"] * 5 + ["u0"])
	la("sáu ảnh đã đủ", f(_m("a", 20, attachments=anh(*nam)), [dau("a")] + [dau("a#%d" % i) for i in range(1, 6)]), ["cũ"] * 6)
	la("link trong câu không đẻ thêm dòng", f(_m("a", 20, "Mẫu này", attachments={"data": [{"id": "1"}]}), [chu]), ["Mẫu này"])
	la("kênh đánh số lệch, đã đủ", f(_m("a", 20, attachments=anh("u0")), [dau("a#0")]), ["cũ"])
	la("kênh đánh số lệch, thiếu ảnh sau thì bù đúng ảnh sau", f(_m("a", 20, attachments=anh("u0", "u1")), [dau("a#0")]), ["cũ", "u1"])
	la("thiếu ảnh đầu, tin không chữ", f(_m("a", 20, attachments=anh("u0", "u1")), [dau("a#1")]), ["cũ", "u0"])
	la("nơi khác ghi cả tin thành một tệp lạ ở giữa", f(_m("a", 20, attachments=anh("u0")), [dau("a#1")]), ["cũ"])
	la("không rõ thiếu ảnh nào thì cũng chỉ bù đủ số", len(f(_m("a", 20, attachments=anh("u0", "u1")), [dau("a#2")])), 2)
	la("chưa có phần nào thì tệp không mở được vẫn vào", f(_m("a", 20, attachments={"data": [{"id": "1"}]}), []), ["[Tin khác]"])
	la("tin của tiệm", f(_m("a", 20, "Mẫu này", tu=MA, attachments=anh("u0")), [dau("a", "Chữ", "Ra")]), ["Mẫu này"])
	la("nhắc tiệm trong story kèm tệp: một dòng", len(_doc("instagram", _m("a", 9, story={"mention": {"link": "s"}}, attachments=anh("u0")))), 1)


@ca("v1372 khách hỏi lại đúng câu cũ, gửi hai ảnh liền nhau: là tin mới, không coi là trùng; hai ảnh một tin thì đủ hai ảnh")
def _lap_cau():
	truoc = [t._tin("facebook", MA, K, "a", "Vào", D.ms(_gio(10)), "Còn bánh không"), t._tin("facebook", MA, K, "b", "Ra", D.ms(_gio(9)), "Dạ còn ạ")]
	_, ht, ds, _, _ = _chay([_chat([_m("c", 8.5, "Còn bánh không"), _m("b", 9, "Dạ còn ạ", tu=MA), _m("a", 10, "Còn bánh không")])], truoc)
	la("câu hỏi lại vào sổ, khách chờ", (len(ds), ht[0]["cho_tra_loi"]), (3, 1))
	anh = lambda u: {"data": [{"mime_type": "image/jpeg", "image_data": {"url": u}}]}
	_, _, ds, _, _ = _chay([_chat([_m("d2", 9, attachments=anh("u2")), _m("d1", 10, attachments=anh("u1"))])])
	la("hai ảnh cách một phút", sorted(x["tep"] for x in ds), ["u1", "u2"])
	_, _, ds, _, _ = _chay([_chat([_m("e", 9, attachments={"data": anh("u1")["data"] + anh("u2")["data"]})])])
	la("một tin hai ảnh", sorted(x["tep"] for x in ds), ["u1", "u2"])


@ca("v1372 một cuộc chat hơn 20 tin trong khoảng xét: đọc tiếp tới mốc; kênh chặn giữa chừng thì giữ phần đã đọc và báo")
def _nhieu_tin():
	may = [_m("m%d" % i, 5 + i * 0.1, "câu tự động %d" % i, tu=MA) for i in range(20)]
	chat = _chat(may)
	chat["messages"]["paging"] = {"cursors": {"after": "s1"}, "next": "x"}
	hoi = []

	def them(duong, p, hk):
		hoi.append((duong, p["after"]))
		if p["after"] == "s1":
			return {"data": [_m("k1", 30, "Cho hỏi bánh sinh nhật")], "paging": {"cursors": {"after": "s2"}, "next": "x"}}
		return {"data": [_m("k0", 60 * 5, "tin trước mốc")], "paging": {"cursors": {"after": "s3"}, "next": "x"}}

	ra, _, ds, kho, _ = _chay([chat], them=them)
	la("bù câu khách ở trang sau, dừng ở mốc", (ra["facebook"], [x["noi_dung"] for x in ds if x["chieu"] == "Vào"], [b for _, b in hoi], kho.bao),
		(1, ["Cho hỏi bánh sinh nhật"], ["s1", "s2"], []))

	def chan(duong, p, hk):
		raise hk.LoiGui("chỉ cho đọc 20 tin")

	_, _, ds, kho, _ = _chay([chat], them=chan)
	la("giữ 20 tin, có báo", (len(ds), kho.bao), (20, ["doi_chieu_tin: có cuộc chat nhiều tin quá, kênh không cho đọc hết"]))
	la("lượt 26 giờ đọc dở thì không báo", _chay([chat], them=chan, gio=D.GIO_NGAY)[3].bao, [])


@ca("v1372 Zalo OA: tin cuối rỗng hay vừa tới vẫn đọc lịch sử cuộc chat; cuộc hơn 10 tin thì đọc tiếp; cuộc im từ trước mốc thì bỏ")
def _zalo_doc():
	g = lambda p: D.ms(_gio(p))
	v = lambda ma, p, chu="câu %s", k="U1": {"src": 1, "time": g(p), "type": "text", "message": chu, "message_id": ma, "from_id": k, "to_id": "OA"}
	r = lambda ma, p, chu="", k="U1": {"src": 0, "time": g(p), "type": "nosupport" if not chu else "text", "message": chu, "message_id": ma, "from_id": "OA", "to_id": k}
	cd = dict(CD_BAT, fb_nhan=0, zl_nhan=1)
	f = lambda gan, cuoc: _chay(None, cd=cd, zalo={"gan": gan, "cuoc": cuoc})
	ra, ht, ds, _, _ = f([r("z2", 10)], {"U1": [r("z2", 10), v("z1", 11, "Còn bánh không")]})
	la("tin cuối rỗng", (ra["zalo"], [x["noi_dung"] for x in ds], ht[0]["cho_tra_loi"]), (1, ["Còn bánh không"], 1))
	ra, _, ds, _, _ = f([v("z9", 0.3, "alo")], {"U1": [v("z9", 0.3, "alo"), v("z1", 11, "Còn bánh không")]})
	la("tin cuối vừa tới", (ra["zalo"], [x["noi_dung"] for x in ds]), (1, ["Còn bánh không"]))
	dai = [r("r%d" % i, 5 + i, "Dạ %d" % i) for i in range(12)] + [v("z1", 30, "Cho hỏi bánh")]
	ra, _, ds, _, goi = f([dai[0], v("cu", 60 * 30, "cũ", "U2")], {"U1": dai, "U2": []})
	la("hơn 10 tin", (ra["zalo"], len(ds)), (1, 13))
	la("cuộc im lâu không đọc", {p["user_id"] for d, p in goi if d == "conversation"}, {"U1"})
	do = [D.DOC_DO % t.TEN_KENH["zalo"]]
	hoi = [v("z%d" % i, 5 + i) for i in range(10)]
	ra, _, ds, kho, _ = f([v("y", 4, "alo", "U0"), hoi[0], v("x", 9, "Còn bánh không", "U2")], {"U0": ValueError("hỏng"), "U1": hoi + ["hết hạn"], "U2": [v("x", 9, "Còn bánh không", "U2")]})
	la("một cuộc hỏng, một cuộc đứt ở trang hai: giữ phần đã đọc, khách sau vẫn vào", (ra["zalo"], len(ds), kho.bao[:1]), (11, 11, do))
	gan = [v("g%d" % i, 5, "câu", "G%d" % i) for i in range(10)]
	ra, _, ds, kho, _ = f(gan + ["hết hạn"], {"G%d" % i: [gan[i]] for i in range(10)})
	la("danh sách đứt ở trang hai", (len(ds), kho.bao[:1]), (10, do))
	goi = f(gan[:6], {"G%d" % i: ValueError("hỏng") for i in range(6)})[4]
	la("Zalo hỏng hẳn: thử ba cuộc rồi nghỉ tới lượt sau", len([1 for d, _ in goi if d == "conversation"]), 3)
	_, _, ds, kho, _ = f(["hết hạn"], {})
	la("hỏng ngay từ đầu thì báo cả kênh", (ds, kho.bao), ([], ["doi_chieu_tin: không đọc lại được tin từ %s" % t.TEN_KENH["zalo"]]))


@ca("v1372 đọc hết các trang tới mốc; yêu cầu nặng thì đọc bản gọn; mục Tin nhắn chờ hỏng không chặn hộp thư chính; kênh tắt, kênh qua Pancake không đọc")
def _trang():
	def trang(p, hk):
		if p["limit"] != 5:
			raise hk.LoiGui("giảm lượng dữ liệu")
		i = int(p.get("after") or 0)
		tuoi = [30, 60, 90, 60 * 24 * 3][i]
		return {"data": [_chat([_m("m%d" % i, tuoi, "câu %d" % i, tu="K%d" % i)], "K%d" % i)], "paging": {"cursors": {"after": str(i + 1)}, "next": "x"}}

	ra, ht, _, kho, goi = _chay(None, trang=trang, gio=D.GIO_NGAY)
	la("ba khách trong 26 giờ", (ra["facebook"], len(ht)), (3, 3))
	la("mục phụ hỏng thì không báo động", kho.bao, [])
	la("hộp thư chính hỏng thì báo", _chay(None, trang=lambda p, hk: {}["hong"])[3].bao, ["doi_chieu_tin: không đọc lại được tin từ %s" % t.TEN_KENH["facebook"]])
	def dut(p, hk):
		if p.get("after"):
			raise hk.LoiGui("hết hạn")
		return {"data": [_chat([_m("d", 30, "Còn bánh không")])], "paging": {"cursors": {"after": "1"}, "next": "x"}}

	_, _, ds, kho, _ = _chay(None, trang=dut)
	la("danh sách đứt ở trang hai: giữ trang đầu, có báo", (len(ds), kho.bao), (1, [D.DOC_DO % t.TEN_KENH["facebook"]]))
	la("có thử hai mục phụ", [p["folder"] for p in goi if p.get("folder")][:1], ["pending"])
	dung("bản gọn bỏ ô riêng", "sticker" in goi[0]["fields"] and "sticker" not in goi[1]["fields"])
	la("lượt 10 phút không đọc mục phụ", [p for p in _chay([])[4] if p.get("folder")], [])
	la("kênh tắt", _chay([], cd=dict(CD_BAT, fb_nhan=0))[4], [])
	la("qua Pancake", _chay([], cd=dict(CD_BAT, fb_nguon="Pancake"))[4], [])
	la("thiếu updated_time", D.luc_chat({"messages": {"data": [_m("a", 20), _m("b", 30)]}}), D.ms(_gio(20)))


@ca("v1372 Zalo OA: đọc tin gần đây ra đúng chiều, đúng khách; tin khách không đọc được vẫn hiện, tin rỗng của tiệm thì bỏ")
def _zalo():
	x = {"src": 1, "time": 5, "type": "text", "message": "Còn bánh không", "message_id": "z1", "from_id": "U1", "to_id": "OA", "from_display_name": "Khách Giả"}
	f = lambda **k: D.tin_zalo(dict(x, **k), "OA")
	la("khách nhắn", [f()[o] for o in ("kenh", "ma_kenh", "ma_khach", "chieu", "noi_dung", "ten")], ["zalo", "OA", "U1", "Vào", "Còn bánh không", "Khách Giả"])
	r = f(src=0, from_id="OA", to_id="U1")
	la("tiệm nhắn", (r["chieu"], r["ma_khach"], r["ten"]), ("Ra", "U1", ""))
	la("ảnh", [f(type="photo", message="", url="https://vi-du.test/z")[o] for o in ("loai", "noi_dung", "tep")], ["Ảnh", "[Ảnh]", "https://vi-du.test/z"])
	la("không đọc được", f(type="nosupport", message="")["noi_dung"], D.CHU_KHONG_DOC)
	la("tiệm gửi rỗng, thiếu mã", (f(from_id="OA", to_id="U1", message=""), f(message_id="")), (None, None))


@ca("v1372 một gói ba tin, tin giữa lỗi mãi: hai tin kia vẫn vào sổ; lỗi giành khoá một lần thì ghi lại được")
def _tung_tin():
	kho = Kho(CD_BAT)
	with Moi(kho) as hk:
		goc, dem = hk.ghi_tin, {"n": 0}

		def hong(tin, nguon="Meta"):
			if tin["ma_tin"] == "m2":
				dem["n"] += 1
				raise ValueError("hỏng")
			if tin["ma_tin"] == "m3" and not dem.get("khoa"):
				dem["khoa"] = 1
				raise ValueError("giành khoá")
			return goc(tin, nguon)

		with patch.object(hk, "ghi_tin", hong), patch.object(hk.time, "sleep", lambda s: None), patch.object(hk.frappe, "log_error", lambda **k: dem.update(log=k["title"]), create=True):
			ra = [bool(hk.nhan_tin(_tin_vao(m, m))) for m in ("m1", "m2", "m3")]
	la("vào sổ", ra, [True, False, True])
	la("thử đủ lần, có để dấu", (dem["n"], dem["log"]), (hk.LAN_GHI, "Chat tư vấn khách: chưa ghi được một tin từ %s" % t.TEN_KENH["facebook"]))


@ca("v1372 cả ba cửa nhận (Meta, WhatsApp, Zalo OA) đều ghi từng tin riêng, không cửa nào gọi thẳng ghi_tin")
def _mot_cua():
	import inspect

	from vagabond import hop_thu_khach as hk

	for h in (hk.meta, hk.nhan_whatsapp, hk.nhan_zalo):
		ma = inspect.getsource(h)
		la(h.__name__, ("nhan_tin(tin)" in ma, "ghi_tin(tin)" in ma), (True, False))


@ca("v1372 câu nào thì khỏi nhắc: cảm ơn, ok, nhãn dán, báo sinh nhật; câu có dấu hỏi, số, ảnh, chữ lạ thì phải nhắc")
def _khoi_dap():
	f = lambda *c: Q.khong_can_dap([{"loai": "Chữ", "noi_dung": x} for x in c])
	la("khỏi nhắc", [f("Dạ cảm ơn shop nhiều ạ"), f("ok em", "👍"), f("Thank you so much!"), f("Vâng ạ"), f("🎂 Hôm nay là sinh nhật của Khách Giả"),
		Q.khong_can_dap([{"loai": "Nhãn dán", "noi_dung": "[Nhãn dán]"}])], [True] * 6)
	la("phải nhắc", [f("ok em", "Giao lúc 5 giờ"), f("Được không shop?"), f("ok?"), Q.khong_can_dap([{"loai": "Ảnh", "noi_dung": "ok"}]), f("0900 000 123"), f("giao thiếu"), f("Dạ cho chị đặt 2 bánh"),
		Q.khong_can_dap([{"loai": "Ảnh", "noi_dung": "[Ảnh]"}]), Q.khong_can_dap([{"loai": "Khác", "noi_dung": "[Tin khác]"}]), f("cancel")], [False] * 10)


@ca("v1372 chuông nhắc lại: khách cũ vẫn chờ thì 30 phút nhắc một lần, ngoài giờ không; Zalo riêng không nhắc lại")
def _chuong():
	g = lambda h, p: dt.datetime(2027, 1, 1, h, p)
	cu = [g(9, 0)]
	la("29 phút", C.nen_rung(cu, g(9, 31), g(10, 0))[0], False)
	la("30 phút", C.nen_rung(cu, g(9, 30), g(10, 0)), (True, 1, 60))
	la("22 giờ", C.nen_rung(cu, g(21, 0), g(22, 0))[0], False)
	la("Zalo riêng", C.nen_rung(cu, g(9, 3), g(10, 0), nhac_lai=False)[0], False)
	la("hết khách chờ", C.nen_rung([], g(9, 0), g(10, 0))[0], False)


@ca("v1372 bốn lịch đã đăng ký và hàm có thật")
def _lich():
	from vagabond import hooks

	cron = hooks.scheduler_events["cron"]
	for gio, h in (("*/10 * * * *", "doi_chieu_tin.quet"), ("27 * * * *", "doi_chieu_tin.quet_ngay"), ("25 6 * * *", "doi_chieu_tin.quet_tuan"), ("*/5 * * * *", "khach_bo_quen.quet")):
		dung(h, "vagabond." + h in cron[gio] and callable(getattr({"doi_chieu_tin": D, "khach_bo_quen": Q}[h.split(".")[0]], h.split(".")[1])))


def _pha(hat):
	"""Một cuộc chat ngẫu nhiên (khách, tiệm đáp, máy của trang đáp trong 3 giây), webhook rơi khoảng một phần ba, có tin tới hai lần, tới lộn thứ tự, khách hay lặp đúng câu cũ,
	rồi máy đọc lại từ kênh. Trả (mất hay lặp tin khách, sót khách, nhắc thừa)."""
	r, phut, ev = random.Random(hat), 118.0, []
	for i in range(r.randint(1, 7)):
		phut -= r.choice([0.05, 0.5, 3, 9])
		kieu = r.choice("KKKST")
		if kieu == "K":
			ev.append(("K", phut, r.choice(["Còn bánh không", "alo", "khách %d" % i])))
		elif kieu == "S":
			phut -= 0.3
			ev.append(("S", phut, "tiệm đáp %d" % i))
		elif ev and ev[-1][0] == "K":
			phut = ev[-1][1] - 0.05
			ev.append(("T", phut, r.choice(["", "Cảm ơn bạn đã liên hệ %d" % i])))
	tin = [t._tin("facebook", MA, K, "m%d" % i, "Vào" if k == "K" else "Ra", D.ms(_gio(p)), c) for i, (k, p, c) in enumerate(ev)]
	den = [x for x in tin if r.random() > 0.35]
	den += [x for x in den if r.random() < 0.3]
	r.shuffle(den)
	chat = [_chat([_m("m%d" % i, p, c, tu=K if k == "K" else MA) for i, (k, p, c) in reversed(list(enumerate(ev)))])] if ev else []
	_, ht, ds, _, _ = _chay(chat, den)
	nguoi = [k for k, _p, _c in ev if k != "T"]
	mong, co = int(bool(nguoi) and nguoi[-1] == "K"), int((ht[0].get("cho_tra_loi") or 0) if ht else 0)
	lech = sorted(x["noi_dung"] for x in ds if x["chieu"] == "Vào") != sorted(c for k, _p, c in ev if k == "K")
	return lech, mong and not co, co and not mong


@ca("v1372 thử phá: 300 cuộc chat ngẫu nhiên, tin rơi, tới hai lần, tới lộn thứ tự: không mất, không lặp, không sót khách, không nhắc thừa")
def _thu_pha():
	la("mất hay lặp, sót, nhắc thừa", [sum(bool(x) for x in c) for c in zip(*(_pha(h) for h in range(300)))], [0, 0, 0])
