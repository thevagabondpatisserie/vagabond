"""v1234 Máy đề xuất lịch và báo ngày bận trên ERPNext THẬT: doctype mới, ghi Nháp, bấm lại, bản vá.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo; cài đặt là khối giả qua patch; bản vá chỉ nhận sổ của ca.
Mọi dòng lịch của bộ phận riêng này đều do ca sinh nên được ghi nhớ để dọn.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import de_xuat_lich as dx
from vagabond import ho_so_nhan_su as hs_m
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tu_lo_lich_953 import _loi
from vagabond.patches import v1234_nhap_may_de_xuat as va

NGAY = datetime.timedelta(days=1)
COT = ["name", "nhan_vien", "ngay", "ca", "trang_thai", "de_xuat", "modified"]


def _bo(so):
	hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], so)
	cd = _cd(dang_ky_ca=1, dang_ky_truoc_ngay=1, bo_phan={bp: {"phu_trach": [], "toi_da": 1, "tu_lo": 1, "gio_tuan": 48, "can_ca": 1, "toi_da_ca": 2, "ca_can": []}})
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	khai = {c["ma"]: c for c in cd["ca"]}

	def them(i, ai, ma, tt):
		ten = cc.dong_moi(t + NGAY * i, ho[ai], khai[ma], "d-km", tt).name
		nen._DA_TAO.append((cc.DT_LICH, ten))
		return ten

	def dong():
		ds = frappe.get_all(cc.DT_LICH, filters={"bo_phan": bp, "ngay": ["between", [t, t + NGAY * 6]]}, fields=COT, order_by="ngay asc, ca asc, name asc", limit_page_length=0)
		nen._DA_TAO.extend((cc.DT_LICH, r.name) for r in ds if (cc.DT_LICH, r.name) not in nen._DA_TAO)
		return ds
	return hs, nv, bp, ho, cd, t, them, dong


@ca("v1234 Đề xuất lịch trên ERPNext thật: chỉ ghi Nháp, đủ chỗ trừ khi hết người, tránh ngày bận, không đụng ca xếp tay và ca đã gửi, người bán thời gian chưa báo thì không xếp; bấm lại chỉ thay ca máy; ca máy đã sửa thì giữ")
def _de_xuat():
	hs, nv, bp, ho, cd, t, them, dong = _bo(5)
	for i, x in enumerate(hs):
		frappe.db.set_value(hs_m.DT, x, "loai_nv", dx.TOAN_TG if i in (0, 1, 4) else "Bán thời gian")
	for ai, ma in ((0, "sang-km"), (1, "toi-km"), (2, "toi-km"), (3, "sang-km")):
		them(-7, ai, ma, cc.DA_GUI)
	tay, gui = them(0, 1, "sang-km", cc.NHAP), them(1, 0, "toi-km", cc.DA_GUI)
	with patch.object(cc, "_cd", lambda: cd), patch.object(tl, "_tai_khoan", lambda nvs: []), patch.object(tl, "_bao", lambda *a: None):
		def bao(ai, ds, hn):
			with patch.object(cc, "toi", lambda: ho[ai]), patch.object(cc, "_hom_nay", lambda: hn):
				ra = _loi(dx.bao_ban, str(t), frappe.as_json(ds))
			ma = dx._khoa_ban(nv[ai], t)
			if frappe.db.exists(dx.DT_BAN, ma) and (dx.DT_BAN, ma) not in nen._DA_TAO:
				nen._DA_TAO.append((dx.DT_BAN, ma))
			return ra
		sau, truoc = t - NGAY * 2, t - NGAY * 3
		dung("Thứ Bảy thì hết hạn", "Hạn báo" in bao(0, [str(t + NGAY * 2)], sau))
		la("Thứ Sáu còn báo được", (bao(0, [str(t + NGAY * 3)], truoc), bao(0, [str(t + NGAY * 2)], truoc), bao(2, [], truoc)), ("", "", ""))
		dung("ngày đã có ca thì chỉ sang Nhường ca", "Nhường ca" in bao(0, [str(t + NGAY)], truoc))
		la("lần báo sau thay lần trước, một người một dòng", dx.ban_tuan(t, nv), {nv[0]: [str(t + NGAY * 2)], nv[2]: []})
		with patch.object(cc, "toi", lambda: ho[0]), patch.object(cc, "_hom_nay", lambda: truoc):
			x = cc.dang_ky_xem(str(t))
			la("màn Đăng ký ca", (x["da_bao"], x["mo_ban"], [d["ngay"] for d in x["ngay"] if d["ban"]]), (1, 1, [str(t + NGAY * 2)]))
			dung("ngày bận không tự nhận ca được", "không làm được" in _loi(tl.nhan_ca, str(t + NGAY * 2), "sang-km|d-km"))

		with patch.object(cc, "_hom_nay", lambda: sau):
			goc = {r.name: r for r in dong()}
			r1 = dx.de_xuat(str(t), "d-km", bp)
			ds = dong()
			may = [r for r in ds if r.name not in goc]
			la("ca xếp tay, ca đã gửi y nguyên", [r for r in ds if r.name in goc], [goc[k] for k in sorted(goc, key=lambda k: (goc[k].ngay, goc[k].ca, k))])
			la("ca máy đều Nháp, có dấu đề xuất", ({r.trang_thai for r in may}, {r.de_xuat for r in may}, len(may)), ({cc.NHAP}, {1}, r1["da"]))
			la("ca xếp tay không mang dấu", [frappe.db.get_value(cc.DT_LICH, k, "de_xuat") for k in (tay, gui)], [0, 0])
			la("mỗi người mỗi ngày một ca", len({(r.nhan_vien, r.ngay) for r in ds}), len(ds))
			dung("không xếp ngày bận", (nv[0], cc.ngay(t + NGAY * 2)) not in {(r.nhan_vien, cc.ngay(r.ngay)) for r in ds})
			dung("người chưa báo, người chưa có ca ở điểm này thì không xếp", not {nv[3], nv[4]} & {r.nhan_vien for r in ds})
			la("và kể tên", (r1["chua_bao"], r1["chua_xep"]), ([ho[3].ho_ten], [ho[4].ho_ten]))
			co = {(cc.ngay(r.ngay), r.ca) for r in ds}
			la("hai người sáu ca, một người một ca: thiếu đúng một, khớp số báo", (14 - len(co), sum(x["thieu"] for x in r1["thieu"])), (1, 1))

			r2 = dx.de_xuat(str(t), "d-km", bp)
			la("bấm lại: thay hết ca máy, không đẻ thêm", (r2["bo"], r2["da"], len(dong())), (r1["da"], r1["da"], len(ds)))
			sua = next(r for r in dong() if r.de_xuat and not frappe.db.exists(cc.DT_LICH, {"nhan_vien": nv[3], "ngay": r.ngay}))
			moi = cc.xep_doi(sua.name, None, nv[3])["ma"]
			nen._DA_TAO.append((cc.DT_LICH, moi))
			dx.de_xuat(str(t), "d-km", bp)
			la("ca máy mà người phụ trách đã đổi thì giữ", list(frappe.db.get_value(cc.DT_LICH, moi, ["nhan_vien", "de_xuat", "trang_thai"])), [nv[3], 0, cc.NHAP])
			la("vẫn chưa gửi ca nào", [r.name for r in dong() if r.trang_thai == cc.DA_GUI], [gui])

			cc.gui_lich(str(t), "d-km", bp)
			la("gửi rồi bấm lại thì không bỏ ca nào", (dx.de_xuat(str(t), "d-km", bp)["bo"], {r.trang_thai for r in dong() if r.name == moi}), (0, {cc.DA_GUI}))
		la("ngày đã qua hết thì nói rõ", _hen(t, bp), True)


def _hen(t, bp):
	with patch.object(cc, "_hom_nay", lambda: t + NGAY * 6):
		return "không còn ngày nào" in _loi(dx.de_xuat, str(t), "d-km", bp)


@ca("v1363 Đề xuất lịch gặp người đăng ký hai ca trùng giờ: vào ca đang thiếu người hơn, chỉ một ca")
def _dang_ky_trung():
	_hs, nv, bp, _ho, cd, t, them, dong = _bo(2)
	c = next(x for x in cd["ca"] if x["ma"] == "toi-km")
	s = next(x for x in cd["ca"] if x["ma"] == "sang-km")
	c["vao"] = s["vao"]
	them(0, 0, "sang-km", cc.DA_GUI)
	them(0, 1, "sang-km", cc.DANG_KY)
	them(0, 1, "toi-km", cc.DANG_KY)
	with patch.object(cc, "_cd", lambda: cd):
		la("nhận đúng một", dx._nhan_dang_ky(cd, bp, "d-km", t, t, (True, set(), set())), 1)
	la("ca còn thiếu người", [(r.ca, r.trang_thai) for r in dong() if r.nhan_vien == nv[1]], [("sang-km", cc.DANG_KY), ("toi-km", cc.NHAP)])


@ca("v1234 (Codex 1265) đề xuất lại giữa tuần: đã làm ba ca đầu tuần thì thêm tối đa ba ca, người toàn thời gian còn một ngày nghỉ")
def _giua_tuan():
	hs, _nv, bp, _ho, cd, t, them, dong = _bo(1)
	frappe.db.set_value(hs_m.DT, hs[0], "loai_nv", dx.TOAN_TG)
	them(-7, 0, "sang-km", cc.DA_GUI)
	for i in range(3):
		them(i, 0, "sang-km", cc.DA_GUI)
	with patch.object(cc, "_cd", lambda: cd), patch.object(tl, "_tai_khoan", lambda nvs: []), patch.object(tl, "_bao", lambda *a: None), patch.object(cc, "_hom_nay", lambda: t + NGAY * 2):
		r = dx.de_xuat(str(t), "d-km", bp)
	la("sáu ca, sáu ngày khác nhau", (r["da"], len({x.ngay for x in dong()}), len(dong())), (3, 6, 6))


@ca("v1234 chỗ còn thiếu sau khi gửi: còn nháp thì chưa hiện, gửi hết mới hiện; Chọn người xếp vào là Đã gửi ngay, đủ rồi thì chặn, người nghỉ và người báo bận không hiện")
def _con_thieu():
	_hs, nv, bp, _ho, cd, t, them, _dong = _bo(3)
	them(0, 0, "sang-km", cc.DA_GUI)
	nhap = them(1, 0, "sang-km", cc.NHAP)
	ma = dx._khoa_ban(nv[1], t)
	frappe.get_doc({"doctype": dx.DT_BAN, "khoa": ma, "nhan_vien": nv[1], "tuan": t, "ngay": frappe.as_json([str(t + NGAY * 2)])}).insert(ignore_permissions=True)
	nen._DA_TAO.append((dx.DT_BAN, ma))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_hom_nay", lambda: t - NGAY), patch.object(tl, "_tai_khoan", lambda nvs: []), patch.object(tl, "_bao", lambda *a: None):
		def man(tuan):
			return cc.xep_lich_xem(str(tuan), "d-km", bp)
		la("còn nháp", man(t)["con_thieu"], [])
		cc.gui_dong(cc.dong_lich({"name": nhap}))
		la("gửi hết: năm ngày thiếu ca sáng", [sum(x["thieu"] for x in b["thieu"]) for b in man(t)["con_thieu"]], [5])
		la("tuần này chỉ đường sang tuần sau", [(x["bo_phan"], x["so"]) for x in man(t - NGAY * 7)["thieu_sau"]], [(bp, 5)])
		la("ngày báo bận có trên màn Xếp lịch", man(t)["ban"], {nv[1]: [str(t + NGAY * 2)]})
		d = str(t + NGAY * 2)
		la("ai nhận được", sorted(x["nhan_vien"] for x in lt.nguoi_cho(bp, d, "sang-km", "d-km")), sorted([nv[0], nv[2]]))
		m = lt.xep_vao(bp, d, "sang-km", "d-km", nv[2])["ma"]
		nen._DA_TAO.append((cc.DT_LICH, m))
		la("Đã gửi ngay", frappe.db.get_value(cc.DT_LICH, m, "trang_thai"), cc.DA_GUI)
		dung("đủ rồi", "đủ người" in _loi(lt.xep_vao, bp, d, "sang-km", "d-km", nv[0]))


@ca("v1234 bản vá: chỉ ca Nháp sinh lúc máy lặp cũ mới mang dấu máy đề xuất; ca xếp tay và ca vừa đổi ngay trong lúc máy lặp, ca đã gửi không đụng (Codex 1265); chạy hai lần như một")
def _ban_va():
	_hs, _nv, bp, _ho, _cd1, t, them, _dong = _bo(2)
	may, gui, tay, sua = them(0, 0, "sang-km", cc.NHAP), them(1, 0, "sang-km", cc.DA_GUI), them(2, 1, "sang-km", cc.NHAP), them(3, 1, "sang-km", cc.NHAP)
	luc = frappe.utils.now_datetime().replace(microsecond=0)
	so = frappe.get_doc({"doctype": "Vagabond Tuan Lich", "khoa": "%s|%s" % (t, bp), "bo_phan": bp, "tuan": t, "lap_luc": luc, "lap_so": 2})
	so.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Vagabond Tuan Lich", so.name))

	def dat(ten, chu, sinh, sua_luc):
		frappe.db.sql("update `tabVagabond Lich Ca` set owner=%s, creation=%s, modified=%s where name=%s", (chu, sinh, sua_luc, ten))
	phut = datetime.timedelta(minutes=1)
	dat(may, "Administrator", luc, luc)
	dat(gui, "Administrator", luc, luc)
	dat(tay, "ql-1234@example.com", luc + phut, luc + phut)
	dat(sua, "Administrator", luc, luc + phut)
	la("đúng một ca", va.execute([so.name]), 1)
	la("dấu", [frappe.db.get_value(cc.DT_LICH, x, "de_xuat") for x in (may, gui, tay, sua)], [1, 0, 0, 0])
	la("chạy lại", (va.execute([so.name]), va.execute([])), (1, 0))
	frappe.db.set_value("Vagabond Tuan Lich", so.name, "lap_so", 0)
	la("nhiều hơn số sổ ghi thì để nguyên", va.execute([so.name]), 0)
