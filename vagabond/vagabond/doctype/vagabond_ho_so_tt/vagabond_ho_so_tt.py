"""Ho so de nghi thanh toan (APP) cho nha cung cap va cho hoan ung.

Anh Viet 13/08/2026: "thao tac tren desktop bi roi qua nen minh lam tren
app". Luong that o tiem: thu mua gom cac hoa don mua den han cua MOT nha
cung cap thanh mot ho so, ke toan (FIN) duyet, giam doc duyet, roi ke toan
chuyen tien va doi chieu voi SePay de clear cong no.

HAI LOAI HO SO, mot phan he:
  - loai "NCC": gom hoa don mua da ghi so cua mot nha cung cap. Dong PHAI
    tro toi mot Purchase Invoice co that.
  - loai "Hoan ung": Uyen go tay tung khoan da chi ho bang tien tam ung
    OCB (hang test khong nhap kho, hang phat sinh, bao tri...). Luc lap
    CHUA co Purchase Invoice nao ca; may sinh hoa don mua sau, o buoc giam
    doc duyet - xem vagabond.ho_so_tt._sinh_hoa_don_hoan_ung.

Vi sao KHONG dung Payment Entry tran cua ERPNext lam ho so: Payment Entry
la but toan chi tien, no sinh ra SAU khi da duyet. Cai thieu la khuc TRUOC
do - de nghi, duyet hai cap, va dau vet ai duyet luc nao. Ho so nay giu
khuc do, den luc thanh toan moi sinh Payment Entry that.

Mot hoa don khong duoc nam trong hai ho so con hieu luc: khong thi cung
mot khoan no de nghi tra hai lan.
"""

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate

CON_HIEU_LUC = ("Nhap", "Cho ke toan", "Cho giam doc", "Da duyet")


TT_DA_TRA = "Da thanh toan"
LOAI_HOAN_UNG = ("Hoan ung", "Hoan ung HD")


class VagabondHoSoTT(Document):
	def on_update(self):
		# v930: mỗi lần đổi bước báo Zalo riêng đúng người giữ bước kế tiếp (tin_ho_so_tt.py).
		# Đặt ở controller để mọi đường đổi bước (nút app, lô chi, tự ghi nhận SePay, Desk) cùng báo.
		from vagabond.tin_ho_so_tt import bao_doi_buoc
		bao_doi_buoc(self)

	def validate(self):
		# Cùng chốt cho nút APP và Document/Desk, kể cả đổi loại để lách.
		if self.trang_thai in ("Tu choi", "Huy"):
			from vagabond.ho_so_tt import _chan_giet_ho_so_da_sinh_hoa_don
			viec = "Từ chối" if self.trang_thai == "Tu choi" else "Huỷ"
			# Không tin riêng payload: người gọi có thể xóa/đổi link và loại
			# trong cùng một lần lưu. Kiểm cả bản đã lưu trước đó.
			cu = self.get_doc_before_save()
			if cu:
				_chan_giet_ho_so_da_sinh_hoa_don(cu, viec)
			_chan_giet_ho_so_da_sinh_hoa_don(self, viec)
		self.chan_hoan_tat_khong_but_toan()
		if not self.dong:
			frappe.throw("Hồ sơ thanh toán phải có ít nhất một dòng.")
		# v871 (Codex #824 vòng 2): hồ sơ Duyệt chi trước bị từ chối đã nhả phiếu,
		# phiếu có thể đã ra hồ sơ mới. Đưa hồ sơ cũ sống lại bằng bất kỳ cửa nào
		# (nút Gửi, Desk, API) là một phiếu chi hai lần.
		# Liên kết dòng với phiếu Duyệt chi trước không gỡ được ở mọi trạng thái
		# (vòng 3: gỡ lúc còn Từ chối rồi lần lưu sau mới mở lại).
		if not self.is_new():
			cu = self.get_doc_before_save()
			from vagabond.ho_so_tt import _chan_go_phieu_dct, _chan_gui_lai_dct
			_chan_go_phieu_dct(self, cu)
			cu_tt = cu.trang_thai if cu else frappe.db.get_value(self.doctype, self.name, "trang_thai")
			if cu_tt in ("Tu choi", "Huy") and self.trang_thai not in ("Tu choi", "Huy"):
				_chan_gui_lai_dct(self, cu)
		from vagabond.tam_ung_app import kiem_app
		kiem_app(self)
		from vagabond.ho_so_bo_sung import kiem_bo_sung
		kiem_bo_sung(self)
		self.tong_tien = sum(flt(d.so_tien) for d in self.dong)
		if self.tong_tien <= 0:
			frappe.throw("Tổng đề nghị trả phải lớn hơn 0.")

		# Tru tam ung: Uyen da ung truoc mot khoan thi lan nay chi chuyen phan
		# con lai. Khong cho tru qua tong - tru qua thanh so am, ma so am o
		# day nghia la cong ty doi lai tien, do la nghiep vu khac han.
		if flt(self.da_tam_ung) < 0:
			frappe.throw("Số tiền đã tạm ứng không được âm.")
		# Ho so hoan ung MOI khong tru tam ung (anh Viet va Codex #225,
		# 07/09/2026). Chan o server de moi duong (app, Desk, API) cung mot
		# luat; ho so cu dang mang gia tri thi giu nguyen, khong reset.
		truoc_tu = None
		if not self.is_new():
			try:
				truoc_tu = frappe.db.get_value(self.doctype, self.name, "da_tam_ung")
			except Exception:
				truoc_tu = None
		if not self.get("vgb_can_ung") and hoan_ung_them_tam_ung(self.loai, truoc_tu, self.da_tam_ung, self.is_new()):
			from vagabond.ho_so_tt import loi_hoan_ung_tam_ung

			frappe.throw(loi_hoan_ung_tam_ung(flt(self.da_tam_ung)), title="Hoàn ứng không trừ tạm ứng")
		if flt(self.da_tam_ung) > flt(self.tong_tien) + 1:
			frappe.throw(
				"Đã tạm ứng %s đ mà tổng hồ sơ chỉ %s đ. Số trừ không được lớn hơn tổng."
				% (flt(self.da_tam_ung), flt(self.tong_tien))
			)
		self.con_lai = flt(self.tong_tien) - flt(self.da_tam_ung)
		from vagabond.doi_chieu_app import kiem_luu
		kiem_luu(self)

		han = [getdate(d.han_tra) for d in self.dong if d.han_tra]
		self.han_tra_som_nhat = min(han) if han else None

		# "TK cong ty" cung khong co hoa don mua nao ca: tien di thang tu tai
		# khoan cong ty, ke toan tu dinh khoan. Xep chung nhom khong-hoa-don.
		la_hoan_ung = (self.loai or "NCC") in ("Hoan ung", "Hoan ung HD", "TK cong ty")

		# Chi tu TK cong ty ma khong co hoa don GTGT thi ho so chi con dua vao
		# chung tu roi: phai noi ro la chung tu gi VA phai dinh kem file that.
		# Khong kiem o lan luu dau tien - luc do ban ghi chua ton tai nen chua
		# the dinh kem duoc gi; tu lan luu thu hai tro di thi bat buoc.
		# v526: hồ sơ mà MỌI khoản đều "Hoá đơn đến sau" thì chứng từ là tờ hoá
		# đơn sẽ nối vào sau, không đòi đính kèm lúc lập.
		chi_cho_hd = bool(self.dong) and all(cint(d.get("cho_hoa_don")) for d in self.dong)
		if ((self.loai or "") == "TK cong ty" and (self.loai_cp_thue or "") == "Chi phi khong hop le"
				and not chi_cho_hd):
			if not (self.loai_chung_tu or "").strip():
				frappe.throw(
					"Khoản chi không có hoá đơn thì phải chọn Loại chứng từ đính kèm, "
					"rồi đính kèm đúng chứng từ đó."
				)
			if not self.is_new():
				co_tep = frappe.db.count(
					"File",
					{"attached_to_doctype": self.doctype, "attached_to_name": self.name},
				)
				if not co_tep:
					frappe.throw(
						"Hồ sơ %s chưa đính kèm chứng từ nào. Đã chọn loại chứng từ là "
						"\"%s\" thì phải tải đúng file đó lên mới lưu được."
						% (self.name, self.loai_chung_tu)
					)
		from vagabond.hoan_ung_noi_bo import kiem_ho_so, khoa_ma_giao_dich
		kiem_ho_so(self)
		da_gap_gd = set()
		for d in self.dong:
			nhan = d.hoa_don or d.so_hd_ncc or d.noi_dung or ("dòng %s" % d.idx)
			if flt(d.so_tien) <= 0:
				frappe.throw("Dòng %s đề nghị trả 0 đồng, bỏ dòng đó ra." % nhan)

			# Mot giao dich ngan hang chi duoc hoan ung MOT lan. Khac voi chan
			# trung hoa don o duoi: cho nay chan theo tien that da ra khoi quy
			# OCB, nen no bat duoc ca truong hop go tay trung voi khoan da tick
			# tu sao ke.
			ma_gd = (d.ma_giao_dich or "").strip()
			if ma_gd and self.trang_thai not in ("Tu choi", "Huy"):
				cac_ma = khoa_ma_giao_dich(ma_gd, d.get("de_nghi_chi"), self.name)
				if da_gap_gd.intersection(cac_ma):
					frappe.throw("Một giao dịch đang nằm ở hai khoản. Gỡ khoản trùng trước khi lưu.")
				da_gap_gd.update(cac_ma)
				trung_gd = frappe.db.sql(
					"""select p.name, p.trang_thai from `tabVagabond Ho So TT Dong` d
					inner join `tabVagabond Ho So TT` p on p.name = d.parent
					where d.ma_giao_dich in %s and p.name != %s for update""",
					(tuple(cac_ma), self.name or ""),
					as_dict=True,
				)
				for t in trung_gd:
					if t["trang_thai"] in CON_HIEU_LUC or t["trang_thai"] == "Da thanh toan":
						frappe.throw(
							"Giao dịch %s đã nằm trong hồ sơ %s (%s), không hoàn ứng hai lần."
							% (ma_gd, t["name"], t["trang_thai"])
						)

			if not d.hoa_don:
				# Ho so NCC bat buoc phai co hoa don mua that; ho so hoan ung
				# thi luc lap chua co, nhung phai co noi dung de con biet chi gi.
				if not la_hoan_ung:
					frappe.throw("Dòng %s chưa chọn hoá đơn mua." % nhan)
				if not (d.noi_dung or "").strip():
					frappe.throw("Dòng %s chưa ghi nội dung chi." % d.idx)
				continue

			# Tra hon so con no la sai: tien thua se treo lai thanh so du cho
			# nha cung cap ma khong ai biet vi sao.
			if flt(d.con_no) and flt(d.so_tien) > flt(d.con_no) + 1:
				frappe.throw(
					"Hoá đơn %s chỉ còn nợ %s đ mà đề nghị trả %s đ."
					% (d.hoa_don, flt(d.con_no), flt(d.so_tien))
				)

		from vagabond.phan_bo_app import kiem_luu as kiem_phan_bo
		kiem_phan_bo(self)

	def chan_hoan_tat_khong_but_toan(self):
		"""Doi sang "Da thanh toan" chi duoc di qua `ho_so_tt.danh_dau_da_tra`.

		Codex #225 R2: hoan tat ho so khong dong nghia da ghi so. Truoc v445
		API co tham so bo qua but toan, va Desk hay script sua thang o trang
		thai cung doi duoc. Nay MOI duong doi trang thai sang "Da thanh toan"
		deu phai mang co `vgb_bo_chung_tu_da_kiem`, ma co do chi
		`danh_dau_da_tra` dat sau khi da doi chieu bo but toan trong cung giao
		dich. Khong mang co la chan, ke ca System Manager.

		Phep thuan `doi_sang_da_tra_khong_co()` o duoi de kiem thu duoc.
		"""
		truoc = None
		if not self.is_new():
			try:
				truoc = frappe.db.get_value(self.doctype, self.name, "trang_thai")
			except Exception:
				truoc = None
		if doi_sang_da_tra_khong_co(truoc, self.trang_thai, self.flags.get("vgb_bo_chung_tu_da_kiem")):
			frappe.throw(
				"Không đổi thẳng hồ sơ %s sang Đã thanh toán được. Phải bấm Ghi nhận "
				"đã thanh toán để máy sinh và đối chiếu bút toán xoá công nợ trong "
				"cùng một lượt." % (self.name or ""),
				title="Hoàn tất hồ sơ phải qua ghi nhận",
			)


def doi_sang_da_tra_khong_co(truoc, sau, co):
	"""Thuan: co phai la mot lan doi sang Da thanh toan ma khong mang co khong."""
	return bool(sau == TT_DA_TRA and truoc != TT_DA_TRA and not co)


def hoan_ung_them_tam_ung(loai, truoc, sau, moi):
	"""Thuan: ho so hoan ung co dang NHAP THEM khoan tru tam ung khong.

	Tao moi ma co so, hoac dang 0 doi thanh co so: chan. Ho so cu da co so
	tu truoc thi luu lai binh thuong, khong bat sua lich su.
	"""
	if (loai or "NCC") not in LOAI_HOAN_UNG:
		return False
	if flt(sau) <= 0:
		return False
	return bool(moi or flt(truoc) <= 0)
