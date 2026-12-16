"""v859 Kế hoạch mua hàng cho bánh theo mùa: ca tích hợp trên ERPNext thật.

Dựng một mùa vụ THỬ với mã hàng thử (tên ngẫu nhiên mỗi lượt), công thức thật
của ERPNext (BOM đã ghi sổ cho bánh, BOM còn nháp cho bán thành phẩm), tồn kho
thật ở một kho thử, rồi gọi đúng các hàm màn gọi:
  - dự bán ghi thẳng từng ô, không bị một lượt lưu bản ghi cũ đè mất;
  - số cần, tồn, còn thiếu đi qua công thức hai tầng và hộp theo định mức;
  - Tạo yêu cầu mua lập MỘT phiếu yêu cầu mua đã gửi; bấm lần hai với số cũ
    thì dừng, không lập trùng;
  - Sales chỉ thấy phần Dự bán, không tạo được yêu cầu mua;
  - xuất Excel rồi nhập lại.

Ca chỉ đọc và ghi bản ghi của chính nó: mùa vụ thử, mã thử, kho thử. Danh sách
mùa vụ ở đầu màn được thay bằng đúng mùa của ca, kho nhận hàng thay bằng kho thử.
Savepoint của nen.py, không commit.
"""
import base64
import io
import json
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as nhap
from vagabond import ke_hoach_mua as kh
from vagabond import kho_san_xuat
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cau_loi, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _uom

GIA = 1000


def _bom(ma, cty, sl_me, dong, ghi_so=1):
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cty, "quantity": sl_me, "is_active": 1,
		"is_default": 1, "rm_cost_as_per": "Valuation Rate", "items": dong})
	b.insert()
	nen._DA_TAO.append(("BOM", b.name))
	if ghi_so:
		b.submit()
	return b.name


def _the_gioi(ton_nvl1=300):
	"""Bánh B: mỗi cái cần 200 bán thành phẩm P và 50 nguyên liệu N1.
	P (công thức còn nháp): một lần công thức ra 1000, cần 300 nguyên liệu N2.
	Hộp H chứa 2 bánh B, chưa có công thức. Kho thử có sẵn 300 N1."""
	from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng

	cty = cong_ty()
	kho = _kho_rieng(cty, "859-KHO")[0]
	tag = uuid.uuid4().hex[:10]
	b, h, p, n1, n2 = [_mon_thu("BASS-KT859-%s-%s" % (x, tag)) for x in ("B", "H", "P", "N1", "N2")]
	uom = _uom()
	_bom(p, cty, 1000, [{"item_code": n2, "qty": 300, "uom": uom, "rate": GIA}], ghi_so=0)
	_bom(b, cty, 1, [{"item_code": p, "qty": 200, "uom": uom, "rate": GIA, "do_not_explode": 1},
		{"item_code": n1, "qty": 50, "uom": uom, "rate": GIA}])
	if ton_nvl1:
		d = nhap(item_code=n1, qty=ton_nvl1, company=cty, to_warehouse=kho, rate=GIA, do_not_save=True)
		d.insert()
		nen._DA_TAO.append(("Stock Entry", d.name))
		d.submit()
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	ten = "Mua Kiem Thu 859 " + tag
	mua = frappe.get_doc({"doctype": "Vagabond Mua Vu", "ten_mua": ten, "tinh_trang": "Dang ban",
		"tu_ngay": hn, "den_ngay": frappe.utils.add_days(hn, 30),
		"dong": [{"ma_hang": b, "ten_banh": "Bánh Thử 859", "sx_dau_mua": 4},
			{"ma_hang": h, "ten_banh": "Hộp Thử 859"}],
		"dinh_muc": [{"ma_hop": h, "ma_banh": b, "so_luong": 2}]})
	mua.insert(ignore_permissions=True)
	nen._DA_TAO.append((mua.doctype, mua.name))
	return frappe._dict(cty=cty, kho=kho, b=b, h=h, p=p, n1=n1, n2=n2, mua=mua.name, ten=ten)


@contextmanager
def _khung(w, vai=None):
	"""Kho nhận hàng là kho thử, danh sách mùa chỉ có mùa của ca; vai thì giả vai."""
	ds = [{"name": w.mua, "ten_mua": w.ten, "tu_ngay": None, "den_ngay": None, "tinh_trang": "Dang ban"}]
	cac = [patch.object(kho_san_xuat, "KHO_GOC", w.kho), patch.object(kh, "_cac_mua", lambda: [dict(x) for x in ds])]
	if vai is not None:
		cac.append(patch.object(frappe, "get_roles", lambda *a, **k: list(vai)))
	for c in cac:
		c.start()
	try:
		yield
	finally:
		for c in reversed(cac):
			c.stop()


def _du_ban(w, **so):
	return kh.luu_du_ban(w.mua, json.dumps([{"ma": w[k], "du_ban": v} for k, v in so.items()]))


def _nvl(kq, ma):
	return next((x for x in kq["nvl"] if x["ma"] == ma), None)


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return cau_loi(e)
	return ""


def _dau_vet_that(w):
	"""Số đếm và mốc sửa cuối của mùa vụ THẬT (ngoài ca) và số phiếu yêu cầu mua
	toàn hệ. Chỉ phép tổng hợp, không đọc nội dung bản ghi nào."""
	a = frappe.db.sql("select count(*), max(modified) from `tabVagabond Mua Vu` where name != %s", (w.mua,))[0]
	b = frappe.db.sql("select count(*), max(modified) from `tabVagabond Mua Vu Dong` where parent != %s", (w.mua,))[0]
	return (int(a[0]), str(a[1] or ""), int(b[0]), str(b[1] or "")), frappe.db.count("Material Request")


def _phieu_cua(ma):
	return frappe.get_all("Material Request Item", filters={"item_code": ma, "docstatus": ["<", 2]},
		fields=["parent", "qty", "warehouse", "conversion_factor", "docstatus"], limit_page_length=0)


@ca("v859 bench: ba ô Dự bán có sau migrate; dự bán ghi từ màn không bị lượt lưu bản ghi cũ đè; số 0 vẫn là đã nhập; xoá số thì về chưa có dự bán")
def _():
	md = frappe.get_meta("Vagabond Mua Vu Dong")
	dung("dòng Mùa vụ có ba ô Dự bán", all(md.has_field(f) for f in ("du_ban", "du_ban_luc", "du_ban_boi")))
	w = _the_gioi(ton_nvl1=0)
	with _khung(w):
		cu = frappe.get_doc("Vagabond Mua Vu", w.mua)  # bản ghi một lượt đồng bộ đang cầm
		la("lưu hai ô", _du_ban(w, b=10, h=0)["so_dong"], 2)
		cu.ghi_chu = "lượt lưu của bản ghi cũ"
		cu.save(ignore_permissions=True)
		kq = kh.xem(w.mua)
		banh = {x["ma"]: x for x in kq["banh"]}
		la("bánh giữ số vừa nhập sau lượt lưu cũ", (banh[w.b]["co_du_ban"], banh[w.b]["du_ban"]), (1, 10))
		la("hộp nhập 0 vẫn là đã nhập", (banh[w.h]["co_du_ban"], banh[w.h]["du_ban"]), (1, 0))
		dung("có tên người nhập và giờ nhập", bool(banh[w.b]["du_ban_boi"]) and bool(banh[w.b]["du_ban_luc"]))
		la("không còn bánh nào thiếu dự bán", kq["tong"]["chua_du_ban"], [])
		_du_ban(w, h=None)
		kq = kh.xem(w.mua)
		banh = {x["ma"]: x for x in kq["banh"]}
		la("xoá số: hộp về chưa có dự bán", (banh[w.h]["co_du_ban"], banh[w.h]["du_ban"]), (0, None))
		la("dải nhắc gọi đúng tên hộp", kq["tong"]["chua_du_ban"], ["Hộp Thử 859"])
		dung("số âm bị chặn", "số nguyên" in _nem(lambda: _du_ban(w, b=-3)))
		dung("mã ngoài mùa bị chặn", "Không thấy mã" in _nem(
			lambda: kh.luu_du_ban(w.mua, json.dumps([{"ma": w.n1, "du_ban": 5}]))))
		frappe.db.set_value("Vagabond Mua Vu", w.mua, "tinh_trang", "Da dong", update_modified=False)
		dung("mùa đã đóng không sửa dự bán", "đã đóng" in _nem(lambda: _du_ban(w, b=11)))
		la("số cũ còn nguyên sau lần bị chặn", frappe.db.get_value("Vagabond Mua Vu Dong",
			{"parent": w.mua, "ma_hang": w.b}, "du_ban"), 10)


@ca("v859 bench: kế hoạch đi qua công thức hai tầng, hộp theo định mức, trừ bếp đã làm và tồn kho; công thức nháp và bánh chưa có công thức được gọi tên")
def _():
	w = _the_gioi(ton_nvl1=300)
	with _khung(w):
		_du_ban(w, b=10, h=5)
		kq = kh.xem(w.mua)
		banh = {x["ma"]: x for x in kq["banh"]}
		# 10 bán lẻ + 5 hộp x 2 - 4 đã làm = 16 bánh còn phải làm.
		la("bánh: nằm trong hộp, còn phải làm", (banh[w.b]["tu_hop"], banh[w.b]["da_lam"], banh[w.b]["can_lam"]), (10, 4, 16))
		la("hộp: cần đúng số dự bán", banh[w.h]["can_lam"], 5)
		la("trạng thái công thức", (banh[w.b]["cong_thuc"], banh[w.h]["cong_thuc"]), ("co", "thieu"))
		la("hộp chưa có công thức được gọi tên", kq["tong"]["thieu_cong_thuc"], ["Hộp Thử 859"])
		la("một bán thành phẩm", [x["ma"] for x in kq["btp"]], [w.p])
		p = kq["btp"][0]
		la("bán thành phẩm: cần, làm thêm, số lần công thức, còn nháp",
			(p["can"], p["lam"], round(p["so_me"], 2), p["nhap"], p["trang_thai"]), (3200.0, 3200.0, 3.2, 1, "lam"))
		n1, n2 = _nvl(kq, w.n1), _nvl(kq, w.n2)
		la("nguyên liệu của bánh: cần 800, tồn 300, thiếu 500", (n1["can"], n1["ton"], n1["thieu"], n1["trang_thai"]), (800.0, 300.0, 500.0, "thieu"))
		la("nguyên liệu của bán thành phẩm: 3,2 lần x 300", (round(n2["can"], 3), round(n2["thieu"], 3)), (960.0, 960.0))
		la("dùng cho bánh nào", (n1["dung_cho"], n2["dung_cho"]), (["Bánh Thử 859"], ["Bánh Thử 859"]))
		la("đếm số món thiếu", (kq["tong"]["so_thieu"], kq["tong"]["so_btp_lam"]), (2, 1))


@ca("v859 bench: Tạo yêu cầu mua lập MỘT phiếu yêu cầu mua đã gửi theo đơn vị kho; bấm lần hai với số cũ thì dừng; món đã có phiếu chờ thì hết thiếu; không ghi kho, không ghi sổ")
def _():
	w = _the_gioi(ton_nvl1=300)
	with _khung(w):
		vet, so_phieu = _dau_vet_that(w)
		_du_ban(w, b=10, h=5)
		so_cai = frappe.db.count("GL Entry")
		so_kho = frappe.db.count("Stock Ledger Entry")
		gui = json.dumps([{"ma": w.n1, "sl": 500, "thieu": 500}, {"ma": w.n2, "sl": 1000, "thieu": 960}])
		ngay = str(frappe.utils.add_days(frappe.utils.nowdate(), 5))
		dung("ngày cần hàng đã qua bị chặn", "đã qua" in _nem(
			lambda: kh.tao_yeu_cau_mua(w.mua, gui, str(frappe.utils.add_days(frappe.utils.nowdate(), -1)))))
		dung("số thiếu màn gửi khác số máy tính thì dừng", "vừa đổi" in _nem(
			lambda: kh.tao_yeu_cau_mua(w.mua, json.dumps([{"ma": w.n1, "sl": 500, "thieu": 400}]), ngay)))
		la("chưa có phiếu nào sau hai lần bị chặn", _phieu_cua(w.n1), [])
		ra = kh.tao_yeu_cau_mua(w.mua, gui, ngay)
		nen._DA_TAO.append(("Material Request", ra["phieu"]))
		la("hai món trong một phiếu", ra["so_mon"], 2)
		mr = frappe.get_doc("Material Request", ra["phieu"])
		la("phiếu mua, đã gửi, đúng ngày cần, đúng kho", (mr.material_request_type, mr.docstatus, str(mr.schedule_date), mr.set_warehouse),
			("Purchase", 1, ngay, w.kho))
		la("số lượng theo đơn vị kho, hệ số 1", sorted((d.item_code, float(d.qty), float(d.conversion_factor), d.warehouse) for d in mr.items),
			sorted([(w.n1, 500.0, 1.0, w.kho), (w.n2, 1000.0, 1.0, w.kho)]))
		if mr.meta.has_field("bo_phan_yeu_cau"):
			dung("phiếu ghi nguồn là kế hoạch mùa", w.ten in (mr.bo_phan_yeu_cau or ""))
		dung("bấm lần hai với số cũ: dừng", "vừa đổi" in _nem(lambda: kh.tao_yeu_cau_mua(w.mua, gui, ngay)))
		la("vẫn chỉ một dòng yêu cầu cho mỗi món", (len(_phieu_cua(w.n1)), len(_phieu_cua(w.n2))), (1, 1))
		kq = kh.xem(w.mua)
		n1 = _nvl(kq, w.n1)
		la("món đã có phiếu chờ: hết thiếu, đủ khi hàng về", (n1["cho_duyet"], n1["thieu"], n1["trang_thai"]), (500.0, 0.0, "cho"))
		la("không còn món thiếu", kq["tong"]["so_thieu"], 0)
		la("không ghi sổ cái, không ghi sổ kho", (frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")), (so_cai, so_kho))
		la("mùa vụ thật giữ nguyên, toàn hệ thêm đúng một phiếu yêu cầu mua", _dau_vet_that(w), (vet, so_phieu + 1))


@ca("v859 bench: Sales chỉ nhận phần Dự bán (không nguyên liệu, không giá), nhập được dự bán, không tạo được yêu cầu mua; tài khoản không vai bị chặn")
def _():
	w = _the_gioi(ton_nvl1=0)
	with _khung(w):
		_du_ban(w, b=10)
	with _khung(w, vai=["Sales User"]):
		kq = kh.xem(w.mua)
		la("quyền của Sales", kq["quyen"], {"mua": 0, "du_ban": 1})
		la("Sales không nhận nguyên liệu, bán thành phẩm", (kq["nvl"], kq["btp"]), ([], []))
		la("phần tổng chỉ còn dải nhắc dự bán", sorted(kq["tong"]), ["chua_du_ban"])
		la("Sales thấy bánh của mùa", sorted(x["ma"] for x in kq["banh"]), sorted([w.b, w.h]))
		la("Sales nhập được dự bán", _du_ban(w, h=3)["so_dong"], 1)
		dung("Sales không tạo được yêu cầu mua", "không có quyền" in _nem(
			lambda: kh.tao_yeu_cau_mua(w.mua, json.dumps([{"ma": w.n1, "sl": 1, "thieu": 1}]), None)))
		tep = kh.xuat_excel(w.mua)
		from openpyxl import load_workbook

		wb = load_workbook(io.BytesIO(base64.b64decode(tep["b64"])))
		la("tệp của Sales chỉ có sheet Dự bán", wb.sheetnames, [kh.TEN_SHEET_DU_BAN])
	with _khung(w, vai=["Employee"]):
		dung("không vai: không xem được", "chỉ mở cho" in _nem(lambda: kh.xem(w.mua)))
		dung("không vai: không nhập được dự bán", "Dự bán do" in _nem(lambda: _du_ban(w, b=1)))
		dung("không vai: không xuất được Excel", "chỉ mở cho" in _nem(lambda: kh.xuat_excel(w.mua)))
	la("không phiếu yêu cầu nào được lập", _phieu_cua(w.n1), [])


@ca("v859 bench: xuất Excel ba sheet rồi nhập lại; sửa cột Dự bán và Số mua trong tệp; tệp có dòng lỗi thì không ghi gì")
def _():
	from openpyxl import load_workbook

	w = _the_gioi(ton_nvl1=300)
	with _khung(w):
		_du_ban(w, b=10, h=5)
		tep = kh.xuat_excel(w.mua)
		dung("tên tệp có đuôi xlsx", tep["ten_file"].endswith(".xlsx"))
		wb = load_workbook(io.BytesIO(base64.b64decode(tep["b64"])))
		la("ba sheet", wb.sheetnames, [kh.TEN_SHEET_NVL, kh.TEN_SHEET_BTP, kh.TEN_SHEET_DU_BAN])
		ra = kh.nhap_excel(w.mua, tep["b64"], 0)
		la("nhập lại tệp chưa sửa: không đổi gì, không lỗi", (ra["du_ban"], ra["sua"], ra["so_loi"]), ([], {}, 0))

		def sua(sheet, cot, ma, gia_tri):
			ws = wb[sheet]
			dau = [c.value for c in ws[1]]
			for r in ws.iter_rows(min_row=2):
				if r[0].value == ma:
					r[dau.index(cot)].value = gia_tri

		def dong_goi():
			buf = io.BytesIO()
			wb.save(buf)
			return base64.b64encode(buf.getvalue()).decode()

		sua(kh.TEN_SHEET_DU_BAN, "Dự bán", w.b, 12)
		sua(kh.TEN_SHEET_NVL, "Số mua", w.n1, 700)
		ra = kh.nhap_excel(w.mua, dong_goi(), 0)
		la("xem trước: một bánh đổi 10 thành 12", [(x["ma"], x["cu"], x["moi"]) for x in ra["du_ban"]], [(w.b, 10, 12)])
		la("xem trước: số mua sửa tay trả về cho màn", ra["sua"], {w.n1: 700.0})
		la("xem trước chưa ghi", frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": w.mua, "ma_hang": w.b}, "du_ban"), 10)
		sua(kh.TEN_SHEET_DU_BAN, "Dự bán", w.h, "năm hộp")
		dung("tệp có dòng lỗi: không ghi", "dòng lỗi" in _nem(lambda: kh.nhap_excel(w.mua, dong_goi(), 1)))
		la("bánh vẫn số cũ khi tệp có lỗi", frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": w.mua, "ma_hang": w.b}, "du_ban"), 10)
		sua(kh.TEN_SHEET_DU_BAN, "Dự bán", w.h, 5)
		ra = kh.nhap_excel(w.mua, dong_goi(), 1)
		la("ghi thật một bánh", len(ra["du_ban"]), 1)
		la("bánh nhận số mới từ tệp", frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": w.mua, "ma_hang": w.b}, "du_ban"), 12)
		dung("tệp không phải Excel bị từ chối", "Không đọc được tệp" in _nem(
			lambda: kh.nhap_excel(w.mua, base64.b64encode(b"khong phai excel").decode(), 0)))


@ca("v859 Codex #816: tệp Excel đổi cả Dự bán lẫn Số mua: Số mua soát theo kế hoạch của dự bán MỚI (món đang đủ thành thiếu vẫn nhận số gõ tay), ô không sửa theo số mới, xem trước và ghi cho cùng kết quả")
def _():
	from openpyxl import load_workbook

	w = _the_gioi(ton_nvl1=1000)
	with _khung(w):
		_du_ban(w, b=10, h=5)
		kq = kh.xem(w.mua)
		# 16 bánh x 50 = 800, tồn 1000: nguyên liệu của bánh đang ĐỦ.
		la("trước khi nhập: nguyên liệu của bánh đủ", (_nvl(kq, w.n1)["trang_thai"], _nvl(kq, w.n1)["so_mua"]), ("du", 0.0))
		wb = load_workbook(io.BytesIO(base64.b64decode(kh.xuat_excel(w.mua)["b64"])))

		def sua(sheet, cot, ma, gia_tri):
			ws = wb[sheet]
			dau = [c.value for c in ws[1]]
			for r in ws.iter_rows(min_row=2):
				if r[0].value == ma:
					r[dau.index(cot)].value = gia_tri

		# Dự bán bánh 10 thành 20: (20 + 10 - 4) x 50 = 1300, thiếu 300. Người dùng gõ mua 450.
		sua(kh.TEN_SHEET_DU_BAN, "Dự bán", w.b, 20)
		sua(kh.TEN_SHEET_NVL, "Số mua", w.n1, 450)
		buf = io.BytesIO()
		wb.save(buf)
		b64 = base64.b64encode(buf.getvalue()).decode()
		thu = kh.nhap_excel(w.mua, b64, 0)
		la("xem trước: món vừa thành thiếu nhận số gõ tay; ô không sửa (N2) không vào", thu["sua"], {w.n1: 450.0})
		la("xem trước chưa ghi dự bán", frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": w.mua, "ma_hang": w.b}, "du_ban"), 10)
		dung("có câu nói rõ máy tính lại Số mua theo dự bán mới", any("dự bán mới" in x for x in thu["bo_qua"]))
		that = kh.nhap_excel(w.mua, b64, 1)
		la("lượt ghi cho cùng kết quả với lượt xem trước", that["sua"], thu["sua"])
		kq = kh.xem(w.mua)
		n1, n2 = _nvl(kq, w.n1), _nvl(kq, w.n2)
		la("sau khi ghi: thiếu 300 theo dự bán mới", (n1["can"], n1["thieu"], n1["trang_thai"]), (1300.0, 300.0, "thieu"))
		# N2: 26 bánh x 200 = 5200 bán thành phẩm, 5,2 lần x 300 = 1560; ô trong tệp còn số cũ 960 nên theo số mới.
		la("ô không sửa theo số máy mới", (round(n2["thieu"], 3), n2["so_mua"]), (1560.0, 1560.0))
