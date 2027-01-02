# -*- coding: utf-8 -*-
"""v1402 Phiếu mẻ lớn từ tờ thử đã chốt. Ca khẳng định việc KHÔNG được xảy ra: số chưa chắc bị nhân rồi in cho bếp cân, mẻ lớn đổi kết luận
của món, mẻ sau quên chỗ bếp đã chỉnh, mẻ lớn tự ra phiếu xuất kho. Dữ liệu giả."""

import json
from datetime import date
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


@ca("v1402 nhân mẻ: số chắc thì nhân, số chưa chắc để trống chứ không đoán, người xác nhận rồi thì theo số xác nhận")
def _nhan():
	thu = [_dong("Đường Cát", "120"), _dong("Bột Mì", "1.500"), _dong("Muối", "1,5"), _dong("Kem Dừa", "1.200", xac=1, sl=1200)]
	la("nhân 5", _can(T.dong_me_lon(thu, 5)), [("Đường Cát", "120 g", "600 g", 0), ("Bột Mì", "", "", 0), ("Muối", "1,5 g", "7,5 g", 0), ("Kem Dừa", "1.200 g", "6.000 g", 0)])
	la("bấm không lấy từ kho không phải xác nhận con số", T.so_dung(_dong("Bột Mì", "1.500", xac=1, khong_xuat=1)), (None, ""))
	la("không lấy từ kho mà đọc rõ thì vẫn nhân", T.so_dung(_dong("Bột Mì", "150", xac=1, khong_xuat=1))[0], 150)
	la("số lần nhân", [T.chuan_nhan(v) for v in (5, "2,5", 0, -1, "abc", None, 101, "", True, "1.500")], [5.0, 2.5, None, None, None, None, None, None, None, None])
	la("dự tính ra", [T.ra_nhan(v, 5) for v in ("6 cái", "1,2 kg", "khoảng 6", "", None, "1.500 g", "12 cái (size 16)")], ["30 cái", "6 kg", "", "", "", "", "60 cái"])


@ca("v1402 mẻ sau theo chỗ bếp đã chỉnh ở mẻ trước; lệch trong 2 phần trăm là sai số cân, giữ số của R&D; ô trống không xoá nguyên liệu")
def _chinh():
	thu = [_dong("Đường Cát", "120"), _dong("Bột Mì", "300"), _dong("Kem Dừa", "50")]
	me = [_dong("Đường Cát", "500"), _dong("Bột Mì", "1510"), _dong("Muối", "10")]
	la("nhân 10 sau mẻ nhân 5", _can(T.dong_me_lon(thu, 10, me, 5)),
		[("Đường Cát", "100 g", "1.000 g", 1), ("Bột Mì", "300 g", "3.000 g", 0), ("Kem Dừa", "50 g", "500 g", 0), ("Muối", "2 g", "20 g", 1)])
	la("số mẻ trước chưa chắc thì không theo", _can(T.dong_me_lon(thu[:1], 10, [_dong("Đường Cát", "1.500")], 5)), [("Đường Cát", "120 g", "1.200 g", 0)])


@ca("v1402 giấy mẻ lớn gửi về: 1.500 cạnh số in 1.500 thì rõ nghĩa; lệch xa hoặc nét chữ mờ thì vẫn chờ người xem")
def _doc_ve():
	san = lambda can: [dict(x, ten="Bột Mì", ma="NVLX02") for x in T.dong_me_lon([_dong("Bột Mì", str(can))], 1)]  # noqa: E731
	la("một nghìn rưỡi", [(x["so"], x["chac"]) for x in [_dong("Bột Mì", "1.500", san(1480))]], [(1500.0, 1)])
	la("một phẩy rưỡi", [(x["so"], x["chac"]) for x in [_dong("Bột Mì", "1.500", [dict(san(2)[0], can_so=1.5)])]], [(1.5, 1)])
	la("lệch xa số in", _dong("Bột Mì", "1.500", san(600))["chac"], 0)
	la("nét mờ", _dong("Bột Mì", "1.500", san(1500), chac=False)["chac"], 0)
	la("đơn vị khác số in", T.dung_dong({"ten": "Bột Mì", "viet": "1.500", "so": 1500.0, "dvt": "kg", "chac": 0, "ro": 1}, san(1500), lambda t: [])["chac"], 0)
	dung("lời dặn máy đọc cấm lấy cột Cần cân", '"Mẻ thử", "Cần cân"' in T.HOI and "PHIẾU MẺ LỚN" in T.HOI)


@ca("v1402 mẻ lớn không đổi kết luận của món")
def _ket_luan():
	o = lambda chot, me=0: {"trang_thai": T.DA_DOC, "chot": chot, "me_lon": me}  # noqa: E731
	la("mẻ lớn phải sửa, món vẫn Đạt", T.ket_luan([o("Đạt"), o("Sửa tiếp", 1)]), "dat")
	la("chỉ có mẻ lớn Đạt thì chưa phải món Đạt", T.ket_luan([o("Sửa tiếp"), o("Đạt", 1)]), "dang_thu")


@ca("v1402 tờ in: số cần cân đậm, dòng thiếu số ghi Hỏi R&D, chữ trên giấy không thành mã, chữ chìm MẺ LỚN")
def _to_in():
	san = {"nhan": 5, "tu_lan": 3, "ra": "30 cái", "nhan_xet": "<b>x</b>", "cach_lam": [("Lần 1", "Nướng 165 độ")], "dong": T.dong_me_lon([_dong("Đường Cát", "120"), _dong("Bột Mì", "1.500")], 5)}
	ht = T.html_me_lon("TM2701-009", "Tart <i>Dừa", 1, san)
	for s in ("TM2701-009", "Mẻ lớn 1 · Nhân 5 lần từ mẻ thử lần 3", "<b>600 g</b>", "<b>Hỏi R&amp;D</b>", "Nướng 165 độ", "dự tính 30 cái", "&lt;b&gt;x&lt;/b&gt;", "M%E1%BA%BA%20L%E1%BB%9AN"):
		dung(s, s in ht)
	la("đơn vị in sẵn ở ô Cân thật, Ra được, Bỏ đi", (ht.count("<td class='cc dv'>g</td>"), ht.count('<i class="dvt">cái</i>')), (2, 2))
	dung("không lọt thẻ", "<i>Dừa" not in ht)


def _rows(*cac):
	return [Doi(dict({"name": "L%d" % i, "trang_thai": T.DA_DOC, "me_lon": 0, "nhan": 0, "tu_lan": "", "chot": "", "cach_lam": "", "nhan_xet": "", "ra_duoc": "", "dong": "[]"}, **r)) for i, r in enumerate(cac, 1)]


@ca("v1402 phiếu chỉ in từ lần thử gần nhất đã chốt Đạt; R&D thử lại rồi thì mẻ lớn của công thức cũ không được kéo số sang")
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
	la("R&D chốt công thức mới", san(dat, me, dict(dat, lan=2, dong=d("90"))), ("L3", "30 cái", ["450 g"], ["Lần 1", "Lần 2"]))


@ca("v1402 mẻ lớn không tự ra phiếu xuất kho, người bấm Chọn kho thì mới soạn")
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
