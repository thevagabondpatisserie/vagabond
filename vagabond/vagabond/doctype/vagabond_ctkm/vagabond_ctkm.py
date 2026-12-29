"""Chuong trinh khuyen mai.

Vi sao khong dung Pricing Rule co san cua ERPNext (anh Viet 11/08/2026):
Pricing Rule lam duoc giam tong hoa don, giam gia mon, mua X tang Y va dong
gia, nhung khong lam duoc "mua A giam B", khong co han muc chong gian lan
theo thu ngan / theo ca, khong co ma voucher dung mot lan, va man cau hinh
cua no o Desk qua nang cho thu ngan. Nen minh giu mot doctype rieng, gon,
va man cau hinh nam ngay trong app /bep.

Moi rang buoc o day deu la de CHAN SAI LUC CAU HINH. Chan o luc tinh tien
thi da muon: bill in ra roi, tien da thu roi.
"""

import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint

CACH_CAN_MON_UU_DAI = ("Giam gia mon", "Mua A giam B", "Mua X tang Y", "Tang mon", "Dong gia")
CACH_CAN_MON_DIEU_KIEN = ("Mua A giam B", "Mua X tang Y")


def sinh_ma_ctkm():
	"""Ma dang KM + 6 ky tu. Bo chu O va so 0, chu I va so 1 - nhan vien doc
	ma qua dien thoai cho doi tac rat de nham hai cap nay."""
	chu = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
	for _ in range(40):
		ma = "KM" + "".join(chu[int(c, 16) % len(chu)] for c in frappe.generate_hash(length=6))
		if not frappe.db.exists("Vagabond CTKM", ma):
			return ma
	frappe.throw("Không sinh được mã chương trình, vui lòng thử lại.")


class VagabondCTKM(Document):
	def autoname(self):
		if not self.ma_ctkm:
			self.ma_ctkm = sinh_ma_ctkm()
		self.name = self.ma_ctkm

	def validate(self):
		if not self.nguoi_tao:
			self.nguoi_tao = frappe.session.user

		# --- muc uu dai phai co that ---
		if self.cach_thuc == "Dong gia":
			if flt(self.gia_dong) <= 0:
				frappe.throw("Đồng giá thì phải điền mức giá đồng, ví dụ 39.000đ.")
		elif self.cach_thuc == "Giam luy ke":
			if not self.dong_bac:
				frappe.throw("Giảm luỹ kế thì phải khai ít nhất một bậc.")
		elif self.cach_thuc == "Tang mon":
			pass  # muc uu dai nam o dong mon
		elif self.cach_thuc == "Nhan diem":
			# v652: hệ số nhân điểm nằm ở gia_tri (2 là gấp đôi), không phải %.
			if flt(self.gia_tri) <= 1:
				frappe.throw("Nhân điểm thì điền hệ số lớn hơn 1, ví dụ 2 là khách được gấp đôi điểm.")
			if flt(self.gia_tri) > 10:
				frappe.throw("Hệ số nhân điểm tối đa là 10.")
			self.kieu_giam = "Phan tram"
			self.cach_ma = "Khong can ma"
			self.pham_vi = "Ca hoa don"
			self.vi_phat = 0
		elif flt(self.gia_tri) <= 0 and self.cach_thuc != "Mua X tang Y":
			frappe.throw("Chương trình chưa có mức giảm. Vui lòng điền giá trị giảm.")

		if self.kieu_giam == "Phan tram" and flt(self.gia_tri) > 100 and self.cach_thuc != "Nhan diem":
			frappe.throw("Giảm theo phần trăm mà điền %s là quá 100%%." % flt(self.gia_tri))

		# --- bac luy ke phai xep tang dan va khong trung nguong ---
		if self.cach_thuc == "Giam luy ke":
			moc = []
			for b in self.dong_bac:
				if flt(b.tu_tien) in moc:
					frappe.throw("Bậc %s bị khai hai lần." % flt(b.tu_tien))
				moc.append(flt(b.tu_tien))
				if b.kieu_giam == "Phan tram" and flt(b.gia_tri) > 100:
					frappe.throw("Bậc từ %s giảm quá 100%%." % flt(b.tu_tien))

		# --- mon phai du vai tro cho tung cach thuc ---
		uu_dai = [d for d in (self.dong_mon or []) if d.vai_tro == "Uu dai"]
		dieu_kien = [d for d in (self.dong_mon or []) if d.vai_tro == "Dieu kien"]
		if self.cach_thuc in CACH_CAN_MON_UU_DAI and not uu_dai and self.pham_vi == "Mon chi dinh":
			frappe.throw(
				"Cách thức %s cần ít nhất một món vai trò Ưu đãi." % self.cach_thuc
			)
		if self.cach_thuc in CACH_CAN_MON_DIEU_KIEN and not dieu_kien:
			frappe.throw(
				"Cách thức %s cần ít nhất một món vai trò Điều kiện (món khách phải mua)."
				% self.cach_thuc
			)
		if self.cach_thuc in ("Tang mon", "Mua X tang Y") and not uu_dai:
			frappe.throw("Chương trình tặng món thì phải khai món được tặng ở vai trò Ưu đãi.")

		# --- may tu them vao don dat (v1161) ---
		if cint(self.get("tu_them")):
			from vagabond import qua_tang_don

			for d in uu_dai:
				d.kieu_giam = "Tang mien phi"
			ma = [d.item_code for d in uu_dai]
			loi = qua_tang_don.loi_khai(self.as_dict(), {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", ma or [""]]},
				fields=["name", "disabled", "is_sales_item"], limit_page_length=0)})
			# Tắt chương trình thì luôn tắt được, kể cả khi món tặng đã ngưng dùng.
			if loi and cint(self.bat):
				frappe.throw(loi)

		# --- pham vi mon ---
		if self.pham_vi == "Nhom mon chi dinh" and not (self.nhom_mon or "").strip():
			frappe.throw("Chọn phạm vi Nhóm món chỉ định thì phải liệt kê nhóm món.")
		if self.pham_vi == "Mon chi dinh" and not uu_dai:
			frappe.throw("Chọn phạm vi Món chỉ định thì phải liệt kê món ở bảng dưới.")

		# --- ma voucher ---
		if self.cach_ma == "Ma co dinh":
			ma = (self.ma_co_dinh or "").strip().upper()
			if not ma:
				frappe.throw("Chọn mã cố định thì phải điền mã cho cashier gõ.")
			self.ma_co_dinh = ma
			trung = frappe.db.get_value(
				"Vagabond CTKM",
				{"ma_co_dinh": ma, "bat": 1, "name": ["!=", self.name or ""]},
				"ten",
			)
			if trung and cint(self.bat):
				frappe.throw("Mã %s đang được chương trình \"%s\" dùng rồi." % (ma, trung))

		# --- phat vao Vi qua thanh vien (v623) ---
		# Vi qua chi phat ma dung mot lan gan dung khach; ma co dinh hay khong
		# can ma thi ai cung dung duoc, phat vao vi la vo nghia.
		if cint(self.get("vi_phat")):
			if self.cach_ma != "Ma dung mot lan":
				frappe.throw("Phát vào Ví quà thành viên cần chọn cách phát mã là Mã dùng một lần.")
			if not self.get("vi_dip"):
				self.vi_dip = "Moi luc"
			if not self.get("vi_so_lan"):
				self.vi_so_lan = "Mot lan"
			if self.vi_dip == "Moi luc" and cint(self.get("vi_han_ngay")) <= 0:
				self.vi_han_ngay = 30

		# --- qua tren ma QR (v1218) ---
		from vagabond import qua_qr_thuan

		if not self.get("qr_che_do"):
			self.qr_che_do = "Tat"
		if qua_qr_thuan.dang_mo(self):
			for d in uu_dai:
				d.kieu_giam = "Tang mien phi"
			if cint(self.get("qr_quet_ngay")) <= 0:
				self.qr_quet_ngay = 30
			if cint(self.get("vi_han_ngay")) <= 0:
				self.vi_han_ngay = 30
			loi = qua_qr_thuan.loi_khai(self.as_dict())
			if loi and cint(self.bat):
				frappe.throw(loi)
			# Chỉ tính đơn đặt từ lúc bật: bật hôm nay không phát quà cho đơn cũ.
			cu = self.get_doc_before_save()
			if not self.get("qr_tu_luc") or not cu or cu.get("qr_che_do") != self.qr_che_do or not cint(cu.get("bat")):
				self.qr_tu_luc = frappe.utils.now_datetime()

		# --- ho chieu banh (v1219) ---
		from vagabond import ho_chieu_thuan

		if not self.get("hc_che_do"):
			self.hc_che_do = "Tat"
		if ho_chieu_thuan.dang_mo(self):
			for d in uu_dai:
				d.kieu_giam = "Tang mien phi"
			if cint(self.get("vi_han_ngay")) <= 0:
				self.vi_han_ngay = 30
			if not self.get("hc_tu_ngay"):
				self.hc_tu_ngay = frappe.utils.nowdate()
			loi = ho_chieu_thuan.loi_khai(self.as_dict())
			la = [n for n in ho_chieu_thuan.dong(self.get("hc_nhom")) if not frappe.db.exists("Item Group", n)]
			if not loi and la:
				loi = "Nhóm món không có trong danh mục: %s. Chọn lại nhóm." % ", ".join(la)
			if loi and cint(self.bat):
				frappe.throw(loi)

		# --- thoi gian ---
		if self.tu_ngay and self.den_ngay and str(self.den_ngay) < str(self.tu_ngay):
			frappe.throw("Ngày kết thúc đang sớm hơn ngày bắt đầu.")

		# --- doi tuong ---
		if self.doi_tuong == "Theo hang khach" and not (self.hang_khach or "").strip():
			frappe.throw("Chọn theo hạng khách thì phải liệt kê hạng.")
		if self.doi_tuong == "Theo nhom khach" and not (self.nhom_khach or "").strip():
			frappe.throw("Chọn theo nhóm khách thì phải liệt kê nhóm.")
		if self.doi_tuong == "Khach chi dinh" and not self.dong_khach:
			frappe.throw("Chọn khách chỉ định thì phải liệt kê khách.")

		# --- canh bao chong gian lan ---
		# Khong chan, chi nhac: chuong trinh giam sau ma khong co tran va
		# khong can OTP la mieng moi de nhan vien tu bam cho nguoi quen.
		sau = (self.kieu_giam == "Phan tram" and flt(self.gia_tri) >= 30) or (
			self.kieu_giam == "So tien" and flt(self.gia_tri) >= 100000
		)
		if cint(self.bat) and sau and not cint(self.can_otp) and not flt(self.giam_toi_da):
			frappe.msgprint(
				"Chương trình này giảm khá sâu mà chưa đặt trần giảm cũng chưa bắt "
				"buộc OTP quản lý. Nên đặt ít nhất một trong hai để nhân viên không "
				"tự bấm cho người quen.",
				indicator="orange",
				alert=True,
			)
