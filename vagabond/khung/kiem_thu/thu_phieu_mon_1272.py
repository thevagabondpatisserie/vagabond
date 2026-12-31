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


def _sua(cu, da_in, moi):
	"""Sửa bill như pos_sua_don: `moi` là [(tên dòng cũ hay "", dòng)]. Trả (món nước
	trên bill mới, sổ đã in sau khi sửa)."""
	dong_cu = p.dong_sua(cu)
	giu = {ten: p.dong_sua([d])[0][1] for ten, d in moi if ten}
	mon = _mon(*[d for _t, d in moi])
	them = p.dieu_chinh_sua(dong_cu, giu, mon, da_in)
	return mon, p.cong_da_in([[list(k) + [v] for k, v in da_in.items()], them]), them


def _ten(ten, d):
	return dict(d, name=ten)


@ca("1272 bớt ly đã in rồi khách gọi lại đúng ly đó: phiếu vẫn ra, không bị coi là đã in")
def _():
	cu = [_ten("d1", _dong("NUTR01", 2, "Ít đá")), _ten("d2", _dong("NUCF01", 1))]
	da_in = p.cong_da_in([_in(_mon(*cu))])
	mon, sau, them = _sua(cu, da_in, [("d1", _dong("NUTR01", 1, "Ít đá"))])
	la("ghi đúng phần bớt", sorted(them), [["NUCF01", "", "", -1.0], ["NUTR01", "Ít đá", "", -1.0]])
	la("chưa gọi lại: không in", _gon(p.con_lai(mon, sau)), [])
	la("gọi lại: ra đúng một", _gon(p.con_lai(_mon(_dong("NUTR01", 2, "Ít đá")), sau)), [("NUTR01", "Ít đá", "", 1.0)])
	la("sửa mà không đổi ly nào thì không ghi", _sua(cu, da_in, [("d1", cu[0]), ("d2", cu[1])])[2], [])


@ca("1272 Codex PR #1322: đổi tuỳ chọn ly đã in rồi gọi thêm ly giống ly CŨ, phiếu ra đúng ly mới; cả khi đổi và thêm trong một lần sửa, khi ly đổi chưa in, khi bỏ ly cũ thay ly khác")
def _():
	it, ko = _dong("NUTR01", 1, "Ít đá"), _dong("NUTR01", 1, "Không đá")
	cu = [_ten("d1", it)]
	da_in = p.cong_da_in([_in(_mon(it))])
	mon, sau, _t = _sua(cu, da_in, [("d1", ko)])
	la("chỉ đổi: không ra tờ nào", _gon(p.con_lai(mon, sau)), [])
	la("thêm ly Ít đá sau đó", _gon(p.con_lai(_mon(ko, it), sau)), [("NUTR01", "Ít đá", "", 1.0)])
	mon, sau, _t = _sua(cu, da_in, [("d1", ko), ("", it)])
	la("đổi và thêm trong một lần sửa", _gon(p.con_lai(mon, sau)), [("NUTR01", "Ít đá", "", 1.0)])
	hai = [_ten("d1", it), _ten("d2", it)]
	mon, sau, _t = _sua(hai, da_in, [("d1", it), ("d2", ko)])
	la("ly dưới chưa in mà đổi: ra ly đã đổi", _gon(p.con_lai(mon, sau)), [("NUTR01", "Không đá", "", 1.0)])
	mon, sau, _t = _sua(cu, da_in, [("", ko)])
	la("bỏ ly cũ, bấm ly khác: ly mới phải ra phiếu", _gon(p.con_lai(mon, sau)), [("NUTR01", "Không đá", "", 1.0)])
	bon = [_ten("d1", _dong("NUTR01", 3, "Ít đá"))]
	mon, sau, _t = _sua(bon, p.cong_da_in([_in(_mon(*bon))]), [("d1", _dong("NUTR01", 1, "Không đá")), ("", it)])
	la("đổi kèm bớt số lượng, thêm ly cũ", _gon(p.con_lai(mon, sau)), [("NUTR01", "Ít đá", "", 1.0)])


@ca("1272 pos_sua_don ghi sổ phiếu trước khi nhả bản sửa: chờ khoá, commit, đọc lại rồi mới ghi; khoá bận hay lỗi thì bill vẫn sửa được")
def _():
	it, ko = _dong("NUTR01", 1, "Ít đá"), _dong("NUTR01", 1, "Không đá")
	vet, so = [], [_in(_mon(it))]
	co = {"khoa": True, "hong": False}

	def ghi(name, cach, ds):
		if co["hong"]:
			raise ValueError("hỏng")
		vet.append("ghi")
		so.append(ds)

	def da_in(n):
		vet.append("đọc")
		return p.cong_da_in(so), ""

	db = types.SimpleNamespace(commit=lambda: vet.append("commit"))
	with patch.object(p.frappe, "db", db), patch.object(p.frappe, "log_error", lambda *a: vet.append("log"), create=True), \
			patch.object(p.frappe, "get_traceback", lambda: "", create=True), \
			patch.object(g, "_lay_khoa", lambda t, s: vet.append("khoá") or co["khoa"]), patch.object(g, "_nha_khoa", lambda t: vet.append("nhả")), \
			patch.object(p, "_mon", lambda n: _mon(ko)), patch.object(p, "_da_in", da_in), patch.object(p, "_ghi", ghi):
		cu, moi = p.dong_sua([_ten("d1", it)]), {"d1": p.dong_sua([ko])[0][1]}
		p.chot_sua("HD1", cu, moi)
		la("thứ tự", vet, ["khoá", "commit", "đọc", "ghi", "commit", "nhả"])
		la("sổ theo ly đã đổi", _gon(p.con_lai(_mon(ko, it), p.cong_da_in(so))), [("NUTR01", "Ít đá", "", 1.0)])
		del vet[:], so[1:]
		co["hong"] = True
		p.chot_sua("HD1", cu, moi)
		la("ghi hỏng: ghi lỗi, nhả khoá, không ném", vet, ["khoá", "commit", "đọc", "log", "nhả"])
		del vet[:]
		co["khoa"] = False
		p.chot_sua("HD1", cu, moi)
		la("khoá bận: không ném", vet, ["khoá", "log"])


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
