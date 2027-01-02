"""Dung lai moi truong tu them do ma nguon khai. Chay moi lan Migrate.

Vi sao co tep nay - va vi sao dong tuong ung trong patches.txt PHAI DOI
sau moi lan deploy
------------------------------------------------------------------------
Frappe Cloud tu chon giua hai kieu cap nhat site: "Pull" (khoang 5 giay,
chi thay ma nguon) va "Migrate" (khoang 47 giay, co chay bench migrate).
No chon bang cach nhin danh sach TEP DA DOI giua hai ban dung, va chi chon
Migrate khi trong do co mot trong nhung duong dan sau:

    <app>/patches.txt
    <app>/hooks.py
    <app>/fixtures/
    <app>/<mo dun>/custom/
    <app>/<mo dun>/<doctype>/<ten>/<ten>.json
    frappe/geo/languages.json

Doi nhanh git cung ep Migrate.

Doi chieu voi lich su cua chinh minh thi khop tuyet doi: sau dot v179 man
Bao gia tra 500 vi thieu ba cot, va sau dot v177 man Bao gia chet han. Ca
hai dot do chi sua tep .py va .js, KHONG cham vao mot duong dan nao ben
tren, nen Frappe Cloud chon "Pull", after_migrate khong chay, va cac truong
tu them do ma nguon khai khong duoc dung. Anh Viet phai bam Migrate tay.

Nen thay vi dung CI/CD ben ngoai, cach chac an hon la LUON TAO MOT THAY
DOI trong patches.txt o moi lan deploy. Tep dat_phien_ban.py lam viec do tu
dong: no dong so phien ban vao cuoi dong patch, nen dong nay khac di sau
moi dot, Frappe Cloud luon thay patches.txt doi va luon chon Migrate.

Frappe nho patch da chay theo NGUYEN VAN ca dong ke ca phan ghi chu sau
dau thang, nen "vagabond.patches.dong_bo_cau_truc #v181" va "... #v182" la
hai dong khac nhau va deu duoc chay.

Ham nay phai LAP LAI DUOC khong gioi han lan: create_custom_fields voi
update=True la thao tac lap lai duoc, khai lai lan thu muoi cung khong doi
gi.
"""

import frappe


def execute():
	from vagabond import truong_tu_them

	try:
		truong_tu_them.dung()
	except Exception:
		# Patch hong KHONG duoc chan ca lan migrate: chan thi site khong len
		# duoc phien ban moi, ma loi that thi chi la thieu vai truong.
		frappe.log_error(frappe.get_traceback(), "patches: dong bo cau truc")

	# v1123: không gọi lại sửa thuế báo giá v228 hoặc chuyển phiếu một dòng
	# tháng 8. Dữ liệu đã được người dùng sửa sau đó không còn là dữ liệu gốc
	# của bản vá. Giữ hàm cũ để đối chiếu, không tự chữa lịch sử khi migrate.

	# Danh muc 581 ngan hang theo tep chuyen tien lo cua MB Biz.
	#
	# Chay lai duoc, va chi THEM cai con thieu - khong dung vao ngan hang da
	# co, vi chung dang duoc cac Bank Account tro toi.
	try:
		from vagabond import ngan_hang

		kq = ngan_hang.nap_danh_muc()
		if kq.get("them"):
			frappe.logger().info("dong_bo_cau_truc: them %d ngan hang" % kq["them"])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: nap danh muc ngan hang")

	# Danh mục loại chứng từ đính kèm: chỉ tạo dòng danh mục còn thiếu.
	# Không chạy lại việc chuyển phiếu một dòng sang bảng kê của tháng 8.
	try:
		from vagabond import de_nghi_chi

		de_nghi_chi.dung_danh_muc_chung_tu()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: dựng danh mục loại chứng từ")

	# Bieu mau in do ma nguon giu. Xem vagabond/mau_in/__init__.py.
	#
	# Chay lai duoc: chi ghi de khi noi dung tep .html trong repo KHAC voi
	# ban dang nam trong co so du lieu.
	try:
		from vagabond import mau_in

		kq = mau_in.dong_bo()
		if kq.get("da_sua"):
			frappe.logger().info(
				"dong_bo_cau_truc: cap nhat mau in %s" % ", ".join(kq["da_sua"])
			)
		if kq.get("chua_co"):
			frappe.logger().info(
				"dong_bo_cau_truc: chua co ban ghi Print Format cho %s"
				% ", ".join(kq["chua_co"])
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: dong bo mau in")

	# Web Page do ma nguon giu. Xem vagabond/trang/__init__.py.
	#
	# Chay lai duoc: chi ghi de khi noi dung trong repo KHAC voi ban dang nam
	# trong co so du lieu. Khong tu tao trang moi, khong ha so APPVER.
	#
	# Nuot loi: dinh tuyen hay noi dung mot trang hong thi cung lam mot trang
	# sai, con nem loi o day la HONG CA LAN MIGRATE, tuc la truong moi khong
	# duoc dung va ca tiem ket. Nen ghi nhat ky roi di tiep.
	try:
		from vagabond import trang

		kq = trang.dong_bo()
		for khoa, nhan in (("da_sua", "cap nhat"), ("chua_co", "chua co"),
				("bo_qua", "BO QUA")):
			if kq.get(khoa):
				frappe.logger().info(
					"dong_bo_cau_truc: trang web %s: %s"
					% (nhan, "; ".join(kq[khoa]))
				)
		if kq.get("bo_qua"):
			# Bo qua la chuyen phai co nguoi doc, khong duoc chim trong log.
			frappe.log_error(
				"\n".join(kq["bo_qua"]),
				"Web Page bi bo qua khi deploy, doc vagabond/trang/__init__.py",
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: dong bo Web Page")

	# Quyen doc Purchase Order cho ba vai duyet phieu chi (anh Viet 21/08/2026).
	#
	# Tu v265 phieu tra truoc neo vao Purchase Order, ma ERPNext doc lai
	# chung tu goc moi lan LUU phieu, nen ai khong doc duoc don mua hang thi
	# khong duyet duoc phieu. Doc `vagabond/quyen_ap.py` de biet vi sao phai
	# di qua ham cua Frappe chu khong chen tay dong Custom DocPerm.
	#
	# Chay lai duoc: chi cap cai con thieu.
	try:
		from vagabond import quyen_ap

		kq = quyen_ap.dung()
		if kq.get("them"):
			frappe.logger().info(
				"dong_bo_cau_truc: cap %d quyen cho vai duyet chi: %s"
				% (len(kq["them"]), ", ".join(kq["them"]))
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: quyen vai duyet chi")

	# v537 xuat Excel: phu lai moi lan migrate cho bao cao moi xuat hien sau
	# lan chay dau cua patch xuat_excel_v537 (Codex #385). Boc try: o day
	# hong thi ghi Error Log, khong chan ca lan migrate. Lan dau van do
	# patch xuat_excel_v537 lo va lam do migrate neu cap khong an.
	try:
		from vagabond import quyen_ap

		kq = quyen_ap.cap_xuat_excel_v537()
		if kq.get("them"):
			frappe.logger().info(
				"dong_bo_cau_truc: bat xuat Excel %d dong: %s"
				% (len(kq["them"]), ", ".join(kq["them"]))
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: quyen xuat Excel bao cao")

	# Mở phần đầu mùa còn thiếu trước, rồi chuyển trong cùng lượt.
	# Mo so nhap san luong theo ngay (anh Viet 22/08/2026). O "San xuat" cu
	# vua la so go tay vua la tong cac dong bep nhap, va cai sau GHI DE cai
	# truoc - go 1700 cho ca mua roi bep nhap 120 mot ngay la mat 1700.
	#
	# Tu ban nay tach lam hai o va o San xuat la tong. Ham duoi dua so cu vao
	# o go tay moi. Chỉ điền khi chưa có giá trị, không dùng số 0 làm dấu.
	try:
		from vagabond import mua_vu

		kq = mua_vu.mo_so_san_luong_ngay()
		if kq.get("mua_da_doi"):
			frappe.logger().info(
				"dong_bo_cau_truc: mo so san luong ngay cho %d mua vu" % kq["mua_da_doi"]
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: mo so san luong ngay mua vu")

	# Tach o "San xuat" cu thanh hai o: "San xuat" cua bep va "Tong nha in
	# giao" cua nha in (anh Viet chot 21/08/2026). Chuyen so cua cac dong HOP
	# sang o moi, dong banh le giu nguyen.
	#
	# Chỉ ô chưa có giá trị mới xét chuyển; 0 đã lưu phải giữ nguyên.
	try:
		from vagabond import mua_vu

		kq = mua_vu.chuyen_so_nha_in()
		if kq.get("mua_da_doi"):
			frappe.logger().info(
				"dong_bo_cau_truc: chuyen so nha in cho %d mua vu" % kq["mua_da_doi"]
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: chuyen so nha in mua vu")

	# v1123: site mới nhận cài đặt tiệm một lần; site đã qua mốc giữ cả
	# 0, trống, Stop và tắt. Dòng Singles có sẵn có thể là mặc định ERPNext.
	try:
		gieo_cai_dat_con_thieu()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: gieo cài đặt tiệm")

	# Dien buoc xu ly cho nhung to nhap luu TRUOC khi co tinh nang do
	# (anh Viet 04/09/2026). Xem vagabond/buoc_hoa_don_mua.py.
	#
	# O nay do may tinh ra tu chinh du lieu dang co tren to, chi de hien
	# thi, nguoi khong go duoc. Khong dung toi mot con so tien nao, khong
	# dung to da ghi so, khong dung hoa don dien tu.
	#
	# Chay lai duoc: chi nhan to con nhap va con TRONG o buoc.
	try:
		from vagabond import buoc_hoa_don_mua

		kq = buoc_hoa_don_mua.nap_lai_hang_loat()
		if kq.get("ghi"):
			frappe.logger().info(
				"dong_bo_cau_truc: dien buoc xu ly cho %d to hoa don mua" % kq["ghi"]
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: nap lai buoc hoa don mua")

	# Xep nghiep vu cho nhung phieu thu chi lap TRUOC khi co o do
	# (anh Viet 05/09/2026). Xem vagabond/nghiep_vu_tien.py.
	#
	# O nay do may xep ra tu chinh du lieu dang co tren phieu, chi de hien
	# thi va de loc, nguoi khong go duoc. Khong dung toi mot con so tien
	# nao, khong dung tai khoan, khong dung trang thai ghi so.
	#
	# Chay lai duoc: chi nhan phieu con TRONG o nghiep vu.
	try:
		from vagabond import nghiep_vu_tien

		kq = nghiep_vu_tien.nap_lai_hang_loat()
		if kq.get("ghi"):
			frappe.logger().info(
				"dong_bo_cau_truc: xep nghiep vu cho %d phieu thu chi" % kq["ghi"]
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: nap lai nghiep vu tien")

	# Bo bat buoc "So sec/tham chieu" va "Ngay sec/tham chieu" tren phieu
	# thu chi (chi Dung, 10/09/2026, issue #252). Ngay 07/08 da bo mot lan
	# bang Property Setter dat tay tren Desk, va no mat; nay ma nguon giu,
	# moi lan Migrate khai lai. Doc dau tep vagabond/tham_chieu_tien.py.
	#
	# Chay lai duoc: make_property_setter ghi de dung mot ban ghi.
	try:
		from vagabond import tham_chieu_tien

		kq = tham_chieu_tien.dung()
		if kq.get("da_dat"):
			frappe.logger().info(
				"dong_bo_cau_truc: bo bat buoc tham chieu phieu thu chi: %s"
				% ", ".join(kq["da_dat"])
			)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: bo bat buoc tham chieu")


	# v621 (anh Việt 30/10/2026): chương trình Quà chào mừng 20.000đ cho khách
	# khai hồ sơ trên trang thành viên. Chỉ dựng khi chưa có, không bao giờ
	# ghi đè chương trình quản lý đã sửa (giá trị, ngày, bật tắt).
	try:
		from vagabond import thanh_vien

		if thanh_vien.dam_bao_ctkm_qua():
			frappe.logger().info("dong_bo_cau_truc: đã dựng chương trình Quà chào mừng")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "patches: dựng Quà chào mừng")


def gieo_cai_dat_con_thieu():
	"""Gieo cài đặt tiệm một lần, kể cả ERPNext đã lưu mặc định.

	Mỗi ô có mốc riêng theo bản giới thiệu; site đã qua mốc giữ mọi giá trị.
	Vai chưa có hoặc ghi lỗi thì chưa đánh dấu, không commit riêng.
	"""
	from vagabond import doi_chieu_mua, gia_khi_nhan, gieo_mot_lan

	vai_gia = doi_chieu_mua.VAI_VUOT_GIA_MAC_DINH
	cac_o = [
		("Buying Settings", "role_to_override_stop_action", vai_gia, vai_gia, 316),
		("Buying Settings", "maintain_same_rate_action", "Warn", None, 318),
		("Stock Settings", "over_delivery_receipt_allowance", gia_khi_nhan.NGUONG_NHAN_DU, None, 318),
		("Accounts Settings", "over_billing_allowance", 10, None, 338),
		("Accounts Settings", "role_allowed_to_over_bill", "Accounts Manager", "Accounts Manager", 338),
		("Buying Settings", "set_landed_cost_based_on_purchase_invoice_rate", 1, None, 338),
	]
	for dt, o, gia_tri, vai, ban in cac_o:
		khoa = "vgb_cai_dat_%s_v%s" % (o, ban)
		if gieo_mot_lan.da_qua(khoa, ban):
			continue
		if vai and not frappe.db.exists("Role", vai):
			continue
		frappe.db.set_single_value(dt, o, gia_tri)
		frappe.clear_cache(doctype=dt)
		gieo_mot_lan.xong(khoa)
