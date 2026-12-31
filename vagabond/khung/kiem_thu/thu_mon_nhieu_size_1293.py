# -*- coding: utf-8 -*-
"""v1307: một đề xuất nhiều size, mỗi size một giá một mã, gợi ý từ món tương tự (anh Việt 31/12/2026).

Dữ liệu giả.
"""
import os
import subprocess

from vagabond import de_xuat_mon as dx
from vagabond import size_mon as sz
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1307 đọc chữ size cũ: gộp nhiều cỡ tách đủ, chữ không chắc thì không đoán")
def _doc():
	for chu, mong in (("size 16", ["cm:16"]), ("16cm", ["cm:16"]), ("12cm, 14cm và 16cm", ["cm:12", "cm:14", "cm:16"]),
			("12, 14, 16, 18 cm", ["cm:12", "cm:14", "cm:16", "cm:18"]), ("12/14 cm", ["cm:12", "cm:14"]), ("12 - 14cm", ["cm:12", "cm:14"]),
			("110gr", ["gram:110"]), ("hộp 6 cái", ["cai:6"]), ("size nhỏ, size lớn", ["chu:nho", "chu:lon"]), ("", []),
			("30 x 11 cm", None), ("16cm cao 8cm", None), ("nhân dâu", None), ("500 cm", None)):
		la("đọc %r" % chu, sz.doc(chu), mong)
	la("chỉ ô gộp mới bị chặn", [sz.nhieu_size(x) for x in ("12, 14cm", "size 16", "30 x 11 cm", "")], [True, False, False, False])
	la("chữ gọn của phiếu đọc ngược lại được", sz.doc(sz.gop_ngan(["cm:12", "cm:18"])), ["cm:12", "cm:18"])


@ca("v1307 chữ gắn vào tên mã luôn một kiểu và web đọc ra cỡ bánh")
def _nhan():
	from vagabond.kiem_banh import RE_SIZE
	import re
	for k in ("cm:12", "gram:110", "ml:250", "cai:6", "chu:lon", "chu:slice"):
		la("tách ngược từ tên: " + k, sz.tach_ten("Bánh Mẫu, " + sz.nhan(k)), ("Bánh Mẫu", k))
	dung("web đọc được", re.match(RE_SIZE, "Bánh Ổ Mẫu, " + sz.nhan("cm:12")))
	la("12cm viết về size 12cm", sz.chuan_quy_cach("12 cm"), "size 12cm")
	la("chữ khác giữ nguyên", [sz.chuan_quy_cach(x) for x in ("size 16", "30 x 11 cm", "hộp 6 cái")], ["size 16", "30 x 11 cm", "hộp 6 cái"])
	for t in ("Bánh Mẫu 30 x 11 cm", "Bánh Mẫu 16cm cao 8cm", "Bánh Số 8"):
		la("không đoán cỡ: " + t, sz.tach_ten(t), (t, ""))
	la("khoá ngoài khuôn", [sz.khoa(x) for x in ("cm:0", "cm:12.5", "cm:999", "abc", "chu:to", "cm:²")], [None] * 6)
	la("khoá trống là một cỡ, không phải thiếu", sz.khoa(""), "")


def _p(dong, **k):
	return dx.chuan_phieu(dict({"ten_mon": "Bánh Ổ Mẫu", "nhom": "Bánh Ổ", "cac_size": dong}, **k))


@ca("v1307 phiếu: mỗi size một giá, chặn size trùng, size lạ, thiếu giá, giá 0, size trong tên, và lẫn Một cỡ")
def _phieu():
	s, loi = _p([{"k": "cm:18", "gia_ban": "750.000"}, {"k": "cm:12", "gia_ban": 420000}])
	la("đủ thì không lỗi", loi, [])
	la("xếp từ nhỏ tới lớn, giá đi đúng size", s["cac_size"], [{"k": "cm:12", "gia_ban": 420000}, {"k": "cm:18", "gia_ban": 750000}])
	la("ô tóm tắt của phiếu", (s["quy_cach"], s["gia_ban"]), ("12, 18 cm", 420000))
	la("một size thì ghi đúng chữ của tên mã", _p([{"k": "cm:12", "gia_ban": 1}])[0]["quy_cach"], "size 12cm")
	mot = {"k": "cm:12", "gia_ban": 1000}
	for ten, dong, chu in (("trùng size", [mot, mot], "hai lần"), ("size lạ", [mot, {"k": "12cm", "gia_ban": 1}], "không đúng khuôn"),
			("thiếu giá", [mot, {"k": "cm:14"}], "14 cm: Ghi giá"), ("giá 0", [mot, {"k": "cm:14", "gia_ban": 0}], "14 cm: Giá bán phải lớn hơn 0"),
			("giá có chữ", [mot, {"k": "cm:14", "gia_ban": "85k"}], "14 cm: Giá bán chỉ gồm chữ số"),
			("lẫn Một cỡ", [mot, {"k": "", "gia_ban": 1}], "bỏ dòng Một cỡ"), ("không size nào", [], "ít nhất một size"),
			("quá 12 size", [{"k": "cm:%d" % i, "gia_ban": 1} for i in range(10, 23)], "tối đa 12")):
		dung("chặn " + ten, any(chu in x for x in _p(dong)[1]))
	dung("size nằm trong tên", any("Tên chỉ ghi tên món" in x for x in _p([mot], ten_mon="Bánh Ổ Mẫu 12cm")[1]))
	cu = {"ten_mon": "Bánh Ổ Mẫu", "nhom": "Bánh Ổ", "gia_ban": 5000}
	la("app cũ gửi một size", dx.chuan_phieu(dict(cu, quy_cach="size 16"))[0]["cac_size"], [{"k": "cm:16", "gia_ban": 5000}])
	dung("app cũ gửi gộp bốn size với một giá thì chặn", any("Tải lại app" in x for x in dx.chuan_phieu(dict(cu, quy_cach="12, 14, 16, 18cm"))[1]))


def _ma(ten, **gia):
	return [{"ma": "%s%s" % (ten, k), "ten": "%s, size %scm" % (ten, k[1:]), "nhom": "Bánh Ổ", "gia": g, "anh": ""} for k, g in gia.items()]


@ca("v1307 gợi ý: gom size theo món, món gần tên trước, giá theo đúng size, không có thì không bịa")
def _goi_y():
	ds = _ma("Bánh Ổ Dâu", c12=420000, c16=620000) + _ma("Bánh Ổ Xoài", c12=300000, c14=500000) + _ma("Bánh Ổ Vani", c12=310000)
	ds += [{"ma": "K", "ten": "Bánh Ổ Khay 30 x 11 cm", "nhom": "Bánh Ổ", "gia": 9000000, "anh": ""}]
	mon = sz.gom_mon(ds)
	la("cụm mở đầu của nhóm", sz.dau_ten(mon), "Bánh Ổ")
	dung("số đo lạ không bị coi là Một cỡ", "" not in [s["k"] for m in mon for s in m["sizes"]])
	x = sz.xep_giong("Bánh Ổ Dâu Tằm", mon)
	la("món gần tên đứng đầu", (x[0]["ten"], x[0]["giong"]), ("Bánh Ổ Dâu", 1))
	g = sz.gia_tung_size(x)
	la("12 theo món gần tên, 14 theo nhóm", [(g[k]["gia"], g[k]["nguon"]) for k in ("cm:12", "cm:14")], [(420000, "gan"), (500000, "nhom")])
	dung("size chưa món nào có thì không có giá gợi ý", "cm:18" not in g)
	la("size hay bán", [(s["k"], s["so"]) for s in sz.size_quen(mon)], [("cm:12", 3), ("cm:14", 1), ("cm:16", 1)])
	la("đã có mã theo đúng tên món", dx._da_co("bánh ổ dâu", ds), {"cm:12": "Bánh Ổ Dâuc12", "cm:16": "Bánh Ổ Dâuc16"})
	la("nhóm hợp tên", sz.nhom_hop("Bánh Ổ Dâu Tằm", ds + [{"ten": "Trà Dâu", "nhom": "Trà"}]), ["Bánh Ổ"])
	la("thành phần hay dùng", sz.thanh_phan_hay_dung(["Kem tươi; dâu", "kem tươi, vani"], 1), ["Kem tươi"])


@ca("v1307 nhắc giá: thiếu số 0 và size lớn không đắt hơn; giá thường thì im")
def _nhac():
	d = lambda k, g, y=None: {"k": k, "gia_ban": g, "gia_goi_y": y}
	la("thường", sz.nhac_gia([d("cm:12", 420000, 400000), d("cm:14", 520000, 500000)]), [])
	dung("thiếu số 0", "14 cm: giá thấp hơn" in sz.nhac_gia([d("cm:14", 52000, 520000)])[0])
	dung("thừa số 0", "cao hơn" in sz.nhac_gia([d("cm:14", 5200000, 520000)])[0])
	la("lớn mà không đắt hơn", len(sz.nhac_gia([d("cm:12", 500000), d("cm:14", 500000)])), 1)
	la("khác loại đo thì không so", sz.nhac_gia([d("cm:12", 500000), d("gram:110", 80000)]), [])


@ca("v1307 tin Zalo nhiều size: Kế toán thấy giá từng size; Bán hàng thấy đủ mã, không có tiền")
def _tin():
	p = _p([{"k": "cm:12", "gia_ban": 420000}, {"k": "cm:14", "gia_ban": 520000}])[0]
	cho = dx.dong_tin_cho(p, "Người thử")
	dung("giá từng size", "- 12 cm: 420.000 đ" in cho and "- 14 cm: 520.000 đ" in cho)
	xong = "\n".join(dx.dong_tin_xong(p, [("MA1", "Bánh Ổ Mẫu, size 12cm"), ("MA2", "Bánh Ổ Mẫu, size 14cm")], "Người thử"))
	dung("đủ hai mã, không tiền", "MA1" in xong and "MA2" in xong and "420" not in xong and " đ" not in xong.replace(" đề", ""))


@ca("v1307 màn đề xuất: chọn size, lấy giá gợi ý, nhắc giá, nháp cũ, trả lời muộn, Kế toán tạo và đưa lên web từng mã")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "mon_nhieu_size_1293.js")], capture_output=True)
	la("đạt: " + r.stderr.decode("utf-8")[:400], r.returncode, 0)
