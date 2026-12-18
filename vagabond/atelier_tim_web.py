# -*- coding: utf-8 -*-
"""Vagabond Atelier tìm nhà nhập khẩu, nhà phân phối sỉ trên mạng (#825, v899).

Anh Việt 18/12/2026 chọn trên thẻ quyết định: "Máy tự tìm, Thu mua duyệt". Rồi dặn
thêm: Vagabond mua SỈ từ nhà nhập khẩu, nhà phân phối (kiểu Classic Fine Foods, Good
Food), không mua ở cửa hàng bán lẻ; sửa bằng câu là máy tìm lại; máy soạn email xin báo
giá để gửi các bên.

Ba nguyên tắc:
1. Ra ngoài chỉ có TÊN MẶT HÀNG, loại bên bán và khu vực. Không gửi giá, số lượng,
   nhà cung cấp hiện tại hay bất kỳ số liệu mua nào của tiệm.
2. Kết quả trên mạng KHÔNG tự vào sổ. Mỗi dòng chờ Thu mua duyệt: bấm Nhận thì mới
   thành nhà cung cấp (qua màn Tạo nhà cung cấp sẵn có) và, nếu có giá công khai,
   thành Báo giá nhà cung cấp NHÁP (giá tham khảo có ghi nguồn).
3. Email xin báo giá máy chỉ SOẠN. Thu mua đọc lại, sửa, bấm Gửi mới đi.

Phần THUẦN (không chạm Frappe): dựng yêu cầu AI, đọc kết quả, gộp với lần tìm trước,
soạn email. Phần chạm hệ ở vagabond/atelier.py. Ca kiểm khung:
khung/kiem_thu/thu_atelier_tim_web_899.py.
"""

import hashlib
import json
import re

from vagabond import atelier_core as ac

# Loại bên bán và khu vực: một nguồn ở atelier_core (cấu hình app kiểm ở đó).
LOAI_BEN = ac.LOAI_BEN
BEN_MAC_DINH = ac.BEN_MAC_DINH
KHU_VUC = ac.KHU_VUC
KHU_MAC_DINH = ac.KHU_MAC_DINH
tieu_chi = ac.tieu_chi_tim
mo_ta_tieu_chi = ac.mo_ta_tieu_chi

TRANG_THAI = {"cho": "Chờ duyệt", "nhan": "Đã nhận", "bo": "Bỏ qua"}

TOI_DA_DONG = 12
TOI_DA_TIM_WEB = 6
DAI_TRA_LOI = 6000
VONG_TOI_DA = 3
CHO_GIAY = 150
# Một lần bấm Tìm tối đa bấy nhiêu lần trong ngày cho mỗi người (mỗi lần tốn tiền AI).
TOI_DA_TIM_NGAY = 10
# Trạng thái "đang tìm" quá bấy nhiêu phút coi như việc nền đã chết, cho tìm lại.
PHUT_KET = 10

TOOL_MOI = "web_search_20260318"
TOOL_CU = "web_search_20250305"

# Tên miền sàn thương mại điện tử, mạng xã hội, trang so giá: không phải bên bán sỉ.
_MIEN_LOAI = ("shopee.", "lazada.", "tiki.vn", "sendo.vn", "tiktok.com", "facebook.com", "fb.com",
	"websosanh.vn", "bachhoaxanh.com", "lottemart.vn", "winmart.vn", "coopmart", "co.op", "emart.com.vn",
	"amazon.", "ebay.", "alibaba.com", "aliexpress.")

# Chặn ngay ở công cụ tìm (đỡ tốn lượt tìm vào trang bán lẻ).
MIEN_CHAN = ("shopee.vn", "lazada.vn", "tiki.vn", "sendo.vn", "tiktok.com", "facebook.com", "websosanh.vn",
	"bachhoaxanh.com", "lottemart.vn", "winmart.vn")

_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_URL = re.compile(r"^https?://[^\s<>\"']+$", re.I)


# ------------------------------------------------------------------ dựng yêu cầu AI


HE_THONG = (
	"Bạn là trợ lý Thu mua của một tiệm bánh ở Việt Nam. Tiệm mua SỈ cho sản xuất, nên chỉ tìm bên bán sỉ "
	"theo đúng loại được yêu cầu. Dùng công cụ tìm kiếm web để tìm. Quy tắc:\n"
	"1. Chỉ ghi điều có trên trang web bạn đã mở được. Không đoán, không suy ra email, số điện thoại, địa chỉ hay giá.\n"
	"2. Mỗi bên phải có nguon_url là trang chứa thông tin của bên đó.\n"
	"3. Giá chỉ ghi khi trang công bố rõ số tiền và đơn vị bán (ví dụ thùng 12 hộp 1 lít). Không có thì để null.\n"
	"4. Không lấy sàn thương mại điện tử, mạng xã hội, trang so sánh giá, siêu thị, trừ khi được yêu cầu lấy cả cửa hàng bán lẻ.\n"
	"5. Trả lời CHỈ bằng một khối JSON, không thêm chữ nào khác, dạng:\n"
	'{"ben": [{"ten": "...", "loai": "nhap_khau|phan_phoi|hang|ban_le", "website": "https://...", '
	'"email": "...", "dien_thoai": "...", "dia_chi": "...", "gia": 2150000, "don_vi_gia": "thùng 12 hộp 1 lít", '
	'"thuong_hieu": "...", "nguon_url": "https://...", "ghi_chu": "một câu ngắn"}]}\n'
	"Tối đa %d bên, bên đáng tin và gần khu vực nhất lên trước." % TOI_DA_DONG
)


def cau_hoi(ten_mat_hang, ch):
	"""Câu hỏi gửi AI: chỉ tên mặt hàng, loại bên và khu vực. THUẦN."""
	ben, khu = tieu_chi(ch)
	ten = re.sub(r"\s+", " ", str(ten_mat_hang or "")).strip()[:120]
	loai = ", ".join(LOAI_BEN[x].lower() for x in ben)
	return ("Mặt hàng cần mua sỉ: %s.\nLoại bên bán cần tìm: %s.\nKhu vực: %s.\n"
		"Tìm các bên đang bán mặt hàng này (đúng sản phẩm, hoặc cùng loại nếu tên là loại hàng), kèm thông tin liên hệ "
		"và giá nếu có công bố." % (ten, loai, KHU_VUC[khu] + ", Việt Nam" if khu != "toan_quoc" else "toàn Việt Nam"))


def cong_cu(mo_hinh, ch):
	"""Khai công cụ tìm web theo đời mô hình. THUẦN."""
	_ben, khu = tieu_chi(ch)
	from vagabond import mo_hinh_ai
	cc = {"type": TOOL_MOI if mo_hinh_ai.doi_moi(mo_hinh) else TOOL_CU, "name": "web_search",
		"max_uses": TOI_DA_TIM_WEB, "blocked_domains": list(MIEN_CHAN)}
	vi_tri = {"type": "approximate", "country": "VN", "timezone": "Asia/Ho_Chi_Minh"}
	if khu == "hcm":
		vi_tri["city"] = "Ho Chi Minh City"
	elif khu == "ha_noi":
		vi_tri["city"] = "Hanoi"
	elif khu == "da_nang":
		vi_tri["city"] = "Da Nang"
	cc["user_location"] = vi_tri
	return cc


def than(mo_hinh, ten_mat_hang, ch, truoc=None):
	"""Thân yêu cầu /v1/messages kèm công cụ tìm web. `truoc` là nội dung trợ lý của vòng
	trước khi máy chủ AI trả pause_turn (đọc tiếp, không hỏi lại từ đầu). THUẦN."""
	from vagabond import mo_hinh_ai
	t = mo_hinh_ai.than_yeu_cau(mo_hinh, HE_THONG, cau_hoi(ten_mat_hang, ch), DAI_TRA_LOI, 0)
	t["tools"] = [cong_cu(mo_hinh, ch)]
	if truoc:
		t["messages"] = t["messages"] + [{"role": "assistant", "content": truoc}]
	return t


# ------------------------------------------------------------------ đọc kết quả


def chu_tra_loi(j):
	"""Ghép các khối chữ của câu trả lời cuối. Có trích nguồn thì một câu bị chia thành nhiều khối,
	nên ghép liền (không chèn xuống dòng) để khối JSON không bị cắt đôi. THUẦN."""
	return "".join(x.get("text") or "" for x in ((j or {}).get("content") or [])
		if isinstance(x, dict) and x.get("type") == "text")


def _khoi_json(chu):
	"""Lấy khối JSON cuối cùng trong chữ trả về (có thể nằm trong ```json). THUẦN."""
	s = str(chu or "")
	m = re.findall(r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```", s, re.S)
	ung_vien = list(reversed(m))
	i = s.find("{")
	if i >= 0:
		ung_vien.append(s[i:s.rfind("}") + 1])
	i = s.find("[")
	if i >= 0:
		ung_vien.append(s[i:s.rfind("]") + 1])
	for u in ung_vien:
		try:
			return json.loads(u)
		except ValueError:
			continue
	return None


def _mien(url):
	m = re.match(r"^https?://(?:www\.)?([^/:?#]+)", str(url or "").strip(), re.I)
	return m.group(1).lower() if m else ""


def _url(v):
	v = str(v or "").strip()
	return v[:300] if _URL.match(v) else ""


def _chu(v, dai):
	v = re.sub(r"\s+", " ", str(v or "")).strip()
	return re.sub(r"[<>{}]", "", v)[:dai]


def _sdt(v):
	v = str(v or "").strip()
	so = re.sub(r"[^\d+]", "", v)
	return _chu(v, 40) if 8 <= len(so.lstrip("+")) <= 15 else ""


def _gia(v):
	if v is None or isinstance(v, bool):
		return None
	if isinstance(v, (int, float)):
		f = float(v)
	else:
		f = ac.so_vn(re.sub(r"[^\d.,]", "", str(v)))
	if f is None or f < 1000 or f > 1e10:
		return None
	return round(f)


def khoa_dong(ten, website=""):
	"""Khoá ổn định của một bên: tên bỏ dấu + tên miền. Hai lần tìm ra cùng bên thì cùng khoá. THUẦN."""
	ten_kd = re.sub(r"\b(cong ty|cty|tnhh|co phan|cp|mtv|jsc|co\.? ?ltd|ltd|viet nam|vietnam)\b", " ", ac.bo_dau(ten))
	ten_kd = re.sub(r"[^a-z0-9]+", "", ten_kd)
	return hashlib.sha1((ten_kd + "|" + _mien(website)).encode("utf-8")).hexdigest()[:12]


def la_ban_le(d):
	"""Dòng này là bán lẻ hay sàn: loại AI ghi, hoặc tên miền nguồn/website thuộc danh sách loại. THUẦN."""
	if d.get("loai") == "ban_le":
		return True
	for u in (d.get("website"), d.get("nguon_url")):
		mien = _mien(u)
		if mien and any(x in mien for x in _MIEN_LOAI):
			return True
	return False


def doc_ket_qua(chu, ch):
	"""Chữ AI trả về -> (danh sách dòng đã lọc, số dòng bị loại). THUẦN.

	Dòng thiếu tên hay thiếu nguon_url hợp lệ bị bỏ (không có nguồn thì Thu mua không kiểm được).
	Bán lẻ, sàn bị bỏ khi tiêu chí không lấy bán lẻ. Loại bên không thuộc tiêu chí cũng bỏ.
	Email, điện thoại, giá sai dạng thì để trống, không đoán."""
	ben, _khu = tieu_chi(ch)
	j = _khoi_json(chu)
	ds = j.get("ben") if isinstance(j, dict) else j if isinstance(j, list) else None
	if not isinstance(ds, list):
		return None, 0
	ra, bo, da = [], 0, set()
	for x in ds:
		if not isinstance(x, dict):
			bo += 1
			continue
		d = {
			"ten": _chu(x.get("ten"), 120),
			"loai": x.get("loai") if x.get("loai") in LOAI_BEN else "",
			"website": _url(x.get("website")),
			"email": str(x.get("email") or "").strip()[:120],
			"dien_thoai": _sdt(x.get("dien_thoai")),
			"dia_chi": _chu(x.get("dia_chi"), 200),
			"gia": _gia(x.get("gia")),
			"don_vi_gia": _chu(x.get("don_vi_gia"), 60),
			"thuong_hieu": _chu(x.get("thuong_hieu"), 60),
			"nguon_url": _url(x.get("nguon_url")),
			"ghi_chu": _chu(x.get("ghi_chu"), 200),
		}
		if not _EMAIL.match(d["email"]):
			d["email"] = ""
		if d["gia"] is None or not d["don_vi_gia"]:
			d["gia"], d["don_vi_gia"] = None, ""
		if not d["ten"] or not d["nguon_url"]:
			bo += 1
			continue
		if la_ban_le(d):
			d["loai"] = "ban_le"
		if not d["loai"]:
			d["loai"] = "phan_phoi"
		if d["loai"] not in ben:
			bo += 1
			continue
		d["k"] = khoa_dong(d["ten"], d["website"] or d["nguon_url"])
		if d["k"] in da:
			continue
		da.add(d["k"])
		ra.append(d)
		if len(ra) >= TOI_DA_DONG:
			break
	return ra, bo


def gop(cu, moi):
	"""Gộp lần tìm mới với danh sách cũ. Dòng Thu mua đã nhận hay bỏ qua giữ nguyên trạng thái
	và mã nhà cung cấp, báo giá, lần gửi email; dòng cũ đã xử lý mà lần này không ra vẫn giữ
	(không mất dấu đã duyệt). Dòng cũ còn chờ duyệt mà lần này không ra thì bỏ. THUẦN."""
	cu = [d for d in (cu or []) if isinstance(d, dict) and d.get("k")]
	theo_k = {d["k"]: d for d in cu}
	ra, da = [], set()
	for d in moi or []:
		o = theo_k.get(d["k"])
		n = dict(d)
		n["trang_thai"] = "cho"
		# Codex #862: dòng cũ của mặt hàng KHÁC (trước khi đổi mặt hàng) không truyền trạng thái, mã
		# nhà cung cấp hay báo giá sang dòng mới, dù cùng một bên bán.
		if o and o.get("mh") == n.get("mh"):
			for k in ("trang_thai", "ncc", "ncc_ten", "bao_gia", "email_luc", "email_toi", "luc_nhan"):
				if o.get(k):
					n[k] = o[k]
		ra.append(n)
		da.add(d["k"])
	for o in cu:
		if o["k"] not in da and o.get("trang_thai") in ("nhan", "bo"):
			ra.append(o)
	return ra


def gan_mat_hang(ds, mh):
	"""Mỗi dòng nhớ mặt hàng đã dùng để tìm ra nó, và khoá dòng gồm cả mặt hàng (Codex #862): cùng một bên
	tìm cho hai mặt hàng là hai dòng, không ghi đè trạng thái, báo giá của nhau. THUẦN."""
	return [dict(d, mh=mh, k=hashlib.sha1(("%s|%s" % (mh, d.get("k") or "")).encode("utf-8")).hexdigest()[:12]) for d in ds or []]


def cua_mat_hang(ds, mh):
	"""Chỉ các dòng tìm cho đúng mặt hàng hiện tại của app. THUẦN."""
	return [d for d in ds or [] if d.get("mh") == mh]


def bo_cho_khac_mat_hang(ds, mh):
	"""Đổi mặt hàng: bỏ các dòng còn chờ duyệt của mặt hàng cũ; dòng đã nhận, đã bỏ giữ làm dấu. THUẦN."""
	return [d for d in ds or [] if d.get("mh") == mh or (d.get("trang_thai") or "cho") != "cho"]


def dem(ds):
	"""Đếm theo trạng thái cho hàng chip. THUẦN."""
	ra = {k: 0 for k in TRANG_THAI}
	for d in ds or []:
		t = d.get("trang_thai") or "cho"
		if t in ra:
			ra[t] += 1
	return ra


def tim_dong(ds, k):
	for d in ds or []:
		if d.get("k") == k:
			return d
	return None


# ------------------------------------------------------------------ email xin báo giá


def _so_gon(v):
	return ac._so_gon(v) if v is not None else ""


def soan_email(dong, ch, cty, nguoi, email_nguoi):
	"""Bản nháp email xin báo giá cho một bên. Thu mua đọc lại, sửa, rồi mới bấm Gửi. THUẦN.

	Chỉ nói mặt hàng, số lượng dự kiến (nếu app có) và điều cần báo; không nói giá đang mua
	hay giá của bên khác."""
	mh = ch.get("mat_hang_ten") or ch.get("mat_hang") or ""
	sl = ""
	if ch.get("so_luong") is not None:
		sl = "%s %s" % (_so_gon(ch["so_luong"]), ch.get("don_vi") or "")
	tieu_de = ("Xin báo giá %s - %s" % (mh, cty))[:140]
	dong_sl = ("- Số lượng dự kiến mỗi lần đặt: %s\n" % sl.strip()) if sl else ""
	dong_th = ("- Thương hiệu, quy cách: %s\n" % dong["thuong_hieu"]) if dong.get("thuong_hieu") else ""
	noi = (
		"Kính gửi %s,\n\n"
		"%s là tiệm bánh tại %s, đang tìm nhà cung cấp sỉ cho mặt hàng dưới đây và mong nhận báo giá của quý công ty:\n\n"
		"- Mặt hàng: %s\n%s%s\n"
		"Xin quý công ty báo giúp:\n"
		"1. Đơn giá trước VAT theo từng quy cách đóng gói (thùng, hộp, kg...)\n"
		"2. Số lượng đặt tối thiểu\n"
		"3. Phí giao hàng tới kho tại %s và thời gian giao\n"
		"4. Điều kiện thanh toán, có xuất hoá đơn GTGT hay không\n"
		"5. Thời hạn hiệu lực của báo giá\n\n"
		"Nếu có bảng giá hoặc catalogue, quý công ty gửi kèm giúp. Mọi trao đổi xin phản hồi về email %s.\n\n"
		"Trân trọng,\n%s\nBộ phận Thu mua, %s"
	) % (dong.get("ten") or "quý công ty", cty, KHU_VUC["hcm"], mh, dong_sl, dong_th, KHU_VUC["hcm"],
		email_nguoi or "này", nguoi or "", cty)
	return {"toi": dong.get("email") or "", "tieu_de": tieu_de, "noi_dung": noi}


def email_dung(e):
	return bool(_EMAIL.match(str(e or "").strip()))


def ghi_nguon_bao_gia(d, ngay):
	"""Chữ ghi ở phần điều khoản của Báo giá nhà cung cấp nháp lập từ giá trên mạng. THUẦN."""
	return ("Giá tham khảo công khai trên mạng, Vagabond Atelier đọc ngày %s. Đơn vị bán trên trang: %s. "
		"Nguồn: %s. Chưa phải báo giá của nhà cung cấp; chưa rõ đã gồm VAT và phí giao hay chưa. "
		"Xin báo giá chính thức rồi mới đặt hàng." % (ngay, d.get("don_vi_gia") or "không ghi", d.get("nguon_url") or ""))


def kiem_email(toi, tieu_de, noi_dung):
	"""(danh sách người nhận, [lỗi]) trước khi gửi. Tối đa 3 địa chỉ. THUẦN."""
	ds = [x.strip() for x in re.split(r"[,;\s]+", str(toi or "")) if x.strip()]
	loi = []
	if not ds:
		loi.append("Chưa có email người nhận.")
	sai = [x for x in ds if not _EMAIL.match(x)]
	if sai:
		loi.append("Email chưa đúng dạng: %s." % ", ".join(sai[:3]))
	if len(ds) > 3:
		loi.append("Mỗi lần gửi tối đa 3 địa chỉ.")
	if not str(tieu_de or "").strip():
		loi.append("Chưa có tiêu đề.")
	if len(str(noi_dung or "").strip()) < 20:
		loi.append("Nội dung email quá ngắn.")
	if len(str(noi_dung or "")) > 5000:
		loi.append("Nội dung email dài quá 5.000 ký tự.")
	return list(dict.fromkeys(ds)), loi


def html_email(noi_dung):
	"""Chữ thường -> HTML giữ xuống dòng, đã thoát ký tự. THUẦN."""
	t = str(noi_dung or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
	return "<div style=\"font-size:14px;line-height:1.5\">" + t.replace("\n", "<br>") + "</div>"
