"""v955 Lịch tự chạy trên ERPNext THẬT: doctype mới, ghi Nháp rồi Đã gửi, chạy lại không ghi hai lần.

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
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tu_lo_lich_953 import _loi


@ca("v955 lịch tự chạy trên ERPNext thật: lặp thành Nháp bỏ ngày nghỉ, nhắc, mời, gửi đúng một lần mỗi bước; thiếu mới báo người phụ trách; Xếp vào chỗ thiếu là Đã gửi ngay, đủ rồi thì chặn")
def _chay():
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	for i, x in enumerate(hs):
		frappe.db.set_value(hs_m.DT, x, "loai_nv", lt.TOAN_TG if i == 0 else "Bán thời gian")
	cd = _cd(dang_ky_ca=1, dang_ky_truoc_ngay=1, bo_phan={bp: {"phu_trach": ["ql-955@example.com"], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48, "tu_chay": 1, "gui_thu": 5, "gui_gio": "09:00"}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	n = [t + datetime.timedelta(days=i) for i in range(7)]
	khai = {c["ma"]: c for c in cd["ca"]}
	mot = datetime.timedelta(days=7)
	for i, ma, ngay in ((0, "sang-km", n[0] - mot), (0, "sang-km", n[1] - mot), (0, "sang-km", n[2] - mot), (1, "toi-km", n[0] - mot)):
		nen._DA_TAO.append((cc.DT_LICH, cc.dong_moi(ngay, ho[i], khai[ma], "d-km", cc.DA_GUI).name))
	don = frappe.get_doc({"doctype": yc.DT, "loai": "nghi", "nhan_vien": nv[0], "ho_ten": ho[0].ho_ten, "bo_phan": bp, "tu_ngay": n[1], "den_ngay": n[1], "ten_loai_nghi": "Phép năm thử",
		"trang_thai": yc.DA_DUYET, "ly_do": "Ca kiểm"})
	don.flags.vgb_yc = True  # cửa ghi của app (doctype chặn Desk)
	don.insert(ignore_permissions=True)
	nen._DA_TAO.append((yc.DT, don.name))
	gui = datetime.datetime.combine(t - datetime.timedelta(days=2), datetime.time(9, 0))
	tin = []

	def dong():
		ds = frappe.get_all(cc.DT_LICH, filters={"bo_phan": bp, "ngay": ["between", [n[0], n[6]]]}, fields=["name", "nhan_vien", "ngay", "ca", "trang_thai"], order_by="ngay asc, ca asc")
		for r in ds:
			if (cc.DT_LICH, r.name) not in nen._DA_TAO:
				nen._DA_TAO.append((cc.DT_LICH, r.name))
		return [(nv.index(r.nhan_vien), (cc.ngay(r.ngay) - t).days, r.ca, r.trang_thai) for r in ds]

	def chay(luc):
		tin.clear()
		return lt.chay([bp], str(luc)).get(bp)

	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_hom_nay", lambda: t - datetime.timedelta(days=4)), patch.object(cc, "toi", lambda: ho[1]), \
			patch.object(tl, "_tai_khoan", lambda nvs: list(nvs)), patch.object(tl, "_bao", lambda nguoi, tieu_de, *a: tin.append((sorted(nguoi), tieu_de))):
		nen._DA_TAO.append((lt.DT, lt._khoa_ma(bp, t)))
		la("chưa tới giờ", chay(gui - datetime.timedelta(days=3, minutes=1)), None)
		la("lặp", chay(gui - datetime.timedelta(days=3)), ["lap"])
		lap = [(0, 0, "sang-km", cc.NHAP), (0, 2, "sang-km", cc.NHAP)]
		la("hai ca Nháp, bỏ ngày nghỉ", dong(), lap)
		la("chạy lại không lặp hai lần", (chay(gui - datetime.timedelta(days=3) + datetime.timedelta(minutes=15)), dong()), (None, lap))
		la("nhắc hai người chưa có ca", (chay(gui - datetime.timedelta(days=2)), sorted(x[0][0] for x in tin)), (["nhac"], sorted(nv[1:])))
		tl.nhan_ca(str(n[0]), "toi-km|d-km")
		la("mời", (chay(datetime.datetime.combine(gui.date() - datetime.timedelta(days=1), datetime.time(18, 0))), len(tin)), (["moi"], 3))
		la("gửi", chay(gui), ["gui"])
		la("đều Đã gửi", dong(), [(0, 0, "sang-km", cc.DA_GUI), (1, 0, "toi-km", cc.DA_GUI), (0, 2, "sang-km", cc.DA_GUI)])
		la("người có ca, rồi người phụ trách vì còn thiếu", [x[0] for x in tin], [sorted(nv[:2]), ["ql-955@example.com"]])
		la("gửi đúng một lần", chay(gui + datetime.timedelta(hours=1)), None)
		la("sổ ghi số từng bước", list(frappe.db.get_value(lt.DT, lt._khoa_ma(bp, t), ["lap_so", "nhac_so", "moi_so", "gui_so"])), [2, 2, 3, 2])

		man = cc.xep_lich_xem(str(t), "d-km", bp)["tu_chay"][0]
		la("màn Xếp lịch", (man["da_gui"], [b["tt"] for b in man["buoc"]], sum(x["thieu"] for x in man["thieu"])), (1, ["xong"] * 4, 11))
		la("tuần này chỉ đường sang tuần sau", [(x["bo_phan"], x["diem"], x["so"]) for x in _sau(t, bp)], [(bp, "d-km", 11)])
		la("người nhận được, ít giờ trước; người có ca hôm đó không hiện", [x["nhan_vien"] for x in lt.nguoi_cho(bp, str(n[2]), "toi-km", "d-km")], [nv[2], nv[1]])
		dung("người đã nghỉ không xếp vào được", "nghỉ" in _loi(lt.xep_vao, bp, str(n[1]), "sang-km", "d-km", nv[0]))
		lt.xep_vao(bp, str(n[1]), "sang-km", "d-km", nv[2])
		dung("vào lịch Đã gửi ngay", (2, 1, "sang-km", cc.DA_GUI) in dong())
		dung("đủ rồi thì chặn", "đủ người" in _loi(lt.xep_vao, bp, str(n[1]), "sang-km", "d-km", nv[1]))


@ca("v955 (Codex 941) ca nhường qua hai tay vẫn lặp cho người chủ ca đầu tiên; ca đã có người khác được xếp đủ chỗ thì không lặp thêm")
def _nhieu_tay():
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	for i, x in enumerate(hs):
		frappe.db.set_value(hs_m.DT, x, "loai_nv", lt.TOAN_TG if i == 0 else "Bán thời gian")
	cd = _cd(bo_phan={bp: {"phu_trach": ["ql-955@example.com"], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48, "tu_chay": 1, "gui_thu": 5, "gui_gio": "09:00"}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	mot, n = datetime.timedelta(days=7), [t + datetime.timedelta(days=i) for i in range(7)]
	khai = {c["ma"]: c for c in cd["ca"]}

	def them(ngay, i, tt=cc.DA_GUI):
		ma = cc.dong_moi(ngay, ho[i], khai["sang-km"], "d-km", tt).name
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma
	a = them(n[0], 0)
	them(n[1], 0)
	them(n[1] + mot, 2, cc.NHAP)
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
		so = lt._lap(cd, bp, t + mot)[0]
	ds = frappe.get_all(cc.DT_LICH, filters={"bo_phan": bp, "ngay": ["between", [n[0] + mot, n[6] + mot]]}, fields=["name", "nhan_vien", "ngay"], order_by="ngay asc")
	nen._DA_TAO.extend((cc.DT_LICH, r.name) for r in ds if (cc.DT_LICH, r.name) not in nen._DA_TAO)
	la("lặp một ca cho chủ ca, ngày đã đủ người giữ nguyên", (so, [(nv.index(r.nhan_vien), (cc.ngay(r.ngay) - t).days) for r in ds]), (1, [(0, 7), (2, 8)]))


@ca("v1008 lặp lịch xong, ca trống mà ngày khác dư người thì chuyển một người sang trên dữ liệu thật; ca xếp tay và ca Đã gửi tuần trước giữ nguyên")
def _can_bang():
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 3)
	for x in hs:
		frappe.db.set_value(hs_m.DT, x, "loai_nv", lt.TOAN_TG)
	cd = _cd(bo_phan={bp: {"phu_trach": [], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48, "can_ca": 1, "toi_da_ca": 3, "ca_can": ["sang-km"]}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=49)
	khai = {c["ma"]: c for c in cd["ca"]}

	def them(i, ai, tt):
		ma = cc.dong_moi(t + datetime.timedelta(days=i), ho[ai], khai["sang-km"], "d-km", tt).name
		nen._DA_TAO.append((cc.DT_LICH, ma))
		return ma
	# Tuần trước: người 0 đứng sáu ngày, người 1 đứng thêm ngày thứ ba. Tuần này người 2 đã được xếp tay ngày thứ ba.
	cu = [them(i - 7, 0, cc.DA_GUI) for i in range(6)] + [them(2 - 7, 1, cc.DA_GUI)]
	tay = them(2, 2, cc.NHAP)
	with patch.object(cc, "_cd", lambda: cd):
		so = lt._lap(cd, bp, t)[0]
	ds = frappe.get_all(cc.DT_LICH, filters={"bo_phan": bp, "ngay": ["between", [t, t + datetime.timedelta(days=6)]]}, fields=["name", "nhan_vien", "ngay", "trang_thai"], order_by="ngay asc, name asc")
	nen._DA_TAO.extend((cc.DT_LICH, r.name) for r in ds if (cc.DT_LICH, r.name) not in nen._DA_TAO)
	dem = {}
	for r in ds:
		dem.setdefault((cc.ngay(r.ngay) - t).days, []).append(nv.index(r.nhan_vien))
	la("ngày nào cũng có người, vẫn 7 ca máy lặp và 1 ca xếp tay", (so, sorted(dem), len(ds)), (7, list(range(7)), 8))
	dung("ca xếp tay đứng yên", any(r.name == tay and nv.index(r.nhan_vien) == 2 for r in ds))
	la("mọi ca đều là Nháp", {r.trang_thai for r in ds}, {cc.NHAP})
	la("tuần trước không đổi", frappe.db.count(cc.DT_LICH, {"name": ["in", cu], "trang_thai": cc.DA_GUI}), 7)


def _sau(t, bp):
	return [x for x in cc.xep_lich_xem(str(t - datetime.timedelta(days=7)), "d-km", bp)["thieu_sau"] if x["bo_phan"] == bp]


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
