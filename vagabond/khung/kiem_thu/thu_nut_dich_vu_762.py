"""v762 (ảnh anh Việt 09/12/2026, trang đặt bánh trên máy tính): nút "Khách sỉ" ở
đầu trang có thêm một vòng viền ngoài, khác hai nút Đặt bàn, Thành viên.

Đọc trên site thật (trình duyệt của Claude): lúc yên ba nút trùng mọi thuộc tính;
khi chuột trỏ vào một nút, viền thật của vùng bấm 44 px đổi từ trong suốt sang xanh
(1px solid rgb(79, 219, 242)) do cua-hang.css có ".dich-vu a:hover{border-color:...}"
(độ ưu tiên 0,2,1) mạnh hơn "html body nav.dich-vu a{border-color:transparent}" (0,1,4)
của nut-ve-tinh.css. Viên nhìn thấy là ::before cao 32 px, nên thành hai vòng lồng nhau.
Bản v722 chỉ sửa vòng :focus-visible, chưa đụng :hover.

Ca dưới tính THẬT thứ tự tầng CSS (cascade) trên đúng các tệp CSS theo thứ tự trang
www/web_moi/banh.html nạp: với từng trạng thái (yên, rê chuột, đang chọn, đang bấm),
lấy mọi quy tắc khớp nút trong nav.dich-vu, xếp theo độ ưu tiên rồi thứ tự xuất hiện,
và đòi viền của chính nút (không phải ::before) luôn trong suốt. Máy CI không có
trình duyệt; bằng chứng trình duyệt thật ghi trong PR.
"""
import io
import os
import re

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRANG = os.path.join(GOI, "www", "web_moi", "banh.html")
TRANG_THAI = {
	"yên": set(),
	"rê chuột": {"hover"},
	"đang chọn": {"focus", "focus-visible"},
	"đang bấm": {"hover", "active", "focus"},
}


def _doc(p):
	return io.open(p, encoding="utf-8").read()


def tep_css_theo_thu_tu(html):
	"""THUẦN. Đường dẫn tệp CSS (bỏ ?v=) theo thứ tự thẻ link trong trang."""
	return [m.group(1) for m in re.finditer(r'href="/assets/vagabond/([^"?]+\.css)', html)]


def tach_quy_tac(css):
	"""THUẦN. [(bộ chọn, @media hay "", {thuộc tính: giá trị})], đi vào một tầng @media."""
	css = re.sub(r"/\*[\s\S]*?\*/", "", css)
	ra = []
	i = 0
	while i < len(css):
		j = css.find("{", i)
		if j < 0:
			break
		dau = css[i:j].strip()
		if dau.startswith("@"):
			# khối lồng: tìm dấu } khớp
			sau, k = 1, j + 1
			while k < len(css) and sau:
				sau += {"{": 1, "}": -1}.get(css[k], 0)
				k += 1
			if dau.startswith("@media"):
				for chon, _m, kv in tach_quy_tac(css[j + 1:k - 1]):
					ra.append((chon, dau, kv))
			i = k
			continue
		k = css.find("}", j)
		kv = {}
		for d in css[j + 1:k].split(";"):
			if ":" in d:
				a, b = d.split(":", 1)
				kv[a.strip().lower()] = b.strip()
		ra.append((dau, "", kv))
		i = k + 1
	return ra


def _tach_phay(s):
	ra, sau, cu = [], 0, ""
	for c in s:
		if c == "(":
			sau += 1
		elif c == ")":
			sau -= 1
		if c == "," and not sau:
			ra.append(cu)
			cu = ""
		else:
			cu += c
	return ra + [cu]


def khop_nut(chon, trang_thai):
	"""THUẦN. Độ ưu tiên (a, b, c) nếu bộ chọn khớp chính thẻ a trong nav.dich-vu (không
	phải ::before/::after) ở trạng thái đã cho; None nếu không khớp. Chỉ hiểu dạng mà các
	tệp trang khách dùng cho thanh này: html, body, nav, .dich-vu, a, :is(...) và giả lớp
	trạng thái; gặp dạng lạ thì coi như không khớp."""
	if re.search(r"::?(before|after)\b", chon):
		return None
	phan = chon.split()
	if len(phan) < 2:
		return None
	cuoi = phan[-1]
	m = re.match(r"^a((?::[\w-]+(?:\([^)]*\))?)*)$", cuoi)
	if not m:
		return None
	b = c = 0
	c += 1  # thẻ a
	for gia in re.findall(r":([\w-]+)(?:\(([^)]*)\))?", m.group(1)):
		ten, trong = gia
		if ten == "is":
			lua = [x.strip().lstrip(":") for x in trong.split(",")]
			if not (set(lua) & trang_thai):
				return None
			b += 1
		elif ten == "not":
			return None
		else:
			if ten not in trang_thai:
				return None
			b += 1
	cha_dich_vu = False
	for p in phan[:-1]:
		if p in ("html", "body"):
			c += 1
		elif p in ("nav.dich-vu", ".dich-vu"):
			b += 1
			c += p.startswith("nav")
			cha_dich_vu = True
		else:
			return None
	return (0, b, c) if cha_dich_vu else None


def mau_vien(quy_tac, trang_thai):
	"""THUẦN. Màu viền thắng của chính nút ở trạng thái đã cho (bỏ @media: thanh này chỉ có
	@media đổi khoảng đệm), cùng bộ chọn thắng."""
	tot, thu_tu = None, 0
	for chon_goc, media, kv in quy_tac:
		thu_tu += 1
		if media:
			continue
		mau = kv.get("border-color")
		if mau is None and "border" in kv:
			tach = kv["border"].split()
			mau = tach[-1] if len(tach) >= 3 else None
		if mau is None:
			continue
		for chon in _tach_phay(chon_goc):
			uu = khop_nut(chon.strip(), trang_thai)
			if uu is not None and (tot is None or (uu, thu_tu) >= tot[0]):
				tot = ((uu, thu_tu), mau, chon.strip())
	return (tot[1], tot[2]) if tot else (None, None)


def _quy_tac_trang():
	tep = tep_css_theo_thu_tu(_doc(TRANG))
	ra = []
	for t in tep:
		ra += tach_quy_tac(_doc(os.path.join(GOI, "public", t)))
	return tep, ra


@ca("v762 trang đặt bánh nạp cua-hang.css TRƯỚC nut-ve-tinh.css (điều kiện của cách sửa)")
def _thu_tu_tep():
	tep, _ = _quy_tac_trang()
	dung("có cua-hang.css", "web_order/cua-hang.css" in tep)
	dung("có nut-ve-tinh.css", "web_vue/banh/nut-ve-tinh.css" in tep)
	dung("nut-ve-tinh.css nạp sau", tep.index("web_vue/banh/nut-ve-tinh.css") > tep.index("web_order/cua-hang.css"))


@ca("v762 viền vùng bấm của nút Đặt bàn, Khách sỉ, Thành viên trong suốt ở mọi trạng thái")
def _vien_trong_suot():
	_, qt = _quy_tac_trang()
	for ten, tt in TRANG_THAI.items():
		mau, chon = mau_vien(qt, tt)
		la("viền nút lúc " + ten + " (bộ chọn thắng: %s)" % chon, mau, "transparent")


@ca("v762 bộ tính tầng CSS bắt đúng lỗi cũ: thiếu dòng sửa thì lúc rê chuột viền sáng")
def _bat_loi_cu():
	_, qt = _quy_tac_trang()
	cu = [q for q in qt if not (":hover" in q[0] and q[0].startswith("html body nav.dich-vu a:is("))]
	la("đúng một dòng sửa", len(qt) - len(cu), 1)
	mau, chon = mau_vien(cu, {"hover"})
	la("lỗi cũ: màu", mau, "var(--cyan)")
	la("lỗi cũ: bộ chọn", chon, ".dich-vu a:hover")
	la("độ ưu tiên .dich-vu a:hover", khop_nut(".dich-vu a:hover", {"hover"}), (0, 2, 1))
	la("độ ưu tiên dòng sửa", khop_nut("html body nav.dich-vu a:is(:hover,:focus,:focus-visible,:active)", {"hover"}), (0, 2, 4))
	dung("::before không tính là chính nút", khop_nut("html body nav.dich-vu a:hover::before", {"hover"}) is None)


@ca("v1320 trang đặt bánh nạp o2o.css SAU nut-ve-tinh.css: dòng này từng rơi lúc ghép nhánh (31/12/2026), trang quét QR trên bàn mất kiểu và nút thêm món không hiện mà mọi ca vẫn xanh")
def _nap_o2o_css_1320():
	with open(TRANG, encoding="utf-8") as f:
		nd = f.read()
	tep = re.findall(r'<link rel="stylesheet" href="/assets/vagabond/([^"?]+)', nd)
	la("nạp đúng một lần", tep.count("web_vue/banh/o2o.css"), 1)
	dung("nạp sau nut-ve-tinh.css", tep.index("web_vue/banh/o2o.css") > tep.index("web_vue/banh/nut-ve-tinh.css"))
