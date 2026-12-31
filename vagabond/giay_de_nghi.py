"""Giấy đề nghị thanh toán, hoàn ứng theo khuôn chung `mau_giay` (v1315). THUẦN: chỉ đọc dữ liệu đã có.

`ho_so_tt._to_app_html` đọc hồ sơ rồi gọi `dung`; phiếu trả trước đi cùng cửa nên ra cùng tờ."""

import re

from vagabond import mau_giay as mg

COT_KY = (("Người đề nghị", "Requested by", "nguoi_tao"), ("Kế toán trưởng", "Chief accountant", "fin"), ("Giám đốc", "Director", "gd"))


CHUA_KY = ("Nhap", "Tu choi", "Huy")  # chưa gửi, bị trả lại, đã huỷ: giấy không mang chữ ký


def _so(v):
	return float(v or 0)


def o_ky(hs, chu_ky, ngay_vn):
	"""Ba ô ký: tên theo hồ sơ, ảnh chữ ký chỉ khi `chu_ky(người, lúc bấm)` trả ảnh của chính người đó."""
	ra = []
	for vi, en, k in COT_KY:
		boi, luc = hs.get("nguoi_tao" if k == "nguoi_tao" else k + "_boi"), hs.get("tao_luc" if k == "nguoi_tao" else k + "_luc")
		ten = hs.get(k + "_ten") or ""
		anh = chu_ky(boi, luc) if ten and boi and luc and hs.get("trang_thai") not in CHUA_KY else ""
		ra.append({"nhan": vi, "en": en, "ten": ten, "anh": anh, "luc": "Ký trên app %s" % ngay_vn(luc) if anh else ""})
	return ra


def _dong_phu(x, nhieu_nha, ngay_vn):
	nho = []
	ben = x.get("ben_ban") or x.get("ncc_hd") or ""
	if nhieu_nha and ben:
		nho.append(("Bên bán", ben))
	if x.get("ghi_chu"):
		nho.append(("Ghi chú", x["ghi_chu"]))
	if x.get("hoa_don"):
		goc, truoc = _so(x.get("tong_hd")), max(0, _so(x.get("tong_hd")) - _so(x.get("con_no_luc_lap")))
		nho += [("Gốc", mg.tien(goc) + " đ"), ("Đã giảm nợ trước", mg.tien(truoc) + " đ"), ("Chi đợt này", mg.tien(x.get("so_tien")) + " đ"),
			("Còn nợ lúc in", mg.tien(x.get("con_no_hien_tai")) + " đ")]
		nho += [(ngay_vn(l.get("posting_date")), "%s, %s đ%s" % (l.get("name"), mg.tien(l.get("allocated_amount")),
			", " + l.get("vgb_ho_so_tt") if l.get("vgb_ho_so_tt") else "")) for l in x.get("lich_su_chi") or []]
	return nho


def dung(d, la_hu, ngay_vn, bang_chu, chu_ky=lambda nguoi, luc: "", ban_in=True, logo=""):
	"""HTML của tờ đề nghị. d: {ho_so, dong} như `ho_so_tt.chi_tiet`."""
	hs, dong, e = d["ho_so"], d["dong"], mg.e
	goc_ngay, ngay_vn = ngay_vn, lambda v: goc_ngay(str(v or "")[:10])
	nha = {(x.get("ben_ban") or x.get("ncc_hd") or "").strip() for x in dong} - {""}
	nhieu, pc = len(nha) > 1, hs.get("la_phieu_chi")
	hang, cao = [], 0
	for i, x in enumerate(dong, 1):
		nd = x.get("noi_dung") or ("" if nhieu else (x.get("ncc_hd") or "")) or x.get("ben_ban") or ""
		phu = _dong_phu(x, nhieu, ngay_vn)
		so_ct = x.get("so_ct") or x.get("hoa_don") or "-"
		hang.append((["%02d" % i, e(ngay_vn(x.get("ngay_hd")) or "-"), e(so_ct), e(x.get("so_hd_ncc") or "-"), "<b>%s</b>" % e(nd), mg.tien(x.get("so_tien"))],
			" ".join('<span%s><i>%s:</i> %s</span>' % (' style="white-space:normal"' if len(b) > 60 else "", e(a), e(b)) for a, b in phu)))
		cao += mg.cao_hang([(nd, 56, 11), (so_ct, 36, 10.5), (x.get("so_hd_ncc"), 23, 10.5)], "  ".join("%s: %s" % p for p in phu))
	bang = mg.bang((("#", "", 8, ""), ("Ngày chứng từ" if pc else "Ngày hoá đơn", "Document date" if pc else "Invoice date", 24, "k"),
		("Số chứng từ" if pc else "Số hoá đơn", "Document no." if pc else "Invoice no.", 38, ""), ("Số hoá đơn NCC", "Supplier no.", 25, ""),
		("Nội dung", "Description", None, ""), ("Số tiền", "Amount", 27, "p")), hang)
	ten_nhan = hs.get("ten_nhan") or hs.get("ten_ncc") or hs.get("ncc") or ""
	cho = ["<b>%s</b>" % e(ten_nhan)]
	if la_hu:
		cho.append("Người được hoàn ứng: %s" % e(hs.get("ten_nguoi_ung") or hs.get("ncc")))
	else:
		cho.append("Mã nhà cung cấp: %s" % e(hs.get("ma_ncc") or hs.get("ncc")))
	if nhieu:
		cho.append("Gồm %d nhà cung cấp, ghi ở từng dòng" % (hs.get("so_ncc") or len(nha)))
	tin = mg.cot_tin([("Số", "No.", ['<b>%s</b>' % e(hs["ma"]), e(ngay_vn(hs.get("ngay"))), "Kính gửi: Ban Giám đốc"], 46),
		("Thanh toán cho", "Pay to", cho, None),
		("Tài khoản nhận", "Account", ["<b>%s</b>" % e(hs.get("stk_nhan") or "..............."), e(hs.get("ngan_hang_nhan") or "...............")], 42),
		("Nội dung chuyển khoản", "Remark", ['<b class="v">%s</b>' % e(hs.get("noi_dung_ck") or "...............")], 42)])
	ung, tong = _so(hs.get("da_tam_ung")), _so(hs.get("tong_tien"))
	so = _so(hs.get("con_lai")) if ung else tong
	cuoi = (mg.cong([("Tổng hồ sơ", "Total", mg.tien(tong)), ("Trừ đã tạm ứng", "Less advance", "-" + mg.tien(ung))]) if ung else "") + mg.tong(
		"Đề nghị chuyển" if ung else "Tổng cộng", "Amount to pay" if ung else "Total", so) + mg.bang_chu(bang_chu(so)) + mg.ky(o_ky(hs, chu_ky, ngay_vn)) + mg.chan(hs["ma"])
	# Cột nào cao nhất thì hàng thông tin cao bằng cột đó: tên ngân hàng, nội dung chuyển khoản cũng có thể dài.
	cot = max(3, *(sum(mg.so_dong(re.sub(r"<[^>]+>", "", c), r, 11) for c in ds if c) for ds, r in (
		(cho, 45), ([hs.get("stk_nhan"), hs.get("ngan_hang_nhan")], 38), ([hs.get("noi_dung_ck")], 41))))
	return mg.to_giay(("giấy đề nghị", "hoàn ứng" if la_hu else "thanh toán"), (62, 34), tin, bang, cuoi, ban_in, logo, (14 + cot * 4.9 + 15 + cao, 83 + (13 if ung else 0)))
