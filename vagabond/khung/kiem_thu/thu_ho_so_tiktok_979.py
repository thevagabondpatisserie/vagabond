"""v979 (anh Việt 23/12/2026): tên, ảnh, giới tính, ngày sinh khách lấy từ Pancake; nhận tin TikTok
qua Pancake. Mã trang, mã khách, tên đều bịa."""

import time
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem
from vagabond.khung.kiem_thu.thu_pancake_tin_964 import IG, KHACH, TRANG, May, _ht, _iso, _m, _quet

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import pancake_tin_thuan as P  # noqa: E402

TT = "ttm_-0001AbCd-EfGh_giaGIA"
KTT = "ttm_AbCd1234giaGIA" + "x" * 70 + "=="


@ca("v979 hồ sơ khách: tên, ảnh, giới tính, ngày sinh từ lời trả Pancake; thiếu thì rỗng, dữ liệu lạ không làm hỏng lượt đọc tin")
def _ho_so():
	goi = {"gender": "female", "birthday": {"date": 5, "month": 3, "year": 0}, "customers": [{"fb_id": "999", "name": "Người Khác"}, {"fb_id": KHACH, "name": " Khách Giả "}]}
	hs = P.ho_so(_ht(), goi, TRANG)
	la("đủ", hs, {"ten": "Khách Giả", "anh": P.GOC_ANH % (TRANG, KHACH), "gioi_tinh": "Nữ", "ngay_sinh": "05/03"})
	la("hội thoại cũ chỉ có mã khách", P.ho_so(None, goi, TRANG, KHACH)["ten"], "Khách Giả")
	la("tên ở conv_from", P.ho_so(None, {"conv_from": {"id": KHACH, "name": "Khách Hai"}}, TRANG, KHACH)["ten"], "Khách Hai")
	la("conv_from là trang thì không lấy tên trang", P.ho_so(None, {"conv_from": {"id": TRANG, "name": "Tiệm Giả"}}, TRANG, KHACH)["ten"], "")
	la("không lấy tên người khác", P.ho_so(None, {"customers": [{"fb_id": "999", "name": "Người Khác"}]}, TRANG, KHACH)["ten"], "")
	la("giới tính ở personal_info", P.ho_so(None, {"customers": [{"fb_id": KHACH, "personal_info": {"gender": "male"}}]}, TRANG, KHACH)["gioi_tinh"], "Nam")
	for xau in (None, [], "x", {"customers": None, "gender": 3, "birthday": "hôm qua"}, {"customers": ["x", None, {"fb_id": KHACH, "personal_info": "x"}], "birthday": {"date": "a"}, "conv_from": 1}):
		la("lạ %s" % str(xau)[:20], {k: v for k, v in P.ho_so(None, xau, TRANG, KHACH).items() if k != "anh"}, {"ten": "", "gioi_tinh": "", "ngay_sinh": ""})
	la("không rõ khách", P.ho_so({"id": TRANG}, goi, TRANG), {})


@ca("v979 ngày sinh: 0 là chưa khai; có ngày tháng không có năm vẫn giữ; 29/02 không bị bỏ; ngày không có thật thì rỗng")
def _ngay_sinh():
	la("bảng", [P._ngay_sinh(x) for x in ({"date": 0, "month": 0, "year": 0}, {"date": 29, "month": 2, "year": 0}, {"date": 9, "month": 12, "year": 1990}, "1988-07-01", "0000-07-01",
		"1988-00-00", {"date": 31, "month": 2, "year": 1990}, None, "", {"date": 1, "month": 1, "year": 3000}, {"date": 1, "month": 1, "year": 12})],
		["", "29/02", "09/12/1990", "01/07/1988", "01/07", "", "", "", "", "01/01", "01/01"])


@ca("v979 TikTok: luôn qua Pancake, mã trang ttm_ riêng dạng; mã khách, chiều tin, video chia sẻ đọc đúng")
def _tiktok():
	la("nguồn", [P.qua_pancake(c, "tiktok") for c in (None, {}, {"fb_nguon": "Meta"})], [True] * 3)
	la("mã trang giữ nguyên", P.ma_kenh(TT), TT)
	ht = {"id": TT + "_hoithoai", "type": "INBOX", "from": {"id": KTT, "name": "Khách Tóp"}, "customers": [{"fb_id": KTT, "name": "Khách Tóp"}], "from_psid": None}
	la("mã khách", (P.ma_khach(ht, TT), P.ten_khach(ht, TT)), (KTT, "Khách Tóp"))
	ra = P.doc_tin("tiktok", TT, ht, [_m("a", "chào", tu=KTT), _m("b", "tiệm chào", tu=TT, luc="2026-12-22T03:01:00"),
		_m("c", "", tu=KTT, luc="2026-12-22T03:02:00", attachments=[{"type": "embed_ttm_video", "video_data": {"url": "https://v.vi-du/1"}}])], 0)
	la("tin", [(x["ma_tin"], x["chieu"], x["loai"], x["tep"]) for x in ra], [("a", "Vào", "Chữ", ""), ("b", "Ra", "Chữ", ""), ("c", "Vào", "Tệp", "https://v.vi-du/1")])
	dung("ảnh mang đủ mã trang và mã khách", P.anh_khach(TT, KTT) == P.GOC_ANH % (TT, KTT))
	la("giờ nhắn", (t.cua_so("tiktok", 1000, 1000 + 47 * 3600)["mo"], t.cua_so("tiktok", 1000, 1000 + 48 * 3600)["mo"]), (1, 0))


@ca("v979 khoá hội thoại: kênh cũ giữ nguyên dạng để không đẻ hội thoại mới; TikTok vừa 140 ký tự, hai mã chỉ khác hoa thường là hai khách")
def _khoa():
	la("facebook", t.khoa_hoi_thoai("facebook", TRANG, KHACH), "facebook:%s:%s" % (TRANG, KHACH))
	a, b = t.khoa_hoi_thoai("tiktok", TT + "y" * 60, KTT), t.khoa_hoi_thoai("tiktok", TT + "y" * 60, KTT.lower())
	dung("vừa ô", len(a) <= 140)
	dung("khác nhau khi so không phân biệt hoa thường", a.lower() != b.lower())
	dai = "ttm_" + "a" * 76
	la("mã trang dài nhất được nhận", (t.kiem_ket_noi({"pc_tt_trang": dai})[1], len(t.kiem_ket_noi({"pc_tt_trang": dai + "a"})[1])), ([], 1))
	dung("mã trang dài nhất vẫn vừa ô, còn chỗ cho mã hội thoại 59 ký tự", len(t.khoa_hoi_thoai("tiktok", dai, KTT)) <= 140 and len(dai) + 60 <= 140)


@ca("v979 khoá tin: mã ngắn giữ nguyên dạng cũ; mã tin Instagram dài vẫn vừa ô 140 ký tự, hai mã chỉ khác hoa thường là hai tin")
def _khoa_tin():
	la("ngắn", t.khoa_tin("facebook", "m_abc#1"), "facebook:m_abc#1")
	vua = "x" * (140 - len("instagram:"))
	la("đúng 140 thì chưa băm", t.khoa_tin("instagram", vua), "instagram:" + vua)
	dai = "aWdGia" + "Zk9" * 60
	ds = [t.khoa_tin("instagram", x) for x in (dai, dai + "#1", dai.lower(), vua + "x")]
	dung("vừa ô", all(len(x) <= 140 and x.startswith("instagram:") for x in ds))
	la("mỗi tin một khoá", len({x.lower() for x in ds}), 4)
	la("đọc lại ra đúng khoá cũ", t.khoa_tin("instagram", dai), ds[0])


@ca("v979 lưu Kết nối kênh cho TikTok: bật Nhận hay Trả lời mà thiếu mã thì báo; tắt thì không đòi; mã trang sai kênh bị chặn")
def _luu():
	la("hợp lệ", t.kiem_ket_noi({"tt_nhan": 1, "pc_tt_trang": TT, "pc_tt_ma": "m" * 1500}), ({"tt_nhan": 1, "pc_tt_trang": TT, "pc_tt_ma": "m" * 1500}, []))
	for d in ({"pc_tt_trang": TRANG}, {"pc_tt_trang": IG}, {"pc_fb_trang": TT}, {"pc_ig_trang": TT}, {"pc_tt_trang": "ttm_a b"}, {"": "Pancake"}):
		la("chặn %s" % d, len(t.kiem_ket_noi(d)[1]), 1)
	la("tắt", P.kiem_nguon({"tt_nhan": 0}.get, {}), [])
	for o in ("tt_nhan", "tt_gui"):
		la("bật %s thiếu mã" % o, (len(P.kiem_nguon({o: 1, "pc_tt_trang": TT}.get, {})), P.kiem_nguon({o: 1, "pc_tt_trang": TT, "pc_tt_ma": "m"}.get, {})), (1, []))


@ca("v979 lượt quét TikTok: tin vào đúng kênh, kèm hồ sơ khách của lời trả đầu; quét lại không ghi đôi")
def _quet_tt():
	bay = int(time.time())
	ht = {"id": TT + "_c1", "type": "INBOX", "updated_at": _iso(bay - 5), "from": {"id": KTT, "name": "Khách Tóp"}, "customers": [{"fb_id": KTT, "name": "Khách Tóp"}]}
	may, c = May([ht], {ht["id"]: [_m("a", tu=KTT, luc=_iso(bay - 5))]}), Doi({"pc_tt_tu": bay - 1000, "pc_tt_moc": bay - 300})
	la("tin mới", (_quet(may, c, kenh="tiktok", trang=TT), may.ghi[0]["kenh"], may.ghi[0]["ma_khach"]), (1, "tiktok", KTT))
	la("hồ sơ", (len(may.hs), may.hs[0]["ten"]), (1, "Khách Tóp"))
	la("lượt sau", _quet(may, c, kenh="tiktok", trang=TT), 0)


def _db(h):
	from vagabond import pancake_tin as pt

	ghi = []
	db = um.Mock(get_value=lambda *a, **k: h, set_value=lambda dt, ten, cap, **k: ghi.append((ten, dict(cap))), commit=lambda: None)
	return ghi, (um.patch.object(pt.frappe, "db", db, create=True), um.patch.object(pt, "now_datetime", lambda: "L"),
		um.patch.object(pt.frappe, "publish_realtime", lambda *a, **k: None, create=True))


@ca("v979 ghi hồ sơ: điền tên cho hội thoại cũ còn tên tạm; đã nối hồ sơ khách thì giữ tên hồ sơ; Pancake không trả thì không xoá cái đang có")
def _ghi():
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	hs = {"ten": "Khách Giả", "anh": "A", "gioi_tinh": "Nữ", "ngay_sinh": ""}
	for ten, h, cho in (
		("tên tạm", {"khach": None, "ten_hien": "Khách Facebook"}, {"ten_kenh_khach": "Khách Giả", "anh_dai_dien": "A", "gioi_tinh_kenh": "Nữ", "ten_hien": "Khách Giả", "ho_so_luc": "L"}),
		("đã nối", {"khach": "KH1", "ten_hien": "Chị Hồ Sơ", "ngay_sinh_kenh": "01/01"}, {"ten_kenh_khach": "Khách Giả", "anh_dai_dien": "A", "gioi_tinh_kenh": "Nữ", "ho_so_luc": "L"}),
		("không đổi", {"khach": None, "ten_hien": "Khách Giả", "ten_kenh_khach": "Khách Giả", "anh_dai_dien": "A", "gioi_tinh_kenh": "Nữ", "ho_so_luc": "x"}, None),
	):
		ghi, vao = _db(Doi(dict({"ho_so_luc": None}, **h)))
		with vao[0], vao[1], vao[2]:
			pt._ghi_ho_so(H, "HT", dict(hs))
		la(ten, ghi, [("HT", cho)] if cho else [])
	ghi, vao = _db(Doi({"khach": None, "ten_hien": "Khách Facebook", "ho_so_luc": None}))
	with vao[0], vao[1], vao[2]:
		pt._ghi_ho_so(H, "HT", {})
	la("không có gì: chỉ đánh dấu đã hỏi", ghi, [("HT", {"ho_so_luc": "L"})])


@ca("v979 hỏi bù hội thoại cũ: hội thoại Pancake từ chối hẳn hay lỗi riêng không chặn hội thoại sau; lỗi thì không đánh dấu, để dành hỏi lại; ba lần liền thì dừng; hết giờ thì để lượt sau")
def _bu():
	from vagabond import pancake_tin as pt

	ds = [Doi({"name": "H%d" % i, "ma_khach_kenh": "7%d" % i, "pc_hoi_thoai": ""}) for i in range(3)]

	bo = {}

	def chay(goi, han=None):
		xong, loc = [], []
		ca_ = um.Mock(get_value=lambda k: bo.get(k), set_value=lambda k, v, **kw: bo.__setitem__(k, list(v)))
		with um.patch.object(pt, "_khai", lambda c, k: (TRANG, "tok")), um.patch.object(pt, "_goi", goi), \
				um.patch.object(pt, "_ghi_ho_so", lambda H, ten, hs: xong.append((ten, hs.get("ten", "")))), \
				um.patch.object(pt.frappe, "get_all", lambda *a, **k: loc.append(k) or ds, create=True), \
				um.patch.object(pt.frappe, "cache", lambda: ca_, create=True), um.patch.object(pt.frappe, "db", um.Mock(), create=True):
			try:
				pt._bu_ho_so({}, "facebook", time.monotonic() + 9 if han is None else han)
			except pt.LoiPancakeTin as e:
				return xong, type(e).__name__, loc
		return xong, "", loc

	def goi(loi=None, moi=False):
		def f(pt_, duong, tok, params=None, than=None, phien="v1"):
			k = duong.split("/")[3].split("_")[1]
			if loi and (moi or k == "71"):
				raise loi("x")
			return {"messages": [], "customers": [{"fb_id": k, "name": "Tên " + k}]}
		return f
	xong, loi, loc = chay(goi())
	la("đủ ba", (xong, loi), ([("H0", "Tên 70"), ("H1", "Tên 71"), ("H2", "Tên 72")], ""))
	la("có trần một lượt, chỉ hội thoại chưa hỏi", (loc[0]["limit_page_length"], loc[0]["filters"]["ho_so_luc"]), (pt.BU_HO_SO, ["is", "not set"]))
	la("từ chối riêng", chay(goi(pt.LoiTuChoi))[:2], ([("H0", "Tên 70"), ("H1", ""), ("H2", "Tên 72")], ""))
	la("một hội thoại lỗi", chay(goi(pt.LoiMang))[:2], ([("H0", "Tên 70"), ("H2", "Tên 72")], ""))
	la("lượt sau để dành hội thoại đó", chay(goi())[2][0]["filters"]["name"], ["not in", ["H1"]])
	bo.clear()
	la("sai khoá", chay(goi(pt.LoiPancakeTin, True))[:2], ([], "LoiPancakeTin"))
	la("hết giờ", chay(goi(), han=0)[:2], ([], ""))
	la("phân loại lỗi", [P.tu_choi_rieng(*x) for x in ((404, {}), (200, {"success": False}), (400, {"message": "x"}), (401, {}), (429, {}), (500, {}), (200, {"error_code": 102}))],
		[True, True, True, False, False, False, False])


@ca("v979 trả lời: Instagram suy được mã hội thoại, TikTok chưa có tin thì báo; mã hội thoại đi vào đường dẫn an toàn")
def _tra_loi():
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	def gui(kenh, trang, pc=""):
		with um.patch.object(H, "cd", lambda: Doi({})), um.patch.object(pt, "_khai", lambda c, k: (trang, "tok")), \
				um.patch.object(pt, "_goi", lambda pt_, duong, tok, params=None, than=None, phien="v1": {"id": duong}):
			return pt.gui(Doi({"kenh": kenh, "ma_khach_kenh": "555", "pc_hoi_thoai": pc}), "chào")
	la("instagram", gui("instagram", IG), "pages/%s/conversations/%s_555/messages" % (IG, IG))
	la("tiktok có mã", gui("tiktok", TT, TT + "_a=="), "pages/%s/conversations/%s_a==/messages" % (TT, TT))
	nem("tiktok chưa có mã", lambda: gui("tiktok", TT), H.LoiGui)


@ca("v979 mọi kênh khai một chỗ thì đủ ở mọi chỗ: tên, giờ nhắn, công tắc, lựa chọn trên doctype")
def _du_kenh():
	import json
	import os

	from vagabond import hop_thu_khach as H

	goc = os.path.join(os.path.dirname(os.path.abspath(t.__file__)), "vagabond", "doctype")
	doc = lambda n: {f["fieldname"]: f for f in json.load(open(os.path.join(goc, n, n + ".json"), encoding="utf-8"))["fields"]}  # noqa: E731
	ht, c = doc("vagabond_hoi_thoai"), doc("vagabond_cai_dat_hop_thu")
	la("doctype", ht["kenh"]["options"].split("\n"), list(t.KENH))
	for k in t.KENH:
		dung(k, k in t.TEN_KENH and k in t.CUA_SO_GIO and k in t.MIEN_PHI_GIO and all(o in c and o in t.O_KET_NOI_BAT for o in H.O_KENH[k] if o))
	la("kênh chỉ nhận, không có công tắc Trả lời", [k for k in t.KENH if not H.O_KENH[k][1]], ["form_qc"])
	for o in P.O.values():
		dung("ô Pancake có thật", all(x in c for v in o.values() for x in (v if isinstance(v, tuple) else (v,)) if x))
