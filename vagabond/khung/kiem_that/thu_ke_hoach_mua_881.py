"""v881 Kế hoạch mua hàng: hao sơ chế và tồn Kho tổng, ca tích hợp trên ERPNext thật.

Dùng lại thế giới thử của ca v859 (mùa vụ thử, mã thử, kho thử đóng vai Kho tổng):
  - ô Hao sơ chế (%) có trên mã hàng sau migrate;
  - nguyên liệu chỉ trừ tồn của Kho tổng, hàng nằm ở kho khác không được trừ;
    bán thành phẩm vẫn trừ tồn mọi kho;
  - luu_hao ghi đúng một ô của đúng mã thử, kế hoạch cộng phần hao vào số cần,
    số thiếu; phiếu yêu cầu mua lập theo số đã cộng hao;
  - số sai, mã lạ, mã ngưng dùng, tài khoản không có quyền mua đều bị chặn.

Ca chỉ ghi lên mã hàng thử của chính nó. Số mã hàng THẬT đang có hao và mốc sửa
cuối của danh mục hàng ngoài ca được đo trước và sau để chứng minh giữ nguyên.
Savepoint của nen.py, không commit.
"""
import json

import frappe
from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as nhap
from vagabond import ke_hoach_mua as kh
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ke_hoach_mua_859 import GIA, _du_ban, _khung, _nem, _nvl, _phieu_cua, _the_gioi


def _nhap_kho(w, ma, sl, kho):
	d = nhap(item_code=ma, qty=sl, company=w.cty, to_warehouse=kho, rate=GIA, do_not_save=True)
	d.insert()
	nen._DA_TAO.append(("Stock Entry", d.name))
	d.submit()


def _kho_khac(w):
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	return _kho_rieng(w.cty, "881-BEP")[0]


def _hang_that(w):
	"""Dấu vết của danh mục hàng NGOÀI ca: số mã có hao, tổng hao, mốc sửa cuối.
	Chỉ phép tổng hợp, không đọc nội dung mã nào."""
	cua_ca = [w.b, w.h, w.p, w.n1, w.n2]
	r = frappe.db.sql(
		"select count(*), coalesce(sum(`%s`), 0), max(modified) from `tabItem` where name not in %%(m)s and `%s` > 0" % (kh.O_HAO, kh.O_HAO),
		{"m": cua_ca})[0]
	return int(r[0]), float(r[1]), str(r[2] or "")


@ca("v881 bench: ô Hao sơ chế có trên mã hàng sau migrate; nguyên liệu chỉ trừ tồn Kho tổng, bán thành phẩm vẫn trừ tồn mọi kho")
def _():
	dung("mã hàng có ô Hao sơ chế", frappe.get_meta("Item").has_field(kh.O_HAO))
	# Dựng ĐỦ hai kho trước phiếu nhập đầu tiên: ERPNext nhớ bản đồ kho, tài khoản
	# của lượt chạy sau phiếu kho đầu, kho tạo sau đó bị báo chưa gắn tài khoản.
	w = _the_gioi(ton_nvl1=0)
	bep = _kho_khac(w)
	_nhap_kho(w, w.n1, 300, w.kho)  # Kho tổng của ca
	_nhap_kho(w, w.n1, 200, bep)    # nguyên liệu đã nằm ở bếp
	_nhap_kho(w, w.p, 1200, bep)   # bán thành phẩm bếp đã làm sẵn
	with _khung(w):
		_du_ban(w, b=10, h=5)      # 16 bánh còn phải làm
		kq = kh.xem(w.mua)
		n1, n2 = _nvl(kq, w.n1), _nvl(kq, w.n2)
		la("nguyên liệu: cần 800, Kho tổng 300 (200 ở bếp không trừ), thiếu 500", (n1["can"], n1["ton"], n1["thieu"]), (800.0, 300.0, 500.0))
		p = kq["btp"][0]
		la("bán thành phẩm: cần 3200, bếp có 1200, làm thêm 2000", (p["can"], p["ton"], p["lam"]), (3200.0, 1200.0, 2000.0))
		la("nguyên liệu của bán thành phẩm theo phần làm thêm: 2 lần x 300", round(n2["can"], 3), 600.0)


@ca("v881 bench: lưu hao sơ chế ghi đúng mã thử, kế hoạch và phiếu yêu cầu mua theo số đã cộng hao; số sai, mã lạ, mã ngưng dùng, người không có quyền mua bị chặn; danh mục hàng thật giữ nguyên")
def _():
	w = _the_gioi(ton_nvl1=300)
	vet = _hang_that(w)
	so_cai, so_kho = frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")
	with _khung(w):
		_du_ban(w, b=10, h=5)
		la("chưa khai hao: 0", _nvl(kh.xem(w.mua), w.n1)["hao"], 0.0)
		la("lưu 10%", kh.luu_hao(w.n1, "10"), {"ok": 1, "ma": w.n1, "hao": 10.0})
		la("ô trên mã hàng thử", float(frappe.db.get_value("Item", w.n1, kh.O_HAO)), 10.0)
		kq = kh.xem(w.mua)
		n1, n2 = _nvl(kq, w.n1), _nvl(kq, w.n2)
		la("cần 800 + 10% = 880, tồn 300, thiếu 580", (n1["can"], n1["hao"], round(n1["can_hao"], 3), round(n1["thieu"], 3)), (800.0, 10.0, 880.0, 580.0))
		la("nguyên liệu khác không đổi", (n2["hao"], round(n2["thieu"], 3)), (0.0, 960.0))
		dung("số quá 100 bị chặn", "từ 0 tới 100" in _nem(lambda: kh.luu_hao(w.n1, 150)))
		dung("số âm bị chặn", "từ 0 tới 100" in _nem(lambda: kh.luu_hao(w.n1, -5)))
		dung("chữ bị chặn", "phải là số" in _nem(lambda: kh.luu_hao(w.n1, "nhiều")))
		dung("mã lạ bị chặn", "Không thấy nguyên liệu" in _nem(lambda: kh.luu_hao("KHONG-CO-MA-NAY-881", 5)))
		dung("mã rỗng bị chặn", "Không thấy nguyên liệu" in _nem(lambda: kh.luu_hao("", 5)))
		la("sau các lần bị chặn ô vẫn 10", float(frappe.db.get_value("Item", w.n1, kh.O_HAO)), 10.0)
		frappe.db.set_value("Item", w.n2, "disabled", 1, update_modified=False)
		dung("mã ngưng dùng bị chặn", "ngưng dùng" in _nem(lambda: kh.luu_hao(w.n2, 5)))
		frappe.db.set_value("Item", w.n2, "disabled", 0, update_modified=False)
		# Màn gửi số thiếu cũ (chưa cộng hao): dừng, không lập phiếu thiếu phần hao.
		ngay = str(frappe.utils.add_days(frappe.utils.nowdate(), 5))
		dung("số thiếu cũ 500 bị dừng", "vừa đổi" in _nem(
			lambda: kh.tao_yeu_cau_mua(w.mua, json.dumps([{"ma": w.n1, "sl": 500, "thieu": 500}]), ngay)))
		ra = kh.tao_yeu_cau_mua(w.mua, json.dumps([{"ma": w.n1, "sl": 580, "thieu": 580}]), ngay)
		nen._DA_TAO.append(("Material Request", ra["phieu"]))
		la("phiếu yêu cầu mua theo số đã cộng hao", [float(x["qty"]) for x in _phieu_cua(w.n1)], [580.0])
		la("xoá hao (gõ 0)", kh.luu_hao(w.n1, 0)["hao"], 0.0)
		la("kế hoạch về số không hao", _nvl(kh.xem(w.mua), w.n1)["can_hao"], 800.0)
	with _khung(w, vai=["Sales User"]):
		dung("Sales không sửa được hao", "không có quyền" in _nem(lambda: kh.luu_hao(w.n1, 20)))
	with _khung(w, vai=["Employee"]):
		dung("không vai không sửa được hao", "không có quyền" in _nem(lambda: kh.luu_hao(w.n1, 20)))
	la("ô vẫn 0 sau hai lần bị chặn quyền", float(frappe.db.get_value("Item", w.n1, kh.O_HAO) or 0), 0.0)
	la("không ghi sổ cái, không ghi sổ kho", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), (so_cai, so_kho))
	la("danh mục hàng thật giữ nguyên", _hang_that(w), vet)
