"""v703 Nhân sự đợt 2: chuyển hồ sơ từ iPOS HRM, chấm công, yêu cầu và duyệt trên ERPNext THẬT.

Tầng khung chốt phép thuần (đọc tệp, tính ca, chọn ca, bước duyệt). Tầng này hỏi điều bản giả
không trả lời được: Employee tạo từ tệp iPOS có qua đủ validation của ERPNext; chạy lại cùng tệp
có tạo trùng không; các doctype mới (Lich Ca, Luot Cham, Thiet Bi Cham, Yeu Cau Nhan Su) ghi và
đọc lại đúng qua get_all, khoá dòng; duyệt yêu cầu có đổi đúng dòng lịch.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Cài đặt chấm công của ca là
khối giả truyền qua patch (không ghi Cài đặt nhân sự thật); hồ sơ, Employee, lịch, lượt chấm,
yêu cầu đều do chính ca tạo; Bảng công và Duyệt đọc đúng danh sách bản ghi của ca (chi_ma).
"""

import base64
import datetime
import io
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan

TIEU_DE = ["STT", "Mã", "Nhân viên", "Email", "Số điện thoại", "Chi nhánh", "Bộ phận", "Chức vụ", "Ngày gia nhập công ty",
	"Chọn ngày sinh", "Giới tính", "Loại nhân viên", "Trạng thái thử việc", "Địa chỉ hiện tại", "Mức lương", "Ngân hàng",
	"Số tài khoản ngân hàng", "Căn cước công dân", "Dân tộc"]


def _tep(dong):
	from openpyxl import Workbook
	wb = Workbook()
	ws = wb.active
	ws.append(TIEU_DE)
	for d in dong:
		ws.append(d)
	b = io.BytesIO()
	wb.save(b)
	return "data:application/xlsx;base64," + base64.b64encode(b.getvalue()).decode()


def _dong(ma, ten, email):
	return [1, ma, ten, email, "0900000123", "ĐIỂM MẪU", "SERVER-KT", "Nhân viên", "01/06/2025", "15/02/2000", "Nữ",
		"Toàn thời gian", "Chính thức", "-", "12345678", "Ngân hàng Mẫu", "000111222", "-", "Kinh"]


def _chuyen(tag, so=1):
	"""Chuyển `so` người giả của ca từ tệp iPOS giả; trả (danh sách hồ sơ, danh sách Employee, bộ phận)."""
	bp = _bo_phan()
	ds = [_dong("KT%s%d" % (tag, i), "Kiểm Thử Chấm Công %s %d" % (tag, i), "cc%s%d@example.com" % (tag, i)) for i in range(so)]
	tep = _tep(ds)
	kq = ch.lam_chuyen(tep, json.dumps([d[1] for d in ds]), json.dumps({"SERVER-KT": bp}), chi_hs=[])
	hs, nv = [], []
	for t in kq["tao"]:
		hs.append(t["ho_so"])
		nv.append(t["nhan_vien"])
		nen._DA_TAO.append((hs_m.DT, t["ho_so"]))
		nen._DA_TAO.append(("Employee", t["nhan_vien"]))
	return hs, nv, bp, tep, ds


@ca("v703 chuyển hồ sơ từ tệp iPOS trên ERPNext thật: Employee qua đủ validation, mã iPOS ở employee_number; không có lương; chạy lại không tạo trùng; thiếu bộ phận chọn sai bị chặn")
def _chuyen_ho_so():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, tep, ds = _chuyen(tag)
	la("tạo một người", (len(hs), len(nv)), (1, 1))
	e = frappe.db.get_value("Employee", nv[0], ["employee_number", "department", "status", "date_of_joining", "gender"], as_dict=True)
	la("Employee", (e.employee_number, e.department, e.status, str(e.date_of_joining), e.gender), ("KT%s0" % tag, bp, "Active", "2025-06-01", "Female"))
	h = frappe.db.get_value(hs_m.DT, hs[0], ["nguon", "ma_ipos", "trang_thai", "so_tai_khoan", "onboard", "dan_toc", "nguoi_dung"], as_dict=True)
	la("hồ sơ", (h.nguon, h.ma_ipos, h.trang_thai, h.so_tai_khoan, h.onboard, h.dan_toc or "", h.nguoi_dung), (ch.NGUON_IPOS, "KT%s0" % tag, hs_m.CHUA_GUI, "000111222", None, "", None))
	dung("không lưu lương ở đâu cả", "12345678" not in json.dumps(frappe.get_doc(hs_m.DT, hs[0]).as_dict(), default=str))
	try:
		ch.lam_chuyen(tep, json.dumps([ds[0][1]]), json.dumps({"SERVER-KT": bp}), chi_hs=hs)
		dung("chạy lại phải báo không còn ai để chuyển", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("vẫn một hồ sơ cho mã này", frappe.db.count(hs_m.DT, {"ma_ipos": "KT%s0" % tag}), 1)
	try:
		ch.lam_chuyen(_tep([_dong("KX%s" % tag, "Người Khác", "kx%s@example.com" % tag)]), json.dumps(["KX%s" % tag]),
			json.dumps({"SERVER-KT": "Bộ phận không có %s" % tag}), chi_hs=hs)
		dung("bộ phận lạ phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("không tạo người có bộ phận lạ", frappe.db.count(hs_m.DT, {"ma_ipos": "KX%s" % tag}), 0)


@ca("v703 Codex #637 chuyển thử một người còn thử việc (sắp tới hạn đánh giá) và một người đã chính thức: người thử việc hiện Thử việc iPOS, Phòng Nhân sự có việc theo dõi, không tạo phiếu đánh giá, không đặt ngày chính thức, không gửi email; ghi nhận xong mới Chính thức")
def _thu_viec_ipos():
	from vagabond import thu_viec as tv
	tag = uuid.uuid4().hex[:6]
	bp = _bo_phan()
	# v914: dòng việc chỉ hiện khi đã tới ngày chính thức (vào làm + 60 ngày), nên lấy người vào 70 ngày trước.
	vao = (frappe.utils.getdate() - datetime.timedelta(days=70)).strftime("%d/%m/%Y")
	d_tv = _dong("TV%s" % tag, "Kiểm Thử Thử Việc %s" % tag, "tv%s@example.com" % tag)
	d_tv[8], d_tv[12] = vao, "Đang thử việc"
	d_ct = _dong("CT%s" % tag, "Kiểm Thử Chính Thức %s" % tag, "ct%s@example.com" % tag)
	gui = []
	with patch.object(frappe, "sendmail", side_effect=lambda *a, **k: gui.append(1)):
		kq = ch.lam_chuyen(_tep([d_tv, d_ct]), json.dumps(["TV%s" % tag, "CT%s" % tag]), json.dumps({"SERVER-KT": bp}), chi_hs=[])
	hs = [t["ho_so"] for t in kq["tao"]]
	nv = [t["nhan_vien"] for t in kq["tao"]]
	for h, e in zip(hs, nv):
		nen._DA_TAO.append((hs_m.DT, h))
		nen._DA_TAO.append(("Employee", e))
	la("hai người", len(hs), 2)
	la("trạng thái thử việc mang sang", [frappe.db.get_value(hs_m.DT, h, "tv_ipos") for h in hs], [ch.TV_DANG, ch.TV_CHINH])
	la("không đặt ngày chính thức", [frappe.db.get_value("Employee", e, "final_confirmation_date") for e in nv], [None, None])
	la("không tạo phiếu đánh giá", frappe.db.count(tv.DT, {"ho_ten": ["like", "%%%s%%" % tag]}), 0)
	la("không gửi email, không tạo tài khoản", (len(gui), [frappe.db.get_value(hs_m.DT, h, "nguoi_dung") for h in hs]), (0, [None, None]))
	ds = {d["ho_so"]: d for d in tv.danh_sach_nv({tv.VAI_PNS}, chi_hs=hs, chi_nv=nv)["dong"]}
	la("ô Nhân viên", [(ds[h]["nhom"], ds[h]["chu"]) for h in hs], [("thu_viec", "Thử việc iPOS"), ("chinh_thuc", "Chính thức")])
	dung("có người phụ trách", "Phòng Nhân sự" in ds[hs[0]]["phu"])
	v = tv.viec_tv_ipos(chi_hs=hs)
	la("Phòng Nhân sự có đúng một việc theo dõi", [x["ma"] for x in v], [hs[0]])
	from vagabond import onboard as ob
	# v787 (Codex #737): công tắc Phòng Nhân sự duyệt trên app tắt thì tài khoản chỉ xem, không ghi nhận.
	with patch.object(tv, "_vai", return_value={tv.VAI_PNS}), patch.object(ob, "pns_lam_tren_app", return_value=False):
		dung("chỉ xem: màn không cho ghi nhận", not tv.danh_sach_nv({tv.VAI_PNS}, chi_hs=hs, chi_nv=nv)["ghi_nhan_tv"])
		try:
			tv.ghi_nhan_tv(hs[0], "chinh_thuc", str(frappe.utils.getdate()))
			dung("chỉ xem: Phòng Nhân sự không ghi nhận được", False)
		except frappe.PermissionError:
			frappe.clear_messages()
	la("chỉ xem: hồ sơ giữ nguyên", frappe.db.get_value(hs_m.DT, hs[0], "tv_ipos"), ch.TV_DANG)
	with patch.object(tv, "_vai", return_value={tv.VAI_PNS}), patch.object(frappe, "sendmail", side_effect=lambda *a, **k: gui.append(1)), \
			patch.object(ob, "pns_lam_tren_app", return_value=True):
		ngay = str(frappe.utils.getdate())
		tv.ghi_nhan_tv(hs[0], "chinh_thuc", ngay)
		la("ghi nhận xong là Chính thức", (str(frappe.db.get_value("Employee", nv[0], "final_confirmation_date")), frappe.db.get_value(hs_m.DT, hs[0], "tv_ipos")),
			(ngay, "Chính thức"))
		try:
			tv.ghi_nhan_tv(hs[1], "chinh_thuc", ngay)
			dung("người đã chính thức phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
	la("vẫn không gửi email", len(gui), 0)
	la("hết việc theo dõi", tv.viec_tv_ipos(chi_hs=hs), [])
	with patch.object(tv, "_vai", return_value=set()):
		try:
			tv.ghi_nhan_tv(hs[0], "nghi", ngay)
			dung("người không có quyền phải bị chặn", False)
		except frappe.PermissionError:
			frappe.clear_messages()


def _cd_ca(ip):
	cd = cc.lay_cai_dat({})
	cd.update({"chup_anh": 0, "chi_thiet_bi": 1, "kiem": "wifi",
		"diem": [{"ma": "d-kt", "ten": "Điểm Kiểm Thử", "ip": [ip], "vi_do": None, "kinh_do": None, "ban_kinh": 100, "hoat_dong": 1, "phu_trach": ""}],
		"ca": [{"ma": "sang-kt", "ten": "Sáng Kiểm Thử", "vao": "06:00", "ra": "14:30", "nghi_giua": 30, "cho_muon": 5, "cho_som": 0, "can_ra": 1,
			"he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1},
			{"ma": "toi-kt", "ten": "Tối Kiểm Thử", "vao": "14:30", "ra": "21:00", "nghi_giua": 0, "cho_muon": 0, "cho_som": 0, "can_ra": 1,
			"he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1}]})
	return cd


@ca("v703 chấm công trên ERPNext thật: xếp lịch Nháp rồi gửi; vào muộn 10 phút; hai ca nối tiếp tự vào ca sau; bấm lặp không ghi thêm; ngoài lịch thành Ca phát sinh ghi nhận ngay (v823); Bảng công đếm đúng")
def _cham():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	nay = str(hn)
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: ip), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		a = cc._xep_them(nay, "sang-kt", nv[0], "d-kt")["ma"]
		b = cc._xep_them(nay, "toi-kt", nv[0], "d-kt")["ma"]
		for m in (a, b):
			nen._DA_TAO.append((cc.DT_LICH, m))
		try:
			cc._xep_them(nay, "sang-kt", nv[0], "d-kt")
			dung("trùng giờ phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		la("nháp", frappe.db.get_value(cc.DT_LICH, a, "trang_thai"), cc.NHAP)
		g = cc.gui_lich(nay, "d-kt", bp)
		dung("gửi lịch", g["so"] >= 2)
		la("đã gửi", (frappe.db.get_value(cc.DT_LICH, a, "trang_thai"), frappe.db.get_value(cc.DT_LICH, b, "trang_thai")), (cc.DA_GUI, cc.DA_GUI))
		tb = "a" * 8 + tag + "b" * 10
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 06:10:00" % nay)
		la("vào ca sáng", (r["loai"], r["lich_ca"], r["cho_xac_nhan"]), ("Vào ca", a, 0))
		la("máy đầu tự đăng ký", frappe.db.get_value(cc.DT_TB, {"nhan_vien": nv[0]}, "trang_thai"), "Đã duyệt")
		r2 = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 06:10:30" % nay)
		la("bấm lặp trong 60 giây", r2.get("lap"), 1)
		# v720 (Codex #658 HRQA04): biên nhận lặp có đủ loại, giờ của lượt vừa ghi và số giây phải đợi (bản cũ thiếu giờ, màn hiện "Vào ca lúc .").
		la("biên nhận lặp đọc từ lượt thật", (r2["loai"], r2["luc"], r2["cho_xac_nhan"], r2["cho_giay"]), ("Vào ca", "06:10", 0, 30))
		la("một lượt chấm", frappe.db.count(cc.DT_LUOT, {"nhan_vien": nv[0]}), 1)
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 21:05:00" % nay)
		la("ra ở ca tối, nối tiếp", (r["loai"], r["lich_ca"], r["noi_tiep"]), ("Ra ca", b, 1))
		va = frappe.db.get_value(cc.DT_LICH, a, ["vao_luc", "ra_luc"], as_dict=True)
		vb = frappe.db.get_value(cc.DT_LICH, b, ["vao_luc", "ra_luc"], as_dict=True)
		la("ca sáng đóng 14:30, ca tối tự vào 14:30", (str(va.ra_luc)[11:16], str(vb.vao_luc)[11:16], str(vb.ra_luc)[11:16]), ("14:30", "14:30", "21:05"))
		kq = cc.lam_bang_cong("hom_nay", chi_ma=[a, b], bay_gio="%s 22:00:00" % nay)
		la("bảng công hôm nay", sorted(x["k"] for x in kq["dong"]), ["di_muon", "dung_gio"])
		la("đếm đã vào", kq["dem"]["da_vao"], 2)
		# Ca phát sinh: ngày mai, không có lịch.
		mai = str(hn + datetime.timedelta(days=1))
		r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 09:00:00" % mai)
		ps = r["lich_ca"]
		nen._DA_TAO.append((cc.DT_LICH, ps))
		x = frappe.db.get_value(cc.DT_LICH, ps, ["phat_sinh", "trang_thai"], as_dict=True)
		# v823 (anh Việt 15/12/2026): Ca phát sinh ghi nhận ngay, không tạo đơn chờ duyệt.
		la("ca phát sinh ghi nhận ngay", (x.phat_sinh, x.trang_thai), (1, cc.DA_GUI))
		dung("không có yêu cầu duyệt ca phát sinh", not frappe.db.get_value(yc.DT, {"lich_ca": ps, "loai": "phat_sinh"}, "name"))
		# Máy khác, v1345 (01/01/2027): ghi giờ, chờ duyệt điện thoại; không ném (v913: ném là mất cả yêu cầu duyệt).
		may = lambda luc, ma="c" * 30: cc._cham(ho, dy, cd, ma, None, None, None, "Máy khác", bay_gio="%s %s" % (mai, luc))
		so_luot = frappe.db.count(cc.DT_LUOT, {"nhan_vien": nv[0]})
		# Máy khác mà sai mạng: lượt không ghi, yêu cầu duyệt máy vẫn được lưu, câu báo nói rõ chưa ghi.
		with patch.object(cc, "_ip", lambda: "198.51.100.77"):
			r = may("10:00:00")
		dung("sai mạng: không ghi, nói rõ", (r.get("ok"), r.get("cho_tb")) == (0, 1) and r["chu"].startswith(cc.CAU_DA_GUI_TB) and "Wifi" in r["chu"])
		la("sai mạng: không có lượt", frappe.db.count(cc.DT_LUOT, {"nhan_vien": nv[0]}), so_luot)
		la("thiết bị ghi Chờ duyệt", frappe.db.count(cc.DT_TB, {"nhan_vien": nv[0], "trang_thai": "Chờ duyệt"}), 1)
		r = may("10:02:00")
		la("đúng mạng: ghi giờ, chờ duyệt điện thoại", (r["ok"], r["loai"], r["cho_xac_nhan"], r["ly_do"]), (1, "Ra ca", 1, cc.LY_DO_TB))
		la("không gửi thêm yêu cầu duyệt máy", frappe.db.count(yc.DT, {"nhan_vien": nv[0], "loai": "thiet_bi"}), 1)
		# Từ chối máy: lượt đã bấm trên máy đó bị bỏ, hết đơn chờ của lượt.
		don = frappe.get_doc(yc.DT, frappe.db.get_value(yc.DT, {"nhan_vien": nv[0], "loai": "thiet_bi"}, "name"))
		don.ly_do_tu_choi = "không phải máy của người này"
		yc._khi_tu_choi(don)
		la("từ chối máy: bỏ giờ ra, hết chờ", tuple(frappe.db.get_value(cc.DT_LICH, ps, ["ra_luc", "cho_xac_nhan"])), (None, 0))
		la("đơn của lượt cũng từ chối, có lý do", frappe.get_all(yc.DT, filters={"nhan_vien": nv[0], "loai": "xac_nhan"}, fields=["trang_thai", "ly_do_tu_choi"]),
			[{"trang_thai": yc.TU_CHOI, "ly_do_tu_choi": "Điện thoại đã bấm bị từ chối: không phải máy của người này"}])
		try:
			may("10:04:00")
			dung("máy bị từ chối phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		# Mạng khác: chặn.
		with patch.object(cc, "_ip", lambda: "198.51.100.77"):
			try:
				cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 12:00:00" % mai)
				dung("ngoài mạng công ty phải bị chặn", False)
			except frappe.ValidationError:
				frappe.clear_messages()
			# v978: bật chờ duyệt thì lượt vẫn ghi; lý do trên lượt, trên đơn chờ duyệt và trên biên nhận là một câu.
			cd.update({"ngoai_vi_tri_cho_duyet": 1, "kiem": "wifi_dinh_vi"})
			r = cc._cham(ho, dy, cd, tb, None, None, None, "Máy thử", bay_gio="%s 12:05:00" % mai)
			cau = "không đúng Wifi công ty, điện thoại không lấy được định vị"
			la("lượt ghi, chờ xác nhận, biên nhận có lý do", (r["ok"], r["cho_xac_nhan"], r["ly_do"]), (1, 1, cau))
			dc = frappe.get_all(yc.DT, filters={"nhan_vien": nv[0], "loai": "xac_nhan", "trang_thai": yc.CHO_DUYET}, fields=["ly_do", "luot_cham"])
			la("đơn chờ duyệt ghi đúng lý do", [x.ly_do for x in dc], ["Ra ca lúc 12:05: " + cau])
			la("lượt chấm ghi đúng lý do", frappe.db.get_value(cc.DT_LUOT, dc[0].luot_cham, "ly_do_xac_nhan"), cau)


@ca("v978 hệ thống tự duyệt trên ERPNext thật: mạng lạ thì đơn ở lại và hiện bằng chứng; Điểm làm khai thêm mạng thì duyệt đúng đơn đủ bằng chứng, giờ vào giữ nguyên, chạy lại không đổi gì; đơn đã từ chối, tháng khoá, máy bị từ chối, điện thoại dùng chung, không đồng ý, lượt quá cũ đều giữ nguyên")
def _tu_duyet_978():
	from vagabond import tu_duyet_cham as td
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag, 7)
	cd = _cd_ca("203.0.113.%d" % (int(tag[:2], 16) % 200 + 1))
	cd.update({"ngoai_vi_tri_cho_duyet": 1, "kiem": "wifi_dinh_vi"})
	# Tháng riêng của ca, xa mọi bản ghi thật: kỳ công khoá của ca không chạm kỳ thật.
	nay, bg = "2031-03-10", cc.luc("2031-03-11 08:05:00")
	mang_moi = "2001:db8::%s" % tag[:4]
	ho = [frappe._dict(frappe.db.get_value(hs_m.DT, x, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True)) for x in hs]
	du = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	tb = ["%s%s%d" % ("t" * 12, tag, i) for i in range(7)]
	tb[4] = tb[3]  # người 3 và người 4 chấm chung một điện thoại
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: mang_moi), \
			patch.object(cc, "_soat_diem_gan_day", lambda *a, **k: []), \
			patch.object(yc, "_pham_vi_duyet", lambda: ((True, set(), set()), True)), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		lich = [cc._xep_them(nay, "sang-kt", x, "d-kt")["ma"] for x in nv]
		for m in lich:
			nen._DA_TAO.append((cc.DT_LICH, m))
			frappe.db.set_value(cc.DT_LICH, m, "trang_thai", cc.DA_GUI)
		for i, h in enumerate(ho):
			dy = dict(du, vi_tri=0) if i == 5 else du
			# Người 5: đơn cũ, chấm trước v1101 lúc tắt đồng ý vẫn chấm được. Từ v1101 chặn, xem thu_lich_tu_chay_955.
			with patch.object(cc, "dong_y_tat", lambda *a: []):
				r = cc._cham(h, dy, cd, tb[i], None, None, None, "Máy thử", bay_gio="%s 06:0%d:00" % (nay, i))
			la("lượt %d ghi, chờ duyệt" % i, (r["ok"], r["cho_xac_nhan"]), (1, 1))
		don = [frappe.db.get_value(yc.DT, {"nhan_vien": x, "loai": "xac_nhan"}, "name") for x in nv]
		for m in don:
			nen._DA_TAO.append((yc.DT, m))

		def tt():
			return [frappe.db.get_value(yc.DT, m, "trang_thai") for m in don]
		la("mạng chưa khai: không duyệt đơn nào", (td.chay(don, bg), tt()), ([], [yc.CHO_DUYET] * 7))
		the = {x["ma"]: x for x in yc.lam_ds_duyet("cho", nay, nay, chi_ma=don)["dong"]}
		la("thẻ hiện bằng chứng", [x["chu"] for x in the[don[0]]["bang_chung"]], ["Wifi lạ", "Không định vị", "Đúng điện thoại"])
		dung("máy dùng chung có câu đỏ", "người khác" in the[don[3]].get("canh_bao", "") and "người khác" in the[don[4]].get("canh_bao", ""))
		dung("người tắt đồng ý được chỉ đường", "Xem lại lựa chọn" in the[don[5]]["goi_y"])
		# Người 1 đã bị quản lý từ chối; máy của người 2 bị từ chối sau lượt chấm; lượt của người 6 quá cũ.
		yc_1 = frappe.get_doc(yc.DT, don[1])
		yc._khi_tu_choi(yc_1)
		frappe.db.set_value(yc.DT, don[1], "trang_thai", yc.TU_CHOI)
		frappe.db.set_value(cc.DT_TB, {"nhan_vien": nv[2]}, "trang_thai", "Từ chối")
		luot_6 = frappe.db.get_value(yc.DT, don[6], "luot_cham")
		frappe.db.set_value(cc.DT_LUOT, luot_6, "luc", "2031-02-01 06:06:00")
		cd["diem"][0]["ip"].append(mang_moi)
		ky = frappe.get_doc({"doctype": cc.DT_KY, "thang": "2031-03", "khoa": 1})
		ky.flags.vgb_cc_ky = True
		ky.insert(ignore_permissions=True)
		nen._DA_TAO.append((cc.DT_KY, ky.name))
		la("tháng khoá kỳ: không duyệt", td.chay(don, bg), [])
		frappe.db.set_value(cc.DT_KY, ky.name, "khoa", 0)
		vao = frappe.db.get_value(cc.DT_LICH, lich[0], "vao_luc")
		la("chỉ duyệt đơn đủ bằng chứng", td.chay(don, bg), [don[0]])
		la("các đơn khác giữ nguyên", tt(), [yc.DA_DUYET, yc.TU_CHOI] + [yc.CHO_DUYET] * 5)
		d0 = frappe.get_doc(yc.DT, don[0])
		la("ghi rõ hệ thống duyệt vì sao, không mượn tên người", (d0.thong_tin, d0.nguoi_duyet_1, json.loads(d0.nhat_ky)[-1]["nguoi"]),
			("Hệ thống tự duyệt: đúng Wifi Điểm Kiểm Thử, đúng điện thoại đã đăng ký.", None, "Hệ thống"))
		la("lịch hết chờ, giờ vào giữ nguyên", tuple(frappe.db.get_value(cc.DT_LICH, lich[0], ["cho_xac_nhan", "vao_luc"])), (0, vao))
		la("lượt hết chờ", frappe.db.get_value(cc.DT_LUOT, d0.luot_cham, "cho_xac_nhan"), 0)
		la("đơn bị từ chối vẫn không có giờ vào", frappe.db.get_value(cc.DT_LICH, lich[1], "vao_luc"), None)
		la("chạy lại không đổi gì", (td.chay(don, bg), frappe.db.get_value(yc.DT, don[0], "ban_luu")), ([], d0.ban_luu))
		# Anh Việt chốt 23/12/2026: bắt buộc Wifi tiệm. Định vị đúng tiệm mà dùng 4G thì chờ duyệt, định vị vẫn được ghi.
		cd["kiem"] = "wifi"
		cd["diem"][0].update({"vi_do": 10.8, "kinh_do": 106.67})
		with patch.object(cc, "_ip", lambda: "2001:db8:ffff::1"):
			r = cc._cham(ho[0], du, cd, tb[0], 10.8001, 106.67, None, "Máy thử", bay_gio="%s 14:31:00" % nay)
		la("4G ở tiệm: ghi, chờ duyệt", (r["ok"], r["cho_xac_nhan"], r["ly_do"]), (1, 1, "không đúng Wifi công ty"))
		m4 = frappe.db.get_value(yc.DT, {"nhan_vien": nv[0], "loai": "xac_nhan", "trang_thai": yc.CHO_DUYET}, "name")
		nen._DA_TAO.append((yc.DT, m4))
		la("hệ thống không tự duyệt lượt 4G", td.chay([m4], bg), [])
		la("người duyệt thấy đứng đúng tiệm", [x["chu"] for x in yc.lam_ds_duyet("cho", nay, nay, chi_ma=[m4])["dong"][0]["bang_chung"]][:2], ["Wifi lạ", "Đúng vị trí"])
		dung("đơn đã duyệt hiện vì sao", yc.lam_ds_duyet("da_duyet", nay, nay, chi_ma=[don[0]])["dong"][0]["tu_duyet"].startswith("Hệ thống tự duyệt"))


@ca("v1345 điện thoại mới chờ duyệt: Vào ca vẫn giữ giờ bấm; duyệt điện thoại xong thì hệ thống tự duyệt lượt đó, giờ vào không đổi; chưa duyệt máy thì không tự duyệt; duyệt máy mà lượt còn sai mạng thì người xem")
def _giu_gio_1337():
	from vagabond import tu_duyet_cham as td
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag, 2)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	cd["ngoai_vi_tri_cho_duyet"] = 1
	nay, bg = "2031-04-10", cc.luc("2031-04-10 09:00:00")
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	ho = [frappe._dict(frappe.db.get_value(hs_m.DT, x, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True)) for x in hs]
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), \
			patch.object(td, "xep_chay") as xep:
		lich, don = [], []
		for i in range(2):
			t = frappe.get_doc({"doctype": cc.DT_TB, "nhan_vien": nv[i], "ho_ten": ho[i].ho_ten, "ma": cc.ma_thiet_bi("o%s%d" % (tag, i) * 4), "trang_thai": "Đã duyệt"})
			t.flags.vgb_cc_tb = True
			t.insert(ignore_permissions=True)
			nen._DA_TAO.append((cc.DT_TB, t.name))
			lich.append(cc._xep_them(nay, "sang-kt", nv[i], "d-kt")["ma"])
			nen._DA_TAO.append((cc.DT_LICH, lich[i]))
			frappe.db.set_value(cc.DT_LICH, lich[i], "trang_thai", cc.DA_GUI)
			with patch.object(cc, "_ip", lambda: ip if i == 0 else "198.51.100.77"):
				r = cc._cham(ho[i], dy, cd, "n%s%d" % (tag, i) * 4, None, None, None, "Máy mới", bay_gio="%s 05:36:00" % nay)
			la("máy mới: ghi Vào ca, chờ duyệt", (r["ok"], r["loai"], r["luc"], r["cho_xac_nhan"]), (1, "Vào ca", "05:36", 1))
			don.append(frappe.db.get_value(yc.DT, {"nhan_vien": nv[i], "loai": "xac_nhan"}, "name"))
			nen._DA_TAO.append((yc.DT, don[i]))
		la("chưa duyệt máy: không tự duyệt lượt", td.chay(don, bg), [])
		for i in range(2):
			yc._ap_dung(frappe.get_doc(yc.DT, frappe.db.get_value(yc.DT, {"nhan_vien": nv[i], "loai": "thiet_bi"}, "name")))
		la("duyệt máy thì xếp việc xét lại ngay", xep.call_count, 2)
		la("duyệt máy xong: chỉ tự duyệt lượt đúng Wifi", td.chay(don, bg), [don[0]])
		la("giờ vào giữ 05:36", [(str(v)[11:16], c) for v, c in (frappe.db.get_value(cc.DT_LICH, m, ["vao_luc", "cho_xac_nhan"]) for m in lich)], [("05:36", 0), ("05:36", 1)])


@ca("v703 yêu cầu và duyệt trên ERPNext thật: không tự duyệt; quản lý khác duyệt Xin đi muộn thì ca không tính muộn; Đổi ca qua người nhận và hai cấp thì đổi đúng người hai dòng lịch; Từ chối phải có lý do")
def _yeu_cau():
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag, 2)
	cd = _cd_ca("203.0.113.250")
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	mai = str(hn + datetime.timedelta(days=1))
	ql = "ql%s@example.com" % tag
	frappe.get_doc({"doctype": "User", "email": ql, "first_name": "Quản lý thử", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", ql))
	ho = [frappe._dict(frappe.db.get_value(hs_m.DT, x, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True)) for x in hs]
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), \
			patch.object(yc, "_pham_vi_duyet", lambda: ((True, set(), set()), True)):
		la1 = cc._xep_them(mai, "sang-kt", nv[0], "d-kt")["ma"]
		la2 = cc._xep_them(mai, "toi-kt", nv[1], "d-kt")["ma"]
		cc.gui_lich(mai, "d-kt", bp)
		bay = "%s 05:00:00" % str(hn)
		d = yc._gui(ho[0], "di_muon", {"lich_ca": la1, "so_phut": 15, "ly_do": "Khám bệnh"}, bay_gio=bay)
		nen._DA_TAO.append((yc.DT, d["ma"]))
		try:
			yc._gui(ho[0], "di_muon", {"lich_ca": la1, "so_phut": 30, "ly_do": "Lần hai"}, bay_gio=bay)
			dung("cùng ca cùng loại đang chờ phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		try:
			yc.xu_ly(d["ma"], "duyet")
			dung("không tự duyệt", False)
		except frappe.PermissionError:
			frappe.clear_messages()
		frappe.set_user(ql)
		r = yc.xu_ly(d["ma"], "duyet")
		la("một cấp xong", r["tt"], yc.DA_DUYET)
		r2 = yc.xu_ly(d["ma"], "duyet")
		la("bấm lại thấy đã xử lý", r2.get("da_xu_ly"), 1)
		la("phút xin đã duyệt", yc.da_duyet_cho_lich([la1]).get(la1), {"di_muon": 15})
		frappe.set_user(goc)
		d2 = yc._gui(ho[0], "doi_ca", {"lich_ca": la1, "nguoi_nhan": nv[1], "lich_ca_doi": la2, "ly_do": "Việc nhà"}, bay_gio=bay)
		nen._DA_TAO.append((yc.DT, d2["ma"]))
		la("chờ người nhận", d2["tt"], yc.CHO_NHAN)
		with patch.object(cc, "toi", lambda: ho[1]):
			r = yc.xu_ly(d2["ma"], "dong_y_nhan")
		la("người nhận đồng ý", r["tt"], yc.CHO_DUYET)
		frappe.set_user(ql)
		try:
			yc.xu_ly(d2["ma"], "tu_choi", "")
			dung("từ chối không lý do phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		la("cấp 1", yc.xu_ly(d2["ma"], "duyet")["tt"], yc.CHO_CAP_2)
		la("cấp 2", yc.xu_ly(d2["ma"], "duyet")["tt"], yc.DA_DUYET)
		la("đổi người hai dòng", (frappe.db.get_value(cc.DT_LICH, la1, "nhan_vien"), frappe.db.get_value(cc.DT_LICH, la2, "nhan_vien")), (nv[1], nv[0]))
		frappe.set_user(goc)
		ds = yc.lam_ds_duyet("cho", chi_ma=[d["ma"], d2["ma"]])
		la("danh sách duyệt chỉ có yêu cầu của ca", sorted(x["ma"] for x in ds["dong"]), sorted([d["ma"], d2["ma"]]))


@ca("v706 Bộ phận trên ERPNext thật: thêm bộ phận (đuôi công ty tự gắn), thêm người thì Employee và hồ sơ đổi theo; đổi tên thì người đi theo tên mới; còn người không ngừng dùng được; bỏ người rồi ngừng dùng")
def _bo_phan_706():
	from vagabond import bo_phan_ns as bpn
	tag = uuid.uuid4().hex[:6]
	hs, nv, _bp, _t, _d = _chuyen(tag)
	k = ["E:" + nv[0]]
	ten = "Kiểm Thử BP %s" % tag
	kq = bpn._luu_khoa(None, ten, k, 1, k)
	ma = kq["ma"]
	dung("mã có tên và đuôi công ty", ma.startswith(ten + " - "))
	la("Employee và hồ sơ đổi theo", (frappe.db.get_value("Employee", nv[0], "department"), frappe.db.get_value(hs_m.DT, hs[0], "bo_phan")), (ma, ma))
	la("đếm người", [b["so_nguoi"] for b in kq["bo_phan"] if b["ma"] == ma], [1])
	try:
		bpn._luu_khoa(None, ten.lower(), [], 1, k)
		dung("trùng tên phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	moi = "Kiểm Thử Đổi %s" % tag
	# Codex #640: Cài đặt chấm công của CA (giả, trong bộ nhớ), không đọc hay ghi cài đặt thật của site.
	cd_ca = {"tho": {"bo_phan": {ma: {"phu_trach": ["ql@example.com"], "toi_da": 1}}, "ca": [{"ma": "c-kt", "bo_phan": [ma]}],
		"quyen": {"q@example.com": {"duyet": 1, "bo_phan": [ma]}}}}
	with patch.object(cc, "_cd_tho", lambda: cd_ca["tho"]), \
			patch.object(cc, "_ghi_cd", lambda cu, m: cd_ca.update(tho=m)):
		kq = bpn._luu_khoa(ma, moi, k, 1, k)
	ma2 = kq["ma"]
	dung("đổi tên", ma2.startswith(moi + " - ") and not frappe.db.exists("Department", ma))
	la("người đi theo tên mới", frappe.db.get_value("Employee", nv[0], "department"), ma2)
	la("Codex #640: tên bộ phận trên hồ sơ đổi theo", frappe.db.get_value(hs_m.DT, hs[0], "ten_bo_phan"), moi)
	t = cd_ca["tho"]
	la("Codex #640: cài đặt chấm công theo mã mới", (list(t["bo_phan"]), t["ca"][0]["bo_phan"], t["quyen"]["q@example.com"]["bo_phan"]), ([ma2], [ma2], [ma2]))
	try:
		bpn._luu_khoa(ma2, moi, k, 0, k)
		dung("còn người mà ngừng dùng phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	kq = bpn._luu_khoa(ma2, moi, [], 0, k)
	la("bỏ người rồi ngừng dùng", (kq["bo"], frappe.db.get_value("Employee", nv[0], "department"), frappe.db.get_value("Department", ma2, "disabled")), (1, None, 1))


@ca("v1363 đăng ký ca trùng giờ trên ERPNext thật: gửi được cả hai; Nhận hết không chọn thay; Nhận một thì ca kia hết chờ mà không mất, gửi lại đăng ký không bị chặn; không nhận được cả hai; bỏ ca đã nhận thì ca kia hiện lại")
def _dang_ky_trung_1363():
	hs, nv, bp, _t, _d = _chuyen(uuid.uuid4().hex[:6])
	cd = _cd_ca("203.0.113.9")
	cd["dang_ky_truoc_ngay"] = 1
	cd["ca"][1]["vao"] = "14:00"
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "ten_bo_phan", "loai_nv"], as_dict=True))
	tuan = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate()) + datetime.timedelta(days=7))
	n1, n2 = str(tuan + datetime.timedelta(days=1)), str(tuan + datetime.timedelta(days=2))
	hai = [{"ngay": n1, "k": "sang-kt|d-kt"}, {"ngay": n1, "k": "toi-kt|d-kt"}]
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ho), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		def tt():
			ds = frappe.get_all(cc.DT_LICH, filters={"nhan_vien": nv[0]}, fields=["name", "ngay", "ca", "trang_thai"], order_by="ngay asc, ca asc")
			nen._DA_TAO.extend((cc.DT_LICH, r.name) for r in ds if (cc.DT_LICH, r.name) not in nen._DA_TAO)
			return {(str(r.ngay), r.ca): r for r in ds}

		def man():
			return [(r["ngay"], r["ca"], r["trang_thai"], r.get("trung_dk", [])) for r in cc.xep_lich_xem(str(tuan), "d-kt", bp)["dong"]]
		la("gửi cả hai ca trùng giờ và một ca ngày khác", cc.dang_ky_gui(str(tuan), json.dumps(hai + [{"ngay": n2, "k": "sang-kt|d-kt"}]))["them"], 3)
		ma = {k: r.name for k, r in tt().items()}
		la("quản lý thấy cả hai kèm lời nhắc", man(), [(n1, "sang-kt", cc.DANG_KY, ["Tối Kiểm Thử 14:00 - 21:00"]), (n1, "toi-kt", cc.DANG_KY, ["Sáng Kiểm Thử 06:00 - 14:30"]), (n2, "sang-kt", cc.DANG_KY, [])])
		la("Nhận hết chỉ nhận ca không trùng", cc.xep_nhan_het(str(tuan), "d-kt", bp), {"da": 1, "bo": 0, "chon": 2})
		la("hai ca trùng còn nguyên", [tt()[(n1, c)].trang_thai for c in ("sang-kt", "toi-kt")], [cc.DANG_KY] * 2)
		cc.xep_nhan(ma[(n1, "toi-kt")])
		la("nhận một: ca kia hết chờ nhưng chưa xoá", (man()[0][:3], len(man()), tt()[(n1, "sang-kt")].trang_thai), ((n1, "toi-kt", cc.NHAP), 2, cc.DANG_KY))
		la("màn nhân viên biết đã hết chờ", [(x["k"], x["het_cho"]) for x in cc.dang_ky_xem(str(tuan))["da_dk"]], [("sang-kt|d-kt", 1)])
		try:
			cc.xep_nhan(ma[(n1, "sang-kt")])
			dung("nhận cả hai ca trùng giờ phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		n3 = str(tuan + datetime.timedelta(days=3))
		r = cc.dang_ky_gui(str(tuan), json.dumps([hai[0], {"ngay": n3, "k": "toi-kt|d-kt"}]))
		la("màn cũ gửi kèm ca hết chờ: không chặn, không mất, chỉ đếm ca còn chờ", (r, (n1, "sang-kt") in tt()), ({"them": 1, "xoa": 0, "so": 1}, True))
		cc.xep_bo(ma[(n1, "toi-kt")])
		la("bỏ ca đã nhận: ca kia hiện lại", man()[0], (n1, "sang-kt", cc.DANG_KY, []))


@ca("v706 đăng ký ca trên ERPNext thật: nhân viên đăng ký hai ca tuần sau (chưa là lịch, chưa chấm được); trùng giờ bị chặn; quản lý Nhận thì thành Nháp, Gửi lịch thành Đã gửi; đăng ký không chặn quản lý xếp người khác giờ")
def _dang_ky_706():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	cd = _cd_ca("203.0.113.9")
	cd["dang_ky_truoc_ngay"] = 1
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "ten_bo_phan", "loai_nv"], as_dict=True))
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	tuan = cc.dau_tuan(hn + datetime.timedelta(days=7))
	n1, n2 = str(tuan + datetime.timedelta(days=1)), str(tuan + datetime.timedelta(days=2))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		r = cc.dang_ky_gui(str(tuan), json.dumps([{"ngay": n1, "k": "sang-kt|d-kt"}, {"ngay": n2, "k": "toi-kt|d-kt"}]))
		la("đăng ký hai ca", (r["them"], r["so"]), (2, 2))
		dk = frappe.get_all(cc.DT_LICH, filters={"nhan_vien": nv[0]}, fields=["name", "ngay", "ca", "trang_thai"], order_by="ngay asc")
		for x in dk:
			nen._DA_TAO.append((cc.DT_LICH, x.name))
		la("là Đăng ký", [(str(x.ngay), x.ca, x.trang_thai) for x in dk], [(n1, "sang-kt", cc.DANG_KY), (n2, "toi-kt", cc.DANG_KY)])
		la("Lịch làm việc chưa thấy", cc.lich_toi(str(tuan), str(tuan + datetime.timedelta(days=6)))["dong"], [])
		try:
			cc.dang_ky_gui(str(tuan), json.dumps([{"ngay": n1, "k": "sang-kt|d-kt"}, {"ngay": n1, "k": "toi-kt|d-kt"}, {"ngay": n1, "k": "sang-kt|d-kt"}]))
		except frappe.ValidationError:
			frappe.clear_messages()
		la("ca sáng và tối nối nhau không trùng: gửi lại thay đúng", sorted((str(x.ngay), x.ca) for x in frappe.get_all(cc.DT_LICH,
			filters={"nhan_vien": nv[0], "trang_thai": cc.DANG_KY}, fields=["ngay", "ca"])), [(n1, "sang-kt"), (n1, "toi-kt")])
		for x in frappe.get_all(cc.DT_LICH, filters={"nhan_vien": nv[0]}, pluck="name"):
			nen._DA_TAO.append((cc.DT_LICH, x))
		x = cc._xep_them(n1, "sang-kt", nv[0], "d-kt")
		nen._DA_TAO.append((cc.DT_LICH, x["ma"]))
		dung("quản lý xếp được dù đã có đăng ký cùng giờ", bool(x["ma"]))
		frappe.delete_doc(cc.DT_LICH, x["ma"], ignore_permissions=True, force=True)
		dk1 = frappe.db.get_value(cc.DT_LICH, {"nhan_vien": nv[0], "ca": "sang-kt", "trang_thai": cc.DANG_KY}, "name")
		cc.xep_nhan(dk1)
		la("nhận thành Nháp", frappe.db.get_value(cc.DT_LICH, dk1, "trang_thai"), cc.NHAP)
		try:
			cc.xep_nhan(dk1)
			dung("nhận lần hai phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		g = cc.gui_lich(str(tuan), "d-kt", bp)
		dung("gửi lịch", g["so"] >= 1)
		la("Đã gửi; đăng ký còn lại giữ nguyên", (frappe.db.get_value(cc.DT_LICH, dk1, "trang_thai"),
			frappe.db.count(cc.DT_LICH, {"nhan_vien": nv[0], "trang_thai": cc.DANG_KY})), (cc.DA_GUI, 1))
		try:
			cc.dang_ky_gui(str(cc.dau_tuan(hn)), json.dumps([{"ngay": str(hn), "k": "sang-kt|d-kt"}]))
			dung("hôm nay đã qua hạn (trước 1 ngày) phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		# Codex #640: đăng ký có sẵn trên ngày nay đã qua hạn, màn gửi kèm (đang khoá) cùng một ca còn hạn:
		# máy chủ giữ ca qua hạn, nhận ca mới, không từ chối cả lượt.
		t0 = cc.dau_tuan(hn)
		hom_nay_dk = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": str(hn), "nhan_vien": nv[0], "ho_ten": ho.ho_ten, "bo_phan": bp,
			"diem": "d-kt", "ca": "sang-kt", "ten_ca": "Sáng Kiểm Thử", "gio_vao": "06:00", "gio_ra": "14:30", "trang_thai": cc.DANG_KY, "ban_luu": 0})
		hom_nay_dk.flags.vgb_cc = True
		hom_nay_dk.insert(ignore_permissions=True)
		nen._DA_TAO.append((cc.DT_LICH, hom_nay_dk.name))
		con_han = [str(t0 + datetime.timedelta(days=i)) for i in range(7) if t0 + datetime.timedelta(days=i) > hn + datetime.timedelta(days=1)]
		if con_han:
			r = cc.dang_ky_gui(str(t0), json.dumps([{"ngay": str(hn), "k": "sang-kt|d-kt"}, {"ngay": con_han[0], "k": "toi-kt|d-kt"}]))
			for x in frappe.get_all(cc.DT_LICH, filters={"nhan_vien": nv[0], "trang_thai": cc.DANG_KY}, pluck="name"):
				nen._DA_TAO.append((cc.DT_LICH, x))
			la("Codex #640: giữ ca qua hạn, thêm ca còn hạn", (r["them"], frappe.db.exists(cc.DT_LICH, hom_nay_dk.name) is not None,
				frappe.db.count(cc.DT_LICH, {"nhan_vien": nv[0], "trang_thai": cc.DANG_KY, "ngay": con_han[0], "ca": "toi-kt"})), (1, True, 1))
