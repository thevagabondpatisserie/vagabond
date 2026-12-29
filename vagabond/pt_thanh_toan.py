"""Phuong thuc thanh toan - mot noi khai duy nhat (anh Viet 12/08/2026).

Truoc day mot phuong thuc phai khai o SAU cho khac nhau trong ban_hang.py:
PT_THAM_CHIEU (logo, nhan o nhap, vi du, mau kiem), PT_QUAY (hien o man
quay), PT_PANCAKE (hien cho don online), PT_CHUA_VE_TIEN va PT_VE_SAU
(tien chua nam trong ket), PTTT_MINVOICE (ma gui sang co quan thue).

Them mot may ca the moi la phai sua ca sau cho. Quen mot cho thi khong ai
bao loi ngay - no lam lech so cua man chot ca, hoac to hoa don dien tu gui
sai ma hinh thuc thanh toan, den luc doi soat moi lo ra.

Nay gom ve mot noi, cat trong Vagabond Settings duoi dang JSON. An toan
khi deploy: chua ai luu gi thi doc ra MAC_DINH - dung y nguyen sau danh
sach cu.
"""

import json

import frappe
from frappe.utils import cint

from vagabond.lib import cfg, cfg_o
from vagabond.pt_ck import DS_CK, STK_SHINHAN, TEN_CK, TEN_CK_SHINHAN

TRUONG = "vgb_pt_thanh_toan_ds"

# Tien ve luc nao. Anh huong man Chot ca: tien "ngay" phai nam trong ket,
# hai loai kia tach ra dong rieng de thu ngan khong bi lech khi dem tien.
TIEN_NGAY = "ngay"      # tien vao ngay: tien mat, the, chuyen khoan
TIEN_VE_SAU = "sau"     # ben thu ba giu roi tra sau: Grab Dine-Out
TIEN_CONG_NO = "cong_no"  # khach no, phai di doi
# Tien KHONG BAO GIO ve: hang tang khong thu tien (anh Viet 31/08/2026).
#
# Khac han TIEN_CONG_NO. Cong no la tien SE ve, chi la chua ve; xep hang
# tang vao do thi man Cong no phai thu di doi mot mon qua, va so cong no
# phong len bang dung so tiem da tang. Khac ca TIEN_VE_SAU vi khong co ben
# thu ba nao giu gi ca.
TIEN_KHONG_THU = "khong_thu"
# Tiền ĐÃ VỀ RỒI, nhưng về ở một NGÀY KHÁC (anh Việt 05/09/2026).
#
# Sinh ra từ luồng đặt bánh ổ tại cửa hàng: khách trả trước toàn bộ vào
# ngày đặt, hoá đơn VAT xuất vào ngày giao. Nghĩa là ngày giao có một tờ
# hoá đơn đủ giá trị mà không một đồng nào vào két.
#
# Khác cả ba loại trên, và không được nhét bừa vào loại nào:
#   - Không phải TIEN_NGAY: ngày giao không có đồng nào vào két, để nguyên
#     thì chốt ca đòi thu ngân một khoản tiền không tồn tại.
#   - Không phải TIEN_CONG_NO: khách không nợ gì cả, đã trả đủ từ trước.
#     Xếp vào đây thì màn Công nợ phải đi đòi một khoản đã thu rồi.
#   - Không phải TIEN_VE_SAU: không có bên thứ ba nào đang giữ tiền.
#   - Không phải TIEN_KHONG_THU: có thu tiền thật, chỉ là thu hôm khác.
#
# Tiền của nó đã được đếm MỘT lần rồi, ở ca của ngày thu. Xem
# ca_quay._doanh_thu_he_thong.
TIEN_NGAY_KHAC = "ngay_khac"

from vagabond.vai_cua_hang import VAI_QLCH

QUYEN_SUA = {"System Manager", "Accounts Manager", "Sales Manager", VAI_QLCH}

# Ma hinh thuc thanh toan m-invoice nhan. Go bay mot ma la ca lo hoa don
# dien tu bi tra ve, ma loi thi hien ra tan ben co quan thue chu khong hien
# tren man cua minh.
MA_THUE = ("", "TM", "CK", "TM/CK")

# Ten phuong thuc bi CHOT CUNG vi con cho khac trong phan mem goi thang ten
# nay ra so sanh. Doi ten o day thi cho kia im lang hong, khong bao loi.
TEN_KHOA = {
	TEN_CK: "đối soát SePay dò theo đúng tên này",
	# v678: tài khoản Shinhan. Đối soát SePay và tài khoản hạch toán 11212 dò
	# theo đúng tên này (pt_ck.DS_CK).
	TEN_CK_SHINHAN: "đối soát SePay và tài khoản Shinhan dò theo đúng tên này",
	"Công nợ": "phân hệ Công nợ phải thu lọc hoá đơn theo đúng tên này",
	"Hàng tặng": "luồng duyệt đơn tặng của giám đốc dò theo đúng tên này",
	"Số dư trả trước": "luồng cấn số dư khách trả trước dò theo đúng tên này",
}

# Giu DUNG mau cu ben ban_hang.py: bill ca the in ca "So tham chieu" toan
# so lan "Ma chuan chi" chu va so, sales go cai nao ngan hon cung duoc.
MAU_BILL = r"^[A-Z0-9]{4,20}$"
LOI_BILL = (
	"Nhập Số tham chiếu (chỉ chữ số, ví dụ 249853) hoặc Mã chuẩn chi "
	"(chữ và số, ví dụ F62221) in trên bill cà thẻ."
)

# MA CHUAN CHI SHINHAN: DUNG SAU KY TU, KHONG HON KHONG KEM.
#
# Anh Viet 26/08/2026: *"cot ma chuan chi em nhin kia de cau hinh lai cho dung
# ben man tinh tien de goi y cac ban nhap cho dung. No la day ngan chu khong
# phai day dai."*
#
# Do tren du lieu that, khong doan: 211 ma trong sao ke Shinhan cua chi Dung
# (161 dong trong bang Chi tiet GD cong 50 dong doc tu anh chup ngay 26/08).
# CA 211 MA deu dai dung sau ky tu, chi gom chu HOA va so. 28 ma bat dau bang
# so 0, 14 ma co chua chu cai. Vi du that: 046327, 073684, 00860I, F72162,
# R9CQYH, 9NV4TK, 06783G.
#
# Vi sao phai siet lai. Mau cu nhan tu 4 den 20 ky tu, nen no nhan luon "So
# tham chieu" dai 12 chu so in cung tren to bill. So tham chieu KHONG co
# trong sao ke Shinhan, go no vao thi doi soat khong bao gio khop. Tren site
# that dang co dung mot ca nhu vay: mot don ghi 710632159044.
#
# CAI BAY SO 0 DUNG DAU. 28 tren 211 ma bat dau bang so 0. Ai chep ma qua
# Excel hay Google Sheet ma khong de dinh dang chu thi 046327 thanh 46327,
# mat so 0 dau va vinh vien khong khop lai duoc. Cau bao loi phai nhac dieu
# nay, vi day la loi im lang nhat trong ca phan doi soat the.
MAU_SHINHAN = r"^[A-Z0-9]{6}$"
LOI_SHINHAN = (
	"Mã chuẩn chi ShinhanBank luôn dài đúng 6 ký tự, gồm chữ in hoa và số. "
	"Ví dụ 046327, F72162, 9NV4TK. Giữ nguyên số 0 đứng đầu nếu có. "
	"Đừng nhập Số tham chiếu dài 12 chữ số, số đó không có trong sao kê nên "
	"cuối tháng sẽ không đối soát được."
)

# Sau danh sach cu gom lai. Thu tu o day chinh la thu tu hien tren man
# tinh tien.
MAC_DINH = [
	{
		"ten": "Tiền mặt", "lg": "/files/pt-tienmat.png",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY, "minvoice": "TM",
	},
	{
		"ten": "Chuyển khoản", "lg": "/files/pt-mb.png",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"nhan": "Nội dung chuyển khoản (SePay tự khớp, để trống cũng được)",
	},
	{
		# v678 (anh Việt 20/11/2026): khách muốn chuyển vào tài khoản Shinhan
		# công ty. Mã QR và hạch toán theo dòng tài khoản của Hình thức thanh
		# toán này (11212), đối soát SePay như Chuyển khoản. Chỉ ở quầy: đơn
		# Pancake trả theo khoá ví của Pancake, không có Shinhan.
		"ten": TEN_CK_SHINHAN, "lg": "/files/pt-shinhan5.png",
		"quay": 1, "online": 0, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"nhan": "Nội dung chuyển khoản (SePay tự khớp, để trống cũng được)",
	},
	{
		"ten": "Thẻ - Payoo", "lg": "/files/pt-payoo5.png",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Số tham chiếu trên bill cà thẻ Payoo",
		"vd": "249853", "mau": MAU_BILL, "loi": LOI_BILL,
	},
	{
		"ten": "Thẻ - ShinhanBank", "lg": "/files/pt-shinhan5.png",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Mã chuẩn chi 6 ký tự trên bill ShinhanBank",
		"vd": "046327 hoặc F72162", "mau": MAU_SHINHAN, "loi": LOI_SHINHAN,
	},
	{
		"ten": "OnePay", "lg": "/files/pt-onepay.png",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"nhan": "Order Reference của OnePay", "vd": "PL_VAGABOND_260801143012",
	},
	{
		# Khach mua voucher tren app Grab roi den quan an. Grab giu tien cua
		# hoa don do va chuyen ve cho tiem ngay T+1, nen phai tach rieng mot
		# phuong thuc de doi soat - khong duoc lan vao tien mat hay the.
		"ten": "Grab Dine-Out", "lg": "/assets/vagabond/images/pt-grab-dineout.png",
		"quay": 1, "online": 0, "tien_ve": TIEN_VE_SAU, "minvoice": "",
		"bat": 1,
		# Grab bao lai ngay 12/08/2026: ma doi soat cua Dine-Out bat dau bang
		# "GD-". Ma nay hien tren man xac nhan thanh toan trong app cua khach,
		# dong "Order". Cuoi thang doi soat file cua Grab chinh la khop theo
		# ma nay, nen bat go dung dang ngay tu luc chot bill - go sai mot ky
		# tu la thang do phai do tay.
		"nhan": "Mã đơn Grab Dine-Out trên máy khách", "vd": "GD-KKJDUSEH",
		"mau": r"^GD-[A-Z0-9]{4,20}$",
		"loi": "Mã Grab Dine-Out bắt đầu bằng GD- rồi tới chữ và số, ví dụ "
		"GD-KKJDUSEH. Nhờ khách đưa màn hình xác nhận thanh toán, dòng Order.",
	},
	{
		# Khach si (Ravie...) va khach VIP gom nhieu hoa don tra mot lan.
		"ten": "Công nợ", "ic": "📒",
		"quay": 1, "online": 1, "tien_ve": TIEN_CONG_NO, "minvoice": "",
		"nhan": "Tên hoặc mã khách công nợ", "vd": "Ravie",
	},
	{
		# Hang tang khong thu tien (anh Viet 31/08/2026). Hoa don van xuat
		# NGUYEN GIA va nguyen thue suat theo luat hang bieu tang, khach tra
		# 0 dong bang mot but toan gat cong no sang chi phi bieu tang.
		#
		# Khong bat ma tham chieu vi khong co giao dich nao de tham chieu, va
		# khong doi soat vi khong co dong nao ve. Cai thay cho doi soat la
		# GIAM DOC DUYET - xem vagabond/hang_tang.py.
		#
		# minvoice de trong nen `ma_minvoice` tra ve TM/CK, giong Cong no.
		"ten": "Hàng tặng", "ic": "🎁",
		"quay": 1, "online": 1, "tien_ve": TIEN_KHONG_THU, "minvoice": "",
		"nhan": "Ghi chú thêm cho đơn tặng (không bắt buộc)",
	},
	{
		# Khách đặt bánh ổ tại cửa hàng trả trước TOÀN BỘ vào ngày đặt, hoá
		# đơn VAT xuất vào ngày giao (anh Việt chốt 05/09/2026). Tờ hoá đơn
		# ngày giao mang phương thức này.
		#
		# quay: 0, online: 0 - KHÔNG hiện ở màn chọn phương thức, giống hệt
		# bốn phương thức sàn bên dưới. Codex bắt ở PR #197: để hiện ra thì
		# thu ngân chọn nhầm được cho một hoá đơn bán thường, mà nhóm tiền
		# này bị `ca_quay._ngoai_ket` loại khỏi bảng đối soát, nên một khoản
		# tiền THẬT vừa thu sẽ biến mất khỏi số két phải có. Đây là kiểu sai
		# tệ nhất: chọn nhầm một lần là hụt két đúng bằng giá trị đơn mà
		# không dòng nào giải thích. Chỉ luồng đặt bánh mới đặt phương thức
		# này, và đặt bằng máy chứ không bằng tay.
		#
		# bat: 1 - bắt buộc có số phiếu đặt. Không có số phiếu thì không lần
		# ngược ra khoản đã thu ở ngày khác được, và cái cớ để loại tờ này
		# khỏi đối soát cũng không còn.
		#
		# minvoice để trống: tiền thật sự vào bằng tiền mặt hay chuyển khoản
		# ở NGÀY THU, và mã gửi cơ quan thuế lấy theo đường thu đó.
		"ten": "Trả trước", "ic": "🎫",
		"quay": 0, "online": 0, "tien_ve": TIEN_NGAY_KHAC, "minvoice": "",
		"bat": 1, "nhan": "Số phiếu đặt bánh", "vd": "SO-2026-00123",
	},
	{
		# Khách NẠP TRƯỚC một khoản rồi trừ dần qua nhiều đơn (anh Việt duyệt
		# 20/10/2026, v607). Xem vagabond/tra_truoc_khach.py.
		#
		# TIEN_NGAY_KHAC: tiền đã về rồi, ở ngày nạp, và đã được đếm ở ca của
		# ngày nạp. Ngày bán không có đồng nào vào két, nên nhóm này phải rơi
		# khỏi bảng đối soát két, giống hệt "Trả trước" của đặt bánh.
		#
		# Khác "Trả trước" ở chỗ HIỆN ở màn chọn: chọn nó là mở hộp chọn khách
		# và xem số dư, máy kiểm đủ số dư mới cho lưu, và lúc ghi sổ máy cấn
		# đúng vào phiếu nạp của khách đó. Chọn nhầm cho khách không có số dư
		# thì bị chặn ngay, không có đường hụt két im lặng như ca PR #197.
		#
		# minvoice để trống: tiền thật vào bằng đường của ngày nạp.
		"ten": "Số dư trả trước", "ic": "💳",
		"quay": 1, "online": 1, "tien_ve": TIEN_NGAY_KHAC, "minvoice": "",
		"nhan": "Khách đã nạp tiền trước, trừ dần vào số dư",
	},
	# Bon phuong thuc duoi day di theo NGUON DON cua san, khong hien o man
	# chon phuong thuc - nhung van phai khai de con kiem ma don va gui dung
	# ma hinh thuc thanh toan sang co quan thue.
	{
		"ten": "GrabFood", "lg": "/files/pt-grab.png",
		"quay": 0, "online": 0, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Mã đơn GrabFood", "vd": "GF-689",
		"mau": r"^GF-\d{1,10}$",
		"loi": "Mã đơn GrabFood có dạng GF- rồi tới số, ví dụ GF-689.",
	},
	{
		"ten": "BeFood", "lg": "/files/pt-befood.png",
		"quay": 0, "online": 0, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Mã đơn BeFood (8 số)", "vd": "76481763",
		"mau": r"^\d{8}$",
		"loi": "Mã đơn BeFood gồm đúng 8 chữ số, ví dụ 76481763.",
	},
	{
		"ten": "GreenSM Food", "lg": "/files/pt-greensm.png",
		"quay": 0, "online": 0, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Mã đơn GreenSM", "vd": "XSM-3621",
		"mau": r"^XSM-[A-Z0-9]{1,12}$",
		"loi": "Mã đơn GreenSM có dạng XSM- rồi tới mã, ví dụ XSM-3621.",
	},
	{
		"ten": "ShopeeFood", "lg": "/files/pt-shopee4.png",
		"quay": 0, "online": 0, "tien_ve": TIEN_NGAY, "minvoice": "CK",
		"bat": 1, "nhan": "Mã đơn ShopeeFood (4 số)", "vd": "3621",
		"mau": r"^\d{4}$",
		"loi": "Mã đơn ShopeeFood gồm đúng 4 chữ số, ví dụ 3621.",
	},
]


def _chuan(d, i=0):
	ten = str(d.get("ten") or "").strip()
	tv = str(d.get("tien_ve") or TIEN_NGAY).strip()
	if tv not in (TIEN_NGAY, TIEN_VE_SAU, TIEN_CONG_NO, TIEN_KHONG_THU, TIEN_NGAY_KHAC):
		tv = TIEN_NGAY
	lg = str(d.get("lg") or "").strip()
	# Logo phai la tep da tai len site nay. Khong cho tro ra ngoai: man hinh
	# nhan vien ma nap anh tu ten mien la thi vua lo dia chi tiem cho ben do,
	# vua co ngay anh bi doi ma minh khong biet.
	if lg and not lg.startswith("/"):
		lg = ""
	return {
		"ten": ten,
		"lg": lg,
		"ic": str(d.get("ic") or "").strip(),
		"quay": 1 if cint(d.get("quay")) else 0,
		"online": 1 if cint(d.get("online")) else 0,
		# bat = bat buoc nhap ma tham chieu moi cho chot bill
		"bat": 1 if cint(d.get("bat")) else 0,
		"nhan": str(d.get("nhan") or "").strip(),
		"vd": str(d.get("vd") or "").strip(),
		"mau": str(d.get("mau") or "").strip(),
		"loi": str(d.get("loi") or "").strip(),
		"tien_ve": tv,
		"minvoice": str(d.get("minvoice") or "").strip().upper(),
		# Khoa ben Pancake, tuc gia tri `type` trong payment_purchase_histories
		# (vi du "onepay", "mbbank"). Khai o day thay vi go cung trong ma
		# nguon: Pancake them vi moi thi khai mot dong, khong phai deploy.
		"khoa_pancake": str(d.get("khoa_pancake") or "").strip().lower(),
		"dung": 1 if cint(d.get("dung") if d.get("dung") is not None else 1) else 0,
		"thu_tu": cint(d.get("thu_tu") or (i + 1)),
	}


def ds(chi_dung=False, ghi_loi=True):
	"""Toan bo phuong thuc, da chuan hoa va sap theo thu tu."""
	try:
		tho = json.loads((cfg_o(TRUONG) or "").strip() or "[]")
	except Exception:
		if ghi_loi:
			frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: cau hinh hong")
		tho = []
	if not isinstance(tho, list) or not tho:
		tho = MAC_DINH
	ra = [_chuan(d, i) for i, d in enumerate(tho)]
	ra = [d for d in ra if d["ten"]]
	if not ra:
		ra = [_chuan(d, i) for i, d in enumerate(MAC_DINH)]
	ra.sort(key=lambda d: (d["thu_tu"], d["ten"]))
	return [d for d in ra if d["dung"]] if chi_dung else ra


def theo_ten(ten):
	t = str(ten or "").strip()
	for d in ds():
		if d["ten"] == t:
			return d
	return None


def ten_quay():
	"""Phuong thuc hien o man tinh tien tai quay."""
	return [d["ten"] for d in ds(chi_dung=True) if d["quay"]]


def ten_online():
	"""Phuong thuc hien cho don Pancake."""
	return [d["ten"] for d in ds(chi_dung=True) if d["online"]]


def ma_minvoice(ten):
	"""Ma hinh thuc thanh toan gui sang co quan thue."""
	d = theo_ten(ten)
	return (d["minvoice"] if d else "") or "TM/CK"


def chua_ve_tien():
	"""Phuong thuc ma tien CHUA nam trong ket luc chot ca."""
	return [d["ten"] for d in ds() if d["tien_ve"] == TIEN_CONG_NO]


def ve_sau():
	"""Phuong thuc ben thu ba giu tien roi tra sau."""
	return [d["ten"] for d in ds() if d["tien_ve"] == TIEN_VE_SAU]


def thu_ngay_khac():
	"""Phuong thuc ma tien da ve roi, nhung ve o mot ngay khac.

	Man Chot ca phai tach nhom nay ra: ngay giao co hoa don ma khong co
	tien vao ket, de trong bang doi soat thi thu ngan bi doi mot khoan
	tien da nop tu hom truoc.
	"""
	return [d["ten"] for d in ds() if d["tien_ve"] == TIEN_NGAY_KHAC]


def khong_thu():
	"""Phuong thuc KHONG THU TIEN: hang tang.

	Man Chot ca phai tach nhom nay ra khoi tien mat, khong thi thu ngan dem
	tien xong thay thieu dung bang so hang da tang ma khong hieu vi sao.
	"""
	return [d["ten"] for d in ds() if d["tien_ve"] == TIEN_KHONG_THU]


# Anh xa san cho hai kenh dang chay that, dung khi nguoi dung chua kip khai
# o Cai dat. Do tren du lieu that 15/08/2026: 285 giao dich mbbank va 41
# giao dich onepay trong bay ngay.
KHOA_PANCAKE_MAC_DINH = {
	"mbbank": "Chuyển khoản",
	"onepay": "OnePay",
}


def theo_khoa_pancake(khoa):
	"""Ten phuong thuc thanh toan tu khoa `type` cua Pancake.

	Uu tien cai dat nguoi dung khai; chua khai thi dung bang mac dinh; van
	khong ra thi tra rong de noi goi biet la CHUA BIET, chu khong doan bua.
	"""
	k = str(khoa or "").strip().lower()
	if not k:
		return ""
	for d in ds(chi_dung=True):
		if d.get("khoa_pancake") == k:
			return d["ten"]
	ten = KHOA_PANCAKE_MAC_DINH.get(k, "")
	# Ten mac dinh chi dung duoc khi phuong thuc do dang bat o Cai dat.
	return ten if ten in {d["ten"] for d in ds(chi_dung=True)} else ""


def bang_tham_chieu():
	"""Dang bang tra ten -> cau hinh, thay cho PT_THAM_CHIEU cu."""
	return {d["ten"]: d for d in ds()}


# ------------------------------------------------------------------ man app


@frappe.whitelist()
def danh_sach():
	"""Cửa đọc CDPT; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	from vagabond.ban_hang import _kiem_quyen
	ma_o = 'CDPT'
	kiem_doc_o(ma_o, lambda: _kiem_quyen())
	from vagabond.ban_hang import QUYEN_BAN_HANG
	if dang_ap(ma_o) and not bool(QUYEN_BAN_HANG & set(frappe.get_roles())):
		return {"chi_doc": 1, "dong": [{"ten": r["ten"], "tt": "Đang dùng" if r.get("dung") else "Ngừng dùng"}
		    for r in ds(ghi_loi=False)], "an": "mã tham chiếu và cấu hình đối soát. Chỉ người có quyền bán hàng xem được."}
	return _doc_danh_sach()


def _doc_danh_sach():
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	return {
		"pt": ds(),
		"sua_duoc": 1 if QUYEN_SUA & set(frappe.get_roles()) else 0,
		"tien_ve": [
			{"k": TIEN_NGAY, "ten": "Tiền vào ngay"},
			{"k": TIEN_VE_SAU, "ten": "Bên thứ ba giữ, trả sau"},
			{"k": TIEN_CONG_NO, "ten": "Khách nợ, phải đi đòi"},
			{"k": TIEN_KHONG_THU, "ten": "Không thu tiền (hàng tặng)"},
			{"k": TIEN_NGAY_KHAC, "ten": "Đã thu ngày khác (khách trả trước)"},
		],
	}


def _kiem(ra):
	import re

	if not ra:
		frappe.throw("Phải có ít nhất một phương thức thanh toán.")
	da_co = {}
	for d in ra:
		if not d["ten"]:
			frappe.throw("Có phương thức chưa đặt tên.")
		if d["ten"] in da_co:
			frappe.throw("Phương thức \"%s\" bị trùng tên." % d["ten"])
		da_co[d["ten"]] = 1
		if d["minvoice"] not in MA_THUE:
			frappe.throw(
				"Mã gửi cơ quan thuế của \"%s\" phải là TM, CK, TM/CK hoặc để "
				"trống. Ghi \"%s\" là cả lô hoá đơn điện tử bị trả về."
				% (d["ten"], d["minvoice"])
			)
		if d["mau"]:
			try:
				mau = re.compile(d["mau"])
			except Exception:
				frappe.throw(
					"Mẫu kiểm mã của \"%s\" không hợp lệ. Để trống nếu không "
					"muốn kiểm định dạng." % d["ten"]
				)
			# Vi du la cau thu ngan nhin vao ma go theo. Vi du khong khop mau
			# thi nguoi lam dung y hop dong van bi may chan - loi kieu nay
			# khong ai doan ra duoc dang dung o dau.
			vd = (d["vd"] or "").split(" hoặc ")[0].strip()
			if vd and not mau.match(vd):
				frappe.throw(
					"Ví dụ \"%s\" của \"%s\" không khớp chính mẫu kiểm vừa đặt. "
					"Thu ngân gõ đúng như ví dụ vẫn sẽ bị máy chặn." % (vd, d["ten"])
				)
		if d["bat"] and not d["nhan"]:
			frappe.throw(
				"Phương thức \"%s\" bắt buộc nhập mã tham chiếu thì phải ghi "
				"nhãn ô nhập, không thì thu ngân không biết phải gõ gì."
				% d["ten"]
			)
	for ten, vi in TEN_KHOA.items():
		if ten not in da_co:
			frappe.throw(
				"Không bỏ hay đổi tên phương thức \"%s\" được vì %s. Muốn ngừng "
				"dùng thì tắt nó đi." % (ten, vi)
			)
	if not [d for d in ra if d["dung"] and d["quay"]]:
		frappe.throw("Phải còn ít nhất một phương thức dùng được ở màn tính tiền tại quầy.")
	if not [d for d in ra if d["dung"] and d["online"]]:
		frappe.throw("Phải còn ít nhất một phương thức dùng được cho đơn online.")


def _kiem_nguon(ra):
	"""Moi nguon don dang bat phai con it nhat mot phuong thuc dung duoc.

	Nguon don cua san (GrabFood, ShopeeFood...) moi nguon chi di duy nhat
	mot phuong thuc cung ten. Tat phuong thuc do di la nguon do het duong
	chot bill, ma man Cai dat nay khong he noi cho ai biet.
	"""
	from vagabond import ban_hang, diem_ban

	dung = {d["ten"] for d in ra if d["dung"]}
	quay = {d["ten"] for d in ra if d["dung"] and d["quay"]}
	online = {d["ten"] for d in ra if d["dung"] and d["online"]}
	for d in diem_ban.ds(chi_bat=True):
		for n in d["nguon"]:
			if n == "Pancake":
				continue
			m = ban_hang.NGUON_META.get(n) or {}
			if m.get("pt"):
				con = set(m["pt"]) & dung
			else:
				con = quay if d["quay"] else online
			if not con:
				frappe.throw(
					"Nguồn đơn \"%s\" (điểm %s) không còn phương thức thanh "
					"toán nào dùng được. Bật lại %s, hoặc tắt nguồn đơn đó bên "
					"màn Điểm bán trước."
					% (n, d["ten"], " hoặc ".join(m.get("pt") or ["một phương thức"]))
				)


def _dang_dung(ten, loc=None):
	try:
		dk = {"vgb_pt_thanh_toan": ten}
		dk.update(loc or {})
		return frappe.db.count("Sales Invoice", dk)
	except Exception:
		return 0


def _mo_loi_next(ra):
	"""Khai luon phuong thuc moi sang Next.

	Ben Next (ERPNext) giu mot bang Mode of Payment rieng, va _kiem_pt ben
	ban_hang.py bat buoc ten phai co trong bang do moi cho chot bill. Neu
	khong tu khai thi man Cai dat nay noi doi: them mot dong xong, thu ngan
	chon vao la an "Chua khai phuong thuc thanh toan X ben Next" - ma khong
	ai biet phai vao dau de khai.
	"""
	for d in ra:
		ten = d["ten"]
		if frappe.db.exists("Mode of Payment", ten):
			continue
		try:
			frappe.get_doc(
				{
					"doctype": "Mode of Payment",
					"mode_of_payment": ten,
					# General: khong rang buoc tai khoan ngan hang nao, vi he
					# minh chi ghi TEN phuong thuc len hoa don chu khong sinh
					# phieu thu tu bang nay.
					"type": "General",
					"enabled": 1,
				}
			).insert(ignore_permissions=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: khong khai duoc %s" % ten)
			frappe.throw(
				"Không khai được phương thức \"%s\" sang Next nên chưa lưu được. "
				"Nhờ kế toán khai tay trong Mode of Payment rồi lưu lại." % ten
			)


@frappe.whitelist()
def luu(pt=None):
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_SUA & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới sửa được phương thức thanh toán.")
	if isinstance(pt, str):
		pt = frappe.parse_json(pt or "[]")
	ra = [_chuan(d, i) for i, d in enumerate(pt or [])]
	ra = [d for d in ra if d["ten"]]
	_kiem(ra)
	_kiem_nguon(ra)

	# Ten phuong thuc la thu duoc GHI THANG vao tung hoa don, khong phai ma
	# tra bang. Bo mot ten da co hoa don la nhung to do tro thanh mo coi:
	# chot ca khong biet xep vao dau, bao cao theo phuong thuc mat mot cot.
	ten_moi = {d["ten"] for d in ra}
	con_dung = {d["ten"] for d in ra if d["dung"]}
	for cu in ds():
		if cu["ten"] not in ten_moi:
			n = _dang_dung(cu["ten"])
			if n:
				frappe.throw(
					"Phương thức \"%s\" đã có %d hoá đơn nên không bỏ khỏi danh "
					"sách được. Muốn ngừng dùng thì tắt nó đi, hoá đơn cũ vẫn "
					"đọc được." % (cu["ten"], n)
				)
			continue
		# Tat mot phuong thuc la no bien khoi danh sach hop le, nen nhung to
		# CHUA GHI SO dang mang phuong thuc do se khong ghi so duoc nua -
		# thu ngan om bill khong chot noi ma khong hieu tai sao.
		if cu["dung"] and cu["ten"] not in con_dung:
			n = _dang_dung(cu["ten"], {"docstatus": 0})
			if n:
				frappe.throw(
					"Đang còn %d hoá đơn chưa ghi sổ trả bằng \"%s\". Tắt bây "
					"giờ là mấy tờ đó kẹt lại, không ai ghi sổ được. Xử lý hết "
					"mấy tờ đó rồi hãy tắt." % (n, cu["ten"])
				)

	_mo_loi_next(ra)
	frappe.db.set_single_value(
		"Vagabond Settings", TRUONG, json.dumps(ra, ensure_ascii=False, indent=1)
	)
	frappe.db.commit()
	_ghi_vet(
		"Sửa phương thức thanh toán: %s"
		% ", ".join("%s%s" % (d["ten"], "" if d["dung"] else " (tắt)") for d in ra)
	)
	return _doc_danh_sach()


# v678: phương thức mới của mã nguồn đứng cạnh phương thức nào trên màn tính tiền.
CANH = {TEN_CK_SHINHAN: TEN_CK}


def bo_sung_mac_dinh():
	"""Nhet cac phuong thuc MOI cua ma nguon vao cau hinh DA LUU tren site.

	Vi sao phai co ham nay. `ds()` chi doc MAC_DINH khi chua ai luu gi. Site
	that thi da luu tu lau, nen them mot dong vao MAC_DINH la them cho cai
	site trong, con site that KHONG BAO GIO thay phuong thuc moi - va khong
	ai bao loi, no chi lang le vang mat khoi man tinh tien.

	Chay trong `after_migrate`. Ba dieu phai giu, giong `vai_cua_hang.dung`:

	  1. CHI THEM, khong bao gio sua hay bot cai dang co. Ai do co the da
	     tat mot phuong thuc hoac doi nhan cua no ngay tren man Cai dat.
	  2. Lam lai duoc nhieu lan. Chay lan hai khong doi gi.
	  3. Khai luon sang Mode of Payment ben Next, khong thi thu ngan chon
	     vao la bi chan cung voi cau "Chua khai phuong thuc X ben Next".
	"""
	from vagabond import gieo_mot_lan

	# Bản cuối thêm phương thức mặc định là v678. Thêm đợt mới phải dùng
	# mốc mới và chỉ liệt kê các phương thức của đợt đó, không phục hồi mục cũ.
	khoa = "vgb_pt_mac_dinh_v678"
	if gieo_mot_lan.da_qua(khoa, 678):
		return 0
	tho = (cfg_o(TRUONG) or "").strip()
	if not tho:
		# Chua luu gi: `ds()` dang doc thang MAC_DINH nen da co du. Chi con
		# viec khai sang Next.
		try:
			# Ô đã lưu trống cũng thuộc người dùng; chỉ site chưa có ô mới gieo.
			co = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s",
				("Vagabond Settings", TRUONG))
			if not co:
				_mo_loi_next([_chuan(d, i) for i, d in enumerate(MAC_DINH)])
			gieo_mot_lan.xong(khoa)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: khai Next mac dinh")
		return 0
	try:
		dang = json.loads(tho)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: cau hinh hong khi bo sung")
		return 0
	if not isinstance(dang, list):
		return 0

	da_co = {str((d or {}).get("ten") or "").strip() for d in dang}
	them = [d for d in MAC_DINH if d["ten"] not in da_co]
	if not them:
		gieo_mot_lan.xong(khoa)
		return 0

	sau = cint(max([cint((d or {}).get("thu_tu") or 0) for d in dang] or [0]))
	# Không chuẩn hoá lại dòng đã lưu: số 0, ô trống và ô bổ sung phải còn nguyên.
	ra = [dict(d) for d in dang]
	theo_ten = {d["ten"]: d for d in ra}
	for j, d in enumerate(them):
		m = _chuan(d, 0)
		m["thu_tu"] = sau + j + 1
		# v678: phương thức mới đứng ngay sau phương thức cùng loại (Chuyển
		# khoản - Shinhan sau Chuyển khoản). Cùng số thứ tự, sắp theo tên thì
		# "Chuyển khoản" đứng trước. Không đổi số của dòng nào đang có.
		canh = theo_ten.get(CANH.get(m["ten"]) or "")
		if canh:
			m["thu_tu"] = canh["thu_tu"]
		ra.append(m)
	try:
		_mo_loi_next(ra)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: khai Next khi bo sung")
		return 0
	frappe.db.set_single_value(
		"Vagabond Settings", TRUONG, json.dumps(ra, ensure_ascii=False, indent=1)
	)
	_ghi_vet("Bổ sung phương thức thanh toán mới của mã nguồn: %s"
		% ", ".join(d["ten"] for d in them))
	gieo_mot_lan.xong(khoa)
	return len(them)


def _cty():
	try:
		return frappe.db.get_single_value("Global Defaults", "default_company") or ""
	except Exception:
		return ""


def ba_cua_pt(pt, cong_ty=None):
	"""Bank Account công ty nhận tiền của một phương thức, theo dòng tài khoản
	của Hình thức thanh toán (cùng nguồn hạch toán với thu_tien.tk_tien_thu).
	Rỗng khi chưa khai."""
	cong_ty = cong_ty or _cty()
	if not (cong_ty and pt):
		return ""
	tk = frappe.db.get_value("Mode of Payment Account", {"parent": pt, "company": cong_ty}, "default_account")
	if not tk:
		return ""
	return frappe.db.get_value(
		"Bank Account", {"account": tk, "company": cong_ty, "is_company_account": 1, "disabled": 0}, "name") or ""


def ba_shinhan():
	"""Bank Account nhận tiền của Chuyển khoản - Shinhan (pt_ck.ck_cua_tk)."""
	try:
		return ba_cua_pt(TEN_CK_SHINHAN)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: đọc tài khoản Shinhan")
		return ""


def qr_pt():
	"""Tài khoản nhận cho mã QR của các phương thức chuyển khoản CÓ TÀI KHOẢN
	RIÊNG (mọi phương thức trong pt_ck.DS_CK trừ "Chuyển khoản", vốn theo tài
	khoản ảo của điểm bán). Khuôn giống tai_khoan.tk_cho để màn tính tiền dùng
	chung một phép vẽ QR. Chưa khai tài khoản thì không có khoá, màn tính tiền
	báo chuyển tay chứ không vẽ QR vào tài khoản đoán."""
	from vagabond import tai_khoan

	ra = {}
	for pt in DS_CK:
		if pt == TEN_CK:
			continue
		try:
			ba = ba_cua_pt(pt)
			if not ba:
				continue
			b = frappe.db.get_value("Bank Account", ba, ["bank_account_no", "bank"], as_dict=True) or {}
			ma = tai_khoan.ma_theo_ten_ngan_hang(b.get("bank"))
			stk = str(b.get("bank_account_no") or "").strip()
			if not (ma and stk):
				continue
			ra[pt] = {"bank": ma, "bin": tai_khoan.bin_cho(ma), "stk": stk,
				"ten": tai_khoan.cai()["mac_dinh"]["ten"], "rieng": 1, "nguon": pt}
		except Exception:
			frappe.log_error(frappe.get_traceback(), "pt_thanh_toan: tài khoản QR của %s" % pt)
	return ra


def khai_tk_shinhan():
	"""after_migrate (v678): khai dòng tài khoản cho Chuyển khoản - Shinhan.

	CHỈ THÊM khi Hình thức thanh toán chưa có dòng của công ty mặc định, lấy
	đúng tài khoản sổ cái của Bank Account Shinhan công ty (số STK_SHINHAN).
	Kế toán đã khai thì để nguyên. Không có Bank Account đó thì không làm gì:
	màn tính tiền báo chưa khai tài khoản, không vẽ QR."""
	from vagabond import gieo_mot_lan

	khoa = "vgb_pt_tk_v678"
	if gieo_mot_lan.da_qua(khoa, 678):
		return 0
	cty = _cty()
	if not cty or not frappe.db.exists("Mode of Payment", TEN_CK_SHINHAN):
		return 0
	if frappe.db.exists("Mode of Payment Account", {"parent": TEN_CK_SHINHAN, "company": cty}):
		gieo_mot_lan.xong(khoa)
		return 0
	b = frappe.db.get_value("Bank Account", {"bank_account_no": STK_SHINHAN, "company": cty,
		"is_company_account": 1}, ["name", "account"], as_dict=True)
	if not b or not b.get("account"):
		return 0
	mp = frappe.get_doc("Mode of Payment", TEN_CK_SHINHAN)
	mp.append("accounts", {"company": cty, "default_account": b["account"]})
	mp.flags.ignore_permissions = True
	mp.save(ignore_permissions=True)
	_ghi_vet("Khai tài khoản %s cho phương thức %s" % (b["account"], TEN_CK_SHINHAN))
	gieo_mot_lan.xong(khoa)
	return 1


def _ghi_vet(viec):
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Vagabond Settings",
				"reference_name": "Vagabond Settings",
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass
