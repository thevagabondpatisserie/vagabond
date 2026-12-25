"""v1042: người lập không tự đổi được trạng thái, dấu duyệt, số tiền phiếu của mình qua API. ERPNext thật, dữ liệu giả."""
import json

import frappe
import frappe.client
from frappe.utils import flt, today

from vagabond import de_nghi_chi as dc
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_doi_chieu_ncc_977 import _nguoi
from vagabond.khung.kiem_that.thu_ttnb_may_1040 import _tep


def _chan(nhan, ham, chu):
	try:
		ham()
	except frappe.PermissionError as e:
		dung("%s: %s" % (nhan, e), chu in str(e))
	else:
		dung(nhan + ": phải chặn", False)


def _lap():
	ma = dc.tao(json.dumps({"loai_nghiep_vu": dc.NV_CHI_PHI, "ngay_can_tt": today(), "hinh_thuc": dc.HT_NHAN_VIEN, "phuong_thuc": "Tiền mặt",
		"cac_khoan": [{"noi_dung": "Mua giả 1041", "so_tien": 120000, "phan_loai": "Chi phí quản lý doanh nghiệp",
			"loai_chung_tu": "Bảng kê không hoá đơn", "tep": [_tep("1041 " + frappe.generate_hash(length=6))]}]}))["ma"]
	_DA_TAO.append((dc.DT, ma))
	return ma


def _doc(ma, *o):
	r = frappe.db.get_value(dc.DT, ma, list(o), as_dict=True)
	return tuple(r[k] for k in o)


@ca("v1042 người lập gọi thẳng API: không tự duyệt, không đổi số tiền sau khi gửi; gửi, trả lại, sửa, gửi lại vẫn chạy")
def _api():
	lap, duyet = _nguoi(), _nguoi("AP Officer")
	goc = frappe.session.user
	dat = frappe.client.set_value
	try:
		frappe.set_user(lap)
		p = _lap()
		_chan("Nháp thành đã duyệt", lambda: dat(dc.DT, p, "trang_thai", dc.TT_HOAN_TAT), "chỉ đổi bằng nút")
		_chan("đứng tên người khác", lambda: dat(dc.DT, p, "nguoi_tao", duyet), "chỉ đổi bằng nút")
		_chan("ghi sẵn dấu duyệt", lambda: dat(dc.DT, p, json.dumps({"duyet_boi": duyet, "kt_boi": duyet})), "chỉ đổi bằng nút")
		def moi():
			d = frappe.get_doc(dc.DT, p).as_dict()
			for k in ("name", "creation", "modified", "owner", "noi_dung_ck"):
				d.pop(k, None)
			for x in d["cac_khoan"]:
				x.pop("name", None)
			d.update({"trang_thai": dc.TT_HOAN_TAT, "flags": {"vgb_buoc_ttnb": 1}})
			frappe.client.insert(json.loads(frappe.as_json(d)))
		_chan("tạo phiếu đã duyệt sẵn, kèm cờ giả", moi, "phải là Nháp")
		dat(dc.DT, p, "ghi_chu", "Người lập ghi thêm")
		la("Nháp vẫn sửa được", _doc(p, "ghi_chu", "trang_thai"), ("Người lập ghi thêm", dc.TT_NHAP))
		dc.gui_duyet(p)
		la("gửi duyệt", _doc(p, "trang_thai"), (dc.TT_CHO_DUYET,))
		dong = frappe.db.get_value("Vagabond De Nghi Chi Dong", {"parent": p}, "name")
		_chan("nâng tiền sau khi gửi", lambda: dat("Vagabond De Nghi Chi Dong", dong, "so_tien", 480000), "đã gửi duyệt")
		_chan("đổi tài khoản nhận sau khi gửi", lambda: dat(dc.DT, p, "so_tk", "000999"), "đã gửi duyệt")
		d = json.loads(frappe.as_json(frappe.get_doc(dc.DT, p).as_dict()))
		frappe.client.save(d)
		la("lưu lại không đổi gì", _doc(p, "trang_thai", "tong_tien"), (dc.TT_CHO_DUYET, 120000))
		frappe.set_user(duyet)
		_chan("người duyệt cũng không nhảy bước", lambda: dat(dc.DT, p, "trang_thai", dc.TT_HOAN_TAT), "chỉ đổi bằng nút")
		dc.tra_lai(p, "Ghi rõ hơn")
		frappe.set_user(lap)
		dat("Vagabond De Nghi Chi Dong", dong, "so_tien", 130000)
		la("bị trả lại thì sửa được", (_doc(p, "trang_thai")[0], flt(_doc(p, "tong_tien")[0])), (dc.TT_TRA_LAI, 130000))
		dc.gui_duyet(p)
		frappe.set_user(duyet)
		dc.duyet(p)
		la("duyệt bằng nút vẫn sang kế toán", _doc(p, "trang_thai", "duyet_boi"), (dc.TT_CHO_KE_TOAN, duyet))
	finally:
		frappe.set_user(goc)
