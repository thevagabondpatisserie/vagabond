# -*- coding: utf-8 -*-
"""v1026: máy tự xin Kho tổng 307 chuyển đúng phần nguyên liệu kho bếp còn thiếu cho kế hoạch.

Trước bản này việc tự động 00:15 không ra được phiếu nào dùng được: một mã thiếu quy đổi đơn vị mua
là cả bảng nguyên liệu trống, và món Kho tổng còn đủ thì không hiện trong phiếu. Ca ở đây chốt phép
tính, và chốt một món lỗi không kéo cả phiếu. Phần chạy trên ERPNext thật: kiem_that/thu_tu_chuyen_nvl_1026.py.
"""

import datetime as dt
from types import SimpleNamespace as NS
from unittest.mock import MagicMock, patch

from vagabond import ke_hoach_sx as khsx
from vagabond import kho_san_xuat as ksx
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond import viec_tu_dong as vtd
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_xin_kho_tong_655 import BEP, BEP2, _Xin


def _bom(so_ra, *dong):
	return {"so_ra": so_ra, "dong": [{"ma": m, "sl": s, "bom": b} for m, s, b in dong]}


def _gon(ra):
	return {k: round(v["can"], 4) for k, v in ra.items()}


# ------------------------------------------------------------ phép tính


@ca("v1026 số bánh còn làm: trừ số lớn hơn giữa đã làm và đang tồn, không trừ hai lần, không âm")
def _():
	la("chưa làm", nlk.con_lam(20, 0, 0), 20.0)
	la("làm 8 đang nằm kho bếp: còn 12, không phải 4", nlk.con_lam(20, 8, 8), 12.0)
	la("làm 8 đã chuyển ra quầy", nlk.con_lam(20, 8, 0), 12.0)
	la("tồn cũ 5, chưa làm", nlk.con_lam(20, 0, 5), 15.0)
	la("dư thì 0", nlk.con_lam(20, 25, 3), 0.0)
	la("tồn âm không làm tăng số cần", nlk.con_lam(20, 0, -7), 20.0)


@ca("v1026 nổ công thức: chia đúng số ra của mẻ, xuống qua hai cấp bán thành phẩm, nguyên liệu về bếp làm ra món chứa nó")
def _():
	ct = {
		"B-BANH": _bom(10, ("KEM", 2000, "B-KEM"), ("BOT", 500, "")),
		"B-KEM": _bom(1000, ("SUA", 800, ""), ("NEN", 100, "")),
		"B-NEN": _bom(50, ("DUONG", 25, "")),
	}
	ra = nlk.no_cong_thuc([{"ma": "BANH", "bom": "B-BANH", "sl": 5}], ct, {"NEN": "B-NEN"}, {"BANH": "pastry", "KEM": "baker"}, {})
	la("5 bánh: 1000 kem, 250 bột; kem cần 800 sữa, 100 nền; nền 50 đường", _gon(ra),
		{("BOT", "pastry"): 250.0, ("SUA", "baker"): 800.0, ("DUONG", "baker"): 50.0})


@ca("v1026 bán thành phẩm đang có thì trừ một lần cho cả kế hoạch, không trừ lại ở món thứ hai")
def _():
	ct = {"B-A": _bom(1, ("KEM", 100, "B-KEM")), "B-C": _bom(1, ("KEM", 100, "B-KEM")), "B-KEM": _bom(100, ("SUA", 80, ""))}
	viec = [{"ma": "A", "bom": "B-A", "sl": 1}, {"ma": "C", "bom": "B-C", "sl": 1}]
	bep = {"A": "pastry", "C": "pastry"}
	la("có 150 kem, cần 200: chỉ nấu 50, cần 40 sữa", _gon(nlk.no_cong_thuc(viec, ct, {}, bep, {"KEM": 150})), {("SUA", "pastry"): 40.0})
	la("kem đủ: không cần sữa", _gon(nlk.no_cong_thuc(viec, ct, {}, bep, {"KEM": 200})), {})


@ca("v1026 Codex #1005: bán thành phẩm vừa là dòng kế hoạch vừa nằm trong bánh khác: dòng của nó giữ đúng phần cần, tồn dư vẫn trừ cho bánh")
def _():
	ct = {"B-A": _bom(1, ("KEM", 50, "B-KEM")), "B-KEM": _bom(100, ("SUA", 80, ""))}
	bep = {"A": "pastry", "KEM": "pastry"}

	def can(gom, ton):
		viec, con = nlk.viec_con_lam(gom, ton)
		return _gon(nlk.no_cong_thuc(viec, ct, {}, bep, con))
	gom = {("KEM", "B-KEM"): (10, 0), ("A", "B-A"): (1, 0)}
	la("cần riêng 10, bánh cần 50, có 100: không xin gì", can(gom, {"KEM": 100}), {})
	la("có 30: thiếu 30 kem, cần 24 sữa", can(gom, {"KEM": 30}), {("SUA", "pastry"): 24.0})
	la("có 5: dòng riêng dùng hết, còn thiếu 55, cần 44 sữa", can(gom, {"KEM": 5}), {("SUA", "pastry"): 44.0})
	la("dòng riêng đã làm xong 10 và còn trong kho: không tính 10 đó cho bánh",
		can({("KEM", "B-KEM"): (10, 10), ("A", "B-A"): (1, 0)}, {"KEM": 10}), {("SUA", "pastry"): 40.0})
	viec, con = nlk.viec_con_lam({("KEM", "B1"): (10, 0), ("KEM", "B2"): (10, 0)}, {"KEM": 15})
	la("cùng mã hai công thức: chia tồn, không bỏ phần dư", ([v["sl"] for v in viec], con), ([0.0, 5.0], {"KEM": 0.0}))


def _tinh(cong_thuc, mac_dinh, tat, ton, ke):
	"""Chạy thật tinh() trên hồ sơ món và tồn giả. ke: [(mã, bom, số)]. Kem, sữa ở bếp Pastry."""
	from vagabond import ke_hoach_sx as khsx
	mon = {m: {"ten": "Tên " + m, "dvt": "Gram", "tat": int(m in tat), "quan_ton": 1, "loai": loai} for m, loai in (("A", ""), ("KEM", "btp"), ("SUA", "nvl"))}
	doc = {"po_items": [_Dong(item_code=m, bom_no=b, planned_qty=s, produced_qty=0) for m, b, s in ke]}
	with patch.object(nlk, "_bom_dang_dung", lambda goc: (cong_thuc, mac_dinh)), \
			patch.object(nlk, "_ho_so", lambda cac: (mon, {"A": "pastry", "KEM": "pastry"})), \
			patch.object(khsx, "_kho_bep", lambda: [BEP]), \
			patch.object(khsx, "_ton_hien_tai", lambda cac, kho: {m: s for m, s in ton.items() if m in cac}), \
			patch.object(ksx, "ten_kho_cua", lambda b, c, *a: BEP if b == "pastry" else None), \
			patch.object(nlk.frappe, "db", NS(exists=lambda *a: True), create=True):
		xin, rieng, _ten = nlk.tinh(doc)
	return [(d["ma"], round(d["can"], 4)) for d in xin], [(d["ma"], d["vi"], d["cua"]) for d in rieng]


class _Dong(dict):
	__getattr__ = dict.get


@ca("v1026 Codex #1005: công thức chỉ định bán thành phẩm không có công thức mặc định thì tồn của nó vẫn được trừ")
def _():
	ct = {"B-A": _bom(1, ("KEM", 50, "B-KEM")), "B-KEM": _bom(100, ("SUA", 80, ""))}
	la("có 100 kem, cần 50: không xin", _tinh(ct, {}, (), {"KEM": 100}, [("A", "B-A", 1)]), ([], []))
	la("có 20 kem: xin sữa cho 30", _tinh(ct, {}, (), {"KEM": 20}, [("A", "B-A", 1)]), ([("SUA", 24.0)], []))


@ca("v1026 Codex #1005 CỔNG CHẶN: bán thành phẩm hay bánh đã ngừng dùng thì để riêng, không xin nguyên liệu để làm nó")
def _():
	ct = {"B-A": _bom(1, ("KEM", 50, "B-KEM"), ("SUA", 7, "")), "B-KEM": _bom(100, ("SUA", 80, ""))}
	for ton in ({}, {"KEM": 100}):
		la("kem ngừng: chỉ xin sữa của bánh, nêu kem", _tinh(ct, {}, ("KEM",), ton, [("A", "B-A", 1)]), ([("SUA", 7.0)], [("KEM", nlk.TAT, ["A"])]))
	la("kem ngừng, công thức mặc định", _tinh({"B-A": _bom(1, ("KEM", 50, "")), "B-KEM": ct["B-KEM"]}, {"KEM": "B-KEM"}, ("KEM",), {}, [("A", "B-A", 1)]),
		([], [("KEM", nlk.TAT, ["A"])]))
	la("chính bánh trong kế hoạch đã ngừng", _tinh(ct, {}, ("A",), {}, [("A", "B-A", 1)]), ([], [("A", nlk.TAT, ["A"])]))
	la("bánh ngừng nhưng đã đủ số: không báo thừa", _tinh(ct, {}, ("A",), {"A": 1}, [("A", "B-A", 1)]), ([], []))


@ca("v1026 bánh chưa khai bếp thì theo bếp của bán thành phẩm con; không nơi nào khai thì để trống, không đoán bừa")
def _():
	ct = {"B-A": _bom(1, ("HOP", 1, ""), ("KEM", 100, "B-KEM")), "B-KEM": _bom(100, ("SUA", 80, ""))}
	viec = [{"ma": "A", "bom": "B-A", "sl": 1}]
	la("theo con", sorted(nlk.no_cong_thuc(viec, ct, {}, {"KEM": "baker"}, {})), [("HOP", "baker"), ("SUA", "baker")])
	la("không ai khai", sorted(nlk.no_cong_thuc(viec, ct, {}, {}, {})), [("HOP", ""), ("SUA", "")])


@ca("v1026 bếp của món: ô trên món trước, trống thì nhóm hàng gần nhất, quầy thì giữ là quầy chứ không leo lên bếp của nhóm cha")
def _():
	mon = [NS(name="A", item_group="N1", custom_bep_phu_trach="Bếp Baker"), NS(name="B", item_group="N1", custom_bep_phu_trach=None),
		NS(name="C", item_group="N2", custom_bep_phu_trach=""), NS(name="D", item_group="LA", custom_bep_phu_trach=None)]
	cay = ({"GOC": "Bếp Pastry", "N2": "Quầy D1"}, {"N1": "GOC", "N2": "GOC"})
	with patch.object(nlk.frappe, "get_all", lambda *a, **k: mon, create=True), patch.object(ksx, "_cay_nhom_hang", lambda: cay):
		la("bốn món", nlk._chu_bep({"A", "B", "C", "D"}), {"A": "Bếp Baker", "B": "Bếp Pastry", "C": "Quầy D1", "D": ""})


@ca("v1026 công thức tự trỏ vào nhau hay số ra bằng 0 thì dừng, không treo máy")
def _():
	vong = {"B-A": _bom(1, ("B", 1, "B-B")), "B-B": _bom(1, ("A", 1, "B-A"), ("SUA", 3, ""))}
	ra = nlk.no_cong_thuc([{"ma": "A", "bom": "B-A", "sl": 2}], vong, {}, {"A": "pastry"}, {})
	la("vẫn ra sữa", _gon(ra)[("SUA", "pastry")], 6.0)
	la("số ra 0", nlk.no_cong_thuc([{"ma": "A", "bom": "B-A", "sl": 2}], {"B-A": _bom(0, ("SUA", 1, ""))}, {}, {"A": "pastry"}, {}), {})


@ca("v1026 CỔNG CHẶN: món đã ngừng dùng, chưa khai bếp, chưa có công thức thì để riêng kèm lý do, các món khác vẫn xin; bao bì và món làm ở quầy không xin ở đây")
def _():
	can = {(m, b): {"can": 10.0, "cua": {"BANH"}} for m, b in (("SUA", "pastry"), ("TAT", "pastry"), ("BOT", ""), ("KEM", "baker"),
		("HOP", "pastry"), ("DIEN", "pastry"), ("CAPHE", "Quầy D1"))}
	mot = lambda ten, loai="nvl", tat=0, quan=1: {"ten": ten, "dvt": "Gram", "tat": tat, "quan_ton": quan, "loai": loai}
	mon = {"SUA": mot("Sữa"), "TAT": mot("Mứt cũ", tat=1), "BOT": mot("Bột"), "KEM": mot("Kem", "btp"), "HOP": mot("Hộp", ""),
		"DIEN": mot("Điện", quan=0), "CAPHE": mot("Cà phê")}
	kho = {"pastry": BEP, "baker": BEP2}
	xin, rieng = nlk.chia_dong(can, mon, kho, {"pastry", "baker", "lab"})
	la("chỉ sữa đi", [(d["ma"], d["kho"], d["can"]) for d in xin], [("SUA", BEP, 10.0)])
	la("ba món để riêng, đúng lý do", sorted((d["ma"], d["vi"]) for d in rieng),
		[("BOT", nlk.KHONG_BEP), ("KEM", nlk.CHUA_CONG_THUC), ("TAT", nlk.TAT)])
	cau = " ".join(nlk.cau_rieng(rieng, {"BANH": "Bánh mẫu"}))
	dung("chưa khai bếp thì nêu tên bánh, không nêu nguyên liệu", "Bánh mẫu" in cau and "Bột" not in cau)
	dung("nói chỗ sửa", "Bếp phụ trách" in cau and "Mứt cũ" in cau)
	dung("không hiện mã", "TAT" not in cau and "KEM" not in cau)


@ca("v1026 câu để riêng: quá sáu món thì gộp số còn lại, một món cha chỉ nêu một lần")
def _():
	ds = [{"ma": "M%d" % i, "ten": "Món %d" % i, "cua": ["B"], "vi": nlk.TAT} for i in range(8)]
	la("gộp", nlk.cau_rieng(ds)[0].count("Món"), 6)
	dung("còn hai món", "và 2 món nữa" in nlk.cau_rieng(ds)[0])
	hai = [dict(d, vi=nlk.KHONG_BEP) for d in ds[:2]]
	la("một món cha", nlk.cau_rieng(hai, {"B": "Bánh B"})[0].count("Bánh B"), 1)


# ------------------------------------------------------------ gửi phiếu


def _gui(he, sach, **kw):
	return he.chay([], goi=lambda h: ksx.gui_xin_kho_tong(sach, **kw))


@ca("v1026 CỔNG CHẶN gửi phiếu: một dòng hệ thống không nhận thì chỉ dòng đó bị bỏ, phiếu vẫn đi với phần còn lại và không sót phiếu thử")
def _():
	sach = [{"ma": m, "kho": BEP, "can": 10} for m in ("BOT", "HONG", "SUA")] + [{"ma": "TRUNG", "kho": BEP2, "can": 4}]
	he = _Xin({}, chan=["HONG"])
	kq, nhat = _gui(he, sach, cho_viec="kế hoạch PP-1", may=1)
	la("hai kho hai phiếu, không có phiếu thử nào còn lại", sorted((p.set_warehouse, tuple(i["item_code"] for i in p.items)) for p in he.phieu),
		sorted([(BEP, ("BOT", "SUA")), (BEP2, ("TRUNG",))]))
	la("nêu đúng dòng bị bỏ", [d["ma"] for d in kq["hong"]], ["HONG"])
	la("câu báo không kể món bị bỏ", "Tên HONG" in kq["ghi_chu"], False)
	la("phiếu mang dấu máy soạn", {p.vgb_may_soan for p in he.phieu}, {1})
	he = _Xin({}, chan=["HONG"])
	kq, nhat = _gui(he, [{"ma": "HONG", "kho": BEP, "can": 1}])
	la("chỉ có dòng hỏng: không phiếu, vẫn nêu tên", (kq["ok"], he.phieu, [d["ma"] for d in kq["hong"]]), (0, [], ["HONG"]))


@ca("v1026 phiếu bếp tự bấm không mang dấu máy soạn, nên lịch đêm không đóng nhầm")
def _():
	he = _Xin({})
	_gui(he, [{"ma": "BOT", "kho": BEP, "can": 1}])
	la("dấu", he.phieu[0].vgb_may_soan, 0)


@ca("v1026 nút Xin chuyển nguyên liệu: tính lại lúc bấm, chọn bếp nào chỉ xin bếp đó, phiếu kế hoạch đã huỷ thì chặn")
def _():
	can = [{"ma": "BOT", "bep": "pastry", "kho": BEP, "can": 5}, {"ma": "SUA", "bep": "baker", "kho": BEP2, "can": 7}]
	rieng = [{"ma": "TAT", "ten": "Mứt cũ", "cua": ["B"], "vi": nlk.TAT}]
	goi = []

	def gui(ds, viec, may=0, chi_con_hang=0):
		goi.append(([d["ma"] for d in ds], viec, may))
		return {"phieu": ["MR-1"], "hong": [], "ghi_chu": "Đã gửi."}
	pp = NS(name="PP-1", docstatus=0)
	with patch.object(khsx, "_chan", lambda *a: None), patch.object(khsx.frappe, "get_doc", lambda dt_, t: pp, create=True), \
			patch.object(nlk, "tinh", lambda d: (list(can), list(rieng), {})), patch.object(ksx, "gui_xin_kho_tong", gui):
		kq = khsx.xin_chuyen_nvl("PP-1")
		khsx.xin_chuyen_nvl("PP-1", bep="Baker", gui=1)
		pp.docstatus = 2
		try:
			khsx.xin_chuyen_nvl("PP-1")
			dung("phải chặn phiếu đã huỷ", False)
		except Exception as e:
			dung("báo đã huỷ", "đã huỷ" in str(e))
	la("cả hai bếp, rồi riêng Baker", goi, [(["BOT", "SUA"], "kế hoạch PP-1", 0), (["SUA"], "kế hoạch PP-1", 0)])
	la("có phiếu", (kq["ok"], kq["phieu"]), (1, ["MR-1"]))
	dung("món để riêng nêu tên trong câu báo", "Mứt cũ" in kq["ghi_chu"] and "Mứt cũ" in kq["rieng"][0])


@ca("v1026 bảng nguyên liệu hỏng thì phiếu kế hoạch vẫn lập, không mất cả phiếu")
def _():
	d = NS(ghi=[], set=lambda f, v: d.ghi.append((f, v)))
	with patch.object(nlk, "nap_bang", MagicMock(side_effect=ValueError("hỏng"))), \
			patch.object(khsx.frappe, "log_error", lambda *a, **k: d.ghi.append("log"), create=True), \
			patch.object(khsx.frappe, "get_traceback", lambda: "", create=True):
		khsx._nap_nvl(d)
	la("để trống và ghi lỗi", d.ghi, [("mr_items", []), "log"])


# ------------------------------------------------------------ lịch 00:15


@ca("v1026 lịch 00:15: đóng phiếu cũ TRƯỚC khi tính, tin phiếu về nhóm Kho, món để riêng về nhóm Bếp, một ngày một lần")
def _():
	viec, tin, da = [], [], set()
	mr = NS(set_from_warehouse="Kho tổng", set_warehouse="Kho bếp", items=[1, 2])
	kq = {"phieu": ["MR-1"], "rieng": ["1 món, đã ngừng dùng: Mứt cũ."]}
	with patch.object(vtd, "_lam_mot_lan", lambda k: k in da), patch.object(vtd, "_danh_dau", da.add), \
			patch.object(vtd, "_chua_bao", lambda k: k not in da), patch.object(vtd, "_da_bao", da.add), \
			patch.object(khsx, "_phieu_cua_ngay", lambda n: "PP-1"), \
			patch.object(nlk, "dong_phieu_cu", lambda: viec.append("dong")), \
			patch.object(khsx, "xin_chuyen_nvl", lambda t, may=0: viec.append(("xin", may)) or kq), \
			patch.object(vtd.frappe, "db", NS(commit=lambda: None), create=True), \
			patch.object(vtd.frappe, "get_doc", lambda *a: mr, create=True), patch.object(vtd, "_url", lambda d: d), \
			patch.object(vtd.kenh_zalo, "bao_hoac_ghi_loi", lambda l, nhom, t, dong, **k: tin.append((nhom, k["ma_tin"], " ".join(dong)))):
		for _i in range(2):
			vtd.lam_chuyen_nvl({"gio": "00:15"}, dt.datetime(2026, 12, 25, 0, 15))
	la("đóng trước, xin sau, chỉ một lần", viec, ["dong", ("xin", 1)])
	la("hai tin, đúng nhóm", [t[:2] for t in tin], [("kho", "kho_chuyen_nvl_may_soan"), ("san_xuat", "bep_thieu_nvl_ngay_mai")])
	dung("tin Bếp nêu món", "Mứt cũ" in tin[1][2])
