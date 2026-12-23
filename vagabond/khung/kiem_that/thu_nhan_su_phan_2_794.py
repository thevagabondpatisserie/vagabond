"""Ca bench v794: khoá kỳ công, lượt gửi tệp tính lương, phiếu biến động nhân sự và phép đã dùng
từ iPOS trên ERPNext thật.

Chỉ dùng tháng rất cũ (2001, trước khi tiệm có dữ liệu) cho kỳ công, người giả của ca (_nguoi, @example.com) cho phiếu
và phép. Không gửi email thật (_gui_email được thay), không đọc, không sửa bản ghi thật.
"""

import base64
import contextlib
import datetime
import io
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import bang_ns
from vagabond import bien_dong_ns as bd
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import luong_ky as lk
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi

THANG = "2001-03"  # bảng công không nhận tháng tương lai; 2001 không có dữ liệu thật


@contextlib.contextmanager
def _so_rieng():
	"""Khoá kỳ là chụp số cả tiệm (v944): trong ca thì hai nguồn số chỉ đọc phạm vi rỗng, không đọc nhân viên khác."""
	goc, goc_tep = bang_ns.du_lieu, lk.du_lieu_tep
	with patch.object(bang_ns, "du_lieu", lambda t, *a, **k: goc(t, chi_ma=[], chi_nv=[])), \
			patch.object(lk, "du_lieu_tep", lambda t, *a, **k: goc_tep(t, chi_ma=[], chi_nv=[])):
		yield


def _luot(thang):
	return frappe.get_all(lk.DT, filters={"thang": thang}, fields=["name", "ban", "khoa", "trang_thai", "lan_thu", "loi", "ma_bam", "so_nguoi"],
		order_by="ban asc")


@ca("v794 khoá kỳ trên ERPNext thật (tháng cũ 2001): khoá tạo dòng kỳ, bản 1 và đúng một lượt gửi; bấm lại không tăng bản; mở rồi khoá lại thành bản 2, lượt mới; tự khoá ngày 2 bỏ qua kỳ đã từng khoá")
@_so_rieng()
def _khoa_ky():
	from vagabond import cham_cong as cc
	la("chưa có kỳ của tháng giả", frappe.db.exists(cc.DT_KY, {"thang": THANG}), None)
	k1 = lk.dat_khoa(THANG, 1, frappe.session.user)
	la("khoá lần đầu", (k1["khoa"], k1["ban"], k1["doi"]), (1, 1, 1))
	l1 = _luot(THANG)
	la("một lượt Chờ gửi", [(r.ban, r.khoa, r.trang_thai) for r in l1], [(1, THANG + ":1", lk.CHO_GUI)])
	k2 = lk.dat_khoa(THANG, 1, frappe.session.user)
	la("bấm lại không đổi", (k2["ban"], k2["doi"], len(_luot(THANG))), (1, 0, 1))
	la("xếp gửi lại cùng bản không tạo dòng mới", lk.xep_gui(THANG, 1), None)
	lk.dat_khoa(THANG, 0, frappe.session.user)
	la("mở khoá giữ số bản", frappe.db.get_value(cc.DT_KY, {"thang": THANG}, ["khoa", "ban"]), (0, 1))
	kq = lk.tu_khoa(chi_ma=[], hom_nay="2001-04-02")
	la("máy không khoá chồng kỳ Kế toán đã mở để sửa", (kq.get("thang"), kq.get("bo_qua")), (THANG, 1))
	k3 = lk.dat_khoa(THANG, 1, frappe.session.user)
	la("khoá lại là bản 2", k3["ban"], 2)
	la("hai lượt, mỗi bản một", [(r.ban, r.trang_thai) for r in _luot(THANG)], [(1, lk.CHO_GUI), (2, lk.CHO_GUI)])
	t = "2001-05"
	kq = lk.tu_khoa(chi_ma=[], hom_nay="2001-06-02")
	la("tự khoá tháng chưa từng khoá", (kq.get("thang"), kq.get("khoa"), kq.get("ban")), (t, 1, 1))
	la("ghi máy tự khoá", frappe.db.get_value(cc.DT_KY, {"thang": t}, "tu_dong"), 1)
	la("trước ngày khoá thì chưa làm", lk.tu_khoa(chi_ma=[], hom_nay="2001-06-01").get("thang"), None)


@ca("v794 lượt gửi trên ERPNext thật: bản cũ sau khi khoá lại thì Không gửi; thiếu email Phòng Nhân sự thì Lỗi; đủ thì Đang gửi kèm mã băm tệp; gửi hai lần chỉ một thư; Gửi lại tăng lần gửi")
@_so_rieng()
def _gui():
	from vagabond import onboard as ob_m
	lk.dat_khoa(THANG, 1, frappe.session.user)
	lk.dat_khoa(THANG, 0, frappe.session.user)
	lk.dat_khoa(THANG, 1, frappe.session.user)
	l = _luot(THANG)
	thu = []
	tep, so_nguoi = lk.lam_tep(THANG, 2)
	dung("tệp Excel dựng được trên ERPNext thật", tep[:2] == b"PK" and so_nguoi >= 0)

	def gia_gui(nhan, cc_list, thang, ban, so_nguoi, tep, ten):
		thu.append((tuple(nhan), thang, ban, len(tep)))
		return None

	from vagabond import cham_cong as cc
	cd_goc = cc._cd
	cdo_goc = ob_m._cai_dat

	def cd_moc():
		return dict(cd_goc(), gui_luong_tu="2000-01")

	with patch.object(lk, "_gui_email", gia_gui), patch.object(lk, "_bao", lambda doc: None), patch.object(cc, "_cd", cd_moc):
		la("bản 1 cũ không gửi", lk.gui_mot(l[0].name), lk.KHONG_GUI)
		with patch.object(ob_m, "_cai_dat", lambda: dict(cdo_goc(), email_phong_nhan_su=[])):
			la("thiếu email", lk.gui_mot(l[1].name), lk.LOI)
		dung("lỗi ghi rõ", "Chưa có email Phòng Nhân sự" in (frappe.db.get_value(lk.DT, l[1].name, "loi") or ""))
		frappe.db.set_value(lk.DT, l[1].name, "trang_thai", lk.CHO_GUI)
		with patch.object(ob_m, "_cai_dat", lambda: dict(cdo_goc(), email_phong_nhan_su=["pns-gia@example.com"])):
			lk.gui_mot(l[1].name)
			la("lần một không lỗi", frappe.db.get_value(lk.DT, l[1].name, "loi"), "")
			lk.gui_mot(l[1].name)
	r = frappe.db.get_value(lk.DT, l[1].name, ["trang_thai", "ma_bam", "nguoi_nhan"], as_dict=True)
	la("đúng một thư", [(x[0], x[1], x[2]) for x in thu], [(("pns-gia@example.com",), THANG, 2)])
	dung("tệp có nội dung", thu[0][3] > 1000)
	la("chưa có hàng đợi thì chưa phải đã gửi", r.trang_thai, lk.DANG_GUI)
	la("mã băm 64 ký tự", len(r.ma_bam or ""), 64)
	with patch.object(lk, "_xep", lambda ten: None):
		frappe.db.set_value(lk.DT, l[1].name, "trang_thai", lk.LOI)
		kq = lk.gui_lai(THANG)
	la("Gửi lại", (kq.get("ok"), frappe.db.get_value(lk.DT, l[1].name, ["trang_thai", "lan_thu"])), (1, (lk.CHO_GUI, 2)))


def _tep_phep(dong):
	from openpyxl import Workbook
	wb = Workbook()
	ws = wb.active
	ws.append(["Họ tên", "Email", "Số ngày phép đã dùng"])
	for d in dong:
		ws.append(d)
	b = io.BytesIO()
	wb.save(b)
	return "data:application/xlsx;base64," + base64.b64encode(b.getvalue()).decode()


def _cd_co_phep(goc):
	def cd():
		d = dict(goc())
		ds = [x for x in (d.get("loai_nghi") or []) if x.get("ma") != "phep_kt794"]
		ds.append({"ma": "phep_kt794", "ten": "Phép thử 794", "co_luong": 1, "ngay_nam": 12, "toi_da_thang": 3, "ap_dung": "tat_ca", "hoat_dong": 1})
		d["loai_nghi"] = ds
		return d
	return cd


@ca("v794 phép đã dùng từ iPOS trên ERPNext thật: ghi vào hồ sơ của ca, cộng vào đã dùng của năm, ghi lại thay số cũ, chạy lại Giữ nguyên, email lạ Không thấy")
def _phep():
	from vagabond import cham_cong as cc
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, ho = _nguoi("PH" + tag, 2)
	em = [frappe.db.get_value(hs_m.DT, x, "email") for x in hs]
	NAM = hs_m._hom_nay().year
	with patch.object(cc, "_cd", _cd_co_phep(cc._cd)):
		tep = _tep_phep([["A", em[0], 2.5], ["B", em[1], 0], ["C", "khong-co-%s@example.com" % tag, 1]])
		kq = ch.lam_nhap_phep(tep, "phep_kt794", NAM, chi_hs=hs)
		la("kết quả: 0 ngày khi chưa có số là Giữ nguyên", sorted(d["kq"] for d in kq["dong"]), sorted([ch.PH_SE_GHI, ch.PH_GIU, ch.PH_KHONG_THAY]))
		la("ghi 1", kq["da_ghi"], 1)
		la("đọc lại", yc.phep_ngoai(nv[0], "phep_kt794", NAM), 2.5)
		la("năm khác 0", yc.phep_ngoai(nv[0], "phep_kt794", NAM - 1), 0.0)
		ln = [x for x in cc._cd()["loai_nghi"] if x["ma"] == "phep_kt794"][0]
		p = yc.phep_loai(nv[0], ln, cc.ngay("%d-06-10" % NAM))
		la("cộng vào đã dùng năm", (p.get("ngoai"), p.get("da_nam")), (2.5, 2.5))
		la("chạy lại Giữ nguyên", ch.lam_nhap_phep(tep, "phep_kt794", NAM, chi_hs=hs)["da_ghi"], 0)
		ch.lam_nhap_phep(_tep_phep([["A", em[0], 4]]), "phep_kt794", NAM, chi_hs=hs)
		la("ghi lại thay số cũ", yc.phep_ngoai(nv[0], "phep_kt794", NAM), 4.0)
	dung("nhật ký", "Nhập phép đã dùng từ iPOS" in (frappe.db.get_value(hs_m.DT, hs[0], "nhat_ky") or ""))
	_ = ho


@ca("v794 phiếu biến động trên ERPNext thật: đổi chức vụ tới hạn thì duyệt là áp vào hồ sơ; một người một phiếu mở; nghỉ việc duyệt thì Nhân viên Left, ngày nghỉ đúng; huỷ phiếu đã áp bị chặn; chỉ người của ca")
def _bien_dong():
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, _ho = _nguoi("BD" + tag, 2)
	hn = str(bd._hom_nay())
	loai_nv = [x for x in ("Toàn thời gian", "Bán thời gian") if x != frappe.db.get_value(hs_m.DT, hs[0], "loai_nv")]
	p_dm = patch.object(bd, "chon_danh_muc", _danh_muc_gia)
	p_dm.start()
	try:
		_bien_dong_trong(hs, nv, hn, loai_nv)
	finally:
		p_dm.stop()


def _danh_muc_gia():
	"""Codex #744: danh mục của ca, không đọc chi nhánh từ hồ sơ thật trên site."""
	return {"chuc_vu": {"Nhân viên": "Nhân viên"}, "loai_nv": {"Toàn thời gian": "Toàn thời gian", "Bán thời gian": "Bán thời gian"},
		"bo_phan": {}, "chi_nhanh": {"Điểm Kiểm Thử 794": "Điểm Kiểm Thử 794"}}


def _bien_dong_trong(hs, nv, hn, loai_nv):
	r = bd.tao(hs[0], bd.DOI, json.dumps({"ngay_hieu_luc": hn, "ly_do": "Thử đổi", "loai_nv": loai_nv[0]}))
	nen._DA_TAO.append((bd.DT, r["ma"]))
	try:
		bd.tao(hs[0], bd.NGHI, json.dumps({"ngay_hieu_luc": hn, "ly_do": "Thử"}))
		dung("phiếu thứ hai phải bị chặn", False)
	except frappe.ValidationError:
		pass
	x = bd.xu_ly(r["ma"], "duyet")
	la("duyệt tới hạn thì áp", x["tt"], bd.AP)
	la("hồ sơ đổi loại nhân viên", frappe.db.get_value(hs_m.DT, hs[0], "loai_nv"), loai_nv[0])
	try:
		bd.xu_ly(r["ma"], "huy")
		dung("huỷ phiếu đã áp phải bị chặn", False)
	except (frappe.ValidationError, frappe.PermissionError):
		pass
	r2 = bd.tao(hs[1], bd.NGHI, json.dumps({"ngay_hieu_luc": hn, "ly_do": "Thử nghỉ", "ngay_bao": hn}))
	nen._DA_TAO.append((bd.DT, r2["ma"]))
	la("nghỉ việc hôm nay chưa tới hạn áp", bd.xu_ly(r2["ma"], "duyet")["tt"], bd.DUYET)
	la("Nhân viên vẫn đang làm tới hết ngày cuối", frappe.db.get_value("Employee", nv[1], "status"), "Active")
	frappe.db.set_value(bd.DT, r2["ma"], "ngay_hieu_luc", frappe.utils.add_days(hn, -1))
	bd.ap_den_han(chi_ma=[], chi_phieu=[r2["ma"]])
	la("áp nghỉ việc", frappe.db.get_value(bd.DT, r2["ma"], "trang_thai"), bd.AP)
	e = frappe.db.get_value("Employee", nv[1], ["status", "relieving_date"], as_dict=True)
	la("Nhân viên đã nghỉ", (e.status, str(e.relieving_date)), ("Left", str(frappe.utils.add_days(hn, -1))))
	la("áp lại không làm gì", bd.ap(r2["ma"], chi_ma=[]), "")


@ca("v794 Codex #744 trên ERPNext thật: duyệt phiếu nghỉ việc ngày làm cuối tương lai KHÔNG bỏ ca; huỷ phiếu thì lịch còn nguyên; áp tới hạn mới bỏ ca sau ngày làm cuối")
def _huy_giu_lich():
	from vagabond import cham_cong as cc
	from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, _ho = _nguoi("HL" + tag, 1)
	cd = _cd_ca("203.0.113.249")
	hn = bd._hom_nay()
	cuoi = str(hn + datetime.timedelta(days=1))
	ngay_ca = str(hn + datetime.timedelta(days=3))
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), \
			patch.object(bd, "chon_danh_muc", _danh_muc_gia):
		lich = cc._xep_them(ngay_ca, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, lich))
		r = bd.tao(hs[0], bd.NGHI, json.dumps({"ngay_hieu_luc": cuoi, "ly_do": "Thử huỷ", "ngay_bao": str(hn)}))
		nen._DA_TAO.append((bd.DT, r["ma"]))
		la("duyệt chưa tới hạn", bd.xu_ly(r["ma"], "duyet")["tt"], bd.DUYET)
		la("duyệt không bỏ ca", frappe.db.get_value(cc.DT_LICH, lich, "trang_thai"), cc.NHAP)
		la("huỷ phiếu", bd.xu_ly(r["ma"], "huy")["tt"], bd.HUY)
		la("lịch còn nguyên sau huỷ", frappe.db.get_value(cc.DT_LICH, lich, "trang_thai"), cc.NHAP)
		r2 = bd.tao(hs[0], bd.NGHI, json.dumps({"ngay_hieu_luc": cuoi, "ly_do": "Thử áp", "ngay_bao": str(hn)}))
		nen._DA_TAO.append((bd.DT, r2["ma"]))
		bd.xu_ly(r2["ma"], "duyet")
		frappe.db.set_value(bd.DT, r2["ma"], "ngay_hieu_luc", str(hn - datetime.timedelta(days=1)))
		bd.ap_den_han(chi_ma=[lich], chi_phieu=[r2["ma"]])
		la("áp tới hạn thì bỏ ca Nháp sau ngày làm cuối", frappe.db.exists(cc.DT_LICH, lich), None)


def _dg_gia(hs, tt, luong, ngay):
	# onboard là ô duy nhất trên đánh giá thử việc: mỗi bản giả một mã riêng của ca.
	d = frappe.get_doc({"doctype": "Vagabond Danh Gia Thu Viec", "onboard": "OB-GIA-794-" + uuid.uuid4().hex[:8], "ho_so": hs, "trang_thai": tt,
		"ket_qua": "Đạt", "luong_chinh_thuc": luong, "ngay_chinh_thuc": ngay})
	d.flags.vgb_thu_viec = True
	d.insert(ignore_permissions=True, ignore_links=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d.name


@ca("v794 Codex #744 vòng 2 trên ERPNext thật: nguồn lương chỉ lấy đánh giá thử việc đã duyệt (bản chờ duyệt mới hơn bị bỏ qua) và luôn là lương tháng")
def _dg_da_duyet():
	tag = uuid.uuid4().hex[:5]
	hs, _nv, _bp, _ho = _nguoi("DG" + tag, 1)
	hn = str(bd._hom_nay())
	_dg_gia(hs[0], "Hoàn tất", 8500000, frappe.utils.add_days(hn, -10))
	_dg_gia(hs[0], "Chờ duyệt", 9900000, frappe.utils.add_days(hn, -5))
	_dg_gia(hs[0], "Đã duyệt", 9700000, frappe.utils.add_days(hn, 20))
	ng = bd.nguon_luong(hs[0])
	la("một nguồn đánh giá", len(ng["dg"]), 1)
	la("đánh giá đã duyệt, đã tới ngày", (ng["dg"][0][1]["luong"], ng["dg"][0][1]["cach_luong"]), (8500000, "Theo tháng"))
	la("lương hiện tại", bd.luong_hien_tai(None, hs[0])["luong"], 8500000)


@ca("v796 Codex #746 trên ERPNext thật: áp phiếu chuyển bộ phận đổi cả tài khoản app của người đó (bộ phận dùng để lọc việc sản xuất, chọn người nhận yêu cầu)")
def _chuyen_bo_phan_tai_khoan():
	from vagabond import bo_phan_ns as bpn
	from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _bo_phan_rieng
	if not bpn._co_o_user():
		dung("site không có ô bộ phận trên tài khoản, không có gì để đồng bộ", True)
		return
	tag = uuid.uuid4().hex[:5]
	hs, nv, bp_cu, _ho = _nguoi("CB" + tag, 1)
	bp_moi = _bo_phan_rieng("CBM" + tag)
	em = "cb%s@example.com" % tag
	u = frappe.get_doc({"doctype": "User", "email": em, "first_name": "Kiểm Thử CB " + tag, "send_welcome_email": 0, "enabled": 0})
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	frappe.db.set_value("User", em, "custom_phong_ban", bp_cu, update_modified=False)
	frappe.db.set_value(hs_m.DT, hs[0], "nguoi_dung", em, update_modified=False)
	frappe.db.set_value("Employee", nv[0], "user_id", em, update_modified=False)
	dm = dict(_danh_muc_gia(), bo_phan={bp_cu: bp_cu, bp_moi: bp_moi})
	with patch.object(bd, "chon_danh_muc", lambda: dm):
		r = bd.tao(hs[0], bd.DOI, json.dumps({"ngay_hieu_luc": str(bd._hom_nay()), "ly_do": "Thử chuyển bộ phận", "bo_phan": bp_moi}))
		nen._DA_TAO.append((bd.DT, r["ma"]))
		la("duyệt tới hạn thì áp", bd.xu_ly(r["ma"], "duyet")["tt"], bd.AP)
	la("hồ sơ sang bộ phận mới", frappe.db.get_value(hs_m.DT, hs[0], "bo_phan"), bp_moi)
	la("Nhân viên sang bộ phận mới", frappe.db.get_value("Employee", nv[0], "department"), bp_moi)
	la("tài khoản app sang bộ phận mới", frappe.db.get_value("User", em, "custom_phong_ban"), bp_moi)
