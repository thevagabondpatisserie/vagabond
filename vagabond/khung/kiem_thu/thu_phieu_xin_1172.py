# -*- coding: utf-8 -*-
"""v1172 yêu cầu điều chuyển (anh Việt 28/12/2026): một phép tính "còn thiếu" cho mọi nơi, ai được
thu lại, báo không giao, xin kho khác, và màn hình. Ghi sổ thật: kiem_that/thu_kho_nen_1172.py."""
import json
import os
import subprocess
import types
from unittest.mock import patch

import frappe

from vagabond import phieu_xin as px
from vagabond import xuat_kho
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return str(e) or type(e).__name__
	return ""


@ca("v1172 còn thiếu theo đơn vị kho: giao một phần, nhận thiếu, giao bù, thu lại, giao dư không ra số âm")
def _con():
	for nhan, vao, mong in (("chưa giao", (20, 0), 20), ("giao 5", (20, 5), 15), ("giao đủ", (20, 20), 0), ("giao dư", (20, 25), 0),
			("giao đủ, khai thiếu 4", (10, 10, 4), 4), ("đã giao bù 4", (10, 10, 4, 0, 4), 0), ("thu lại 6 sau khi giao 5", (20, 5, 0, 6), 9),
			("thu lại hết", (20, 5, 0, 15), 0), ("chuyến bù cũng nhận thiếu: trả 10 rồi trả thêm 4", (10, 10, 14, 0, 10), 4), ("trả đủ 10, bù 10, nhận đủ", (10, 10, 10, 0, 10), 0), ("phiếu chuyển vừa huỷ, phiếu trả của nó còn đếm được", (10, 0, 4), 10), ("300 Thùng ghi 300.000 cái, giao 200 cái", (300000, 200), 299800)):
		la(nhan, px.con_thieu(*vao), mong)


@ca("v1172 nghi nhầm đơn vị: chỉ khi xin theo đơn vị lớn và gấp hơn 10 lần mức thường; không có mốc thì không đoán")
def _nghi():
	for nhan, vao, mong in (("300 Thùng dĩa", (300000, 1000, 5000), True), ("đúng 10 lần", (50000, 1000, 5000), False), ("đơn vị kho", (300000, 1, 5000), False),
			("chưa có mốc", (300000, 1000, 0), False)):
		la(nhan, px.nghi_nham(*vao), mong)


@ca("v1172 nhiều nơi cùng xin mà không đủ: nơi cần sớm lấy trước, tổng chia không quá tồn")
def _chia():
	cho = [{"phieu": "P2", "con": 6, "can_ngay": "2026-12-30", "lap": "1"}, {"phieu": "P1", "con": 6, "can_ngay": "2026-12-29", "lap": "2"},
		{"phieu": "P3", "con": 6, "can_ngay": None, "lap": "0"}]
	la("tồn 9", px.chia_theo_ngay(9, cho), {"P1": 6, "P2": 3, "P3": 0})
	la("tồn âm coi như hết", px.chia_theo_ngay(-4, cho), {"P1": 0, "P2": 0, "P3": 0})


@ca("v1172 phần nối vào phiếu chuyển: không quá số ERPNext cho nối, phần từng khai thiếu đi bằng ô giao bù")
def _noi():
	d = {"ten": "R", "ma": "A", "phieu": "P"}
	la("giao 10, trả 4", [(x["con"], x["bu"]) for x in px._de_noi([dict(d, con=4, xin=10, dat=10)])], [(4, 1)])
	la("giao 8, trả 3: còn 5, nối được 2", [(x["con"], x["bu"]) for x in px._de_noi([dict(d, con=5, xin=10, dat=8)])], [(2, 0), (3, 1)])
	la("chưa giao", [(x["con"], x["bu"]) for x in px._de_noi([dict(d, con=10, xin=10, dat=0)])], [(10, 0)])


@ca("v1172 quyền: người lập phiếu và quản lý kho thu lại; chỉ người giữ kho xuất có vai xuất kho mới báo không giao")
def _quyen():
	kho_vai = sorted(xuat_kho.VAI_XUAT)[0]

	def hoi(toi, vai, giu, duyet=False, chu="chu@example.com"):
		with patch.object(px, "_vai", lambda: set(vai)), patch.object(xuat_kho, "_kho_phu_trach", lambda *a: giu), \
				patch.object(xuat_kho, "duoc_duyet", lambda: duyet), patch.object(frappe, "session", types.SimpleNamespace(user=toi)):
			return px._quyen_tren(chu, "KHO A")
	la("người lập", hoi("chu@example.com", [], []), (True, False))
	la("người giữ kho xuất", hoi("kho@example.com", [kho_vai], ["KHO A"]), (False, True))
	la("giữ kho khác", hoi("kho@example.com", [kho_vai], ["KHO B"]), (False, False))
	la("giữ kho mà không có vai xuất", hoi("kho@example.com", [], ["KHO A"]), (False, False))
	la("người ngoài", hoi("la@example.com", ["Sales User"], []), (False, False))
	la("quản lý kho", hoi("ql@example.com", [kho_vai], [], duyet=True), (True, True))


@ca("v1172 ba cửa ghi: sai người hay thiếu lý do thì dừng TRƯỚC khi ghi")
def _cua():
	doc = types.SimpleNamespace(owner="chu@example.com", set_from_warehouse="KHO A", items=[], set_warehouse="KHO B")
	ghi = []

	def goi(quyen, ham):
		with patch.object(px, "_doc_phieu", lambda n: doc), patch.object(px, "_quyen_tren", lambda *a: quyen), \
				patch.object(px, "_chon_dong", lambda *a: ghi.append(1)), patch.object(px, "_ghi_bo", lambda *a: ghi.append(2)), \
				patch.object(frappe, "db", types.SimpleNamespace(exists=lambda *a: "KHO", commit=lambda: None)):
			return _nem(ham)
	dung("thu lại", "người lập phiếu" in goi((False, True), lambda: px.thu_lai("P")))
	dung("không giao, sai người", "giữ kho xuất" in goi((True, False), lambda: px.khong_giao("P", "hết")))
	dung("không giao, thiếu lý do", "lý do" in goi((False, True), lambda: px.khong_giao("P", "  ")))
	dung("xin kho khác", "người lập phiếu" in goi((False, False), lambda: px.xin_kho_khac("P", "KHO C")))
	dung("xin lại chính kho đó", "kho khác" in goi((True, True), lambda: px.xin_kho_khac("P", "KHO A")))
	dung("xin từ kho nhận", "kho khác" in goi((True, True), lambda: px.xin_kho_khac("P", "KHO B")))
	la("chưa ghi gì", ghi, [])


@ca("v1172 số gửi lên đọc lại dưới khoá: món vừa giao đủ hay số quá phần còn thiếu thì báo mở lại phiếu")
def _chon():
	con = [{"ten": "R1", "ma": "A", "ten_mon": "Món A", "dvt": "Cái", "con": 7}, {"ten": "R2", "ma": "B", "ten_mon": "Món B", "dvt": "Cái", "con": 2}]
	hoi = []

	def goi(dong, ds=con):
		with patch.object(px, "dong_con", lambda **k: hoi.append(k.get("khoa")) or ds):
			return px._chon_dong("P", dong)
	la("để trống là mọi món", [(d["ten"], sl) for d, sl in goi(None)], [("R1", 7), ("R2", 2)])
	la("chọn một phần", [(d["ten"], sl) for d, sl in goi(json.dumps([{"ten": "R1", "sl": 3}]))], [("R1", 3)])
	dung("quá số", "chỉ còn 7" in _nem(lambda: goi(json.dumps([{"ten": "R1", "sl": 8}]))))
	dung("số 0", "chỉ còn 7" in _nem(lambda: goi(json.dumps([{"ten": "R1", "sl": 0}]))))
	dung("món đã giao đủ", "giao đủ" in _nem(lambda: goi(json.dumps([{"ten": "R9", "sl": 1}]))))
	dung("hết món chờ", "không còn món nào" in _nem(lambda: goi(None, [])))
	la("lần nào cũng đọc dưới khoá", set(hoi), {True})


class _Dong(dict):
	__getattr__ = dict.get


@ca("v1172 hai người cùng giao bù: người chờ khoá đọc được phần người trước vừa giao, dù câu đọc thường còn thấy bản chụp cũ")
def _bu_cung_luc():
	"""Cơ sở dữ liệu giả theo REPEATABLE READ: câu thường thấy bản chụp cũ, câu for update thấy số mới nhất."""
	def goi(bu_moi, dat_moi=10, tra=4, **k):
		def sql(cau, *a, **kw):
			moi = cau.rstrip().endswith("for update")
			if "from `tabMaterial Request Item`" in cau:
				dat = dat_moi if moi else 10
				if "i.stock_qty > i.ordered_qty" in cau and dat >= 10 and "R" not in a[0]["tra"]:
					return []
				return [_Dong(ten="R", phieu="P", ma="A", xin=10, dat=dat, bo=0, bu=bu_moi if moi else 0, tt="Partially Received")]
			if "vgb_tra_thieu_cua" in cau:
				return [_Dong(ten="R", sl=tra)]
			return []
		with patch.object(px, "_co_o", lambda: True), patch.object(frappe, "db", types.SimpleNamespace(sql=sql)):
			return [(d["ten"], d["con"]) for d in px.dong_con(phieu="P", **k)]
	la("chưa ai giao bù", goi(0, khoa=True), [("R", 4.0)])
	la("người trước vừa giao bù 4", goi(4, khoa=True), [])
	la("xem màn thì đọc thường", goi(4), [("R", 4.0)])
	la("phiếu chuyển đủ 10 vừa bị huỷ trong lúc chờ khoá: phiếu xin chờ lại 10", goi(0, dat_moi=0, tra=0, khoa=True), [("R", 10.0)])


@ca("v1172 ghi sổ phiếu chuyển cộng phần giao bù lên đúng dòng yêu cầu, huỷ thì trừ; dòng thường không đụng")
def _cong_bu():
	def goi(tt, dong):
		ghi = []
		with patch.object(frappe, "db", types.SimpleNamespace(sql=lambda c, a=None, **k: ghi.append(a))):
			px.khi_ghi_so_chuyen(_Dong(docstatus=tt, items=dong))
		return ghi
	dong = [{px.O_BU: "R2", "transfer_qty": 1}, {px.O_BU: "R1", "transfer_qty": 3}, {"transfer_qty": 9}, {px.O_BU: "R1", "transfer_qty": 1}]
	la("ghi sổ", goi(1, dong), [(4.0, "R1"), (1.0, "R2")])
	la("huỷ", goi(2, dong), [(-4.0, "R1"), (-1.0, "R2")])
	la("phiếu thường", goi(1, [{"transfer_qty": 9}]), [])


@ca("v1172 trả nhà cung cấp: chốt giao dịch TRƯỚC khi khoá phiếu nhập, câu khoá là câu đầu tiên sau đó, đọc số đã trả SAU khoá, trả quá thì không lập phiếu")
def _tra_cung_luc():
	from vagabond import tra_ncc
	thu_tu = []

	def bao(cau, *a, **k):
		raise ValueError(cau)
	goc = types.SimpleNamespace(name="PN", docstatus=1, get=lambda k: None, items=[_Dong(name="D1", item_code="A", qty=10, stock_qty=10, conversion_factor=1)])

	def lay(dt, ten, **k):
		thu_tu.append("đọc phiếu")
		return goc

	def sql(cau, *a, **k):
		if cau.endswith("for update"):
			thu_tu.append("khoá")
			return [("PN",)]
		thu_tu.append("đọc số đã trả")
		return [_Dong(goc="D1", ma="A", sl_kho=-6)]
	with patch.object(tra_ncc, "_kiem_quyen", lambda: None), patch.object(frappe, "get_doc", lay), patch.object(frappe, "throw", bao), \
			patch.object(frappe, "db", types.SimpleNamespace(commit=lambda: thu_tu.append("chốt"), sql=sql)):
		try:
			tra_ncc.luu(phieu="PN", ly_do=tra_ncc.LY_DO[0], dong=json.dumps([{"dong": "D1", "sl": 6}]))
			loi = ""
		except ValueError as e:
			loi = str(e)
	dung("báo trả quá: " + loi, "vượt quá" in loi)
	la("thứ tự", thu_tu, ["chốt", "khoá", "đọc phiếu", "đọc số đã trả"])


@ca("v1172 một nguồn: không nơi nào khác tự lấy số xin trừ số đã giao của yêu cầu điều chuyển")
def _mot_nguon():
	goi = {"kho_san_xuat.py", "ton_toi_thieu.py", "tu_chuyen_nvl.py", "viec_can_lam.py", "viec_he_thong.py", "xuat_kho.py"}
	la("các nơi hỏi đang chờ bao nhiêu đều gọi phieu_xin", {f for f in goi if "phieu_xin" not in open(os.path.join(GOC, f), encoding="utf-8").read()}, set())


_KQ = {}


def _kq():
	if not _KQ:
		r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "phieu_xin_1172.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v1172 màn phiếu xin: thấy món nào đã giao, còn thiếu, kho nào có; không còn nút Đã nhận hàng; người chỉ xem không thấy nút sửa")
def _man():
	k = _kq()
	la("đủ chữ, đủ nút, bỏ nút cũ", k["man"], {"chu": [], "nut": [], "nut_cu": False})
	la("người chỉ xem", k["nguoi_xem"], [])
	la("đã giao đủ thì hết nút Soạn hàng", k["du"], False)
	la("đọc lỗi thì báo, không giả là đã đủ", k["loi"], [False, True])


@ca("v1172 màn phiếu xin: ba nút gửi đúng món, đúng số còn thiếu; không ghi lý do thì không gửi; xin kho khác chỉ lấy phần kho đó có")
def _nut():
	k = _kq()
	con = [{"ten": "R1", "sl": 15}, {"ten": "R2", "sl": 300000}]
	la("thu lại", (k["thu"]["name"], json.loads(k["thu"]["dong"]), k["doc_lai"]), ("YC-GIA", con, 2))
	la("không giao", (k["khong_trong"], k["khong"]["ly_do"], json.loads(k["khong"]["dong"])), (0, "hết hàng", con))
	la("kho để chọn", k["lua_chon"], [["Kho Lab - GIA", "Món A 9 Cái"]])
	la("xin kho khác", (k["khac"]["kho"], json.loads(k["khac"]["dong"])), ("Kho Lab - GIA", [{"ten": "R1", "sl": 9}]))


@ca("v1172 soạn hàng và lập phiếu xin: số điền không quá tồn, món nghi nhầm để 0; nhắc món đang chờ và số xin nhầm đơn vị; xem được hơn 8 phiếu")
def _soan():
	k = _kq()
	la("số điền", k["so_soan"], [9, 15, 0, 0])
	la("nhắc", k["nhac"], [True] * 4)
	la("đổi về đơn vị kho giữ số đã gõ", k["doi_dvt"], ["Cái", 300, 1])
	la("bỏ món đã xin, món khác còn", k["bo"], [True, ["B"]])
	la("4 thẻ, còn lại tìm trong bảng có ô tìm đủ 11 phiếu", k["tim"][:3], [4, 11, True])
	la("chọn phiếu ngoài 4 thẻ: nạp đúng phiếu, phiếu đang chọn hiện thêm một thẻ", k["tim"][3:], ["YC-10", 5, ["YC-10"]])
