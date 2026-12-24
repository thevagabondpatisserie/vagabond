"""v1005 ca TÍCH HỢP: truy vấn thật của chuông và phần báo bot Zalo hết hạn mức.

Bản giả không biết or_filters, tabDefaultValue và câu đọc phòng ban có chạy trên MariaDB không.
Ca chỉ tạo dòng sổ tin và mốc giả, lọc về đúng dòng của ca, không đọc dòng thật; mọi thứ lùi về điểm lưu.
"""

from unittest.mock import patch

import frappe
from frappe.utils import now_datetime

from vagabond.khung.kiem_that.nen import ca, la


@ca("v1005 thật: chuông hiện tin rớt vì hết hạn mức, không hiện lỗi khác; mốc báo giám đốc chỉ một lần; câu đọc phòng ban chạy được")
def _han_muc():
	from vagabond import chuong, han_muc_bot, thong_bao, zalo_rieng

	ma = "kiem1005_" + frappe.generate_hash(length=6)
	ten = {}
	for k, tt, loi in (("gui", "Đã gửi", ""), ("het", "Lỗi", "Zalo báo lỗi 429: Quota exceeded"),
			("khac", "Lỗi", "Zalo báo lỗi 410: chat"), ("cho", "Chờ gửi", "")):
		n = "KIEM1005-" + frappe.generate_hash(length=10)
		frappe.get_doc({"doctype": "Vagabond Tin Kenh", "name": n, "khoa": n, "chat_id": "kiem-1005", "loai": "viec",
			"noi_dung": "Tin giả " + k, "ma_tin": ma, "trang_thai": tt, "loi": loi, "luc_gui": now_datetime()}).insert(ignore_permissions=True)
		ten[k] = n
	la("chuông", {r.name for r in chuong._doc_tin([ma])}, {ten["gui"], ten["het"]})
	bao = []
	bot = "kiem-" + ma
	with patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: bao.append(a)), patch.object(han_muc_bot, "_lan_dau", lambda *a: True), \
			patch.object(frappe.db, "commit", lambda: None):
		han_muc_bot._bao_mot_lan(bot, 80, "t", "x")
		han_muc_bot._bao_mot_lan(bot, 80, "t", "x")
	la("báo một lần", len(bao), 1)
	frappe.db.sql("select name, %s as phong_ban from `tabUser` where name = %%s" % zalo_rieng._cot_phong_ban(), ("khong-co@vi-du.vn",))
