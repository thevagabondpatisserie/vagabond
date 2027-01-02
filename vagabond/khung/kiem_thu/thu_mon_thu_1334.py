# -*- coding: utf-8 -*-
"""v1343 Món thử của R&D đọc từ giấy. Ca khẳng định việc KHÔNG được xảy ra: lấy số in lần trước làm số cân, số chưa chắc lọt vào
phiếu xuất, chụp lại tờ cũ bị tính thành lấy hàng hai lần, máy tự đoán món, người không được xem giá nhận số tiền. Dữ liệu giả."""

import ast
from datetime import date
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import danh_ba_o as D, giay_bep_so_banh_thuan as GB, thu_mon_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
NAY = date(2027, 1, 5)
MA = {"duong": ("NVLX01", "Đường Cát", "Gram"), "bot": ("NVLX02", "Bột Mì Số 8", "Gram"), "kem": ("BTPX01", "Kem Chanh Dây", "Gram"), "trung": ("NVLX03", "Trứng Gà", "Quả")}


def _d(ten, so, dvt="g", chac=True):
	return {"ten": ten, "so": so, "dvt": dvt, "chac": chac}


def _doc(*mon, so_anh=1):
	return T.doc_tra_loi({"mon": list(mon)}, so_anh, NAY)


def _dong(k, viet, chac=True, dvt="g", **them):
	ma, ten, kho = MA[k]
	d = _doc({"dong": [_d(ten, viet, dvt, chac)]})[0]["dong"][0]
	return dict(T.dung_dong(d, [{"ten": ten, "ma": ma, "dvt_kho": kho}], lambda t: []), **them)


@ca("v1343 đọc số: 1.500 là chưa chắc, phẩy là số lẻ, chữ lạ không thành số")
def _so():
	for v, mong in (("280", (280.0, True, "")), ("12,5 g", (12.5, True, "g")), ("1.500", (1500.0, False, "")), ("0,125", (0.125, True, "")),
			("1/2 trái", (0.5, True, "trái")), ("28?", (None, False, "")), ("280 300", (None, False, "")), ("0", (None, False, "")), (True, (None, False, "")), (None, (None, False, ""))):
		la(repr(v), T.doc_so_can(v), mong)


@ca("v1343 một ảnh nhiều món: mỗi món một mục, không trộn nguyên liệu; ô Cân thật trống thì không có dòng")
def _nhieu_mon():
	r = _doc({"anh": [1], "thu": True, "ten": "THỬ Tart Chanh Dây lần 2", "dong": [_d("Đường", "280"), _d("Gelatin", "")]},
		{"anh": [1, 2, 9], "thu": False, "ten": "Cookie", "dong": [_d("Bơ", "100")]}, so_anh=2)
	la("tên bỏ chữ thử và số lần", [x["ten"] for x in r], ["Tart Chanh Dây", "Cookie"])
	la("nguyên liệu của ai nấy giữ, ô trống không thành dòng", [[d["ten"] for d in x["dong"]] for x in r], [["Đường"], ["Bơ"]])
	la("số ảnh bịa thì bỏ", r[1]["anh"], [1, 2])
	la("phiếu làm hàng không ghi chữ thử thì bỏ", [x["ten"] for x in T.bo_phieu_hang(r, [])], ["Tart Chanh Dây"])
	la("món đang thử thì giữ dù không ghi chữ thử", [x["ten"] for x in T.bo_phieu_hang(r, ["cookie"])], ["Tart Chanh Dây", "Cookie"])
	la("máy trả rác", (T.doc_tra_loi(None, 1, NAY), T.doc_tra_loi({"mon": "x"}, 1, NAY), _doc({"dong": "x"}, 5)), ([], [], []))
	dung("lời dặn máy đọc cấm lấy cột Lần trước", 'KHÔNG lấy số in ở cột "Lần trước"' in T.HOI and '"Cân thật"' in T.HOI)


@ca("v1343 ngày trên giấy: sau ngày gửi hay cũ quá hai tháng là đọc nhầm, lấy ngày gửi")
def _ngay():
	for v, mong in (("04/01", date(2027, 1, 4)), ("09/01", NAY), ("01/08", NAY), ("", NAY), ("30/12", date(2026, 12, 30))):
		la(v, _doc({"ten": "A", "ngay": v})[0]["ngay"], mong)


@ca("v1343 xếp tờ: mã tờ là chính; mã lạ, tờ đã bỏ, tên lệch, thử hai lần một ngày, tên gần giống đều để người xem, không đoán")
def _xep():
	mon = [{"name": "M1", "ten_mon": "Tart Chanh Dây"}, {"name": "M2", "ten_mon": "Flan Dừa"}]
	to = {"mon": "M1", "ten_mon": "Tart Chanh Dây", "trang_thai": T.DA_IN}
	m = lambda **k: dict({"ma_to": "", "ten": "", "thu": 1}, **k)  # noqa: E731
	f = lambda m, to=None, n=0: (lambda r: (r["viec"], r["mon"]))(T.xep(m, to, mon, lambda x: n))  # noqa: E731
	la("đúng mã", f(m(ma_to="TM2701-001", ten="Tart chanh dây size 16"), to), ("to", "M1"))
	la("đúng mã, giấy không ghi tên", f(m(ma_to="TM2701-001"), to), ("to", "M1"))
	la("mã không có", f(m(ma_to="TM2701-999")), ("cho", ""))
	la("tờ đã bỏ", f(m(ma_to="TM2701-001"), dict(to, trang_thai=T.DA_BO)), ("cho", "M1"))
	la("mã của món khác", f(m(ma_to="TM2701-001", ten="Flan Dừa"), to), ("cho", "M1"))
	la("giấy trắng, tên khớp", f(m(ten="tart chanh day")), ("lan_moi", "M1"))
	la("giấy trắng, đã có lần cùng ngày", f(m(ten="Tart Chanh Dây"), n=1), ("cho", "M1"))
	la("tên gần giống", f(m(ten="Tart chanh dây size 16")), ("cho", "M1"))
	la("món mới", f(m(ten="Bánh Nếp Xoài")), ("mon_moi", ""))
	la("không tên", f(m()), ("cho", ""))
	la("không ghi chữ thử", f(m(ten="Bánh Nếp Xoài", thu=0)), ("cho", ""))


@ca("v1343 dòng chưa chắc không vào phiếu: số mờ, dấu chấm hàng nghìn, chưa rõ mã, sai đơn vị, số quá lớn; người xác nhận rồi mới vào")
def _chac():
	la("rõ", (T.du_xuat(_dong("duong", "280")), _dong("duong", "280")["sl"]), (True, 280.0))
	la("đổi kg sang gram", _dong("duong", "1,2", dvt="kg")["sl"], 1200.0)
	for nhan, x in (("máy không chắc", _dong("duong", "280", False)), ("1.500", _dong("duong", "1.500")), ("không ra số", _dong("duong", "28?")), ("quá lớn", _dong("duong", "28000")),
			("đơn vị kho là quả", _dong("trung", "3")), ("không đơn vị mà kho đếm quả", _dong("trung", "3", dvt=""))):
		dung(nhan + ": không vào phiếu", not T.du_xuat(x))
		dung(nhan + ": có câu nhắc", bool(x["nhac"]))
	d = _doc({"dong": [_d("Bột lạ", "50")]})[0]["dong"][0]
	la("chưa rõ mã", (T.dung_dong(d, [], lambda t: [])["ma"], T.du_xuat(T.dung_dong(d, [], lambda t: []))), ("", False))
	x = _dong("duong", "1.500")
	la("người xác nhận rồi thì vào", T.du_xuat(dict(x, xac=1)), True)
	la("không lấy từ kho thì không vào", T.du_xuat(dict(_dong("duong", "280"), khong_xuat=1, xac=1)), False)


@ca("v1343 chụp lại tờ cũ không lấy hàng hai lần: số rõ thay số cũ, số mờ không thay số rõ, dòng đã xác nhận hay đã ghi sổ thì giữ và nêu ra")
def _gop():
	cu = [_dong("duong", "280", phieu="P1"), _dong("bot", "100")]
	la("gửi y nguyên", T.gop(cu, [_dong("duong", "280"), _dong("bot", "100")]), (cu, []))
	r, lech = T.gop(cu, [_dong("duong", "250")])
	la("số mới thay, vẫn trên phiếu cũ, dòng không thấy thì giữ", ([(x["so"], x["phieu"]) for x in r], lech), ([(250.0, "P1"), (100.0, "")], []))
	la("số mờ không thay số rõ", T.gop(cu, [_dong("duong", "250", False)])[0][0]["so"], 280.0)
	la("ảnh sau rõ hơn", T.gop([_dong("duong", "280", False)], [_dong("duong", "280")])[0][0]["chac"], 1)
	r, lech = T.gop(cu, [_dong("duong", "250")], {"P1"})
	la("đã ghi sổ: giữ số, nêu một chỗ lệch", (r[0]["so"], len(lech)), (280.0, 1))
	r, lech = T.gop([dict(cu[0], xac=1)], [_dong("duong", "250")])
	la("đã xác nhận: giữ số, nêu một chỗ lệch", (r[0]["so"], len(lech)), (280.0, 1))
	khac_ten = dict(_dong("duong", "280"), ten="Đường cát trắng")
	la("cùng mã, chép tên hơi khác: vẫn là một dòng", len(T.gop([cu[0]], [khac_ten])[0]), 1)
	la("một nguyên liệu ghi hai lần thì giữ hai dòng", [x["so"] for x in T.gop([_dong("duong", "50"), _dong("duong", "30")], [_dong("duong", "50"), _dong("duong", "35")])[0]], [50.0, 35.0])
	la("nguyên liệu thêm", len(T.gop(cu, [_dong("kem", "40")])[0]), 3)


@ca("v1343 phiếu xuất: gộp cùng mã, dùng tiếp nháp đang có, phiếu kho đã bỏ thì máy không tự soạn lại, phiếu đã ghi sổ thì dòng mới sang phiếu mới")
def _phieu():
	ds = [_dong("duong", "50"), _dong("duong", "30"), _dong("bot", "1.500")]
	r, nhap, moi = T.chia_phieu(ds, {})
	la("phiếu mới, dòng chưa chắc đứng ngoài", ([x["phieu"] for x in r], nhap, moi), (["+", "+", ""], "", True))
	la("gộp cùng mã", T.tong_theo_phieu(r, "+"), {"NVLX01": 80.0})
	co = [dict(x, phieu="P1") for x in ds[:2]] + [dict(ds[2], xac=1)]
	la("dòng vừa xác nhận vào nháp đang có", [x["phieu"] for x in T.chia_phieu(co, {"P1": "nhap"})[0]], ["P1", "P1", "P1"])
	la("đã ghi sổ thì sang phiếu mới", [x["phieu"] for x in T.chia_phieu(co, {"P1": "so"})[0]], ["P1", "P1", "+"])
	la("kho bỏ phiếu: máy không tự soạn lại", T.chia_phieu(co[:2], {"P1": "bo"})[2], False)
	la("người bấm thì soạn lại", [x["phieu"] for x in T.chia_phieu(co[:2], {"P1": "bo"}, True)[0]], ["+", "+"])


@ca("v1343 chỗ đổi giữa hai lần thử và kết luận của món")
def _doi():
	a = [_dong("duong", "120"), _dong("bot", "100"), _dong("kem", "40")]
	b = [_dong("duong", "135"), _dong("bot", "100"), _dong("trung", "3", dvt="Quả")]
	la("chỉ nói chỗ đổi và chỗ thêm", T.khac_lan_truoc(a, b), ["Đường Cát 135 g thành 120 g", "Thêm Kem Chanh Dây 40 g"])
	la("số chưa chắc thì không so", T.khac_lan_truoc([_dong("duong", "1.500")], [_dong("duong", "135")]), [])
	# Máy đọc 1.500, người xem sửa thành 150 Gram: phiếu kho, tờ in lần sau và chỗ so phải cùng nói 150.
	xac = _dong("duong", "1.500")
	xac.update(sl=150, dvt_kho="Gram", xac=1)
	la("số người xác nhận lên tờ in, chữ trên giấy vẫn giữ", (T.dong_in([xac])[0]["truoc"], xac["viet"]), ("150 g", "1.500"))
	la("và vào chỗ so, cả hai chiều", (T.khac_lan_truoc([_dong("duong", "135")], [xac]), T.khac_lan_truoc([xac], [_dong("duong", "135")])),
		(["Đường Cát 150 g thành 135 g"], ["Đường Cát 135 g thành 150 g"]))
	mo = dict(xac, so=None, viet="?")
	la("máy không đọc ra số mà người đã ghi thì vẫn in", T.dong_in([mo])[0]["truoc"], "150 g")
	kg = _dong("duong", "0,15", dvt="kg")
	la("0,15 kg và 150 g là một số", (T.khac_lan_truoc([kg], [xac]), T.khac_lan_truoc([xac], [kg])), ([], []))
	kl = lambda *c: T.ket_luan([{"trang_thai": T.DA_DOC, "chot": x} for x in c])  # noqa: E731
	la("kết luận theo lần sau cùng", (kl(), kl(""), kl("Đạt", "Sửa tiếp"), kl("Sửa tiếp", "Đạt"), kl("Bỏ món")), ("chua_thu", "dang_thu", "dang_thu", "dat", "bo"))


@ca("v1343 Hàng dùng thử: máy chủ lọc mục đích trước khi cắt số dòng, phiếu chờ ghi sổ lấy trước, mục đích lạ thì chặn")
def _loc_phieu():
	from types import SimpleNamespace
	from unittest.mock import patch

	from vagabond import xuat_kho, xuat_noi_bo

	goi = []

	def chan(cau, *a):
		raise ValueError(cau)
	gia = SimpleNamespace(get_all=lambda dt, **k: goi.append(k) or [], throw=chan)
	with patch.object(xuat_noi_bo, "frappe", gia), patch.object(xuat_kho, "_duoc_xuat", lambda: None):
		xuat_noi_bo.ds_phieu(200, "rnd")
		xuat_noi_bo.ds_phieu(200)
		for sai in ("khong-co", xuat_kho.MA_PHUC_VU_BAN):
			try:
				xuat_noi_bo.ds_phieu(200, sai)
				la("phải chặn", sai, "")
			except ValueError:
				pass
	la("lọc và thứ tự", [(k["filters"]["vgb_muc_dich_xuat"], k["order_by"]) for k in goi],
		[("rnd", "docstatus asc, creation desc"), (["not in", ["", xuat_kho.MA_PHUC_VU_BAN]], "creation desc")])


@ca("v1343 tờ in: số lần trước ở cột riêng, cột Cân thật để trống; số chưa chắc không in; tên món lạ không chèn được mã HTML")
def _to():
	h = T.html_to("TM2701-002", "Tart <b>", 2, T.dong_in([_dong("duong", "280"), _dong("bot", "1.500")]))
	dung("có số lần trước và ô trống cạnh nó", "<td>Đường Cát</td><td class='s'>280 g</td><td class='cc'></td>" in h)
	dung("số chưa chắc để trống", "<td>Bột Mì Số 8</td><td class='s'></td>" in h)
	dung("thoát chữ", "Tart &lt;b&gt;" in h and "Tart <b>" not in h)
	dung("có mã tờ, đủ ba ô Lấy ở", "TM2701-002" in h and all(o in h for o in T.O_LAY))
	t = T.html_to()
	dung("tờ trống có chỗ ghi tên món, không có cột Lần trước", "Tên món:" in t and "Lần trước</th>" not in t)


@ca("v1343 máy đọc giấy bếp nhận ra tờ thử món và không lẫn sang số bánh")
def _nhan_ra():
	v = {"to": [{"loai": "thu_mon", "anh": 2, "ten": "Tart"}, {"loai": "khac", "anh": 1}]}
	la("đúng ảnh", GB.anh_thu_mon(v, 2, []), [2])
	la("một tờ hai ảnh", GB.anh_thu_mon({"to": [{"loai": "thu_mon", "anh": [1, 2]}, {"loai": "khac", "anh": 3}]}, 3, []), [1, 2])
	la("máy chỉ nói ảnh đầu: ảnh chưa xếp vào tờ nào cũng đọc kỹ, ảnh đã là giấy khác thì không", GB.anh_thu_mon({"to": [{"loai": "thu_mon", "anh": 1}, {"loai": "so_lenh", "anh": 3}]}, 3, []), [1, 2])
	la("số ảnh bịa", GB.anh_thu_mon({"to": [{"loai": "thu_mon", "anh": 7}]}, 2, []), [1, 2])
	la("không có tờ thử", GB.anh_thu_mon({"to": [{"loai": "khac", "anh": 1, "ten": ""}]}, 2, ["Tart"]), [])


@ca("v1343 một tờ thử chụp nửa trên và nửa dưới: cả hai ảnh tới tay bước đọc kỹ, ảnh giấy khác thì không")
def _hai_nua():
	import json
	from unittest.mock import patch

	from vagabond import giay_bep_zalo as Q, thu_mon as M
	from vagabond.khung.kiem_thu.thu_giay_bep_zalo_1251 import TR, _chay, _kho_nhom, _q, _tin

	for tra in ([{"loai": "thu_mon", "ten": "Tart", "anh": 1}, {"loai": "khac", "anh": 3}], [{"loai": "thu_mon", "ten": "Tart", "anh": [1, 2]}, {"loai": "khac", "anh": 3}]):
		kho, nhan = _kho_nhom(), []
		with _q(kho):
			Q.luu_nhom(json.dumps([x["k"] for x in Q.khung()["ds"] if x["ten"] == "Nhóm Bếp Giả"]))
		kho.tin["pzl_g_%s_70" % TR[4:]] = [_tin("h1", "", 900, attachments=[{"type": "photo", "url": "https://a.test/%s.jpg" % k} for k in ("tren", "duoi", "meo")])]
		with patch.object(M, "nhan_anh", lambda tep, luc: nhan.append([b.decode().rsplit("/", 1)[1] for b, _l, _k in tep])), patch.object(M, "ten_dang_thu", lambda: []):
			_chay(kho, tra)
		la("hai nửa, không có ảnh khác", nhan, [["tren.jpg", "duoi.jpg"]])


@ca("v1343 Món đang thử: chọn nhiều trạng thái và loại trừ đều lọc thật ở máy chủ, giá trị lạ thì bỏ")
def _loc_nhieu():
	from types import SimpleNamespace
	from unittest.mock import patch

	from vagabond import tim_kiem, thu_mon as M
	from vagabond.khung.kiem_thu.nen import Doi

	mon = [Doi({"name": n, "ten_mon": n, "nhom": ""}) for n in ("m-chua", "m-dang", "m-dat")]
	lan = [Doi({"name": "L-" + m, "mon": m, "trang_thai": T.DA_DOC, "chot": c, "dong": "[]"}) for m, c in (("m-dang", "Sửa tiếp"), ("m-dat", "Đạt"))]
	gia = SimpleNamespace(get_all=lambda dt, **k: list(mon if dt == M.DT_MON else lan))
	with patch.object(M, "frappe", gia), patch.object(M, "_kiem_xem", lambda: None), patch.object(M, "_xem_gia", lambda: False), patch.object(M, "_gon", lambda r: {}), \
			patch.object(M, "_vai", lambda: set()), patch.object(M, "_dem_cho", lambda: 0), patch.object(M, "getdate", lambda *a: NAY), patch.object(M.G, "_nhom_ban", lambda: []), \
			patch.object(tim_kiem, "them_loc", lambda loc, *a: loc):
		ra = {v: ([x["name"] for x in M.ds_mon(trang_thai=v)["ds"]], M.ds_mon(trang_thai=v)["trang_thai"]) for v in ("", "dat", "dat|dang_thu", "!chua_thu", "la|dat", "la")}
	la("kết quả", ra, {"": (["m-chua", "m-dang", "m-dat"], ""), "dat": (["m-dat"], "dat"), "dat|dang_thu": (["m-dang", "m-dat"], "dat|dang_thu"),
		"!chua_thu": (["m-dang", "m-dat"], "!chua_thu"), "la|dat": (["m-dat"], "dat"), "la": (["m-chua", "m-dang", "m-dat"], "")})


@ca("v1343 quyền: vai đặt hàng, Sales, quầy không có ô R&D; mọi cửa của thu_mon đều kiểm quyền trước khi trả lời")
def _quyen():
	o = lambda *v: {"MTHU", "HTHU"} & set(D.tinh_o(list(v), {}))  # noqa: E731
	la("bếp, kho có cả hai", (len(o("Manufacturing User")), len(o("Stock Manager")), len(o("Bếp phó", "Stock User"))), (2, 2, 2))
	la("không xuất kho được thì không bày ô Hàng dùng thử", (o("Giám đốc"), o("Stock User")), ({"MTHU"}, set()))
	from vagabond import xuat_kho
	la("hai bảng vai xuất kho là một", set(D.VAI["coQuyenXuatKho"]), xuat_kho.VAI_XUAT)
	la("Sales, thu ngân, đặt hàng không có", (o("Sales User"), o("Sales Manager"), o("Employee")), (set(), set(), set()))
	cay = ast.parse((GOC / "thu_mon.py").read_text())
	for n in cay.body:
		if isinstance(n, ast.FunctionDef) and any("whitelist" in ast.dump(x) for x in n.decorator_list):
			goi = [c.func.id for c in ast.walk(n) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)]
			dung(n.name + " kiểm quyền", bool({"_kiem_xem", "_kiem_sua", "_lay_de_sua"} & set(goi)))
			ghi = any("POST" in ast.dump(x) for x in n.decorator_list)
			dung(n.name + ": cửa ghi phải kiểm quyền sửa (in tờ thì bếp nào cũng in được)", not ghi or n.name in ("in_to", "in_me_lon") or bool({"_kiem_sua", "_lay_de_sua"} & set(goi)))


@ca("v1343 chữ chìm: mọi tờ bếp ghi tay đều có, tệp trộn thì mỗi tờ đúng loại, là ảnh in được chứ không phải màu nền")
def _chu_chim():
	from urllib.parse import unquote

	from vagabond import chu_nen as C, giay_bep_thuan as G
	la("loại giấy ghi tay", sorted(set(G.LOAI_MAU) - set(C.NHAN)), ["danh_muc", "danh_muc_nvl", "danh_muc_tp"])
	la("hai loại khác nhau không chung chữ", C.NHAN["can_me"] == C.TP, False)
	chu = lambda ht: [unquote(x.split('" style=')[0]).split("</title>")[0].split(">")[-1] for x in ht.split('<img class="chim" ')[1:]]  # noqa: E731
	la("tờ thử món", (chu(T.html_to()), chu(T.html_to("TM2701-001", "Tart", 1))), (["THỬ MÓN"], ["THỬ MÓN"]))
	dong = [{"ten": "Đường Cát", "ma": "NVLX01", "sl": 120, "dvt": "Gram"}]
	tron = C.chim(G.html_can_me_chon([{"ma": "BTPX01", "ten": "Kem", "me": 1, "dvt": "Gram", "dong": dong},
		{"ma": "BAWCX01", "ten": "Bánh", "me": 1, "dvt": "Cái", "bom": "B", "tp": 1, "dong": dong}], 1), "can_me")
	la("tệp trộn", chu(tron), ["BTP", "THÀNH PHẨM", "BTP"])
	for loai, mau in (("so_lenh", G.MAU_SO_LENH), ("so_kho", G.MAU_SO_KHO), ("xuat_event", G.MAU_XUAT_EVENT), ("can_me", G.MAU_CAN_ME)):
		la(loai, chu(C.chim(G.html_tinh(mau), loai)), [C.NHAN[loai]])
	from vagabond.chu_nen_net import NET
	la("chữ nào cũng có nét vẽ sẵn, không mượn phông của máy", sorted(set("".join(C.NHAN.values()) + C.TP) - set(NET)), [])
	dung("không còn chữ gõ bằng phông trong ảnh", "font-family" not in unquote(C._hinh("THỬ MÓN")) and "<text" not in unquote(C._hinh("THỬ MÓN")))
	la("danh mục dán tường giữ nguyên", C.chim("<body>x", "danh_muc"), "<body>x")
	ma = (GOC / "giay_bep.py").read_text()
	dung("cửa in nào cũng qua chữ chìm", all("chim(" in d or "danh_muc" in d or "html_to()" in d for d in ma.splitlines() if 'return {"html"' in d))


@ca("v1343 kho sửa tay trên phiếu nháp: giấy gửi lại trùng số của kho rồi lại đổi, số của kho vẫn giữ")
def _giu_so_kho():
	import json
	from types import SimpleNamespace
	from unittest.mock import MagicMock, patch

	from vagabond import thu_mon as M
	o = lambda ma, qty: SimpleNamespace(item_code=ma, qty=qty, expense_account="", cost_center="")  # noqa: E731
	se = SimpleNamespace(items=[o("A", 100), o("B", 50)], flags=SimpleNamespace(), save=lambda: None)
	d = SimpleNamespace(trang_thai=T.DA_DOC, me_lon=0, kho="K", phieu=json.dumps({"P": {"A": 100, "B": 50}}), dong="[]", lech="")
	gia = MagicMock()
	gia.get_doc.return_value = se
	gia.db.get_value.return_value = "Đường"

	def giay(a, b):
		d.dong = json.dumps([{"ten": m, "ma": m, "sl": n, "dvt": "Gram", "chac": 1, "phieu": "P"} for m, n in (("A", a), ("B", b))])
		with patch.object(M, "frappe", gia), patch.object(M, "_khoa", lambda ten: d), patch.object(M, "_phieu_cua", lambda x: {"P": "nhap"}), \
				patch.object(M, "_luu", lambda x: None), patch.object(M.T, "du_xuat", lambda x: True):
			M._soan("L")
		return [x.qty for x in se.items]
	la("giấy đổi, kho chưa đụng: theo giấy", giay(110, 50), [110, 50])
	se.items[0].qty = 120
	la("giấy gửi lại trùng số của kho", giay(120, 60), [120, 60])
	la("giấy đổi nữa: dòng kho sửa giữ nguyên, dòng khác theo giấy", giay(130, 70), [120, 70])
	dung("có nêu ra cho người xem", "giữ số của kho" in d.lech)
