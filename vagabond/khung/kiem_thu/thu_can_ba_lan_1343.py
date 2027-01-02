# -*- coding: utf-8 -*-
"""v1346 Bán thành phẩm chỉ cân 3 lần (anh Việt 01/01/2027: "chỉ cần cân 3 lần thôi... đã xong rồi thì em đừng cho in nữa").
Ca khẳng định việc KHÔNG được xảy ra: in phiếu cân cho món đã đủ, tính số đọc nhầm, tính một ngày thành hai lần. Dữ liệu giả."""

import json
import os
import subprocess
from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import can_ba_lan_thuan as C, giay_bep_bo as BO, giay_bep_thuan as G  # noqa: E402

N1, N2, N3 = date(2027, 1, 4), date(2027, 1, 6), date(2027, 1, 9)


def _x(ma, ngay, mot=1000, chua=""):
	return {"ma": ma, "ngay": ngay, "mot_me": mot, "chua": chua}


@ca("v1346 đếm lần cân: ba NGÀY khác nhau mới đủ, hai tờ cùng ngày là một lần và lấy tờ sau; phiếu thiếu số không tính; trung bình cộng đúng")
def _gom():
	k = C.gom([_x("A", N1, 900), _x("A", N1, 1000), _x("A", N2, 1100), _x("B", N1), _x("B", N2), _x("B", N3, 1030), _x("C", N1, 0, C.THIEU_SAO), _x("B", N3, 0, C.THIEU_SAO)])
	la("A hai ngày, chưa đủ", (k["A"]["so"], k["A"]["du"], k["A"]["tb"]), (2, 0, 1050.0))
	la("B đủ, tờ thiếu số cùng ngày không che tờ đủ số", (k["B"]["so"], k["B"]["du"], k["B"]["tb"], k["B"]["chua"]), (3, 1, 1010.0, []))
	la("C có giấy mà chưa tính được lần nào", (k["C"]["so"], k["C"]["du"], k["C"]["tb"], k["C"]["chua"]), (0, 0, 0, [{"ngay": N1, "vi": C.THIEU_SAO}]))


@ca("v1346 một phiếu thành một lần cân: bếp bỏ trống số mẻ thì tính theo nguyên liệu; ô ★ trống, số lệch xa, không rõ số mẻ thì KHÔNG tính và có lý do")
def _xet():
	dong = [{"ct": 100, "can": 1120}, {"ct": "1.500", "can": "16.800"}, {"ct": 20, "can": 224}, {"ct": 5, "can": None}]
	x = C.xet(None, "12.540 gram", 1126, dong)
	la("trống ô mẻ, 11,2 mẻ", (round(x["me"], 2), x["mot_me"], x["chua"]), (11.2, 1119.6, ""))
	la("ghi 1 mà làm 11,2", C.xet(1, 12540, 1126, dong)["mot_me"], 1119.6)
	la("ghi 2 mẻ, không có số nguyên liệu", C.xet("2", 2000, 1100)["mot_me"], 1000.0)
	la("ô ★ trống, số 0, chữ lạ", [C.xet(1, v, 1000)["chua"] for v in (None, 0, "", "?", True)], [C.THIEU_SAO] * 5)
	la("không rõ số mẻ: gần một mẻ thì nhận, 4 mẻ thì không", [C.xet(None, v, 1000)["chua"] for v in (900, 4000)], ["", C.THIEU_ME])
	la("món chưa có công thức: tờ trống ghi sẵn một mẻ", C.xet(None, 800, None)["mot_me"], 800.0)
	la("nhầm dấu chấm (1,2 thay 1.200)", C.xet(1, 1.2, 1200)["chua"], C.LECH_XA)
	la("công thức sai 2,5 lần vẫn nhận", C.xet(1, 2900, 1166)["chua"], "")
	la("đọc số kiểu Việt", [C.doc_gram(v) for v in ("1.500", "12.540", "0,5", "1.234.567", "2,28 quả", "-", None, -5, float("nan"))],
		[1500.0, 12540.0, 0.5, 1234567.0, 2.28, None, None, None, None])


@ca("v1346 câu trả lời của máy đọc sai dạng thì bỏ, không nổ")
def _doc():
	la("rác", [C.doc_tra_loi(v) for v in (None, [], {"phieu": "x"}, {"phieu": [1, {}, {"ten": "", "dong": "x"}]})], [[]] * 4)
	p = C.doc_tra_loi({"phieu": [{"ma": "btpb90001", "ten": " Kem  thử ", "ngay": "04/01", "me": 1, "ra": "1.000", "dong": [{"ten": "Đường", "ct": "80", "can": 80}, 3]}]})
	la("đúng dạng", (p[0]["ma"], p[0]["ten"], p[0]["dong"]), ("BTPB90001", "Kem thử", [{"ten": "Đường", "ct": 80.0, "can": 80.0}]))


def _btp(ma, ten, lan, **k):
	return dict({"ma": ma, "ten": ten, "me": 1000, "dvt": "Gram", "lan": lan, "dong": [{"ma": "NVLT90001", "ten": "Đường", "sl": 80, "dvt": "Gram"}]}, **k)


@ca("v1346 phiếu rời: chọn 3 tờ thì chỉ in số lần còn thiếu, ghi đúng lần mấy; thành phẩm in đủ số tờ; số tờ báo trên màn đúng bằng số trang")
def _roi():
	ds = [_btp("BTPB90001", "Kem thử", 2), _btp("BTPB90002", "Mứt thử", 0), _btp("BAWC90001", "Bánh thử", 0, tp=1, bom="B"),
		{"so_cai": [{"ma": "BTPB9%04d" % i, "ten": "Mousse thử %d" % i} for i in range(13)]}]
	h = G.html_can_me_in_san(ds, 3)
	la("số trang", (h.count('<div class="trang'), G.dem_trang(ds, 3)), (1 + 3 + 3 + 2, 9))
	la("món đã cân 2 lần chỉ in tờ lần 3", [h.count("<b>Lần cân %d trên 3</b>" % i) for i in (1, 2, 3)], [1, 1, 2])
	dung("tờ thành phẩm không có ô lần cân", "Lần cân" not in G.html_can_me_in_san(ds[2:3], 1))
	dung("tờ số cái không có ô gram, có đủ size", "Phần dùng được" not in BO.trang_so_cai(ds[3]["so_cai"])[0] and "Size 12" in BO.trang_so_cai(ds[3]["so_cai"])[0])
	dung("tờ trống nói luật ở đầu tờ", G.MAU_CAN_ME.index(C.LUAT) < G.MAU_CAN_ME.index("Nguyên liệu lấy ra") and "@@" not in G.MAU_CAN_ME)


def _bo():
	d = lambda ma, ten, sl: {"ma": ma, "ten": ten, "sl": sl, "sl_kho": sl, "dvt": "Gram"}  # noqa: E731
	btp = {m: {"ma": m, "ten": t, "me": 1000, "bep": b, "dong": dg} for m, t, b, dg in (
		("BTPB90001", "Kem thử", "Bếp Pastry", [d("NVLT90001", "Đường", 80), d("BTPB90003", "Mứt thử", 20)]),
		("BTPB90002", "Mousse thử", "Bếp Pastry", [d("NVLT90001", "Đường", 80)]), ("BTPB90003", "Mứt thử", "Bếp Pastry", [d("NVLT90001", "Đường", 80)]),
		("BTPB90004", "Cốt thử", "Bếp Baker", [d("NVLT90001", "Đường", 80)]))}
	dong = [d("BTPB90001", "Kem thử", 100), d("BTPB90002", "Mousse thử", 100), d("BTPB90004", "Cốt thử", 50)]
	bom = dict({m: {"me": 1000, "dong": x["dong"]} for m, x in btp.items()}, BAWC90001={"me": 1, "dong": dong})
	return BO.soan_bo([{"ma": "BAWC90001", "ten": "Bánh thử, size 12cm", "can": 2, "dvt": "Cái", "bep": "Bếp Pastry", "me": 1, "dong": dong, "anh": ""}], btp, {}, bom)


@ca("v1346 bộ theo bánh: món đủ 3 lần KHÔNG còn bảng cân, mousse còn ô số cái, chỗ lấy ghi làm theo công thức, bộ không còn gì thì bỏ; món 2 lần vẫn in")
def _bo_banh():
	lan = {"BTPB90001": 2, "BTPB90002": 3, "BTPB90003": 5, "BTPB90004": 3}
	bo = BO.ngung_can(_bo(), lan)
	la("còn bộ Pastry, hết bộ Baker", [(b["bep"], [(k["ma"], k["gon"]) for k in b["khoi"]]) for b in bo], [("Bếp Pastry", [(k["ma"], k["gon"]) for k in bo[0]["khoi"]])])
	la("trong bộ còn kem để cân, mousse chỉ ghi số cái", {k["ma"]: k["gon"] for k in bo[0]["khoi"]}, {"BTPB90001": 0, "BTPB90002": 1})
	h, _so = BO.html_bo(bo, "05/01/2027")
	la("một bảng cân, đúng lần 3", (h.count("★ Phần dùng được, BỎ TRỐNG LÀ PHẢI CÂN LẠI"), h.count("Lần cân 3 trên 3")), (1, 1))
	la("hai món có ô số cái", h.count("<b>Ra được</b>"), 2)
	la("ráp bánh và công thức con chỉ chỗ làm theo công thức", h.count("đủ 3 lần cân, làm theo công thức"), 3)
	dung("món đủ không hiện là chưa có công thức", "chưa có công thức" not in h)
	h0, _s = BO.html_bo(BO.ngung_can(_bo(), {}), "05/01/2027")
	la("chưa cân lần nào thì in đủ bốn món", (h0.count("★ Phần dùng được"), h0.count("Lần cân 1 trên 3")), (4, 4))


@ca("v1346 Sổ kho máy soạn vẫn cho cân tồn món đã đủ nhưng ghi rõ không in phiếu")
def _so_kho():
	h = G.html_so_kho_ycsx("05/01/2027", 1, 2, [dict(_btp("BTPB90001", "Kem thử", 3), can=500, du_can=1), dict(_btp("BTPB90002", "Mứt thử", 1), can=500, du_can=0)], [], [])
	la("chỉ món đủ có ghi chú", h.count("đã đủ 3 lần cân, không in phiếu"), 1)


@ca("v1346 màn Tiến độ cân 3 lần chạy thật trong node: xem số lần, ghi tay, cân lại, người chỉ xem không sửa được, số tờ in theo lần còn thiếu")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "can_ba_lan_1343.js")], capture_output=True, text=True, timeout=120)
	dung("màn: " + (r.stderr or r.stdout)[-600:], r.returncode == 0)


DU_MA, CON_MA, VO_MA = "BTPB90001", "BTPB90002", "BTPB90003"


def _khoi():
	return [dict(_btp(VO_MA, "Mousse thử", 0), can=900), dict(_btp(DU_MA, "Kem thử", 0), can=900), dict(_btp(CON_MA, "Mứt thử", 0), can=900)]


@ca("v1346 CHẶN ở mọi cửa máy chủ: món đủ 3 lần KHÔNG vào ô chọn, không in riêng, không in theo phiếu, không in chung; món còn thiếu vẫn in; chỉ còn món đủ thì báo làm theo công thức")
def _moi_cua():
	from vagabond import can_ba_lan as M, giay_bep as GB

	co = {m: {"ma": m, "ten": t, "bom": "B"} for m, t in ((DU_MA, "Kem thử"), (CON_MA, "Mứt thử"), (VO_MA, "Mousse thử"))}
	k = lambda: {"mon": [], "khong_mon": [], "chac": _khoi(), "nho": [], "bom_cua": {}}  # noqa: E731
	sql = lambda q, *a, **kw: [] if kw.get("as_dict") else [[1]]  # noqa: E731
	with patch.object(GB, "_kiem_quyen", lambda: None), patch.object(GB, "_btp_dang_dung", lambda: co), patch.object(GB, "_phieu_btp", lambda d: _btp(d["ma"], d["ten"], 0)), \
			patch.object(GB, "bung_mon", lambda d: k()), patch.object(GB, "_ngay_ycsx", lambda n: N1), patch.object(GB, "_du_lieu_bo", lambda k: ([], {}, {}, {})), \
			patch.object(GB, "_anh_in", lambda a: lambda u: ""), patch.object(GB, "_mon_so_lenh", lambda m: []), patch.object(GB, "_tp_tren_phieu", lambda m: []), patch.object(GB.frappe.db, "sql", sql, create=True), \
			patch.object(M, "so_lan", lambda ma=None: {DU_MA: 3, CON_MA: 1, VO_MA: 3}):
		x = GB.danh_sach_btp()
		la("ô chọn", ([(d["ma"], d["so_cai"]) for d in x["ds"]], x["du"]), ([(VO_MA, 1), (CON_MA, 0)], 2))
		x = GB.tom_tat_ycsx("2027-01-04")
		la("danh sách máy soạn", ([(d["ma"], d["lan"], d["so_cai"]) for d in x["ds"]], x["du_can"]), ([(VO_MA, 3, 1), (CON_MA, 1, 0)], 1))
		for ten, r in (("theo phiếu", GB.tep_ycsx("2027-01-04", "chac")), ("in chung", GB.tep_can_me_chon(ma=json.dumps([DU_MA, CON_MA, VO_MA]))), ("in riêng", GB.tep_in("can_me_in_san", ma=json.dumps([DU_MA, CON_MA, VO_MA]), so_to=1))):
			la(ten, (r["so_to"], DU_MA in r["html"], CON_MA in r["html"], "Lần cân 2 trên 3" in r["html"], VO_MA in r["html"], r["html"].count("CHỈ GHI SỐ CÁI"), r["html"].count("Cân phần dùng được")), (2, False, True, True, True, 1, 1))
		nem("chỉ còn món đủ", lambda: GB.tep_in("can_me_in_san", ma=json.dumps([DU_MA]), so_to=1))
		nem("chỉ còn món đủ, in chung", lambda: GB.tep_can_me_chon(ma=json.dumps([DU_MA])))


@ca("v1346 Bảng thông báo KHÔNG đòi giấy món đã đủ 3 lần, món đó nằm ở phần không cần ghi; món còn thiếu vẫn giao")
def _bang():
	from vagabond import can_ba_lan as M, giay_bep as GB, giay_nop as P

	giao, luu = [], []
	db = SimpleNamespace(get_single_value=lambda *a, **k: "", set_single_value=lambda *a, **k: luu.append(json.loads(a[2])))
	k = {"mon": [], "khong_mon": [], "chac": _khoi(), "nho": []}
	with patch.object(P.frappe, "db", db), patch.object(P, "now_datetime", lambda: datetime(2027, 1, 4, 8, 0)), patch.object(P, "cac_bep", lambda: ["Bếp Pastry"]), \
			patch.object(P, "_mon_phieu", lambda n: {}), patch.object(GB, "bung_mon", lambda d: k), patch.object(GB, "_mon_so_lenh", lambda m: []), \
			patch.object(P, "_bep_cua_mon", lambda ma: {m: "Bếp Pastry" for m in ma}), patch.object(P, "cac_to", lambda *a: []), patch.object(P, "_lan_ghi", lambda n: {}), \
			patch.object(P, "_them", lambda n, b, ma, ten, **k: giao.append(ma)), patch.object(M, "da_du", lambda ma=None: {DU_MA, VO_MA}):
		P.lap_mon()
	la("chỉ giao món còn thiếu", giao, [CON_MA])
	la("món đủ ở phần không cần ghi", luu[0]["bep"]["Bếp Pastry"]["khong"], ["Kem thử", "Mousse thử"])


@ca("v1346 món đủ 3 lần đã CHỐT: ảnh gửi chung có ngày cân mới của món đó thì KHÔNG cộng thêm, ngày đã có vẫn sửa được, món còn thiếu vẫn ghi; ghi tay ngày mới cũng bị chặn")
def _chot():
	from vagabond import can_ba_lan as M, giay_nop_thuan as N

	dm = N.danh_muc([{"ma": DU_MA, "ten": "Kem thử"}, {"ma": CON_MA, "ten": "Mứt thử"}])
	da = C.gom([_x(DU_MA, N1), _x(DU_MA, N2), _x(DU_MA, N3), _x(CON_MA, N1)])
	p = lambda ma, ten, ngay: {"ma": ma, "ten": ten, "ngay": ngay, "me": 1, "ra": 900, "dong": []}  # noqa: E731
	ghi = []
	with patch.object(M, "da_can", lambda ma=None: da), patch.object(M, "_me_cong_thuc", lambda ma: {}), patch.object(M, "_them", lambda d: ghi.append((d["ma"], d["ngay"]))), \
			patch.object(M, "_kiem_sua", lambda ma: {"ma": ma, "ten": ma}), patch.object(M, "tien_do", lambda: {}), patch.object(M, "getdate", lambda x=None: x or date(2027, 1, 20)), \
			patch.object(M, "get_datetime", lambda x: x):
		M._ghi_phieu(SimpleNamespace(name="G1", luc=datetime(2027, 1, 11, 10, 0)), [p(DU_MA, "Kem thử", "11/01"), p(DU_MA, "Kem thử", "09/01"), p(CON_MA, "Mứt thử", "11/01")], dm)
		la("chỉ sửa ngày đã có và ghi món còn thiếu", ghi, [(DU_MA, N3), (CON_MA, date(2027, 1, 11))])
		nem("ghi tay ngày mới", lambda: M.ghi_tay(DU_MA, date(2027, 1, 12), 900))
	la("không ghi thêm", len(ghi), 2)


@ca("v1346 phiếu nằm trên hai ảnh: giữ cả ảnh liền kề để máy đọc đủ tên và số gram; Sổ lệnh và ảnh lạ xa phiếu thì không giữ; số món một tờ số cái ở màn bằng máy chủ")
def _anh():
	from vagabond import giay_bep_zalo as Z

	la("ảnh giữ", [Z.T.anh_giu(to, 5) for to in ([{"loai": "can_me", "anh": 2}], [{"loai": "can_me", "anh": 1}], [{"loai": "can_me", "anh": 5}], [{"loai": "so_lenh", "anh": 3}], [{"loai": "can_me", "anh": None}])],
		[[1, 2, 3], [1, 2], [4, 5], [3], []])
	js = open(os.path.join(os.path.dirname(os.path.abspath(C.__file__)), "public", "js", "bep", "05-san-xuat.js"), encoding="utf-8").read()
	dung("số món một tờ số cái", "IG_SO_CAI = %d;" % BO.SO_CAI_MOI_TO in js)


@ca("v1388 số mẻ: lấy số mẻ nhiều nguyên liệu cùng chỉ, không lấy số giữa; bếp ghi đúng thì tin số bếp ghi; ghi 1 mà làm nhiều mẻ vẫn bị bác; không dòng nào khớp thì coi là chưa rõ")
def _me_dong():
	d = lambda *ti: [{"ct": 10, "can": 10 * t} for t in ti]  # noqa: E731
	la("bếp đổi vài dòng, máy đọc lệch một cột: 30 mẻ, không phải 24,7", C.xet(30, 7080, 240, d(6.2, 30, 19.4, 30, 30, 6.7))["mot_me"], 236.0)
	la("như trên mà bếp bỏ trống ô mẻ", C.so_me(None, d(6.2, 30, 19.4, 30, 30, 6.7)), 30)
	la("bếp ghi 2,5, nguyên liệu lệch ít: lấy số bếp ghi", C.so_me("2,5", d(1.9, 6, 2.5, 2.55)), 2.5)
	la("ghi 1 mà một dòng tình cờ bằng 1", C.so_me(1, d(1, 4, 4, 4.1)), 4)
	la("không dòng nào khớp: chưa rõ, số ra bốn mẻ thì không tính", C.xet(4, 4000, 1000, d(1, 2, 5))["chua"], C.THIEU_ME)


@ca("v1388 ô ★ có ghi kèm số mâm, cỡ khuôn thì lấy đúng số gram đầu; phép cộng, số âm, ngày tháng thì KHÔNG đoán")
def _mam():
	la("lấy số đầu", [C.doc_gram(v) for v in ("2400gr (2 mâm 30x50)", "2.400 gram, 2 mâm", "2 400 g", "khoảng 900g", "1.500.", "2 400,5 g", "12 000,25", "1\u00a0500 g", "1.500,5")],
		[2400.0, 2400.0, 2400.0, 900.0, 1500.0, 2400.5, 12000.25, 1500.0, 1500.5])
	la("không đoán", [C.doc_gram(v) for v in ("1200+300", "1200 + 300", "12 000 + 500", "12 000+500", "2 400 x 3", "2400 3000", "-5", "30x50", "30/12", "gram")], [None] * 10)


@ca("v1388 ngày cân: hai lượt đọc khác nhau thì lấy ngày gần ngày gửi, một lượt đọc ra ngày quá xa thì lấy ngày gửi, hai lượt cùng một ngày cũ thì tin; đi qua đúng đường ghi phiếu")
def _ngay():
	from vagabond import can_ba_lan as M, giay_nop_thuan as N

	gui = date(2027, 1, 31)
	la("chọn ngày", [C.chon_ngay(a, b, gui) for a, b in ((date(2027, 1, 3), gui), (date(2027, 1, 10), date(2027, 1, 30)), (date(2027, 1, 3), None), (date(2027, 1, 20), date(2027, 1, 20)), (date(2027, 1, 29), None), (None, None), (date(2027, 2, 9), None), (date(2027, 1, 26), date(2027, 1, 27)), (None, date(2027, 1, 26)))],
		[gui, date(2027, 1, 30), gui, date(2027, 1, 20), date(2027, 1, 29), gui, gui, date(2027, 1, 27), gui])
	dm = N.danh_muc([{"ma": DU_MA, "ten": "Kem thử"}, {"ma": CON_MA, "ten": "Mứt thử"}])
	kq = json.dumps([{"loai": "can_me", "ma_btp": DU_MA, "ten": "Kem thử", "ngay": "30/01"}, {"loai": "can_me", "ma_btp": CON_MA, "ten": "Mứt thử", "ngay": "30/01"},
		{"loai": "can_me", "ma_btp": CON_MA, "ten": "Mứt thử", "ngay": "29/01"}, {"loai": "so_lenh", "ngay": "28/01"}, 3])
	p = lambda ma, ten, ngay: {"ma": ma, "ten": ten, "ngay": ngay, "me": 1, "ra": 900, "dong": []}  # noqa: E731
	ghi = []
	with patch.object(M, "da_can", lambda ma=None: {}), patch.object(M, "_me_cong_thuc", lambda ma: {}), patch.object(M, "_them", lambda d: ghi.append((d["ma"], d["ngay"]))), \
			patch.object(M, "getdate", lambda x=None: x), patch.object(M, "get_datetime", lambda x: x):
		M._ghi_phieu(SimpleNamespace(name="G2", luc=datetime(2027, 1, 31, 13, 0), kq=kq), [p(DU_MA, "Kem thử", "03/01"), p(CON_MA, "Mứt thử", "03/01")], dm)
	la("món một phiếu lấy ngày lượt đầu; món hai phiếu khác ngày không rõ phiếu nào nên lấy ngày gửi", ghi, [(DU_MA, date(2027, 1, 30)), (CON_MA, gui)])


@ca("v1388 ảnh giấy bếp lưu lại KHÔNG bao giờ nặng tới mức site tự thu nhỏ về 1024 x 768, và vẫn đủ nét để đọc chữ viết tay")
def _anh_net():
	try:
		from PIL import Image, ImageFilter
	except ImportError:
		return
	import io

	from vagabond import giay_bep_zalo as Z

	# Giấy chụp bằng điện thoại có hạt nhiễu nên nặng hơn giấy quét: ảnh nhiễu làm mờ nhẹ là ca nặng.
	anh = Image.effect_noise((2550, 3300), 40).filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")
	b = io.BytesIO()
	anh.save(b, "JPEG", quality=92)
	ra, loai = Z._nho_lai(b.getvalue())
	rong, cao = Image.open(io.BytesIO(ra)).size
	dung("dưới 400.000 byte: %d" % len(ra), len(ra) < 400000 and loai == "image/jpeg")
	dung("còn nét: %dx%d" % (rong, cao), rong >= 800 and cao > rong)
