"""Phần THUẦN của Quà trên mã QR, Le Petit Cadeau (v1218, #760 mục 1). Không chạm Frappe.

Một đơn đủ điều kiện sinh đúng một quyền nhận quà. Quyền đi qua các trạng thái dưới đây, không quay ngược trừ khi hoá đơn đổi
quà được trả lại mã."""

import hashlib

MO_PHONG, DOI_CHUNG, CHO_NHAN, DA_NHAN = "Mo phong", "Doi chung", "Cho nhan", "Da nhan"
DA_DUNG, HET_HAN, THU_HOI = "Da dung", "Het han", "Thu hoi"
CHE_DO = ("Tat", "Mo phong", "Tu chay")
# Còn giữ tiền trong ngân sách: hết hạn và thu hồi thì trả lại phần đó.
GIU_TIEN = (CHO_NHAN, DA_NHAN, DA_DUNG)
CACH_TANG = ("Tang mon", "Mua X tang Y")
CHON_GIO = 24  # khách bấm Dùng cho đơn kế tiếp thì hệ thống tự áp trong bấy nhiêu giờ
DOI_CHUNG_TOI_DA = 50


def so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def dang_mo(km):
	return (km or {}).get("qr_che_do") in ("Mo phong", "Tu chay")


def loi_khai(km):
	"""Câu lỗi khi bật Quà trên mã QR mà khai chưa chạy được, rỗng là được."""
	if not dang_mo(km):
		return ""
	if km.get("cach_thuc") != "Tang mon":
		return "Quà trên mã QR chỉ dùng cho cách thức Tặng món."
	if km.get("cach_ma") != "Ma dung mot lan":
		return "Quà trên mã QR cần chọn cách phát mã là Mã dùng một lần."
	if so(km.get("vi_phat")) or so(km.get("tu_them")):
		return "Quà trên mã QR không đi cùng Ví quà tự phát hay Máy tự thêm vào đơn đặt. Tắt mục kia trước."
	if so(km.get("can_otp")):
		return "Quà trên mã QR tự vào đơn nên không bắt OTP quản lý. Tắt OTP hoặc tắt mã QR."
	if (km.get("doi_tuong") or "Moi khach") != "Moi khach":
		return "Quà trên mã QR dành cho người cầm mã, chọn Đối tượng là Mọi khách."
	if any(m.get("vai_tro") == "Dieu kien" for m in km.get("dong_mon") or []):
		return "Quà trên mã QR không dùng món Điều kiện. Muốn đơn dùng quà phải đủ tiền thì điền giá trị đơn tối thiểu."
	if so(km.get("qr_don_tu")) <= 0:
		return "Điền Đơn từ bao nhiêu tiền thì có mã QR."
	if so(km.get("qr_ngan_sach")) <= 0:
		return "Điền Ngân sách quà theo giá vốn. Đủ ngân sách thì máy ngừng cấp."
	if not 0 <= so(km.get("qr_doi_chung")) <= DOI_CHUNG_TOI_DA:
		return "Nhóm đối chứng từ 0 tới %d phần trăm." % DOI_CHUNG_TOI_DA
	return ""


def la_doi_chung(ctkm, nguoi, phan_tram):
	"""Chia nhóm theo NGƯỜI mua, cùng người luôn cùng nhóm, nên khách quen không vừa có quà vừa làm đối chứng.
	Không biết người mua thì chia theo đơn."""
	n = int(hashlib.sha256(("%s|%s" % (ctkm, nguoi)).encode("utf-8")).hexdigest()[:8], 16) % 10000
	return n < so(phan_tram) * 100


def vua_ngan_sach(tran, dang_giu, them):
	"""Chưa có giá vốn (them <= 0) thì không cấp: không ai biết đang tặng bao nhiêu tiền."""
	return so(them) > 0 and so(dang_giu) + so(them) <= so(tran) + 0.5


def con_luot(km, so_quyen, mon_giu, mon_them):
	"""Đã hứa với khách thì phải còn lượt lúc đổi: trần lượt đếm theo số quyền, trần món cộng số món từng quyền đang giữ rồi thêm phần sắp cấp."""
	if so(km.get("so_lan_toi_da")) and so_quyen >= so(km["so_lan_toi_da"]):
		return False
	return not so(km.get("so_qua_toi_da")) or so(mon_giu) + so(mon_them) <= so(km["so_qua_toi_da"])


def don_con_dat(tien, muc, huy):
	return not huy and so(tien) >= so(muc) - 0.5 and so(tien) > 0


def buoc_tiep(q, v, con_dat, hom_nay):
	"""Trạng thái đúng của một quyền lúc này: (trạng thái, huỷ mã trong ví không, ngoại lệ).
	q: {trang_thai, han_quet}; v: {trang_thai, han_dung} của mã trong ví hoặc None; ngày là chuỗi yyyy-mm-dd."""
	tt = q.get("trang_thai")
	da_dung = bool(v) and v.get("trang_thai") == "Da dung"
	if tt in (CHO_NHAN, DA_NHAN, DA_DUNG, HET_HAN) and da_dung:
		return DA_DUNG, False, "" if con_dat else "Đơn gốc đã huỷ hoặc hoàn tiền sau khi khách dùng quà"
	if tt in (CHO_NHAN, DA_NHAN, DA_DUNG) and not con_dat:
		return THU_HOI, bool(v) and v.get("trang_thai") == "Chua dung", ""
	if tt == CHO_NHAN and q.get("han_quet") and str(q["han_quet"]) < str(hom_nay):
		return HET_HAN, False, ""
	if tt in (DA_NHAN, DA_DUNG) and v:
		if v.get("trang_thai") == "Da huy":
			return THU_HOI, False, ""
		if v.get("han_dung") and str(v["han_dung"]) < str(hom_nay):
			return HET_HAN, False, ""
		return DA_NHAN, False, ""  # đơn đổi quà đã huỷ, mã về lại ví
	return tt, False, ""


def cau_qua(mon):
	"""[{ten, sl}] thành chữ: "1 Bánh Sừng Bò, 2 Trà"."""
	return ", ".join("%s %s" % (int(so(m.get("sl"))) if so(m.get("sl")) == int(so(m.get("sl"))) else so(m.get("sl")), m.get("ten") or "") for m in mon or [])


def tom_tat(dem, ngoai_le):
	"""Số trên phiếu chương trình. dem: {trạng thái: số}. Can thiệp tính trên 100 quà đã phát ra."""
	phat = sum(dem.get(k, 0) for k in (CHO_NHAN, DA_NHAN, DA_DUNG, HET_HAN, THU_HOI))
	nhan = dem.get(DA_NHAN, 0) + dem.get(DA_DUNG, 0)
	return {"cap": phat, "nhan": nhan, "doi": dem.get(DA_DUNG, 0), "het_han": dem.get(HET_HAN, 0), "thu_hoi": dem.get(THU_HOI, 0),
		"doi_chung": dem.get(DOI_CHUNG, 0), "mo_phong": dem.get(MO_PHONG, 0), "ngoai_le": ngoai_le,
		"can_thiep_100": round(ngoai_le * 100.0 / phat, 1) if phat else 0.0}


def so_sanh(co_qua, doi_chung):
	"""Lãi tăng thêm so với nhóm đối chứng. Mỗi nhóm: {khach, quay_lai, lai} của khách biết danh tính, đã đủ 30 ngày.
	Lãi đưa vào đã trừ giá vốn quà (lai_khach), không trừ lần nữa. Dưới 30 khách mỗi nhóm thì chưa kết luận, không đưa số cho người đọc hiểu nhầm."""
	def tl(n):
		return round(n["quay_lai"] * 100.0 / n["khach"], 1) if n.get("khach") else 0.0
	ra = {"tl_qua": tl(co_qua), "tl_doi_chung": tl(doi_chung), "n_qua": co_qua.get("khach", 0), "n_doi_chung": doi_chung.get("khach", 0)}
	ra["du"] = 1 if ra["n_qua"] >= 30 and ra["n_doi_chung"] >= 30 else 0
	ra["lai_them"] = round((so(co_qua.get("lai")) / ra["n_qua"] - so(doi_chung.get("lai")) / ra["n_doi_chung"]) * ra["n_qua"]) if ra["du"] else None
	return ra
