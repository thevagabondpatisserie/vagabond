# -*- coding: utf-8 -*-
"""v1369: bàn tự tính tiền trên điện thoại (anh Việt 01/01/2027).

Máy chủ trả thêm món trên hoá đơn, nhận thông tin hoá đơn công ty khách gõ, và
đóng lời "Xin tính tiền" khi bàn đã tự trả. Trang khách và màn quầy chạy thật ở
hanh_vi/goi_mon_ban_638.mjs, hanh_vi/goi_mon_quay_638.js.
"""

import contextlib
import traceback
import sys
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_shinhan_o2o_678 import _fr, _hd, _khach_ban, ck_ban, qr_chuyen_khoan, tai_khoan, tu_chot_ck, u

MST = "0100000001"
CTY = {"ok": 1, "ten": "CÔNG TY TNHH MẪU", "dia_chi": "1 Đường Mẫu, TP HCM"}
TRONG = {"vgb_xhd_mst": "", "vgb_xhd_ten": "", "vgb_xhd_dia_chi": "", "vgb_xhd_email": ""}


@ca("v1369 thuần: hoá đơn xem trên điện thoại đủ món, số giảm bằng tổng món trừ số phải trả, không âm")
def _mon():
	ds, giam = ck_ban.mon_cua_bill([{"item_name": "Trà mẫu", "qty": 2, "rate": 45000}, {"item_code": "M2", "qty": 1, "rate": 60000}], 140000)
	la("món", ds, [{"ten": "Trà mẫu", "sl": 2, "tien": 90000}, {"ten": "M2", "sl": 1, "tien": 60000}])
	la("giảm", giam, 10000)
	la("không âm", ck_ban.mon_cua_bill([{"item_name": "A", "qty": 1, "rate": 1000}], 1200)[1], 0)
	la("trống", ck_ban.mon_cua_bill(None, 0), ([], 0))


@ca("v1369 thuần: khách khai hoá đơn công ty: máy tra tên, địa chỉ; tra không ra thì phải gõ đủ; chỉ email cũng nhận; sai dạng thì nói, không ghi nửa vời")
def _doc():
	hoi = []
	def tra(m):
		hoi.append(m)
		return CTY
	o, loi = ck_ban.doc_hoa_don("0100 000 001", "ketoan@congty.vn", "", "", tra)
	la("đủ bốn ô từ mã số thuế", (o, loi, hoi), ({"vgb_xhd_mst": MST, "vgb_xhd_ten": CTY["ten"], "vgb_xhd_dia_chi": o.get("vgb_xhd_dia_chi"),
		"vgb_xhd_email": "ketoan@congty.vn"}, "", [MST]))
	dung("có địa chỉ", "1 Đường Mẫu" in o["vgb_xhd_dia_chi"])
	for ten, dc in (("", ""), ("CÔNG TY TNHH MẪU", ""), ("", "1 Đường Mẫu")):
		o, loi = ck_ban.doc_hoa_don(MST, "", ten, dc, lambda m: {"ok": 0})
		dung("tra không ra, thiếu ô thì không ghi: %s|%s" % (ten, dc), not o and "tên và địa chỉ" in loi)
	o, loi = ck_ban.doc_hoa_don(MST, "", "CÔNG TY TNHH MẪU", "1 Đường Mẫu", lambda m: {"ok": 0})
	la("gõ tay đủ thì nhận", (o.get("vgb_xhd_ten"), loi), ("CÔNG TY TNHH MẪU", ""))
	la("chỉ email, ô nào cũng được", [ck_ban.doc_hoa_don(*x, "", "", None) for x in (("a@b.vn", ""), ("", "a@b.vn"))], [({"vgb_xhd_email": "a@b.vn"}, "")] * 2)
	for hd, mail in (("123", ""), ("", "sai@"), (MST, "sai@")):
		o, loi = ck_ban.doc_hoa_don(hd, mail, "", "", tra)
		dung("sai dạng: %s %s" % (hd, mail), not o and loi)


@ca("v1369 thuần: khách chỉ ghi nhóm còn trống, sửa và xoá đúng thứ chính khách đã ghi; KHÔNG đè, KHÔNG xoá thông tin thu ngân nhập; ghi email không biến công ty của thu ngân thành của khách")
def _duoc():
	cty = {"vgb_xhd_mst": MST, "vgb_xhd_ten": "CÔNG TY TNHH MẪU", "vgb_xhd_dia_chi": "1 Đường Mẫu"}
	mail, moi = {"vgb_xhd_email": "a@b.vn"}, None
	moi = {**cty, **mail}
	f = lambda cu, m, kg=None, xoa=(): ck_ban.xep_hoa_don({**TRONG, **cu}, m, kg, xoa, "Khách lẻ mẫu")
	la("trống", f({}, moi), (moi, moi))
	la("tên mặc định coi như trống", f({"vgb_xhd_ten": "Khách lẻ mẫu"}, moi), (moi, moi))
	for o, gt in (("vgb_xhd_mst", "0100000002"), ("vgb_xhd_ten", "Công ty khác"), ("vgb_xhd_dia_chi", "Nơi khác"), ("vgb_xhd_email", "c@d.vn")):
		la("thu ngân đã có %s" % o, f({o: gt}, moi)[0], None)
	tn = {"vgb_xhd_mst": "0100000002", "vgb_xhd_ten": "THU NGÂN", "vgb_xhd_dia_chi": "2 Đường Mẫu"}
	ghi, cua = f(tn, mail)
	la("thu ngân có công ty, khách thêm email: chỉ email là của khách", (ghi, cua), (mail, mail))
	la("lượt sau đổi công ty thì không được", f({**tn, **mail}, {**cty, **mail}, cua)[0], None)
	la("lượt sau đòi xoá công ty thì công ty còn nguyên, email vẫn lưu", f({**tn, **mail}, mail, cua, ["cty"])[0], {})
	la("chỉ xoá mà không phải của khách thì báo", f(tn, {}, None, ["cty"])[0], None)
	la("trùng y thứ thu ngân nhập: không đổi, không nhận là của khách", f(tn, tn), ({}, {}))
	cu = {**cty, **mail, "vgb_xhd_mst": "0100000003"}
	la("khách sửa thứ mình ghi", f(cu, moi, cu), ({**cty}, moi))
	for o in cty:
		la("khách ghi rồi thu ngân sửa %s thì thôi" % o, f({**cu, o: "khác"}, moi, cu)[0], None)
	trong_cty = {"vgb_xhd_mst": "", "vgb_xhd_ten": "Khách lẻ mẫu", "vgb_xhd_dia_chi": ""}
	la("khách bỏ công ty, giữ email", f(moi, mail, moi, ["cty"]), (trong_cty, mail))
	la("khách bỏ email, giữ công ty", f(moi, cty, moi, ["mail"]), ({"vgb_xhd_email": ""}, cty))
	la("khách bỏ hết", f(moi, {}, moi, ["cty", "mail"]), ({**trong_cty, "vgb_xhd_email": ""}, {}))
	la("không gửi khác với bỏ", f(moi, mail, moi), ({}, moi))
	la("bỏ thứ vốn trống", f({}, {}, None, ["cty", "mail"]), ({}, {}))


class _Nho(dict):
	def get_value(self, k):
		return self.get(k)
	def set_value(self, k, v, expires_in_sec=None):
		self[k] = v


@contextlib.contextmanager
def _lop(si, nho, luu):
	api, bh = types.ModuleType("vagabond.api"), types.ModuleType("vagabond.ban_hang")
	api.tra_mst, bh.XHD_MAC_DINH = (lambda m: CTY), "Khách lẻ mẫu"
	import vagabond
	si.set = lambda o, gt: si.update({o: gt})
	with patch.object(type(si), "save", lambda s, **k: luu.append({o: s.get(o) for o in ck_ban.O_XHD})), patch.dict(sys.modules, {"vagabond.api": api, "vagabond.ban_hang": bh}), patch.object(vagabond, "api", api, create=True), \
			patch.object(vagabond, "ban_hang", bh, create=True), patch.object(_fr, "cache", lambda: nho, create=True), \
			patch.object(_fr, "get_doc", lambda dt, n, for_update=False: si, create=True), _khach_ban(si), \
			patch.object(u, "_luu_bang_quyen_he_thong", contextlib.nullcontext), \
			patch.object(tai_khoan, "tk_cho", lambda n, d: {"bank": "MB", "bin": "970422", "stk": "0000", "ten": "MAU"}), \
			patch.object(qr_chuyen_khoan, "anh_qr", lambda *a: "x"):
		yield


@ca("v1369 cửa thật ck_ban.thong_tin: lưu hoá đơn công ty lên bill tạm tính và báo đã lưu; bill vừa chốt hay thu ngân đã nhập thì báo, không lưu, vẫn trả thông tin chuyển khoản; không gõ gì thì không lưu")
def _cua():
	si, nho, luu = _hd(custom_pancake_display_id="TCVQ4PFX", vgb_tam_tinh=1, docstatus=0), _Nho(), []
	loi = []
	with _lop(si, nho, luu), patch.object(_fr, "log_error", lambda tb, *a: loi.append(tb), create=True), \
			patch.object(_fr, "get_traceback", traceback.format_exc, create=True):
		r = ck_ban.thong_tin("TCV", 5, "k")
		la("chưa gõ", (r["ok"], r["hd_luu"], r["hd_cau"], luu), (1, 0, "", []))
		la("món trên bill cộng lại trừ giảm đúng số phải trả", sum(x["tien"] for x in r["mon"]) - r["giam"], r["tien"])
		r = ck_ban.thong_tin("TCV", 5, "k", MST, "a@b.vn")
		la("không báo gì", (r["hd_cau"], loi), ("", []))
		la("đã lưu", (r["hd_luu"], len(luu), luu[0]["vgb_xhd_mst"], luu[0]["vgb_xhd_ten"], luu[0]["vgb_xhd_email"]), (1, 1, MST, CTY["ten"], "a@b.vn"))
		r = ck_ban.thong_tin("TCV", 5, "k", "0100000002", "a@b.vn")
		la("khách sửa lại mã gõ nhầm", (r["hd_luu"], luu[-1]["vgb_xhd_mst"]), (1, "0100000002"))
		si.vgb_xhd_mst = "0100000009"  # thu ngân sửa
		r = ck_ban.thong_tin("TCV", 5, "k", MST)
		la("không đè thu ngân", (r["ok"], r["hd_luu"], "báo nhân viên" in r["hd_cau"], si.vgb_xhd_mst, len(luu)), (1, 0, True, "0100000009", 2))
		si.update({**TRONG, "vgb_xhd_mst": "0100000009", "vgb_xhd_ten": "THU NGÂN"}); nho.clear()
		r = ck_ban.thong_tin("TCV", 5, "k", "", "a@b.vn")
		la("thu ngân có công ty, khách thêm email", (r["hd_luu"], si.vgb_xhd_email), (1, "a@b.vn"))
		r = ck_ban.thong_tin("TCV", 5, "k", MST, "a@b.vn")
		la("rồi đổi công ty thì không được", (r["hd_luu"], si.vgb_xhd_mst, si.vgb_xhd_ten), (0, "0100000009", "THU NGÂN"))
		si.update(TRONG); nho.clear()
		ck_ban.thong_tin("TCV", 5, "k", MST, "a@b.vn")
		r = ck_ban.thong_tin("TCV", 5, "k", "", "a@b.vn", xoa="cty")
		la("bỏ công ty, chỉ nhận qua email", (r["hd_luu"], si.vgb_xhd_mst, si.vgb_xhd_ten, si.vgb_xhd_dia_chi, si.vgb_xhd_email), (1, "", "Khách lẻ mẫu", "", "a@b.vn"))
		r = ck_ban.thong_tin("TCV", 5, "k", xoa="cty,mail,la")
		la("bỏ nốt email", (r["hd_luu"], si.vgb_xhd_email), (1, ""))
		del luu[2:]
		si.update(TRONG); nho.clear(); si.vgb_tam_tinh = 0
		r = ck_ban.thong_tin("TCV", 5, "k", MST)
		la("bill vừa chốt", (r["hd_luu"], "đã tính xong" in r["hd_cau"], len(luu)), (0, True, 2))


@ca("v1369 bàn tự trả xong thì CHỈ lời Xin tính tiền còn chờ của đúng bàn thành Đã xong; lỗi ở bước này không làm hỏng việc chốt bill")
def _dong_loi():
	hoi, ghi = [], []
	with patch.object(_fr, "get_all", lambda dt, filters=None, **k: (hoi.append((dt, filters)), ["GNV-1"])[1], create=True), \
			patch.object(_fr.db, "set_value", lambda dt, ma, o: ghi.append((dt, ma, o["trang_thai"], bool(o["xong_luc"]))), create=True):
		tu_chot_ck._xong_xin_tinh_tien(_fr._dict(vgb_so_ban="5", vgb_quay="TCV"))
		la("lọc đúng bàn, đúng loại, còn chờ", hoi, [("Vagabond Goi Nhan Vien", {"diem": "TCV", "ban": "5", "ly_do": "Xin tính tiền", "trang_thai": "Chờ xử lý"})])
		la("ghi xong", ghi, [("Vagabond Goi Nhan Vien", "GNV-1", "Đã xong", True)])
		tu_chot_ck._xong_xin_tinh_tien(_fr._dict(vgb_so_ban="", vgb_quay="TCV"))
		la("bill không có bàn thì không đụng", len(hoi), 1)
	def hong(*a, **k):
		raise RuntimeError("mất bảng")
	with patch.object(_fr, "get_all", hong, create=True), patch.object(_fr, "log_error", lambda *a, **k: None, create=True), \
			patch.object(_fr, "get_traceback", lambda: "", create=True):
		tu_chot_ck._xong_xin_tinh_tien(_fr._dict(vgb_so_ban="5", vgb_quay="TCV"))
