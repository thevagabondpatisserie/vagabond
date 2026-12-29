"""v1210: bỏ tên hồ sơ sai loại giấy để nhịp đặt tên làm lại.

Bảng loại giấy cũ gọi mọi tệp trên phiếu chi là "uỷ nhiệm chi", kể cả phiếu xuất kho, hoá đơn, biên
nhận; tệp lệnh chi xuất từ lô cũng thế. Ngược lại tờ uỷ nhiệm chi trên hồ sơ thanh toán mang tên
"Chứng từ khác". Bản vá so từng tệp với nơi ghi nhận uỷ nhiệm chi (`ten_ho_so.la_unc`).

Chỉ đụng hai ô tên hiển thị; tệp, tên gốc, chứng từ và sổ sách giữ nguyên. Chạy lại không đổi gì thêm."""

import frappe

from vagabond import ten_ho_so as th

LUOT = 500


def execute(chi=None):
	"""chi: chỉ xét các dòng File này (ca kiểm trên site thật). Trả số tệp được trả về hàng đặt tên."""
	if not th.cot():
		return 0
	loc = {"attached_to_doctype": ["in", ["Payment Entry", "Vagabond Ho So TT", "Vagabond Lo Chi"]], th.O_LOAI: ["in", ["uy-nhiem-chi", "chung-tu"]]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	ds = frappe.get_all("File", filters=loc, limit_page_length=0,
		fields=["name", "file_name", "file_url", "attached_to_doctype", "attached_to_name", "attached_to_field", th.O_LOAI])
	so = 0
	for i in range(0, len(ds), LUOT):
		lo = ds[i:i + LUOT]
		unc = th.la_unc(lo)
		sai = [f.name for f in lo if (f.name in unc) != (f.get(th.O_LOAI) == "uy-nhiem-chi")]
		if sai:
			frappe.db.set_value("File", {"name": ["in", sai]}, {th.O_TEN: "", th.O_LOAI: ""}, update_modified=False)
			so += len(sai)
	return so
