"""v751 Đơn chat lên thẳng ERP: Thẻ qua link, mã QR tài khoản công ty, nút mở app ngân hàng.

Anh Việt 08/12/2026 (góp ý màn Tạo đơn, hình 4, 7, 10):
  - Thẻ qua link đi đường OnePay của đơn đặt trước đã duyệt (v637): mã CHT là mã
    đơn nhận trả thẻ, giao dịch CHT...-N về đúng đơn, trang /tra-the đọc tiền
    của phiếu đặt chat;
  - Gửi link thẻ (không Pancake, không số tài khoản);
  - chưa khai tài khoản ảo theo đơn thì mã QR vào tài khoản công ty, nội dung mã CHT;
  - trang /tt có nút mở app ngân hàng (cùng bảng app với trang đặt bánh).
Dữ liệu giả cùng dạng, không đụng site.
"""

import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo, _mo_dun_gia, frappe

from vagabond import don_chat_erp as dce  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import onepay as op  # noqa: E402
from vagabond import onepay_dat  # noqa: E402


@ca("v751 mã CHT nhận trả thẻ: đúng mẫu là mã đơn đặt trước, giao dịch CHT...-N tách về đúng mã, ô mang mã vgb_cht_ma; mã CHT sai dạng (8 số liền) không nhận")
def _ma_the():
	dung("CHT là mã đơn nhận thẻ", onepay_dat.la_ma_don("CHT2612D0008"))
	la("ô mang mã", onepay_dat.truong_ma("CHT2612D0008"), "vgb_cht_ma")
	la("TKR giữ nguyên", onepay_dat.truong_ma("TKR26120001"), "vgb_tkr_ma")
	la("giao dịch tách về mã đơn", op.ma_phieu_cua_gd(op.ma_gd("CHT2612D0008", 3)), "CHT2612D0008")
	la("mã 8 số liền không nhận", (onepay_dat.la_ma_don("CHT26120008"), op.ma_phieu_cua_gd("CHT26120008-1")), (False, ""))
	la("mã giao dịch đủ ngắn cho OnePay", len(op.ma_gd("CHT2612D0008", 30)) <= 40, True)


@ca("v751 trạng thái thẻ của phiếu đặt chat: huỷ hay đóng là da_huy, đã lập hoá đơn đủ là da_giao, còn lại cho")
def _trang_thai():
	la("huỷ", dce.trang_thai_the({"huy": 1}, False), "da_huy")
	la("không có phiếu", dce.trang_thai_the(None, False), "da_huy")
	la("đã giao", dce.trang_thai_the({"huy": 0}, True), "da_giao")
	la("chờ", dce.trang_thai_the({"huy": 0}, False), "cho")


def _tt(**k):
	d = {"huy": 0, "cach": dce.PT_THE, "con_lai": 1175000.0, "ma": "CHT2612D0008", "tong": 1175000.0, "da_chuyen": 0}
	d.update(k)
	return d


def _goi_link(tt, dung_duoc=True):
	loi = []
	with um.patch.object(dce, "tom_tat", lambda *a, **k: tt), um.patch.object(op, "dung_duoc", lambda c=None: dung_duoc), \
			um.patch.object(onepay_dat, "link_don", lambda ma: "https://thevagabondpatisserie.com/tra-the/%s?k=ab12" % ma), \
			um.patch.object(frappe, "throw", lambda m, *a, **k: (_ for _ in ()).throw(ValueError(m)), create=True):
		try:
			return dce.link_the("SO-8"), loi
		except ValueError as e:
			loi.append(str(e))
			return None, loi


@ca("v751 link thẻ của phiếu đặt chat: đúng đơn trả thẻ còn phải thu thì ra link /tra-the; đơn huỷ, đơn chọn cách khác, đã đủ tiền, OnePay đang tắt thì chặn có câu")
def _link_the():
	r, loi = _goi_link(_tt())
	la("link trang trả thẻ", (r[1] if r else None, loi), ("https://thevagabondpatisserie.com/tra-the/CHT2612D0008?k=ab12", []))
	for ten, tt, du, chu in (("huỷ", _tt(huy=1), True, "đã huỷ"), ("chuyển khoản", _tt(cach=dce.PT_CK), True, "không chọn Thẻ"),
			("đủ tiền", _tt(con_lai=0.0), True, "đã nhận đủ"), ("OnePay tắt", _tt(), False, "OnePay đang tắt")):
		r, loi = _goi_link(tt, du)
		dung("%s: %s" % (ten, loi), r is None and loi and chu in loi[0])


def _don(kho, ten, **p):
	from vagabond.khung.kiem_thu.thu_don_chat_erp_747 import _p

	kho.bang["Vagabond Don Hop Thu"][ten] = {"name": ten, "doctype": "Vagabond Don Hop Thu", "hoi_thoai": "HT-1",
		"trang_thai": "Đã lên đơn", "du_lieu": json.dumps(_p(**p)), "tong": 1175000, "khach": "KH-1",
		"ma_don": "CHT2612D0008", "phieu_dat": "SAL-ORD-8"}


@ca("v751 Gửi link thẻ đơn ERP: gửi khách link trang của đúng đơn, không xin mã QR, không gọi Pancake, câu không có số tài khoản; lưu link vào đơn, hội thoại sang Thanh toán")
def _gui_the():
	from vagabond import hop_thu_don as hd

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	_don(kho, "DHT-8", thanh_toan="the")
	gui, qr, pancake, khoa = [], [], [], []
	link = "https://thevagabondpatisserie.com/tra-the/CHT2612D0008?k=ab12"
	with Moi(kho) as hk, um.patch.object(dce, "link_the", lambda so: (_tt(con_lai=875000.0), link) if so == "SAL-ORD-8" else None), \
			um.patch.object(dce, "yeu_cau_qr", lambda *a: qr.append(a)), \
			um.patch.object(hk, "gui_trong_khoa", lambda ht, chu, ai, nguoi, k: gui.append(chu) or khoa.append(k) or {"ok": 1}), \
			um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), \
			_mo_dun_gia("thanh_toan", chuan_bi_yeu_cau=lambda *a: pancake.append(a), link_yeu_cau=lambda *a: pancake.append(a)):
		r = hd.gui_qr("DHT-8", "qr:DHT-8:k1")
	# v1085: khách nhận link trang của đơn, trên đó có nút sang /tra-the.
	import re

	link = r.get("link") or ""
	dung("link trang của đơn: " + link, re.fullmatch(r"https://order\.thevagabondpatisserie\.com/don-hang/CHT2612D0008-[2-9a-z]{8}", link))
	la("kết quả", (r.get("the"), r.get("so_tien"), r.get("lech")), (1, 875000, 300000))
	la("không xin QR, không Pancake", (qr, pancake), ([], []))
	dung("câu có mã đơn và link", gui and "CHT2612D0008" in gui[0] and link in gui[0])
	dung("câu không có số tài khoản", gui and not t.so_tai_khoan_trong(gui[0]))
	la("khoá gửi của nút", khoa, ["qr:DHT-8:k1"])
	d = kho.bang["Vagabond Don Hop Thu"]["DHT-8"]
	la("lưu link, hội thoại sang Thanh toán", (d.get("link_tt"), kho.bang["Vagabond Hoi Thoai"]["HT-1"].get("giai_doan")),
		(link, "Thanh toán"))


def _tk_va_rong(tk, loi_qr=None):
	"""Chạy yeu_cau_qr khi CHƯA khai tài khoản ảo theo đơn."""
	import sys
	import types

	luu, sepay, huy = [], [], []
	moi = Doi(insert=lambda **k: luu.append(dict(moi.du)))
	moi.du = {}
	moi.update = lambda d: moi.du.update(d)
	db = Doi(sql=lambda *a, **k: [], count=lambda *a, **k: 0, set_value=lambda dt, ten, o, v, *a, **k: huy.append((ten, v)))

	def ma_qr(tk_, tien, nd):
		if loi_qr:
			raise ValueError(loi_qr)
		return "000201|%s|%s|%s|%s" % (tk_.get("bank"), tk_.get("stk"), int(tien), nd)
	gia_tk = types.ModuleType("vagabond.tai_khoan")
	gia_tk.tk_cho = lambda nguon, diem: tk
	gia_qr = types.ModuleType("vagabond.qr_chuyen_khoan")
	gia_qr.ma_qr = ma_qr
	import vagabond
	cu = []
	with um.patch.dict(sys.modules, {"vagabond.tai_khoan": gia_tk, "vagabond.qr_chuyen_khoan": gia_qr}), \
			um.patch.object(vagabond, "tai_khoan", gia_tk, create=True), um.patch.object(vagabond, "qr_chuyen_khoan", gia_qr, create=True), \
			um.patch.object(dce, "_tk_va", lambda: ""), um.patch.object(dce, "_tao_don_sepay", lambda *a: sepay.append(a)), \
			um.patch.object(dce, "_quay", lambda: "D1", create=True), \
			um.patch.object(dce, "tom_tat", lambda *a, **k: _tt(cach=dce.PT_CK)), \
			um.patch.object(frappe, "db", db, create=True), \
			um.patch.object(frappe, "get_all", lambda *a, **k: [Doi(name="YC-CU", so_tien=1, vgb_het_han=None, tinh_trang="Cho thanh toan")], create=True), \
			um.patch.object(frappe, "new_doc", lambda dtp: moi, create=True), um.patch.object(dce, "now_datetime", lambda: BAY_GIO), \
			um.patch.object(frappe, "throw", lambda m, *a, **k: (_ for _ in ()).throw(ValueError(m)), create=True), \
			_mo_dun_gia("lib", sdt84=lambda s: s, cfg=lambda: Doi()):
		try:
			dce.yeu_cau_qr("SO-1", "0900000751", "Chị Thử")
		except ValueError as e:
			cu.append(str(e))
	return luu, sepay, huy, cu


@ca("v751 mã QR khi chưa có tài khoản ảo theo đơn: không gọi SePay, mã QR vào tài khoản nhận tiền của nguồn Chat tư vấn khách, nội dung đúng mã CHT, đúng số còn phải thu; yêu cầu cũ khác số bị huỷ; tài khoản lỗi thì chặn có câu")
def _tk_cong_ty():
	tk = {"bank": "MB", "bin": "970422", "stk": "000000751", "ten": "CONG TY KIEM"}
	luu, sepay, huy, loi = _tk_va_rong(tk)
	la("không gọi SePay, không lỗi", (sepay, loi), ([], []))
	dung("lưu một yêu cầu", len(luu) == 1)
	y = luu[0] if luu else {}
	la("ô yêu cầu", (y.get("noi_dung_ck"), y.get("so_tien"), y.get("stk_ao"), y.get("vgb_ngan_hang"), y.get("vgb_chu_tk"), y.get("tinh_trang")),
		("CHT2612D0008", 1175000.0, "000000751", "MB", "CONG TY KIEM", "Cho thanh toan"))
	la("chuỗi QR đúng tài khoản, số tiền, mã CHT", y.get("qr_text"), "000201|MB|000000751|1175000|CHT2612D0008")
	la("yêu cầu cũ khác số bị huỷ", huy, [("YC-CU", "Da huy")])
	luu, sepay, huy, loi = _tk_va_rong(tk, loi_qr="thiếu số tài khoản")
	dung("tài khoản lỗi: chặn có câu, không lưu: %s" % loi, loi and "Chưa dựng được mã QR" in loi[0] and not luu)


@ca("v751 nút mở app ngân hàng trên trang /tt: biết ngân hàng (MB) thì ra danh sách app, đường dẫn dl.vietqr.io mang đúng số tiền và nội dung mã CHT; ngân hàng lạ thì rỗng, không đoán")
def _app():
	from vagabond.ck_ban import app_theo_bin

	ds = app_theo_bin("970422", "000000751", 1175000, "CHT2612D0008")
	dung("có app", len(ds) >= 3)
	dung("mọi link dl.vietqr.io, đúng ngân hàng MB, số tiền, nội dung", all(x["link"].startswith("https://dl.vietqr.io/pay?")
		and "ba=000000751@mb" in x["link"] and "am=1175000" in x["link"] and "CHT2612D0008" in x["link"] for x in ds))
	dung("mỗi app có tên và cờ tự điền", all(x["ten"] and "tu_dien" in x for x in ds))
	la("ngân hàng lạ", app_theo_bin("999999", "000000751", 1175000, "CHT2612D0008"), [])
	la("không có BIN", app_theo_bin(None, "000000751", 1175000, "CHT2612D0008"), [])


@ca("v751 thẻ Tạo đơn: Thẻ qua link chỉ chọn được khi bật Lên đơn chat vào ERP; tắt thì vẫn khoá như đường Pancake")
def _tao_don_the():
	from vagabond import hop_thu_don as hd

	for bat, mong in ((1, 1), (0, 0)):
		kho = Kho(CD_BAT)
		_ht_mo(kho)
		with Moi(kho), um.patch.object(hd, "_erp_bat", lambda: bat), um.patch.object(hd, "so_dia_chi_cua", lambda k: [], create=True), \
				um.patch("vagabond.pickup.ds", lambda: [{"ma": "D1", "nhan": "Điểm D1"}], create=True), \
				um.patch.object(frappe.db, "has_column", lambda *a: False, create=True), \
				_mo_dun_gia("tang_qua_don", KHUNG_GIO=["13h - 15h"]):
			try:
				r = hd.mo_tao_don("HT-1")
			except Exception as e:  # noqa: BLE001
				dung("mở thẻ Tạo đơn: %s" % e, False)
				continue
		the = [x for x in r["thanh_toan"] if x["ma"] == "the"]
		la("bật ERP=%s: Thẻ qua link dùng được" % bat, (the[0]["dung"] if the else None, r["erp"]), (mong, bat))
		la("bật ERP=%s: Chuyển khoản luôn dùng được" % bat, [x["dung"] for x in r["thanh_toan"] if x["ma"] == "chuyen_khoan"], [1])


@ca("v751 trang /tt chạy thật trong node: đầu tiên chỉ app tự điền, bỏ link ngoài dl.vietqr.io; Codex #688: bấm Ngân hàng khác mở đủ app, không xoá danh sách")
def _tt_node():
	import subprocess
	from pathlib import Path

	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/tt_app_751.js"], cwd=str(goc), text=True, capture_output=True, timeout=60)
	dung("node: " + (r.stderr or r.stdout)[-400:], r.returncode == 0 and "TT751" in r.stdout)


@ca("v751 Codex #688 vòng 2: trong khoá (khoa=True) mọi lần đọc Sales Order của tom_tat, tom_tat_the là đọc có khoá (for update), để đơn vừa huỷ ở phiên khác không còn hiện 'cho'; ngoài khoá thì đọc thường")
def _doc_trong_khoa():
	doc = []

	def get_value(dt, ten, truong, as_dict=False, for_update=False, **k):
		doc.append((dt, bool(for_update)))
		return Doi(name="SO-8", vgb_cht_ma="CHT2612D0008", vgb_cht_tt=dce.PT_THE, rounded_total=100, grand_total=100, docstatus=1,
			status="To Deliver and Bill", customer="KH", customer_name="Chị Thử", per_billed=0)
	with um.patch("vagabond.ung_truoc_don.ds_phieu", lambda ten, khoa=False: []), \
			um.patch.object(frappe, "db", Doi(get_value=get_value), create=True):
		dce.tom_tat_the("SO-8", khoa=True)
		trong = list(doc)
		del doc[:]
		dce.tom_tat_the("SO-8")
		ngoai = list(doc)
	la("trong khoá: hai lần đọc phiếu đặt đều có khoá", trong, [(dce.SO, True), (dce.SO, True)])
	la("ngoài khoá: đọc thường", ngoai, [(dce.SO, False), (dce.SO, False)])
