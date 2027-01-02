# -*- coding: utf-8 -*-
"""v1410 Phiếu mẻ lớn từ tờ thử đã chốt. Ca khẳng định việc KHÔNG được xảy ra: số chưa chắc bị nhân rồi in cho bếp cân, mẻ lớn đổi kết luận
của món, mẻ sau quên chỗ bếp đã chỉnh, mẻ lớn tự ra phiếu xuất kho. Dữ liệu giả."""

import json
from datetime import date
from itertools import product
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

from vagabond import thu_mon_thuan as T  # noqa: E402

NAY = date(2027, 1, 5)
MA = {"Đường Cát": "NVLX01", "Bột Mì": "NVLX02", "Kem Dừa": "BTPX01", "Muối": "NVLX03"}


def _dong(ten, viet, in_san=(), chac=True, **them):
	d = T.doc_tra_loi({"mon": [{"ten": "A", "dong": [{"ten": ten, "so": viet, "dvt": "g", "chac": chac}]}]}, 1, NAY)[0]["dong"][0]
	return dict(T.dung_dong(d, in_san or [{"ten": ten, "ma": MA[ten], "dvt_kho": "Gram"}], lambda t: []), **them)


def _can(ds):
	return [(x["ten"], x["thu"], x["can"], x["chinh"]) for x in ds]


@ca("v1410 nhân mẻ: số chắc thì nhân, số chưa chắc để trống chứ không đoán, người xác nhận rồi thì theo số xác nhận")
def _nhan():
	thu = [_dong("Đường Cát", "120"), _dong("Bột Mì", "1.500"), _dong("Muối", "1,5"), _dong("Kem Dừa", "1.200", xac=1, sl=1200)]
	la("nhân 5", _can(T.dong_me_lon(thu, 5)), [("Đường Cát", "120 g", "600 g", 0), ("Bột Mì", "", "", 0), ("Muối", "1,5 g", "7,5 g", 0), ("Kem Dừa", "1.200 g", "6.000 g", 0)])
	la("bấm không lấy từ kho không phải xác nhận con số", T.so_dung(_dong("Bột Mì", "1.500", xac=1, khong_xuat=1)), (None, ""))
	la("không lấy từ kho mà đọc rõ thì vẫn nhân", T.so_dung(_dong("Bột Mì", "150", xac=1, khong_xuat=1))[0], 150)
	la("số lần nhân", [T.chuan_nhan(v) for v in (5, "2,5", 0, -1, "abc", None, 101, "", True, "1.500")], [5.0, 2.5, None, None, None, None, None, None, None, None])
	la("dự tính ra", [T.ra_nhan(v, 5) for v in ("6 cái", "1,2 kg", "khoảng 6", "", None, "1.500 g", "12 cái (size 16)")], ["30 cái", "6 kg", "", "", "", "", "60 cái"])


@ca("v1410 mẻ sau theo chỗ bếp đã chỉnh ở mẻ trước; lệch trong 2 phần trăm là sai số cân, giữ số của R&D; ô trống không xoá nguyên liệu")
def _chinh():
	thu = [_dong("Đường Cát", "120"), _dong("Bột Mì", "300"), _dong("Kem Dừa", "50")]
	me = [_dong("Đường Cát", "500"), _dong("Bột Mì", "1510"), _dong("Muối", "10")]
	la("nhân 10 sau mẻ nhân 5", _can(T.dong_me_lon(thu, 10, [(me, 5)])),
		[("Đường Cát", "100 g", "1.000 g", 1), ("Bột Mì", "300 g", "3.000 g", 0), ("Kem Dừa", "50 g", "500 g", 0), ("Muối", "2 g", "20 g", 1)])
	la("số mẻ trước chưa chắc thì không theo", _can(T.dong_me_lon(thu[:1], 10, [([_dong("Đường Cát", "1.500")], 5)])), [("Đường Cát", "120 g", "1.200 g", 0)])

	khac = lambda ten, ma, v: dict(_dong("Đường Cát", v), ten=ten, ma=ma)  # noqa: E731
	la("tên ghi hơi khác mà cùng mã: một dòng, không in hai lần", _can(T.dong_me_lon(thu[:1], 10, [([khac("Đường cát trắng", "NVLX01", "500")], 5)])), [("Đường Cát", "100 g", "1.000 g", 1)])
	hai = [khac("Đường vỏ", "NVLX01", "100"), khac("Đường kem", "NVLX01", "40")]
	la("một mã hai dòng, tên khớp thì ai theo nấy", [x["can"] for x in T.dong_me_lon(hai, 10, [([khac("Đường kem", "NVLX01", "250"), khac("Đường vỏ", "NVLX01", "500")], 5)])], ["1.000 g", "500 g"])
	la("một mã hai dòng mà không rõ bếp chỉnh dòng nào: để trống cả ba, không đoán mà cũng không rơi dòng bếp ghi",
		[(x["ten"], x["can"]) for x in T.dong_me_lon(hai, 10, [([khac("Đường", "NVLX01", "700")], 5)])], [("Đường vỏ", ""), ("Đường kem", ""), ("Đường", "")])
	# QA-1120 #1497: dòng gốc đã khớp tên thì dòng cùng mã còn lại chắc chắn là bếp thêm, phải giữ kèm số.
	vo, kem = khac("Đường vỏ", "NVLX01", "500"), khac("Đường kem", "NVLX01", "200")
	for me2 in ([vo, kem], [kem, vo]):
		la("bếp thêm dòng cùng mã", [(x["ten"], x["can"]) for x in T.dong_me_lon(hai[:1], 10, [(me2, 5)])], [("Đường vỏ", "1.000 g"), ("Đường kem", "400 g")])
	# Codex #1497: bếp thêm Muối, chỉnh Đường ở mẻ 1; giấy mẻ 2 trống hai ô đó (máy đọc bỏ ô trống) thì mẻ 3 không được quên.
	nho = [([_dong("Đường Cát", "500"), _dong("Muối", "10")], 5), ([_dong("Bột Mì", "3000")], 10)]
	la("mẻ gần nhất thiếu dòng", _can(T.dong_me_lon(thu[:2], 10, nho)), [("Đường Cát", "100 g", "1.000 g", 1), ("Bột Mì", "300 g", "3.000 g", 0), ("Muối", "2 g", "20 g", 1)])
	la("mẻ gần nhất ghi số chưa rõ", [x["can"] for x in T.dong_me_lon(thu[:1], 10, nho[:1] + [([_dong("Muối", "1.500")], 10)])], ["1.000 g", "20 g"])
	la("mẻ sau cân lại thì theo mẻ sau", [x["can"] for x in T.dong_me_lon(thu[:1], 10, nho[:1] + [([_dong("Đường Cát", "1200"), _dong("Muối", "30")], 10)])], ["1.200 g", "30 g"])
	la("mẻ 1 không rõ dòng nào, mẻ 2 ghi rõ hai dòng: dòng lạ vẫn hỏi, không thành nguyên liệu thêm",
		[x["can"] for x in T.dong_me_lon(hai, 10, [([khac("Đường", "NVLX01", "700")], 5), ([khac("Đường vỏ", "NVLX01", "1000"), khac("Đường kem", "NVLX01", "400")], 10)])], ["1.000 g", "400 g", ""])
	# Codex #1497: dòng lạ gặp lại ở mẻ sau vẫn là lạ. Thử hết mọi cách bếp ghi, bỏ trống ba dòng cùng mã qua ba mẻ: "Đường" chỉ thành nguyên liệu
	# thêm khi có một mẻ bếp ghi đủ cả ba dòng; không dòng nào rơi; dòng nào có số thì đúng số đã ghi.
	g = {"Đường vỏ": "1000", "Đường kem": "400", "Đường": "1400"}
	to = [[t for t, c in zip(g, bo) if c] for bo in product((0, 1), repeat=3)]
	sai = []
	for ba in product(to, repeat=3):
		ra = {x["ten"]: x["can"] for x in T.dong_me_lon(hai, 10, [([khac(t, "NVLX01", g[t]) for t in me3], 10) for me3 in ba])}
		# Mẻ chỉ thiếu đúng một dòng mà có "Đường" thì "Đường" là dòng đó viết tắt (luật ghép sẵn có), số vào dòng thiếu.
		tat = [set(g) - set(m) for m in ba if "Đường" in m and len(m) == 2]
		dung_so = lambda t, v: v in ("", T.so_vn(float(g[t])) + " g") or (v == "1.400 g" and {t} in tat)  # noqa: E731, B023
		if (any("Đường" in m and len(m) != 2 for m in ba) and "Đường" not in ra) or (ra.get("Đường") and not any(len(m) == 3 for m in ba)) or not all(
				dung_so(t, v) for t, v in ra.items()):
			sai.append((ba, ra))
	la("mọi cách ghi qua ba mẻ", sai[:2], [])
	la("bếp ghi đủ cả ba thì đủ ba số", [x["can"] for x in T.dong_me_lon(hai, 10, [([khac("Đường", "NVLX01", "1400")], 10), ([khac(t, "NVLX01", v) for t, v in g.items()], 10)])], ["1.000 g", "400 g", "1.400 g"])
	ghi = lambda **so: ([khac(t.replace("_", " "), "NVLX01", v) for t, v in so.items()], 10)  # noqa: E731
	can = lambda *cac: [x["can"] for x in T.dong_me_lon(hai, 10, list(cac))]  # noqa: E731
	la("đã rõ là nguyên liệu thêm thì mẻ sau chỉ ghi dòng đó vẫn hiểu", can(ghi(Đường="700"), ghi(Đường_vỏ="1000", Đường_kem="400", Đường="1400"), ghi(Đường="1500")), ["1.000 g", "400 g", "1.500 g"])
	la("dòng lạ cũ bỏ trống không làm hai dòng thêm mới thành chưa rõ", can(ghi(Đường="700"), ghi(Đường_vỏ="1000", Đường_kem="400", Rắc="50", Phủ="60")), ["1.000 g", "400 g", "", "50 g", "60 g"])
	la("bếp thêm dòng cùng mã, cùng tên", [x["can"] for x in T.dong_me_lon(hai[:1], 10, [([vo, dict(vo, **{k: kem[k] for k in kem if k != "ten"})], 5)])], ["1.000 g", "400 g"])


@ca("v1410 giấy mẻ lớn gửi về: 1.500 cạnh số in 1.500 thì rõ nghĩa; lệch xa hoặc nét chữ mờ thì vẫn chờ người xem")
def _doc_ve():
	san = lambda can: [dict(x, ten="Bột Mì", ma="NVLX02") for x in T.dong_me_lon([_dong("Bột Mì", str(can))], 1)]  # noqa: E731
	la("một nghìn rưỡi", [(x["so"], x["chac"]) for x in [_dong("Bột Mì", "1.500", san(1480))]], [(1500.0, 1)])
	la("một phẩy rưỡi", [(x["so"], x["chac"]) for x in [_dong("Bột Mì", "1.500", [dict(san(2)[0], can_so=1.5)])]], [(1.5, 1)])
	# Codex #1497: đơn vị in sẵn cạnh ô nên bếp chỉ ghi số. Máy đọc không thấy đơn vị thì theo đơn vị in, không ngầm coi là gram.
	kg = [dict(san(2)[0], can_so=1.5, can_dvt="Kg")]
	def doc(viet, dvt):
		d = T.doc_tra_loi({"mon": [{"ten": "A", "dong": [{"ten": "Bột Mì", "so": viet, "dvt": dvt, "chac": True}]}]}, 1, NAY)[0]["dong"][0]
		x = T.dung_dong(d, kg, lambda t: [])
		return x["sl"], x["chac"]
	la("phiếu in kg", [doc("1.500", ""), doc("1,6", ""), doc("1,6", "kg"), doc("1600", "g")], [(1500.0, 1), (1600.0, 1), (1600.0, 1), (1600.0, 1)])
	la("đơn vị lạ hoặc khác đơn vị in thì chờ người xem", [doc("1.500", "xyz")[1], doc("1.500", "g")[1]], [0, 0])
	la("và số giữ nguyên như đã đọc", T._theo_so_in({"so": 1500.0, "dvt": "xyz", "chac": 0, "ro": 1}, kg[0])["so"], 1500.0)
	la("lệch xa số in", _dong("Bột Mì", "1.500", san(600))["chac"], 0)
	la("nét mờ", _dong("Bột Mì", "1.500", san(1500), chac=False)["chac"], 0)
	la("giấy ghi kg mà số in là g thì không tự nhận", T._theo_so_in({"viet": "1.500", "so": 1500.0, "dvt": "kg", "chac": 0, "ro": 1}, san(1500)[0])["chac"], 0)
	dung("lời dặn máy đọc cấm lấy cột Cần cân", '"Mẻ thử", "Cần cân"' in T.HOI and "PHIẾU MẺ LỚN" in T.HOI)


@ca("v1410 mẻ lớn không đổi kết luận của món")
def _ket_luan():
	o = lambda chot, me=0: {"trang_thai": T.DA_DOC, "chot": chot, "me_lon": me}  # noqa: E731
	la("mẻ lớn phải sửa, món vẫn Đạt", T.ket_luan([o("Đạt"), o("Sửa tiếp", 1)]), "dat")
	la("chỉ có mẻ lớn Đạt thì chưa phải món Đạt", T.ket_luan([o("Sửa tiếp"), o("Đạt", 1)]), "dang_thu")


@ca("v1410 tờ in: số cần cân đậm, dòng thiếu số ghi Hỏi R&D, chữ trên giấy không thành mã, chữ chìm MẺ LỚN")
def _to_in():
	san = {"nhan": 5, "tu_lan": 3, "ra": "30 cái", "nhan_xet": "<b>x</b>", "cach_lam": [("Lần 1", "Nướng 165 độ")], "dong": T.dong_me_lon([_dong("Đường Cát", "120"), _dong("Bột Mì", "1.500")], 5)}
	ht = T.html_me_lon("TM2701-009", "Tart <i>Dừa", 1, san)
	for s in ("TM2701-009", "Mẻ lớn 1 · Nhân 5 lần từ mẻ thử lần 3", "<b>600 g</b>", "<b>Hỏi R&amp;D</b>", "Nướng 165 độ", "dự tính 30 cái", "&lt;b&gt;x&lt;/b&gt;", "M%E1%BA%BA%20L%E1%BB%9AN"):
		dung(s, s in ht)
	la("đơn vị in sẵn ở ô Cân thật, Ra được, Bỏ đi", (ht.count("<td class='cc dv'>g</td>"), ht.count('<i class="dvt">cái</i>')), (2, 2))
	dung("không lọt thẻ", "<i>Dừa" not in ht)


def _rows(*cac):
	return [Doi(dict({"name": "L%d" % i, "trang_thai": T.DA_DOC, "me_lon": 0, "nhan": 0, "tu_lan": "", "chot": "", "cach_lam": "", "nhan_xet": "", "ra_duoc": "", "dong": "[]", "ngay": "", "nguoi": "", "nem": "{}", "phieu": "{}",
		"ten_giay": "", "vi_sao": ""}, **r)) for i, r in enumerate(cac, 1)]


@ca("v1410 phiếu chỉ in từ lần thử gần nhất đã chốt Đạt; R&D thử lại rồi thì mẻ lớn của công thức cũ không được kéo số sang")
def _nguon():
	from vagabond import thu_mon as M

	d = lambda v: json.dumps([_dong("Đường Cát", v)])  # noqa: E731
	def san(*r):
		gia = MagicMock()
		gia.get_all.return_value = _rows(*r)
		gia.throw.side_effect = ValueError
		with patch.object(M, "frappe", gia):
			try:
				x = M._san_me_lon("M1", 5)
				return x["goc"], x["ra"], [c["can"] for c in x["dong"]], [t for t, _c in x["cach_lam"]]
			except ValueError:
				return "CHẶN"
	dat = {"lan": 1, "chot": "Đạt", "dong": d("120"), "ra_duoc": "6 cái", "cach_lam": "a"}
	la("chưa có lần thử", san(), "CHẶN")
	la("lần sau chưa đạt", san(dat, {"lan": 2, "chot": "Sửa tiếp"}), "CHẶN")
	la("đạt", san(dat), ("L1", "30 cái", ["600 g"], ["Lần 1"]))
	me = {"lan": 1, "me_lon": 1, "nhan": 5, "tu_lan": "L1", "chot": "Sửa tiếp", "dong": d("500"), "cach_lam": "b"}
	la("bếp đã chỉnh", san(dat, me), ("L1", "30 cái", ["500 g"], ["Lần 1", "Mẻ lớn 1"]))
	la("giấy mẻ kế tiếp trống hết ô cân thì vẫn nhớ chỗ đã chỉnh", san(dat, me, dict(me, lan=2, nhan=10, dong="[]", cach_lam=""))[2], ["500 g"])
	la("R&D chốt công thức mới", san(dat, me, dict(dat, lan=2, dong=d("90"))), ("L3", "30 cái", ["450 g"], ["Lần 1", "Lần 2"]))


@ca("v1410 mẻ lớn không tự ra phiếu xuất kho, người bấm Chọn kho thì mới soạn")
def _khong_xuat():
	from vagabond import thu_mon as M, xuat_noi_bo

	d = SimpleNamespace(name="TM2701-009", trang_thai=T.DA_DOC, me_lon=1, lan=1, mon="M1", kho="K", phieu="{}", lech="", dong=json.dumps([dict(_dong("Đường Cát", "600"))]))
	gia, tao = MagicMock(), []
	gia.db.get_value.return_value = "Gram"
	with patch.object(M, "frappe", gia), patch.object(M, "_khoa", lambda ten: d), patch.object(M, "_luu", lambda x: None), \
			patch.object(xuat_noi_bo, "dung_nhap", lambda *a: tao.append(a) or SimpleNamespace(name="P1")), patch.object(xuat_noi_bo, "muc_dich_theo_ma", lambda m: m), patch.object(xuat_noi_bo, "bo_phan_goi_y", lambda m: ""):
		la("máy tự chạy", (M._soan("TM2701-009"), len(tao)), ("", 0))
		la("người bấm", (M._soan("TM2701-009", tay=True), len(tao)), ("P1", 1))
	dung("phiếu ghi rõ mẻ lớn", "mẻ lớn 1" in tao[0][3])


@ca("v1410 tiến độ ba mẻ chỉ đếm mẻ của công thức đang chốt; mẻ của công thức cũ còn để tra, có ghi là cũ")
def _tien_do():
	from vagabond import tim_kiem, thu_mon as M

	me = lambda lan, tu: {"lan": lan, "me_lon": 1, "nhan": 5, "tu_lan": tu, "mon": "M1"}  # noqa: E731
	o = {"chot": "Đạt", "mon": "M1", "creation": "2027-01-05"}
	rows = _rows(dict(o, lan=1), dict(o, lan=2), me(1, "L1"), me(2, "L1"), me(3, "L1"), me(4, "L2"))
	gia = MagicMock()
	gia.db.get_value.return_value = Doi({"name": "M1", "ten_mon": "A", "nhom": "", "da_bo": 0})
	gia.get_all.side_effect = lambda dt, **k: [Doi({"name": "M1", "ten_mon": "A", "nhom": ""})] if dt == M.DT_MON else sorted(rows, key=lambda r: r["lan"], reverse="desc" in k.get("order_by", ""))
	with patch.object(M, "frappe", gia), patch.object(M, "_kiem_xem", lambda: None), patch.object(M, "_xem_gia", lambda: False), patch.object(M, "_vai", lambda: set()), \
			patch.object(M, "_dem_cho", lambda: 0), patch.object(M, "getdate", lambda *a: NAY), patch.object(M.G, "_nhom_ban", lambda: []), patch.object(tim_kiem, "them_loc", lambda loc, *a: loc):
		x = M.cac_lan("M1")
		la("màn món", (x["me_da"], [(m["lan"], m["cu"]) for m in x["me_lon"]]), (1, [(4, 0), (3, 1), (2, 1), (1, 1)]))
		la("danh sách món", M.ds_mon()["ds"][0]["so_me_lon"], 1)
		rows += _rows(*[{}] * 6, dict(me(5, "L1"), trang_thai=T.DA_IN, creation="2027-01-05"), dict(me(6, "L2"), trang_thai=T.DA_IN, creation="2027-01-05"))[6:]
		gia.get_all.side_effect = lambda dt, **k: sorted((r for r in rows if r["trang_thai"] in str(k["filters"]["trang_thai"])), key=lambda r: r["lan"], reverse="desc" in k.get("order_by", ""))
		la("phiếu chờ giấy của công thức cũ có ghi là cũ", [(m["lan"], m.get("cu")) for m in M.cac_lan("M1")["me_cho"]], [(6, 0), (5, 1)])


@ca("v1410 in lại: chỉ phiếu của lần thử đang chốt Đạt; phiếu công thức cũ thì máy chủ chặn, kể cả gọi thẳng")
def _in_lai():
	from vagabond import thu_mon as M

	d1 = json.dumps([_dong("Đường Cát", "120")])
	A, B = {"lan": 1, "chot": "Đạt", "dong": d1}, {"lan": 2, "chot": "Đạt", "dong": d1}
	san = json.dumps({"nhan": 5, "tu_lan": 1, "ra": "", "dong": [], "cach_lam": [], "nhan_xet": ""})
	def in_lai(tu, *thu):
		gia = MagicMock()
		gia.get_all.return_value, gia.throw.side_effect, gia.db.get_value.return_value = _rows(*thu), ValueError, "Bánh A"
		to = SimpleNamespace(name="TM9", mon="M1", trang_thai=T.DA_IN, me_lon=1, tu_lan=tu, in_goc=san, lan=1)
		with patch.object(M, "frappe", gia), patch.object(M, "_kiem_xem", lambda: None), patch.object(M, "_khoa", lambda ten: to):
			try:
				return M.in_me_lon("M1", in_lai="TM9")["ten"]
			except ValueError:
				return "CHẶN"
	la("đang chốt A", in_lai("L1", A), "TM9")
	la("đã chốt B: phiếu A chặn, phiếu B in lại được", (in_lai("L1", A, B), in_lai("L2", A, B)), ("CHẶN", "TM9"))
	la("đang thử lại, chưa chốt", in_lai("L1", A, dict(B, chot="Sửa tiếp")), "CHẶN")


@ca("v1410 phiếu mẻ lớn bị che mã thì Chờ xem lại, không thành lần thử mới; giấy thử tay không mã vẫn vào lần mới; người xếp tay cũng không biến nó thành lần thử")
def _che_ma():
	from vagabond import thu_mon as M

	doc = lambda **k: T.doc_tra_loi({"mon": [dict({"anh": [1], "thu": True, "ten": "Bánh A", "dong": [{"ten": "Đường Cát", "so": "500", "dvt": "g", "chac": True}]}, **k)]}, 1, NAY)[0]  # noqa: E731
	mon = [{"name": "M1", "ten_mon": "Bánh A"}]
	xep = lambda m, to=None: (lambda q: (q["viec"], q["mon"]))(T.xep(m, to, mon, lambda ten: 0))  # noqa: E731
	lon, tho = {"mon": "M1", "ten_mon": "Bánh A", "trang_thai": T.DA_IN, "me_lon": 1}, {"mon": "M1", "ten_mon": "Bánh A", "trang_thai": T.DA_IN, "me_lon": 0}
	la("giấy thử viết tay", xep(doc()), ("lan_moi", "M1"))
	la("phiếu mẻ lớn che mã", xep(doc(me_lon=True)), ("cho", "M1"))
	la("che cả mã lẫn tên", xep(doc(me_lon=True, ten="")), ("cho", ""))
	la("máy không nói là giấy thử vẫn chờ", xep(doc(me_lon=True, thu=False)), ("cho", "M1"))
	la("phiếu mẻ lớn đúng mã", xep(doc(me_lon=True, ma_to="TM2701-009"), lon), ("to", "M1"))
	la("mã đọc nhầm sang một tờ thử", xep(doc(me_lon=True, ma_to="TM2701-001"), tho), ("cho", "M1"))
	dung("lời dặn máy đọc có hỏi loại phiếu", '"me_lon": <true' in T.HOI)

	giay_thu = {"anh": [1], "thu": True, "ten": "Bánh A", "dong": [{"ten": "Đường Cát", "so": "100", "dvt": "g", "chac": True}]}
	che = {"anh": [2], "thu": False, "me_lon": True, "ten": "", "dong": [{"ten": "Đường Cát", "so": "500", "dvt": "g", "chac": True}]}
	hang = {"anh": [2], "thu": False, "ten": "Bánh Khác", "dong": giay_thu["dong"]}
	lo = lambda *cac: [(xep(m)[0], m["anh"]) for m in T.bo_phieu_hang(T.doc_tra_loi({"mon": list(cac)}, 2, NAY), ["Bánh A"])]  # noqa: E731
	la("gửi chung lô với tờ thử, hai thứ tự", (lo(giay_thu, che), lo(che, giay_thu)), ([("lan_moi", [1]), ("cho", [2])], [("cho", [2]), ("lan_moi", [1])]))
	la("chung lô, phiếu lớn không đọc được dòng nào", lo(giay_thu, dict(che, dong=[])), [("lan_moi", [1]), ("cho", [2])])
	la("phiếu làm hàng bình thường chung lô vẫn bỏ", lo(giay_thu, hang), [("lan_moi", [1])])

	def nhan(m, to=None):
		luu, gia = SimpleNamespace(mon="", lan=0, me_lon=0), MagicMock()
		gia.get_all.return_value, gia.db.count.return_value, gia.new_doc.return_value = [Doi(x) for x in mon], 0, luu
		gia.db.get_value.return_value = "Bánh A"
		with patch.object(M, "frappe", gia), patch.object(M, "_khoa", lambda ten: to), patch.object(M, "_so_lan_moi", lambda *a: 2), patch.object(M, "_dien", lambda d, m, anh, dung, cho="": (d.me_lon, d.lan, bool(cho))):
			return M._nhan(m, [], None)
	la("lưu: thử tay, mẻ lớn che mã", (nhan(doc()), nhan(doc(me_lon=True))), ((0, 2, False), (1, 0, True)))
	bo = SimpleNamespace(mon="M1", ten_giay="", trang_thai=T.DA_BO, me_lon=1)
	la("mã của phiếu mẻ lớn đã bỏ, máy quên ghi loại: vẫn giữ là mẻ lớn", nhan(doc(ma_to="TM2701-009"), bo), (1, 0, True))

	def tay(**k):
		d, gia = SimpleNamespace(me_lon=1), MagicMock()
		gia.throw.side_effect = ValueError
		with patch.object(M, "frappe", gia), patch.object(M, "_lay_de_sua", lambda *a: d), patch.object(M, "_khoa", lambda ten: SimpleNamespace(trang_thai=T.DA_DOC, mon="M1", me_lon=0)):
			try:
				M.xep_to("X", **k)
				return "QUA"
			except ValueError:
				return "CHẶN"
	la("xếp tay thành lần mới, món mới, hay vào một lần thử", (tay(mon="M1"), tay(ten_moi="B"), tay(lan_cu="L1")), ("CHẶN",) * 3)


@ca("v1410 lượng nhỏ không in thành 0: 0,002 kg và 2 g như nhau, lít và ml cũng vậy, đọc lại đúng đơn vị")
def _luong_nho():
	def mot(viet, dvt, kho="Gram"):
		d = T.doc_tra_loi({"mon": [{"ten": "A", "dong": [{"ten": "Muối", "so": viet, "dvt": dvt, "chac": True}]}]}, 1, NAY)[0]["dong"][0]
		return T.dung_dong(d, [{"ten": "Muối", "ma": "NVLX03", "dvt_kho": kho}], lambda t: [])
	in_ra = lambda x, k=2: (lambda r: (r["thu"], r["can"]))(T.dong_me_lon([x], k)[0])  # noqa: E731
	la("gram", [in_ra(mot("0,002", "kg")), in_ra(mot("2", "g")), in_ra(mot("0,01", "g")), in_ra(mot("0,004", "g"), 1)], [("2 g", "4 g"), ("2 g", "4 g"), ("0,01 g", "0,02 g"), ("0,004 g", "0,004 g")])
	la("lít", [in_ra(mot("0,002", "lít", "Ml")), in_ra(mot("2", "ml", "Ml")), in_ra(mot("0,002", "lít", "Lít"))], [("2 Ml", "4 Ml")] * 3)
	la("không mất số lẻ của kg", in_ra(mot("1,2345", "kg"), 1), ("1.234,5 g", "1.234 g"))
	la("tờ thử kế tiếp cũng vậy", T.dong_in([mot("0,002", "kg")])[0]["truoc"], "2 g")
	san = T.dong_me_lon([mot("0,002", "kg")], 2)
	d = {"ten": "Muối", "viet": "4", "so": 4.0, "dvt": "", "chac": 1, "ro": 1}
	la("bếp ghi 4, không ghi đơn vị", (lambda x: (x["sl"], x["chac"]))(T.dung_dong(d, san, lambda t: [])), (4.0, 1))
