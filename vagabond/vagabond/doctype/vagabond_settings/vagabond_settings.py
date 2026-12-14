import frappe
from frappe.model.document import Document


class VagabondSettings(Document):
	def validate(self):
		if self.phu_thu and self.phu_thu < 0:
			frappe.throw("Phu thu khong duoc am")
		if not (self.kitchen_lat and self.kitchen_lng):
			frappe.throw("Phai co toa do bep thi moi hoi duoc phi giao")
		# v716: khoá IndexNow gõ tay phải đúng dạng; bật IndexNow thì phải có khoá.
		from vagabond.indexnow import kiem_khoa
		kiem_khoa(self)
		# #764: bản tin sáng chỉ gửi chat riêng giám đốc đã xác nhận.
		from vagabond.bao_cao_sang_meta import kiem_luu_cai_dat
		kiem_luu_cai_dat(self)
		# #307: hai ô tài khoản tồn kho BTP phải là tài khoản kho hợp lệ.
		from vagabond.tai_khoan_btp import kiem_o_cau_hinh
		kiem_o_cau_hinh(self)
		# Codex #435 vòng 6: Mã BIN và Tên ngân hàng hiện cho khách đi thành cặp.
		from vagabond.tai_khoan import kiem_cap_ngan_hang
		loi = kiem_cap_ngan_hang(self.get("ngan_hang_bin"), self.get("ngan_hang_hien_thi"))
		if loi:
			frappe.throw(loi)
		# v562 Codex #417: mỗi nhóm Zalo một dòng, không trùng tên, không trùng mã
		# chat; Loại tin và Chủ đề chỉ nhận mã trong danh mục.
		from vagabond.kenh_zalo import kiem_bang_nhom, kiem_ma_chat
		ds = [r.as_dict() for r in (self.get("zalo_nhom") or [])]
		loi = kiem_bang_nhom(ds)
		if loi:
			frappe.throw(loi)
		# v562 Codex #425: mã chat mới phải là nhóm đã nhắn bot.
		import json
		truoc = getattr(self, "get_doc_before_save", lambda: None)()
		cu = [r.chat_id for r in ((truoc.get("zalo_nhom") if truoc else None) or [])]
		try:
			moi = json.loads(getattr(self, "zalo_chat_moi", None) or "[]")
		except Exception:
			moi = []
		loi = kiem_ma_chat(ds, cu, moi)
		if loi:
			frappe.throw(loi)
		# v606: mỗi nhóm gửi bằng bot đang ở trong nhóm đó (bot đầy nhóm thì thêm
		# bot ở bảng Bot thêm). Dòng Bot thêm chưa có số thì cấp số, không bao giờ
		# cấp lại số đã dùng; điền ô bot của nhóm theo bot đã nhận cập nhật.
		from vagabond.kenh_zalo import dien_bot, gan_ma_bot
		them = self.get("zalo_bot_phu") or []
		cap, cuoi = gan_ma_bot([r.as_dict() for r in them], self.get("zalo_bot_ma_cuoi"))
		for i, m in cap:
			them[i].ma_bot = m
		self.zalo_bot_ma_cuoi = cuoi
		dong = self.get("zalo_nhom") or []
		for i, b in dien_bot(ds, moi):
			dong[i].bot = b

	def on_update(self):
		from vagabond.tai_khoan_btp import khi_luu_cau_hinh
		khi_luu_cau_hinh(self)
