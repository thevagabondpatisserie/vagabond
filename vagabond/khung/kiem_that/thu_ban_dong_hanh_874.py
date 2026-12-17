"""v874 ca TÍCH HỢP: Bạn đồng hành và Đậu tích phước trên ERPNext thật.

Tầng khung chốt phép thuần và màn. Tầng này hỏi điều bản giả không trả lời: ô ban_dong_hanh mới có
thật trên hồ sơ nhân sự; doctype Vagabond Dau Tich Phuoc ghi được qua cờ của app và chặn ghi thẳng;
khoá unique chống bấm hai lần; đếm ca chỉ dòng lịch có giờ vào; Hũ đậu chỉ thấy hạt của mình.

Luật bench #592: người giả của ca (_chuyen), điểm làm giả riêng ca, mọi bản ghi tạo ra vào _DA_TAO;
mọi lượt đọc lọc theo Employee của ca, không đọc hay sửa bản ghi thật.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import ban_dong_hanh as bdh
from vagabond import cham_cong as cc
from vagabond import dau_tich_phuoc as dtp
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _chuyen


def _ho(hs):
	return frappe._dict(frappe.db.get_value(hs_m.DT, hs, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))


def _lich(nv, ten, ngay, diem, vao_luc=None):
	d = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": ngay, "nhan_vien": nv, "ho_ten": ten, "diem": diem, "ten_ca": "Ca thử",
		"gio_vao": "08:00", "gio_ra": "16:00", "he_so": 1, "can_ra": 1, "trang_thai": cc.DA_GUI, "vao_luc": vao_luc, "ban_luu": 0})
	d.flags.vgb_cc = True
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((cc.DT_LICH, d.name))
	return d


@ca("v874 thật: chọn bạn đồng hành ghi ô ban_dong_hanh trên hồ sơ của chính mình, mã lạ bị chặn; đếm ca chỉ dòng lịch có giờ vào; người cùng ca theo ngày và điểm")
def _ban_dong_hanh():
	tag = uuid.uuid4().hex[:6]
	hs, nv, _bp, _t, _d = _chuyen(tag, so=2)
	a, b = _ho(hs[0]), _ho(hs[1])
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	diem = "d-bdh-" + tag
	l1 = _lich(a.nhan_vien, a.ho_ten, hn, diem, "%s 08:01:00" % hn)
	_lich(a.nhan_vien, a.ho_ten, hn - datetime.timedelta(days=1), diem)
	_lich(b.nhan_vien, b.ho_ten, hn, diem)
	with patch.object(cc, "toi", lambda: a):
		la("chọn", bdh.chon("meo-muop"), {"ma": "meo-muop"})
		try:
			bdh.chon("am-tra")
			dung("mã lạ phải bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		la("ô có thật trên hồ sơ, giữ mã hợp lệ", frappe.db.get_value(hs_m.DT, a.name, "ban_dong_hanh"), "meo-muop")
		la("hồ sơ người khác không đổi", frappe.db.get_value(hs_m.DT, b.name, "ban_dong_hanh") or "", "")
		la("cho màn: mã và một ca có giờ vào", bdh.cho_man(a), {"ma": "meo-muop", "so_ca": 1})
		ca_nay = frappe.get_doc(cc.DT_LICH, l1.name)
		# Chỉ đọc Employee giả của ca (Codex #840, loại 15): không đọc nhân viên thật của site.
		m = dtp.cho_man(a, ca_nay, chi_nv=nv)
		la("người cùng ca là người kia", m["cung_ca"], [{"ma": b.nhan_vien, "ten": b.ho_ten}])
		la("ô Người khác chỉ có người kia của ca, không chính mình, không người ngoài ca", [x["ma"] for x in m["tat_ca"]], [b.nhan_vien])


@ca("v874 thật: tặng đậu ghi qua cờ app, ghi thẳng bị chặn; bấm lại cùng khoá không ghi thêm; Hũ đậu người nhận thấy và đánh dấu đã xem; chỉ người nhận ghi Đã được mời")
def _dau():
	tag = uuid.uuid4().hex[:6]
	hs, nv, _bp, _t, _d = _chuyen(tag, so=2)
	a, b = _ho(hs[0]), _ho(hs[1])
	try:
		x = frappe.get_doc({"doctype": dtp.DT, "nguoi_gui": a.nhan_vien, "nguoi_nhan": b.nhan_vien, "cau": "Thử", "luc": frappe.utils.now_datetime()})
		x.insert(ignore_permissions=True)
		nen._DA_TAO.append((dtp.DT, x.name))
		dung("ghi thẳng phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	with patch.object(cc, "toi", lambda: a):
		r = dtp.gui(b.nhan_vien, "Cảm ơn bạn đã đỡ quầy.", "mon_khac", "Một ly nước mía", "k" + tag)
		nen._DA_TAO.append((dtp.DT, r["ma"]))
		r2 = dtp.gui(b.nhan_vien, "Cảm ơn bạn đã đỡ quầy.", "mon_khac", "Một ly nước mía", "k" + tag)
		la("bấm lại cùng khoá trả hạt cũ", (r2["ma"], r2.get("lap")), (r["ma"], 1))
		la("một hạt trong bảng", frappe.db.count(dtp.DT, {"nguoi_gui": a.nhan_vien}), 1)
		g = dtp.hu_dau("gui", "", "tat")
		la("người tặng thấy hạt đã tặng", [(x["ten"], x["kem"], x["mon"]) for x in g["dong"]], [(b.ho_ten, "mon_khac", "Một ly nước mía")])
		la("người tặng xem không đánh dấu đã xem", frappe.db.get_value(dtp.DT, r["ma"], "da_doc"), 0)
		try:
			dtp.da_moi(r["ma"])
			dung("người tặng không ghi Đã được mời thay người nhận", False)
		except frappe.ValidationError:
			frappe.clear_messages()
	with patch.object(cc, "toi", lambda: b):
		la("một hạt mới", dtp.cho_man(b, None, chi_nv=nv)["moi"], 1)
		n = dtp.hu_dau("nhan", "cho_moi", "thang")
		la("người nhận thấy tên người tặng", [x["ten"] for x in n["dong"]], [a.ho_ten])
		la("đếm", (n["dem"]["nhan"], n["dem"]["cho_moi"], n["dem"]["da_moi"]), (1, 1, 0))
		la("mở hũ thì đã xem", frappe.db.get_value(dtp.DT, r["ma"], "da_doc"), 1)
		dtp.da_moi(r["ma"])
		dtp.da_moi(r["ma"])
		la("Đã được mời", frappe.db.get_value(dtp.DT, r["ma"], "da_moi"), 1)
		la("lọc Đã mời", len(dtp.hu_dau("nhan", "da_moi", "tat")["dong"]), 1)
