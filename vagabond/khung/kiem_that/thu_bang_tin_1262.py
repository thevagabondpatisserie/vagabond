# -*- coding: utf-8 -*-
"""Bench v1262, v1271: Bảng thông báo và thưởng bếp nộp giấy, chạy THẬT: soạn món phải ghi từ Yêu cầu sản xuất, khớp ảnh, hai người giành một món, soạn phiếu thưởng nháp
đúng người, đúng tiền, một lần, không vượt trần, không ghi sổ. Người, bộ phận, tờ giấy đều do ca tạo; cài đặt thưởng ở bản riêng."""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import flt, getdate

from vagabond import bang_tin as B, cham_cong as cc, de_nghi_chi as dc, giay_nop as N, giay_nop_thuan as T, ttnb_thuong
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk


def _chan(nhan, ham, chu=""):
	try:
		ham()
	except (frappe.ValidationError, frappe.PermissionError) as e:
		dung("%s: %s" % (nhan, e), chu in str(e))
	else:
		dung(nhan + ": phải chặn", False)


def _la_ai(u, ham):
	cu = frappe.session.user
	frappe.set_user(u)
	try:
		return ham()
	finally:
		frappe.set_user(cu)


def _don(dt, loc):
	for ten in frappe.get_all(dt, filters=loc, pluck="name", limit_page_length=0):
		if (dt, ten) not in _DA_TAO:
			_DA_TAO.append((dt, ten))


def _bom(ma, me, dong):
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": nen.cong_ty(), "quantity": me, "is_active": 1, "is_default": 1, "rm_cost_as_per": "Valuation Rate",
		"items": [{"item_code": m, "qty": q, "uom": frappe.db.get_value("Item", m, "stock_uom")} for m, q in dong]})
	b.insert()
	_DA_TAO.append(("BOM", b.name))
	b.submit()


@ca("v1271 thật: phiếu Yêu cầu sản xuất ra món phải ghi, bánh, món không cần ghi mà không ai in giấy; soạn lại không thêm dòng; phiếu dừng thì bỏ món chưa ai nhận; ảnh sổ tay khớp theo tên; hai người giành một món thì người sau bị chặn")
def _giay():
	from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import vao_nhom_nl
	from vagabond.khung.kiem_that.thu_giay_bep_929 import _btp, _ma_btp
	from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
	from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu

	tag = uuid.uuid4().hex[:6].upper()
	bep, a, b = "Bếp Giả " + tag, _tk("a1262", ["Employee"]), _tk("b1262", ["Employee"])
	# Thứ Hai ở năm xa, để không đọc phiếu thật nào.
	nay = T.dau_tuan(datetime.date(2097, 1, 15) + datetime.timedelta(days=7 * (int(tag, 16) % 45)))
	bay = datetime.datetime.combine(nay, datetime.time(10))
	nvl = _mon_thu("KT1271-NVL-" + tag)
	vao_nhom_nl(nvl)
	kem, sot, them = (_btp(_ma_btp(), "%s Thu%s, %s thử%s" % (x, tag, y, tag)) for x, y in (("Cream", "kem"), ("Sauce", "xốt"), ("Dough", "bột")))
	banh, moi = _mon_thu("KT1271-BANH-" + tag), _mon_thu("KT1271-MOI-" + tag)
	for m in (kem, sot):
		_bom(m, 1000, [(nvl, 500)])
	_bom(banh, 1, [(kem, 100), (sot, 1)])
	kho = _kho(nen.cong_ty(), "YC")

	def mr(*dong, **k):
		x = frappe.get_doc(dict({"doctype": "Material Request", "material_request_type": "Manufacture", "company": nen.cong_ty(), "transaction_date": frappe.utils.today(),
			"schedule_date": nay + datetime.timedelta(days=1), "set_warehouse": kho,
			"items": [{"item_code": m, "qty": q, "warehouse": kho, "schedule_date": nay + datetime.timedelta(days=1)} for m, q in dong]}))
		_luu(x)
		if not k.get("nhap"):
			x.submit()
		return x

	mr((banh, 10))
	mr((moi, 1))
	mr((banh, 100), nhap=1)
	la("phiếu của ngày, không cộng phiếu nháp", N._mon_phieu(nay), {banh: 10.0, moi: 1.0})
	mai = nay + datetime.timedelta(days=1)
	la("hôm sau không có gì", N._mon_phieu(mai), {})
	toi = mr((banh, 7), nhap=1)
	with patch.object(N, "now_datetime", lambda: bay + datetime.timedelta(hours=8)):
		toi.submit()
	la("lưu nháp trước, gửi 18 giờ: việc của ngày mai, không lọt khỏi cả hai ngày", (N._mon_phieu(nay), N._mon_phieu(mai)), ({banh: 10.0, moi: 1.0}, {banh: 7.0}))
	if frappe.get_meta("Item").has_field("custom_bep_phu_trach"):
		frappe.db.set_value("Item", kem, "custom_bep_phu_trach", "Bếp Pastry", update_modified=False)
		la("bếp của món", N._bep_cua_mon([kem]), {kem: "Bếp Pastry"})
	dong = lambda: {T.ma_cua(t): t.name for t in N.cac_to(nay, nay, [bep])}  # noqa: E731
	with nen.singles_rieng(N.DT_TH), patch.object(N, "cac_bep", lambda: [bep]), patch.object(N, "bep_cua_toi", lambda: [bep]), patch.object(N, "la_giam_doc", lambda: False), \
			patch.object(N, "_bep_cua_mon", lambda ds: {m: bep for m in ds}), patch.object(N, "now_datetime", lambda: bay), patch.object(N, "dang_doc_anh", lambda: 1):
		la("chưa soạn thì bảng nói đang soạn", [(g["chua"], g["phai"]) for g in _la_ai(a, N.cho_bang)], [(1, [])])
		N.lap_mon()
		_don(N.DT, {"bep": bep})
		la("một nửa số món còn lại trong tuần thì vẫn phải giao ít nhất một, món chưa có công thức trước", list(dong()), [moi])
		g = _la_ai(a, N.cho_bang)[0]
		la("bảng: phải ghi, bánh, không cần", (len(g["phai"]), "chưa có công thức" in g["phai"][0]["ten"], g["banh"], g["khong"]),
			(1, True, [frappe.db.get_value("Item", banh, "item_name")], sorted(N.T.ten_gon(frappe.db.get_value("Item", m, "item_name")) for m in (kem, sot))))
		# Thứ Bảy là ngày cuối: phải giao hết món còn lại.
		bay6 = bay + datetime.timedelta(days=5)
		with patch.object(N, "now_datetime", lambda: bay6), patch.object(N, "_mon_phieu", lambda d: {banh: 10.0, moi: 1.0}):
			N.lap_mon()
			N.lap_mon()
			_don(N.DT, {"bep": bep})
			la("thứ Bảy, soạn hai lần", sorted(T.ma_cua(t) for t in N.cac_to(bay6.date(), bay6.date(), [bep])), sorted([kem, moi]))
			frappe.db.delete(N.DT, {"bep": bep, "ngay": bay6.date()})
		x = mr((kem, 5000), (sot, 5000))
		N.lap_mon()
		_don(N.DT, {"bep": bep})
		la("ba món, sáu ngày: vẫn một món", list(dong()), [moi])
		with patch.object(N.T, "NGAY_TUAN", 1):
			N.lap_mon()
			_don(N.DT, {"bep": bep})
			la("đủ ba", sorted(dong()), sorted([kem, moi, sot]))
			_la_ai(a, lambda: N.danh_dau(dong()[kem], "nhan"))
			x.reload()
			x.update_status("Stopped")
			N.lap_mon()
			la("phiếu dừng: món còn cần cho bánh ở lại, món không cần nữa mà chưa ai nhận thì bỏ", sorted(dong()), sorted([kem, moi]))
		to = dong()
		_la_ai(b, lambda: _chan("người sau", lambda: N.danh_dau(to[kem], "nhan"), "vừa nhận"))
		_la_ai(b, lambda: _chan("thôi thay người khác", lambda: N.danh_dau(to[kem], "thoi"), "không phải bạn"))
		_la_ai(b, lambda: _chan("nhân viên tự ghi đã nộp", lambda: N.danh_dau(to[moi], "nop"), "quản lý bếp"))
		giay = lambda t, **k: dict({"loai": "can_me", "ngay": None, "ten": t, "ma_btp": "", "viet": True}, **k)  # noqa: E731
		g = frappe.get_doc({"doctype": N.DT_GIAY, "luc": bay + datetime.timedelta(hours=5), "trang_thai": "Đã đọc", "so_anh": 1,
			"kq": json.dumps([giay("KEM thu%s" % tag), giay("Dough Thu%s" % tag), giay("Sauce Thu%s" % tag, viet=False)])})
		g.flags.vgb_giay_bep = True
		g.insert(ignore_permissions=True)
		_DA_TAO.append((N.DT_GIAY, g.name))
		la("sổ tay viết nửa tên: một món được giao, một món ghi thêm; chạy lại không khớp nữa", (N.khop_gan_day([g.name]), N.khop_gan_day([g.name])), (2, 0))
		_don(N.DT, {"bep": bep})
		to = {T.ma_cua(t): t for t in N.cac_to(nay, nay, [bep])}
		la("ai đã ghi", {m: 1 if t.nop_luc else 0 for m, t in to.items()}, {kem: 1, moi: 0, them: 1})
		la("món ghi ngoài danh sách có dấu riêng", {m: t.them for m, t in to.items()}, {kem: 0, moi: 0, them: 1})
		la("có dấu lượt ảnh", [frappe.db.get_value(N.DT, to[m].name, "giay") for m in (kem, them)], [g.name] * 2)
		la("lần ghi gần nhất", {m: d for m, d in N._lan_ghi(nay).items() if m in (kem, them, moi)}, {kem: nay, them: nay})
		bang = _la_ai(a, N.cho_bang)[0]
		la("giao hai món, ghi một món được giao và một món khác: đủ, không đòi món còn lại", (bang["can"], bang["con"], [x["xong"] for x in bang["phai"]]), (2, 0, [1, 1]))
		frappe.db.set_value(N.DT, to[them].name, "nop_luc", bay + datetime.timedelta(days=3), update_modified=False)
		la("món khác mà nộp trễ thì ngày đó không đủ", T.dem_ngay(N.cac_to(nay, nay, [bep]), nay, bay + datetime.timedelta(days=4))["du"], 0)
		frappe.db.delete(N.DT, {"name": to[them].name})
		bang = _la_ai(a, N.cho_bang)[0]
		la("chưa ghi món khác: còn một, món chưa ghi đứng trước", (bang["can"], bang["con"], [x["xong"] for x in bang["phai"]]), (2, 1, [0, 1]))
		g2 = frappe.get_doc({"doctype": N.DT_GIAY, "luc": bay + datetime.timedelta(hours=6), "trang_thai": "Đã đọc", "so_anh": 1,
			"kq": json.dumps([giay("Bánh in sẵn", ma_btp=banh, thanh_pham=True), giay("Bánh lạ", ma_btp="KHONG-CO-" + tag, thanh_pham=True)])})
		g2.flags.vgb_giay_bep = True
		g2.insert(ignore_permissions=True)
		_DA_TAO.append((N.DT_GIAY, g2.name))
		la("phiếu cân mẻ thành phẩm tính theo mã bánh, mã lạ thì không", (N.khop_gan_day([g2.name]), N.khop_gan_day([g2.name])), (1, 0))
		_don(N.DT, {"bep": bep})
		la("bánh đó đã ghi", [(t.them, 1 if t.nop_luc else 0) for t in N.cac_to(nay, nay, [bep]) if T.ma_cua(t) == banh], [(1, 1)])
		_la_ai(a, lambda: _chan("món đã ghi", lambda: N.danh_dau(to[kem].name, "nhan"), "đã ghi"))
	with patch.object(N, "bep_cua_toi", lambda: []):
		_la_ai(a, lambda: _chan("bếp khác", lambda: N.danh_dau(to[moi].name, "nhan"), "Không thấy"))
	_chan("tạo dòng thẳng", lambda: frappe.get_doc({"doctype": N.DT, "ngay": nay, "bep": bep}).insert(ignore_permissions=True))
	_chan("tạo tin thẳng", lambda: frappe.get_doc({"doctype": B.DT, "tieu_de": "x"}).insert(ignore_permissions=True))


@ca("v1262 thật: phiếu thưởng nháp đúng người có công, đúng tiền, bấm hai lần một phiếu, huỷ rồi soạn lại được, vượt trần bị chặn, người thường bị chặn, không ghi sổ cái")
def _thuong():
	_hs, nv, bp, _ho = _nguoi("BT" + uuid.uuid4().hex[:5], 3)
	bep = "Bếp Giả " + uuid.uuid4().hex[:6]
	t2 = datetime.date(2001, 3, 5)
	for i in range(5):
		d = frappe.get_doc({"doctype": N.DT, "ngay": t2 + datetime.timedelta(days=i), "bep": bep, "loai": T.MON, "ten": "Kem giả", "mon": "[]",
			"khoa": "%s-%d" % (bep, i), "nop_luc": datetime.datetime(2001, 3, 5 + i, 18)})
		d.flags.vgb_to_nop = True
		d.insert(ignore_permissions=True)
		_DA_TAO.append((N.DT, d.name))
	goc = frappe.get_all
	so_gl = frappe.db.count("GL Entry")

	def ds(dt, *a, **k):
		# Hai người đầu có công trong tuần, người thứ ba chỉ có lịch.
		if dt == cc.DT_LICH:
			return [frappe._dict(nhan_vien=nv[0], vao_luc="2001-03-05 06:00:00", sua_vao=None), frappe._dict(nhan_vien=nv[1], vao_luc=None, sua_vao="06:00"), frappe._dict(nhan_vien=nv[2], vao_luc=None, sua_vao=None)]
		return goc(dt, *a, **k)

	gd = _tk("gd1262", ["AP Giám đốc"])
	with nen.singles_rieng(N.DT_TH), patch.object(N, "cac_bep", lambda: [bep]), patch.object(N, "_ten_bep", lambda x: bep if x == bp else ""), patch.object(N.frappe, "get_all", ds), \
			patch.object(N, "now_datetime", lambda: datetime.datetime(2001, 3, 12, 9)), patch.object(ttnb_thuong, "nowdate", lambda: "2001-03-12"):
		la("ba người trong bếp", len(N.nguoi_bep([bep])), 3)
		la("bật", _la_ai(gd, lambda: N.luu_thuong(1, str(t2), 2, 50000, 150000, 5))["du_tru"], 300000)
		_la_ai(_tk("nv1262", ["Employee"]), lambda: _chan("người thường xem", N.thuong, "giám đốc"))
		_la_ai(gd, lambda: _chan("tuần sau chưa hết hạn", lambda: N.soan_phieu("2001-03-12"), "chưa hết hạn"))
		luot, that = [], frappe.db.commit
		dem = lambda: (frappe.db.count(dc.DT, {"nguoi_tao": gd}), len(N.cai_dat()["da_soan"]))  # noqa: E731
		with patch.object(frappe.db, "commit", lambda *a, **k: (luot.append(dem()), that(*a, **k))):
			p = _la_ai(gd, lambda: N.soan_phieu(str(t2)))
		la("mỗi lượt ghi: có phiếu thì có dấu tuần, không lúc nào phiếu nằm lại một mình", sorted(set(luot)), [(0, 0), (1, 1)])
		_DA_TAO.append((dc.DT, p["phieu"]))
		doc = frappe.get_doc(dc.DT, p["phieu"])
		la("nháp, đúng loại, chưa vào lương", (doc.trang_thai, doc.loai_nghiep_vu, doc.thang_luong or ""), (dc.TT_NHAP, dc.NV_THUONG, ""))
		la("đúng hai người có công, đúng tiền", sorted((x.nhan_vien, flt(x.so_tien)) for x in doc.cac_khoan), sorted((x, 50000.0) for x in nv[:2]))
		la("bấm lần hai ra đúng phiếu cũ", _la_ai(gd, lambda: N.soan_phieu(str(t2))), {"phieu": p["phieu"], "cu": 1})
		la("màn giám đốc", [(x["dat"] if isinstance(x, dict) and "dat" in x else x["bep"][0]["dat"], x["so_nguoi"], x["da_chi"]) for x in _la_ai(gd, N.thuong)["tuan"]][0], (1, 2, 100000.0))
		frappe.db.set_value(dc.DT, p["phieu"], "trang_thai", dc.TT_HUY)
		p2 = _la_ai(gd, lambda: N.soan_phieu(str(t2)))
		_DA_TAO.append((dc.DT, p2["phieu"]))
		dung("huỷ rồi soạn lại được", p2["cu"] == 0 and p2["phieu"] != p["phieu"])
		frappe.db.set_value(dc.DT, p2["phieu"], "trang_thai", dc.TT_HUY)
		frappe.db.set_single_value(N.DT_TH, "tran", 99999)
		_la_ai(gd, lambda: _chan("vượt trần", lambda: N.soan_phieu(str(t2)), "vượt"))
	la("không ghi sổ cái", frappe.db.count("GL Entry"), so_gl)


@ca("v1262 thật: tin riêng chỉ người nhận và người ghim thấy; quản lý không ghim cho cả công ty hay bộ phận khác, không gỡ tin của giám đốc; gỡ thì mất khỏi bảng mà còn lưu")
def _tin():
	gd, ql, nhan, khac = _tk("gd2-1262", ["Giám đốc"]), _tk("ql1262", ["Employee"]), _tk("nhan1262", ["Employee"]), _tk("khac1262", ["Employee"])
	mai = str(getdate() + datetime.timedelta(days=1))
	khung = {"cong_ty": 1, "bo_phan": [{"ma": "BP-GIA", "ten": "x"}], "nguoi": [{"ma": nhan, "ten": "x", "bo_phan": "x"}]}
	tin = lambda u: sorted(x["ten"] for x in _la_ai(u, B.lay)["to"] if x.get("tin") and x["ten"].startswith("Kiểm 1262"))  # noqa: E731
	with patch.object(B, "khung_ghim", lambda: khung):
		_la_ai(gd, lambda: B.ghim("chung", "nguoi", None, nhan, "Kiểm 1262 riêng", "", mai))
		_la_ai(gd, lambda: B.ghim("chung", "cong_ty", None, None, "Kiểm 1262 chung", "", mai))
	_don(B.DT, {"tieu_de": ["like", "Kiểm 1262%"]})
	la("ai thấy gì", [tin(x) for x in (gd, nhan, khac)], [["Kiểm 1262 chung", "Kiểm 1262 riêng"]] * 2 + [["Kiểm 1262 chung"]])
	_la_ai(khac, lambda: _chan("nhân viên ghim", lambda: B.ghim("chung", "cong_ty", None, None, "x", "", mai), "giám đốc và quản lý"))
	ma = frappe.db.get_value(B.DT, {"tieu_de": "Kiểm 1262 chung"})
	with patch.object(B, "khung_ghim", lambda: dict(khung, cong_ty=0)), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {"BP-GIA"}, set())):
		_la_ai(ql, lambda: _chan("quản lý ghim cả công ty", lambda: B.ghim("chung", "cong_ty", None, None, "x", "", mai), "giám đốc ghim"))
		_la_ai(ql, lambda: _chan("quản lý ghim bộ phận khác", lambda: B.ghim("chung", "bo_phan", "BP-KHAC", None, "x", "", mai), "phụ trách"))
		_la_ai(ql, lambda: _chan("quản lý gỡ tin công ty", lambda: B.go(ma), "Không gỡ"))
	_la_ai(gd, lambda: B.go(ma))
	la("đã gỡ", (tin(khac), frappe.db.get_value(B.DT, ma, "go_boi")), ([], gd))


@ca("v1301 thật: Employee để trống user_id thì ô chọn Một nhân viên vẫn có người theo hồ sơ nhân sự, tin tới đúng người, đúng bộ phận; bếp đang trong ca được đếm để nhắc; tài khoản đã khoá, người đã nghỉ, bộ phận khác không lọt")
def _tai_khoan():
	from vagabond import ho_so_nhan_su as hs_m

	hs, nv, bp, ho = _nguoi("BU" + uuid.uuid4().hex[:5], 4)
	tk = [_tk("tk%d-1299" % i, ["Employee"]) for i in range(4)]
	for h, u in zip(hs, tk):
		frappe.db.set_value(hs_m.DT, h, "nguoi_dung", u)
	frappe.db.set_value("User", tk[2], "enabled", 0)
	frappe.db.set_value("Employee", nv[3], "status", "Inactive")
	la("Employee không gắn tài khoản, như trên app", [frappe.db.get_value("Employee", x, "user_id") for x in nv], [None] * 4)
	ql, mai = _tk("ql1299", ["Employee"]), str(getdate() + datetime.timedelta(days=1))
	with patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {bp}, set())):
		k = _la_ai(ql, B.khung_ghim)
		la("chọn được đúng hai người", sorted(x["ma"] for x in k["nguoi"]), sorted(tk[:2]))
		_la_ai(ql, lambda: B.ghim("chung", "nguoi", None, tk[0], "Kiểm 1299 riêng", "", mai))
		_la_ai(ql, lambda: B.ghim("chung", "bo_phan", bp, None, "Kiểm 1299 bếp", "", mai))
		_la_ai(ql, lambda: _chan("tài khoản đã khoá", lambda: B.ghim("chung", "nguoi", None, tk[2], "x", "", mai), "Chọn nhân viên"))
	_don(B.DT, {"tieu_de": ["like", "Kiểm 1299%"]})
	tin = lambda u: sorted(x["ten"] for x in _la_ai(u, B.lay)["to"] if x.get("tin") and x["ten"].startswith("Kiểm 1299"))  # noqa: E731
	la("ai thấy gì", [tin(tk[0]), tin(tk[1]), tin(ql)], [["Kiểm 1299 bếp", "Kiểm 1299 riêng"], ["Kiểm 1299 bếp"], ["Kiểm 1299 bếp", "Kiểm 1299 riêng"]])
	t = frappe._dict(pham_vi=B.NGUOI, nguoi=tk[0], bo_phan=None)
	la("quản lý đúng bộ phận mới gỡ được", (B._pv_cua(t, (False, False, {bp})), B._pv_cua(t, (False, False, {"BP-KHAC"}))), (True, False))
	ca_lam = [frappe._dict(nhan_vien=x, ngay=datetime.date(2001, 3, 5), gio_vao="06:00", gio_ra="14:30") for x in nv]
	with patch.object(cc, "dong_lich", lambda *a, **k: ca_lam), patch.object(N, "_ten_bep", lambda x: "Bếp Giả" if x == bp else ""):
		la("đếm được người bếp trong ca", sorted((x["u"], x["bep"]) for x in N._dang_ca(datetime.datetime(2001, 3, 5, 10))), sorted((u, "Bếp Giả") for u in tk[:2]))
