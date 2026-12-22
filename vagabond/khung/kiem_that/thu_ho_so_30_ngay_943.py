# -*- coding: utf-8 -*-
"""v943: ca TÍCH HỢP cho Bổ sung hồ sơ trong 30 ngày (anh Việt 22/12/2026).

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được, trên ERPNext thật:
  1. Lưu cài đặt có ghi mốc chuyển mức vào tabSingles và giữ mốc qua lần lưu sau không;
  2. nhân viên đã duyệt có tự bổ sung được từng mục bằng phiên của mình (chứng chỉ nhiều dòng, tệp, email)
     mà ô đã duyệt giữ nguyên không;
  3. lời nhắc trên Chấm công giảm dần rồi hết khi đủ.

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


# #793 P0 (loại 15): mọi ca của tệp này đọc, ghi Cài đặt nhân sự RIÊNG của ca, không chạm dòng thật.
nen.cai_dat_rieng_cho_tep(__name__, ob.DT_CD)
