# -*- coding: utf-8 -*-
"""v835 Khách đặt web đến từ đâu (anh Việt 16/12/2026: "làm thêm để đo lường được từ Google").

Bối cảnh: Google Shopping ở Việt Nam không có thanh toán trên Google. Khách bấm
một bánh trên Google thì sang trang /mon/<bánh> hay /banh của The Vagabond rồi
đặt như mọi đơn web, nên đơn đã vào ERP và báo Zalo sẵn. Điều còn thiếu là biết
đơn nào ĐẾN TỪ Google để đếm.

Đường đi:
  - Mọi trang khách có chèn `{{ vgb_ga_head }}` (do_luong_ga.ngu_canh) nạp thêm
    đoạn THE_GHI_NGUON. Đoạn này đọc dấu hiệu của lần vào trang (srsltid của
    Google Merchant, gclid của Google Ads, utm_*, fbclid, tên miền trang trước)
    và ghi vào localStorage khoá KHOA_LUU. Lần vào không có dấu hiệu (bấm qua lại
    trong web, F5) thì GIỮ dấu cũ, nên khách vào /mon từ Google rồi bấm Đặt bánh
    sang /banh vẫn mang nguồn Google.
  - Trang đặt bánh gửi kèm dấu đó trong đơn (ô nguon_den, docNguonDen ở thuan.js
    bỏ dấu quá 30 ngày). Máy chủ phân loại bằng phan_loai() thành MỘT nhãn và ghi
    vào ô "Khách đến từ" của Vagabond Don Web.
  - Báo cáo BC19 "Đơn web theo nguồn khách" đếm đơn và tiền bánh theo nhãn.

Không gửi giá trị srsltid, gclid ra đâu và không lưu: chỉ giữ cờ có hay không.
Dấu do trình duyệt gửi là đầu vào không tin được: chỉ nhận khoá đã biết, cắt độ
dài, bỏ ký tự lạ.
"""

import json
import re

KHOA_LUU = "vgb_nguon"
O_NGUON = "nguon_den"

GOOGLE_SHOPPING = "Google Shopping"
GOOGLE_ADS = "Google Ads"
GOOGLE_TIM = "Google tìm kiếm"
FACEBOOK = "Facebook, Instagram"
ZALO = "Zalo"
TIKTOK = "TikTok"
TIM_KHAC = "Máy tìm kiếm khác"
VAO_THANG = "Vào thẳng"
FORM_CHAT = "Form Chat tư vấn"
CHUA_RO = "Chưa rõ"

# Thứ tự hiện trong báo cáo khi bằng số đơn.
NHAN_CO_DINH = (GOOGLE_SHOPPING, GOOGLE_ADS, GOOGLE_TIM, FACEBOOK, ZALO, TIKTOK,
	TIM_KHAC, FORM_CHAT, VAO_THANG, CHUA_RO)

_SACH = re.compile(r"[^a-z0-9._\-]+")
_TRAN = 60


def _chu(v, tran=_TRAN):
	"""Chuỗi khách gửi -> chữ thường, chỉ a-z 0-9 . _ -, tối đa `tran` ký tự. THUẦN."""
	if not isinstance(v, (str, int, float)) or isinstance(v, bool):
		return ""
	return _SACH.sub("", str(v).strip().lower())[:tran]


def _co(v):
	return v in (1, True, "1", "true")


def chuan_dau(d):
	"""Dấu nguồn trình duyệt gửi -> dict chỉ gồm khoá đã biết, hoặc None. THUẦN.

	Nhận dict hoặc chuỗi JSON (bản lưu thô trong localStorage)."""
	if isinstance(d, str):
		try:
			d = json.loads(d)
		except Exception:
			return None
	if not isinstance(d, dict):
		return None
	ra = {}
	for k in ("s", "g", "f"):
		if _co(d.get(k)):
			ra[k] = 1
	for k in ("us", "um", "uc"):
		v = _chu(d.get(k))
		if v:
			ra[k] = v
	r = _chu(d.get("r"), 80)
	if r:
		ra["r"] = r
	return ra or None


def _la_mien(host, *goc):
	return any(host == g or host.endswith("." + g) for g in goc)


def _theo_mien(host):
	if not host:
		return None
	if host.startswith("google.") or ".google." in host or host == "googleadservices.com":
		return GOOGLE_TIM
	if _la_mien(host, "facebook.com", "fb.com", "instagram.com", "messenger.com", "fb.me", "threads.net"):
		return FACEBOOK
	if _la_mien(host, "zalo.me", "zaloapp.com", "zalo.vn"):
		return ZALO
	if _la_mien(host, "tiktok.com"):
		return TIKTOK
	if _la_mien(host, "bing.com", "coccoc.com", "yahoo.com", "duckduckgo.com"):
		return TIM_KHAC
	return "Trang khác: " + host[:40]


def _theo_utm(us, um):
	if us in ("google", "googleads", "google_ads", "adwords"):
		if "shopping" in um or um in ("merchant", "free_listing", "organic_shopping"):
			return GOOGLE_SHOPPING
		if um in ("cpc", "ppc", "paid", "paidsearch", "paid_search", "pmax"):
			return GOOGLE_ADS
		return GOOGLE_TIM
	if us in ("facebook", "fb", "ig", "instagram", "meta", "messenger", "threads"):
		return FACEBOOK
	if us in ("zalo", "zalo_oa", "zalooa", "zns"):
		return ZALO
	if us in ("tiktok", "tt"):
		return TIKTOK
	return "Khác: " + us[:30]


def phan_loai(d, form=False):
	"""Dấu nguồn -> một nhãn "Khách đến từ". THUẦN.

	form: đơn gửi từ link form Chat tư vấn (Sales gửi khách), luôn là FORM_CHAT.
	Không có dấu (trình duyệt chặn lưu, đơn từ bản trang cũ) là CHUA_RO.
	Thứ tự: Google Ads (gclid) > Google Shopping (srsltid) > utm_source >
	fbclid > tên miền trang trước > Vào thẳng."""
	if form:
		return FORM_CHAT
	if d is None:
		return CHUA_RO
	c = chuan_dau(d)
	if c is None:
		# dict rỗng hay chỉ có khoá lạ (vd. chỉ mốc t): trang có lưu được mà không có
		# dấu nào, tức khách gõ thẳng địa chỉ hay mở dấu trang. Chuỗi hỏng: chưa rõ.
		return VAO_THANG if isinstance(d, dict) else CHUA_RO
	d = c
	if d.get("g"):
		return GOOGLE_ADS
	if d.get("s"):
		return GOOGLE_SHOPPING
	if d.get("us"):
		return _theo_utm(d["us"], d.get("um") or "")
	if d.get("f"):
		return FACEBOOK
	if d.get("r"):
		return _theo_mien(d["r"])
	return VAO_THANG


def gom_bao_cao(dong):
	"""Danh sách đơn web {nguon_den, trang_thai, tien_banh} -> bảng BC19. THUẦN.

	Đơn "Đã nhận", "Chờ đối soát", "Đã ghi sổ" là đơn khách đã đặt thành công;
	"Đã huỷ" đếm riêng; "Đang gửi" (khách chưa gửi xong) bỏ qua."""
	gom = {}
	for r in dong:
		tt = (r.get("trang_thai") or "").strip()
		if tt == "Dang gui":
			continue
		n = (r.get("nguon_den") or "").strip() or CHUA_RO
		o = gom.setdefault(n, {"nguon": n, "so_don": 0, "tien": 0.0, "so_huy": 0})
		if tt == "Da huy":
			o["so_huy"] += 1
			continue
		o["so_don"] += 1
		o["tien"] += float(r.get("tien_banh") or 0)
	thu_tu = {n: i for i, n in enumerate(NHAN_CO_DINH)}
	ds = sorted(gom.values(), key=lambda x: (-x["so_don"], thu_tu.get(x["nguon"], 99), x["nguon"]))
	tong = sum(o["so_don"] for o in ds)
	for o in ds:
		o["ty_le"] = (o["so_don"] / tong * 100) if tong else 0
	return ds


# Ghi dấu nguồn của lần vào trang. Không ghi trong khung xem thử của Biên tập web,
# không ghi khi quay về từ cổng thanh toán (trang trước là cổng, không phải nguồn).
THE_GHI_NGUON = """<script>(function(w,d){try{
if(w.parent!==w&&new URLSearchParams(w.location.search).get('bien_tap')==='1')return;
var q=new URLSearchParams(w.location.search),o={},c=function(v){return String(v||'').toLowerCase().replace(/[^a-z0-9._-]+/g,'').slice(0,60);};
if(q.get('gclid')||q.get('gbraid')||q.get('wbraid'))o.g=1;
if(q.get('srsltid'))o.s=1;if(q.get('fbclid'))o.f=1;
var us=c(q.get('utm_source')),um=c(q.get('utm_medium')),uc=c(q.get('utm_campaign'));
if(us){o.us=us;if(um)o.um=um;if(uc)o.uc=uc;}
var r=d.referrer||'';if(r){var h=new URL(r).hostname.toLowerCase();
if(h&&h!==w.location.hostname&&!/(^|\\.)thevagabondpatisserie\\.com$/.test(h)&&!/onepay|vnpay|napas|momo|sepay|zalopay|payoo|vietqr/.test(h))o.r=h.slice(0,80);}
if(Object.keys(o).length){o.t=Date.now();w.localStorage.setItem(%s,JSON.stringify(o));}
}catch(e){}})(window,document);</script>""" % json.dumps(KHOA_LUU)


def tu_don(don, form=False):
	"""Ô nguon_den của bản ghi đơn web từ dữ liệu đơn khách gửi. THUẦN, không ném."""
	try:
		return phan_loai((don or {}).get(O_NGUON) if isinstance(don, dict) else None, form=bool(form))[:140]
	except Exception:
		return CHUA_RO
