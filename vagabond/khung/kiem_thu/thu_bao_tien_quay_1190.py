"""v1197 (anh Việt 29/12/2026): khách chuyển khoản cho quầy thì điện thoại người đứng quầy trong ca báo; tiền thẻ Shinhan kết toán,
tiền vào thẳng tài khoản công ty thì không; không ghi số dư. Dữ liệu giả, không gửi thông báo thật."""

import os
import subprocess
import sys
import types
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import bao_tien_quay as b
from vagabond import chiem_sao_ke, ma_bill
from vagabond.khung.kiem_thu.nen import ca, dung, la

MA = "TCVQ4PFX"
DS = [{"ma": "SALES", "quay": "", "ten_ngan": "Sales Online", "nhan_vien": []}, {"ma": "TCV", "quay": "TCV", "ten_ngan": "9TCV", "nhan_vien": ["q1@vi-du.test", "q2@vi-du.test"]},
	{"ma": "NVHTN", "quay": "NVHTN", "ten_ngan": "NVHTN", "nhan_vien": ["n1@vi-du.test"]}, {"ma": "MOI", "quay": "MOI", "ten_ngan": "Điểm mới", "nhan_vien": ["m1@vi-du.test"]}]


@ca("v1197 đọc nội dung: mã bill ở đâu cũng ra; đơn đặt trước VGB để thông báo đơn đủ tiền lo; không mã thì rỗng")
def _ma():
	la("mã", [b.ma_trong(x) for x in ("QR chuyen tcvq4pfx FT1", "VGBQ4PFX", "THE SHINHAN KET TOAN", None)], [(MA, False), ("VGBQ4PFX", False), ("", False), ("", False)])
	la("đơn đặt trước", [b.ma_trong("VGB2612E0042 ck"), b.ma_trong("khong ma", "VGB2612E0042"), b.ma_trong("VGB2612E0042 " + MA)], [("", True), ("", True), (MA, True)])
	la("mã SePay gửi riêng", b.ma_trong("khong ma", MA), (MA, False))


@ca("v1197 của điểm nào: theo quầy của bill, rồi tiền tố mã, rồi tài khoản riêng; tiền công ty, công nợ sỉ thì không của điểm nào")
def _diem():
	d = lambda *a: (b.diem_cua(*a, DS) or {}).get("ma")  # noqa: E731
	la("bill, mã, tài khoản", [d("VGBQ4PFX", "MOI", ""), d(MA, None, ""), d("NVHQ4PFX", None, ""), d("SOLQ4PFX", "", ""), d("VGBQ4PFX", None, "@diem:MOI"), d("", None, "@diem:TCV")],
		["MOI", "TCV", "NVHTN", "SALES", "MOI", "TCV"])
	la("không báo", [d("", None, x) for x in ("", "@mac_dinh", "@phieu_cong_no", "@rieng_don", "@diem:LA")] + [d("VGBQ4PFX", None, "")], [None] * 6)


@ca("v1197 chữ: mã và số tiền đứng đầu, nói đủ hay thiếu, không số dư, không tên khách")
def _chu():
	la("đủ, thiếu", (b.chu(MA, 185000, "9TCV", 185000, 185000), b.chu(MA, 100000, "9TCV", 185000, 100000)),
		((MA + " 185.000 đ", "Khách đã chuyển khoản đủ tại 9TCV."), (MA + " 100.000 đ", "Khách vừa chuyển khoản tại 9TCV, bill còn thiếu 85.000 đ.")))
	la("chưa lưu, không mã", (b.chu(MA, 185000, "9TCV")[1], b.chu("", 185000, "9TCV")),
		("Khách vừa chuyển khoản tại 9TCV. Xem đủ tiền rồi chốt bill.", ("Nhận 185.000 đ", "Khách chuyển khoản tại 9TCV, không ghi mã bill. Mở Bán tại quầy, bấm Dò tiền chuyển khoản.")))
	dung("tiêu đề không quá 20 chữ", len(b.chu(MA, 9850000, "")[0]) <= 20)


class _G(dict):
	__getattr__ = dict.get


def _luot(mo_ta=MA, gio=10, cache=None, chia=(), trong_ca=("q2@vi-du.test",), bill=None, khoa="", nhan=0, sao_ke=None, khong_quay=(), **g):
	import vagabond
	from vagabond import chuong_chat, diem_ban, doi_soat_ck, thong_bao

	bh = types.ModuleType("vagabond.ban_hang")  # bản thật nạp requests ở đầu tệp, CI không có
	dong = [{"ten": "BT-1", "mo_ta": sao_ke or mo_ta, "tien": nhan}]
	bh._sepay_bill = lambda m: chiem_sao_ke.danh_dau_nhieu_ma(*chiem_sao_ke.cong_tien(dong, [m], ma_bill.RE_MA), dong).get(m) or {}
	from vagabond import thanh_toan_nhieu as ttn
	from vagabond.khung.kiem_thu.thu_su_co_290 import nap

	bh._can_ck = nap("ban_hang.py", "_can_ck", {"flt": lambda x: float(x or 0)})
	tin = []
	gd = _G(dict({"deposit": 185000, "description": mo_ta, "docstatus": 1}, **g))
	gia = NS(cache=lambda: cache, db=NS(get_value=lambda *a, **k: gd), utils=NS(now_datetime=lambda: NS(hour=gio)),
		get_all=lambda dt, **k: ([_G(bill)] if bill else []) if dt == b.SI else [u for u in k["filters"]["name"][1] if u != "q1@vi-du.test" or gio != 11])
	with patch.object(ttn, "dong_cua", lambda n: list(chia)), patch.object(b, "frappe", gia), patch.object(diem_ban, "ds", lambda *a: DS), patch.object(doi_soat_ck, "bang_dau_he", lambda: [{"dau": "Q1GIA", "khoa": khoa}] if khoa else []), \
		patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), patch.object(chuong_chat, "_sales", lambda: ["s1@vi-du.test"]), \
		patch.object(b, "qua_cua", lambda u: u not in khong_quay), \
		patch.object(chuong_chat, "_dang_lam", lambda n: set(trong_ca)), patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}):
		return b.bao("BT-1"), tin


@ca("v1197 ai nhận: người của đúng điểm đang trong ca; không ai trong ca thì cả điểm; ngoài giờ không đánh thức; điểm Sales là vai Sales; tài khoản đã khoá thì thôi")
def _ai():
	ai = lambda **k: [x[0] for x in _luot(**k)[1]]  # noqa: E731
	la("trong ca, cả điểm", (ai(), ai(trong_ca=("n1@vi-du.test",))), (["q2@vi-du.test"], ["q1@vi-du.test", "q2@vi-du.test"]))
	la("ngoài giờ", (ai(gio=23, trong_ca=()), ai(gio=22), ai(gio=6, trong_ca=())), ([], ["q2@vi-du.test"], []))
	la("Sales", ai(mo_ta="SOLQ4PFX"), ["s1@vi-du.test"])
	la("tài khoản đã khoá", ai(gio=11, trong_ca=()), ["q2@vi-du.test"])
	hai = ("q1@vi-du.test", "q2@vi-du.test")
	la("v1405: người không được tính tiền thì thôi; cả ca không ai được thì vẫn báo cả ca", (ai(trong_ca=hai, khong_quay=("q1@vi-du.test",)), ai(trong_ca=hai, khong_quay=hai)), (["q2@vi-du.test"], list(hai)))


HAI = "Khách ghi hai mã trong một lần chuyển tại 9TCV. Đối soát tay trước khi chốt bill."


@ca("v1197 không báo: tiền ra, dòng đã huỷ, tiền thẻ kết toán, khách sỉ, đơn đặt trước")
def _khong():
	la("không báo", [_luot(**k)[1] for k in ({"deposit": 0}, {"docstatus": 2}, {"mo_ta": "THE SHINHAN KET TOAN"}, {"mo_ta": "Q1GIA no thang 11", "khoa": "@phieu_cong_no"}, {"mo_ta": "VGB2612E0042 Q1GIA", "khoa": "@diem:TCV"})], [[]] * 5)
	la("có tài khoản riêng của điểm mà không mã thì báo", _luot(mo_ta="Q1GIA 1 QR", khoa="@diem:TCV")[1][0][1:],
		("Nhận 185.000 đ", b.chu("", 185000, "9TCV")[1], "/ban-tai-quay", "tien-quay-BT-1"))
	la("bill đã lưu, còn thiếu", _luot(bill={"name": "SI", "vgb_quay": "TCV", "grand_total": 200000}, nhan=185000)[1][0][2], "Khách vừa chuyển khoản tại 9TCV, bill còn thiếu 15.000 đ.")
	du = {"name": "SI", "vgb_quay": "TCV", "grand_total": 185000}
	chia = lambda ck: [{"pt": p, "so_tien": n} for p, n in (("Tiền mặt", 200000 - ck), ("Chuyển khoản", ck)) if n]  # noqa: E731
	nua = {"name": "SI", "vgb_quay": "TCV", "grand_total": 200000}
	la("trả nửa tiền mặt: chỉ đòi phần chuyển khoản; bill không chia phần chuyển khoản nào thì không nói đủ", [_luot(bill=nua, nhan=n, chia=chia(ck))[1][0][2] for n, ck in ((150000, 150000), (100000, 150000), (150000, 0))],
		["Khách đã chuyển khoản đủ tại 9TCV.", "Khách vừa chuyển khoản tại 9TCV, bill còn thiếu 50.000 đ.", "Khách vừa chuyển khoản tại 9TCV. Xem đủ tiền rồi chốt bill."])
	for ten, k in (("lần này", {"mo_ta": MA + " TCVX5MNP"}), ("lần trước", {"sao_ke": MA + " VGBX5MNP"})):
		la(ten + " ghi hai mã: không nói đủ hay thiếu", _luot(bill=du, nhan=185000, **k)[1][0][2], HAI)
	la("bill ở quầy và đơn đặt trước: báo quầy đối soát tay", _luot(bill=du, nhan=185000, mo_ta=MA + " VGB2612E0042")[1][0][2], HAI)
	la("mã đơn SePay gửi riêng", _luot(bill=du, nhan=185000, vgb_ma_sepay="VGB2612E0042")[1][0][2], HAI)
	la("hai mã, bill chưa lưu", _luot(mo_ta=MA + " TCVX5MNP")[1][0][2], HAI)
	la("một mã ghi hai lần vẫn là đủ", _luot(mo_ta=MA + " " + MA, bill=du, nhan=185000)[1][0][2], "Khách đã chuyển khoản đủ tại 9TCV.")


@ca("v1197 mỗi dòng tiền báo một lần: SePay gửi lại thì thôi, bộ nhớ đệm hỏng thì vẫn báo; giao dịch cũ hay không rõ giờ thì không báo lại")
def _mot_lan():
	class Kho(dict):
		def make_key(self, k):
			return k

		def set(self, k, v, nx=None, ex=None):
			if nx and k in self:
				return None
			self[k] = (v, ex)
			return True
	kho = Kho()
	la("theo mã giao dịch", (len(_luot(cache=kho, transaction_id="SEPAY-9")[1]), "vgb:bao_tien_quay:SEPAY-9" in kho), (1, True))
	la("hai lượt", [len(_luot(cache=kho)[1]) for _ in range(2)], [1, 0])
	la("hỏng bộ nhớ đệm", len(_luot(cache=object())[1]), 1)
	kho2 = Kho()
	la("không có người nhận thì chưa giành", (_luot(cache=kho2, gio=23, trong_ca=())[1], dict(kho2)), ([], {}))
	import datetime as dt

	nay = dt.datetime(2026, 12, 29, 0, 10)
	with patch.object(b, "frappe", NS(utils=NS(get_datetime=lambda v: v))):
		la("còn mới", [b.con_moi(nay - dt.timedelta(minutes=p), nay) for p in (0, 29, 30, 31, 60 * 24 * 30)] + [b.con_moi(None, nay)], [True, True, True, False, False, False])


@ca("v1197 webhook: tiền vào xếp một việc sau khi lưu, tiền ra thì không, hỏng thì không ném ra SePay")
def _webhook():
	xep, tien = [], [185000]
	db = NS(get_value=lambda *a, **k: tien[0])
	with patch.object(b, "frappe", NS(db=db, enqueue=lambda m, **k: xep.append((m, k["ma_bt"], k["job_id"], k["enqueue_after_commit"], k["deduplicate"])))):
		b.khi_co_giao_dich("BT-1")
		tien[0] = 0
		b.khi_co_giao_dich("BT-2")
	la("một việc", xep, [("vagabond.bao_tien_quay.bao", "BT-1", "bao_tien_quay:BT-1", True, True)])
	loi = []

	def hong(*a, **k):
		raise RuntimeError("hỏng")
	with patch.object(b, "frappe", NS(db=NS(get_value=hong), get_traceback=lambda: "", log_error=lambda *a: loi.append(1))):
		b.khi_co_giao_dich("BT-3")
	la("ghi lỗi, không ném", loi, [1])
	goc = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
	s = open(os.path.join(goc, "sepay.py"), encoding="utf-8").read()
	dung("webhook gọi sau khi đã lưu", s.count("bao_tien_quay.khi_co_giao_dich(bt.name)") == 1 and s.index("bao_tien_quay.khi_co_giao_dich(bt.name)") > s.index("bt.submit()"))


def _ham_ban_hang(sao_ke, tim):
	"""Nạp đúng các hàm thật của ban_hang.py (tệp đó nạp requests ở đầu nên không import ở đây)."""
	from vagabond import khop_tien
	from vagabond.khung.kiem_thu.thu_su_co_290 import nap

	g = {"frappe": NS(db=NS(sql=lambda q, p=None, **k: [_G(x) for x in sao_ke])), "RE_MA_BILL": ma_bill.RE_MA, "chiem_sao_ke": chiem_sao_ke, "khop_tien": khop_tien,
		"cint": lambda x: int(x or 0), "flt": lambda x: float(x or 0), "nowdate": lambda: "2026-12-29", "now_datetime": lambda: None, "_kiem_quyen_ban": lambda: None,
		"_gd_chua_ai_nhan": lambda n: [], "_phut_trong_ngay": lambda x: None}
	with patch.dict(sys.modules, {"frappe.utils": types.SimpleNamespace(add_days=lambda d, n: d)}):
		for ten in ("_sepay_theo_ma_bill", "_sepay_bill", "pos_kiem_sepay"):
			nap("ban_hang.py", ten, g)
		return tim(g)


def _gd(ten, tien, mo_ta, tc=""):
	return {"name": ten, "deposit": tien, "description": mo_ta, "reference_number": tc}


@ca("v1197 màn QR: một lần chuyển ghi hai mã thì KHÔNG báo đủ mà mời đối soát tay; khoản ghi một mã vẫn tính, đủ thì báo đủ; tiền cho cửa ghi sổ giữ nguyên")
def _qr():
	hoi = lambda ds, tien=185000, ma=MA: _ham_ban_hang(ds, lambda g: g["pos_kiem_sepay"](ma, tien))  # noqa: E731
	gon = lambda r: (r["nhan"], r["du"], r.get("nhieu_ma", 0), r.get("nhan_chung", 0))  # noqa: E731
	hai = _gd("B1", 370000, MA + " TCVX5MNP")
	la("hai mã, cả hai bill", [gon(hoi([hai], ma=m)) for m in (MA, "TCVX5MNP")], [(0, 0, 1, 370000)] * 2)
	la("mã thứ hai ở ô tham chiếu, đơn đặt trước", [gon(hoi([x])) for x in (_gd("B1", 185000, MA, "TCVX5MNP"), _gd("B1", 185000, MA + " VGB2612E0042"))], [(0, 0, 1, 185000)] * 2)
	la("một mã, ghi hai lần", [gon(hoi([x])) for x in (_gd("B1", 185000, MA), _gd("B1", 185000, MA, MA))], [(185000, 1, 0, 0)] * 2)
	la("khoản rõ thiếu, khoản rõ đủ", [gon(hoi([hai, _gd("B2", n, MA)])) for n in (100000, 185000)], [(100000, 0, 1, 370000), (185000, 1, 0, 0)])
	la("chưa có gì", gon(hoi([])), (0, 0, 0, 0))

	def ghi_so(g):
		mot, hai_ma = g["_sepay_bill"](MA), g["_sepay_theo_ma_bill"]([MA, "TCVX5MNP"])
		return (mot["nhan"], mot["gd"]), {m: (o["nhan"], o["gd"], o["nhieu_ma"]) for m, o in hai_ma[0].items()}, [x["ten"] for x in hai_ma[1]]
	la("nhan và gd như cũ", _ham_ban_hang([hai], ghi_so), ((370000, ["B1"]), {MA: (0, [], 1), "TCVX5MNP": (0, [], 1)}, ["B1"]))
	la("đường khớp khác không có dấu thì coi là rõ", [chiem_sao_ke.phan_ro(x) for x in ({"nhan": 5, "gd": ["B"]}, None)], [(5.0, ["B"], 0), (0.0, [], 0)])


@ca("v1197 bấm thông báo và hai màn QR chạy app thật (hanh_vi/bao_tien_quay_1190.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "bao_tien_quay_1190.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
