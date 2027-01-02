# -*- coding: utf-8 -*-
"""v715 (anh Việt 04/12/2026): in sẵn nội dung các màn còn lại của trang đặt bánh (Có sẵn hôm
nay, Đặt bánh trước, chi tiết bánh theo mùa, Ưu đãi, Tuyển dụng, Bánh sỉ) cho máy tìm kiếm và
trợ lý AI; H1, title, description riêng từng trang.

Ca chốt:
  - nội dung in sẵn là ĐÚNG nội dung khách thấy: cùng nguồn dữ liệu, cùng phép tính, cùng khoá
    nhãn, câu mặc định, lớp CSS với mã trang (đối chiếu thẳng mã nguồn trang);
  - tự đổi theo dữ liệu (tồn bánh, Mùa vụ, ưu đãi, vị trí tuyển, chữ Biên tập web);
  - công tắc riêng ở Cài đặt, mặc định tắt;
  - mỗi trang đúng một H1; title, description riêng, mô tả 70 tới 160 ký tự, Marketing sửa được.
"""
import datetime
import json
import re
import types
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import in_san_web as s  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402
from vagabond import noi_dung_web, ten_mien, web_vue  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
WEB = GOC / "vagabond/public/web_vue"
BAY = datetime.datetime(2026, 12, 4, 10, 0)  # thứ 6
TON = {"banh": {"GIA139": 4, "GIA140": 12, "GIA900": 2}, "chi_hien": 1,
	"nhom": [{"ten": "candle", "anh": "/files/candle.jpg", "sizes": [{"cm": 12, "ma": "GIA139", "gia": 650000}, {"cm": 16, "ma": "GIA140", "gia": 880000}]},
		{"ten": "Bánh Mới <Thử>", "anh": "", "sizes": [{"cm": 0, "ma": "GIA900", "gia": 300000}]}],
	"dat_truoc": {"nhom": [
		{"ten": "CANDLE", "sizes": [{"cm": 12, "ma": "GIA139", "gia": 650000, "con": 6, "con_mai": 0, "con_xa": 6}, {"cm": 16, "ma": "GIA140", "gia": 880000, "con": 3, "con_mai": 3, "con_xa": 0}]},
		{"ten": "Kankin", "sizes": [{"cm": 16, "ma": "GIA123", "gia": 910000, "con": 15, "con_mai": 15, "con_xa": 15}]},
		{"ten": "Bánh Mẻ", "sizes": [{"cm": 18, "ma": "GIA777", "gia": 990000, "con": 5,
			"refill": {"chi_refill": 1, "con": 5, "ds": [{"tu": "2026-12-09", "den": "2026-12-10", "con": 4}]}}]}]},
	"dac_biet": []}
ND = {"nhan": {}, "san_pham": {}, "lien_he": None, "khoi": [
	{"id": "td-today", "loai": "tieu_de_muc", "vi_tri": "today", "hien": True, "tieu_de": "Bánh sinh nhật\nhôm nay"},
	{"id": "ud1", "loai": "uu_dai", "hien": True, "nguon": "erp", "tieu_de": "Giảm 10% <thử>", "nhom": "Mã giảm giá", "ma_uu_dai": "THU10",
		"anh": "/files/ud.jpg", "bat_dau": "2026-11-27", "ket_thuc": "2026-12-07", "dieu_kien": "Giảm 10%\nNhập mã ở bước thanh toán."},
	{"id": "ud2", "loai": "uu_dai", "hien": True, "tieu_de": "Trà chiều", "nhan": "Tại quầy", "ma_uu_dai": "TRA2", "bat_dau": "2026-12-06", "ket_thuc": "2026-12-24", "dieu_kien": "Thứ 7"},
	{"id": "ud3", "loai": "uu_dai", "hien": True, "tieu_de": "Đã hết hạn", "ket_thuc": "2026-12-03"},
	{"id": "ud4", "loai": "uu_dai", "hien": False, "tieu_de": "Đang ẩn"},
	{"id": "vt1", "loai": "tuyen_dung", "hien": True, "ma": "VT-THU-1", "tieu_de": "Thợ bánh (thử)", "nhom": "Bếp", "tuyen_gap": 1, "noi_lam": "Bếp trung tâm",
		"hinh_thuc": "Toàn thời gian", "luong_gon": "9 - 12 triệu", "anh_the": "/files/vt.jpg"},
	{"id": "vt2", "loai": "tuyen_dung", "hien": True, "tieu_de": "Cộng tác viên (thử)", "noi_dung": "Soạn tay.", "yeu_cau": "Chăm chỉ\nĐúng giờ", "email": "tuyendung@example.com"},
	{"id": "hd1", "loai": "hoi_dap", "vi_tri": "cuoi_trang", "hien": True, "tieu_de": "Hỏi?", "noi_dung": "Đáp."}]}
MUA = {"co": 1, "ten_mua": "Giáng sinh 2026", "den_ngay": "2026-12-31", "luat": {"panettone": {"truoc": 3, "thu": [2, 4, 6]}, "buche": {"truoc": 2, "thu": None}},
	"nhom": [{"khoa": "classic-panettone", "ten": "Classic Panettone", "gop": 1, "loai": "panettone", "anh": "/files/a.jpg", "anhs": ["/files/a1.jpg"], "het": 0, "gia_tu": 320000,
		"mo_ta": "Panettone ủ men tự nhiên.", "tang": ["Men tự nhiên", " ", "Bơ lạt"], "di_ung": "Gluten, sữa, trứng.", "bao_quan": "Nơi khô mát.",
		"sizes": [{"ma": "GIA001", "nhan": "Bánh lớn 680gr", "gia": 680000, "con": 30, "het": 0}, {"ma": "GIA002", "nhan": "Bánh Mini 250gr", "gia": 320000, "con": 0, "het": 1}]},
		{"khoa": "GIA003", "ten": "Bûche Thử", "gop": 0, "loai": "buche", "anh": "/files/b.jpg", "het": 0, "gia_tu": 990000, "tang": ["Chocolate"],
			"sizes": [{"ma": "GIA003", "nhan": "", "gia": 990000, "con": 4, "het": 0}]}]}


def _moi(h):
	m = re.search(r'<script type="application/json" id="vgb-in-san">(.*)</script>$', h)
	return json.loads(m.group(1)) if m else None


def _than(h):
	return h.split("<script")[0]


@ca("v715 danh mục bánh: gom danh sách máy chủ vào danh mục nền y như trang (thứ tự, tên, giá, ảnh, chỉ hiện bánh được bật)")
def _danh_muc():
	dm = s.danh_muc(TON)
	la("chỉ còn bánh máy chủ trả, theo thứ tự danh mục nền rồi tới bánh mới", [c["k"] for c in dm["cakes"]], ["CANDLE", "Kankin", "Bánh Mới <Thử>", "Bánh Mẻ"])
	c = dm["cakes"][0]
	la("khớp tên không kể hoa thường: mã và giá theo máy chủ, cỡ máy chủ không trả giữ mã nền", [(z["cm"], z["id"], z["p"]) for z in c["sizes"]],
		[(12, "GIA139", 650000), (16, "GIA140", 880000), (18, "BAWC00141", 1100000)])
	la("ảnh máy chủ thắng ảnh nền", c["img"], "/files/candle.jpg")
	la("bảng số", (dm["hom_nay"], dm["truoc"], dm["mai"], dm["xa"], sorted(dm["rf"]), dm["co_truoc"]),
		({"GIA139": 4, "GIA140": 12, "GIA900": 2}, {"GIA139": 6, "GIA140": 3, "GIA123": 15, "GIA777": 5},
			{"GIA139": 0, "GIA140": 3, "GIA123": 15}, {"GIA139": 6, "GIA140": 0, "GIA123": 15}, ["GIA777"], True))
	la("không bật chỉ hiện: giữ cả danh mục nền", len(s.danh_muc(dict(TON, chi_hien=0))["cakes"]), len(s.BANH_GOC) + 2)
	la("chưa có phiếu: danh mục rỗng khi chỉ hiện", s.danh_muc({"chi_hien": 1})["cakes"], [])
	la("đường link bánh", [s.slug(x) for x in ("Phi Tử Tiếu", "Tira-Missing-U 3.0", "  BOHOL Cheesecake ")], ["phi-tu-tieu", "tira-missing-u-3-0", "bohol-cheesecake"])


@ca("v715 Có sẵn hôm nay: dòng trạng thái, ghi chú bếp, thẻ bánh có tên, giá, cỡ còn, ảnh, link; hết bánh thì có câu báo")
def _hom_nay():
	h = s.html_hom_nay(TON, ND, BAY)
	t = _than(h)
	la("đúng một H1, lấy tiêu đề Marketing đặt", re.findall(r"<h1[^>]*>(.*?)</h1>", t, re.S), ['<span data-vgb-tieu-de="today" data-khoi="td-today">Bánh sinh nhật\nhôm nay</span><em id="bigDate"></em>'])
	dung("dòng trạng thái: tổng bánh, khung sớm nhất sau 4 tiếng, giờ cập nhật", '<span class="dtt-phan"><b>18</b> bánh có sẵn ·</span> <span class="dtt-phan">nhận từ <b>14h - 16h</b> ·</span> ' in t and '<span id="synced">cập nhật 10:00</span>' in t)
	dung("ghi chú bếp", "Bếp cần khoảng <b>4</b> tiếng để chuẩn bị và đóng gói, nên hôm nay nhận được từ khung <b>14h - 16h</b> trở đi." in t)
	la("thẻ bánh là link tới trang bánh", re.findall(r'<a class="card" href="([^"]*)"', t), ["/banh/candle", "/banh/banh-moi-thu"])
	la("tên", re.findall(r'<div class="c-name[^"]*">(.*?)</div>', t), ["CANDLE", "Bánh Mới &lt;Thử&gt;"])
	la("tên có dấu tiếng Việt mang lớp vi", re.findall(r'<div class="(c-name[^"]*)">', t), ["c-name", "c-name vi"])
	la("giá: nhiều cỡ khác giá thì ghi từ", re.findall(r'<div class="c-price"><b>(.*?)</b>', t), ["từ 650.000 đ", "300.000 đ"])
	la("cỡ còn", re.findall(r'<i class="sz has">(.*?)</i>', t), ["12cm · Chỉ còn 4 bánh", "16cm · Còn hàng", "1 cỡ · Chỉ còn 2 bánh"])
	la("ảnh: có tên bánh; bánh chưa có ảnh dùng ảnh nền của trang", re.findall(r'<img src="([^"]*)" alt="([^"]*)">', t.split('id="grid-today"')[1]),
		[("/files/candle.jpg", "CANDLE"), (s.ANH_NEN, "Bánh Mới &lt;Thử&gt;")])
	dung("lưới hiện, câu hết bánh ẩn", '<div class="grid" id="grid-today">' in t and 'id="empty-today" style="display:none"' in t)
	het = _than(s.html_hom_nay(dict(TON, banh={}), ND, datetime.datetime(2026, 12, 4, 21, 0)))
	dung("hết bánh, hết khung giờ: câu báo hiện, lưới ẩn, có link sang đặt trước", 'id="grid-today" style="display:none"' in het and 'id="empty-today" style="display:block"' in het
		and "Hôm nay đã hết bánh" in het and '<a class="btn" href="/dat-truoc">' in het and "hôm nay đã hết khung giờ nhận ·</span> " in het
		and "Hôm nay đã hết khung giờ nhận. Quý khách vui lòng chọn ngày mai." in het)
	m = _moi(h)
	la("dữ liệu mồi: đúng tồn vừa in, giờ cập nhật, khối tiêu đề của màn", (m["ton"], m["gio_ton"], [k["id"] for k in m["khoi"]]), (TON, "10:00", ["td-today"]))
	nd = dict(ND, nhan={"cau_co_san": "Còn {so} chiếc", "dat_banh_9360a53fc": "01 / Hôm nay"}, san_pham={"GIA139": {"ten": "Nến", "theo_mua": "Mới"}})
	t2 = s.html_hom_nay(TON, nd, BAY)
	dung("chữ Marketing sửa thắng: nhãn, câu trạng thái, tên bánh, nhãn theo mùa", "Còn <b>18</b> chiếc ·</span> " in t2 and "<span>Hôm nay</span>" in t2 and "01 / Hôm nay</span>" not in t2
		and '<div class="c-name">Nến</div>' in t2 and '<i class="tagline">Mới</i>' in t2)
	la("mồi mang đúng các nhãn đã dùng và chữ của bánh trên màn", (_moi(t2)["nhan"], _moi(t2)["san_pham"]),
		({"cau_co_san": "Còn {so} chiếc", "dat_banh_9360a53fc": "01 / Hôm nay"}, {"GIA139": {"ten": "Nến", "theo_mua": "Mới"}}))


@ca("v715 Đặt bánh trước: ngày trên lịch, khung giờ, câu thời gian đặt trước, thẻ bánh theo số của đúng ngày đang chọn")
def _dat_truoc():
	dm = s.danh_muc(TON)
	lich = s.lich_dat_truoc(dm, BAY)
	la("lịch: ngày mai, ngày kia, ngày thứ ba (còn BTP) và ngày của mẻ; mặc định chọn ngày kia, khung 13h", lich, {"ngay": [1, 2, 3, 5, 6], "chon": 2, "khung": 6})
	dm2 = s.danh_muc(dict(TON, dat_truoc={"nhom": [{"ten": "Kankin", "sizes": [{"cm": 16, "ma": "GIA123", "gia": 910000, "con": 5, "con_mai": 5, "con_xa": 0}]}]}))
	la("ngày kia không nhận: lịch chỉ còn ngày mai và tự chọn ngày mai", s.lich_dat_truoc(dm2, BAY), {"ngay": [1], "chon": 1, "khung": 6})
	t = _than(s.html_dat_truoc(TON, ND, BAY))
	la("đúng một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", t), ['<span data-vgb-tieu-de="order">Đặt<br>bánh trước</span>'])
	la("các ngày", re.findall(r'<button class="(day[^"]*)" type="button"><span>(.*?)</span><b>(.*?)</b>', t),
		[("day", "Ngày mai", "05/12"), ("day on best", "Chủ nhật", "06/12"), ("day best", "Thứ 2", "07/12"), ("day best", "Thứ 4", "09/12"), ("day best", "Thứ 5", "10/12")])
	la("14 khung giờ, ngày kia nhận mọi khung, chưa khung nào sáng vì khách chưa chọn (v1171)", (len(re.findall(r'<button class="slot', t)), re.findall(r'<button class="slot on" type="button">(.*?)<', t),
		t.count("disabled")), (14, [], 0))
	dung("câu ngày nhận và thời gian đặt trước", "Nhận bánh <b>Chủ nhật 06/12</b>. <b>Vui lòng chọn khung giờ còn nhận</b>. Đặt trước từ 2 ngày là <b>tốt nhất</b>, bếp chủ động" in t)
	la("thẻ bánh", re.findall(r'<a class="card" href="([^"]*)"', t), ["/banh/candle", "/banh/kankin", "/banh/banh-me"])
	la("giá từ cỡ nhỏ nhất còn nhận", re.findall(r'<div class="c-price"><b>(.*?)</b>', t), ["từ 650.000 đ", "từ 910.000 đ", "từ 990.000 đ"])
	la("cỡ theo số của ngày kia: 16cm hết ngày đó thì ghi rõ và mờ", re.findall(r'<i class="(sz[^"]*)">(.*?)</i>', t),
		[("sz has", "12cm · Chỉ còn 6 bánh"), ("sz", "16cm · hết ngày 06/12"), ("sz has", "16cm · Còn hàng"), ("sz has", "18cm · Chỉ còn 5 bánh")])
	t1 = _than(s.html_dat_truoc(dm2 and dict(TON, dat_truoc={"nhom": [{"ten": "Kankin", "sizes": [{"cm": 16, "ma": "GIA123", "gia": 910000, "con": 5, "con_mai": 5, "con_xa": 0}]}]}), ND, BAY))
	dung("chọn ngày mai: khung trước 13h khoá, câu ngày mai", t1.count('class="slot off" type="button" disabled aria-disabled="true"') == 6
		and "Đơn cho ngày mai chỉ nhận <b>từ 13h trở đi</b>, vì bếp cần thời gian chuẩn bị nguyên liệu." in t1)
	rong = _than(s.html_dat_truoc({"chi_hien": 1}, ND, BAY))
	dung("chưa có bánh nhận đặt: câu bếp đang cập nhật", "Danh mục đặt trước đang được bếp cập nhật" in rong and '<a class="card"' not in rong)
	la("mẻ refill: số của đúng đợt chứa ngày nhận", [s._so_dat_truoc(dm, "GIA777", i, BAY) for i in (2, 5)], [5, 4])
	dot = s.danh_muc(dict(TON, dac_biet=[{"ten": "Kankin", "sizes": [{"cm": 16, "ma": "GIA123", "gia": 910000}]}]))
	la("món của đợt Đặc biệt tuần này không theo số đặt trước: thẻ chỉ ghi cỡ", (s._so_dat_truoc(dot, "GIA123", 2, BAY),
		[c for c in s.the_banh(next(x for x in dot["cakes"] if x["k"] == "Kankin"), False, dot, ND, s._chu(ND), 2, BAY)["chips"]]), (None, [{"chu": "16cm", "co": True}]))


@ca("v715 Ưu đãi, Tuyển dụng: chỉ thẻ đang hiện và còn hạn; đủ tên, thời gian, mức giảm, lương, link; chữ không thành HTML")
def _chuyen_muc():
	t = _than(s.html_chuyen_muc("uu_dai", ND, BAY))
	la("đúng một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", t), ["Ưu đãi"])
	la("bỏ thẻ hết hạn và thẻ ẩn; link tới trang từng ưu đãi", re.findall(r'<a class="td-the ud-the" href="([^"]*)"', t), ["/uu-dai/ud1", "/uu-dai/ud2"])
	la("tên", re.findall(r"<h2>(.*?)</h2>", t), ["Giảm 10% &lt;thử&gt;", "Trà chiều"])
	la("thời gian", re.findall(r'<p class="td-meta">(.*?)</p>', t), ["27/11/2026 - 07/12/2026", "06/12/2026 - 24/12/2026"])
	la("mức giảm của thẻ ERP là dòng đầu điều kiện; thẻ soạn tay ghi mã", re.findall(r'<span class="td-luong ud-muc">(.*?)</span>', t), ["Giảm 10%", "Mã ưu đãi TRA2"])
	la("nhãn hạn: còn 3 ngày, sắp diễn ra", re.findall(r'<span class="td-gap">(.*?)</span>', t), ["Còn 3 ngày", "Sắp diễn ra"])
	la("nhóm thành chip lọc, Tất cả đang chọn", re.findall(r'<button aria-pressed="(\w+)" type="button">(.*?)</button>', t), [("true", "Tất cả"), ("false", "Mã giảm giá")])
	dung("thẻ chưa có ảnh: nền hiện nhãn", '<span class="ud-nen-chu" aria-hidden="true">Tại quầy</span>' in t and '<img src="/files/ud.jpg"' in t)
	m = _moi(s.html_chuyen_muc("uu_dai", ND, BAY))
	la("mồi: đủ thẻ ưu đãi (kể cả thẻ Vue sẽ tự lọc), báo đã đủ để vẽ ngay", ([k["id"] for k in m["khoi"]], m["du"]), (["ud1", "ud2", "ud3", "ud4"], 1))
	rong = _than(s.html_chuyen_muc("uu_dai", dict(ND, khoi=[]), BAY))
	dung("không có ưu đãi: câu báo, vẫn có H1", "Chưa có ưu đãi trong nhóm này." in rong and "<h1" in rong)
	v = _than(s.html_chuyen_muc("tuyen_dung", ND, BAY))
	la("tuyển dụng: một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", v), ["Tuyển dụng"])
	dung("thẻ vị trí từ app: link, bộ phận, Tuyển gấp, nơi làm, lương", 'href="/tuyen-dung/VT-THU-1"' in v and '<span class="td-bp">Bếp</span><span class="td-gap">Tuyển gấp</span>' in v
		and '<p class="td-meta">Bếp trung tâm · Toàn thời gian</p>' in v and '<span class="td-luong">9 - 12 triệu</span>' in v)
	dung("thẻ soạn tay: nội dung, yêu cầu, nút gửi thư", '<article class="cm-the cm-tuyen_dung" data-khoi="vt2">' in v and "<li>Chăm chỉ</li><li>Đúng giờ</li>" in v
		and 'href="mailto:tuyendung@example.com?subject=' in v and "Đến khi đủ người" in v)


@ca("v715 chi tiết bánh theo mùa: tên, mô tả, nguyên liệu, dị ứng, bảo quản, size và giá, lịch nhận, tên là link sang /mon")
def _mua_chi_tiet():
	h = s.html_mua_chi_tiet(MUA, ND, "classic-panettone", BAY, "/mon/classic-panettone")
	t = _than(h)
	dung("bảng chi tiết đang mở trên màn In season", '<section class="sheet mua open" id="sheetMua"' in t and '<main id="season">' in t)
	la("đúng một H1, là tên bánh và là link sang trang /mon", re.findall(r"<h1[^>]*>(.*?)</h1>", t), ['<a href="/mon/classic-panettone" style="color:inherit;text-decoration:none">Classic Panettone</a>'])
	css = (GOC / "vagabond/public/web_order/nen.css").read_text() + (WEB / "banh/banh.css").read_text() + (WEB / "banh/thao-tac.css").read_text()
	kieu = dict(x.split(":", 1) for x in re.search(r'<h1 id="sm-name" style="([^"]*)">', t).group(1).split(";"))
	dung("ba luật CSS của thẻ h2 mà Vue dùng còn nguyên", ".s-head h2{margin:0;font-family:'Vagabond Sans',var(--sans);font-size:clamp(40px,11vw,88px);line-height:.94;letter-spacing:.02em;"
		"text-transform:uppercase;font-weight:400;color:var(--cyan)}" in css and "html body .sheet .s-head h2{font-family:'Vagabond Sans',var(--sans);font-size:clamp(34px,4vw,54px);line-height:1.15;margin:0}" in css
		and ".sheet.mua .s-head h2{color:var(--cyan)}" in css)
	la("kiểu chữ tên bánh in sẵn là kết quả gộp của ba luật đó", kieu, {"margin": "0", "font-family": "'Vagabond Sans',var(--sans)", "font-size": "clamp(34px,4vw,54px)", "line-height": "1.15",
		"letter-spacing": ".02em", "text-transform": "uppercase", "font-weight": "400", "color": "var(--cyan)"})
	dung("tên mùa phía sau không còn là H1", '<div class="h1" id="muaTen">Giáng sinh 2026</div>' in t)
	dung("ảnh đầu của bộ ảnh, có tên bánh", '<img id="sm-img" src="/files/a1.jpg" alt="Classic Panettone">' in t)
	dung("tình trạng", '<div class="avail">Giáng sinh 2026 · Còn hàng</div>' in t)
	dung("mô tả, dị ứng, bảo quản", '<div class="desc" id="sm-desc">Panettone ủ men tự nhiên.</div>' in t and "<p>Gluten, sữa, trứng.</p>" in t and "<p>Nơi khô mát.</p>" in t)
	la("nguyên liệu, bỏ dòng trống", re.findall(r'<span class="i">(\d+)</span><div><b>(.*?)</b>', t), [("01", "Men tự nhiên"), ("02", "Bơ lạt")])
	dung("Panettone ghi Nguyên liệu chính", "Nguyên liệu <em>chính</em>" in t)
	la("các size và giá; size hết thì khoá", re.findall(r'<button class="(size[^"]*)" type="button"( disabled)? data-ma="(\w+)"><b>(.*?)</b><span>(.*?)</span><em>(.*?)</em>', t),
		[("size on", "", "GIA001", "680.000 đ", "Bánh lớn 680gr", "Còn hàng"), ("size", " disabled", "GIA002", "320.000 đ", "Bánh Mini 250gr", "Tạm hết")])
	dung("lịch nhận và đặt trước bao lâu", "Lịch nhận bánh: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày.</span>" in t)
	b = _than(s.html_mua_chi_tiet(MUA, dict(ND, san_pham={"GIA003": {"kich_thuoc": "20 x 9 cm", "khau_phan": "6 - 8 người"}}), "GIA003", BAY))
	dung("bánh một size: giá, ô size, Tầng hương lớp vị; không có link /mon thì tên là chữ thường", '<b style="font-weight:400">990.000 đ</b>' in b
		and "<b>20 x 9 cm</b><span>6 - 8 người</span>" in b and "Tầng hương <em>lớp vị</em>" in b and re.search(r'<h1 id="sm-name" style="[^"]*">Bûche Thử</h1>', b) is not None)
	la("mở bằng mã size: chọn đúng size đó", re.findall(r'<button class="size on"[^>]*data-ma="(\w+)"', _than(s.html_mua_chi_tiet(MUA, ND, "GIA002", BAY))), ["GIA002"])
	la("không tìm ra bánh hoặc không có mùa: không in gì", [s.html_mua_chi_tiet(MUA, ND, "khong-co", BAY), s.html_mua_chi_tiet({"co": 0}, ND, "GIA003", BAY)], ["", ""])
	la("mồi mang mùa vụ", _moi(h)["mua"], MUA)


@ca("v715 Bánh sỉ: giới thiệu, vì sao chọn, form đăng ký hợp tác; không có giá; chọn màn theo đường dẫn")
def _banh_si_va_duong():
	t = _than(s.html_banh_si(ND))
	# v769 (#704): H1 là dòng croissant Échiré; ba bước (3 li) đứng trước bốn lý do (4 li).
	la("đúng một H1", re.findall(r"<h1[^>]*>(.*?)</h1>", t), ["Croissant bơ Échiré cho quán cà phê"])
	dung("bốn lý do và form đăng ký (v722 phương án H, v769)", t[:t.index('<footer')].count("<li>") == 7 and '<form class="si-dk" id="siDangKy">' in t and 'name="si_dk_ten_quan"' in t and "Gửi đăng ký" in t
		and "Đăng ký thử bánh" in t and "Nhận bảng giá" in t and "Đã có tài khoản" in t and "Cần hỏi thêm?" in t and "tel:" not in t and "0931" not in t)
	dung("không có giá", " đ<" not in t and "000" not in t.replace("0931 224 334", "").replace("0931224334", ""))
	la("mồi báo đây là màn công khai của trang sỉ", _moi(s.html_banh_si(ND))["si"], 1)
	nguon = {"ton": lambda: TON, "mua": lambda: MUA, "nd": lambda: ND}
	dau = {d: re.findall(r'<(?:main|section) [^>]*id="(\w+)"', s.html_trang(d, nguon, BAY, lambda k: "/mon/" + k))[:2]
		for d in ("/", "/banh", "/dat-truoc", "/in-season", "/in-season/GIA003", "/uu-dai", "/tuyen-dung", "/banh-si")}
	la("mỗi đường dẫn một màn", dau, {"/": ["today"], "/banh": ["today"], "/dat-truoc": ["order"], "/in-season": ["season"], "/in-season/GIA003": ["season", "sheetMua"],
		"/uu-dai": ["uu_dai"], "/tuyen-dung": ["tuyen_dung"], "/banh-si": ["siNgoai", "siMoDau"]})  # v769: phần mở đầu croissant đứng trước thẻ đăng ký
	# v728: trang một ưu đãi, một vị trí tuyển, một bánh đã in sẵn (ca thu_in_san_728); đường không có thẻ đang hiện vẫn rỗng.
	la("màn khác không in sẵn", [s.html_trang(d, nguon, BAY) for d in ("/in-store", "/gio-hang", "/uu-dai/khong-co", "/tuyen-dung/KHONG-CO", "/banh/khong-co", "/in-season/a/b")], [""] * 6)
	la("công tắc: /in-season dùng ô v714, các màn còn lại dùng ô mới", [s.cong_tac_cua(d) for d in ("/in-season", "/", "/dat-truoc", "/in-season/GIA003", "/uu-dai", "/banh-si")],
		["web_in_san", "web_in_san_khac", "web_in_san_khac", "web_in_san_khac", "web_in_san_khac", "web_in_san_khac"])
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_settings/vagabond_settings.json").read_text())
	f = {x["fieldname"]: x for x in dt["fields"]}["web_in_san_khac"]
	la("công tắc mới ở Cài đặt, mặc định tắt", (f["fieldtype"], f["default"], f["label"]), ("Check", "0", "In sẵn nội dung các trang đặt bánh khác"))
	dung("không có site: coi như tắt, không ngã", all(s.trang(d) == "" for d in ("/", "/dat-truoc", "/uu-dai", "/banh-si")))


@ca("v715 cùng chữ với trang: hằng, danh mục nền, khoá nhãn, câu mặc định, lớp CSS của bản in sẵn có trong mã trang")
def _khop_trang():
	dl = (WEB / "banh/du-lieu.js").read_text()
	goc = dl[dl.index("export function cakesGoc()"):dl.index("/* Đồ kèm theo mỗi bánh")]
	js_banh = [(k, re.findall(r"\{cm: (\d+), p: (\d+), id: '(\w+)'", than)) for k, than in re.findall(r"\{k: '([^']+)',(.*?)(?=\n    \{k: |\n  \];)", goc, re.S)]
	la("danh mục nền trùng du-lieu.js (tên, thứ tự, cỡ, giá, mã)", [(c["k"], [(str(a), str(b), m) for a, b, m in c["sizes"]]) for c in s.BANH_GOC], js_banh)
	la("nhãn theo mùa của danh mục nền", [(c["k"], c["seasonal"]) for c in s.BANH_GOC if c.get("seasonal")], re.findall(r"\{k: '([^']+)', img: \w+, seasonal: '([^']+)'", goc))
	la("khung giờ trùng SLOTS", [(k["t"], str(k["tu"])) for k in s.KHUNG], re.findall(r"\{id: \d+, t: '([^']+)', from: (\d+)\}", dl))
	dung("giờ chuẩn bị, giờ nhận ngày mai", "prepHours: %d," % s.GIO_CHUAN_BI in dl and "tomorrowFrom: %d " % s.NGAY_MAI_TU in dl)
	la("câu mặc định của dòng trạng thái", s.NHAN_MAC_DINH, dict(re.findall(r"\n  (cau_\w+): '([^']*)'", dl)))
	kb = (WEB / "banh/kho-banh.js").read_text()
	dung("số ngày trên lịch, số ngày nhận đặt trước, ngày mặc định, khung mặc định", "SO_NGAY_RAIL = %d" % s.SO_NGAY_RAIL in kb and "SO_NGAY_DAT_TRUOC = %d" % s.SO_NGAY_DAT_TRUOC in kb
		and "lechMacDinh: %d" % s.LECH_MAC_DINH in kb and "pickedSlot: SLOTS.findIndex(s => s.from >= 13)" in kb)
	ndj = (WEB / "banh/noi-dung.js").read_text()
	la("loại khối vẽ riêng", list(s.LOAI_RIENG), re.findall(r"'(\w+)'", re.search(r"const LOAI_RIENG = \[(.*?)\]", ndj).group(1)))
	dung("ngưỡng gấp đoạn dài, câu khi chuyên mục rỗng", "GAP_TU = %d" % s.GAP_TU in ndj and all("%s: '%s'" % (k, v) in ndj for k, v in s.RONG_MUC.items()))
	si = (WEB / "si/kho-si.js").read_text()
	la("loại hình và sản lượng của form sỉ", [list(s.SI_LOAI_HINH), list(s.SI_LUONG)], [
		[tuple(x) for x in re.findall(r"\['(\w+)', '(\w+)', '([^']+)'\]", re.search(r"LOAI_HINH = \[(.*)\];", si).group(1))],
		[tuple(x) for x in re.findall(r"\['(\w+)', '(\w+)', '([^']+)'\]", re.search(r"LUONG = \[(.*)\];", si).group(1))]])
	py = (GOC / "vagabond/in_san_web.py").read_text()
	js = "".join(p.read_text() for p in sorted(WEB.rglob("*.js")) if p.name != "anh.js")
	cap = sorted(set(re.findall(r'\bt\("([a-z0-9_]+)", "([^"]*)"', py)))
	dung("đủ nhiều nhãn để phép so có nghĩa", len(cap) >= 90)
	la("khoá và câu mặc định trùng trang", [(k, m) for k, m in cap if not re.search(r"t\('%s', ?'%s'" % (re.escape(k), re.escape(m)), js)], [])
	khuon = "".join((WEB / p).read_text() for p in ("banh/mau.js", "banh/menu-muc.js", "banh/noi-dung.js", "banh/chan-trang.js", "si/app.js"))
	nguon = {"ton": lambda: TON, "mua": lambda: MUA, "nd": lambda: dict(ND, khoi=ND["khoi"] + [
		{"id": "bn", "loai": "banner", "vi_tri": "dau_trang", "hien": True, "anh": "/files/bn.jpg", "anh_dt": "/files/bn-dt.jpg", "lien_ket": "/uu-dai"},
		{"id": "tb", "loai": "thong_bao", "vi_tri": "today", "hien": True, "nhan": "n", "tieu_de": "t", "noi_dung": "d", "anh": "/files/tb.jpg", "nut": "Xem", "lien_ket": "/dat-truoc"},
		{"id": "hd2", "loai": "hoi_dap", "vi_tri": "order", "hien": True, "tieu_de": "h", "noi_dung": "d"}])}
	lop = set()
	for d in ("/", "/dat-truoc", "/in-season", "/in-season/classic-panettone", "/in-season/GIA003", "/uu-dai", "/tuyen-dung", "/banh-si"):
		lop |= set(x for c in re.findall(r'class="([^"%]+)', _than(s.html_trang(d, nguon, BAY, lambda k: "/mon/" + k))) for x in c.split())
	dung("đủ nhiều lớp để phép so có nghĩa", len(lop) >= 110)
	# Ba lớp trang ghép lúc chạy ('web-' + loại khối, 'cm-' + loại thẻ, {open: ...}) nên không có nguyên chữ trong khuôn.
	# v728: chân trang ghép lớp của từng cột bằng 'ctr-' + tên mục (chan-trang.js muc).
	GHEP = ("web-thong_bao", "cm-tuyen_dung", "open", "ctr-cua-hang", "ctr-lien-he", "ctr-mua", "ctr-chinh-sach", "mo")
	dung("khuôn có đúng ba chỗ ghép lớp đó", "'web-khoi web-' + k.loai" in khuon and "'cm-the cm-' + loai" in khuon and 'id="sheetMua" :class="{open: S.trang===\'mua\'}"' in khuon)
	la("lớp CSS đều có trong khuôn của trang", sorted(x for x in lop if not re.search(r"[\"' .]%s[\"' :,]" % re.escape(x), khuon) and x not in GHEP), [])
	dung("khối Marketing ở đầu trang và ở màn được in: banner, thông báo, hỏi đáp", all(x in _than(s.html_trang(d, nguon, BAY)) for d, x in (
		("/", '<a class="web-banner" data-khoi="bn" data-banner="dau_trang" href="/uu-dai"><picture><source media="(max-width: 640px)" srcset="/files/bn-dt.jpg">'),
		("/", '<section class="web-khoi web-thong_bao" data-khoi="tb"><img class="web-anh" src="/files/tb.jpg"'),
		("/dat-truoc", '<details class="web-khoi web-hoi-dap" data-khoi="hd2"><summary>h</summary>'))))
	la("link các mục là đường sạch của trang", [d for d, _k, _m in s.MUC if d != "/" and d.strip("/") not in ten_mien.DUONG_SPA], [])
	app = (WEB / "kho/chu.js").read_text() + kb + (WEB / "si/app.js").read_text()
	dung("trang nhận dữ liệu mồi: nhãn, khối, cờ đã đủ; áp tồn với giờ máy chủ in; trang sỉ mở thẳng màn công khai",
		"if (Array.isArray(moi.khoi)) ND.khoi = moi.khoi;" in app and "if (moi.du) ND.daTai = true;" in app
		and "function apTonMoi(m, gio) {" in app and "napTon, apTonMoi, napMua" in app and "if (moi && moi.si) { apMoi(moi); SI.man = 'ngoai';" in app)


def _seo(duong, nhan=None):
	gia = types.ModuleType("vagabond.noi_dung_web")
	gia.cong_khai = lambda: {"nhan": nhan or {}}
	gia.NHAN = noi_dung_web.NHAN
	cu = (web_vue.noi_dung_web, w.seo_trang_mua, s.trang)
	web_vue.noi_dung_web = gia
	w.seo_trang_mua = lambda: {"title": "Bánh mùa", "description": "Mô tả mùa", "h1": "H1 mùa"}
	s.trang = lambda d: ""
	try:
		return web_vue.seo_banh("thevagabondpatisserie.com", duong)
	finally:
		web_vue.noi_dung_web, w.seo_trang_mua, s.trang = cu


@ca("v715 title, description, H1 riêng từng trang; mô tả 70 tới 160 ký tự; Marketing sửa được ở sổ nhãn; mỗi trang một H1")
def _seo_trang():
	la("title", {d: _seo(d)["title"] for d in ("/", "/banh", "/dat-truoc", "/uu-dai", "/tuyen-dung", "/in-store", "/in-season")}, {
		"/": "The Vagabond Pâtisserie · Tiệm bánh ngọt thủ công tại Sài Gòn", "/banh": "The Vagabond Pâtisserie · Tiệm bánh ngọt thủ công tại Sài Gòn",
		"/dat-truoc": "Đặt bánh trước · The Vagabond Pâtisserie", "/uu-dai": "Ưu đãi · The Vagabond Pâtisserie", "/tuyen-dung": "Tuyển dụng · The Vagabond Pâtisserie",
		"/in-store": "Giao bánh tại The Vagabond · The Vagabond Pâtisserie", "/in-season": "Bánh mùa"})
	mt = {d: _seo(d)["description"] for d in ("/", "/dat-truoc", "/uu-dai", "/tuyen-dung")}
	dung("bốn trang bốn mô tả khác nhau, đúng mô tả trong sổ nhãn", len(set(mt.values())) == 4 and mt["/uu-dai"] == noi_dung_web.NHAN["seo_mt_uu_dai"]["mac_dinh"])
	la("H1 khi chưa in sẵn", {d: _seo(d)["h1"] for d in ("/", "/dat-truoc", "/uu-dai", "/tuyen-dung")}, {
		"/": "The Vagabond Pâtisserie, tiệm bánh ngọt thủ công tại Sài Gòn", "/dat-truoc": "Đặt bánh trước tại The Vagabond Pâtisserie",
		"/uu-dai": "Ưu đãi tại The Vagabond Pâtisserie", "/tuyen-dung": "Tuyển dụng tại The Vagabond Pâtisserie"})
	sua = _seo("/uu-dai", {"seo_td_uu_dai": " Ưu đãi tháng 12 · X ", "seo_mt_uu_dai": "Mô tả Marketing viết."})
	la("Marketing sửa ở sổ nhãn thì dùng chữ đó", (sua["title"], sua["description"]), ("Ưu đãi tháng 12 · X", "Mô tả Marketing viết."))
	la("ô để trống hoặc chỉ dấu cách thì về câu mặc định", _seo("/uu-dai", {"seo_td_uu_dai": "  "})["title"], "Ưu đãi · The Vagabond Pâtisserie")
	# v728: thêm các câu MẪU có chỗ điền {ten} cho trang chi tiết (ca thu_in_san_728); ở đây chỉ xét câu đủ của từng trang.
	ds = sorted(k for k in noi_dung_web.NHAN if k.startswith("seo_mt_") and "{" not in noi_dung_web.NHAN[k]["mac_dinh"])
	la("đủ mười một mô tả", ds, sorted("seo_mt_" + k for k in ("trang_chu", "hom_nay", "dat_truoc", "uu_dai", "tuyen_dung", "dat_ban", "thanh_vien", "ung_tuyen",
		"chinh_sach_bao_mat", "dieu_khoan", "giao_hang_doi_tra")))
	la("mô tả mặc định dài 70 tới 160 ký tự", [k for k in ds if not 70 <= len(noi_dung_web.NHAN[k]["mac_dinh"]) <= 160], [])
	la("title đều kết thúc hoặc mở đầu bằng tên tiệm", [k for k in noi_dung_web.NHAN if k.startswith("seo_td_") and "The Vagabond Pâtisserie" not in noi_dung_web.NHAN[k]["mac_dinh"]], [])
	seo = {k: v for k, v in noi_dung_web.NHAN.items() if k.startswith("seo_") and "{" not in v["mac_dinh"]}
	dung("mười sáu ô nằm chung nhóm Tiêu đề và mô tả trên Google ở Biên tập web; ô mô tả gõ được nhiều dòng", len(seo) == 16 and all(v.get("nhom") == "seo" for v in seo.values())
		and noi_dung_web._nhom_nhan().get("seo") == "Tiêu đề và mô tả trên Google" and all(bool(v.get("nhieu_dong")) == k.startswith("seo_mt_") for k, v in seo.items()))
	dung("tên ô nói rõ là chữ trên Google và của trang nào", all(v["ten"].startswith("Google: ") for v in seo.values()))
	dung("ba trang chính sách dùng đúng khoá của mình", all("seo_mt_" + k in noi_dung_web.NHAN for k in noi_dung_web.CHINH_SACH))
	www = GOC / "vagabond/www"
	for tep, mau in (("dat-ban.html", '<meta name="description" content="{{ nhan.seo_mt_dat_ban | e }}">'), ("thanh-vien.html", '<meta name="description" content="{{ seo_mo_ta | e }}">'),
			("ung-tuyen.html", '<meta name="description" content="{{ seo_mo_ta | e }}">'), ("chinh-sach.html", '<meta name="description" content="{{ seo_mo_ta | e }}">')):
		la(tep + " có đúng một thẻ mô tả", (www / tep).read_text().count(mau), 1)
	dung("ba tệp máy chủ nạp mô tả từ sổ nhãn", 'get("seo_mt_thanh_vien")' in (www / "thanh_vien.py").read_text() and 'get("seo_mt_ung_tuyen")' in (www / "ung_tuyen.py").read_text()
		and 'get("seo_mt_" + khoa)' in (www / "chinh_sach.py").read_text())
	for tep in ("thanh-vien.html", "ung-tuyen.html", "dat-ban.html"):
		la(tep + " còn đúng một H1", len(re.findall(r"<h1[ >]", (www / tep).read_text())), 1)
	dung("H1 của form ứng tuyển không còn rỗng; hạng thành viên và lời cảm ơn giữ nguyên lớp chữ", '<h1 class="ut-h1" id="buoc-ten">ỨNG TUYỂN</h1>' in (www / "ung-tuyen.html").read_text()
		and '<h2 class="ut-h1">CẢM ƠN BẠN</h2>' in (www / "ung-tuyen.html").read_text() and '<h2 id="hang" class="cl-hang"></h2>' in (www / "thanh-vien.html").read_text())
	for tep, may, d in (("thanh-vien.html", "thanh_vien.py", "/thanh-vien"), ("ung-tuyen.html", "ung_tuyen.py", "/ung-tuyen"), ("web_moi/banh-si.html", "web_moi/banh_si.py", "/banh-si")):
		h = (www / tep).read_text()
		dung(tep + ": Google được lập chỉ mục (bỏ noindex), có canonical về đúng một địa chỉ", "noindex" not in h and h.count('<link rel="canonical" href="{{ seo_url | e }}">') == 1
			and 'mien_cong_khai(cong_tac_mien_chinh()) + "%s"' % d in (www / may).read_text())
	from vagabond import so_do_web
	la("ba trang đó có trong sơ đồ trang", [d for d in ("/thanh-vien", "/ung-tuyen", "/banh-si") if d not in [x[0] for x in so_do_web.TRANG_CONG_KHAI]], [])
	si = (www / "web_moi/banh_si.py").read_text()
	dung("bánh sỉ: in sẵn hoặc một H1 cho máy đọc; khách sỉ đang đăng nhập thì không in màn công khai", (www / "web_moi/banh-si.html").read_text().count('<div id="app">{{ in_san or "" }}</div>') == 1
		and 'in_san_web.trang("/banh-si") or h1' in si and "if not frappe.request.cookies.get(COOKIE):" in si and "Bánh sỉ cho quán cà phê, khách sạn, nhà hàng</h1>" in si)
