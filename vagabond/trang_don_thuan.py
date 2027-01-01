# -*- coding: utf-8 -*-
"""v1085 Một link cho cả đơn chat: phần THUẦN (không chạm Frappe).

Anh Việt 27/12/2026: "anh chỉ muốn dùng 1 link cho tất cả mọi việc, rồi nó cứ chuyển chuyển khi đã
thao tác thành công". Link /don-hang/<mã đơn>-<8 ký tự> đi theo ĐƠN (ô ma_link của Vagabond Don Hop Thu),
không theo từng mã QR: chờ thanh toán thì là trang thanh toán, trả xong thành trang trạng thái, gọi xe thì có
nút theo dõi tài xế, giao xong thì có ảnh giao. delivery.thevagabondpatisserie.com/<cùng mã> mở đúng trang này.

Trang không ghi địa chỉ đầy đủ hay số điện thoại, chỉ phường (như biên nhận đơn web).
Luật đang giao, hết hạn ảnh giao dùng chung với theo_doi_giao_thuan.
"""

import re

from vagabond import link_ngan
from vagabond import so_don_erp_thuan as S
from vagabond import theo_doi_giao_thuan as G

DUONG = "/don-hang"
_MA = re.compile(r"^[0-9A-Za-z]{1,20}-[%s]{%d}$" % (link_ngan.BANG_CHU, link_ngan.DO_DAI))
TRA_TRUOC = ("chuyen_khoan", "the")
# Anh Việt 27/12/2026: link chỉ thanh toán được trong 24 giờ, trang đếm ngược. Tính từ lần gửi link gần nhất.
HAN_TRA_GIO = 24


def ma_hop_le(ma):
	return bool(_MA.match(str(ma or "")))


def ma_tu_duong_giao(duong):
	"""Mã đơn trong đường của tên miền delivery: /<mã> hoặc /don-hang/<mã>. "" là không phải."""
	p = [x for x in str(duong or "").split("?")[0].split("/") if x]
	if len(p) == 2 and "/" + p[0] == DUONG:
		p = p[1:]
	return p[0] if len(p) == 1 and ma_hop_le(p[0]) else ""


def link_giao(ma):
	return "https://%s/%s" % (G.MIEN_GIAO, ma)


def _ngay(s):
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(s or ""))
	return "%s/%s" % (m.group(3), m.group(2)) if m else ""


def _gio_ngay(dt):
	return "%s ngày %s" % (dt.strftime("%H:%M"), dt.strftime("%d/%m")) if dt else ""


def _hen(don):
	return " ".join(x for x in (G.khung_gio(don.get("khung_gio")), "ngày " + _ngay(don.get("ngay")) if _ngay(don.get("ngay")) else "") if x)


def dang_giao(vd):
	"""Bánh đã rời tiệm: người của tiệm bấm Bắt đầu giao, hoặc hãng xe đã nhận chuyến."""
	if not vd or vd.get("trang_thai") != "Đang giao":
		return False
	return bool(vd.get("roi_bep_luc") or vd.get("kenh") in G.KENH_TU_DAT or (vd.get("kenh") in G.KENH_HANG_XE and vd.get("tracking_url")))


def cach_da_tra(o):
	"""Cách trả của thẻ đơn theo tiền khách THẬT SỰ đã trả: "the", "chuyen_khoan", None khi chưa có tiền ở hai kênh này.
	Trả bằng cả hai thì theo kênh nhiều tiền hơn; hoá đơn vẫn ghi đủ từng kênh (ban_hang.dong_thanh_toan_pancake)."""
	the = S.so((o or {}).get("charged_by_onepay"))
	ck = S.so((o or {}).get("transfer_money")) + S.tu_ngan_hang(o)
	return "the" if the > ck else "chuyen_khoan" if ck > 0 else None


def con_giay(han, bay_gio):
	"""Số giây còn được thanh toán qua link: None khi đơn chưa có hạn (link gửi trước bản này), 0 khi đã hết."""
	return max(0, int((han - bay_gio).total_seconds())) if han else None


def dung_hanh(don, vd, bay_gio, nguoi_giao="", co_ban_do=False, vi_tri_xe=None):
	"""Trang trạng thái của một đơn. THUẦN.

	don: tong, thanh_toan, da_tra, huy, tam, tai_quay, ngay, khung_gio, ma_don, con_ma_qr (còn mã QR chờ trả),
	link_the (trang trả thẻ), con_giay (hạn trả, xem con_giay()). vd: Vận đơn hoặc None.
	Trả {"man": "tra" (trang thanh toán) hoặc "hanh", "tieu", "cau", "buoc", "the" (tài xế, ảnh giao), "tra_the" (link và số tiền trả thẻ), "tong", "da_tra", "con_tra"}."""
	vd = vd or {}
	tt = vd.get("trang_thai") or ""
	tu_lay, truoc = bool(don.get("tai_quay")), don.get("thanh_toan") in TRA_TRUOC
	da_tra, hen = bool(don.get("da_tra")), _hen(don)
	giao, xong = dang_giao(vd), tt == "Đã giao"
	# Sales gắn điểm lấy từ bước phân công, thường trước ngày nhận: chưa tới ngày thì chưa báo khách là bánh sẵn sàng.
	san = tu_lay and tt == "Chờ khách lấy" and str(don.get("ngay") or "")[:10] <= str(bay_gio)[:10]
	ra = {"man": "hanh", "tong": int(don.get("tong") or 0), "da_tra": 1 if da_tra else 0, "con_tra": 0, "the": None, "tra_the": None, "xong": 0,
		"con_giay": None, "het_han": 0,
		# Đơn hàng tặng: link có thể tới tay người được tặng nên không hiện giá.
		"an_gia": 1 if don.get("thanh_toan") == "hang_tang" and not da_tra else 0}
	if ra["an_gia"]:
		ra["tong"] = 0

	def ket(tieu, cau, buoc=None):
		ra.update(tieu=tieu, cau=cau, buoc=buoc or [])
		return ra

	if don.get("huy"):
		ra["xong"] = 1
		return ket("Đơn hàng đã huỷ", "Nếu cần đặt lại hoặc cần trợ giúp,\nQuý khách vui lòng nhắn lại cho The Vagabond.")

	ten = ("Nhận đơn", "Thanh toán" if truoc else "Chuẩn bị", "Sẵn sàng" if tu_lay else "Đang giao", "Đã nhận bánh" if tu_lay else "Đã giao")
	hai = ("roi" if da_tra else "cho" if giao or san or xong else "dang") if truoc else ("roi" if giao or san or xong else "dang")
	ba = "roi" if xong else "dang" if giao or san else "cho"
	buoc = [{"ten": a, "kieu": b} for a, b in zip(ten, ("roi", hai, ba, "roi" if xong else "cho"))]

	if don.get("tam"):
		return ket("Đơn hàng đang được giữ", "The Vagabond sẽ xác nhận đơn hàng\nsau khi nhận được phản hồi của Quý khách.")
	con_tra = truoc and not da_tra
	co_cach = bool(don.get("con_ma_qr") or don.get("link_the"))
	# Bánh đã đi, đã sẵn sàng hay đã giao mà còn thiếu tiền thì không tính hạn: khách vẫn trả được.
	if con_tra and co_cach and not (giao or san or xong) and tt != "Không giao được":
		ra["con_giay"] = don.get("con_giay")
		if ra["con_giay"] == 0:
			ra["het_han"] = 1
			return ket("Link thanh toán đã hết hạn", "Quý khách vui lòng nhắn lại trong khung chat,\nThe Vagabond sẽ gửi link thanh toán mới\ncó thời hạn trong vòng 24 tiếng.", buoc)
	# Anh Việt 27/12/2026: một trang thanh toán chung, khách tự chọn chuyển khoản hay thẻ. Có một trong hai cách là vào trang đó.
	if con_tra and co_cach:
		ra["con_tra"] = 1
		if not (giao or san or xong):
			ra["man"] = "tra"
	if con_tra and don.get("link_the"):
		ra["tra_the"] = {"link": don["link_the"], "so": int(don.get("con_the") or don.get("tong") or 0)}

	if xong:
		ra["xong"] = 1
		if tu_lay:
			return ket("Đơn hàng đã hoàn tất", "Trân trọng cảm ơn Quý khách\nđã lựa chọn The Vagabond.", buoc)
		luc = vd.get("giao_luc")
		if vd.get("anh_giao") and G.ma_hop_le(vd.get("ma_theo_doi")) and G.con_han(tt, luc, bay_gio):
			ra["the"] = {"anh": "/%s/%s/anh" % (G.DAU_DU_PHONG, vd["ma_theo_doi"]), "ten": "Hình ảnh giao hàng", "phu": _gio_ngay(luc)}
		return ket("Đơn hàng đã được giao", ("Thời gian giao: %s.\n" % _gio_ngay(luc) if luc else "") + "Trân trọng cảm ơn Quý khách.", buoc)
	if san:
		return ket("Đơn hàng đã sẵn sàng", "Quý khách vui lòng đến cửa hàng\nvà cung cấp mã đơn %s để nhận bánh." % (don.get("ma_don") or ""), buoc)
	if giao:
		hang = vd.get("kenh") if vd.get("kenh") in G.KENH_HANG_XE else ""
		luc = vd.get("roi_bep_luc")
		if hang:
			the = {"dau": hang[:1], "ten": "Tài xế " + hang, "phu": "Theo dõi vị trí tài xế trên bản đồ" if vd.get("tracking_url") else "",
				"link": vd.get("tracking_url") or "", "nut": "Theo dõi tài xế"}
			bd = G.o_ban_do(vi_tri_xe, bay_gio)
			if bd:
				the.update(ban_do=bd, phu="Vị trí cập nhật lúc " + bd["luc"], nut="Mở trang theo dõi của " + hang)
		elif nguoi_giao:
			the = {"dau": G.ten_ngan(nguoi_giao), "ten": nguoi_giao, "phu": "Nhân viên giao hàng nội bộ", "link": "", "nut": ""}
			if co_ban_do and G.ma_hop_le(vd.get("ma_theo_doi")):
				the.update(link=G.link(vd["ma_theo_doi"]), nut="Xem trên bản đồ")
		else:
			the = None
		ra["the"] = the
		dau = ("%s đã nhận đơn hàng lúc %s.\n" % ("Tài xế" if hang else "Nhân viên giao hàng", luc.strftime("%H:%M"))) if luc else ""
		return ket("Đơn hàng đang được giao", dau + "Quý khách vui lòng giữ liên lạc qua điện thoại.", buoc)
	if tt == "Không giao được":
		return ket("Đơn hàng chưa giao được", "The Vagabond sẽ liên hệ Quý khách\nđể sắp xếp lại thời gian giao hàng.", buoc)
	if str(don.get("ngay") or "")[:10] and str(don["ngay"])[:10] < bay_gio.strftime("%Y-%m-%d"):
		# Đơn đã qua ngày mà không có Vận đơn đóng lại (giao ngoài màn Vận đơn): không đoán là đã giao hay chưa.
		ra["xong"] = 1
		return ket("Cảm ơn Quý khách", "Đơn hàng có lịch hẹn %s.\nNếu cần trợ giúp, vui lòng nhắn lại cho The Vagabond." % hen)
	hen_cau = "\n%s: %s." % ("Thời gian nhận hàng" if tu_lay else "Thời gian giao hàng", hen) if hen else ""
	if con_tra:
		if co_cach:
			return ket("Đang chờ thanh toán", "Quý khách vui lòng thanh toán\nđể The Vagabond chuẩn bị đơn hàng." + hen_cau, buoc)
		return ket("Đơn hàng đã được tiếp nhận", "Thông tin thanh toán sẽ được gửi\ntrong khung chat." + hen_cau, buoc)
	if da_tra:
		# Anh Việt 27/12/2026: nói thẳng đã thanh toán, bỏ câu xám bên dưới (tiền, giờ nhận đã có trong hai thẻ).
		return ket("Đã thanh toán thành công", "", buoc)
	if don.get("thanh_toan") == "hang_tang":
		return ket("Đơn hàng đang được chuẩn bị", "Quý khách không cần thanh toán khi nhận hàng." + hen_cau, buoc)
	return ket("Đơn hàng đang được chuẩn bị", "Quý khách vui lòng thanh toán khi nhận hàng." + hen_cau, buoc)
