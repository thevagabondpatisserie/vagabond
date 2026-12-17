# -*- coding: utf-8 -*-
"""Nhân viên đăng nhập app bằng số điện thoại và mã gửi qua Zalo (anh Việt 17/12/2026, v891).

Vì sao: nhân viên mới quên mật khẩu vừa đặt, chờ thư đặt lại mật khẩu không tới, kế toán phải
hỏi hộ. Anh chọn cách đăng nhập không cần mật khẩu: nhập số điện thoại, máy gửi mã 6 số qua
Zalo (hoặc WhatsApp khi Zalo lỗi), nhập mã là vào app.

Dùng lại đúng đường gửi mã của khách (dang_nhap.phat_ma, dang_nhap.kiem_ma): cùng mẫu ZNS đã
duyệt, cùng bảng mã băm, cùng giới hạn 5 mã mỗi 30 phút một số, mã sống 5 phút, sai 5 lần là
khoá mã đó. Khác khách ở chỗ: xác thực xong thì mở phiên Frappe của đúng tài khoản nhân viên.

Tìm tài khoản theo số điện thoại trong hồ sơ nhân sự, hồ sơ Nhân viên (Employee) và ô điện
thoại của tài khoản. Chỉ tin số đã được xác nhận cho đúng tài khoản (Codex #856 vòng 2, hàm
cap_tin_duoc): số trong ô điện thoại của tài khoản luôn tin; tài khoản đã có số ở đó thì chỉ số
đó mở được; số người mời gõ trong hồ sơ nhân sự chỉ tin khi tài khoản do chính lời mời tạo ra.
Chặn:
- số không gắn tài khoản nào, hoặc gắn từ hai tài khoản trở lên (không đoán);
- tài khoản đang tắt (báo để quản lý bật lại, không gửi mã tốn tiền);
- tài khoản quản trị (System Manager, Quản lý người dùng): vẫn đăng nhập bằng mật khẩu, vì
  ai cầm được số điện thoại không được vào được quyền cấp quyền.

Phần THUẦN ở trên để ca kiểm khung chạy tay không.
"""

VAI_CAM = ("Administrator", "System Manager", "Quản lý người dùng")
TK_CAM = ("Administrator", "Guest")

# Lý do -> câu hiện trên màn đăng nhập (máy chủ trả lý do, màn hiện câu).
CAU = {
	"so_dien_thoai_khong_dung": "Số điện thoại chưa đúng. Nhập số di động 10 số.",
	"khong_co": "Số này chưa gắn với tài khoản nhân viên nào. Nhờ quản lý kiểm số điện thoại trong hồ sơ nhân sự hoặc trong tài khoản của bạn.",
	"nhieu": "Số này đang gắn với nhiều tài khoản nên không đăng nhập bằng mã được. Nhờ quản lý sửa số trong hồ sơ nhân sự.",
	"tat": "Tài khoản của bạn đang tắt. Nhờ quản lý bật lại ở Quản lý người dùng.",
	"quan_tri": "Tài khoản quản trị đăng nhập bằng email và mật khẩu.",
	"gui_qua_nhieu": "Đã gửi 5 mã trong 30 phút. Chờ một lúc rồi thử lại.",
	"khong_gui_duoc": "Chưa gửi được mã. Thử gửi qua kênh còn lại.",
	"thieu_du_lieu": "Nhập đủ số điện thoại và mã 6 số.",
	"ma_het_han": "Mã đã hết hạn hoặc đã dùng. Bấm Gửi lại mã.",
	"ma_khong_dung": "Mã chưa đúng. Kiểm lại tin Zalo rồi nhập lại.",
	"sai_qua_nhieu": "Nhập sai quá 5 lần. Bấm Gửi lại mã để lấy mã mới.",
}


def chin_so(s):
	"""THUẦN: 9 chữ số cuối của số di động Việt Nam (bỏ 0, 84, +84, dấu cách). Không đọc được
	thì trả rỗng. Cùng cách với vagabond.lib.sdt_so để so khớp mọi nơi như nhau."""
	so = "".join(ch for ch in str(s or "") if ch.isdigit())
	if so.startswith("84") and len(so) == 11:
		so = so[2:]
	elif so.startswith("0") and len(so) == 10:
		so = so[1:]
	return so if len(so) == 9 else ""


def tai_khoan_theo_so(so9, cap):
	"""THUẦN: tập tài khoản có số điện thoại khớp so9. cap: danh sách (số, tài khoản) đọc từ
	mọi nguồn (hồ sơ nhân sự, Employee, User). Bỏ dòng thiếu tài khoản và tài khoản hệ thống."""
	if not so9:
		return set()
	ra = set()
	for so, tk in cap or ():
		tk = str(tk or "").strip()
		if tk and tk not in TK_CAM and chin_so(so) == so9:
			ra.add(tk)
	return ra


def cap_tin_duoc(user, ho_so=(), nhan_vien=()):
	"""THUẦN: danh sách (số, tài khoản) được dùng để đăng nhập bằng mã.
	user: (User.mobile_no, tài khoản), chủ tài khoản hoặc quản trị đặt: luôn tin.
	ho_so: (số trong hồ sơ nhân sự, tài khoản, tai_khoan_moi). Người mời gõ số này, nên chỉ tin
	khi tài khoản do chính lời mời tạo (tai_khoan_moi = 1). Mời vào tài khoản có sẵn thì người
	mời không được biến số mình gõ thành chìa khoá vào tài khoản người khác.
	nhan_vien: (Employee.cell_number, Employee.user_id), do nhân sự quản lý.
	Tài khoản đã có số trong User thì chỉ số đó mở được, số khác ở hai nguồn kia bị bỏ."""
	so_tk = {}
	for so, tk in user or ():
		if chin_so(so):
			so_tk.setdefault(str(tk or "").strip(), set()).add(chin_so(so))
	ra = [(so, tk) for so, tk in user or ()]

	def khop_user(so, tk):
		co = so_tk.get(str(tk or "").strip())
		return not co or chin_so(so) in co

	for so, tk, moi in ho_so or ():
		if moi is not None and int(moi or 0) == 1 and khop_user(so, tk):
			ra.append((so, tk))
	for so, tk in nhan_vien or ():
		if khop_user(so, tk):
			ra.append((so, tk))
	return ra


def xet(ung_vien):
	"""THUẦN: (lý do, tài khoản). ung_vien: danh sách {"tk", "bat", "vai"} của các tài khoản
	khớp số. Lý do rỗng là được gửi mã cho tài khoản đó."""
	ds = [u for u in (ung_vien or ()) if isinstance(u, dict) and u.get("tk")]
	if not ds:
		return "khong_co", ""
	if len({u["tk"] for u in ds}) > 1:
		return "nhieu", ""
	u = ds[0]
	if set(u.get("vai") or ()) & set(VAI_CAM) or u["tk"] in TK_CAM:
		return "quan_tri", ""
	if not int(u.get("bat") or 0):
		return "tat", ""
	return "", u["tk"]


def tra_loi(ly_do, them=None):
	"""THUẦN: gói trả về màn đăng nhập: lý do kèm câu chữ."""
	ra = {"ok": 0, "ly_do": ly_do, "cau": CAU.get(ly_do, "Chưa đăng nhập được. Thử lại sau ít phút.")}
	ra.update(them or {})
	return ra


# ------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402
from frappe.rate_limiter import rate_limit  # noqa: E402


def _cap_so_tai_khoan():
	"""(số, tài khoản) đã lọc qua cap_tin_duoc. Đọc hết (không giới hạn dòng, sổ mẫu lỗi loại 2):
	vài trăm dòng, so khớp bằng 9 số cuối vì số lưu nhiều dạng (dấu cách, +84)."""
	from vagabond import ho_so_nhan_su as hs_m
	ho_so = [(r.sdt, r.nguoi_dung, r.tai_khoan_moi) for r in frappe.get_all(hs_m.DT, filters={
		"sdt": ["is", "set"], "nguoi_dung": ["is", "set"]}, fields=["sdt", "nguoi_dung", "tai_khoan_moi"],
		limit_page_length=0)]
	nhan_vien = [(r.cell_number, r.user_id) for r in frappe.get_all("Employee", filters={
		"cell_number": ["is", "set"], "user_id": ["is", "set"]}, fields=["cell_number", "user_id"],
		limit_page_length=0)]
	user = [(r.mobile_no, r.name) for r in frappe.get_all("User", filters={"mobile_no": ["is", "set"]},
		fields=["name", "mobile_no"], limit_page_length=0)]
	return cap_tin_duoc(user, ho_so, nhan_vien)


def _ung_vien(so9):
	ra = []
	for tk in sorted(tai_khoan_theo_so(so9, _cap_so_tai_khoan())):
		bat = frappe.db.get_value("User", tk, "enabled")
		if bat is None:
			continue
		ra.append({"tk": tk, "bat": bat, "vai": frappe.get_roles(tk)})
	return ra


def _xet_so(sdt):
	so9 = chin_so(sdt)
	if not so9:
		return "so_dien_thoai_khong_dung", "", ""
	ly_do, tk = xet(_ung_vien(so9))
	return ly_do, tk, "84" + so9


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=12, seconds=600)
def gui_ma(sdt=None, kenh=None):
	"""Gửi mã đăng nhập tới số điện thoại của nhân viên. Không bao giờ trả mã về trình duyệt."""
	ly_do, tk, s = _xet_so(sdt)
	if ly_do:
		return tra_loi(ly_do)
	from vagabond import dang_nhap
	kq = dang_nhap.phat_ma(s, kenh)
	if not kq.get("ok"):
		return tra_loi(kq.get("ly_do"), {"kenh": kq.get("kenh") or ""})
	return kq


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def dang_nhap(sdt=None, ma=None):
	"""Đối mã rồi mở phiên app cho đúng tài khoản. Xét lại tài khoản lúc nhập mã: giữa lúc gửi
	và lúc nhập, quản lý có thể đã tắt tài khoản hay đổi số."""
	from vagabond import dang_nhap as dn
	ma = "".join(ch for ch in str(ma or "") if ch.isdigit())
	ly_do, tk, s = _xet_so(sdt)
	if ly_do:
		return tra_loi(ly_do)
	if len(ma) != 6:
		return tra_loi("thieu_du_lieu")
	ly_do = dn.kiem_ma(s, ma)
	if ly_do:
		return tra_loi(ly_do)
	frappe.local.login_manager.login_as(tk)
	return {"ok": 1}
