# -*- coding: utf-8 -*-
"""v761 Form đặt bánh gửi khách tự điền: phần THUẦN (không chạm Frappe).

Sales bấm Gửi form trong Chat tư vấn khách, khách nhận link riêng mở CHÍNH trang
Thông tin đơn hàng của web đặt bánh, đã điền sẵn bánh, tên, số và sổ địa chỉ.
Khách gửi là đơn đi đúng đường đơn web (don_hang.tao_don): phí giao, tồn, mùa vụ,
ưu đãi, biên nhận có mã QR. Anh Việt chốt 09/12/2026: link web (1A), khách gửi là
máy lên đơn luôn (2B), link hạn 24 giờ không OTP (3A).

v1139 (anh Việt 28/12/2026, thay 2B): bánh do Sales chọn sẵn trong chat, khách KHÔNG đổi giỏ, chỉ điền
thông tin nhận bánh rồi bấm Gửi thông tin. Máy ghi vào bản nháp thẻ Tạo đơn, chưa lên đơn; khách chuyển
sang link của đơn (/don-hang/<mã>) đang chờ xác nhận. Sales bấm Tạo đơn thì cùng link thành trang thanh toán.

Link chỉ mang mã ngẫu nhiên (v1082: 8 ký tự, trước đó 43; link_ngan.py); máy chủ lưu mã băm sha256, không lưu link.
"""

import hashlib
import json
import re

HAN_GIO = (12, 24, 72)
HAN_MAC_DINH = 24

TRANG_THAI_CHO = "Chờ khách điền"
TRANG_THAI_DA_GUI = "Đã gửi"
TRANG_THAI_HUY = "Đã huỷ"

# Ô tuỳ chọn trên form: (mã, tên, giải thích). Ngày giờ, địa chỉ và lời chúc luôn hiện:
# thiếu ngày giờ, địa chỉ thì không giao được; lời chúc bếp cần để viết bánh.
O_TUY = (
	("nguoi_nhan", "Người nhận khác người đặt", "Khách tặng bánh thì điền tên, số người nhận."),
	("hoa_don", "Hoá đơn công ty", "Khách cần hoá đơn đỏ thì điền mã số thuế."),
	("ghi_chu", "Ghi chú cho tiệm", "Khách dặn thêm về giao, nến, hộp."),
)
MA_O = tuple(a for a, _, _ in O_TUY)
CHE_DO_O = ("hien", "an")

TIEU_DE_TOI_DA = 80
LOI_DAN_TOI_DA = 300

MAC_DINH = {
	"tieu_de": "Thông tin nhận bánh",
	"loi_dan": "Bánh đã được chọn theo trao đổi trong khung chat. Quý khách vui lòng điền thông tin nhận bánh "
		"và bấm Gửi. The Vagabond xác nhận xong, đường dẫn này sẽ chuyển sang trang thanh toán.",
	"han_gio": HAN_MAC_DINH,
	"o": {"nguoi_nhan": "hien", "hoa_don": "hien", "ghi_chu": "hien"},
}

LOI = {
	"form_khong_co": "Link đặt bánh này không đúng. Quý khách nhắn chúng tôi để nhận link mới.",
	"form_het_han": "Link đặt bánh đã hết hạn. Quý khách nhắn chúng tôi để nhận link mới.",
	"form_da_gui": "Đơn từ link này đã gửi tới chúng tôi. Quý khách cần đổi gì xin nhắn chúng tôi.",
	"form_da_huy": "Link đặt bánh này đã được thay bằng link mới. Quý khách mở link mới nhất chúng tôi gửi.",
	"form_dia_chi": "Địa chỉ đã chọn không còn trong sổ. Quý khách chọn lại hoặc gõ địa chỉ mới.",
}

# Chữ mặc định trước v1139 (khách tự gửi là lên đơn): cấu hình đã lưu nguyên chữ này thì đổi sang chữ mới.
CHU_CU = {
	"tieu_de": "Đặt bánh cùng The Vagabond",
	"loi_dan": "Quý khách kiểm lại bánh, chọn địa chỉ và giờ nhận rồi bấm Gửi đơn. "
		"Đơn đến chúng tôi ngay, trang sau có mã thanh toán.",
}

_MA = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def doc_cau_hinh(chuoi):
	"""Cấu hình form từ ô form_khach của Cài đặt trợ lý. Ô rỗng, hỏng thì lấy mặc định;
	giá trị người dùng đã chọn (kể cả chuỗi rỗng cho lời dặn) giữ nguyên (đọc bằng is None)."""
	try:
		x = json.loads(chuoi) if isinstance(chuoi, str) and chuoi.strip() else (chuoi if isinstance(chuoi, dict) else {})
	except ValueError:
		x = {}
	if not isinstance(x, dict):
		x = {}
	ra = {"o": dict(MAC_DINH["o"])}
	td = x.get("tieu_de")
	ra["tieu_de"] = MAC_DINH["tieu_de"] if td is None or not str(td).strip() else str(td).strip()[:TIEU_DE_TOI_DA]
	ld = x.get("loi_dan")
	ra["loi_dan"] = MAC_DINH["loi_dan"] if ld is None else str(ld).strip()[:LOI_DAN_TOI_DA]
	for k in ("tieu_de", "loi_dan"):
		if ra[k] == CHU_CU[k]:
			ra[k] = MAC_DINH[k]
	han = x.get("han_gio")
	try:
		han = int(han) if han is not None else None
	except (TypeError, ValueError):
		han = None
	ra["han_gio"] = han if han in HAN_GIO else HAN_MAC_DINH
	o = x.get("o") if isinstance(x.get("o"), dict) else {}
	for m in MA_O:
		if o.get(m) in CHE_DO_O:
			ra["o"][m] = o[m]
	return ra


def chuan_cau_hinh_luu(d):
	"""Cấu hình màn Cài đặt gửi lên: kiểm rồi trả dict để lưu. Sai thì ValueError kèm câu cho người sửa."""
	if not isinstance(d, dict):
		raise ValueError("Cấu hình form không đọc được.")
	td = str(d.get("tieu_de") if d.get("tieu_de") is not None else "").strip()
	if not td:
		raise ValueError("Tiêu đề form không được để trống.")
	if len(td) > TIEU_DE_TOI_DA:
		raise ValueError("Tiêu đề form tối đa %d ký tự." % TIEU_DE_TOI_DA)
	ld = str(d.get("loi_dan") if d.get("loi_dan") is not None else "").strip()
	if len(ld) > LOI_DAN_TOI_DA:
		raise ValueError("Lời dặn tối đa %d ký tự." % LOI_DAN_TOI_DA)
	try:
		han = int(d.get("han_gio"))
	except (TypeError, ValueError):
		han = None
	if han not in HAN_GIO:
		raise ValueError("Hạn link chỉ chọn 12 giờ, 24 giờ hoặc 3 ngày.")
	o = d.get("o") if isinstance(d.get("o"), dict) else {}
	ra_o = {}
	for m in MA_O:
		v = o.get(m, MAC_DINH["o"][m])
		if v not in CHE_DO_O:
			raise ValueError("Ô trên form chỉ chọn Hiện hoặc Ẩn.")
		ra_o[m] = v
	return {"tieu_de": td, "loi_dan": ld, "han_gio": han, "o": ra_o}


def tao_ma():
	"""(mã trong link, mã băm lưu trên máy chủ)."""
	from vagabond.link_ngan import ma_ngau

	ma = ma_ngau()
	return ma, bam(ma)


def bam(ma):
	return hashlib.sha256(str(ma or "").encode("utf-8")).hexdigest()


def ma_hop_le(ma):
	return bool(_MA.match(str(ma or "")))


def loi_mo(trang_thai, het_han, luc):
	"""Form còn điền được không: None là được, không thì mã lỗi (khoá của LOI).
	het_han, luc: datetime cùng múi giờ (giờ máy chủ)."""
	if trang_thai == TRANG_THAI_DA_GUI:
		return "form_da_gui"
	if trang_thai == TRANG_THAI_HUY:
		return "form_da_huy"
	if trang_thai != TRANG_THAI_CHO:
		return "form_khong_co"
	if not het_han or luc >= het_han:
		return "form_het_han"
	return None


def che_sdt(sdt):
	"""Số người nhận trên form: giữ 4 số đầu, 3 số cuối ("0912 *** 678"). Khách thấy đủ để
	nhận ra, người cầm link lạc không đọc được cả số."""
	so = re.sub(r"\D", "", str(sdt or ""))
	if len(so) < 8:
		return ""
	return "%s *** %s" % (so[:4], so[-3:])


def la_so_che(sdt):
	return "*" in str(sdt or "")


def dia_chi_cong_khai(so):
	"""Sổ địa chỉ của khách cho form: chỉ các ô cần chọn, số người nhận đã che."""
	ra = []
	for d in so or []:
		if not isinstance(d, dict) or not str(d.get("dia_chi") or "").strip() or not d.get("name"):
			continue
		ra.append({
			"ma": d["name"],
			"ten_goi": str(d.get("ten_goi") or "").strip(),
			"dia_chi": str(d.get("dia_chi") or "").strip(),
			"nguoi_nhan": str(d.get("nguoi_nhan") or "").strip(),
			"sdt_nhan": che_sdt(d.get("sdt_nhan")),
			"lat": d.get("lat"), "lng": d.get("lng"),
			"mac_dinh": 1 if d.get("mac_dinh") else 0,
		})
	ra.sort(key=lambda d: -d["mac_dinh"])
	return ra


def ma_trong_nhom(ds_nhom):
	"""THUẦN: mã các cỡ trong danh sách nhóm bánh trang đặt bánh nhận ({sizes: [{ma}]})."""
	ra = set()
	for g in ds_nhom or []:
		if not isinstance(g, dict):
			continue
		for z in g.get("sizes") or []:
			if isinstance(z, dict) and z.get("ma"):
				ra.add(str(z["ma"]))
	return ra


def mon_ngoai_danh_muc(mon, ma_duoc):
	"""THUẦN (BL-15, kiểm thử Sales 11/12): món của form mà trang đặt bánh không đặt được
	(không có trong danh mục web, hàng mùa vụ đã hết). ma_duoc None là chưa biết danh mục
	(trang còn dùng danh mục tĩnh): không chặn. Trả danh sách mã theo thứ tự gặp, không trùng."""
	if ma_duoc is None:
		return []
	ra = []
	for m in mon or []:
		ma = str((m or {}).get("ma") or "") if isinstance(m, dict) else ""
		if ma and ma not in ma_duoc and ma not in ra:
			ra.append(ma)
	return ra


def chu_mon_ngoai(ten):
	"""THUẦN: câu báo Sales trước khi gửi form, liệt kê đủ món bị thiếu."""
	return ("Form chưa đặt được: %s. Món này không bán qua trang đặt bánh (bán tại quầy, hết mùa "
		"hoặc chưa lên web), khách mở form sẽ thấy giỏ thiếu món. Bỏ món đó khỏi thẻ Tạo đơn rồi gửi "
		"form, hoặc lên đơn và gửi QR." % ", ".join(ten))


def goi_mo(cau_hinh, dien_san, so, het_han_chu):
	"""Dữ liệu trang khách mở form: cấu hình hiển thị, bánh, tên, số điền sẵn, sổ địa chỉ."""
	ds = dien_san or {}
	mon = []
	for m in ds.get("mon") or []:
		try:
			sl = int(m.get("sl") or 0)
		except (TypeError, ValueError, AttributeError):
			sl = 0
		if isinstance(m, dict) and m.get("ma") and sl > 0:
			# BL-15: kèm tên để trang báo khách đúng món còn thiếu trong giỏ, không im lặng bỏ.
			mon.append({"id": str(m["ma"]), "qty": min(sl, 50), "ten": str(m.get("ten") or m["ma"])[:140]})
	return {
		"tieu_de": cau_hinh["tieu_de"], "loi_dan": cau_hinh["loi_dan"],
		"an": [m for m in MA_O if cau_hinh["o"].get(m) == "an"],
		"ten": str(ds.get("ten") or "").strip(), "sdt": re.sub(r"\D", "", str(ds.get("sdt") or "")),
		"mon": mon, "dia_chi": dia_chi_cong_khai(so), "het_han": het_han_chu,
		"khoa_gio": 1 if ds.get("khoa_gio") else 0,
	}


def thay_dia_chi(don, dong, dong_nn=None):
	"""Đơn form chọn địa chỉ trong sổ (ma_dia_chi): máy chủ thay địa chỉ, toạ độ bằng bản trong
	sổ. Người nhận lấy từ sổ (trang chỉ có số đã che) khôi phục số thật theo dong_nn (mã
	ma_nguoi_nhan, Codex #697 vòng 2: khách đổi sang tự lấy hay sửa chữ địa chỉ vẫn giữ người
	nhận của sổ), không có thì theo dong. Sửa thẳng don. dong, dong_nn: dòng sổ của ĐÚNG khách
	của form, hoặc None. Trả mã lỗi hay None."""
	nn = don.get("nguoi_nhan") if isinstance(don.get("nguoi_nhan"), dict) else None
	if dong and not don.get("tu_lay"):
		don["dia_chi"] = str(dong.get("dia_chi") or "").strip()
		don["lat"], don["lng"] = dong.get("lat"), dong.get("lng")
	if nn and la_so_che(nn.get("dien_thoai")):
		nguon = dong_nn or dong
		if not nguon or not nguon.get("sdt_nhan"):
			return "form_dia_chi"
		nn["dien_thoai"] = str(nguon.get("sdt_nhan"))
		nn["ho_ten"] = str(nn.get("ho_ten") or nguon.get("nguoi_nhan") or "").strip()
	return None


def bo_o_an(don, cau_hinh):
	"""Ô Sales đã ẩn trên form thì máy chủ bỏ phần khách gửi của ô đó (trang cũ, gọi thẳng)."""
	an = [m for m in MA_O if cau_hinh["o"].get(m) == "an"]
	if "nguoi_nhan" in an:
		don.pop("nguoi_nhan", None)
	if "hoa_don" in an:
		don.pop("hoa_don", None)
	if "ghi_chu" in an:
		don["note"] = ""
	return don


def dong_sales(ten_sales):
	"""Dòng ghi chú nội bộ trên đơn Pancake: đơn khách tự điền qua form của Sales nào."""
	return "Khách tự điền form Chat tư vấn khách%s." % ((", Sales " + ten_sales) if ten_sales else "")


def _khung(ngay_nhan):
	"""Khung giờ khách chọn trên web ("2026-12-24T14:00" ra "14h - 16h": web chia khung 2 tiếng)."""
	m = re.search(r"T(\d{2}):(\d{2})", str(ngay_nhan or ""))
	if not m:
		return ""
	g = int(m.group(1))
	return "%dh - %dh" % (g, g + 2)


def vao_nhap(snap, cu, cua_hang_mac, don_web, them=None):
	"""Bản nháp thẻ Tạo đơn (p) của đơn khách gửi qua form, từ ảnh chụp đơn web.
	cu: bản nháp Sales đang dở (giữ cửa hàng, Sales đã chọn). don_web: tên bản ghi đơn web
	(chip tiền đọc trạng thái thu online ở đó). them: mã địa chỉ trong sổ và toạ độ khách
	chọn (để sổ cộng lần giao, không thêm dòng trùng). Một nguồn cho mọi màn đọc đơn chat:
	bảng xem lại đơn, chip tiền, tin Xác nhận đơn."""
	snap = snap or {}
	cu = cu or {}
	nd = snap.get("nguoi_dat") or {}
	nn = snap.get("nguoi_nhan") or {}
	phi = snap.get("phi") or {}
	uu = snap.get("uu_dai") or {}
	loi = [str(c.get("loi_chuc") or "").strip() for c in snap.get("chiec") or [] if isinstance(c, dict)]
	tu_lay = bool(snap.get("tu_lay"))
	ngay = str(snap.get("ngay_nhan") or "")
	p = {
		"don_web": str(don_web or ""),
		"ten": str(nd.get("ho_ten") or "").strip(), "sdt": str(nd.get("dien_thoai") or "").strip(),
		"nguoi_nhan_la_nguoi_dat": 0 if nn.get("ho_ten") or nn.get("dien_thoai") else 1,
		"ten_nhan": str(nn.get("ho_ten") or "").strip(), "sdt_nhan": str(nn.get("dien_thoai") or "").strip(),
		"mon": [{"ma": m.get("ma"), "ten": m.get("ten"), "sl": int(m.get("sl") or 0), "gia": int(m.get("gia") or 0)}
			for m in snap.get("mon") or [] if isinstance(m, dict) and m.get("ma")],
		"tai_quay": 1 if tu_lay else 0,
		"dia_chi": "" if tu_lay else str(snap.get("dia_chi") or ""),
		# Codex #697: tự lấy thì điểm khách chọn (cua_hang_mac do _cua_hang dò) thắng cửa hàng nháp.
		"cua_hang": (cua_hang_mac or cu.get("cua_hang") or "") if tu_lay else (cu.get("cua_hang") or cua_hang_mac or ""),
		"ngay": ngay[:10], "khung_gio": _khung(ngay),
		"phi_giao": int(phi.get("phi_khach") or 0), "mien_phi": 1 if phi.get("mien_phi") else 0,
		"giam": int(uu.get("giam") or 0),
		"loi_chuc": " / ".join(x for x in loi if x),
		"ghi_chu": str(snap.get("ghi_chu") or "").strip(),
		"thanh_toan": "the" if snap.get("thanh_toan") in ("card", "atm") else "chuyen_khoan",
		"sales": cu.get("sales") or "",
	}
	them = them or {}
	if not tu_lay and them.get("ma_dia_chi"):
		p["ma_dia_chi"] = str(them["ma_dia_chi"])
	if not tu_lay and them.get("lat") is not None and them.get("lng") is not None:
		p["lat"], p["lng"] = them["lat"], them["lng"]
	return p


def chu_han(han_gio):
	"""Câu hạn link trong tin gửi khách: "24 giờ", "3 ngày"."""
	return "3 ngày" if han_gio == 72 else "%d giờ" % han_gio


def nhap_tu_form(cu, kh):
	"""THUẦN (v1139): bản nháp thẻ Tạo đơn sau khi khách gửi thông tin qua form giỏ khoá.

	cu: bản nháp Sales đang dở (giữ nguyên bánh, giá, phí giao, giảm, cửa hàng, Sales, cách trả).
	kh: phần khách điền, máy chủ đã soát: ten, sdt, nguoi_nhan ({ho_ten, dien_thoai} hay None), tu_lay,
	dia_chi, cua_hang_lay (mã cửa hàng khi tự lấy), lat, lng, ma_dia_chi, ngay_nhan ("2026-12-30T14:00"),
	chiec ([{co, loi_chuc, thiep, loi_thiep}]), ghi_chu, hoa_don ({tax_code, name, address, email} hay None).
	Bánh khách KHÔNG đổi được: bỏ qua mọi món trình duyệt gửi."""
	p = dict(cu or {})
	kh = kh or {}
	ten, sdt = str(kh.get("ten") or "").strip(), re.sub(r"\D", "", str(kh.get("sdt") or ""))
	if ten:
		p["ten"] = ten
	if sdt:
		p["sdt"] = sdt
	nn = kh.get("nguoi_nhan") if isinstance(kh.get("nguoi_nhan"), dict) else {}
	ten_nn, sdt_nn = str(nn.get("ho_ten") or "").strip(), re.sub(r"\D", "", str(nn.get("dien_thoai") or ""))
	p["nguoi_nhan_la_nguoi_dat"] = 0 if ten_nn or sdt_nn else 1
	p["ten_nhan"], p["sdt_nhan"] = ten_nn, sdt_nn
	tu_lay = bool(kh.get("tu_lay"))
	p["tai_quay"] = 1 if tu_lay else 0
	p["dia_chi"] = "" if tu_lay else str(kh.get("dia_chi") or "").strip()
	if tu_lay and kh.get("cua_hang_lay"):
		p["cua_hang"] = str(kh["cua_hang_lay"])
	for k in ("lat", "lng", "ma_dia_chi"):
		p.pop(k, None)
	if not tu_lay and kh.get("ma_dia_chi"):
		p["ma_dia_chi"] = str(kh["ma_dia_chi"])
	if not tu_lay and kh.get("lat") is not None and kh.get("lng") is not None:
		p["lat"], p["lng"] = kh["lat"], kh["lng"]
	ngay = str(kh.get("ngay_nhan") or "")
	p["ngay"], p["khung_gio"] = ngay[:10], _khung(ngay)
	chiec = [c for c in kh.get("chiec") or [] if isinstance(c, dict)]
	p["loi_chuc"] = " / ".join(str(c.get("loi_chuc") or "").strip() for c in chiec if c.get("co") and str(c.get("loi_chuc") or "").strip())
	thiep = ["Thiệp: " + (str(c.get("loi_thiep") or "").strip() or "không ghi lời") for c in chiec if c.get("thiep") not in (None, "", "khong")]
	dan = [x for x in [str(cu.get("ghi_chu") or "").strip() if cu else "", str(kh.get("ghi_chu") or "").strip()] + thiep if x]
	p["ghi_chu"] = " / ".join(dict.fromkeys(dan))
	hd = kh.get("hoa_don") if isinstance(kh.get("hoa_don"), dict) else None
	if hd and str(hd.get("name") or "").strip():
		p.update(vat=1, mst=re.sub(r"\D", "", str(hd.get("tax_code") or ""))[:14], ten_cty=str(hd.get("name") or "").strip(),
			dia_chi_cty=str(hd.get("address") or "").strip(), email_hd=str(hd.get("email") or "").strip())
	if not p.get("thanh_toan"):
		p["thanh_toan"] = "chuyen_khoan"  # khách trả qua link của đơn sau khi Sales xác nhận
	p["khach_da_gui"] = 1
	return p
