"""v768 ca TÍCH HỢP: câu đọc ứng viên của nhịp Chữ ký CQT chạy trên MariaDB thật.

Tầng một không chạy được SQL nên đột biến bỏ nhánh "tờ không nối M-Invoice chưa
kiểm" lọt (Codex #705). Ca dựng sáu hoá đơn mua GIẢ bằng db_insert (không qua
validate, không ghi sổ), gọi ung_vien với đúng danh sách tờ của ca (không đọc tờ
thật, luật #592), và chốt tờ nào được chọn. Mọi thứ lùi về điểm lưu, xem nen.py.
"""

import frappe

from vagabond.khung.kiem_that.nen import ca, dung, la


@ca("v768 thật: nhịp Chữ ký CQT chọn tờ có M-Invoice chưa đủ, tờ không nối M-Invoice chưa kiểm; bỏ tờ đủ, tờ hỏng 5 lần, tờ huỷ")
def _ung_vien_768():
	from vagabond import chu_ky_cqt as c

	if not frappe.get_meta("Purchase Invoice").has_field(c.TRUONG):
		from vagabond.truong_tu_them import _dung_nhom
		_dung_nhom(c.TRUONG_MOI, "chu_ky_cqt")
		frappe.clear_cache(doctype="Purchase Invoice")
	dung("bench có ô Chữ ký CQT", frappe.get_meta("Purchase Invoice").has_field(c.TRUONG))
	if not frappe.get_meta("Purchase Invoice").has_field("custom_minvoice_id"):
		dung("bench có ô MInvoice id", False)
		return
	mau = {
		"a_thieu": dict(custom_minvoice_id="MI-KIEM768-A", tt=c.CK_THIEU, lan=1, ds=1),
		"b_du": dict(custom_minvoice_id="MI-KIEM768-B", tt=c.CK_CO, lan=0, ds=1),
		"c_hong5": dict(custom_minvoice_id="MI-KIEM768-C", tt=c.CK_CHUA, lan=c.LOI_TOI_DA, ds=1),
		"d_tay_chua_kiem": dict(custom_minvoice_id="", tt=None, lan=0, ds=1),
		"e_tay_da_kiem": dict(custom_minvoice_id="", tt=c.CK_CHUA, lan=0, ds=1),
		"f_huy": dict(custom_minvoice_id="MI-KIEM768-F", tt=None, lan=0, ds=2),
		"g_moi": dict(custom_minvoice_id="MI-KIEM768-G", tt=None, lan=0, ds=0),
	}
	ten = {}
	for k, v in mau.items():
		d = frappe.new_doc("Purchase Invoice")
		d.name = "KIEM768-%s-%s" % (k, frappe.generate_hash(length=6))
		d.docstatus = v["ds"]
		d.posting_date = "2026-12-01"
		d.custom_minvoice_id = v["custom_minvoice_id"]
		d.set(c.TRUONG, v["tt"])
		d.set(c.TRUONG_LAN, v["lan"])
		d.db_insert()
		ten[k] = d.name
	chon = sorted(r.name for r in c.ung_vien(gioi_han=100, chi_ten=list(ten.values())))
	la("đúng các tờ được chọn", chon, sorted([ten["a_thieu"], ten["d_tay_chua_kiem"], ten["g_moi"]]))
	la("giới hạn mỗi nhịp được tôn trọng", len(c.ung_vien(gioi_han=1, chi_ten=list(ten.values()))), 1)
