# -*- coding: utf-8 -*-
"""Ca kiểm v1230: lượt đêm tự chuyển nguyên liệu món pha tại quầy về kho quầy. Dữ liệu giả cùng dạng."""

from datetime import datetime

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import may_ghi_sx as M  # noqa: E402
from vagabond import tu_chuyen_nvl as T  # noqa: E402

GOC, LAB, BEP, QUAY = "Kho tổng thử", "Kho Lab thử", "Bếp thử", "Kho quầy thử"
NGUON = [GOC, LAB, BEP]


def _t(gio, ngay=2):
	return datetime(2027, 1, ngay, gio, 0, 0)


@ca("v1230 phần quầy thiếu: tồn đang có trừ cho hoá đơn cũ trước, phần thiếu thuộc hoá đơn mới; đủ tồn thì không thiếu; tồn âm tính là 0")
def _thieu():
	a, b = (_t(9), "HD-A"), (_t(15), "HD-B")
	can = {("SUA", QUAY): {a: 200.0, b: 100.0}}
	la("còn 250", T.con_thieu_o_quay(can, {("SUA", QUAY): 250}), [{"ma": "SUA", "kho": QUAY, "phan": [(b, 50.0)]}])
	la("còn 150", T.con_thieu_o_quay(can, {("SUA", QUAY): 150}), [{"ma": "SUA", "kho": QUAY, "phan": [(a, 50.0), (b, 100.0)]}])
	la("đủ", T.con_thieu_o_quay(can, {("SUA", QUAY): 300}), [])
	la("không có dòng tồn, tồn âm", [sum(s for _, s in T.con_thieu_o_quay(can, t)[0]["phan"]) for t in ({}, {("SUA", QUAY): -40})], [300.0, 300.0])


def _x(ma, *phan):
	return {"ma": ma, "kho": QUAY, "phan": [((luc, "HD-%d" % i), so) for i, (luc, so) in enumerate(phan)]}


def _chia(xin, ton, dem=None, goi=None, cung=None, khop=()):
	return T.chia_theo_dem(xin, NGUON, lambda m, k, moc: ton.get((m, k, moc), 0) if moc else ton.get((m, k)), goi or {"SUA": 1000, "MUOI": 500}, GOC, dem, cung, khop)


@ca("v1230 chia nguồn cho quầy: Kho tổng nguyên hộp, Lab đúng số, món nào có thì chuyển món đó, món hết thì nêu số còn thiếu")
def _nguon():
	la("nguyên hộp", _chia([_x("SUA", (_t(9), 30))], {("SUA", GOC): 3000}), ({(GOC, QUAY, None): {"SUA": 1000.0}}, {}))
	la("Lab đúng số", _chia([_x("SOT", (_t(9), 30))], {("SOT", LAB): 500}), ({(LAB, QUAY, None): {"SOT": 30.0}}, {}))
	la("một món hết không kéo món kia", _chia([_x("SOT", (_t(9), 30)), _x("SUA", (_t(9), 5))], {("SUA", GOC): 3000}),
		({(GOC, QUAY, None): {"SUA": 1000.0}}, {("SOT", QUAY): 30.0}))
	la("còn ít: chuyển phần có", _chia([_x("SUA", (_t(9), 1500))], {("SUA", GOC): 1000, ("SUA", BEP): 200}),
		({(GOC, QUAY, None): {"SUA": 1000.0}, (BEP, QUAY, None): {"SUA": 200.0}}, {("SUA", QUAY): 300.0}))
	la("chưa khai quy cách: Kho tổng đứng yên", _chia([_x("THAN", (_t(9), 3))], {("THAN", GOC): 880}), ({}, {("THAN", QUAY): 3.0}))
	la("một hộp cho hai lần bán", _chia([_x("SUA", (_t(9), 400), (_t(10), 500))], {("SUA", GOC): 3000}), ({(GOC, QUAY, None): {"SUA": 1000.0}}, {}))
	hai = [_x("SUA", (_t(9), 30)), dict(_x("SUA", (_t(9), 30)), kho="Quầy hai")]
	la("hai quầy không lấy trùng một hộp", _chia(hai, {("SUA", GOC): 1000}), ({(GOC, QUAY, None): {"SUA": 1000.0}}, {("SUA", "Quầy hai"): 30.0}))


@ca("v1230 kho xuất kiểm kê sau lúc bán: ghi ngay trước lần đếm; bán sau lần đếm thì ghi giờ này; phần dư của hộp trước dùng tiếp, không mở thêm hộp")
def _kiem_ke():
	c = _t(12)
	dem = {("SUA", GOC): [c]}
	ton = {("SUA", GOC, c): 5000, ("SUA", GOC): 4000}
	la("bán trước lần đếm", _chia([_x("SUA", (_t(9), 30))], ton, dem), ({(GOC, QUAY, c): {"SUA": 1000.0}}, {}))
	la("bán sau lần đếm", _chia([_x("SUA", (_t(15), 30))], ton, dem), ({(GOC, QUAY, None): {"SUA": 1000.0}}, {}))
	la("bán đúng lúc đếm: tính là sau", _chia([_x("SUA", (c, 30))], ton, dem), ({(GOC, QUAY, None): {"SUA": 1000.0}}, {}))
	la("cả hai, hộp trước còn dư", _chia([_x("SUA", (_t(9), 30), (_t(15), 900))], ton, dem), ({(GOC, QUAY, c): {"SUA": 1000.0}}, {}))
	la("cả hai, phải mở hộp nữa", _chia([_x("SUA", (_t(9), 30), (_t(15), 990))], ton, dem),
		({(GOC, QUAY, c): {"SUA": 1000.0}, (GOC, QUAY, None): {"SUA": 1000.0}}, {}))
	la("trước lần đếm kho đã hết: tìm kho khác, không lấy hàng về sau", _chia([_x("SUA", (_t(9), 30))], {("SUA", GOC): 4000, ("SUA", BEP): 100}, dem),
		({(BEP, QUAY, None): {"SUA": 30.0}}, {}))
	hai = _t(18)
	la("hai lần đếm: lần đầu tiên sau lúc bán", _chia([_x("SUA", (_t(9), 30))], ton, {("SUA", GOC): [c, hai]})[0], {(GOC, QUAY, c): {"SUA": 1000.0}})


@ca("v1230 kho xuất đếm KHỚP sổ sau lúc bán: không lấy ở kho đó cho phần bán trước lần đếm, tìm kho khác; phần bán sau lần đếm vẫn lấy (Codex #1257)")
def _khop():
	c = _t(12)
	dem, khop = {("SUA", GOC): [c]}, {("SUA", GOC, c)}
	ton = {("SUA", GOC): 4000, ("SUA", GOC, c): 4000}
	la("không còn kho nào", _chia([_x("SUA", (_t(9), 30))], ton, dem, khop=khop), ({}, {("SUA", QUAY): 30.0}))
	la("bếp có", _chia([_x("SUA", (_t(9), 30))], {**ton, ("SUA", BEP): 100}, dem, khop=khop), ({(BEP, QUAY, None): {"SUA": 30.0}}, {}))
	la("bán sau lần đếm vẫn lấy", _chia([_x("SUA", (_t(9), 30), (_t(15), 40))], ton, dem, goi={"SUA": 40}, khop=khop), ({(GOC, QUAY, None): {"SUA": 40.0}}, {("SUA", QUAY): 30.0}))


@ca("v1230 bếp: phần thiếu chia theo lần bán, tồn bếp dùng cho bánh bán trước; mã theo hãng cũng theo lần đếm của đúng mã đó")
def _bep():
	a, b, c = _t(9), _t(15), _t(12)
	la("thiếu 260 trên 660 của hai bánh", T.phan_thieu(260, 660, [(a, 1), (b, 1)]), [((b,), 260.0)])
	la("thiếu 500: 170 của bánh đầu", T.phan_thieu(500, 660, [(a, 1), (b, 1)]), [((a,), 170.0), ((b,), 330.0)])
	la("không rõ lúc bán", T.phan_thieu(260, 660, None), [((None,), 260)])
	xin = [dict(_x("WHIP"), phan=[((a,), 170.0), ((b,), 330.0)])]
	ton = {("ELLE", GOC): 4000, ("ELLE", GOC, c): 5000}
	la("mã hãng, hộp trước lần đếm phủ cả hai", _chia(xin, ton, {("ELLE", GOC): [c]}, {"ELLE": 1000}, {"WHIP": ["WHIP", "ELLE"]}), ({(GOC, QUAY, c): {"ELLE": 1000.0}}, {}))
	phan = [((a, "HD-A"), 2), ((b, "HD-B"), 3)]
	la("hai bánh đầu, ba bánh sau", (M.phan_cua_me(phan, 0, 2), M.phan_cua_me(phan, 2, 3)), ([(a, 2)], [(b, 3)]))
	la("bỏ một, lấy hai", M.phan_cua_me(phan, 1, 2), [(a, 1), (b, 1)])
	la("giờ sớm trước, giờ của lượt sau cùng", [k[2] for k, _ in T.theo_thu_tu({("K", "Q", None): 1, ("K", "Q", b): 1, ("K", "Q", a): 1})], [a, b, None])
