"""v1307 Đề xuất món mới nhiều size: ca tích hợp THẬT trên ERPNext.

Bốn size ra đúng bốn mã, mỗi mã đúng tên và giá; hỏng một size thì cả phiếu lùi lại; size đã
có mã, phiếu cũ ghi gộp nhiều size đều bị chặn. Dữ liệu giả, mã ngẫu nhiên của ca.
"""

import json
import re
import unittest.mock as um
from contextlib import contextmanager

import frappe

from vagabond import danh_muc
from vagabond import de_xuat_mon as dx
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _dem_that, _Doi, _nem, _the_gioi


def _phieu(w, gia, ten=None):
	return json.dumps({"ten_mon": ten or w["du_lieu"]["ten_mon"], "nhom": w["nhom"], "thanh_phan": "Bột giả; bơ giả",
		"cac_size": [{"k": k, "gia_ban": g} for k, g in gia.items()]})


DO_TRUNG = r"(from `tabItem`)\s+where item_name like"


@contextmanager
def _chi_cua_ca(nhom):
	"""Ba nguồn gợi ý của đề xuất món (danh mục mã, dò món trùng, thành phần các đề xuất) chỉ đọc nhóm riêng của ca, chặn
	ngay ở câu truy vấn nên bản ghi ngoài ca không bao giờ được đọc (Codex #1372). Trả sổ đếm từng nguồn đã thu hẹp."""
	sql, get_all, dem = frappe.db.sql, frappe.get_all, {"ma": 0, "trung": 0, "phieu": 0}

	def sql_hep(cau, *a, **k):
		if isinstance(cau, str) and "`tabItem` i" in cau and "where i.disabled = 0" in cau:
			cau = cau.replace("where i.disabled = 0", "where i.disabled = 0 and i.item_group = " + frappe.db.escape(nhom), 1)
			dem["ma"] += 1
		elif isinstance(cau, str) and re.search(DO_TRUNG, cau):
			cau = re.sub(DO_TRUNG, lambda m: "%s where item_group = %s and item_name like" % (m[1], frappe.db.escape(nhom)), cau)
			dem["trung"] += 1
		return sql(cau, *a, **k)

	def get_all_hep(dt, *a, **k):
		if dt == dx.DT and k.get("pluck") == "thanh_phan":
			k["filters"] = dict(k.get("filters") or {}, nhom=nhom)
			dem["phieu"] += 1
		return get_all(dt, *a, **k)

	with um.patch.object(frappe.db, "sql", sql_hep), um.patch.object(frappe, "get_all", get_all_hep):
		yield dem


def _gia(ma):
	return [float(g) for g in frappe.get_all("Item Price", filters={"item_code": ma, "selling": 1}, pluck="price_list_rate")]


@ca("v1307 một đề xuất bốn size: duyệt ra bốn mã đúng tên, đúng giá, đúng thứ tự; tìm được theo mã của size bất kỳ; gửi lại size đã có mã bị chặn")
def _bon_size():
	w, ngoai = _the_gioi(), _the_gioi()
	ten_ngoai = w["du_lieu"]["ten_mon"] + " Ngoài"
	truoc = _dem_that(w["tag"])
	gia = {"cm:12": 420000, "cm:14": 520000, "cm:16": 620000, "cm:18": 750000}
	tin = []
	with um.patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", lambda loai, nhom, tieu_de, dong, **k: tin.append((k.get("ma_tin"), "\n".join(dong)))), _chi_cua_ca(w["nhom"]) as hep:
		with _Doi("Guest"):
			_nem("khách vãng lai không đọc được danh sách thành phần", dx.thanh_phan_goi_y, frappe.PermissionError)
		# Món và phiếu gần trùng tên nằm ở nhóm khác: có thật trong danh mục mà không được lọt vào ca.
		with _Doi(ngoai["ke_toan"]):
			co = danh_muc.mo_ma(nhom=ngoai["nhom"], loai="thanh_pham", ten=ten_ngoai, quy_cach="12cm", gia_ban=99000, tien_to=ngoai["tien_to"])
			nen._DA_TAO.append(("Item", co["ma"]))
		with _Doi(ngoai["nguoi"]):
			dx.gui(json.dumps({"ten_mon": ten_ngoai + " Hai", "nhom": ngoai["nhom"], "thanh_phan": "Muối ngoài ca", "cac_size": [{"k": "cm:12", "gia_ban": 99000}]}))
		tin.clear()
		with _Doi(w["nguoi"]):
			name = dx.gui(_phieu(w, dict(reversed(list(gia.items())))))["name"]
			dung("tin Kế toán ghi giá từng size", "- 18 cm: 750.000 đ" in tin[0][1])
			truoc_hep = dict(hep)
			la("thành phần đã ghi hiện lại để chọn, chỉ của ca", set(dx.thanh_phan_goi_y()), {"Bột giả", "bơ giả"})
			g = dx.goi_y(nhom=w["nhom"], ten=w["du_lieu"]["ten_mon"], cac_size=json.dumps([{"k": "cm:12", "gia_ban": 5}]))
			la("món gần trùng tên ở nhóm khác không lọt vào", g["trung"], [])
			la("cả ba nguồn đều đọc hẹp theo ca", {k: hep[k] - truoc_hep[k] for k in hep}, {"ma": 2, "trung": 1, "phieu": 2})
			la("nhóm chưa có món: không bịa gợi ý", (g["mon"], g["size"], g["gia_size"], g["da_co"], set(g["thanh_phan"])), ([], [], {}, {}, {"Bột giả", "bơ giả"}))
		tin.clear()
		with _Doi(w["ke_toan"]):
			la("mã dự kiến đủ bốn khi đã có tiền tố", len(dx.chi_tiet(name)["cac_size"]), 4)
			r = dx.duyet(name, tien_to=w["tien_to"])
			ma = [x["ma_mon"] for x in r["cac_size"]]
			for m in ma:
				nen._DA_TAO.append(("Item", m))
			la("bốn mã khác nhau, liền nhau theo size", (len(set(ma)), ma), (4, sorted(ma)))
			la("tên từng mã", [frappe.db.get_value("Item", m, "item_name") for m in ma],
				["%s, size %dcm" % (w["du_lieu"]["ten_mon"], n) for n in (12, 14, 16, 18)])
			la("giá từng mã đúng giá người đề xuất chốt", [_gia(m) for m in ma], [[float(v)] for v in gia.values()])
			la("ô mã của phiếu là mã đầu", r["ma_mon"], ma[0])
			dung("mỗi tin có đủ bốn mã", tin and all(m in t[1] for m in ma for t in tin))
			dung("tìm theo mã size cuối vẫn ra phiếu", name in [x["name"] for x in dx.danh_sach(tim=ma[3])["ds"]])
			_nem("duyệt lần hai bị chặn", lambda: dx.duyet(name, tien_to=w["tien_to"]), frappe.ValidationError)
			la("mã dự kiến tiếp theo cho hai size", len(dx.ma_du_kien(w["nhom"], 2)["ds_ma_du_kien"]), 2)
		with _Doi(w["nguoi"]):
			_nem("size đã có mã bị chặn lúc gửi", lambda: dx.gui(_phieu(w, {"cm:12": 1000, "cm:20": 900000})), frappe.ValidationError)
			g = dx.goi_y(nhom=w["nhom"], ten=w["du_lieu"]["ten_mon"] + " Mới", cac_size=json.dumps([{"k": "cm:12", "gia_ban": 42000}]))
			la("gợi ý giá theo món gần tên vừa có mã", g["gia_size"]["cm:12"]["gia"], 420000)
			dung("nhắc giá thiếu số 0", any("12 cm" in x for x in g["nhac"]))
			la("món tương tự có đủ bốn size", [s["k"] for s in g["mon"][0]["sizes"]], list(gia))
			dung("thêm size mới cho món đang bán thì được", dx.gui(_phieu(w, {"cm:20": 900000}))["name"])
	la("bản ghi thật giữ nguyên", _dem_that(w["tag"]), truoc)


@ca("v1307 hỏng một size thì không mã nào được tạo; phiếu cũ và màn Danh mục ghi gộp nhiều size đều bị chặn")
def _tat_ca_hoac_khong():
	w = _the_gioi()
	ten = w["du_lieu"]["ten_mon"]
	dem = lambda: frappe.db.count("Item", {"item_group": w["nhom"]})
	with um.patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", lambda *a, **k: None), _chi_cua_ca(w["nhom"]):
		with _Doi(w["nguoi"]):
			name = dx.gui(_phieu(w, {"cm:12": 420000, "cm:14": 520000}))["name"]
		with _Doi(w["ke_toan"]):
			co = danh_muc.mo_ma(nhom=w["nhom"], loai="thanh_pham", ten=ten, quy_cach="14cm", gia_ban=1000, tien_to=w["tien_to"])
			nen._DA_TAO.append(("Item", co["ma"]))
			la("màn Danh mục gõ 14cm cũng ra chữ size chuẩn", co["ten"], ten + ", size 14cm")
			_nem("ô quy cách ghi gộp hai size không mở được mã", lambda: danh_muc.mo_ma(nhom=w["nhom"], loai="thanh_pham",
				ten=ten + " Hai", quy_cach="12cm, 14cm", gia_ban=1000, tien_to=w["tien_to"]), frappe.ValidationError)
			# Lỗi trong một lượt gọi thì Frappe lùi cả giao dịch. Lùi được về điểm lưu nghĩa là duyet không commit giữa chừng.
			frappe.db.savepoint("mon1293")
			_nem("size 14 đã có mã: duyệt báo lỗi", lambda: dx.duyet(name, tien_to=w["tien_to"]), frappe.ValidationError)
			frappe.db.rollback(save_point="mon1293")
			la("size 12 không bị tạo lẻ, phiếu còn chờ", (dem(), frappe.db.get_value(dx.DT, name, "trang_thai")), (1, dx.TT_CHO))
		cu = frappe.get_doc({"doctype": dx.DT, "ten_mon": ten + " Cũ", "nhom": w["nhom"], "quy_cach": "12, 14, 16cm", "gia_ban": 420000,
			"trang_thai": dx.TT_CHO, "nguoi_de_xuat": w["nguoi"]})
		dx._luu(cu)
		with _Doi(w["ke_toan"]):
			ct = dx.chi_tiet(cu.name)
			la("phiếu cũ ghi gộp: tách ba dòng chưa có giá", (ct["gop"], [x["k"] for x in ct["cac_size"]], ct["cac_size"][0]["gia_ban"]),
				(1, ["cm:12", "cm:14", "cm:16"], None))
			_nem("phiếu cũ ghi gộp không duyệt được", lambda: dx.duyet(cu.name, tien_to=w["tien_to"]), frappe.ValidationError)
			dx.tra_lai(cu.name, "Ghi giá từng size")
		with _Doi(w["nguoi"]):
			r = dx.gui(_phieu(w, {"cm:12": 1000, "cm:14": 2000}, ten + " Cũ"), cu.name)
			la("người đề xuất gửi lại từng size", (r["gop"], [x["gia_ban"] for x in r["cac_size"]]), (0, [1000, 2000]))
	la("không mã nào ngoài mã ca tự mở", dem(), 1)
