"""Định tuyến theo TÊN MIỀN: mỗi subdomain một việc.

Anh Việt chốt 23/08/2026:

  app.thevagabondpatisserie.com    chỉ app nghiệp vụ
  erp.thevagabondpatisserie.com    chỉ Desk của ERPNext
  order.thevagabondpatisserie.com  chỉ trang khách đặt bánh

VÌ SAO PHẢI LÀM Ở ĐÂY CHỨ KHÔNG ĐỔI Website Settings
----------------------------------------------------
`Website Settings.home_page` là thiết lập TOÀN SITE, không tách theo tên
miền được. Cả tiệm chỉ có một site Frappe, nên đặt home_page thành `bep` là
khách vào tên miền nào cũng ra app nội bộ.

BA ĐIỀU CẨN THẬN, ĐỌC TRƯỚC KHI SỬA TỆP NÀY
--------------------------------------------
1. CHỈ ba tên miền dưới đây bị áp luật. Tên miền lạ, tên miền mặc định của
   Frappe Cloud (`*.frappe.cloud`), localhost, đều đi đường cũ không đụng
   tới. Đây là chốt an toàn quan trọng nhất: đặt luật rộng rồi chặn nhầm là
   KHOÁ CỬA CHÍNH MÌNH, không vào Desk mà sửa lại được nữa.

2. Chặn ở đây là CHUYỂN HƯỚNG, không phải trả lỗi. Người vào nhầm cửa thì
   đưa họ sang đúng cửa, đừng ném 403 vào mặt.

3. TUYỆT ĐỐI không chặn `/api`, `/assets`, `/files`, `/private`. App gọi API
   và tải tài nguyên tĩnh qua chính tên miền của nó; chặn là app trắng màn.
   Danh sách này đã làm hỏng một lần ở nơi khác, đừng rút gọn nó.
"""

MIEN_APP = "app.thevagabondpatisserie.com"
MIEN_DESK = "erp.thevagabondpatisserie.com"
MIEN_KHACH = "order.thevagabondpatisserie.com"
# Sẵn sàng nhận apex/www; chỉ đổi link phát ra sau khi DNS và SSL được kiểm.
MIEN_CHINH = "thevagabondpatisserie.com"
# v930 (anh Việt 21/12/2026): link theo dõi giao hàng gửi khách. Xem theo_doi_giao.py.
MIEN_GIAO = "delivery.thevagabondpatisserie.com"  # trùng theo_doi_giao_thuan.MIEN_GIAO, ca thu_theo_doi_giao_930 chốt
# v944 (anh Việt 22/12/2026): trang Biến động nhân sự cho Phòng Nhân sự bên ngoài. Xem trang_doi_tac_ns.py.
MIEN_NS = "hr.thevagabondpatisserie.com"
# v977 (anh Việt 22/12/2026): trang đối chiếu công nợ cho nhà cung cấp. Xem cong_ncc.py.
MIEN_NCC = "supplier.thevagabondpatisserie.com"
# Tên miền cho người ngoài chỉ có MỘT trang ở "/": đường khác đều về "/".
CAC_MIEN_MOT_TRANG = (MIEN_NS, MIEN_NCC)
CAC_MIEN_KHACH = (MIEN_KHACH, MIEN_CHINH, "www." + MIEN_CHINH)

# Trang chu cua tung mien.
# v692 (anh Việt 24/11/2026): trang đặt bánh nằm ngay ở "/" của tên miền khách,
# không còn "/banh#/...". Xem DUONG_SPA bên dưới.
NHA = {
	MIEN_APP: "/bep",
	MIEN_DESK: "/app",
	MIEN_KHACH: "/",
	MIEN_CHINH: "/",
	"www." + MIEN_CHINH: "/",
}

# v692: các màn của trang đặt bánh, trước đây là /banh#/<màn>, nay là đường
# sạch /<màn> trên tên miền khách (anh Việt 24/11/2026: bỏ chữ "banh#" trong
# mọi link). Link cũ /banh#/<màn> vẫn mở được: trang tự đổi địa chỉ sang
# đường sạch. "tuyen-dung" trùng tên màn Tuyển dụng của app nội bộ: trên tên
# miền khách là trang tuyển dụng cho khách, trên tên miền app vẫn là màn app.
DUONG_SPA = ("dat-truoc", "in-season", "in-store", "uu-dai", "tuyen-dung", "ve-su-kien", "tiec",
	"dac-biet-tuan-nay", "thiet-ke-rieng", "gio-hang",
	# v1017 (anh Việt 24/12/2026): Bánh ổ hôm nay có link riêng để gửi khách, không chung "/" với trang chủ.
	"banh-co-san-hom-nay")


def la_duong_spa(duong):
	"""THUẦN: đường này trên tên miền khách là một màn của trang đặt bánh.

	Gồm "/" (Có sẵn hôm nay), "/banh" cũ, các màn DUONG_SPA (kể cả trang con
	như /tuyen-dung/<mã>) và /banh/<bánh>. Biên nhận /banh/xong[/<mã>] không phải."""
	d = _sach(duong).strip("/")
	if d in ("", "banh"):
		return True
	p = d.split("/")
	if p[0] in DUONG_SPA:
		return True
	return p[0] == "banh" and len(p) == 2 and p[1] not in ("", "xong")

# Duong dan KHONG BAO GIO bi dinh vao, du o mien nao. Xem dieu 3 o tren.
CHUA_RA = (
	"/api/", "/assets/", "/files/", "/private/", "/socket.io/",
	"/.well-known/", "/robots.txt", "/llms.txt", "/favicon.ico", "/sitemap.xml", "/google-merchant.xml",
	"/manifest.json", "/sw.js", "/login", "/update-password",
)

# Duong dan cua tung mien. Vao dung mien nay thi cho qua.
# Mien app: app nghiep vu va cac man con cua no.
DAU_APP = ("/bep", "/btp", "/kiem-banh", "/kho-moi", "/kho-v2", "/in-tem", "/cuon-ma")
# Mien khach: trang dat banh va thanh toan don.
# #367: them ba trang chinh sach. "/banh" da gom ca trang bien nhan
# /banh/xong/<token>.
# v622: "/ung-tuyen" là form nộp hồ sơ của mục Tuyển dụng trên web.
DAU_KHACH = ("/dat-ban", "/thanh-vien", "/banh", "/tt", "/xhd", "/ong-trang", "/suc-khoe", "/sop-san-xuat",
	"/chinh-sach-bao-mat", "/dieu-khoan", "/giao-hang-doi-tra", "/ung-tuyen",
	# v633: trang khách trả phiếu đề nghị thanh toán bằng thẻ OnePay.
	"/tra-the",
	# v1082: link ngắn gửi khách trong chat (link_ngan.py).
	"/thanh-toan-don", "/dat-banh",
	# v1085: một link cho cả đơn chat (trang_don.py).
	"/don-hang",
	# v630: trang Bánh sỉ cho quán (bản Vue web_moi/banh-si.html).
	"/banh-si", "/web_moi/banh-si",
	# v890: trang bảng giá sỉ của quán mở từ tin Zalo (www/bang-gia-si.html).
	"/bang-gia-si",
	# v672: trang từng bánh /mon/<mã hàng>, trang đích của Google Merchant.
	"/mon",
	# v728: trang Blog.
	"/blog",
	"/web_moi/banh", "/web_moi/chinh-sach-bao-mat", "/web_moi/dieu-khoan", "/web_moi/giao-hang-doi-tra")
# Mien Desk: khong khai o day, xem `_la_desk`.

# DUONG DI QUA MOI MIEN, khong bao gio bi da (them 03/09/2026).
#
# /xhd la trang khach quet QR cuoi bill giay de dien thong tin xuat hoa don.
# Cai QR do IN LEN GIAY dia chi cua trinh duyet thu ngan luc in, tuc la
# app.thevagabondpatisserie.com. Tu 23/08 luat tren coi /xhd la trang KHACH
# nen mien app da no ve /bep: khach quet xong thay man dang nhap app noi bo.
#
# Vi sao "luc duoc luc khong": luat nay chay trong luc DUNG trang, ma Frappe
# giu trang web da dung trong bo nho dem cho khach vang lai. Trang dang nam
# trong dem thi luat khong chay va khach vao duoc; moi lan deploy xoa dem
# la khach dau tien lai bi da. Hai tuan qua deploy hon muoi lan mot ngay.
#
# Sua hai tang: ma QR in dia chi mien khach co dinh (xem `link_khach`), VA
# /xhd di qua moi mien de nhung to bill da in truoc hom nay van quet duoc.
DUONG_CHUNG = ("/xhd",)


def _sach(duong):
	d = "/" + str(duong or "").lstrip("/")
	return d.rstrip("/") or "/"


def _mien(host):
	return str(host or "").split(":")[0].strip().lower()


def _la_desk(d):
	"""Đường của Desk ERPNext."""
	return d == "/app" or d.startswith("/app/") or d.startswith("/desk")


def _thuoc(d, dau):
	return any(d == x or d.startswith(x + "/") for x in dau)


def dich_chuyen_huong(host, duong, duong_app=()):
	"""Tên miền này vào đường này thì nên đá sang đâu. "" là cho đi tiếp.

	Hàm THUẦN, không chạm Frappe, nên kiểm thử được không cần site.

	`duong_app`: các slug màn hình của app Bếp (vagabond.duong_app.DUONG),
	truyền vào chứ không import để hàm đứng một mình kiểm thử được.
	"""
	m = _mien(host)
	if m not in NHA:
		return ""
	d = _sach(duong)

	# Duong dung chung, khong bao gio dinh vao.
	if d == "/":
		return NHA[m] if NHA[m] != "/" else ""
	for x in CHUA_RA:
		if d == x.rstrip("/") or d.startswith(x):
			return ""

	if _thuoc(d, DUONG_CHUNG):
		return ""

	la_app = _thuoc(d, DAU_APP) or _thuoc(d, tuple("/" + s for s in duong_app or ()))
	la_khach = _thuoc(d, DAU_KHACH)
	la_desk = _la_desk(d)

	if m == MIEN_APP:
		return "" if la_app else (NHA[m] if (la_desk or la_khach) else "")
	if m == MIEN_DESK:
		return "" if la_desk else (NHA[m] if (la_app or la_khach) else "")
	if m in CAC_MIEN_KHACH:
		# v692: màn của trang đặt bánh (kể cả /tuyen-dung trùng tên màn app) là đường khách.
		la_khach = la_khach or la_duong_spa(d)
		return "" if la_khach else (NHA[m] if (la_app or la_desk) else "")
	return ""


def la_trang_dat_banh_khach(host, duong):
	"""THUẦN: tên miền khách và đường là một màn của trang đặt bánh (v692)."""
	return _mien(host) in CAC_MIEN_KHACH and la_duong_spa(duong)


def link_khach(duong):
	"""Địa chỉ TUYỆT ĐỐI trên miền khách cho một đường. Hàm THUẦN.

	Dùng cho mọi thứ in ra giấy hay gửi cho khách: QR xuất hoá đơn, link
	thanh toán. In địa chỉ theo trình duyệt của thu ngân là in cái miền
	app.*, mà miền đó là miền nội bộ, khách vào là bị đá.
	"""
	d = _sach(duong)
	return "https://%s%s" % (MIEN_KHACH, d if d != "/" else "")


def link_gui_khach(duong):
	"""v1082: địa chỉ gửi khách trong chat, dùng tên miền chính (ngắn hơn, khỏi chuyển hướng) khi công tắc
	tên miền chính đã bật; chưa bật thì là link_khach như cũ."""
	return "https://%s%s" % (mien_cong_khai(cong_tac_mien_chinh()), _sach(duong))


def ap_luat():
	"""Gọi từ hook `update_website_context`, mỗi lượt tải trang web một lần.

	KHÔNG dùng cho `/api` và `/assets`: hook này chỉ chạy ở tầng trang web,
	còn API đi đường khác của Frappe. Dù vậy `CHUA_RA` vẫn giữ nguyên để
	nếu mai này ai đó gọi hàm này từ chỗ rộng hơn thì vẫn an toàn.

	Nuốt mọi lỗi: định tuyến hỏng thì cùng lắm là vào nhầm cửa, còn ném lỗi
	ở đây là TRẮNG MÀN mọi trang của site.
	"""
	import frappe

	try:
		req = getattr(frappe.local, "request", None)
		if not req:
			return
		from vagabond.duong_app import DUONG

		dich = dich_chuyen_huong(req.host, req.path, tuple(DUONG))
		if dich and _sach(dich) != _sach(req.path):
			frappe.local.flags.redirect_location = dich
			raise frappe.Redirect
	except Exception:
		if frappe.local.flags.get("redirect_location"):
			raise
		return


# ------------------------------------------------------------------ v605
# Anh Việt 18/10/2026: đưa trang đặt bánh lên tên miền chính
# thevagabondpatisserie.com (thay web WordPress cũ), order. và www. chuyển
# vĩnh viễn (301) về tên miền chính, mọi đường dẫn WordPress cũ đã có trên
# Google chuyển 301 về trang đặt bánh để giữ thứ hạng.
#
# VÌ SAO CHẠY Ở before_request CHỨ KHÔNG Ở `ap_luat`: `ap_luat` chạy lúc DỰNG
# trang, mà Frappe giữ trang đã dựng trong bộ nhớ đệm cho khách vãng lai (xem
# ghi chú DUONG_CHUNG ở trên). Chuyển hướng tên miền phải chạy ở MỌI lượt, nên
# đặt ở before_request, chạy trước cả bộ đệm trang.
#
# Ba chốt an toàn, giữ nguyên khi sửa:
# 1. order. chỉ chuyển khi công tắc "Dùng tên miền chính" trong Cài đặt bật.
#    Bật sau khi DNS và SSL của tên miền chính đã kiểm; tắt là order. hết chuyển
#    hướng ngay, không cần deploy. Tên miền chính và www không theo công tắc
#    (Codex #491): đường lui của chúng là DNS.
# 2. Chỉ GET và HEAD. POST (gửi đơn, webhook) đi thẳng, chuyển hướng POST là
#    mất dữ liệu khách.
# 3. Không đụng CHUA_RA (/api, /assets, /files...): app và đối tác gọi qua
#    chính tên miền order., chặn là trắng màn và rớt webhook.

MIEN_WWW = "www." + MIEN_CHINH

# Đường dẫn WordPress cũ (đọc từ wp-sitemap.xml ngày 18/10/2026) và đường
# dẫn hệ thống của WordPress. Khớp theo cả đoạn đường: "/en" khớp "/en" và
# "/en/...", không khớp "/endless".
DUONG_WP = (
	"/shop", "/cart", "/checkout", "/my-account", "/thanks-page", "/products", "/product",
	"/product-category", "/category", "/author", "/tag", "/gioi-thieu", "/tin-tuc", "/lien-he",
	"/xin-chao", "/2026mooncake", "/en", "/hello-world", "/sample-page", "/hello-theme-7",
	"/feed", "/comments", "/wp-admin", "/wp-content", "/wp-includes", "/wp-json",
	"/wp-login.php", "/xmlrpc.php", "/index.php", "/wp-sitemap.xml", "/sitemap_index.xml",
)
# Bài viết cũ có số đuôi -2, -3...: khớp theo đầu chuỗi.
DAU_BAI_WP = ("/the-vagabond-nhung-nguoi-lam-banh-lang-thang-tim-cai-dep",)

# Đường không bao giờ chuyển tên miền (giữ cho app, đối tác, máy tìm kiếm).
KHONG_CHUYEN = ("/api/", "/assets/", "/files/", "/private/", "/socket.io/", "/.well-known/", "/backups/")


def cua_noi_bo(duong, chuoi_hoi=""):
	"""THUẦN v957 (anh Việt 22/12/2026: khách từng vào nhầm link ERP): đường nội bộ gõ trên tên miền khách
	thì về đâu. "" là không phải đường nội bộ.

	Frappe tự chuyển /app sang /desk rồi sang /login TRƯỚC khi dựng trang, nên `ap_luat` không chặn kịp:
	đo trên site thật, thevagabondpatisserie.com/app hiện màn đăng nhập ERP. Phải chặn ở before_request.
	/update-password để yên: link đặt lại mật khẩu trong thư đã gửi có thể mang tên miền này.
	Nhân viên mở trang biên tập web trên tên miền khách thì đăng nhập ở tên miền app."""
	d = _sach(duong).lower()
	if d == "/login" and "bien-tap-web" in str(chuoi_hoi or ""):
		return "https://%s/bien-tap-web" % MIEN_APP
	return "/" if _la_desk(d) or d in ("/login", "/apps", "/me") else ""


def chuyen_ten_mien(host, duong, phuong_thuc="GET", chuoi_hoi="", bat=False, vue=True):
	"""THUẦN: (địa chỉ đích, mã) nếu lượt này phải chuyển, None nếu cho đi tiếp.

	host, duong, chuoi_hoi lấy nguyên từ request (chuoi_hoi không có dấu ?).

	Codex #491 (P1): công tắc CHỈ gác order. -> tên miền chính, vì order. luôn
	trỏ về hệ thống. Tên miền chính và www chỉ tới được đây khi DNS đã trỏ về
	hệ thống, lúc đó chúng luôn là cửa khách (không bao giờ mở Desk hay app nội
	bộ, xem ca Web #245), nên luật của chúng không theo công tắc. Muốn trả tên
	miền chính về web cũ thì sửa DNS, không phải tắt công tắc.
	"""
	if str(phuong_thuc or "").upper() not in ("GET", "HEAD"):
		return None
	m = _mien(host)
	if m not in (MIEN_KHACH, MIEN_CHINH, MIEN_WWW):
		return None
	goc = "/" + str(duong or "").lstrip("/")
	noi_bo = cua_noi_bo(goc, chuoi_hoi)
	if noi_bo:
		return (noi_bo, 302)
	from vagabond.link_ngan import duong_form

	form = duong_form(goc, chuoi_hoi)
	if form:
		return (form, 302)
	if m == MIEN_KHACH and not bat:
		return None
	if any(goc.startswith(x) or goc == x.rstrip("/") for x in KHONG_CHUYEN):
		return None
	hoi = str(chuoi_hoi or "").lstrip("?")
	duoi = goc + ("?" + hoi if hoi else "")
	from vagabond.link_gon import giu_ban_cu

	# v1196 (anh Việt 29/12/2026): bỏ hẳn /banh. Trình duyệt tự mang phần #/<màn> của link cũ sang "/", rồi
	# duong-sach.js đổi thành /<màn>. Tắt bản Vue thì trang cũ chỉ có ở /banh nên để yên.
	if vue and _sach(goc) == "/banh" and not giu_ban_cu(hoi):
		duoi = "/" + ("?" + hoi if hoi else "")
		if m == MIEN_CHINH:
			return (duoi, 301)

	if m in (MIEN_KHACH, MIEN_WWW):
		return ("https://%s%s" % (MIEN_CHINH, duoi), 301)

	# Tên miền chính.
	d = _sach(goc)
	if d == "/":
		# v692: trang đặt bánh bản Vue phát thẳng ở "/". Chỉ khi công tắc
		# "Dùng trang đặt bánh bản mới" tắt (trang cũ chỉ có ở /banh) mới chuyển
		# 302 về /banh như trước. Giữ chuỗi hỏi để không mất mã utm.
		return None if vue else ("/banh" + ("?" + hoi if hoi else ""), 302)
	thap = d.lower()
	if _thuoc(thap, DUONG_WP) or any(thap.startswith(x) for x in DAU_BAI_WP):
		return ("/" if vue else "/banh", 301)
	return None


def mien_cong_khai(bat):
	"""THUẦN: tên miền ghi vào thẻ canonical, og:url của trang khách."""
	return MIEN_CHINH if bat else MIEN_KHACH


def cong_tac_mien_chinh():
	"""Đọc công tắc trong Cài đặt. Lỗi đọc (chưa migrate) coi như tắt."""
	import frappe

	try:
		return int(frappe.db.get_single_value("Vagabond Settings", "web_ten_mien_chinh", cache=True) or 0)
	except Exception:
		return 0



# v1060: tên miền supplier chỉ gọi được hàm của chính Cổng nhà cung cấp (cong_ncc.py, cong_ncc_muc.py), không gọi
# được đăng nhập, danh sách hay tệp của app và ERP.
# v1200: thêm cửa gửi báo giá của link gửi nhà in (trang_nha_in.py).
API_NCC = ("/api/method/vagabond.cong_ncc.", "/api/method/vagabond.cong_ncc_muc.", "/api/method/vagabond.trang_nha_in.")


def chuyen_mien_ns(host, duong, lenh=""):
	"""THUẦN v944: tên miền hr (v977 thêm supplier) chỉ phát một trang ở "/". Đường khác về "/", để người
	ngoài không thấy app, Desk hay trang đăng nhập nội bộ trên tên miền này. Trả "" nếu cho đi tiếp.
	lenh: ô cmd trong lượt gọi, Frappe cho gọi hàm bất kỳ bằng ô này ở mọi đường, nên supplier không nhận."""
	if _mien(host) not in CAC_MIEN_MOT_TRANG:
		return ""
	d = "/" + str(duong or "").lstrip("/")
	if _mien(host) == MIEN_NCC and (lenh or d.startswith("/api/") and not d.startswith(API_NCC)):
		return "/"
	if _mien(host) == MIEN_NCC:
		from vagabond.trang_nha_in_thuan import tach_duong
		if tach_duong(d):
			return ""
	if d == "/" or d in ("/favicon.ico", "/robots.txt") or any(d.startswith(x) for x in ("/api/", "/assets/", "/.well-known/")):
		return ""
	return "/"


def truoc_request():
	"""Hook before_request. Chỉ đọc Cài đặt khi tên miền thuộc ba tên miền khách.

	Nuốt mọi lỗi trừ chính lệnh chuyển hướng: hỏng ở đây là hỏng MỌI lượt gọi
	của site, kể cả app nội bộ.
	"""
	import frappe
	from werkzeug.exceptions import HTTPException
	from werkzeug.utils import redirect

	try:
		req = getattr(frappe.local, "request", None)
		m = _mien(req.host) if req else ""
		if m == MIEN_GIAO:
			# v930: tên miền delivery chỉ phát trang theo dõi giao hàng; đường khác về trang chủ tiệm.
			if str(req.method or "").upper() not in ("GET", "HEAD"):
				return
			from vagabond import theo_doi_giao_thuan

			kq = theo_doi_giao_thuan.chuyen_mien_giao(req.host, req.path)
			kq = (kq, 302) if kq else None
		elif m in CAC_MIEN_MOT_TRANG:
			kq = chuyen_mien_ns(req.host, req.path, (getattr(frappe.local, "form_dict", None) or {}).get("cmd") if m == MIEN_NCC else "")
			kq = (kq, 302) if kq else None
		elif m not in (MIEN_KHACH, MIEN_CHINH, MIEN_WWW):
			return
		else:
			kq = _kq_mien_khach(req, m)
		if not kq:
			return
		dich, ma = kq
		khong_nho = _sach(req.path) == "/banh"
	except Exception:
		return

	class ChuyenHuong(HTTPException):
		code = ma

		def get_response(self, environ=None, scope=None):
			r = redirect(dich, ma)
			if khong_nho:
				# 301 mặc định được trình duyệt nhớ vĩnh viễn: tắt bản Vue ("/" về /banh) là máy khách cũ
				# chạy vòng giữa hai trang. Vẫn báo 301 cho Google nhưng không cho nhớ.
				r.headers["Cache-Control"] = "no-cache"
			return r

	raise ChuyenHuong()


def _kq_mien_khach(req, m):
	"""Phần v605 cũ của truoc_request, tách ra nguyên văn (v930)."""
	import frappe

	qs = req.query_string.decode("utf-8", "ignore") if isinstance(req.query_string, bytes) else str(req.query_string or "")
	# Chỉ order. cần công tắc tên miền; đọc Cài đặt đúng lúc đó.
	vue = 1
	if m == MIEN_CHINH or _sach(req.path) == "/banh":
		# v692: "/" phát trang đặt bánh bản Vue khi công tắc bản mới bật, tắt thì về /banh cũ.
		vue = int(frappe.db.get_single_value("Vagabond Settings", "web_ban_vue", cache=True) or 0)
	return chuyen_ten_mien(req.host, req.path, req.method, qs, cong_tac_mien_chinh() if m == MIEN_KHACH else 0, vue)
