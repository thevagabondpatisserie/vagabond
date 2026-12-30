"""v955, v1008 trên ERPNext THẬT: ca nhường qua hai tay, dòng Đã có lịch tuần (Lịch tự chạy đã bỏ ở v1234).

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; việc nền chỉ nhận bộ phận của ca (chi_bp); cài đặt là
khối giả qua patch; tin báo thay bằng danh sách ghi lại, không gửi ra ngoài.
"""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import ho_so_nhan_su as hs_m
from vagabond import tu_lo_lich as tl
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi


@ca("v955 (Codex 941) ca nhường qua hai tay giữ dấu người chủ ca đầu tiên; cả hai người nhường đều thấy đã có người nhận")
def _nhieu_tay():
	_hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	cd = _cd(bo_phan={bp: {"phu_trach": ["ql-955@example.com"], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	n = [t + datetime.timedelta(days=i) for i in range(7)]
	khai = {c["ma"]: c for c in cd["ca"]}

	def them(ngay, i, tt=cc.DA_GUI):
		ma = cc.dong_moi(ngay, ho[i], khai["sang-km"], "d-km", tt).name
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma
	a = them(n[0], 0)
	with patch.object(cc, "_cd", lambda: cd), patch.object(tl, "_tai_khoan", lambda nvs: []), patch.object(tl, "_bao", lambda *a: None):
		for cho, nhan in ((0, 1), (1, 2)):
			with patch.object(cc, "toi", lambda: ho[cho]):
				tl.nhuong_ca(a)
			with patch.object(cc, "toi", lambda: ho[nhan]):
				tl.nhan_nhuong(a)
		la("dấu vết", list(frappe.db.get_value(cc.DT_LICH, a, ["nhan_vien", "nhuong_tu", "chu_ca"])), [nv[2], nv[1], nv[0]])
		for i in (0, 1):
			with patch.object(cc, "toi", lambda: ho[i]):
				la("cả hai người nhường đều thấy đã có người nhận", [(x["ma"], x["ho_ten"]) for x in cc.lich_toi(n[0], n[6])["da_nhuong"]], [(a, ho[2].ho_ten)])


@ca("v1008 Đã có lịch tuần ở Việc cần làm: gửi lịch thì hiện, nhân viên mở đúng tuần đó thì hết, tuần khác và ca tự nhận không tính; bật thông báo được khi chỉ có hồ sơ nhân sự")
def _lich_moi():
	from vagabond import thong_bao
	from vagabond import viec_can_lam as vcl
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 2)
	cd = _cd(dang_ky_ca=1, dang_ky_truoc_ngay=1, bo_phan={bp: {"phu_trach": [], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	khai = {c["ma"]: c for c in cd["ca"]}
	mot = datetime.timedelta(days=7)

	def them(d, tt):
		ma = cc.dong_moi(d, ho[0], khai["sang-km"], "d-km", tt).name
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma
	a, b = them(t, cc.NHAP), them(t + mot, cc.DA_GUI)
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_hom_nay", lambda: t - datetime.timedelta(days=4)), patch.object(cc, "toi", lambda: ho[0]):
		def tuan():
			return [x["tu"] for x in cc.viec_lich_moi()]
		la("nháp chưa hiện", tuan(), [str(t + mot)])
		cc.gui_dong(cc.dong_lich({"name": a}))
		la("gửi rồi thì hiện", tuan(), [str(t), str(t + mot)])
		la("dòng ở Việc cần làm", [(x["loai"], x["tt"]) for x in vcl._viec_lich_tuan()], [("lich_tuan", "chua_xem")] * 2)
		# Lịch gửi xen giữa lúc đọc và lúc ghi dấu đã xem: ca chưa trả về thì vẫn là chưa xem (Codex #980).
		giua, that = them(t + datetime.timedelta(days=2), cc.NHAP), cc.danh_dau_da_xem

		def xen(ma):
			cc.gui_dong(cc.dong_lich({"name": giua}))
			that(ma)
		with patch.object(cc, "danh_dau_da_xem", xen):
			xem = [x["ma"] for x in cc.lich_toi(str(t), str(t + datetime.timedelta(days=6)))["dong"]]
		la("ca gửi xen giữa chưa hiện, còn nhắc", (xem, tuan()), ([a], [str(t), str(t + mot)]))
		cc.lich_toi(str(t), str(t + datetime.timedelta(days=6)))
		la("đã mở tuần đầu", tuan(), [str(t + mot)])
		la("chỉ ghi dấu xem, ca giữ nguyên", list(frappe.db.get_value(cc.DT_LICH, a, ["da_xem", "trang_thai", "nhan_vien"])), [1, cc.DA_GUI, nv[0]])
		ma = tl.nhan_ca(str(t + datetime.timedelta(days=1)), "sang-km|d-km")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, ma))
		la("ca mình tự nhận không nhắc", tuan(), [str(t + mot)])
	with patch.object(cc, "_hom_nay", lambda: t), patch.object(cc, "toi", lambda: ho[1]):
		la("người khác không thấy", cc.viec_lich_moi(), [])
	la("ca tuần sau chưa bị đụng", frappe.db.get_value(cc.DT_LICH, b, "da_xem"), 0)

	# Tài khoản giả chỉ có hồ sơ nhân sự, không vai bán hàng.
	u = frappe.get_doc({"doctype": "User", "email": "km-1008-%s@example.com" % uuid.uuid4().hex[:6], "first_name": "Ca kiểm", "send_welcome_email": 0, "user_type": "System User"})
	u.flags.no_welcome_mail = True
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	truoc = frappe.session.user
	try:
		frappe.set_user(u.name)
		try:
			thong_bao.tinh_hinh()
			chan = 0
		except frappe.PermissionError:
			frappe.clear_messages()
			chan = 1
		la("chưa có hồ sơ thì chặn", chan, 1)
		frappe.set_user(truoc)
		frappe.db.set_value(hs_m.DT, hs[1], "nguoi_dung", u.name)
		frappe.set_user(u.name)
		la("có hồ sơ thì đọc được, nên hỏi vị trí", (thong_bao.tinh_hinh()["may_cua_toi"], thong_bao.tinh_hinh()["hoi_vi_tri"]), (0, 1))
		# v1101: hộp nhắc mỗi lần vào app. Cài đặt chấm công của ca, không đọc cài đặt thật của site.
		cd = dict(cc.lay_cai_dat({}), chup_anh=1, kiem="wifi", chi_thiet_bi=1)
		with patch.object(cc, "_cd", lambda: cd):
			def chan_them(muc):
				try:
					cc.dong_y_them(muc)
				except frappe.ValidationError:
					frappe.clear_messages()
					return 1
				return 0
			la("chưa đọc lời đồng ý thì không bật tắt đường", chan_them('["vi_tri"]'), 1)
			cc.dong_y(anh=0, vi_tri=0, thiet_bi=0)
			la("tắt hết thì nhắc đủ ba", (thong_bao.tinh_hinh()["hoi_vi_tri"], thong_bao.tinh_hinh()["dong_y_tat"]), (0, ["anh", "vi_tri", "thiet_bi"]))
			la("mục lạ, rỗng, hỏng thì chặn", [chan_them(x) for x in ('["luc"]', "[]", None, "{", '"anh"')], [1] * 5)
			la("đồng ý hai mục", cc.dong_y_them('["vi_tri", "thiet_bi"]'), {"hoi_vi_tri": 1, "dong_y_tat": ["anh"]})
			luu = json.loads(frappe.db.get_value(hs_m.DT, hs[1], "cc_dong_y"))
			# Còn tắt một mục: cả Vào ca lẫn Ra ca bị chặn, không ghi lượt, ca, thiết bị nào. Đủ rồi thì ghi được.
			ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[1], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv", "cc_dong_y"], as_dict=True))
			nay, tb = str(cc.ngay(frappe.utils.add_days(frappe.utils.nowdate(), 90))), "c" * 20 + uuid.uuid4().hex[:8]
			cd_cham = dict(_cd(), chup_anh=0, kiem="wifi", chi_thiet_bi=1)
			cd_cham["diem"][0]["ip"] = ["203.0.113.77"]

			def dem():
				return [frappe.db.count(d, {"nhan_vien": ho.nhan_vien}) for d in (cc.DT_LUOT, cc.DT_LICH, cc.DT_TB, yc.DT)]

			def cham(gio, **tat):
				dy = dict({"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}, **tat)
				try:
					with patch.object(cc, "_ip", lambda: "203.0.113.77"):
						r = cc._cham(ho, dy, cd_cham, tb, None, None, None, "Máy thử", bay_gio="%s %s:00" % (nay, gio))
				except frappe.ValidationError:
					frappe.clear_messages()
					return "chặn"
				nen._DA_TAO.append((cc.DT_LICH, r["lich_ca"]))
				return r["loai"]
			frappe.set_user(truoc)
			d0 = dem()
			la("tắt vị trí, tắt thiết bị: không Vào ca được", [cham("08:00", vi_tri=0), cham("08:00", thiet_bi=0)], ["chặn", "chặn"])
			la("không ghi gì", dem(), d0)
			la("đồng ý đủ thì Vào ca", cham("08:05"), "Vào ca")
			d1 = dem()
			la("đang trong ca mà tắt lại: không Ra ca được, không ghi gì", (cham("12:00", vi_tri=0), dem()), ("chặn", d1))
			la("bật lại thì Ra ca", cham("12:05"), "Ra ca")
			la("lưu đúng, ảnh vẫn tắt", [luu["anh"], luu["vi_tri"], luu["thiet_bi"], luu["phien_ban"]], [0, 1, 1, cc.PHIEN_BAN_DONG_Y])
	finally:
		frappe.set_user(truoc)
