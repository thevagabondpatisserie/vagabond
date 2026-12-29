# -*- coding: utf-8 -*-
"""Mời nhân viên vào app (anh Việt 08/12/2026, PR 678).

Anh muốn một ô Mời nhân viên trong phân hệ Nhân sự như iPOS HRM (Tác vụ, Nhân viên, Mời
nhân viên): mời từng người bằng email có link riêng (anh chọn cách A, không dùng link chung),
người được mời đặt mật khẩu, hoàn thiện hồ sơ nhân sự, được duyệt là chấm công được.

Không dựng luồng mới. Một lời mời nhân viên là một hồ sơ nhân sự (`Vagabond Ho So Nhan Su`)
nguồn "Mời nhân viên", không có phiếu onboard. Từ đó đi đúng đường của người mới qua onboard:
Việc cần làm "Hoàn thiện hồ sơ nhân sự", Gửi duyệt, Phòng Nhân sự hoặc giám đốc duyệt, máy
tạo hồ sơ Nhân viên (Employee), chấm công đọc hồ sơ đó (cham_cong.toi).

Không có ô lương, thử việc: người cần lương và thử việc đi đường Đề xuất onboard, có Kế toán
hoặc giám đốc duyệt. Mời Phòng Nhân sự (đơn vị dịch vụ nhân sự bên ngoài) thì không tạo hồ
sơ nhân sự, chỉ tạo tài khoản mang đúng một vai VGB - Phòng Nhân sự.

Danh sách lời mời gồm mọi hồ sơ đã có email mời (người qua onboard, người chuyển từ iPOS đã
bấm Mời tạo tài khoản app, người mời ở đây) và tài khoản Phòng Nhân sự, để một chỗ thấy ai
chưa đặt mật khẩu, ai chưa gửi hồ sơ.

Phần THUẦN ở trên (không chạm Frappe) để ca kiểm khung chạy tay không.
"""

import re
from datetime import date, datetime

NGUON_MOI = "Mời nhân viên"

LOAI = ("nhan_vien", "pns")
TEN_LOAI = {"nhan_vien": "Nhân viên", "pns": "Phòng Nhân sự (đối tác)"}

# Trạng thái một lời mời: (khoá, chữ trên chip, màu y/r/g/x).
TRANG_THAI = (
	("cho_mk", "Chờ đặt mật khẩu", "y"),
	("cho_hs", "Chờ hồ sơ", "y"),
	("cho_duyet", "Chờ duyệt", "r"),
	("vao_lam", "Đã vào làm", "g"),
	("tat", "Tài khoản tắt", "x"),
)
TEN_TT = {k: (t, m) for k, t, m in TRANG_THAI}

RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")

# v750 (anh Việt 08/12/2026, chọn 3A): chức vụ như iPOS HRM, và chức vụ quản lý tự cấp quyền.
# Quản lý bộ phận: Quyền nhân sự (duyệt đơn, xếp lịch, bảng chấm công, xem nhân viên) trong bộ
# phận của người đó. Quản lý điểm bán: người phụ trách điểm làm (chi nhánh) đã chọn. Quản lý nhân
# sự: Quyền nhân sự toàn tiệm. Chỉ THÊM quyền, không bớt quyền ai đang có.
CHUC_VU = (("nhan_vien", "Nhân viên"), ("ql_bo_phan", "Quản lý bộ phận"), ("ql_diem", "Quản lý điểm bán"),
	("ql_nhan_su", "Quản lý nhân sự"))
TEN_CV = dict(CHUC_VU)
# Loại nhân viên như iPOS HRM; chấm công đọc chữ "Toàn..." để biết người toàn thời gian.
LOAI_NV = ("Toàn thời gian", "Bán thời gian")
# Đề xuất onboard ở các bước này là Kế toán hoặc giám đốc đã duyệt (anh chọn 2A: mời được ngay).
OB_MOI_DUOC = ("Đã duyệt", "Đã gửi Phòng Nhân sự", "Phòng Nhân sự đã duyệt")


def _chu(v, toi_da):
	return " ".join(str(v or "").split())[:toi_da]


def _ngay(v):
	if isinstance(v, datetime):
		return v.date()
	if isinstance(v, date):
		return v
	s = str(v or "").strip()[:10]
	if not s:
		return None
	try:
		return datetime.strptime(s, "%Y-%m-%d").date()
	except ValueError:
		return False


def kiem_moi(du_lieu, bo_phan_co, diem_co):
	"""THUẦN: đọc form Mời nhân viên. Trả (câu lỗi, dữ liệu sạch).

	bo_phan_co: tập mã bộ phận đang dùng; diem_co: {mã điểm: tên điểm}. Mã danh mục người dùng
	chọn được kiểm lại ở đây (sổ mẫu lỗi loại 12), máy chủ vẫn kiểm bộ phận lần nữa trên site."""
	d = du_lieu if isinstance(du_lieu, dict) else {}
	loai = str(d.get("loai") or "nhan_vien")
	if loai not in LOAI:
		return "Loại tài khoản không hợp lệ. Chọn Nhân viên hoặc Phòng Nhân sự.", None
	ho_ten = _chu(d.get("ho_ten"), 140)
	if not ho_ten:
		return "Chưa nhập họ tên.", None
	email = str(d.get("email") or "").strip().lower()
	if not RE_EMAIL.match(email) or len(email) > 140:
		return "Email chưa đúng. Email là tên đăng nhập và nơi nhận thư mời.", None
	sdt = re.sub(r"[^0-9+]", "", str(d.get("sdt") or ""))[:15]
	if sdt and not re.match(r"^\+?[0-9]{8,14}$", sdt):
		return "Số điện thoại chưa đúng.", None
	ra = {"loai": loai, "ho_ten": ho_ten, "email": email, "sdt": sdt, "bo_phan": "", "diem": "", "ten_diem": "",
		"ngay_bat_dau": None, "chuc_vu": "", "loai_nv": ""}
	if loai == "pns":
		return "", ra
	loi, cv = kiem_chuc_vu(d.get("chuc_vu"))
	if loi:
		return loi, None
	ra["chuc_vu"] = cv
	lnv = str(d.get("loai_nv") or "").strip()
	if lnv not in LOAI_NV:
		return "Chưa chọn loại nhân viên (toàn thời gian hay bán thời gian).", None
	ra["loai_nv"] = lnv
	bp = str(d.get("bo_phan") or "").strip()
	if not bp:
		return "Chưa chọn bộ phận.", None
	if bp not in set(bo_phan_co or ()):
		return "Bộ phận đã chọn không còn trong danh mục. Chọn lại bộ phận.", None
	ra["bo_phan"] = bp
	diem = str(d.get("diem") or "").strip()
	if diem:
		diem_co = diem_co or {}
		if diem not in diem_co:
			return "Điểm làm đã chọn không còn trong Cài đặt chấm công. Chọn lại.", None
		ra["diem"], ra["ten_diem"] = diem, diem_co[diem]
	ngay = _ngay(d.get("ngay_bat_dau"))
	if ngay is False:
		return "Ngày bắt đầu chưa đúng.", None
	ra["ngay_bat_dau"] = ngay
	if cv == "ql_diem" and not ra["diem"]:
		return "Quản lý điểm bán cần chọn chi nhánh người đó phụ trách.", None
	return "", ra


def kiem_chuc_vu(v):
	"""THUẦN: (câu lỗi, khoá chức vụ). Trống là Nhân viên."""
	cv = str(v or "").strip() or "nhan_vien"
	if cv not in TEN_CV:
		return "Cấp quản lý không hợp lệ. Chọn lại cấp quản lý.", None
	return "", cv


# v917 (anh Việt 19/12/2026): "cứ nhập số điện thoại thôi thì bot tự gửi link onboard, thông tin
# thì nhân viên tự điền, mình soát lại". Người mời chỉ nhập SỐ ĐIỆN THOẠI (họ tên tuỳ chọn để nhận
# ra trong danh sách). Tài khoản đăng nhập bằng số và mã Zalo (dang_nhap_nv, v891), không có mật
# khẩu, không có email thật: tên tài khoản là một địa chỉ máy đặt theo số, không nhận thư.
# Bộ phận, nơi làm, ngày bắt đầu, loại nhân viên do người mới tự điền trong hồ sơ (phần Công việc
# ở tiệm); gói quyền theo bộ phận chỉ xếp khi người duyệt bấm Duyệt hồ sơ, nên cầm link không tự
# cấp quyền được.
DUOI_EMAIL_AO = "nv.thevagabondpatisserie.com"


def so_10(sdt):
	"""THUẦN: số di động Việt Nam dạng 10 số bắt đầu bằng 0, không đọc được thì rỗng. Cùng
	cách đọc với đăng nhập bằng mã Zalo (dang_nhap_nv.chin_so) để mời và đăng nhập khớp nhau."""
	from vagabond.dang_nhap_nv import chin_so
	s = chin_so(sdt)
	return "0" + s if s else ""


def email_ao(sdt):
	"""THUẦN: tên tài khoản của người mời bằng số (Frappe bắt tài khoản có dạng email)."""
	s = so_10(sdt)
	return "%s@%s" % (s, DUOI_EMAIL_AO) if s else ""


def la_email_ao(email):
	"""THUẦN: tài khoản này là tài khoản mời bằng số (không nhận thư)."""
	return str(email or "").strip().lower().endswith("@" + DUOI_EMAIL_AO)


def kiem_moi_so(du_lieu):
	"""THUẦN: đọc form mời bằng số. Trả (câu lỗi, {"sdt", "ho_ten"})."""
	d = du_lieu if isinstance(du_lieu, dict) else {}
	sdt = so_10(d.get("sdt"))
	if not sdt:
		return "Số điện thoại chưa đúng. Nhập số di động 10 số của người được mời.", None
	return "", {"sdt": sdt, "ho_ten": _chu(d.get("ho_ten"), 140)}


def van_ban_zalo_so(ho_ten, sdt, dia_chi_app):
	"""THUẦN: lời mời dạng chữ cho tài khoản mời bằng số (dán Zalo khi chưa có mẫu tin Zalo)."""
	return "\n".join((
		"Chào %s, The Vagabond Pâtisserie mời bạn vào app nhân viên." % (ho_ten or "bạn"),
		"1. Mở %s" % dia_chi_app,
		"2. Bấm Đăng nhập bằng mã Zalo, nhập số %s, nhập mã 6 số Zalo gửi về." % (sdt or "điện thoại của bạn"),
		"3. Điền hồ sơ nhân sự (bộ phận, ngày bắt đầu, căn cước, tài khoản nhận lương), bấm Gửi duyệt.",
		"Hồ sơ được duyệt là chấm công được ngay.",
	))


def tham_so_zns_moi(ho_ten, link, ngay=None):
	"""THUẦN: tham số mẫu tin Zalo Mời nhân viên (mẫu 686797, 19/12/2026): ten_nhan_vien (tối đa 30 ký tự),
	ngay_moi (dd/mm/yyyy, Zalo bắt mẫu giao dịch có tham số định danh) và link là PHẦN SAU tên miền:
	nút của mẫu ghi sẵn https://app.thevagabondpatisserie.com/<link> (Zalo chỉ cho tham số URL nối sau
	một địa chỉ cố định, như mẫu Xác nhận đơn đặt bánh)."""
	from urllib.parse import urlsplit
	p = urlsplit(str(link or ""))
	duong = (p.path or "").lstrip("/") + ("?" + p.query if p.query else "")
	nm = ""
	if ngay:
		nm = ngay.strftime("%d/%m/%Y") if hasattr(ngay, "strftime") else str(ngay)
		if re.match(r"^\d{4}-\d{2}-\d{2}$", nm):
			nm = "%s/%s/%s" % (nm[8:10], nm[5:7], nm[0:4])
	return {"ten_nhan_vien": (" ".join(str(ho_ten or "").split()) or "bạn")[:30], "ngay_moi": nm[:20],
		"link": duong[:200]}


def loai_nv_tu_onboard(cach_tinh_luong, hinh_thuc=None):
	"""THUẦN: loại nhân viên của người mời từ đề xuất onboard. Lương theo giờ là bán thời gian,
	lương theo tháng là toàn thời gian (như iPOS HRM); phiếu cũ chưa có cách tính lương thì đọc
	hình thức làm việc."""
	c = str(cach_tinh_luong or "").strip()
	if c == "Theo giờ":
		return "Bán thời gian"
	if c == "Theo tháng":
		return "Toàn thời gian"
	h = str(hinh_thuc or "").strip()
	if h == "Toàn thời gian":
		return "Toàn thời gian"
	return "Bán thời gian" if h else ""


def diem_theo_ten(ten, diem_co):
	"""THUẦN: mã điểm làm có tên đúng nơi làm trên đề xuất onboard (không phân biệt hoa thường)."""
	t = " ".join(str(ten or "").split()).lower()
	if not t:
		return ""
	for ma, ten_diem in (diem_co or {}).items():
		if " ".join(str(ten_diem or "").split()).lower() == t:
			return ma
	return ""


def them_quyen(tho, nguoi, chuc_vu, bo_phan, diem):
	"""THUẦN: cấp quyền theo chức vụ vào khối Cài đặt chấm công thô. Trả (khối mới, có đổi không,
	câu báo). Chỉ thêm: người đã có quyền rộng hơn giữ nguyên, điểm đã có người khác phụ trách thì
	không đè (báo để Kế toán đổi ở Cài đặt chấm công). Không đụng khối gốc."""
	import json
	tho = json.loads(json.dumps(tho or {}))
	if chuc_vu in ("ql_bo_phan", "ql_nhan_su"):
		q = tho.get("quyen")
		if not isinstance(q, dict):
			q = {}
		cu = q.get(nguoi) if isinstance(q.get(nguoi), dict) else {}
		moi = {k: 1 for k in ("duyet", "xep_lich", "bang_cong", "nhan_vien")}
		cu_bp = [b for b in (cu.get("bo_phan") or []) if isinstance(b, str)]
		co_quyen = any(cu.get(k) for k in moi)
		if chuc_vu == "ql_nhan_su" or (co_quyen and not cu_bp):
			bp = []
		else:
			bp = sorted(set(cu_bp) | {bo_phan})
		ra = dict(cu)
		ra.update(moi)
		ra["bo_phan"] = bp
		if ra == cu:
			return tho, False, ""
		q[nguoi] = ra
		tho["quyen"] = q
		return tho, True, "Đã cấp quyền %s trong Quyền nhân sự." % ("toàn tiệm" if not bp else "bộ phận đã chọn")
	if chuc_vu == "ql_diem":
		for d in tho.get("diem") or []:
			if isinstance(d, dict) and d.get("ma") == diem:
				pt = str(d.get("phu_trach") or "")
				if pt == nguoi:
					return tho, False, ""
				if pt:
					return tho, False, ("Điểm %s đã có người phụ trách nên chưa đổi. Cần đổi thì Kế toán sửa ở "
						"Cài đặt chấm công, Điểm làm." % (d.get("ten") or diem))
				d["phu_trach"] = nguoi
				return tho, True, "Đã đặt người này phụ trách điểm %s." % (d.get("ten") or diem)
		return tho, False, "Không thấy điểm làm đã chọn trong Cài đặt chấm công nên chưa cấp quyền phụ trách."
	return tho, False, ""


def dau_quyen(truoc, sau, nguoi, diem):
	"""THUẦN: dấu phần quyền một lời mời đã cấp (Codex #686): dòng Quyền nhân sự trước và sau của
	người đó, và điểm làm vừa nhận phụ trách. Huỷ lời mời hay đổi email đề xuất dùng dấu này để
	thu lại đúng phần đã cấp, không đụng quyền có từ trước."""
	def q(t):
		v = ((t or {}).get("quyen") or {}).get(nguoi)
		return v if isinstance(v, dict) else None
	def pt(t):
		for d in (t or {}).get("diem") or []:
			if isinstance(d, dict) and d.get("ma") == diem:
				return str(d.get("phu_trach") or "")
		return ""
	return {"quyen_truoc": q(truoc), "quyen_sau": q(sau),
		"diem": diem if diem and pt(sau) == nguoi and pt(truoc) != nguoi else ""}


def hoan_quyen(tho, nguoi, dau):
	"""THUẦN: thu lại phần quyền lời mời đã cấp theo dấu. Trả (khối mới, có đổi không, câu báo).
	Dòng Quyền nhân sự chỉ trả về như trước khi mời nếu vẫn đúng như lúc lời mời ghi; ai đó đã
	sửa sau đó thì giữ nguyên và báo. Không đụng khối gốc."""
	import json
	tho = json.loads(json.dumps(tho or {}))
	dau = dau if isinstance(dau, dict) else {}
	doi, bao = False, []
	sau = dau.get("quyen_sau")
	if sau is not None:
		q = tho.get("quyen") if isinstance(tho.get("quyen"), dict) else {}
		if q.get(nguoi) == sau:
			if dau.get("quyen_truoc") is None:
				q.pop(nguoi, None)
			else:
				q[nguoi] = dau["quyen_truoc"]
			tho["quyen"] = q
			doi = True
			bao.append("Đã thu lại quyền trong Quyền nhân sự.")
		elif q.get(nguoi) != dau.get("quyen_truoc"):
			bao.append("Quyền nhân sự của tài khoản này đã được sửa sau lời mời nên giữ nguyên; cần thì sửa ở Cài đặt nhân sự.")
	if dau.get("diem"):
		for d in tho.get("diem") or []:
			if isinstance(d, dict) and d.get("ma") == dau["diem"] and d.get("phu_trach") == nguoi:
				d["phu_trach"] = ""
				doi = True
				bao.append("Đã bỏ người phụ trách điểm %s." % (d.get("ten") or dau["diem"]))
	return tho, doi, " ".join(bao)


def trang_thai(hs_tt, da_dang_nhap, bat, la_pns=False):
	"""THUẦN: khoá trạng thái của một lời mời.

	hs_tt: trạng thái hồ sơ nhân sự (None với tài khoản Phòng Nhân sự). Hồ sơ đã duyệt thì là
	Đã vào làm kể cả khi người đó chưa từng đăng nhập (người chuyển từ iPOS đã được duyệt)."""
	if not bat:
		return "tat"
	if la_pns:
		return "vao_lam" if da_dang_nhap else "cho_mk"
	if hs_tt == "Đã duyệt":
		return "vao_lam"
	if hs_tt == "Chờ duyệt":
		return "cho_duyet"
	return "cho_hs" if da_dang_nhap else "cho_mk"


# Vai không bao giờ nhận link đặt mật khẩu qua lời mời (Codex #856): người mời cầm link là
# chiếm được tài khoản. Cùng bộ vai mà đăng nhập bằng mã Zalo chặn (dang_nhap_nv.VAI_CAM).
VAI_KHONG_LINK = ("Administrator", "System Manager", "Quản lý người dùng")


def can_link_mk(hs_tt, da_dang_nhap, tai_khoan_moi=1, vai=()):
	"""THUẦN (v891): lời mời gửi lại hay chép Zalo có kèm link đặt mật khẩu không.
	- Tài khoản mang vai quản trị: KHÔNG BAO GIỜ (Codex #856, chặn người mời chiếm tài khoản).
	- Chưa từng đăng nhập: có (như trước).
	- Đã đăng nhập: chỉ khi tài khoản do chính lời mời này tạo và hồ sơ chưa duyệt (người mới
	  quên mật khẩu vừa đặt). Tài khoản có từ trước đã đăng nhập thì không, như trước v891."""
	if set(vai or ()) & set(VAI_KHONG_LINK):
		return False
	if not da_dang_nhap:
		return True
	return bool(int(tai_khoan_moi or 0)) and hs_tt != "Đã duyệt"


def huy_duoc(hs_tt, da_dang_nhap, tai_khoan_moi):
	"""THUẦN: (được huỷ không, câu lý do). Chỉ huỷ lời mời người được mời CHƯA vào app và hồ sơ
	chưa gửi lần nào: không mất dữ liệu ai đã điền, không tắt tài khoản người đang dùng."""
	if hs_tt and hs_tt != "Chưa gửi":
		return False, "Hồ sơ đã gửi duyệt nên không huỷ lời mời được. Cần thì trả lại hoặc cho nghỉ việc ở Nhân viên."
	if da_dang_nhap:
		return False, "Người này đã vào app. Cần tắt tài khoản thì làm ở Quản lý người dùng."
	return True, "" if tai_khoan_moi else "Tài khoản có từ trước nên chỉ xoá lời mời, không tắt tài khoản."


def email_tt(nguon, email_moi, trang_thai_hang_doi):
	"""THUẦN: chip email của một lời mời. Lời mời trực tiếp mà chưa có dòng hàng đợi email là thư
	chưa đi (Codex #678): báo lỗi để người mời bấm Gửi lại, không im lặng như đã gửi."""
	if email_moi:
		from vagabond.onboard import tinh_trang_email
		return tinh_trang_email(trang_thai_hang_doi)
	return "loi" if nguon == NGUON_MOI else ""


def _dmy(v):
	n = _ngay(v)
	return n.strftime("%d/%m/%Y") if n else ""


def van_ban_zalo(ho_ten, ten_bo_phan, ngay_bat_dau, lien_ket_mk, dia_chi_app, la_pns=False):
	"""THUẦN: lời mời dạng chữ để dán Zalo (nút Chép lời mời để dán Zalo)."""
	vi = "vai Phòng Nhân sự" if la_pns else ", ".join(x for x in (
		"bộ phận %s" % ten_bo_phan if ten_bo_phan else "",
		"bắt đầu %s" % _dmy(ngay_bat_dau) if _dmy(ngay_bat_dau) else "") if x)
	dong = ["Chào %s, The Vagabond Pâtisserie mời bạn vào app %s%s." % (
		ho_ten or "bạn", "của công ty" if la_pns else "nhân viên", (" (%s)" % vi) if vi else "")]
	if lien_ket_mk:
		dong.append("1. Đặt mật khẩu: %s" % lien_ket_mk)
		dong.append("2. Đăng nhập bằng email của bạn tại %s%s" % (
			dia_chi_app, "." if la_pns else ", điền hồ sơ nhân sự, bấm Gửi duyệt."))
	else:
		dong.append("1. Đăng nhập bằng tài khoản bạn đang có tại %s%s" % (
			dia_chi_app, "." if la_pns else ", điền hồ sơ nhân sự, bấm Gửi duyệt."))
	if not la_pns:
		dong.append("%d. Hồ sơ được duyệt là chấm công được ngay." % (3 if lien_ket_mk else 2))
		# v891 (anh Việt 17/12/2026): nhân viên quên mật khẩu vào bằng mã Zalo, không chờ thư.
		dong.append("Quên mật khẩu: mở app, bấm Đăng nhập bằng mã Zalo, nhập số điện thoại của bạn.")
	return "\n".join(dong)


def thu_html(ho_ten, ten_bo_phan, ten_diem, ngay_bat_dau, lien_ket_mk, dia_chi, la_pns=False, goc_anh=None):
	"""Email mời (mẫu anh Việt duyệt 08/12/2026). goc_anh None thì lấy theo site."""
	from vagabond import thu_khung as tk
	g = goc_anh if goc_anh is not None else tk.goc_anh()
	than = tk.doan("Chào <b>%s</b>," % tk.h(ho_ten or ""))
	if la_pns:
		than += tk.doan("The Vagabond Pâtisserie mời bạn dùng app của công ty với vai <b>Phòng Nhân sự</b>: "
			"duyệt onboard, duyệt hồ sơ nhân sự và đánh giá thử việc của nhân viên mới.")
	else:
		vi = "".join((
			", bộ phận <b>%s</b>" % tk.h(ten_bo_phan) if ten_bo_phan else "",
			", điểm làm <b>%s</b>" % tk.h(ten_diem) if ten_diem else "",
			", bắt đầu từ ngày <b>%s</b>" % _dmy(ngay_bat_dau) if _dmy(ngay_bat_dau) else ""))
		than += tk.doan("The Vagabond Pâtisserie mời bạn dùng app nhân viên của công ty%s." % vi)
		than += tk.doan("Trên app bạn chấm công vào ca, ra ca, xem lịch làm, gửi đơn nghỉ và hoàn thiện hồ sơ nhân sự.")
	buoc = 1
	if lien_ket_mk:
		than += tk.doan("<b>Bước 1.</b> Đặt mật khẩu cho tài khoản app:") + tk.nut(lien_ket_mk, "Đặt mật khẩu", phu=True, goc_anh=g)
		buoc = 2
		dn = "Đăng nhập bằng email này và mật khẩu vừa đặt"
	else:
		dn = "Đăng nhập bằng tài khoản bạn đang có"
	if la_pns:
		than += tk.doan("<b>Bước %d.</b> %s:" % (buoc, dn))
		than += tk.nut(dia_chi, "Mở app", goc_anh=g)
	else:
		than += tk.doan("<b>Bước %d.</b> %s, điền hồ sơ nhân sự rồi bấm Gửi duyệt:" % (buoc, dn))
		than += tk.nut(dia_chi, "Mở app và điền hồ sơ", goc_anh=g)
		than += tk.doan("<b>Bước %d.</b> Hồ sơ được duyệt là bạn chấm công được ngay trên app." % (buoc + 1))
	than += tk.o_kem("Mẹo: mở app trên điện thoại, bấm Chia sẻ, chọn Thêm vào Màn hình chính để lần sau "
		"%s chỉ cần một chạm.<br>Link đặt mật khẩu chỉ dùng cho email này. Link hết hạn thì nhắn "
		"người mời để gửi lại.%s" % ("mở app" if la_pns else "chấm công", "" if la_pns else
		"<br>Quên mật khẩu: mở app, bấm Đăng nhập bằng mã Zalo, nhập số điện thoại của bạn."), goc_anh=g)
	tieu_de = "Mời bạn vào app của công ty" if la_pns else "Mời bạn vào app nhân viên"
	if goc_anh is None:
		return tk.khung(tieu_de, than, chan="nhan_vien", nhan="Lời mời", banner="loi_moi_vao_app")
	return tk.khung_thuan(tieu_de, than, chan="nhan_vien", nhan="Lời mời", goc_anh=g, cac_quay=[], banner="loi_moi_vao_app")


TIEU_DE = "Mời bạn vào app nhân viên - The Vagabond Pâtisserie"


# ------------------------------------------------------------- chạm hệ

import json  # noqa: E402

import frappe  # noqa: E402


def _vai(u=None):
	return set(frappe.get_roles(u))


# Vai Frappe tự gán theo loại tài khoản (Desk User cho System User từ v15), không phải vai nghiệp vụ.
VAI_TU_DONG = {"All", "Guest", "Administrator", "Desk User"}


def _vai_nghiep_vu(u):
	return _vai(u) - VAI_TU_DONG


def _quyen(vai=None):
	"""(mời nhân viên được, mời Phòng Nhân sự được). Kế toán, giám đốc mời cả hai; Phòng Nhân sự
	mời nhân viên."""
	from vagabond.onboard import la_nguoi_duyet, pns_thao_tac_duoc
	vai = _vai() if vai is None else vai
	gd = la_nguoi_duyet(vai)
	# v787: Phòng Nhân sự chỉ mời khi bật duyệt trên app (tắt là tài khoản chỉ xem).
	return bool(gd or pns_thao_tac_duoc(vai)), bool(gd)


def _kiem(pns=False):
	nv, p = _quyen()
	if not (p if pns else nv):
		frappe.throw("Mời Phòng Nhân sự chỉ Kế toán và giám đốc làm được." if pns else
			"Mời nhân viên chỉ mở cho Kế toán, giám đốc và Phòng Nhân sự.", frappe.PermissionError)


def _bo_phan_co():
	return set(frappe.get_all("Department", filters={"disabled": 0, "is_group": 0}, pluck="name", limit_page_length=0))


def _ds_bo_phan():
	from vagabond.onboard import _ten_bp
	return [{"k": m, "ten": _ten_bp(m)} for m in sorted(_bo_phan_co())]


def _diem_co():
	from vagabond import cham_cong
	return {d["ma"]: d["ten"] for d in (cham_cong._cd().get("diem") or [])}


def _dia_chi_app():
	from vagabond.nhan_su import link_app
	return link_app()


def _lk_mk(nguoi):
	"""Link đặt mật khẩu cho lời mời. Tài khoản mang vai quản trị thì trả rỗng ở MỌI đường gọi
	(Codex #856): link chỉ dành cho chủ tài khoản, mà người mời là người cầm lời mời."""
	if set(_vai(nguoi)) & set(VAI_KHONG_LINK):
		return ""
	from vagabond.nhan_su import _lien_ket_dat_mat_khau
	return _lien_ket_dat_mat_khau(frappe.get_doc("User", nguoi))


def _dang_nhap(nguoi):
	if not nguoi:
		return False
	r = frappe.db.get_value("User", nguoi, ["last_login", "last_active"], as_dict=True) or {}
	return bool(r.get("last_login") or r.get("last_active"))


PNS_TAO = "__vgb_moi_pns_tao"
# Dấu phần quyền một lời mời đã cấp, theo tài khoản (Codex #686).
QUYEN_MOI = "__vgb_moi_quyen"


def _gui(email, nguoi, moi, p, la_pns, ref_dt, ref_name):
	"""Gửi email mời. Trả tên dòng hàng đợi email. Lỗi thì DỪNG cả lượt (Codex #678): không báo
	"đã gửi" khi thư chưa đi; lượt mời lùi lại hết nên người mời bấm Gửi lời mời lại được."""
	if frappe.flags.vagabond_kiem_that:
		return ""
	try:
		lk = _lk_mk(nguoi) if moi else ""
		dia_chi = _dia_chi_app() + ("" if la_pns else "/ho-so-nhan-su")
		q = frappe.sendmail(recipients=[email], subject=TIEU_DE, message=thu_html(p.get("ho_ten"), p.get("ten_bo_phan"),
			p.get("ten_diem"), p.get("ngay_bat_dau"), lk, dia_chi, la_pns), reference_doctype=ref_dt,
			reference_name=ref_name, now=False)
		return getattr(q, "name", None) or frappe.db.get_value("Email Queue", {"reference_doctype": ref_dt,
			"reference_name": ref_name}, "name", order_by="creation desc") or ""
	except Exception:
		frappe.log_error(frappe.get_traceback(), "moi_nhan_vien: gui thu moi")
		frappe.throw("Chưa gửi được email mời tới %s nên chưa tạo lời mời. Kiểm địa chỉ email rồi bấm gửi lại; "
			"vẫn lỗi thì báo quản trị xem hộp thư gửi đi." % email)


# Hồ sơ hiện trên danh sách Mời nhân viên: đã gửi email mời, mời ở màn này, hoặc (v917, Codex #882)
# đã gửi hay thử gửi tin Zalo mời (lời mời bằng số từ đề xuất onboard), để Chép lời mời, Gửi lại được.
LOC_DANH_SACH = [["email_moi", "is", "set"], ["nguon", "=", NGUON_MOI], ["zalo_moi", "is", "set"]]


@frappe.whitelist()
def danh_sach():
	"""Danh sách lời mời cho màn Mời nhân viên. Không có giấy tờ, lương, số tài khoản."""
	from vagabond.quyen_vao import kiem_doc_o, doc_chinh_sach_hieu_luc
	kiem_doc_o("NSMOI", lambda: None)
	cs = doc_chinh_sach_hieu_luc("NSMOI")
	if cs is not None and "NSMOI" in cs.get("pham_vi", ()) and not _quyen()[0]:
		return _danh_sach_chi_doc()
	return _doc_danh_sach()


def _doc_danh_sach():
	_kiem()
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.onboard import VAI_PNS
	hs = frappe.get_all(hs_m.DT, or_filters=LOC_DANH_SACH,
		fields=["name", "ho_ten", "email", "bo_phan", "ten_bo_phan", "chi_nhanh", "ngay_bat_dau", "trang_thai", "nguoi_dung",
			"nguon", "onboard", "tai_khoan_moi", "email_moi", "creation", "sdt", "nv_tu_dien", "zalo_moi"], limit_page_length=0)
	nguoi = {r.nguoi_dung for r in hs if r.nguoi_dung}
	pns = frappe.get_all("Has Role", filters={"role": VAI_PNS, "parenttype": "User"}, pluck="parent", limit_page_length=0)
	nguoi |= set(pns)
	u = {r.name: r for r in frappe.get_all("User", filters={"name": ["in", list(nguoi) or [""]]},
		fields=["name", "full_name", "enabled", "last_login", "last_active", "creation"], limit_page_length=0)}
	eq = {r.name: r.status for r in frappe.get_all("Email Queue", filters={"name": ["in", [r.email_moi for r in hs if r.email_moi] or [""]]},
		fields=["name", "status"], limit_page_length=0)}
	dong = []
	for r in hs:
		x = u.get(r.nguoi_dung) or {}
		bat = int(x.get("enabled") or 0) if r.nguoi_dung else 1
		tt = trang_thai(r.trang_thai, bool(x.get("last_login") or x.get("last_active")), bat)
		so = la_email_ao(r.nguoi_dung)
		dong.append({"k": r.name, "loai": "nhan_vien", "ho_ten": r.ho_ten or "", "email": r.email or "", "sdt": r.sdt or "",
			"theo_so": 1 if so else 0, "zalo_tt": (r.zalo_moi or "chua") if so else "",
			"bo_phan": r.bo_phan or "", "ten_bo_phan": r.ten_bo_phan or "", "diem": r.chi_nhanh or "",
			"ngay_moi": str(r.creation)[:10], "ngay_bat_dau": str(r.ngay_bat_dau or "")[:10],
			"nguon": "Mời trực tiếp" if r.nguon == NGUON_MOI else ("Onboard" if r.onboard else (r.nguon or "")),
			"tt": tt, "email_tt": "" if so else email_tt(r.nguon, r.email_moi, eq.get(r.email_moi))})
	for p in sorted(set(pns)):
		x = u.get(p)
		if not x:
			continue
		dong.append({"k": "pns:" + p, "loai": "pns", "ho_ten": x.full_name or p, "email": p, "bo_phan": "", "ten_bo_phan": "Phòng Nhân sự",
			"diem": "", "ngay_moi": str(x.creation)[:10], "ngay_bat_dau": "", "nguon": "Phòng Nhân sự",
			"tt": trang_thai(None, bool(x.last_login or x.last_active), int(x.enabled or 0), True), "email_tt": ""})
	dong.sort(key=lambda d: d["ngay_moi"], reverse=True)
	nv, p = _quyen()
	return {"dong": dong, "cho_moi": _cho_moi(), "hom_nay": str(frappe.utils.nowdate()), "bo_phan": _ds_bo_phan(),
		"diem": [{"k": k, "ten": t} for k, t in _diem_co().items()], "moi_pns": 1 if p else 0,
		"chuc_vu": [{"k": k, "t": t} for k, t in CHUC_VU], "loai_nv": list(LOAI_NV)}


def _cho_moi():
	"""v750: đề xuất onboard Kế toán hoặc giám đốc đã duyệt mà chưa có hồ sơ nhân sự (chưa mời).
	Có lương: màn này chỉ mở cho Kế toán, giám đốc và Phòng Nhân sự, đúng những người đọc
	email onboard."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond import onboard as ob_m
	rows = frappe.get_all(ob_m.DT, filters={"trang_thai": ["in", list(OB_MOI_DUOC)], "da_an_danh": 0},
		fields=["name", "ho_ten", "email", "sdt", "bo_phan", "ten_bo_phan", "noi_lam", "ngay_bat_dau", "cach_tinh_luong",
			"hinh_thuc", "phan_loai", "luong_chinh_thuc", "luong_gio", "thang_thu_viec", "ty_le_thu_viec", "nguoi_duyet",
			"luc_duyet", "trang_thai"], order_by="luc_duyet desc", limit_page_length=0)
	if not rows:
		return []
	co = set(frappe.get_all(hs_m.DT, filters={"onboard": ["in", [r.name for r in rows]]}, pluck="onboard", limit_page_length=0))
	ra = []
	for r in rows:
		if r.name in co:
			continue
		cach = ob_m.cach_tinh(r.cach_tinh_luong)
		ra.append({"ma": r.name, "ho_ten": r.ho_ten or "", "email": (r.email or "").strip().lower(), "sdt": r.sdt or "",
			"bo_phan": r.bo_phan or "", "ten_bo_phan": r.ten_bo_phan or "", "noi_lam": r.noi_lam or "",
			"ngay_bat_dau": str(r.ngay_bat_dau or "")[:10], "cach_tinh_luong": cach, "hinh_thuc": r.hinh_thuc or "",
			"phan_loai": r.phan_loai or "", "loai_nv": loai_nv_tu_onboard(cach, r.hinh_thuc),
			"luong": float((r.luong_gio if cach == ob_m.THEO_GIO else r.luong_chinh_thuc) or 0),
			"thang_thu_viec": int(r.thang_thu_viec or 0), "ty_le_thu_viec": float(r.ty_le_thu_viec or 0),
			"nguoi_duyet": frappe.utils.get_fullname(r.nguoi_duyet) if r.nguoi_duyet else "",
			"ngay_duyet": str(r.luc_duyet or "")[:10], "nhan_tt": "Kế toán đã duyệt" if r.trang_thai == ob_m.DA_DUYET else r.trang_thai})
	return ra


@frappe.whitelist(methods=["POST"])
def moi(du_lieu=None):
	"""Gửi lời mời. Bấm hai lần chỉ ra một lời mời (khoá theo email, đọc lại sau khoá)."""
	import json
	d = du_lieu
	if isinstance(d, str):
		try:
			d = json.loads(d or "{}")
		except ValueError:
			d = {}
	_kiem(pns=isinstance(d, dict) and d.get("loai") == "pns")
	if isinstance(d, dict) and d.get("onboard"):
		return _moi_tu_onboard(d)
	if not isinstance(d, dict) or (d.get("loai") != "pns" and not d.get("email")):
		# v917: mời nhân viên chỉ bằng số điện thoại (màn app chỉ còn đường này). Đường mời bằng
		# email kèm bộ phận, chức vụ giữ nguyên cho lời gọi cũ và cho Phòng Nhân sự.
		loi, p = kiem_moi_so(d)
		if loi:
			frappe.throw(loi)
		return _moi_theo_so(p)
	loi, p = kiem_moi(d, _bo_phan_co(), _diem_co())
	if loi:
		frappe.throw(loi)
	_kiem_cap_chuc_vu(p["chuc_vu"])
	_khoa_email(p["email"])
	# Codex #678 vòng 2: tài khoản có sẵn mà đang tắt (ví dụ vừa huỷ lời mời) thì người được mời
	# không đăng nhập được; chặn ở đây cho cả hai loại, không báo "đã gửi". Đọc hiện thời (for
	# update) để thấy đúng bản đã commit của lượt trước, không đọc ảnh chụp cũ.
	r = frappe.db.sql("select enabled from `tabUser` where name=%s for update", (p["email"],))
	if r and int(r[0][0] or 0) == 0:
		frappe.throw("Tài khoản %s đang tắt nên người được mời không đăng nhập được. Bật lại ở Quản lý người dùng "
			"rồi gửi lời mời lại." % p["email"])
	if p["loai"] == "pns":
		return _moi_pns(p)
	return _moi_nv(p)


def _khoa_email(email):
	"""Khoá theo email giữ tới khi giao dịch KẾT THÚC (Codex #678 vòng 3): nhả trong finally thì lượt
	thứ hai lấy được khoá khi hồ sơ của lượt đầu chưa commit, đọc thấy chưa có rồi tạo hồ sơ thứ hai."""
	khoa = "vgb_moi_nv:" + email
	if not frappe.db.sql("select get_lock(%s, 10)", (khoa,))[0][0]:
		frappe.throw("Đang gửi lời mời cho email này. Đợi một chút rồi mở lại danh sách.")

	def nha():
		try:
			frappe.db.sql("select release_lock(%s)", (khoa,))
		except Exception:
			pass
	frappe.db.after_commit.add(nha)
	frappe.db.after_rollback.add(nha)


def _moi_nv(p):
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.onboard import _kiem_bo_phan, _ten_bp
	_kiem_bo_phan(p["bo_phan"])
	# Đọc hiện thời sau khoá (for update), không đọc ảnh chụp đầu giao dịch.
	co = frappe.db.sql("select name, ho_ten, trang_thai from `tab%s` where email=%%s or nguoi_dung=%%s limit 1 for update" % hs_m.DT,
		(p["email"], p["email"]), as_dict=True)
	co = co[0] if co else None
	if co:
		frappe.throw("Email %s đã có hồ sơ nhân sự của %s (%s). Mở ở ô Nhân viên, không mời lại." % (
			p["email"], co.ho_ten or "", co.trang_thai or ""))
	p["ten_bo_phan"] = _ten_bp(p["bo_phan"])
	co_ban = {"ho_ten": p["ho_ten"], "bo_phan": p["bo_phan"]}
	nguoi, moi_tao = hs_m._tai_khoan(p["email"], co_ban)
	goi = hs_m._xep_goi(nguoi, p["bo_phan"])
	doc = frappe.new_doc(hs_m.DT)
	doc.update({"onboard": None, "nguon": NGUON_MOI, "ho_ten": p["ho_ten"], "ten_khong_dau": hs_m.slug(p["ho_ten"]),
		"email": p["email"], "sdt": p["sdt"], "nguoi_dung": nguoi, "tai_khoan_moi": 1 if moi_tao else 0,
		"bo_phan": p["bo_phan"], "ten_bo_phan": p["ten_bo_phan"], "chi_nhanh": p["ten_diem"],
		"ngay_bat_dau": p["ngay_bat_dau"], "trang_thai": hs_m.CHUA_GUI, "ban_luu": 0,
		"chuc_vu": TEN_CV[p["chuc_vu"]], "loai_nv": p["loai_nv"]})
	hs_m._ghi_nk(doc, "Mời nhân viên vào app", "Tạo tài khoản app mới" if moi_tao else "Dùng tài khoản app đã có")
	if goi:
		hs_m._ghi_nk(doc, "Gói quyền theo bộ phận", goi)
	doc.flags.vgb_ho_so = True
	doc.insert(ignore_permissions=True)
	bao = _cap_quyen(nguoi, p["chuc_vu"], p["bo_phan"], p["diem"])
	if bao:
		hs_m._ghi_nk(doc, "Cấp quyền theo cấp quản lý " + TEN_CV[p["chuc_vu"]], bao)
		hs_m._luu(doc)
	q = _gui(p["email"], nguoi, moi_tao, p, False, hs_m.DT, doc.name)
	frappe.db.set_value(hs_m.DT, doc.name, "email_moi", q, update_modified=False)
	return {"ok": 1, "k": doc.name, "tai_khoan_moi": 1 if moi_tao else 0,
		"loi_nhan": " ".join(x for x in ("Đã gửi lời mời tới %s." % p["email"],
			"" if moi_tao else "Email này đã có tài khoản app nên thư không có nút đặt mật khẩu.", bao, goi) if x)}


def _giu_khoa(khoa, cau):
	"""Khoá tên giữ tới khi giao dịch KẾT THÚC (cùng lý do với _khoa_email, Codex #678 vòng 3)."""
	if not frappe.db.sql("select get_lock(%s, 10)", (khoa,))[0][0]:
		frappe.throw(cau)

	def nha():
		try:
			frappe.db.sql("select release_lock(%s)", (khoa,))
		except Exception:
			pass
	frappe.db.after_commit.add(nha)
	frappe.db.after_rollback.add(nha)


def _so_da_co(sdt):
	"""Câu chặn khi số đã có hồ sơ nhân sự hoặc đã gắn tài khoản app; rỗng là mời được. Đọc đủ
	mọi dòng (sổ mẫu lỗi loại 2) và so 9 số cuối vì số lưu nhiều dạng (dấu cách, +84)."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.dang_nhap_nv import _cap_so_tai_khoan, chin_so, tai_khoan_theo_so
	so9 = chin_so(sdt)
	for r in frappe.get_all(hs_m.DT, filters={"sdt": ["is", "set"]}, fields=["name", "ho_ten", "trang_thai", "sdt"],
			limit_page_length=0):
		if chin_so(r.sdt) == so9:
			return "Số %s đã có hồ sơ nhân sự của %s (%s). Mở ở ô Nhân viên, không mời lại." % (
				sdt, r.ho_ten or "người chưa ghi tên", (r.trang_thai or "").lower())
	tk = sorted(tai_khoan_theo_so(so9, _cap_so_tai_khoan()))
	if tk:
		return ("Số %s đã gắn tài khoản app %s. Người này đăng nhập bằng mã Zalo được luôn, không cần mời. "
			"Mời nhầm số thì kiểm lại số." % (sdt, ", ".join(tk)))
	return ""


def _tai_khoan_so(sdt, ho_ten):
	"""Tài khoản đăng nhập bằng số cho lời mời bằng số. Tài khoản cùng tên đã có (lời mời cũ bị
	huỷ, máy đã tắt và gỡ số) thì bật lại; tài khoản đó chưa từng vào app (huy_duoc)."""
	email = email_ao(sdt)
	r = frappe.db.sql("select enabled from `tabUser` where name=%s for update", (email,))
	if r:
		if int(r[0][0] or 0):
			frappe.throw("Tài khoản %s đang bật nhưng chưa gắn số này. Báo quản trị kiểm Quản lý người dùng." % email)
		frappe.db.set_value("User", email, {"enabled": 1, "mobile_no": sdt})
		return email
	phan = str(ho_ten or "").split()
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": " ".join(phan[:-1]) or ho_ten or "Người mới",
		"last_name": phan[-1] if len(phan) > 1 else sdt[-4:], "user_type": "System User", "enabled": 1,
		"send_welcome_email": 0, "mobile_no": sdt})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	return email


def _moi_theo_so(p):
	"""v917: mời bằng số điện thoại. Tạo tài khoản đăng nhập bằng số, hồ sơ nhân sự để người mới
	tự điền (nv_tu_dien), gửi tin Zalo có link. Bấm hai lần chỉ ra một lời mời: khoá theo số, đọc
	lại sau khoá."""
	from vagabond import ho_so_nhan_su as hs_m
	sdt = p["sdt"]
	_giu_khoa("vgb_moi_nv:so:" + sdt, "Đang gửi lời mời cho số này. Đợi một chút rồi mở lại danh sách.")
	chan = _so_da_co(sdt)
	if chan:
		frappe.throw(chan)
	nguoi = _tai_khoan_so(sdt, p["ho_ten"])
	doc = frappe.new_doc(hs_m.DT)
	doc.update({"onboard": None, "nguon": NGUON_MOI, "ho_ten": p["ho_ten"], "ten_khong_dau": hs_m.slug(p["ho_ten"]),
		"email": "", "sdt": sdt, "nguoi_dung": nguoi, "tai_khoan_moi": 1, "nv_tu_dien": 1,
		"trang_thai": hs_m.CHUA_GUI, "ban_luu": 0})
	hs_m._ghi_nk(doc, "Mời nhân viên bằng số điện thoại", "Người mới tự điền bộ phận, nơi làm, ngày bắt đầu")
	doc.flags.vgb_ho_so = True
	doc.insert(ignore_permissions=True)
	da_gui, cau = _gui_zalo_moi(doc)
	return {"ok": 1, "k": doc.name, "tai_khoan_moi": 1, "da_gui": 1 if da_gui else 0,
		"loi_nhan": ("Đã gửi tin Zalo mời tới %s." % sdt) if da_gui else ("%s. Chép lời mời để dán Zalo cho %s." % (cau, sdt)),
		"chu": "" if da_gui else van_ban_zalo_so(p["ho_ten"], sdt, _dia_chi_app())}


def _gui_zalo_moi(doc):
	"""Gửi tin Zalo mời (mẫu ZNS ở Cài đặt, ô Mã mẫu ZNS mời nhân viên). Trả (đã gửi, câu). Zalo lỗi
	hay chưa khai mẫu thì KHÔNG làm hỏng lời mời: tài khoản và hồ sơ vẫn tạo, người mời chép lời mời
	dán Zalo. Ghi kết quả vào ô zalo_moi để danh sách hiện chip."""
	from vagabond import ho_so_nhan_su as hs_m
	if frappe.flags.get("vagabond_kiem_that"):
		kq = (False, "Chưa gửi Zalo: đang chạy kiểm thử")
	else:
		from vagabond.lib import cfg
		c = cfg()
		mau = (c.get("zns_template_moi_nv") or "").strip()
		if not mau:
			kq = (False, "Chưa gửi Zalo: chưa khai mã mẫu tin Zalo mời nhân viên ở Cài đặt")
		else:
			from vagabond import zalo
			from vagabond.lib import sdt84
			try:
				xong, loi = zalo.gui_tin(c, sdt84(doc.sdt), mau, tham_so_zns_moi(doc.ho_ten, _dia_chi_app() + "/ho-so-nhan-su",
					frappe.utils.nowdate()),
					dau_vet="vgb-mnv-%s" % str(doc.name)[-12:])
				kq = (True, "Đã gửi tin Zalo mời") if xong else (False, "Chưa gửi Zalo: %s" % (loi or "Zalo từ chối")[:100])
			except Exception as e:
				from vagabond.loi_csdl import chet_giao_dich
				if chet_giao_dich(e):
					raise
				frappe.log_error(frappe.get_traceback(), "moi_nhan_vien: gửi tin Zalo mời")
				kq = (False, "Chưa gửi Zalo: lỗi kết nối Zalo")
	doc.zalo_moi = "da" if kq[0] else "chua"
	hs_m._ghi_nk(doc, kq[1], doc.sdt)
	hs_m._luu(doc)
	return kq


def _kiem_cap_chuc_vu(cv):
	"""Chức vụ quản lý cấp quyền (Quyền nhân sự, phụ trách điểm): chỉ Kế toán và giám đốc chọn được,
	đúng những người sửa được Cài đặt nhân sự. Phòng Nhân sự mời được Nhân viên."""
	if cv != "nhan_vien" and not _quyen()[1]:
		frappe.throw("Cấp quản lý này có quyền duyệt và xếp lịch nên chỉ Kế toán và giám đốc chọn được. "
			"Chọn Nhân viên, hoặc nhờ Kế toán mời.", frappe.PermissionError)


def _cap_quyen(nguoi, cv, bo_phan, diem):
	"""Cấp quyền theo chức vụ (them_quyen). Khoá cài đặt chấm công tới khi giao dịch kết thúc rồi
	mới đọc khối cài đặt, để không ghi đè bản người khác vừa lưu."""
	if not nguoi or cv == "nhan_vien":
		return ""
	from vagabond import cham_cong
	_khoa_cd()
	tho = cham_cong._cd_tho()
	moi_tho, doi, bao = them_quyen(tho, nguoi, cv, bo_phan, diem)
	if doi:
		cham_cong._ghi_cd(tho, moi_tho)
		# Dấu phần đã cấp để huỷ lời mời, đổi email đề xuất thu lại đúng phần này (Codex #686).
		frappe.db.set_default(nguoi, json.dumps(dau_quyen(tho, moi_tho, nguoi, diem), ensure_ascii=False), parent=QUYEN_MOI)
	return bao


def _khoa_cd():
	"""Khoá cài đặt chấm công tới khi giao dịch kết thúc (không nhả trong finally, Codex #678 vòng 3)."""
	if not frappe.db.sql("select get_lock('vgb_cai_dat_cham_cong', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt chấm công. Đợi vài giây rồi bấm lại.")

	def nha():
		try:
			frappe.db.sql("select release_lock('vgb_cai_dat_cham_cong')")
		except Exception:
			pass
	frappe.db.after_commit.add(nha)
	frappe.db.after_rollback.add(nha)


def _doc_dau(nguoi):
	try:
		d = json.loads(frappe.db.get_default(nguoi, parent=QUYEN_MOI) or "null")
	except ValueError:
		d = None
	return d if isinstance(d, dict) else None


def _thu_quyen(nguoi):
	"""Thu lại phần quyền lời mời đã cấp cho tài khoản này (huỷ lời mời, đổi email đề xuất)."""
	dau = _doc_dau(nguoi) if nguoi else None
	if not dau:
		return ""
	from vagabond import cham_cong
	_khoa_cd()
	tho = cham_cong._cd_tho()
	moi_tho, doi, bao = hoan_quyen(tho, nguoi, dau)
	if doi:
		cham_cong._ghi_cd(tho, moi_tho)
	frappe.defaults.clear_default(key=nguoi, parent=QUYEN_MOI)
	return bao


def chuyen_quyen(cu, moi, chuc_vu_chu, bo_phan):
	"""Gọi từ ho_so_nhan_su._doi_email (Codex #686): đề xuất sửa email, hồ sơ chuyển sang tài khoản
	đúng thì phần quyền lời mời đã cấp cũng chuyển theo: thu lại ở tài khoản cũ, cấp cho tài khoản
	mới theo chức vụ trên hồ sơ. Trả câu ghi nhật ký."""
	dau = _doc_dau(cu) if cu and cu != moi else None
	if not dau:
		return ""
	cv = {t: k for k, t in CHUC_VU}.get(chuc_vu_chu or "", "nhan_vien")
	bao = _thu_quyen(cu)
	return " ".join(x for x in (bao, _cap_quyen(moi, cv, bo_phan, dau.get("diem") or "")) if x)


def _moi_tu_onboard(d):
	"""v750 (anh chọn 2A): mời người mới ngay khi Kế toán hoặc giám đốc duyệt đề xuất onboard. Mọi
	thông tin lấy từ đề xuất, màn chỉ gửi mã đề xuất và chức vụ. Tạo hồ sơ bằng đúng hàm của bước
	Phòng Nhân sự duyệt (ho_so_nhan_su.tao_tu_onboard): Phòng Nhân sự duyệt sau thì thấy hồ sơ
	đã có, không tạo hồ sơ thứ hai, không gửi thư mời lần hai."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond import onboard as ob_m
	loi, cv = kiem_chuc_vu(d.get("chuc_vu"))
	if loi:
		frappe.throw(loi)
	_kiem_cap_chuc_vu(cv)
	ob = ob_m._doc_khoa(str(d.get("onboard") or ""))
	if ob.da_an_danh:
		frappe.throw("Đề xuất onboard này đã xoá thông tin theo hạn lưu.")
	if ob.trang_thai not in OB_MOI_DUOC:
		frappe.throw("Đề xuất onboard %s đang %s, chưa được Kế toán hoặc giám đốc duyệt nên chưa mời được." % (
			ob.name, ob.trang_thai or "Nháp"))
	email = str(ob.email or "").strip().lower()
	# v917: email người mới không bắt buộc nữa; không có email thì mời bằng số trên đề xuất.
	theo_so = not email
	if theo_so:
		sdt = so_10(ob.sdt)
		if not sdt:
			frappe.throw("Đề xuất onboard chưa có số điện thoại đúng của người mới. Sửa số ở đề xuất onboard rồi mời.")
		_giu_khoa("vgb_moi_nv:so:" + sdt, "Đang gửi lời mời cho số này. Đợi một chút rồi mở lại danh sách.")
	elif not RE_EMAIL.match(email):
		frappe.throw("Email trên đề xuất onboard chưa đúng. Sửa email (hoặc xoá để mời bằng số điện thoại) rồi mời.")
	else:
		_khoa_email(email)
	co = frappe.db.get_value(hs_m.DT, {"onboard": ob.name}, ["name", "ho_ten"], as_dict=True)
	if co:
		frappe.throw("Người này đã được mời (hồ sơ %s). Gửi lại lời mời trong danh sách Đã mời." % (co.ho_ten or co.name))
	if not theo_so:
		khac = frappe.db.sql("select name, ho_ten, trang_thai from `tab%s` where email=%%s or nguoi_dung=%%s limit 1 for update" % hs_m.DT,
			(email, email), as_dict=True)
		if khac:
			frappe.throw("Email %s đã có hồ sơ nhân sự của %s (%s). Mở ở ô Nhân viên, không mời lại." % (
				email, khac[0].ho_ten or "", khac[0].trang_thai or ""))
		r = frappe.db.sql("select enabled from `tabUser` where name=%s for update", (email,))
		if r and int(r[0][0] or 0) == 0:
			frappe.throw("Tài khoản %s đang tắt nên người được mời không đăng nhập được. Bật lại ở Quản lý người dùng "
				"rồi gửi lời mời lại." % email)
	diem = ""
	if cv == "ql_diem":
		diem = diem_theo_ten(ob.noi_lam, _diem_co())
		if not diem:
			frappe.throw("Nơi làm trên đề xuất onboard không khớp điểm làm nào trong Cài đặt chấm công nên chưa "
				"cấp được Quản lý điểm bán. Chọn cấp quản lý khác hoặc sửa nơi làm ở đề xuất onboard.")
	ma = hs_m.tao_tu_onboard(ob)
	doc = hs_m._doc_khoa(ma)
	# Codex #686: tao_tu_onboard ghi lỗi gửi thư rồi đi tiếp (đúng cho bước Phòng Nhân sự duyệt).
	# Ở đây thư chưa vào hàng đợi thì DỪNG cả lượt như mời thủ công: không lưu hồ sơ, không cấp
	# quyền, không báo đã gửi; đề xuất còn ở mục chờ mời để bấm lại.
	if not theo_so and not doc.email_moi and not frappe.flags.vagabond_kiem_that:
		frappe.throw("Chưa gửi được email mời tới %s nên chưa tạo lời mời. Kiểm email ở đề xuất onboard rồi bấm Mời "
			"lại; vẫn lỗi thì báo quản trị xem hộp thư gửi đi." % email)
	doc.chuc_vu = TEN_CV[cv]
	hs_m._ghi_nk(doc, "Mời từ màn Mời nhân viên", "Cấp quản lý: " + TEN_CV[cv])
	bao = _cap_quyen(doc.nguoi_dung, cv, doc.bo_phan, diem)
	if bao:
		hs_m._ghi_nk(doc, "Cấp quyền theo cấp quản lý " + TEN_CV[cv], bao)
	hs_m._luu(doc)
	ob_m._ghi_nk(ob, "Mời người mới vào app", email or doc.sdt)
	ob_m._luu(ob)
	if theo_so:
		da_gui = doc.get("zalo_moi") == "da"
		dau = ("Đã gửi tin Zalo mời tới %s." % doc.sdt) if da_gui else (
			"Đã tạo tài khoản đăng nhập bằng số %s nhưng chưa gửi được tin Zalo. Chép lời mời để dán Zalo." % doc.sdt)
		return {"ok": 1, "k": ma, "tai_khoan_moi": 1, "da_gui": 1 if da_gui else 0,
			"chu": "" if da_gui else van_ban_zalo_so(doc.ho_ten, doc.sdt, _dia_chi_app()),
			"loi_nhan": " ".join(x for x in (dau, bao, _cau_goi(doc.nguoi_dung, doc.bo_phan)) if x)}
	return {"ok": 1, "k": ma, "tai_khoan_moi": int(doc.tai_khoan_moi or 0),
		"loi_nhan": " ".join(x for x in ("Đã gửi lời mời tới %s." % email, bao, _cau_goi(doc.nguoi_dung, doc.bo_phan)) if x)}


def tu_moi_duoc(ma_ob, email):
	"""v917: duyệt đề xuất này thì máy tự mời (đề xuất không email, chưa có hồ sơ) hoặc tự cập nhật
	hồ sơ đã mời bằng số (duyệt lại)."""
	from vagabond import ho_so_nhan_su as hs_m
	co = frappe.db.get_value(hs_m.DT, {"onboard": ma_ob}, "nguoi_dung")
	if co is not None:
		return la_email_ao(co)
	return not str(email or "").strip()


def tu_moi_sau_duyet(ma_ob):
	"""v917 (anh Việt 19/12/2026, kế toán bớt bấm): Kế toán hoặc giám đốc duyệt đề xuất onboard xong
	thì máy mời người mới luôn, chức vụ Nhân viên. Mời hỏng (số trùng, email sai...) KHÔNG làm hỏng
	việc duyệt: lùi điểm lưu, trả câu để ghi nhật ký đề xuất, đề xuất còn ở mục "Onboard đã duyệt,
	chờ mời" của màn Mời nhân viên để mời tay. Gọi từ onboard.duyet sau khi đã lưu phiếu."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond import onboard as ob_m
	moc = "vgb_tu_moi_" + frappe.generate_hash(length=10)
	frappe.db.savepoint(moc)
	so_tb = len(frappe.local.message_log or [])
	co = frappe.db.get_value(hs_m.DT, {"onboard": ma_ob}, "name")
	try:
		if co:
			# Duyệt lại: cập nhật hồ sơ đã mời bằng số theo phiếu (sửa số thì đổi tài khoản).
			hs_m.tao_tu_onboard(ob_m._doc_khoa(ma_ob))
			return "Đã cập nhật hồ sơ nhân sự đã mời theo đề xuất."
		kq = _moi_tu_onboard({"onboard": ma_ob, "chuc_vu": "nhan_vien"})
		return kq.get("loi_nhan") or "Đã mời người mới."
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point=moc)
		if frappe.local.message_log:
			del frappe.local.message_log[so_tb:]
		if co:
			return "Chưa tự cập nhật được hồ sơ đã mời: %s" % frappe.utils.strip_html(str(e)).strip()
		return "Chưa tự mời được: %s Mời tay ở màn Mời nhân viên." % frappe.utils.strip_html(str(e)).strip()


def _cau_goi(nguoi, bo_phan):
	from vagabond.nguoi_dung import cau_goi_sau_moi
	return cau_goi_sau_moi(nguoi, bo_phan)


def _moi_pns(p):
	from vagabond.onboard import VAI_PNS
	moi_tao = not frappe.db.exists("User", p["email"])
	if moi_tao:
		phan = p["ho_ten"].split()
		u = frappe.get_doc({"doctype": "User", "email": p["email"], "first_name": " ".join(phan[:-1]) or p["ho_ten"],
			"last_name": phan[-1] if len(phan) > 1 else "", "user_type": "System User", "enabled": 1, "send_welcome_email": 0})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		# Dấu "tài khoản do lời mời này tạo": huỷ lời mời chỉ tắt tài khoản có dấu (Codex #678).
		frappe.db.set_default(p["email"], "1", parent=PNS_TAO)
	elif VAI_PNS in _vai(p["email"]):
		frappe.throw("Email %s đã là tài khoản Phòng Nhân sự. Cần thì bấm Gửi lại lời mời trong danh sách." % p["email"])
	u = frappe.get_doc("User", p["email"])
	u.flags.ignore_permissions = True
	u.add_roles(VAI_PNS)
	_gui(p["email"], p["email"], moi_tao, p, True, "User", p["email"])
	return {"ok": 1, "k": "pns:" + p["email"], "tai_khoan_moi": 1 if moi_tao else 0,
		"loi_nhan": "Đã gửi lời mời Phòng Nhân sự tới %s. Chọn tài khoản này ở Cài đặt nhân sự, ô Tài khoản Phòng Nhân sự." % p["email"]}


def _chan_tat(nguoi):
	"""Gửi lại, chép lời mời cho tài khoản đang tắt thì người đó vẫn không vào được: báo rõ."""
	if nguoi and frappe.db.get_value("User", nguoi, "enabled") in (0, "0"):
		frappe.throw("Tài khoản %s đang tắt. Bật lại ở Quản lý người dùng rồi gửi lại lời mời." % nguoi)


def _mo(k):
	"""(loại, hồ sơ hoặc None, tài khoản). k là tên hồ sơ hoặc 'pns:<email>'."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.onboard import VAI_PNS
	k = str(k or "")
	if k.startswith("pns:"):
		_kiem(pns=True)
		e = k[4:]
		if not frappe.db.exists("User", e) or VAI_PNS not in _vai(e):
			frappe.throw("Không thấy tài khoản Phòng Nhân sự %s." % e)
		return "pns", None, e
	_kiem()
	doc = hs_m._doc_khoa(k)
	return "nhan_vien", doc, doc.nguoi_dung


@frappe.whitelist(methods=["POST"])
def gui_lai(k=None):
	"""Gửi lại email mời. Người chưa vào app thì thư có link đặt mật khẩu mới."""
	from vagabond import ho_so_nhan_su as hs_m
	loai, doc, nguoi = _mo(k)
	_chan_tat(nguoi)
	if loai == "pns":
		moi_tao = not _dang_nhap(nguoi)
		_gui(nguoi, nguoi, moi_tao, {"ho_ten": frappe.utils.get_fullname(nguoi)}, True, "User", nguoi)
		return {"ok": 1}
	if doc.trang_thai == hs_m.DA_DUYET:
		frappe.throw("Hồ sơ đã duyệt, người này đã vào làm. Không cần gửi lại lời mời.")
	if not nguoi:
		frappe.throw("Hồ sơ chưa có tài khoản app. Mở ở ô Nhân viên, bấm Mời tạo tài khoản app.")
	if la_email_ao(nguoi):
		# v917: tài khoản mời bằng số không nhận thư: gửi lại tin Zalo.
		da_gui, cau = _gui_zalo_moi(doc)
		return {"ok": 1, "da_gui": 1 if da_gui else 0, "cau": "Đã gửi lại tin Zalo mời." if da_gui else
			cau + ". Chép lời mời để dán Zalo."}
	# v891 (anh Việt 17/12/2026): hồ sơ chưa duyệt thì thư gửi lại LUÔN có link đặt mật khẩu, kể
	# cả khi người đó đã đăng nhập một lần: người mới hay quên mật khẩu vừa đặt (17/12 một bạn
	# Giao hàng gõ sai 19 lần sau lần đăng nhập đầu). Sinh link không đổi mật khẩu đang dùng.
	kem_link = can_link_mk(doc.trang_thai, _dang_nhap(nguoi), doc.tai_khoan_moi, _vai(nguoi))
	# Một mẫu thư cho mọi nguồn, và lỗi gửi thì dừng có câu chữ (Codex #678), không nuốt lỗi.
	p = {"ho_ten": doc.ho_ten, "ten_bo_phan": doc.ten_bo_phan, "ten_diem": doc.chi_nhanh, "ngay_bat_dau": doc.ngay_bat_dau}
	doc.email_moi = _gui(doc.email, nguoi, kem_link, p, False, hs_m.DT, doc.name) or doc.email_moi
	hs_m._ghi_nk(doc, "Gửi lại lời mời", doc.email)
	hs_m._luu(doc)
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def chep_zalo(k=None):
	"""Lời mời dạng chữ để dán Zalo. Người CHƯA vào app thì kèm link đặt mật khẩu mới (link cũ
	trong email hết hiệu lực); đã vào app thì chỉ có địa chỉ app, không sinh link."""
	loai, doc, nguoi = _mo(k)
	if not nguoi:
		frappe.throw("Hồ sơ chưa có tài khoản app. Mở ở ô Nhân viên, bấm Mời tạo tài khoản app.")
	_chan_tat(nguoi)
	if loai != "pns" and la_email_ao(nguoi):
		# v917: tài khoản mời bằng số đăng nhập bằng mã Zalo, không có link đặt mật khẩu.
		from vagabond import ho_so_nhan_su as hs_m
		hs_m._ghi_nk(doc, "Chép lời mời để dán Zalo")
		hs_m._luu(doc)
		return {"chu": van_ban_zalo_so(doc.ho_ten, doc.sdt, _dia_chi_app())}
	if loai == "pns":
		lk = "" if _dang_nhap(nguoi) else _lk_mk(nguoi)
	else:
		lk = _lk_mk(nguoi) if can_link_mk(doc.trang_thai, _dang_nhap(nguoi), doc.tai_khoan_moi, _vai(nguoi)) else ""
	if loai == "pns":
		return {"chu": van_ban_zalo(frappe.utils.get_fullname(nguoi), "", None, lk, _dia_chi_app(), True)}
	from vagabond import ho_so_nhan_su as hs_m
	hs_m._ghi_nk(doc, "Chép lời mời để dán Zalo", "kèm link đặt mật khẩu mới" if lk else "")
	hs_m._luu(doc)
	return {"chu": van_ban_zalo(doc.ho_ten, doc.ten_bo_phan, doc.ngay_bat_dau, lk, _dia_chi_app())}


@frappe.whitelist(methods=["POST"])
def huy(k=None):
	"""Huỷ lời mời mời nhầm: chỉ khi người đó chưa vào app và hồ sơ chưa gửi lần nào. Xoá hồ sơ
	(chưa có gì người đó điền), tắt tài khoản do chính lời mời tạo và chưa có vai nào."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.onboard import VAI_PNS
	loai, doc, nguoi = _mo(k)
	vao = _dang_nhap(nguoi)
	if loai == "pns":
		tao = frappe.db.get_default(nguoi, parent=PNS_TAO) == "1"
		ok, cau = huy_duoc(None, vao, tao)
		if not ok:
			frappe.throw(cau)
		u = frappe.get_doc("User", nguoi)
		u.flags.ignore_permissions = True
		u.remove_roles(VAI_PNS)
		# Chỉ tắt tài khoản do chính lời mời tạo và không còn vai nào; tài khoản có sẵn (người
		# đang chờ hoàn thiện hồ sơ qua onboard...) chỉ bị gỡ vai Phòng Nhân sự.
		if tao and not _vai_nghiep_vu(nguoi):
			frappe.db.set_value("User", nguoi, "enabled", 0)
		frappe.defaults.clear_default(key=nguoi, parent=PNS_TAO)
		return {"ok": 1, "cau": cau}
	if doc.nguon != NGUON_MOI:
		frappe.throw("Lời mời này đi theo onboard hoặc chuyển hồ sơ từ iPOS, không huỷ ở đây được.")
	ok, cau = huy_duoc(doc.trang_thai, vao, int(doc.tai_khoan_moi or 0))
	if not ok:
		frappe.throw(cau)
	# Codex #686: thu lại quyền chức vụ quản lý lời mời đã cấp; tài khoản có sẵn vẫn bật nên không
	# thu thì người bị huỷ lời mời vẫn duyệt đơn, xem nhân viên được.
	cau = " ".join(x for x in (cau, _thu_quyen(nguoi)) if x)
	# v900: gỡ gói máy tự xếp lúc mời, để tài khoản vừa tạo còn tắt được như trước.
	from vagabond.nguoi_dung import thu_goi_tu_dong
	cau = " ".join(x for x in (cau, thu_goi_tu_dong(nguoi)) if x)
	if nguoi and int(doc.tai_khoan_moi or 0) and not _vai_nghiep_vu(nguoi):
		frappe.db.set_value("User", nguoi, "enabled", 0)
		if la_email_ao(nguoi):
			# v917: gỡ số khỏi tài khoản đã tắt để số đó mời lại được và không còn khớp đăng nhập.
			frappe.db.set_value("User", nguoi, "mobile_no", None)
	frappe.delete_doc(hs_m.DT, doc.name, ignore_permissions=True, force=True)
	return {"ok": 1, "cau": cau}


def _danh_sach_chi_doc():
	from vagabond import ho_so_nhan_su as hs
	from vagabond.ncc import _cong_ty_doc
	ds = hs._tom_tat_cong_ty(_cong_ty_doc())
	co = set(frappe.get_all(hs.DT, filters={"name": ["in", [r["name"] for r in ds] or [""]]}, or_filters=LOC_DANH_SACH, pluck="name", limit_page_length=0))
	return {"chi_doc": 1, "dong": [{"k": r["name"], "ho_ten": r.get("ho_ten"), "ten_bo_phan": r.get("ten_bo_phan"),
		"tt": r.get("trang_thai"), "ngay_bat_dau": r.get("ngay_bat_dau"), "ngay_moi": r.get("creation", "")[:10]} for r in ds if r["name"] in co]}
