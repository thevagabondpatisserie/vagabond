"""v728 (anh Việt duyệt giao diện 07/12/2026): trang Blog chuẩn SEO, Marketing tự viết và đăng trong
Biên tập web.

  /blog                         danh sách bài (bài nổi bật, bài mới, chip chủ đề có đếm, phân trang)
  /blog/chu-de/<slug>           danh sách bài một chủ đề
  /blog/<slug>                  một bài (đổi slug thì link cũ chuyển 301 sang link mới)

Máy chủ in sẵn toàn bộ chữ, ảnh, liên kết (đọc được khi không chạy JavaScript), như trang /mon.
Thân bài lưu dạng KHỐI có cấu trúc (đoạn, H2, H3, ảnh, danh sách, trích dẫn, Ý chính); máy chủ dựng
HTML và thoát mọi chữ, không bao giờ nhận HTML thô từ trình duyệt. Bài nháp, bài hẹn giờ chưa tới giờ
trả 404 với khách và Google.

Phần đầu tệp là phép THUẦN (slug, lọc khối, mục lục, phút đọc, HTML thân bài, dữ liệu cấu trúc,
phân trang); ca kiểm thu_blog_728 chạy thẳng các hàm này. Phần chạm Frappe ở cuối tệp."""
import datetime
import html
import json
import math
import re
import unicodedata
from urllib.parse import quote

GOC = "https://thevagabondpatisserie.com"
TIEM = "The Vagabond Pâtisserie"
LOGO = "/assets/vagabond/pwa/icon-512.png"
DT_BAI = "Vagabond Bai Blog"
DT_CHU_DE = "Vagabond Chu De Blog"
NHAP, DANG = "Nháp", "Đăng"
TT_NHAP, TT_DA_DANG, TT_HEN_GIO = "nhap", "da_dang", "hen_gio"
TAC_GIA_MAC_DINH = "Bếp The Vagabond"
MOI_TRANG = 9  # bài mới mỗi trang danh sách (lưới 3 cột trên máy tính)
CHU_MOI_PHUT = 200
TRAN = {"tieu_de": 150, "sapo": 400, "chu": 6000, "dong": 400, "so_dong": 40, "so_khoi": 200, "alt": 200, "chu_thich": 300,
	"tag": 40, "so_tag": 12, "hoi": 300, "dap": 3000, "so_hoi_dap": 20, "so_mon": 8, "seo_td": 70, "seo_mt": 200, "chu_de_mo_ta": 400}
LOAI_KHOI = ("doan", "h2", "h3", "anh", "ds", "trich", "y_chinh")
RE_ANH = re.compile(r"^/files/[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.(?:png|jpe?g|webp)$")
RE_SLUG = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,78})[a-z0-9]$")
CHU_MAC_DINH = {  # nhãn trên hai trang mới; chữ thật trong sổ nhãn (noi_dung_web.NHAN, nhóm Trang Blog)
	"blog_ten": "Blog", "blog_nhan": "Chuyện bánh", "blog_trang_chu": "Trang chủ", "blog_duong_dan": "Đường dẫn",
	"blog_gioi_thieu": "Câu chuyện từ bếp The Vagabond: hiểu về bánh, bánh theo mùa và cách thưởng thức trọn vị.",
	"blog_tat_ca": "Tất cả", "blog_chu_de": "Chủ đề", "blog_noi_bat": "Bài nổi bật", "blog_bai_moi": "Bài mới", "blog_xem_them": "Xem thêm bài",
	"blog_rong": "Chưa có bài viết nào trong mục này.", "blog_y_chinh": "Ý chính", "blog_trong_bai": "Trong bài này",
	"blog_banh_nhac": "Bánh nhắc trong bài", "blog_xem_dat": "Xem và đặt bánh", "blog_hoi_dap": "Câu hỏi thường gặp",
	"blog_chia_se": "Chia sẻ", "blog_chia_se_zalo": "Chia sẻ Zalo", "blog_chep": "Chép liên kết", "blog_da_chep": "Đã chép liên kết",
	"blog_cuoi_tieu_de": "The Vagabond", "blog_cuoi_chu": "Bánh ra lò mỗi sáng. Đặt trước để giữ bánh cho quý khách.",
	"blog_dat_banh": "Đặt bánh", "blog_nhan_zalo": "Nhắn Zalo", "blog_doc_tiep": "Đọc tiếp", "blog_phut_doc": "{so} phút đọc",
	"blog_tac_gia": "Bếp The Vagabond", "blog_trang_sau": "Trang sau", "blog_trang_truoc": "Trang trước",
	# v735 (bản vẽ anh Việt duyệt 07/12/2026)
	"blog_phut": "{so} phút", "blog_tat_ca_bai": "Tất cả bài", "blog_chan": "Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015",
	"blog_td": "Blog · The Vagabond Pâtisserie",
	"blog_mt": "Chuyện bánh Pháp, nguyên liệu và bếp của The Vagabond Pâtisserie, tiệm bánh ngọt thủ công ở trung tâm Sài Gòn.",
}


# Tên ô trong Biên tập web (thẻ Trang và chữ, nhóm Trang Blog).
TEN_NHAN = {
	"blog_ten": "Blog: tên trang (chữ lớn, dùng chữ Latin không dấu)", "blog_nhan": "Blog: nhãn nhỏ trên tên trang", "blog_trang_chu": "Blog: chữ Trang chủ ở đường dẫn",
	"blog_duong_dan": "Blog: tên vùng đường dẫn (máy đọc màn hình)", "blog_gioi_thieu": "Blog: câu giới thiệu dưới tên trang", "blog_tat_ca": "Blog: chip Tất cả",
	"blog_chu_de": "Blog: tên hàng chip chủ đề (máy đọc màn hình)", "blog_noi_bat": "Blog: tên vùng bài nổi bật (máy đọc màn hình)", "blog_bai_moi": "Blog: tiêu đề Bài mới",
	"blog_xem_them": "Blog: nút Xem thêm bài", "blog_rong": "Blog: câu khi chưa có bài", "blog_y_chinh": "Bài viết: tiêu đề khối Ý chính",
	"blog_trong_bai": "Bài viết: tiêu đề mục lục", "blog_banh_nhac": "Bài viết: tiêu đề Bánh nhắc trong bài", "blog_xem_dat": "Bài viết: chữ trên thẻ bánh",
	"blog_hoi_dap": "Bài viết: tiêu đề Câu hỏi thường gặp", "blog_chia_se": "Bài viết: tên vùng chia sẻ (máy đọc màn hình)", "blog_chia_se_zalo": "Bài viết: nút Chia sẻ Zalo",
	"blog_chep": "Bài viết: nút Chép liên kết", "blog_da_chep": "Bài viết: câu sau khi chép liên kết", "blog_cuoi_tieu_de": "Bài viết: chữ lớn khung cuối bài (chữ Latin không dấu)",
	"blog_cuoi_chu": "Bài viết: câu trong khung cuối bài", "blog_dat_banh": "Bài viết: nút Đặt bánh", "blog_nhan_zalo": "Bài viết: nút Nhắn Zalo",
	"blog_doc_tiep": "Bài viết: tiêu đề Đọc tiếp", "blog_phut_doc": "Blog: số phút đọc (giữ {so})", "blog_tac_gia": "Bài viết: tác giả mặc định",
	"blog_trang_sau": "Blog: chữ Trang sau", "blog_trang_truoc": "Blog: chữ Trang trước",
	"blog_phut": "Blog: số phút đọc trên thẻ bài nhỏ (giữ {so})", "blog_tat_ca_bai": "Bài viết: nút Tất cả bài ở Đọc tiếp",
	"blog_chan": "Blog: câu ở chân trang",
	"blog_td": "Google: tiêu đề trang Blog", "blog_mt": "Google: mô tả trang Blog (70 tới 160 ký tự)",
}


def e(s):
	return html.escape(str(s if s is not None else ""), quote=True)


def gon(s):
	return " ".join(str(s or "").split())


def _chu(nhan):
	"""t(khoá): chữ Marketing đã sửa trong sổ nhãn, không có thì chữ mặc định ở đây."""
	nhan = nhan or {}

	def t(khoa, thay=None):
		v = nhan.get(khoa)
		chu = v if isinstance(v, str) and v.strip() else CHU_MAC_DINH.get(khoa, "")
		for k, x in (thay or {}).items():
			chu = chu.replace("{%s}" % k, str(x))
		return chu
	return t


# ------------------------------------------------------------------ slug
def bo_dau(s):
	s = unicodedata.normalize("NFD", str(s or "").lower())
	return "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")


def slug_tu(s, tran=80):
	"""THUẦN: slug không dấu từ tiêu đề: "Bûche de Noël là gì?" thành buche-de-noel-la-gi. Cắt ở ranh
	giới từ cho vừa trần."""
	v = re.sub(r"[^a-z0-9]+", "-", bo_dau(s)).strip("-")
	if len(v) > tran:
		v = v[:tran].rsplit("-", 1)[0] if "-" in v[:tran] else v[:tran]
	return v.strip("-")


def slug_hop_le(v):
	v = str(v or "").strip()
	return bool(RE_SLUG.fullmatch(v)) and "--" not in v and v not in ("chu-de", "trang")


# ------------------------------------------------------------------ chữ trong dòng
RE_DAM = re.compile(r"\*\*(.+?)\*\*")
RE_LINK = re.compile(r"\[([^\]\n]{1,200})\]\(([^)\s]{1,300})\)")


def link_an_toan(u):
	"""Chỉ link trong web (/...) hoặc https; không javascript:, không //, không khoảng trắng."""
	u = str(u or "").strip()
	if re.search(r"[\s\\\"'<>]", u):
		return ""
	if u.startswith("/") and not u.startswith("//"):
		return u
	return u if re.match(r"^https://[^/@]+(/|$)", u) else ""


def dong_chu(s):
	"""THUẦN: một đoạn chữ của Marketing thành HTML an toàn. Thoát mọi ký tự trước, rồi mới nhận hai
	cú pháp gọn: **chữ đậm** và [chữ](link). Link ra ngoài mở tab mới. Xuống dòng giữ thành <br>."""
	chu = e(gon_dong(s))

	def lk(m):
		u = link_an_toan(html.unescape(m.group(2)))
		if not u:
			return m.group(0)
		ngoai = u.startswith("https://") and not u.startswith(GOC)
		return '<a href="%s"%s>%s</a>' % (e(u), ' target="_blank" rel="noopener"' if ngoai else "", m.group(1))
	chu = RE_LINK.sub(lk, chu)
	chu = RE_DAM.sub(r"<strong>\1</strong>", chu)
	return chu.replace("\n", "<br>")


def gon_dong(s):
	"""Bỏ khoảng trắng thừa trong từng dòng, giữ xuống dòng (tối đa một dòng trống)."""
	ds = [" ".join(x.split()) for x in str(s or "").replace("\r", "").split("\n")]
	return re.sub(r"\n{2,}", "\n", "\n".join(ds)).strip()


def chu_tron(s):
	"""Chữ trơn của một đoạn (bỏ cú pháp đậm và link), cho mục lục, phút đọc, mô tả."""
	s = RE_LINK.sub(r"\1", str(s or ""))
	return gon(RE_DAM.sub(r"\1", s))


# ------------------------------------------------------------------ khối thân bài
def _chuoi(x, truong, tran, ten, bat_buoc=False):
	v = gon_dong(x.get(truong)) if truong in ("chu", "dap") else gon(x.get(truong))
	if len(v) > tran:
		raise ValueError("%s dài quá %d ký tự." % (ten, tran))
	if bat_buoc and not v:
		raise ValueError("%s còn trống." % ten)
	return v


def anh_hop_le(u):
	return bool(RE_ANH.fullmatch(str(u or "").strip()))


def chuan_khoi(ds):
	"""THUẦN: kiểm và lọc thân bài. Chỉ nhận đúng các loại khối và đúng các ô của từng loại; khối rỗng
	bỏ đi; ảnh phải là ảnh đã tải lên (/files/...) và có alt. Sai thì ValueError có câu cho Marketing."""
	if isinstance(ds, str):
		ds = json.loads(ds or "[]")
	if not isinstance(ds, list):
		raise ValueError("Thân bài không đúng dạng. Tải lại màn soạn bài.")
	if len(ds) > TRAN["so_khoi"]:
		raise ValueError("Bài dài quá %d khối." % TRAN["so_khoi"])
	ra = []
	for i, x in enumerate(ds):
		if not isinstance(x, dict) or x.get("loai") not in LOAI_KHOI:
			raise ValueError("Khối thứ %d không đúng loại." % (i + 1))
		loai = x["loai"]
		if loai in ("doan", "h2", "h3"):
			chu = _chuoi(x, "chu", TRAN["chu"] if loai == "doan" else TRAN["dong"], "Khối thứ %d" % (i + 1))
			if loai != "doan" and "\n" in chu:
				chu = gon(chu)
			if chu:
				ra.append({"loai": loai, "chu": chu})
		elif loai == "anh":
			url = str(x.get("url") or "").strip()
			if not url:
				continue
			if not anh_hop_le(url):
				raise ValueError("Ảnh ở khối thứ %d phải là ảnh PNG, JPG hoặc WebP tải lên từ trình biên tập." % (i + 1))
			k = {"loai": "anh", "url": url, "alt": _chuoi(x, "alt", TRAN["alt"], "Mô tả ảnh (alt) ở khối thứ %d" % (i + 1), True),
				"chu_thich": _chuoi(x, "chu_thich", TRAN["chu_thich"], "Chú thích ảnh ở khối thứ %d" % (i + 1))}
			for c in ("rong", "cao"):
				try:
					v = int(x.get(c) or 0)
				except (TypeError, ValueError):
					v = 0
				if 0 < v <= 10000:
					k[c] = v
			ra.append(k)
		elif loai in ("ds", "y_chinh"):
			dong = x.get("dong")
			if isinstance(dong, str):
				dong = dong.split("\n")
			dong = [gon(d) for d in (dong or []) if gon(d)]
			if len(dong) > TRAN["so_dong"] or any(len(d) > TRAN["dong"] for d in dong):
				raise ValueError("Danh sách ở khối thứ %d quá dài." % (i + 1))
			if dong:
				k = {"loai": loai, "dong": dong}
				if loai == "ds":
					k["kieu"] = "so" if x.get("kieu") == "so" else "cham"
				ra.append(k)
		elif loai == "trich":
			chu = _chuoi(x, "chu", TRAN["chu"], "Trích dẫn ở khối thứ %d" % (i + 1))
			if chu:
				ra.append({"loai": "trich", "chu": chu, "nguon": _chuoi(x, "nguon", TRAN["chu_thich"], "Nguồn trích dẫn ở khối thứ %d" % (i + 1))})
	return ra


def chuan_hoi_dap(ds):
	if isinstance(ds, str):
		ds = json.loads(ds or "[]")
	ra = []
	for i, x in enumerate(ds or []):
		if not isinstance(x, dict):
			raise ValueError("Hỏi đáp thứ %d không đúng dạng." % (i + 1))
		hoi, dap = gon(x.get("hoi")), gon_dong(x.get("dap"))
		if not hoi and not dap:
			continue
		if not hoi or not dap:
			raise ValueError("Hỏi đáp thứ %d cần đủ câu hỏi và câu trả lời." % (i + 1))
		if len(hoi) > TRAN["hoi"] or len(dap) > TRAN["dap"]:
			raise ValueError("Hỏi đáp thứ %d dài quá." % (i + 1))
		ra.append({"hoi": hoi, "dap": dap})
	if len(ra) > TRAN["so_hoi_dap"]:
		raise ValueError("Tối đa %d cặp hỏi đáp." % TRAN["so_hoi_dap"])
	return ra


def chuan_tag(s):
	"""'#banh-sinh-nhat, panettone' thành ['banh-sinh-nhat', 'panettone']: bỏ dấu #, không trùng."""
	ds = s if isinstance(s, list) else re.split(r"[,\n]+", str(s or ""))
	ra = []
	for x in ds:
		v = gon(str(x).lstrip("#"))
		if v and v.lower() not in [y.lower() for y in ra]:
			if len(v) > TRAN["tag"]:
				raise ValueError("Thẻ #%s dài quá %d ký tự." % (v[:20], TRAN["tag"]))
			ra.append(v)
	if len(ra) > TRAN["so_tag"]:
		raise ValueError("Tối đa %d thẻ #." % TRAN["so_tag"])
	return ra


# ------------------------------------------------------------------ mục lục, phút đọc
def id_muc(chu, da):
	"""id của một H2 cho mục lục: slug của chữ; trùng thì thêm -2, -3."""
	g = slug_tu(chu_tron(chu), 60) or "muc"
	v, n = g, 2
	while v in da:
		v, n = "%s-%d" % (g, n), n + 1
	da.add(v)
	return v


def muc_luc(khoi):
	"""THUẦN: [(id, chữ)] của các H2 trong thân bài, đúng thứ tự, cùng id với html_than."""
	da = set()
	return [(id_muc(k["chu"], da), chu_tron(k["chu"])) for k in khoi or [] if k.get("loai") == "h2"]


def so_chu(bai):
	phan = [bai.get("tieu_de"), bai.get("sapo")]
	for k in bai.get("khoi") or []:
		phan += [k.get("chu"), k.get("chu_thich"), k.get("nguon")] + list(k.get("dong") or [])
	for x in bai.get("hoi_dap") or []:
		phan += [x.get("hoi"), x.get("dap")]
	return len(chu_tron(" ".join(str(p or "") for p in phan)).split())


def phut_doc(bai):
	"""THUẦN: số phút đọc, 200 chữ một phút, ít nhất 1."""
	return max(1, int(math.ceil(so_chu(bai) / float(CHU_MOI_PHUT))))


# ------------------------------------------------------------------ trạng thái
def chuan_luc(v):
	"""'2026-12-07 09:30:00' hoặc '2026-12-07T09:30' thành datetime; rỗng hoặc sai thì None."""
	if isinstance(v, datetime.datetime):
		return v.replace(tzinfo=None, microsecond=0)
	s = str(v or "").strip().replace("T", " ")[:19]
	for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
		try:
			return datetime.datetime.strptime(s, f)
		except ValueError:
			pass
	return None


def trang_thai(bai, bay):
	"""THUẦN: nhap | hen_gio (đã bấm Đăng, giờ đăng chưa tới) | da_dang."""
	if (bai or {}).get("trang_thai") != DANG:
		return TT_NHAP
	luc = chuan_luc(bai.get("ngay_dang"))
	return TT_HEN_GIO if luc and luc > bay else TT_DA_DANG


def khach_xem_duoc(bai, bay):
	return trang_thai(bai, bay) == TT_DA_DANG


def ngay_vn(v):
	luc = chuan_luc(v)
	return luc.strftime("%d/%m/%Y") if luc else ""


def iso(v):
	luc = chuan_luc(v)
	return luc.strftime("%Y-%m-%dT%H:%M:%S") + "+07:00" if luc else ""


# ------------------------------------------------------------------ HTML thân bài
def the_anh(url, alt, rong=0, cao=0, tai_ngay=False, lop=""):
	"""Ảnh có alt, width và height cố định (không xô trang lúc tải); ảnh đầu bài tải ngay, ảnh còn lại lazy."""
	rong, cao = (rong, cao) if rong and cao else (1600, 1000)
	return '<img%s src="%s" alt="%s" width="%d" height="%d"%s>' % (' class="%s"' % lop if lop else "", e(url), e(alt), rong, cao,
		' fetchpriority="high"' if tai_ngay else ' loading="lazy" decoding="async"')


def html_khoi(k, ids):
	loai = k["loai"]
	if loai == "doan":
		return "<p>%s</p>" % dong_chu(k["chu"])
	if loai == "h2":
		return '<h2 id="%s">%s</h2>' % (ids.pop(0), dong_chu(k["chu"]))
	if loai == "h3":
		return "<h3>%s</h3>" % dong_chu(k["chu"])
	if loai == "anh":
		return '<figure>%s%s</figure>' % (the_anh(k["url"], k["alt"], k.get("rong", 0), k.get("cao", 0)),
			"<figcaption>%s</figcaption>" % e(k["chu_thich"]) if k.get("chu_thich") else "")
	if loai == "ds":
		the = "ol" if k.get("kieu") == "so" else "ul"
		return "<%s>%s</%s>" % (the, "".join("<li>%s</li>" % dong_chu(d) for d in k["dong"]), the)
	if loai == "trich":
		return '<blockquote class="trich">%s%s</blockquote>' % (dong_chu(k["chu"]), "<cite>%s</cite>" % e(k["nguon"]) if k.get("nguon") else "")
	return ""


def tach_y_chinh(khoi):
	"""Khối Ý chính ĐẦU TIÊN đứng ở đầu bài (trước mục lục, như bản vẽ); khối Ý chính khác ở đúng chỗ."""
	for i, k in enumerate(khoi or []):
		if k.get("loai") == "y_chinh":
			return k, khoi[:i] + khoi[i + 1:]
	return None, list(khoi or [])


def html_y_chinh(k, t):
	return '<section class="y-chinh"><h2>%s</h2><ul>%s</ul></section>' % (e(t("blog_y_chinh")), "".join("<li>%s</li>" % dong_chu(d) for d in k["dong"]))


def html_than(khoi, t, chen=""):
	"""THUẦN: HTML của thân bài (không gồm khối Ý chính đầu tiên). H2 mang id cho mục lục.
	chen: thẻ Bánh nhắc trong bài; như bản vẽ, đứng ngay trước tiêu đề mục (H2) cuối khi bài có từ hai
	H2, không thì cuối thân bài."""
	_, con = tach_y_chinh(khoi)
	ids = [i for i, _c in muc_luc(khoi)]
	h2 = [i for i, k in enumerate(con) if k["loai"] == "h2"]
	cho = h2[-1] if chen and len(h2) >= 2 else None
	ra = []
	for i, k in enumerate(con):
		if i == cho:
			ra.append(chen)
		ra.append(html_y_chinh(k, t) if k["loai"] == "y_chinh" else html_khoi(k, ids))
	if chen and cho is None:
		ra.append(chen)
	return "".join(ra)


# ------------------------------------------------------------------ phân trang, đọc tiếp
def phan_trang(ds, trang, moi_trang=MOI_TRANG):
	"""THUẦN: (bài của trang, số trang, trang hiện tại). Trang ngoài khoảng thì None (trả 404)."""
	so = max(1, int(math.ceil(len(ds) / float(moi_trang))))
	if trang < 1 or trang > so:
		return None
	return ds[(trang - 1) * moi_trang:trang * moi_trang], so, trang


def doc_tiep(ds, bai, so=3):
	"""THUẦN: 3 bài cùng chủ đề mới nhất (trừ bài đang đọc); thiếu thì bù bài mới nhất chủ đề khác."""
	khac = [x for x in ds if x.get("slug") != bai.get("slug")]
	cung = [x for x in khac if bai.get("chu_de") and x.get("chu_de") == bai.get("chu_de")]
	return (cung + [x for x in khac if x not in cung])[:so]


def xep_bai(ds):
	"""Mới nhất trước (ngày đăng), cùng ngày thì theo tên."""
	return sorted(ds, key=lambda x: (str(chuan_luc(x.get("ngay_dang")) or ""), x.get("slug") or ""), reverse=True)


def dem_chu_de(ds, chu_de):
	"""[(chủ đề, số bài đã đăng)] theo thứ tự chủ đề; chủ đề chưa có bài thì không hiện chip."""
	dem = {}
	for x in ds:
		dem[x.get("chu_de")] = dem.get(x.get("chu_de"), 0) + 1
	return [(c, dem[c["name"]]) for c in chu_de if dem.get(c["name"])]


# ------------------------------------------------------------------ SEO
def cat_chu(s, tran):
	s = gon(s)
	if len(s) <= tran:
		return s
	cat = s[:tran - 1]
	cat = cat[:cat.rfind(" ")] if " " in cat[20:] else cat
	return cat.rstrip(" ,.;:·-") + "…"


def tieu_de_bai(bai):
	"""title: ô "Tiêu đề trên Google" nếu có, không thì tiêu đề bài kèm tên tiệm khi còn chỗ (gợi ý 60)."""
	if gon(bai.get("seo_tieu_de")):
		return gon(bai["seo_tieu_de"])
	td = gon(bai.get("tieu_de"))
	return td + " · " + TIEM if len(td) + 3 + len(TIEM) <= 60 else cat_chu(td, 65)


def mo_ta_bai(bai):
	"""meta description: ô "Mô tả trên Google" nếu có, không thì sapo, rồi đoạn đầu thân bài (gợi ý 155)."""
	if gon(bai.get("seo_mo_ta")):
		return gon(bai["seo_mo_ta"])
	nguon = gon(bai.get("sapo")) or next((chu_tron(k["chu"]) for k in bai.get("khoi") or [] if k.get("loai") == "doan"), "")
	return cat_chu(nguon, 155)


def duong_bai(slug, goc=""):
	return goc + "/blog/" + quote(str(slug or ""), safe="-")


def duong_chu_de(slug, goc=""):
	return goc + "/blog/chu-de/" + quote(str(slug or ""), safe="-")


def duong_ds(chu_de_slug="", trang=1, goc=""):
	d = duong_chu_de(chu_de_slug, goc) if chu_de_slug else goc + "/blog"
	return d + ("?trang=%d" % trang if trang > 1 else "")


def anh_tuyet_doi(u, goc=GOC):
	u = str(u or "")
	return u if u.startswith("http") else goc + u if u else ""


def json_ld_bai(bai, chu_de=None, goc=GOC, nhan=None):
	"""THUẦN: [BlogPosting, BreadcrumbList, FAQPage nếu bài có hỏi đáp] cho trang một bài."""
	t = _chu(nhan)
	url = duong_bai(bai["slug"], goc)
	anh = [anh_tuyet_doi(bai.get("anh"), goc)] if bai.get("anh") else []
	bp = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": cat_chu(bai.get("tieu_de"), 110),
		"description": mo_ta_bai(bai), "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "url": url,
		"datePublished": iso(bai.get("ngay_dang")), "dateModified": iso(bai.get("ngay_sua") or bai.get("ngay_dang")),
		"author": {"@type": "Organization" if gon(bai.get("tac_gia")) in ("", TAC_GIA_MAC_DINH) else "Person", "name": gon(bai.get("tac_gia")) or TAC_GIA_MAC_DINH},
		"publisher": {"@type": "Organization", "name": TIEM, "logo": {"@type": "ImageObject", "url": goc + LOGO}},
		"inLanguage": "vi-VN", "wordCount": so_chu(bai)}
	if anh:
		bp["image"] = anh
	if bai.get("tag"):
		bp["keywords"] = ", ".join(bai["tag"])
	if chu_de:
		bp["articleSection"] = chu_de.get("ten")
	duong = [(t("blog_trang_chu"), goc + "/"), (t("blog_ten"), goc + "/blog")]
	if chu_de:
		duong.append((chu_de.get("ten"), duong_chu_de(chu_de.get("slug"), goc)))
	duong.append((gon(bai.get("tieu_de")), url))
	ra = [bp, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
		{"@type": "ListItem", "position": i + 1, "name": ten, "item": u} for i, (ten, u) in enumerate(duong)]}]
	if bai.get("hoi_dap"):
		ra.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
			{"@type": "Question", "name": x["hoi"], "acceptedAnswer": {"@type": "Answer", "text": chu_tron(x["dap"])}} for x in bai["hoi_dap"]]})
	return ra


def json_ld_ds(ds, ten, url, mo_ta, goc=GOC, nhan=None, chu_de=None):
	"""THUẦN: [CollectionPage kèm ItemList các bài của trang, BreadcrumbList] cho /blog và trang chủ đề."""
	t = _chu(nhan)
	duong = [(t("blog_trang_chu"), goc + "/"), (t("blog_ten"), goc + "/blog")]
	if chu_de:
		duong.append((chu_de.get("ten"), duong_chu_de(chu_de.get("slug"), goc)))
	return [{"@context": "https://schema.org", "@type": "CollectionPage", "name": ten, "url": url, "description": mo_ta, "inLanguage": "vi-VN",
		"isPartOf": {"@type": "Blog", "name": t("blog_ten") + " " + TIEM, "url": goc + "/blog"},
		"mainEntity": {"@type": "ItemList", "itemListElement": [
			{"@type": "ListItem", "position": i + 1, "url": duong_bai(x["slug"], goc), "name": gon(x.get("tieu_de"))} for i, x in enumerate(ds)]}},
		{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
			{"@type": "ListItem", "position": i + 1, "name": ten_, "item": u} for i, (ten_, u) in enumerate(duong)]}]


def ld_script(ds):
	"""Chuỗi JSON nhúng vào thẻ script: chặn "</" để chữ Marketing không đóng thẻ sớm."""
	return json.dumps(ds, ensure_ascii=False).replace("</", "<\\/")


# ------------------------------------------------------------------ dữ liệu một bài từ bản ghi
def bai_tu_ban_ghi(d):
	"""Bản ghi doctype (dict) thành bài đã giải các ô JSON."""
	def js(v, mac):
		if isinstance(v, (list, dict)):
			return v
		try:
			return json.loads(v) if v else mac
		except ValueError:
			return mac
	return {"name": d.get("name"), "slug": d.get("slug") or "", "tieu_de": d.get("tieu_de") or "", "sapo": d.get("sapo") or "",
		"chu_de": d.get("chu_de") or "", "anh": d.get("anh") or "", "anh_alt": d.get("anh_alt") or "", "anh_chu_thich": d.get("anh_chu_thich") or "",
		"anh_rong": d.get("anh_rong") or 0, "anh_cao": d.get("anh_cao") or 0,
		"khoi": js(d.get("than"), []), "mon": js(d.get("mon"), []), "hoi_dap": js(d.get("hoi_dap"), []), "tag": js(d.get("tag"), []),
		"seo_tieu_de": d.get("seo_tieu_de") or "", "seo_mo_ta": d.get("seo_mo_ta") or "", "tac_gia": d.get("tac_gia") or "",
		"trang_thai": d.get("trang_thai") or NHAP, "ngay_dang": d.get("ngay_dang"), "ngay_sua": d.get("ngay_sua") or d.get("modified"),
		"noi_bat": 1 if d.get("noi_bat") else 0, "slug_cu": js(d.get("slug_cu"), []), "da_tung_dang": 1 if d.get("da_tung_dang") else 0}


def chuan_bai(bai, slug_khac=(), cu=None):
	"""THUẦN: kiểm và lọc một bài Marketing gửi lên từ màn soạn. Trả dict các ô để ghi doctype.
	slug_khac: slug đang dùng của bài khác (kể cả slug cũ đã chuyển); cu: bài trước khi sửa (nếu có).
	Đổi slug của bài đã đăng thì slug cũ vào danh sách chuyển 301."""
	if not isinstance(bai, dict):
		raise ValueError("Bài không đúng dạng. Tải lại màn soạn bài.")
	tieu_de = gon(bai.get("tieu_de"))
	if not tieu_de:
		raise ValueError("Bài cần tiêu đề.")
	if len(tieu_de) > TRAN["tieu_de"]:
		raise ValueError("Tiêu đề dài quá %d ký tự." % TRAN["tieu_de"])
	slug = gon(bai.get("slug")).lower() or slug_tu(tieu_de)
	if not slug_hop_le(slug):
		raise ValueError("Đường link chỉ gồm chữ thường không dấu, số và gạch nối, 3 tới 80 ký tự, ví dụ buche-de-noel-la-gi.")
	if slug in set(slug_khac or ()):
		raise ValueError("Đường link /blog/%s đang dùng cho bài khác. Đặt đường link khác." % slug)
	anh = str(bai.get("anh") or "").strip()
	if anh and not anh_hop_le(anh):
		raise ValueError("Ảnh đại diện phải là ảnh PNG, JPG hoặc WebP tải lên từ trình biên tập.")
	anh_alt = gon(bai.get("anh_alt"))
	if len(anh_alt) > TRAN["alt"]:
		raise ValueError("Mô tả ảnh đại diện (alt) dài quá %d ký tự." % TRAN["alt"])
	if anh and not anh_alt:
		raise ValueError("Ảnh đại diện cần mô tả ảnh (alt) cho Google và người dùng trình đọc màn hình.")
	trang_thai_ = DANG if bai.get("trang_thai") == DANG else NHAP
	ngay = chuan_luc(bai.get("ngay_dang"))
	if trang_thai_ == DANG and not ngay:
		raise ValueError("Chọn ngày đăng (hoặc giờ hẹn đăng).")
	khoi = chuan_khoi(bai.get("khoi") or [])
	if trang_thai_ == DANG and not khoi:
		raise ValueError("Bài chưa có nội dung. Thêm ít nhất một đoạn trước khi đăng.")
	mon = [gon(x) for x in (bai.get("mon") or []) if gon(x)]
	if len(mon) > TRAN["so_mon"]:
		raise ValueError("Gắn tối đa %d bánh vào một bài." % TRAN["so_mon"])
	seo_td, seo_mt = gon(bai.get("seo_tieu_de")), gon(bai.get("seo_mo_ta"))
	if len(seo_td) > TRAN["seo_td"] or len(seo_mt) > TRAN["seo_mt"]:
		raise ValueError("Tiêu đề trên Google tối đa %d ký tự, mô tả tối đa %d ký tự." % (TRAN["seo_td"], TRAN["seo_mt"]))
	# Codex #668 P2: bài từng đăng (kể cả đã chuyển về nháp) đổi đường link thì giữ link cũ để chuyển 301;
	# bài chưa đăng lần nào đổi link thoải mái. Bản đã lưu không ghi dấu (bài cũ) thì xét trạng thái lúc đó.
	tung_dang = bool(cu) and bool(cu.get("da_tung_dang") or cu.get("trang_thai") == DANG)
	slug_cu = [x for x in ((cu or {}).get("slug_cu") or []) if x != slug]
	if tung_dang and cu.get("slug") and cu["slug"] != slug and cu["slug"] not in slug_cu:
		slug_cu.append(cu["slug"])
	for ten, tran in (("sapo", "sapo"), ("anh_chu_thich", "chu_thich"), ("tac_gia", "tieu_de")):
		if len(gon(bai.get(ten))) > TRAN[tran]:
			raise ValueError("Ô %s dài quá %d ký tự." % ({"sapo": "Sapo", "anh_chu_thich": "Chú thích ảnh", "tac_gia": "Tác giả"}[ten], TRAN[tran]))
	return {"tieu_de": tieu_de, "slug": slug, "sapo": gon(bai.get("sapo")), "chu_de": gon(bai.get("chu_de")),
		"anh": anh, "anh_alt": anh_alt, "anh_chu_thich": gon(bai.get("anh_chu_thich")),
		"than": json.dumps(khoi, ensure_ascii=False), "mon": json.dumps(list(dict.fromkeys(mon)), ensure_ascii=False),
		"hoi_dap": json.dumps(chuan_hoi_dap(bai.get("hoi_dap") or []), ensure_ascii=False), "tag": json.dumps(chuan_tag(bai.get("tag") or []), ensure_ascii=False),
		"seo_tieu_de": seo_td, "seo_mo_ta": seo_mt, "tac_gia": gon(bai.get("tac_gia")), "trang_thai": trang_thai_,
		"ngay_dang": ngay.strftime("%Y-%m-%d %H:%M:%S") if ngay else None, "noi_bat": 1 if bai.get("noi_bat") else 0,
		"slug_cu": json.dumps(slug_cu, ensure_ascii=False), "da_tung_dang": 1 if tung_dang or trang_thai_ == DANG else 0}


def chuan_chu_de(cd, slug_khac=()):
	ten = gon((cd or {}).get("ten"))
	if not ten or len(ten) > 60:
		raise ValueError("Tên chủ đề cần có và tối đa 60 ký tự.")
	slug = gon(cd.get("slug")).lower() or slug_tu(ten)
	if not slug_hop_le(slug):
		raise ValueError("Đường link chủ đề chỉ gồm chữ thường không dấu, số và gạch nối, ví dụ banh-giang-sinh.")
	if slug in set(slug_khac or ()):
		raise ValueError("Đường link /blog/chu-de/%s đang dùng cho chủ đề khác." % slug)
	mo_ta = gon(cd.get("mo_ta"))
	if len(mo_ta) > TRAN["chu_de_mo_ta"]:
		raise ValueError("Mô tả chủ đề tối đa %d ký tự." % TRAN["chu_de_mo_ta"])
	try:
		thu_tu = int(cd.get("thu_tu") or 0)
	except (TypeError, ValueError):
		thu_tu = 0
	return {"ten": ten, "slug": slug, "mo_ta": mo_ta, "thu_tu": thu_tu}


# ------------------------------------------------------------------ dựng trang (THUẦN)
# v735: dựng đúng bản vẽ anh Việt duyệt 07/12/2026 (ds.html, bai.html, blog.css trong thư mục bản vẽ
# blog-seo). Tên lớp giữ như bản vẽ; blog.css gói mọi quy tắc trong .trang-blog.
LOGO = "/assets/vagabond/web_order/logo-trang.png"


def la_chu_latin(s):
	"""Vagabond Sans chỉ có chữ Latin không dấu: chữ khác dùng phông hệ thống."""
	return bool(s) and all(ord(c) < 128 for c in s)


def dau_trang(t, la_bai=False):
	"""Đầu trang: logo, nút Blog (ở trang một bài) và nút Đặt bánh."""
	nut = ('<a class="chip" href="/blog">%s</a>' % e(t("blog_ten")) if la_bai else "") + '<a class="chip dang" href="/dat-truoc">%s</a>' % e(t("blog_dat_banh"))
	return ('<header class="dau"><a class="logo" href="/"><img src="%s" alt="The Vagabond Pâtisserie" width="63" height="26"></a>'
		'<nav aria-label="%s">%s</nav></header>') % (LOGO, e(t("blog_ten")), nut)


def chan_trang(t, phap_ly=""):
	"""Chân trang theo bản vẽ (logo, câu chân trang); phap_ly: dòng pháp nhân và chính sách của web."""
	return '<footer class="chan"><img src="%s" alt="" width="73" height="30">%s%s</footer>' % (LOGO, e(t("blog_chan")), phap_ly or "")


def _duong_dan(t, muc):
	"""Đường dẫn Trang chủ / Blog / ...; mục cuối không phải link (trang đang xem)."""
	ra = []
	for i, (ten, u) in enumerate(muc):
		if i:
			ra.append('<span aria-hidden="true">/</span>')
		ra.append('<a href="%s">%s</a>' % (e(u), e(ten)) if u else '<span aria-current="page">%s</span>' % e(ten))
	return '<nav class="duong" aria-label="%s">%s</nav>' % (e(t("blog_duong_dan")), "".join(ra))


def _meta(*o):
	return '<div class="meta">%s</div>' % "".join("<span>%s</span>" % x for x in o if x)


def _ngay(x):
	return '<time datetime="%s">%s</time>' % (e(iso(x.get("ngay_dang"))), e(ngay_vn(x.get("ngay_dang"))))


def _the_bai(x, chu_de, t, co_ngay=True, tai_ngay=False):
	"""Thẻ bài nhỏ: điện thoại ảnh vuông 120 px bên trái, máy tính lưới 3 cột ảnh 4:3."""
	cd = chu_de.get(x.get("chu_de")) or {}
	anh = x.get("anh") or ""
	phut = e(t("blog_phut" if co_ngay else "blog_phut_doc", {"so": phut_doc(x)}))
	return '<a class="the" href="%s">%s<div>%s<h3>%s</h3>%s</div></a>' % (
		e(duong_bai(x["slug"])), the_anh(anh, x.get("anh_alt") or x.get("tieu_de"), x.get("anh_rong") or 0, x.get("anh_cao") or 0, tai_ngay) if anh else "",
		'<span class="nhan">%s</span>' % e(cd.get("ten")) if cd else "", e(x.get("tieu_de")),
		_meta(_ngay(x) if co_ngay else "", phut))


def trang_ds(ds, chu_de, cd_dang=None, trang=1, nhan=None, goc=GOC):
	"""THUẦN: trang /blog hoặc /blog/chu-de/<slug>. ds: mọi bài khách xem được (mới nhất trước);
	chu_de: mọi chủ đề; cd_dang: chủ đề đang lọc. Trả None khi trang ngoài khoảng (404)."""
	t = _chu(nhan)
	theo_ten = {c["name"]: c for c in chu_de}
	loc = [x for x in ds if not cd_dang or x.get("chu_de") == cd_dang["name"]]
	# Trang /blog: bài nổi bật (bài đánh dấu, không có thì bài mới nhất) đứng riêng ở trang 1; các trang
	# sau và trang chủ đề chỉ có danh sách.
	noi_bat_bai = next((x for x in loc if x.get("noi_bat")), loc[0]) if loc and not cd_dang else None
	con = [x for x in loc if x is not noi_bat_bai]
	noi_bat = noi_bat_bai if trang == 1 else None
	pt = phan_trang(con, trang)
	if pt is None:
		return None
	trong_trang, so_trang, trang = pt
	slug_cd = cd_dang["slug"] if cd_dang else ""
	url = duong_ds(slug_cd, trang, goc)
	ten = cd_dang["ten"] if cd_dang else t("blog_ten")
	if cd_dang:
		tieu_de = cat_chu("%s · %s %s" % (ten, t("blog_ten"), TIEM), 65)
		mo_ta = cat_chu(cd_dang.get("mo_ta") or "%s: %s" % (ten, t("blog_mt")), 155)
	else:
		tieu_de, mo_ta = t("blog_td"), t("blog_mt")
	if trang > 1:
		tieu_de = cat_chu("%s · %d" % (tieu_de, trang), 70)
	chips = ['<a class="chip%s" href="/blog"%s>%s <b>%d</b></a>' % ("" if cd_dang else " dang", "" if cd_dang else ' aria-current="page"', e(t("blog_tat_ca")), len(ds))]
	for c, so in dem_chu_de(ds, chu_de):
		on = bool(cd_dang) and c["name"] == cd_dang["name"]
		chips.append('<a class="chip%s" href="%s"%s>%s <b>%d</b></a>' % (" dang" if on else "", e(duong_chu_de(c["slug"])), ' aria-current="page"' if on else "", e(c["ten"]), so))
	muc = [(t("blog_trang_chu"), "/"), (t("blog_ten"), "/blog" if cd_dang else "")] + ([(ten, "")] if cd_dang else [])
	ra = [dau_trang(t), '<main class="vo"><div class="dau-blog">', _duong_dan(t, muc), '<span class="nhan">%s</span>' % e(t("blog_nhan")),
		'<h1 class="%s">%s</h1>' % ("chu-to" if la_chu_latin(ten) else "chu-to chu-viet", e(ten)),
		'<p>%s</p></div>' % e(cd_dang.get("mo_ta") if cd_dang and cd_dang.get("mo_ta") else t("blog_gioi_thieu")),
		'<nav class="hang-chip" aria-label="%s">%s</nav>' % (e(t("blog_chu_de")), "".join(chips))]
	if noi_bat:
		cd = theo_ten.get(noi_bat.get("chu_de")) or {}
		nhan_nb = " · ".join(x for x in (cd.get("ten"), t("blog_noi_bat") if noi_bat.get("noi_bat") else t("blog_bai_moi")) if x)
		ra.append('<a class="noi-bat" href="%s">%s<div><span class="nhan">%s</span><h2>%s</h2>%s%s</div></a>' % (
			e(duong_bai(noi_bat["slug"])),
			the_anh(noi_bat["anh"], noi_bat.get("anh_alt") or noi_bat["tieu_de"], noi_bat.get("anh_rong") or 0, noi_bat.get("anh_cao") or 0, True, "anh") if noi_bat.get("anh") else "",
			e(nhan_nb), e(noi_bat["tieu_de"]), "<p>%s</p>" % e(cat_chu(noi_bat["sapo"], 160)) if noi_bat.get("sapo") else "",
			_meta(_ngay(noi_bat), e(t("blog_phut_doc", {"so": phut_doc(noi_bat)})))))
	if trong_trang:
		ra.append('<section><div class="tieu-muc"><h2>%s</h2></div><div class="luoi luoi-ds">%s</div></section>' % (
			e(t("blog_bai_moi")), "".join(_the_bai(x, theo_ten, t, True, not noi_bat and i == 0) for i, x in enumerate(trong_trang))))
	elif not noi_bat:
		ra.append('<p class="rong">%s</p>' % e(t("blog_rong")))
	if trang < so_trang:
		ra.append('<div class="them"><a class="nut vien" href="%s" rel="next">%s</a></div>' % (e(duong_ds(slug_cd, trang + 1)), e(t("blog_xem_them"))))
	ra.append("</main>")
	return {"title": tieu_de, "description": mo_ta, "canonical": url, "anh": anh_tuyet_doi((noi_bat or (trong_trang or [{}])[0]).get("anh"), goc),
		"prev": duong_ds(slug_cd, trang - 1, goc) if trang > 1 else "", "next": duong_ds(slug_cd, trang + 1, goc) if trang < so_trang else "",
		"html": "".join(ra), "ld": ld_script(json_ld_ds(([noi_bat] if noi_bat else []) + trong_trang, tieu_de, url, mo_ta, goc, nhan, cd_dang))}


def chu_dau(ten):
	"""Chữ trong vòng tròn tác giả: tác giả mặc định là V (The Vagabond); người khác là chữ đầu tên, bỏ dấu."""
	import unicodedata
	s = unicodedata.normalize("NFD", gon(ten).replace("Đ", "D").replace("đ", "d"))
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return (s[:1] or "V").upper()


def trang_bai(bai, chu_de=None, mon=(), doc_tiep_=(), chu_de_theo_ten=None, nhan=None, zalo="", goc=GOC):
	"""THUẦN: trang một bài. mon: bánh nhắc trong bài đã đọc sẵn (tên, giá thật, ảnh, đường /mon);
	doc_tiep_: 3 bài đọc tiếp; zalo: link Zalo OA ở Biên tập web."""
	t = _chu(nhan)
	url = duong_bai(bai["slug"], goc)
	khoi = bai.get("khoi") or []
	y, _con = tach_y_chinh(khoi)
	ml = muc_luc(khoi)
	if bai.get("hoi_dap"):
		ml = ml + [("hoi-dap", t("blog_hoi_dap"))]
	muc = [(t("blog_trang_chu"), "/"), (t("blog_ten"), "/blog")]
	if chu_de:
		muc.append((chu_de["ten"], duong_chu_de(chu_de["slug"])))
	tac_gia = gon(bai.get("tac_gia"))
	ra = [dau_trang(t, True), '<main><article class="bai"><div class="bai-dau">', _duong_dan(t, muc)]
	if chu_de:
		ra.append('<a class="nhan" href="%s">%s</a>' % (e(duong_chu_de(chu_de["slug"])), e(chu_de["ten"])))
	ra.append("<h1>%s</h1>" % e(bai["tieu_de"]))
	if bai.get("sapo"):
		ra.append('<p class="sapo">%s</p>' % e(bai["sapo"]))
	ra.append('<div class="tac-gia"><div class="tron" aria-hidden="true">%s</div><div><b>%s</b>%s</div></div></div>' % (
		e(chu_dau(tac_gia) if tac_gia else "V"), e(tac_gia or t("blog_tac_gia")), _meta(_ngay(bai), e(t("blog_phut_doc", {"so": phut_doc(bai)})))))
	if bai.get("anh"):
		ra.append('<figure class="anh-lon">%s%s</figure>' % (the_anh(bai["anh"], bai.get("anh_alt") or bai["tieu_de"], bai.get("anh_rong") or 0, bai.get("anh_cao") or 0, True),
			"<figcaption>%s</figcaption>" % e(bai["anh_chu_thich"]) if bai.get("anh_chu_thich") else ""))
	if y:
		ra.append(html_y_chinh(y, t))
	if len(ml) >= 2:
		ra.append('<details class="muc-luc" open><summary>%s <span aria-hidden="true">&#9662;</span></summary><ol>%s</ol></details>' % (
			e(t("blog_trong_bai")), "".join('<li><a href="#%s">%s</a></li>' % (e(i), e(c)) for i, c in ml)))
	banh = "".join(('<a class="banh-bai" href="%s">%s<div><b>%s</b><span>%s</span><em>%s &#8250;</em></div></a>') % (e(m["duong"]),
		'<img src="%s" alt="%s" width="96" height="96" loading="lazy">' % (e(m["anh"]), e(m["ten"])) if m.get("anh") else "",
		e(m["ten"]), e(" · ".join(x for x in (t("blog_banh_nhac"), m.get("gia")) if x)), e(t("blog_xem_dat"))) for m in mon or ())
	ra.append('<div class="noi-dung">%s</div>' % html_than(khoi, t, banh))
	if bai.get("hoi_dap"):
		ra.append('<section class="hoi-dap" id="hoi-dap"><h2>%s</h2>%s</section>' % (
			e(t("blog_hoi_dap")), "".join('<details%s><summary>%s</summary>%s</details>' % (" open" if i == 0 else "", e(x["hoi"]),
				"".join("<p>%s</p>" % dong_chu(d) for d in x["dap"].split("\n") if d.strip())) for i, x in enumerate(bai["hoi_dap"]))))
	if bai.get("tag"):
		ra.append('<div class="the-tag">%s</div>' % "".join('<span class="chip">#%s</span>' % e(x) for x in bai["tag"]))
	zalo_chia = "https://zalo.me/share?url=" + quote(url, safe="")
	ra.append(('<div class="chia-se" role="group" aria-label="%s"><a class="nut vien" href="%s" target="_blank" rel="noopener" data-chia-zalo>%s</a>'
		'<button type="button" class="nut vien" data-chep="%s" data-da-chep="%s">%s</button></div>') % (
		e(t("blog_chia_se")), e(zalo_chia), e(t("blog_chia_se_zalo")), e(url), e(t("blog_da_chep")), e(t("blog_chep"))))
	cuoi = t("blog_cuoi_tieu_de")
	ra.append(('<section class="ket" aria-label="%s"><div class="%s">%s</div><p>%s</p><div class="hai"><a class="nut" href="/dat-truoc">%s</a>'
		'<a class="nut vien" href="%s" target="_blank" rel="noopener">%s</a></div></section>') % (e(t("blog_dat_banh")),
		"chu-to" if la_chu_latin(cuoi) else "chu-to chu-viet", e(cuoi), e(t("blog_cuoi_chu")),
		e(t("blog_dat_banh")), e(zalo or "https://zalo.me/thevagabondsaigon"), e(t("blog_nhan_zalo"))))
	ra.append("</article>")
	if doc_tiep_:
		ra.append('<section class="lien-quan"><div class="tieu-muc"><h2>%s</h2><a class="chip" href="/blog">%s</a></div><div class="luoi">%s</div></section>' % (
			e(t("blog_doc_tiep")), e(t("blog_tat_ca_bai")), "".join(_the_bai(x, chu_de_theo_ten or {}, t, False) for x in doc_tiep_)))
	ra.append("</main>")
	return {"title": tieu_de_bai(bai), "description": mo_ta_bai(bai), "canonical": url, "anh": anh_tuyet_doi(bai.get("anh"), goc),
		"html": "".join(ra), "ld": ld_script(json_ld_bai(bai, chu_de, goc, nhan)), "ngay_dang": iso(bai.get("ngay_dang")), "ngay_sua": iso(bai.get("ngay_sua") or bai.get("ngay_dang"))}


# ================================================================== phần chạm Frappe
KHOA_DEM = "vgb_blog_cong_khai"
SONG_DEM = 120


def _frappe():
	import frappe

	return frappe


def bay_gio():
	return _frappe().utils.now_datetime().replace(microsecond=0)


O_BAI = ["name", "slug", "tieu_de", "sapo", "chu_de", "anh", "anh_alt", "anh_chu_thich", "anh_rong", "anh_cao", "than", "mon", "hoi_dap", "tag",
	"seo_tieu_de", "seo_mo_ta", "tac_gia", "trang_thai", "ngay_dang", "noi_bat", "slug_cu", "da_tung_dang", "modified"]


def chu_de_ds():
	frappe = _frappe()
	return frappe.get_all(DT_CHU_DE, fields=["name", "ten", "slug", "mo_ta", "thu_tu"], order_by="thu_tu asc, ten asc", limit_page_length=0, ignore_permissions=True)


def bai_cong_khai(lam_moi=False):
	"""Các bài khách xem được lúc này (đã đăng, tới giờ), mới nhất trước. Nhớ 2 phút; lưu bài thì xoá."""
	frappe = _frappe()
	if not lam_moi:
		try:
			c = frappe.cache().get_value(KHOA_DEM)
			if isinstance(c, list):
				bay = bay_gio()
				return [x for x in c if khach_xem_duoc(x, bay)]
		except Exception:
			pass
	ds = [bai_tu_ban_ghi(d) for d in frappe.get_all(DT_BAI, filters={"trang_thai": DANG}, fields=O_BAI, limit_page_length=0, ignore_permissions=True)]
	for x in ds:
		x["ngay_dang"] = str(chuan_luc(x["ngay_dang"]) or "")
		x["ngay_sua"] = str(chuan_luc(x["ngay_sua"]) or "")
	ds = xep_bai(ds)
	try:
		frappe.cache().set_value(KHOA_DEM, ds, expires_in_sec=SONG_DEM)
	except Exception:
		pass
	bay = bay_gio()
	return [x for x in ds if khach_xem_duoc(x, bay)]


def xoa_dem():
	try:
		_frappe().cache().delete_value(KHOA_DEM)
	except Exception:
		pass


def mon_cua_bai(mon):
	"""Bánh nhắc trong bài: chỉ bánh đang có trang /mon (cùng nguồn sơ đồ trang); ảnh, tên, giá thật."""
	if not mon:
		return []
	try:
		from vagabond import google_merchant as gm

		ds = gm.mon_dua_google()
	except Exception:
		_frappe().log_error(title="Blog: không đọc được danh sách bánh", message=_frappe().get_traceback())
		return []
	ra = []
	for k in mon:
		m, _cu = gm.tim_trang(ds, k)
		if m:
			ra.append({"ten": gm.chu_google(m["ten"]), "duong": gm.duong_cua(m, ""), "anh": m.get("anh") or "", "gia": gm.chu_gia(m["gia"]), "ma": m["ma"]})
	return ra


def duong_so_do():
	"""[(đường, ngày sửa YYYY-MM-DD)] của /blog, các chủ đề có bài và mọi bài đã đăng, cho sơ đồ trang."""
	ds = bai_cong_khai()
	if not ds:
		return []
	moi = max(str(x.get("ngay_sua") or x.get("ngay_dang") or "")[:10] for x in ds)
	ra = [("/blog", moi)]
	for c, _so in dem_chu_de(ds, chu_de_ds()):
		ra.append((duong_chu_de(c["slug"]), max(str(x.get("ngay_sua") or "")[:10] for x in ds if x.get("chu_de") == c["name"])))
	ra += [(duong_bai(x["slug"]), str(x.get("ngay_sua") or x.get("ngay_dang") or "")[:10]) for x in ds]
	return ra


def _kich_thuoc_anh(url):
	"""(rộng, cao) của ảnh công khai /files/... để in width, height cố định; đọc hỏng thì (0, 0)."""
	try:
		frappe = _frappe()
		from PIL import Image

		p = frappe.get_site_path("public", url.lstrip("/"))
		with Image.open(p) as a:
			return int(a.width), int(a.height)
	except Exception:
		return 0, 0


def khi_doi(doc):
	"""Lưu, xoá một bài hay một chủ đề: bỏ bộ nhớ đệm; bài đang hiện (hoặc vừa thôi hiện) thì báo Bing
	(IndexNow tự bỏ qua khi tắt và chỉ gửi đường có trong sơ đồ trang)."""
	xoa_dem()
	try:
		from vagabond import indexnow

		if doc.doctype == DT_CHU_DE:
			indexnow.xep_hang(["/blog", duong_chu_de(doc.slug)])
			return
		ds = ["/blog", duong_bai(doc.slug)] + [duong_bai(x) for x in bai_tu_ban_ghi(doc.as_dict()).get("slug_cu") or []]
		if doc.chu_de:
			slug_cd = _frappe().db.get_value(DT_CHU_DE, doc.chu_de, "slug")
			if slug_cd:
				ds.append(duong_chu_de(slug_cd))
		indexnow.xep_hang(ds)
	except Exception:
		_frappe().log_error(title="Blog: không báo được Bing", message=_frappe().get_traceback())


def bao_bai_toi_gio():
	"""Nhịp 10 phút (cùng nhịp IndexNow): bài hẹn giờ vừa tới giờ trong 10 phút qua thì báo Bing."""
	frappe = _frappe()
	try:
		bay = bay_gio()
		ds = frappe.get_all(DT_BAI, filters={"trang_thai": DANG, "ngay_dang": ["between", [bay - datetime.timedelta(minutes=11), bay]]},
			fields=["slug"], limit_page_length=0, ignore_permissions=True)
		if ds:
			xoa_dem()
			from vagabond import indexnow

			indexnow.xep_hang(["/blog"] + [duong_bai(x.slug) for x in ds])
	except Exception:
		frappe.log_error(title="Blog: nhịp bài hẹn giờ bị lỗi", message=frappe.get_traceback())


def _kiem_quyen():
	from vagabond import noi_dung_web

	noi_dung_web.kiem_quyen()


def _doc_json(v):
	return json.loads(v) if isinstance(v, str) else v


def _mon_chon_duoc():
	"""Bánh gắn được vào bài: bánh đang có trang /mon (ảnh, tên, giá thật)."""
	try:
		from vagabond import google_merchant as gm

		return [{"khoa": gm.duong_cua(m, "").rsplit("/", 1)[1], "ten": gm.chu_google(m["ten"]), "anh": m.get("anh") or "", "gia": gm.chu_gia(m["gia"])}
			for m in gm.mon_dua_google()]
	except Exception:
		_frappe().log_error(title="Blog: không đọc được danh sách bánh cho màn soạn", message=_frappe().get_traceback())
		return []


def bang_bien_tap():
	frappe = _frappe()
	bay = bay_gio()
	ds = []
	for d in frappe.get_all(DT_BAI, fields=O_BAI, order_by="modified desc", limit_page_length=0, ignore_permissions=True):
		b = bai_tu_ban_ghi(d)
		b["ngay_dang"] = str(chuan_luc(b["ngay_dang"]) or "")
		b["tt"] = trang_thai(b, bay)
		b["dau"] = str(d.get("modified") or "")
		ds.append(b)
	return {"bai": ds, "chu_de": chu_de_ds(), "mon": _mon_chon_duoc(), "bay": str(bay), "tran": TRAN}


@_frappe().whitelist()
def ds_bien_tap():
	"""Thẻ Blog của Biên tập web: mọi bài (kể cả nháp), chủ đề, bánh gắn được."""
	_kiem_quyen()
	return bang_bien_tap()


@_frappe().whitelist(methods=["POST"])
def luu_bai(bai, dau=""):
	"""Lưu một bài (mới hoặc sửa). dau: thời điểm sửa lúc mở bài, để hai người không ghi đè nhau."""
	_kiem_quyen()
	frappe = _frappe()
	bai = _doc_json(bai) or {}
	ten = gon(bai.get("name"))
	doc = frappe.get_doc(DT_BAI, ten) if ten else frappe.new_doc(DT_BAI)
	if ten and dau and str(doc.modified) != str(dau):
		frappe.throw("Có người vừa sửa bài này. Tải lại để xem bản mới rồi sửa tiếp.", title="Có người vừa sửa")
	cu = bai_tu_ban_ghi(doc.as_dict()) if ten else None
	khac = set()
	for d in frappe.get_all(DT_BAI, filters={"name": ["!=", ten or ""]}, fields=["slug", "slug_cu"], limit_page_length=0, ignore_permissions=True):
		khac.add(d.slug)
		khac.update(bai_tu_ban_ghi(d).get("slug_cu") or [])
	try:
		o = chuan_bai(bai, khac, cu)
	except ValueError as loi:
		frappe.throw(str(loi))
	if o["chu_de"] and not frappe.db.exists(DT_CHU_DE, o["chu_de"]):
		frappe.throw("Chủ đề không còn. Tải lại màn soạn bài.")
	khoi = json.loads(o["than"])
	for k in khoi:
		if k["loai"] == "anh" and not (k.get("rong") and k.get("cao")):
			k["rong"], k["cao"] = _kich_thuoc_anh(k["url"])
	o["than"] = json.dumps([{x: v for x, v in k.items() if v not in (0, None)} for k in khoi], ensure_ascii=False)
	if o["anh"] and o["anh"] != (cu or {}).get("anh"):
		o["anh_rong"], o["anh_cao"] = _kich_thuoc_anh(o["anh"])
	doc.update(o)
	doc.save(ignore_permissions=True)
	return {"name": doc.name, "bang": bang_bien_tap()}


@_frappe().whitelist(methods=["POST"])
def xoa_bai(name):
	"""Xoá một bài NHÁP. Bài đã đăng thì chuyển về Nháp trước (link cũ thôi hiện), để không xoá nhầm."""
	_kiem_quyen()
	frappe = _frappe()
	doc = frappe.get_doc(DT_BAI, name)
	if doc.trang_thai == DANG:
		frappe.throw("Bài đang đăng. Chuyển bài về Nháp rồi mới xoá được.")
	doc.delete(ignore_permissions=True)
	return bang_bien_tap()


@_frappe().whitelist(methods=["POST"])
def luu_chu_de(chu_de):
	_kiem_quyen()
	frappe = _frappe()
	cd = _doc_json(chu_de) or {}
	ten = gon(cd.get("name"))
	khac = [d.slug for d in frappe.get_all(DT_CHU_DE, filters={"name": ["!=", ten or ""]}, fields=["slug"], limit_page_length=0, ignore_permissions=True)]
	try:
		o = chuan_chu_de(cd, khac)
	except ValueError as loi:
		frappe.throw(str(loi))
	doc = frappe.get_doc(DT_CHU_DE, ten) if ten else frappe.new_doc(DT_CHU_DE)
	doc.update(o)
	doc.save(ignore_permissions=True)
	return bang_bien_tap()


@_frappe().whitelist(methods=["POST"])
def xoa_chu_de(name):
	_kiem_quyen()
	frappe = _frappe()
	so = frappe.db.count(DT_BAI, {"chu_de": name})
	if so:
		frappe.throw("Chủ đề đang có %d bài. Chuyển các bài sang chủ đề khác rồi mới xoá được." % so)
	frappe.delete_doc(DT_CHU_DE, name, ignore_permissions=True)
	return bang_bien_tap()
