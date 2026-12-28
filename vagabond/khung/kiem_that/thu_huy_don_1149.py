"""v1149 ca TÍCH HỢP: Huỷ đơn từ Chat tư vấn khách (anh Việt 28/12/2026).

Trên ERPNext thật, sổ đơn ERP bật trong Cài đặt riêng của ca, cấm mạng, kênh chat thay bằng bản ghi lại:
  1. Đơn khách đã chuyển khoản: một lần bấm thì đơn, đơn chat, mã QR, Vận đơn, bảng Đơn đã huỷ cùng đổi; bấm lại không gửi tin hai lần;
     form hoàn tiền điền sẵn tài khoản khách nhắn và ảnh khung chat riêng tư.
  2. H10.5: đối chiếu số tiền từ sao kê tới bảng chờ hoàn và cặp phiếu nháp (Nợ, Có, đúng tài khoản); huỷ đơn không sinh bút toán,
     phiếu chỉ sinh qua hồ sơ, phần trả tiền mặt không lẫn vào số chuyển khoản.
  4. Đơn từ trang bánh: biên nhận của khách thôi mời trả ngay lúc huỷ. Khoản vừa về không ghi mã: nối vào đơn trước khi huỷ.
  3. Đơn đang giao thì không huỷ, không gửi tin; tin gửi hỏng thì đơn vẫn huỷ xong.

Dữ liệu giả, cách ly như thu_so_don_erp_965. Không commit."""

from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, flt, now_datetime

from vagabond import chat_rieng as R
from vagabond import cua_don as C
from vagabond import don_erp as E
from vagabond import don_huy as DH
from vagabond import hop_thu_khach as H
from vagabond import huy_don as HD
from vagabond import noi_tien_don as N
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem


def _tin(ht, chu, phut):
	frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": "Vào", "loai": "Chữ", "noi_dung": chu, "luc": add_to_date(now_datetime(), minutes=phut),
		"trang_thai": "Đã nhận", "nguon": "Khách", "ma_tin": "kt1148-" + frappe.generate_hash(length=12)}).insert(ignore_permissions=True)


def _chat(ma, **o):
	"""Khung chat giả của ca, nối vào đơn vừa lên."""
	ht = frappe.get_doc({**{"doctype": H.DT_HT, "kenh": "facebook"}, **o, "khoa": "kt1148-" + frappe.generate_hash(length=8), "ma_kenh": "kiem-1148",
		"ma_khach_kenh": frappe.generate_hash(length=8), "ten_hien": "Khách Giả 1148", "khach_nhan_cuoi": now_datetime()}).insert(ignore_permissions=True).name
	d = frappe.db.get_value(HD.DT_DON, {"don_pancake": ma}, "name")
	frappe.db.set_value(HD.DT_DON, d, {"hoi_thoai": ht, "gui_luc": add_to_date(now_datetime(), hours=-1)}, update_modified=False)
	return ht, d


@contextmanager
def _kenh(loi=None):
	"""Kênh chat ghi lại lời gửi, không ra mạng; khoá trùng thì trả tin cũ như bản thật."""
	gui = {}

	def gia(ht, chu, nguon, nguoi, khoa, **k):
		if loi:
			raise loi
		gui.setdefault(khoa, []).append((ht, chu)) if khoa not in gui else None
		return {"ok": 1, "tin": khoa}

	# Lượt nối tiền trước khi huỷ chỉ xét bản ghi của ca (H8 loại 15); ca nào cần thì tự truyền danh sách.
	with patch.object(N, "quet", lambda **k: 0), patch.object(HD, "_co_kenh", lambda ht: ""), patch.object(H, "gui_trong_khoa", gia):
		yield gui


def _don(gia=390000, **k):
	return _len(_p(_banh(gia), **k))


@ca("v1149 huỷ đơn từ chat, khách đã chuyển khoản: đơn chat, mã QR, Vận đơn, bảng chờ hoàn đổi cùng lúc; bấm lại không gửi tin lần hai; form hoàn điền sẵn; H10.5 huỷ không sinh bút toán")
def _tron_luong():
	ct = cong_ty()
	with _canh(), _kenh() as gui:
		d = _don()
		if not d:
			return
		ma = d["ma"]
		ht, chat = _chat(ma)
		_keo()
		la("có vận đơn chờ giao", _vd(ma).trang_thai, "Chờ giao")
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": ma, "ma_bam": frappe.generate_hash(length=16), "so_tien": 5000, "tinh_trang": "Cho thanh toan"})
		khong_nem("mã QR giả", lambda: yc.insert(ignore_permissions=True))
		tong = d["tien"]["tong"]
		_sao_ke(_tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name, tong, "CK %s" % ma)
		_tin(ht, "Cho mình huỷ đơn giúp, đặt nhầm ngày rồi", -5)
		la("chat gợi ý Huỷ đơn", [(x["ma"], x["don"]) for x in HD.viec_goi_y(ht)], [("huy_don", ma)])

		x = khong_nem("mở bảng Huỷ đơn", lambda: HD.xem(ma, ht)) or {}
		la("lý do, tiền, chưa khoá", (x.get("ly_do"), x.get("da_nhan"), x.get("khoa")), ("Khach dat nham ngay", tong, ""))
		dung("kể đủ việc: link, vận đơn", len([v for v in x.get("viec") or [] if "mã QR" in v or "vận đơn" in v]) == 2)
		dung("tin soạn sẵn xin tài khoản", "số tài khoản" in ((x.get("tin") or {}).get("chu") or ""))
		la("mở bảng không đổi gì", frappe.db.get_value(C.DT, ma, "trang_thai"), 0)

		r = khong_nem("huỷ", lambda: HD.huy(ma, "Khách đặt nhầm ngày", 1, "", ht)) or {}
		la("xong, mời hoàn tiền", (r.get("hoan"), (r.get("tin") or {}).get("ok")), (1, 1))
		la("sổ đơn", frappe.db.get_value(C.DT, ma, "trang_thai"), 6)
		dc = frappe.db.get_value(HD.DT_DON, chat, ["huy_luc", "huy_ly_do"], as_dict=True)
		dung("đơn chat ghi lý do Sales chọn", dc.huy_luc and "nhầm ngày" in dc.huy_ly_do)
		la("mã QR chưa thu đã huỷ", frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"), "Da huy")
		v = _vd(ma)
		la("vận đơn huỷ, ghi lý do", (v.trang_thai, "nhầm ngày" in (v.ly_do_loi or "")), ("Huỷ", True))
		h = frappe.db.get_value(DH.DT, {"ma_don": ma}, ["trang_thai", "da_nhan", "tra_khac"], as_dict=True)
		la("bảng chờ hoàn đúng số sao kê", (h.trang_thai, flt(h.da_nhan), flt(h.tra_khac)), (DH.CHO_HOAN, flt(tong), 0.0))
		r2 = khong_nem("bấm lại", lambda: HD.huy(ma, "Khách đặt nhầm ngày", 1, "", ht)) or {}
		la("bấm lại không huỷ lần hai, tin một lần", (r2.get("lap"), [len(t) for t in gui.values()]), (1, [1]))
		dung("tin nêu đúng mã đơn", ma in list(gui.values())[0][0][1])

		_tin(ht, "STK 0001148000114 Techcombank, chủ tk: Khach Gia Mot", 0)
		la("chat gợi ý Hoàn tiền", [(x["ma"], x["don"]) for x in HD.viec_goi_y(ht)][-1:], [("hoan_don", ma)])
		f = khong_nem("mở form hoàn", lambda: DH.xem_hoan(ma)) or {}
		la("điền sẵn tài khoản, lý do", (f.get("duoc"), f["dien"].get("so_tk"), f["dien"].get("ly_do")), (1, "0001148000114", "Khach dat nham ngay"))
		dung("ngân hàng khớp danh mục", f["dien"].get("ngan_hang") and frappe.db.exists("Bank", f["dien"]["ngan_hang"]))
		a = khong_nem("chép khung chat", lambda: HD.bang_chung_chat(ma)) or {}
		la("ảnh riêng tư", frappe.db.get_value("File", a.get("ma"), "is_private"), 1)
		la("mở lại dùng ảnh cũ", (HD.bang_chung_chat(ma) or {}).get("ma"), a.get("ma"))
		la("H10.5: huỷ không sinh bút toán, hoá đơn, phiếu thu chi", _so_sach(ma), (0, 0, 0))


@ca("v1149 đơn từ Zalo riêng: chủ số thì máy đọc tin để chọn lý do, điền tài khoản; Sales khác huỷ được đơn mà không đọc, không nhắn được; không ai chép khung chat vào hồ sơ")
def _zalo_rieng():
	from vagabond.khung.kiem_that.thu_chat_rieng_1144 import _nguoi

	cu, chu, khac = frappe.session.user, _nguoi("Chủ Zalo Giả 1149", "Sales User", "Sales Manager"), _nguoi("Sales Khác Giả 1149", "Sales User", "Sales Manager")
	with _canh(), _kenh() as gui:
		d = _don()
		if not d:
			return
		ma = d["ma"]
		ht, _ = _chat(ma, kenh=R.RIENG, chu_rieng=chu)
		_sao_ke(_tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name, d["tien"]["tong"], "CK %s" % ma)
		_tin(ht, "Cho mình huỷ đơn giúp, đặt nhầm ngày rồi", -5)
		_tin(ht, "STK 0001149000114 Techcombank, chủ tk: Khach Gia Hai", -4)
		dung("bảng chỉ có bản mã", all(x.startswith(R.DAU) for x in frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht}, pluck="noi_dung")))
		try:
			frappe.set_user(chu)
			x = khong_nem("chủ mở bảng Huỷ đơn", lambda: HD.xem(ma, ht)) or {}
			la("chủ: lý do đọc từ tin, nhắn được", (x.get("ly_do"), bool((x.get("tin") or {}).get("chu"))), ("Khach dat nham ngay", True))
			frappe.set_user(khac)
			x = khong_nem("Sales khác mở bảng", lambda: HD.xem(ma, ht)) or {}
			la("Sales khác: không lý do đọc từ tin, không căn cứ, không tin soạn sẵn", (x.get("ly_do") == "Khach dat nham ngay", x.get("can_cu"), x.get("tin")), (False, "", {"chan": R.CHU_CHAN, "chu": ""}))
			r = khong_nem("Sales khác vẫn huỷ được", lambda: HD.huy(ma, "Khách đặt nhầm ngày", 1, "Tin tự gõ", ht)) or {}
			la("đơn huỷ, tin không gửi", (r.get("ok"), r.get("tin"), gui), (1, {"ok": 0, "loi": R.CHU_CHAN}, {}))
			f = khong_nem("Sales khác xem ô điền sẵn", lambda: HD.dien_hoan(ma)) or {}
			la("không lộ tài khoản", (f.get("so_tk"), f.get("co_chat")), (None, 0))
			la("không chép khung chat", HD.bang_chung_chat(ma), {})
			frappe.set_user(chu)
			f = khong_nem("chủ xem ô điền sẵn", lambda: HD.dien_hoan(ma)) or {}
			la("chủ: tài khoản điền sẵn", (f.get("so_tk"), f.get("co_chat")), ("0001149000114", 0))
			la("chủ cũng không chép khung chat vào hồ sơ", HD.bang_chung_chat(ma), {})
		finally:
			frappe.set_user(cu)


@ca("v1149 H10.5 cặp phiếu hoàn của đơn vừa chuyển khoản vừa trả tiền mặt: phiếu nháp chỉ đúng phần chuyển khoản, Nợ Có đúng tài khoản; tiền mặt nằm riêng")
def _hai_cach():
	from vagabond import hoan_tien

	ct = cong_ty()
	with _canh(), _kenh():
		d = _don(gia=400000)
		if not d:
			return
		ma = d["ma"]
		khong_nem("ghi tiền mặt", lambda: E.ghi_da_tra(ma, "tien_mat", 100000))
		_sao_ke(_tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name, 300000, "CK %s" % ma)
		khong_nem("huỷ", lambda: HD.huy(ma, "Khách đổi ý", 0))
		h = frappe.db.get_value(DH.DT, {"ma_don": ma}, ["name", "trang_thai", "da_nhan", "tra_khac", "tra_khac_chu"], as_dict=True)
		la("tách hai phần", (h.trang_thai, flt(h.da_nhan), flt(h.tra_khac)), (DH.CHO_HOAN, 300000.0, 100000.0))
		dung("nói rõ cách trả", "Tiền mặt" in h.tra_khac_chu)
		la("trước hồ sơ chưa có phiếu nào", _so_sach(ma), (0, 0, 0))
		khach = DH._khach_le_online()
		from vagabond.khung.kiem_that.thu_don_huy import _ho_so_thu

		hs = khong_nem("hồ sơ hoàn", lambda: _ho_so_thu(khach))
		if not hs:
			return
		frappe.db.set_value("Vagabond Hoan Tien", hs.name, {"ma_don_pancake": ma, "so_tien": 250000}, update_modified=False)
		hs.reload()
		frappe.db.set_value(DH.DT, h.name, "ho_so_hoan", hs.name, update_modified=False)
		la("đơn không còn mời lập hồ sơ lần hai", DH.xem_hoan(ma)["duoc"], 0)
		cap = khong_nem("cặp phiếu", lambda: hoan_tien._lap_cap_phieu_huy_don(hs))
		if cap:
			thu, chi = cap
			ng = frappe.db.get_value("Bank Account", hoan_tien.tk_chi(ct), "account")
			la("thu đúng số sao kê, không gồm tiền mặt; chi đúng số hoàn", (flt(thu.paid_amount), flt(chi.paid_amount)), (300000.0, 250000.0))
			la("phiếu thu: Nợ ngân hàng, Có phải thu; phiếu chi ngược lại; đều nháp", (thu.paid_to, chi.paid_from, thu.paid_from == chi.paid_to, thu.docstatus, chi.docstatus), (ng, ng, True, 0, 0))
		# Codex #1148: chuyển khoản hoàn xong không được làm biến mất phần tiền mặt còn nợ khách.
		def dong():
			DH.ghi_mot(C.doc(ma))
			x = frappe.db.get_value(DH.DT, h.name, ["trang_thai", "ck_xong", "da_nhan", "tra_khac", "tra_khac_xong"], as_dict=True)
			return x.trang_thai, flt(DH.con_giu(x))
		la("hồ sơ đang chạy: còn giữ cả hai phần", dong(), (DH.DANG_HOAN, 400000.0))
		frappe.db.set_value("Vagabond Hoan Tien", hs.name, "trang_thai", "Hoan thanh", update_modified=False)
		la("chuyển khoản xong, tiền mặt vẫn chờ hoàn", dong(), (DH.CHO_HOAN, 100000.0))
		f = DH.xem_hoan(ma)
		la("mở đơn: không lập hồ sơ lần hai, ghi được phần tiền mặt", (f["duoc"], f["khac_con"]), (0, 100000.0))
		truoc = _so_sach(ma)
		r = khong_nem("ghi đã hoàn tiền mặt", lambda: DH.xong_tra_khac(ma)) or {}
		la("xong cả hai", (r.get("trang_thai"), r.get("con_giu")), (DH.DA_HOAN, 0.0))
		vet = frappe.db.get_value(DH.DT, h.name, "tra_khac_vet")
		khong_nem("bấm lại", lambda: DH.xong_tra_khac(ma))
		la("bấm lại không ghi thêm vết, nhịp sau không lùi", (frappe.db.get_value(DH.DT, h.name, "tra_khac_vet"), dong()), (vet, (DH.DA_HOAN, 0.0)))
		la("ghi hoàn tiền mặt không sinh chứng từ", _so_sach(ma), truoc)


@ca("v1149 đơn trả hết bằng tiền mặt vẫn đứng ở Chờ hoàn, không mở phiếu chuyển khoản; ghi Đã hoàn xong thì rời danh sách")
def _tien_mat():
	with _canh(), _kenh():
		d = _don(gia=200000)
		if not d:
			return
		ma = d["ma"]
		khong_nem("ghi tiền mặt", lambda: E.ghi_da_tra(ma, "tien_mat", 150000))
		r = khong_nem("huỷ", lambda: HD.huy(ma, "Khách đổi ý", 0)) or {}
		f = DH.xem_hoan(ma)
		la("chờ hoàn, không lập phiếu", (r.get("hoan"), f["trang_thai"], f["duoc"], f["da_nhan"], f["tra_khac"]), (0, DH.CHO_HOAN, 0, 0.0, 150000.0))
		khong_nem("đã hoàn xong", lambda: DH.xong_tra_khac(ma))
		DH.ghi_mot(C.doc(ma))
		n = frappe.db.get_value(DH.DT, {"ma_don": ma}, ["trang_thai", "tra_khac_vet"], as_dict=True)
		la("nhịp sau không dựng lại, còn vết ai báo hoàn xong", (n.trang_thai, "150.000" in (n.tra_khac_vet or "")), (DH.DA_HOAN, True))


@ca("v1149 đơn đang giao: không huỷ, không gửi tin, không đổi gì; tin gửi hỏng thì đơn vẫn huỷ xong và nói rõ tin chưa tới")
def _khoa_va_hong():
	with _canh(), _kenh() as gui:
		d = _don()
		if not d:
			return
		ma = d["ma"]
		ht, chat = _chat(ma)
		_keo()
		v = _vd(ma)
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Đang giao", update_modified=False)
		dung("bảng nói bước tiếp", "đang trên đường" in HD.xem(ma, ht)["khoa"])
		nem("huỷ bị chặn", lambda: HD.huy(ma, "Khách đổi ý", 1, "", ht))
		la("không đổi gì", (gui, frappe.db.get_value(C.DT, ma, "trang_thai"), frappe.db.get_value(HD.DT_DON, chat, "huy_luc"), frappe.db.exists(DH.DT, {"ma_don": ma})), ({}, 0, None, None))
		frappe.db.set_value("Van Don", v.name, "trang_thai", "Không giao được", update_modified=False)
		la("giao không được thì huỷ được", HD.xem(ma, ht)["khoa"], "")
		nem("lý do trống", lambda: HD.huy(ma, " ", 0, "", ht))
	with _canh(), _kenh(loi=frappe.ValidationError("Kênh đang tắt")):
		# Bản thật commit đơn huỷ trước khi gửi; ở bench rollback và commit đều bị giữ lại nên đơn vẫn phải huỷ.
		with patch.object(frappe.db, "rollback", lambda *a, **k: None):
			r = khong_nem("huỷ khi kênh hỏng", lambda: HD.huy(ma, "Khách đổi ý", 1, "", ht)) or {}
		la("đơn huỷ, tin báo hỏng", (frappe.db.get_value(C.DT, ma, "trang_thai"), (r.get("tin") or {}).get("ok")), (6, 0))
		dung("nói vì sao", "Kênh đang tắt" in r["tin"]["loi"])


@ca("v1149 huỷ đơn từ trang bánh: biên nhận của khách sang Đã huỷ, thôi mời trả tiền, chỗ giữ bánh nhả ngay trong lúc huỷ, không chờ nhịp 5 phút; đơn web khác không đổi")
def _don_web():
	import json

	from vagabond import giu_ton_web as g
	from vagabond import thanh_toan_web as tw
	from vagabond.khung.kiem_that.thu_noi_tien_don_1124 import _don_web as web

	with _canh(), _kenh():
		d = _don(gia=210000)
		if not d:
			return
		ma = d["ma"]
		w, khac = web(d["tien"]["tong"]), web(210000)
		frappe.db.set_value(tw.DT, w, {"pancake_id": ma, "trang_thai": "Da nhan", "snapshot": json.dumps({g.O: {"dong": {"KT1149": 1}}})}, update_modified=False)
		la("trước khi huỷ còn mời trả", tw.khoi_thanh_toan(tw._doc(w))["trang_thai"], "cho")
		dung("bảng kể việc khoá link", [v for v in HD.xem(ma)["viec"] if "mã QR" in v])
		khong_nem("huỷ", lambda: HD.huy(ma, "Khách đổi ý", 0))
		la("sổ đơn, đơn web", (frappe.db.get_value(C.DT, ma, "trang_thai"), frappe.db.get_value(tw.DT, w, "trang_thai")), (6, "Da huy"))
		dung("biên nhận thôi mời trả, không còn mã QR", tw.khoi_thanh_toan(tw._doc(w))["trang_thai"] not in ("cho", "thieu") and not tw.khoi_thanh_toan(tw._doc(w)).get("ck"))
		la("đơn web khác giữ nguyên", frappe.db.get_value(tw.DT, khac, "trang_thai"), "Dang gui")


@ca("v1149 khách vừa chuyển khoản 3 phút, không ghi mã, Sales huỷ ngay: tiền nối vào đơn trước khi huỷ và vào bảng chờ hoàn đúng số, tin khách có câu hoàn tiền; hai đơn cùng số thì không đoán; không sinh chứng từ")
def _tien_vua_ve():
	from vagabond.khung.kiem_that import thu_noi_tien_don_1124 as K

	goc = N.quet
	ma, m2 = _banh(123491), _banh(123493)
	with K._nen() as ba, _kenh() as gui:
		a, b, c = K._don(ma), K._don(m2), K._don(m2)
		ga, gb = K._ve(ba, 123491, phut=3), K._ve(ba, 123493, phut=3)
		la("nhịp thường còn chờ 10 phút", goc([a, b, c], [ga, gb]), 0)
		ht, _chat_a = _chat(a)
		tin_cu = HD.xem(a, ht)["tin"]["chu"]
		dung("lúc mở bảng chưa thấy tiền", "số tài khoản" not in tin_cu)
		with patch.object(N, "quet", lambda ngay=None: goc([a, b, c], [ga, gb], ngay)):
			r = khong_nem("huỷ", lambda: HD.huy(a, "Khách đổi ý", 1, tin_cu, ht)) or {}
			la("mời hoàn tiền, nói rõ khoản vừa thấy", (r.get("hoan"), "123.491" in r.get("loi_nhan", "")), (1, True))
			dung("tin gửi khách xin số tài khoản để hoàn", "số tài khoản" in str(gui))
			h = frappe.db.get_value(DH.DT, {"ma_don": a}, ["trang_thai", "da_nhan", "tra_khac"], as_dict=True)
			la("bảng chờ hoàn", (h.trang_thai, flt(h.da_nhan), flt(h.tra_khac)), (DH.CHO_HOAN, 123491.0, 0.0))
			la("khoản đã có chủ", frappe.db.get_value(N.BT, ga, N.O), a)
			r = khong_nem("huỷ đơn trùng số", lambda: HD.huy(b, "Khách đổi ý", 0)) or {}
		la("hai đơn cùng số: không đoán, đơn vẫn huỷ", (r.get("hoan"), frappe.db.get_value(N.BT, gb, N.O) or "", frappe.db.get_value(C.DT, b, "trang_thai")), (0, "", 6))
		la("không chứng từ", (_so_sach(a), _so_sach(b)), ((0, 0, 0), (0, 0, 0)))
