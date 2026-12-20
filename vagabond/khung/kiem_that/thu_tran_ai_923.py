"""v923 bench (#885): bản vá bật Trần chi AI mặc định chạy thật execute() trên Vagabond Settings, và cổng
trần mo_hinh_ai đọc Cài đặt thật sau bản vá chặn cả Trợ lý trả lời khách.

Cài đặt RIÊNG của ca (nen.cai_dat_rieng_cho_tep, loại 15): ca bắt đầu với Vagabond Settings trống, không
đọc và không ghi dòng thật; khung so tabSingles trước và sau. Không gọi API, không ghi dòng chi phí:
số đã chi trong ngày thay bằng số giả của ca."""
from unittest.mock import patch

import frappe

from vagabond import chi_phi_ai as C
from vagabond import chi_phi_ai_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

S = "Vagabond Settings"


def _dat(bat, usd):
	frappe.db.set_single_value(S, "ai_tran_bat", bat)
	frappe.db.set_single_value(S, "ai_tran_usd_ngay", usd)


def _doc():
	r = dict(frappe.db.sql("select field, value from `tabSingles` where doctype=%s and field in "
		"('ai_tran_bat', 'ai_tran_usd_ngay')", (S,)))
	return (int(float(r.get("ai_tran_bat") or 0)), float(r.get("ai_tran_usd_ngay") or 0))


@ca("v923 thật: bản vá execute() bật trần 5 USD khi trần tắt và ô số chưa điền; chạy lại không đổi; giám đốc đã đặt số rồi tắt thì giữ")
def _ban_va():
	from vagabond.patches import v923_bat_tran_ai as vp

	la("Cài đặt trống: bật", vp.execute(), 1)
	la("đọc lại sau bản vá", _doc(), (1, T.TRAN_MAC_DINH))
	la("chạy lại không đổi", vp.execute(), 0)
	_dat(0, 0)
	la("tắt với số 0 mặc định: bật", vp.execute(), 1)
	_dat(0, 7)
	la("giám đốc đã đặt 7 rồi tắt: giữ", vp.execute(), 0)
	la("vẫn tắt, số 7", _doc(), (0, 7.0))
	_dat(1, 2)
	la("trần đang bật 2 USD: không đụng", vp.execute(), 0)
	la("vẫn 2 USD", _doc(), (1, 2.0))


@ca("v923 thật: sau bản vá, cổng trần đọc Cài đặt thật chặn Trả lời khách ở 80% (4 USD) nhưng còn cho việc người bấm tới 5 USD")
def _cong():
	from vagabond.patches import v923_bat_tran_ai as vp

	vp.execute()
	frappe.clear_document_cache(S, S)
	la("trần đang áp", C.tran_dang_ap(), T.TRAN_MAC_DINH)
	with patch.object(C, "da_chi_tam", lambda ngay=None: 4.0):
		dung("trả lời khách bị chặn ở 4 USD", "80%" in C.kiem_tran("tra_loi_khach"))
		dung("Gợi ý cho Sales bị chặn ở 4 USD", C.kiem_tran("goi_y_sales") != "")
		la("AI soạn bài đăng (người bấm) còn được gọi", C.kiem_tran("soan_bai"), "")
	with patch.object(C, "da_chi_tam", lambda ngay=None: 5.0):
		dung("chạm đủ trần: việc người bấm cũng dừng", C.kiem_tran("soan_bai") != "")


nen.cai_dat_rieng_cho_tep(__name__, S)
