# -*- coding: utf-8 -*-
"""Món mới tự lan, phần THUẦN (không chạm Frappe): ba câu hỏi nhanh, việc của từng bộ phận, ngày nào nhắc ai.

Anh Việt 31/12/2026: món đã có mã thì "tự động lan truyền đến tất cả mọi người để mọi người nhận diện code, nhận diện hình bánh, học thuộc thành phần bánh",
việc đi kèm thì máy theo từng người tới khi xong. Nối vào phiếu Đề xuất món mới và Bảng thông báo đang có, không có quy trình thứ hai."""

import datetime
import random
import re

from vagabond.size_mon import tach_thanh_phan

BEP, THU_MUA, MARKETING, SALES = "bep", "thu_mua", "marketing", "sales"
# Bộ phận của việc -> tên phòng ban trên site (đã bỏ đuôi viết tắt công ty).
PHONG = {BEP: ("Bếp Pastry", "Bếp Baker"), THU_MUA: ("Thu mua",), MARKETING: ("Marketing",), SALES: ("Sales",)}
TEN_BP = {BEP: "Bếp", THU_MUA: "Thu mua", MARKETING: "Marketing", SALES: "Sales"}
# (mã, bộ phận, việc, số ngày trước ngày mở bán phải xong, hệ thống tự kiểm được không, cách làm)
VIEC = (
	# Một ngày: công thức chốt chỉ có sau buổi R&D hướng dẫn Bếp, 1 tới 2 ngày trước mở bán (Kế toán báo 01/01/2027). Hạn này giữ Ra ca nên đặt sớm hơn là giữ oan.
	("cong_thuc", BEP, "Nhập công thức cho đủ các mã", 1, 1, "Hệ thống tự đánh dấu khi mọi mã đều có công thức đã duyệt."),
	("an_toan", BEP, "Xác nhận dị ứng, bảo quản và hạn dùng", 3, 1, "Khách đọc phần này trên web. Hệ thống tự đánh dấu khi mọi mã đã có đủ."),
	("anh", MARKETING, "Chụp ảnh món", 5, 1, "Hệ thống tự đánh dấu khi mọi mã đều có ảnh."),
	("hop_tem", THU_MUA, "Chuẩn bị đủ hộp, đế và tem", 3, 0, "Hàng đã về kho thì bấm Đã xong."),
	("web", MARKETING, "Viết mô tả và bật bánh trên web", 2, 1, "Đủ ảnh, giá, mô tả, dị ứng, bảo quản là hệ thống tự bật đúng ngày mở bán. Sửa lại lúc nào cũng được."),
	("bai_dang", MARKETING, "Lên bài đăng giới thiệu món", 1, 1, "Hệ thống tự đánh dấu khi có bài đăng nhắc tên món này đã được duyệt."),
	("nem", SALES, "Nếm thử và tập giới thiệu món", 1, 0, "Cả ca đã nếm, nói được vị và thành phần thì bấm Đã xong."),
	("app_giao", SALES, "Mở bán trên GrabFood và ShopeeFood", 0, 0, "Khách đã thấy món trên hai app thì bấm Đã xong."),
)
THEO_MA = {v[0]: v for v in VIEC}
# Việc phải làm cho từng mã: món có thêm size thì làm tiếp cho mã mới. Nếm thử, web, bài đăng là việc của cả món.
THEO_SIZE = ("cong_thuc", "an_toan", "anh", "hop_tem", "app_giao")
MAC_DINH_NGAY = 7
SAU_MO_BAN = 14
SO_CHON = 4
# Thành phần dùng làm câu nhiễu khi tiệm chưa có đủ món khác để lấy.
NHIEU_TP = ("Chanh dây", "Matcha", "Hạt dẻ cười", "Dừa", "Trà bá tước", "Mâm xôi", "Cà phê", "Mè đen", "Đào", "Quế")


def chu(s):
	from vagabond.tim_kiem import chuan

	return chuan(s or "")


def han_viec(ma, ngay_ban, nay):
	"""THUẦN: hạn của một việc, đếm lùi từ ngày mở bán. Đã trễ mốc lùi thì hạn là hôm nay, không đặt hạn trong quá khứ."""
	return max(nay, ngay_ban - datetime.timedelta(days=THEO_MA[ma][3]))


def mo_mot(v, ngay_ban, nay):
	"""THUẦN: ô phải ghi để mở lại một việc đã đánh dấu xong. Người đã làm giữ tiếp, hạn tính lại."""
	return {"xong_luc": None, "xong_boi": None, "may": 0, "nhac_ngay": None, "nguoi": v.get("xong_boi") or v.get("nguoi"), "han": han_viec(v["viec"], ngay_ban, nay)}


def mo_lai(viec, ngay_ban, nay):
	"""THUẦN: món vừa thêm mã. Các việc theo từng mã đã đánh dấu xong thì mở lại, người đã làm giữ tiếp. Việc đã bỏ thì thôi. Trả {mã dòng: ô phải ghi}."""
	return {v["name"]: mo_mot(v, ngay_ban, nay) for v in viec if v["viec"] in THEO_SIZE and v.get("xong_luc") and not v.get("bo")}


def ngay_mo_ban(chon, nay):
	"""THUẦN: ngày mở bán người đề xuất chọn; để trống hoặc đã qua thì một tuần nữa. Trả (ngày, có phải hệ thống tự đặt)."""
	return (chon, 0) if chon and chon >= nay else (nay + datetime.timedelta(days=MAC_DINH_NGAY), 1)


# ------------------------------------------------------------- ba câu hỏi

def _tron(ds, may):
	ds = list(ds)
	may.shuffle(ds)
	return ds


def _khac_tp(a, that):
	"""THUẦN: thành phần a không trùng, không nằm trong, không chứa thành phần thật nào ("Kem vani" với "Vani")."""
	x = chu(a)
	return bool(x) and all(x not in chu(t) and chu(t) not in x for t in that)


def cau_hoi(mon, khac, tp_khac, hat):
	"""THUẦN: các câu hỏi về một món. mon: {ten, anh, thanh_phan, sizes: [{k, ngan, gia, ma}]}. khac: [{ten, ma, gia}] món đang bán cùng nhóm.
	tp_khac: thành phần của món khác. hat: hạt trộn riêng từng người mỗi ngày. Món thiếu ảnh, thành phần hay giá thì bỏ đúng câu đó."""
	may, ra = random.Random(str(hat)), []
	co, sai = {chu(mon["ten"])}, []
	for x in _tron(khac, may):
		if chu(x["ten"]) not in co:
			co.add(chu(x["ten"]))
			sai.append({"ma": x["ten"], "ten": x["ten"], "phu": x.get("ma") or ""})
	sizes = [s for s in mon["sizes"] if s.get("ma")]
	if sai:
		dung = {"ma": mon["ten"], "ten": mon["ten"], "phu": ", ".join(s["ma"] for s in sizes)}
		ra.append({"cau": "ten", "hoi": "Bánh trong hình là món nào, mã nào?" if mon.get("anh") else "Món mới tên gì, mã nào?", "anh": mon.get("anh") or "", "nhieu": 1,
			"chon": _tron([dung] + sai[:SO_CHON - 1], may)})
	that = tach_thanh_phan(mon.get("thanh_phan"))
	gia_tp = []
	for x in _tron(tp_khac, may) + list(NHIEU_TP):
		if _khac_tp(x, that + gia_tp):
			gia_tp.append(x)
	if that:
		hien = _tron(that, may)[:3]
		ra.append({"cau": "tp", "hoi": "Chọn %d thành phần có trong món này" % len(hien), "anh": "", "nhieu": len(hien),
			"chon": [{"ma": x, "ten": x, "phu": ""} for x in _tron(hien + gia_tp[:3], may)]})
	co_gia = [s for s in sizes if s.get("gia")]
	if co_gia:
		s = may.choice(co_gia)
		gia = int(s["gia"])
		ung = _tron({int(x["gia"]) for x in co_gia} - {gia}, may) + _tron([_lam_tron(gia * t) for t in (.8, .9, 1.1, 1.2)], may) + [gia + 5000 * i for i in range(1, 5)]
		sai_gia = []
		for x in ung:
			if x > 0 and x != gia and x not in sai_gia:
				sai_gia.append(x)
		ra.append({"cau": "gia", "k": s["k"], "hoi": "Giá bán%s là bao nhiêu?" % (" %s" % s["ngan"].lower() if len(sizes) > 1 else ""), "anh": "", "nhieu": 1,
			"chon": [{"ma": str(x), "ten": tien(x), "phu": ""} for x in sorted([gia] + sai_gia[:SO_CHON - 1])]})
	return ra


def _lam_tron(x):
	return int((x + 2500) // 5000 * 5000)


def tien(x):
	return "{:,}".format(int(x)).replace(",", ".") + " đ"


def cham(mon, tra_loi, co_cau):
	"""THUẦN: chấm câu trả lời theo dữ liệu món lúc bấm gửi, không tin đáp án máy khách gửi lên.
	co_cau: các câu món này hỏi được. Trả {câu: (đúng?, đáp án)}."""
	that, ra = {chu(x): x for x in tach_thanh_phan(mon.get("thanh_phan"))}, {}
	for c in co_cau:
		t = (tra_loi or {}).get(c)
		if c == "ten":
			ra[c] = (isinstance(t, str) and chu(t) == chu(mon["ten"]), mon["ten"])
		elif c == "tp":
			ds = {chu(x) for x in t if isinstance(x, str)} if isinstance(t, list) else set()
			ra[c] = (len(ds) == min(3, len(that)) and ds <= set(that), ", ".join(that.values()))
		elif c == "gia":
			t = t if isinstance(t, dict) else {}
			s = next((s for s in mon["sizes"] if s["k"] == t.get("k") and s.get("ma")), None)
			ra[c] = (bool(s) and str(t.get("gia")) == str(int(s["gia"])), "; ".join("%s%s" % (x["ngan"] + ": " if len(mon["sizes"]) > 1 else "", tien(x["gia"])) for x in mon["sizes"] if x.get("gia")))
	return ra


# ------------------------------------------------------------- nhắc ai, ngày nào

def bac_nhac(han, nay):
	"""THUẦN: sáng nay nhắc tới bậc nào: 0 chưa nhắc, 1 người phụ trách (từ hai ngày trước hạn), 2 thêm quản lý (trễ từ 1 ngày), 3 thêm giám đốc (trễ từ 3 ngày)."""
	n = (nay - han).days
	return 0 if n < -2 else 1 if n < 1 else 2 if n < 3 else 3


def chip_viec(v, nay):
	"""THUẦN: (chữ, màu) của một việc."""
	if v.get("bo"):
		return "Không cần", "xam"
	if v.get("xong_luc"):
		return "Đã xong", "xanh"
	n = (v["han"] - nay).days
	return ("Trễ %d ngày" % -n if n < 0 else "Hạn hôm nay" if n == 0 else "Hạn ngày mai" if n == 1 else "Hạn %02d/%02d" % (v["han"].day, v["han"].month)), ("do" if n <= 1 else "vang")


def gop_nhac(dong):
	"""THUẦN: gom việc theo người nhận, mỗi người một tin mỗi sáng. dong: [(tài khoản, món, việc, trễ mấy ngày, tên bộ phận nếu người nhận không phải người làm)].
	Trả {tài khoản: (tiêu đề, thân)}."""
	theo = {}
	for u, mon, viec, tre, bp in dong:
		cau = "%s: %s%s%s" % (mon, (bp + " " if bp else ""), viec[:1].lower() + viec[1:], " (trễ %d ngày)" % tre if tre > 0 else "")
		ds = theo.setdefault(u, [])
		if cau not in ds:
			ds.append(cau)
	return {u: ("%d việc mở bán món mới chưa xong" % len(ds), ". ".join(ds[:3]) + (". Còn %d việc nữa" % (len(ds) - 3) if len(ds) > 3 else "")) for u, ds in theo.items()}


# ------------------------------------------------------------- chọn hộp, đế, túi, tem cho món

PHAN_CUNG_CO = ("Hộp lớn", "Đế, khay")
TOI_DA_MOI_PHAN = 3


def co_so(ten, k):
	"""THUẦN: tên bao bì có ghi đúng số đo của size này không ("Đế bánh 16cm", "Hộp 16x16x12")."""
	loai, _, so = str(k or "").partition(":")
	return loai == "cm" and bool(re.search(r"(?<![\d.,])%s(?![\d.,]*\d)" % re.escape(so), str(ten or "")))


def chon_bao_bi(sizes, bao_bi, anh_em):
	"""THUẦN: bao bì nên soạn cho từng size. sizes: [{ma, k}]. bao_bi: [{ma, ten, phan, banh, mua}] (banh: mã bánh khai dùng hay có trong công thức; mua: bao bì của một mùa).
	anh_em: {size: {mã món cùng nhóm, cùng size}}. Trả [{ma, nguon, k: [size]}]. nguon: khai (đã gắn với món), anh_em (món cùng nhóm cùng size đang dùng), cung_co (chỉ trùng số đo trong tên, người phải xem lại)."""
	ra = {}
	for s in sizes:
		cung = anh_em.get(s["k"]) or set()
		theo = {}
		for b in bao_bi:
			n = len(set(b["banh"]) & cung)
			bac = "khai" if s["ma"] in b["banh"] else None if b["mua"] else "anh_em" if n else "cung_co" if b["phan"] in PHAN_CUNG_CO and co_so(b["ten"], s["k"]) else None
			if bac:
				theo.setdefault(b["phan"], {}).setdefault(bac, []).append((-n, b["ten"], b["ma"]))
		for cac in theo.values():
			bac = next(x for x in ("khai", "anh_em", "cung_co") if x in cac)
			ds = sorted(cac[bac])
			for _n, _ten, ma in ds if bac == "khai" else ds[:TOI_DA_MOI_PHAN]:
				o = ra.setdefault(ma, {"ma": ma, "nguon": bac, "k": []})
				o["k"].append(s["k"])
	return list(ra.values())


def tinh_bao_bi(co, ve, xin, nen, giao, han, nay):
	"""THUẦN: một mã bao bì đang ở đâu. co tồn mọi kho, ve đang về, xin đang chờ duyệt mua, nen số hệ thống tính nên đặt thêm (None: chưa đủ số liệu), giao số ngày nhà cung cấp cần (0: chưa biết).
	Trả (trạng thái xong|thieu|xem, ngày đặt trễ nhất hoặc None, có kịp không)."""
	tt = "thieu" if co + ve + xin <= 0 or (nen or 0) > 0 else "xong" if nen == 0 and co > 0 else "xem"
	cuoi = han - datetime.timedelta(days=giao) if giao else None
	return tt, cuoi, 1 if cuoi is None or cuoi >= nay else 0
