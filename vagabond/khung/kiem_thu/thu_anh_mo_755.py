# -*- coding: utf-8 -*-
"""v755 Bài đăng: ảnh đầu bài lên Instagram, Facebook bị mờ (Marketing báo 09/12/2026).

Đọc site: các bài bị mờ có ảnh đầu là tệp 511x768 px, ảnh sau 1008x1008 px. Instagram,
Threads, Facebook hiện ảnh rộng 1080 px nên ảnh đầu bị phóng to hơn hai lần. Mã cũ chỉ
nhắc ảnh nhỏ khi bài có Facebook, đo cạnh DÀI chứ không đo chiều rộng sau khi cắt, và
chỉ nhắc (bấm "đã đọc" là duyệt được). Ngoài ra ảnh đã là JPEG vẫn bị nén lại lần nữa.

Ca chốt:
  - chiều rộng sau khi cắt đúng khung kênh, ngưỡng theo kênh (ô Facebook theo bảng cỡ);
  - đúng bài thật (dữ liệu giả cùng cỡ): ảnh 1 chặn duyệt, nêu đủ kênh; ảnh 2-4 gom MỘT
    dòng nhắc; bài ảnh 1080x1350 không nhắc gì;
  - Story kiểm ảnh 9:16; kênh Zalo OA, Google Posts không kiểm;
  - ảnh không rõ cỡ không chặn;
  - mỗi ảnh cho kênh mang rong_ra, nguong, mo để màn gắn nhãn "Ảnh nhỏ, sẽ mờ";
  - ảnh JPEG không cần cắt, không xoay: gửi nguyên tệp; phải cắt thì nén 95, đủ màu.
"""

import datetime as dt
import io
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import bai_dang as x  # noqa: E402
from vagabond import mxh as m  # noqa: E402

BAY_GIO = dt.datetime(2026, 12, 9, 10, 0)


def _a(i, rong, cao):
	return {"ten": "a%d" % i, "url": "/files/a%d.jpg" % i, "rong": rong, "cao": cao, "khung": x.doc_khung(rong, cao)}


def _bai(anh, kenh=("fb", "ig", "th"), kieu=None):
	return {"kieu": kieu or x.KIEU_BAI, "kenh_chon": list(kenh), "anh": anh,
		"ban": {k: {"chu": "chữ", "tieu_de": "tiêu đề"} for k in ("fb", "ig", "th", "zl", "gg")}, "hen_luc": ""}


def _mo(kiem):
	return [(z["muc"], z["chu"]) for z in kiem if "mờ" in z["chu"] or "hơi nhỏ" in z["chu"]]


@ca("v755 chiều rộng sau khi cắt và ngưỡng theo kênh: 511x768 cắt 4:5 còn 511, 1008 vuông cắt 4:5 còn 806; ô Facebook theo bảng cỡ")
def _rong():
	la("cắt 4:5 ảnh 2:3", x.rong_sau_cat(511, 768, "4:5"), 511)
	la("cắt 4:5 ảnh vuông", x.rong_sau_cat(1008, 1008, "4:5"), 806)
	la("cắt 1:1 ảnh 2:3", x.rong_sau_cat(511, 768, "1:1"), 511)
	la("không khung", x.rong_sau_cat(1200, 800, ""), 1200)
	la("không rõ cỡ", (x.rong_sau_cat(0, 0, "4:5"), x.rong_sau_cat(None, "x", "4:5")), (0, 0))
	la("Instagram 1080", x.nguong_rong("ig", "4:5"), 1080)
	la("Facebook ảnh đơn dọc: 960 theo bảng", x.nguong_rong("fb", "4:5", 1), 960)
	la("Facebook 2 ảnh dọc: 600 theo bảng", x.nguong_rong("fb", "1:2", 2), 600)
	la("Facebook 4 ảnh vuông: 1080", x.nguong_rong("fb", "1:1", 4), 1080)
	la("Story Facebook 1080", x.nguong_rong("fb", "9:16", 1, x.KIEU_STORY), 1080)
	la("Zalo OA, Google không kiểm", (x.nguong_rong("zl", "16:9"), x.nguong_rong("gg", "4:3")), (0, 0))
	la("mức: rõ, nhắc, chặn", [x.muc_mo(r, 1080) for r in (1080, 900, 864, 863, 720, 719, 0)], [0, 0, 0, 1, 1, 2, 0])


@ca("v755 bài thật cùng cỡ (ảnh đầu 511x768, ba ảnh 1008 vuông): ảnh 1 CHẶN duyệt và nêu đủ ba kênh; ảnh 2-4 gom một dòng nhắc")
def _bai_that():
	anh = [_a(1, 511, 768)] + [_a(i, 1008, 1008) for i in (2, 3, 4)]
	k = x.kiem_bai(_bai(anh), BAY_GIO)
	la("dòng ảnh mờ", _mo(k), [
		("chan", "Ảnh 1 sẽ mờ: Facebook, Instagram, Threads hiện rộng 1080 px, ảnh chỉ rộng 511 px sau khi cắt"),
		("nhac", "Ảnh 2, 3, 4 hơi nhỏ cho Instagram, Threads")])
	la("chặn duyệt", x.so_chan(k), 1)
	goi = [z["goi_y"] for z in k if z["chu"].startswith("Ảnh 1 sẽ mờ")][0]
	dung("gợi ý nêu cỡ tệp và cỡ nên làm", "511x768" in goi and "1080x1350" in goi)
	la("nút thay ảnh", [z["nut"] for z in k if z["chu"].startswith("Ảnh 1 sẽ mờ")][0], ["anh", "Thay ảnh"])
	k = x.kiem_bai(_bai(anh, kenh=("ig",)), BAY_GIO)
	la("chỉ Instagram: chỉ nêu Instagram", _mo(k)[0][1], "Ảnh 1 sẽ mờ: Instagram hiện rộng 1080 px, ảnh chỉ rộng 511 px sau khi cắt")


@ca("v755 ảnh đúng cỡ không bị nhắc: 1080x1350, 1200x1500, ảnh đơn dọc 960x1200 lên Facebook, 4 ảnh vuông 1080 lên Facebook")
def _du_co():
	la("4 ảnh 1080x1350", _mo(x.kiem_bai(_bai([_a(i, 1080, 1350) for i in range(4)]), BAY_GIO)), [])
	la("4 ảnh 1200x1500", _mo(x.kiem_bai(_bai([_a(i, 1200, 1500) for i in range(4)]), BAY_GIO)), [])
	la("ảnh đơn 960x1200 Facebook", _mo(x.kiem_bai(_bai([_a(1, 960, 1200)], kenh=("fb",)), BAY_GIO)), [])
	la("4 ảnh vuông 1080 Facebook", _mo(x.kiem_bai(_bai([_a(i, 1080, 1080) for i in range(4)], kenh=("fb",)), BAY_GIO)), [])
	la("ảnh không rõ cỡ không chặn", x.so_chan(x.kiem_bai(_bai([{"ten": "a", "url": "/a.jpg", "khung": "4:5"}]), BAY_GIO)), 0)


@ca("v755 Story kiểm ảnh 9:16 dùng thật; Zalo OA, Google Posts không kiểm cỡ")
def _story_kenh():
	k = x.kiem_bai(_bai([_a(1, 540, 960)], kenh=("fb", "ig"), kieu=x.KIEU_STORY), BAY_GIO)
	la("Story 540x960: chặn", _mo(k), [("chan", "Ảnh 1 sẽ mờ: Facebook, Instagram hiện rộng 1080 px, ảnh chỉ rộng 540 px sau khi cắt")])
	k = x.kiem_bai(_bai([_a(1, 1080, 1920), _a(2, 400, 500)], kenh=("ig",), kieu=x.KIEU_STORY), BAY_GIO)
	la("Story dùng ảnh 9:16 đủ cỡ, ảnh nhỏ không dùng: không nhắc", _mo(k), [])
	k = x.kiem_bai(_bai([_a(1, 511, 768)], kenh=("zl", "gg")), BAY_GIO)
	la("Zalo, Google không nhắc", _mo(k), [])


@ca("v755 ảnh cho kênh mang rong_ra, nguong, mo để màn gắn nhãn; ảnh đủ cỡ mo 0")
def _cho_kenh():
	ds = x.anh_cho_kenh([_a(1, 511, 768), _a(2, 1080, 1350)], "ig")
	la("ảnh 1", (ds[0]["rong_ra"], ds[0]["nguong"], ds[0]["mo"]), (511, 1080, 2))
	la("ảnh 2", (ds[1]["rong_ra"], ds[1]["nguong"], ds[1]["mo"]), (1080, 1080, 0))


def _jpeg(rong, cao, huong=None, kieu="JPEG", mode="RGB"):
	from PIL import Image
	im = Image.new(mode, (rong, cao), 200 if mode == "L" else (200, 30, 30))
	nd = io.BytesIO()
	if huong:
		ex = Image.Exif()
		ex[0x0112] = huong
		im.save(nd, kieu, exif=ex)
	else:
		im.save(nd, kieu)
	return nd.getvalue()


@ca("v755 ảnh JPEG không cần cắt, không xoay: gửi NGUYÊN tệp; phải cắt, xoay, PNG, ảnh xám, quá trần thì nén lại 95 đủ màu")
def _nguyen_tep():
	la("thuần: JPEG RGB không xoay không cắt", m.giu_nguyen_tep("JPEG", "RGB", None, False, 100), True)
	la("thuần: hướng 1", m.giu_nguyen_tep("JPEG", "RGB", 1, False, 100), True)
	la("thuần: xoay", m.giu_nguyen_tep("JPEG", "RGB", 6, False, 100), False)
	la("thuần: cần cắt", m.giu_nguyen_tep("JPEG", "RGB", None, True, 100), False)
	la("thuần: PNG", m.giu_nguyen_tep("PNG", "RGB", None, False, 100), False)
	la("thuần: CMYK", m.giu_nguyen_tep("JPEG", "CMYK", None, False, 100), False)
	la("thuần: quá trần", m.giu_nguyen_tep("JPEG", "RGB", None, False, 2000, 1000), False)
	try:
		from PIL import Image
	except ImportError:
		dung("CI không có Pillow", True)
		return
	goc = _jpeg(1080, 1350)
	with um.patch.object(m, "_noi_dung_anh", lambda url: goc):
		la("không khung: nguyên tệp", m.anh_jpeg("/f/1.jpg") == goc, True)
		la("đúng khung 4:5: nguyên tệp", m.anh_jpeg("/f/1.jpg", "4:5") == goc, True)
		ra = m.anh_jpeg("/f/1.jpg", "1:1")
		la("phải cắt 1:1: nén lại đúng cỡ", Image.open(io.BytesIO(ra)).size, (1080, 1080))
		from PIL import JpegImagePlugin
		la("nén lại giữ đủ màu (4:4:4)", JpegImagePlugin.get_sampling(Image.open(io.BytesIO(ra))), 0)
	xoay = _jpeg(200, 100, huong=6)
	with um.patch.object(m, "_noi_dung_anh", lambda url: xoay):
		la("EXIF xoay: không gửi nguyên, xoay đứng", Image.open(io.BytesIO(m.anh_jpeg("/f/1.jpg"))).size, (100, 200))
	png = _jpeg(300, 300, kieu="PNG")
	with um.patch.object(m, "_noi_dung_anh", lambda url: png):
		la("PNG thành JPEG", Image.open(io.BytesIO(m.anh_jpeg("/f/1.jpg"))).format, "JPEG")
	with um.patch.object(m, "_noi_dung_anh", lambda url: goc):
		la("quá trần Zalo: không gửi nguyên", m.anh_jpeg("/f/1.jpg", tran_byte=len(goc) - 1) == goc, False)
