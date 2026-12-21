# -*- coding: utf-8 -*-
"""v923 Phiếu Đề xuất công thức (Linh báo 21/12/2026, anh Việt chọn sửa cả ba điểm).

1. Kế toán tạo mã BTP trước (BTPB00290-293, chưa có công thức). Bếp bấm mã gần giống
   thì công thức con bị xoá, Bếp đành tạo mã trùng. Nay dòng mã có sẵn mang cờ
   ct_cho_ma giữ công thức con, được kiểm, tính giá vốn và tạo trước như thành phần mới.
2. Kế toán chọn tay mã cấp 1, cấp 2 từng size (ma_cap): một mã một chỗ, không trùng
   mã thành phẩm hay mã thành phần.
3. Bếp chỉ ghi gram một size; máy tính các size tròn còn lại theo diện tích khuôn mỗi
   lần lưu (gram_may), người gõ vào ô nào thì ô đó thôi là của máy.
Dữ liệu là mã, số bịa cùng dạng.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import de_xuat_cong_thuc as x  # noqa: E402


def _dl_ct():
	return {"sizes": ["16"], "dong": [
		{"id": "a", "ma": "BTPB90293", "ten": "BTP Banana cremeux", "dvt": "Gram", "dich": x.CAP2, "gram": {"16": 200},
			"ct_cho_ma": 1, "con": {"me": 1000, "dong": [{"ma": "NVL-CHUOI", "ten": "Chuối", "sl": 600, "dvt": "Gram"}]}},
		{"id": "b", "ma": "BTPB90200", "ten": "BTP Banana jam", "dvt": "Gram", "dich": x.CAP2, "gram": {"16": 50}},
	]}


@ca("v923: mã có sẵn chưa có công thức (ct_cho_ma) giữ công thức con, được kiểm như thành phần mới")
def _kiem_ct_cho_ma():
	d = _dl_ct()
	la("đủ thông tin thì không lỗi", x.kiem_phieu(x.LOAI_MOI, "Bánh chuối", d), [])
	dung("can_cong_thuc: dòng có cờ", x.can_cong_thuc(d["dong"][0]))
	dung("can_cong_thuc: mã có sẵn thường thì không", not x.can_cong_thuc(d["dong"][1]))
	d["dong"][0]["con"]["dong"] = []
	la("thiếu công thức con thì báo, nói đúng là mã có sẵn",
		x.kiem_phieu(x.LOAI_MOI, "Bánh chuối", d, buoc=x.BUOC_GUI),
		["BTP Banana cremeux là mã có sẵn chưa có công thức: ghi công thức con (nguyên liệu làm ra nó)."])
	d = _dl_ct()
	d["dong"].append(dict(d["dong"][0], id="c"))
	dung("hai dòng ghi công thức cho một mã thì chặn",
		"Mã BTPB90293 có hai dòng ghi công thức con: giữ một dòng." in x.kiem_phieu(x.LOAI_MOI, "Bánh chuối", d))


@ca("v923: kế hoạch tạo và giá vốn tính dòng ct_cho_ma từ công thức con, không đòi giá của mã")
def _ke_hoach_gia():
	d = _dl_ct()
	kh = x.ke_hoach(d)
	la("dòng ct_cho_ma vào danh sách tạo công thức trước", kh["moi"], ["a"])
	gv = x.gia_von(d, {"NVL-CHUOI": 10, "BTPB90200": 20})
	# 200 g cremeux x (600 x 10 / 1000) + 50 g jam x 20 = 1200 + 1000
	la("giá vốn size 16 tính cremeux theo công thức con", gv["size"]["16"], 2200)
	la("không kêu thiếu giá mã chưa có công thức", gv["thieu"], [])
	d["dong"][0]["con"]["dong"].append({"dong_id": "a", "sl": 1})
	dung("tự dùng chính nó vẫn bị chặn", any("không được dùng lại chính nó" in s for s in x.kiem_phieu(x.LOAI_MOI, "B", d)))


@ca("v929 (gộp v927): dòng ct_cho_ma theo luật mẻ ra bắt buộc: trống thì chặn, câu nói đúng là mã có sẵn; mẻ máy cộng cũ xoá về trống")
def _me_ct_cho_ma():
	d = _dl_ct()
	d["dong"][0]["con"]["me"] = 0
	la("trống thì chặn, nói mã có sẵn", x.kiem_phieu(x.LOAI_MOI, "Bánh chuối", d, buoc=x.BUOC_GUI), [x.CAU_ME_RA_MA % "BTP Banana cremeux"])
	dung("câu nói mã có sẵn, cân phần dùng được", "là mã có sẵn chưa có công thức" in x.CAU_ME_RA_MA and "Một mẻ ra được" in x.CAU_ME_RA_MA)
	d["dong"][0]["con"].update(me=600, me_tu=1)
	x.chuan_bi_luu(d)
	la("mẻ máy cộng bản cũ xoá về trống", (d["dong"][0]["con"]["me"], d["dong"][0]["con"].get("me_tu")), (0, None))


@ca("v923: mã cấp chọn tay: một mã một chỗ, không trùng mã thành phẩm, mã thành phần; đọc bỏ size lạ")
def _ma_cap_chon():
	la("đọc bỏ size không còn, khoá lạ, mã rỗng",
		x.doc_ma_cap('{"16": {"cap2": " M1 ", "cap3": "X"}, "99": {"cap1": "M2"}, "20": {"cap1": ""}}', ["16", "20"]),
		{"16": {"cap2": "M1"}})
	la("JSON hỏng thì rỗng", x.doc_ma_cap("{hỏng", ["16"]), {})
	la("hợp lệ thì không lỗi", x.kiem_ma_cap_chon({"16": {"cap2": "M1"}, "20": {"cap2": "M2"}}, {"16": "TP16"}, []), [])
	la("một mã hai size thì chặn",
		x.kiem_ma_cap_chon({"16": {"cap2": "M1"}, "20": {"cap2": "M1"}}, {}, []),
		["Size 20 cấp 2: mã M1 đã dùng cho Size 16 cấp 2. Mỗi size, mỗi cấp một mã riêng."])
	la("trùng mã thành phẩm thì chặn", len(x.kiem_ma_cap_chon({"16": {"cap1": "TP16"}}, {"16": "TP16"}, [])), 1)
	la("trùng mã thành phần thì chặn", len(x.kiem_ma_cap_chon({"16": {"cap1": "NL1"}}, {}, [{"ma": "NL1"}])), 1)


@ca("v923: Bếp ghi một size, máy tính size tròn còn lại; tính lại khi gốc đổi; ô người gõ giữ; Slice không tính")
def _dien_size():
	d = {"sizes": ["16", "12", "20", "Slice"], "dong": [
		{"id": "a", "dich": "", "gram": {"16": 100}},
		{"id": "b", "dich": x.THANH_PHAM, "gram": {"16": 3}},
		{"id": "c", "dich": "", "gram": {}},
	]}
	x.dien_size_may(d)
	la("size 12, 20 theo diện tích khuôn từ 16", (d["dong"][0]["gram"], d["dong"][0]["gram_may"]),
		({"16": 100, "12": 56, "20": 156}, ["12", "20"]))
	la("dòng thành phẩm giữ nguyên số", d["dong"][1]["gram"], {"16": 3, "12": 3, "20": 3})
	dung("dòng trống thì không đánh dấu", "gram_may" not in d["dong"][2])
	d["dong"][0]["gram"]["16"] = 200
	x.dien_size_may(d)
	la("gốc đổi thì ô máy tính lại", d["dong"][0]["gram"]["20"], 312)
	d["dong"][0]["gram"]["20"] = 300
	d["dong"][0]["gram_may"] = ["12"]
	x.dien_size_may(d)
	la("ô người gõ (bỏ khỏi gram_may) giữ nguyên", (d["dong"][0]["gram"]["20"], d["dong"][0]["gram_may"]), (300, ["12"]))
	d["dong"][0]["dich"] = x.THANH_PHAM
	x.dien_size_may(d)
	la("Vào đâu đổi sang thành phẩm thì ô máy theo số gốc", d["dong"][0]["gram"]["12"], 200)
	d["dong"][0]["gram"]["16"] = None
	x.dien_size_may(d)
	la("mất gốc 16 thì gốc là ô người gõ kế tiếp (20)", d["dong"][0]["gram"].get("12"), 300)
	d2 = {"sizes": ["16", "20"], "dong": [{"id": "a", "dich": "", "gram": {"20": 156}, "gram_may": ["20"]}]}
	x.dien_size_may(d2)
	la("không còn gốc người ghi thì xoá ô máy", (d2["dong"][0]["gram"], "gram_may" in d2["dong"][0]), ({}, False))


@ca("v923 (Codex #900): số 0 người ghi ở một size là chọn bỏ dòng khỏi size đó, máy không điền đè; chỉ ô trống (None, chưa có) được tính")
def _so_khong_giu():
	d = {"sizes": ["16", "20", "24"], "dong": [{"id": "a", "dich": "", "gram": {"16": 100, "20": 0, "24": None}}]}
	x.dien_size_may(d)
	la("size 20 ghi 0 giữ 0, size 24 trống thì máy tính", (d["dong"][0]["gram"]["20"], d["dong"][0]["gram"]["24"] > 0, d["dong"][0]["gram_may"]), (0, True, ["24"]))
	d["dong"][0]["gram"]["24"] = 0
	d["dong"][0]["gram_may"] = []
	x.chuan_bi_luu(d)
	la("Kế toán sửa ô máy về 0: lần lưu sau vẫn 0", (d["dong"][0]["gram"]["20"], d["dong"][0]["gram"]["24"], "gram_may" in d["dong"][0]), (0, 0, False))
	d = {"sizes": ["16", "20"], "dong": [{"id": "a", "dich": x.THANH_PHAM, "gram": {"16": 3, "20": "0"}}]}
	x.dien_size_may(d)
	la("dòng thành phẩm: 0 dạng chữ cũng giữ", d["dong"][0]["gram"]["20"], "0")


@ca("v923 (Codex #900 vòng 2): bỏ một size rồi lưu thì số máy tính của size đó cũng bỏ; thêm lại size thì máy tính lại theo gốc mới")
def _bo_size_xoa_o_may():
	d = {"sizes": ["16", "20"], "dong": [{"id": "a", "dich": "", "gram": {"16": 100}}]}
	x.dien_size_may(d)
	la("size 20 máy tính", d["dong"][0]["gram"]["20"], 156)
	d["sizes"] = ["16"]
	x.dien_size_may(d)
	la("bỏ size 20: không còn số máy, không còn dấu", (d["dong"][0]["gram"], "gram_may" in d["dong"][0]), ({"16": 100}, False))
	d["dong"][0]["gram"]["16"] = 200
	d["sizes"] = ["16", "20"]
	x.dien_size_may(d)
	la("thêm lại size 20: tính theo gốc mới", (d["dong"][0]["gram"]["20"], d["dong"][0]["gram_may"]), (312, ["20"]))


@ca("v923 (Codex #900 vòng 2): mã cấp máy tự tìm và mã Kế toán chọn cùng một mã ở hai chỗ thì chặn")
def _trung_may_va_chon():
	mc = {"20": {x.CAP2: "BTPB9"}}
	may = {"16": {x.CAP2: ["BTPB9"]}, "20": {x.CAP2: ["BTPB8"]}}
	se = x.ma_cap_se_dung(mc, may)
	la("chọn tay thắng mã máy tìm; mã máy tìm duy nhất thì dùng", se, {"16": {x.CAP2: "BTPB9"}, "20": {x.CAP2: "BTPB9"}})
	loi = x.kiem_ma_cap_chon(se, {}, [])
	dung("báo trùng giữa size 16 (máy tìm) và size 20 (chọn tay)", len(loi) == 1 and "BTPB9" in loi[0])
	la("hai mã máy tìm cùng tên thì không tự chọn", x.ma_cap_se_dung({}, {"16": {x.CAP2: ["A", "B"]}}), {})


@ca("v929 (Codex #900 vòng 3): công thức con dùng mã có sẵn B mà B được ghi công thức ngay trong phiếu: B tạo trước, giá B tính từ công thức B, B tự dùng chính nó thì chặn")
def _tham_chieu_ma_ct():
	d = {"sizes": ["16"], "dong": [
		{"id": "a", "ten": "Kem A", "dvt": "Gram", "dich": x.CAP2, "gram": {"16": 100},
			"con": {"me": 100, "dong": [{"ma": "BTPB9B", "ten": "Mứt B", "sl": 50, "dvt": "Gram"},
				{"ma": "NVL-Y", "ten": "Y", "sl": 50, "dvt": "Gram"}]}},
		{"id": "b", "ma": "BTPB9B", "ten": "Mứt B", "dvt": "Gram", "dich": x.CAP2, "gram": {"16": 100}, "ct_cho_ma": 1,
			"con": {"me": 100, "dong": [{"ma": "NVL-X", "ten": "X", "sl": 100, "dvt": "Gram"}]}},
	]}
	la("B tạo trước A", x.thu_tu_tao(d["dong"]), ["b", "a"])
	gv = x.gia_von(d, {"NVL-X": 10, "NVL-Y": 20})
	la("giá vốn: A 15 đ/g, B 10 đ/g, size 16 = 2.500, không báo thiếu giá B", (gv["don_gia_moi"], gv["size"]["16"], gv["thieu"]),
		({"b": 10.0, "a": 15.0}, 2500, []))
	d["dong"][1]["con"]["dong"].append({"ma": "BTPB9B", "ten": "Mứt B", "sl": 1, "dvt": "Gram"})
	dung("B dùng chính B thì chặn", "Mứt B: công thức con không được dùng lại chính nó." in x.kiem_phieu(x.LOAI_MOI, "Bánh thử", d))
	d["dong"][1]["con"]["dong"].pop()
	d["dong"][1]["con"]["dong"].append({"dong_id": "a", "ten": "Kem A", "sl": 1, "dvt": "Gram"})
	dung("A dùng B, B dùng A thành vòng thì chặn", any("vòng" in l for l in x.kiem_phieu(x.LOAI_MOI, "Bánh thử", d)))


@ca("v923: lưu phiếu (chuan_bi_luu) có bước tự điền size; phiếu cũ đủ size không đổi")
def _luu_dien_size():
	d = {"sizes": ["16", "20"], "dong": [{"id": "a", "ma": "NL", "gram": {"16": 100}}]}
	x.chuan_bi_luu(d)
	la("lưu xong có size 20", d["dong"][0]["gram"].get("20"), 156)
	d = {"sizes": ["16", "20"], "dong": [{"id": "a", "ma": "NL", "gram": {"16": 100, "20": 150}}]}
	x.chuan_bi_luu(d)
	la("phiếu cũ Bếp ghi đủ: giữ số, không đánh dấu", (d["dong"][0]["gram"], "gram_may" in d["dong"][0]), ({"16": 100, "20": 150}, False))
