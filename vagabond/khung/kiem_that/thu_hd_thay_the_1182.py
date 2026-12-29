"""v1182: hoá đơn mua bị thay thế trên ERPNext THẬT.

Bản giả không biết ô vgb_to_thay_the có dựng được không, cửa huỷ nháp thật có từ chối tờ đã ghi
sổ không, và sổ cái có giữ nguyên không. Mọi lượt quet() ở đây truyền đúng mã M-Invoice của ca,
màn mở tờ thì chỉ đọc tờ Thay thế cùng mã số thuế giả của ca: không đọc hay sửa tờ thật (luật #592). Chứng từ lùi về điểm lưu (nen.py)."""

from unittest.mock import patch

import frappe
from frappe.utils import today

from vagabond import doi_chieu_mua, hd_thay_the, kenh_zalo
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _phieu

PI = "Purchase Invoice"
TEN = "Món thử v1182"


def _mi(so, trang_thai, mst, dvt, hd_goc=""):
	return _luu(frappe.get_doc({
		"doctype": "MInvoice Invoice", "ma_hd_id": "kiem-1182-" + frappe.generate_hash(length=20),
		"loai": "Đầu vào", "ky_hieu": "C26KTT", "so_hd": so, "ngay_lap": today(),
		"nguoi_mua_ban": "Kiểm thử trong điểm lưu v1182", "mst_doi_tac": mst,
		"tien_truoc_thue": 100000, "tien_thue": 0, "tong_tien": 100000, "trang_thai": trang_thai, "hd_goc": hd_goc,
		"chi_tiet": frappe.as_json([{"ten": TEN, "sluong": 1, "dgia": 100000, "thtien": 100000, "dvtinh": dvt}]),
	}))


def _dung(ghi_so=False):
	so = int(frappe.generate_hash(length=8), 16)
	mst, so_goc = "03" + str(so % 10 ** 8).zfill(8), 30000 + so % 60000
	goc = _phieu([(TEN, 1, 100000)])
	# Món lấy từ kho dữ liệu bench nên đơn vị mỗi lượt một khác: hoá đơn thử ghi đúng đơn vị của
	# món đó, không thì cửa quy đổi đơn vị chặn ghi sổ (bench #1184 chạy trúng món tính bằng Yard).
	dvt = frappe.db.get_value("Item", goc.items[0].item_code, "stock_uom")
	g = _mi(str(so_goc), "Gốc", mst, dvt)
	goc.custom_minvoice_id = g.name
	if not khong_nem("lưu tờ gốc lúc còn là Gốc", lambda: _luu(goc)):
		return None
	if ghi_so and not khong_nem("ghi sổ tờ gốc", lambda: goc.submit() or True):
		return None
	t = _mi(str(so_goc + 7), "Thay thế", mst, dvt, "KH C26KTT - So %s - Ngay %s" % (so_goc, today()))
	moi = _phieu([(TEN, 1, 100000)], goc.items[0].item_code, goc.supplier)
	moi.custom_minvoice_id = t.name
	if not khong_nem("lưu tờ thay thế", lambda: _luu(moi)):
		return None
	return g, t, goc, moi


def _quet(*ma):
	tin = []
	with patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(k) or ["TIN"]):
		kq = khong_nem("quét", lambda: hd_thay_the.quet([m.name for m in ma]))
	return kq, tin


@ca("v1182 trên ERPNext thật: tờ thay thế về sau, bảng còn ghi Gốc, máy huỷ nháp tờ gốc, tờ gốc không ghi sổ được nữa")
def _nhap():
	dung("ô dấu đã dựng", frappe.get_meta(PI).has_field(hd_thay_the.O_DAU))
	x = _dung()
	if not x:
		return
	g, t, goc, moi = x
	# Tờ gốc nằm ngoài danh sách được xét thì không bị đọc sang mà đổi trạng thái (Codex #1193).
	for ds in ((t,), ()):
		la("ngoài danh sách thì không xử", _quet(*ds), ({"huy": [], "bao": []}, []))
		la("tờ gốc ngoài danh sách còn nguyên", (frappe.db.get_value("MInvoice Invoice", g.name, "trang_thai"),
			frappe.db.get_value(PI, goc.name, "vgb_huy") or 0), ("Gốc", 0))
	kq, tin = _quet(g, t)
	la("huỷ đúng tờ gốc", kq, {"huy": [goc.name], "bao": []})
	la("không báo ai", tin, [])
	la("bảng M-Invoice", frappe.db.get_value("MInvoice Invoice", g.name, "trang_thai"), "Bị thay thế")
	goc.reload()
	moi.reload()
	la("tờ gốc huỷ nháp, tờ mới còn nguyên", (goc.docstatus, goc.vgb_huy, moi.docstatus, moi.vgb_huy or 0), (0, 1, 0, 0))
	la("chạy lại không đổi", _quet(g, t)[0], {"huy": [], "bao": []})
	chan = ""
	try:
		goc.submit()
	except Exception as e:
		chan = nen.cau_loi(e)
	dung("tờ huỷ nháp không ghi sổ được: %s" % chan, bool(chan))
	# Tờ của người bán khác đóng vai bản ghi ngoài ca: mở màn không được đọc tới, không được đổi.
	ngoai = _mi("905", "Thay thế", "0499999999", "Cái", "KH C26KTT - So 900 - Ngay %s" % today())
	truoc = frappe.db.get_value("MInvoice Invoice", ngoai.name, ["trang_thai", "modified"])
	doc, that = [], hd_thay_the._to_thay_the

	def ghi(*a, **k):
		ra = that(*a, **k)
		doc.extend(x["name"] for x in ra)
		return ra
	with patch.object(hd_thay_the, "_to_thay_the", ghi):
		r = khong_nem("mở màn tờ gốc", lambda: doi_chieu_mua.xem(goc.name)) or {}
	la("màn chỉ đọc tờ Thay thế của ca", doc, [t.name])
	la("tờ ngoài ca giữ nguyên", frappe.db.get_value("MInvoice Invoice", ngoai.name, ["trang_thai", "modified"]), truoc)
	la("màn trỏ sang tờ mới", ((r.get("thay_the") or {}).get("to") or {}).get("name"), moi.name)
	r = khong_nem("mở màn tờ mới", lambda: doi_chieu_mua.xem(moi.name)) or {}
	la("tờ mới vẫn mở được tờ cũ đã huỷ nháp", ((r.get("thay_the") or {}).get("to") or {}).get("name"), goc.name)


@ca("v1182 trên ERPNext thật: tờ gốc đã ghi sổ thì chứng từ và sổ cái giữ nguyên từng dòng, chỉ báo Kế toán")
def _da_ghi_so():
	x = _dung(ghi_so=True)
	if not x:
		return
	g, t, goc, _moi = x
	doc_so = lambda: [(r.account, r.debit, r.credit, r.is_cancelled) for r in frappe.get_all("GL Entry",
		filters={"voucher_type": PI, "voucher_no": goc.name}, fields=["account", "debit", "credit", "is_cancelled"], order_by="name")]
	truoc = doc_so()
	dung("có sổ cái", bool(truoc))
	kq, tin = _quet(g, t)
	la("chỉ báo", kq, {"huy": [], "bao": [goc.name]})
	la("đúng một tin", [k["ma_tin"] for k in tin], ["kt_hd_mua_thay_the"])
	goc.reload()
	la("vẫn đã ghi sổ", (goc.docstatus, goc.vgb_huy or 0), (1, 0))
	la("sổ cái giữ nguyên", doc_so(), truoc)
	la("lượt sau không báo lại", _quet(g, t), ({"huy": [], "bao": []}, []))


@ca("v1190 trên ERPNext thật: danh sách đọc lúc còn nháp mà tờ đã ghi sổ xong thì không huỷ, sổ cái giữ nguyên, báo đúng (Codex #1201)")
def _ghi_so_chen_giua():
	x = _dung(ghi_so=True)
	if not x:
		return
	g, t, goc, _moi = x
	so = lambda: frappe.get_all("GL Entry", filters={"voucher_type": PI, "voucher_no": goc.name},
		fields=["account", "debit", "credit", "is_cancelled"], order_by="name")
	truoc, that = so(), frappe.get_all

	def cu(dt, *a, **k):
		ra = that(dt, *a, **k)
		for r in ra if dt == PI else ():
			if r.get("name") == goc.name and "docstatus" in r:
				r["docstatus"] = 0
		return ra
	with patch.object(frappe, "get_all", cu):
		kq, tin = _quet(g, t)
	la("chỉ báo", kq, {"huy": [], "bao": [goc.name]})
	la("tin nói đã ghi sổ", [k["khoa"] for k in tin], ["hd-thay-the:%s:so" % goc.name])
	goc.reload()
	la("vẫn đã ghi sổ", (goc.docstatus, goc.vgb_huy or 0), (1, 0))
	la("sổ cái giữ nguyên", so(), truoc)


@ca("v1182 bản vá tích tin mới cho nhóm chạy được hai lần, không nổ")
def _ban_va():
	from vagabond.patches import v1182_tin_hd_thay_the as v
	goi = []
	with patch.object(kenh_zalo, "tich_theo_moc", lambda ma: goi.append(ma) or 0):
		v.execute()
		v.execute()
	la("gọi đúng tin", goi, [("kt_hd_mua_thay_the",)] * 2)
