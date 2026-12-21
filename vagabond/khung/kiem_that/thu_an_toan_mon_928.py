"""v928 Dị ứng, hạn dùng theo giờ, bảo quản trên Món: ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần và luồng bằng bản giả. Tầng này hỏi điều bản giả
không trả lời được (Codex #904):
  - câu SQL lọc nhóm (de_xuat_cong_thuc.ma_trong_nhom) với ca_ngung có thật sự
    trả mã ĐÃ NGƯNG DÙNG mà công thức đã ghi sổ vẫn trỏ tới, để dị ứng của nó
    không bị bỏ qua âm thầm;
  - đi cây công thức mặc định thật (BOM đã ghi sổ), bao bì không đòi nhãn;
  - cửa ghi nhãn (luu_nhan_nl) nhận đúng tập lá đó, ghi_mon ghi ô giờ của tem.
Dữ liệu giả, mã thử ngẫu nhiên, điểm lưu của nen.py; không đọc bản ghi thật.
"""

import uuid

import frappe

from vagabond import an_toan_mon as at
from vagabond import huong_dan_che_bien as hd
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_goi_y_nguyen_lieu_916 import _ma, _nhom
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom


def _bom(ma, dong):
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 1, "is_active": 1,
		"is_default": 1, "rm_cost_as_per": "Valuation Rate",
		"items": [{"item_code": m, "qty": 10, "uom": "Gram", "rate": 1000} for m in dong]})
	b.insert(ignore_permissions=True)
	nen._DA_TAO.append(("BOM", b.name))
	b.submit()
	return b.name


@ca("v928 dị ứng: mã ngưng dùng trong công thức đã ghi sổ vẫn được tính; bao bì không đòi nhãn; cửa ghi nhãn cùng tập lá")
def _ngung_dung():
	if not at._co_o(at.O_NL) or not at._co_o(at.O_AN_TOAN):
		dung("ô an toàn trên Món đã dựng sau cập nhật", False)
		return
	_uom("Gram")
	tag = uuid.uuid4().hex[:5].upper()
	nl = _nhom("Nguyên vật liệu Thô", la_nhom=1)
	nhom_nl = _nhom("KT928 Sữa " + tag, nl) if frappe.db.get_value("Item Group", nl, "is_group") else nl
	bb = _nhom("Bao bì")
	sua = _ma("KT928-SUA-" + tag, "Sữa tươi thử %s" % tag, nhom_nl)
	trung = _ma("KT928-TRUNG-" + tag, "Trứng gà thử %s" % tag, nhom_nl)
	hop = _ma("KT928-HOP-" + tag, "Hộp bánh thử %s" % tag, bb)
	tp = _ma("KT928-TP-" + tag, "Bánh thử %s" % tag, nhom_nl)
	_bom(tp, [sua, trung, hop])
	frappe.db.set_value("Item", sua, at.O_NL, "sua")
	# Ngưng dùng SAU khi công thức đã ghi sổ: công thức đang chạy vẫn trỏ tới mã này.
	frappe.db.set_value("Item", sua, "disabled", 1)

	kq = at.di_ung_mon(tp)
	la("sữa của mã đã ngưng dùng vẫn ra", kq["co"], ["sua"])
	la("trứng chưa gắn nhãn thì đòi gắn (không coi là không có)", [x["ma"] for x in kq["chua_gan"]], [trung])
	la("bao bì không vào danh sách nhãn", sorted(x["ma"] for x in kq["la"]), sorted([sua, trung]))

	r = hd.luu_nhan_nl(tp, {trung: ["trung"], sua: ["sua", "gluten"]})
	la("ghi được cả nhãn của mã ngưng dùng (sửa lại nhãn đã gắn)", frappe.db.get_value("Item", sua, at.O_NL), "gluten,sua")
	la("dị ứng sau khi gắn đủ", r["di_ung"]["co"], ["gluten", "trung", "sua"])
	la("đủ nhãn thì hết chưa gắn", r["di_ung"]["chua_gan"], [])
	try:
		hd.luu_nhan_nl(tp, {hop: ["sua"]})
		dung("bao bì bị cửa ghi nhãn từ chối", False)
	except frappe.ValidationError:
		dung("bao bì bị cửa ghi nhãn từ chối", True)

	tt = at.ghi_mon(tp, {"moc": "ra_lo", "bao_quan": "mat", "chang": {"chinh": 48, "trung_bay": -1}})
	dung("chuẩn hoá trả lại giờ chính", tt["chang"]["chinh"] == 48)
	doc = at.doc_mon(tp)["tt"]
	la("đọc lại mốc, bảo quản, chặng chữ", (doc["moc"], doc["bao_quan"], doc["chang"]["trung_bay"]), ("ra_lo", "mat", -1))
	# Ô giờ của tem (custom_han_dung_gio) là ô site tạo trên Desk; bench cài mới có thể chưa có.
	if at._co_o(at.O_GIO):
		la("ô giờ của tem", frappe.db.get_value("Item", tp, at.O_GIO), 48)
		la("đọc lại đúng giờ chính", doc["chang"]["chinh"], 48)


@ca("v930 tem: câu đọc giờ lệnh sản xuất xong chạy trên Stock Entry thật; lệnh chưa có phiếu thì None")
def _gio_lenh_tem():
	from vagabond import tem_lenh as tl
	la("lệnh không có phiếu Manufacture", tl.luc_san_xuat("WO-GIA-KHONG-CO-930"), None)
	la("không lệnh", tl.luc_san_xuat(""), None)


@ca("v931 chép hướng dẫn: nguon_chep đếm bước, tiêu chí bằng SQL thật; lay_ban_chep không chép lẫn vết, ăn kiêng")
def _chep_huong_dan():
	from vagabond import huong_dan_che_bien as hd
	if not at._co_o(at.O_AN_TOAN):
		dung("ô an toàn trên Món đã dựng sau cập nhật", False)
		return
	_uom("Gram")
	g = uuid.uuid4().hex[:6].upper()
	nhom = _nhom("Nguyên vật liệu Thô", la_nhom=1)
	tp1 = _ma("KT931-TP1-" + g, "Bánh thử chép 1 %s" % g, nhom)
	tp2 = _ma("KT931-TP2-" + g, "Bánh thử chép 2 %s" % g, nhom)
	nguon = frappe.get_doc({"doctype": hd.DT, "ma_mon": tp1, "trang_thai": "Nháp", "tg_lam": 30,
		"buoc": [{"cong_doan": "Nhào", "mo_ta": "Nhào 10 phút"}, {"cong_doan": "Nướng", "mo_ta": "170 độ"}],
		"tieu_chi": [{"tieu_chi": "Màu vỏ", "dat_khi": "vàng đều", "xu_ly": "Làm lại"}]}).insert(ignore_permissions=True)
	at.ghi_mon(tp1, {"moc": "ra_lo", "bao_quan": "mat", "vet": ["sua"], "chang": {"chinh": 24}})
	r = hd.nguon_chep(ma_mon=tp2, tu_khoa=tp1)
	d = [x for x in r["ds"] if x["name"] == nguon.name]
	la("nguồn có món 1, đếm đúng", [(x["so_buoc"], x["so_tieu_chi"]) for x in d], [(2, 1)])
	dung("không tự liệt kê chính món đích", all(x["ma_mon"] != tp2 for x in r["ds"]))
	b = hd.lay_ban_chep(nguon=nguon.name, phan='["buoc","an_toan"]')
	la("chép bước", [x["cong_doan"] for x in b["buoc"]], ["Nhào", "Nướng"])
	la("chép mốc, bảo quản", (b["an_toan"]["moc"], b["an_toan"]["bao_quan"]), ("ra_lo", "mat"))
	if at._co_o(at.O_GIO):
		la("chép giờ chính", b["an_toan"]["chang"]["chinh"], 24)
	dung("không chép lẫn vết", "vet" not in b["an_toan"])
	dung("không chép QC khi không chọn", "tieu_chi" not in b)
