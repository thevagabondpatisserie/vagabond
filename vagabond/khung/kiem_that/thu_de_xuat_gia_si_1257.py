"""v1257 đề xuất giá hợp đồng sỉ: ca tích hợp trên ERPNext thật.

Ca tự dựng nguyên liệu, món, công thức, khách; Cài đặt đi sang tên giả (cai_dat_rieng_cho_tep)
nên ô Cài đặt thật không bị sửa. Hai cửa đọc rộng (mọi phiếu chờ, mọi công thức) bị _chi_cua_ca
thu về đúng bản ghi của ca, và mọi dòng đọc được đều phải thuộc ca. Chỉ đọc phiếu của ca. Savepoint của nen.py, không commit.
"""
from unittest.mock import patch

import frappe

from vagabond import gia_si as gs
from vagabond import thue_ban_ra
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _khach
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
from vagabond.khung.kiem_that.thu_dieu_chinh_cong_thuc_1086 import _bom
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _chi_cua_ca(mon, phieu, doc):
	"""Thu các lệnh đọc rộng về bản ghi của ca; `doc` nhận tên mọi bản ghi đã đọc."""
	goc = frappe.get_all

	def get_all(dt, *a, **k):
		loc = k.get("filters")
		if dt == "BOM" and isinstance(loc, dict) and "item" not in loc and "name" not in loc:
			k["filters"] = dict(loc, item=["in", mon])
		elif dt == gs.DT_HD and isinstance(loc, dict) and "khach" not in loc and "name" not in loc:
			k["filters"] = dict(loc, name=["in", phieu])
		ra = goc(dt, *a, **k)
		if dt == "BOM":
			doc["mon"].update(r.item for r in ra if isinstance(r, dict) and r.get("item"))
		elif dt == gs.DT_HD:
			doc["phieu"].update(r.name for r in ra if isinstance(r, dict) and r.get("name"))
		elif dt == "Item Price":
			doc["mon"].update(r.item_code for r in ra if isinstance(r, dict) and r.get("item_code"))
		return ra
	return patch.object(frappe, "get_all", get_all)


@ca("v1257 bench: giá hợp đồng chờ duyệt đối chiếu đúng giá vốn cộng từ công thức thật, đã bỏ thuế; công thức thiếu giá không ra số; Sales bị chặn; chỉ đọc")
def _():
	t = chu_thu(5).upper()
	nl, trong, banh, thieu = (_mon_thu("KT1257-%s-%s" % (k, t)) for k in ("NL", "TRONG", "BANH", "THIEU"))
	vao_nhom_nl(nl, trong)
	frappe.db.set_value("Item", nl, "valuation_rate", 200, update_modified=False)
	frappe.db.set_value("Item", trong, "valuation_rate", 0, update_modified=False)
	# 100 cái dùng 5.000 đơn vị nguyên liệu giá 200: giá vốn 10.000 một cái.
	_bom(banh, [(nl, 5000)])
	_bom(thieu, [(nl, 5000), (trong, 10)])
	kh = _khach("Khách sỉ kiểm 1257", 1).name
	kh2 = _khach("Khách sỉ kiểm 1257 khác", 1).name
	with patch.object(gs, "san_cua_mon", lambda ma, hn=None: None), patch.object(gs, "_nguong_von", lambda: 35.0), \
			patch.object(thue_ban_ra, "han_8", lambda: thue_ban_ra.HAN_8_LUAT):  # khung bench giữ 8% mãi, ca này cần mốc thật
		a = gs.gui_gia_hd(kh, banh, 44000, tu_ngay=frappe.utils.nowdate(), den_ngay="2027-06-30")
		b = gs.gui_gia_hd(kh, thieu, 44000)
		la("món chưa có mức sàn thì chờ", (a["trang_thai"], b["trang_thai"]), (gs.TT_CHO, gs.TT_CHO))
		c = gs.gui_gia_hd(kh2, banh, 46000)
		gs.duyet_hd(c["name"])
		truoc = frappe.db.get_value(gs.DT_HD, a["name"], ["trang_thai", "gia", "modified"])
		gia_truoc = frappe.db.count("Item Price", {"customer": kh})
		rows = frappe.get_all(gs.DT_HD, filters={"name": ["in", [a["name"], b["name"]]]}, fields=["name", "khach", "mon", "gia", "tu_ngay", "den_ngay"])
		doc = {"mon": set(), "phieu": set()}
		with _chi_cua_ca([nl, trong, banh, thieu], [a["name"], b["name"]], doc):
			dg = gs._danh_gia_phieu(rows)
			la("cửa màn trả đúng hai phiếu của ca", set(gs.danh_gia_cho()["dong"]), {a["name"], b["name"]})
		dung("không đọc công thức, giá, phiếu ngoài ca", doc["mon"] and doc["mon"] <= {nl, trong, banh, thieu} and doc["phieu"] == {a["name"], b["name"]})
		d = dg[a["name"]]
		la("giá vốn, trước thuế 10%, tỉ lệ, còn lại", (d["gia_von"], d["thue"], d["gia_net"], d["ty_le"], d["lai"]), (10000, 10, 40000, 25.0, 30000))
		la("nên duyệt", d["muc"], gs.DX_DUYET)
		la("giá quán khác đang trả", (d["quan_khac"], d["so_quan"]), ([46000, 46000], 1))
		d = dg[b["name"]]
		la("thiếu giá thì chưa đủ số", (d["muc"], d["gia_von"], d["ty_le"]), (gs.DX_THIEU, None, None))
		dung("nêu đúng nguyên liệu thiếu giá", "thiếu giá" in d["ly_do"])
		la("chỉ đọc: phiếu giữ nguyên", frappe.db.get_value(gs.DT_HD, a["name"], ["trang_thai", "gia", "modified"]), truoc)
		la("chỉ đọc: không ghi giá", frappe.db.count("Item Price", {"customer": kh}), gia_truoc)
		bi_chan = False
		with patch.object(gs, "_vai", lambda: {"Sales User", "Sales Manager"}):
			try:
				gs.danh_gia_cho()
			except frappe.PermissionError:
				bi_chan = True
		dung("Sales bị chặn", bi_chan)


@ca("v1257 bench: bản vá execute() đặt mức 40% khi ô còn trống, hàm đọc mức thấy đúng; chạy lại hay giám đốc đã đặt số khác thì giữ")
def _ban_va():
	from vagabond.patches import v1257_nguong_gia_si as vp

	def dat(so):
		frappe.db.set_single_value(vp.SETTINGS, gs.TRUONG_NGUONG, so)
		frappe.clear_document_cache(vp.SETTINGS, vp.SETTINGS)

	dat(0)
	la("còn trống thì chưa có mức", gs._nguong_von(), None)
	la("đặt", vp.execute(), 1)
	frappe.clear_document_cache(vp.SETTINGS, vp.SETTINGS)
	la("hàm đọc thấy 40", gs._nguong_von(), 40.0)
	la("chạy lại không đổi", vp.execute(), 0)
	dat(33)
	la("đã đặt 33 thì giữ", (vp.execute(), gs._nguong_von()), (0, 33.0))


nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings")
