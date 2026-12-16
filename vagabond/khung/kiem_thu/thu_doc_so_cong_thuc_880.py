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
   {"viet": "khuấy đều", "sl": null}
 ]},
 {"ten": "Ganache đào", "me": 900, "dong": [
   {"viet": "Kem sữa béo", "sl": 400, "dvt": "ml", "chac": false},
   {"viet": "Dao confit", "sl": 200, "dvt": "g", "chac": true}
 ]},
 {"ten": "Ghi chú", "dong": [{"viet": "để lạnh qua đêm", "sl": "?"}]}
]}
```"""


@ca("v880: mô hình đọc sổ là mô hình rẻ, việc AI có tên để ghi chi phí")
def _mo_hinh():
	dung("dùng Haiku (rẻ nhất đọc được ảnh)", "haiku" in x.MO_HINH_DOC)
	la("chi phí AI có tên việc đọc sổ", chi_phi_ai_thuan.TEN_VIEC.get(x.VIEC_AI), "Đọc sổ công thức")
	dung("lời hỏi không chứa mã danh mục (không gửi danh mục cho AI)", "NVL" not in x.HOI and "NVL" not in x.HE_THONG)


@ca("v880: đọc câu trả lời AI: bóc khối JSON, đổi số dấu phẩy, bỏ dòng không số, bỏ công thức rỗng")
def _doc():
	kq = x.doc_tra_loi(TRA_LOI)
	la("tên bánh", kq["ten_banh"], "Bánh Đào Thử")
	la("hai công thức còn dòng (Ghi chú bị bỏ)", [c["ten"] for c in kq["cong_thuc"]], ["Đào confit", "Ganache đào"])
	d0 = kq["cong_thuc"][0]["dong"]
	la("bỏ dòng cách làm không số", [d["viet"] for d in d0], ["Đào ngâm hộp", "Đường", "Đào", "Trứng"])
	la("300,5 thành 300.5", d0[0]["sl"], 300.5)
	la("cột sau giữ số", d0[0]["sl_cot"], [601.0])
	la("đơn vị trống là Gram", d0[1]["dvt"], "Gram")
	la("quả thành Quả", d0[3]["dvt"], "Quả")
	la("ml thành Ml", kq["cong_thuc"][1]["dong"][0]["dvt"], "Ml")
	la("chac=false giữ", kq["cong_thuc"][1]["dong"][0]["chac"], False)
	la("mẻ sổ ghi 900", kq["cong_thuc"][1]["me"], 900.0)
	la("mẻ null thành None", kq["cong_thuc"][0]["me"], None)
	nem("không có JSON thì báo chụp lại", lambda: x.doc_tra_loi("Tôi không đọc được"), ValueError)
	nem("JSON không dòng nào có số thì báo", lambda: x.doc_tra_loi('{"cong_thuc":[{"ten":"a","dong":[{"viet":"b"}]}]}'), ValueError)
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
	la("mẻ không ghi: cộng dòng gram (300.5 + 80 + 50, bỏ 2 quả)", d["dong"][0]["con"]["me"], 430.5)
	la("mẻ sổ ghi giữ", d["dong"][1]["con"]["me"], 900.0)
	c1 = d["dong"][1]["con"]["dong"]
	la("Kem đọc không rõ: chờ chọn", c1[0].get("can_chon"), 1)
	la("'Dao confit' trỏ thành phần Đào confit trong phiếu", (c1[1].get("dong_id"), c1[1]["ten"], c1[1].get("ma")), ("s0", "Đào confit", None))
	la("cột sau giữ", d["dong"][0]["cot"], ["x2"])
	la("đếm: 4 khớp, 2 chờ", x.dem(d), {"khop": 4, "cho": 2})


@ca("v880: Gửi bị chặn khi còn dòng chờ chọn; Bếp gửi không cần cấp, size; Kế toán Tạo mã vẫn đủ điều")
def _kiem():
	d = x.dung_nhap(x.doc_tra_loi(TRA_LOI), tim)
	loi = dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", d, buoc=dx.BUOC_GUI)
	la("hai dòng chờ chọn chặn gửi", loi, ['Đào confit: sổ ghi "Đào", chọn đúng nguyên liệu.',
		'Ganache đào: sổ ghi "Kem sữa béo", chọn đúng nguyên liệu.'])
	d["dong"][0]["con"]["dong"][2].update({"ma": "NVLT90004", "ten": "Đào tươi"})
	d["dong"][1]["con"]["dong"][0].update({"ma": "NVLT90005", "ten": "Kem sữa béo Gia Lập", "dvt": "Ml"})
	la("chọn hết: gửi được dù chưa cấp, chưa size", dx.kiem_phieu(dx.LOAI_MOI, "Bánh Đào Thử", d, buoc=dx.BUOC_GUI), [])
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


@ca("v880: lưu phiếu: dòng đã chọn mã bỏ dấu chờ; mẻ trống lấy tổng gram; mẻ đã ghi giữ nguyên")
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
	la("mẻ trống = 100 + 30 (bỏ Ml)", d["dong"][0]["con"]["me"], 130.0)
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
