# -*- coding: utf-8 -*-
"""Khuôn thư điện tử theo bộ nhận diện Vagabond, dùng chung cho MỌI thư máy gửi.

Vì sao có tệp này (03/09/2026)
------------------------------
Rà lại toàn bộ thư máy gửi ra thì thấy 17 chỗ gọi gửi thư, dựng theo BỐN
kiểu khác nhau: có thư bọc khung robin egg (thư mời nhân viên, thư báo nhà
cung cấp), có thư tự vẽ một cái khung riêng màu khác (thư đã nhận tiền),
có thư chỉ là vài thẻ p trơn không logo không chân thư (báo giá, hợp đồng,
mã ưu đãi, xuất hoá đơn), và có thư nội bộ là một khối pre chữ đen. Cùng
một tiệm mà khách nhận ba lá thư trông như ba công ty.

Nặng hơn: thư báo thanh toán cho nhà cung cấp đang HỎNG từ bản v369 vì một
biến phông được tham chiếu ngoài phạm vi khai báo. Đây đúng là hậu quả của
việc mỗi tệp tự dựng thư: sửa xâu phông một chỗ thì chỗ khác vỡ.

Nay mọi thư gọi vào đây. Đổi màu, đổi logo, đổi chân thư thì đổi MỘT chỗ.

Bộ nhận diện (cùng nguồn với mẫu in, xem vagabond/mau_in/thuong_hieu.py)
-------------------------------------------------------------------------
  #4FDCF2  robin egg, màu chủ đạo: dải logo trên banner, gạch nhấn
  #1A1A1A  mực, chữ thân thư, nền nút
  #FAF7F2  kem, nền ngoài và các ô nhấn
  #8C857B  xám ấm, chữ phụ
  #D9D2C7  kẻ mảnh
  #05323C  chữ đặt TRÊN nền robin egg (robin egg sáng, chữ trắng không đọc được)
  #F5E6D3  kem ấm, ô nhấn và chân thư

Đầu thư là banner chủ đề theo từng loại thư (v952), sổ ở vagabond/thu_banner.py.

Phông: Arial. Thư hiện trên máy NGƯỜI NHẬN; Vagabond Sans và Qualy không
nhúng được vào thư (Gmail bỏ @font-face), nhét tên phông lạ vào là mỗi hộp
thư tự chọn một kiểu. Tiêu đề viết HOA có giãn chữ để giữ tinh thần
Vagabond Sans bằng phông thường.

Ba luật kỹ thuật của thư điện tử, rút từ các bản trước
-------------------------------------------------------
1. Bảng co theo màn hình, tối đa 600px; CSS inline để vẫn đọc được khi
   hộp thư bỏ thẻ style. Chỉ Outlook dùng Word mới cần bảng 600px dự phòng.
2. Nút dựng bằng bảng chứ không phải thẻ a có padding: nhiều hộp thư bỏ
   padding của thẻ a.
3. Mảng màu thương hiệu LÓT ẢNH nền kèm bgcolor dự phòng: Gmail chế độ tối
   tự đảo màu những mảng sáng thuần CSS, ảnh thì không bị đảo.

Ba loại chân thư, chọn theo NGƯỜI NHẬN chứ không theo loại chứng từ
--------------------------------------------------------------------
  khach      khách mua bánh: địa chỉ các quầy, hotline, web đặt bánh
  ncc        nhà cung cấp, đối tác: tên pháp nhân, mã số thuế, địa chỉ trụ sở
  nhan_vien  người trong công ty: chỗ hỏi khi app có vấn đề
  noi_bo     thư máy tự bắn cho kế toán, quản lý: nói rõ là thư tự động

Phần THUẦN của tệp không chạm Frappe nên kiểm thử và xem trước được trên
máy CI tay không. Chỉ `goc_anh()` và `_cac_quay()` hỏi hệ, và đều có
phương án lùi.
"""

import re
from html import escape as _h

from vagabond import thu_banner as _bn

# Bo mau. Cung nguon voi mau in (thuong_hieu.py). Khai lai o day de tep nay
# import duoc ma khong keo theo frappe.
XANH = "#4FDCF2"
MUC = "#1A1A1A"
KEM = "#FAF7F2"
XAM = "#8C857B"
KE = "#D9D2C7"
XANH_DAM = "#05323C"
LIEN_KET = "#0B7C93"
CANH_BAO_NEN = "#FFF6E5"
CANH_BAO_CHU = "#8A4B00"
# Bo mau than thu di cung banner, anh Viet duyet 22/12/2026.
BE = "#F5E6D3"
KE_THU = "#E6DED2"
CHU_PHU = "#666666"
CHU_CHAN = "#333333"

PHONG = _bn.PHONG

TEN_TIEM = "The Vagabond Pâtisserie"
HOTLINE = "0773 122 743"  # số dự phòng khi Cài đặt trống; nơi dùng gọi hotline()
WEB = "thevagabondpatisserie.com"
WEB_DAT_BANH = "thevagabondpatisserie.com"
HO_TRO_APP = "Cần hỗ trợ về app hãy nhắn quản trị hệ thống, 0901 486 556 (Zalo)."

# Anh dung trong thu, nam trong repo de theo phien ban. Duoc phuc vu o
# /assets/vagabond/images/thu/... tren site.
ANH_DAU = "dau.png"          # dai robin egg, logo trang, 1200x400 (hien 600x200)
ANH_LOT_XANH = "lot-xanh.png"  # o mau dac 24x24 de lat nen
ANH_LOT_KEM = "lot-kem.png"
ANH_LOT_BE = "lot-be.png"

CHAN_HOP_LE = ("khach", "ncc", "nhan_vien", "noi_bo")


# ------------------------------------------------------------- phần THUẦN

def tien(v):
	"""1234567 -> 1.234.567. THUẦN."""
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".")
	except Exception:
		return "0"


def h(s):
	"""Thoát HTML. Không dùng frappe.utils.escape_html để tệp này thuần."""
	return _h(str(s if s is not None else ""), quote=True)


def _chu(co=14, mau=MUC, dam=False, giong=1.65, them=""):
	return (
		"font-family:%s;font-size:%spx;line-height:%s;color:%s;"
		"overflow-wrap:anywhere;word-wrap:break-word;word-break:break-word;%s%s"
		% (PHONG, co, giong, mau, "font-weight:bold;" if dam else "", them)
	)


def nhan_hoa(chu, mau=XAM):
	"""Nhãn viết HOA giãn chữ, kiểu tiêu đề của bộ nhận diện. THUẦN."""
	return (
		'<div style="%s">%s</div>'
		% (_chu(11, mau, True, 1.4, "letter-spacing:2px;text-transform:uppercase;"), h(chu))
	)


def doan(noi_dung, cach=14, mau=MUC, co=14):
	"""Một đoạn văn. `noi_dung` là HTML đã thoát sẵn ở chỗ gọi."""
	return '<p style="margin:0 0 %dpx;%s">%s</p>' % (cach, _chu(co, mau), noi_dung)


def o_kem(noi_dung, goc_anh=""):
	"""Ô kem cho khối thông tin cần nhìn ra ngay."""
	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%%" '
		'style="width:100%%;table-layout:fixed;margin:6px 0 14px"><tr>'
		'<td background="%s" bgcolor="%s" style="padding:14px 16px;%s">%s</td>'
		"</tr></table>"
	) % (_anh(goc_anh, ANH_LOT_BE), BE, _chu(14, MUC, False, 1.7), noi_dung)


def o_canh_bao(noi_dung):
	"""Ô vàng nhạt cho lời dặn quan trọng (tiền, hạn chót)."""
	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%%" '
		'style="width:100%%;table-layout:fixed;margin:6px 0 14px"><tr>'
		'<td bgcolor="%s" style="padding:12px 16px;border:1px solid #F3D9A4;%s">%s</td>'
		"</tr></table>"
	) % (CANH_BAO_NEN, _chu(13.5, CANH_BAO_CHU, False, 1.65), noi_dung)


def cap(cac_cap):
	"""Danh sách nhãn - giá trị xếp hai cột. cac_cap: [(nhan, gia_tri_html)]."""
	dong = "".join(
		'<tr><td valign="top" style="width:38%%;padding:9px 14px 9px 0;border-bottom:1px solid %s;%s">%s</td>'
		'<td valign="top" style="padding:9px 0;border-bottom:1px solid %s;%s">%s</td></tr>'
		% (KE_THU, _chu(14, CHU_PHU, False, 1.5), h(n), KE_THU, _chu(14, MUC, True, 1.5), g)
		for n, g in cac_cap
	)
	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
		'width="100%%" style="width:100%%;table-layout:fixed;border-collapse:collapse;border-top:1px solid %s;margin:4px 0 18px">%s</table>' % (KE_THU, dong)
	)


def _le_o(i, so_cot):
	"""Lề trong của ô: hai mép bảng thẳng hàng với đoạn chữ."""
	return "%s 9px %s" % ("0" if i >= so_cot - 1 else "6px", "0" if i == 0 else "6px")


def bang(cot, dong, tong=None, goc_anh=""):
	"""Bảng số liệu. cot: [(nhan, 'left'|'right')]; dong: [[html,...]];
	tong: (nhan, gia_tri_html) in đậm ở cuối. Kẻ mực trên đầu, kẻ mảnh từng dòng."""
	dau = "".join(
		'<td valign="bottom" style="padding:9px %s;border-bottom:1px solid %s;text-align:%s;%s">%s</td>'
		% (_le_o(i, len(cot)), KE_THU, can, _chu(13, CHU_PHU, False, 1.4), h(n))
		for i, (n, can) in enumerate(cot)
	)
	than = ""
	for r in dong:
		than += "<tr>" + "".join(
			'<td valign="top" style="padding:9px %s;border-bottom:1px solid %s;text-align:%s;%s">%s</td>'
			% (_le_o(i, len(cot)), KE_THU, cot[i][1] if i < len(cot) else "left", _chu(14, MUC, False, 1.5), o)
			for i, o in enumerate(r)
		) + "</tr>"
	chan = ""
	if tong:
		chan = (
			'<tr><td colspan="%d" style="padding:9px 6px 9px 0;border-bottom:1px solid %s;%s">%s</td>'
			'<td style="padding:9px 0 9px 6px;border-bottom:1px solid %s;text-align:right;%s">%s</td></tr>'
			% (max(1, len(cot) - 1), KE_THU, _chu(14, MUC, True, 1.5), h(tong[0]),
			   KE_THU, _chu(14, MUC, True, 1.5), tong[1])
		)
	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%%" '
		'style="width:100%%;table-layout:fixed;border-collapse:collapse;border-top:1px solid %s;margin:4px 0 18px"><tr>%s</tr>%s%s</table>'
		% (MUC, dau, than, chan)
	)


def nut(dia_chi, chu, phu=False, goc_anh=""):
	"""Nút góc vuông canh trái. Chính: nền mực chữ trắng. Phụ: nền trắng viền mực.

	`goc_anh` giữ lại cho các chỗ gọi cũ; nút không còn lót ảnh."""
	if phu:
		nen, mau = "#FFFFFF", MUC
	else:
		nen, mau = MUC, "#FFFFFF"
	return (
		'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="max-width:100%%;margin:4px 0 18px">'
		'<tr><td align="center" bgcolor="%s" style="border:1px solid %s">'
		'<a href="%s" target="_blank" style="display:block;padding:14px 24px;'
		'%s;text-decoration:none">%s</a>'
		"</td></tr></table>"
	) % (nen, MUC, h(dia_chi), _chu(15, mau, True, 1.3), h(chu))


def chu_ky(ten, chuc_vu="", lien_he=""):
	"""Khối chữ ký người gửi thật (báo giá, hợp đồng). Không ký tên tiệm ở đây,
	tên tiệm nằm ở chân thư rồi."""
	dong = ['<b style="color:%s">%s</b>' % (MUC, h(ten))]
	if chuc_vu:
		dong.append(h(chuc_vu))
	if lien_he:
		dong.append(h(lien_he))
	return '<p style="margin:18px 0 0;%s">Trân trọng,<br>%s</p>' % (_chu(14, MUC), "<br>".join(dong))


def hotline():
	"""Số hotline cho khách, MỘT nguồn: ô Số điện thoại ở thẻ Liên hệ của Biên tập web
	(Vagabond Settings.web_dien_thoai). Ô trống hay chưa đọc được thì dùng HOTLINE.

	Anh Việt 01/01/2027: bỏ số tổng đài cũ. Trước đó số nằm cứng ở chân thư, tin tuyển dụng
	và dữ liệu cho Google, nên đổi trên web rồi mà ba chỗ này vẫn báo số đã bỏ."""
	try:
		from vagabond.lib import cfg_o
		v = cfg_o("web_dien_thoai")
	except Exception:
		return HOTLINE
	v = v.strip() if isinstance(v, str) else ""
	return v if 8 <= len(re.sub(r"[^0-9]", "", v)) <= 12 else HOTLINE


def hotline_quoc_te():
	"""Hotline dạng +84773122743 cho dữ liệu có cấu trúc gửi Google. Số 1900, 1800 giữ nguyên."""
	so = re.sub(r"[^0-9]", "", hotline())
	if so.startswith("84") and len(so) >= 11:
		return "+" + so
	return "+84" + so[1:] if so.startswith("0") else so


def _anh(goc, ten):
	return (goc or "") + "/assets/vagabond/images/thu/" + ten


def _chan(loai, goc_anh, cac_quay):
	"""Chân thư theo người nhận. THUẦN: cac_quay truyền vào từ ngoài."""
	if loai not in CHAN_HOP_LE:
		loai = "khach"
	dong = []
	if loai == "khach":
		dong.append("<b>%s</b>" % TEN_TIEM)
		for q in cac_quay or []:
			dong.append(h(q))
		dong.append("Hotline %s &middot; %s" % (h(hotline()), h(WEB)))
		dong.append("Đặt bánh online: %s" % h(WEB_DAT_BANH))
	elif loai == "ncc":
		dong.append("<b>CÔNG TY TNHH PATISSERIE VAGABOND</b>")
		dong.append("Mã số thuế 0318561568 &middot; 9 Trần Cao Vân, Phường Sài Gòn, TP.HCM")
		dong.append(h(WEB))
	elif loai == "nhan_vien":
		dong.append("<b>%s</b> &middot; app quản lý nội bộ" % TEN_TIEM)
		dong.append(h(HO_TRO_APP))
	else:
		dong.append("<b>%s</b> &middot; thư tự động từ hệ thống vận hành" % TEN_TIEM)
		dong.append("Việc xử lý làm trong app. Không cần trả lời thư này.")
	return (
		'<tr><td background="%s" bgcolor="%s" style="padding:18px 32px 22px;%s">%s</td></tr>'
	) % (_anh(goc_anh, ANH_LOT_BE), BE, _chu(12, CHU_CHAN, False, 1.75), "<br>".join(dong))


def _dau_thu(tieu_de, nhan, goc_anh, banner):
	"""Phần trên thân thư. Có banner thì banner nói thay tiêu đề lớn; tiêu đề
	vẫn nằm trong thư ở dạng dòng xem trước của hộp thư, không hiện trên thân."""
	if banner:
		return (
			'<tr><td bgcolor="%s">%s</td></tr>'
			'<tr><td style="padding:14px 32px 0;font-size:0;line-height:0">'
			'<div style="display:none;max-height:0;overflow:hidden;mso-hide:all">%s</div></td></tr>'
		) % (_bn.mau(banner)[0], _bn.anh(banner, goc_anh), h(tieu_de))
	return (
		'<tr><td background="%s" bgcolor="%s"><img src="%s" width="600" height="200" '
		'alt="%s" style="display:block;width:100%%;max-width:600px;height:auto;border:0"></td></tr>'
		'<tr><td style="padding:26px 32px 0">%s<div style="%s">%s</div>'
		'<div style="width:36px;height:3px;background:%s;margin:12px 0 4px;font-size:0;line-height:0">&nbsp;</div>'
		"</td></tr>"
	) % (
		_anh(goc_anh, ANH_LOT_XANH), XANH, _anh(goc_anh, ANH_DAU), TEN_TIEM,
		nhan_hoa(nhan) if nhan else "", _chu(21, MUC, True, 1.3, "margin-top:%dpx;" % (6 if nhan else 0)),
		h(tieu_de), XANH,
	)


def khung_thuan(tieu_de, than, nut_html="", chan="khach", nhan="", goc_anh="", cac_quay=None, banner=""):
	"""Dựng cả lá thư. THUẦN, không chạm Frappe.

	banner  : mã trong thu_banner.BANNER. Thư gửi thật BẮT BUỘC có.
	tieu_de : có banner thì là dòng xem trước, không thì là tiêu đề lớn
	than    : HTML thân thư, đã thoát ở chỗ gọi
	nut_html: kết quả của nut(), để trống nếu không có nút
	chan    : một trong CHAN_HOP_LE
	nhan    : nhãn nhỏ viết HOA phía trên tiêu đề (vd "Báo giá", "Thư nội bộ")
	"""
	return (
		'<div style="margin:0;padding:0;background:%(kem)s">'
		'<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" border="0" '
		'bgcolor="%(kem)s"><tr><td align="center" style="padding:20px 8px">'
		'<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->'
		'<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" border="0" '
		'style="width:100%%;max-width:600px;table-layout:fixed;background:#FFFFFF;border:1px solid %(ke)s">'
		"%(dau)s"
		'<tr><td style="padding:14px 32px 6px;%(than_css)s">%(than)s</td></tr>'
		"%(nut)s"
		"%(chan)s"
		"</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></div>"
	) % {
		"kem": KEM, "ke": KE,
		"dau": _dau_thu(tieu_de, nhan, goc_anh, banner),
		"than_css": _chu(14, MUC),
		"than": than,
		"nut": ('<tr><td style="padding:8px 32px 16px">%s</td></tr>' % nut_html) if nut_html
			else '<tr><td style="padding:0 32px 20px"></td></tr>',
		"chan": _chan(chan, goc_anh, cac_quay),
	}


# ------------------------------------------------------------- chạm hệ

def goc_anh():
	"""Địa chỉ gốc để lấy ảnh: tên miền app nếu đã khai, không thì tên miền site."""
	try:
		from vagabond.nhan_su import link_app

		return link_app()
	except Exception:
		try:
			import frappe
			from frappe.utils import get_url

			return get_url().rstrip("/")
		except Exception:
			return ""


def _cac_quay():
	"""Địa chỉ các quầy đang bật, đọc từ cấu hình điểm bán. Hỏng thì lùi về
	hai địa chỉ cố định để chân thư không bao giờ trống."""
	try:
		from vagabond import diem_ban

		ra = []
		for d in diem_ban.ds(chi_bat=True):
			if not d.get("quay"):
				continue
			dc = d.get("dia_chi") or d.get("phu") or ""
			if dc:
				ra.append("%s: %s" % (d.get("ten_ngan") or d.get("ten"), dc))
		if ra:
			return ra
	except Exception:
		pass
	return ["District 1: 9 Trần Cao Vân, Quận 1", "NVHTN: 21 Phạm Ngọc Thạch, Quận 3"]


def khung(tieu_de, than, nut_html="", chan="khach", nhan="", banner=""):
	"""Cửa dùng thật: tự điền địa chỉ ảnh và danh sách quầy."""
	return khung_thuan(
		tieu_de, than, nut_html=nut_html, chan=chan, nhan=nhan,
		goc_anh=goc_anh(), cac_quay=_cac_quay() if chan == "khach" else None, banner=banner,
	)


# ---------------------------------------------------------- gửi thư mẫu

# Anh Việt 03/09/2026: *"Em gửi thử tất cả các email em đã fix đến email anh
# là thevagabondbakery@gmail.com nhé"*.
#
# Soi thư trên trình duyệt không thay được việc mở nó trong hộp thư thật:
# Gmail cắt thẻ style, đảo màu ở chế độ tối, và bóp bảng lại trên điện thoại.
# Nên phải có một cửa bấm là gửi cả bộ đi, dùng đúng khuôn đang chạy chứ
# không phải một bản chép tay.
#
# Cửa này KHÔNG chạm vào dữ liệu thật: nó dựng nội dung mẫu, không đọc đơn
# nào, không đổi trạng thái gì. Chỉ gửi được cho một địa chỉ mỗi lần và có
# chữ THƯ MẪU trên tiêu đề, để không ai nhầm nó là thư thật của tiệm.

MAU_THU = (
	("bao_gia", "Báo giá gửi khách", "khach"),
	("hop_dong", "Hợp đồng gửi khách", "khach"),
	("da_nhan_tien", "Xác nhận đã nhận tiền", "khach"),
	("xuat_hoa_don", "Tiếp nhận yêu cầu xuất hoá đơn", "khach"),
	("khuyen_mai", "Mã ưu đãi gửi khách", "khach"),
	("bao_ncc", "Báo đã thanh toán cho nhà cung cấp", "ncc"),
	("moi_tai_khoan", "Thư mời tạo tài khoản nhân viên", "nhan_vien"),
	("phan_cong_giao", "Phân công đơn giao hàng", "nhan_vien"),
	("hoan_tien", "Báo kế toán có phiếu hoàn tiền", "nhan_vien"),
	("canh_bao", "Cảnh báo hệ thống", "noi_bo"),
	("cuoi_ngay", "Chốt cuối ngày", "noi_bo"),
	("hddt_sot", "Hoá đơn điện tử còn sót", "noi_bo"),
	("minvoice", "Chuông m-invoice", "noi_bo"),
	("diem_han", "Nhắc điểm hẹn", "noi_bo"),
	("don_mua", "Đơn mua hàng gửi nhà cung cấp", "ncc"),
	("xin_bao_gia", "Yêu cầu báo giá gửi nhà cung cấp", "ncc"),
	("doi_chieu", "Đối chiếu công nợ gửi nhà cung cấp", "ncc"),
	("vao_cong_ncc", "Mã đăng nhập Cổng nhà cung cấp", "ncc"),
	("phieu_thanh_toan", "Phiếu thanh toán hợp đồng", "khach"),
	("dat_ban", "Đặt bàn thành công", "khach"),
	("dat_ban_hen_lai", "Đặt bàn hẹn dịp khác", "khach"),
	("onboard", "Onboard nhân sự mới", "ncc"),
	("thu_viec", "Kết quả thử việc", "ncc"),
	("tinh_luong", "Dữ liệu tính lương", "ncc"),
	("ban_giao", "Bàn giao tài sản", "ncc"),
	("moi_vao_app", "Lời mời vào app", "nhan_vien"),
	("ho_so", "Hồ sơ nhân sự", "nhan_vien"),
	("dat_lai_mk", "Đặt lại mật khẩu", "nhan_vien"),
)

# Thư mẫu nào mang banner nào; không khai thì là Thông báo nội bộ.
BANNER_MAU = {
	"bao_gia": "bang_bao_gia", "hop_dong": "hop_dong", "da_nhan_tien": "da_nhan_thanh_toan",
	"xuat_hoa_don": "hoa_don_dien_tu", "khuyen_mai": "ma_uu_dai", "bao_ncc": "thanh_toan_cong_no",
	"moi_tai_khoan": "tai_khoan_san_sang", "don_mua": "don_mua_hang", "xin_bao_gia": "yeu_cau_bao_gia", "doi_chieu": "doi_chieu_cong_no", "vao_cong_ncc": "dang_nhap_cong_ncc",
	"phieu_thanh_toan": "phieu_thanh_toan", "dat_ban": "dat_ban_thanh_cong", "dat_ban_hen_lai": "dat_ban_hen_lai",
	"onboard": "onboard_nhan_su", "thu_viec": "ket_qua_thu_viec", "tinh_luong": "du_lieu_tinh_luong",
	"ban_giao": "ban_giao_tai_san", "moi_vao_app": "loi_moi_vao_app", "ho_so": "ho_so_nhan_su",
	"dat_lai_mk": "dat_lai_mat_khau",
}

# Ruột các thư mẫu thêm ở v952: (đoạn mở, các dòng thông tin). Toàn dữ liệu giả.
_RUOT_MAU = {
	"don_mua": ("Kính gửi <b>Công ty Nguyên liệu Mẫu</b>, The Vagabond Pâtisserie gửi quý công ty đơn mua hàng dưới đây.",
		[("Mặt hàng", "Bơ lạt khối, 20 kg"), ("Giao tới", "Kho 9 Trần Cao Vân"), ("Ngày cần hàng", "26/12/2026")]),
	"xin_bao_gia": ("Kính gửi <b>Công ty Bao bì Mẫu</b>, The Vagabond Pâtisserie mong nhận được báo giá của quý công ty.",
		[("Mặt hàng", "Hộp giấy đựng bánh"), ("Số lượng dự kiến", "2.000 hộp mỗi tháng")]),
	"doi_chieu": ("Kính gửi <b>Công ty Nguyên liệu Mẫu</b>, The Vagabond Pâtisserie gửi quý công ty biên bản đối chiếu công nợ.",
		[("Số dư đầu kỳ", "0 đ"), ("Phát sinh trong kỳ", "12.500.000 đ"), ("Đã thanh toán", "9.000.000 đ"), ("Còn lại đến 31/12/2026", "3.500.000 đ")]),
	"vao_cong_ncc": ("Kính gửi <b>Công ty Nguyên liệu Mẫu</b>, đây là mã đăng nhập Cổng nhà cung cấp của The Vagabond Pâtisserie.",
		[("Mã đăng nhập", "123456")]),
	"phieu_thanh_toan": ("The Vagabond Pâtisserie gửi Quý khách phiếu thanh toán. Mã QR nằm trong tệp PDF đính kèm.",
		[("Số tiền", "6.250.000 đ"), ("Hạn thanh toán", "28/12/2026")]),
	"dat_ban": ("Cảm ơn Quý khách đã chọn The Vagabond Pâtisserie. The Vagabond đã giữ bàn cho Quý khách.",
		[("Ngày", "Thứ Năm, 24/12/2026"), ("Giờ đến", "15:30"), ("Số khách", "4 khách")]),
	"dat_ban_hen_lai": ("Rất tiếc, lần này The Vagabond chưa giữ được bàn cho Quý khách.",
		[("Ngày", "Thứ Năm, 24/12/2026"), ("Lý do", "Khung giờ đã kín bàn")]),
	"onboard": ("Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie gửi thông tin nhân viên mới.",
		[("Họ tên", "Nguyễn Văn Mẫu"), ("Ngày bắt đầu", "02/01/2027")]),
	"thu_viec": ("Kính gửi Phòng Nhân sự, quản lý đã đánh giá xong thời gian thử việc.",
		[("Họ tên", "Nguyễn Văn Mẫu"), ("Kết quả", "Đạt")]),
	"tinh_luong": ("Kính gửi Phòng Nhân sự, dữ liệu tính lương nằm trong tệp Excel đính kèm.",
		[("Kỳ lương", "Tháng 12/2026")]),
	"ban_giao": ("Nguyễn Văn Mẫu đã bấm Nhận tài sản trên ứng dụng. Biên bản đính kèm thư này.",
		[("Tài sản", "Máy tính bảng tại quầy"), ("Giá trị", "8.000.000 đ")]),
	"moi_vao_app": ("The Vagabond Pâtisserie mời bạn dùng app nhân viên của công ty.",
		[("Bộ phận", "Quầy District 1")]),
	"ho_so": ("Chào mừng bạn về làm việc. Việc đầu tiên là hoàn thiện hồ sơ nhân sự trên app.",
		[("Cần chuẩn bị", "Căn cước, tài khoản nhận lương")]),
	"dat_lai_mk": ("Có yêu cầu đặt lại mật khẩu cho tài khoản của bạn. Không phải bạn yêu cầu thì bỏ qua email này.",
		[("Tài khoản", "nhanvien@vidu.vn")]),
}


def _than_mau(ma):
	"""Ruột thư mẫu cho từng loại. THUẦN, không chạm Frappe."""
	if ma in _RUOT_MAU:
		mo, dong = _RUOT_MAU[ma]
		return doan(mo) + cap(dong)
	if ma == "bao_gia":
		return (
			doan("Cảm ơn Quý khách đã quan tâm tới The Vagabond Pâtisserie. "
				"Dưới đây là báo giá cho đơn bánh Quý khách hỏi.")
			+ cap([
				("Số báo giá", "BG-2026-00128"),
				("Ngày lập", "03/09/2026"),
				("Hiệu lực đến", "17/09/2026"),
				("Tổng tiền", tien(4850000) + " đ"),
			])
			+ chu_ky("Nhân viên kinh doanh", "The Vagabond Pâtisserie")
		)
	if ma == "hop_dong":
		return (
			doan("Kính gửi Quý khách, hợp đồng đặt bánh đã soạn xong, "
				"Quý khách vui lòng xem tệp đính kèm.")
			+ cap([("Số hợp đồng", "HD-2026-00041"), ("Giá trị", tien(12500000) + " đ")])
		)
	if ma == "da_nhan_tien":
		return (
			doan("The Vagabond xác nhận đã nhận được khoản thanh toán của Quý khách. Cảm ơn Quý khách.")
			+ bang(
				[("Nội dung", "left"), ("Số tiền", "right")],
				[["Đơn bánh 28/08", tien(3200000)], ["Đơn bánh 01/09", tien(1650000)]],
				tong=("Tổng đã nhận", tien(4850000)),
			)
		)
	if ma == "xuat_hoa_don":
		return (
			doan("The Vagabond đã nhận được yêu cầu xuất hoá đơn của Quý khách. "
				"Hoá đơn điện tử sẽ gửi về địa chỉ thư này trong ngày.")
			+ cap([("Số bill", "HDB-26-09-00120"), ("Mã số thuế", "0316xxxxxx")])
		)
	if ma == "khuyen_mai":
		return (
			doan("The Vagabond gửi Quý khách mã ưu đãi cho lần đặt bánh sắp tới.")
			+ o_kem('<div style="font-size:26px;font-weight:800;letter-spacing:3px">VGB0925</div>')
			+ doan("Mã dùng đến hết 30/09/2026.")
		)
	if ma == "bao_ncc":
		return (
			doan("Kính gửi quý nhà cung cấp, The Vagabond Pâtisserie đã chuyển khoản "
				"thanh toán cho các hoá đơn dưới đây.")
			+ bang(
				[("Hoá đơn", "left"), ("Số tiền", "right")],
				[["HDM-2026-00512", tien(5054400)], ["HDM-2026-00530", tien(1575000)]],
				tong=("Tổng chuyển", tien(6629400)),
			)
		)
	if ma == "moi_tai_khoan":
		return (
			doan("Chào bạn, tiệm đã tạo tài khoản để bạn vào app làm việc. "
				"Bấm nút bên dưới để đặt mật khẩu lần đầu.")
			+ cap([("Tài khoản", "nhanvien@thevagabondpatisserie.com"), ("Bộ phận", "Quầy District 1")])
		)
	if ma == "phan_cong_giao":
		return (
			doan("Bạn vừa được phân công một đơn giao hàng.")
			+ cap([
				("Mã vận đơn", "VD-2026-00877"),
				("Người nhận", "Chị Lan"),
				("Thời gian giao", "03/09/2026 15:30"),
				("Thu hộ", tien(850000) + " đ"),
			])
		)
	if ma == "hoan_tien":
		return (
			doan("Có một phiếu hoàn tiền vừa được lập, cần kế toán kiểm và chi.")
			+ cap([("Số phiếu", "HT-26-09-0021"), ("Số tiền", tien(320000) + " đ")])
			+ o_canh_bao("Phiếu quá 48 giờ chưa chi thì khách sẽ hỏi lại quầy.")
		)
	if ma == "canh_bao":
		return (
			doan("Máy phát hiện một việc cần người xem ngay.")
			+ o_canh_bao("Hàng đợi thư đang kẹt 12 thư chưa gửi được.")
		)
	if ma == "cuoi_ngay":
		return (
			doan("Chốt cuối ngày 03/09/2026.")
			+ bang(
				[("Mục", "left"), ("Số", "right")],
				[["Đơn treo chưa ghi sổ", "3"], ["Hoá đơn điện tử còn sót", "1"]],
			)
		)
	if ma == "hddt_sot":
		return (
			doan("Còn hoá đơn điện tử chưa phát hành cho các bill dưới đây.")
			+ bang([("Bill", "left"), ("Ngày", "right")], [["HDB-26-09-00088", "02/09/2026"]])
		)
	if ma == "minvoice":
		return (
			doan("Nhịp kiểm m-invoice vừa chạy xong.")
			+ cap([("Chứng từ đã đối chiếu", "95"), ("Lệch", "0")])
		)
	return (
		doan("Nhắc việc theo điểm hẹn đã đặt.")
		+ cap([("Việc", "Gọi lại khách đặt tiệc"), ("Hạn", "04/09/2026")])
	)


def _nut_mau(ma):
	if ma == "bao_gia":
		return nut("https://thevagabondpatisserie.com", "Xem báo giá", goc_anh=goc_anh())
	if ma == "moi_tai_khoan":
		return nut("https://thevagabondpatisserie.com", "Đặt mật khẩu", goc_anh=goc_anh())
	if ma == "xuat_hoa_don":
		return nut("https://thevagabondpatisserie.com", "Xem yêu cầu", goc_anh=goc_anh())
	return ""


def dung_thu_mau(ma, nhan_phu=""):
	"""Dựng MỘT thư mẫu, trả về (tiêu đề, HTML). Không gửi, không chạm dữ liệu."""
	loai = dict((k, (t, c)) for k, t, c in MAU_THU)
	if ma not in loai:
		raise ValueError("Không có thư mẫu tên %s." % ma)
	ten, chan = loai[ma]
	return ten, khung(ten, _than_mau(ma), nut_html=_nut_mau(ma), chan=chan, nhan=nhan_phu,
		banner=BANNER_MAU.get(ma, "thong_bao_noi_bo"))


def _quyen_gui_mau():
	import frappe

	if not (set(frappe.get_roles()) & {"System Manager", "Accounts Manager"}):
		frappe.throw("Chỉ quản trị hệ thống mới gửi được bộ thư mẫu.")


# Cửa mở ra ngoài nằm ở `gui_thu.gui_bo_thu_mau`, KHÔNG đặt ở đây: tệp này
# cố ý không import Frappe ở tầng mô đun để bộ kiểm thử tầng khung dựng được
# thư mà không cần site. Gắn cửa ngõ vào đây là kéo Frappe lên
# đầu tệp và làm chết cả bộ kiểm đó.
def gui_thu_mau(email=None, chi_mot=None):
	"""Gửi cả bộ thư mẫu tới MỘT địa chỉ, để soi trên hộp thư thật.

	Không đọc đơn nào, không đổi trạng thái gì, không gửi cho khách. Tiêu đề
	luôn mang chữ THƯ MẪU.
	"""
	import frappe

	_quyen_gui_mau()
	email = (email or "").strip()
	if not email or "@" not in email:
		frappe.throw("Chưa điền địa chỉ thư để gửi bộ thư mẫu.")

	da_gui, hong = [], []
	for ma, ten, _chan_loai in MAU_THU:
		if chi_mot and ma != chi_mot:
			continue
		try:
			tieu_de, html = dung_thu_mau(ma, nhan_phu="Thư mẫu")
			frappe.sendmail(
				recipients=[email],
				subject="[THƯ MẪU] %s" % tieu_de,
				message=html,
				now=True,
			)
			da_gui.append(ma)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "thu_khung: gui thu mau %s loi" % ma)
			hong.append(ma)
	return {"da_gui": da_gui, "hong": hong, "email": email}
