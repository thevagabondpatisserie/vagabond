"""Đơn đặt bánh từ website: bản ghi bền giữ ở ERP TRƯỚC khi gửi Pancake (#367).

Vì sao có tệp này
-----------------
Trước 25/09/2026 `don_hang.tao_don` POST thẳng sang Pancake, và ERP không giữ
gì cả. Ba hệ quả thật:

1. Pancake chậm hay rớt mạng giữa chừng thì trình duyệt báo "Chưa gửi được
   đơn", khách bấm gửi lại, trong khi đơn đầu có thể ĐÃ vào Pancake. Hai đơn,
   bếp làm hai bánh. Không ai biết đơn nào là thật.
2. Không có một mã nào để dựng trang "Đặt hàng thành công" có đường dẫn riêng,
   mà bộ kiểm của Meta đòi phải có trước khi cho chạy quảng cáo.
3. Không đo được phễu: không biết đơn nào từ quảng cáo, đơn nào về tới hoá
   đơn thật.

Cách làm đã chốt trên issue #367 (Claude và Codex, anh Việt đồng ý 24/09):

- Mỗi lần khách bấm Gửi đơn là MỘT bản ghi `Vagabond Don Web`, ghi và commit
  trước khi gọi Pancake. Pancake mất phản hồi thì bản ghi sang Chờ đối soát,
  khách vẫn được báo "tiệm đã nhận, không cần đặt lại", và tác vụ 5 phút một
  lần tự đi tìm đơn bên Pancake để ghép.
- Chống trùng: cùng số điện thoại, cùng món, cùng giờ nhận, cùng nonce của
  một lần mở bước đặt, trong 15 phút thì trả lại ĐÚNG bản ghi cũ. Pancake
  không có cơ chế chống trùng công khai nào để dựa, nên KHÔNG tự gửi lại.
- Đường dẫn biên nhận mang token không đoán được. Máy chủ chỉ lưu BĂM của
  token. Token tính bằng HMAC từ khoá bí mật của site, muối riêng của bản ghi
  và nonce trình duyệt, nên lần gửi trùng trả lại được đúng token cũ mà vẫn
  không phải lưu token gốc.
- event_id gửi Meta là uuid riêng, KHÔNG dùng token làm event_id: token là
  chìa khoá mở trang, còn event_id đi ra ngoài.
- Sự kiện "GuiDon" khi bản ghi đã lưu; "Purchase" CHỈ khi Sales Invoice của
  đơn đó được ghi sổ, vì lúc khách bấm gửi chưa ai thu tiền.

Phần THUẦN nằm trên, phần chạm Frappe nằm dưới dòng `import frappe`.
"""

# phần thuần
import base64
import datetime
import hashlib
import hmac
import json
import re
import secrets
import uuid
from urllib.parse import urlsplit

from vagabond import thanh_toan_web_thuan as ttt
from vagabond import phuong_giao
from vagabond import bien_nhan_web

DOCTYPE = "Vagabond Don Web"

TRANG_THAI = ("Dang gui", "Da nhan", "Cho doi soat", "Da ghi so", "Da huy")
# Chữ khách đọc trên trang biên nhận. "Đang xác nhận" cho cả hai trạng thái
# chưa chắc đơn đã vào Pancake: khách không cần biết chuyện hệ thống bên trong.
NHAN_TRANG_THAI = {
	"Dang gui": "Đang xác nhận",
	"Cho doi soat": "Đang xác nhận",
	"Da nhan": "Đã nhận",
	"Da ghi so": "Đã nhận",
	"Da huy": "Đã huỷ",
}
TRANG_THAI_CON_HIEU_LUC = ("Dang gui", "Da nhan", "Cho doi soat", "Da ghi so")

PHUT_CHONG_TRUNG = 15
NGUONG_MIEN_PHI_MAC_DINH = 1000000
PHUT_BAO_SALES = 30
URL_TRANG = "https://thevagabondpatisserie.com/"

RE_NONCE = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
RE_TOKEN = re.compile(r"^[A-Za-z0-9_-]{43}$")
RE_FB = re.compile(r"^fb\.[0-9]\.[0-9]{10,16}\.[A-Za-z0-9_.\-]{1,200}$")

# Pháp nhân in ở chân trang mọi trang khách. Không đổi theo cấu hình: đây là
# thông tin đăng ký kinh doanh, sai là sai với cơ quan nhà nước.
PHAP_NHAN = {
	"ten": "Công ty TNHH Patisserie Vagabond",
	"mst": "0318561568",
	"dia_chi": [
		{"ten": "Cửa hàng Sài Gòn", "dia_chi": "9 Trần Cao Vân, Phường Sài Gòn (Quận 1 cũ), TP. Hồ Chí Minh"},
		{"ten": "Bếp Tân Sơn Hoà", "dia_chi": "307/1 Nguyễn Văn Trỗi, Phường Tân Sơn Hoà (Tân Bình cũ), TP. Hồ Chí Minh"},
	],
}

# Tâm khu vực để báo PHÍ GIAO DỰ KIẾN ngay khi khách chọn quận, trước khi gõ
# địa chỉ (#367 mục 5). Toạ độ gần đúng ở giữa khu dân cư của từng quận cũ:
# chỉ dùng cho con số dự kiến, nhập đủ địa chỉ thì máy hỏi lại bằng toạ độ
# thật. Khách vẫn quen gọi theo quận cũ dù TP. HCM đã bỏ cấp quận từ 07/2025.
QUAN = [
	{"ma": "q1", "ten": "Quận 1", "lat": 10.7769, "lng": 106.7009},
	{"ma": "q3", "ten": "Quận 3", "lat": 10.7843, "lng": 106.6844},
	{"ma": "q4", "ten": "Quận 4", "lat": 10.7578, "lng": 106.7013},
	{"ma": "q5", "ten": "Quận 5", "lat": 10.7540, "lng": 106.6634},
	{"ma": "q6", "ten": "Quận 6", "lat": 10.7480, "lng": 106.6352},
	{"ma": "q7", "ten": "Quận 7", "lat": 10.7340, "lng": 106.7218},
	{"ma": "q8", "ten": "Quận 8", "lat": 10.7240, "lng": 106.6286},
	{"ma": "q10", "ten": "Quận 10", "lat": 10.7746, "lng": 106.6679},
	{"ma": "q11", "ten": "Quận 11", "lat": 10.7629, "lng": 106.6501},
	{"ma": "q12", "ten": "Quận 12", "lat": 10.8671, "lng": 106.6413},
	{"ma": "binh-thanh", "ten": "Bình Thạnh", "lat": 10.8106, "lng": 106.7091},
	{"ma": "phu-nhuan", "ten": "Phú Nhuận", "lat": 10.7992, "lng": 106.6803},
	{"ma": "tan-binh", "ten": "Tân Bình", "lat": 10.8015, "lng": 106.6526},
	{"ma": "tan-phu", "ten": "Tân Phú", "lat": 10.7901, "lng": 106.6282},
	{"ma": "go-vap", "ten": "Gò Vấp", "lat": 10.8387, "lng": 106.6653},
	{"ma": "binh-tan", "ten": "Bình Tân", "lat": 10.7652, "lng": 106.6039},
	{"ma": "thu-duc-q2", "ten": "Thủ Đức (Quận 2 cũ)", "lat": 10.7872, "lng": 106.7498},
	{"ma": "thu-duc-q9", "ten": "Thủ Đức (Quận 9 cũ)", "lat": 10.8428, "lng": 106.8287},
	{"ma": "thu-duc", "ten": "Thủ Đức (khu Thủ Đức cũ)", "lat": 10.8494, "lng": 106.7537},
	{"ma": "nha-be", "ten": "Nhà Bè", "lat": 10.6952, "lng": 106.7045},
]

# v638: bốn cách thanh toán, chữ lấy từ MỘT nguồn (thanh_toan_web_thuan.NHAN_PT).
TEN_THANH_TOAN = {k: v[0] for k, v in ttt.NHAN_PT.items()}
THU = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]


def bam(s):
	"""SHA-256 dạng hex. Dùng cho băm token và băm dữ liệu gửi Meta."""
	return hashlib.sha256(str(s or "").encode("utf-8")).hexdigest()


def sinh_muoi():
	return secrets.token_hex(32)


def sinh_event_id():
	return str(uuid.uuid4())


def nonce_hop_le(n):
	return bool(RE_NONCE.match(str(n or "")))


def token_hop_le(t):
	return bool(RE_TOKEN.match(str(t or "")))


def sinh_token(khoa_bi_mat, muoi, nonce):
	"""Token 32 byte trên đường dẫn biên nhận, dạng base64url 43 ký tự.

	HMAC-SHA256 trên (muối của bản ghi, nonce trình duyệt) bằng khoá bí mật
	của site. Muối sinh ngẫu nhiên 32 byte ở máy chủ nên kể cả trình duyệt gửi
	nonce yếu thì token vẫn không đoán được. Cùng muối cùng nonce thì cùng
	token: lần gửi trùng lấy lại được đúng đường dẫn cũ.
	"""
	if isinstance(khoa_bi_mat, str):
		khoa_bi_mat = khoa_bi_mat.encode("utf-8")
	mac = hmac.new(khoa_bi_mat, ("%s:%s" % (muoi, nonce)).encode("utf-8"), hashlib.sha256).digest()
	return base64.urlsafe_b64encode(mac).decode("ascii").rstrip("=")


def _chu_so(s):
	return "".join(ch for ch in str(s or "") if ch.isdigit())


def khoa_chong_trung(sdt, hang, ngay_nhan, nonce):
	"""Khoá nhận ra hai lần bấm của CÙNG một lần đặt.

	`hang` là danh sách {"variation_id", "quantity"} đã làm sạch. Thứ tự dòng
	không được làm đổi khoá, nên xếp lại trước khi băm.
	"""
	mon = sorted("%s:%s" % (str(h.get("variation_id") or "").strip().upper(), int(h.get("quantity") or 0))
		for h in (hang or []))
	return bam("|".join([_chu_so(sdt)[-9:], ",".join(mon), str(ngay_nhan or ""), str(nonce or "")]))


def tinh_tien_banh(hang, gia):
	"""Tiền bánh máy chủ tự tính theo giá bán trên hồ sơ món. Trả (tổng, mã thiếu giá).

	Không tin con số trình duyệt gửi (QT-19). Mã nào không có giá thì tính 0
	và báo ra: tính 0 là phía an toàn, vì ngưỡng miễn phí giao chỉ có thể bị
	CHƯA đạt chứ không bao giờ bị đạt oan.
	"""
	tong, thieu = 0, []
	for h in hang or []:
		ma = str(h.get("variation_id") or "").strip()
		sl = int(h.get("quantity") or 0)
		g = int(round(float((gia or {}).get(ma) or 0)))
		if g <= 0:
			thieu.append(ma)
			continue
		tong += g * sl
	return tong, thieu


def quyet_phi_giao(tien_banh, nguong, tu_lay, bao_phi, du_hop=False):
	"""Phí khách trả và phí tiệm chịu cho một đơn. THUẦN.

	Bốn trạng thái, đúng như đã chốt ở mục 4 của #367:
	  tu_lay    khách tự lấy: phí 0, KHÔNG tính là ưu đãi miễn phí giao.
	  mien_phi  tiền bánh từ ngưỡng trở lên: khách trả 0, tiệm chịu phí Ahamove.
	  chinh_xac có báo giá Ahamove: khách trả đúng số đó.
	  chua_ro   Ahamove không báo được: KHÔNG coi là 0, Sales báo phí khi gọi.

	Ngưỡng trống hoặc 0 là tắt miễn phí. Đủ ngưỡng mà Ahamove lỗi thì khách
	vẫn trả 0 (điều đó chắc chắn), chỉ phần tiệm chịu là chưa rõ.
	du_hop: đơn đủ số hộp theo mùa được miễn phí giao (mien_phi_km.xet_hop), cùng luật bán kính.
	"""
	try:
		nguong = int(float(nguong or 0))
	except (TypeError, ValueError):
		nguong = 0
	tien_banh = int(tien_banh or 0)
	if tu_lay:
		return {"phi_khach": 0, "phi_ahamove": 0, "tiem_chiu": 0, "mien_phi": False, "trang_thai": "tu_lay"}
	phi = None
	if bao_phi and bao_phi.get("ok"):
		try:
			phi = int(bao_phi.get("total_fee") or 0)
		except (TypeError, ValueError):
			phi = None
		if not phi or phi <= 0:
			phi = None
	# v675: đủ ngưỡng tiền nhưng ngoài bán kính miễn phí thì trả phí như đơn thường.
	# Cờ ngoai_km_mien_phi do cửa tạo đơn gắn vào báo phí (mien_phi_km.gan_co).
	if (du_hop or (nguong > 0 and tien_banh >= nguong)) and not (bao_phi or {}).get("ngoai_km_mien_phi"):
		return {"phi_khach": 0, "phi_ahamove": phi, "tiem_chiu": phi or 0, "mien_phi": True, "trang_thai": "mien_phi"}
	if phi:
		return {"phi_khach": phi, "phi_ahamove": phi, "tiem_chiu": 0, "mien_phi": False, "trang_thai": "chinh_xac"}
	return {"phi_khach": None, "phi_ahamove": None, "tiem_chiu": 0, "mien_phi": False, "trang_thai": "chua_ro"}


def phan_loai_pancake(ma_http, du_lieu=None, loi_mang=False):
	"""Đọc phản hồi tạo đơn của Pancake ra một trong ba kết cục. THUẦN.

	da_nhan       có mã đơn: chắc chắn đơn đã vào Pancake.
	cho_doi_soat  mất phản hồi, lỗi máy chủ, hay trả về không đọc được: đơn CÓ
	              THỂ đã vào. Không tự gửi lại, để tác vụ đối soát đi tìm.
	tu_choi       Pancake nói rõ là không nhận (4xx, 429): chắc chắn chưa có
	              đơn, khách được báo gửi lại.
	"""
	if loi_mang:
		return {"ket_qua": "cho_doi_soat", "ly_do": "pancake_mat_phan_hoi"}
	try:
		ma_http = int(ma_http or 0)
	except (TypeError, ValueError):
		ma_http = 0
	if ma_http in (200, 201):
		if not isinstance(du_lieu, dict):
			return {"ket_qua": "cho_doi_soat", "ly_do": "pancake_tra_ve_la"}
		data = du_lieu.get("data") if isinstance(du_lieu.get("data"), dict) else du_lieu
		# Pancake tung doi ten truong ma don giua cac ban; API tao don tra
		# display_id duoi cai ten "id" (ghi chu cu trong don_hang.py).
		ma = data.get("id") or data.get("order_id") or data.get("system_id")
		if not ma:
			return {"ket_qua": "cho_doi_soat", "ly_do": "khong_ro_ma_don"}
		hien = data.get("display_id") or ma
		return {"ket_qua": "da_nhan", "pancake_id": str(ma), "pancake_display_id": str(hien)}
	if ma_http >= 500 or ma_http in (0, 408):
		return {"ket_qua": "cho_doi_soat", "ly_do": "pancake_loi_may_chu"}
	return {"ket_qua": "tu_choi", "ly_do": "pancake_tu_choi"}


def viet_tat_ten(ten):
	"""Tên trên trang biên nhận: chữ cái đầu của họ và tên đệm, giữ tên gọi.

	"Nguyễn Văn An" -> "N. V. An". Trang biên nhận mở được bằng đường dẫn, nên
	không in đủ họ tên, số điện thoại hay địa chỉ lên đó.
	"""
	ds = [x for x in str(ten or "").split() if x]
	if not ds:
		return ""
	if len(ds) == 1:
		return ds[0]
	return " ".join([x[0].upper() + "." for x in ds[:-1]] + [ds[-1]])


def khung_gio(ngay_nhan):
	"""("Thứ 5, 26/09", "13h - 15h") từ mốc ISO giờ bắt đầu khung. THUẦN."""
	t = str(ngay_nhan or "")
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}))?", t)
	if not m:
		return "", ""
	import datetime as _dt

	try:
		d = _dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
	except ValueError:
		return "", ""
	ngay = "%s, %02d/%02d" % (THU[d.weekday()], d.day, d.month)
	if m.group(4) is None:
		return ngay, ""
	gio = int(m.group(4))
	return ngay, "%dh - %dh" % (gio, gio + 2)


def dinh_tien(n):
	"""1250000 -> "1.250.000 đ"."""
	return "{:,}".format(int(n or 0)).replace(",", ".") + " đ"


def tom_tat_bien_nhan(ban_ghi, snapshot):
	"""Dữ liệu tối thiểu cho trang biên nhận. KHÔNG có số điện thoại, email
	hay địa chỉ giao: trang mở được bằng đường dẫn, ai cầm link là đọc được.
	"""
	ban_ghi = ban_ghi or {}
	snap = snapshot or {}
	tt = ban_ghi.get("trang_thai") or "Dang gui"
	# v589: ưu đãi từ ERP đã trừ khi tạo đơn (khuyen_mai.ap_web).
	uu = snap.get("uu_dai") or {}
	# v638: MỘT phép tính tiền đơn web (cùng số thu online, cổng thẻ, đối soát).
	tien = ttt.tien_ban_ghi(ban_ghi, snap)
	tien_banh, giam, tong = tien["tien_banh"], tien["giam"], tien["tong"]
	trang_thai_phi = tien["trang_thai_phi"]
	if trang_thai_phi == "tu_lay":
		nhan_phi = "Tự lấy, không tính phí"
	elif trang_thai_phi == "mien_phi":
		nhan_phi = "Miễn phí giao"
	elif tong is not None:
		nhan_phi = dinh_tien(tien["phi_khach"])
	else:
		nhan_phi = "Sales báo phí khi xác nhận"
	ngay, gio = khung_gio(snap.get("ngay_nhan"))
	if snap.get("tu_lay"):
		cach_nhan = "Tự lấy tại " + (snap.get("diem_lay_ten") or snap.get("dia_chi") or "cửa hàng")
	else:
		cach_nhan = "Giao tận nơi"
	cho = tt in ("Dang gui", "Cho doi soat")
	return {
		"ma": ban_ghi.get("name") or "",
		"trang_thai": NHAN_TRANG_THAI.get(tt, "Đang xác nhận"),
		"dang_xac_nhan": cho,
		"da_huy": tt == "Da huy",
		"cau": (
			# v662: đơn giao của quầy (WEBORDER) không qua Sales: quầy nhận khi tiền về.
			("Quầy %s nhận đơn ngay khi tiền về và báo giờ xong. Quầy hết món thì The Vagabond hoàn tiền cho quý khách."
				% ((snap.get("weborder") or {}).get("ten_diem") or "")).replace("Quầy  ", "Quầy ")
			if snap.get("weborder") and tt != "Da huy" else
			"The Vagabond đã nhận yêu cầu, Sales sẽ gọi xác nhận trong ít phút. Không cần đặt lại."
			if cho else (
				"Đơn này đã được huỷ. Nếu cần đặt lại, Quý khách vui lòng nhắn The Vagabond qua Zalo hoặc Messenger bên dưới."
				if tt == "Da huy" else
				"The Vagabond đã nhận đơn. Sales sẽ gọi xác nhận trong ít phút."
			)
		),
		"ten": viet_tat_ten((snap.get("nguoi_dat") or {}).get("ho_ten")),
		"mon": [
			{"ten": m.get("ten") or m.get("ma"), "sl": int(m.get("sl") or 0),
			 "thanh_tien": dinh_tien(int(m.get("gia") or 0) * int(m.get("sl") or 0)) if m.get("gia") else ""}
			for m in (snap.get("mon") or [])
		],
		"tien_banh": dinh_tien(tien_banh),
		"giam": ("- " + dinh_tien(giam)) if giam else "",
		"uu_dai": ", ".join(str(a.get("ten") or "") for a in (uu.get("ap") or []) if a.get("ten"))[:120] if giam else "",
		"phi_giao": nhan_phi,
		"tong": dinh_tien(tong) if tong is not None else "Chờ Sales báo phí giao",
		"ngay_nhan": ngay,
		"khung_gio": gio,
		"cach_nhan": cach_nhan,
		"thanh_toan": ttt.nhan_pt(ban_ghi.get("thanh_toan") or snap.get("thanh_toan")),
		# v638: khối thanh toán (phần thuần); bien_nhan_theo_token thêm tài khoản,
		# mã QR, khoá trang thẻ.
		"tt": ttt.khoi_bien_nhan(ban_ghi.get("thanh_toan") or snap.get("thanh_toan"), tien,
			ban_ghi.get("vgb_tt_trang_thai"), ban_ghi.get("vgb_tt_da_thu"), ban_ghi.get("vgb_tt_cach"), tt == "Da huy"),
		# v684 (BẢN 2 mục 3): thẻ ĐƠN HÀNG và NHẬN BÁNH của biên nhận mới, chốt từ
		# ảnh chụp đơn. Vẫn không có số điện thoại, địa chỉ (chỉ phường, tên viết tắt).
		"dong": bien_nhan_web.dong_don(snap),
		"nhan_banh": bien_nhan_web.nhan_banh(snap, viet_tat_ten),
	}


def fb_hop_le(v):
	"""Cookie _fbp / _fbc có đúng dạng Meta không. Sai dạng thì bỏ, không gửi."""
	return bool(RE_FB.match(str(v or "")))


def may_dat_ho(so_khach_khac):
	"""Một máy (cookie _fbp hay _fbc) đã đặt đơn cho số điện thoại khác thì là máy
	đặt hộ (Sales, quầy), không phải máy của khách. THUẦN."""
	return int(so_khach_khac or 0) >= 1


def sdt_quoc_te(sdt):
	"""0931224334 -> 84931224334, dạng Meta đòi trước khi băm. Không đọc được thì rỗng."""
	x = _chu_so(sdt)
	if x.startswith("84") and len(x) == 11:
		return x
	if x.startswith("0") and len(x) == 10:
		return "84" + x[1:]
	if len(x) == 9:
		return "84" + x
	return ""


def goi_su_kien(ten, event_id, luc_unix, gia_tri, ma_mon, sdt=None, email=None,
		fbp=None, fbc=None, trinh_duyet=None, ip=None, url=URL_TRANG):
	"""Một sự kiện Conversions API. THUẦN, không gửi gì.

	Số điện thoại và email BĂM trước khi rời máy chủ, đúng chuẩn Meta:
	điện thoại đủ mã nước không dấu cộng, email viết thường bỏ khoảng trắng.
	URL nguồn là trang đặt bánh, KHÔNG bao giờ là đường dẫn mang token.
	"""
	ud = {}
	ph = sdt_quoc_te(sdt)
	if ph:
		ud["ph"] = [bam(ph)]
	thu = str(email or "").strip().lower()
	if thu and "@" in thu:
		ud.update(em=[bam(thu)])
	if fb_hop_le(fbp):
		ud["fbp"] = str(fbp)
	if fb_hop_le(fbc):
		ud["fbc"] = str(fbc)
	if trinh_duyet:
		ud["client_user_agent"] = str(trinh_duyet)[:400]
	if ip:
		ud["client_ip_address"] = str(ip)[:64]
	ma = [str(x) for x in (ma_mon or []) if x]
	return {
		"event_name": ten,
		"event_time": int(luc_unix),
		"event_id": str(event_id),
		"action_source": "website",
		"event_source_url": url,
		"user_data": ud,
		"custom_data": {
			"value": int(gia_tri or 0),
			"currency": "VND",
			"content_ids": ma,
			"content_type": "product",
			"num_items": len(ma),
		},
	}


# Trạng thái Pancake bỏ qua, cùng nguồn với vagabond.lib.PANCAKE_BO_QUA (phần
# thuần không import lib để giữ tệp nạp được không cần Frappe).
PANCAKE_BO_QUA = frozenset({6, 7})


def _tt_pancake(tt):
	try:
		return int(tt)
	except (TypeError, ValueError):
		return None


def ghep_don_pancake(sdt, tao_luc, hang, dons, da_gan=(), truoc=600, sau=3600):
	"""Tìm đơn Pancake ứng với một bản ghi Chờ đối soát. THUẦN.

	Chỉ nhận khi có ĐÚNG MỘT đơn thoả cả ba: cùng số điện thoại, tạo trong
	khoảng [tao_luc - truoc, tao_luc + sau] giây, và cùng đúng danh sách món
	với số lượng. Hai đơn cùng thoả thì không đoán, để Sales ghép tay; ghép
	nhầm là gửi Purchase cho một đơn khác và gắn hoá đơn công ty nhầm khách.

	`dons` là đơn Pancake thô; `hang` là danh sách {"variation_id", "quantity"}
	theo MÃ HIỂN THỊ (BAWC00139), `da_gan` là mã đơn đã thuộc bản ghi khác.
	Trả (đơn, lý do): lý do là "khop", "khong_thay" hoặc "nhieu".
	"""
	from vagabond.ngay_pancake import unix_tu_iso

	muc = sorted("%s:%s" % (str(h.get("variation_id") or "").upper(), int(h.get("quantity") or 0)) for h in hang or [])
	so = _chu_so(sdt)[-9:]
	gan = set(str(x) for x in (da_gan or ()) if x)
	ung = []
	for o in dons or []:
		if not isinstance(o, dict):
			continue
		# Đơn Pancake đã huỷ hoặc đã xoá (6, 7) không phải ứng viên: ghép vào
		# là bản ghi thành Đã nhận, tắt báo Sales, cho một đơn không giao (Codex).
		if _tt_pancake(o.get("status")) in PANCAKE_BO_QUA:
			continue
		if str(o.get("id") or "") in gan or str(o.get("display_id") or "") in gan:
			continue
		if _chu_so(o.get("bill_phone_number"))[-9:] != so or not so:
			continue
		t = unix_tu_iso(o.get("inserted_at"))
		if t is None or not (tao_luc - truoc <= t <= tao_luc + sau):
			continue
		gom = {}
		for it in o.get("items") or []:
			vi = (it or {}).get("variation_info") or {}
			ma = str(vi.get("display_id") or "").strip().upper()
			if not ma:
				continue
			gom[ma] = gom.get(ma, 0) + int((it or {}).get("quantity") or 0)
		if sorted("%s:%s" % (k, v) for k, v in gom.items()) != muc:
			continue
		ung.append(o)
	if len(ung) == 1:
		return ung[0], "khop"
	return None, ("nhieu" if ung else "khong_thay")


def soan_tin_sales(ban_ghi, url=""):
	"""Tin cho nhóm Sales (Zalo từ v597) khi một đơn web quá 30 phút chưa ghép được."""
	b = ban_ghi or {}
	dong = [
		"ĐƠN WEB CHƯA VÀO PANCAKE: %s" % (b.get("name") or ""),
		"Khách %s, điện thoại %s." % (b.get("ho_ten") or "không tên", b.get("dien_thoai") or "không có"),
		# v613: tin đơn hàng không hiện tiền (anh Việt 27/10/2026).
		"Nhận %s." % (" ".join(x for x in khung_gio(b.get("ngay_nhan")) if x) or "chưa rõ"),
		"Máy chưa tìm thấy đơn này bên Pancake sau %d phút. Sales gọi khách xác nhận, tạo đơn tay nếu cần, rồi điền mã đơn Pancake vào bản ghi." % PHUT_BAO_SALES,
	]
	if url:
		dong.append(url)
	return "\n".join(dong)



# Ô do máy sinh ra lúc gửi đơn: người sửa tay trên Desk không được đổi, vì
# đổi token_hash là khoá trang biên nhận của khách, đổi snapshot hay tiền là
# sửa lại lịch sử một đơn khách đã gửi.
KHONG_DOI = ("token_hash", "muoi", "khoa_chong_trung", "event_id_gui_don", "event_id_mua_hang",
	"snapshot", "tien_banh", "phi_khach", "phi_ahamove", "dien_thoai", "ho_ten", "ngay_nhan",
	# v638: người giới thiệu và % chốt lúc khách gửi đơn. Đổi người chỉ qua cửa
	# quản lý trên app (gioi_thieu.doi_nguoi), có ghi vết.
	"vgb_nguoi_gioi_thieu", "vgb_pt_gioi_thieu")


def gia_tri_giong(a, b):
	"""Hai giá trị của cùng một ô có như nhau không, bỏ qua cách viết. THUẦN.

	Form Desk gửi lại 650000 trong khi CSDL giữ 650000.0, và giờ có thể thêm
	phần lẻ của giây. So chuỗi thẳng thì người chỉ bấm Lưu cũng bị chặn oan.
	"""
	if a in (None, "") and b in (None, ""):
		return True
	if isinstance(a, (int, float)) or isinstance(b, (int, float)):
		try:
			return abs(float(a) - float(b)) < 0.0001
		except (TypeError, ValueError):
			return False
	sa, sb = str(a if a is not None else "").strip(), str(b if b is not None else "").strip()
	if re.match(r"^\d{4}-\d{2}-\d{2}", sa) and re.match(r"^\d{4}-\d{2}-\d{2}", sb):
		return sa.replace("T", " ")[:19] == sb.replace("T", " ")[:19]
	return sa == sb


def chuyen_hop_le(cu, moi, co_ma_pancake, may=False):
	"""Người sửa tay được chuyển trạng thái nào. THUẦN.

	Máy (luồng tạo đơn, đối soát, hook hoá đơn) đi mọi đường. Người thì chỉ:
	  Chờ đối soát hoặc Đang gửi -> Đã nhận, khi đã điền mã đơn Pancake;
	  mọi trạng thái chưa ghi sổ -> Đã huỷ.
	Không ai tay được đặt Đã ghi sổ: trạng thái đó chỉ đến từ hoá đơn thật,
	và kéo theo sự kiện Purchase gửi Meta.
	"""
	if cu == moi or may:
		return True
	if moi == "Da huy":
		return cu != "Da ghi so"
	if moi == "Da nhan":
		return cu in ("Cho doi soat", "Dang gui") and bool(co_ma_pancake)
	return False


# ---------------------------------------------------------------------------
import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

try:
	from frappe.utils.synchronization import filelock
except Exception:  # pragma: no cover
	import contextlib

	@contextlib.contextmanager
	def filelock(ten, timeout=30, **kw):
		yield

from vagabond.lib import cfg, cfg_o, key
from vagabond import loi_gian, mien_phi_km


def _khoa_bi_mat():
	from frappe.utils.password import get_encryption_key

	return (get_encryption_key() + ":vagabond-don-web").encode("utf-8")


def nguong_mien_phi():
	"""Ngưỡng miễn phí giao đọc từ Vagabond Settings. Ô trống là tắt."""
	v = cfg_o("mien_phi_giao_tu")
	try:
		return int(float(v or 0))
	except (TypeError, ValueError):
		return 0


RE_ZALO_SO_DIEN_THOAI = re.compile(r"/\+?[0-9]{8,12}/?")


def la_zalo_so_dien_thoai(u):
	"""Link zalo.me trỏ vào SỐ ĐIỆN THOẠI (zalo.me/0931224334). THUẦN.

	Số cá nhân hay tắt "cho người lạ tìm qua số điện thoại": khách bấm là Zalo
	báo "Trang này không tìm thấy" (anh Việt 04/11/2026, nút Nhắn Zalo trên biên
	nhận đặt bánh). Link OA (zalo.me/thevagabondsaigon) luôn mở được."""
	try:
		x = urlsplit(str(u or "").strip())
	except ValueError:
		return False
	return (x.hostname or "").lower() in ("zalo.me", "www.zalo.me") and bool(RE_ZALO_SO_DIEN_THOAI.fullmatch(x.path or ""))


def chon_link_zalo(web_zalo, dien_thoai, link_oa):
	"""Một nguồn cho nút "Nhắn Zalo" (biên nhận, chân trang, đặt bàn). THUẦN.

	Ưu tiên: link Zalo trong Settings nếu KHÔNG phải link số điện thoại; rồi link
	OA của khối "Zalo OA" đang hiện trên web; cuối cùng mới tới link số điện thoại
	(không có gì khác thì còn hơn không có nút)."""
	z = str(web_zalo or "").strip()
	oa = str(link_oa or "").strip()
	if z and not la_zalo_so_dien_thoai(z):
		return z
	if oa:
		return oa
	if z:
		return z
	so = _chu_so(dien_thoai)
	return ("https://zalo.me/" + so) if so else ""


def _link_zalo_oa(khoi=None):
	"""Link của khối "Zalo OA" đang hiện trên bản web công khai, đã qua cùng phép
	kiểm OA của Editor. Đọc lỗi thì trả rỗng: nút Zalo không được làm hỏng trang."""
	try:
		if khoi is None:
			from vagabond import noi_dung_web
			khoi = noi_dung_web._ban_cong_khai().get("khoi") or []
		for k in khoi:
			if isinstance(k, dict) and k.get("loai") == "zalo_oa" and k.get("hien"):
				u = str(k.get("lien_ket") or "").strip()
				x = urlsplit(u)
				if x.scheme == "https" and (x.hostname or "").lower() == "zalo.me" and not la_zalo_so_dien_thoai(u):
					return u
	except Exception:
		return ""
	return ""


def lien_he(khoi=None):
	"""Số điện thoại, email, mạng xã hội cho chân trang. Anh Việt điền ở Settings.
	`khoi`: các khối nội dung web công khai nếu bên gọi đã đọc sẵn (đỡ một lượt đọc)."""
	dt = str(cfg_o("web_dien_thoai") or "").strip()
	zalo = chon_link_zalo(cfg_o("web_zalo"), dt, _link_zalo_oa(khoi))
	return {
		"dien_thoai": dt,
		"dien_thoai_so": _chu_so(dt),
		"email": str(cfg_o("web_email") or "").strip(),
		"zalo": zalo,
		"messenger": str(cfg_o("web_messenger") or "").strip(),
		"facebook": str(cfg_o("web_facebook") or "").strip(),
		"instagram": str(cfg_o("web_instagram") or "").strip(),
		"tiktok": str(cfg_o("web_tiktok") or "").strip(),
	}


def pixel_id():
	return re.sub(r"[^0-9]", "", str(cfg_o("meta_pixel_id") or ""))


@frappe.whitelist(allow_guest=True)
def cau_hinh_web():
	"""Cấu hình công khai cho trang đặt bánh. KHÔNG bao giờ có token CAPI."""
	from vagabond import gioi_thieu, noi_dung_web
	from vagabond.onepay import dung_duoc

	return {
		# v638: cổng thẻ tắt thì bước đặt bánh ẩn hai cách thẻ.
		"onepay": 1 if dung_duoc() else 0,
		# v638: công tắc Hoa hồng giới thiệu tắt thì trang đặt bánh ẩn ô Mã giới thiệu.
		"gioi_thieu": 1 if gioi_thieu.bat() else 0,
		"pixel_id": pixel_id(),
		"mien_phi_tu": nguong_mien_phi(),
		# v675: miễn phí giao chỉ trong bán kính này (km), 0 là không giới hạn.
		"mien_phi_km": mien_phi_km.doc(),
		# 28/12/2026: mức riêng theo số hộp của mùa đang bán (hộp Tết từ 5 hộp).
		"mien_phi_hop": mien_phi_km.hop_dang_ap(),
		"lien_he": lien_he(),
		"phap_nhan": PHAP_NHAN,
		"chinh_sach": noi_dung_web.chinh_sach_dang_hien(),
		"quan": [{"ma": q["ma"], "ten": q["ten"], "lat": q["lat"], "lng": q["lng"]} for q in QUAN],
		# v684 (BẢN 2 mục 2.3): bảng phường mới cho ô Phường giao (tên, quận cũ,
		# phường cũ để gõ tìm). Không có phí: phí dự kiến hỏi riêng theo phường.
		"phuong": phuong_giao.danh_sach(),
		# v681: giá hiện hành của thiệp ép kim (món BAPK00002 trên ERPNext). Trang
		# khách chỉ hiện số này; tiền thật máy chủ tính lại ở tao_don.
		"gia_thiep_ep_kim": gia_thiep_ep_kim(),
		# v731: bảng màu bánh theo mã bánh (bánh Candle), đọc từ danh mục món. Trang
		# khách chỉ hiện; dòng món màu và tiền thật máy chủ chốt lại ở tao_don.
		"mau_banh": _mau_banh_web(),
	}


def _mau_banh_web():
	from vagabond import mau_banh

	return mau_banh.cho_web(mau_banh.doc_bang_an_toan())


def gia_thiep_ep_kim():
	"""Giá bán hiện hành của thiệp ép kim, None khi chưa có món (trang dùng số tạm)."""
	from vagabond.chiec_banh import MA_THIEP_EP_KIM

	try:
		g = frappe.db.get_value("Item", MA_THIEP_EP_KIM, "standard_rate")
	except Exception:
		return None
	return int(float(g)) if g is not None else None


def tim_trung(khoa):
	"""Bản ghi còn hiệu lực cùng khoá trong 15 phút gần nhất, hoặc None."""
	tu = add_to_date(now_datetime(), minutes=-PHUT_CHONG_TRUNG)
	ds = frappe.get_all(
		DOCTYPE,
		filters={"khoa_chong_trung": khoa, "creation": [">=", tu], "trang_thai": ["in", list(TRANG_THAI_CON_HIEU_LUC)]},
		fields=["name"],
		order_by="creation desc",
		limit_page_length=1,
		ignore_permissions=True,
	)
	return frappe.get_doc(DOCTYPE, ds[0]["name"]) if ds else None


def khoa_ghi(khoa):
	"""Khoá tệp theo khoá chống trùng, để hai lần bấm cùng lúc không cùng lọt."""
	return filelock("vgb_don_web_" + str(khoa)[:24], timeout=20)


def tao_ban_ghi(nonce, truong):
	"""Ghi bản ghi trạng thái Đang gửi. Bên gọi commit ngay sau đó.

	`truong` là các ô nghiệp vụ; muối, token, event_id do hàm này tự sinh,
	không nhận từ bên ngoài.
	"""
	d = frappe.new_doc(DOCTYPE)
	d.update(truong)
	d.trang_thai = "Dang gui"
	d.muoi = sinh_muoi()
	d.event_id_gui_don = sinh_event_id()
	d.event_id_mua_hang = sinh_event_id()
	d.token_hash = bam(sinh_token(_khoa_bi_mat(), d.muoi, nonce))
	# v638: số khách gõ ở ô Mã giới thiệu (ảnh chụp gioi_thieu_sdt) ra người giới
	# thiệu và % chốt lúc đặt. Hàm tự nuốt lỗi: không bao giờ chặn đơn khách.
	from vagabond import gioi_thieu
	gioi_thieu.gan_cho_don_web(d)
	d.insert(ignore_permissions=True)
	return d


def token_cua(ban_ghi, nonce):
	return sinh_token(_khoa_bi_mat(), ban_ghi.muoi, nonce)


def cap_nhat_sau_pancake(ban_ghi, kq):
	"""Ghi kết cục của lần gọi Pancake lên bản ghi. Bên gọi commit."""
	ban_ghi.reload()
	if kq["ket_qua"] == "da_nhan":
		ban_ghi.trang_thai = "Da nhan"
		ban_ghi.pancake_id = kq.get("pancake_id")
		ban_ghi.pancake_display_id = kq.get("pancake_display_id")
		ban_ghi.ly_do = ""
	elif kq["ket_qua"] == "cho_doi_soat":
		ban_ghi.trang_thai = "Cho doi soat"
		ban_ghi.ly_do = kq.get("ly_do") or ""
	else:
		ban_ghi.trang_thai = "Da huy"
		ban_ghi.ly_do = kq.get("ly_do") or "pancake_tu_choi"
	# on_update cua doctype tu tao yeu cau hoa don cong ty khi sang Da nhan.
	ban_ghi.save(ignore_permissions=True)


def luu_hoa_don_cong_ty(ban_ghi):
	"""Yêu cầu hoá đơn công ty gắn với bản ghi đơn web (#367 mục 1).

	Trước đây `_luu_hoa_don` commit riêng ngay sau Pancake, không dính gì tới
	đơn; đơn mất phản hồi thì yêu cầu hoá đơn mất theo. Nay giữ trong ảnh chụp
	của bản ghi, và chỉ tạo `Vagabond Hoa Don` khi đã có mã đơn Pancake, vì kế
	toán tra yêu cầu theo đúng mã đó (`ban_hang._yeu_cau_xhd_dung_don`).
	"""
	if ban_ghi.hoa_don_cong_ty or not ban_ghi.pancake_display_id:
		return
	snap = json.loads(ban_ghi.snapshot or "{}")
	hd = snap.get("hoa_don") or None
	# v1121: đơn vị không có mã số thuế thì chỉ cần tên.
	if not hd or not (_chu_so(hd.get("tax_code")) or (hd.get("name") or "").strip()):
		return
	ma_don = str(ban_ghi.pancake_display_id)
	ten = frappe.db.get_value("Vagabond Hoa Don", {"ma_don": ma_don}, "name")
	if not ten:
		doc = frappe.new_doc("Vagabond Hoa Don")
		doc.ma_don = ma_don
		doc.ma_so_thue = _chu_so(hd.get("tax_code"))
		doc.ten_cong_ty = (hd.get("name") or "").strip()
		doc.dia_chi = (hd.get("address") or "").strip()
		doc.email = (hd.get("email") or "").strip()
		doc.tinh_trang = "Chua xuat"
		doc.insert(ignore_permissions=True)
		ten = doc.name
	frappe.db.set_value(DOCTYPE, ban_ghi.name, "hoa_don_cong_ty", ten, update_modified=False)


def phan_hoi(ban_ghi, nonce, trung=False):
	"""Câu trả lời cho trình duyệt sau khi gửi đơn."""
	snap = json.loads(ban_ghi.snapshot or "{}")
	phi = snap.get("phi") or {}
	return {
		"ok": 1,
		"trung": 1 if trung else 0,
		"ma_yeu_cau": ban_ghi.name,
		"duong_dan": "/banh/xong/" + token_cua(ban_ghi, nonce),
		"trang_thai": ban_ghi.trang_thai,
		"ma_don": ban_ghi.pancake_display_id or "",
		"phi_giao": phi.get("phi_khach"),
		"trang_thai_phi": phi.get("trang_thai") or "",
		"mien_phi": 1 if phi.get("mien_phi") else 0,
		"da_gui_hoa_don": 1 if snap.get("hoa_don") else 0,
	}


def xep_capi(ten, loai, ip=None, ua=None, sau_commit=False):
	"""Xếp việc gửi sự kiện Meta. Chưa cấu hình Pixel hay token thì thôi.

	Lỗi xếp hàng chỉ ghi nhật ký: đơn khách đã lưu rồi, không được hỏng theo.
	"""
	try:
		if getattr(frappe.flags, "vagabond_kiem_that", False):
			return
		if not pixel_id() or not key(cfg(), "meta_capi_token"):
			return
		# sau_commit=True khi goi tu giua mot giao dich (hook ghi so hoa don):
		# job chi duoc chay sau khi hoa don that su vao so. Goi tu tao_don thi
		# ban ghi DA commit roi, xep ngay; cho commit tiep theo la co the khong
		# bao gio toi, vi request co the ket thuc ma khong ghi them gi.
		frappe.enqueue("vagabond.don_web.gui_capi", queue="short", ten=ten, loai=loai, ip=ip, ua=ua,
			enqueue_after_commit=bool(sau_commit))
	except Exception:
		frappe.log_error(title="Don web: chua xep duoc su kien Meta",
			message="Ban ghi %s su kien %s. Kiem tra hang doi." % (ten, loai))


def _unix(dt):
	"""Mốc unix của một giờ Frappe. Frappe giữ giờ KHÔNG khai múi theo múi giờ
	hệ thống (Asia/Ho_Chi_Minh), còn tiến trình máy chủ có thể chạy UTC: gọi
	thẳng .timestamp() là lệch 7 tiếng, Meta từ chối event_time ở tương lai
	và phép ghép đơn Pancake trượt khung giờ."""
	from zoneinfo import ZoneInfo

	d = get_datetime(dt)
	if d.tzinfo is None:
		try:
			mui = frappe.utils.get_system_timezone() or "Asia/Ho_Chi_Minh"
		except Exception:
			mui = "Asia/Ho_Chi_Minh"
		d = d.replace(tzinfo=ZoneInfo(mui))
	return int(d.timestamp())


def _so_khach_cung_may(ten, fbp, fbc, sdt, ngay=30):
	"""Số số điện thoại KHÁC đã đặt web từ cùng cookie Meta trong 30 ngày."""
	khoa = [(o, v) for o, v in (("fbp", fbp), ("fbc", fbc)) if fb_hop_le(v)]
	if not khoa:
		return 0
	dk = " or ".join("%s=%%s" % o for o, _ in khoa)
	r = frappe.db.sql("""select count(distinct dien_thoai) from `tab%s`
		where name!=%%s and (%s) and ifnull(dien_thoai,'')!=%%s and creation >= %%s""" % (DOCTYPE, dk),
		tuple([ten] + [v for _, v in khoa] + [str(sdt or ""), add_to_date(now_datetime(), days=-ngay)]))
	return int((r and r[0][0]) or 0)


def _may_dat_ho_don(b):
	"""Đơn này đặt từ máy đã đặt cho số khác. Đọc hỏng thì coi như máy khách."""
	try:
		return may_dat_ho(_so_khach_cung_may(b.get("name"), b.get("fbp"), b.get("fbc"), b.get("dien_thoai")))
	except Exception:
		return False


def gui_capi(ten, loai, ip=None, ua=None):
	"""Gửi một sự kiện Conversions API, thử lại ba lần giãn cách.

	Lỗi chỉ ghi Error Log với mã bản ghi và mã HTTP: KHÔNG ghi token, không
	ghi dữ liệu khách. Đã gửi một lần thì không gửi lại (cờ thời điểm).
	"""
	import time

	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	px = pixel_id()
	tk = key(cfg(), "meta_capi_token")
	if not (px and tk) or loai not in ("GuiDon", "Purchase"):
		return
	d = frappe.get_doc(DOCTYPE, ten)
	truong = "capi_gui_don_luc" if loai == "GuiDon" else "capi_mua_hang_luc"
	if d.get(truong):
		return
	snap = json.loads(d.snapshot or "{}")
	nguoi = snap.get("nguoi_dat") or {}
	ma_mon = [m.get("ma") for m in (snap.get("mon") or [])]
	if loai == "GuiDon":
		ev, luc, gia_tri = d.event_id_gui_don, _unix(d.creation), d.tien_banh
	else:
		ev, luc, gia_tri = d.event_id_mua_hang, _unix(d.ghi_so_luc or now_datetime()), d.gia_tri_ghi_so
	fbp, fbc, ua_gui, ip_gui = d.fbp, d.fbc, ua or d.trinh_duyet, ip
	if may_dat_ho(_so_khach_cung_may(ten, d.fbp, d.fbc, d.dien_thoai)):
		# v762: máy này đã đặt cho khách khác (Sales đặt web hộ). Gửi cookie, IP
		# của máy Sales thì Meta tưởng Sales là người mua và học sai. Chỉ gửi số
		# điện thoại khách đã băm.
		fbp = fbc = ua_gui = ip_gui = None
	goi = goi_su_kien(loai, ev, luc, gia_tri, ma_mon, sdt=nguoi.get("dien_thoai"), email=nguoi.get("email"),
		fbp=fbp, fbc=fbc, trinh_duyet=ua_gui, ip=ip_gui)
	than = {"data": [goi]}
	ma_thu = str(cfg_o("meta_test_event_code") or "").strip()
	if ma_thu:
		than["test_event_code"] = ma_thu
	from vagabond import meta_graph
	phien = meta_graph.chon(cfg_o("meta_graph_phien_ban"))
	url = "https://graph.facebook.com/%s/%s/events" % (phien, px)
	loi = ""
	import requests

	for cho in (0, 5, 20):
		if cho:
			time.sleep(cho)
		try:
			r = requests.post(url, params={"access_token": tk}, json=than, timeout=10)
		except Exception as e:
			loi = "không nối được (%s)" % type(e).__name__
			continue
		if r.status_code == 200:
			frappe.db.set_value(DOCTYPE, ten, {truong: now_datetime(), "capi_loi": ""}, update_modified=False)
			frappe.db.commit()
			return
		thong_bao = ""
		try:
			thong_bao = str(((r.json() or {}).get("error") or {}).get("message") or "")[:200]
		except Exception:
			pass
		loi = "HTTP %s %s" % (r.status_code, thong_bao)
		if 400 <= r.status_code < 500 and r.status_code != 429:
			break
	frappe.db.set_value(DOCTYPE, ten, "capi_loi", ("%s: %s" % (loai, loi))[:300], update_modified=False)
	# v988: mã truy cập hỏng thì MỌI đơn đều lỗi như nhau. Từng đơn đã có ô capi_loi; Error Log một dòng.
	loi_gian.ghi("Don web: chua gui duoc su kien Meta", "Ban ghi %s, su kien %s: %s" % (ten, loai, loi), fr=frappe)
	frappe.db.commit()


GHI_CHU_DON_WEB = "Đơn web %s"


def _noi_uu_dai_hoa_don(ten, si_name):
	"""Codex #461 vòng 2: nối lượt ưu đãi và mã đã giữ cho đơn web với hoá đơn.
	Nuốt lỗi riêng: không được chặn ghi sổ, cũng không được chặn Purchase."""
	try:
		from vagabond import khuyen_mai
		khuyen_mai.gan_hoa_don_web(GHI_CHU_DON_WEB % ten, si_name)
	except Exception:
		frappe.log_error(title="Don web: noi uu dai voi hoa don", message=frappe.get_traceback())


def doi_soat_uu_dai_hoa_don():
	"""Nối lại ưu đãi v589 nếu hook hoá đơn từng gặp lỗi tạm thời.

	Chạy mỗi giờ để báo cáo không thiếu liên kết quá lâu nhưng không chen vào
	nhịp đồng bộ đơn năm phút. Dấu ``uu_dai`` trong snapshot giới hạn đúng các
	đơn sinh từ giao thức v589, nên tuyệt đối không quét ngược dữ liệu cũ.
	"""
	from vagabond import khuyen_mai
	ds = frappe.db.sql(
		"select name, sales_invoice from `tabVagabond Don Web` "
		"where trang_thai='Da ghi so' and ifnull(sales_invoice, '')<>'' "
		"and snapshot like %s and (exists (select 1 from `tabVagabond CTKM Su Dung` sd "
		"where sd.ghi_chu=concat('Đơn web ', `tabVagabond Don Web`.name) and sd.kenh='Website' "
		"and ifnull(sd.da_tra, 0)=0 and ifnull(sd.hoa_don, '')='') or exists ("
		"select 1 from `tabVagabond Voucher` v where v.ghi_chu=concat('Đơn web ', `tabVagabond Don Web`.name) "
		"and v.trang_thai='Da dung' and v.hoa_don is null))",
		('%\"uu_dai\"%',), as_dict=True)
	for d in ds:
		try:
			khuyen_mai.gan_hoa_don_web(GHI_CHU_DON_WEB % d["name"], d["sales_invoice"])
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Don web: doi soat uu dai voi hoa don", message=frappe.get_traceback())


def khi_ghi_so_hoa_don(doc, method=None):
	"""Hook Sales Invoice on_submit: đơn web về tới hoá đơn thật thì báo Meta Purchase.

	Chỉ một câu truy vấn có chỉ mục, và nuốt mọi lỗi: ghi sổ hoá đơn quan
	trọng hơn đo quảng cáo nhiều lần, không được để hook này chặn ghi sổ.
	"""
	try:
		if getattr(frappe.flags, "vagabond_kiem_that", False):
			return
		# Hoa don tra hang mang lai ma Pancake cua don goc: khong phai mot lan
		# mua moi, khong duoc de len hoa don goc hay gui Purchase lan nua.
		if doc.get("is_return"):
			return
		ma = [str(x).strip() for x in (doc.get("custom_pancake_id"), doc.get("custom_pancake_display_id")) if str(x or "").strip()]
		if not ma:
			return
		ten = (frappe.db.get_value(DOCTYPE, {"pancake_display_id": ["in", ma]}, "name")
			or frappe.db.get_value(DOCTYPE, {"pancake_id": ["in", ma]}, "name"))
		if not ten or frappe.db.get_value(DOCTYPE, ten, "trang_thai") == "Da ghi so":
			return
		frappe.db.set_value(DOCTYPE, ten, {
			"trang_thai": "Da ghi so",
			"sales_invoice": doc.name,
			"ghi_so_luc": now_datetime(),
			"gia_tri_ghi_so": int(round(float(doc.get("grand_total") or 0))),
		}, update_modified=False)
		_noi_uu_dai_hoa_don(ten, doc.name)
		xep_capi(ten, "Purchase", sau_commit=True)
	except Exception:
		frappe.log_error(title="Don web: hook ghi so hoa don", message=frappe.get_traceback())


def bien_nhan_theo_token(token):
	"""Dữ liệu trang biên nhận, hoặc None nếu token sai hay không tồn tại."""
	if not token_hop_le(token):
		return None
	ds = frappe.get_all(DOCTYPE, filters={"token_hash": bam(token)},
		fields=["name", "trang_thai", "tien_banh", "trang_thai_phi", "snapshot", "thanh_toan",
			"event_id_gui_don", "creation", "fbp", "fbc", "dien_thoai", "pancake_id"],
		limit_page_length=1, ignore_permissions=True)
	if not ds:
		return None
	b = ds[0]
	snap = json.loads(b.get("snapshot") or "{}")
	# v1347: khách đổi cửa hàng lấy bánh thì biên nhận ghi nơi mới; đọc hỏng thì giữ ảnh chụp, không mất biên nhận.
	try:
		from vagabond import don_erp

		snap = don_erp.diem_lay_moi(b.get("pancake_id"), snap)
	except Exception:
		try:
			frappe.log_error(frappe.get_traceback(), "Biên nhận: đọc cửa hàng lấy bánh")
		except Exception:
			pass
	tt = tom_tat_bien_nhan(b, snap)
	# v638: khối thanh toán đầy đủ (ô thu online, mã QR, khoá trang thẻ). Đọc
	# riêng: ô mới chưa dựng (trước migrate) hay cấu hình hỏng không được làm
	# mất biên nhận, chỉ mất khối thanh toán.
	try:
		from vagabond import thanh_toan_web

		d = thanh_toan_web._doc(b["name"])
		if d:
			tt["tt"] = thanh_toan_web.khoi_thanh_toan(d, snap)
	except Exception:
		try:
			frappe.log_error(frappe.get_traceback(), "don_web: khối thanh toán biên nhận")
		except Exception:
			pass
	# v684: ảnh món cho thẻ ĐƠN HÀNG; đọc hỏng thì chỉ mất ảnh, không mất biên nhận.
	try:
		tt["anh"] = anh_mon_bien_nhan(bien_nhan_web.ma_can_anh(tt.get("dong")))
	except Exception:
		tt["anh"] = {}
	return {
		"bien_nhan": tt,
		"su_kien": {
			"event_id": b.get("event_id_gui_don"),
			"gia_tri": int(b.get("tien_banh") or 0),
			"ma_mon": [m.get("ma") for m in (snap.get("mon") or []) if m.get("ma")],
			# v664 (Codex #575): GA4 cần số lượng, ba bánh cùng mã là quantity 3.
			"mon_sl": mon_su_kien(snap),
			"ban": b.get("trang_thai") != "Da huy",
			# v762 (Codex #698): máy đặt hộ (Sales đặt cho khách) không bắn Pixel
			# GuiDon: Meta sẽ coi máy Sales là người mua. CAPI vẫn gửi số khách.
			"meta": not _may_dat_ho_don(b),
		},
	}


RE_ANH_MON = re.compile(r"^/files/[A-Za-z0-9][A-Za-z0-9._ ()%-]{0,150}\.(?:png|jpe?g|webp)$", re.I)


def anh_mon_bien_nhan(ma_mon):
	"""{mã món: ảnh} cho thẻ ĐƠN HÀNG của biên nhận (v684). Chỉ nhận ảnh /files/ của
	danh mục; ảnh lạ hay trống thì bỏ, trang hiện ô trống."""
	ma = [str(m) for m in ma_mon or [] if m][:30]
	if not ma:
		return {}
	ra = {}
	for r in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"], ignore_permissions=True):
		if RE_ANH_MON.match(str(r.get("image") or "")):
			ra[r["name"]] = r["image"]
	return ra


def mon_su_kien(snap):
	"""Món của đơn cho sự kiện đo lường: [{"ma", "sl"}], gộp dòng cùng mã. THUẦN."""
	gop = {}
	for m in (snap or {}).get("mon") or []:
		ma = str((m or {}).get("ma") or "").strip()
		if not ma:
			continue
		try:
			sl = int(float((m or {}).get("sl") or 0))
		except (TypeError, ValueError):
			sl = 0
		gop[ma] = gop.get(ma, 0) + max(sl, 1)
	return [{"ma": k, "sl": v} for k, v in gop.items()]


LO_DOI_SOAT = 100
KHOA_CON_TRO = "vagabond:don_web:con_tro_doi_soat"


def _dang_cho():
	"""Bản ghi cần đối soát: Chờ đối soát, hoặc Đang gửi quá 2 phút (tiến
	trình chết giữa lúc gọi Pancake thì bản ghi kẹt ở Đang gửi mãi mãi).

	Mỗi nhịp tối đa hai lô: lô ưu tiên các bản quá hạn báo Sales chưa báo, và
	một lô tối đa LO_DOI_SOAT bản theo con trỏ ngày tạo xoay vòng
	(Codex ee3b339, 495cbcf): cắt cố định 200 bản cũ nhất thì bản mới bị bỏ đói,
	còn lấy hết thì một nhịp không có chặn trên khi tồn đọng lớn. Con trỏ nằm
	trong cache; mất cache thì chỉ bắt đầu lại từ bản cũ nhất, không sai."""
	now = now_datetime()
	cache = frappe.cache()
	con_tro = cache.get_value(KHOA_CON_TRO)
	fields = ["name", "trang_thai", "creation", "dien_thoai", "ho_ten", "tien_banh", "ngay_nhan",
		"snapshot", "da_bao_sales_luc"]

	def lay(sau):
		loc = [["trang_thai", "in", ["Cho doi soat", "Dang gui"]], ["creation", ">=", add_to_date(now, days=-2)]]
		if sau:
			loc.append(["creation", ">", sau])
		return frappe.get_all(DOCTYPE, filters=loc, fields=fields, order_by="creation asc",
			limit_page_length=LO_DOI_SOAT, ignore_permissions=True)

	# Lô ưu tiên (Codex 42f6cbd): bản đã quá hạn báo Sales mà CHƯA báo đi trước,
	# độc lập với con trỏ, để hạn 30 phút không phụ thuộc độ dài vòng xoay. Báo
	# xong thì bản đó rời lô này, nên lô tự rút dần.
	uu_tien = frappe.get_all(DOCTYPE, filters=[
		["trang_thai", "in", ["Cho doi soat", "Dang gui"]], ["creation", ">=", add_to_date(now, days=-2)],
		["creation", "<=", moc_bao_sales(now)], ["da_bao_sales_luc", "is", "not set"]],
		fields=fields, order_by="creation asc", limit_page_length=LO_DOI_SOAT, ignore_permissions=True)
	ds = lay(con_tro)
	if con_tro and not ds:
		ds = lay(None)
	# Đủ một lô thì nhịp sau đi tiếp từ bản cuối; thiếu lô là đã tới cuối, quay lại đầu.
	cache.set_value(KHOA_CON_TRO, ds[-1]["creation"] if len(ds) >= LO_DOI_SOAT else None, expires_in_sec=3 * 86400)
	da = {r["name"] for r in uu_tien}
	ds = list(uu_tien) + [r for r in ds if r["name"] not in da]
	moc = add_to_date(now, minutes=-2)
	return [r for r in ds if r["trang_thai"] == "Cho doi soat" or get_datetime(r["creation"]) <= moc]


def _log_ben(tieu_de, noi_dung):
	"""Ghi Error Log rồi commit ngay (Codex 2995bbc). log_error của Frappe chèn
	vào CÙNG giao dịch, nên rollback của một bản ghi hỏng phía sau xoá luôn các
	log đã ghi trước đó trong nhịp. Mọi log của nhịp đối soát đi qua đây; chỉ
	gọi ở chỗ không còn ghi dở dang nào (trước vòng lặp, hoặc ngay sau rollback)."""
	frappe.log_error(title=tieu_de, message=noi_dung)
	frappe.db.commit()


def doi_soat_tu_dong():
	"""Nhịp 5 phút: tìm đơn Pancake cho bản ghi chưa có mã, quá 30 phút báo Sales."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	try:
		ds = _dang_cho()
		if not ds:
			return
		from vagabond.kiem_banh import LoiPancake, _keo_don

		c = cfg()
		k = key(c, "pancake_api_key")
		if not (k and c.pancake_shop_id):
			# Codex 46b7a9a: thiếu khoá hay mã shop Pancake thì không ghép được,
			# nhưng KHÔNG bỏ về: lên tiếng bằng Error Log (giãn 6 giờ) và vẫn cho
			# các bản ghi quá giờ đi lối báo Sales, không gọi Pancake.
			_bao_cau_hinh_thieu(TIEU_DE_THIEU_PANCAKE,
				"Vagabond Settings thieu pancake_api_key hoac pancake_shop_id, nen don web khong doi soat duoc "
				"voi Pancake. Don qua %d phut van duoc bao nhom Sales. Dien lai cau hinh Pancake." % PHUT_BAO_SALES)
			dons = []
		else:
			dau = min(_unix(r["creation"]) for r in ds) - 600
			cuoi = _unix(now_datetime()) + 60
			try:
				dons = _keo_don(c, k, "inserted_at", dau, cuoi)
			except LoiPancake as e:
				_log_ben("Don web: doi soat chua keo duoc Pancake", str(e)[:500])
				dons = []
		gan = set(frappe.get_all(DOCTYPE, filters={"pancake_display_id": ["is", "set"],
			"creation": [">=", add_to_date(now_datetime(), days=-3)]}, pluck="pancake_display_id",
			ignore_permissions=True))
		gan |= set(frappe.get_all(DOCTYPE, filters={"pancake_id": ["is", "set"],
			"creation": [">=", add_to_date(now_datetime(), days=-3)]}, pluck="pancake_id",
			ignore_permissions=True))
		for r in ds:
			# Mỗi bản ghi tự chịu lỗi của mình: một snapshot hỏng không được
			# chặn các bản ghi sau đó khỏi ghép hoặc báo Sales (Codex).
			try:
				_doi_soat_mot(r, dons, gan)
			except Exception:
				frappe.db.rollback()
				_log_ben("Don web: doi soat mot ban ghi",
					"Ban ghi %s\n%s" % (r.get("name"), frappe.get_traceback()))
	except Exception:
		frappe.db.rollback()
		_log_ben("Don web: doi soat tu dong", frappe.get_traceback())


def moc_bao_sales(bay_gio):
	"""Mốc tạo mà bản ghi tạo trước hoặc đúng lúc đó là đã tới hạn báo Sales.
	THUẦN, một nguồn cho luật 30 phút (điều 18)."""
	return bay_gio - datetime.timedelta(minutes=PHUT_BAO_SALES)


def can_bao_sales(r, bay_gio):
	"""Bản ghi đã tới lúc báo Sales chưa: chưa báo và đã quá PHUT_BAO_SALES
	phút từ lúc tạo. THUẦN, một nguồn cho mọi lối báo (điều 18)."""
	r = r or {}
	if r.get("da_bao_sales_luc"):
		return False
	tao = r.get("creation")
	if isinstance(tao, str):
		tao = datetime.datetime.strptime(tao[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
	return bool(tao) and tao <= moc_bao_sales(bay_gio)


def _doi_soat_mot(r, dons, gan):
	"""Ghép một bản ghi Chờ đối soát với đơn Pancake, hoặc báo Sales khi quá giờ.

	Codex 3a7a37a: phần ghép hỏng (snapshot lỗi, số lượng lạ) không được nuốt
	luôn lối báo Sales, không thì bản ghi đó hỏng y hệt mỗi nhịp rồi rơi khỏi
	danh sách chờ sau hai ngày mà Sales chưa hề biết. Ghép hỏng thì rollback,
	ghi log, coi như không khớp và đi tiếp tới bước báo Sales (tin báo chỉ
	dùng ô của bản ghi, không cần snapshot)."""
	try:
		snap = json.loads(r.get("snapshot") or "{}")
		hang = [{"variation_id": m.get("ma"), "quantity": m.get("sl")} for m in snap.get("mon") or []]
		o, _ly_do = ghep_don_pancake(r["dien_thoai"], _unix(r["creation"]), hang, dons, gan)
	except Exception:
		frappe.db.rollback()
		_log_ben("Don web: ban ghi khong ghep duoc, van bao Sales",
			"Ban ghi %s\n%s" % (r.get("name"), frappe.get_traceback()))
		o = None
	if o:
		d = frappe.get_doc(DOCTYPE, r["name"])
		d.trang_thai = "Da nhan"
		d.pancake_id = str(o.get("id") or "")
		d.pancake_display_id = str(o.get("display_id") or o.get("id") or "")
		d.ly_do = "doi_soat_tu_dong"
		d.save(ignore_permissions=True)
		gan.update([d.pancake_id, d.pancake_display_id])
		frappe.db.commit()
		from vagabond import tk_rieng

		tk_rieng.cap_don_web(d)
		return
	if can_bao_sales(r, now_datetime()):
		_bao_sales(r)


TIEU_DE_THIEU_WEBHOOK = "Don web: chua co nhom Zalo nhan tin Sales"
TIEU_DE_THIEU_PANCAKE = "Don web: chua cau hinh Pancake de doi soat"


def _bao_cau_hinh_thieu(tieu_de, noi_dung):
	"""Ghi Error Log báo thiếu cấu hình, tối đa 6 giờ một lần cho mỗi tiêu đề:
	dựa vào Error Log cùng tiêu đề (ô method) nên giãn đúng cả khi tiến trình
	khởi động lại. Một nguồn cho mọi lời báo thiếu cấu hình của đơn web."""
	try:
		if frappe.db.exists("Error Log", {"method": tieu_de,
				"creation": [">=", add_to_date(now_datetime(), hours=-6)]}):
			return False
	except Exception:
		pass
	_log_ben(tieu_de, noi_dung)
	return True


def _bao_thieu_webhook(r):
	"""Báo chưa có nhóm Zalo nhận tin đơn web (giãn 6 giờ)."""
	return _bao_cau_hinh_thieu(TIEU_DE_THIEU_WEBHOOK,
		"Chua co nhom Zalo nao nhan chu de Don web, nen don web qua %d phut chua vao Pancake "
		"khong bao duoc nhom Sales (vi du ban ghi %s). Vao Cai dat loi > Thong bao, gan nhom Sales "
		"nhan chu de Don web; nhip 5 phut sau se bao cac ban ghi con treo." % (PHUT_BAO_SALES, (r or {}).get("name") or ""))


def _bao_sales(r):
	"""Báo nhóm Sales qua Zalo (v597, anh Việt 16/10/2026 chuyển hết Lark sang Zalo).

	kenh_zalo.bao trả tên các dòng tin đã ghi vào sổ; sổ tự gửi và gửi bù khi Zalo
	lỗi. Chỉ đóng dấu đã báo khi có ít nhất một dòng (tức có nhóm nhận), để chưa
	gán nhóm thì nhịp sau còn báo lại (Codex, giữ luật cũ của Lark)."""
	from vagabond import kenh_zalo

	tieu_de, dong = kenh_zalo.tach_tin(soan_tin_sales(r))
	ten = kenh_zalo.bao("viec", "don_web", tieu_de, dong, khoa="don-web-treo:%s" % r["name"],
		link=frappe.utils.get_url_to_form(DOCTYPE, r["name"]), ma_tin="bh_don_web_treo")
	if not ten:
		_bao_thieu_webhook(r)
		return False
	frappe.db.set_value(DOCTYPE, r["name"], "da_bao_sales_luc", now_datetime(), update_modified=False)
	frappe.db.commit()
	return True


def kiem_ban_ghi(doc):
	if doc.trang_thai not in TRANG_THAI:
		frappe.throw("Chọn một trạng thái hợp lệ cho đơn web.")
	if doc.is_new():
		return
	cu = doc.get_doc_before_save()
	if not cu:
		return
	may = bool(doc.flags.ignore_permissions)
	if not may:
		for o in KHONG_DOI:
			if not gia_tri_giong(cu.get(o), doc.get(o)):
				frappe.throw("Ô %s do máy ghi lúc khách gửi đơn, không sửa tay được. Ghi ghi chú vào ô Lý do." % doc.meta.get_label(o))
	if not chuyen_hop_le(cu.trang_thai, doc.trang_thai, doc.pancake_display_id, may):
		frappe.throw(
			"Không chuyển được từ %s sang %s. Đơn chờ đối soát: điền Mã đơn Pancake rồi chọn Đã nhận; "
			"đơn không làm nữa: chọn Đã huỷ." % (NHAN_TRANG_THAI.get(cu.trang_thai), NHAN_TRANG_THAI.get(doc.trang_thai)))


def sau_khi_luu(doc):
	"""Sales ghép tay xong (Đã nhận có mã Pancake) thì tạo luôn yêu cầu hoá đơn công ty."""
	if doc.trang_thai == "Da nhan" and doc.pancake_display_id and not doc.hoa_don_cong_ty:
		try:
			luu_hoa_don_cong_ty(doc)
		except Exception:
			frappe.log_error(title="Don web: chua tao duoc yeu cau hoa don", message=frappe.get_traceback())
