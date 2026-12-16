# -*- coding: utf-8 -*-
"""v878 Kế hoạch mua hàng: cộng hao sơ chế, nguyên liệu chỉ trừ tồn Kho tổng.

Giám đốc chốt 16/12/2026. Ca chốt, toàn dữ liệu GIẢ:
  - cần gồm hao = cần theo công thức x (1 + hao / 100), tính ở MỘT hàm;
  - 0 và ô trống là không cộng; số nhập sai trên Desk (âm, quá 100) không làm
    số mua phồng hay âm;
  - số thiếu, số mua, trạng thái đều tính trên số đã cộng hao;
  - dòng nguyên liệu đọc tồn Kho tổng (khoá "ton"), không đọc tồn mọi kho;
  - ô nhập phần trăm: rỗng là 0, chữ, số âm, số quá 100 bị báo;
  - tệp Excel có cột hao và cột cần gồm hao, vẫn nhập lại được.
"""

import inspect

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import ke_hoach_mua as k  # noqa: E402

DV = {"dvt": "Gram", "dvt_mua": "Kg", "he_so": 1000, "gia_mua": 50000}


@ca("v878: cần gồm hao = cần x (1 + hao/100); 0, trống, số sai ngoài 0 tới 100 là không cộng")
def _can():
	la("10% của 1000", k.can_gom_hao(1000, 10), (1100.0, 10.0))
	la("0 là không cộng", k.can_gom_hao(1000, 0), (1000.0, 0.0))
	la("trống là không cộng", k.can_gom_hao(1000, None), (1000.0, 0.0))
	la("chuỗi rỗng là không cộng", k.can_gom_hao(1000, ""), (1000.0, 0.0))
	la("số âm nhập sai trên Desk không làm giảm số cần", k.can_gom_hao(1000, -20), (1000.0, 0.0))
	la("quá trần không làm số mua phồng", k.can_gom_hao(1000, 500), (1000.0, 0.0))
	la("đúng trần 100 thì gấp đôi", k.can_gom_hao(1000, 100), (2000.0, 100.0))
	la("số lẻ 12,5", k.can_gom_hao(800, 12.5), (900.0, 12.5))


@ca("v878: số thiếu, số mua, tiền và trạng thái tính trên số đã cộng hao")
def _dong():
	d = k.dong_mua("N", 1000, {"ton": 300}, dict(DV, hao=10))
	la("cần 1000 + 10% = 1100, tồn 300, thiếu 800, mua 1 kg", (d["can"], d["hao"], d["can_hao"], d["thieu"], d["so_mua"], d["tien"], d["trang_thai"]),
		(1000.0, 10.0, 1100.0, 800.0, 1.0, 50000, "thieu"))
	d = k.dong_mua("N", 1000, {"ton": 1000}, dict(DV, hao=10))
	la("tồn đủ số công thức nhưng chưa đủ phần hao: vẫn thiếu 100", (d["thieu"], d["trang_thai"]), (100.0, "thieu"))
	d = k.dong_mua("N", 1000, {"ton": 1000, "cho_ve": 100}, dict(DV, hao=10))
	la("phần hao được bù bằng hàng chờ về: đủ khi hàng về", (d["thieu"], d["trang_thai"]), (0.0, "cho"))
	d = k.dong_mua("N", 1000, {"ton": 1100}, dict(DV, hao=10))
	la("tồn đủ cả phần hao: đủ", d["trang_thai"], "du")
	d = k.dong_mua("N", 1000, {"ton": 300}, DV)
	la("chưa khai hao: như cũ", (d["hao"], d["can_hao"], d["thieu"]), (0.0, 1000.0, 700.0))


@ca("v878: nguyên liệu trừ tồn Kho tổng (khoá ton), hàng ở kho khác (ton_tat_ca) không được trừ")
def _kho_tong():
	d = k.dong_mua("N", 1000, {"ton": 200, "ton_tat_ca": 900}, DV)
	la("Kho tổng 200, bếp giữ 700: vẫn thiếu 800", (d["ton"], d["thieu"]), (200.0, 800.0))
	d = k.dong_mua("N", 1000, {"ton_tat_ca": 900}, DV)
	la("chỉ có số mọi kho thì coi như Kho tổng chưa có", (d["ton"], d["thieu"]), (0.0, 1000.0))
	nguon = inspect.getsource(k._tinh)
	dung("máy chủ hỏi tồn theo đúng Kho tổng", "kho=KHO_GOC" in nguon and "from vagabond.kho_san_xuat import KHO_GOC" in nguon)


@ca("v878: ô nhập phần trăm hao: rỗng là 0; chữ, số âm, số quá 100 bị báo; nhận dấu phẩy và dấu %")
def _doc():
	la("rỗng", k.doc_hao(""), (0.0, None))
	la("None", k.doc_hao(None), (0.0, None))
	la("0", k.doc_hao(0), (0.0, None))
	la("số nguyên", k.doc_hao("15"), (15.0, None))
	la("dấu phẩy kiểu Việt", k.doc_hao("12,5"), (12.5, None))
	la("có dấu %", k.doc_hao("8%"), (8.0, None))
	la("đúng trần", k.doc_hao(100), (100.0, None))
	dung("chữ", k.doc_hao("nhiều")[1])
	dung("âm", k.doc_hao(-1)[1])
	dung("quá trần", k.doc_hao(100.5)[1])
	dung("nan", k.doc_hao("nan")[1])


@ca("v878: tệp Excel có cột Hao sơ chế và Cần gồm hao, cột tồn ghi rõ Kho tổng; cột Số mua vẫn nhập lại được")
def _excel():
	nvl = k.dong_mua("N1", 1000, {"ton": 300}, dict(DV, hao=10))
	nvl.update({"ten": "Bột mẫu", "dung_cho": ["Bánh một"]})
	bang = dict(k.bang_xuat({"nvl": [nvl], "btp": [], "banh": []}))
	dau, dong = bang[k.TEN_SHEET_NVL][0], bang[k.TEN_SHEET_NVL][1]
	o = dict(zip(dau, dong))
	la("ba cột cần", (o["Cần theo công thức"], o["Hao sơ chế (%)"], o["Cần gồm hao"]), (1000.0, 10.0, 1100.0))
	la("cột tồn là của Kho tổng", o["Tồn Kho tổng"], 300.0)
	dung("nguyên liệu không còn cột Tồn mọi kho", "Tồn mọi kho" not in dau)
	la("thiếu và số mua", (o["Còn thiếu"], o["Số mua"]), (800.0, 1.0))
	dong[dau.index("Số mua")] = 3
	la("sửa Số mua rồi đọc lại", k.doc_bang_so_mua([dau, dong], ["N1"]), {"sua": {"N1": 3.0}, "loi": []})


@ca("v878: không còn chỗ nào tự nhân phần trăm hao ngoài can_gom_hao; luu_hao soát quyền, soát mã, khoá dòng trước khi ghi")
def _mot_nguon():
	nguon = inspect.getsource(k)
	la("phép cộng hao chỉ viết một lần", nguon.count("/ 100.0"), 1)
	ghi = inspect.getsource(k.luu_hao)
	thu_tu = [ghi.index(x) for x in ("_chan_mua(", "doc_hao(", "for update", "set_value(")]
	la("thứ tự: quyền, số hợp lệ, khoá và soát mã, rồi mới ghi", thu_tu, sorted(thu_tu))
	la("ô khai trên mã hàng có insert_after", [bool(f.get("insert_after")) for f in k.TRUONG_MOI["Item"]], [True])
