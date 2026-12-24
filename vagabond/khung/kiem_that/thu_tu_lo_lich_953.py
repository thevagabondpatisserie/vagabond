"""v953 Nhân viên tự nhận ca, nhường ca trên ERPNext THẬT.

Tầng khung chốt luật thuần. Tầng này hỏi điều bản giả không trả lời được: trường mới có trên doctype, dòng
nhận vào lịch ngay, ca nhường đổi đúng người, việc nền báo đúng một lần.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; cài đặt là khối giả qua patch; việc nền chỉ đọc danh
sách dòng của ca (chi_ma); thông báo bị thay bằng danh sách ghi lại, không gửi ra ngoài.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import tu_lo_lich as tl
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi


def _loi(f, *a):
	try:
		f(*a)
	except frappe.ValidationError as e:
		frappe.clear_messages()
		return str(e)
	return ""


@ca("v953 tự nhận ca và nhường ca trên ERPNext thật: nhận là Đã gửi ngay, đủ người thì chặn, quá giờ chuẩn tuần vẫn nhận được (v1007); nhường rồi ca vẫn của người cũ tới khi có người nhận; người đã có ca hôm đó không nhận được; người thứ hai bấm bị báo; việc nền báo người phụ trách đúng một lần")
def _tu_lo():
	_hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	cd = _cd(dang_ky_ca=1, dang_ky_truoc_ngay=1, bo_phan={bp: {"phu_trach": ["ql-953@example.com"], "toi_da": 1, "tu_lo": 1, "gio_tuan": 15}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	n = [str(t + datetime.timedelta(days=i)) for i in range(7)]
	ai, tin = [ho[0]], []

	def la_ai(i):
		ai[0] = ho[i]

	def nhan(ngay, k):
		ma = tl.nhan_ca(ngay, k)["ma"]
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma

	def dong(ma):
		return frappe.db.get_value(cc.DT_LICH, ma, ["nhan_vien", "ho_ten", "trang_thai", "nhuong_tu", "nhuong_luc", "nhuong_bao"], as_dict=True)

	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ai[0]), patch.object(tl, "_bao", lambda nguoi, tieu_de, than, *a: tin.append((sorted(nguoi), tieu_de))):
		a = nhan(n[0], "sang-km|d-km")
		la("vào lịch ngay", (dong(a).nhan_vien, dong(a).trang_thai), (nv[0], cc.DA_GUI))
		o = cc.dang_ky_xem(n[0])["cho"]
		la("màn: ca của tôi, ca tối cùng ngày không nhận được", (o[n[0] + "#sang-km|d-km"]["cua_toi"], o[n[0] + "#toi-km|d-km"]["ly_do"]), ({"ma": a, "nhuong": 0}, "Hôm đó bạn đã có ca."))
		dung("ca thứ hai trong ngày", "đã có ca" in _loi(tl.nhan_ca, n[0], "toi-km|d-km"))
		la("quá 15 giờ chuẩn vẫn nhận (v1007)", dong(nhan(n[1], "sang-km|d-km")).trang_thai, cc.DA_GUI)
		la_ai(1)
		la("đủ người", _loi(tl.nhan_ca, n[0], "sang-km|d-km"), "Ca này đã đủ người. Chọn ca khác.")
		b = nhan(n[0], "toi-km|d-km")

		# Codex #938: người giữ ca đã được duyệt nghỉ ca thì ca lại còn chỗ, dòng lịch vẫn giữ để tính công.
		tay = nhan(n[2], "toi-km|d-km")
		don = frappe.get_doc({"doctype": yc.DT, "loai": "nghi", "nhan_vien": nv[1], "ho_ten": ho[1].ho_ten, "bo_phan": bp, "lich_ca": tay, "ngay": n[2], "tu_ngay": n[2], "den_ngay": n[2],
			"ten_loai_nghi": "Phép năm thử", "trang_thai": yc.DA_DUYET, "ly_do": "Ca kiểm"})
		don.flags.vgb_yc = True  # cửa ghi của app (doctype chặn Desk)
		don.insert(ignore_permissions=True)
		nen._DA_TAO.append((yc.DT, don.name))
		la_ai(2)
		la("màn báo thiếu một", cc.dang_ky_xem(n[0])["cho"][n[2] + "#toi-km|d-km"]["thieu"], 1)
		thay = nhan(n[2], "toi-km|d-km")
		la("hai dòng: người nghỉ và người thay", (dong(tay).nhan_vien, dong(thay).nhan_vien, dong(tay).trang_thai), (nv[1], nv[2], cc.DA_GUI))
		la_ai(1)
		la("ca đã nghỉ không cộng giờ trên màn", cc.dang_ky_xem(n[0])["gio_tuan"], "6,5")
		la_ai(2)
		la("đủ lại", cc.dang_ky_xem(n[0])["cho"][n[2] + "#toi-km|d-km"]["thieu"], 0)

		la_ai(0)
		la("chỉ một người nhận được (người kia hôm đó có ca)", tl.nhuong_ca(a), {"moi": 1})
		la("ca vẫn của người cũ", (dong(a).nhan_vien, bool(dong(a).nhuong_luc)), (nv[0], True))
		tl.thoi_nhuong(a)
		la("thôi nhường", dong(a).nhuong_luc, None)
		tl.nhuong_ca(a)
		dung("không tự nhận ca của mình", _loi(tl.nhan_nhuong, a))
		la_ai(1)
		la("người có ca hôm đó không thấy ca nhường", cc.lich_toi(n[0], n[6])["ca_moi"], [])
		dung("và không nhận được", "đã có ca" in _loi(tl.nhan_nhuong, a))
		la_ai(2)
		la("người rảnh thấy", [(x["ma"], x["gio_sau"]) for x in cc.lich_toi(n[0], n[6])["ca_moi"]], [(a, "14,5")])
		tl.nhan_nhuong(a)
		la("đổi người", (dong(a).nhan_vien, dong(a).ho_ten, dong(a).trang_thai, dong(a).nhuong_tu, dong(a).nhuong_luc), (nv[2], ho[2].ho_ten, cc.DA_GUI, nv[0], None))
		la("hai vết nhường, một vết nhận", frappe.db.count("Comment", {"reference_doctype": cc.DT_LICH, "reference_name": a, "comment_type": "Info"}), 3)
		la_ai(1)
		dung("người bấm sau được báo", "đã có người khác nhận" in _loi(tl.nhan_nhuong, a))
		la_ai(0)
		la("người nhường thấy đã có người nhận", [(x["ma"], x["ho_ten"]) for x in cc.lich_toi(n[0], n[6])["da_nhuong"]], [(a, ho[2].ho_ten)])
		dung("không lấy lại được", "đã có người nhận" in _loi(tl.thoi_nhuong, a))

		la_ai(1)
		tl.nhuong_ca(b)
		tin.clear()
		bd = cc.khung_ca(n[0], "14:30", "21:00")[0]
		la("còn hơn 24 giờ chưa báo", tl.bao_chua_ai_nhan([b], bd - datetime.timedelta(hours=25)), {"bao": 0})
		la("dưới 24 giờ báo", tl.bao_chua_ai_nhan([b], bd - datetime.timedelta(hours=23)), {"bao": 1})
		la("lần sau thôi", tl.bao_chua_ai_nhan([b], bd - datetime.timedelta(hours=22)), {"bao": 0})
		la("đúng người phụ trách", [x[0] for x in tin], [["ql-953@example.com"]])
		la("ca vẫn của người cũ", dong(b).nhan_vien, nv[1])

		cd["bo_phan"][bp]["tu_lo"] = 0
		la("tắt thì màn như cũ", (cc.dang_ky_xem(n[0])["tu_lo"], cc.lich_toi(n[0], n[6])["tu_lo"]), (0, 0))
