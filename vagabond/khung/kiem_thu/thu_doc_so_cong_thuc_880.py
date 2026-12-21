# -*- coding: utf-8 -*-
"""v880 Chụp trang sổ công thức thành phiếu Đề xuất công thức (anh Việt chọn 16/12/2026).

Bếp viết công thức bánh mới vào sổ; Kế toán phải phác Excel rồi đi hỏi lại. Nay Bếp
chụp trang sổ, máy đọc (mô hình AI rẻ nhất, không gửi danh mục), khớp tên với mã ở
máy chủ, dòng chưa chắc để Bếp chọn; còn dòng chờ chọn thì không Gửi được. Bếp không
chọn cấp, không nhập gram từng size: Kế toán xếp lúc Tạo mã.

Dữ liệu dưới đây là GIẢ cùng dạng (mã, tên, số).
"""

import base64
import json

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import chi_phi_ai_thuan  # noqa: E402
from vagabond import de_xuat_cong_thuc as dx  # noqa: E402
from vagabond import doc_so_cong_thuc as x  # noqa: E402

DM = [
	{"ma": "NVLT90001", "ten": "Bơ lạt Gia Lập 82%", "dvt": "Gram"},
	{"ma": "NVLT90002", "ten": "Đường cát trắng", "dvt": "Gram"},
	{"ma": "NVLT90003", "ten": "Đào ngâm hộp", "dvt": "Gram"},
	{"ma": "NVLT90004", "ten": "Đào tươi", "dvt": "Gram"},
	{"ma": "NVLT90005", "ten": "Kem sữa béo Gia Lập", "dvt": "Ml"},
	{"ma": "NVLT90006", "ten": "Trứng gà", "dvt": "Quả"},
]


def tim(viet):
	return [u for u in DM if dx.xep_goi_y(viet, [u])]


TRA_LOI = """Đây là kết quả:
```json
{"ten_banh": "Bánh Đào Thử", "cong_thuc": [
 {"ten": "Đào confit", "me": null, "cot": ["x2"], "dong": [
   {"viet": "Đào ngâm hộp", "sl": "300,5", "dvt": "g", "sl_cot": [601], "chac": true},
   {"viet": "Đường", "sl": 80, "dvt": "", "chac": true},
   {"viet": "Đào", "sl": 50, "dvt": "g", "chac": true},
   {"viet": "Trứng", "sl": 2, "dvt": "quả", "chac": true},
   {"viet": "", "sl": 5}
 ]},
 {"ten": "Ganache đào", "me": 900, "dong": [
   {"viet": "Kem sữa béo", "sl": 400, "dvt": "ml", "chac": false},
   {"viet": "Dao confit", "sl": 200, "dvt": "g", "chac": true}
 ]},
 {"ten": "Ghi chú", "dong": [{"viet": "", "sl": 3}]}
]}
```"""


@ca("v880: mô hình đọc sổ là mô hình rẻ, việc AI có tên để ghi chi phí")
def _mo_hinh():
	dung("dùng Haiku (rẻ nhất đọc được ảnh)", "haiku" in x.MO_HINH_DOC)
	la("chi phí AI có tên việc đọc sổ", chi_phi_ai_thuan.TEN_VIEC.get(x.VIEC_AI), "Đọc sổ công thức")
	dung("lời hỏi không chứa mã danh mục (không gửi danh mục cho AI)", "NVL" not in x.HOI and "NVL" not in x.HE_THONG)


@ca("v880: đọc câu trả lời AI: bóc khối JSON, đổi số dấu phẩy, bỏ dòng không tên, bỏ công thức rỗng")
def _doc():
	kq = x.doc_tra_loi(TRA_LOI)
	la("tên bánh", kq["ten_banh"], "Bánh Đào Thử")
	la("hai công thức còn dòng (Ghi chú bị bỏ)", [c["ten"] for c in kq["cong_thuc"]], ["Đào confit", "Ganache đào"])
	d0 = kq["cong_thuc"][0]["dong"]
	la("bỏ dòng không tên", [d["viet"] for d in d0], ["Đào ngâm hộp", "Đường", "Đào", "Trứng"])
	la("300,5 thành 300.5", d0[0]["sl"], 300.5)
	la("cột sau giữ số", d0[0]["sl_cot"], [601.0])
	la("đơn vị trống để trống (dùng đơn vị của mã)", d0[1]["dvt"], "")
	la("quả thành Quả", d0[3]["dvt"], "Quả")
	la("ml thành Ml", kq["cong_thuc"][1]["dong"][0]["dvt"], "Ml")
	la("chac=false giữ", kq["cong_thuc"][1]["dong"][0]["chac"], False)
	la("mẻ sổ ghi 900", kq["cong_thuc"][1]["me"], 900.0)
	la("mẻ null thành None", kq["cong_thuc"][0]["me"], None)
	nem("không có JSON thì báo chụp lại", lambda: x.doc_tra_loi("Tôi không đọc được"), ValueError)
	nem("JSON không dòng nào có tên thì báo", lambda: x.doc_tra_loi('{"cong_thuc":[{"ten":"a","dong":[{"sl":3}]}]}'), ValueError)
	la("số âm, chữ, True không phải số", [x._so(-1), x._so("abc"), x._so(True), x._so("0")], [None, None, None, None])


@ca("v880: khớp mã chỉ tự điền khi chắc; không chắc thì để Bếp chọn trong 3 gợi ý")
def _khop():
	k = x.khop_ma("Đào ngâm hộp", tim("Đào ngâm hộp"))
	la("đủ chữ, một mã đứng đầu: tự điền", k, {"ma": "NVLT90003", "chon": []})
	k = x.khop_ma("Đào", tim("Đào"))
	la("Đào khớp hai mã ngang điểm: để chọn", k["ma"], "")
	la("gợi ý cả hai", sorted(u["ma"] for u in k["chon"]), ["NVLT90003", "NVLT90004"])
	k = x.khop_ma("Đào ngâm hộp", tim("Đào ngâm hộp"), chac=False)
	la("AI đọc không rõ: không tự điền dù khớp", k["ma"], "")
	la("không rõ vẫn gợi ý", [u["ma"] for u in k["chon"]][:1], ["NVLT90003"])
	k = x.khop_ma("Đường nâu", tim("Đường nâu"))
	la("thiếu chữ 'nâu' trong mã: không tự điền", k["ma"], "")
	k = x.khop_ma("Matcha", tim("Matcha"))
	la("không ứng viên: rỗng", k, {"ma": "", "chon": []})
	la("tối đa 3 gợi ý", len(x.khop_ma("Gia Lập", DM)["chon"]) <= 3, True)


@ca("v880: dựng phiếu nháp: mỗi công thức con là thành phần mới, dòng trỏ công thức khác trong phiếu, mẻ cộng gram")
def _dung():
	kq = x.doc_tra_loi(TRA_LOI)
	d = x.dung_nhap(kq, tim)
	la("không size (Kế toán xếp)", d["sizes"], [])
	la("hai thành phần mới", [(c["id"], c["ten"], c.get("ma")) for c in d["dong"]], [("s0", "Đào confit", None), ("s1", "Ganache đào", None)])
	la("Bếp không chọn cấp", [c["dich"] for c in d["dong"]], ["", ""])
	c0 = d["dong"][0]["con"]["dong"]
	la("Đào ngâm hộp tự có mã", c0[0].get("ma"), "NVLT90003")
	la("tên viết giữ để Kế toán so", c0[0]["viet"], "Đào ngâm hộp")
	la("Đào: chờ chọn", (c0[2].get("ma"), c0[2].get("can_chon")), (None, 1))
	la("Trứng 2 quả: đơn vị mã", (c0[3].get("ma"), c0[3]["dvt"]), ("NVLT90006", "Quả"))
	la("mẻ không ghi: để trống", d["dong"][0]["con"]["me"], 0)
	la("còn dòng chờ chọn: lưu chưa cộng mẻ", dx.chuan_bi_luu(json.loads(json.dumps(d)))["dong"][0]["con"]["me"], 0)
	la("mẻ sổ ghi giữ", d["dong"][1]["con"]["me"], 900.0)
	c1 = d["dong"][1]["con"]["dong"]
	la("Kem đọc không rõ: chờ chọn", c1[0].get("can_chon"), 1)
	la("'Dao confit' trỏ thành phần Đào confit trong phiếu", (c1[1].get("dong_id"), c1[1]["ten"], c1[1].get("ma")), ("s0", "Đào confit", None))
	la("cột sau giữ", d["dong"][0]["cot"], ["x2"])
	la("đếm: 4 khớp, 2 chờ", x.dem(d), {"khop": 4, "cho": 2})


@ca("v880: Gửi bị chặn khi còn dòng chờ chọn; Bếp gửi không cần cấp, size; Kế toán Tạo mã vẫn đủ điều")
def _kiem():
	d = x.dung_nhap(x.doc_tra_loi(TRA_LOI), tim)
	loi = dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI)
	la("hai dòng chờ chọn chặn gửi", loi, ['Đào confit: sổ ghi "Đào", chọn đúng nguyên liệu.',
		'Ganache đào: sổ ghi "Kem sữa béo", chọn đúng nguyên liệu.'])
	d["dong"][0]["con"]["dong"][2].update({"ma": "NVLT90004", "ten": "Đào tươi"})
	d["dong"][1]["con"]["dong"][0].update({"ma": "NVLT90005", "ten": "Kem sữa béo Gia Lập", "dvt": "Ml"})
	# Codex #839 vòng 4: Kem máy đọc chưa chắc; chọn mã chưa đủ, phải nhập lại số.
	# v927: Đào confit sổ không ghi mẻ ra nên còn câu cân mẻ ra (không còn máy cộng).
	la("chọn mã rồi vẫn chờ nhập lại số chưa chắc", dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI),
		[dx.CAU_ME_RA % "Đào confit", 'Ganache đào: dòng "Kem sữa béo" cần nhập lại số. ' + x.XEM_SO_CHUA_CHAC])
	d["dong"][1]["con"]["dong"][0].pop("xem_so")
	# v927: sổ không ghi mẻ ra thì máy KHÔNG cộng tổng; Bếp phải cân rồi ghi mới gửi được.
	la("chọn hết mà chưa cân mẻ ra: chặn gửi", dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI),
		[dx.CAU_ME_RA % "Đào confit"])
	la("lưu không tự cộng mẻ", d["dong"][0]["con"]["me"], 0)
	d["dong"][0]["con"]["me"] = 380
	la("cân xong ghi 380: gửi được dù chưa cấp, chưa size", dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI), [])
	tao = dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", d)
	dung("Tạo mã vẫn bắt chọn size", "Chọn ít nhất một size." in tao)
	dung("Tạo mã vẫn bắt chọn cấp", any("chọn thành phần này vào ruột" in s for s in tao))
	d2 = x.dung_nhap(x.doc_tra_loi(TRA_LOI), tim)
	d2["sizes"] = ["16"]
	for c in d2["dong"]:
		c["dich"] = "cap1"
	dung("Tạo mã cũng chặn dòng chờ chọn", any("chọn đúng nguyên liệu" in s for s in dx.kiem_phieu(dx.LOAI_MOI, "B", d2)))
	la("gửi vẫn bắt tên bánh, thành phần", dx.kiem_phieu(dx.LOAI_MOI, "", {"dong": []}, buoc=dx.BUOC_GUI),
		["Chưa ghi tên bánh.", "Chưa có thành phần nào."])


@ca("v880: lưu phiếu: dòng đã chọn mã bỏ dấu chờ; v927 mẻ trống để trống (không lấy tổng gram); mẻ đã ghi giữ nguyên")
def _luu():
	d = {"dong": [{"id": "a", "ten": "Kem", "con": {"me": "", "dong": [
		{"viet": "Bơ", "ma": "NVLT90001", "sl": 100, "dvt": "Gram", "can_chon": 1, "chon": [{"ma": "NVLT90001"}]},
		{"viet": "Kem", "sl": 50, "dvt": "Ml", "can_chon": 1, "chon": []},
		{"viet": "Đường", "ma": "NVLT90002", "sl": 30}]}},
		{"id": "b", "ten": "Đế", "con": {"me": 777, "dong": [{"ma": "NVLT90001", "sl": 10, "dvt": "Gram"}]}},
		{"id": "c", "ma": "NVLT90001", "con": {"me": 0, "dong": []}}]}
	dx.chuan_bi_luu(d)
	y = d["dong"][0]["con"]["dong"]
	la("dòng có mã bỏ can_chon, chon", ("can_chon" in y[0], "chon" in y[0]), (False, False))
	la("dòng chưa mã giữ can_chon", y[1].get("can_chon"), 1)
	la("còn dòng Kem chờ chọn: chưa cộng mẻ", d["dong"][0]["con"]["me"], "")
	y.pop(1)
	dx.chuan_bi_luu(d)
	la("hết dòng chờ: v927 mẻ trống vẫn trống, không lấy 100 + 30", d["dong"][0]["con"]["me"], "")
	d["dong"][0]["con"]["me"] = 0
	y.append({"viet": "Muối", "ma": "NVLT90010", "sl": 0, "xem_so": "Máy không đọc được số trên sổ: nhập số."})
	dx.chuan_bi_luu(d)
	la("dòng cần nhập số: chưa cộng mẻ", d["dong"][0]["con"]["me"], 0)
	la("mẻ đã ghi giữ", d["dong"][1]["con"]["me"], 777)
	la("dòng có mã (không phải thành phần mới) không đụng", d["dong"][2]["con"]["me"], 0)
	la("một nguồn tổng gram", x.tong_gram(y), dx.tong_gram_con(y))


@ca("v880: ảnh gửi lên: chỉ JPG, PNG, WebP; tối đa 5 trang; tối đa 4 MB; nhận cả tiền tố data:")
def _anh():
	jpg = base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 20).decode()
	png = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * 20).decode()
	ra = x.giai_anh(json.dumps([jpg, png]))
	la("hai ảnh, đúng loại", [k for _, k in ra], ["image/jpeg", "image/png"])
	nem("rỗng", lambda: x.giai_anh("[]"), ValueError)
	nem("6 trang", lambda: x.giai_anh([jpg] * 6), ValueError)
	nem("tệp PDF", lambda: x.giai_anh([base64.b64encode(b"%PDF-1.4 xxxx").decode()]), ValueError)
	to = base64.b64encode(b"\xff\xd8\xff" + b"0" * (x.BYTE_TOI_DA + 1)).decode()
	nem("quá 4 MB", lambda: x.giai_anh([to]), ValueError)
	la("WebP", x.loai_anh(b"RIFF\x00\x00\x00\x00WEBPVP8 "), "image/webp")


@ca("v880 Codex #839: đơn vị sổ khác đơn vị mã thì đổi cả số hoặc bắt nhập lại; dòng không đọc được số vẫn giữ và chặn gửi")
def _codex_839():
	dm = [{"ma": "NVLT90001", "ten": "Bơ lạt Gia Lập 82%", "dvt": "Gram"}, {"ma": "NVLT90005", "ten": "Kem sữa béo Gia Lập", "dvt": "Gram"},
		{"ma": "NVLT90002", "ten": "Đường cát trắng", "dvt": "Gram"}, {"ma": "NVLT90009", "ten": "Sữa tươi Gia Lập", "dvt": "Lít"}]

	def tim2(viet):
		return [u for u in dm if dx.xep_goi_y(viet, [u])]
	kq = x.doc_tra_loi(json.dumps({"cong_thuc": [{"ten": "Kem bơ", "dong": [
		{"viet": "Bơ lạt", "sl": 1, "dvt": "kg", "chac": True},
		{"viet": "Kem sữa béo", "sl": 400, "dvt": "ml", "chac": True},
		{"viet": "Đường cát trắng", "sl": None, "chac": False},
		{"viet": "Sữa tươi", "sl": 250, "dvt": "ml", "chac": True},
		{"viet": "Bơ lạt", "sl": 2, "dvt": "muỗng", "chac": True}]}]}, ensure_ascii=False))
	la("dòng không đọc được số vẫn giữ", [d["viet"] for d in kq["cong_thuc"][0]["dong"]], ["Bơ lạt", "Kem sữa béo", "Đường cát trắng", "Sữa tươi", "Bơ lạt"])
	la("đơn vị lạ ghi lại chữ sổ", kq["cong_thuc"][0]["dong"][4].get("dvt_la"), "muỗng")
	d = x.dung_nhap(kq, tim2)
	c = d["dong"][0]["con"]["dong"]
	la("1 kg bơ thành 1000 Gram", (c[0].get("ma"), c[0]["sl"], c[0]["dvt"]), ("NVLT90001", 1000.0, "Gram"))
	la("400 ml kem, mã tính Gram: không tự khớp, để Bếp chọn", (c[1].get("ma"), c[1].get("can_chon"), c[1]["sl"]), (None, 1, 400.0))
	la("đường không số, AI không chắc: chờ chọn và cần nhập số", (c[2].get("can_chon"), c[2]["sl"], bool(c[2].get("xem_so"))), (1, 0, True))
	la("250 ml sữa thành 0.25 Lít", (c[3].get("ma"), c[3]["sl"], c[3]["dvt"]), ("NVLT90009", 0.25, "Lít"))
	dung("2 muỗng: cần nhập lại số", bool(c[4].get("xem_so")))
	la("đếm: dòng cần nhập số là dòng chờ", x.dem(d), {"khop": 2, "cho": 3})
	c4 = dict(c[4])
	loi = dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI)
	dung("dòng không số chặn gửi", any("Đường cát trắng" in s for s in loi))
	dung("dòng đơn vị lạ chặn gửi", any("muỗng" in s for s in loi))
	c[1].update({"ma": "NVLT90005", "dvt": "Gram", "sl": 380})
	c[1].pop("can_chon")
	c[2].update({"ma": "NVLT90002", "dvt": "Gram"})
	c[2].pop("can_chon")
	for y in (c[2], c[4]):
		y["sl"] = 30
		y.pop("xem_so")
	la("nhập lại số xong mà chưa cân mẻ ra: còn chặn mẻ ra", dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI),
		[dx.CAU_ME_RA % "Kem bơ"])
	d["dong"][0]["con"]["me"] = 1300
	la("cân mẻ ra 1300 xong thì gửi được", dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI), [])
	la("quy đổi: không đổi được Ml sang Gram", [x.quy_doi(1, "Kg", "Gram"), x.quy_doi(500, "Gram", "Kg"), x.quy_doi(5, "Ml", "Gram"), x.quy_doi(5, "", "Quả")],
		[1000, 0.5, None, 5])
	la("lưu: mẻ Bếp cân giữ nguyên, không thay bằng tổng 1440", dx.chuan_bi_luu(d)["dong"][0]["con"]["me"], 1300)
	la("dòng đơn vị lạ chỉ có mã khi khớp chắc", c4.get("ma"), "NVLT90001")


@ca("v880 Codex #839 vòng 2: dòng nối thành phần trong phiếu mà máy đọc chưa chắc vẫn hiện vàng; mẻ máy cộng tính lại khi sửa dòng, mẻ Bếp nhập giữ nguyên")
def _codex_839_v2():
	kq = x.doc_tra_loi(json.dumps({"cong_thuc": [
		{"ten": "Kem thử", "dong": [{"viet": "Bơ lạt", "sl": 200, "chac": True}]},
		{"ten": "Bánh thử", "dong": [{"viet": "Kem thử", "sl": 200, "chac": False},
			{"viet": "Kem thử", "sl": 150, "chac": True}]}]}, ensure_ascii=False))
	d = x.dung_nhap(kq, tim)
	c = d["dong"][1]["con"]["dong"]
	la("cả hai dòng nối vào thành phần Kem thử", [y.get("dong_id") for y in c], ["s0", "s0"])
	dung("dòng chưa chắc: cần nhập lại số", bool(c[0].get("xem_so")))
	dung("dòng chắc: không vàng", not c[1].get("xem_so"))
	la("đếm: dòng chưa chắc là dòng chờ", x.dem(d)["cho"] >= 1, True)
	loi = dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(json.loads(json.dumps(d))), buoc=dx.BUOC_GUI)
	dung("dòng nối chưa chắc chặn gửi", any("Kem thử" in s for s in loi))

	# v927: không còn mẻ máy cộng. Phiếu lưu ở bản cũ còn dấu me_tu thì xoá về trống để
	# Bếp cân lại; mẻ Bếp nhập giữ nguyên.
	p = {"dong": [{"id": "a", "ten": "Kem", "con": {"me": 100, "me_tu": 1, "dong": [{"ma": "NVLT90001", "sl": 100, "dvt": "Gram"}]}},
		{"id": "b", "ten": "Đế", "con": {"me": 500, "dong": [{"ma": "NVLT90001", "sl": 100, "dvt": "Gram"}]}}]}
	la("mẻ máy cộng bản cũ: chưa tính là đã cân", dx.me_da_can(p["dong"][0]["con"]), False)
	dx.chuan_bi_luu(p)
	la("lưu lại: mẻ máy cộng bản cũ xoá về trống", (p["dong"][0]["con"]["me"], "me_tu" in p["dong"][0]["con"]), (0, False))
	la("mẻ Bếp nhập 500 giữ nguyên", (p["dong"][1]["con"]["me"], "me_tu" in p["dong"][1]["con"]), (500, False))
	p["dong"][0]["con"]["dong"][0]["sl"] = 300
	dx.chuan_bi_luu(p)
	la("sửa dòng rồi lưu: vẫn không tự cộng", p["dong"][0]["con"]["me"], 0)
	p["dong"][0]["con"]["me"] = 400
	dx.chuan_bi_luu(p)
	la("Bếp tự nhập mẻ: giữ 400", p["dong"][0]["con"]["me"], 400)


@ca("v880 Codex #839 vòng 3: tên khác nhau bằng con số (Kem vani 1, Kem vani 2) không tự nối nhầm; trùng nhiều thành phần thì Bếp chọn")
def _codex_839_v3():
	kq = x.doc_tra_loi(json.dumps({"cong_thuc": [
		{"ten": "Kem vani 1", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Kem vani 2", "dong": [{"viet": "Đường cát trắng", "sl": 50, "chac": True}]},
		{"ten": "Kem vani", "dong": [{"viet": "Bơ lạt", "sl": 10, "chac": True}]},
		{"ten": "Kem vani", "dong": [{"viet": "Bơ lạt", "sl": 20, "chac": True}]},
		{"ten": "Bánh thử", "dong": [
			{"viet": "Kem vani 2", "sl": 200, "chac": True},
			{"viet": "kem VANI 1", "sl": 1, "dvt": "kg", "chac": True},
			{"viet": "Kem vani", "sl": 30, "chac": True},
			{"viet": "Kem vani 3", "sl": 30, "chac": True}]}]}, ensure_ascii=False))
	d = x.dung_nhap(kq, tim)
	c = d["dong"][4]["con"]["dong"]
	la("Kem vani 2 nối đúng thành phần thứ hai", (c[0].get("dong_id"), c[0]["ten"]), ("s1", "Kem vani 2"))
	la("kem VANI 1 (1 kg) nối thành phần thứ nhất, đổi 1000 g", (c[1].get("dong_id"), c[1]["sl"]), ("s0", 1000.0))
	la("Kem vani trùng hai thành phần cùng tên: không tự nối, để chọn",
		(c[2].get("dong_id"), c[2].get("can_chon"), [g["id"] for g in c[2].get("chon_trong", [])]), (None, 1, ["s2", "s3"]))
	la("Kem vani 3 không có trong phiếu: không nối vào 1 hay 2", c[3].get("dong_id"), None)
	dung("đếm: dòng trùng là dòng chờ", x.dem(d)["cho"] >= 1)
	loi = dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(json.loads(json.dumps(d))), buoc=dx.BUOC_GUI)
	dung("dòng trùng chặn gửi", any("Kem vani" in s for s in loi))
	dm = [{"ma": "BTPX90001", "ten": "Kem vani 1", "dvt": "Gram"}]
	la("mã Kem vani 1 không tự khớp cho sổ ghi Kem vani 2", x.khop_ma("Kem vani 2", dm)["ma"], "")
	la("sổ ghi Kem vani 1 vẫn khớp", x.khop_ma("Kem vani 1", dm)["ma"], "BTPX90001")
	la("tên không số vẫn khớp mã có số", x.khop_ma("Bơ lạt", [{"ma": "NVLT90001", "ten": "Bơ lạt 82", "dvt": "Gram"}])["ma"], "NVLT90001")
	kq = x.doc_tra_loi(json.dumps({"cong_thuc": [
		{"ten": "Kem vani 1", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Kem vani 2", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Sốt dâu", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Dâu sốt", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Bánh", "dong": [{"viet": "Vani kem 2", "sl": 50, "chac": True}, {"viet": "Sốt dâu", "sl": 50, "chac": True}]}]}, ensure_ascii=False))
	c = x.dung_nhap(kq, tim)["dong"][4]["con"]["dong"]
	la("Vani kem 2 (đảo chữ) khớp theo chữ và số: chỉ Kem vani 2", (c[0].get("dong_id"), c[0].get("can_chon")), ("s1", None))
	la("Sốt dâu khớp nguyên văn thì ưu tiên, không coi Dâu sốt là trùng", (c[1].get("dong_id"), c[1].get("can_chon")), ("s2", None))



@ca("v880 Codex #839 vòng 4: số máy đọc chưa chắc phải nhập lại ở MỌI nhánh, chọn mã danh mục không xoá cảnh báo")
def _codex_839_v4():
	kq = x.doc_tra_loi(json.dumps({"cong_thuc": [
		{"ten": "Kem thử", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Kem thử", "dong": [{"viet": "Bơ lạt", "sl": 100, "chac": True}]},
		{"ten": "Bánh", "dong": [
			{"viet": "Đường", "sl": 200, "chac": False},
			{"viet": "Bơ lạt Gia Lập 82%", "sl": 50, "chac": False},
			{"viet": "Kem thử", "sl": 30, "chac": False},
			{"viet": "Đường", "sl": 20, "chac": True}]}]}, ensure_ascii=False))
	c = x.dung_nhap(kq, tim)["dong"][2]["con"]["dong"]
	la("mọi dòng chưa chắc có số đều mang cảnh báo nhập lại số", [y.get("xem_so") for y in c[:3]], [x.XEM_SO_CHUA_CHAC] * 3)
	la("dòng chắc không mang cảnh báo", c[3].get("xem_so"), None)
	y = c[0]
	y.update({"ma": "NVLT90002", "ten": "Đường cát trắng", "dvt": "Gram"})
	y.pop("can_chon", None)
	y.pop("chon", None)
	d = {"dong": [{"id": "s9", "ten": "Bánh", "con": {"me": 0, "dong": [y]}}]}
	la("Bếp chọn mã Đường mà chưa nhập lại số: vẫn là dòng chờ", x.dem(d), {"khop": 0, "cho": 1})
	loi = dx.kiem_phieu(dx.LOAI_MOI, "B", dx.chuan_bi_luu(d), buoc=dx.BUOC_GUI)
	dung("chưa nhập lại số: chặn gửi", any("Đường" in s and "nhập lại số" in s for s in loi))



@ca("v887 Codex #845: chụp sổ từ phiếu trống giữ tên bánh, size Bếp đã nhập; máy đọc xong không xoá size")
def _codex_845():
	la("đầu phiếu: cắt, bỏ rỗng, bỏ trùng", x.dau_phieu("  Bánh Đào Thử ", '["16", "", "16", "20", {"x": 1}]'),
		{"ten_banh": "Bánh Đào Thử", "sizes": ["16", "20"]})
	la("đầu vào lạ thành rỗng", x.dau_phieu(None, "không phải json"), {"ten_banh": "", "sizes": []})
	la("không có gì thì rỗng", x.dau_phieu("", None), {"ten_banh": "", "sizes": []})
	d = {"sizes": [], "dong": [{"id": "s0"}]}
	la("máy đọc xong giữ size đã có", x.giu_sizes(d, json.dumps({"sizes": ["16"], "dong": []})), {"sizes": ["16"], "dong": [{"id": "s0"}]})
	la("phiếu chưa có size: để như máy đọc", x.giu_sizes(d, "{}")["sizes"], [])
