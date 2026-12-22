# -*- coding: utf-8 -*-
"""v943: ca TÍCH HỢP cho Bổ sung hồ sơ trong 30 ngày (anh Việt 22/12/2026).

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được, trên ERPNext thật:
  1. Lưu cài đặt có ghi mốc chuyển mức vào tabSingles và giữ mốc qua lần lưu sau không;
  2. nhân viên đã duyệt có tự bổ sung được từng mục bằng phiên của mình (chứng chỉ nhiều dòng, tệp, email)
     mà ô đã duyệt giữ nguyên không;
  3. lời nhắc trên Chấm công giảm dần rồi hết khi đủ;
  4. thay tệp tải nhầm sau duyệt, quyền Cho tải lại của Kế toán, tệp cũ có bị xoá khỏi hệ không;
  5. tin báo Kế toán có đúng người quá hạn, đúng link, và tắt khi nghỉ việc hay đủ hồ sơ không.

Dữ liệu giả: Cài đặt nhân sự RIÊNG của ca, số di động, bộ phận, tệp của ca; Việc cần làm nhận đúng hồ sơ của ca (chi_ma). Tệp trên đĩa
xoá ở cuối ca.
"""

import json

import frappe

from vagabond import ho_so_nhan_su as hs
from vagabond import moi_nhan_vien as mnv
from vagabond import onboard as ob
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ho_so_nhan_su_701 import _anh, _xoa_tep_cua
from vagabond.khung.kiem_that.thu_moi_nv_so_917 import _bi_chan, _bo_phan, _moi, _so_trong


def _muc(**k):
	ra = {m[0]: "khong" for m in hs.MUC}
	ra.update(ngay_sinh="bb", **k)
	return json.dumps(ra)


@ca("v943 mốc 30 ngày trên tabSingles thật: lưu lần đầu ghi hôm nay; lưu lại giữ mốc cũ; đổi mức khác thì xoá mốc")
def _moc():
	hn = str(frappe.utils.nowdate())
	ob.cai_dat_luu(json.dumps({"muc_ho_so": _muc(syll="han")}))
	la("ghi hôm nay", hs._cd()["moc_han"], {"syll": hn})
	cu = str(frappe.utils.add_days(hn, -10))
	frappe.db.sql("update `tabSingles` set value = %s where doctype = %s and field = 'muc_han_tu'", (json.dumps({"syll": cu}), ob.DT_CD))
	ob.cai_dat_luu(json.dumps({"muc_ho_so": _muc(syll="han", chung_chi="han")}))
	la("giữ mốc cũ, mục mới hôm nay", hs._cd()["moc_han"], {"syll": cu, "chung_chi": hn})
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	la("lưu nhóm khác không đụng mốc", hs._cd()["moc_han"], {"syll": cu, "chung_chi": hn})
	ob.cai_dat_luu(json.dumps({"muc_ho_so": _muc()}))
	la("rời mức thì hết mốc", hs._cd()["moc_han"], {})


@ca("v943 nhân viên đã duyệt tự bổ sung trên ERPNext thật: chứng chỉ hai dòng, sơ yếu lý lịch, email; ô đã duyệt giữ nguyên; "
	"lời nhắc Chấm công giảm dần rồi hết")
def _bo_sung():
	goc = frappe.session.user
	so9 = _so_trong()
	tk = mnv.email_ao("0" + so9)
	hn = frappe.utils.nowdate()
	ob.cai_dat_luu(json.dumps({"muc_ho_so": _muc(syll="han", chung_chi="han")}))
	ma = _moi("0" + so9)["k"]
	bp = _bo_phan("KT943 Quầy")

	def nhac():
		n = hs.nhac_cham_cong(ma)
		return n and n["so"]
	try:
		frappe.set_user(tk)
		k = hs.cua_toi()
		k = hs.dong_y(ma, k["ban_luu"])
		k = hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-14"}), k["ban_luu"])
		k = hs.luu_cong_viec(ma, json.dumps({"ho_ten": "Kiểm Thử Ba Mươi", "bo_phan": bp, "ngay_bat_dau": str(hn), "loai_nv": mnv.LOAI_NV[0]}), k["ban_luu"])
		la("thiếu mục 30 ngày không chặn Gửi duyệt", k["thieu"], [])
		k = hs.gui(ma, k["ban_luu"])
		la("đã gửi", k["trang_thai"], hs.CHO_DUYET)
		la("chờ duyệt vẫn nhắc ba mục", (nhac(), hs.nhac_cham_cong(ma)["cho_duyet"]), (3, 1))
		# Duyệt: ca này chỉ cần trạng thái, chuỗi tạo Nhân viên đã có ca v701.
		frappe.db.set_value(hs.DT, ma, "trang_thai", hs.DA_DUYET, update_modified=False)
		k = hs.cua_toi()
		la("mở bổ sung", (k["bo_sung"], k["cong_viec"]["sua"], k["cong_viec"]["sua_email"]), (1, 0, 1))
		la("hạn 30 ngày từ ngày vào làm", (k["nhac"]["han"], k["nhac"]["con"]), (str(frappe.utils.add_days(hn, 30)), 30))
		viec = [x for x in hs.viec(tk, set(frappe.get_roles(tk)), chi_ma=[ma]) if x["nhom"] == "Hồ sơ của bạn còn thiếu"]
		la("Việc cần làm của chính người đó", len(viec), 1)
		_bi_chan("phần đã đủ", lambda: hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "1999-01-01"}), k["ban_luu"]))
		k = hs.luu_phan(ma, "hoc_van", json.dumps({"chung_chi": [{"ten": "An toàn thực phẩm"}]}), k["ban_luu"])
		la("có dòng chưa có tệp: vẫn nhắc", nhac(), 3)
		k = hs._tai(ma, "chung_chi_1", _anh(500, 400), k["ban_luu"])
		la("có tệp: bớt một", nhac(), 2)
		# Tệp đã có từ lúc duyệt (không phải vừa tự tải, xem ca thay tệp) thì không tải đè được.
		t = json.loads(frappe.db.get_value(hs.DT, ma, "tep"))
		t["chung_chi_1"].pop("sau_duyet")
		frappe.db.set_value(hs.DT, ma, "tep", json.dumps(t), update_modified=False)
		_bi_chan("tải đè tệp đã có", lambda: hs._tai(ma, "chung_chi_1", _anh(300, 300), k["ban_luu"]))
		k = hs.luu_phan(ma, "hoc_van", json.dumps({"chung_chi": [{"id": 1, "ten": "Đổi tên"}, {"id": 2, "ten": "Pha chế"}]}), k["ban_luu"])
		la("dòng có tệp giữ nguyên, thêm được dòng hai", [x["ten"] for x in k["ho_so"]["chung_chi"]], ["An toàn thực phẩm", "Pha chế"])
		k = hs._tai(ma, "chung_chi_2", _anh(500, 400), k["ban_luu"])
		k = hs._tai(ma, "syll", _anh(500, 400), k["ban_luu"])
		la("còn email", hs.nhac_cua(frappe.get_doc(hs.DT, ma))["thieu"], ["Công việc ở tiệm: email"])
		_bi_chan("email sai", lambda: hs.luu_cong_viec(ma, json.dumps({"email": "sai@"}), k["ban_luu"]))
		k = hs.luu_cong_viec(ma, json.dumps({"email": "kt943%s@example.com" % so9, "bo_phan": "", "ho_ten": "Tên Khác"}), k["ban_luu"])
		la("email đã ghi, ô khác giữ nguyên", frappe.db.get_value(hs.DT, ma, ["email", "bo_phan", "ho_ten"]),
			("kt943%s@example.com" % so9, bp, "Kiểm Thử Ba Mươi"))
		la("đủ thì hết nhắc", (nhac(), k["bo_sung"], k["nhac"]), (None, 0, None))
		_bi_chan("đủ rồi thì khoá", lambda: hs.luu_cong_viec(ma, json.dumps({"email": "khac@example.com"}), k["ban_luu"]))
		dung("Việc cần làm hết", not [x for x in hs.viec(tk, set(frappe.get_roles(tk)), chi_ma=[ma]) if x["nhom"] == "Hồ sơ của bạn còn thiếu"])
	finally:
		frappe.set_user(goc)
		_xoa_tep_cua(ma)


def _da_duyet(ten, vao, **muc):
	"""Hồ sơ mời bằng số đã duyệt, có Employee của ca, đủ mọi phần trừ mục mức 30 ngày. Trả (mã, tài khoản)."""
	so9 = _so_trong()
	tk = mnv.email_ao("0" + so9)
	ob.cai_dat_luu(json.dumps({"muc_ho_so": _muc(**muc)}))
	ma = _moi("0" + so9)["k"]
	frappe.set_user(tk)
	k = hs.dong_y(ma, hs.cua_toi()["ban_luu"])
	frappe.set_user("Administrator")
	frappe.db.set_value(hs.DT, ma, {"ho_ten": ten, "ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "ngay_bat_dau": vao,
		"bo_phan": _bo_phan("KT943 Quầy"), "ten_bo_phan": "KT943 Quầy", "loai_nv": mnv.LOAI_NV[0], "email": "kt943%s@example.com" % so9,
		"trang_thai": hs.DA_DUYET}, update_modified=False)
	doc = frappe.get_doc(hs.DT, ma)
	nv = hs._tao_nhan_vien(doc)
	nen._DA_TAO.append(("Employee", nv))
	frappe.db.set_value(hs.DT, ma, "nhan_vien", nv, update_modified=False)
	la("đã đồng ý", k["da_dong_y"], 1)
	return ma, tk


@ca("v943 thay tệp tải nhầm sau khi duyệt trên ERPNext thật: tự thay trong 24 giờ, quá giờ thì khoá; Kế toán cho tải lại đúng một tệp, "
	"nhân viên thay xong thì khoá lại; tệp cũ bị xoá")
def _thay_tep():
	goc = frappe.session.user
	ma = None
	try:
		ma, tk = _da_duyet("Kiểm Thử Thay Tệp", str(frappe.utils.nowdate()), syll="han", kham_sk="han")

		def tep():
			return json.loads(frappe.db.get_value(hs.DT, ma, "tep") or "{}")

		def lui(khe, gio):
			t = tep()
			t[khe]["luc"] = str(frappe.utils.add_to_date(frappe.utils.now_datetime(), hours=-gio))[:16]
			frappe.db.set_value(hs.DT, ma, "tep", json.dumps(t), update_modified=False)
		frappe.set_user(tk)
		k = hs._tai(ma, "syll", _anh(500, 400), hs.cua_toi()["ban_luu"])
		k = hs._tai(ma, "kham_sk", _anh(500, 400), k["ban_luu"])
		la("đủ hồ sơ, vẫn tự thay được tệp vừa tải", (k["nhac"], k["bo_sung"], k["ho_so"]["tep"]["syll"]["thay"]), (None, 0, 1))
		f1 = tep()["syll"]["file"]
		k = hs._tai(ma, "syll", _anh(420, 300), k["ban_luu"])
		f2 = tep()["syll"]["file"]
		dung("tệp mới thay tệp cũ, tệp cũ đã xoá", f1 != f2 and not frappe.db.exists("File", f1) and frappe.db.exists("File", f2))
		lui("syll", 25)
		lui("kham_sk", 25)
		la("quá 24 giờ", hs.cua_toi()["ho_so"]["tep"]["syll"]["thay"], 0)
		_bi_chan("tự thay quá 24 giờ", lambda: hs._tai(ma, "syll", _anh(300, 300), k["ban_luu"]))
		_bi_chan("nhân viên tự mở lại", lambda: hs.mo_lai_tep(ma, "syll", "tự mở", 1, k["ban_luu"]), frappe.PermissionError)
		frappe.set_user("Administrator")
		_bi_chan("không ghi lý do", lambda: hs.mo_lai_tep(ma, "syll", " ", 1, k["ban_luu"]))
		_bi_chan("mục chưa có tệp", lambda: hs.mo_lai_tep(ma, "bang_thpt", "thử", 1, k["ban_luu"]))
		k = hs.mo_lai_tep(ma, "syll", "Ảnh mờ, không đọc được", 1, k["ban_luu"])
		la("bản lưu cũ thì trả bản mới, không ghi", hs.mo_lai_tep(ma, "kham_sk", "thử lại", 1, k["ban_luu"] - 1).get("xung_dot"), 1)
		dung("tệp cũ còn tới khi có tệp mới", frappe.db.exists("File", f2))
		n = hs.nhac_cham_cong(ma)
		la("nhắc trên Chấm công, không doạ", (n["so"], n["cau"], n["canh_bao"]), (1, "Còn thiếu: Học vấn và giấy tờ (tải lại sơ yếu lý lịch)", ""))
		frappe.set_user(tk)
		k = hs.cua_toi()
		la("nhân viên thấy lý do", (k["bo_sung"], k["ho_so"]["tep"]["syll"]["mo_lai"], k["ho_so"]["tep"]["kham_sk"]["thay"]), (1, "Ảnh mờ, không đọc được", 0))
		_bi_chan("tệp khác vẫn khoá", lambda: hs._tai(ma, "kham_sk", _anh(300, 300), k["ban_luu"]))
		k = hs._tai(ma, "syll", _anh(640, 480), k["ban_luu"])
		la("thay xong hết nhắc", (k["nhac"], k["ho_so"]["tep"]["syll"]["mo_lai"]), (None, ""))
		dung("tệp cũ đã xoá", not frappe.db.exists("File", f2))
		dung("nhật ký ghi Thay", k["nhat_ky"][0]["viec"].startswith("Thay "))
		frappe.set_user("Administrator")
		k = hs.mo_lai_tep(ma, "kham_sk", "Bấm nhầm", 1, k["ban_luu"])
		k = hs.mo_lai_tep(ma, "kham_sk", None, 0, k["ban_luu"])
		la("Giữ tệp này: hết nhắc", (k["nhac"], tep()["kham_sk"].get("mo_lai")), (None, None))
	finally:
		frappe.set_user(goc)
		if ma:
			_xoa_tep_cua(ma)


@ca("v943 báo Kế toán nhân viên quá hạn trên ERPNext thật: Việc cần làm, tin Zalo đúng tập, màn Việc được nhắc; nghỉ việc, chờ duyệt, đủ hồ sơ thì thôi")
def _qua_han():
	from unittest.mock import patch
	from vagabond import ho_so_qua_han as qh
	from vagabond import kenh_zalo, nhac_viec
	goc = frappe.session.user
	try:
		hn = frappe.utils.nowdate()
		vao = str(frappe.utils.add_days(hn, -31))
		ma, tk = _da_duyet("Kiểm Thử Quá Hạn", vao, syll="han")
		frappe.db.sql("update `tabSingles` set value = %s where doctype = %s and field = 'muc_han_tu'", (json.dumps({"syll": vao}), ob.DT_CD))

		def ds():
			return [(r.name, n["con"]) for r, n in qh.danh_sach([ma])]

		def viec(vai):
			return [x for x in hs.viec("kt943-ke-toan@example.com", vai, chi_ma=[ma]) if x["nhom"] == qh.NHOM]
		la("vừa mời hôm nay: chưa quá hạn", ds(), [])
		frappe.db.set_value(hs.DT, ma, "creation", vao, update_modified=False)
		la("quá hạn 1 ngày", ds(), [(ma, -1)])
		v = viec({"Accounts Manager"})
		la("Kế toán có một dòng, mở đúng hồ sơ", [(x["ma"], x["tt"], x["mo"]) for x in v], [(ma, "qua_han", "ho_so")])
		la("người không phải Kế toán không thấy", viec({"Employee"}), [])
		tin = []
		with patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: tin.append(k)):
			la("báo một người", qh.bao_ke_toan([ma]), {"bao": 1})
		la("tin đúng tập, đúng mã", (len(tin), tin[0]["nguon"], tin[0]["ma_tin"], tin[0]["kiem"]), (1, ma, "ns_ho_so_qua_han", "ho_so_qua_han"))
		dung("link mở đúng hồ sơ", tin[0]["link"].endswith("/viec-duoc-nhac?loai=hs&ds=" + ma))
		dung("không có số điện thoại", tk.split("@")[0] not in tin[0]["noi_dung"])
		la("kiểm lại lúc gửi", (qh.con_qua_han(ma), qh.soan_lai(ma)), (True, tin[0]["noi_dung"]))
		t = nhac_viec.tap("hs", ma)
		la("màn Việc được nhắc", [(x["ma"], x["mau"], x["mo"]) for x in t["dong"]], [(ma, "r", "hs")])
		frappe.set_user("Guest")
		la("người ngoài mở link không thấy gì", (nhac_viec.tap("hs", ma)["dong"], nhac_viec.tap("hs", ma)["an"]), ([], 1))
		frappe.set_user("Administrator")
		frappe.db.set_value(hs.DT, ma, "trang_thai", hs.CHO_DUYET, update_modified=False)
		la("chờ duyệt không tính", ds(), [])
		frappe.db.set_value(hs.DT, ma, "trang_thai", hs.DA_DUYET, update_modified=False)
		nv = frappe.db.get_value(hs.DT, ma, "nhan_vien")
		frappe.db.set_value("Employee", nv, "status", "Left", update_modified=False)
		la("nghỉ việc không tính", ds(), [])
		frappe.db.set_value("Employee", nv, "status", "Active", update_modified=False)
		frappe.db.set_value(hs.DT, ma, "tep", json.dumps({"syll": {"ten": "a.jpg"}}), update_modified=False)
		la("bổ sung đủ thì hết", (ds(), viec({"Accounts Manager"}), qh.con_qua_han(ma), qh.soan_lai(ma)), ([], [], False, None))
	finally:
		frappe.set_user(goc)


# #793 P0 (loại 15): mọi ca của tệp này đọc, ghi Cài đặt nhân sự RIÊNG của ca, không chạm dòng thật.
nen.cai_dat_rieng_cho_tep(__name__, ob.DT_CD)
