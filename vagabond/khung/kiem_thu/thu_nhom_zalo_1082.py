"""v1082 (anh Việt 26/12/2026: "Nhóm chat cũng phải vào chứ em"): nhóm chat của số Zalo tiệm vào Chat tư vấn khách.
Biết ai nhắn, trả lời ra đúng nhóm, máy KHÔNG tự gửi gì vào nhóm. Mã, tên đều bịa."""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, gia_lap, la
from vagabond.khung.kiem_thu.thu_pancake_tin_964 import _m

frappe = gia_lap()

from vagabond import hop_thu_don, hop_thu_khach as H, hop_thu_tro_ly, pancake_tin_thuan as P, tin_tu_dong  # noqa: E402

TR = "pzl_800000000000000001"
NH = "pzl_g_77777"
A, B = "pzl_u_900000000000000001", "pzl_u_900000000000000002"


def _nhom():
	return {"id": "pzl_g_%s_77777" % TR[4:], "type": "INBOX", "from": {"id": NH, "name": "Nhóm đặt hàng Thử", "is_group": True, "phone_number": None},
		"customers": [{"fb_id": "pzl_g_%s_77777" % TR[4:], "name": "Nhóm đặt hàng Thử", "is_group_customer": True}, {"fb_id": A, "name": "Lan Thử"}], "from_psid": None}


@ca("v1082 đọc tin nhóm: một hội thoại mang tên nhóm, mỗi tin mang tên người nhắn, tin tiệm gửi từ máy nào cũng là chiều Ra")
def _doc():
	h = _nhom()
	la("mã, tên", (P.ma_khach(h, TR), P.ten_khach(h, TR), P.bo_hoi_thoai("zalo_cn", h, TR)), (NH, "Nhóm đặt hàng Thử", False))
	ds = [_m("a", "cho mình 20 hộp", tu=A), _m("b", "dạ vâng", tu=TR, luc="2026-12-26T03:01:00"), _m("c", "từ điện thoại", tu="pzl_u_" + TR[4:], luc="2026-12-26T03:02:00"),
		_m("d", "", tu=B, luc="2026-12-26T03:03:00", attachments=[{"type": "photo", "url": "https://anh.vi-du/b.jpg"}])]
	ds[0]["from"]["name"], ds[3]["from"]["name"] = "Lan Thử", ""
	ra = P.doc_tin("zalo_cn", TR, h, ds, 0)
	la("tin", [(x["ma_tin"], x["chieu"], x["ma_khach"], x["nguoi_gui"]) for x in ra],
		[("a", "Vào", NH, "Lan Thử"), ("b", "Ra", NH, ""), ("c", "Ra", NH, ""), ("d", "Vào", NH, "Thành viên nhóm")])
	mot = dict(_nhom(), id="pzl_u_%s_1" % TR[4:], customers=[{"fb_id": A, "name": "Lan Thử"}], **{"from": {"id": A, "name": "Lan Thử"}})
	la("một người: không ghi tên từng tin", [x["nguoi_gui"] for x in P.doc_tin("zalo_cn", TR, mot, ds[:1], 0)], [""])
	hs = P.ho_so(h, {"customers": h["customers"], "conv_from": h["from"], "gender": None}, TR)
	la("hồ sơ: tên nhóm, không số điện thoại", (hs["ten"], "sdt" in hs), ("Nhóm đặt hàng Thử", False))
	la("la_nhom", [P.la_nhom(x) for x in (NH, A, "", None, "123")], [True, False, False, False, False])


@ca("v1082 máy KHÔNG tự gửi vào nhóm: tin tự động, trợ lý soạn, cửa gửi khi không có người bấm; Sales bấm thì vẫn đi qua")
def _khong_tu_gui():
	h = Doi({"name": "HT", "kenh": "zalo_cn", "ma_khach_kenh": NH, "cho_tra_loi": 1})
	gui = []

	def gv(dt, loc, cot=None, *a, **k):
		return h.get(cot) if isinstance(cot, str) and cot != "*" else h
	db = um.Mock(get_value=gv, exists=lambda *a, **k: True, sql=lambda *a, **k: [])
	with um.patch.object(H.frappe, "db", db, create=True), um.patch.object(H.frappe, "get_all", lambda *a, **k: [], create=True), \
			um.patch.object(H, "cd", lambda: Doi({"tro_ly_bat": 1})), um.patch.object(tin_tu_dong, "cai", lambda c=None: {"tin": {m: {"bat": 1} for m in tin_tu_dong.T.MA}}), \
			um.patch.object(H, "kiem_truoc_gui", lambda *a, **k: gui.append(1) or "dừng ở đây"):
		ma = list(tin_tu_dong.T.MA)[0]
		la("tin tự động", tin_tu_dong.gui_su_kien(ma, "HT", {}, "k1"), "nhom")
		la("trợ lý, kể cả bấm Soạn lại", (hop_thu_tro_ly.soan("HT"), hop_thu_tro_ly.soan("HT", 1)), ("", ""))
		la("cửa gửi, không có người bấm", (H.gui_trong_khoa("HT", "chào", "Hệ thống", None, "k2")["ok"], H.gui_trong_khoa("HT", "chào", "Trợ lý", None, "k3")["ok"], gui), (0, 0, []))
		try:
			H.gui_trong_khoa("HT", "chào", "Sales", "sales@vagabond.test", "")
		except Exception:
			pass
		la("Sales bấm: đi tiếp tới bước kiểm trước khi gửi", gui, [1])
		la("không đoán xưng hô, không lấy tên nhóm làm tên người đặt", (tin_tu_dong.xung_cua("HT"), hop_thu_don.goi_y_ten("HT")),
			("anh/chị", {"ten": "", "tu": "", "xung": "", "nhom": 1}))


@ca("v1082 màn thật: tên người nhắn trên từng tin của nhóm, dòng danh sách có nhãn Nhóm chat, Việc khác bỏ ba mục của một người")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhom_zalo_1082.js")], capture_output=True, text=True, timeout=60)
	la("node", r.stderr[-600:], "")
	la("mọi điều", [k for k, v in json.loads(r.stdout or '{"rong":0}').items() if v is not True], [])
