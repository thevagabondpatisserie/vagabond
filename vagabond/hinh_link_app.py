# -*- coding: utf-8 -*-
"""Hình xem trước của link app nội bộ khi dán vào Zalo: mỗi LOẠI VIỆC một hình. Một nguồn.

Anh Việt 31/12/2026: chọn mẫu A (khối chữ đậm, chữ o là bản đồ sao, hai màu xanh sáng và chàm) và "em làm hết hình
cho các link khác khi gửi phiếu nhập kho, phiếu kiểm kê... còn các thể loại routing gì nữa em bàn với codex phân loại".

  - HINH: tệp ảnh -> các khoá màn (duong_app.MAN, "PH:" phân hệ). Tiêu đề trên thẻ vẫn là tên từng màn.
  - Gom theo việc người nhận sắp làm, không theo tệp mã. Màn mới BẮT BUỘC khai vào một dòng (ca kiểm đỏ nếu quên).
  - Thẻ không bao giờ ghi mã phiếu, tên người, số tiền: ứng dụng nhắn tin lưu lại thẻ.
  - Ảnh ở public/images/xem_truoc/app, nguồn dựng ở kho tệp dự án: anh-xem-truoc-link/app-noi-bo/nguon/app.py.
"""

CHUNG = "chung"  # "dare to know": /bep, đăng nhập, đặt mật khẩu, đường lạ

HINH = {
	# Kho
	"nhap-kho": ("RCV", "PH:NK"),
	"chuyen-kho": ("NHANDC", "XKD", "PTCH"),
	"xuat-kho": ("XKNB", "HTHU", "XKPV", "XKTRA", "TRUKHO", "PH:XK"),
	"xuat-huy": ("XKH",),
	"kiem-ke": ("KK", "PH:KK"),
	"ton-kho": ("STOCK", "TONCHANG", "BCHH"),
	"thiet-bi": ("TBI",),
	# Bếp
	"kiem-banh": ("KBM",),
	"san-xuat": ("KIT", "Manufacture", "MFG", "INGIAY", "BILLBEP", "KHSX", "PH:SX"),
	"cong-thuc": ("CTBOM", "CTNHATKY", "DXCT", "HDCB", "RND"),
	"mon-moi": ("DXMON", "MTHU", "PH:RD"),
	# Mua hàng
	"mua-hang": ("PO", "GOMMUA", "KHMUA", "BGIA", "PH:TM", "PH:DH"),
	"nha-cung-cap": ("NCC", "NCCTAO"),
	# Bán hàng
	"don-hang": ("QLDT", "DTREO", "DHUY", "DDT", "DS", "PH:BH"),
	"ban-tai-quay": ("POS", "GMBQR", "PH:TN"),
	"dat-ban": ("DATBAN",),
	"banh-si": ("BSI", "BSIKH", "BGSI", "GHDSI", "TIMSI"),
	"don-event": ("EVT", "EVSAP", "TIEC"),
	"hang-tang": ("DUYETTANG", "DTQ", "TQV"),
	"chat-khach": ("HTK",),
	"khach-hang": ("KH", "HOMNAY", "CRMGOI", "CRMNHOM", "CRMDY", "CRMCD", "CRMHQ", "CRMZL", "MAUZL", "PH:KHG"),
	"giao-hang": ("VD", "CPX", "PHIAPP", "PH:GH"),
	# Tiền
	"thanh-toan": ("APPTT", "PAY", "DNC", "DSTTNB", "CBTT", "DUCHI"),
	"cong-no": ("CN", "CNPT", "SODU"),
	"hoa-don": ("HDMUA", "HDBAN"),
	"doi-soat": ("DSCK", "DSCOD", "DCM", "DSVN", "DSMETA", "NHAPSK", "SKCHO"),
	"hoan-tien": ("HT", "PHHUY"),
	"tien-mat": ("NQ", "BNTM", "TCQUY"),
	"hop-dong": ("HDG",),
	"ke-toan": ("PTDON", "TS", "CP242", "BT", "GVT", "CDKS", "PH:KT"),
	"tai-chinh": ("TCTQ", "TCTIEN", "TCDONG", "TCDB", "TCLL", "TCTL", "TCCD", "PH:TC"),
	# Marketing
	"bai-dang": ("BAIDANG",),
	"brief": ("BRIEF",),
	"marketing": ("KHMKT", "KM", "PH:MKT"),
	"quang-cao": ("QCMETA", "GRABLAI", "GIAMGIA"),
	"danh-gia": ("DGGOOG",),
	"menu": ("BTM", "MONDK", "CDWEB"),
	# Nhân sự
	"cham-cong": ("NSCC", "NSBC", "NSCDC"),
	"lich-lam-viec": ("NSLV", "NSXL", "NSDK"),
	"duyet-don": ("NSDY",),
	"nhan-su": ("HSNS", "NSNV", "NSMOI", "NSCD", "NSQ", "NSBAO", "NSBD", "PH:NS"),
	"cong-viec": ("NSCV", "NSCVD"),
	"tuyen-dung": ("TD",),
	"kpi": ("KPI", "KPICD", "KPITOI", "HHGT"),
	# Quản lý chung
	"viec-can-lam": ("VCL", "VDN", "BCSANG"),
	"bao-cao": ("BCHUB", "PH:BC"),
	"hom-nay": ("HNGD",),
	"so-tay": ("SOTAY",),
	"thong-bao": ("CHUONG",),
	"danh-muc": ("PH:DM",),
	"cai-dat": ("CDDB", "BGDB", "CDPT", "CDTK", "CDSP", "CDMI", "CDMU", "CDQQ", "CDHT", "CDCN", "CDTL", "CDSE", "CDTB",
		"CDZR", "CDZRDS", "CDLOI", "CDTDH", "QLND", "QLQ", "ACC", "OTP", "ATTAO", "ATAPP", "PH:KHAC"),
}

# Trang app nằm ngoài bảng MAN: đường -> (hình, tên trên thẻ).
TRANG = {
	"kiem-banh": ("kiem-banh", "Kiểm bánh"),
	"btp": ("san-xuat", "Bán thành phẩm"),
	"kho-moi": ("ton-kho", "Kho"),
	"kho-v2": ("ton-kho", "Kho"),
	"in-tem": ("san-xuat", "In tem"),
	"man-hinh-khach": (CHUNG, "Màn hình quay ra khách"),
	"bien-tap-web": (CHUNG, "Biên tập website"),
}

# Trang nội bộ mở được cả trên tên miền khách. Frappe lưu đệm theo ĐƯỜNG, không theo tên miền, nên mở ở đâu cũng đặt cùng một thẻ.
NOI_BO = ("/man-hinh-khach", "/bien-tap-web")

_CUA_MAN = {khoa: hinh for hinh, ds in HINH.items() for khoa in ds}


def hinh_cua_khoa(khoa):
	"""THUẦN: khoá màn -> tên tệp ảnh (không đuôi). Họ tra cứu DM: chung một hình."""
	if str(khoa or "").startswith("DM:"):
		return "danh-muc"
	return _CUA_MAN.get(khoa, CHUNG)


def the_app(duong, hoi=None):
	"""THUẦN: đường app, tham số hỏi -> (tên tệp ảnh, tên màn); không phải màn nào thì (CHUNG, "")."""
	from vagabond.duong_app import DANH_MUC, DUONG, MAN, PHAN_HE

	p = [x for x in str(duong or "").split("?")[0].split("/") if x]
	if p and p[0] == "bep":
		p = p[1:]
	if not p:
		# Link vận đơn cũ /bep?vd=<mã> mở thẳng một chuyến giao.
		return ("giao-hang", "Vận đơn") if (hoi or {}).get("vd") else (CHUNG, "")
	if p[0] in TRANG:
		return TRANG[p[0]]
	khoa = DUONG.get(p[0])
	if not khoa:
		return CHUNG, ""
	ten = {k: t for k, t, _ in MAN}
	ten.update({"DM:" + k: t for k, t in DANH_MUC})
	ten.update({"PH:" + k: t for k, t in PHAN_HE})
	return hinh_cua_khoa(khoa), ten.get(khoa, "")
