"""v1065 Phiếu máy xin chuyển nguyên liệu chỉ còn món Kho tổng có hàng; món hết sang Thu mua.

Anh Việt chọn 26/12/2026. Lượt chạy đầu có dòng xin món kho đã hết và dòng chỉ 1 gram. Mọi mã, số
trong ca là giả.
"""

import datetime as dt
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import ke_hoach_sx as khsx
from vagabond import kho_san_xuat as ksx
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond import ton_toi_thieu as tt
from vagabond import viec_tu_dong as vtd
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_xin_kho_tong_655 import _Xin

BEP = "Pastry - Nguyên liệu - TV"
BEP2 = "Baker - Nguyên liệu - TV"
GOC = ksx.KHO_GOC


def _gui(he, sach, **kw):
	kw.setdefault("chi_con_hang", 1)
	return he.chay([], goi=lambda h: ksx.gui_xin_kho_tong(sach, **kw))[0]


def _can(ma, so, kho=BEP):
	return {"ma": ma, "kho": kho, "can": so}


def _dong(he):
	return [(p.set_warehouse, i["item_code"], i["qty"]) for p in he.phieu for i in p.items]


@ca("v1065 CỔNG CHẶN: phần dư vài phần triệu gram sau khi trừ hàng thay thế không ra dòng 1 gram; món thật sự cần dưới 1 gram vẫn xin")
def _():
	d = [_can("BO", 3330.1234564)]
	la("bếp còn dư hàng thay thế", ksx.tinh_xin_kho_tong(d, {}, {("BO", BEP): 3330.123456}), [])
	la("cần 0,025 gram, bếp không có", [x["xin"] for x in ksx.tinh_xin_kho_tong([_can("LA", 0.025)], {})], [1])
	la("thiếu thật nửa gram", [x["xin"] for x in ksx.tinh_xin_kho_tong([_can("BO", 10.5)], {("BO", BEP): 10})], [1])
	he = _Xin({("BO-A", BEP): 90000, ("BO", GOC): 5000}, thay={"BO": ["BO-A"]})
	la("đi hết đường gửi", (_gui(he, [_can("BO", 3330.1234564)])["phieu"], he.phieu), ([], []))


@ca("v1065 chia theo hàng Kho tổng đang có: hết thì sang Thu mua, có một phần thì chia đôi, hai bếp không cùng nhận một túi, kho còn dưới mã hãng nào thì ghi mã đó")
def _():
	def chia(xin, ton, con=None):
		g, h = ksx.chia_theo_kho_tong([dict(ma=m, kho=k, xin=x) for m, k, x in xin], ton, con)
		return [(d["ma"], d["kho"], d["xin"]) for d in g], [(d["ma"], d["kho"], d["xin"]) for d in h]
	la("đủ", chia([("SUA", BEP, 5)], {"SUA": 9}), ([("SUA", BEP, 5)], []))
	la("hết, âm, chưa từng có", chia([("A", BEP, 5), ("B", BEP, 1), ("C", BEP, 2)], {"A": 0, "B": -3}), ([], [("A", BEP, 5), ("B", BEP, 1), ("C", BEP, 2)]))
	la("có một phần, bỏ phần lẻ", chia([("SUA", BEP, 5)], {"SUA": 3.9}), ([("SUA", BEP, 3)], [("SUA", BEP, 2)]))
	la("hai bếp chung một túi", chia([("SUA", BEP2, 5), ("SUA", BEP, 5)], {"SUA": 7}), ([("SUA", BEP2, 5), ("SUA", BEP, 2)], [("SUA", BEP, 3)]))
	con = {"BO": ["BO-A", "BO-B"]}
	la("mã chung trước, rồi mã hãng", chia([("BO", BEP, 10)], {"BO": 2, "BO-A": 3, "BO-B": 90}, con), ([("BO", BEP, 2), ("BO-A", BEP, 3), ("BO-B", BEP, 5)], []))
	la("mã hãng được xin đích danh thì giữ cho dòng đó", chia([("BO", BEP, 10), ("BO-A", BEP2, 4)], {"BO-A": 6}, con),
		([("BO-A", BEP, 2), ("BO-A", BEP2, 4)], [("BO", BEP, 8)]))


@ca("v1065 CỔNG CHẶN phiếu theo kế hoạch: chỉ món Kho tổng có, ghi đúng mã hãng kho đang giữ; nút xin từ lệnh giữ nguyên như cũ")
def _():
	ton = {("SUA", GOC): 7, ("BO-A", GOC): 400}
	sach = lambda: [_can("SUA", 10), _can("BO", 100), _can("NHUY", 1)]
	he = _Xin(ton, thay={"BO": ["BO-A"]}, hang={"BO-A": "BO"})
	kq = _gui(he, sach(), cho_viec="kế hoạch PP-1", may=1)
	la("phiếu", _dong(he), [(BEP, "SUA", 7), (BEP, "BO-A", 100)])
	la("sang Thu mua", [(d["ma"], d["xin"]) for d in kq["het"]], [("SUA", 3), ("NHUY", 1)])
	dung("câu báo nêu món thiếu và việc tiếp", "không đủ Tên SUA, Tên NHUY" in kq["ghi_chu"] and "Gom yêu cầu mua" in kq["ghi_chu"])
	he = _Xin(ton, thay={"BO": ["BO-A"]}, hang={"BO-A": "BO"})
	kq = _gui(he, sach(), chi_con_hang=0)
	la("đường của lệnh", (_dong(he), kq["het"]), ([(BEP, "SUA", 10), (BEP, "BO", 100), (BEP, "NHUY", 1)], []))
	he = _Xin({("SUA", GOC): 0})
	kq = _gui(he, [_can("SUA", 10)])
	la("kho hết sạch: không lập phiếu rỗng", (kq["ok"], he.phieu, len(kq["het"])), (0, [], 1))
	he = _Xin({("SUA", GOC): 0}, het_han=["CU"])
	kq = _gui(he, [_can("SUA", 10), _can("CU", 5)])
	la("mã hết hạn dùng: để riêng cho người sửa, không hứa mua", ([d["ma"] for d in kq["het"]], [d["ma"] for d in kq["hong"]]), (["SUA"], ["CU"]))
	# Codex PR 1045: ERPNext không cho chuyển mã hết hạn dùng, nên tồn của nó không phải hàng chia được.
	hai = dict(thay={"BO": ["BO-A", "BO-B"]}, hang={"BO-A": "BO", "BO-B": "BO"}, het_han=["BO-A"])
	he = _Xin({("BO-A", GOC): 100, ("BO-B", GOC): 100}, cho=[("BO-A", BEP, 100, 0)], **hai)
	kq = _gui(he, [_can("BO", 100)])
	la("lấy mã hãng còn dùng được, phiếu treo ở mã hết hạn không tính", (_dong(he), kq["het"], kq["hong"]), ([(BEP, "BO-B", 100)], [], []))
	he = _Xin({("BO-A", GOC): 100}, **hai)
	la("chỉ còn mã hết hạn thì Thu mua phải biết", he.chay([], goi=lambda h: ksx.thieu_ca_kho_tong([_can("BO", 100)]))[0], {"BO": 100.0})
	he = _Xin({("CU", GOC): 100}, het_han=["CU"])
	kq = _gui(he, [_can("CU", 5)])
	la("chính mã được xin hết hạn, kho còn hàng", (he.phieu, [d["ma"] for d in kq["hong"]]), ([], ["CU"]))
	for ten, k in (("mã hãng chưa khai thay thế", {}), ("mã hãng theo lô, mã chung không", {"thay": {"BO": ["BO-A"]}, "lo": ["BO-A"]})):
		he = _Xin(ton, hang={"BO-A": "BO"}, **k)
		la(ten + ": bếp không trừ được nên không gửi", (len(_gui(he, [_can("BO", 100)])["het"]), he.phieu), (1, []))


@ca("v1065 CỔNG CHẶN không xin, không hứa hai lần: phiếu chờ ghi mã hãng tính cho mã chung; hàng đã hứa hôm nay cho bếp khác thì trừ, phiếu cũ treo thì không")
def _():
	k = dict(thay={"BO": ["BO-A"]}, hang={"BO-A": "BO"})
	he = _Xin({("BO-A", GOC): 400}, cho=[("BO-A", BEP, 100, 0)], **k)
	kq = _gui(he, [_can("BO", 100)])
	la("bấm lại", (he.phieu, len(kq["da_co"]), kq["het"]), ([], 1, []))
	he = _Xin({("BO-A", GOC): 400}, cho=[("BO-A", BEP, 100, 0)], **k)
	he.chay([_can("BO", 100)])
	la("nút của lệnh cũng không xin trùng", he.phieu, [])
	# Codex PR 1045: bếp kia cần đích danh mã hãng thì phiếu chờ của bếp này vẫn phải tính.
	he = _Xin({("BO-A", GOC): 400}, cho=[("BO-A", BEP, 100, 0)], **k)
	kq = _gui(he, [_can("BO", 100), _can("BO-A", 10, BEP2)])
	la("kế hoạch có cả hai mã ở hai bếp", (_dong(he), [d["ma"] for d in kq["da_co"]]), ([(BEP2, "BO-A", 10)], ["BO"]))
	he = _Xin({("BO-A", GOC): 400}, cho=[("BO-A", BEP, 100, 0)], **k)
	_gui(he, [_can("BO", 100), _can("BO-A", 30)])
	la("cùng một bếp: trả đủ mã đích danh trước, dư 70 mới cho mã chung", _dong(he), [(BEP, "BO-A", 30)])
	he = _Xin({("SUA", GOC): 100}, cho=[("SUA", BEP2, 70, 0)])
	kq = _gui(he, [_can("SUA", 50)])
	la("bếp kia đã xin 70 hôm nay", (_dong(he), [d["xin"] for d in kq["het"]]), ([(BEP, "SUA", 30)], [20]))
	he = _Xin({("SUA", GOC): 100}, cho=[("SUA", BEP2, 70, 0, "2026-11-10")])
	_gui(he, [_can("SUA", 50)])
	la("phiếu treo từ hôm trước", _dong(he), [(BEP, "SUA", 50)])


@ca("v1065 phần cho Thu mua: cộng hai bếp, trừ hàng Kho tổng kể cả mã hãng, không bị phiếu xin đang treo che mất")
def _():
	he = _Xin({("BO-A", GOC): 30, ("SUA", BEP): 4}, cho=[("SUA", BEP, 99, 0)], thay={"BO": ["BO-A"]}, hang={"BO-A": "BO"})
	kq = he.chay([], goi=lambda h: ksx.thieu_ca_kho_tong([_can("BO", 20), _can("BO", 25, BEP2), _can("SUA", 10)]))[0]
	la("thiếu", kq, {"BO": 15.0, "SUA": 6.0})
	la("chỉ đọc", he.phieu, [])


@ca("v1065 câu báo món hết: hai bếp cùng thiếu nêu một lần, quá sáu món thì gộp, không có thì im")
def _():
	la("rỗng", [ksx.cau_het(x) for x in (None, [])], ["", ""])
	dung("một lần", ksx.cau_het([{"ten": "Sữa"}, {"ten": "Sữa"}]).count("Sữa") == 1)
	dung("gộp", "và 2 món nữa" in ksx.cau_het([{"ten": "M%d" % i} for i in range(8)]))


@ca("v1065 nút và lịch 00:15 đều gửi theo hàng Kho tổng đang có; nhóm Bếp nhận tên món hết dù không có món để riêng")
def _():
	goi, tin, da = [], [], set()

	def gui(ds, viec, may=0, chi_con_hang=0):
		goi.append((may, chi_con_hang))
		return {"phieu": [], "hong": [], "het": [{"ten": "Sữa giả"}], "ghi_chu": "x"}
	with patch.object(khsx, "_chan", lambda *a: None), patch.object(khsx.frappe, "get_doc", lambda *a: NS(docstatus=0), create=True), \
			patch.object(nlk, "tinh", lambda d: ([], [], {})), patch.object(ksx, "gui_xin_kho_tong", gui), \
			patch.object(khsx, "_phieu_cua_ngay", lambda n: "PP-1"), patch.object(nlk, "dong_phieu_cu", lambda: None), \
			patch.object(vtd, "_lam_mot_lan", lambda k: False), patch.object(vtd, "_danh_dau", da.add), \
			patch.object(vtd, "_chua_bao", lambda k: k not in da), patch.object(vtd, "_da_bao", da.add), patch.object(vtd, "_url", lambda d: d), \
			patch.object(vtd.frappe, "db", NS(commit=lambda: None), create=True), \
			patch.object(vtd.kenh_zalo, "bao_hoac_ghi_loi", lambda l, nhom, t, dong, **k: tin.append((k["ma_tin"], dong))):
		khsx.xin_chuyen_nvl("PP-1")
		vtd.lam_chuyen_nvl({"gio": "00:15"}, dt.datetime(2026, 12, 27, 0, 15))
	la("hai đường", goi, [(0, 1), (1, 1)])
	la("một tin cho Bếp, không tin rỗng cho Kho", [t[0] for t in tin], ["bep_thieu_nvl_ngay_mai"])
	dung("nêu món, không nhắc sửa công thức", len(tin[0][1]) == 1 and "Sữa giả" in tin[0][1][0])


@ca("v1065 CỔNG CHẶN 06:00: món kế hoạch thiếu ra phiếu riêng, món tồn tối thiểu ra phiếu như cũ; tính kế hoạch hỏng thì phần tồn tối thiểu vẫn chạy")
def _():
	def chay(thieu, ten="PP-1", chan=0):
		nhat = []

		def tinh(*a, thieu=None):
			nhat.append(("tinh", thieu))
			return {"mua": [{"ma": m, "ke_hoach": 1} for m in thieu or {}] + [{"ma": "TTT", "ke_hoach": 0}]}

		def lap(mua, kho=None, bo_phan="mac dinh"):
			if chan and bo_phan == tt.BO_PHAN_KE_HOACH:
				raise ValueError("ERPNext chặn")
			nhat.append(("lap", [m["ma"] for m in mua], bo_phan))
		with patch.object(vtd, "_lam_mot_lan", lambda k: False), patch.object(vtd, "_danh_dau", lambda k: None), \
				patch.object(vtd, "nowdate", lambda: "2026-12-27"), \
				patch.object(vtd.frappe, "db", NS(exists=lambda *a: None, savepoint=lambda t: None, rollback=lambda save_point: nhat.append(("lui", save_point))), create=True), \
				patch.object(vtd.frappe, "get_doc", lambda *a: NS(), create=True), \
				patch.object(vtd.frappe, "log_error", lambda *a, **k: nhat.append(("loi",)), create=True), \
				patch.object(vtd.frappe, "get_traceback", lambda: "", create=True), \
				patch.object(khsx, "_phieu_cua_ngay", lambda n: ten), patch.object(nlk, "tinh", lambda d: ([], [], {})), \
				patch.object(ksx, "thieu_ca_kho_tong", thieu), patch.object(tt, "don_phieu_cu", lambda: nhat.append(("don",))), \
				patch.object(tt, "tinh", tinh), patch.object(tt, "lap_phieu", lap):
			vtd.lam_ycmh_tu_dong({"gio": "06:00"}, dt.datetime(2026, 12, 27, 6, 0))
		return nhat

	def hong(_s):
		raise ValueError("hỏng")
	thuong = ("lap", ["TTT"], "mac dinh")
	la("hai phiếu", chay(lambda s: {"SUA": 5}), [("don",), ("tinh", {"SUA": 5}), ("lap", ["SUA"], tt.BO_PHAN_KE_HOACH), thuong])
	la("hỏng", chay(hong), [("loi",), ("don",), ("tinh", {}), ("lap", [], tt.BO_PHAN_KE_HOACH), thuong])
	la("phiếu kế hoạch bị chặn: chỉ lùi phần đó", chay(lambda s: {"SUA": 5}, chan=1)[2:], [("lui", "ycmh_ke_hoach"), ("loi",), thuong])
	la("hôm nay không có kế hoạch", chay(hong, ten=None)[1], ("tinh", {}))
	la("không món nào thì không lập phiếu", tt.lap_phieu([]), None)
