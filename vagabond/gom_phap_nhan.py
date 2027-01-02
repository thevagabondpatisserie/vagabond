# -*- coding: utf-8 -*-
"""v575: gom hoá đơn của NHIỀU pháp nhân vào một phiếu đề nghị thanh toán.

VÌ SAO (Loan Anh báo 05/10/2026)
--------------------------------
"Công ty TNHH Oshima's đang có 3 bill, anh Vũ Oshima đang có 10 bill. Em cần
gom chung 2 pháp nhân này để tick chung 13 bill ra chung 1 đề nghị thanh toán."
Trước bản này màn Công nợ chỉ cho tick và gom trong một khách.

CÁCH LÀM
--------
Phiếu vẫn có MỘT khách đứng tên (ô Kính gửi, người nhận email), là một trong
các khách có hoá đơn trong phiếu. Mỗi dòng phiếu ghi thêm khách của chính hoá
đơn đó. Phiếu thu khi tiền về vẫn lập theo từng hoá đơn với đúng khách của hoá
đơn (thu_tien.ghi_thu_tien đọc customer của hoá đơn), nên sổ công nợ từng pháp
nhân vẫn đúng.

Tệp này THUẦN, không chạm Frappe, để kiểm được không cần site. Không import
cong_no ở đây: cong_no kéo ban_hang, ban_hang kéo requests (bài học 20/08).
"""


def chu_no(customer, khach_no):
	"""Khách thật đang nợ hoá đơn. THUẦN.

	Kế toán gán lại chủ nợ sau khi ghi sổ thì ô vgb_khach_no ưu tiên hơn
	customer, cùng phép với ds_khach_no và tao_phieu từ trước."""
	return (khach_no or "").strip() or (customer or "").strip()


def kiem_khach(khach, chu_cac_hd, nhieu_khach=False):
	"""Kiểm khách đứng tên và chủ của từng hoá đơn khi gom. THUẦN.

	khach        khách đứng tên phiếu.
	chu_cac_hd   danh sách (mã hoá đơn, khách nợ) theo đúng thứ tự tick.
	nhieu_khach  người dùng đã chọn gom chung nhiều khách.

	Trả về (lỗi, các khách theo thứ tự xuất hiện). Có lỗi thì không lập phiếu.
	"""
	khach = (khach or "").strip()
	if not khach:
		return "Chưa chọn khách đứng tên phiếu.", []
	cac = []
	for ten_hd, chu in chu_cac_hd or []:
		chu = (chu or "").strip()
		if not chu:
			return "Hoá đơn %s chưa có khách hàng." % ten_hd, []
		if chu != khach and not nhieu_khach:
			return "Hoá đơn %s không phải của khách này." % ten_hd, []
		if chu not in cac:
			cac.append(chu)
	if khach not in cac:
		# Gom chung thì khách đứng tên phải là một trong các khách có hoá
		# đơn trong phiếu: đứng tên một khách ngoài cuộc là đòi nhầm người.
		return "Khách đứng tên phiếu phải có ít nhất một hoá đơn trong phiếu.", []
	return "", cac


def khach_dong(khach_dong_luu, khach_phieu):
	"""Khách của một dòng phiếu. THUẦN.

	Phiếu lập trước v575 không ghi khách từng dòng: khi đó cả phiếu là một
	khách, chính là khách đứng tên. Không sửa dữ liệu cũ."""
	return (khach_dong_luu or "").strip() or (khach_phieu or "").strip()


def gom_theo_khach(dong, khach_phieu):
	"""Cộng số hoá đơn và số tiền theo khách, giữ thứ tự xuất hiện. THUẦN.

	dong: danh sách dict có khach, ten_khach, so_tien.
	"""
	ra, vi_tri = [], {}
	for d in dong or []:
		k = khach_dong(d.get("khach"), khach_phieu)
		if k not in vi_tri:
			vi_tri[k] = len(ra)
			ra.append({"khach": k, "ten": d.get("ten_khach") or k, "so_hd": 0, "tien": 0.0})
		o = ra[vi_tri[k]]
		o["so_hd"] += 1
		o["tien"] += float(d.get("so_tien") or 0)
	return ra


def khop_tung_hoa_don(cac_khach_hd):
	"""Khớp tay theo giao dịch: hoá đơn của phiếu có thuộc nhiều khách không. THUẦN.

	Codex #442: ERPNext buộc mọi hoá đơn trong một phiếu thu cùng một khách.
	Phiếu gom nhiều pháp nhân thì thu_tien.lap_phieu_thu_theo_gd lập mỗi
	khách một phiếu thu NHÁP cùng giao dịch, chung mã nhóm (vgb_nhom_gd),
	vẫn chờ UNC khách gửi rồi kế toán ghi sổ như mọi lần khớp tay."""
	return len({(k or "").strip() for k in (cac_khach_hd or []) if (k or "").strip()}) > 1


def ds_email_thu(cac_khach, email_cua):
	"""Email nhận thư báo đã nhận tiền của một phiếu. THUẦN (email_cua do người gọi đưa).

	v577: phiếu gom nhiều pháp nhân thì gửi MỌI pháp nhân có email, khách
	đứng tên trước, mỗi khách hỏi một lần, bỏ email trống và trùng (hai pháp
	nhân dùng chung một hộp thư kế toán thì chỉ một bản).
	"""
	ra, da_hoi = [], set()
	for k in cac_khach or []:
		k = (k or "").strip()
		if not k or k in da_hoi:
			continue
		da_hoi.add(k)
		e = (email_cua(k) or "").strip()
		if e and e.lower() not in {x.lower() for x in ra}:
			ra.append(e)
	return ra


# ---- v1377: công nợ phải thu theo mã số thuế cho kế toán (anh Việt chọn 01/01/2027)

KHACH_LE = "Khách lẻ"


def ten_phap_nhan(cac_ten):
	"""Tên hiện cho một mã số thuế. THUẦN.

	Cùng một mã số thuế mà tờ thì ghi tên công ty, tờ thì ghi tên người đặt.
	Lấy tên có loại hình pháp lý trước, rồi tên gặp nhiều nhất, rồi tên trên tờ
	mới nhất. `cac_ten` theo thứ tự ngày hoá đơn tăng dần."""
	from vagabond.hoa_don_vat import _got, phan_rieng

	ten = [str(t or "").strip() for t in cac_ten or []]
	ten = [t for t in ten if t]
	if not ten:
		return ""
	return max(enumerate(ten), key=lambda x: (phan_rieng(x[1]) not in ("", _got(x[1])), ten.count(x[1]), x[0]))[1]


def gom_theo_mst(hd, tim="", tu=None, den=None):
	"""Gom hoá đơn còn nợ theo mã số thuế người mua trên hoá đơn. THUẦN.

	`hd`: mỗi dòng có name, ngay, tien, mst, ten_xhd, khach, ten_khach, hddt_so,
	phieu (mã phiếu đề nghị thanh toán đang giữ tờ này, rỗng là chưa gom). Số
	`tien` lấy nguyên từ cong_no.tinh_con_doi, ở đây chỉ cộng.

	Mọi tờ không có mã số thuế đúng dạng vào MỘT dòng Khách lẻ, đứng cuối. Mã gõ
	sai dạng cũng vào đó nhưng mang cờ `mst_sai` để kế toán thấy mà sửa nguồn.
	Trả (các dòng, tổng mọi tờ không lọc, tổng phần khớp lọc)."""
	from vagabond import tim_kiem
	from vagabond.hoa_don_vat import doc_mst
	from vagabond.khung.cong_cu_ds import trong_khoang

	nhom = {}
	for d in sorted((dict(x) for x in hd or []), key=lambda x: (str(x.get("ngay") or ""), str(x.get("name") or ""))):
		d["mst"], loi = doc_mst(d.get("mst"))
		d["mst_sai"] = 1 if loi else 0
		nhom.setdefault(d["mst"], []).append(d)
	ra, tong, tong_loc = [], 0.0, 0.0
	for mst, ds in nhom.items():
		tong += sum(float(d.get("tien") or 0) for d in ds)
		ten = (ten_phap_nhan([d.get("ten_xhd") for d in ds]) or ds[-1].get("ten_khach") or mst) if mst else KHACH_LE
		# Mã hoá đơn, mã khách so RIÊNG từng ô: ghép chung thì "000044" của số hoá đơn khớp nhầm mã khách KL000044 của tờ khác.
		ds = [d for d in ds if trong_khoang(d.get("ngay"), tu, den) and any(tim_kiem.khop(o, tim) for o in (
			[mst, ten, d.get("ten_khach"), d.get("ten_xhd")], d.get("name"), d.get("khach"), d.get("hddt_so")))]
		if not ds:
			continue
		nguoi = []
		for d in ds:
			if d.get("ten_khach") and d["ten_khach"] not in nguoi:
				nguoi.append(d["ten_khach"])
		tien = sum(float(d.get("tien") or 0) for d in ds)
		tong_loc += tien
		ra.append({"mst": mst, "ten": ten, "so_hd": len(ds), "tien": tien, "nguoi": nguoi, "cu_nhat": str(ds[0].get("ngay") or ""),
			"tien_gom": sum(float(d.get("tien") or 0) for d in ds if d.get("phieu")), "hd": ds})
	ra.sort(key=lambda v: (not v["mst"], -v["tien"], v["ten"]))
	return ra, tong, tong_loc


def gan_chua_tru(ds, khoan):
	"""Gắn tiền khách đã trả mà sổ chưa trừ vào hoá đơn nào lên đúng dòng công ty. THUẦN.

	v1390, anh Việt chọn 02/01/2027: tiền gắn sao kê đứng mã công ty, hoá đơn đứng mã
	người đặt, nên khách trả rồi mà hoá đơn vẫn treo. Chỉ HIỆN cạnh số nợ, không trừ vào
	số nợ: khoản này có thể là tiền cọc hay tiền của đơn khác, kế toán mới biết.

	`khoan`: [{mst, ma, loai, ngay, tien}]. Khoản không có mã số thuế đúng dạng thì bỏ,
	dòng Khách lẻ không gắn. Khoản mới nhất đứng trước. Trả tổng tiền của các công ty đang hiện."""
	from vagabond.hoa_don_vat import doc_mst

	theo = {}
	for k in sorted(khoan or [], key=lambda x: (str(x.get("ngay") or ""), str(x.get("ma") or "")), reverse=True):
		mst = doc_mst(k.get("mst"))[0]
		if mst:
			theo.setdefault(mst, []).append({"ma": k.get("ma"), "loai": k.get("loai"), "ngay": str(k.get("ngay") or ""), "tien": float(k.get("tien") or 0)})
	for v in ds:
		v["khoan_chua_tru"] = theo.get(v["mst"], []) if v["mst"] else []
		v["chua_tru"] = sum(k["tien"] for k in v["khoan_chua_tru"])
	return sum(v["chua_tru"] for v in ds)
