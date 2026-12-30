# -*- coding: utf-8 -*-
"""v773 Bài đăng: người duyệt sửa ô Nội dung gốc thì chữ các kênh phải theo, người gửi
được báo (anh Việt 10/12/2026).

Ca chốt:
  - thuần: dấu nội dung gốc, kênh lệch gốc (bài cũ chưa có dấu, kênh chỉ có chân bài,
    Story không tính), kênh nhận chữ khi Chép xuống, gộp và đọc phần đã sửa;
  - bảng Kiểm có lỗi đỏ khi lệch, nên nút Duyệt khoá;
  - tự lưu: giám đốc sửa gốc bài Marketing gửi thì kênh lệch, ghi người sửa, phần sửa,
    gốc lúc gửi; người gửi tự sửa hay bài Nháp thì không ghi;
  - Chép xuống: chữ kênh là nguyên văn gốc cộng chân bài, kênh chưa có chữ cũng nhận,
    hết lệch, duyệt được; Giữ: chữ không đổi, hết lệch, không ghi là đã sửa; bấm hai lần
    (số lần lưu cũ) không ghi; gốc trống thì chặn Chép;
  - Duyệt: tin Zalo giám đốc duyệt có dòng "Giám đốc đã sửa ..."; gửi duyệt lượt mới xoá
    dấu đã sửa của lượt trước.
"""

import contextlib
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import bai_dang as x  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_664 as t4  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_666 as t6  # noqa: E402

GOC_CU = "Cheesecake"
GOC_MOI = "Panettone mặn: lạp xưởng, trứng muối"


def _bai_gui_gd(**k):
	"""Bài Marketing (mkt@x) gửi giám đốc, chữ ba kênh soạn theo gốc cũ, đã có dấu."""
	d = dict(trang_thai=x.TT_CHO, cho_giam_doc=1, nguoi_gui_gd="mkt@x", owner="mkt@x", chan_bai="")
	d.update(k)
	doc = t4._Bai(**d)
	for r in doc.kenh:
		r.goc_bam = x.bam_goc(doc.y_chinh)
	return doc


def _boi(user, ham):
	"""Gọi hàm whitelist với người đăng nhập `user` (bản giả của t4 mặc định mkt@x)."""
	def chay(**k):
		x.frappe.session.user = user
		return ham(**k)
	return chay


@ca("v773 thuần: dấu gốc; kênh lệch bỏ qua bài cũ chưa dấu, kênh chỉ có chân bài, Story; Chép xuống gồm kênh chưa có chữ; phần sửa gộp đúng thứ tự")
def _thuan():
	la("dấu bỏ khoảng trắng hai đầu", x.bam_goc(" A \n"), x.bam_goc("A"))
	dung("gốc trống vẫn có dấu", bool(x.bam_goc("")) and x.bam_goc("") != x.bam_goc("A"))
	cu = x.bam_goc("A")
	ban = {"fb": {"chu": "F", "bam": cu}, "ig": {"chu": "I", "bam": ""}, "th": {"chu": "\nC\n", "bam": cu}, "zl": {"chu": "", "bam": cu}}
	la("lệch: fb; ig chưa dấu, th chỉ chân bài, zl trống thì không", x.kenh_lech("B", ban, ["fb", "ig", "th", "zl"], ["C"]), ["fb"])
	la("gốc không đổi: không lệch", x.kenh_lech("A", ban, ["fb", "th"], ["C"]), [])
	la("Story không lệch", x.kenh_lech("B", ban, ["fb"], None, x.KIEU_STORY), [])
	la("kênh nhận Chép: lệch và chưa có chữ", x.kenh_can_chep("B", ban, ["fb", "ig", "th", "zl"], ["C"]), ["fb", "th", "zl"])
	la("chép là gốc cộng chân bài", x.chep_goc("  Gốc\n\nĐoạn 2 ", ["C"]), "Gốc\n\nĐoạn 2\n\nC")
	la("chép không chân bài", x.chep_goc("Gốc", ""), "Gốc")
	la("gộp phần sửa: gốc trước, kênh theo thứ tự, không trùng", x.phan_sua("th,fb", ["goc", "fb", "ig"]), "goc,fb,ig,th")
	la("chữ phần sửa", x.chu_phan_sua("goc,fb,th"), "nội dung gốc, chữ Facebook, Threads")
	la("chỉ kênh", x.chu_phan_sua("ig"), "chữ Instagram")
	la("trống", x.chu_phan_sua(""), "")


@ca("v773 bảng Kiểm: kênh lệch gốc là lỗi đỏ ghi đúng tên kênh, nút Xem tới khối chọn cách; Story không có lỗi này")
def _kiem():
	bai = {"kieu": x.KIEU_BAI, "kenh_chon": ["fb", "th"], "anh": [{"khung": "1:1", "rong": 1080, "cao": 1080}],
		"ban": {"fb": {"chu": "F"}, "th": {"chu": "T"}}, "lech": ["fb", "th"]}
	k = x.kiem_bai(bai, t4.BAY_GIO)
	do = [i for i in k if i["muc"] == "chan"]
	la("một lỗi đỏ", [i["chu"] for i in do], ["Nội dung gốc đã sửa, chữ Facebook, Threads vẫn theo bản cũ"])
	la("nút", do[0]["nut"], ["goc", "Xem"])
	bai["lech"] = []
	la("hết lệch: không đỏ", x.so_chan(x.kiem_bai(bai, t4.BAY_GIO)), 0)
	bai.update(kieu=x.KIEU_STORY, lech=["fb"], kenh_chon=["fb"])
	dung("Story: không có lỗi gốc", not any("Nội dung gốc" in i["chu"] for i in x.kiem_bai(bai, t4.BAY_GIO)))


@ca("v773 giám đốc sửa gốc bài Marketing gửi (đúng ảnh anh Việt gửi): ba kênh lệch, Duyệt bị chặn, bài ghi giám đốc đã sửa gốc và giữ gốc lúc gửi")
def _gd_sua_goc():
	doc = _bai_gui_gd()
	ra, _ = t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	la("lệch ba kênh", ra["bai"]["lech"], ["fb", "ig", "th"])
	la("một lỗi đỏ gốc", [i["chu"] for i in ra["bai"]["kiem"] if i["muc"] == "chan"], ["Nội dung gốc đã sửa, chữ Facebook, Instagram, Threads vẫn theo bản cũ"])
	la("ghi đã sửa", (doc.nguoi_sua_duyet, doc.sua_la_gd, doc.phan_sua_duyet, doc.goc_truoc_sua), ("gd@x", 1, "goc", GOC_CU))
	la("màn nhận", (ra["bai"]["da_sua"]["gd"], ra["bai"]["da_sua"]["phan"], ra["bai"]["da_sua"]["goc_truoc"]), (1, "nội dung gốc", GOC_CU))
	nem("Duyệt bị chặn", lambda: t6._chay6(doc, _boi("gd@x", x.duyet), gd=True, noi={"fb"}, ma=doc.name, ban_luu=4), Exception)
	t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=4, thay=json.dumps({"y_chinh": GOC_MOI + "!"}))
	la("sửa lần hai: gốc lúc gửi vẫn là bản Marketing", doc.goc_truoc_sua, GOC_CU)


@ca("v773 bài trước v773 (kênh có chữ, chưa dấu): sửa gốc thì vẫn biết chữ kênh theo gốc cũ")
def _bai_cu():
	doc = _bai_gui_gd()
	for r in doc.kenh:
		r.goc_bam = ""
	ra, _ = t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	la("lệch", ra["bai"]["lech"], ["fb", "ig", "th"])
	doc2 = _bai_gui_gd()
	for r in doc2.kenh:
		r.goc_bam = ""
	ra2, _ = t6._chay6(doc2, _boi("gd@x", x.luu), gd=True, ma=doc2.name, ban_luu=3, thay=json.dumps({"the_bai": "#a"}))
	la("không sửa gốc: bài cũ không bị báo lệch", ra2["bai"]["lech"], [])


@ca("v773 không ghi đã sửa: người gửi tự sửa bài đang chờ; bài Nháp; chỉ đổi thẻ. Tự gõ chữ kênh chưa dấu thì ghi dấu gốc hiện tại")
def _khong_ghi():
	doc = _bai_gui_gd()
	ra, _ = t6._chay6(doc, _boi("mkt@x", x.luu), ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	la("người gửi tự sửa: lệch vẫn báo, không ghi đã sửa", (ra["bai"]["lech"], doc.get("nguoi_sua_duyet")), (["fb", "ig", "th"], None))
	doc = _bai_gui_gd(trang_thai=x.TT_NHAP, cho_giam_doc=0)
	t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	la("bài Nháp: không ghi", doc.get("nguoi_sua_duyet"), None)
	doc = _bai_gui_gd()
	t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"the_bai": "#a"}))
	la("chỉ đổi thẻ: không ghi", doc.get("nguoi_sua_duyet"), None)
	doc = t4._Bai(kenh_chon="fb,ig", kenh=[t4._Dong(ma_kenh="fb", chu="", trang_thai=x.K_CHUA)])
	ra, _ = t6._chay6(doc, x.luu, ma=doc.name, ban_luu=3, thay=json.dumps({"ban": {"fb": {"chu": "Tự gõ"}}}))
	la("tự gõ: ghi dấu gốc hiện tại, không lệch", (doc.dong("fb").goc_bam, ra["bai"]["lech"]), (x.bam_goc(doc.y_chinh), []))


@ca("v773 giám đốc sửa chữ một kênh bài Marketing gửi: ghi đã sửa chữ kênh đó, không lệch gốc")
def _gd_sua_kenh():
	doc = _bai_gui_gd()
	ra, _ = t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"ban": {"ig": {"chu": "IG mới"}}}))
	la("đã sửa chữ Instagram", (doc.phan_sua_duyet, ra["bai"]["da_sua"]["phan"], ra["bai"]["da_sua"]["goc_truoc"]), ("ig", "chữ Instagram", ""))
	la("không lệch", ra["bai"]["lech"], [])


@ca("v773 Chép xuống: chữ kênh là nguyên văn gốc cộng chân bài, kênh chưa có chữ cũng nhận, hết lệch, ghi đã sửa chữ các kênh, rồi Duyệt được và tin Zalo nói đã sửa")
def _chep():
	doc = _bai_gui_gd(chan_bai="🛒 Đặt online", kenh_chon="fb,ig,th,zl")
	doc.kenh.append(t4._Dong(ma_kenh="zl", chu="🛒 Đặt online", tieu_de="Tiêu đề", trang_thai=x.K_CHUA))
	t6._chay6(doc, _boi("gd@x", x.luu), gd=True, ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	ra, n = t6._chay6(doc, _boi("gd@x", x.dong_bo_goc), gd=True, ma=doc.name, ban_luu=4, cach="chep")
	la("chữ bốn kênh", [(r.ma_kenh, r.chu) for r in doc.kenh], [(k, GOC_MOI + ("" if k == "th" else "\n\n🛒 Đặt online")) for k in ("fb", "ig", "th", "zl")])  # v1250: Threads không mang chân bài
	la("tiêu đề Zalo OA giữ", doc.dong("zl").tieu_de, "Tiêu đề")
	la("hết lệch, không còn đỏ", (ra["bai"]["lech"], x.so_chan(ra["bai"]["kiem"])), ([], 0))
	la("đã sửa", doc.phan_sua_duyet, "goc,fb,ig,th,zl")
	la("lưu một lần, tăng số lần lưu", (len(n["luu"]), doc.ban_luu), (1, 5))
	_, n = t6._chay6(doc, _boi("gd@x", x.dong_bo_goc), gd=True, ma=doc.name, ban_luu=4, cach="chep")
	la("bấm lần hai (số lần lưu cũ): không ghi", n["luu"], [])
	_, n = t6._chay6(doc, _boi("gd@x", x.duyet), gd=True, noi={"fb"}, ma=doc.name, ban_luu=5)
	la("duyệt được, báo giám đốc duyệt", ([v for v, _ in n["bao_gd"]], doc.trang_thai != x.TT_CHO), (["duyet"], True))
	tin = []

	class _Zalo(object):
		@staticmethod
		def bao(*a, **k):
			tin.append(a)
	import sys
	import vagabond
	with t6._ut(), um.patch.dict(sys.modules, {"vagabond.kenh_zalo": _Zalo}), um.patch.object(vagabond, "kenh_zalo", _Zalo, create=True), \
			um.patch.object(x.frappe, "log_error", lambda *a, **k: None, create=True), um.patch.object(x.frappe, "session", type("S", (), {"user": "gd@x"})(), create=True):
		x._bao_gd(doc, "duyet")
	dung("tin Zalo có dòng đã sửa", "Giám đốc đã sửa nội dung gốc, chữ Facebook, Instagram, Threads, Zalo OA. Mở bài để xem bản bạn gửi." in tin[0][3])


@ca("v773 Giữ chữ các kênh: chữ không đổi, hết lệch, không ghi là đã sửa chữ kênh; gốc trống thì chặn Chép; cách lạ bị chặn")
def _giu():
	doc = _bai_gui_gd()
	t6._chay6(doc, x.luu, ma=doc.name, ban_luu=3, thay=json.dumps({"y_chinh": GOC_MOI}))
	ra, n = t6._chay6(doc, x.dong_bo_goc, ma=doc.name, ban_luu=4, cach="giu")
	la("chữ giữ", [r.chu for r in doc.kenh], ["Bánh fb", "Bánh ig", "Bánh th"])
	la("hết lệch", (ra["bai"]["lech"], len(n["luu"])), ([], 1))
	la("không ghi đã sửa", doc.get("nguoi_sua_duyet"), None)
	_, n = t6._chay6(doc, x.dong_bo_goc, ma=doc.name, ban_luu=5, cach="giu")
	la("không còn lệch: không lưu", n["luu"], [])
	trong = _bai_gui_gd()
	t6._chay6(trong, x.luu, ma=trong.name, ban_luu=3, thay=json.dumps({"y_chinh": "  "}))
	nem("gốc trống: chặn Chép", lambda: t6._chay6(trong, x.dong_bo_goc, ma=trong.name, ban_luu=4, cach="chep"), Exception)
	nem("cách lạ", lambda: t6._chay6(trong, x.dong_bo_goc, ma=trong.name, ban_luu=4, cach="xoa"), Exception)


@ca("v773 gửi duyệt lượt mới (giám đốc hay Marketing) xoá dấu đã sửa của lượt trước")
def _gui_lai():
	for ham in (x.gui_giam_doc, x.gui_duyet):
		doc = _bai_gui_gd(trang_thai=x.TT_NHAP, cho_giam_doc=0, nguoi_sua_duyet="gd@x", sua_la_gd=1,
			sua_duyet_luc="2026-11-16 10:00:00", phan_sua_duyet="goc", goc_truoc_sua=GOC_CU)
		with contextlib.ExitStack() as st:
			st.enter_context(um.patch.object(x, "_bao_cho_duyet", lambda d: None))
			ra, _ = t6._chay6(doc, ham, ma=doc.name, ban_luu=3)
		la("xoá (%s)" % ham.__name__, (doc.nguoi_sua_duyet, doc.phan_sua_duyet, doc.goc_truoc_sua, ra["bai"]["da_sua"]), (None, "", "", None))
