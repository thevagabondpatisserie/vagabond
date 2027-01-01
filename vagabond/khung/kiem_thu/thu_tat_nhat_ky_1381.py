# -*- coding: utf-8 -*-
"""v1381 nhóm Zalo thôi nhận nhật ký cuối ngày 22:00 (anh Việt 01/01/2027: "Em hãy tắt hết mấy cái tin
này đi chứ nó nhiều tin rối quá"). Chốt: không nhóm nào còn nhận, không nhóm nào nhận thêm tin khác,
tin vẫn vào chuông đúng một lần, tin đang giữ lúc lên bản không bắn ra Zalo."""

import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import tin_gop  # noqa: E402
from vagabond.khung.kiem_thu.thu_bot_tin_nhom_1071 import _nhan, _so, _tin  # noqa: E402

NHOM = [{"name": "kho", "bat": 1, "chat_id": "c1", "tin_nhan": "v11_kho, v12_kho, b2_kho, b2_kt"},
	{"name": "le", "bat": 1, "chat_id": "c2", "tin_nhan": "kho_da_nhap, kho_nhap_cho_kiem, b2_tm"},
	{"name": "chi_nhat_ky", "bat": 1, "chat_id": "c3", "tin_nhan": "b2_kho; b2_bep"},
	{"name": "sales", "bat": 1, "chat_id": "c4", "tin_nhan": "hd_ket_ghi_so"},
	{"name": "trong", "bat": 1, "chat_id": "c5", "tin_nhan": ""}]


@ca("v1381 CỔNG CHẶN: sau bản vá không nhóm nào nhận nhật ký, tin khác của từng nhóm giữ nguyên; chạy lại không đổi")
def _rut():
	doi = tin_gop.rut_nhat_ky(NHOM, kz.TIN_GOP)
	la("đúng ba nhóm đổi", sorted(doi), ["chi_nhat_ky", "kho", "le"])
	la("nhóm chỉ có nhật ký thì tắt, không để trống ô Tin nhận", doi["chi_nhat_ky"], {"bat": 0})
	sau = [dict(r, **doi.get(r["name"], {})) for r in NHOM]
	nk = set(tin_gop.NHAT_KY)
	la("nhật ký đủ 13 mã nguồn của loại b2", nk, {m for g, v in kz.TIN_GOP.items() if g.startswith("b2_") for m in v[4]})
	la("số mã nhật ký", len(nk), 13)
	for cu, moi in zip(NHOM, sau):
		nhan = lambda r: {m for m in kz.TIN if kz.chon_nhom([r], *kz.TIN[m][3:5], m)}  # noqa: E731
		la("%s không còn nhật ký, không thêm bớt tin nào khác" % cu["name"], nhan(moi), nhan(cu) - nk)
	la("chạy lại không đổi", tin_gop.rut_nhat_ky(sau, kz.TIN_GOP), {})
	dung("nhóm tự tích lại thì vẫn nhận", _nhan("b2_kho", "kho_da_nhap"))


@ca("v1381 nhật ký vào chuông app một lần, không dòng nào chờ gửi nhóm; hồ sơ đã chuyển tiền vẫn chỉ tới đúng người")
def _chuong():
	trong = {"bat": 1, "chat_id": "n", "ten_nhom": "Nhóm để trống", "tin_nhan": ""}
	rieng = {"bat": 1, "chat_id": "u", "ten_nhom": "Riêng: A", "tin_nhan": "b2_kho", "rieng": 1}
	for m in tin_gop.NHAT_KY:
		with _so([trong]) as ghi:
			la("%s: không xếp gửi Zalo" % m, kz._ghi_hop_thu(_tin(m)), [])
		la("%s: một dòng chuông" % m, [(d["trang_thai"], d["chat_id"]) for d in ghi], [("Trong app", "")])
	with _so([rieng]) as ghi:
		kz._ghi_hop_thu(_tin("kho_da_nhap"))
	la("có người nhận Zalo riêng thì cả bộ phận vẫn đọc ở chuông", [(d["trang_thai"], d["an_chuong"]) for d in ghi],
		[("Trong app", 0), ("Chờ gửi", 1)])
	la("tin đích danh không đưa lên chuông cả bộ phận", tin_gop.can_dong_trong_app("tm_hstt_da_chi", [rieng]), False)


@ca("v1381 bản vá: tin nhật ký đang giữ của nhóm chuyển sang chuông, tin khác và tin của người nối riêng giữ nguyên")
def _tin_dang_giu():
	from vagabond.patches import v1381_tat_nhat_ky_nhom as vp

	loc, ghi = [], []

	def doc(dt, filters=None, **k):
		if dt == "Vagabond Kenh Zalo":
			return [dict(r) for r in NHOM]
		loc.append(filters)
		return ["T1", "T2"]
	db = types.SimpleNamespace(has_column=lambda *a: True, set_value=lambda dt, ten, o, **k: ghi.append((dt, ten, o)))
	with um.patch.object(fr, "get_all", doc, create=True), um.patch.object(fr, "db", db, create=True), \
			um.patch.object(fr, "clear_cache", lambda **k: None, create=True), um.patch.object(kz, "now_datetime", lambda: "LUC"):
		la("ba nhóm, hai tin", vp.execute(), (3, 2))
	la("chỉ tin của nhóm, chỉ mã nhật ký", (loc[0]["chat_id"], set(loc[0]["ma_tin"][1])), (["in", ["c1", "c2", "c3", "c4", "c5"]], set(tin_gop.NHAT_KY)))
	la("chỉ tin chưa gửi", sorted(loc[0]["trang_thai"][1]), sorted(["Chờ gửi", "Hoãn gom", "Hoãn giờ im"]))
	la("tin thành dòng chuông có giờ", [x[2] for x in ghi if x[0] == "Vagabond Tin Kenh"], [{"trang_thai": "Trong app", "luc_gui": "LUC", "ma_lo": None}] * 2)
