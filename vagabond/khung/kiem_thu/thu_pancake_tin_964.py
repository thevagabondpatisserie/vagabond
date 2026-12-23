"""v964 Chat tư vấn khách nhận tin Facebook, Instagram qua Pancake (anh Việt 22/12/2026), tầng khung.

Phép thuần (pancake_tin_thuan) theo khuôn dữ liệu trong tài liệu API Pancake, và lượt quét trên
máy chủ Pancake giả. Mã trang, mã khách, tên đều bịa."""

import time
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import pancake_tin_thuan as P  # noqa: E402

TRANG = "100000000000001"
IG = "igo_17800000000000001"
KHACH = "7000000000000001"


def _ht(ma=None, **k):
	return dict({"id": ma or TRANG + "_" + KHACH, "type": "INBOX", "updated_at": "2026-12-22T03:00:00", "from": {"id": KHACH, "name": "Khách Giả"}}, **k)


def _m(ma, chu="chào", luc="2026-12-22T03:00:00", tu=KHACH, **k):
	return dict({"id": ma, "type": "INBOX", "original_message": chu, "message": "<div>%s</div>" % chu, "from": {"id": tu}, "inserted_at": luc}, **k)


@ca("v964 nguồn tin: ô trống là Meta; chỉ Facebook, Instagram có Pancake; Zalo không bao giờ")
def _nguon():
	la("bảng", [P.qua_pancake(c, k) for c, k in (({}, "facebook"), ({"fb_nguon": "Pancake"}, "facebook"), ({"fb_nguon": "Pancake"}, "instagram"),
		({"ig_nguon": "Meta"}, "instagram"), ({"fb_nguon": "Pancake"}, "zalo"), (None, "facebook"))], [False, True, False, False, False, False])


@ca("v964 mã khách, mã trang cùng dạng với Meta gửi: đổi nguồn không đẻ hội thoại mới; khách không bao giờ là chính trang")
def _ma():
	la("ghép trang_khách", P.ma_khach({"id": TRANG + "_" + KHACH}, TRANG), KHACH)
	la("from là trang thì lấy mã hội thoại", P.ma_khach({"id": TRANG + "_" + KHACH, "from": {"id": TRANG}}, TRANG), KHACH)
	la("ưu tiên from_psid", P.ma_khach({"id": "x", "from_psid": KHACH, "from": {"id": "99"}}, TRANG), KHACH)
	la("instagram", (P.ma_kenh(IG), P.ma_khach({"id": "a", "from": {"id": "igo_555"}}, IG)), ("17800000000000001", "555"))
	la("không rõ khách", P.ma_khach({"id": TRANG, "from": {"id": TRANG}}, TRANG), "")


@ca("v964 giờ Pancake là UTC không ghi múi; có Z, +07:00 đọc đúng; hỏng là 0")
def _gio():
	la("bằng nhau", [P.giay_utc(x) for x in ("2026-12-22T03:00:00", "2026-12-22T03:00:00.000000", "2026-12-22 03:00:00", "2026-12-22T03:00:00Z", "2026-12-22T10:00:00+07:00", "2026-12-22T10:00:00+0700")],
		[P.giay_utc("2026-12-22T03:00:00")] * 6)
	la("đúng mốc", P.giay_utc("1970-01-02T00:00:00"), 86400)
	la("hỏng", [P.giay_utc(x) for x in (None, "", "hôm qua", "2026-13-40T00:00:00")], [0, 0, 0, 0])


@ca("v964 đọc tin Pancake: cũ trước; tin khách Vào, tin trang hay nhân viên Ra; bỏ bình luận, tin gỡ, tin trước lúc bật, dòng hệ thống; ảnh kèm chữ thành hai tin")
def _doc():
	ds = [
		_m("m6", "mới nhất", "2026-12-22T03:06:00"),
		_m("m5", "", "2026-12-22T03:05:00", attachments=[{"type": "system_message", "message": "đã gắn thẻ"}]),
		_m("m4", "xem ảnh", "2026-12-22T03:04:00", attachments=[{"type": "photo", "url": "https://anh.vi-du/1.jpg"}]),
		_m("m3", "trang trả lời", "2026-12-22T03:03:00", tu=TRANG),
		_m("m3b", "sales trả lời", "2026-12-22T03:03:30", **{"from": {"id": KHACH, "admin_id": "9"}}),
		_m("m2", "gỡ rồi", "2026-12-22T03:02:00", is_removed=True),
		_m("m1", "bình luận", "2026-12-22T03:01:00", type="COMMENT"),
		_m("m0", "cũ", "2026-12-21T03:00:00"),
	]
	ra = P.doc_tin("facebook", TRANG, _ht(ad_ids=["Q1"]), ds, P.giay_utc("2026-12-22T00:00:00"))
	la("mã, chiều, loại, chữ", [(x["ma_tin"], x["chieu"], x["loai"]) for x in ra], [("m3", "Ra", "Chữ"), ("m3b", "Ra", "Chữ"), ("m4", "Vào", "Chữ"),
		("m4#0", "Vào", t._loai_tep("photo")), ("m6", "Vào", "Chữ")])
	la("khuôn ghi_tin", (ra[-1]["kenh"], ra[-1]["ma_kenh"], ra[-1]["ma_khach"], ra[-1]["noi_dung"], ra[-1]["ten"], ra[-1]["quang_cao"]),
		("facebook", TRANG, KHACH, "mới nhất", "Khách Giả", "Q1"))
	la("đúng khuôn với tin Meta", sorted(ra[-1]), sorted(t._tin("facebook", TRANG, KHACH, "x", "Vào", 0, "", "Chữ", "")))


@ca("v964 chữ tin: không có bản gốc thì bỏ thẻ HTML, giữ xuống dòng, giải mã ký tự; không lẫn mã thẻ vào hội thoại")
def _chu():
	la("html", P.chu_tin({"message": "<div>Chào &amp; hỏi<br>giá</div>"}), "Chào & hỏi\ngiá")
	la("bản gốc", P.chu_tin({"message": "<b>a</b>", "original_message": " a < b "}), "a < b")


@ca("v964 lưu Kết nối kênh: nguồn chỉ Meta, Pancake; mã trang đúng dạng; mã truy cập dài được; chọn Pancake thiếu mã thì báo, khoá cũ còn thì qua")
def _luu():
	la("hợp lệ", t.kiem_ket_noi({"fb_nguon": "Pancake", "pc_fb_trang": " %s " % TRANG, "pc_ig_trang": IG, "pc_fb_ma": "a." + "b" * 900}),
		({"fb_nguon": "Pancake", "pc_fb_trang": TRANG, "pc_ig_trang": IG, "pc_fb_ma": "a." + "b" * 900}, []))
	la("mã trống là giữ mã cũ", t.kiem_ket_noi({"pc_fb_ma": ""}), ({}, []))
	for d in ({"fb_nguon": "Zalo"}, {"pc_fb_trang": "abc"}, {"pc_fb_ma": "a b"}, {"meta_app_secret": "x" * 201}):
		la("chặn %s" % list(d)[0], len(t.kiem_ket_noi(d)[1]), 1)
	du = {"fb_nguon": "Pancake", "pc_fb_trang": TRANG, "pc_fb_ma": "m"}
	la("đủ", P.kiem_nguon(du.get, {}), [])
	la("thiếu mã", len(P.kiem_nguon(dict(du, pc_fb_ma="").get, {})), 1)
	la("Meta không đòi", P.kiem_nguon({"fb_nguon": "Meta"}.get, {}), [])


@ca("v964 lỗi Pancake thành câu làm được; HTTP 200 mà success=false vẫn là lỗi; Gửi món qua Pancake là tin chữ kèm link, vai tin cố định")
def _loi():
	la("tốt", P.loi_pancake(200, {"success": True}), "")
	dung("200 mà hỏng", "abc" in P.loi_pancake(200, {"success": False, "message": "abc"}))
	dung("sai mã", "Mã truy cập trang" in P.loi_pancake(401, {}))
	dung("quá lượt", "một phút" in P.loi_pancake(429, {}))
	ra = P.goi_the_mon([{"ma": "M", "ten": "Bánh Giả", "gia": 100000, "anh": "", "mo_ta": "", "link": "https://web.vi-du/m"}], "Dạ gửi")
	la("vai", [x["vai"] for x in ra], ["chu", "mon:0"])
	dung("chữ có link, không có thẻ nút", ra[1]["msg"] == {"text": ra[1]["chu"]} and "https://web.vi-du/m" in ra[1]["chu"] and "Bánh Giả" in ra[1]["chu"])


class May:
	"""Máy chủ Pancake giả + sổ tin giả của lượt quét."""

	def __init__(self, ht, tin, hong=()):
		self.ht, self.tin, self.hong = ht, tin, set(hong)
		self.goi, self.ghi, self.o, self.bo = [], [], {}, {}

	def __call__(self, pt, duong, tok, params=None, than=None, phien="v1"):
		from vagabond import pancake_tin as pt_

		self.goi.append((duong, dict(params or {})))
		if duong.endswith("/conversations"):
			ds = sorted(self.ht, key=lambda h: h["updated_at"], reverse=True)
			cuoi = (params or {}).get("last_conversation_id")
			i = next((n + 1 for n, h in enumerate(ds) if h["id"] == cuoi), 0) if cuoi else 0
			return {"conversations": ds[i:i + P.TRANG_HT]}
		ma = duong.split("/")[3]
		if ma in self.hong:
			raise pt_.LoiPancakeTin("hỏng một hội thoại")
		i = (params or {}).get("current_count") or 0
		return {"messages": self.tin.get(ma, [])[i:i + P.TRANG_TIN]}


def _quet(may, c, tran=None, kenh="facebook", trang=TRANG):
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	ca_ = um.Mock(get_value=lambda k: may.bo.get(k), set_value=lambda k, v, **kw: may.bo.__setitem__(k, v))
	da = {x["ma_tin"] for x in may.ghi}
	hs_ = may.hs = []

	def ghi(tin, nguon="Meta"):
		if tin["ma_tin"] in da:
			return ""
		da.add(tin["ma_tin"])
		may.ghi.append(tin)
		return "T"
	db = um.Mock(get_value=lambda *a, **k: "HT", sql=lambda *a: [])
	with um.patch.object(pt, "_goi", may), um.patch.object(pt, "_khai", lambda c_, k: (trang, "tok")), \
			um.patch.object(pt, "_ghi_ho_so", lambda H_, ten, hs: hs_.append(hs)), \
			um.patch.object(pt, "_ghi_o", lambda o, v: (may.o.__setitem__(o, v), c.__setitem__(o, v))), \
			um.patch.object(H, "ghi_tin", ghi), um.patch.object(pt.frappe, "db", db, create=True), \
			um.patch.object(pt.frappe, "cache", lambda: ca_, create=True), um.patch.object(pt.frappe, "log_error", lambda **k: None, create=True):
		return pt._quet_kenh(c, kenh, time.monotonic() + 20)


def _iso(giay):
	import datetime as dt

	return dt.datetime.fromtimestamp(giay, dt.timezone.utc).replace(tzinfo=None).isoformat()


@ca("v964 lượt quét: hơn 60 hội thoại và hội thoại hơn 30 tin đều đọc hết; chạy lại không ghi đôi, không gọi lại hội thoại không đổi; mốc tiến")
def _quet_nhieu():
	bay = int(time.time())
	ht = [_ht("c%03d" % i, updated_at=_iso(bay - 100 + i // 2), **{"from": {"id": "k%03d" % i, "name": "K"}}) for i in range(75)]
	tin = {h["id"]: [_m(h["id"] + "-1", luc=h["updated_at"], tu=h["from"]["id"])] for h in ht}
	tin["c000"] = [_m("d%02d" % i, luc=_iso(bay - 60 - i), tu="k000") for i in range(40)]
	may, c = May(ht, tin), Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 300})
	la("tin mới", _quet(may, c), 74 + 40)
	dung("mốc tiến", may.o["pc_fb_moc"] >= bay)
	truoc = len(may.goi)
	la("lượt sau", _quet(may, c), 0)
	la("chỉ hỏi danh sách", len([g for g in may.goi[truoc:] if "messages" in g[0]]), 0)


@ca("v964 Codex #948: 601 hội thoại một lượt và hội thoại 301 tin đều đọc đủ, không bỏ phần cũ nhất rồi dời mốc")
def _quet_rat_nhieu():
	bay = int(time.time())
	ht = [_ht("c%03d" % i, updated_at=_iso(bay - 700 + i), **{"from": {"id": "k%03d" % i}}) for i in range(601)]
	tin = {h["id"]: [_m(h["id"] + "-1", luc=h["updated_at"], tu=h["from"]["id"])] for h in ht}
	may = May(ht, tin)
	la("601 hội thoại", (_quet(may, Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 800})), "c000-1" in {x["ma_tin"] for x in may.ghi}), (601, True))
	may = May([ht[0]], {"c000": [_m("d%03d" % i, luc=_iso(bay - 60 - i), tu="k000") for i in range(301)]})
	la("301 tin", _quet(may, Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 800})), 301)


@ca("v964 Codex #948 (cùng loại): hết giờ giữa lượt thì mốc đứng yên, lượt sau đọc nốt cả tin cũ của hội thoại chưa tới lượt")
def _het_gio():
	from vagabond import pancake_tin as pt

	bay = int(time.time())
	ht = [_ht("c1", updated_at=_iso(bay - 100), **{"from": {"id": "k1"}}), _ht("c2", updated_at=_iso(bay - 10), **{"from": {"id": "k2"}})]
	tin = {"c1": [_m("c1-1", luc=_iso(bay - 100), tu="k1")], "c2": [_m("c2-2", luc=_iso(bay - 10), tu="k2"), _m("c2-1", luc=_iso(bay - 800), tu="k2")]}
	may, c = May(ht, tin), Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 850})
	gio = [0]
	goc = may.__call__

	def goi(pt_, duong, *a, **k):
		if "/c1/" in duong:
			gio[0] = 1000
		return goc(pt_, duong, *a, **k)
	with um.patch.object(pt.time, "monotonic", lambda: gio[0]):
		may2 = lambda *a, **k: goi(*a, **k)  # noqa: E731
		may2.bo, may2.ghi, may2.o = may.bo, may.ghi, may.o
		la("lượt một", (_quet(may2, c), "pc_fb_moc" in may.o), (1, False))
	la("lượt hai", (_quet(may, c), sorted(x["ma_tin"] for x in may.ghi)), (2, ["c1-1", "c2-1", "c2-2"]))
	may3 = May(ht, tin)
	with um.patch.object(pt.time, "monotonic", um.Mock(side_effect=[0, 0] + [999] * 9)):
		nem("lật danh sách quá giờ thì báo, không coi là đủ", lambda: _quet(may3, Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 850})), pt.LoiPancakeTin)


@ca("v964 lượt quét: một hội thoại hỏng không chặn hội thoại khác, mốc đứng lại để đọc bù; ba hội thoại hỏng liền thì dừng và báo")
def _quet_hong():
	from vagabond import pancake_tin as pt

	bay = int(time.time())
	ht = [_ht("c%d" % i, updated_at=_iso(bay - 50 + i), **{"from": {"id": "k%d" % i}}) for i in range(5)]
	tin = {h["id"]: [_m(h["id"] + "-1", luc=h["updated_at"], tu=h["from"]["id"])] for h in ht}
	may, c = May(ht, tin, hong=["c1"]), Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 200})
	la("bốn hội thoại còn lại", _quet(may, c), 4)
	dung("mốc không vượt hội thoại hỏng", may.o.get("pc_fb_moc", 0) < bay - 49)
	may.hong = set()
	la("đọc bù", (_quet(may, c), sorted(x["ma_tin"] for x in may.ghi)), (1, ["c%d-1" % i for i in range(5)]))
	may2 = May(ht, tin, hong=["c0", "c1", "c2"])
	nem("ba lần liền", lambda: _quet(may2, Doi({"pc_fb_tu": bay - 1000, "pc_fb_moc": bay - 200})))
	dung("lớp lỗi", issubclass(pt.LoiMang, pt.LoiPancakeTin))


@ca("v964 lần đầu bật: chỉ nhận từ lúc bật, không đổ lịch sử cũ thành tin mới")
def _lan_dau():
	bay = int(time.time())
	may = May([_ht("c1", updated_at=_iso(bay - 5))], {"c1": [_m("cu", luc=_iso(bay - 5))]})
	la("không tin", (_quet(may, Doi({})), may.o["pc_fb_tu"] >= bay), (0, True))


@ca("v964 một tin chỉ vào từ nguồn đang chọn: chọn Pancake thì sự kiện Meta bị bỏ và ngược lại; gửi trả lời đi đúng đường")
def _mot_nguon():
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	tin = t._tin("facebook", TRANG, KHACH, "x", "Vào", 0, "a", "Chữ", "")
	with um.patch.object(H, "nhan_bat", lambda *a: True), um.patch.object(H, "_hoi_thoai_cua", side_effect=RuntimeError("đã qua cửa")), \
			um.patch.object(H.frappe, "db", um.Mock(exists=lambda *a, **k: None, get_value=lambda *a, **k: None, sql=lambda *a, **k: []), create=True):
		for nguon_cd, nguon_tin, vao in (("Pancake", "Meta", 0), ("Pancake", "Pancake", 1), ("Meta", "Pancake", 0), ("Meta", "Meta", 1)):
			with um.patch.object(H, "cd", lambda: Doi({"bat": 1, "fb_nguon": nguon_cd})):
				try:
					ra = H.ghi_tin(tin, nguon_tin)
				except RuntimeError:
					ra = "vào"
			la("%s nhận từ %s" % (nguon_cd, nguon_tin), ra, "vào" if vao else "")
	h = Doi({"kenh": "facebook", "ma_khach_kenh": KHACH, "pc_hoi_thoai": "C9"})
	with um.patch.object(H, "cd", lambda: Doi({"fb_nguon": "Pancake"})), um.patch.object(pt, "_khai", lambda c, k: (TRANG, "tok")), \
			um.patch.object(pt, "_goi", lambda pt_, duong, tok, params=None, than=None, phien="v1": {"id": duong + "|" + than["message"], "success": True}):
		la("gửi", H._gui_kenh(h, "chào", None), "pages/%s/conversations/C9/messages|chào" % TRANG)
	with um.patch.object(H, "cd", lambda: Doi({"fb_nguon": "Pancake"})), um.patch.object(pt, "_khai", lambda c, k: (TRANG, "tok")), \
			um.patch.object(pt, "_goi", side_effect=pt.LoiMang("đứt")):
		try:
			H._gui_kenh(h, "chào", None)
			ten = ""
		except Exception as e:
			ten = type(e).__name__
		la("mất phản hồi thì báo chưa rõ, không bảo gửi lại", ten, "LoiChuaRo")
