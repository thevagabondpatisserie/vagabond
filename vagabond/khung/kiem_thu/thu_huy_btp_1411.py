# -*- coding: utf-8 -*-
"""v1416 Xuất huỷ bán thành phẩm không tồn, chia tiền huỷ, đọc giấy báo huỷ (anh Việt 02/01/2027). Dữ liệu giả."""

import contextlib
import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import giay_bep_so_banh_thuan as SB, giay_huy_thuan as T, huy_btp as H, tin_tai_chinh as ttc, xuat_kho  # noqa: E402

DAY = Path(__file__).resolve().parent
NL, TP = "Kho NL", "Kho TP"
# Cốt: 100 g gồm 60 g bột, 40 g kem; kem là bán thành phẩm: 100 g gồm 50 g sữa, 50 g bơ.
CT = {"COT": {"BOT": 0.6, "KEM": 0.4}, "KEM": {"SUA": 0.5, "BO": 0.5}}


def _tp(m, sl):
	return [{"ma": k, "sl": v * sl, "ton": 1} for k, v in CT[m].items()] if m in CT else None


def _tach(ton, sl=1000, dem=(), **k):
	con = H.Con(lambda m, kho: ton.get((m, kho), 0))
	return H.tach("COT", sl, _tp, [NL], con, lambda m, kho: (m, kho) in dem, **k), con


@ca("v1416 tách mẻ huỷ: trừ bán thành phẩm con còn tồn trước, phần thiếu mới tách tiếp; kho thiếu thì trừ phần có, không âm")
def _tach_tang():
	(tru, chua), con = _tach({("BOT", NL): 5000, ("KEM", NL): 100, ("SUA", NL): 500, ("BO", NL): 50})
	la("trừ", [(d["ma"], d["sl"]) for d in tru], [("BOT", 600.0), ("KEM", 100), ("SUA", 150.0), ("BO", 50)])
	la("thiếu", [(d["ma"], d["sl"], d["ly_do"]) for d in chua], [("BO", 100.0, H.THIEU)])
	la("không kho nào âm", min(con.so.values()) >= 0, True)


@ca("v1416 tách mẻ huỷ: nguyên liệu đã kiểm kê sau lúc làm mẻ thì không trừ, ghi lại; mã nguyên cái thì tròn")
def _tach_dem():
	(tru, chua), _c = _tach({("BOT", NL): 5000, ("KEM", NL): 5000}, dem={("KEM", NL)})
	la("chỉ trừ bột", [(d["ma"], d["sl"]) for d in tru], [("BOT", 600.0)])
	la("kem đã đếm", [(d["ma"], d["ly_do"]) for d in chua], [("KEM", H.DEM)])
	(tru, _), _c = _tach({("BOT", NL): 5000, ("KEM", NL): 5000}, sl=101, nguyen=lambda m: m == "KEM")
	la("40,4 cái thành 40", [d["sl"] for d in tru if d["ma"] == "KEM"], [40.0])


@ca("v1416 tách mẻ huỷ: kiểm kê xét theo từng kho. Kho dự phòng đã đếm không làm kho đang huỷ hết phải trừ")
def _dem_tung_kho():
	def t(ton, dem):
		return H.tach("KEM", 200, _tp, [NL, TP], H.Con(lambda m, k: ton.get((m, k), 0)), lambda m, k: (m, k) in dem)
	la("kho chọn đủ tồn, chưa đếm: trừ hết ở đó", t({("SUA", NL): 1000, ("BO", NL): 1000}, {("SUA", TP), ("BO", TP)}),
		([{"ma": "SUA", "kho": NL, "sl": 100.0}, {"ma": "BO", "kho": NL, "sl": 100.0}], []))
	la("kho chọn có một phần, phần còn lại thuộc kho đã đếm", t({("SUA", NL): 30, ("SUA", TP): 500, ("BO", NL): 100}, {("SUA", TP)}),
		([{"ma": "SUA", "kho": NL, "sl": 30}, {"ma": "BO", "kho": NL, "sl": 100.0}], [{"ma": "SUA", "kho": TP, "sl": 70.0, "ly_do": H.DEM}]))
	la("kho chọn đã đếm: không lấy sang kho kia", t({("SUA", TP): 500, ("BO", NL): 100}, {("SUA", NL)})[1], [{"ma": "SUA", "kho": NL, "sl": 100.0, "ly_do": H.DEM}])


def _tinh(ton, dem, hut, ma="COT", sl=1000, da_ghi=(), chan=None, **k):
	"""Chạy tinh() thật, chỉ thay các phép đọc. dem: {(mã, kho): giờ đếm}; hut: {(mã, kho): số thiếu}."""
	from vagabond import may_ghi_sx, moc_dem

	with patch.object(H, "_la_btp", lambda ds: {m for m in ds if m in CT}), patch.object(H, "_thanh_phan_cua", lambda ct: _tp), patch.object(H, "_cac_kho", lambda m, kho, ct: [kho]), \
			patch.object(H, "_ton", lambda m, kho: ton.get((m, kho), 0)), patch.object(H, "_nguyen", lambda m: False), patch.object(H, "_gia", lambda m: 1), patch.object(may_ghi_sx, "_kho_nguon", lambda *a: None), \
			patch.object(H, "now_datetime", lambda: LUC), patch.object(xuat_kho, "_chan_qua_ton", chan or (lambda *a: None)), patch.object(H, "chua_tru", lambda *a: list(da_ghi)), \
			patch.object(fr.db, "get_value", lambda *a, **k: None), patch.object(fr, "get_cached_value", lambda *a: "", create=True), \
			patch.object(moc_dem, "cac_lan_dem", lambda cap, tu: {c: [x] for c, x in dem.items() if c in cap}), \
			patch.object(moc_dem, "cac_lan_hut", lambda cap, tu: {c: [(dem[c], x)] for c, x in hut.items() if c in cap}):
		r = H.tinh(NL, [{"ma": ma, "sl": sl}], "CT", **k)
	_tinh.chua = r["chua"]
	return [(d["ma"], d["sl"]) for d in r["dong"]], [(d["ma"], d["sl"], d["ly_do"]) for d in r["chua"]], r["lan_dem"]


LUC = dt.datetime(2027, 1, 2, 12, 0)
DU = {(m, NL): 5000 for m in ("BOT", "SUA", "BO")}


@ca("v1416 tách mẻ huỷ: bán thành phẩm đã kiểm kê thiếu thì nguyên liệu của nó không trừ lần nữa, kể cả khi nó không còn tồn; đếm khớp sổ thì vẫn tách")
def _dem_trung_gian():
	sang = dt.datetime(2027, 1, 2, 7, 30)
	hoi = _tinh(DU, {("KEM", NL): sang}, {("KEM", NL): 300})
	la("phải hỏi lúc làm mẻ", len(hoi[2]), 2)
	trc, sau = hoi[2][1]["luc"], hoi[2][0]["luc"]
	la("làm trước: 300 kem đã tính lúc đếm, 100 còn lại mới tách", _tinh(DU, {("KEM", NL): sang}, {("KEM", NL): 300}, luc_lam=trc)[:2],
		([("BOT", 600.0), ("SUA", 50.0), ("BO", 50.0)], [("KEM", 300.0, H.DEM)]))
	la("làm sau: tách đủ", _tinh(DU, {("KEM", NL): sang}, {("KEM", NL): 300}, luc_lam=sau)[:2], ([("BOT", 600.0), ("SUA", 200.0), ("BO", 200.0)], []))
	la("kem đếm khớp sổ, không tồn: tách đủ, không hỏi thừa", _tinh(DU, {("KEM", NL): sang}, {}), ([("BOT", 600.0), ("SUA", 200.0), ("BO", 200.0)], [], []))
	la("chính mẻ cốt đã đếm thiếu 400: chỉ tách 600", _tinh(DU, {("COT", NL): sang}, {("COT", NL): 400}, luc_lam=trc)[:2],
		([("BOT", 360.0), ("SUA", 120.0), ("BO", 120.0)], [("COT", 400.0, H.DEM)]))
	la("đếm thiếu cả mẻ: không trừ gì", _tinh(DU, {("COT", NL): sang}, {("COT", NL): 1000}, luc_lam=trc)[:2], ([], [("COT", 1000.0, H.DEM)]))
	con_kem = {**DU, ("KEM", NL): 400}
	la("sữa đếm rồi mà chỉ lộ ra khi kem đã đếm: vẫn tra được", _tinh(con_kem, {("KEM", NL): sang, ("SUA", NL): sang}, {}, luc_lam=trc)[:2],
		([("BOT", 600.0), ("BO", 200.0)], [("SUA", 200.0, H.DEM)]))


@ca("v1416 huỷ món còn đủ tồn mà lần kiểm kê đã đếm thiếu phần đó: bỏ trước lần đếm thì không trừ nữa, bỏ sau thì trừ; một số thiếu chỉ dùng cho một lần huỷ")
def _dem_con_ton():
	sang = dt.datetime(2027, 1, 2, 7, 30)
	for ma in ("COT", "BANH"):
		c = (ma, NL)
		ton, dem, hut = {c: 1000}, {c: sang}, {c: 500}
		hoi = _tinh(ton, dem, hut, ma, 500)
		la("%s: hỏi lúc bỏ hàng" % ma, [x["nhan"] for x in hoi[2]], ["Bỏ sau lần đếm 07:30 02/01", "Bỏ trước lần đếm 07:30 02/01"])
		sau, trc = (x["luc"] for x in hoi[2])
		la("%s bỏ trước: không trừ" % ma, _tinh(ton, dem, hut, ma, 500, luc_lam=trc)[:2], ([], [(ma, 500.0, H.DEM)]))
		la("%s: dòng vừa lưu dùng lại được cho lần huỷ sau" % ma, _tinh(ton, dem, hut, ma, 500, da_ghi=json.loads(json.dumps(_tinh.chua))), ([(ma, 500.0)], [], []))
		la("%s bỏ sau: trừ đủ" % ma, _tinh(ton, dem, hut, ma, 500, luc_lam=sau)[:2], ([(ma, 500.0)], []))
		la("%s bỏ trước, nhiều hơn số đếm thiếu: phần dư trừ tồn" % ma, _tinh(ton, dem, hut, ma, 700, luc_lam=trc)[:2], ([(ma, 200.0)], [(ma, 500.0, H.DEM)]))
		da = [{"ma": ma, "kho": NL, "sl": 500, "ly_do": H.DEM, "luc": trc}]
		la("%s: người trước đã dùng hết số thiếu thì trừ, không hỏi" % ma, _tinh(ton, dem, hut, ma, 500, da_ghi=da), ([(ma, 500.0)], [], []))
		la("%s: kho khác, lý do khác không tính" % ma, _tinh(ton, dem, hut, ma, 500, luc_lam=trc, da_ghi=[dict(da[0], kho=TP), dict(da[0], ly_do=H.THIEU)])[1], [(ma, 500.0, H.DEM)])
		la("%s đếm khớp sổ: không hỏi" % ma, _tinh(ton, dem, {}, ma, 500), ([(ma, 500.0)], [], []))
	la("đếm thiếu 300, còn 100 tồn, huỷ 600 cốt: 300 đã tính, 100 trừ tồn, 200 tách", _tinh({**DU, ("COT", NL): 100}, {("COT", NL): sang}, {("COT", NL): 300}, sl=600, luc_lam=trc)[:2],
		([("COT", 100), ("BOT", 120.0), ("SUA", 40.0), ("BO", 40.0)], [("COT", 300.0, H.DEM)]))
	xet = []
	k = dict(ma="BANH", sl=500, chan=lambda kho, ds: xet.append([d["sl"] for d in ds]))
	_tinh({}, {("BANH", NL): sang}, {("BANH", NL): 500}, **k)
	la("còn phải hỏi thì chưa báo vượt tồn", xet, [])
	_tinh({}, {("BANH", NL): sang}, {("BANH", NL): 500}, luc_lam=trc, **k)
	_tinh({}, {("BANH", NL): sang}, {("BANH", NL): 500}, luc_lam=sau, **k)
	la("trả lời rồi thì xét đúng phần phải trừ", xet, [[], [500]])


@ca("v1416 số đếm thiếu còn lại: lần huỷ trước chỉ dùng lần đếm sau lúc hàng đó bỏ đi, lần đếm sớm trước")
def _con_hut():
	a, b = dt.datetime(2027, 1, 1, 7), dt.datetime(2027, 1, 2, 7)
	hut = {("M", NL): [(b, 50), (a, 30)]}
	d = {"ma": "M", "kho": NL, "ly_do": H.DEM}
	la("trước cả hai: 30 rồi 10", H.con_hut(hut, [dict(d, sl=40, luc="2026-12-31 20:00:00")])[("M", NL)], [[a, 0.0], [b, 40.0]])
	la("giữa hai lần", H.con_hut(hut, [dict(d, sl=40, luc="2027-01-01 20:00:00")])[("M", NL)], [[a, 30.0], [b, 10.0]])
	la("dòng thiếu giờ thì bỏ qua", H.con_hut(hut, [dict(d, sl=40)])[("M", NL)], [[a, 30.0], [b, 50.0]])


@ca("v1416 tin tuần: tuần chỉ có mẻ ghi nhận không trừ kho vẫn báo tiền tạm tính")
def _tin_chi_ghi_nhan():
	ra = ttc.soan_huy([], [], "2026-12-28", [{"tien": 500000}])
	la("hai dòng", len(ra), 2)
	dung("có tiền", "500.000" in ra[1])
	la("không có gì thì như cũ", ttc.soan_huy([], [], "2026-12-28", []), ["Hàng huỷ: không có phiếu nào"])


@ca("v1416 bấm lại sau khi rớt mạng: lần đầu chỉ ghi nhận thì lần sau nhận đúng bản ghi đó, không tính lại theo tồn mới; khác người, khác nội dung thì báo")
def _gui_lai():
	from types import SimpleNamespace

	from vagabond import chong_gui_hai as C, giay_huy as G

	kho, chay, khoa = {}, [], []

	def sql(q, a=(), as_dict=False):
		if "_lock(" in q:
			khoa.append("mo" if "release" in q else "giu")
			return [[1]]
		return [x for x in kho.values() if x.ma_gui == a[0]] if "ma_gui" in q else []

	def moi(**o):
		kho["GH-1"] = SimpleNamespace(name="GH-1", nguoi_xu=o["nguoi_xu"], dau_gui=o["dau_gui"], ma_gui=o["ma_gui"])
		return "GH-1"

	def nem(c, *a, **k):
		raise ValueError(c)

	def tinh(*a):
		chay.append(1)
		return {"dong": [{"ma": "BOT", "sl": 1}] if kho else [], "chua": [{"ma": "BOT"}], "lan_dem": [], "bo": 0}

	def bam(ma="lan-gui-giay-0001", sl=5, ai="bep@vd"):
		with patch.object(fr, "session", SimpleNamespace(user=ai)), patch.object(xuat_kho, "_duoc_xuat", lambda: None), patch.object(xuat_kho, "_cong_ty", lambda: "CT"), \
				patch.object(H, "tinh", tinh), patch.object(xuat_kho, "_phieu_moi", lambda *a: nem("tạo phiếu kho")), \
				patch.object(G, "_moi", moi), patch.object(fr, "throw", nem), patch.object(C, "_da_co", lambda *a: None), patch.object(fr, "flags", SimpleFlags()), patch.object(fr, "message_log", [], create=True), \
				patch.object(fr.db, "sql", sql), patch.object(fr.db, "commit", lambda: None, create=True), patch.object(fr.db, "rollback", lambda: None, create=True):
			try:
				return xuat_kho.luu_xuat_huy(kho=NL, ly_do="Khác", dong=json.dumps([{"ma": "COT", "sl": sl}]), ma_gui=ma)
			except ValueError as e:
				return str(e)

	class SimpleFlags(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__
	dau = bam()
	la("lần đầu", (dau["ghi_nhan"], len(chay)), ("GH-1", 1))
	lai = bam()
	la("lần sau nhận lại, không tính lại", (lai.get("ghi_nhan"), lai.get("da_co"), len(chay)), ("GH-1", 1, 1))
	dung("người khác bị báo", "người khác" in bam(ai="khac@vd"))
	dung("nội dung khác bị báo", "Lần bấm trước" in bam(sl=6))
	dung("mã khác thì tính mới", "tạo phiếu kho" in bam(ma="lan-gui-giay-0002"))
	la("khoá nào cũng mở", khoa.count("giu"), khoa.count("mo"))


@ca("v1416 hỏi mẻ làm lúc nào: mỗi lần đếm một mốc, phiếu đếm cách nhau ít phút là một lần")
def _hoi():
	a, b = dt.datetime(2027, 1, 2, 7, 30), dt.datetime(2027, 1, 1, 7, 30)
	ra = H.cac_lua_chon([a, a + dt.timedelta(minutes=4), b])
	la("ba câu, mới trước", [x["nhan"] for x in ra], ["Làm sau lần đếm 07:34 02/01", "Làm giữa lần đếm 07:30 01/01 và 07:30 02/01", "Làm trước lần đếm 07:30 01/01"])
	dung("mốc tăng dần ngược thứ tự", ra[0]["luc"] > ra[1]["luc"] > ra[2]["luc"])
	la("không đếm thì không hỏi", H.cac_lua_chon([]), [])


def _dong(ma, tien, goc=None, phieu="P1", sl=10, goc_sl=0, kho="Pastry - Nguyên liệu - TV", ly="Khác"):
	return {"ma": ma, "ten": "Tên " + ma, "dvt": "Gram", "sl": sl, "tien": tien, "goc": goc, "goc_sl": goc_sl, "goc_ten": "Cốt giả" if goc else None,
		"goc_dvt": "Gram", "phieu": phieu, "kho": kho, "kho_phieu": kho, "ly_do": ly}


DS = [_dong("BOT", 300, "COT", goc_sl=1000), _dong("BO", 700, "COT", goc_sl=1000), _dong("BANH", 500, sl=2, kho="Kho Lab - TV", ly="Hết hạn sử dụng"),
	_dong("BOT", 100, "COT", phieu="P2", goc_sl=500)]


@ca("v1416 chi phí huỷ: nguyên liệu tách ra cộng về đúng món bị huỷ, số gram tính một lần mỗi phiếu; tổng ba cách chia bằng nhau")
def _bang():
	from vagabond.tai_chinh import ten_bep

	b = H.bang_huy(DS, [{"goc_ten": "Cốt giả", "tien": 40, "ly_do": H.DEM}, {"goc_ten": "Cốt giả", "tien": 5, "ly_do": H.THIEU}], ten_bep)
	la("món", [(o["ma"], o["sl"], o["tien"]) for o in b["theo_mon"]], [("COT", 1500.0, 1100), ("BANH", 2.0, 500)])
	la("nơi huỷ", [(o["ten"], o["tien"]) for o in b["theo_bep"]], [("Bếp Pastry", 1100), ("Lab", 500)])
	for k in ("theo_bep", "theo_mon", "theo_ly_do"):
		la("tổng " + k, sum(o["tien"] for o in b[k]), b["tong"])
	la("phần không trừ kho để riêng", (b["tong"], b["da_dem"], b["kho_thieu"], b["chua_mon"]), (1600, 40, 5, [{"ten": "Cốt giả", "tien": 45}]))
	ds = ttc.soan_huy(DS, [], dt.date(2026, 12, 28), [{"tien": 45}])
	dung("tin tuần nêu tên món bị huỷ: %s" % ds, any("Cốt giả 1.500" in x for x in ds) and not any("Tên BO" in x for x in ds))
	dung("tin tuần nói phần chưa tính", any("Chưa tính ở trên" in x for x in ds))


@ca("v1416 giấy báo huỷ: số và đơn vị. Gram có dấu chấm là hàng nghìn, kg đổi ra gram, cái mà kho tính gram thì để trống")
def _so():
	for vao, ra in ((("2.576", "g", "Gram"), (2576.0, 0)), (("2576", "", "Gram"), (2576.0, 1)), (("2,5", "kg", "Gram"), (2500.0, 0)), (("1.250", "kg", "Gram"), (1250.0, 1)),
			(("3", "cái", "Gram"), (None, 1)), (("3", "cái", "Cái"), (3.0, 0)), (("3", "ổ", "Cái"), (3.0, 0)), (("500", "g", "Cái"), (None, 1)), (("?", "g", "Gram"), (None, 1))):
		sl, nhac = T.quy_so(*vao)
		la(str(vao), (sl, len(nhac)), ra)
	la("máy đọc chưa chắc thì nhắc", len(T.quy_so("20", "g", "Gram", False)[1]), 1)


@ca("v1416 giấy báo huỷ: lý do theo số in trên tờ, chữ viết tay; không chắc thì để trống")
def _ly():
	for (so, chu), mong in (((1, ""), "Hỏng, vỡ trong quá trình làm"), ((5, ""), "Thất thoát chưa rõ nguyên nhân"), ((None, "dính mạt sắt máy trộn"), "Nhiễm tạp chất, lỗi máy"),
			((6, "mạt sắt"), "Nhiễm tạp chất, lỗi máy"), ((None, "vỏ bánh bị vỡ"), "Hỏng, vỡ trong quá trình làm"), ((None, "để tủ mát do bếp"), ""), ((None, "quá hạn"), "Hết hạn sử dụng"), ((None, ""), ""), ((6, "abc"), "Khác")):
		la("%s %s" % (so, chu), T.ly_do_cua(so, chu), mong)
	dung("mọi lý do có trong danh sách của màn", set(T.SO_LY_DO.values()) <= set(xuat_kho.LY_DO_HUY))
	from vagabond import giay_bep_thuan as GB

	tu = GB.MAU_SO_KHO.split("1. Hàng huỷ")[1].split("</table>")[0]
	for so, chu in ((1, "Hỏng, vỡ"), (2, "Hết hạn"), (3, "Không đạt"), (4, "Bánh trưng bày"), (5, "Mất"), (6, "Khác")):
		dung("số %d trên tờ in vẫn là %s" % (so, chu), '<td class="s">%d</td><td>%s' % (so, chu) in tu)


@ca("v1416 giấy báo huỷ: đọc câu trả lời của máy, chia theo kho và lý do, nhắc tờ gửi trùng trong ba ngày")
def _doc():
	nay = dt.date(2027, 1, 2)
	v = {"to": [{"anh": [2, 9], "ngay": "02/01", "bep": "Pastry", "dong": [{"ten": "Cốt", "so": "20", "dvt": "g", "ly_do_so": 1, "chac": True}, {"ten": "", "ma": ""}, "rác"]},
		{"anh": 1, "ngay": "30/06", "dong": [{"ten": "Kem", "so": "5"}]}, {"dong": []}, 7]}
	ra = T.doc_tra_loi(v, 2, nay)
	la("hai tờ, ảnh có thật", [(t["anh"], t["ngay"], t["bep"], len(t["dong"])) for t in ra], [([2], nay, "Pastry", 1), ([1], nay, "", 1)])
	la("câu trả lời hỏng", (T.doc_tra_loi(None, 1, nay), T.doc_tra_loi({"to": {}}, 1, nay)), ([], []))
	p = T.chia_phieu([{"kho": NL, "ly_do": "a"}, {"kho": TP, "ly_do": "a"}, {"kho": NL, "ly_do": "a"}, {"kho": NL, "ly_do": ""}])
	la("ba phiếu", [(x["kho"], x["ly_do"], len(x["dong"])) for x in p], [(NL, "a", 2), (TP, "a", 1), (NL, "", 1)])
	d, l0 = [{"ten": "Cốt", "viet": "20"}], dt.datetime(2027, 1, 1)
	la("trùng", T.giong([{"ten": "A", "luc": l0, "dong": d}, {"ten": "B", "luc": l0 + dt.timedelta(days=1), "dong": d}, {"ten": "C", "luc": l0 + dt.timedelta(days=9), "dong": d}]), {"B": 1})
	la("bếp từ tên nhóm", [T.bep_cua(x) for x in ("Bếp Pastry & Kế toán", "Baker & Pastry", "Lab & Kế toán", "Vận hành ERP")], ["Pastry", "", "Lab", ""])


@ca("v1416 giấy chờ ghi: tờ trước chỉ ghi nhận tiền, không trừ kho, vẫn được so khi bếp chụp lại")
def _trung_ghi_nhan():
	from types import SimpleNamespace as N

	from vagabond import giay_huy as G, xuat_kho as X

	dong = json.dumps([{"ten": "Cốt", "giay": "Cốt 20", "viet": "20", "nhac": []}])
	moi = N(ten="B", luc=dt.datetime(2027, 1, 2), ngay=None, bep="", kho="", ly_do="", nguoi_ghi="", phieu="", dong=dong)
	cu = {T.KHONG_TRU: [N(ten="A", luc=dt.datetime(2027, 1, 1), dong=dong)], T.CHO_GHI: [moi]}

	def lay(dt_, filters=None, **k):
		tt = filters["trang_thai"]
		return sorted([x for t in (tt[1] if isinstance(tt, list) else []) for x in cu.get(t, [])], key=lambda x: x.luc)
	with patch.object(X, "_duoc_xuat", lambda: None), patch.object(G, "_cho_ghi", lambda cac=None: [moi]), patch.object(G, "_cua_kho", lambda ds: ds), \
			patch.object(G, "now_datetime", lambda: LUC), patch.object(G, "add_to_date", lambda *a, **k: LUC), patch.object(fr, "get_all", lay):
		la("nhắc trùng", [(x["ten"], x["lap"]) for x in G.cho()["ds"]], [("B", 1)])


@ca("v1416 nhóm Zalo bếp: tờ báo huỷ được cất riêng, không lẫn vào số bánh")
def _anh():
	v = {"to": [{"loai": "huy", "anh": [1, 2], "dong": []}, {"loai": "so_lenh", "anh": 3, "dong": []}]}
	la("ảnh báo huỷ", SB.anh_huy(v, 3), [1, 2])
	la("không nói ảnh nào thì cả lô", SB.anh_huy({"to": [{"loai": "huy"}]}, 2), [1, 2])
	la("không có tờ huỷ", SB.anh_huy({"to": [{"loai": "khac", "anh": 1}]}, 2), [])
	la("số bánh chỉ thấy Sổ lệnh", [t["loai"] for t in SB.to_giay_bep(v, 3)], ["so_lenh"])


@ca("v1416 máy chủ: kho vừa kiểm kê mà chưa chọn lúc làm mẻ thì không lập phiếu; không còn gì để trừ thì chỉ ghi nhận, không tạo phiếu kho")
def _may_chu():
	from vagabond import giay_huy as G

	vet = []

	def nem(c, *a, **k):
		raise ValueError(c)
	def chay(kq, **k):
		with patch.object(xuat_kho, "_duoc_xuat", lambda: None), patch.object(xuat_kho, "_cong_ty", lambda: "CT"), patch.object(H, "khoa_kho", lambda k: contextlib.nullcontext()), \
				patch.object(H, "tinh", lambda *a: kq), patch.object(xuat_kho, "_phieu_moi", lambda *a: nem("tạo phiếu kho")), patch.object(fr, "throw", nem), \
				patch.object(G, "ghi_khong_tru", lambda *a: vet.append(a) or "GH-1"), patch.object(fr.db, "commit", lambda: None, create=True):
			try:
				return xuat_kho.luu_xuat_huy(kho=NL, ly_do="Khác", dong=json.dumps([{"ma": "COT", "sl": 5}]), **k)
			except ValueError as e:
				return str(e)
	dem = {"dong": [], "chua": [{"ma": "BOT"}], "lan_dem": [{"luc": "x"}], "bo": 0}
	dung("phải chọn lúc làm", "trước hay sau lần đếm" in chay(dem))
	la("chưa ghi gì", vet, [])
	la("ghi nhận", chay(dem, luc_lam="2027-01-02 07:00:00", anh="/files/gia.jpg", ghi_chu="mẻ sáng"), {"ok": 1, "name": "", "ghi_nhan": "GH-1", "trang_thai": "Ghi nhận, không trừ kho"})
	la("kèm kho, lý do, phần không trừ, ảnh, ghi chú", vet, [(None, NL, "Khác", [{"ma": "BOT"}], "/files/gia.jpg", "mẻ sáng")])


@ca("v1416 hành vi màn Xuất huỷ, Từ giấy và khối Chi phí huỷ (node)")
def _man():
	if not shutil.which("node"):
		return
	r = subprocess.run(["node", str(DAY / "hanh_vi" / "huy_btp_1411.js")], capture_output=True, text=True, timeout=120)
	dung("node: %s" % (r.stdout + r.stderr)[-1500:], r.returncode == 0)
