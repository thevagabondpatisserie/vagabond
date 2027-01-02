#!/usr/bin/env python3
"""Chốt chặn tự động trên mọi PR (anh Việt chốt 22/11/2026, đề xuất #607 mục 5).

Đổi các luật trước đây chỉ dựa vào trí nhớ của agent thành phép kiểm máy:

  C4  APPVER không lùi; PR đổi mã app thì APPVER phải lớn hơn bản trên nhánh nền.
  C5  Hai PR cùng số phiên bản: C4 cộng luật "nhánh phải cập nhật với main" của
      bảo vệ nhánh làm PR merge sau đỏ cho tới khi nâng số (ca #592 và #594).
  C6  patches.txt giữ mọi dòng của nhánh nền; số mới có đúng một dòng
      dong_bo_cau_truc #vNNN, không trùng dòng cũ.
  C7  Không em dash, en dash trên dòng THÊM MỚI.
  C8  Không dữ liệu thật trên dòng thêm mới của ca kiểm và tài liệu: số thẻ,
      số điện thoại, mã số thuế, số tài khoản, email người thật (ca #592).
  C9  Không bí mật (token, khoá) trên dòng thêm mới.
  C10 Cảnh báo (không chặn) khi PR xoá nhiều dòng của một tệp.

Ba phép của điều anh Việt đã phải nhắc từ hai lần (24/12/2026):

  C11 Màn mới (hàm scr... mới trong bep/, trang mới trong www/) phải khai ngay trên
      chỗ định nghĩa đã so với màn nào và anh Việt chọn ngày nào (v525, #951).
  C12 Chữ hiện ra không ghi "anh chị" chung chung, không ghi "shipper".
  C13 Luồng đặt bánh của khách không thêm lời mời nhắn Zalo, Messenger.

  C14 Mục luật mới trong quy-tac-da-chot.md phải ghi đã tìm chỗ cũ làm ngược chưa và ca nào
      giữ luật; luật anh đã phải nhắc lại thì bắt buộc có ca (02/01/2027).

Chỉ xét phần PR THÊM hoặc ĐỔI, không bắt lỗi cũ đã nằm trên main.

Trước ngày CHAN_TU mọi lỗi chỉ là cảnh báo (anh Việt chốt: cảnh báo 3 ngày
đầu để xem có chặn nhầm không). Từ ngày đó lỗi làm đỏ CI và chặn merge.

C11 tới C13 cũng cảnh báo trước, chặn từ CHAN_TU_NHAC. C14 chặn từ CHAN_TU_LUAT.

C12, C13: câu anh Việt đã duyệt riêng thì ghi `chu-da-duyet dd/mm/yyyy` trong chú thích
cuối dòng; dòng không hiện ra cho ai đọc thì ghi `khong-hien-chu: lý do`.

Dòng dữ liệu giả mà máy vẫn nghi là thật: thêm chữ `du-lieu-gia` vào cuối dòng
(trong chú thích) để bỏ qua C8. Không dùng cách này cho C9.

Cách chạy:
  python3 cong_cu/chot_chan.py              so với nhánh nền (CI: HEAD^1; máy: merge-base origin/main)
  python3 cong_cu/chot_chan.py --cay        so cả phần chưa commit (hook trước commit)
  python3 cong_cu/chot_chan.py --base REF   so với REF
"""
import ast
import datetime
import io
import os
import re
import subprocess
import sys
import tokenize

CHAN_TU = "2026-11-26"
CHAN_TU_NHAC = "2026-12-28"
CHAN_TU_LUAT = "2027-01-08"
TEP_LUAT = "docs/nghiep-vu/quy-tac-da-chot.md"
TEP_APPVER = "vagabond/public/js/bep/12-van-don.js"
TEP_PATCHES = "vagabond/patches.txt"
DONG_PATCH = "vagabond.patches.dong_bo_cau_truc"
NGUONG_XOA = 80

DUOI_CHU = (".md", ".py", ".js", ".cjs", ".mjs", ".json", ".html", ".css", ".txt", ".yml", ".yaml", ".sh")
# Chỗ hay có dữ liệu mẫu: ca kiểm, tài liệu, công cụ.
VUNG_DU_LIEU = ("vagabond/khung/", "docs/", "cong_cu/", "tai_lieu/", "vgb-control-tower/")
BO_QUA = "du-lieu-gia"
TEN_MIEN_GIA = ("example.com", "example.org", "example.net", "kiem.thu", "test", "invalid", "local", "localhost")
# Hộp thư cá nhân miễn phí: email người thật hay nằm ở đây. Email công việc theo
# tên miền doanh nghiệp (ketoan@..., admin@ngân hàng) không coi là dữ liệu cá nhân.
MIEN_CA_NHAN = ("gmail.com", "yahoo.com", "yahoo.com.vn", "hotmail.com", "outlook.com", "icloud.com", "live.com")
# Định danh công khai của chính công ty (in trên hoá đơn, trên trang web), không phải dữ liệu cá nhân.
DINH_DANH_CONG_KHAI = ("0318561568", "0773122743", "0931224334")  # mã số thuế, hotline in trên web, hotline cũ bỏ 01/01/2027

# C11. Khai ngay trên chỗ định nghĩa màn, trong chú thích:
#   Màn mới: đã so với scrGanNhat, anh Việt chọn 24/12/2026
#   Màn con của scrCha: xem một phiếu
VUNG_MAN = "vagabond/public/js/bep/"
VUNG_TRANG = "vagabond/www/"
DONG_TREN = 6
MAU_MAN = re.compile(r"\bfunction\s+(scr[A-Z]\w*)|(?<![\w$.])(?:window\.)?(scr[A-Z]\w*)\s*=(?![=>])")
# Ô trên trang chủ và màn phân hệ mở màn bằng `if (k === 'MA') return go(scrX)` trong tệp này.
TEP_O_PHAN_HE = VUNG_MAN + "02-trang-chu.js"
MAU_O_PHAN_HE = re.compile(r"\bk\s*===?\s*['\"]\w+['\"]")
MAU_KHAI_MOI = re.compile(r"Màn mới:.*?so với\s+(\S+?),?\s.*?anh Việt chọn\s+(\d{1,2}/\d{1,2}/\d{4})")
MAU_KHAI_CON = re.compile(r"Màn con của\s+(scr[A-Z]\w*)\s*:\s*\S")
# C12, C13.
VUNG_DAT_BANH = ("vagabond/public/web_vue/banh/", "vagabond/www/web_moi/banh.html")
MIEN_CHU = ("vagabond/khung/", "vagabond/patches/", "vagabond/du_lieu/", "vagabond/public/js/app_bep.js")
DA_DUYET = re.compile(r"chu-da-duyet \d{1,2}/\d{1,2}/\d{4}|khong-hien-chu: ?\S")
MAU_ANH_CHI = re.compile(r"(?i)\banh\s*(?:/|,|và|hoặc)?\s*chị\b")
MAU_SHIPPER = re.compile(r"(?i)\bshipper\b")
# Tên chức vụ và giá trị ô Kênh giao đang lưu trên site: nhắc đúng tên thì được.
TEN_SHIPPER = re.compile(r"Shipper nội bộ|(?:[Gg]ói|[Vv]ai|[Cc]hức vụ|[Qq]uyền|ra|là) \"?Shipper\b")
MAU_MOI_NHAN = re.compile(r"(?i)(?:nhắn|chat)\s+(?:qua\s+)?(?:zalo|messenger)|zalo\.me/|\bm\.me/")
# Mảnh cú pháp JS cần biết để tách chú thích và chuỗi. Chuỗi backtick lồng nhau thì đọc bằng ngăn xếp.
MAU_JS = re.compile(r"/\*.*?\*/|//[^\n]*|'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"|[`{}/]", re.S)
MAU_JS_REGEX = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/")
MAU_TRUOC_REGEX = re.compile(r"(?:^|[(,=:\[!&|?{};+>]|\b(?:return|typeof|case|in|of|void|delete|else|do))\s*$")
MAU_RUOT_BACKTICK = re.compile(r"\\.|`|\$\{", re.S)
# Chuỗi không dấu chỉ là chữ hiện ra khi đưa vào hàm báo, hàm chữ, hoặc ô nhãn.
MAU_CHO_HIEN = re.compile(r"(?:\b(?:toast|throw|msgprint|confirmSheet|frame|chuWeb|t|_)\(\s*(?:['\"][\w.]*['\"]\s*,\s*)?"
	r"|\b(?:label|description|nhan|tieu_de|title|placeholder|mo_ta|mac_dinh)['\"]?\s*[:=]\s*)$")
MAU_HTML_CHU = re.compile(r">\s*[^<>]*\w[^<>]*<")
MAU_HTML_BO = re.compile(r"<!--.*?-->|\{#.*?#\}|\{%.*?%\}|<style\b.*?</style>", re.S)
MAU_SCRIPT = re.compile(r"(<script\b[^>]*>)(.*?)(</script>)", re.S | re.I)
MAU_THUOC_TINH_MA = re.compile(r"\s(?:class|id|name|for|value|data-[\w-]+)=(?:\"[^\"]*\"|'[^']*')")
CO_DAU = re.compile("[à-ỹđÀ-ỸĐ]")

MAU_APPVER = re.compile(r"""var\s+APPVER\s*=\s*['"](\d+)['"]""")
MAU_GACH = re.compile("[\u2013\u2014]")
MAU_BI_MAT = (
	("token GitHub", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
	("token GitHub", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
	("khoá Anthropic hoặc OpenAI", re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}\b")),
	("khoá AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
	("token Slack", re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}\b")),
	("mã truy cập Meta", re.compile(r"\bEAA[A-Za-z0-9]{40,}\b")),
	("khoá riêng", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
	("token Bearer", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{30,}")),
	("khoá API gán thẳng", re.compile(r"""(?i)\b(api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?token|password)\s*[:=]\s*['"][^'"\s]{16,}['"]""")),
)
MAU_THE = re.compile(r"(?<![\d.])(\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{1,7})(?![\d.])")
MAU_SDT = re.compile(r"(?<![\d.])((?:\+?84|0)[35789]\d{8})(?![\d.])")
MAU_MST = re.compile(r"(?i)\b(?:mst|ma so thue|mã số thuế|tax ?code)\s*[:=#]?\s*(\d{10}(?:-\d{3})?)\b")
MAU_STK = re.compile(r"(?i)\b(?:stk|so tk|số tk|so tai khoan|số tài khoản|tai khoan|tài khoản|account(?: no| number)?|tk)\s*[:=#]?\s*(\d{6,19})\b")
# Mô tả sao kê ngân hàng: "CT tu <số tài khoản> <tên> toi <số tài khoản>", "-The <số thẻ>" (ca #592).
MAU_SAO_KE = re.compile(r"(?i)(?:\bct tu|\btu tk|\btoi|\bden tk|-the|\bthe)\s+(\d{8,16})\b")
MAU_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)\b")


# --------------------------------------------------------------- phép thuần

def doc_appver(chu):
	m = MAU_APPVER.search(chu or "")
	return int(m.group(1)) if m else None


def la_ma_app(tep):
	"""Tệp đổi thì phải phát hành bản mới (cần nâng APPVER)."""
	if not tep.startswith("vagabond/") or tep.endswith(".md"):
		return False
	return not tep.startswith(("vagabond/khung/", "vagabond/so_tay/"))


def kiem_appver(nen, pr, doi_ma_app):
	"""C4. nen, pr: APPVER hai bên (None nếu không đọc được)."""
	if nen is None or pr is None:
		return []
	if pr < nen:
		return ["C4 APPVER lùi: nhánh nền %d, PR %d. Đọc origin/main rồi đặt số lớn hơn." % (nen, pr)]
	if doi_ma_app and pr == nen:
		return ["C4 PR đổi mã app nhưng APPVER vẫn %d như nhánh nền. Nâng số mới (PR khác có thể vừa merge cùng số)." % pr]
	return []


def kiem_patches(nen_chu, pr_chu, appver_nen, appver_pr):
	"""C6."""
	loi = []
	pr_dong = [d.strip() for d in (pr_chu or "").splitlines()]
	con = set(pr_dong)
	for d in (nen_chu or "").splitlines():
		d = d.strip()
		if d and d not in con:
			loi.append("C6 patches.txt mất dòng đang có trên nhánh nền: %s" % d)
	dem = {}
	for d in pr_dong:
		if d.startswith(DONG_PATCH):
			dem[d] = dem.get(d, 0) + 1
	for d, n in sorted(dem.items()):
		if n > 1:
			loi.append("C6 patches.txt có %d dòng trùng: %s" % (n, d))
	if appver_pr is not None and appver_nen is not None and appver_pr > appver_nen:
		can = "%s #v%d" % (DONG_PATCH, appver_pr)
		if dem.get(can, 0) == 0:
			loi.append("C6 APPVER %d nhưng patches.txt chưa có dòng '%s'. Thiếu dòng này thì Frappe Cloud không chạy migrate." % (appver_pr, can))
	return loi


def giai_ten_git(ten):
	"""Tên tệp trong tiêu đề diff. Git đặt tên có dấu, dấu nháy, tab trong dấu nháy
	và mã hoá bát phân theo byte UTF-8 ("b/ghi-ch\\303\\272.md")."""
	if not (len(ten) >= 2 and ten[0] == ten[-1] == '"'):
		return ten
	thoat = {"n": b"\n", "t": b"\t", '"': b'"', "\\": b"\\", "a": b"\a", "b": b"\b", "f": b"\f", "r": b"\r", "v": b"\v"}
	ra, i, s = bytearray(), 0, ten[1:-1]
	while i < len(s):
		c = s[i]
		if c == "\\" and i + 1 < len(s):
			if s[i + 1:i + 4].isdigit() and len(s[i + 1:i + 4]) == 3:
				ra.append(int(s[i + 1:i + 4], 8))
				i += 4
				continue
			ra += thoat.get(s[i + 1], s[i + 1].encode("utf-8"))
			i += 2
			continue
		ra += c.encode("utf-8")
		i += 1
	return ra.decode("utf-8", "replace")


def dong_them(diff):
	"""[(tệp, số dòng, nội dung)] từ `git diff -U0`."""
	ra, tep, so = [], None, 0
	for d in diff.splitlines():
		if d.startswith("+++ "):
			ten = giai_ten_git(d[4:].rstrip("\t"))
			tep = ten[2:] if ten.startswith("b/") else None
		elif d.startswith("@@"):
			m = re.search(r"\+(\d+)", d)
			so = int(m.group(1)) if m else 0
		elif d.startswith("+") and tep:
			ra.append((tep, so, d[1:]))
			so += 1
	return ra


def tim_gach(dong):
	"""C7."""
	return [(t, s, "C7 có em dash hoặc en dash, dùng gạch ngang thường") for t, s, c in dong
		if t.endswith(DUOI_CHU) and MAU_GACH.search(c)]


def tim_bi_mat(dong):
	"""C9. Áp cho mọi tệp."""
	ra = []
	for t, s, c in dong:
		for ten, mau in MAU_BI_MAT:
			if mau.search(c):
				ra.append((t, s, "C9 có dạng %s trên dòng thêm mới. Không đưa bí mật vào repo" % ten))
				break
	return ra


def la_so_gia(so):
	"""Dãy số rõ là giả: ít chữ số khác nhau (0909111222), có đoạn tăng dần 4 chữ số
	(0912345678), ba số lặp (0903000111), nhiều số 0 liền, hay định danh công khai
	của công ty. Số thật hiếm khi như vậy; số giả người viết ca hay đặt như vậy."""
	so = re.sub(r"\D", "", so)
	if so.startswith("84") and len(so) == 11:
		so = "0" + so[2:]
	if not so or so in DINH_DANH_CONG_KHAI:
		return True
	if len(set(so)) <= 5 or "0000" in so:
		return True
	if any(so[i:i + 3] == so[i] * 3 for i in range(len(so) - 2)):
		return True
	tang = "0123456789"
	return any(so[i:i + 4] in tang or so[i:i + 4] in tang[::-1] for i in range(len(so) - 3))


def luhn(so):
	so = re.sub(r"\D", "", so)
	tong = 0
	for i, ch in enumerate(reversed(so)):
		n = int(ch)
		if i % 2:
			n *= 2
			if n > 9:
				n -= 9
		tong += n
	return tong % 10 == 0


def tim_du_lieu_that(dong):
	"""C8. Chỉ xét ca kiểm, tài liệu, công cụ và tệp .md."""
	ra = []
	for t, s, c in dong:
		if BO_QUA in c or not (t.startswith(VUNG_DU_LIEU) or t.endswith(".md")):
			continue
		ly = None
		for m in MAU_THE.finditer(c):
			so = re.sub(r"\D", "", m.group(1))
			if 13 <= len(so) <= 19 and luhn(so) and not la_so_gia(so):
				ly = "số giống số thẻ"
				break
		if not ly:
			for mau, ten in ((MAU_SDT, "số điện thoại"), (MAU_MST, "mã số thuế"), (MAU_STK, "số tài khoản"),
					(MAU_SAO_KE, "số tài khoản hoặc số thẻ trong mô tả sao kê")):
				# Xét MỌI số trên dòng: số giả đứng trước không được che số thật phía sau.
				if any(not la_so_gia(m.group(1)) for m in mau.finditer(c)):
					ly = ten
					break
		if not ly:
			for m in MAU_EMAIL.finditer(c):
				mien = m.group(1).lower()
				ten = c[m.start():m.end()].split("@")[0].lower()
				# Email cá nhân thật: hộp thư miễn phí, tên dài hoặc có số (ten.ho1996@...).
				if mien in MIEN_CA_NHAN and not ten.startswith(("thevagabond", "kiem", "test", "gia", "noreply")) \
						and (len(ten) >= 10 or re.search(r"\d", ten)):
					ly = "email cá nhân"
					break
		if ly:
			ra.append((t, s, "C8 dòng thêm mới có %s trông như dữ liệu thật. Dùng dữ liệu giả cùng dạng; chắc chắn là giả thì ghi chú '%s' cuối dòng" % (ly, BO_QUA)))
	return ra


def xoa_nhieu(numstat):
	"""C10, chỉ cảnh báo. numstat: dòng của `git diff --numstat`."""
	ra = []
	for d in numstat.splitlines():
		p = d.split("\t")
		if len(p) == 3 and p[1].isdigit() and int(p[1]) >= NGUONG_XOA:
			ra.append("C10 PR xoá %s dòng ở %s. Người rà kiểm đây có phải phần của PR không, hay mất code phiên khác" % (p[1], p[2]))
	return ra


def _giu_dong(m):
	return "\n" * m.group(0).count("\n")


def doc_js(chu):
	"""(mã đã xoá chú thích nhưng giữ số dòng, [(vị trí, chuỗi còn dấu nháy)]). Chuỗi backtick nằm
	trong `${...}` của chuỗi khác được trả riêng; chỗ `${...}` trong chuỗi ngoài chỉ giữ xuống dòng."""
	ma, chuoi, vt = [], [], 0
	truoc = ""  # vài ký tự mã liền trước, đã bỏ chú thích, để biết "/" là regex hay phép chia
	ngan = []  # mỗi ô: [vị trí mở backtick, phần chữ đã đọc, số ngoặc { đang mở trong ${...}, vị trí ${]

	def ruot(vt):
		"""Đọc chữ trong backtick tới khi đóng hoặc gặp ${. Trả vị trí đọc tiếp."""
		dau = vt
		while True:
			m = MAU_RUOT_BACKTICK.search(chu, vt)
			het = m.start() if m else len(chu)
			if m and m.group(0)[0] == "\\":
				vt = m.end()
				continue
			ngan[-1][1] += chu[dau:het]
			ma.append(chu[dau:m.end() if m else het])
			if m and m.group(0) == "${":
				ngan[-1][2:] = [0, m.end()]
				return m.end()
			o = ngan.pop()
			chuoi.append((o[0], "`" + o[1] + "`"))
			return m.end() if m else het

	while vt < len(chu):
		m = MAU_JS.search(chu, vt)
		if not m:
			ma.append(chu[vt:])
			break
		ma.append(chu[vt:m.start()])
		truoc = re.sub(r"\s+", " ", truoc + ma[-1])[-12:]
		x, dau, vt = m.group(0), m.start(), m.end()
		if x[:2] in ("/*", "//"):
			ma.append(" " + _giu_dong(m))
			truoc += " "
			continue
		if x == "/":
			rg = MAU_JS_REGEX.match(chu, dau)
			if rg and MAU_TRUOC_REGEX.search(truoc):
				x, vt = rg.group(0), rg.end()
		ma.append(x)
		truoc = (truoc + x)[-12:]
		if x == "`":
			ngan.append([dau, "", 0, 0])
			vt = ruot(vt)
			truoc = chu[vt - 1]  # "`" là hết chuỗi, "{" là vào ${...}
		elif x == "{" and ngan:
			ngan[-1][2] += 1
		elif x == "}" and ngan:
			if ngan[-1][2]:
				ngan[-1][2] -= 1
			else:
				ngan[-1][1] += "\n" * chu.count("\n", ngan[-1][3], dau)
				vt = ruot(vt)
				truoc = chu[vt - 1]
		elif x[0] in "'\"":
			chuoi.append((dau, x))
	# Tệp hỏng, backtick không đóng: vẫn trả phần đã đọc.
	chuoi += [(o[0], "`" + o[1] + "`") for o in ngan]
	return "".join(ma), sorted(chuoi)


def ten_man(chu):
	"""{chỉ số dòng: tên màn} định nghĩa hay gán trong CẢ tệp JS, bỏ chú thích. Mọi kiểu gán đều tính
	(function, arrow có hay không ngoặc, hàm bọc), để đổi cách viết không né được."""
	ra = {}
	for i, d in enumerate(doc_js(chu)[0].split("\n")):
		m = MAU_MAN.search(d)
		if m:
			ra[i] = m.group(1) or m.group(2)
	return ra


def _khai(dong, man, vi_tri):
	"""Lời khai nằm trên dòng định nghĩa hoặc trong khối chú thích liền trên nó.
	Dừng ở dòng định nghĩa màn khác, để không mượn lời khai của màn phía trên."""
	doan = [dong[vi_tri]]
	for i in range(vi_tri - 1, max(-1, vi_tri - 1 - DONG_TREN), -1):
		if i in man or dong[i].strip().startswith("}"):
			break
		doan.insert(0, dong[i])
	return " ".join(re.sub(r"^\s*(?:/?\*+|//)\s?", "", x) for x in doan)


def _ngay_that(chu):
	try:
		datetime.datetime.strptime(chu, "%d/%m/%Y")
		return True
	except ValueError:
		return False


def man_o_phan_he(chu):
	"""Tập tên màn có ô riêng trên trang chủ hay màn phân hệ."""
	ra = set()
	for d in doc_js(chu)[0].split("\n"):
		if MAU_O_PHAN_HE.search(d):
			ra.update(re.findall(r"\bscr[A-Z]\w*", d))
	return ra


def kiem_man_moi(man_nen, tep_pr, co_o=()):
	"""C11. man_nen: tập tên màn trên nhánh nền; tep_pr: {tệp bep/: nội dung ở PR};
	co_o: tập màn có ô riêng (man_o_phan_he), các màn này không được khai là màn con.
	Trả (lỗi, danh sách màn đã khai để người rà đọc)."""
	loi, khai, cha = [], [], {}
	for tep in sorted(tep_pr):
		man = ten_man(tep_pr[tep])
		for i, ten in man.items():
			if ten in man_nen or ten in cha:
				continue
			k = _khai(tep_pr[tep].split("\n"), man, i)
			moi, con = MAU_KHAI_MOI.search(k), MAU_KHAI_CON.search(k)
			cha[ten] = con.group(1) if con and not moi else None
			if moi and moi.group(1) in man_nen and _ngay_that(moi.group(2)):
				khai.append("%s:%d %s là màn mới, đã so với %s, anh Việt chọn %s" % (tep, i + 1, ten, moi.group(1), moi.group(2)))
			elif con and not moi and ten in co_o:
				loi.append((tep, i + 1, "C11 màn %s có ô riêng trên trang chủ hay phân hệ nên không phải màn con. "
					"Hỏi anh Việt rồi khai 'Màn mới: đã so với scrGanNhat, anh Việt chọn dd/mm/yyyy'" % ten))
			elif con and not moi:
				khai.append("%s:%d %s khai là màn con của %s" % (tep, i + 1, ten, con.group(1)))
			else:
				loi.append((tep, i + 1, "C11 màn mới %s chưa khai. Tìm màn đang làm việc tương tự trước; cần màn mới thật thì hỏi anh Việt, "
					"rồi ghi chú thích ngay trên hàm: 'Màn mới: đã so với scrGanNhat, anh Việt chọn dd/mm/yyyy' (scrGanNhat phải đang có trên nhánh nền), "
					"hoặc 'Màn con của scrCha: việc của màn'" % ten))
	# Màn con phải dẫn về một màn có thật: hai màn khai con của nhau là né.
	for ten in sorted(t for t in cha if cha[t]):
		qua, c = {ten}, cha[ten]
		while c and c not in man_nen and c in cha and c not in qua:
			qua.add(c)
			c = cha[c]
		if c and c not in man_nen:
			loi.append((VUNG_MAN, 0, "C11 màn %s khai là màn con nhưng không dẫn về màn nào đang có (%s)" % (ten, c)))
	return loi, khai


def kiem_trang_moi(trang_nen, tep_pr):
	"""C11 cho trang mới trong www/. So với một trang đang có, ghi đường dẫn từ www/."""
	loi, khai = [], []
	for tep in sorted(tep_pr):
		if tep in trang_nen:
			continue
		m = MAU_KHAI_MOI.search(" ".join(tep_pr[tep].splitlines()[:30]))
		if m and VUNG_TRANG + m.group(1) in trang_nen and _ngay_that(m.group(2)):
			khai.append("%s là trang mới, đã so với %s, anh Việt chọn %s" % (tep, m.group(1), m.group(2)))
		else:
			loi.append((tep, 1, "C11 trang mới chưa khai. Ghi trong 30 dòng đầu: "
				"'Màn mới: đã so với <tệp đang có trong www>, anh Việt chọn dd/mm/yyyy'"))
	return loi, khai


def dong_docstring(chu):
	"""Tập số dòng nằm trong docstring của một tệp Python. Tệp không đọc được thì tập rỗng."""
	try:
		cay = ast.parse(chu)
	except (SyntaxError, ValueError):
		return set()
	ra = set()
	for n in ast.walk(cay):
		if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(n, False) is not None:
			ra.update(range(n.body[0].lineno, n.body[0].end_lineno + 1))
	return ra


def _chuoi_py(chu):
	"""[(vị trí, chuỗi)] của mã Python, bỏ chú thích và docstring. Tệp hỏng thì đọc như JS để vẫn xét."""
	dau, vt = [0], 0
	for d in chu.splitlines(True):
		vt += len(d)
		dau.append(vt)
	bo = dong_docstring(chu)
	try:
		return [(dau[t.start[0] - 1] + t.start[1], t.string) for t in tokenize.generate_tokens(io.StringIO(chu).readline)
			if t.type in (tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", -1)) and t.start[0] not in bo]
	except (tokenize.TokenError, SyntaxError, IndentationError):
		return doc_js(chu)[1]


def chu_hien(tep, chu):
	"""({số dòng: chữ người dùng thấy}, {số dòng: mọi chuỗi}) của CẢ tệp. Đọc cả tệp để biết đâu
	là chú thích, đâu là mã. Mọi chuỗi dùng cho đường dẫn, vốn không có dấu tiếng Việt."""
	hien, moi = {}, {}

	def them(dong, x, la_hien):
		for i, p in enumerate(x.split("\n")):
			moi[dong + i] = moi.get(dong + i, "") + " " + p
			if la_hien:
				hien[dong + i] = hien.get(dong + i, "") + " " + p

	def ma(chuoi, goc, dong_dau):
		for vt, x in chuoi:
			than = x.strip("'\"`")
			if than == "anh/chị":  # giá trị so sánh trong mã, không phải câu chữ
				continue
			dau = goc.rfind("\n", 0, vt) + 1
			them(dong_dau + goc.count("\n", 0, vt), re.sub(r"<!--.*?-->", _giu_dong, x, flags=re.S),
				bool(CO_DAU.search(than) or MAU_CHO_HIEN.search(goc[dau:vt]) or MAU_HTML_CHU.search(than)))

	if tep.endswith(".py"):
		ma(_chuoi_py(chu), chu, 1)
	elif tep.endswith((".js", ".mjs")):
		ma(doc_js(chu)[1], chu, 1)
	elif tep.endswith(".json"):
		for i, d in enumerate(chu.split("\n"), 1):
			m = re.match(r'\s*(?:"(\w+)"\s*:\s*)?("(?:\\.|[^"\\])*")', d)
			if m:
				them(i, m.group(2), bool(CO_DAU.search(m.group(2)) or m.group(1) in ("label", "description", "options", "title", "ten", "mac_dinh")))
	elif tep.endswith(".md"):
		for i, d in enumerate(re.sub(r"<!--.*?-->", _giu_dong, chu, flags=re.S).split("\n"), 1):
			if not d.startswith("Từ khoá"):
				them(i, d, True)
	elif tep.endswith(".html"):
		x = MAU_HTML_BO.sub(_giu_dong, chu)
		for m in MAU_SCRIPT.finditer(x):
			ma(doc_js(m.group(2))[1], m.group(2), 1 + x.count("\n", 0, m.start(2)))
		x = MAU_THUOC_TINH_MA.sub(_giu_dong, MAU_SCRIPT.sub(_giu_dong, x))
		x = re.sub(r"\{\{(?:(?!\}\}).)*\}\}", lambda m: m.group(0) if CO_DAU.search(m.group(0)) else _giu_dong(m), x, flags=re.S)
		them(1, x, True)
	return hien, moi


def tim_chu_da_nhac(dong, doc):
	"""C12, C13 trên dòng thêm mới. doc(tệp) trả nội dung cả tệp ở PR."""
	ra, doc_roi = [], {}
	for t, s, c in dong:
		if not t.startswith("vagabond/") or t.startswith(MIEN_CHU) or DA_DUYET.search(c):
			continue
		if not t.endswith((".py", ".js", ".mjs", ".html", ".json")) and not (t.startswith("vagabond/so_tay/") and not os.path.basename(t).startswith("_")):
			continue
		if not (MAU_ANH_CHI.search(c) or MAU_SHIPPER.search(c) or MAU_MOI_NHAN.search(c)):
			continue
		if t not in doc_roi:
			doc_roi[t] = chu_hien(t, doc(t))
		hien, moi = (x.get(s, "") for x in doc_roi[t])
		# "[anh/chị]" là ô máy điền theo khách.
		if MAU_ANH_CHI.search(hien.replace("[anh/chị]", "")):
			ra.append((t, s, "C12 chữ hiện ra ghi 'anh chị' chung chung. Với khách: gọi theo tên hoặc 'Quý khách'; với nhân viên: viết thẳng việc cần làm"))
		if MAU_SHIPPER.search(TEN_SHIPPER.sub("", hien)):
			ra.append((t, s, "C12 chữ hiện ra ghi 'shipper'. Dùng 'nhân viên giao hàng' (của tiệm) hoặc 'tài xế' (hãng)"))
		if t.startswith(VUNG_DAT_BANH) and MAU_MOI_NHAN.search(moi):
			ra.append((t, s, "C13 thêm lời mời nhắn tin trong luồng đặt bánh. Web phải để khách tự đặt xong, không đẩy sang Zalo hay Messenger"))
	return ra


def kiem_luat_moi(them, chu, ten_ca=None):
	"""C14. them: các dòng PR thêm (tệp, số dòng, chữ); chu: cả tệp luật ở bản PR; ten_ca: tên các tệp ca đang có,
	None là không đối chiếu. THUẦN.

	Mục mới thì đòi đủ hai dòng. Mục cũ chỉ xét khi PR thêm câu nói anh nhắc lại: khi đó phải có ca thật."""
	dong, ra, xet = chu.split("\n"), [], {}
	dau = [i for i, d in enumerate(dong, 1) if d.startswith("## ")]
	for tep, so, d in them:
		if tep != TEP_LUAT:
			continue
		muc = max((i for i in dau if i <= so), default=0)
		if muc and d.startswith("## "):
			xet.setdefault(muc, set()).add("moi")
		if muc and re.search(r"nhắc lại|lần thứ hai|nhắc lần hai", d, re.I):
			xet.setdefault(muc, set()).add("lai")
	for muc, vi in sorted(xet.items()):
		than = "\n".join(dong[muc:min((i for i in dau if i > muc), default=len(dong) + 1) - 1])
		giu = re.search(r"^- Máy giữ: *(\S.*)$", than, re.M)
		ca = {t for d in re.findall(r"(?:Máy giữ:|[Cc]a chốt)(.*)", than) for t in re.findall(r"\bthu_\w+|\b\w+(?=\.c?js\b)", d)}
		co_ca = ca if ten_ca is None else ca & ten_ca
		if "moi" in vi and not re.search(r"^- Chỗ cũ: *\S", than, re.M):
			ra.append((TEP_LUAT, muc, "C14 luật mới chưa ghi dòng `- Chỗ cũ: ...`: đã tìm mã đang làm ngược luật này ở đâu, sửa chưa"))
		if "lai" in vi and not co_ca:
			ra.append((TEP_LUAT, muc, "C14 luật anh Việt đã phải nhắc lại thì phải có ca kiểm có thật: ghi `- Máy giữ: thu_...` hoặc tên tệp .js"))
		elif "moi" in vi and not co_ca and not (giu and re.match(r"chưa, vì \S", giu.group(1))):
			ra.append((TEP_LUAT, muc, "C14 luật mới chưa ghi `- Máy giữ: thu_...`, hoặc `- Máy giữ: chưa, vì <lý do>`"))
	return ra


def dang_chan(hom_nay, chan_tu=CHAN_TU):
	return str(hom_nay) >= chan_tu


# --------------------------------------------------------------- phần chạm git

def _git(*a, kiem=True):
	# core.quotePath=false: tên tệp có dấu ra nguyên chữ, không bị đặt trong dấu nháy.
	r = subprocess.run(("git", "-c", "core.quotePath=false") + a, capture_output=True, text=True)
	if kiem and r.returncode:
		raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.strip()))
	return r.stdout


def _co_rev(rev):
	return subprocess.run(("git", "rev-parse", "-q", "--verify", rev + "^{commit}"), capture_output=True).returncode == 0


def _cha_dau_tu_commit(than):
	"""THUẦN: mã cha đầu đọc từ nội dung `git cat-file -p` của một commit (dòng parent đầu tiên).
	Commit nông vẫn ghi đủ dòng parent dù chưa tải cha về."""
	for d in than.splitlines():
		if not d:
			break
		if d.startswith("parent "):
			return d.split()[1]
	return ""


def _tim_nen(ep):
	if ep:
		return ep
	if os.environ.get("GITHUB_ACTIONS"):
		# CI lấy commit gộp của PR (cha đầu là nhánh nền). Checkout nông thì đào thêm một tầng.
		if not _co_rev("HEAD^1"):
			r = subprocess.run(("git", "fetch", "-q", "--deepen=1", "origin"), capture_output=True, text=True)
			if r.returncode:
				print("Chốt chặn: đào thêm một tầng không được: %s" % r.stderr.strip()[-400:])
		if not _co_rev("HEAD^1"):
			# #637 (01/12/2026): đào một tầng trên CI không ra cha đầu. Commit nông bị git coi là
			# không có cha, nên lấy thẳng commit cha đầu ghi trong commit gộp (đỉnh nhánh nền lúc
			# GitHub dựng commit gộp) và so hai cây với nhau, không cần lịch sử.
			cha = _cha_dau_tu_commit(_git("cat-file", "-p", "HEAD"))
			if cha:
				if not _co_rev(cha):
					subprocess.run(("git", "fetch", "-q", "--depth=1", "origin", cha), capture_output=True)
				return _git("rev-parse", cha).strip()
		return _git("rev-parse", "HEAD^1").strip()
	return _git("merge-base", "origin/main", "HEAD").strip()


MUC = ":"  # bản đã stage (index)


def _doc(rev, tep):
	if rev is None:
		try:
			return open(tep, encoding="utf-8").read()
		except OSError:
			return ""
	return _git("show", (":" + tep) if rev == MUC else "%s:%s" % (rev, tep), kiem=False)


def chay(base=None, cay=False, muc=False):
	"""Trả (lỗi, cảnh báo): lỗi là danh sách (tệp, dòng, câu).
	Mặc định so HEAD; cay=True so bản làm việc; muc=True so bản đã stage, là thứ `git commit` sẽ ghi."""
	nen = _tim_nen(base)
	# Thứ tự đối số: luôn nền trước, bản PR sau.
	doi = ["--cached", nen] if muc else ([nen] if cay else [nen, "HEAD"])
	diff = _git("diff", "-U0", "--no-color", "--no-ext-diff", *doi)
	ten = [giai_ten_git(t) for t in _git("diff", "--name-only", *doi).splitlines() if t]
	numstat = _git("diff", "--numstat", *doi)
	pr_rev = MUC if muc else (None if cay else "HEAD")
	loi = []
	an, ap = doc_appver(_doc(nen, TEP_APPVER)), doc_appver(_doc(pr_rev, TEP_APPVER))
	loi += [(TEP_APPVER, 0, c) for c in kiem_appver(an, ap, any(la_ma_app(t) for t in ten))]
	if TEP_PATCHES in ten or (an is not None and ap is not None and ap > an):
		loi += [(TEP_PATCHES, 0, c) for c in kiem_patches(_doc(nen, TEP_PATCHES), _doc(pr_rev, TEP_PATCHES), an, ap)]
	them = dong_them(diff)
	loi += tim_gach(them) + tim_bi_mat(them) + tim_du_lieu_that(them)
	canh = xoa_nhieu(numstat)
	nhac, khai = _nhac(nen, pr_rev, ten)
	nhac += tim_chu_da_nhac(them, lambda t: _doc(pr_rev, t))
	canh += ["C11 người rà đọc: " + k for k in khai]
	if dang_chan(datetime.date.today(), CHAN_TU_NHAC):
		loi += nhac
	else:
		canh += ["%s:%d %s (chặn từ %s)" % (t, s, c, CHAN_TU_NHAC) for t, s, c in nhac]
	luat = kiem_luat_moi(them, _doc(pr_rev, TEP_LUAT), _ten_ca()) if TEP_LUAT in ten else []
	if dang_chan(datetime.date.today(), CHAN_TU_LUAT):
		loi += luat
	else:
		canh += ["%s:%d %s (chặn từ %s)" % (t, s, c, CHAN_TU_LUAT) for t, s, c in luat]
	return loi, canh


def _ten_ca():
	return {os.path.splitext(t)[0] for _g, _d, ten in os.walk("vagabond/khung") for t in ten if t.endswith((".py", ".js", ".cjs"))}


def _nhac(nen, pr_rev, ten):
	"""C11: đọc màn và trang ở hai bản rồi so."""
	man = [t for t in ten if t.startswith(VUNG_MAN) and t.endswith(".js")]
	trang = [t for t in ten if t.startswith(VUNG_TRANG) and t.endswith(".html")]
	loi, khai = [], []
	if man:
		# Lấy cả thư mục trong một lệnh: đọc từng tệp mất hơn trăm lượt gọi git.
		cu = _git("grep", "-h", "-e", "", nen, "--", VUNG_MAN + "*.js", kiem=False)
		l, k = kiem_man_moi(set(ten_man(cu).values()), {t: _doc(pr_rev, t) for t in man},
			man_o_phan_he(_doc(pr_rev, TEP_O_PHAN_HE)))
		loi, khai = loi + l, khai + k
	if trang:
		cu = set(_git("ls-tree", "-r", "--name-only", nen, "--", VUNG_TRANG).splitlines())
		moi = {t: _doc(pr_rev, t) for t in trang}
		l, k = kiem_trang_moi(cu, {t: c for t, c in moi.items() if c})
		loi, khai = loi + l, khai + k
	return loi, khai


def main(argv):
	base, cay, ep_canh_bao = None, "--cay" in argv, "--canh-bao" in argv
	if "--base" in argv:
		base = argv[argv.index("--base") + 1]
	loi, canh = chay(base, cay)
	chan = dang_chan(datetime.date.today()) and not ep_canh_bao
	gh = bool(os.environ.get("GITHUB_ACTIONS"))
	muc = "error" if chan else "warning"
	for t, s, c in loi:
		if gh:
			print("::%s file=%s,line=%d::%s" % (muc, t, max(s, 1), c))
		else:
			print("%s %s:%d %s" % ("LỖI" if chan else "CẢNH BÁO", t, s, c))
	for c in canh:
		print("::warning::%s" % c if gh else "CẢNH BÁO " + c)
	if not loi:
		print("Chốt chặn: không có lỗi.")
	elif not chan:
		print("Chốt chặn: %d lỗi, đang ở chế độ cảnh báo tới hết ngày trước %s." % (len(loi), CHAN_TU))
	return 1 if (loi and chan) else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
