# -*- coding: utf-8 -*-
"""Ca kiểm v1230: lượt đêm tự chuyển nguyên liệu món pha tại quầy về kho quầy. Dữ liệu giả cùng dạng."""

from datetime import datetime

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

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


def _chia(xin, ton, dem=None, goi=None):
	return T.chia_ve_quay(xin, NGUON, lambda m, k, moc: ton.get((m, k, moc), 0) if moc else ton.get((m, k)), goi or {"SUA": 1000, "MUOI": 500}, GOC, dem)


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
