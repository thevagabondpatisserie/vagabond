"""v1234: ca Nháp do Lịch tự chạy cũ chép sang tuần tới coi như ca máy đề xuất, để bấm Đề xuất lịch là soạn lại được.

Không có bước này thì người phụ trách phải bỏ tay từng ca nháp cũ. Chỉ đụng ca Nháp của ngày chưa tới, chưa chấm,
do việc nền ghi (người tạo là Administrator, không phải người phụ trách), sinh đúng lúc máy lặp ghi ở sổ Vagabond
Tuan Lich và chưa ai sửa. Tìm ra nhiều hơn số ca sổ ghi máy đã lặp thì không chứng minh được dòng nào của máy, để
nguyên hết. Ca đã gửi, ca xếp tay, ca người phụ trách đổi (dòng mới, người tạo khác) giữ nguyên (Codex #1265).
"""

import datetime

import frappe

CHENH = datetime.timedelta(minutes=5)


def execute(chi_tuan_lich=None):
	"""chi_tuan_lich: ca bench chỉ đưa sổ của ca, không đọc bản ghi thật."""
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	loc = {"lap_luc": ["is", "set"], "tuan": [">", hn - datetime.timedelta(days=7)]}
	if chi_tuan_lich is not None:
		loc["name"] = ["in", list(chi_tuan_lich) or [""]]
	n = 0
	for r in frappe.get_all("Vagabond Tuan Lich", filters=loc, fields=["bo_phan", "tuan", "lap_luc", "lap_so"], limit_page_length=0):
		ds = frappe.db.sql("""select name from `tabVagabond Lich Ca` where bo_phan=%s and ngay between %s and %s and trang_thai='Nháp'
			and ifnull(phat_sinh, 0)=0 and vao_luc is null and owner='Administrator' and modified=creation and creation between %s and %s for update""",
			(r.bo_phan, max(r.tuan, hn + datetime.timedelta(days=1)), r.tuan + datetime.timedelta(days=6), r.lap_luc - CHENH, r.lap_luc + CHENH))
		if len(ds) > int(r.lap_so or 0):
			continue
		for x in ds:
			frappe.db.set_value("Vagabond Lich Ca", x[0], "de_xuat", 1, update_modified=False)
			n += 1
	return n
