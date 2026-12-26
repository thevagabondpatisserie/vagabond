"""v1057 nhắc Ra ca riêng trên điện thoại, trên ERPNext THẬT: dấu đã nhắc, nhóm Zalo chỉ nêu người chưa nhận được thông báo,
lượt bấm mang mã ca chỉ ghi đúng ca đó.

Luật bench #592: người, bộ phận, tài khoản, máy nhận thông báo, dòng lịch đều do ca tự tạo; việc nền nhận đúng mã dòng của ca;
không tin nào ra ngoài (thong_bao.gui và kênh Zalo là bản giả)."""

from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import ho_so_nhan_su as hs_m
from vagabond import thong_bao as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung, _gio


def _may(ho, so, con_dung=1):
	"""Tài khoản giả có một máy nhận thông báo, gắn vào hồ sơ giả."""
	u = frappe.get_doc({"doctype": "User", "email": "km-ra-ca-%s@example.test" % frappe.generate_hash(length=8), "first_name": "Người thử %d" % so, "send_welcome_email": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	frappe.db.set_value(hs_m.DT, ho.name, "nguoi_dung", u.name)
	d = frappe.get_doc({"doctype": tb.DT_DK, "nguoi": u.name, "endpoint": "https://push.example.test/%s" % frappe.generate_hash(length=12), "khoa_p256dh": "x", "khoa_auth": "y", "con_dung": con_dung})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((tb.DT_DK, d.name))
	return u.name, d.name


@ca("v1057 thật: hết ca người có điện thoại nhận thông báo được nhắc riêng, nhóm Zalo chỉ nêu người còn lại; mỗi giờ một lần, chạy lại không nhắc hai lần; gửi hỏng thì trả dấu và nhóm Zalo nhắc thay; đã Ra ca thì thôi")
def _nhac_rieng():
	from vagabond import kenh_zalo
	rieng, nhom, song = [], [], {"gui": 1}

	def gui(nguoi, td, than, duong="/bep", tag=None, nut=None, giu_phut=None):
		rieng.append((nguoi, duong, [k for k, _c in nut or []], giu_phut))
		return dict(song)

	def zalo(loai, chu_de, td, dong, **kw):
		nhom.append((td, "\n".join(dong)))
		return ["tin-gia-%d" % len(nhom)]

	with _dung(so=2, nhac_quen_cham=1, nhac_sau_phut=15) as h, patch.object(tb, "gui", gui), patch.object(kenh_zalo, "bao_hoac_ghi_loi", zalo), \
			patch.object(kenh_zalo, "co_nhom_nhan", lambda *a, **k: True):
		u, may = _may(h.ho[0], 1)
		a = h.xep(0)
		b = cc.dong_moi(h.ngay[0], h.ho[1], h.cd["ca"][0], "d-km", cc.DA_GUI).name
		nen._DA_TAO.append((cc.DT_LICH, b))
		h.bam(0, "06:00")
		frappe.db.set_value(cc.DT_LICH, b, "vao_luc", "%s 06:00:00" % h.ngay[0])
		chay = lambda gio: cc.nhac_quen_cham(chi_ma=[a, b], bay_gio="%s %s:00" % (h.ngay[0], gio))
		dau = lambda: [int(frappe.db.get_value(cc.DT_LICH, m, "nhac_rieng") or 0) for m in (a, b)]
		la("14:25 chưa hết ca", (chay("14:25"), rieng), ({"nhac": 0}, []))
		la("14:30 hết ca", chay("14:30"), {"nhac": 0, "rieng": 1})
		la("đúng người, mở đúng ca", rieng, [(u, "/cham-cong?ca=%s" % a, ["mo", "thoi"], 30)])
		la("dấu", dau(), [1, 0])
		la("14:35 không nhắc lại", (chay("14:35"), len(rieng)), ({"nhac": 0}, 1))
		la("14:45 nhóm Zalo", chay("14:45"), {"nhac": 1})
		dung("nhóm chỉ nêu người chưa nhận được thông báo", h.ho[1].ho_ten in nhom[0][1] and h.ho[0].ho_ten not in nhom[0][1])
		song["gui"] = 0
		la("15:30 lần hai mà gửi hỏng: trả dấu cũ để lượt sau gửi lại", (chay("15:30"), dau()), ({"nhac": 0}, [1, 0]))
		song["gui"] = 1
		la("15:35 gửi lại được", (chay("15:35"), dau()), ({"nhac": 0, "rieng": 1}, [2, 0]))
		frappe.db.set_value(tb.DT_DK, may, "con_dung", 0)
		la("máy đã gỡ app: nhóm Zalo nhắc thay", (chay("15:45"), h.ho[0].ho_ten in nhom[-1][1]), ({"nhac": 1}, True))
		frappe.db.set_value(tb.DT_DK, may, "con_dung", 1)
		h.bam(0, "16:20", "ve_tre")
		so = len(rieng)
		la("đã Ra ca: không nhắc lần ba", (chay("16:30"), len(rieng) - so), ({"nhac": 0}, 0))


@ca("v1057 thật: bấm Ra ca từ thông báo cũ, ca đã Ra ca rồi thì không ghi gì: không mở lại ca, không thêm Ca phát sinh; đúng ca đang chờ thì ghi Ra ca")
def _dung_ca():
	with _dung() as h:
		a = h.xep(0)
		h.bam(0, "06:00")

		def bam(gio, ma):
			h.bg = cc.luc("%s %s:00" % (h.ngay[0], gio))
			return cc._cham(h.ho[0], {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}, h.cd, h.tb, None, None, None, "Máy thử", bay_gio=h.bg, ca=ma)
		la("ra đúng ca", (bam("14:31", a)["loai"], _gio(h.doc(a).ra_luc)), ("Ra ca", "14:31"))
		truoc = (dict(h.doc(a)), frappe.db.count(cc.DT_LICH, {"nhan_vien": h.nv[0]}), frappe.db.count(cc.DT_LUOT, {"nhan_vien": h.nv[0]}))
		la("bấm lặp trong 60 giây: trả lại lượt vừa ghi", bam("14:31", a).get("lap"), 1)
		try:
			bam("14:50", a)
			dung("phải báo, không ghi", False)
		except frappe.ValidationError as e:
			frappe.clear_messages()
			dung("câu báo", "không ghi gì" in str(e))
		la("mọi thứ giữ nguyên", (dict(h.doc(a)), frappe.db.count(cc.DT_LICH, {"nhan_vien": h.nv[0]}), frappe.db.count(cc.DT_LUOT, {"nhan_vien": h.nv[0]})), truoc)
		la("không mã ca thì vẫn Vào lại như cũ", bam("14:50", None)["loai"], cc.VAO_LAI)


@ca("v1057 thật (Codex #1034): hai ca nối tiếp, màn hỏi theo ca sau và lượt bấm mang mã ca sau ghi Ra ca đủ hai ca")
def _noi_tiep():
	from vagabond import cham_hoi as ch
	with _dung() as h:
		a, b = h.xep(0), h.xep(0, 1)
		h.bam(0, "06:00")
		h.bg = cc.luc("%s 21:05:00" % h.ngay[0])
		dong = cc.dong_lich({"name": ["in", [a, b]]})
		x = ch.cau_hoi(cc.nut_cham(dong, h.bg, h.cd), dong, h.bg, h.cd)
		la("hỏi theo ca sau", (x["ma"], x["con"], x["noi"]), (b, -5, 1))
		r = cc._cham(h.ho[0], {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}, h.cd, h.tb, None, None, None, "Máy thử", bay_gio=h.bg, ca=b)
		la("ghi đủ hai ca", (r["loai"], r["lich_ca"], _gio(h.doc(a).ra_luc), _gio(h.doc(b).ra_luc)), ("Ra ca", b, "14:30", "21:05"))
