"""v1367 câu khách hỏi trong chat thành gợi ý bài: phần thuần của khach_hoi.py và chỗ nối ở de_xuat_tuan.py. Dữ liệu giả."""

import contextlib
import json
import unittest.mock as um
from datetime import datetime, timedelta

from vagabond.khung.kiem_thu import nen
from vagabond.khung.kiem_thu.nen import ca, dung, la

nen.gia_lap()

import frappe  # noqa: E402

from vagabond import de_xuat_tuan as W  # noqa: E402
from vagabond import khach_hoi as K  # noqa: E402

NAY = datetime(2027, 1, 4, 6, 37)
TUAN = "2027-01-04"


def _chat(**cau):
	"""{chủ đề: [câu]} thành 1 hội thoại mỗi câu."""
	return [("%s%d" % (k, i), c) for k, ds in cau.items() for i, c in enumerate(ds)]


def _go(tin):
	return K.tach_bam_san(tin)[0]


@ca("v1376 câu có thể là nút bấm sẵn để riêng và ghi ra là chưa tính; khách thật gõ giống hệt nhau vẫn tính; một người hỏi nhiều lần là một")
def _bam_san():
	nut, gia = "Giá bánh Giả Lập bao nhiêu?", K._mau(dict((x[0], x[4]) for x in K.CAU)["gia"])
	tin = [("A%d" % i, nut) for i in range(6)] + [("B%d" % i, "xin giá") for i in range(6)] + [("B0", "xin giá"), ("C", "  "), ("A0", "bánh giá bao nhiêu vậy"), ("D", "giá bánh giả lập bao nhiêu")]
	c, san = K.tach_bam_san(tin)
	la("tách", (c["A1"], c["A0"], len(c["B0"]), "C" in c, sorted(san)), ([], ["banh gia bao nhieu vay"], 2, False, ["A%d" % i for i in range(6)]))
	la("đếm theo người: 6 người xin giá, A0 gõ thêm, D tự gõ cùng ý với nút", len(K._ai_hoi(c, gia)), 8)
	d = K.chon_cau(c, san)[0]
	la("năm người chỉ bấm nút thì ghi ra, không mất âm thầm", (d["ma"], d["hoi"], d["chua"]), ("gia", 8, 5))
	la("câu chữ", K.thanh_y(TUAN, [], [d], 14)[0]["mo"], "8 trong 14 cuộc chat tuần qua hỏi giá. Chưa tính 5 cuộc chat chỉ gửi câu có thể là nút bấm sẵn của quảng cáo.")
	la("ba người gửi giống nhau thì chưa phải nút", K.tach_bam_san([("D%d" % i, nut) for i in range(3)])[1], {})
	# QA 01/01/2027: năm người thật gõ y như nhau thì phải còn nguyên.
	c, san = K.tach_bam_san([("E%d" % i, "Phí ship bao nhiêu") for i in range(5)])
	la("năm người thật", ([(x["ma"], x["hoi"], x["chua"]) for x in K.chon_cau(c, san)], san), ([("giao", 5, 0)], {}))


@ca("v1367 xếp đúng câu hỏi: địa chỉ nhận bánh, tên công ty trên hoá đơn, lời chúc sinh nhật không phải câu hỏi")
def _xep_cau():
	mau = {x[0]: K._mau(x[4]) for x in K.CAU}
	loai = lambda s: {k for k, m in mau.items() if m.search(K.khong_dau(s))}
	la("địa chỉ của khách", loai("Địa chỉ số 1 đường Giả Lập, phường Mẫu"), set())
	la("địa chỉ của tiệm", loai("Shop ở đâu vậy, xin địa chỉ"), {"cuahang"})
	la("tên công ty trên hoá đơn", loai("Công ty TNHH Mẫu Thử"), set())
	la("lời chúc", loai("Chúc mừng sinh nhật con yêu"), set())
	dung("bánh sinh nhật, cả không dấu", "sinhnhat" in loai("cho minh xem banh sinh nhat") and "sinhnhat" in loai("Đặt bánh kem sinh nhật"))
	la("để được bao lâu khác đặt trước bao lâu", (loai("bánh để được bao lâu"), loai("đặt trước bao lâu vậy")), ({"baoquan"}, {"dattruoc"}))


@ca("v1367 món hỏi nhiều mà ít mua: phải đang bán, đủ 5 khách, mua dưới bốn phần mười, bỏ món vừa có bài; hỏi mà chưa mua nhiều nhất đứng trước")
def _mon():
	dong = K.dong_dang_ban([{"ten": "Bánh Tiramisu (16cm)", "anh": ""}, {"ten": "Hũ Tiramisu", "anh": "/t.jpg"}, {"ten": "Slice Mẫu Mille Crêpes", "anh": ""}, {"ten": "Bánh Zorina (18cm)", "anh": "/z.jpg"}, {"ten": "Bánh Khúc", "anh": ""}])
	la("dòng đang bán, tên có dấu thì không dò", [(d["ma"], d["ten"], d["anh"]) for d in dong], [("tiramisu", "Tiramisu", "/t.jpg"), ("millecrepe", "Bánh ngàn lớp", ""), ("m_zorina", "Bánh Zorina", "/z.jpg")])
	chat = _go(_chat(t=["tiramisu còn k %d" % i for i in range(8)], z=["Zorina %d" % i for i in range(6)], c=["mille crepe %d" % i for i in range(10)], k=["bánh khúc cây %d" % i for i in range(9)]))
	ds = K.dem_mon(chat, dong)
	la("khúc cây không còn bán thì không có dòng nào", [(d["ma"], len(d["ai"])) for d in ds], [("tiramisu", 8), ("millecrepe", 10), ("m_zorina", 6)])
	mua = {"tiramisu": {"t0", "z1"}, "millecrepe": {"c%d" % i for i in range(5)}}
	la("ngàn lớp đã có nửa số khách mua thì thôi", [(d["ma"], d["hoi"], d["mua"]) for d in K.chon_mon(ds, mua)], [("tiramisu", 8, 1), ("m_zorina", 6, 0)])
	la("trả tiền mà chưa rõ món: ghi riêng, nhiều quá thì không dám gợi ý", [[(d["ma"], d["mua"], d["ro"]) for d in K.chon_mon(ds, mua, ro)] for ro in ({"t0", "t1"}, {"t1", "t2", "t3"})], [[("m_zorina", 0, 0), ("tiramisu", 1, 1)], [("m_zorina", 0, 0)]])
	don = {"t0": ["Bánh Ổ Tira-Missing-U 3.0, size 16cm"], "t1": ["Nĩa gỗ", "Croissant Mẫu"], "z1": ["Bánh Zorina (18cm)"], "c1": []}
	la("mua món khác thì chưa phải mua món đã hỏi", K.mua_dong(don, dong), {"tiramisu": {"t0"}, "millecrepe": set(), "m_zorina": {"z1"}})
	la("vừa có bài thì nhường", [d["ma"] for d in K.chon_mon(ds, mua, bo={"tiramisu"})], ["m_zorina"])
	la("bốn khách thì không nêu", K.chon_mon([dict(ds[0], ai={"a", "b", "c", "d"})], {}), [])


@ca("v1390 bánh mùa gần hết thì không gợi ý viết bài; món thường và bánh mùa còn nhiều vẫn nêu")
def _():
	nhan = lambda *mon: [d["ten"] for d in K.dong_dang_ban([dict({"ten": t, "anh": ""}, **({} if c is None else {"con": c})) for t, c in mon])]
	la("cả dòng còn 4", nhan(("Bánh Classic Panettone", 1), ("Bánh Mini Saigonettone", 3)), [])
	la("cả dòng vừa đủ 5", nhan(("Bánh Classic Panettone", 1), ("Bánh Mini Saigonettone", 4)), ["Panettone"])
	la("món thường không có số còn", nhan(("Bánh Tiramisu (16cm)", None)), ["Tiramisu"])
	la("dòng có cả món thường lẫn bánh mùa gần hết", nhan(("Bánh Tiramisu (16cm)", None), ("Tiramisu Mẫu Mùa", 1)), ["Tiramisu"])
	la("món có tên riêng: cộng các cỡ", (nhan(("Bánh Zorina (18cm)", 2), ("Bánh Zorina (16cm)", 2)), nhan(("Bánh Zorina (18cm)", 2), ("Bánh Zorina (16cm)", 3))), ([], ["Bánh Zorina"]))


@ca("v1367 ý ra màn và bài nháp: chỉ số đếm, không câu chat, giờ không trùng nhau, khoá đổi theo tuần")
def _y():
	rieng = "Mình là Khách Giả 0900000000"
	chat = _go(_chat(g=["giá bánh nhiêu, xin giá %d. %s" % (i, rieng) for i in range(7)], s=["size nào cho %d người" % i for i in range(5)], d=["ít ngọt không %d" % i for i in range(4)]))
	cau = K.chon_cau(chat)
	la("xếp theo số khách, dưới 5 thì bỏ", [(c["ma"], c["hoi"]) for c in cau], [("gia", 7), ("co", 5)])
	la("đã có bài thì nghỉ", [c["ma"] for c in K.chon_cau(chat, bo={"gia"})], ["co"])
	ds = K.xep_gio(K.thanh_y(TUAN, [{"ma": "tiramisu", "ten": "Tiramisu", "anh": "", "hoi": 8, "mua": 1, "ro": 2, "chua": 3}, {"ma": "choux", "ten": "Bánh choux", "anh": "", "hoi": 6, "mua": 0}], cau, 16), TUAN, {"fb": [], "ig": [], "th": []}, [], NAY)
	la("câu chữ", [y["mo"] for y in ds], ["8 cuộc chat hỏi, 1 cuộc đã lên đơn món này qua chat, 2 cuộc đã trả tiền nhưng chưa rõ món. Chưa tính 3 cuộc chat chỉ gửi câu có thể là nút bấm sẵn của quảng cáo.",
		"6 cuộc chat hỏi, chưa có đơn món này qua chat.", "7 trong 16 cuộc chat tuần qua hỏi giá.", "5 trong 16 cuộc chat tuần qua hỏi hoặc chọn cỡ bánh."])
	dung("không lộ lời khách", not any(x in json.dumps(ds, ensure_ascii=False) for x in ("0900000000", "Khách Giả", "khach gia")))
	hen = [y["hen"] for y in ds if y["hen"]]
	la("giờ khác nhau", len(set(hen)), len(hen))
	la("khoá các tuần trong hạn nghỉ", ([W.khoa(t, "hoi_gia") in K.khoa_gan("gia", "2027-02-01") for t in ("2027-02-01", TUAN, "2026-12-28")], ds[2]["k"] == W.khoa(TUAN, "hoi_gia")), ([True, True, False], True))


@ca("v1367 rút khỏi màn khi món có bài khác; bài viết từ chính ý này hay ý câu hỏi thì giữ")
def _rut():
	y = {"k": "t1", "loai": "mon", "ma": "tiramisu", "mon": "Tiramisu"}
	bai = {"chu": "Hũ TIRAMISU cuối tuần", "luc": "2027-01-02 09:00:00", "y": ""}
	la("món", [K.con_hien(y, [b], NAY) for b in (bai, dict(bai, y="t1"), dict(bai, luc="2026-12-01 09:00:00"), dict(bai, chu="Bánh khác"))], [False, True, True, True])
	la("món tên riêng", K.con_hien({"k": "t2", "loai": "mon", "ma": "m_zorina", "mon": "Bánh Zorina"}, [dict(bai, chu="Bánh Zorina về")], NAY), False)
	la("câu", K.con_hien({"k": "t3", "loai": "cau", "ma": "gia"}, [bai], NAY), True)


@contextlib.contextmanager
def _lich(cu, hoi):
	from vagabond import bai_dang, thong_bao

	kho, chuong = {"d": cu}, []
	db = um.MagicMock()
	db.set_single_value.side_effect = lambda dt, o, v, **k: kho.update(d=json.loads(v))
	with um.patch.object(W, "doc", lambda: kho["d"]), um.patch.object(W, "_bai_gan", lambda t: []), um.patch.object(W, "_mon_mua", lambda: ([], "")), um.patch.object(W.SO, "dong_da_do", lambda: []), \
			um.patch.object(bai_dang, "gio_vang", lambda: {}), um.patch.object(bai_dang, "_bai_khac", lambda *a: []), um.patch.object(K, "tinh", hoi), um.patch.object(frappe, "db", db), \
			um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), um.patch.object(frappe, "get_traceback", lambda: "", create=True), \
			um.patch.object(frappe.utils, "now_datetime", lambda: NAY, create=True), um.patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: chuong.append(a)):
		yield kho, chuong


@ca("v1367 lịch sáng: tuần đã lập từ bản cũ thì chỉ thêm phần khách hỏi; đọc chat hỏng thì bánh mùa vẫn có, hôm sau tính lại; xong rồi thì thôi")
def _chay():
	y = {"k": "t9", "ten": "Cỡ nào", "mon": "", "hen": "", "kenh": []}
	with _lich({"tuan": TUAN, "ket_luan": "K", "y": [{"k": "a", "ten": "Bánh Bê", "hen": "", "kenh": []}]}, lambda *a: [y]) as (kho, chuong):
		la("thêm", (W.chay(), [x["k"] for x in kho["d"]["y"]], kho["d"]["hoi"], len(chuong)), ({"y": 1, "hoi": 1}, ["a"], [y], 1))
		dung("chuông không nhắc lại bánh cũ: %s" % (chuong[0],), chuong[0][2] == "1 bài: Cỡ nào")
		la("lượt sau", (W.chay(), len(chuong)), ({"bo": 1}, 1))

	def hong(*a):
		raise ValueError("hỏng")
	with _lich({}, hong) as (kho, chuong):
		la("hỏng", (W.chay(), kho["d"]["tuan"], kho["d"]["hoi"], chuong), ({"y": 0, "hoi": 0}, TUAN, None, []))
	with _lich(kho["d"], lambda *a: []) as (kho2, chuong):
		la("hôm sau tính lại, không có ý thì không chuông", (W.chay(), kho2["d"]["hoi"], chuong), ({"y": 0, "hoi": 0}, [], []))
	la("bản lưu cũ chưa có phần này: màn vẫn mở", _man({"tuan": TUAN, "y": []})["hoi"], [])
	la("tuần cũ thì không hiện", _man({"tuan": "2026-12-28", "y": [], "hoi": [y]})["hoi"], [])


def _man(d):
	with um.patch.object(W, "doc", lambda: d), um.patch.object(W, "_bai_gan", lambda t: []), um.patch.object(frappe.utils, "now_datetime", lambda: NAY + timedelta(hours=3), create=True):
		return W.cho_man()


@ca("v1390 gợi ý đã lập từ đầu tuần mà bánh hết giữa tuần thì rút khỏi màn; câu hỏi chung ở lại; không có ý món thì không đọc danh mục")
def _het_giua_tuan():
	y = [{"k": "p", "loai": "mon", "ma": "panettone", "mon": "Panettone", "ten": "P"}, {"k": "z", "loai": "mon", "ma": "m_zorina", "mon": "Bánh Zorina", "ten": "Z"}, {"k": "c", "loai": "cau", "ma": "co", "ten": "C"}]
	luu = {"tuan": TUAN, "y": [], "hoi": y}
	pan = lambda con: [{"ten": "Bánh Classic Panettone", "anh": "", "con": con}, {"ten": "Bánh Zorina (16cm)", "anh": ""}]
	for con, ra in ((4, ["z", "c"]), (5, ["p", "z", "c"])):
		with um.patch.object(K, "_mon_ban", lambda: pan(con)):
			la("còn %d" % con, [x["k"] for x in _man(luu)["hoi"]], ra)
	with um.patch.object(K, "_mon_ban", lambda: []):
		la("hết cả hai", [x["k"] for x in _man(luu)["hoi"]], ["c"])
	with um.patch.object(K, "_mon_ban", um.MagicMock(side_effect=AssertionError("không được đọc danh mục"))):
		la("chỉ có câu hỏi chung", [x["k"] for x in _man(dict(luu, hoi=y[2:]))["hoi"]], ["c"])


@ca("v1367 chat không được đọc: kênh riêng, chat có chủ riêng, nhóm, Sonneto, khiếu nại, ngừng nhận")
def _khong_doc():
	goc = {"kenh": "zalo", "khach": "", "chu_rieng": "", "ma_khach_kenh": "pzl_u_1", "khong_nhan": 0, "loai_chat": "Hỏi mua"}
	doi = [{"khach": "KH-GIA"}, {"kenh": "zalo_rieng"}, {"chu_rieng": "nv@mau.invalid"}, {"ma_khach_kenh": "pzl_g_1"}, {"kenh": "facebook_so"}, {"khong_nhan": 1}, {"loai_chat": "Khiếu nại"}, {"loai_chat": None, "chu_rieng": None, "khong_nhan": None, "ma_khach_kenh": None}]
	ds = [um.MagicMock(**dict(goc, **d)) for d in doi]
	for i, h in enumerate(ds):
		h.name = "H%d" % i
	with um.patch.object(frappe, "get_all", lambda *a, **k: ds):
		la("chỉ chat thường và chat cũ trống ô", K._hoi_thoai(NAY), {"H0": "kh:KH-GIA", "H7": "H7"})
