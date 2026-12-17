"""v890 giá sỉ ba tầng: ca tích hợp trên ERPNext thật.

Bảng giá sỉ của ca có tên ngẫu nhiên; bảng quán mới và bảng mức sàn của ca được
gắn bằng patch hàm chọn bảng (gia_si.bang_quan_moi, bang_muc_san), nên các bảng
gieo sẵn trên site không bị đọc hay sửa. Khách thử do ca tạo; món là món bán có
sẵn, chỉ đọc. Chốt:
  - quán chưa có gì trả giá bảng quán mới, có mức số lượng;
  - giá hợp đồng thấp hơn bảng mức sàn: chưa ghi dòng giá riêng, quán vẫn trả
    giá bảng; Kế toán duyệt thì ghi đúng một dòng Item Price có customer và quán
    trả giá hợp đồng;
  - giá không thấp hơn mức sàn ghi ngay;
  - người không phải giám đốc lưu bảng (kể cả qua Desk) bị chặn ở validate.
Savepoint của nen.py, không commit, không gửi tin (cờ vagabond_kiem_that).
"""
from unittest.mock import patch

import frappe

from vagabond import banh_si as bs
from vagabond import gia_si as gs
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _khach, _mon_ban_co_ton


def _bang(kieu, dong, **kw):
	d = frappe.get_doc(dict({"doctype": gs.DT_BANG, "ten": "Bảng kiểm 890 " + frappe.generate_hash(length=8), "kieu": kieu,
		"muc_2": 50, "muc_3": 200, "tat": 0, "dong": dong}, **kw))
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


def _ip_khach(kh):
	return frappe.get_all("Item Price", filters={"price_list": bs.BANG_GIA, "customer": kh}, fields=["item_code", "price_list_rate"])


@ca("v890 bench: quán mới trả giá bảng quán mới có mức; giá hợp đồng dưới mức sàn chờ Kế toán, duyệt thì ghi đúng một dòng giá riêng; bằng mức sàn ghi ngay")
def _():
	ma = _mon_ban_co_ton()
	if not ma:
		frappe.throw("Site chưa có món bán để dựng bảng giá sỉ thử.")
	moi = _bang(gs.KIEU_BA, [{"mon": ma, "gia_1": 33000, "gia_2": 31000, "gia_3": 29000}])
	san = _bang(gs.KIEU_MOT, [{"mon": ma, "gia_1": 30000}])
	kh = _khach("Khách sỉ kiểm 890", 1).name
	with patch.object(gs, "bang_quan_moi", lambda: moi), patch.object(gs, "bang_muc_san", lambda: san):
		g = bs.gia_cua_khach(kh)[ma]
		la("bảng quán mới", (g["nguon"], g["gia"], g["muc"]), (gs.NGUON_CHUNG, 33000, [[1, 33000], [50, 31000], [200, 29000]]))
		la("lập đơn 60 cái lấy mức 50", bs._gia_sl(g, 60), 31000)
		kq = bs.luu_gia(kh, ma, "29.000")
		la("dưới mức sàn chờ Kế toán", kq["trang_thai"], gs.TT_CHO)
		la("chưa ghi dòng giá riêng", _ip_khach(kh), [])
		la("quán vẫn trả giá bảng", bs.gia_cua_khach(kh)[ma]["nguon"], gs.NGUON_CHUNG)
		la("phiếu chờ lưu mức sàn", frappe.db.get_value(gs.DT_HD, kq["name"], "gia_san"), 30000)
		gs.duyet_hd(kq["name"])
		la("duyệt: một dòng giá riêng đúng giá", [(r.item_code, r.price_list_rate) for r in _ip_khach(kh)], [(ma, 29000.0)])
		g = bs.gia_cua_khach(kh)[ma]
		la("quán trả giá hợp đồng", (g["nguon"], g["gia"]), (gs.NGUON_HD, 29000))
		la("phiếu đã duyệt", frappe.db.get_value(gs.DT_HD, kq["name"], "trang_thai"), gs.TT_DUYET)
		kq2 = bs.luu_gia(kh, ma, 30000)
		la("bằng mức sàn ghi ngay", kq2["trang_thai"], gs.TT_DUYET)
		la("giá mới áp", bs.gia_cua_khach(kh)[ma]["gia"], 30000)
		dung("mọi dòng giá của khách nằm ở bảng giá riêng", frappe.db.count("Item Price", {"customer": kh,
			"price_list": ["!=", bs.BANG_GIA]}) == 0)


@ca("v890 bench: quán gán bảng của quán thì trả giá bảng đó thay bảng quán mới; Sales lưu bảng giá sỉ bị chặn cả khi lưu thẳng doctype")
def _():
	ma = _mon_ban_co_ton()
	moi = _bang(gs.KIEU_BA, [{"mon": ma, "gia_1": 33000}])
	thuong = _bang(gs.KIEU_MOT, [{"mon": ma, "gia_1": 31500}])
	kh = _khach("Khách sỉ kiểm 890 bậc", 0).name
	with patch.object(gs, "bang_quan_moi", lambda: moi), patch.object(gs, "bang_muc_san", lambda: None):
		gs.gan_bac(kh, thuong)
		la("ghi bảng lên khách", frappe.db.get_value("Customer", kh, "vgb_si_bang_gia"), thuong)
		g = bs.gia_cua_khach(kh)[ma]
		la("bảng của quán thắng", (g["nguon"], g["gia"]), (gs.NGUON_BAC, 31500))
		gs.gan_bac(kh, "")
		la("về bảng quán mới", bs.gia_cua_khach(kh)[ma]["nguon"], gs.NGUON_CHUNG)
	d = frappe.get_doc(gs.DT_BANG, thuong)
	d.dong[0].gia_1 = 1000
	bi_chan = False
	with patch.object(gs, "_vai", lambda: {"Sales Manager", "Sales User"}):
		try:
			d.save(ignore_permissions=True)
		except frappe.PermissionError:
			bi_chan = True
	dung("Sales lưu bảng bị chặn", bi_chan)
	la("giá trong bảng giữ nguyên", frappe.db.get_value(gs.DT_DONG, {"parent": thuong}, "gia_1"), 31500)
