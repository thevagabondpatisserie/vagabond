"""v1272: mỗi lượt gọi chỉ in món của lượt đó, món đã ra phiếu không tự in lại.

Anh Việt 31/12/2026: khách vào sau quét QR gọi thêm mà quầy bar nhận lại phiếu của
món đã ra. Phép tính phần chưa in chạy trên hàm thật của phieu_mon; chuỗi bấm nút ở
hanh_vi/phieu_mon_1272.js; khoá và bảng thật ở kiem_that/thu_phieu_mon_1272.py.
"""
import pathlib
import re
import subprocess
import sys
import types
from unittest.mock import patch

from vagabond import goi_mon_ban as g
from vagabond import phieu_mon as p
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_goi_mon_ban_638 import BH

GOC = pathlib.Path(__file__).resolve().parents[3]
mo_ta_dong = BH.mo_ta_dong

NHOM = {"NUTR01": "Trà", "NUCF01": "Cà phê", "KEM01": "Ice Cream - Kem", "BAWC01": "Bánh lạnh"}


def _dong(ma, sl, tc="", gc="", cb=""):
	return {"item_code": ma, "item_name": ma, "qty": sl, "description": mo_ta_dong(ma, cb, tc, gc) or ma}


def _mon(*dong):
	return p.mon_cua_bill(dong, NHOM, p._la_nuoc)


def _gon(ds):
	return [(m["item_code"], ", ".join(m["tc"]), m["gc"], m["qty"]) for m in ds]


def _luot(ma, sl, tc=None, tp=None):
	return {"ma": ma, "ten": ma, "sl": sl, "gia": 1000, "tc": tc or [], "tp": tp or []}


def _in(ds):
	"""Lần in ghi vào sổ: đúng dạng `lay` ghi."""
	return [[*p.khoa(m["item_code"], m["tc"], m["gc"]), m["qty"]] for m in ds]


@ca("1272 hai lượt QR đã nhận: in hoá đơn không ra món nước nào nữa, cả khi hai lượt trùng món, có topping, có combo")
def _():
	l1 = [_luot("NUTR01", 2, ["Ít đá", "50% đường"]), _luot("BAWC01", 1)]
	l2 = [_luot("NUTR01", 1, ["Ít đá", "50% đường"]), _luot("NUCF01", 1, [], [{"ma": "NUTP01", "ten": "Trân châu", "gia": 1}])]
	l3 = [dict(_luot("KMCB01", 2), thanh_phan=[{"ma": "NUTR01", "ten": "Trà", "sl": 1}, {"ma": "BAWC01", "ten": "Bánh", "sl": 1}])]
	bill = []
	for l in (l1, l2):
		bill += [_dong(d["item_code"], d["qty"], d["tuy_chon"]) for d in g.dong_hoa_don(l)]
	bill += [_dong("NUTR01", 2, cb="KMCB01 - Bộ trà bánh"), _dong("BAWC01", 2, cb="KMCB01 - Bộ trà bánh")]
	da_in = p.cong_da_in([p.mon_cua_luot(x) for x in (l1, l2, l3)])
	la("không còn gì để in", _gon(p.con_lai(_mon(*bill), da_in)), [])
	la("lượt ba chưa ra giấy: chỉ còn đúng món nước của lượt ba", _gon(p.con_lai(_mon(*bill), p.cong_da_in([p.mon_cua_luot(x) for x in (l1, l2)]))),
		[("NUTR01", "", "", 2.0)])


@ca("1272 thu ngân thêm món vào bill đã in: chỉ ra phần thêm, đúng tuỳ chọn của ly thêm; bill chưa in lần nào ra đủ, bỏ bánh, có kem")
def _():
	m1 = _mon(_dong("NUTR01", 2, "Ít đá"), _dong("BAWC01", 1), _dong("KEM01", 1))
	la("lần đầu ra đủ món nước", _gon(p.con_lai(m1, {})), [("NUTR01", "Ít đá", "", 2.0), ("KEM01", "", "", 1.0)])
	da_in = p.cong_da_in([_in(m1)])
	m2 = _mon(_dong("NUTR01", 3, "Ít đá"), _dong("KEM01", 1), _dong("NUTR01", 1, "Không đá", "ly giấy"))
	la("chỉ phần thêm", _gon(p.con_lai(m2, da_in)), [("NUTR01", "Ít đá", "", 1.0), ("NUTR01", "Không đá", "ly giấy", 1.0)])


@ca("1272 chỉ sửa ghi chú hay tuỳ chọn của ly đã in: không tự ra thêm tờ; vừa sửa vừa thêm một ly thì chỉ ra một ly")
def _():
	da_in = p.cong_da_in([_in(_mon(_dong("NUTR01", 2, "Ít đá")))])
	la("đổi tuỳ chọn", _gon(p.con_lai(_mon(_dong("NUTR01", 2, "Không đá")), da_in)), [])
	la("đổi và thêm một", _gon(p.con_lai(_mon(_dong("NUTR01", 2, "Không đá"), _dong("NUTR01", 1, "50% đường")), da_in)),
		[("NUTR01", "50% đường", "", 1.0)])


@ca("1272 bớt ly đã in rồi khách gọi lại đúng ly đó: phiếu vẫn ra, không bị coi là đã in")
def _():
	da_in = p.cong_da_in([_in(_mon(_dong("NUTR01", 2, "Ít đá"), _dong("NUCF01", 1)))])
	con = _mon(_dong("NUTR01", 1, "Ít đá"))
	bot = p.phan_bot(con, da_in)
	la("ghi đúng phần bớt", sorted(bot), [["NUCF01", "", "", -1.0], ["NUTR01", "Ít đá", "", -1.0]])
	sau = p.cong_da_in([[list(k) + [v] for k, v in da_in.items()], bot])
	la("chưa gọi lại: không in", _gon(p.con_lai(con, sau)), [])
	la("gọi lại: ra đúng một", _gon(p.con_lai(_mon(_dong("NUTR01", 2, "Ít đá")), sau)), [("NUTR01", "Ít đá", "", 1.0)])
	la("không bớt món nào thì không ghi", p.phan_bot(_mon(_dong("NUTR01", 2, "Không đá"), _dong("NUCF01", 1)), da_in), [])


@ca("1272 luật món nước ở máy chủ trùng màn quầy: mã NU hoặc nhóm nước")
def _():
	la("mã NU, nhóm nước, bánh, topping", [p._la_nuoc("NUXX1", ""), p._la_nuoc("KEM1", "Ice Cream - Kem"), p._la_nuoc("BA1", "Bánh lạnh"), p._la_nuoc("TP1", "Topping")],
		[True, True, False, False])


@ca("1272 màn quầy (node, mã nguồn thật): gọi thêm chỉ in món mới, in hoá đơn không in lại món đã ra, bấm tay thì hỏi, kẹt giấy trả phần món")
def _():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/phieu_mon_1272.js"], cwd=GOC, capture_output=True, text=True, timeout=90)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ số ca", int(re.search(r"(\d+) ca dat, 0 ca hong", r.stdout).group(1)) >= 7)


@ca("1272 hai máy cùng bấm in một bill: máy sau chờ khoá rồi đọc lại sổ, không ra tờ thứ hai; giấy không ra thì phần món về chưa in; bill huỷ không in")
def _():
	mon = _mon(_dong("NUTR01", 2, "Ít đá"))
	# so: đã chốt vào cơ sở dữ liệu; anh: ảnh chụp giao dịch của máy đang chạy,
	# chỉ mới lại ở commit, như REPEATABLE READ của MariaDB.
	so, anh, giu, may_kia = [], {"ds": []}, [], [True]

	def lay_khoa(ten, giay):
		if may_kia.pop() if may_kia else False:
			so.append(["may-kia", _in(mon)])
		giu.append(ten)
		return True

	def commit():
		anh["ds"] = list(so)

	def ghi(name, cach, ds):
		so.append(["may-nay", ds])
		return "may-nay"

	bill = {"vgb_huy": 0}
	bh = types.SimpleNamespace(_kiem_quyen_ban=lambda: None, _pos_lay=lambda n: bill)
	db = types.SimpleNamespace(commit=commit, get_value=lambda *a, **k: {"vgb_quay": "TCV", "vgb_so_ban": "5"})
	import vagabond

	cu = vagabond.__dict__.get("ban_hang")
	vagabond.ban_hang = bh
	try:
		with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(p.frappe, "db", db), \
				patch.object(g, "_lay_khoa", lay_khoa), patch.object(g, "_nha_khoa", giu.remove), \
				patch.object(p, "_mon", lambda n: mon), patch.object(p, "_ghi", ghi), \
				patch.object(p, "_da_in", lambda n: (p.cong_da_in([x[1] for x in anh["ds"]]), "2026-12-31 09:15:00" if anh["ds"] else "")):
			r = p.lay("HD1")
			la("máy sau không ra tờ trùng", (r["mon"], r["da_co"], r["luc"], len(so)), ([], 1, "09:15", 1))
			la("nhả hết khoá", giu, [])
			so.clear()
			r = p.lay("HD1")
			la("tờ kia không ra giấy: lấy lại đủ, có ghi sổ", (_gon(r["mon"]), r["lo"], len(so)), ([("NUTR01", "Ít đá", "", 2.0)], "may-nay", 1))
			bill["vgb_huy"] = 1
			so.clear()
			la("bill huỷ", (p.lay("HD1")["huy"], so), (1, []))
	finally:
		if cu is None:
			del vagabond.ban_hang
		else:
			vagabond.ban_hang = cu
