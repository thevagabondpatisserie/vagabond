# -*- coding: utf-8 -*-
"""Gom việc Tặng quà khách VIP cho màn Việc cần làm. THUẦN, không chạm Frappe.

v839 (chị Dung 16/12/2026): Việc cần làm của Kế toán còn 34 phiếu "Khách VIP chưa ai
liên hệ (Trung thu 2026)" trễ hẹn từ 25/09. Đợt đó vẫn để "Đang chạy" vì không ai bấm
đóng, mà bản cũ chỉ bỏ đợt "Đã đóng", nên phiếu của một mùa đã qua cứ đứng mãi trong
danh sách của mọi người mang vai quản lý.

Luật mới: đợt đã quá ngày kết thúc hơn AN_SAU_NGAY ngày thì KHÔNG đổ từng phiếu nữa. Thay
bằng ĐÚNG MỘT dòng "Đợt tặng quà hết hạn, chưa đóng" (bấm vào là tới màn đợt để đóng), chỉ
khi đợt còn phiếu chưa xong mà người này được thấy. Đợt chưa có ngày kết thúc thì giữ như cũ.
"""

from datetime import date, datetime, timedelta

# Số ngày sau ngày kết thúc đợt còn đổ từng phiếu (để gọi nốt khách trễ).
AN_SAU_NGAY = 7

NHOM_HET_HAN = "Đợt tặng quà hết hạn, chưa đóng"


def _ngay(x):
	"""date từ date, datetime hay chuỗi "YYYY-MM-DD". None khi không đọc được."""
	if x is None or x == "":
		return None
	if isinstance(x, datetime):
		return x.date()
	if isinstance(x, date):
		return x
	try:
		return datetime.strptime(str(x)[:10], "%Y-%m-%d").date()
	except ValueError:
		return None


def het_han(den_ngay, hom_nay, an_sau=AN_SAU_NGAY):
	"""Đợt đã quá ngày kết thúc hơn `an_sau` ngày chưa. Không có ngày kết thúc: chưa."""
	d, h = _ngay(den_ngay), _ngay(hom_nay)
	if d is None or h is None:
		return False
	return h > d + timedelta(days=int(an_sau))


def _tre(han, hom_nay):
	d, h = _ngay(han), _ngay(hom_nay)
	return bool(d and h and d < h)


def gom(phieu, dot, hom_nay, nguoi, rong_tam_mat, an_sau=AN_SAU_NGAY):
	"""Danh sách việc từ phiếu tặng quà.

	phieu: các dòng Vagabond Tang Qua VIP (name, dot, ten_khach, don_vi, phan_loai,
	       khach_cua, nguoi_lam, tt_tang, tt_lien_he), đã lọc huỷ.
	dot:   {mã đợt: {"ten_dot", "den_ngay"}} của các đợt chưa đóng.
	rong_tam_mat: người này có vai quản lý hay giám đốc (thấy cả phiếu vô chủ).
	"""
	ra, het = [], {}
	for x in phieu or []:
		d = (dot or {}).get(x.get("dot"))
		if d is None:
			continue
		cua_minh = nguoi in (x.get("khach_cua"), x.get("nguoi_lam"))
		vo_chu = not (x.get("khach_cua") or x.get("nguoi_lam"))
		if not rong_tam_mat and not cua_minh:
			continue
		if x.get("tt_lien_he") not in ("Da lien he", "Khach xac nhan"):
			chua_xong, nhom, tt_chua = True, "Khách VIP chưa ai liên hệ", "chua_lien_he"
		elif x.get("tt_tang") != "Da tang":
			chua_xong, nhom, tt_chua = True, "Đã liên hệ, quà chưa đi", "chua_tang"
		else:
			chua_xong = False
		if not chua_xong:
			continue
		if het_han(d.get("den_ngay"), hom_nay, an_sau):
			het[x["dot"]] = het.get(x["dot"], 0) + 1
			continue
		tt = "tre_hen" if _tre(d.get("den_ngay"), hom_nay) else tt_chua
		phu = " - ".join(p for p in (x.get("don_vi"), x.get("phan_loai")) if p)
		if vo_chu and rong_tam_mat:
			phu = (phu + " - chưa gán người phụ trách").strip(" -")
		ra.append({
			"loai": "tang_qua", "ma": x["name"],
			"nhom": "%s (%s)" % (nhom, d.get("ten_dot") or x["dot"]),
			"phu": "%s%s" % (x.get("ten_khach") or "", (" - " + phu) if phu else ""),
			"ngay": str(d.get("den_ngay") or ""),
			"tt": tt,
		})
	for ma, so in sorted(het.items()):
		d = dot[ma]
		ra.append({
			"loai": "tang_qua", "ma": ma, "la_dot": 1,
			"nhom": NHOM_HET_HAN,
			"phu": "%s - còn %d phiếu chưa xong, mở đợt để đóng" % (d.get("ten_dot") or ma, so),
			"ngay": str(d.get("den_ngay") or ""),
			"tt": "tre_hen",
		})
	return ra
