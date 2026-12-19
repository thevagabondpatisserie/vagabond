"""v916 Luật lõi gợi ý công thức: ca tích hợp THẬT trên ERPNext (anh Việt 19/12/2026).

Tầng khung chốt chữ tắt và phép nhớ. Tầng này hỏi điều bản giả không trả lời được: câu
SQL của ung_vien_ma lọc theo cây Nhóm món thật (lft, rgt, nhóm con) có bỏ công cụ dụng cụ
không; bao bì chỉ ra khi xin; phiếu đã gửi trên bảng thật được máy nhớ, mã nhớ nhầm vào
công cụ bị lọc lại. Dữ liệu giả, mã thử ngẫu nhiên, điểm lưu của nen.py.
"""

import json
import unittest.mock as um
import uuid

import frappe

from vagabond import de_xuat_cong_thuc as dx
from vagabond import doc_so_cong_thuc as ds
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom


def _nhom(ten, cha=None, la_nhom=0):
	if not frappe.db.exists("Item Group", ten):
		g = frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "is_group": la_nhom,
			"parent_item_group": cha or frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")})
		g.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Item Group", g.name))
	return ten


def _ma(ma, ten, nhom):
	it = frappe.new_doc("Item")
	it.item_code = ma
	it.item_name = ten
	it.item_group = nhom
	it.stock_uom = "Gram"
	it.is_stock_item = 1
	it.flags.ignore_permissions = True
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


@ca("v916 luật lõi: gợi ý mã cho công thức chỉ lấy nguyên liệu, bán thành phẩm (cả nhóm con); công cụ không bao giờ; bao bì chỉ khi xin")
def _loc_nhom():
	_uom("Gram")
	tag = uuid.uuid4().hex[:5].upper()
	nl = _nhom("Nguyên vật liệu Thô", la_nhom=1)
	# Nhóm con dưới nhóm nguyên liệu: vẫn được nhận (lọc theo cây, không theo tên lá).
	la_nl = _nhom("KT916 Sữa kem " + tag, nl) if frappe.db.get_value("Item Group", nl, "is_group") else nl
	cc = _nhom("Công cụ Dụng cụ")
	bb = _nhom("Bao bì")
	w = _ma("KT916-WHIP-" + tag, "Whipping cream thử %s" % tag, la_nl)
	gel = _ma("KT916-GELA-" + tag, "Gel mass thử %s" % tag, la_nl)
	cay = _ma("KT916-CAY-" + tag, "Cây đánh trứng Whip Light thử %s" % tag, cc)
	tui = _ma("KT916-TUI-" + tag, "Túi đá gel thử %s" % tag, cc)
	hop = _ma("KT916-HOP-" + tag, "Hộp whipping thử %s" % tag, bb)

	ma = lambda ds_: [u["ma"] for u in ds_]
	# Câu SQL ngày mua chạy thật trên hoá đơn, phiếu nhập: mã vừa tạo chưa mua lần nào.
	la("mã mới chưa có lần mua", dx.ngay_mua_gan([w, gel, cay]), {})
	# Các phép dưới coi mã của ca vừa mua hôm nay, để mã đã mua sẵn trên bench không đẩy chúng ra.
	nay = frappe.utils.getdate()
	_moi = um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if "KT916-" in m})
	_moi.start()
	r = ma(dx.ung_vien_ma("Whip"))
	dung("Whip ra whipping cream ở nhóm con nguyên liệu", w in r)
	dung("Whip không ra cây đánh trứng", cay not in r)
	dung("dòng công thức con không ra bao bì", hop not in r)
	dung("dòng thành phẩm xin bao bì thì có hộp", hop in ma(dx.ung_vien_ma("Whip", bao_bi=True)))
	dung("có bao bì vẫn không có công cụ", cay not in ma(dx.ung_vien_ma("Whip", bao_bi=True)))
	r = ma(dx.ung_vien_ma("Gel"))
	dung("Gel ra gel mass, không ra túi đá gel", gel in r and tui not in r)
	r = ma(dx.ung_vien_ma("túi đá gel"))
	dung("gõ thẳng tên công cụ cũng không ra", tui not in r)
	la("ma_trong_nhom bỏ mã công cụ, giữ nguyên liệu", sorted(ma(dx.ma_trong_nhom([cay, w, gel]))), sorted([w, gel]))
	_moi.stop()
	# Nguyên liệu không có lần mua nào gần đây thì không lên gợi ý khi có mã khác còn mua.
	with um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if m == w}):
		r = ma(dx.ung_vien_ma("Gel mass thử %s" % tag))
		dung("gel mass chưa mua lần nào mà có mã khác còn mua (whipping cùng chữ thử): không gợi ý", gel not in r and w in r)

	# Máy nhớ: hai phiếu đã gửi chọn whipping cho chữ "Whip", một phiếu cũ chọn nhầm cây
	# đánh trứng cho "Wh-x": mã nhầm bị lọc, không gợi ý lại.
	viet = "Wh %s" % tag
	for i, m in enumerate((w, w, cay)):
		doc = frappe.new_doc(dx.DT)
		doc.loai = dx.LOAI_MOI
		doc.trang_thai = dx.TT_CHO
		doc.nguoi_de_xuat = frappe.session.user
		doc.ten_banh = "Bánh thử %s %d" % (tag, i)
		v = viet if i < 2 else viet + " x"
		doc.du_lieu = json.dumps({"sizes": [], "dong": [{"id": "s0", "ten": "Kem", "con": {"me": 0, "dong": [
			{"viet": v, "ten": "x", "ma": m, "sl": 10, "dvt": "Gram"}]}}]}, ensure_ascii=False)
		doc.flags.vgb_de_xuat_ct = True
		doc.insert(ignore_permissions=True)
		nen._DA_TAO.append((dx.DT, doc.name))
	with um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if "KT916-" in m}):
		tim = ds._bo_nho()
		k = ds.khop_ma(viet, tim(viet))
		la("hai phiếu đã gửi cùng chọn whipping: lần sau tự khớp", k["ma"], w)
		r = tim(viet + " x")
		dung("mã nhớ nhầm vào công cụ bị lọc lại", cay not in ma(r))
