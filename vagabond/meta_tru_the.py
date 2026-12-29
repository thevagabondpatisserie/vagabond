# -*- coding: utf-8 -*-
"""v890: hồ sơ cho TỪNG lần Meta trừ tiền thẻ (thẻ Trừ thẻ ở màn Quảng cáo Meta).

Vì sao có tệp này
--------------------------------------------------------------------
Chị Dung (kế toán) báo 16/12/2026: mỗi lần Meta trừ tiền thẻ công ty cần một hồ
sơ, Marketing lập. Anh Việt chốt 16/12/2026:
  - Máy tự đọc từng lần trừ tiền, Marketing chỉ bấm Lập hồ sơ rồi Gửi duyệt.
  - KẾ TOÁN duyệt, không cần giám đốc.
  - Biên lai: máy đọc thư biên lai Meta thẳng ở hộp hoadon@ (cùng lượt đọc thư
    hoá đơn của hoa_don_thu.py), không chuyển tiếp sang hộp đối soát.

Hồ sơ KHÔNG ghi sổ. Chi phí Meta vẫn vào sổ bằng MỘT bút toán mỗi tháng ở màn
Đối soát chi phí Meta (chi_phi_meta.py). Hồ sơ chỉ là bằng chứng (biên lai, ai
lập, ai duyệt) cho từng lần trừ tiền, gắn với đúng giao dịch thẻ bằng khoá giao
dịch của chi_phi_meta.gop_giao_dich (một nguồn với màn Đối soát và màn Sao kê).

Nguồn của một lần trừ tiền (gộp theo ID giao dịch Meta)
--------------------------------------------------------------------
1. Nhật ký tài khoản quảng cáo: GET /act_<id>/activities, sự kiện
   ad_account_billing_charge (mã ads_read đang dùng cho màn Quảng cáo Meta).
   extra_data là chuỗi JSON; số tiền tính theo đơn vị nhỏ nhất của tiền tệ
   (VND không có số lẻ). Dữ liệu gốc giữ trong hồ sơ để đối chiếu.
2. Thư biên lai Meta về hộp hoadon@ (người gửi facebookmail.com): ID giao dịch,
   số tham chiếu (chữ sau FACEBK * trên sao kê thẻ), số tiền, thẻ. Thân thư lưu
   thành tệp biên lai của hồ sơ; thư có PDF thì đính PDF.
Meta không có API tải PDF biên lai: thiếu thư thì Marketing bấm Mở trên Meta,
tải PDF ở Billing hub rồi đính tay.

Phần THUẦN đứng trước, phần chạm hệ sau.
"""

import html as _html
import json
import re
from datetime import date, datetime, timedelta, timezone

from vagabond.bo_loc_luu import khop_loc

DT = "Vagabond Meta Tru The"
CAI_DAT = "Vagabond Settings"

TT_CHUA = "Chưa lập"
TT_CHO = "Chờ duyệt"
TT_DUYET = "Đã duyệt"
TT_TRA = "Trả lại"
CAC_TT = (TT_CHUA, TT_CHO, TT_DUYET, TT_TRA)

NGUON_API = "Nhật ký Meta"
NGUON_THU = "Thư biên lai"

SU_KIEN_TRU = ("ad_account_billing_charge",)
# Tiền tệ không có số lẻ: Meta trả đúng số đồng. Tiền tệ khác trả theo xu (chia 100).
KHONG_SO_LE = {"VND", "JPY", "KRW", "CLP", "ISK", "PYG", "TWD", "HUF", "IDR", "COP"}
SO_NGAY_DOC = 45
SO_NGAY_KHOP = 4
# Mốc đọc bù nhật ký theo từng tài khoản (bảng giá trị chung của Frappe).
KHOA_BU = "vgb_meta_tru_the_bu:"
TOI_DA_TRANG = 50

VAI_LAP = {"Marketing", "System Manager", "Giám đốc", "AP Giám đốc"}
# Kế toán duyệt (anh Việt 16/12/2026). Cùng bộ vai Kế toán của Thanh toán nội bộ.
VAI_DUYET = {"AP Kiểm soát (FIN)", "Accounts Manager", "System Manager"}

MAU_MA_GD = re.compile(r"\b(\d{8,20}-\d{8,20})\b")
MAU_THAM_CHIEU = re.compile(r"(?:Số tham chiếu|So tham chieu|Reference number|Reference)\s*[:#]?\s*([A-Z0-9]{8,14})\b", re.I)
MAU_THE = re.compile(r"(?:Visa|Mastercard|MasterCard|JCB|Amex|American Express)[^0-9\n]{0,12}(\d{4})\b")
MAU_TK = re.compile(r"(?:act_|ID tài khoản|Account ID|tài khoản quảng cáo)\D{0,20}(\d{10,20})", re.I)
MAU_TIEN_NHAN = re.compile(
	r"(?:Số tiền đã lập hóa đơn|Số tiền đã lập hoá đơn|Số tiền|Amount billed|Amount|Đã thanh toán|Paid)\s*:?\s*"
	r"(₫\s?[\d.,]+|[\d.,]+\s?(?:₫|VND|đ)|[A-Z]{3}\s?[\d.,]+|[\d.,]+\s?[A-Z]{3})", re.I)


# ================================================================== THUẦN


def chuan_ma(ma):
	"""ID giao dịch Meta: chỉ giữ số và gạch nối. THUẦN."""
	return re.sub(r"[^0-9-]", "", str(ma or ""))[:60]


def chuan_tham_chieu(x):
	return re.sub(r"[^A-Z0-9]", "", str(x or "").upper())[:20]


def so_tien_meta(gia_tri, tien_te):
	"""Số tiền trong extra_data (đơn vị nhỏ nhất) thành số tiền thật. THUẦN.
	Trả None khi không đọc được."""
	if gia_tri is None or isinstance(gia_tri, bool):
		return None
	try:
		n = float(str(gia_tri).replace(",", "").strip())
	except ValueError:
		return None
	if n < 0:
		return None
	tt = str(tien_te or "").upper()
	if tt in KHONG_SO_LE:
		return int(round(n))
	return round(n / 100.0, 2)


def doc_so_chu(chu):
	"""Chuỗi tiền trong thư ("16.500.000 ₫", "₫16,500,000", "VND 16,500,000",
	"$25.00") thành (số, tiền tệ). THUẦN. VND bỏ mọi dấu phân cách."""
	s = str(chu or "").strip()
	if not s:
		return None, ""
	tt = "VND" if re.search(r"₫|VND|\bđ\b|đ$", s, re.I) else ""
	if not tt:
		m = re.search(r"\b([A-Z]{3})\b", s)
		tt = m.group(1) if m else ""
		if not tt and "$" in s:
			tt = "USD"
	so = re.sub(r"[^\d.,]", "", s)
	if not so:
		return None, tt
	if tt in KHONG_SO_LE:
		return int(re.sub(r"[.,]", "", so)), tt
	# Tiền có số lẻ: dấu cuối cùng là dấu thập phân khi theo sau có đúng 2 số.
	m = re.match(r"^(.*?)([.,])(\d{2})$", so)
	if m:
		return float(re.sub(r"[.,]", "", m.group(1)) + "." + m.group(3)), tt
	return float(re.sub(r"[.,]", "", so)), tt


def doc_hoat_dong(it, tk=""):
	"""Một dòng /activities thành một lần trừ tiền, hoặc None nếu không phải sự
	kiện trừ tiền. THUẦN.

	extra_data là chuỗi JSON (có khi đã là dict). Khoá ID giao dịch và số tiền
	đọc rộng tay vì tài liệu Meta không liệt kê đủ: transaction_id, payment_id,
	charge_id; new_value, amount, charge_amount."""
	it = it or {}
	if str(it.get("event_type") or "") not in SU_KIEN_TRU:
		return None
	ex = it.get("extra_data")
	if isinstance(ex, str):
		try:
			ex = json.loads(ex) if ex.strip() else {}
		except ValueError:
			ex = {}
	if not isinstance(ex, dict):
		ex = {}
	ma = ""
	for k in ("transaction_id", "payment_id", "charge_id", "id"):
		if ex.get(k):
			ma = chuan_ma(ex.get(k))
			if ma:
				break
	tt = str(ex.get("currency") or "").upper()
	tien = None
	for k in ("new_value", "amount", "charge_amount", "value"):
		if ex.get(k) is not None and not isinstance(ex.get(k), (dict, list)):
			tien = so_tien_meta(ex.get(k), tt)
			if tien is not None:
				break
	luc = doc_luc(it.get("event_time"))
	if not ma:
		# Không có ID giao dịch: dùng giờ trừ và số tiền làm khoá tạm, đánh dấu để kế toán biết.
		# Codex #850: khoá tạm có số tài khoản, hai tài khoản trừ cùng giờ cùng tiền không lẫn nhau.
		ma = "tam-%s-%s-%s" % (re.sub(r"\D", "", str(tk or "")) or "0", re.sub(r"\D", "", luc or "")[:14], int(tien or 0))
	return {"ma_gd": ma, "luc_tru": luc, "so_tien": tien, "tien_te": tt, "nguon": NGUON_API,
		"du_lieu_goc": json.dumps({"event_time": it.get("event_time"), "extra_data": ex}, ensure_ascii=False)[:4000]}


def doc_luc(chu):
	"""Giờ của Meta ("2026-12-16T07:05:00+0000") thành "YYYY-MM-DD HH:MM:SS" giờ
	Việt Nam. THUẦN. Không đọc được thì chuỗi rỗng."""
	s = str(chu or "").strip()
	if not s:
		return ""
	for dang in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
		try:
			d = datetime.strptime(s, dang)
			d = (d - d.utcoffset()).replace(tzinfo=None) + timedelta(hours=7)
			return d.strftime("%Y-%m-%d %H:%M:%S")
		except ValueError:
			continue
	if re.fullmatch(r"\d{9,11}", s):
		return (datetime.fromtimestamp(int(s), timezone.utc).replace(tzinfo=None) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
	return ""


def luc_thu_vn(date_goc, gui_luc=""):
	"""Giờ gửi thư ra giờ Việt Nam. THUẦN. date_goc là trường Date nguyên văn
	(có múi giờ). Không đọc được múi giờ thì không đoán: trả chuỗi rỗng (lần trừ
	lấy giờ từ nhật ký Meta). Codex #850: không lưu giờ UTC như giờ Việt Nam."""
	from email.utils import parsedate_to_datetime

	try:
		d = parsedate_to_datetime(str(date_goc or ""))
	except (TypeError, ValueError, IndexError):
		d = None
	if d is None or d.tzinfo is None:
		return ""
	return (d.astimezone(timezone.utc).replace(tzinfo=None) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")


def chu_tu_html(h):
	"""Thân thư HTML thành chữ thường một dòng mỗi khối. THUẦN."""
	s = re.sub(r"(?is)<(style|script|head)[^>]*>.*?</\1>", " ", str(h or ""))
	s = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|td|th|li|h\d)>", "\n", s)
	s = re.sub(r"<[^>]+>", " ", s)
	s = _html.unescape(s).replace("\xa0", " ")
	s = re.sub(r"[ \t\r\f\v]+", " ", s)
	return "\n".join(x.strip() for x in s.split("\n") if x.strip())


def la_thu_meta(nguoi_gui, tieu_de):
	"""Thư biên lai thanh toán của Meta. THUẦN. Chỉ nhận người gửi miền Meta,
	tiêu đề nói về biên lai hay thanh toán."""
	from email.utils import parseaddr

	dc = parseaddr(str(nguoi_gui or ""))[1].lower()
	mien = dc.rsplit("@", 1)[-1] if "@" in dc else ""
	if not any(mien == m or mien.endswith("." + m) for m in ("facebookmail.com", "meta.com", "facebook.com")):
		return False
	t = str(tieu_de or "").lower()
	return bool(re.search(r"biên lai|bien lai|receipt|thanh toán|payment|hóa đơn|hoá đơn", t))


def doc_thu_bien_lai(tieu_de, chu):
	"""Đọc thư biên lai Meta (chữ đã bỏ thẻ HTML). THUẦN. Trả dict hoặc None khi
	thư không có ID giao dịch (thư nhắc, thư khác)."""
	s = "%s\n%s" % (tieu_de or "", chu or "")
	m = MAU_MA_GD.search(s)
	if not m:
		return None
	ra = {"ma_gd": chuan_ma(m.group(1)), "nguon": NGUON_THU}
	m = MAU_THAM_CHIEU.search(s)
	if m:
		ra["tham_chieu"] = chuan_tham_chieu(m.group(1))
	tien = chon_tong_tien(MAU_TIEN_NHAN.findall(s))
	if tien:
		ra["so_tien"], ra["tien_te"] = tien
	m = MAU_THE.search(s)
	if m:
		ra["the"] = "...%s" % m.group(1)
	m = MAU_TK.search(s)
	if m:
		ra["tai_khoan_qc"] = "act_" + m.group(1)
	return ra


def chon_tong_tien(cac_chuoi):
	"""Chọn số tiền đã trừ trong thư biên lai. THUẦN.

	Biên lai Meta ghi nhiều dòng tiền (tiền quảng cáo trước thuế, thuế GTGT,
	tổng đã trả). Lấy dòng đầu tiên là lấy nhầm số trước thuế (HS-META-10015
	21/12/2026: thư 15.000.000, thẻ bị trừ 16.500.000). Tổng đã trả luôn là số
	lớn nhất, nên chọn số lớn nhất trong cùng một tiền tệ (tiền tệ của dòng đầu).
	Trả (số, tiền tệ) hoặc None."""
	doc = [doc_so_chu(c) for c in cac_chuoi or []]
	doc = [(so, tt) for so, tt in doc if so is not None]
	if not doc:
		return None
	tt0 = doc[0][1]
	cung = [x for x in doc if x[1] == tt0]
	return max(cung, key=lambda x: x[0])


def gop(cu, moi):
	"""Gộp thông tin mới vào bản đã có cùng ID giao dịch. THUẦN. Ô đã có giữ
	nguyên (nhật ký Meta và thư cùng nói về một lần trừ tiền); ô trống được
	điền; nguồn cộng thêm. Trả (dict các ô cần ghi, có lệch số tiền không)."""
	cu = cu or {}
	doi = {}
	for k in ("luc_tru", "so_tien", "tien_te", "tham_chieu", "the", "tai_khoan_qc", "du_lieu_goc"):
		v = moi.get(k)
		if v in (None, "") or cu.get(k) not in (None, "", 0):
			continue
		doi[k] = v
	ng = [x for x in str(cu.get("nguon") or "").split(", ") if x]
	if moi.get("nguon") and moi["nguon"] not in ng:
		doi["nguon"] = ", ".join(ng + [moi["nguon"]])
	lech = bool(cu.get("so_tien") and moi.get("so_tien") and abs(float(cu["so_tien"]) - float(moi["so_tien"])) > 0.5)
	return doi, lech


def la_ma_tam(ma):
	"""Khoá tạm (nhật ký Meta không có ID giao dịch). THUẦN."""
	return str(ma or "").startswith("tam-")


def _giay(luc):
	try:
		return datetime.strptime(str(luc or "")[:19], "%Y-%m-%d %H:%M:%S")
	except ValueError:
		try:
			return datetime.strptime(str(luc or "")[:10], "%Y-%m-%d")
		except ValueError:
			return None


def _tk(x):
	return re.sub(r"^act_", "", str(x or "").strip().lower())


def chon_cung_lan(lan, ung_vien, so_ngay=2):
	"""Codex #850: một lần trừ tiền đã có hồ sơ ở khoá khác (khoá tạm của nhật ký
	Meta và ID thật của thư biên lai). THUẦN. Cùng số tiền (lệch tối đa 0,5),
	cùng tiền tệ và tài khoản khi hai bên đều có, giờ trừ cách nhau tối đa
	so_ngay ngày. Chỉ trả tên khi đúng MỘT bản khớp, không đoán."""
	t = lan.get("so_tien")
	g = _giay(lan.get("luc_tru"))
	if not t or g is None:
		return None
	ra = []
	for u in ung_vien or []:
		if not u.get("so_tien") or abs(float(u["so_tien"]) - float(t)) > 0.5:
			continue
		if lan.get("tien_te") and u.get("tien_te") and str(lan["tien_te"]).upper() != str(u["tien_te"]).upper():
			continue
		if lan.get("tai_khoan_qc") and u.get("tai_khoan_qc") and _tk(lan["tai_khoan_qc"]) != _tk(u["tai_khoan_qc"]):
			continue
		gu = _giay(u.get("luc_tru"))
		if gu is None or abs((gu - g).total_seconds()) > so_ngay * 86400:
			continue
		ra.append(u.get("name"))
	return ra[0] if len(ra) == 1 else None


def tu_ngay_doc(den, so_ngay, tu_ngay_cfg, da_bu):
	"""Ngày bắt đầu đọc nhật ký của MỘT tài khoản. THUẦN. Chưa đọc bù thành công
	từ đúng ngày bắt đầu ở Cài đặt (da_bu khác chuỗi ngày đó) thì đọc từ ngày
	bắt đầu; đã bù rồi thì chỉ đọc so_ngay ngày gần đây (không sớm hơn ngày bắt
	đầu). Codex #850: mốc bù theo từng tài khoản, không theo số hồ sơ đã có."""
	tu = date.fromisoformat(str(den)[:10]) - timedelta(days=int(so_ngay))
	if not tu_ngay_cfg:
		return tu
	bd = date.fromisoformat(str(tu_ngay_cfg)[:10])
	if str(da_bu or "") != str(bd):
		return bd
	return max(tu, bd)


def khop_the(lan, gd_the, da_dung=None):
	"""Tìm giao dịch thẻ (khoá chi_phi_meta.gop_giao_dich) của một lần trừ tiền.
	THUẦN.

	gd_the: [{khoa, ngay_gd, dv, tien, phan_loai, nguon}] giao dịch thẻ Meta đã
	loại trùng. Ưu tiên số tham chiếu nằm trong chữ đơn vị (FACEBK *<số tham
	chiếu>); không có thì cùng số tiền, ngày giao dịch từ ngày trừ tới
	SO_NGAY_KHOP ngày sau, và chỉ một giao dịch như thế. da_dung: khoá đã thuộc
	lần trừ tiền khác. Trả giao dịch hoặc None."""
	da_dung = set(da_dung or ())
	ung = [g for g in gd_the or [] if g.get("phan_loai") == "meta" and g.get("khoa") not in da_dung]
	tc = chuan_tham_chieu(lan.get("tham_chieu"))
	if tc and len(tc) >= 6:
		cung = [g for g in ung if tc in chuan_tham_chieu(g.get("dv"))]
		if len(cung) == 1:
			return cung[0]
	tien = lan.get("so_tien")
	ngay = str(lan.get("luc_tru") or "")[:10]
	if not tien or not ngay or str(lan.get("tien_te") or "VND").upper() != "VND":
		return None
	try:
		d0 = datetime.strptime(ngay, "%Y-%m-%d").date()
	except ValueError:
		return None
	cung = []
	for g in ung:
		try:
			d = datetime.strptime(str(g.get("ngay_gd"))[:10], "%Y-%m-%d").date()
		except ValueError:
			continue
		if int(g.get("tien") or 0) == int(round(float(tien))) and timedelta(days=-1) <= d - d0 <= timedelta(days=SO_NGAY_KHOP):
			cung.append(g)
	return cung[0] if len(cung) == 1 else None


def khop_ca_loat(cac_lan, gd_the):
	"""Ghép mọi lần trừ tiền với giao dịch thẻ, mỗi giao dịch thẻ cho đúng một
	lần. THUẦN. Lần đã có khoá thẻ (lưu lúc lập) giữ khoá đó. Trả {ma_gd: gd}."""
	theo_khoa = {g["khoa"]: g for g in gd_the or []}
	ra, da = {}, set()
	for l in cac_lan:
		k = l.get("khoa_the")
		if k and k in theo_khoa and k not in da:
			ra[l["ma_gd"]] = theo_khoa[k]
			da.add(k)
	# Lần có số tham chiếu trước, rồi theo giờ trừ.
	for l in sorted(cac_lan, key=lambda x: (0 if x.get("tham_chieu") else 1, str(x.get("luc_tru") or ""))):
		if l["ma_gd"] in ra:
			continue
		g = khop_the(l, gd_the, da)
		if g:
			ra[l["ma_gd"]] = g
			da.add(g["khoa"])
	return ra


def chuyen(tt, hanh_dong):
	"""Trạng thái sau một thao tác, hoặc None nếu không được. THUẦN.
	lap: Marketing gửi kế toán; duyet, tra: kế toán; lap lại được sau Trả lại."""
	# v925 (anh Việt 21/12/2026): Marketing không bắt buộc bấm Lập hồ sơ; máy tự soát, kế toán duyệt
	# hay trả lại thẳng từ Chưa lập.
	bang = {
		"lap": {TT_CHUA: TT_CHO, TT_TRA: TT_CHO},
		"duyet": {TT_CHUA: TT_DUYET, TT_CHO: TT_DUYET},
		"tra": {TT_CHUA: TT_TRA, TT_CHO: TT_TRA},
	}
	return (bang.get(hanh_dong) or {}).get(tt)


def soat(dong):
	"""Máy soát một hồ sơ trừ tiền Meta (v925, anh Việt 21/12/2026: "máy tự soát những hồ sơ này để kế
	toán chỉ việc duyệt hay không duyệt"). THUẦN. dong: một dòng của màn (_dong). Trả các điều còn
	thiếu; rỗng là đủ: có biên lai, khớp sao kê thẻ, số tiền nhật ký Meta và thư biên lai không lệch."""
	thieu = []
	if not dong.get("co_bien_lai"):
		thieu.append("Chưa có biên lai")
	if not str(dong.get("the_khop") or "").startswith("Khớp"):
		thieu.append("Chưa thấy trên sao kê thẻ")
	if dong.get("canh_bao") or (str(dong.get("the_khop") or "").startswith("Khớp") and not tien_the_khop(dong)):
		thieu.append("Số tiền cần kế toán xem")
	return thieu


def tien_the_khop(dong):
	"""Tiền giao dịch FACEBK trên sao kê thẻ đúng bằng tiền Meta trừ (Codex #888). THUẦN.
	Khớp theo số tham chiếu không so tiền, nên máy soát phải so ở đây. Meta trừ ngoại tệ thì sao kê
	thẻ là tiền đã quy đổi, máy không so được: để kế toán xem."""
	if (dong.get("tien_te") or "VND") != "VND":
		return False
	try:
		meta, the = round(float(dong.get("so_tien") or 0)), round(float(dong.get("tien_the") or 0))
	except (TypeError, ValueError):
		return False
	return meta > 0 and meta == the


def dem_trang_thai(ds):
	"""Đếm theo trạng thái cho chip. THUẦN."""
	ra = {t: 0 for t in CAC_TT}
	for r in ds or []:
		if r.get("trang_thai") in ra:
			ra[r["trang_thai"]] += 1
	ra[""] = len(ds or [])
	return ra


def ghi_chu_the(g):
	"""Dòng chữ về giao dịch thẻ đã khớp. THUẦN."""
	if not g:
		return "Chưa thấy trên sao kê thẻ"
	n = str(g.get("ngay_gd") or "")
	return "Khớp sao kê thẻ %s/%s" % (n[8:10], n[5:7]) if len(n) >= 10 else "Khớp sao kê thẻ"


def khoang_ky(tu, den):
	"""Các tháng YYYY-MM chạm khoảng [tu, den] (chuỗi ngày). THUẦN."""
	a = datetime.strptime(str(tu)[:7] + "-01", "%Y-%m-%d").date()
	b = datetime.strptime(str(den)[:7] + "-01", "%Y-%m-%d").date()
	ra = []
	while a <= b and len(ra) < 24:
		ra.append(a.strftime("%Y-%m"))
		a = (a.replace(day=28) + timedelta(days=4)).replace(day=1)
	return ra


def link_meta(tai_khoan_qc):
	"""Trang Hoạt động thanh toán của tài khoản trên Meta. THUẦN."""
	so = re.sub(r"\D", "", str(tai_khoan_qc or ""))
	return "https://business.facebook.com/billing_hub/payment_activity?asset_id=%s" % so if so else "https://business.facebook.com/billing_hub/payment_activity"


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import add_days, cint, getdate, now_datetime, nowdate  # noqa: E402


def _vai():
	return set(frappe.get_roles())


def _kiem(vai):
	if not (_vai() & vai):
		frappe.throw("Bạn chưa có quyền làm việc này ở hồ sơ trừ tiền Meta.", frappe.PermissionError)


def _ghi_lan(lan, tai_khoan_qc=None, lan_thu=0):
	"""Thêm hay bổ sung một lần trừ tiền. Trả (tên, mới tạo không)."""
	ma = chuan_ma(lan.get("ma_gd")) if not str(lan.get("ma_gd") or "").startswith("tam-") else lan["ma_gd"]
	if not ma:
		return None, False
	if tai_khoan_qc and not lan.get("tai_khoan_qc"):
		lan = dict(lan, tai_khoan_qc=tai_khoan_qc)
	ten = frappe.db.get_value(DT, {"ma_gd": ma}, "name", for_update=True)
	if not ten and la_ma_tam(ma):
		ten = frappe.db.get_value(DT, {"ma_tam": ma}, "name", for_update=True)
	if not ten:
		ten = _hop_nhat(ma, lan)
	if ten:
		cu = frappe.db.get_value(DT, ten, ["luc_tru", "so_tien", "tien_te", "tham_chieu", "the", "tai_khoan_qc", "du_lieu_goc", "nguon"], as_dict=True)
		doi, lech = gop(cu, lan)
		if lech:
			doi["canh_bao"] = "Số tiền ở nhật ký Meta và thư biên lai khác nhau (%s và %s). Kế toán đối chiếu biên lai." % (cu.so_tien, lan.get("so_tien"))
		if doi:
			frappe.db.set_value(DT, ten, doi)
		return ten, False
	frappe.db.savepoint("vgb_meta_tru_the")
	d = frappe.get_doc({"doctype": DT, "ma_gd": ma, "trang_thai": TT_CHUA,
		"luc_tru": lan.get("luc_tru") or None, "so_tien": lan.get("so_tien") or 0, "tien_te": lan.get("tien_te") or "",
		"tham_chieu": lan.get("tham_chieu") or "", "the": lan.get("the") or "", "tai_khoan_qc": lan.get("tai_khoan_qc") or "",
		"nguon": lan.get("nguon") or "", "du_lieu_goc": lan.get("du_lieu_goc") or ""})
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		if lan_thu:
			raise
		# Lượt mỗi giờ và lượt đọc thư cùng ghi một ID giao dịch: bên sau bổ sung vào bản đã có.
		frappe.db.rollback(save_point="vgb_meta_tru_the")
		return _ghi_lan(lan, tai_khoan_qc, 1)
	return d.name, True


# Phạm vi đọc hồ sơ. None ở site thật. Ca bench đặt một hàm trả danh sách tên hồ sơ
# của ca, để mọi phép đọc danh sách hồ sơ chỉ thấy bản ghi của ca (Codex #850, luật
# cách ly bench): lọc TRƯỚC khi đọc, không đọc rồi mới lọc.
_PHAM_VI = None


def _loc(f):
	if _PHAM_VI is None:
		return f
	ten = list(_PHAM_VI() if callable(_PHAM_VI) else _PHAM_VI)
	return dict(f, name=["in", ten or ["__khong_co__"]])


_COT_KHOP = ["name", "ma_gd", "so_tien", "tien_te", "luc_tru", "tai_khoan_qc"]


def _hop_nhat(ma, lan):
	"""Codex #850: cùng một lần trừ tiền đến bằng hai khoá. ID thật tới sau khoá
	tạm thì đổi hồ sơ tạm sang ID thật (giữ khoá tạm ở ô ma_tam để lượt sau vẫn
	nhận ra). Khoá tạm tới sau ID thật thì ghi khoá tạm vào hồ sơ thật chưa có
	khoá tạm. Chỉ hợp nhất khi khớp đúng một hồ sơ. Trả tên hồ sơ hay None."""
	if la_ma_tam(ma):
		uv = frappe.get_all(DT, filters=_loc({"ma_gd": ["not like", "tam-%"], "ma_tam": ["is", "not set"],
			"so_tien": ["between", [float(lan.get("so_tien") or 0) - 0.5, float(lan.get("so_tien") or 0) + 0.5]]}),
			fields=_COT_KHOP, limit_page_length=0)
		ten = chon_cung_lan(lan, uv)
		if ten:
			if frappe.db.get_value(DT, ten, "ma_tam", for_update=True):
				return None
			frappe.db.set_value(DT, ten, "ma_tam", ma)
		return ten
	uv = frappe.get_all(DT, filters=_loc({"ma_gd": ["like", "tam-%"],
		"so_tien": ["between", [float(lan.get("so_tien") or 0) - 0.5, float(lan.get("so_tien") or 0) + 0.5]]}),
		fields=_COT_KHOP, limit_page_length=0)
	ten = chon_cung_lan(lan, uv)
	if ten:
		cu = frappe.db.get_value(DT, ten, ["name", "ma_gd"], as_dict=True, for_update=True)
		if not cu or not la_ma_tam(cu.ma_gd):
			return None
		frappe.db.set_value(DT, ten, {"ma_gd": ma, "ma_tam": cu.ma_gd})
	return ten


def doc_nhat_ky(tk, ma, phien, tu, den):
	"""Đọc trọn /activities của một tài khoản trong [tu, den], mọi trang. Lỗi
	trang nào thì ném LoiMeta (không nhận một phần)."""
	from vagabond import quang_cao_meta as Q

	url = "https://%s/%s/%s/activities" % (Q.HOST, phien, tk)
	params = {"fields": "event_type,event_time,extra_data,translated_event_type", "limit": 200,
		"since": str(tu), "until": str(den), "access_token": ma}
	ra = []
	for _ in range(TOI_DA_TRANG):
		j = Q._goi(url, params, ma)
		for it in j.get("data") or []:
			x = doc_hoat_dong(it, tk)
			if x:
				ra.append(x)
		nxt = ((j.get("paging") or {}).get("next") or "")
		if not nxt:
			return ra
		if not Q.url_ke_hop_le(nxt):
			raise Q.LoiMeta(Q.LOI_TU_CHOI, "Trang kế tiếp không thuộc máy chủ Meta.")
		url, params = nxt, None
	raise Q.LoiMeta(Q.LOI_DU_LIEU, "Quá %d trang nhật ký tài khoản." % TOI_DA_TRANG)


def dong_bo(so_ngay=SO_NGAY_DOC):
	"""Đọc các lần trừ tiền gần đây của mọi tài khoản quảng cáo đang bật đọc ở
	Cài đặt (mục Chi phí quảng cáo Meta). Một tài khoản lỗi không chặn tài khoản
	khác. Trả {tài khoản: số lần mới | lỗi}."""
	from vagabond import quang_cao_meta as Q

	cfg, loi = Q._cau_hinh()
	if not cfg["bat"] or loi:
		return {"bat": cint(cfg.get("bat")), "loi": loi}
	ma = Q._ma()
	phien = Q._phien_ban()
	den = getdate(nowdate())
	kq = {}
	for tk in cfg["tai_khoan"]:
		try:
			# Đọc bù từ ngày bắt đầu ở Cài đặt cho tới khi tài khoản này đọc bù thành công
			# một lần (anh Việt muốn có cả tháng cũ). Mốc giữ theo từng tài khoản.
			khoa_bu = KHOA_BU + tk
			tu = tu_ngay_doc(den, so_ngay, cfg.get("tu_ngay"), frappe.db.get_global(khoa_bu))
			moi = 0
			for lan in doc_nhat_ky(tk, ma, phien, tu, add_days(den, 1)):
				_ten, la_moi = _ghi_lan(lan, tk)
				moi += 1 if la_moi else 0
			if cfg.get("tu_ngay"):
				frappe.db.set_global(khoa_bu, str(getdate(cfg["tu_ngay"])))
			frappe.db.commit()
			kq[tk] = moi
		except Q.LoiMeta as e:
			frappe.db.rollback()
			frappe.log_error(Q.che("%s: %s" % (e.loai, e.chu), ma), "Đọc lần trừ tiền Meta lỗi %s" % tk)
			kq[tk] = {"loi": Q.CAU_LOI.get(e.loai, e.loai)}
		except Exception:
			frappe.db.rollback()
			frappe.log_error(Q.che(frappe.get_traceback(), ma), "Đọc lần trừ tiền Meta lỗi %s" % tk)
			kq[tk] = {"loi": Q.CAU_LOI[Q.LOI_DU_LIEU]}
	return kq


def dong_bo_tu_dong():
	"""Nhịp mỗi giờ (hooks.py). Khoá có tên để nút Đọc lại không chạy chồng."""
	r = frappe.db.sql("select get_lock('vgb_meta_tru_the', 0)")
	if not r or r[0][0] != 1:
		return {"dang_chay": 1}
	try:
		return dong_bo()
	finally:
		frappe.db.sql("select release_lock('vgb_meta_tru_the')")


def nhan_thu(d):
	"""Gọi từ hoa_don_thu.xu_ly_thu cho thư của Meta. Trả True nếu thư là biên lai
	trừ tiền đã nhận (thư không thành dòng Hoá đơn thư của Thu mua). Thư Meta
	không có ID giao dịch thì trả False để luồng thư hoá đơn xử như cũ."""
	if not la_thu_meta(d.get("nguoi_gui"), d.get("tieu_de")):
		return False
	chu = chu_tu_html(d.get("than_html")) if d.get("than_html") else (d.get("than") or "")
	lan = doc_thu_bien_lai(d.get("tieu_de"), chu)
	if not lan:
		return False
	luc = luc_thu_vn(d.get("gui_goc"))
	if luc:
		lan.setdefault("luc_tru", luc)
	ten, _moi = _ghi_lan(lan)
	if not ten:
		return False
	if d.get("message_id"):
		frappe.db.set_value(DT, ten, "thu_bien_lai", str(d["message_id"])[:140])
	if not frappe.db.get_value(DT, ten, "bien_lai"):
		tep = [(t, b) for t, b in (d.get("tep") or []) if str(t).lower().endswith(".pdf")]
		if tep:
			_dinh(ten, tep[0][0], tep[0][1])
		elif d.get("than_html"):
			_dinh(ten, "bien-lai-meta-%s.html" % lan["ma_gd"][:40], str(d["than_html"]).encode("utf-8"))
	return True


def _dinh(ten, ten_tep, b):
	f = frappe.get_doc({"doctype": "File", "file_name": ten_tep, "is_private": 1, "content": b,
		"attached_to_doctype": DT, "attached_to_name": ten, "attached_to_field": "bien_lai"})
	f.save(ignore_permissions=True)
	frappe.db.set_value(DT, ten, "bien_lai", f.file_url)
	return f.file_url


def _cty():
	from vagabond import chi_phi_meta

	return chi_phi_meta._cty()


def _gd_the(cac_ky, cty=None):
	"""Giao dịch thẻ Meta của các tháng, tính bằng đúng chi_phi_meta.tinh_thang
	(một nguồn với màn Đối soát chi phí Meta). Chỉ đọc."""
	from vagabond import but_toan_nhap as BN
	from vagabond import chi_phi_meta as C

	cty = cty or _cty()
	ra = []
	for ky in sorted(set(cac_ky)):
		if not BN.ky_hop_le(ky):
			continue
		try:
			t = C.tinh_thang(cty, ky, BN.doc_ban_ghi(BN.LOAI_META, cty, ky))
		except Exception:
			# Công ty chưa có tài khoản 6417, sao kê hỏng: màn vẫn hiện, ghi "Chưa thấy trên sao kê thẻ".
			frappe.log_error(frappe.get_traceback(), "meta_tru_the: đọc giao dịch thẻ %s" % ky)
			continue
		ra += [g for g in t["giao_dich"] if g.get("phan_loai") == "meta"]
	return ra


def _khop_quanh(rows):
	"""Ghép giao dịch thẻ cho các hồ sơ đang xét, MỘT nguồn cho danh sách, xem và Việc cần làm
	(Codex #888). Hồ sơ mọi trạng thái quanh khoảng ngày (cả hồ sơ đã duyệt giữ khoá thẻ) cùng dự
	ghép, để giao dịch đã thuộc hồ sơ khác không bị ghép lại cho hồ sơ đang xét. Trả {ma_gd: gd}."""
	if not rows:
		return {}
	ngay = sorted(str(r.luc_tru or nowdate())[:10] for r in rows)
	tu, den = add_days(ngay[0], -SO_NGAY_KHOP - 2), add_days(ngay[-1], SO_NGAY_KHOP + 2)
	quanh = frappe.get_all(DT, filters=_loc({"luc_tru": ["between", [str(tu), str(den) + " 23:59:59"]]}),
		fields=TRUONG_DS, limit_page_length=0)
	co = {r.name for r in quanh}
	cac = list(quanh) + [r for r in rows if r.name not in co]
	return khop_ca_loat(cac, _gd_the(khoang_ky(add_days(ngay[0], -1), add_days(ngay[-1], SO_NGAY_KHOP))))


def _dong(r, g):
	ra = _dong_tho(r, g)
	ra["soat"] = soat(ra)
	return ra


def _dong_tho(r, g):
	return {"name": r.name, "ma_gd": r.ma_gd, "luc_tru": str(r.luc_tru or ""), "so_tien": r.so_tien, "tien_te": r.tien_te or "VND",
		"the": r.the or "", "tham_chieu": r.tham_chieu or "", "trang_thai": r.trang_thai, "co_bien_lai": 1 if r.bien_lai else 0,
		"the_khop": ghi_chu_the(g), "khoa_the": (g or {}).get("khoa") or r.khoa_the or "", "canh_bao": r.canh_bao or "", "tien_the": (g or {}).get("tien") or 0}


TRUONG_DS = ["name", "ma_gd", "luc_tru", "so_tien", "tien_te", "the", "tham_chieu", "trang_thai", "bien_lai", "khoa_the",
	"canh_bao", "tai_khoan_qc"]


def _kiem_doc_qc():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("QCMETA", lambda: _kiem(VAI_LAP | VAI_DUYET | {"Accounts User"}))


def _kiem_doc_the():
	# Cửa cũ còn phục vụ kế toán từ Việc cần làm; Marketing phải qua quyền ô.
	from vagabond.quyen_vao import doc_chinh_sach_hieu_luc
	if doc_chinh_sach_hieu_luc() is None:
		return _kiem(VAI_LAP | VAI_DUYET | {"Accounts User"})
	if _vai() & (VAI_DUYET | {"Accounts User"}):
		return _kiem(VAI_LAP | VAI_DUYET | {"Accounts User"})
	return _kiem_doc_qc()


def _xem_sau_ghi(ten):
	from vagabond.quyen_vao import doc_chinh_sach_hieu_luc
	if doc_chinh_sach_hieu_luc() is None:
		return xem(ten)
	_kiem(VAI_LAP | VAI_DUYET | {"Accounts User"})
	return _doc_xem(ten)


@frappe.whitelist()
def danh_sach(tu=None, den=None, trang_thai=None):
	_kiem_doc_the()
	return _doc_danh_sach(tu, den, trang_thai)


@frappe.whitelist()
def danh_sach_qc(tu=None, den=None, trang_thai=None):
	_kiem_doc_qc()
	return _doc_danh_sach(tu, den, trang_thai)


def _doc_danh_sach(tu=None, den=None, trang_thai=None):
	den = getdate(den or nowdate())
	tu = getdate(tu or add_days(den, -30))
	rows = frappe.get_all(DT, filters=_loc({"luc_tru": ["between", [str(tu) + " 00:00:00", str(den) + " 23:59:59"]]}),
		fields=TRUONG_DS, order_by="luc_tru desc", limit_page_length=0)
	khop = _khop_quanh(rows)
	dem = dem_trang_thai(rows)
	tong = sum(float(r.so_tien or 0) for r in rows if (r.tien_te or "VND") == "VND")
	ds = [_dong(r, khop.get(r.ma_gd)) for r in rows if khop_loc(trang_thai, r.trang_thai)]
	v = _vai()
	return {"rows": ds, "dem": dem, "tong": tong, "tu": str(tu), "den": str(den),
		"duoc_lap": 1 if v & VAI_LAP else 0, "duoc_duyet": 1 if v & VAI_DUYET else 0,
		"doc_luc": frappe.db.get_single_value(CAI_DAT, "meta_ads_bat") and 1 or 0}


@frappe.whitelist()
def xem(ten):
	_kiem_doc_the()
	return _doc_xem(ten)


@frappe.whitelist()
def xem_qc(ten=None):
	_kiem_doc_qc()
	return _doc_xem(ten)


def _doc_xem(ten):
	r = frappe.get_doc(DT, ten)
	g = _khop_quanh([r]).get(r.ma_gd)
	ra = _dong(r, g)
	v = _vai()
	ra.update({"ghi_chu": r.ghi_chu or "", "ly_do_tra": r.ly_do_tra or "", "bien_lai": r.bien_lai or "", "nguon": r.nguon or "",
		"tai_khoan_qc": r.tai_khoan_qc or "", "nguoi_lap": r.nguoi_lap or "", "luc_lap": str(r.luc_lap or ""),
		"nguoi_duyet": r.nguoi_duyet or "", "luc_duyet": str(r.luc_duyet or ""), "link_meta": link_meta(r.tai_khoan_qc),
		"duoc_lap": 1 if (v & VAI_LAP and chuyen(r.trang_thai, "lap")) else 0,
		"duoc_duyet": 1 if (v & VAI_DUYET and chuyen(r.trang_thai, "duyet")) else 0,
		"ngay_the": (g or {}).get("ngay_gd") or "", "tien_the": (g or {}).get("tien") or 0})
	return ra


def _doi(ten, hanh_dong, **gt):
	"""Đổi trạng thái sau khoá dòng (hai người bấm cùng lúc: người sau thấy trạng thái mới)."""
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ten,))
	tt = frappe.db.get_value(DT, ten, "trang_thai")
	moi = chuyen(tt, hanh_dong)
	if not moi:
		frappe.throw("Hồ sơ đang ở trạng thái %s nên không làm được thao tác này. Tải lại màn để xem trạng thái mới." % (tt or "không rõ"))
	gt["trang_thai"] = moi
	frappe.db.set_value(DT, ten, gt)
	return moi


@frappe.whitelist(methods=["POST"])
def lap_ho_so(ten, ghi_chu=None):
	"""Marketing gửi kế toán duyệt. Giữ khoá giao dịch thẻ đã khớp lúc gửi."""
	_kiem(VAI_LAP)
	_khoa(ten)
	x = _xem_sau_ghi(ten)
	tt = _doi(ten, "lap", ghi_chu=(ghi_chu or "").strip()[:500] if ghi_chu is not None else frappe.db.get_value(DT, ten, "ghi_chu"),
		nguoi_lap=frappe.session.user, luc_lap=now_datetime(), ly_do_tra="", khoa_the=x.get("khoa_the") or "")
	return {"trang_thai": tt}


@frappe.whitelist(methods=["POST"])
def lap_ca_loat(ten_ds):
	"""Nút "Lập hồ sơ cho cả N lần": gửi mọi hồ sơ Chưa lập trong danh sách đã chọn."""
	_kiem(VAI_LAP)
	ds = json.loads(ten_ds) if isinstance(ten_ds, str) else list(ten_ds or [])
	so, bo = 0, 0
	for ten in ds[:200]:
		if frappe.db.get_value(DT, ten, "trang_thai") != TT_CHUA:
			bo += 1
			continue
		lap_ho_so(ten)
		so += 1
	return {"so": so, "bo": bo}


@frappe.whitelist(methods=["POST"])
def duyet(ten):
	_kiem(VAI_DUYET)
	_khoa(ten)
	return {"trang_thai": _duyet_mot(ten, _xem_sau_ghi(ten))}


def _khoa(ten):
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ten,))


def _duyet_mot(ten, x):
	"""Duyệt một hồ sơ đã khoá (Codex #888): lưu luôn khoá giao dịch thẻ máy đã soát, để giao dịch
	này thuộc hẳn hồ sơ đã duyệt, không bị ghép sang hồ sơ khác cùng tiền về sau. Chưa khớp thẻ
	thì giữ khoá cũ (nếu có)."""
	gt = {"nguoi_duyet": frappe.session.user, "luc_duyet": now_datetime()}
	if x.get("khoa_the"):
		gt["khoa_the"] = x["khoa_the"]
	return _doi(ten, "duyet", **gt)


@frappe.whitelist(methods=["POST"])
def duyet_may_soat_du(ten_ds):
	"""Nút "Duyệt N hồ sơ máy soát đủ" của kế toán (v925). Mỗi hồ sơ khoá rồi soát lại; hồ sơ nào
	không còn đủ hay đã đổi trạng thái thì bỏ qua, không duyệt."""
	_kiem(VAI_DUYET)
	ds = json.loads(ten_ds) if isinstance(ten_ds, str) else list(ten_ds or [])
	so = 0
	ten_ds = sorted({str(x) for x in ds[:200] if x})
	for ten in ten_ds:
		_khoa(ten)
	# Khoá hết rồi mới đọc và ghép sao kê thẻ MỘT lần cho cả loạt (cùng nguồn _khop_quanh với màn).
	rows = frappe.get_all(DT, filters=_loc({"name": ["in", ten_ds]}), fields=TRUONG_DS, limit_page_length=0) if ten_ds else []
	rows = [r for r in rows if r.name in set(ten_ds)]
	khop = _khop_quanh(rows)
	for r in rows:
		d = _dong(r, khop.get(r.ma_gd))
		if not chuyen(r.trang_thai, "duyet") or d["soat"]:
			continue
		_duyet_mot(r.name, d)
		so += 1
	return {"so": so, "bo": len(ten_ds) - so}


@frappe.whitelist(methods=["POST"])
def tra_lai(ten, ly_do=None):
	_kiem(VAI_DUYET)
	ly = (ly_do or "").strip()
	if not ly:
		frappe.throw("Ghi lý do trả lại để Marketing biết cần bổ sung gì.")
	return {"trang_thai": _doi(ten, "tra", ly_do_tra=ly[:500], nguoi_duyet=frappe.session.user, luc_duyet=now_datetime())}


@frappe.whitelist(methods=["POST"])
def gan_bien_lai(ten, tep):
	"""Đính PDF biên lai Marketing tải từ Meta. Chỉ nhận tệp do chính người bấm vừa
	tải lên; hồ sơ đã duyệt thì không đổi."""
	_kiem(VAI_LAP | VAI_DUYET)
	tt = frappe.db.get_value(DT, ten, "trang_thai")
	if tt not in (TT_CHUA, TT_TRA, TT_CHO):
		frappe.throw("Hồ sơ đã duyệt, không đổi biên lai được.")
	f = frappe.db.get_value("File", {"name": tep, "owner": frappe.session.user}, ["name", "file_url"], as_dict=True)
	if not f:
		frappe.throw("Không thấy tệp vừa tải. Tải lại tệp rồi thử lại.")
	frappe.db.set_value("File", f.name, {"attached_to_doctype": DT, "attached_to_name": ten, "attached_to_field": "bien_lai"})
	frappe.db.set_value(DT, ten, "bien_lai", f.file_url)
	if tt == TT_TRA:
		# v925: kế toán trả lại vì thiếu biên lai, Marketing đính xong là hồ sơ về lại chờ kế toán.
		frappe.db.set_value(DT, ten, "trang_thai", TT_CHUA)
	return {"bien_lai": f.file_url}


@frappe.whitelist()
def tai_bien_lai(ten):
	_kiem_doc_the()
	return _doc_tai_bien_lai(ten)


@frappe.whitelist()
def tai_bien_lai_qc(ten=None):
	_kiem_doc_qc()
	return _doc_tai_bien_lai(ten)


def _doc_tai_bien_lai(ten):
	"""Ruột tệp biên lai của một hồ sơ, base64, cho nút Xem biên lai.

	Vì sao không đưa thẳng đường /private/files (anh Việt 21/12/2026: bấm Xem
	biên lai ra trang "Forbidden - Bạn không có quyền truy cập tệp này"):
	Frappe chỉ cho tải tệp riêng khi trình duyệt mở link còn phiên đăng nhập VÀ
	người đó có quyền đọc doctype của hồ sơ. App trên màn hình chính iPhone mở
	link ở khung trình duyệt khác, không mang phiên đăng nhập; vai Giám đốc,
	AP Giám đốc lập được hồ sơ nhưng không có quyền đọc doctype. Đường này kiểm
	quyền theo đúng bộ vai của màn hồ sơ rồi máy đọc tệp hộ.

	Chống đọc chùi: chỉ đọc tệp đang đính vào ĐÚNG hồ sơ này."""
	from vagabond.hoan_tien import ruot_tep_b64

	ten = (ten or "").strip()
	url = frappe.db.get_value(DT, ten, "bien_lai") if ten else None
	if not url:
		frappe.throw("Hồ sơ %s chưa có biên lai. Tải lại màn rồi thử lại." % (ten or ""))
	f = frappe.db.get_value("File", {"file_url": url, "attached_to_doctype": DT, "attached_to_name": ten},
		["name", "file_name", "file_url"], as_dict=True)
	if not f:
		frappe.throw("Không thấy tệp biên lai đính vào hồ sơ %s. Bấm Đính biên lai để đính lại." % ten)
	ra = ruot_tep_b64(f, co="lon", ten_lui="bien-lai-meta")
	if str(f.file_name or f.file_url or "").lower().endswith((".html", ".htm")):
		ra["mime"] = "text/html"
	return ra


@frappe.whitelist(methods=["POST"])
def doc_lai():
	"""Nút Đọc lại từ Meta trên thẻ Trừ thẻ."""
	_kiem(VAI_LAP | VAI_DUYET)
	kq = dong_bo_tu_dong()
	loi = [v["loi"] for v in kq.values() if isinstance(v, dict) and v.get("loi")] if isinstance(kq, dict) else []
	if kq.get("dang_chay"):
		return {"loi_nhan": "Máy đang đọc dở lượt trước. Chờ một phút rồi tải lại màn."}
	if "bat" in kq and not kq.get("bat"):
		return {"loi_nhan": "Đọc chi phí Meta đang tắt. Quản trị bật ở Cài đặt, mục Chi phí quảng cáo Meta."}
	moi = sum(v for v in kq.values() if isinstance(v, int) and not isinstance(v, bool))
	return {"loi_nhan": ("; ".join(str(x) for x in loi if x)) or ("Đã đọc xong, có %d lần trừ tiền mới." % moi), "moi": moi}


NV_DUYET = "Duyệt hồ sơ trừ tiền Meta (máy soát đủ)"
NV_XEM = "Hồ sơ trừ tiền Meta cần kế toán xem"
NV_BIEN_LAI = "Đính biên lai Meta"
NV_TRA = "Hồ sơ Meta bị trả lại"


def nhom_viec(dong, la_lap, la_duyet):
	"""Nhóm Việc cần làm của một hồ sơ, theo kết quả máy soát (v925). THUẦN. Trả danh sách tên nhóm.

	Marketing chỉ còn việc khi hồ sơ thiếu biên lai hay bị trả lại. Kế toán thấy hồ sơ máy soát đủ để
	duyệt, và hồ sơ có điều cần xem (lệch tiền, hay Marketing đã gửi mà máy chưa soát đủ). Hồ sơ Chưa lập
	chỉ chờ sao kê thẻ về thì chưa ai phải làm gì."""
	tt, thieu = dong.get("trang_thai"), dong.get("soat") or []
	ra = []
	if la_lap:
		if tt == TT_TRA:
			ra.append(NV_TRA)
		elif tt in (TT_CHUA, TT_CHO) and "Chưa có biên lai" in thieu:
			ra.append(NV_BIEN_LAI)
	if la_duyet and tt in (TT_CHUA, TT_CHO):
		if not thieu:
			ra.append(NV_DUYET)
		elif tt == TT_CHO or "Số tiền cần kế toán xem" in thieu:
			ra.append(NV_XEM)
	return ra


def viec(vai):
	"""Việc cần làm theo máy soát (v925): Marketing đính biên lai còn thiếu, sửa hồ sơ bị trả lại;
	kế toán duyệt hồ sơ máy soát đủ, xem hồ sơ có điều cần xem."""
	from vagabond import viec_tu_dong as vtd

	vai = set(vai or ())
	la_lap, la_duyet = bool(vai & VAI_LAP), bool(vai & VAI_DUYET)
	if not (la_lap or la_duyet):
		return []
	rows = frappe.get_all(DT, filters=_loc({"trang_thai": ["in", [TT_CHUA, TT_CHO, TT_TRA]]}),
		fields=TRUONG_DS + ["ly_do_tra"], order_by="luc_tru desc", limit_page_length=0)
	if not rows:
		return []
	khop = _khop_quanh(rows)
	ra = []
	for r in rows:
		d = _dong(r, khop.get(r.ma_gd))
		for ten_nhom in nhom_viec(d, la_lap, la_duyet):
			phu = "Meta trừ %s %s" % ("{:,.0f}".format(float(r.so_tien or 0)).replace(",", "."), "đ" if (r.tien_te or "VND") == "VND" else r.tien_te)
			if ten_nhom == NV_TRA and r.ly_do_tra:
				phu += ". Lý do: " + r.ly_do_tra
			elif ten_nhom == NV_XEM:
				phu += ". " + ", ".join(d["soat"] or ["Marketing đã gửi"])
			ra.append(vtd.dong_viec("meta_tru_the", r.name, ten_nhom, phu, str(r.luc_tru or "")[:10], False))
	return ra
