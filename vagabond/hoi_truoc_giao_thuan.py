# -*- coding: utf-8 -*-
"""Xác nhận trước khi giao: phần THUẦN (không chạm Frappe).

Anh Việt 28/12/2026 chọn "Làm giao hàng trước": máy nhắn người đặt một link hỏi
giờ và địa chỉ nhận bánh còn đúng không, khách bấm trả lời, tiệm chỉ gọi đơn
chưa trả lời hoặc xin đổi.

Luật:
  - Trang và tin KHÔNG có giá tiền: người nhận nhiều khi là người được tặng
    (anh Việt 28/12/2026). Vì vậy dùng trang theo dõi giao hàng, không dùng
    trang đơn hàng.
  - Câu trả lời gắn với đúng ngày, khung giờ, địa chỉ khách đã thấy (xn_dau).
    Ba thứ đó đổi thì câu trả lời cũ hết hiệu lực và máy hỏi lại. Riêng "Xin đổi"
    thì giữ tới khi Sales bấm Đã báo lại khách, để yêu cầu của khách không bị rơi.
  - Zalo chỉ gửi tới `sdt_dat`, số NGƯỜI ĐẶT chép nguyên từ đơn gốc. Ô `sdt` của Vận đơn có khi là số người
    nhận (đơn không ghi số người đặt thì lấy tạm) hoặc số gõ tay, không dùng để tự nhắn: bánh có thể là quà.
  - Chỉ nhắc, không chặn: chưa trả lời vẫn phân công, vẫn giao như thường.
"""

import hashlib
import re
import unicodedata
from datetime import datetime, timedelta

from vagabond import theo_doi_giao_thuan as TD
from vagabond import tin_tu_dong_thuan as TT
from vagabond.ten_goi import la_ten_nhom

O_MAU = "zns_template_hoi_truoc_giao"
TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": O_MAU, "label": "Mã mẫu ZNS hỏi khách trước khi giao", "fieldtype": "Data",
			"insert_after": "zns_template_giao_web",
			"description": "Mã mẫu Zalo đã duyệt (ID mẫu ZBS) hỏi người đặt xác nhận giờ và địa chỉ nhận bánh. "
				"Dùng cho đơn không lên từ khung chat. Để trống là không gửi."},
	],
}

DA_HOI, DUNG_GIO, XIN_DOI, NGUOI_KHAC, DA_XEP, KHONG_NHAN = (
	"Đã hỏi", "Nhận đúng giờ", "Xin đổi", "Người khác nhận", "Đã sắp xếp", "Chưa nhắn được")
# Giá trị ô xn_tt -> khoá app dùng.
KHOA = {DA_HOI: "da_hoi", DUNG_GIO: "dung_gio", XIN_DOI: "xin_doi", NGUOI_KHAC: "nguoi_khac",
	DA_XEP: "da_xep", KHONG_NHAN: "khong_nhan"}
# Việc khách bấm trên trang -> giá trị ô xn_tt.
VIEC = {"dung_gio": DUNG_GIO, "xin_doi": XIN_DOI, "nguoi_khac": NGUOI_KHAC}

O_DOC = ("xn_tt", "xn_hoi_luc", "xn_luc", "xn_noi_dung", "xn_ten", "xn_sdt", "xn_dau", "xn_so_lan", "xn_loi", "xn_kenh", "sdt_dat")
# Ô Vận đơn cần đọc để tính dòng xác nhận (kem_xn) ở mọi danh sách.
O_KEM = O_DOC + ("trang_thai", "kenh", "cach_nhan", "diem_pickup", "la_dieu_chuyen", "don_si", "don_event", "ngay_giao",
	"tag_gio", "gio_giao", "dia_chi", "sdt", "sdt_nhan")

TRAN_LAN = 3  # số lần máy hỏi tối đa cho một vận đơn
# Chỉ hỏi trong ngày giao, không hỏi hôm trước (anh Việt 30/12/2026: "phải gửi trong ngày giao thôi").
# Hỏi rải theo khung giờ của từng đơn (anh Việt 30/12/2026 14:33), sớm hơn tin đang giao (một tiếng trước khung) nửa tiếng:
# đơn phân công sẵn mà hỏi đúng một tiếng thì đã tới lượt tin đang giao, máy thôi hỏi.
PHUT_TRUOC_KHUNG = 90
PHUT_SOM_NHAT = 6 * 60 + 45  # không nhắn khách trước 6h45; đơn khung 8h hỏi lúc này
PHUT_CHO_ZALO = 8  # cả tài khoản Zalo trục trặc thì thử lại chừng này phút (hai tới ba lượt lịch) rồi sang WhatsApp, kịp trước lượt tin đang giao
KHONG_KENH = "Đơn không có khung chat hoặc số người đặt để nhắn."
PHUT_CON_LAI = 45  # sát khung hơn mức này thì thôi, để người gọi
GIO_HOI_KHONG_KHUNG = 8  # đơn không có khung giờ thì hỏi từ giờ này
GIO_CUOI_KHONG_KHUNG = 12  # đơn không có khung giờ thì chỉ hỏi tới trưa ngày giao
GIO_SAU_KHI_DAT = 3  # khách vừa đặt xong thì chưa hỏi lại
TRAN_NOI_DUNG, TRAN_TEN = 500, 60
# Khách ghi riêng từng thứ muốn đổi, để nhãn trên đơn nói rõ đổi gì (anh Việt 01/01/2027): (khoá, đầu dòng lưu, chữ trên nhãn, trần chữ).
MUC_DOI = (("gio", "Giờ giao mới: ", "giờ giao", 80), ("dia_chi", "Địa chỉ mới: ", "địa chỉ", 200), ("khac", "Yêu cầu khác: ", "", 160))

_KHUNG = re.compile(r"^\s*(\d{1,2})\s*(?:h|:|g)?\s*(\d{2})?\s*h?\s*(?:-|\u2013|đến|tới)\s*(\d{1,2})\s*(?:h|:|g)?\s*(\d{2})?\s*h?\s*$", re.I)


def khung(vd):
	"""(phút bắt đầu, phút kết thúc) của khung giờ giao, hoặc None khi đơn không có khung đọc được."""
	for o in ("tag_gio", "gio_giao"):
		m = _KHUNG.match(str(vd.get(o) or ""))
		if m:
			a, b = int(m.group(1)) * 60 + int(m.group(2) or 0), int(m.group(3)) * 60 + int(m.group(4) or 0)
			if a < b <= 24 * 60:
				return a, b
	return None


def _gio(phut):
	return "%dh" % (phut // 60) + ("%02d" % (phut % 60) if phut % 60 else "")


def chu_khung(vd):
	k = khung(vd)
	return "%s - %s" % (_gio(k[0]), _gio(k[1])) if k else ""


def _ngay(vd):
	d = vd.get("ngay_giao")
	if not d:
		return None
	if isinstance(d, str):
		return datetime.strptime(d[:10], "%Y-%m-%d").date()
	return d.date() if isinstance(d, datetime) else d


def chu_thoi_gian(vd):
	"""'khung giờ 14h - 16h, Thứ 3, 29/12' cho tin nhắn và trang."""
	d, k = _ngay(vd), chu_khung(vd)
	ngay = "%s, %s" % (TD.THU[d.weekday()], d.strftime("%d/%m")) if d else ""
	return ", ".join(x for x in ("khung giờ " + k if k else "", ngay) if x)


def _chuan(s):
	s = unicodedata.normalize("NFC", str(s or "")).lower()
	return re.sub(r"[\W_]+", " ", s).strip()


def dau(vd):
	"""Dấu của đúng ngày, khung giờ, địa chỉ. Viết hoa, dấu câu khác nhau thì vẫn là một."""
	g = khung(vd) or _chuan(vd.get("tag_gio"))
	return hashlib.sha256(repr((str(_ngay(vd) or ""), g, _chuan(vd.get("dia_chi")))).encode()).hexdigest()[:16]


def la_don_giao(vd):
	"""Đơn giao tận nơi cho khách lẻ. Điều chuyển, khách tự lấy, đơn sỉ, đơn event không hỏi."""
	return not (vd.get("la_dieu_chuyen") or vd.get("diem_pickup") or vd.get("don_si") or vd.get("don_event")
		or vd.get("kenh") == "Khách tự lấy" or vd.get("cach_nhan") == "Tự lấy")


def con_cho(vd):
	return vd.get("trang_thai") in ("Chờ giao", "Đang giao")


def da_roi(vd):
	"""Bánh đã rời tiệm hay tài xế đã nhận: không đổi giờ, địa chỉ được nữa. "Đang giao" của nhân viên
	tiệm chỉ là đã phân công nên không tính; hãng không có link (BE, Grab) thì Đang giao là đã gọi xe."""
	if vd.get("roi_bep_luc"):
		return True
	return vd.get("kenh") in TD.KENH_HANG_XE and bool(vd.get("tracking_url") or vd.get("booking_id")
		or vd.get("trang_thai") == "Đang giao")


def tinh_trang(vd):
	"""Khoá trạng thái xác nhận CÒN HIỆU LỰC, "" khi chưa hỏi hoặc đơn đã đổi sau câu trả lời."""
	tt = vd.get("xn_tt")
	if tt == XIN_DOI:
		return KHOA[tt]
	return KHOA.get(tt, "") if vd.get("xn_dau") == dau(vd) else ""


def _bat_dau(vd):
	"""Lúc khung giờ giao bắt đầu; không có khung thì cuối ngày giao."""
	d, k = _ngay(vd), khung(vd)
	if not d:
		return None
	dau_ngay = datetime(d.year, d.month, d.day)
	return dau_ngay + (timedelta(minutes=k[0]) if k else timedelta(days=1))


def toi_luot_tin_giao(vd, khung_gio, bay_gio):
	"""Đơn đã tới lượt nhận tin đang giao (khung chat, Zalo đơn web): thôi hỏi, khách không nhận hai tin một lúc.
	Hỏi thẳng phép của tin đó vì nó đọc khung giờ khác `khung` (chỉ giờ chẵn, không đọc được thì coi là 8h tới 21h)."""
	return bool(TT.tin_giao_can_gui(vd, khung_gio, bay_gio))


def phut_hoi(vd):
	"""Phút trong ngày giao mà máy bắt đầu hỏi đơn này."""
	k = khung(vd)
	return max(k[0] - PHUT_TRUOC_KHUNG, PHUT_SOM_NHAT) if k else GIO_HOI_KHONG_KHUNG * 60


def cho_zalo_tu(vd, bay_gio):
	"""Lúc bắt đầu chờ Zalo của lần hỏi này: lượt hỏng đầu tiên, giữ ở xn_hoi_luc. Chưa hỏng lần nào, hoặc đơn đã đổi, thì là bây giờ."""
	dang_cho = not vd.get("xn_tt") and vd.get("xn_loi") and vd.get("xn_loi") != KHONG_KENH and vd.get("xn_dau") == dau(vd)
	return (dang_cho and vd.get("xn_hoi_luc")) or bay_gio


def het_cho_zalo(tu, bay_gio):
	"""Đã thử lại Zalo đủ lâu, giờ gửi WhatsApp. Không sang ngay ở lượt đầu: Zalo hỏng thoáng qua thì lượt sau vẫn tới được khách."""
	return bay_gio - tu >= timedelta(minutes=PHUT_CHO_ZALO)


def can_hoi(vd, bay_gio):
	"""Lúc này máy có nên nhắn hỏi đơn này không."""
	if not la_don_giao(vd) or not con_cho(vd) or da_roi(vd) or tinh_trang(vd):
		return False
	if int(vd.get("xn_so_lan") or 0) >= TRAN_LAN or not str(vd.get("dia_chi") or "").strip():
		return False
	tao = vd.get("creation")
	if tao and bay_gio - tao < timedelta(hours=GIO_SAU_KHI_DAT):
		return False
	d = _ngay(vd)
	if d != bay_gio.date() or bay_gio.hour * 60 + bay_gio.minute < phut_hoi(vd) or toi_luot_tin_giao(vd, vd.get("tag_gio"), bay_gio):
		return False
	if not khung(vd):
		return bay_gio.hour < GIO_CUOI_KHONG_KHUNG
	return _bat_dau(vd) - bay_gio >= timedelta(minutes=PHUT_CON_LAI)


def duoc_tra_loi(vd, bay_gio):
	"""Khách còn bấm trả lời trên trang được không: từ hôm trước ngày giao tới khi khung giờ bắt đầu
	hoặc bánh rời tiệm, tuỳ cái nào tới trước."""
	if not la_don_giao(vd) or not con_cho(vd) or da_roi(vd):
		return False
	d = _ngay(vd)
	return bool(d) and bay_gio.date() >= d - timedelta(days=1) and bay_gio < _bat_dau(vd)


def _gon(s, n):
	return re.sub(r"[ \t]+", " ", str(s or "").replace("\r", "")).strip()[:n]


def ghep_doi(gio="", dia_chi="", khac=""):
	"""Ba ô khách ghi -> nội dung lưu, mỗi thứ một dòng có đầu dòng cố định. Xuống dòng trong ô gộp lại để không giả được đầu dòng."""
	o = {"gio": gio, "dia_chi": dia_chi, "khac": khac}
	ds = [(dau_dong, re.sub(r"\s+", " ", _gon(o[k], tran))) for k, dau_dong, _t, tran in MUC_DOI]
	return "\n".join(d + v for d, v in ds if v)


def chu_doi(noi_dung):
	"""Chữ trên nhãn: khách xin đổi ĐÚNG thứ gì. Yêu cầu ghi trước bản này không có đầu dòng thì không đoán."""
	dong = str(noi_dung or "").split("\n")
	co = [t for _k, d, t, _n in MUC_DOI if t and any(x.startswith(d) for x in dong)]
	if co:
		return "Khách xin đổi " + ("giờ, địa chỉ" if len(co) > 1 else co[0])
	return "Khách có yêu cầu khác" if any(x.startswith(MUC_DOI[2][1]) for x in dong) else "Khách xin đổi giao"


def kiem_tra_loi(viec, noi_dung="", ten="", sdt="", gio="", dia_chi="", khac=""):
	"""(giá trị ghi vào Vận đơn, câu lỗi cho khách). Câu lỗi rỗng là ghi được."""
	if viec not in VIEC:
		return None, "Quý khách vui lòng tải lại trang và chọn lại."
	ra = {"xn_tt": VIEC[viec], "xn_noi_dung": "", "xn_ten": "", "xn_sdt": ""}
	if viec == "xin_doi":
		# noi_dung: trang khách mở từ trước bản này chỉ có một ô chung.
		ra["xn_noi_dung"] = ghep_doi(gio, dia_chi, khac) or _gon(noi_dung, TRAN_NOI_DUNG)
		if len(ra["xn_noi_dung"]) < 3:
			return None, "Quý khách vui lòng ghi giờ hoặc địa chỉ mới."
	if viec == "nguoi_khac":
		ra["xn_ten"] = _gon(ten, TRAN_TEN).replace("\n", " ")
		so = re.sub(r"[\s.()\-]", "", str(sdt or ""))
		if len(ra["xn_ten"]) < 2:
			return None, "Quý khách vui lòng ghi tên người nhận bánh."
		if not re.match(r"^(0\d{9,10}|\+?84\d{9,10}|\+\d{8,15})$", so):
			return None, "Số điện thoại chưa đúng. Quý khách vui lòng kiểm tra lại."
		ra["xn_sdt"] = re.sub(r"^\+?84", "0", so)
	return ra, ""


def giu_xin_doi(vd, gt):
	"""Khách đang chờ đổi giờ mà bấm thêm Người khác nhận: gộp vào yêu cầu đang chờ, không để yêu cầu đổi bị rơi."""
	if vd.get("xn_tt") != XIN_DOI or gt["xn_tt"] != NGUOI_KHAC:
		return gt
	them, cu = "Người nhận: %s, %s" % (gt["xn_ten"], gt["xn_sdt"]), str(vd.get("xn_noi_dung") or "")
	nd = cu if them in cu else (cu[:TRAN_NOI_DUNG] + "\n" + them)
	return {"xn_tt": XIN_DOI, "xn_noi_dung": nd, "xn_ten": "", "xn_sdt": ""}


CHU_DA = {  # \u00a0: không để máy cắt đôi từ ghép khi xuống dòng
	"dung_gio": "Quý khách đã xác nhận nhận bánh đúng thời gian và địa chỉ này. Trân\u00a0trọng cảm\u00a0ơn Quý\u00a0khách.",
	"xin_doi": "The Vagabond đã ghi nhận yêu cầu thay đổi và sẽ liên hệ lại. Lịch giao chỉ thay đổi sau khi The Vagabond xác nhận với Quý khách.",
	"nguoi_khac": "The Vagabond đã ghi nhận người nhận bánh.",
	"da_xep": "The Vagabond đã liên hệ lại với Quý khách về yêu cầu này.",
}


def khoi_trang(vd, bay_gio):
	"""Khối xác nhận trên trang theo dõi, None khi không còn trả lời được. Không có giá tiền."""
	if not duoc_tra_loi(vd, bay_gio):
		return None
	k = tinh_trang(vd)
	chi_tiet = ""
	if k == "xin_doi":
		chi_tiet = vd.get("xn_noi_dung") or ""
	elif k == "nguoi_khac":
		chi_tiet = "%s, %s" % (vd.get("xn_ten") or "", vd.get("xn_sdt") or "")
	return {"dau": dau(vd), "k": k if k in CHU_DA else "", "chu": CHU_DA.get(k, ""), "chi_tiet": chi_tiet,
		"dia_chi": str(vd.get("dia_chi") or "").strip()}


def phai_goi(vd):
	"""Máy chưa hỏi được đơn này (không có kênh nhắn, kênh đang lỗi chờ thử lại, đã hỏi đủ số lần mà đơn lại đổi):
	hiện Cần gọi khách. Máy vẫn hỏi lại khi có kênh, vì `can_hoi` không đọc ô này."""
	return bool(vd.get("xn_loi")) and vd.get("xn_dau") == dau(vd) or int(vd.get("xn_so_lan") or 0) >= TRAN_LAN


def kem_xn(vd):
	"""Dòng xác nhận cho app: một nơi tính cho mọi danh sách và chi tiết. None khi không có gì để hiện."""
	if not la_don_giao(vd) or not con_cho(vd):
		return None
	k = tinh_trang(vd) or ("khong_nhan" if phai_goi(vd) else "")
	thieu = not str(vd.get("sdt") or "").strip() and not str(vd.get("sdt_nhan") or "").strip()
	thieu_dat = k in ("", "da_hoi", "khong_nhan") and chi_so_nhan(vd)
	if not k and not thieu and not thieu_dat:
		return None
	ra = {"k": k, "thieu_sdt": 1 if thieu else 0}
	if thieu_dat:
		ra["thieu_dat"] = 1
	if k == "xin_doi":
		ra.update({"nd": vd.get("xn_noi_dung") or "", "chu": chu_doi(vd.get("xn_noi_dung")), "luc": str(vd.get("xn_luc") or "")})
	if k == "nguoi_khac":
		ra.update({"ten": vd.get("xn_ten") or "", "sdt": vd.get("xn_sdt") or ""})
	return ra


def _so9(vd, o):
	return re.sub(r"\D", "", str(vd.get(o) or ""))[-9:]


def chi_so_nhan(vd):
	"""Đơn chỉ có số người nhận: số đang hiện trên Vận đơn cũng là số đó. Gọi xác nhận là báo trước cho người được tặng."""
	return bool(_so9(vd, "sdt_nhan")) and not _so9(vd, "sdt_dat") and _so9(vd, "sdt") in ("", _so9(vd, "sdt_nhan"))


_SO_DD = re.compile(r"(?<!\d)(?:\+?84[ .-]?|0)[35789](?:[ .-]?\d){8}(?!\d)")
_TEN_NHAN = re.compile(r"(?:người nhận|\bnn)\s*:?\s*([^\d,;:\n]{2,60}?)[\s\-.(:]*(?:sđt|sdt|đt)?[\s\-.:(]*$", re.I)


def nguoi_trong_dia_chi(dia_chi, sdt_dat, ten_nhan, sdt_nhan):
	"""(tên, số) người nhận THẬT khi Sales để số người đặt ở ô người nhận còn người nhận gõ trong ô địa chỉ
	(đơn quà ngày 31/12/2026: nhân viên giao hàng thấy số người tặng thay vì số người nhận). Chỉ nhận khi ô địa chỉ có đúng
	MỘT số di động khác số người đặt; ô người nhận đã có số riêng, hay đơn không ghi số người đặt, thì giữ nguyên."""
	so9 = lambda s: re.sub(r"\D", "", str(s or ""))[-9:]  # noqa: E731
	giu = (ten_nhan, sdt_nhan)
	dat = so9(sdt_dat)
	if len(dat) != 9 or so9(sdt_nhan) not in ("", dat):
		return giu
	s = unicodedata.normalize("NFC", str(dia_chi or ""))
	ds = [m for m in _SO_DD.finditer(s) if so9(m.group()) != dat]
	if len({so9(m.group()) for m in ds}) != 1:
		return giu
	m = _TEN_NHAN.search(s[:ds[0].start()])
	return (m.group(1).strip() if m else ten_nhan), "0" + so9(ds[0].group())


def sales_da_chon(p):
	"""Sales đã tự bấm "Người nhận là người đặt" trên thẻ Tạo đơn (Codex #1347): số lạ trong ô địa chỉ không phải người nhận."""
	return isinstance(p, dict) and bool(p.get("nguoi_nhan_la_nguoi_dat")) and "nguoi_nhan_la_nguoi_dat" in (p.get("sales_chon") or [])


def khac_nguoi_nhan(vd):
	"""Người nhận không chắc là người đặt (theo số điện thoại): dặn người đặt chuyển link."""
	return len(_so9(vd, "sdt_nhan")) == 9 and _so9(vd, "sdt_dat") != _so9(vd, "sdt_nhan")


CHU_CHUYEN_LINK = "Quý khách có thể chuyển link này cho người nhận bánh, trang không hiển thị giá."


def gia_tri_tin(vd, ma_don, link):
	"""Ô điền vào tin Hỏi trước khi giao trong khung chat."""
	return {"[Mã đơn]": ma_don or vd.get("ma_don") or "", "[Thời gian giao]": chu_thoi_gian(vd),
		"[Link xác nhận]": link, "[Dặn người nhận]": CHU_CHUYEN_LINK if khac_nguoi_nhan(vd) else ""}


def gia_tri_zalo(vd, ma):
	"""Tham số cho mẫu Zalo hỏi trước khi giao."""
	from vagabond.tin_xac_nhan_don import cat

	d = _ngay(vd)
	# Đơn không ghi tên người đặt thì ô khach là tên người nhận: không gọi người đặt bằng tên đó.
	ten = "" if khac_nguoi_nhan(vd) and vd.get("khach") == vd.get("nguoi_nhan") else vd.get("khach")
	return {"ten_khach": cat("Quý khách" if la_ten_nhom(ten) else ten or "Quý khách", 30), "ma_don": str(vd.get("ma_don") or vd.get("name") or ""),
		"ngay_giao": d.strftime("%d/%m/%Y") if d else "", "khung_gio": chu_khung(vd) or "Trong ngày", "ma_theo_doi": ma}


def tin_sales(vd):
	"""(tiêu đề, thân) chuông báo Sales. Tiêu đề iPhone chỉ hiện khoảng 20 chữ."""
	than = "%s, %s, %s: %s" % (vd.get("khach") or "Khách", vd.get("ma_don") or vd.get("name"), chu_thoi_gian(vd), vd.get("xn_noi_dung") or "")
	return chu_doi(vd.get("xn_noi_dung")), than if len(than) <= 180 else than[:179].rstrip() + "…"
