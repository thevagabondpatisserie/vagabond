"""v1308 (anh Việt 31/12/2026): Kho ghi sổ phiếu nhập thì app báo ngay, riêng cho người đặt hàng.

Bẫy cần giữ: tin lọt vào nhóm Zalo; báo sai người; báo lại cho chính người vừa ghi sổ; báo "đủ" khi đơn còn
món chưa giao; tin hỏng kéo hỏng phiếu nhập. Ghi sổ thật nằm ở kiem_that/thu_bao_nguoi_dat_1298.py. Dữ liệu giả.
"""

import os
import subprocess
import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tin_kho_609 import D, _chay, _doc, _loi_ghi

from vagabond import kenh_zalo as kz, nguoi_giu, nhan_hang, thong_bao, tin_kho as tk

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAT, KHAC, KHO = "dat@vi-du.vn", "khac@vi-du.vn", "kho@vi-du.vn"
O_1, O_2 = "custom_hinh_nhan_hang_1", "custom_hinh_nhan_hang_2"


def _d(goc, ten, sl, dvt="Kg", loai=0):
	return {"goc": goc, "ten": ten, "sl": sl, "dvt": dvt, "loai": loai}


def _c(goc, ten, con, dvt="Kg"):
	return {"goc": goc, "ten": ten, "con": con, "dvt": dvt}


@ca("v1308 chữ của tin: thiếu hay đủ đứng đầu, món thiếu lên trước, món chưa giao kể riêng, dư và hàng không nhận nói rõ")
def _chu():
	td, dong = tk.tin_nguoi_dat([_d("1", "Bột", 25), _d("2", "Bơ", 3, "Thùng"), _d("2", "Bơ", 1, "Thùng")],
		[_c("1", "Bột", 0), _c("2", "Bơ", 6, "Thùng"), _c("3", "Đường", 10)], "NCC Mẫu", "", 2)
	la("thiếu", td, "Thiếu 2 món: NCC Mẫu")
	la("các dòng", dong, ["Bơ: 4 Thùng (còn thiếu 6 theo đơn)", "Bột: 25 Kg (đủ theo đơn)", "Chưa giao: Đường 10 Kg", "Có 2 ảnh phiếu giao, mở đơn để xem"])
	td, dong = tk.tin_nguoi_dat([_d("1", "Bột", 27)], [_c("1", "Bột", -2)], "NCC Mẫu")
	la("nhận đủ, có dư, chưa chụp phiếu giao", (td, dong), ("Nhận đủ: NCC Mẫu", ["Bột: 27 Kg (dư 2 so với đơn)", "Kho chưa chụp phiếu giao"]))
	td, dong = tk.tin_nguoi_dat([_d("1", "Bột", 23, loai=2)], [_c("1", "Bột", 0)], "NCC Mẫu")
	la("có hàng không nhận thì không nói Nhận đủ", (td, dong[0]), ("Hàng có vấn đề: NCC Mẫu", "Bột: 23 Kg (không nhận 2, đủ theo đơn)"))
	td, dong = tk.tin_nguoi_dat([_d("1", "Bột", 25)], [_c("1", "Bột", 0)], "NCC Mẫu", "Móp hộp")
	la("Kho ghi vấn đề", (td, dong[1]), ("Hàng có vấn đề: NCC Mẫu", "Kho ghi vấn đề: Móp hộp"))
	nhieu = tk.tin_nguoi_dat([_d("0", "Bột", 1)], [_c("0", "Bột", 0)] + [_c(str(i), "Món %d" % i, i) for i in range(1, 6)], "N")[1]
	la("nhiều món chưa giao thì gọn", nhieu[1], "Chưa giao: Món 1 1 Kg; Món 2 2 Kg; Món 3 3 Kg; +2 món khác")


PO = [D(name="DMH-A", owner=DAT, vgb_du_tu_phieu=""), D(name="DMH-B", owner=DAT, vgb_du_tu_phieu=""),
	D(name="DMH-C", owner=KHAC, vgb_du_tu_phieu=""), D(name="DMH-DU", owner=KHAC, vgb_du_tu_phieu="PNK-0")]
POI = [D(name="A1", parent="DMH-A", item_name="Bột mẫu", uom="Kg", qty=10, received_qty=10),
	D(name="B1", parent="DMH-B", item_name="Bơ mẫu", uom="Kg", qty=5, received_qty=2),
	D(name="C1", parent="DMH-C", item_name="Dâu mẫu", uom="Kg", qty=4, received_qty=4),
	D(name="U1", parent="DMH-DU", item_name="Hộp mẫu", uom="Cái", qty=4, received_qty=4)]


def _pr(*dong, **k):
	return _doc(name="PNK-1", docstatus=1, supplier_name="NCC Mẫu", items=[D(purchase_order=po, purchase_order_item=goc, item_name=ten,
		qty=sl, uom="Kg", rejected_qty=0) for po, goc, ten, sl in dong], **k)


def _ds(dt, filters=None, fields=None, **k):
	khoa, bang = ("name", PO) if dt == "Purchase Order" else ("parent", POI)
	return [r for r in bang if r[khoa] in filters[khoa][1]]


def _bao(pr, user=KHO, **k):
	db = types.SimpleNamespace(has_column=lambda dt, o: True)
	return _chay(lambda: tk.bao_nguoi_dat_da_nhap(pr), db=db, get_all=_ds, session=types.SimpleNamespace(user=user), **k)


@ca("v1308 mỗi người đặt đúng một tin của đơn mình, chỉ trong app; người tự ghi sổ, phiếu trả hàng, phần giao dư, phiếu không đơn thì im")
def _dung_nguoi():
	pr = _pr(("DMH-A", "A1", "Bột mẫu", 10), ("DMH-B", "B1", "Bơ mẫu", 2), ("DMH-C", "C1", "Dâu mẫu", 4), **{O_1: "/files/gia.jpg", O_2: ""})
	goi = _bao(pr)
	la("hai người, hai tin", [(g.nguoi_giu, g.khoa, g.tieu_de) for g in goi],
		[([[DAT]], "pnk-dat:PNK-1:" + DAT, "Thiếu 1 món: NCC Mẫu"), ([[KHAC]], "pnk-dat:PNK-1:" + KHAC, "Nhận đủ: NCC Mẫu")])
	la("chỉ trong app, là tin để biết", {(g.chi_app, g.ma_tin, g.loai) for g in goi}, {(1, "tm_hang_da_nhap", "thong_bao")})
	dung("mở thẳng đơn còn thiếu", goi[0].link.endswith("/don-mua-hang?mo=DMH-B"))
	la("không lộ món của người khác", (any("Dâu" in x for x in goi[0].dong), any("Bột" in x or "Bơ" in x for x in goi[1].dong)), (False, False))
	dung("có câu ảnh", "Có 1 ảnh phiếu giao, mở đơn để xem" in goi[0].dong)
	la("chữ trên điện thoại", goi[0].day, ("Thiếu 1 món: NCC Mẫu", "Bơ mẫu: 2 Kg (còn thiếu 3 theo đơn). Bột mẫu: 10 Kg (đủ theo đơn). Có 1 ảnh phiếu giao, mở đơn để xem"))
	la("người đặt tự ghi sổ thì thôi, người kia vẫn được báo", [g.nguoi_giu for g in _bao(pr, user=DAT)], [[[KHAC]]])
	la("phiếu trả hàng", _bao(_pr(("DMH-A", "A1", "Bột mẫu", -1), is_return=1)), [])
	la("phần giao dư Thu mua đã duyệt", _bao(_pr(("DMH-DU", "U1", "Hộp mẫu", 4))), [])
	la("phiếu không có đơn", _bao(_pr((None, None, "Lạ", 4))), [])
	with um.patch.dict(PO[2], owner="Administrator"):
		la("đơn máy lập thì để chuông Thu mua, không chỉ đích danh", [g.nguoi_giu for g in _bao(_pr(("DMH-C", "C1", "Dâu mẫu", 4)))], [None])


@ca("v1308 tin hỏng không làm hỏng phiếu nhập; lỗi chết giao dịch thì phải dừng")
def _hong():
	pr = _pr(("DMH-A", "A1", "Bột mẫu", 10))

	def gay(*a, **k):
		raise RuntimeError("gãy")
	ss = types.SimpleNamespace(user=KHO)
	db = types.SimpleNamespace(has_column=lambda dt, o: True)
	goi, loi = _loi_ghi(lambda: tk.bao_nguoi_dat_da_nhap(pr), db=db, get_all=gay, session=ss)
	la("nuốt lỗi, có ghi lại", (goi, len(loi)), ([], 1))
	try:
		_loi_ghi(lambda: tk.bao_nguoi_dat_da_nhap(pr), db=db, get_all=gay, session=ss, chet=True)
	except RuntimeError:
		return
	raise AssertionError("lỗi chết giao dịch phải ném ra")


@ca("v1308 đi hết kênh thật: người đặt đã nối Zalo vẫn không có dòng Zalo nào, một dòng chuông, điện thoại hiện đúng chữ; tin cũ vẫn Việc tới lượt bạn")
def _kenh():
	fr = sys.modules["frappe"]
	rieng = {"bat": 1, "chat_id": "z1", "ten_nhom": "Riêng", "tin_nhan": "v14_tm", "rieng": 1, "user": DAT, "tin_ca_nhan": ("tm_hang_da_nhap", "v14_tm")}
	nhom = {"bat": 1, "chat_id": "n", "ten_nhom": "Thu mua", "tin_nhan": "v14_tm, tm_hang_da_nhap"}
	ghi, sau, day = [], [], []
	db = types.SimpleNamespace(savepoint=lambda sp: None, rollback=lambda **k: None, after_commit=types.SimpleNamespace(add=sau.append))
	with um.patch.object(kz, "_cac_nhom", lambda: [nhom, rieng]), um.patch.object(fr, "db", db, create=True), um.patch.object(kz, "_bat", lambda: True), \
		um.patch.object(fr, "flags", types.SimpleNamespace(vagabond_kiem_that=False), create=True), \
		um.patch.object(nguoi_giu, "_hop_le", lambda us, vai: list(us)), um.patch.object(fr, "generate_hash", lambda **k: "x", create=True), \
		um.patch.object(fr, "get_doc", lambda d: types.SimpleNamespace(insert=lambda **k: ghi.append(d)), create=True), \
		um.patch.object(kz, "now_datetime", lambda: "2026-12-31 09:00:00"), um.patch.object(thong_bao, "gui", lambda *a: day.append(a)):
		ra = kz.bao("thong_bao", "kho", "Thiếu 1 món: N", ["Bơ"], link="https://a.vi-du/don-mua-hang?mo=DMH-B", khoa="k", ma_tin="tm_hang_da_nhap",
			nguoi_giu=[[DAT]], chi_app=1, day=("Thiếu 1 món: N", "Bơ mẫu: 2 Kg"))
		la("chưa commit thì điện thoại chưa rung", day, [])
		for f in sau:
			f()
		nguoi_giu.bao_chuong([DAT], "Hồ sơ chờ duyệt", "/x", "k2")
	la("không dòng Zalo nào", (ra, [d["chat_id"] for d in ghi if d["chat_id"]]), ([], []))
	la("một dòng chuông đích danh", [(d["trang_thai"], d["nguoi_giu"]) for d in ghi], [(kz.TRONG_APP, DAT)])
	la("chữ trên điện thoại, mở đúng đơn", day[0][:4], (DAT, "Thiếu 1 món: N", "Bơ mẫu: 2 Kg", "/don-mua-hang?mo=DMH-B"))
	la("tin việc như cũ", day[1][1:3], ("Việc tới lượt bạn", "Hồ sơ chờ duyệt"))


@ca("v1308 tắt công tắc bắn tin Zalo thì tin chỉ trong app vẫn tới; tin Zalo thường vẫn im")
def _cong_tac():
	fr, qua = sys.modules["frappe"], []
	with um.patch.object(kz, "_bat", lambda: False), um.patch.object(fr, "flags", types.SimpleNamespace(vagabond_kiem_that=False), create=True), \
		um.patch.object(nguoi_giu, "_hop_le", lambda us, vai: list(us)), um.patch.object(kz, "_ghi_hop_thu", lambda tin: qua.append(tin["khoa"])):
		kz.bao("thong_bao", "kho", "T", khoa="app", ma_tin="tm_hang_da_nhap", nguoi_giu=[[DAT]], chi_app=1)
		kz.bao("thong_bao", "kho", "T", khoa="zalo", ma_tin="kho_da_nhap")
	la("chỉ tin trong app đi", qua, ["app"])


@ca("v1308 lịch sử nhận của đơn kèm ảnh phiếu giao; site chưa có ô ảnh thì không hỏi ô lạ")
def _lich_su():
	fr = sys.modules["frappe"]
	for co in (True, False):
		def ds(dt, filters=None, fields=None, co=co, **k):
			if dt == "Purchase Receipt Item":
				return [{"parent": "PNK-1", "item_code": "BOT", "qty": 3}]
			dung("chỉ hỏi ô có thật", co or not any(f.startswith("custom_") for f in fields))
			return [{"name": "PNK-1", "posting_date": "2026-12-31", O_1: "/files/gia.jpg", O_2: ""}]
		with um.patch.object(fr, "get_all", ds, create=True), um.patch.object(fr, "db", types.SimpleNamespace(has_column=lambda dt, o, co=co: co), create=True):
			la("ảnh, có ô %s" % co, [(x["dot"], x["anh"]) for x in nhan_hang._lich_su_nhan("DMH-A")], [(1, ["/files/gia.jpg"] if co else [])])


@ca("v1308 nối dây: hook on_submit đứng sau tin của Kho; màn đơn mua hiện ảnh từng đợt, chạm thì xem to, đợt không ảnh thì không có khung trống")
def _man():
	src = open(os.path.join(GOI, "hooks.py"), encoding="utf-8").read()
	dung("móc", 0 < src.index('"vagabond.tin_kho.khi_ghi_so_phieu_nhap"') < src.index('("Purchase Receipt", "on_submit", "vagabond.tin_kho.bao_nguoi_dat_da_nhap")'))
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "anh_dot_nhan_1298.cjs")], capture_output=True, text=True, timeout=110)
	la("node", (r.returncode, r.stderr[-600:]), (0, ""))
