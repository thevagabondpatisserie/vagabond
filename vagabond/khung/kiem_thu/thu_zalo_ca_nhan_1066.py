"""v1066 (anh Việt 26/12/2026): Zalo cá nhân của tiệm qua Pancake vào Chat tư vấn khách. Nhân viên, người Sales bấm
Không phải khách thì KHÔNG được vào. v1082: nhóm chat được vào (thu_nhom_zalo_1082). Mã, tên, số điện thoại đều bịa."""

import datetime
import json
import os
import subprocess
import time
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la
from vagabond.khung.kiem_thu.thu_pancake_tin_964 import May, _iso, _m

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import pancake_tin_thuan as P  # noqa: E402

TR = "pzl_800000000000000001"
NAY = datetime.datetime(2026, 12, 26, 10, 0, 0)
KH = "pzl_u_900000000000000001"


def _ht(kh=KH, ma=None, **tu):
	so = kh.rsplit("_", 1)[1]
	return {"id": ma or "pzl_u_%s_%s" % (TR[4:], so), "type": "INBOX", "updated_at": "2026-12-26T03:00:00",
		"from": dict({"id": kh, "name": "Khách Giả", "is_group": False, "avatar_url": "https://anh.vi-du/a.jpg", "phone_number": ""}, **tu),
		"customers": [{"fb_id": kh, "name": "Khách Giả"}], "from_psid": None}


@ca("v1066 riêng tư: chỉ nhận hội thoại chắc là với một người hoặc một nhóm; nhắn với chính mình, khuôn lạ đều bỏ; kênh khác không đụng")
def _bo():
	nhom = _ht(ma="pzl_g_%s_77777" % TR[4:], is_group=True)
	nhom["from"]["id"] = "pzl_g_77777"
	la("một người", P.bo_hoi_thoai("zalo_cn", _ht(), TR), False)
	la("nhóm (v1082)", P.bo_hoi_thoai("zalo_cn", nhom, TR), False)
	for ten, h in (("chỉ còn cờ nhóm", _ht(is_group=True)), ("chỉ còn mã nhóm", dict(nhom, **{"from": {"id": "pzl_g_77777"}})),
		("người gửi là nhóm, mất cờ", dict(_ht(), **{"from": {"id": "pzl_g_77777"}, "customers": []})),
		("cờ ở customers", dict(_ht(), customers=[{"fb_id": KH, "is_group_customer": True}])), ("chính mình", _ht("pzl_u_" + TR[4:])),
		("khuôn lạ", _ht(ma="abc_1")), ("rỗng", {}), ("None", None)):
		la(ten, P.bo_hoi_thoai("zalo_cn", h, TR), True)
	la("kênh khác", [P.bo_hoi_thoai(k, nhom, TR) for k in ("facebook", "instagram", "tiktok")], [False] * 3)


@ca("v1066 đọc tin Zalo cá nhân: đúng khách, đúng chiều; thả cảm xúc và dòng nhắc sinh nhật không phải tin khách; khoá vừa ô")
def _doc():
	ds = [_m("a", "còn bánh không", tu=KH), _m("b", "dạ còn", tu=TR, luc="2026-12-26T03:01:00"),
		_m("c", "[Tim] dạ còn", tu=KH, luc="2026-12-26T03:02:00", attachments=[{"type": "reaction"}]),
		_m("d", "26/12 Sinh nhật của Khách Giả", tu=KH, luc="2026-12-26T03:03:00", attachments=[{"type": "pzl_chat_recommended"}]),
		_m("e", "", tu=KH, luc="2026-12-26T03:04:00", attachments=[{"type": "photo", "url": "https://anh.vi-du/b.jpg"}])]
	ra = P.doc_tin("zalo_cn", TR, _ht(), ds, 0)
	la("tin", [(x["ma_tin"], x["chieu"], x["loai"], x["ma_khach"], x["ma_kenh"]) for x in ra],
		[("a", "Vào", "Chữ", KH, TR), ("b", "Ra", "Chữ", KH, TR), ("e", "Vào", "Ảnh", KH, TR)])
	dung("khoá", len(t.khoa_hoi_thoai("zalo_cn", TR, KH)) <= 140)
	la("30 ngày", (t.cua_so("zalo_cn", 1000, 1000 + 719 * 3600)["mo"], t.cua_so("zalo_cn", 1000, 1000 + 720 * 3600)["mo"]), (1, 0))


@ca("v1066 hồ sơ: ảnh Zalo của khách, số Zalo khi đã kết bạn; không có số thì không bịa; kênh khác giữ nguyên khuôn cũ")
def _ho_so():
	hs = P.ho_so(_ht(phone_number="84900000001"), {}, TR)
	la("đủ", (hs["ten"], hs["anh"], hs["sdt"]), ("Khách Giả", "https://anh.vi-du/a.jpg", "0900000001"))
	la("không số", ["sdt" in P.ho_so(_ht(phone_number=x), {}, TR) for x in ("", None, "abc")], [False] * 3)
	la("kênh khác", sorted(P.ho_so({"id": "1_2", "from": {"id": "2", "phone_number": "0900000001"}}, {}, "1")), ["anh", "gioi_tinh", "ngay_sinh", "ten"])


@ca("v1066 lưu Kết nối kênh: mã trang pzl_ đúng dạng, bật mà thiếu mã thì báo, tắt thì không đòi, không lẫn sang TikTok")
def _luu():
	goi = {"zcn_nhan": 1, "zcn_gui": 1, "pc_zcn_trang": TR, "pc_zcn_ma": "m" * 900}
	la("hợp lệ", t.kiem_ket_noi(goi), (goi, []))
	la("sai mã trang", [len(t.kiem_ket_noi({"pc_zcn_trang": x})[1]) for x in ("800000000000000001", "pzl_84abc", "zl_800000001")], [1, 1, 1])
	la("thiếu mã", [len(P.kiem_nguon({o: 1, "pc_zcn_trang": TR}.get, {})) for o in ("zcn_nhan", "zcn_gui")], [1, 1])
	la("đủ mã, hoặc tắt", (P.kiem_nguon({"zcn_nhan": 1, "pc_zcn_trang": TR, "pc_zcn_ma": "m"}.get, {}), P.kiem_nguon({"zcn_nhan": 0}.get, {})), ([], []))
	la("nguồn", P.qua_pancake({}, "zalo_cn"), True)


def _quet(may, c, da_co=(), khong_nhan=(), nhan_vien=(), cuoi=None):
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	bo = um.Mock(get_value=lambda k: may.bo.get(k), set_value=lambda k, v, **kw: may.bo.__setitem__(k, v))

	def gv(dt, loc, cot=None, **k):
		if isinstance(cot, list):
			ma = loc["khoa"].rsplit(":", 1)[1]
			return Doi({"name": "HT", "khong_nhan": 1 if ma in khong_nhan else 0, "khach_nhan_cuoi": cuoi}) if ma in da_co or ma in khong_nhan else None
		return "HT"
	may.ghi, may.hs = [], []
	with um.patch.object(pt, "_goi", may), um.patch.object(pt, "_khai", lambda c_, k: (TR, "tok")), um.patch.object(pt, "now_datetime", lambda: NAY), \
			um.patch.object(pt, "_ghi_ho_so", lambda H_, ten, hs: may.hs.append(hs)), um.patch.object(pt, "_ghi_o", lambda o, v: c.__setitem__(o, v)), \
			um.patch.object(H, "ghi_tin", lambda tin, nguon="Meta": may.ghi.append(tin) or "T"), \
			um.patch.object(pt.frappe, "db", um.Mock(get_value=gv, sql=lambda *a: []), create=True), \
			um.patch.object(pt.frappe, "get_all", lambda *a, **k: list(nhan_vien), create=True), \
			um.patch.object(pt.frappe, "cache", lambda: bo, create=True), um.patch.object(pt.frappe, "log_error", lambda **k: None, create=True):
		pt._quet_kenh(c, "zalo_cn", time.monotonic() + 20)
	return [x["ma_tin"] for x in may.ghi]


@ca("v1066 lượt quét: khuôn nhóm không chắc không bị hỏi tin; nhân viên, người Không phải khách, cuộc chỉ có tin tiệm gửi đi không vào; khách mới được đọc lùi câu tiệm nhắn trước")
def _quet_ca():
	bay = int(time.time())
	ma = lambda i: "pzl_u_90000000000000000%d" % i  # noqa: E731
	ds = [dict(_ht(ma(i), **k), updated_at=_iso(bay - 5)) for i, k in ((1, {}), (2, {"phone_number": "0900 000 002"}), (3, {}), (4, {}), (5, {}))]
	nhom = dict(_ht(is_group=True, ma="pzl_g_%s_1" % TR[4:]), updated_at=_iso(bay - 5))
	tin = {h["id"]: [_m("k%d" % (i + 1), tu=h["from"]["id"], luc=_iso(bay - 5)), _m("cu%d" % (i + 1), tu=TR, luc=_iso(bay - 5000))] for i, h in enumerate(ds)}
	tin[ds[3]["id"]] = [_m("ra4", tu=TR, luc=_iso(bay - 5))]
	tin[nhom["id"]] = [_m("nhom", tu=KH, luc=_iso(bay - 5))]
	may = May(ds + [nhom], tin)
	c = Doi({"pc_zcn_tu": bay - 9000, "pc_zcn_moc": bay - 300})
	ra = _quet(may, c, da_co=(ma(5),), khong_nhan=(ma(3),), nhan_vien=["+84 900 000 002", None])
	la("chỉ khách thật (cu5 đã có trong sổ thì ghi_tin bỏ trùng)", sorted(ra), ["cu1", "cu5", "k1", "k5"])
	la("không hỏi tin của nhóm, nhân viên, người đã bỏ", [any(ma_ in g[0] for g in may.goi) for ma_ in (nhom["id"], ds[1]["id"], ds[2]["id"])], [False] * 3)
	dung("mốc vẫn tiến", c["pc_zcn_moc"] >= bay)
	may = May([ds[0]], {ds[0]["id"]: tin[ds[0]["id"]]})
	dai = [_m("m%d" % i, tu=ds[0]["from"]["id"], luc=_iso(bay - 5 - 30 * i)) for i in range(70)]
	la("khách mới: đọc lùi hết các trang tin, không dừng ở mốc quét", len(_quet(May([ds[0]], {ds[0]["id"]: dai}), Doi({"pc_zcn_tu": bay - 9000, "pc_zcn_moc": bay - 300}))), 70)
	la("không đọc lùi quá lúc bật", _quet(may, Doi({"pc_zcn_tu": bay - 1000, "pc_zcn_moc": bay - 300})), ["k1"])


@ca("v1066 Codex #1046: bấm nhầm rồi nhận lại, lỡ hơn hai trang tin thì đọc bù đủ, không quá tin cuối đã ghi và không quá lúc bật")
def _doc_bu():
	bay = int(time.time())
	h = dict(_ht(), updated_at=_iso(bay - 5))
	tin = [_m("n%03d" % i, tu=KH, luc=_iso(bay - 5 - 60 * i)) for i in range(200)]
	lan = lambda phut, bat: _quet(May([h], {h["id"]: tin}), Doi({"pc_zcn_tu": bay - bat, "pc_zcn_moc": bay - 60}), da_co=(KH,), cuoi=NAY - datetime.timedelta(minutes=phut))  # noqa: E731
	ra = lan(71, 90000)
	dung("đủ 71 tin đã lỡ, đọc dư thì ghi_tin bỏ trùng", {"n%03d" % i for i in range(71)} <= set(ra) and len(ra) <= 71 + P.TRANG_TIN)
	la("không quá lúc bật", len(lan(180, 40 * 60)), 40)
	la("đang nhận bình thường: chỉ một trang", len(lan(1, 90000)), P.TRANG_TIN)


@ca("v1066 màn: chỉ hội thoại Zalo cá nhân có Không phải khách; bấm là gọi đúng cửa; mục Kết nối kênh lưu đủ ô")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "zalo_ca_nhan_1066.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.returncode), (None, 0))
	la("nút", kq["nut"], {"zalo": False, "zalo_cn": True, "facebook": False})
	la("gọi", kq["goi"], ["vagabond.hop_thu_khach.khong_phai_khach", {"ht": "HT1", "bat": 1}])
	la("nhận lại", kq["lai"], ["vagabond.hop_thu_khach.khong_phai_khach", {"ht": "HT9", "bat": 0}])
	la("quá 8 người thì có ô tìm, không có nút quét mã", kq["tim"], ["", "tim"])
	la("lưu (v1082: chỉ công tắc vừa đổi)", kq["luu"], {"zcn_nhan": 1, "pc_zcn_trang": TR, "pc_zcn_ma": "ma-gia"})
