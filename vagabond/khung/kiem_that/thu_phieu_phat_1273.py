"""Ca bench v1273: phiếu phạt chỉ ghi lỗi trên ERPNext thật: quyền theo bộ phận, duyệt, nhân viên xem.

Người, bộ phận, tài khoản, dòng lịch đều do ca tạo (_nguoi, @example.com). Cài đặt chấm công dùng bản giả.
"""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import bien_dong_ns as bd
from vagabond import cham_cong as cc
from vagabond import ho_so_nhan_su as hs_m
from vagabond import phieu_phat_ns as pp
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi


def _tk(ten):
	u = "%s@example.com" % ten
	frappe.get_doc({"doctype": "User", "email": u, "first_name": "Tài khoản thử", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u))
	return u


def _chan(ten, fn, *a):
	diem = "pp_chan"
	frappe.db.savepoint(diem)
	try:
		fn(*a)
	except (frappe.ValidationError, frappe.PermissionError):
		frappe.db.rollback(save_point=diem)
		frappe.clear_messages()
		return
	dung(ten + " phải bị chặn", False)


def _du(loi=pp.MUON, ngay=None, **them):
	return json.dumps(dict({"loi": loi, "ngay": ngay or str(bd._hom_nay()), "mo_ta": "Việc thử"}, **them))


@ca("v1273 phiếu phạt trên ERPNext thật: quản lý chỉ lập cho bộ phận mình, không tự duyệt, không lập cho mình; Kế toán duyệt thì nhân viên mới thấy; người khác không thấy, không phản hồi thay; huỷ phải có lý do; lương, phép không đổi")
def _luong():
	goc, tag = frappe.session.user, uuid.uuid4().hex[:5]
	hs, nv, bp, _ho = _nguoi("PA" + tag, 3)
	hs2, _nv2, bp2, _ho2 = _nguoi("PB" + tag, 1)
	ql, u0, u1 = _tk("ppql" + tag), _tk("ppa" + tag), _tk("ppb" + tag)
	for ma, u in ((hs[0], u0), (hs[1], u1), (hs[2], ql)):
		frappe.db.set_value(hs_m.DT, ma, "nguoi_dung", u)
	cd = _cd(quyen={ql: {"nhan_vien": 1, "bo_phan": [bp]}})
	luong_truoc = bd.luong_hien_tai(nv[0], hs[0])
	bang = ("Vagabond Yeu Cau Nhan Su", "Vagabond Bien Dong NS")
	dem_truoc = [frappe.db.count(t, {"nhan_vien": nv[0]}) for t in bang]
	with patch.object(cc, "_cd", lambda: cd), patch.object(pp, "_cd", lambda: pp.lay_cd({})):
		try:
			frappe.set_user(ql)
			r = pp.tao(hs[0], _du())
			nen._DA_TAO.append((pp.DT, r["ma"]))
			la("quản lý lập thì chờ duyệt", r["tt"], pp.CHO)
			_chan("lập trùng cùng lỗi cùng ngày", pp.tao, hs[0], _du())
			_chan("lập cho bộ phận khác", pp.tao, hs2[0], _du())
			_chan("lập cho chính mình", pp.tao, hs[2], _du())
			_chan("quản lý duyệt", pp.xu_ly, r["ma"], "duyet")
			man = [x for x in bd.ds()["dong"] if x["loai"] == pp.LOAI]
			la("màn của quản lý", [(x["ma"], x["tt"], x["duyet_duoc"], x["huy_duoc"]) for x in man], [(r["ma"], pp.CHO, 0, 1)])
			frappe.set_user(u0)
			_chan("nhân viên mở màn quản lý", bd.ds)
			_chan("nhân viên lập phiếu", pp.tao, hs[1], _du())
			_chan("phản hồi phiếu chưa duyệt", pp.phan_hoi, r["ma"], "")
			la("nhân viên chưa thấy phiếu chờ duyệt", (pp.cua_nguoi(nv[0]), pp.viec(set())), ([], []))

			frappe.set_user(goc)
			_chan("màn cũ", pp.xu_ly, r["ma"], "duyet", "", 7)
			la("kế toán duyệt", pp.xu_ly(r["ma"], "duyet", "", 0)["tt"], pp.DUYET)
			_chan("duyệt lần hai", pp.xu_ly, r["ma"], "duyet")
			_chan("huỷ phiếu đã duyệt không lý do", pp.xu_ly, r["ma"], "huy", " ")

			frappe.set_user(u1)
			_chan("người khác phản hồi thay", pp.phan_hoi, r["ma"], "Thử")
			la("hồ sơ người khác không có phiếu", hs_m.cua_toi()["phieu_phat"], [])
			frappe.set_user(u0)
			la("việc cần làm của nhân viên", [x["mo"] for x in pp.viec(set())], ["phieu_cua_toi"])
			la("thấy ở hồ sơ của tôi", [(x["ma"], x["da_xem"]) for x in hs_m.cua_toi()["phieu_phat"]], [(r["ma"], 0)])
			la("đã xem", pp.phan_hoi(r["ma"], "")["phieu"][0]["da_xem"], 1)
			la("hết việc", pp.viec(set()), [])
			la("ý kiến", pp.phan_hoi(r["ma"], "Kẹt xe")["phieu"][0]["y_kien"], "Kẹt xe")

			frappe.set_user(ql)
			x = [x for x in bd.ds()["dong"] if x["ma"] == r["ma"]][0]
			la("quản lý đọc ý kiến, số phiếu trong năm", (x["y_kien"], x["so_nam"], x["huy_duoc"]), ("Kẹt xe", 1, 0))
			frappe.set_user(goc)
			la("huỷ có lý do", pp.xu_ly(r["ma"], "huy", "Lập nhầm")["tt"], pp.HUY)
			la("nhân viên thấy lý do huỷ", [(x["tt"], x["huy_vi"]) for x in pp.cua_nguoi(nv[0])], [(pp.HUY, "Lập nhầm")])
			r2 = pp.tao(hs[0], _du())
			nen._DA_TAO.append((pp.DT, r2["ma"]))
			la("kế toán lập thì ghi nhận luôn, phiếu huỷ không chặn lập lại", r2["tt"], pp.DUYET)
			_chan("sửa thẳng trên Desk", frappe.get_doc(pp.DT, r2["ma"]).save)
		finally:
			frappe.set_user(goc)
	la("lương không đổi", bd.luong_hien_tai(nv[0], hs[0]), luong_truoc)
	la("không sinh đơn nghỉ hay phiếu biến động", [frappe.db.count(t, {"nhan_vien": nv[0]}) for t in bang], dem_truoc)


@ca("v1273 gợi ý từ chấm công trên ERPNext thật: đi muộn và nghỉ không đơn được soạn sẵn, quên Ra ca thì không; lập xong hết gợi ý; bộ phận khác không thấy")
def _goi_y():
	with patch.object(pp, "_cd", lambda: pp.lay_cd({})):
		_goi_y_chay()


def _goi_y_chay():
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp, ho = _nguoi("PG" + tag, 3)
	cd = _cd()
	bg = datetime.datetime.combine(bd._hom_nay(), datetime.time(9, 0))
	qua = bd._hom_nay() - datetime.timedelta(days=1)
	ma = []
	for h in ho:
		d = cc.dong_moi(qua, h, cd["ca"][0], "d-km", cc.DA_GUI)
		nen._DA_TAO.append((cc.DT_LICH, d.name))
		ma.append(d.name)
	frappe.db.set_value(cc.DT_LICH, ma[0], {"vao_luc": "%s 06:25:00" % qua, "ra_luc": "%s 14:30:00" % qua})
	frappe.db.set_value(cc.DT_LICH, ma[2], {"vao_luc": "%s 06:25:00" % qua})
	ds = pp.lam_goi_y({bp}, ma, cd, bg)
	la("hai gợi ý", sorted((x["lich"], x["loi"], x["ho_so"]) for x in ds), sorted([(ma[0], pp.MUON, hs[0]), (ma[1], pp.NGHI, hs[1])]))
	la("bộ phận khác", pp.lam_goi_y({"Bộ phận khác " + tag}, ma, cd, bg), [])
	x = [x for x in ds if x["lich"] == ma[0]][0]
	r = pp.tao(x["ho_so"], json.dumps(x))
	nen._DA_TAO.append((pp.DT, r["ma"]))
	la("phiếu nối đúng dòng lịch", frappe.db.get_value(pp.DT, r["ma"], "lich_ca"), ma[0])
	la("hết gợi ý việc đã lập", [y["lich"] for y in pp.lam_goi_y({bp}, ma, cd, bg)], [ma[1]])
	pp.xu_ly(r["ma"], "huy", "Có lý do chính đáng")
	la("phiếu đã huỷ không gợi ý lại", [y["lich"] for y in pp.lam_goi_y({bp}, ma, cd, bg)], [ma[1]])


nen.cai_dat_rieng_cho_tep(__name__, cc.DT_CD)
