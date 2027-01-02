"""v1369: màn hình phụ quay ra khách ở quầy, bill một bên, quảng cáo một bên (anh Việt 01/01/2027).

Phép soạn danh sách quảng cáo chạy thật ở đây. Đường từ màn bill, giỏ hàng tới trang khách nạp nguyên
app và nguyên trang, bấm nút thật: hanh_vi/man_khach_1367.cjs. Cột thật của ERPNext: kiem_that/thu_man_khach_1367.py.
"""
import datetime
import pathlib
import re
import subprocess

from vagabond import man_khach as m
from vagabond import noi_dung_web as nw
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = pathlib.Path(__file__).resolve().parents[3]
NAY = datetime.date(2027, 1, 1)


def _dong(**k):
	return type("Dong", (dict,), {"__getattr__": dict.get})(k)


def _mon(ten, lap, gia=100000, anh="/files/a.png", ban=1):
	return {"ten": ten, "lap": lap, "gia": gia, "anh": anh, "ban": ban}


@ca("Món mới: mới nhất đứng đầu, gom mọi cỡ và đá/nóng vào một trang, thêm cỡ cho bánh cũ không thành món mới")
def _():
	ds = m.tu_mon_moi([
		_mon("Bánh mẫu A", "2026-11-20 08:00:00"),
		_mon("Trà mẫu, đá / Iced", "2026-12-20", 60000), _mon("Trà mẫu, nóng / Hot", "2026-12-20", 55000),
		_mon("Bánh cũ size 16cm", "2025-01-01"), _mon("Bánh cũ size 20cm", "2026-12-30", 900000),
		_mon("Chưa có ảnh", "2026-12-30", anh=""), _mon("Chưa có giá", "2026-12-30", gia=0), _mon("Đã tắt", "2026-12-30", ban=0), _mon("Quá hạn", "2026-10-01"),
	], NAY)
	la("tên", [x["ten"] for x in ds], ["Trà mẫu", "Bánh mẫu A"])
	la("giá thấp nhất, ghi Từ", [(x["gia"], x["gia_tu"]) for x in ds], [(55000, 1), (100000, 0)])
	la("không quá năm trang", len(m.tu_mon_moi([_mon("Món %s" % i, "2026-12-30") for i in "abcdefgh"], NAY)), m.TOI_DA_MOI)


@ca("Đúng mép 60 ngày còn là món mới, hôm sau thì hết")
def _():
	moc = NAY - datetime.timedelta(days=m.MOI_TRONG)
	la("đúng mép", len(m.tu_mon_moi([_mon("X", str(moc))], NAY)), 1)
	la("quá một ngày", len(m.tu_mon_moi([_mon("X", str(moc - datetime.timedelta(days=1)))], NAY)), 0)


@ca("Bánh mùa: bỏ thẻ đã hết, có ngày nhận cuối; đủ ba hình vị thì thêm một trang các vị")
def _():
	vi = [{"ten": "Bánh vị %s" % i, "anh": "/files/v%s.jpg" % i} for i in range(3)]
	ds = m.tu_mua({"den_ngay": "2027-02-03", "ten_mua": "Mùa mẫu", "nhom": [
		{"ten": "Hộp mẫu", "anh": "/files/h.jpg", "gia_tu": 500000, "sizes": [{"gia": 500000}], "vi_hinh": vi},
		{"ten": "Hộp hết", "anh": "/files/x.jpg", "gia_tu": 1, "sizes": [], "het": 1}]})
	la("trang", [(x["loai"], x["ten"], x["gia"], x["den"]) for x in ds], [("mua", "Hộp mẫu", 500000, "2027-02-03"), ("vi", "Hộp mẫu", 500000, "2027-02-03")])
	la("câu ngày", ds[0]["mo_ta"], "Nhận bánh đến hết ngày 03/02/2027")
	la("một giá thì không ghi Từ", ds[0]["gia_tu"], 0)
	la("tên vị gọn", ds[1]["vi"][0]["ten"], "vị 0")
	la("không có mùa", m.tu_mua(None), [])


@ca("v1369 (Codex #1450): cỡ rẻ nhất đã hết thì giá trên màn khách là giá cỡ còn bán, chữ Từ theo đúng các cỡ đó, cả trang các vị")
def _():
	vi = [{"ten": "Vị %s" % i, "anh": "/files/v%s.jpg" % i} for i in range(3)]
	gia = lambda *co: [(x["loai"], x["gia"], x["gia_tu"]) for x in m.tu_mua({"nhom": [{"ten": "Hộp mẫu", "anh": "/files/h.jpg", "gia_tu": min(c[0] for c in co),
		"sizes": [{"gia": g, "het": h} for g, h in co], "vi_hinh": vi}]})]
	la("còn một cỡ", gia((800000, 0), (500000, 1)), [("mua", 800000, 0), ("vi", 800000, 0)])
	la("còn hai cỡ", gia((900000, 0), (800000, 0), (500000, 1)), [("mua", 800000, 1), ("vi", 800000, 1)])
	la("còn đủ", gia((800000, 0), (500000, 0)), [("mua", 500000, 1), ("vi", 500000, 1)])


@ca("Banner Marketing đứng đầu, rồi bánh mùa, món mới, ưu đãi; trùng ảnh chỉ một trang; thiếu thì thêm bánh đang bán cho đủ vòng")
def _():
	t = lambda loai, n: m.trang(loai, loai + str(n), "/files/%s%s.jpg" % (loai, n))
	ds = m.soan(banner=[t("hinh", 1)], mua=[t("mua", 1)], moi=[t("moi", 1), m.trang("moi", "Trùng", "/files/mua1.jpg")], uu_dai=[t("uu_dai", 1)], them=[t("banh", i) for i in range(9)])
	la("thứ tự", [x["ten"] for x in ds], ["hinh1", "mua1", "moi1", "uu_dai1"] + ["banh%s" % i for i in range(m.MUC_DU - 4)])
	la("đủ rồi thì không thêm", len(m.soan(moi=[t("moi", i) for i in range(20)], them=[t("banh", 1)])), m.TOI_DA)
	la("rỗng", m.soan(), [])



@ca("v1407: chỉ món quầy đang có mới lên: mã mới mà quầy không bán thì không, món đã hết thì không, giá theo điểm, hết ngày thì gỡ")
def _():
	from unittest.mock import patch

	kho = [_dong(item_code=c, item_name=t, creation="2026-12-20 08:00:00") for c, t in
		(("BAEN1", "Bánh mới còn"), ("BAEN2", "Bánh mới đã hết"), ("BAEN3", "Choux sự kiện, SET 3 cái"), ("NUTR1", "Trà mới, đá / Iced"))]
	quay = {"ma": "Q1", "mon": [{"ma": "BAEN1", "ten": "Bánh mới còn", "gia": 90000, "anh": "/files/1.jpg", "con": 5},
		{"ma": "BANU1", "ten": "Bánh cũ ít", "gia": 30000, "anh": "/files/2.jpg", "con": 3}, {"ma": "BANU2", "ten": "Bánh cũ nhiều", "gia": 40000, "anh": "/files/3.jpg", "con": 9},
		{"ma": "BANU3", "ten": "Bánh bán chạy, size 12cm", "gia": 50000, "anh": "/files/4.jpg", "con": 2}, {"ma": "BANU4", "ten": "Bánh bán chạy, size 16cm", "gia": 70000, "anh": "/files/5.jpg", "con": 2},
		{"ma": "BANU5", "ten": "Chưa có ảnh", "gia": 1000, "anh": "", "con": 9}],
		"do_uong": [{"ma": "NUTR1", "ten": "Trà mới, đá / Iced", "gia": 60000, "anh": "/files/6.jpg"}, {"ma": "NUTR2", "ten": "Trà ít gọi", "gia": 60000, "anh": "/files/7.jpg"}], "hot": ["BANU3", "BAEN1"]}
	with patch.object(m, "_ma_quay", lambda: kho):
		moi = m._mon_moi(quay, NAY)
		la("món mới", sorted((x["ten"], x["gia"], x["den"]) for x in moi), [("Bánh mới còn", 90000, "2027-01-01"), ("Trà mới", 60000, "2027-01-01")])
		la("không rõ quầy thì không đoán", m._mon_moi({}, NAY), [])
	la("đang có", [(x["ten"], x["gia"], x["gia_tu"], x["nhan"]) for x in m.tu_quay(quay, NAY)], [("Bánh bán chạy", 50000, 1, "Đang có tại quầy"), ("Bánh mới còn", 90000, 0, "Đang có tại quầy"),
		("Bánh cũ nhiều", 40000, 0, "Đang có tại quầy"), ("Bánh cũ ít", 30000, 0, "Đang có tại quầy")])
	la("món mới không lặp lại ở phần đang có", [x["ten"] for x in m.soan(moi=moi, them=m.tu_quay(quay, NAY))].count("Bánh mới còn"), 1)
	la("quầy trống", m.tu_quay({}, NAY), [])


@ca("v1407: đúng quầy đang đứng, không lấy nhầm quầy khác; không có mã điểm thì để trống")
def _():
	from unittest.mock import patch

	from vagabond import kiem_kho

	with patch.object(kiem_kho, "con_tren_quay_web", lambda: {"quay": [{"ma": "Q1", "mon": [1]}, {"ma": "Q2", "mon": [2]}]}):
		la("quầy hai", m._quay("q2").get("mon"), [2])
		la("thiếu, lạ", (m._quay(None), m._quay(""), m._quay("Q9")), ({}, {}, {}))


@ca("Ảnh trên màn khách chỉ nhận tệp công khai hoặc https, không nhận tệp riêng, không nhận mã chen vào")
def _():
	for xau in ("/private/files/a.png", "javascript:alert(1)", "http://x.vn/a.png", "//x.vn/a.png", '/files/a".png', "/files/<b>.png", "", None):
		la(repr(xau), m._anh(xau), "")
	la("tên tệp có dấu cách vẫn mở được", m._anh("/files/a b.png"), "/files/a%20b.png")


@ca("Một trang quảng cáo chỉ có tên, giá, ảnh, ngày: không mang mã hàng, tồn kho, giá vốn")
def _():
	la("ô được phép", sorted(m.trang("moi", "x", "/files/a.png")), ["anh", "den", "gia", "gia_tu", "loai", "mo_ta", "nhan", "ten", "vi"])


@ca("Ưu đãi chỉ lên khi đang bật và trong ngày; câu mô tả không bị cắt giữa chừng")
def _():
	k = {"loai": "uu_dai", "hien": True, "tieu_de": "Ưu đãi mẫu", "anh": "/files/u.jpg", "noi_dung": "Câu một. Câu hai."}
	doc = lambda **x: [y["mo_ta"] for y in m.tu_uu_dai([dict(k, **x)], nw.trang_thai_muc, NAY)]
	la("đang chạy", doc(), ["Câu một."])
	la("đã tắt", doc(hien=False), [])
	la("hết hạn", doc(ket_thuc="2026-12-31"), [])
	la("chưa tới ngày", doc(bat_dau="2027-01-02"), [])
	la("câu quá dài thì bỏ, không cắt", m.cau_dau("a " * 200), "")


@ca("Banner đặt ở Màn hình quầy: máy chủ nhận, không lẫn sang trang web và ngược lại")
def _():
	from vagabond.khung.kiem_thu.thu_banner_647 import _bn, _loi, _nd

	la("nhận chỗ", _loi(_nd(_bn(vi_tri="man_quay"))), "")
	dung("khối thường không đặt được", "chỉ dùng cho banner" in _loi(_nd({"id": "k1", "loai": "thong_bao", "vi_tri": "man_quay", "hien": True, "tieu_de": "x"})))
	nd = nw.chuan_hoa(_nd(_bn(id="q", vi_tri="man_quay", ket_thuc="2027-01-05"), _bn(id="w", vi_tri="dau_trang", anh="/files/w.png")))
	la("màn quầy", [(x["anh"], x["den"]) for x in m.banner_quay(nd, nw.banner_hien, NAY)], [("/files/banner-pc.png", "2027-01-05")])
	la("đầu trang", [x["anh"] for x in nw.banner_hien(nd, "dau_trang", "2027-01-01")], ["/files/w.png"])


@ca("Một nguồn hỏng thì ghi lại và các nguồn khác vẫn chạy")
def _():
	import frappe
	from unittest.mock import patch

	ghi = []
	with patch.object(frappe, "log_error", lambda **k: ghi.append(k["title"]), create=True), patch.object(frappe, "get_traceback", lambda: "", create=True):
		la("hỏng thành rỗng", m._an_toan("món mới", lambda: 1 / 0), [])
		la("trống thành rỗng", m._an_toan("x", lambda: None), [])
	la("có ghi lại", ghi, ["Màn hình khách: không đọc được món mới"])


@ca("Màn hình khách: nạp cả app và trang, mở bill của bàn, chọn Chuyển khoản, tiền về, chốt, rời màn, quảng cáo")
def _():
	r = subprocess.run(["node", str(pathlib.Path(__file__).parent / "gia_lap_trang.js"), "--man-khach"], capture_output=True, text=True, timeout=60)
	la("node %s" % r.stderr[-600:], (r.returncode, "man_khach_1367: đạt" in r.stdout), (0, True))


@ca("v1407: màn phụ không cảm ứng tự phủ kín nhờ cú chạm của thu ngân, tải lại app thì nhường tab ngay")
def _():
	r = subprocess.run(["node", str(pathlib.Path(__file__).parent / "gia_lap_trang.js"), "--man-khach-phu-kin"], capture_output=True, text=True, timeout=60)
	la("node %s" % r.stderr[-600:], (r.returncode, "man_khach_phu_kin_1407: đạt" in r.stdout), (0, True))


@ca("Trang màn hình khách: chữ gửi khách trang trọng, không còn Anh Chị")
def _():
	t = re.sub(r"/\*.*?\*/|<!--.*?-->", "", (GOC / "vagabond/www/man-hinh-khach.html").read_text(encoding="utf-8"), flags=re.S)
	dung("Quý khách", "Quý khách" in t and not re.search(r"anh\s*/?\s*chị", t, re.I))
