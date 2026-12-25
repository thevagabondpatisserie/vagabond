"""v1040: nhiều phiếu thanh toán nội bộ đính CÙNG một ảnh, trên bảng File thật.

Ảnh trùng nội dung thì Frappe tạo dòng File mới nhưng dùng lại đường dẫn cũ. Ca đi
đúng cửa màn hình (nap_tam, tao, chi_tiet, duyet, tra_lai, huy). Dữ liệu giả.
"""
import base64

import frappe
from frappe.utils import today

from vagabond import de_nghi_chi as dc
from vagabond import tep_dinh_kem as td
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_doi_soat_vendor_579 import _pdf_hop_le


def _anh():
	"""Tải cùng một nội dung qua cửa của app, mỗi lần gọi là một dòng File mới."""
	nd = _pdf_hop_le("bien nhan gia 1037 " + frappe.local.site)   # Frappe mở thử mọi PDF trước khi cất
	r = td.nap_tam(ten="bien-nhan-gia-1037.pdf", noi_dung=base64.b64encode(nd).decode(), phien="kt1037")
	for ten in frappe.get_all("File", filters={"file_url": r["url"]}, pluck="name"):
		if ("File", ten) not in _DA_TAO:
			_DA_TAO.append(("File", ten))
	return r["url"]


def _phieu(tien=400000, url=None):
	url = url or _anh()
	r = dc.tao(frappe.as_json({
		"loai_nghiep_vu": dc.NV_CHI_PHI, "ngay_can_tt": today(), "hinh_thuc": dc.HT_NHAN_VIEN,
		"phuong_thuc": "Tiền mặt",
		"cac_khoan": [{"noi_dung": "Thưởng giả 1037", "so_tien": tien,
			"phan_loai": "Chi phí quản lý doanh nghiệp", "tep": [url]}],
	}))
	_DA_TAO.append((dc.DT, r["ma"]))
	frappe.db.set_value(dc.DT, r["ma"], "trang_thai", dc.TT_CHO_DUYET)
	return r["ma"], url


@ca("v1040 ba phiếu chung một ảnh: mở được cả ba, duyệt, trả lại, huỷ được phiếu lập trước")
def ba_phieu():
	(p1, u1), (p2, u2), (p3, u3) = _phieu(), _phieu(), _phieu()
	la("Frappe dùng chung một đường dẫn", (u1 == u2, u2 == u3), (True, True))
	la("mỗi phiếu một dòng tệp", sorted(frappe.get_all("File", filters={"file_url": u1}, pluck="attached_to_name")),
		sorted([p1, p2, p3]))
	for p in (p1, p2, p3):
		ct = khong_nem("mở phiếu %s" % p, lambda: dc.chi_tiet(p))
		if ct:
			la("nhắc đúng hai phiếu kia", sorted(t["ma"] for t in ct["trung_anh"]), sorted({p1, p2, p3} - {p}))
	khong_nem("duyệt phiếu lập đầu", lambda: dc.duyet(p1))
	la("sang kế toán", frappe.db.get_value(dc.DT, p1, "trang_thai"), dc.TT_CHO_KE_TOAN)
	khong_nem("trả lại phiếu thứ hai", lambda: dc.tra_lai(p2, "Lập trùng, kiểm 1037"))
	la("đã trả lại", frappe.db.get_value(dc.DT, p2, "trang_thai"), dc.TT_TRA_LAI)
	khong_nem("huỷ phiếu thứ hai", lambda: dc.huy(p2, "Lập trùng với phiếu khác, kiểm 1037"))
	la("đã huỷ", frappe.db.get_value(dc.DT, p2, "trang_thai"), dc.TT_HUY)
	la("phiếu đã huỷ thôi được nhắc", [t["ma"] for t in dc.chi_tiet(p1)["trung_anh"]], [p3])


@ca("v1040 lấy đường dẫn ảnh của phiếu khác mà không tải lên: vẫn bị chặn, phiếu cũ giữ nguyên tệp")
def muon_anh():
	p1, u = _phieu()
	try:
		_phieu(url=u)
	except frappe.ValidationError as e:
		dung("đúng câu chặn", "thuộc chứng từ khác" in str(e))
	else:
		dung("phải chặn", False)
	la("tệp vẫn của phiếu đầu", frappe.get_all("File", filters={"file_url": u}, pluck="attached_to_name"), [p1])


@ca("v1040 gỡ ảnh đang soạn: dòng tệp của phiếu đã lập còn nguyên, phiếu đó vẫn mở được")
def go_anh():
	p1, u = _phieu()
	la("cùng đường dẫn", _anh(), u)
	khong_nem("gỡ ảnh đang soạn", lambda: td.go_ra(u))
	la("còn đúng dòng của phiếu", frappe.get_all("File", filters={"file_url": u}, pluck="attached_to_name"), [p1])
	khong_nem("phiếu vẫn mở", lambda: dc.chi_tiet(p1))
