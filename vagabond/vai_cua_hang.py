# -*- coding: utf-8 -*-
"""Vai "Quan ly cua hang": dung tu ma nguon, khong bam tay tren Desk.

Vi sao co tep nay
-----------------
Ngay 24/08/2026 ban Le Hoang De bao khong chinh duoc cau hinh may in. Do
lai thi ho so vai cua ban ay la `VGB - Quan ly cua hang`, gom muoi vai,
nhung khong vai nao nam trong `may_in.QUYEN_SUA`. Ban ay la quan ly cua
hang kiem giam doc van hanh, tuc dung la nguoi phai cam cai man do.

Van de sau hon: he KHONG co mot vai nao mang nghia "quan ly cua hang".
Chi co mot HO SO ten nhu vay. Nen moi lan can mo mot man cho vai tro do,
khong biet phai them vai gi, va nguoi ta lai muon tam mot vai khac cho
xong - vi du lay "Sales Manager" hay "Accounts Manager". Muon nham mot
lan la mo them ca dong cua khong lien quan.

Nen o day dung han mot vai rieng, do MA NGUON khai va MA NGUON dung lai
sau moi lan deploy, giong cach `truong_tu_them.py` lam voi truong tu them.

Ba dieu ham `dung()` phai giu
-----------------------------
1. CHI THEM, khong bao gio bot. Ho so nay co the da duoc ai do them vai
   bang tay tren Desk; xoa di la lay mat quyen cua nguoi dang lam viec.
2. Lam lai duoc nhieu lan. Chay lan hai khong duoc doi gi them.
3. Luu lai cac User bi anh huong. Ham validate cua doctype User dung lai
   bang roles TU HO SO moi lan luu, nen them vai vao ho so xong ma khong
   luu lai User thi phien lam viec cua ho van chua co vai moi. Nguoc lai,
   gan vai THANG len User se bi xoa am tham o lan luu sau - da ghi trong
   claude/erpnext-phan-quyen-role.md.
"""

# ------------------------------------------------------------ phan thuan

# Ten vai. Dat mot cho, moi mo dun khac import tu day, de khong co ban
# sao chuoi nao lech chinh ta ma khong ai thay.
VAI_QLCH = "VGB - Quản lý cửa hàng"

# Ho so duoc nhan vai. Ten ho so trung voi ten vai la co y: nguoi doc
# danh sach vai tren Desk thay ngay ho so nao di voi vai nao.
HO_SO_NHAN = "VGB - Quản lý cửa hàng"

# Vai co san cua ERPNext can them cho ho so quan ly cua hang.
#
# `Stock Manager` mo hai cua dang khoa: ghi so phieu kiem ke
# (kiem_ke.VAI_DUYET) va ghi so phieu xuat huy (xuat_kho.VAI_DUYET). Ca
# hai deu GHI VAO SO CAI, nen day la phan can anh Viet gat dau ro rang.
#
# `Kiem ke vien` de tu chay duoc mot dot kiem ke xoay vong ma khong phai
# nho anh Kien mo phieu ho.
VAI_THEM_SAN = ("Stock Manager", "Kiểm kê viên")

# Vai thu hai, them 25/08/2026. Cung mot cau chuyen voi vai tren.
#
# Ban Lam Quang Khai la ke toan gia thanh, nguoi thuc su nam cong thuc va
# gia von. Ban ay MO DUOC man Danh muc cong thuc nhung khong sua duoc, vi
# `cong_thuc._kiem_sua` doi vai bep truong (Manufacturing Manager).
#
# Luu y: tren Desk ban ay SUA DUOC tu truoc, vi vai `Manufacturing User`
# von da co quyen ghi tren doctype BOM. Cho ket la man trong app, khong
# phai quyen goc. Nen sua o `cong_thuc.py` la du, khong can nang ban ay
# len Manufacturing Manager - vai do keo theo ca Lenh san xuat va Ke
# hoach san xuat, rong hon nhieu so voi viec can lam.
VAI_QLCT = "VGB - Quản lý công thức"

# Vai thu ba, them 25/08/2026 cung dot dung phan he CRM.
#
# Anh Viet chot: he thong chua he co vai nao mang nghia Marketing, ma luong
# Tang qua khach VIP thi co cot "Phu trach" chi nhan dung hai gia tri Sales
# va Marketing. Khong co vai thi ca nhom Marketing mo man Viec can lam ra
# se thay trong tron, va khong ai hieu vi sao.
#
# Dat ten tran la "Marketing" chu khong "VGB - Marketing" theo dung loi anh
# Viet dan. Hai vai VGB o tren mang tien to vi chung la HO SO vai gop nhieu
# quyen; cai nay la mot vai bo phan don le.
VAI_MARKETING = "Marketing"

# Vai thu tu, them 16/09/2026 theo yeu cau anh Viet.
#
# Man Danh muc cong thuc phuc vu BA khu: Pastry, Baker va Quay Bar. Hai khu
# dau di theo vai bep, con quay Bar thi he KHONG co vai nao ca - ban Nguyen
# Huu Tai dang giu Bo phan dat hang, Kiem ke vien, Stock User, khong cai nao
# mo duoc man cong thuc.
#
# Dat vai bo phan don le ten tran "Quay Bar", giong `Marketing`, chu khong
# nang ban ay len `Bep pho`: vai do keo theo ca Bang bep, Lenh san xuat va
# Ke hoach san xuat, rong hon nhieu so voi viec can lam.
VAI_BAR = "Quầy Bar"

# Bang vai do MA NGUON dung. Them mot vai moi la them mot dong o day.
#   vai      ten vai se dung
#   ho_so    ho so vai duoc nhan no. De rong thi CHI dung vai, khong gan
#            vao ho so nao - dung cho vai bo phan don le.
#   them_san cac vai co san cua ERPNext can them kem
BANG_VAI = (
	{"vai": VAI_QLCH, "ho_so": HO_SO_NHAN, "them_san": VAI_THEM_SAN},
	{"vai": VAI_QLCT, "ho_so": "VGB - Kế toán giá thành", "them_san": ()},
	{"vai": VAI_MARKETING, "ho_so": "", "them_san": ()},
	{"vai": VAI_BAR, "ho_so": "", "them_san": ()},
	# v622 (anh Việt 30/10/2026): phân hệ Tuyển dụng mở cho mọi quản lý bộ phận;
	# vai riêng này để gán thêm người khác mà không phải cho cả gói quản lý.
	# Tên khớp tuyen_dung.VAI_TUYEN_DUNG (ca thu_tuyen_dung_622 chốt).
	{"vai": "VGB - Tuyển dụng", "ho_so": "", "them_san": ()},
	# v699 (nhân sự đợt 1a, #632): tài khoản Phòng Nhân sự (đơn vị dịch vụ nhân sự bên
	# ngoài) duyệt onboard. Tên khớp onboard.VAI_PNS (ca thu_onboard_699 chốt).
	{"vai": "VGB - Phòng Nhân sự", "ho_so": "", "them_san": ()},
	# v799 (anh Việt 13/12/2026): mở Cài đặt nhân sự cho người không phải Kế toán, giám đốc.
	# Tên khớp cham_cong.VAI_CAI_DAT_NS (ca thu_vai_cai_dat_ns_799 chốt).
	{"vai": "VGB - Cài đặt nhân sự", "ho_so": "", "them_san": ()},
	# v836 (anh Việt 16/12/2026): tài khoản máy riêng cho GitHub Actions đọc tóm tắt
	# Error Log, Patch Log đã làm sạch. Không vào Desk (desk 0), không quyền doctype nào.
	# Tên khớp giam_sat_may.VAI_GIAM_SAT (ca thu_giam_sat_may_836 chốt).
	{"vai": "VGB - Giám sát máy", "ho_so": "", "them_san": (), "desk": 0},
	# v1222 (anh Việt 30/12/2026): tài khoản máy đưa tin soạn sẵn vào Zalo của giám đốc, chỉ đọc được câu nhân viên đang hỏi
	# trong các chat giám đốc đã chọn.
	# Tên khớp zalo_gd_hen.VAI_SOAN (ca thu_zalo_gd_hen_1222 chốt).
	{"vai": "VGB - Soạn Zalo giám đốc", "ho_so": "", "them_san": (), "desk": 0},
	# v1250 (anh Việt 30/12/2026): tài khoản máy đưa hình designer nộp vào chat cho giám đốc duyệt, ghi câu trả lời vào brief.
	# Tên khớp duyet_hinh_chat.VAI_DUA (ca thu_duyet_hinh_chat_1250 chốt).
	{"vai": "VGB - Đưa hình giám đốc duyệt", "ho_so": "", "them_san": (), "desk": 0},
)


def vai_can_co(dang_co, vai_moi=None, vai_san=None):
	"""Nhung vai con THIEU cua mot ho so. THUAN.

	Tra ve danh sach da sap xep, chi gom vai chua co. Ho so da du thi tra
	ve rong, va do chinh la dieu kien de `dung()` khong dong vao gi ca.
	"""
	dang_co = {str(v or "").strip() for v in (dang_co or []) if str(v or "").strip()}
	can = [vai_moi or VAI_QLCH] + list(vai_san or VAI_THEM_SAN)
	return sorted({v for v in can if v and v not in dang_co})


# ------------------------------------------------------- phan can Frappe

import frappe


def dung():
	"""Dung moi vai trong BANG_VAI va gan vao ho so. Goi tu after_migrate."""
	da_them = {}
	for muc in BANG_VAI:
		try:
			_dung_vai(muc["vai"], muc.get("desk", 1))
			# Vai bo phan don le thi khong co ho so nao de gan. Goi
			# `_gan_vao_ho_so` voi ho so rong chi de lai mot dong bao loi
			# "thieu ho so" trong nhat ky moi lan migrate, khong sua duoc gi.
			if not muc.get("ho_so"):
				continue
			them = _gan_vao_ho_so(muc)
			if them:
				_luu_lai_nguoi_dung(muc["ho_so"])
				da_them[muc["ho_so"]] = them
		except Exception:
			# Khong bao gio duoc lam hong after_migrate: hong o day la ca
			# lan deploy do, ma phan quyen thi sua tay tren Desk van duoc.
			# Mot muc hong thi cac muc con lai van chay.
			frappe.log_error(
				frappe.get_traceback(),
				"vai_cua_hang: dung vai %s loi" % muc.get("vai"),
			)
	return da_them


def _dung_vai(ten, desk=1):
	if frappe.db.exists("Role", ten):
		return
	doc = frappe.get_doc({
		"doctype": "Role",
		"role_name": ten,
		"desk_access": 1 if desk else 0,
		# Khong phai vai he thong: de nguoi dung gan va go binh thuong.
		"is_custom": 1,
	})
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)


from vagabond.quyen_cap_ban_dau import dung_cap_bu


@dung_cap_bu
def _gan_vao_ho_so(muc):
	"""Them vai con thieu vao mot ho so. Tra ve danh sach vai vua them."""
	ten_ho_so = muc["ho_so"]
	if not frappe.db.exists("Role Profile", ten_ho_so):
		frappe.log_error(
			message="Khong thay ho so vai %s, bo qua." % ten_ho_so,
			title="vai_cua_hang: thieu ho so",
		)
		return []
	ho_so = frappe.get_doc("Role Profile", ten_ho_so)
	dang_co = [r.role for r in (ho_so.get("roles") or [])]
	thieu = vai_can_co(dang_co, muc["vai"], muc["them_san"])
	# Vai chua ton tai trong he thi bo qua, dung de no lam hong ban ghi.
	thieu = [v for v in thieu if frappe.db.exists("Role", v)]
	if not thieu:
		return []
	for v in thieu:
		ho_so.append("roles", {"role": v})
	ho_so.flags.ignore_permissions = True
	ho_so.save(ignore_permissions=True)
	return thieu


@dung_cap_bu
def _luu_lai_nguoi_dung(ten_ho_so=None):
	"""Luu lai cac User dung ho so nay de vai moi vao phien lam viec.

	Bang roles cua User duoc validate() dung lai TU HO SO, nen chi can
	luu lai la du, khong phai append tay.
	"""
	ds = frappe.get_all(
		"User",
		filters={"role_profile_name": ten_ho_so or HO_SO_NHAN, "enabled": 1},
		pluck="name",
	)
	for ten in ds:
		try:
			u = frappe.get_doc("User", ten)
			u.flags.ignore_permissions = True
			u.save(ignore_permissions=True)
		except Exception:
			frappe.log_error(
				frappe.get_traceback(), "vai_cua_hang: luu lai %s" % ten
			)
	return ds
