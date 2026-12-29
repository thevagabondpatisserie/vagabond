"""Phần THUẦN của Hộ chiếu bánh, Le Passeport Vagabond (v1219, #760 mục 2). Không chạm Frappe.

Dấu KHÔNG lưu riêng: mỗi lần đều đếm lại từ hoá đơn thật của khách, nên sự kiện tới trễ, tới hai lần hay sai thứ tự đều ra cùng một
số dấu. Chỉ phần thưởng của mốc là được ghi, mỗi khách mỗi chương trình đúng một dòng."""

from vagabond import qua_qr_thuan as T
from vagabond.kiem_cuoi_ngay_thuan import tach_size

DAU_KHOA = "HC:"  # khoá "đơn gốc" của phần thưởng hộ chiếu trong sổ Vagabond Qua QR
MOC_TOI_DA = 60


def dang_mo(km):
	return (km or {}).get("hc_che_do") in ("Mo phong", "Tu chay")


def dong(chu):
	"""Ô nhiều dòng thành danh sách, bỏ dòng trống và dòng lặp, giữ thứ tự."""
	return list(dict.fromkeys(x.strip() for x in str(chu or "").split("\n") if x.strip()))


def loi_khai(km):
	"""Câu lỗi khi bật Hộ chiếu bánh mà khai chưa chạy được, rỗng là được."""
	if not dang_mo(km):
		return ""
	if km.get("cach_thuc") != "Tang mon":
		return "Hộ chiếu bánh chỉ dùng cho cách thức Tặng món."
	if km.get("cach_ma") != "Ma dung mot lan":
		return "Hộ chiếu bánh cần chọn cách phát mã là Mã dùng một lần."
	if T.dang_mo(km):
		return "Một chương trình chỉ chọn một trong hai: Quà trên mã QR hoặc Hộ chiếu bánh."
	if T.so(km.get("vi_phat")) or T.so(km.get("tu_them")):
		return "Hộ chiếu bánh không đi cùng Ví quà tự phát hay Máy tự thêm vào đơn đặt. Tắt mục kia trước."
	if T.so(km.get("can_otp")):
		return "Quà hộ chiếu tự vào đơn nên không bắt OTP quản lý. Tắt OTP hoặc tắt Hộ chiếu bánh."
	if (km.get("doi_tuong") or "Moi khach") != "Moi khach":
		return "Hộ chiếu bánh tính theo hồ sơ khách, chọn Đối tượng là Mọi khách."
	if any(m.get("vai_tro") == "Dieu kien" for m in km.get("dong_mon") or []):
		return "Hộ chiếu bánh không dùng món Điều kiện. Bộ sưu tập chọn theo nhóm món ở mục Hộ chiếu bánh."
	if not 1 <= int(T.so(km.get("hc_moc"))) <= MOC_TOI_DA:
		return "Điền Đủ bao nhiêu loại bánh thì có quà, từ 1 tới %d." % MOC_TOI_DA
	if not dong(km.get("hc_nhom")):
		return "Chọn ít nhất một nhóm món cho bộ sưu tập."
	if T.so(km.get("qr_ngan_sach")) <= 0:
		return "Điền Ngân sách quà theo giá vốn. Đủ ngân sách thì hệ thống ngừng cấp."
	if not 0 <= T.so(km.get("qr_doi_chung")) <= T.DOI_CHUNG_TOI_DA:
		return "Nhóm đối chứng từ 0 tới %d phần trăm." % T.DOI_CHUNG_TOI_DA
	return ""


def khoa(ctkm, khach):
	return "%s%s:%s" % (DAU_KHOA, ctkm, khach)


def la_khoa(don):
	return str(don or "").startswith(DAU_KHOA)


def tach_khoa(don):
	"""(chương trình, khách). Tên khách có thể có dấu hai chấm, tên chương trình thì không."""
	ctkm, _, khach = str(don or "")[len(DAU_KHOA):].partition(":")
	return ctkm, khach


def loai_banh(ten):
	"""Cùng một bánh khác cỡ là một loại: "Bánh A, size 12cm" và "Bánh A, size 16cm" chung một dấu."""
	goc = " ".join(tach_size(ten)[0].split()).strip(" ,-")
	return goc, goc.casefold()


def cac_dau(dong_ban, qua=None):
	"""Dấu của một khách từ các dòng hoá đơn đã ghi sổ: [{ten, ma, anh, ngay}], xếp theo ngày mua đầu tiên.
	dong_ban: [{hd (hoá đơn gốc), ten, ma, sl (âm khi trả hàng), tien, ngay, anh}]. Món 0 đ là quà, không đóng dấu.
	qua: {(hd, ma): số món được tặng}, vì hoá đơn quầy để giá bán ở dòng quà rồi trừ trên cả hoá đơn.
	Tính số còn lại trên từng hoá đơn trước: trả hoá đơn này không làm mất bánh mua ở hoá đơn khác. Trả hết hàng hay hoàn hết tiền mới mất dấu, hoàn một phần tiền (sl 0) thì còn, mua lặp vẫn một dấu."""
	con = {}
	for r in dong_ban or []:
		if not T.so(r.get("tien")):
			continue
		g = con.setdefault((r.get("hd"), r.get("ma")), {"ten": r.get("ten"), "ma": r.get("ma"), "anh": r.get("anh") or "", "ngay": None, "sl": 0.0, "tien": 0.0})
		g["sl"] += T.so(r.get("sl"))
		g["tien"] += T.so(r.get("tien"))
		if T.so(r.get("sl")) > 0 and (g["ngay"] is None or str(r.get("ngay")) < str(g["ngay"])):
			g["ngay"] = r.get("ngay")
	gop = {}
	for k, g in con.items():
		ten, loai = loai_banh(g["ten"])
		if not loai or g["ngay"] is None or g["tien"] <= 0.5 or g["sl"] - T.so((qua or {}).get(k)) <= 0.0001:
			continue
		x = gop.setdefault(loai, {"ten": ten, "ma": g["ma"], "anh": g["anh"], "ngay": g["ngay"]})
		x["anh"] = x["anh"] or g["anh"]
		if str(g["ngay"]) < str(x["ngay"]):
			x["ngay"], x["ma"] = g["ngay"], g["ma"]
	return sorted(gop.values(), key=lambda g: (str(g["ngay"]), g["ten"]))


def nen_cap(cu, chay):
	"""Có dòng cũ của mốc này rồi thì có xét cấp nữa không. Đã phát ra ví, đã dùng, hết hạn hay thuộc nhóm đối chứng: không bao giờ
	cấp lại. Mô phỏng thì lên thật khi chương trình chuyển Tự chạy. Bị thu hồi vì trả bánh, nay lại đủ dấu: cấp lại trên chính dòng đó."""
	if not cu:
		return True
	return cu == T.THU_HOI or (cu == T.MO_PHONG and chay)
