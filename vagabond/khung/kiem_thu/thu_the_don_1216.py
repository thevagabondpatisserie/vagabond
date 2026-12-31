# -*- coding: utf-8 -*-
"""v1216 thẻ đơn gọn (anh Việt 30/12/2026): "Sao mặt hàng bị lặp lại? Lời chúc thì em tách chip ra chứ nhìn cho khoa học."

Luật giữ bằng ca: ghi chú tách thành phần có tên mà KHÔNG MẤT CHỮ; phần nào không nhận ra thì nằm nguyên ở Ghi chú. Dữ liệu giả."""

import itertools
import os
import re
import subprocess

from vagabond import ghi_chu_don as g
from vagabond.khung.kiem_thu import thu_so_don_745 as sd
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _phan(x):
	"""Khối gc gọn để so: bỏ ô rỗng."""
	return {k: ([{a: b for a, b in y.items() if b} for y in v] if k == "banh" else v) for k, v in x.items() if v}


def _moi_chu(o):
	if isinstance(o, dict):
		return " ".join(_moi_chu(v) for v in o.values())
	return " ".join(_moi_chu(v) for v in o) if isinstance(o, list) else str(o)


@ca("v1216 ghi chú của web: mỗi bánh ra đúng cỡ, màu, lời chúc, thiệp, đồ kèm; bánh tặng và dị ứng đứng riêng")
def _web():
	la("một bánh", _phan(g.tach("1. Epi Ø12cm | lời chúc: Chúc mừng sinh nhật Bé Na")),
		{"banh": [{"ten": "Epi", "co": "12cm", "chuc": "Chúc mừng sinh nhật Bé Na"}]})
	x = _phan(g.tach("BÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN\nDỊ ỨNG: hạt điều\n1. Epi Ø12cm | lời chúc: A | thiệp nhỏ: để trắng\n2. Candle Ø16cm | màu bánh: Hồng | không cắm cờ | kèm: Nến số 2"))
	la("cả đơn", (x["tang"], x["di_ung"]), (1, "hạt điều"))
	la("hai bánh", x["banh"], [{"ten": "Epi", "co": "12cm", "chuc": "A", "thiep": [{"loai": "Thiệp nhỏ", "chu": "", "trang": 1}]},
		{"ten": "Candle", "co": "16cm", "mau": "Hồng", "khong_co": 1, "kem": ["Nến số 2"]}])
	la("khách gõ dấu gạch đứng trong lời chúc", g.tach("1. Epi Ø12cm | lời chúc: Mẹ | Bố | kèm: Nến")["banh"][0]["chuc"], "Mẹ | Bố")
	la("Sales sửa dòng web: bỏ số, bỏ tên", [_phan(g.tach(c))["banh"][0]["chuc"] for c in ("Epi Ø12cm | lời chúc: HPBD", "lời chúc: HPBD")], ["HPBD"] * 2)
	la("chữ thêm dưới dòng web", g.tach("1. Epi Ø12cm | lời chúc: A\nGọi trước 15 phút")["con"], "Gọi trước 15 phút")


@ca("v1216 ghi chú Sales gõ tay: lời chúc, giờ nhận, thiệp, thông tin hoá đơn ra từng phần; số điện thoại không phải hoá đơn")
def _tay():
	la("lời chúc trơn", _phan(g.tach("Happy birthday Na")), {"banh": [{"chuc": "Happy birthday Na"}]})
	x = g.tach("Chúc mừng khai trương\nCông ty Giả MST 0100000000")
	la("có hoá đơn", (x["banh"][0]["chuc"], x["hd"]), ("Chúc mừng khai trương", "Công ty Giả MST 0100000000"))
	x = g.tach("Chúc Na vui\nNgười nhận 0900000001")
	la("số điện thoại là lời dặn", (x["hd"], [b["chuc"] for b in x["banh"]], x["con"]), ("", ["Chúc Na vui"], "Người nhận 0900000001"))
	la("tên công ty trong lời chúc", g.tach("Chúc mừng Công ty Giả 5 tuổi")["hd"], "")
	x = g.tach("Lời chúc: Happy Birthday\nNa\n18h\nGọi trước 15 phút")
	la("Codex #1233: lời chúc có nhãn, nhiều dòng", ([b["chuc"] for b in x["banh"]], x["con"]), (["Happy Birthday\nNa"], "18h\nGọi trước 15 phút"))
	la("có tên bánh, thiệp nhiều dòng", [(b["chuc"], b["thiep"][0]["chu"]) for b in g.tach("Epi Ø12cm | lời chúc: A | thiệp nhỏ: Gửi mẹ\nCon yêu mẹ")["banh"]], [("A", "Gửi mẹ\nCon yêu mẹ")])
	x = g.tach("Lời chúc: HPBD\nNa\nCông ty Giả MST 0100000000\nThiệp nhỏ: Gửi mẹ")
	la("lời chúc rồi hoá đơn", ([b["chuc"] for b in x["banh"]], x["hd"][:11]), (["HPBD\nNa"], "Công ty Giả"))
	dan = "18h\nGọi trước 15 phút\nNgười nhận 0900000001"
	for dau, mong in (("Thiệp nhỏ: Gửi mẹ\nCon yêu mẹ", ("", "Gửi mẹ\nCon yêu mẹ")), ("Lời chúc: Gửi mẹ\nCon yêu mẹ", ("Gửi mẹ\nCon yêu mẹ", "")), ("Gửi mẹ\nCon yêu mẹ", ("Gửi mẹ\nCon yêu mẹ", "")),
		("Epi Ø12cm | thiệp nhỏ: Gửi mẹ\nCon yêu mẹ", ("", "Gửi mẹ\nCon yêu mẹ")), ("HPBD\nThiệp nhỏ: Gửi mẹ\nCon yêu mẹ", ("HPBD", "Gửi mẹ\nCon yêu mẹ"))):
		x = g.tach(dau + "\n" + dan)
		la("Codex #1233 lượt 3, lời dặn ra khỏi chữ: " + dau[:20], ([(b["chuc"], "".join(t["chu"] for t in b["thiep"])) for b in x["banh"]], x["con"]), ([mong], dan))
	x = g.tach("Thiệp nhỏ: Gửi mẹ\nCông ty Giả\nMST 0100000000\n1 Đường Giả")
	la("thiệp rồi hoá đơn nhiều dòng", (x["banh"][0]["thiep"][0]["chu"], x["hd"], x["con"]), ("Gửi mẹ", "Công ty Giả\nMST 0100000000\n1 Đường Giả", ""))
	gon = lambda c: (lambda x: ([(b["chuc"], [t["chu"] for t in b["thiep"]]) for b in x["banh"]], x["hd"], x["con"]))(g.tach(c))
	la("Codex #1233 lượt 4: số người nhận không phải mã số thuế", gon("Chúc mừng Công ty Giả 5 tuổi\nNgười nhận 0900000001"), ([("Chúc mừng Công ty Giả 5 tuổi", [])], "", "Người nhận 0900000001"))
	la("chỉ có số điện thoại trơ sau câu chúc", gon("Chúc mừng Công ty Giả\n0900000001"), ([("Chúc mừng Công ty Giả", [])], "", "0900000001"))
	la("câu chúc có tên công ty rồi hoá đơn thật", gon("Chúc mừng Công ty Giả\nCông ty Mẫu\n0100000000"), ([("Chúc mừng Công ty Giả", [])], "Công ty Mẫu\n0100000000", ""))
	la("tên công ty rồi số gọi: không phải hoá đơn", gon("Công ty Giả\nGọi 0900000001")[1:], ("", "Gọi 0900000001"))
	la("Codex #1233 lượt 4: giờ ngay sau nhãn", gon("Lời chúc: 18h, Happy Birthday Na\nGọi trước 15 phút"), ([("Happy Birthday Na", [])], "", "18h\nGọi trước 15 phút"))
	la("giờ sau nhãn của phần không đứng cuối, và của thiệp", gon("Epi Ø12cm | lời chúc: 18h, HPBD | thiệp nhỏ: trước 11g, Gửi mẹ"), ([("HPBD", ["Gửi mẹ"])], "", "18h\ntrước 11g"))
	la("hoá đơn ngay sau nhãn, cùng dòng", gon("Lời chúc: HPBD, xuất hoá đơn Công ty Giả MST 0100000000"), ([("HPBD", [])], "xuất hoá đơn Công ty Giả MST 0100000000", ""))
	la("nhãn có mỗi giờ, nhãn ghi không", (gon("Lời chúc: 18h"), gon("Lời chúc: không")), (([], "", "18h"), ([], "", "không")))
	la("dòng web có số là trọn vẹn, Sales thêm dưới thì là ghi chú", (g.tach("1. Epi Ø12cm | lời chúc: A\nKhách quen")["con"], g.tach("1. Epi Ø12cm | lời chúc: A\nKhách quen")["banh"][0]["chuc"]), ("Khách quen", "A"))
	la("trống", _phan(g.tach("")), {})
	la("không cần cờ", (g.tach("không cắm cờ")["khong_co"], g.tach("không cắm cờ")["banh"]), (1, []))


@ca("v1216 KHÔNG MẤT CHỮ: mọi từ Sales, khách gõ còn nguyên ở một phần nào đó, kể cả ghi chú dài hơn 200 chữ")
def _khong_mat():
	mau = ["Lời chúc: Happy Birthday\nNa\n\n5 tuổi\n18h", "Lời chúc: A | thiệp nhỏ: để trắng\nB C", "18h, Chúc mừng sinh nhật mẹ", "9h-11h / cod\nHAPPY BIRTHDAY NA", "Chúc mừng | thiệp giấu tên", "mcc 123456\nChúc Na vui",
		"Thiệp nhỏ: Gửi mẹ\nCon yêu mẹ\nNa", "Epi Ø12cm - trước 11g\nGọi khách trước", "không thu tiền", "giveaway\nChúc bạn Na",
		"1. Epi Ø12cm | lời chúc: " + "chúc mừng " * 25 + "\n2. Rose Ø16cm | lời chúc: cuối | thiệp nhỏ: chữ trên thiệp",
		"Trước 15h; hộp quà\nHPBD Na 5 tuổi 🎂\nxuất hoá đơn: Công ty Giả, MST 0100000000, a@vi-du.test"]
	bo = {"lời", "chúc", "thiệp", "nhỏ", "không", "cắm", "cờ", "để", "trắng"}  # nhãn thành chip nên không còn là chữ
	for s in mau:
		con = _moi_chu({k: v for k, v in g.tach(s).items()}).lower()
		mat = [t for t in re.findall(r"\w+", s.lower().replace("ø", "")) if t not in bo and not re.fullmatch(r"[12]", t) and t not in con]
		la(s[:40], mat, [])

	# Xáo thứ tự các kiểu dòng hay gặp, mỗi lần ba dòng: thứ tự nào cũng không được mất chữ.
	dong = ["18h", "Gọi trước 15 phút", "HPBD Na", "Con yêu mẹ", "Lời chúc: Vui nhé", "Thiệp nhỏ: Gửi bà", "1. Epi Ø12cm | lời chúc: Mừng", "Epi Ø12cm | thiệp nhỏ: Xinh",
		"Người nhận 0900000001", "Xuất hoá đơn Công ty Giả", "MST 0100000000", "Chúc mừng Công ty Giả 5 tuổi", "9h-11h, Mừng thọ", "DỊ ỨNG: hạt điều", "Lời chúc: 18h, Vui", "0900000002"]
	bo |= {"dị", "ứng", "1"}
	mat = {}
	for bo_ba in itertools.permutations(dong, 3):
		con = set(re.findall(r"\w+", _moi_chu(g.tach("\n".join(bo_ba))).lower()))
		thieu = [t for t in re.findall(r"\w+", " ".join(bo_ba).lower().replace("ø", "")) if t not in bo and t not in con]
		if thieu:
			mat[bo_ba] = thieu
	la("mọi thứ tự", mat, {})

@ca("v1216 gắn vào đúng bánh: tên, cỡ tách riêng; bánh đổi mà ghi chú cũ thì giữ tên; lệch cỡ thì nói; màu Candle gắn vào bánh")
def _ghep():
	la("tên và cỡ", [g.ten_co(x) for x in ("Bánh Ổ Epi, size 12cm", "Croissant", "Tartelette Chanh, hộp nhỏ", "")], [("Epi", "12cm"), ("Croissant", ""), ("Tartelette Chanh, hộp nhỏ", ""), ("", "")])
	epi = lambda **k: dict({"ten": "Bánh Ổ Epi, size 12cm", "sl": 1}, **k)
	m = [epi(), {"ten": "Bánh Ổ Rose, size 16cm", "sl": 2}, {"ten": "Nến số 2", "sl": 1, "kem": 1}]
	x = g.ghep(m, "1. Rose Ø16cm | lời chúc: R | kèm: Nến số 2\n2. Epi Ø12cm | lời chúc: E")
	la("đúng bánh dù thứ tự khác, đồ kèm đã là món thì thôi", [(b["o"], b["chuc"], b["kem"]) for b in x["banh"]], [(1, "R", []), (0, "E", [])])
	la("đồ kèm chưa có trong đơn thì giữ", g.ghep([epi()], "1. Epi Ø12cm | kèm: Nến số 7")["banh"][0]["kem"], [{"ten": "Nến số 7"}])
	nia = lambda n: {"ten": "Nĩa gỗ", "sl": n, "kem": 1}
	kem = lambda ghi, *mon: [b["kem"] for b in g.ghep([epi()] + list(mon), ghi)["banh"]]
	la("Codex #1233: đơn thiếu số so với ghi chú thì giữ, đủ hoặc dư thì bỏ", [kem("1. Epi Ø12cm | kèm: 2 nĩa gỗ", nia(n)) for n in (1, 2, 5)], [[[{"ten": "2 nĩa gỗ"}]], [[]], [[]]])
	la("cộng của mọi chiếc rồi mới so", [kem("1. Epi Ø12cm | kèm: 2 nĩa gỗ\n2. Epi Ø12cm | kèm: Nĩa gỗ x2", nia(n)) for n in (3, 4)], [[[{"ten": "2 nĩa gỗ"}], [{"ten": "Nĩa gỗ", "sl": 2}]], [[], []]])
	la("một thứ thiếu thì chỉ nhắc đúng thứ đó", kem("1. Epi Ø12cm | kèm: Nến số 2, 2 nĩa gỗ", nia(2)), [[{"ten": "Nến số 2"}]])
	la("Codex #1233: chuỗi đồ kèm web ghi ra từng món", kem("1. Epi Ø12cm | kèm: Nến số 7, Nĩa gỗ × 2, Dĩa giấy, Hộp giấy, size 12cm, Nến 2,5 phân × 10"),
		[[{"ten": "Nến số 7"}, {"ten": "Nĩa gỗ", "sl": 2}, {"ten": "Dĩa giấy"}, {"ten": "Hộp giấy, size 12cm"}, {"ten": "Nến 2,5 phân", "sl": 10}]])
	la("web ghi Nĩa gỗ × 2, đơn đã đủ thì không nhắc lại", [kem("1. Epi Ø12cm | kèm: Nĩa gỗ × 2", nia(n)) for n in (1, 2)], [[[{"ten": "Nĩa gỗ", "sl": 2}]], [[]]])
	la("đơn hai màu Candle: số lượng ghi bằng chữ", (lambda m: (g.ghep(m, ""), m[0]["mau"])[1])([{"ten": "Bánh Ổ Candle, size 16cm", "sl": 3},
		{"ten": "Chọn bánh màu hồng", "sl": 2, "kem": 1}, {"ten": "Chọn bánh màu trắng", "sl": 1, "kem": 1}]).count(" cái"), 2)
	la("đơn nhiều loại bánh có cờ để nơi xem ghi tên", [g.ghep([epi()] + k, "1. Epi Ø12cm | lời chúc: A").get("nhieu") for k in ([], [nia(1)], [{"ten": "Rose", "sl": 1}])], [None, None, 1])
	la("đổi bánh", [(b["o"], b["ten"]) for b in g.ghep([epi()], "1. Rose Ø16cm | lời chúc: R")["banh"]], [(None, "Rose")])
	la("lệch cỡ", [(b["o"], b["lech_co"], b["co"]) for b in g.ghep([epi()], "1. Epi Ø16cm | lời chúc: R")["banh"]], [(0, 1, "16cm")])
	la("hai bánh, lời chúc không tên: không đoán", g.ghep([epi(), {"ten": "Rose", "sl": 1}], "HPBD")["banh"][0]["o"], None)
	la("một bánh, lời chúc không tên", g.ghep([epi()], "HPBD")["banh"][0]["o"], 0)
	la("ghi chú riêng của đơn", [g.ghep([epi()], "HPBD", k).get("con") for k in ("Gọi trước", "hpbd", "")], ["Gọi trước", None, None])


@ca("v1268 tên web khác tên mã hàng, giờ đứng trước số thứ tự: vẫn về đúng bánh, chữ giống nhau hiện một lần")
def _hop_tet():
	hop = lambda sl, n=9: {"ten": "Hộp bánh tết Hoa Giả, năm 2027, Hộp %d cái" % n, "sl": sl}
	dong = lambda n, thiep="để trắng", w='Hộp bánh dứa Tết 2027 "Hoa Giả" Hộp 9 bánh': "\n".join("%d. %s | thiệp Tết: %s" % (i + 1, w, thiep) for i in range(n))
	doc = lambda mon, ghi: [(b["o"], b.get("sl")) for b in g.ghep(mon, ghi)["banh"]]
	la("hai hộp cùng chữ", doc([hop(2)], dong(2)), [(0, 2)])
	la("một mã hai dòng: đủ dòng đầu mới sang dòng sau", doc([hop(10), hop(5)], dong(15)), [(0, 10), (1, 5)])
	la("chữ khác nhau thì để riêng", doc([hop(2)], dong(1, "Gửi A") + "\n" + dong(1, "Gửi B").replace("1.", "2.", 1)), [(0, None), (0, None)])
	la("hộp 6 không nhận ghi chú của hộp 9", doc([hop(2, 6)], dong(2)), [(None, 2)])
	la("tên riêng khác thì không nhận", doc([hop(1)], dong(1, w='Hộp bánh dứa Tết 2027 "Lá Giả" Hộp 9 bánh')), [(None, None)])
	epi = {"ten": "Bánh Ổ Epi, size 12cm", "sl": 2}
	la("chiếc có đồ kèm để riêng", doc([dict(epi)], "1. Epi Ø12cm | kèm: Nến số 7\n2. Epi Ø12cm | kèm: Nến số 7"), [(0, None), (0, None)])
	for dau in ("13h ", "13h, ", "13h - "):
		x = g.ghep([dict(epi)], dau + "1. Epi Ø12cm | lời chúc: A")
		la("giờ trước số thứ tự: " + dau, (x["banh"][0]["o"], x["banh"][0]["ten"], x["con"]), (0, "Epi", "13h"))


@ca("v1216 sổ đơn: trả gc tách từ chữ nguyên văn (không cắt 200), đơn web không bày hai bản ghi chú, không lộ ô nội bộ")
def _so_don():
	b = sd._bang_pancake()
	dai = "1. Bánh B Ø12cm | lời chúc: " + "a" * 230 + " | thiệp nhỏ: Chữ cuối"
	for d in b["Vagabond Don Web"]:
		d["snapshot"] = d["snapshot"].replace("Happy Birthday", dai)
	kq, _ = sd._chay(b)
	theo = {r["ma"]: r for r in kq["rows"]}
	r = theo["92003"]
	la("đủ chữ", (len(r["gc"]["banh"][0]["chuc"]), r["gc"]["banh"][0]["thiep"][0]["chu"], r["gc"].get("con")), (230, "Chữ cuối", None))
	dung("mọi đơn có gc, không ô nội bộ", all("gc" in x and "chu_ghi" not in x and "chu_khac" not in x for x in kq["rows"]))


@ca("v1216 màn: tên bánh hiện một lần, chip cỡ, số lượng, lời chúc; bảng xem đơn và bảng Kiểm hộp cùng khối (hanh_vi/the_don_1216.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "the_don_1216.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
