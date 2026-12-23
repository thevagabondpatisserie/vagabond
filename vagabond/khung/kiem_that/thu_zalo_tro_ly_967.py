"""v967 bench: bot Zalo hỗ trợ nhân viên trên cơ sở dữ liệu thật.

Tầng khung không trả lời được: cột mới của nhật ký có thật không, số câu chuyển có tăng không, câu khoá dòng có
chạy không, nhật ký có mang tên người hỏi không, lọc người đã nối và đã nghỉ có đúng không.

Mô hình và Zalo giả, không gọi mạng. Người dùng, dòng nối Zalo, nhật ký do ca tạo. Cài đặt RIÊNG của ca.
"""

from unittest.mock import patch

import frappe

from vagabond import kenh_zalo, tro_ly, zalo_tro_ly
from vagabond import zalo_tro_ly_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

S = "Vagabond Settings"


def _nguoi(ten, vai):
	m = frappe.generate_hash(length=8)
	u = frappe.get_doc({"doctype": "User", "email": "kt967-%s@example.invalid" % m, "first_name": ten, "enabled": 1,
		"send_welcome_email": 0, "roles": [{"role": vai}]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", u.name))
	z = frappe.get_doc({"doctype": zalo_tro_ly.NOI, "user": u.name, "chat_id": "kt967-" + m, "bot": "1", "bat": 1}).insert(ignore_permissions=True)
	_DA_TAO.append((zalo_tro_ly.NOI, z.name))
	return u.name, z.chat_id, z.name


@ca("v967 bot Zalo thật: câu cần quyết ghi nhật ký đúng người hỏi, tới giám đốc có số, giám đốc trả lời thì người hỏi nhận và câu đóng lại")
def _luong():
	if not frappe.db.exists("Role", "Giám đốc"):
		frappe.get_doc({"doctype": "Role", "role_name": "Giám đốc", "desk_access": 1}).insert(ignore_permissions=True)
	nv, chat_nv, noi_nv = _nguoi("Kiểm nhân viên 967", "Sales User")
	gd, chat_gd, noi_gd = _nguoi("Kiểm giám đốc 967", "Giám đốc")
	for o, v in (("tro_ly_bat", 1), ("tro_ly_luot_ngay", 1000), ("tro_ly_luot_thang", 1000000), ("tro_ly_zalo_bat", 1), ("tro_ly_zalo_nguoi", gd)):
		frappe.db.set_single_value(S, o, v)
	frappe.clear_document_cache(S, S)
	la("người đã nối", zalo_tro_ly.nguoi_cua(chat_nv), nv)
	la("mã chat lạ", zalo_tro_ly.nguoi_cua("kt967-khong-co"), None)
	la("giám đốc nhận câu chuyển", zalo_tro_ly.nguoi_nhan(), (gd, chat_gd, "1"))
	la("công tắc", {k: zalo_tro_ly.trang_thai()[k] for k in ("zalo_bat", "zalo_nguoi", "zalo_nguoi_noi")},
		{"zalo_bat": 1, "zalo_nguoi": "Kiểm giám đốc 967", "zalo_nguoi_noi": 1})
	r = zalo_tro_ly.nhan_tin({"message": {"chat": {"id": chat_nv, "chat_type": "PRIVATE"}, "text": "in tem ở đâu", "message_id": chat_nv}}, "1")
	la("nhận tin thật", (r["user"], r["viec"]), (nv, "hoi"))
	la("Zalo gọi lại cùng tin", zalo_tro_ly.nhan_tin({"message": {"chat": {"id": chat_nv, "chat_type": "PRIVATE"}, "text": "in tem ở đâu", "message_id": chat_nv}}, "1"), None)

	gui = []
	hieu = {"loai": T.CAN_QUYET, "cau_hoi": "Xin giảm giá " + chat_nv, "anh": "", "soan_san": "Đơn nào vậy?"}
	cu = frappe.session.user

	def nhan(chat, user, chu):
		del gui[:]
		zalo_tro_ly.tra_loi(chat, chat, 0, "1", user, "hoi", chu, [])
		return [(x[0], x[1]) for x in gui]

	with patch.object(kenh_zalo, "_gui_zalo", lambda c, t, anh=None, bot=None: gui.append((c, t)) or ("Đã gửi", "")), \
			patch.object(kenh_zalo, "_goi", lambda *a, **k: ("Đã gửi", "", None)), \
			patch.object(zalo_tro_ly, "_hieu", lambda *a: hieu), patch.object(tro_ly, "_dem", lambda loc: 0):
		so = []
		for _i in range(2):
			t = nhan(chat_nv, nv, "giảm giá được không")
			la("giám đốc trước, người hỏi sau", [x[0] for x in t], [chat_gd, chat_nv])
			d = frappe.get_all(tro_ly.NHAT_KY, filters={"owner": nv}, order_by="so_chuyen desc", limit=1,
				fields=["name", "so_chuyen", "nguoi_giu", "cau_soan", "trang_thai_chuyen", "kenh", "loai_tra_loi"])[0]
			_DA_TAO.append((tro_ly.NHAT_KY, d.name))
			la("nhật ký", (d.nguoi_giu, d.cau_soan, d.trang_thai_chuyen, d.kenh, d.loai_tra_loi), (gd, "Đơn nào vậy?", "Chờ giám đốc", "Zalo", "Chuyển giám đốc"))
			dung("tin có số", "#%d ok" % d.so_chuyen in t[0][1])
			so.append(d)
		dung("số tăng", so[1].so_chuyen > so[0].so_chuyen)
		t = nhan(chat_gd, gd, "#%d ok" % so[0].so_chuyen)
		la("người hỏi nhận câu soạn", (t[0][0], t[0][1].endswith("Đơn nào vậy?"), t[1][0]), (chat_nv, True, chat_gd))
		la("câu đóng", frappe.db.get_value(tro_ly.NHAT_KY, so[0].name, ["trang_thai_chuyen", "gd_tra_loi"]), ("Đã trả lời", "Đơn nào vậy?"))
		la("câu kia còn chờ", frappe.db.get_value(tro_ly.NHAT_KY, so[1].name, "trang_thai_chuyen"), "Chờ giám đốc")
		la("trả lời lần hai không gửi nữa", [x[0] for x in nhan(chat_gd, gd, "#%d khác" % so[0].so_chuyen)], [chat_gd])
		# Codex #954: người hỏi nghỉ trong lúc câu còn chờ, dòng nối Zalo vẫn bật.
		frappe.db.set_value("User", nv, "enabled", 0)
		la("người đã nghỉ không nhận câu trả lời", [x[0] for x in nhan(chat_gd, gd, "#%d ok" % so[1].so_chuyen)], [chat_gd])
		la("câu vẫn chưa đóng", frappe.db.get_value(tro_ly.NHAT_KY, so[1].name, "trang_thai_chuyen"), "Chờ giám đốc")
		la("tin của người đã nghỉ còn trong hàng đợi", nhan(chat_nv, nv, "in tem ở đâu"), [])
	la("trả lại tài khoản", frappe.session.user, cu)
	frappe.db.set_value(zalo_tro_ly.NOI, noi_gd, "bat", 0)
	la("giám đốc ngừng nhận", zalo_tro_ly.nguoi_nhan()[1], "")
	la("người đã nghỉ", zalo_tro_ly.nguoi_cua(chat_nv), None)


nen.cai_dat_rieng_cho_tep(__name__, S)
