"""Hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b). Mọi thao tác đi qua
vagabond/ho_so_nhan_su.py. Có giấy tờ cá nhân nên chỉ quản trị hệ thống đọc được trên Desk."""
import frappe
from frappe.model.document import Document


class VagabondHoSoNhanSu(Document):
	def validate(self):
		# Mọi đường ghi (Desk, nhập hàng loạt, API chung) phải đi qua ho_so_nhan_su.py để
		# giữ đúng bước duyệt, quyền xem giấy tờ và luật đặt tên tệp.
		if not self.flags.get("vgb_ho_so"):
			frappe.throw("Hồ sơ nhân sự chỉ sửa trên app: Việc cần làm hoặc Hồ sơ nhân sự của tôi.")

	def on_update(self):
		# v944: mọi lần sửa hồ sơ của người đã là Nhân viên có dòng lịch sử (lich_su_ns.py).
		from vagabond import lich_su_ns
		lich_su_ns.sau_luu(self)
