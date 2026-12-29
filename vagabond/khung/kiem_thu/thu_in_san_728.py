# -*- coding: utf-8 -*-
"""v728 (anh Việt 07/12/2026, Semrush Site Audit báo 18 trang chi tiết là vỏ trống với máy không
chạy JavaScript): in sẵn trang một bánh (/banh/<bánh>), một ưu đãi (/uu-dai/<mã>), một vị trí tuyển
(/tuyen-dung/<mã>); mỗi trang một H1 là tên, title và mô tả riêng, bánh có dữ liệu Product; chân
trang in sẵn link mạng xã hội và chỉ đường; tiêu đề không nhảy cấp; /llms.txt; trang bánh Mini mang
đường dẫn chữ; trang /in-season/<bánh> có title khác trang /mon.

Ca chốt:
  - nội dung in sẵn là ĐÚNG nội dung khách thấy và tự đổi theo dữ liệu (ca DOM F69 so trước, sau
    khi Vue dựng); không tìm ra thẻ đang hiện thì không in gì, trang chạy như cũ;
  - mỗi trang đúng một H1, tiêu đề đi từ H1 xuống không nhảy cấp;
  - title tối đa 65 ký tự, mô tả 70 tới 155 ký tự, không trang nào trùng nhau;
  - ô Google của thẻ Bánh thắng câu ghép; câu mẫu nằm trong sổ nhãn, Marketing sửa được.
"""
import datetime
import json
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import google_merchant as gm  # noqa: E402
from vagabond import in_san_web as s  # noqa: E402
from vagabond import llms_web, noi_dung_web, so_do_web, web_vue  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
WEB = GOC / "vagabond/public/web_vue"
BAY = datetime.datetime(2026, 12, 7, 10, 0)  # thứ 2
_CT = {"tu_web": 1, "di_ung": "Sữa, trứng, gluten.", "bao_quan": "Giữ lạnh 2 đến 6 độ C.", "kem_theo": None, "anhs": ["/files/a1.jpg", "/files/a2.jpg"]}
MO_TA_A = "Bánh thử A: mousse sô cô la đen 70% trên cốt bánh ca cao, lớp praliné hạt dẻ cười giòn và kem mocha phủ mượt."
MO_TA_B = "Bánh thử B: mousse vải, thạch hoa hồng và cốt bánh hạnh nhân, vị thanh, hợp tiệc sinh nhật mùa hè của gia đình."
TON = {"banh": {"GIA139": 4, "GIA140": 2}, "chi_hien": 1,
	"nhom": [dict(_CT, ten="Bánh Thử A", anh="/files/a.jpg", mo_ta=MO_TA_A, tang=["Mousse sô cô la: lớp kem nhẹ", "Cốt bánh ca cao"],
		sizes=[{"cm": 12, "ma": "GIA139", "gia": 650000, "con": 4}, {"cm": 16, "ma": "GIA140", "gia": 880000, "con": 2}])],
	"dat_truoc": {"nhom": [
		dict(_CT, ten="Bánh Thử A", anh="/files/a.jpg", mo_ta=MO_TA_A, tang=["Mousse sô cô la: lớp kem nhẹ", "Cốt bánh ca cao"],
			sizes=[{"cm": 12, "ma": "GIA139", "gia": 650000, "con": 6, "con_mai": 0, "con_xa": 6}, {"cm": 16, "ma": "GIA140", "gia": 880000, "con": 3, "con_mai": 3, "con_xa": 0}]),
		dict(_CT, ten="Thử B <Mới>", anh="/files/b.jpg", mo_ta=MO_TA_B, tang=["Mousse vải", "Thạch hoa hồng - lớp thạch mỏng"], di_ung="",
			sizes=[{"cm": 12, "ma": "GIA135", "gia": 660000, "con": 8, "con_mai": 0, "con_xa": 8}, {"cm": 16, "ma": "GIA136", "gia": 880000, "con": 8, "con_mai": 2, "con_xa": 0}]),
		{"ten": "Chưa Có Thẻ", "sizes": [{"cm": 16, "ma": "GIA123", "gia": 910000, "con": 5}]}]},
	"dac_biet": []}
ND = {"nhan": {}, "san_pham": {"GIA135": {"khau_phan": "4 tới 6 người", "kich_thuoc": "Cao 6 cm"}},
	"lien_he": {"email": "chao@vagabond-thu.example", "instagram": "https://instagram.com/vagabond.thu", "facebook": "https://facebook.com/vagabond.thu",
		"zalo": "https://zalo.me/0900000000", "tiktok": "https://www.tiktok.com/@vagabond.thu", "messenger": "khong-phai-link"},
	"thong_tin": {"cua_hang": [{"id": "ch1", "ten": "Cửa hàng Thử", "dia_chi": "9 Đường Thử, P. Thử", "gio_mo_cua": "7:00 - 22:00", "hien": True, "chi_duong": "https://maps.app.goo.gl/thu", "loai": "cua_hang"},
		{"id": "ch2", "ten": "Cửa hàng ẩn", "dia_chi": "1 Đường Ẩn", "hien": False}]},
	"tuyen_dung_chung": {"phuc_loi": ["Cơm trưa", "Bánh sinh nhật"]},
	"khoi": [
		{"id": "erp-THU10", "loai": "uu_dai", "hien": True, "nguon": "erp", "tieu_de": "Giảm 10% <thử>", "nhom": "Mã giảm giá", "ma_uu_dai": "THU10", "don_toi_thieu": 500000,
			"noi_dung": "Mừng sinh nhật cùng tiệm.", "anh": "/files/ud.jpg", "bat_dau": "2026-11-27", "ket_thuc": "2026-12-10", "dieu_kien": "Giảm 10%\nNhập mã ở bước thanh toán.", "dung_web": 1},
		{"id": "erp-QUA", "loai": "uu_dai", "hien": True, "nguon": "erp", "tieu_de": "Quà sinh nhật thành viên (thử)", "nhom": "Thành viên", "bat_dau": "2026-11-27",
			"dieu_kien": "Giảm 100%, tối đa 185.000đ\nMã dùng một lần.\nDùng tại cửa hàng.", "dung_web": 0},
		{"id": "ud-het", "loai": "uu_dai", "hien": True, "tieu_de": "Đã hết hạn", "ket_thuc": "2026-12-06"},
		{"id": "vt1", "loai": "tuyen_dung", "hien": True, "ma": "VT-THU-1", "tieu_de": "Thợ bánh (thử)", "nhom": "Bếp", "tuyen_gap": 1, "noi_lam": "Bếp trung tâm", "hinh_thuc": "Toàn thời gian",
			"luong_gon": "9 - 12 triệu", "luong": "9 - 12 triệu, thử việc 85%", "ket_thuc": "2026-12-20", "anh_the": "/files/vt.jpg", "quyen_loi": ["Cơm trưa", "Thưởng tháng 13"],
			"muc": [{"tieu_de": "Bạn sẽ làm", "dong": ["Việc 1", "Việc 2", "Việc 3", "Việc 4", "Việc 5", "Việc 6"]}, {"tieu_de": "Thời gian làm việc", "dong": ["Ca sáng"]}], "can": ["Chăm chỉ"]},
		{"id": "vt2", "loai": "tuyen_dung", "hien": True, "tieu_de": "Cộng tác viên soạn tay (thử)", "noi_dung": "Soạn tay."},
		{"id": "hd1", "loai": "hoi_dap", "vi_tri": "cuoi_trang", "hien": True, "tieu_de": "Hỏi thử?", "noi_dung": "Đáp thử."}]}
MUA = {"co": 1, "ten_mua": "Giáng sinh 2026", "den_ngay": "2026-12-31", "luat": {}, "nhom": [
	{"khoa": "classic-thu", "ten": "Classic Thử", "gop": 1, "loai": "panettone", "anh": "/files/m.jpg", "het": 0, "mo_ta": "Panettone thử ủ men tự nhiên.",
		"sizes": [{"ma": "GIA001", "nhan": "Bánh lớn", "gia": 680000, "con": 3, "het": 0}]}]}
CH = {"mien_phi_tu": 1000000, "mien_phi_km": 7, "chinh_sach": [{"duong": "/dieu-khoan", "ten": "Điều khoản sử dụng"}, {"duong": "https://la.example/x", "ten": "Link lạ"}]}
NGUON = {"ton": lambda: TON, "mua": lambda: MUA, "nd": lambda: ND, "ch": lambda: CH}
TRANG = ("/banh/banh-thu-a", "/banh/thu-b-moi", "/uu-dai/erp-THU10", "/uu-dai/erp-QUA", "/tuyen-dung/VT-THU-1")


def _html(d, nguon=None):
	return s.html_trang(d, nguon or NGUON, BAY, lambda k: "/mon/" + k)


def _than(h):
	return re.sub(r"<script.*?</script>", "", h, flags=re.S)


def _chu(h):
	return " ".join(re.sub(r"<[^>]+>", " ", _than(h)).split())


def _moi(h):
	m = re.search(r'<script type="application/json" id="vgb-in-san">(.*?)</script>', h, re.S)
	return json.loads(m.group(1)) if m else None


@ca("v728 trang một bánh: bảng chi tiết phủ trên màn danh sách; tên là H1; tình trạng, mô tả, tầng hương, dị ứng, bảo quản, các cỡ và giá theo dữ liệu; chữ lạ được thoát")
def _banh():
	a = _html("/banh/banh-thu-a")
	dung("bánh có sẵn hôm nay mở trên màn Có sẵn hôm nay, bảng đứng trước màn danh sách", a.index('id="sheet"') < a.index('<main id="today"') and 'href="/" aria-label="Đóng chi tiết bánh"' in a)
	la("đúng một H1 là tên bánh", re.findall(r"<h1[^>]*>(.*?)</h1>", a), ["Bánh Thử A"])
	dung("tên màn phía sau in bằng thẻ div cùng lớp chữ", '<div class="h1">' in a and '<h1 class="h1">' not in a)
	chu = _chu(a[a.index('id="sheet"'):a.index("</section>", a.index('id="sheet"'))])
	for x in ("Có sẵn hôm nay · Chỉ còn 6 bánh", MO_TA_A, "Tầng hương lớp vị", "01 Mousse sô cô la lớp kem nhẹ", "02 Cốt bánh ca cao", "Thành phần dễ gây dị ứng Sữa, trứng, gluten.",
			"Bảo quản và sử dụng Giữ lạnh 2 đến 6 độ C.", "650.000 đ Ø 12cm Chỉ còn 4 bánh", "880.000 đ Ø 16cm Chỉ còn 2 bánh", "Giá đã gồm thuế GTGT"):
		dung("bánh A có: " + x, x in chu)
	la("ảnh đầu và hai ảnh nhỏ của thẻ Bánh", (re.search(r'id="s-img" src="([^"]+)" alt="([^"]+)"', a).groups(), re.findall(r'class="th[^"]*"[^>]*><img loading="lazy" src="([^"]+)"', a)),
		(("/files/a1.jpg", "Bánh Thử A"), ["/files/a1.jpg", "/files/a2.jpg"]))
	b = _html("/banh/thu-b-moi")
	dung("bánh chỉ nhận đặt trước mở trên màn Đặt bánh trước", b.index('id="sheet"') < b.index('<main id="order"') and 'href="/dat-truoc" aria-label' in b)
	la("tên có ký tự lạ được thoát, vẫn một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", b), ["Thử B &lt;Mới&gt;"])
	chu = _chu(b[b.index('id="sheet"'):b.index("</section>", b.index('id="sheet"'))])
	for x in ("Đặt trước, nhận 09/12 · Chỉ còn 8 bánh", "02 Thạch hoa hồng lớp thạch mỏng", "660.000 đ Ø 12cm · 4 tới 6 người Cao 6 cm Đặt trước · Chỉ còn 8 bánh", "880.000 đ Ø 16cm hết ngày 09/12"):
		dung("bánh B có: " + x, x in chu)
	dung("bánh B không ghi dị ứng thì không có mục đó", "s-di-ung" not in b and "s-bao-quan" in b)
	la("bánh chưa có thẻ Bánh, bánh không có, đường thừa cấp: không in gì", [_html(d) for d in ("/banh/chua-co-the", "/banh/khong-co", "/banh/banh-thu-a/x", "/banh/")][:3], ["", "", ""])
	het = dict(TON, banh={}, nhom=[])
	c = s.html_trang("/banh/banh-thu-a", dict(NGUON, ton=lambda: het), BAY)
	dung("hôm nay hết bánh A thì trang tự sang bản đặt trước", '<main id="order"' in c and "Đặt trước, nhận 09/12 · Chỉ còn 6 bánh" in _chu(c))
	moi = _moi(a)
	dung("dữ liệu mồi mang tồn bánh, chữ riêng của mã, khối cuối trang và cửa hàng để Vue dựng ra đúng phần vừa in", moi["ton"] == TON and "GIA135" in moi["san_pham"]
		and any(k["id"] == "hd1" for k in moi["khoi"]) and moi["thong_tin"] == ND["thong_tin"])
	sua = _moi(s.html_trang("/banh/banh-thu-a", dict(NGUON, nd=lambda: dict(ND, nhan={"ct630_cua_hang": "Tiệm của chúng tôi"})), BAY))
	la("nhãn Marketing đã sửa ở chân trang đi kèm dữ liệu mồi", sua["nhan"].get("ct630_cua_hang"), "Tiệm của chúng tôi")


@ca("v728 trang một ưu đãi, một vị trí tuyển: tên là H1, tên chuyên mục nhường H1; điều kiện, hạn, mã; việc làm, lương, nơi làm, hạn, nút ứng tuyển; thẻ hết hạn không in")
def _muc():
	u = _html("/uu-dai/erp-THU10")
	la("đúng một H1 là tên ưu đãi (đã thoát)", re.findall(r"<h1[^>]*>(.*?)</h1>", u), ["Giảm 10% &lt;thử&gt;"])
	dung("tên chuyên mục in bằng div", '<header class="sec-head"><div class="h1">Ưu đãi</div></header>' in u)
	chu = _chu(u[u.index("<article"):u.index("</article>")])
	for x in ("Mã giảm giá · Còn 3 ngày", "Ưu đãi Giảm 10%", "Thời gian 27/11/2026 - 10/12/2026", "Áp dụng Đặt bánh trên web", "Mã THU10", "Mã ưu đãi THU10 Chép mã",
			"Chi tiết Mừng sinh nhật cùng tiệm.", "Điều kiện Đơn từ 500.000 đ Nhập mã ở bước thanh toán.", "Đặt bánh ngay"):
		dung("ưu đãi có: " + x, x in chu)
	dung("nút đặt bánh là link thật", '<a class="td-ung" href="/dat-truoc">' in u and '<a class="td-lui" href="/uu-dai"' in u)
	q = _html("/uu-dai/erp-QUA")
	chu = _chu(q[q.index("<article"):q.index("</article>")])
	dung("ưu đãi tại cửa hàng: ghi Tại cửa hàng, mã gửi riêng, không mời đặt bánh trên web", "Áp dụng Tại cửa hàng" in chu and "Mã The Vagabond gửi riêng từng khách" in chu and "td-ung" not in q)
	v = _html("/tuyen-dung/VT-THU-1")
	la("đúng một H1 là tên vị trí", re.findall(r"<h1[^>]*>(.*?)</h1>", v), ["Thợ bánh (thử)"])
	chu = _chu(v[v.index("<article"):v.index("</article>")])
	for x in ("Bếp · Tuyển gấp", "Lương 9 - 12 triệu", "Nơi làm Bếp trung tâm", "Hình thức Toàn thời gian", "Hạn nhận hồ sơ 20/12 · còn 13 ngày", "Bạn sẽ làm Việc 1 Việc 2 Việc 3 Việc 4 Xem thêm 2 việc",
			"Thời gian làm việc Ca sáng", "Thu nhập 9 - 12 triệu, thử việc 85%", "Chúng tôi cần Chăm chỉ", "Quyền lợi Cơm trưa Thưởng tháng 13 Bánh sinh nhật", "Quy trình chỉ 3 bước", "Ứng tuyển ngay"):
		dung("vị trí có: " + x, x in chu)
	dung("nút ứng tuyển trỏ form của đúng vị trí", '<a class="td-ung" href="/ung-tuyen?vt=VT-THU-1">' in v)
	la("thẻ hết hạn, thẻ không có, vị trí soạn tay không có mã: không in gì", [_html(d) for d in ("/uu-dai/ud-het", "/uu-dai/khong-co", "/tuyen-dung/vt2", "/tuyen-dung/KHONG")], [""] * 4)


@ca("v728 mọi màn in sẵn: đúng một H1, tiêu đề đầu tiên là H1 và không nhảy cấp; khuôn trang dùng H2 cho tiêu đề mục, CSS giữ nguyên kiểu chữ")
def _cap_tieu_de():
	for d in ("/", "/dat-truoc", "/in-season", "/in-season/classic-thu", "/uu-dai", "/tuyen-dung") + TRANG:
		cap = [int(x) for x in re.findall(r"<h([1-6])[\s>]", _than(_html(d)))]
		la("%s: đúng một H1" % d, cap.count(1), 1)
		dung("%s: tiêu đề đầu tiên là H1 và không nhảy cấp (%s)" % (d, "".join(map(str, cap))), cap[0] == 1 and all(b - a <= 1 for a, b in zip(cap, cap[1:])))
	mau = (WEB / "banh/mau.js").read_text()
	la("khuôn trang: tiêu đề mục (.sec, .h-sec) không còn H3", re.findall(r'class="sec"[^\n]*<h3>|<h3 class="h-sec">', mau), [])
	dung("tên chuyên mục nhường H1 cho bài chi tiết", "<component :is=\"UD.mo ? 'div' : 'h1'\" class=\"h1\">" in mau and "<component :is=\"TD.mo ? 'div' : 'h1'\" class=\"h1\">" in mau)
	nd = (WEB / "banh/noi-dung.js").read_text()
	la("bài chi tiết: mục dùng H2", re.findall(r"class: 'td-muc[^']*'\}, \[\s*h\('h3'", nd), [])
	css = {p: (GOC / "vagabond/public" / p).read_text() for p in ("web_order/nen.css", "web_vue/banh/thao-tac.css", "web_vue/banh/banh.css", "web_order/chuyen-muc.css")}
	dung("CSS áp cùng kiểu chữ cho H2", ".sec h3,.sec h2{" in css["web_order/nen.css"] and "html body .sheet .sec h3,html body .sheet .sec h2{" in css["web_vue/banh/thao-tac.css"]
		and ".td-muc h3,.td-muc h2{" in css["web_vue/banh/banh.css"] and ".wrap h1,.wrap .sec-head .h1{white-space:normal}" in css["web_order/chuyen-muc.css"])
	# Tên bánh là H1 trong bản in sẵn (Vue vẽ bằng H2): kiểu chữ chép từ ba luật đang áp cho thẻ đó.
	nen = re.search(r"\.s-head h2\{([^}]*)\}", css["web_order/nen.css"]).group(1)
	tt = re.search(r"html body \.sheet \.s-head h2\{([^}]*)\}", css["web_vue/banh/thao-tac.css"]).group(1)
	luat = dict(x.split(":", 1) for x in nen.split(";") if ":" in x)
	luat.update(dict(x.split(":", 1) for x in tt.split(";") if ":" in x))
	la("kiểu chữ tên bánh trùng luật CSS của trang", dict(x.split(":", 1) for x in s.KIEU_TEN_BANH.split(";")), luat)


@ca("v728 title, mô tả, H1 riêng của trang chi tiết: title tối đa 65, mô tả 70 tới 155, không trùng; ô Google của thẻ Bánh thắng; bánh có dữ liệu Product")
def _seo():
	ds = {d: s.seo_chi_tiet(d, NGUON, BAY, {}, None) for d in TRANG + ("/banh/chua-co-the",)}
	la("title", {d: v["title"] for d, v in ds.items()}, {"/banh/banh-thu-a": "Bánh Thử A · The Vagabond Pâtisserie", "/banh/thu-b-moi": "Bánh Thử B <Mới> · The Vagabond Pâtisserie",
		"/uu-dai/erp-THU10": "Giảm 10% <thử> · Ưu đãi The Vagabond Pâtisserie", "/uu-dai/erp-QUA": "Quà sinh nhật thành viên (thử) · Ưu đãi The Vagabond Pâtisserie",
		"/tuyen-dung/VT-THU-1": "Tuyển Thợ bánh (thử) · The Vagabond Pâtisserie", "/banh/chua-co-the": "Bánh Chưa Có Thẻ · The Vagabond Pâtisserie"})
	la("title không quá 65 ký tự, mô tả 70 tới 155 ký tự", [d for d, v in ds.items() if len(v["title"]) > 65 or not 70 <= len(v["description"]) <= 155], [])
	la("không trang nào trùng title hay mô tả", (len(set(v["title"] for v in ds.values())), len(set(v["description"] for v in ds.values()))), (len(ds), len(ds)))
	la("H1 là tên", [ds[d]["h1"] for d in TRANG], ["Bánh Thử A", "Thử B <Mới>", "Giảm 10% <thử>", "Quà sinh nhật thành viên (thử)", "Thợ bánh (thử)"])
	la("mô tả bánh đủ dài thì dùng chính mô tả bánh", ds["/banh/banh-thu-a"]["description"], MO_TA_A)
	dung("bánh chưa có mô tả: câu mẫu có tên và giá từ", ds["/banh/chua-co-the"]["description"].startswith("Đặt bánh Chưa Có Thẻ tại The Vagabond Pâtisserie") and "910.000 đ" in ds["/banh/chua-co-the"]["description"])
	dung("mô tả vị trí tuyển có nơi làm, lương, việc", all(x in ds["/tuyen-dung/VT-THU-1"]["description"] for x in ("tuyển Thợ bánh (thử) tại Bếp trung tâm", "Toàn thời gian", "9 - 12 triệu")))
	sp = ds["/banh/banh-thu-a"]["product"]
	la("dữ liệu Product của bánh", (sp["@type"], sp["name"], sp["sku"], sp["image"], sp["brand"]["name"], sp["offers"]["@type"], sp["offers"]["priceCurrency"], sp["offers"]["lowPrice"],
		sp["offers"]["highPrice"], sp["offers"]["offerCount"], sp["offers"]["availability"]),
		("Product", "Bánh Thử A", "GIA139", ["/files/a1.jpg", "/files/a2.jpg"], "The Vagabond Pâtisserie", "AggregateOffer", "VND", "650000", "880000", 2, "https://schema.org/InStock"))
	la("bánh chỉ đặt trước: PreOrder", ds["/banh/thu-b-moi"]["product"]["offers"]["availability"], "https://schema.org/PreOrder")
	the = s.seo_chi_tiet("/banh/banh-thu-a", NGUON, BAY, {"seo_td_banh": "{ten} tại Vagabond"}, {"GIA140": {"tieu_de": "Tiêu đề Marketing ghi", "mo_ta": "Mô tả Marketing ghi ở thẻ Bánh."}})
	la("ô Google của thẻ Bánh thắng câu ghép", (the["title"], the["description"]), ("Tiêu đề Marketing ghi", "Mô tả Marketing ghi ở thẻ Bánh."))
	la("Marketing sửa câu mẫu ở sổ nhãn thì dùng câu đó", s.seo_chi_tiet("/banh/thu-b-moi", NGUON, BAY, {"seo_td_banh": "{ten} tại Vagabond"}, {})["title"], "Thử B <Mới> tại Vagabond")
	ngan = dict(TON, nhom=[], banh={}, dat_truoc={"nhom": [dict(_CT, ten="Bánh Thử A", mo_ta="Mô tả ngắn.", sizes=[{"cm": 12, "ma": "GIA139", "gia": 650000, "con": 6}])]})
	la("mô tả bánh quá ngắn: câu mẫu đứng trước cho đủ 70 ký tự", s.seo_chi_tiet("/banh/banh-thu-a", dict(NGUON, ton=lambda: ngan), BAY)["description"],
		"Đặt bánh Thử A tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn, giá từ 650.000 đ. Mô tả ngắn.")
	la("không phải trang chi tiết, không tìm ra: None", [s.seo_chi_tiet(d, NGUON, BAY) for d in ("/", "/uu-dai", "/banh/khong-co", "/uu-dai/ud-het", "/tuyen-dung/vt2", "/mon/x")], [None] * 6)
	dai = "Tên rất dài " * 8
	la("tên dài: title bỏ dần phần đuôi, không quá 65", [len(s.tieu_de_seo("{ten} · Ưu đãi The Vagabond Pâtisserie", x)) <= 65 for x in ("Ngắn", "Tên vừa phải của một ưu đãi mùa lễ hội", dai)], [True] * 3)
	la("cắt mô tả ở ranh giới từ", s.cat_chu("một hai ba bốn năm sáu bảy tám chín mười mười một mười hai", 30), "một hai ba bốn năm sáu bảy…")
	m = s.seo_mua_banh("Bánh Classic Panettone", "Giáng sinh 2026", "780.000 ₫", "Classic Panettone ủ men tự nhiên 48 giờ, bơ AOP Échiré, vỏ cam ngâm vanilla và nho khô tẩm rum. Bánh lớn 680gr và Mini 250gr.")
	la("trang /in-season/<bánh>: title Đặt <tên bánh> <tên mùa>", m["title"], "Đặt Classic Panettone Giáng sinh 2026 · The Vagabond Pâtisserie")
	dung("mô tả mở bằng câu đặt bánh của mùa, 70 tới 155 ký tự", m["description"].startswith("Đặt Classic Panettone Giáng sinh 2026 tại The Vagabond Pâtisserie, giá từ 780.000 ₫.") and 70 <= len(m["description"]) <= 155)
	src = (GOC / "vagabond/web_vue.py").read_text()
	dung("trang đặt bánh nối title riêng, Product và title trang bánh theo mùa", "_isw.seo_trang(d)" in src and "_isw.seo_mua_banh(" in src and "them_ld.append(sp)" in src)
	nhan = {k: v for k, v in noi_dung_web.NHAN.items() if k in s.SEO_MAU}
	la("tám câu mẫu nằm trong sổ nhãn, nhóm Google, trùng câu mặc định của mô đun", ({k: v["mac_dinh"] for k, v in nhan.items()}, set(v.get("nhom") for v in nhan.values())), (s.SEO_MAU, {"seo"}))


@ca("v728 chân trang và cuối trang in sẵn: link Instagram, Facebook, TikTok, Zalo OA, chỉ đường, giờ mở cửa, miễn phí giao, chính sách; thông tin tiệm có sameAs và giờ mở cửa")
def _chan_trang():
	h = _html("/uu-dai/erp-THU10")
	i = h.index('<footer class="ctr"')
	dung("khối cuối trang (hỏi đáp) đứng trước chân trang, cả hai đứng trước dữ liệu mồi", h.index('data-vgb-vi-tri="cuoi_trang"') < i < h.index('id="vgb-in-san"') and "Hỏi thử?" in h[:i])
	ft = h[i:h.index("</footer>")]
	la("mạng xã hội: đúng thứ tự, Zalo theo số điện thoại đổi sang OA của tiệm, ô sai dạng bỏ", re.findall(r'<a class="ctr-mxh-nut" href="([^"]+)"[^>]*data-mxh="(\w+)"', ft),
		[("https://instagram.com/vagabond.thu", "instagram"), ("https://facebook.com/vagabond.thu", "facebook"), ("https://zalo.me/thevagabondsaigon", "zalo"), ("https://www.tiktok.com/@vagabond.thu", "tiktok")])
	chu = " ".join(re.sub(r"<[^>]+>", " ", ft).split())
	for x in ("Cửa hàng Thử 9 Đường Thử, P. Thử 7:00 - 22:00 Chỉ đường ›", "Bếp trung tâm", "chao@vagabond-thu.example", "Đặt bánh của mùa", "Giá đã gồm thuế GTGT",
			"Miễn phí giao cho đơn từ 1.000.000 đ trong bán kính 7 km", "© 2026 Công ty TNHH Patisserie Vagabond", "Điều khoản sử dụng"):
		dung("chân trang có: " + x, x in chu)
	dung("link chỉ đường và chính sách; cửa hàng ẩn và link lạ không in", '<a class="ctr-chi-duong" href="https://maps.app.goo.gl/thu"' in ft and '<a href="/dieu-khoan">' in ft and "Đường Ẩn" not in ft and "la.example" not in ft)
	dung("các mục mua bánh là link đường sạch", all('<a href="%s"' % d in ft for d in ("/", "/dat-truoc", "/in-season", "/uu-dai", "/thanh-vien", "/banh-si", "/tuyen-dung")))
	khong = s.chan_trang({}, s._chu({}), BAY)
	dung("chưa có liên hệ, cửa hàng, cấu hình: không mạng xã hội, không mục mùa, câu chưa gồm phí vận chuyển", "ctr-mxh" not in khong and "/in-season" not in khong and "chưa gồm phí vận chuyển" in khong and "ctrChinhSach" not in khong)
	# v1188 (anh Việt 29/12/2026): trang Bánh sỉ dùng đúng chân trang này, bỏ các câu chỉ đúng cho đơn lẻ.
	si = s.html_trang("/banh-si", NGUON, BAY)
	dung("trang Bánh sỉ: một chân trang, không khối cuối trang, không hứa miễn phí giao, không dòng Về trang đặt bánh", si.count('id="chanTrang"') == 1 and 'data-vgb-vi-tri="cuoi_trang"' not in si
		and "fNotePhi" not in si and "fMpHop" not in si and "thay đổi theo mùa" not in si and "Xuất hoá đơn điện tử theo yêu cầu" in si and "Về trang đặt bánh" not in si and "ctrChinhSach" in si)
	la("giờ mở cửa cho Google", [web_vue.gio_mo_cua_ld(x) for x in ("7:00 - 22:00", "8h-21h30", "7g30 - 22g", "Thứ 2 tới CN 7-22", "22:00 - 7:00", "")], ["Mo-Su 07:00-22:00", "Mo-Su 08:00-21:30", "Mo-Su 07:30-22:00", "", "", ""])
	ld = json.loads(web_vue.du_lieu_cau_truc("https://x.example", "https://x.example/a.jpg", (), ND))[0]
	la("thông tin tiệm có sameAs (Facebook, Instagram, TikTok, chỉ đường) và giờ mở cửa", (ld["@type"], ld["sameAs"], ld["openingHours"]),
		("Bakery", ["https://facebook.com/vagabond.thu", "https://instagram.com/vagabond.thu", "https://www.tiktok.com/@vagabond.thu", "https://maps.app.goo.gl/thu"], "Mo-Su 07:00-22:00"))
	tron = json.loads(web_vue.du_lieu_cau_truc("https://x.example", "a", (), {"lien_he": {}, "thong_tin": {}}))[0]
	dung("chưa có link và giờ thì không thêm ô rỗng", "sameAs" not in tron and "openingHours" not in tron)


@ca("v728 sơ đồ trang, IndexNow và llms.txt: trang chi tiết đang mở vào sơ đồ trang; llms.txt tự dựng từ dữ liệu; bánh Mini mang đường dẫn chữ")
def _so_do():
	ds = s.duong_chi_tiet(NGUON, BAY)
	la("các trang chi tiết khách đang mở được", ds, ["/banh/banh-thu-a", "/banh/thu-b-moi", "/banh/chua-co-the", "/uu-dai/erp-THU10", "/uu-dai/erp-QUA", "/tuyen-dung/VT-THU-1"])
	het = dict(TON, chi_hien=0, banh={}, nhom=[], dat_truoc={"nhom": [dict(_CT, ten="Bánh Thử A", mo_ta=MO_TA_A, sizes=[{"cm": 12, "ma": "GIA139", "gia": 650000, "con": 6}])]})
	la("bánh trong danh mục nền nhưng không còn nhận đặt thì không vào sơ đồ trang", [d for d in s.duong_chi_tiet(dict(NGUON, ton=lambda: het), BAY) if d.startswith("/banh/")], ["/banh/banh-thu-a"])
	la("vào sơ đồ trang với mức ưu tiên theo loại", so_do_web.trang_chi_tiet(ds + ["/app/x", "/banh/", "/banh/a/b"])[::2], (("/banh/banh-thu-a", "0.7"), ("/banh/chua-co-the", "0.7"), ("/uu-dai/erp-QUA", "0.5")))
	idx = (GOC / "vagabond/indexnow.py").read_text()
	dung("IndexNow: sơ đồ trang gồm trang chi tiết; đổi ưu đãi, tuyển dụng, bánh thì gửi kèm trang chi tiết cùng loại", "so_do_web.trang_chi_tiet(in_san_web.duong_chi_tiet_that())" in idx
		and 'dau = [x + "/" for x in ("/uu-dai", "/tuyen-dung") if x in duong] + (["/banh/"] if banh else [])' in idx)
	# Trang thật nhận bộ nhãn đầy đủ (noi_dung_web.cong_khai); ở đây điền câu mặc định của nhóm Google.
	nd = dict(ND, nhan={k: v["mac_dinh"] for k, v in noi_dung_web.NHAN.items() if k.startswith("seo_")})
	t = llms_web.llms_txt(nd, TON, MUA, BAY, duong_mon=lambda k: "/mon/" + k)
	for x in ("# The Vagabond Pâtisserie", "- Cửa hàng Thử: 9 Đường Thử, P. Thử. Giờ mở cửa: 7:00 - 22:00. Chỉ đường: https://maps.app.goo.gl/thu", "- Instagram: https://instagram.com/vagabond.thu",
			"- [Bánh Thử A](https://thevagabondpatisserie.com/banh/banh-thu-a): từ 650.000 đ. Bánh thử A", "- [Chưa Có Thẻ](https://thevagabondpatisserie.com/banh/chua-co-the): từ 910.000 đ",
			"## In season: Giáng sinh 2026", "- [Classic Thử](https://thevagabondpatisserie.com/mon/classic-thu): từ 680.000 đ. Panettone thử ủ men tự nhiên.", "## Cách đặt", "## Các trang chính",
			"- [Đặt bánh trước](https://thevagabondpatisserie.com/dat-truoc)"):
		dung("llms.txt có: " + x[:60], x in t)
	dung("cửa hàng ẩn không lên; hết mùa thì không có mục mùa", "Đường Ẩn" not in t and "In season" not in llms_web.llms_txt(ND, TON, {"co": 0}, BAY))
	hooks = (GOC / "vagabond/hooks.py").read_text()
	dung("luật /llms.txt đứng trước luật tệp khoá IndexNow", 0 < hooks.index('{"from_route": "/llms.txt", "to_route": "vgb-llms.txt"}') < hooks.index('{"from_route": "/<vgb_khoa>.txt"'))
	dung("tệp và trang llms", (GOC / "vagabond/www/vgb-llms.txt").read_text() == "{{ noi_dung }}" and "llms_web.llms_txt(" in (GOC / "vagabond/www/vgb_llms.py").read_text())
	la("bánh Mini mang đường dẫn chữ từ tên", gm.duong_tu_ten("Bánh Mini Classic Panettone, 250 gr/bánh"), "mini-classic-panettone")
