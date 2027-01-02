"""v1117 ca TÍCH HỢP: khách tự dùng điểm trên link của đơn chat (anh Việt 27/12/2026), từ thẻ Tạo đơn tới hoá đơn nháp.

Trên ERPNext thật, phiên khách, không ra mạng:
  1. Chưa xác thực thì không lộ số dư; dùng điểm: sổ điểm, đơn, thẻ đơn, mã QR, trang cùng một số; bấm hai lần trừ một lần.
  2. H10.5: hoá đơn nháp bằng đúng số khách trả, giảm giá gồm phần điểm, tiền chuyển khoản khớp; không bút toán.
  3. Khách chuyển theo mã QR cũ, Sales bớt món, huỷ đơn, khách bỏ không trả: điểm trả lại đúng một lần.
  4. Trả tiền khi nhận: Vận đơn thu đúng số còn lại; đã gọi xe thì không đổi điểm nữa.

Dữ liệu giả, cách ly (H8 loại 15): khách, số điểm, món, tài khoản ngân hàng của ca. Không commit."""

import json
from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import ban_hang
from vagabond import cua_don as C
from vagabond import diem_don as D
from vagabond import diem_otp
from vagabond import don_erp as E
from vagabond import hop_thu_don as HD
from vagabond import sua_don as SD
from vagabond import thanh_toan
from vagabond.khach_hang import _ghi_so_diem
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue, _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _keo, _len, _p, _so_sach, _vd

CD = {"quy_doi": 1.0, "tran_pt": 50.0, "bill_toi_thieu": 10000.0}


@contextmanager
def _ca(diem=500000):
	"""Một khách của ca có điểm, số điện thoại không trùng hồ sơ nào; phiên Thành viên giả bật tắt được."""
	kh = _khach()
	sdt = next(s for s in ("09000%05d" % i for i in range(11170, 11270)) if not frappe.db.exists("Customer", {"mobile_no": s}))
	frappe.db.set_value("Customer", kh, "mobile_no", sdt, update_modified=False)
	_ghi_so_diem(kh, diem, "Dieu chinh tay", None, "Ca kiểm 1117")
	k = frappe._dict(khach=kh, sdt=sdt, phien="", zalo=[])
	with _canh(), ExitStack() as st:
		for p in (patch.object(diem_otp, "_cd", lambda: dict(CD)), patch("vagabond.don_dau_web.sdt_phien", lambda: k.phien), patch("vagabond.kenh_khach.kenh_mo", lambda c: {"zalo": 1, "whatsapp": 0}),
				patch("vagabond.zalo_kich_ban.cho_hoan_diem", lambda *a: k.zalo.append(a[1:])), patch.object(frappe, "enqueue", lambda *a, **kw: None), patch.object(frappe.db, "rollback", lambda *a, **kw: None),
				# _canh giả lib.cfg, còn thanh_toan đã nạp sẵn tên cfg, key: giả ngay trên mô đun đó.
				patch.object(thanh_toan, "cfg", lambda: frappe._dict(pancake_shop_id="1117")), patch.object(thanh_toan, "key", lambda *a: "THU"),
				patch("vagabond.tai_khoan.tk_cho", lambda *a, **kw: {"bin": "970422", "bank": "MB", "stk": "0000001117", "ten": "CONG TY KIEM 1117"})):
			st.enter_context(p)
		yield k


def _la_khach(ham):
	"""Lời gọi từ trình duyệt của khách: không đăng nhập ERP."""
	truoc = frappe.session.user
	try:
		frappe.set_user("Guest")
		return khong_nem("khách bấm", ham) or {}
	finally:
		frappe.set_user(truoc)


def _don(k, ma, **them):
	"""Lên đơn bằng thẻ Tạo đơn rồi lấy link gửi khách -> (mã đơn, đuôi link)."""
	d = _len(_p(ma, sdt=k.sdt, **them))["ma"]
	return d, khong_nem("link", lambda: E.lay_qr(d))["link"].rsplit("/", 1)[1]


def _yc(d):
	return [int(x) for x in frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": d, "tinh_trang": "Cho thanh toan"}, pluck="so_tien")]


def _khop(nhan, k, d, diem, tong, so_du):
	"""Sổ điểm, sổ đơn, thẻ đơn và ô tổng hợp trên hồ sơ khách cùng một số."""
	giu = -flt(frappe.db.sql("select sum(diem) from `tabVagabond So Diem` where ghi_chu=%s", (D.GHI_CHU % d,))[0][0])
	o = C.doc(d)
	D.dong_bo_tong(d)
	la(nhan, (giu, int(o.get("diem_tru") or 0), o["total_price_after_sub_discount"], int(frappe.db.get_value(HD.DT, {"ma_don": d}, "tong")), diem_otp._so_du(k.khach)),
		(diem, diem, tong, tong, so_du))


@ca("v1117 khách tự dùng điểm trên link: chưa xác thực không lộ số dư; trừ một lần dù bấm hai lần, mã QR theo số mới; H10.5 hoá đơn nháp bằng đúng số khách chuyển, không bút toán")
def _vong_doi():
	ct = nen.cong_ty()
	ma, ba = _banh(108000), _tai_khoan_cong_ty_moi(_tk_ngan_hang(ct)).name
	with _ca() as k:
		d, duoi = _don(k, ma, phi_giao=0, giam=16000)
		x = _la_khach(lambda: thanh_toan.xem(duoi))
		la("mời xác thực, không số dư", x.get("diem"), {"tt": "can_xac_thuc", "duoi": k.sdt[-3:], "kenh": ["zalo"]})
		la("chưa xác thực thì không trừ", _la_khach(lambda: D.dung(duoi, "100000")).get("ly_do"), "can_xac_thuc")
		k.phien = "0900099999"
		la("người khác được chuyển link", (_la_khach(lambda: thanh_toan.xem(duoi))["diem"]["tt"], _la_khach(lambda: D.dung(duoi, "100000")).get("ok")), ("can_xac_thuc", 0))
		k.phien = k.sdt
		la("số dùng được", _la_khach(lambda: thanh_toan.xem(duoi)).get("diem"), {"tt": "dung_duoc", "so_du": 500000, "diem": 100000, "tien": 100000})
		la("mã QR cũ", _yc(d), [200000])
		r = _la_khach(lambda: D.dung(duoi, "100000"))
		la("trang trả về đã đổi số", (r.get("ok"), r["trang"]["so_tien"], r["trang"]["hanh"]["tong"], r["trang"]["diem"]), (1, 100000, 100000, {"tt": "da_dung", "diem": 100000, "tien": 100000, "bo": 1}))
		_la_khach(lambda: D.dung(duoi, "100000"))
		_khop("trừ một lần", k, d, 100000, 100000, 400000)
		la("một mã QR đúng số", _yc(d), [100000])
		m = E.mo(d)["don"]["tien"]
		la("màn đơn tách điểm khỏi giảm giá", (m["giam"], m["diem"], m["tong"]), (16000, 100000, 100000))
		la("thẻ Sửa đơn cùng tổng", SD.mo_sua_don(d)["tong"]["tong"], 100000)
		dung("có vết", "tự dùng 100.000 điểm" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": d}, pluck="content")))

		_sao_ke(ba, 100000, d)
		khong_nem("quét tiền", lambda: C.quet_tien([d]))
		x = _la_khach(lambda: thanh_toan.xem(duoi))
		la("đã thanh toán", (C.doc(d)["con_thu"], x["hanh"]["tieu"], x["diem"]), (0, "Đã thanh toán thành công", {"tt": "da_dung", "diem": 100000, "tien": 100000, "bo": 0}))
		_la_khach(lambda: D.bo(duoi))
		_khop("trả tiền rồi thì không bỏ điểm", k, d, 100000, 100000, 400000)
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), patch("vagabond.nhap_khach.khach_cho_don", lambda *a: k.khach):
			khong_nem("lập nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, k.khach))
			khong_nem("đồng bộ lại", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, k.khach))
		ds = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": d}, fields=["name", "docstatus", "grand_total", "rounded_total"])
		la("một hoá đơn nháp bằng số khách chuyển", [(s.docstatus, flt(s.rounded_total) or flt(s.grand_total)) for s in ds], [(0, 100000.0)])
		la("không bút toán, không phiếu thu", (frappe.db.count("GL Entry", {"voucher_no": ["in", [s.name for s in ds] or [""]]}), _so_sach(d)[2]), (0, 0))


@ca("v1117 trả lại điểm: khách chuyển theo mã QR cũ thì đơn đủ tiền, không dư; Sales bớt món thì về 50%; huỷ và khách bỏ không trả thì đủ điểm; chạy lại không trả thêm; bỏ dùng điểm trước khi trả")
def _tra_lai():
	ma, ba = _banh(100000), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _ca() as k:
		k.phien = k.sdt
		a, duoi = _don(k, ma, giam=0)
		la("50% tiền bánh, không tính phí giao", _la_khach(lambda: D.dung(duoi, "100000")).get("ok"), 1)
		_khop("đơn a", k, a, 100000, 130000, 400000)
		la("bỏ dùng", (_la_khach(lambda: D.bo(duoi)).get("ok"), _yc(a)), (1, [230000]))
		_khop("về như cũ", k, a, 0, 230000, 500000)
		_la_khach(lambda: D.dung(duoi, "100000"))
		_sao_ke(ba, 230000, a)
		for _i in range(2):
			khong_nem("quét tiền", lambda: C.quet_tien([a]))
		_khop("chuyển theo số cũ", k, a, 0, 230000, 500000)
		la("đủ tiền, không dư", (C.doc(a)["prepaid"], C.doc(a)["con_thu"]), (230000, 0))

		b, duoi = _don(k, ma, giam=0)
		_la_khach(lambda: D.dung(duoi, "100000"))
		m = khong_nem("mở thẻ Sửa đơn", lambda: SD.mo_sua_don(b))
		p = json.dumps(dict(m["p"], mon=[dict(m["p"]["mon"][0], sl=1)]))
		la("xem trước tính cả điểm", (lambda x: (x["tong_cu"], x["tong_moi"], x["loi"]))(SD.xem_sua(b, p)), (130000, 80000, []))
		la("Sales bớt món", khong_nem("lưu", lambda: SD.cap_nhat_don(b, p, m["sua"]["phien_ban"]))["tong"], 80000)
		_khop("về 50% tiền bánh mới", k, b, 50000, 80000, 450000)
		khong_nem("huỷ", lambda: E.doi_trang_thai(b, 6, "Khách đổi ý"))
		khong_nem("quét sau huỷ", lambda: D.quet_tra_diem([b]))
		_khop("huỷ trả đủ", k, b, 0, 130000, 500000)
		la("báo khách một lần", k.zalo, [(b, 50000)])
		la("đơn huỷ không hiện khối điểm", _la_khach(lambda: thanh_toan.xem(duoi)).get("diem"), None)

		c, duoi = _don(k, ma, giam=0)
		_la_khach(lambda: D.dung(duoi, "100000"))
		_keo()
		la("chưa quá ngày nhận", (D.quet_tra_diem([c]), diem_otp._so_du(k.khach)), (0, 400000))
		frappe.db.set_value(C.DT, c, "giao_luc", "%s 10:00:00" % add_days(today(), -D.NGAY_BO_QUA - 1), update_modified=False)
		la("khách bỏ không trả", [D.quet_tra_diem([c]) for _i in range(2)], [1, 0])
		_khop("trả đủ", k, c, 0, 230000, 500000)
		la("mã QR số cũ đã đóng", _yc(c), [])

		# Codex #1098: tiền đã về sao kê mà nhịp ghi tiền chưa chạy, lưới trả điểm chạy trước.
		e, duoi = _don(k, ma, giam=0)
		_la_khach(lambda: D.dung(duoi, "100000"))
		_keo()
		frappe.db.set_value(C.DT, e, "giao_luc", "%s 10:00:00" % add_days(today(), -D.NGAY_BO_QUA - 1), update_modified=False)
		_sao_ke(ba, 130000, e)
		la("tiền vừa về thì không trả điểm", D.quet_tra_diem([e]), 0)
		_khop("đã chuyển đúng số", k, e, 100000, 130000, 400000)
		la("đủ tiền", C.doc(e)["con_thu"], 0)

		# Codex #1098: đã đặt cọc, điểm bù hết phần còn thiếu, rồi khoản chuyển theo mã QR cũ mới về.
		f, duoi = _don(k, ma, giam=0)
		khong_nem("đặt cọc", lambda: C.sua(f, {"cash": 130000}))
		khong_nem("mã QR phần còn thiếu", lambda: E.lay_qr(f))
		la("dùng điểm bù hết", _la_khach(lambda: D.dung(duoi, "100000")).get("ok"), 1)
		_khop("đủ tiền nhờ điểm", k, f, 100000, 130000, 300000)
		_sao_ke(ba, 100000, f)
		for _i in range(2):
			khong_nem("quét tiền", lambda: C.quet_tien([f]))
		_khop("tiền về theo mã cũ thì trả lại điểm", k, f, 0, 230000, 400000)
		la("ghi đủ khoản chuyển, không dư", (C.doc(f)["prepaid"], C.doc(f)["con_thu"]), (230000, 0))
		la("không chứng từ", [_so_sach(x) for x in (a, b, c, e, f)], [(0, 0, 0)] * 5)


@ca("v1404 đơn đã trả đủ nhờ điểm, Sales bỏ nhầm phí giao rồi đặt lại trên thẻ Sửa đơn: điểm về như cũ, khách không thiếu, vận đơn không thu thêm, xem trước đúng số sẽ lưu, không chứng từ")
def _sua_nham():
	ma, ba = _banh(100000), _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
	with _ca(11400) as k:
		k.phien = k.sdt
		a, duoi = _don(k, ma, giam=0)
		la("dùng điểm", _la_khach(lambda: D.dung(duoi, "11400")).get("ok"), 1)
		_sao_ke(ba, 218600, a)
		khong_nem("quét tiền", lambda: C.quet_tien([a]))
		_khop("đã trả đủ", k, a, 11400, 218600, 0)

		def sua(phi):
			m = khong_nem("mở thẻ Sửa đơn", lambda: SD.mo_sua_don(a))
			p = json.dumps(dict(m["p"], phi_giao=phi))
			x = khong_nem("xem trước", lambda: SD.xem_sua(a, p))
			r = khong_nem("lưu", lambda: SD.cap_nhat_don(a, p, m["sua"]["phien_ban"]))
			la("xem trước bằng lúc lưu, phí %s" % phi, (x["tong_moi"], x["loi"]), (r["tong"], []))
			return r

		for _i in range(2):
			la("bỏ nhầm phí giao", sua(0)["tong"], 200000)
			_khop("trả lại điểm", k, a, 0, 200000, 11400)
			r = sua(30000)
			la("đặt lại phí giao, không mời khách trả thêm", (r["tong"], r["gui_qr"]), (218600, 0))
			_khop("điểm về như cũ", k, a, 11400, 218600, 0)
		la("khách không còn thiếu", C.doc(a)["con_thu"], 0)
		_keo()
		la("vận đơn không thu khách", flt(_vd(a).tien_thu_ho), 0.0)
		la("không chứng từ", _so_sach(a), (0, 0, 0))


@ca("v1117 đơn trả tiền khi nhận: Vận đơn thu đúng số còn lại sau khi trừ điểm; đã gọi xe thì không đổi điểm; hai đơn cùng một số điểm không dùng quá số dư")
def _cod():
	ma = _banh(100000)
	with _ca(120000) as k:
		k.phien = k.sdt
		a, duoi = _don(k, ma, giam=0, thanh_toan="tien_mat")
		b, duoi_b = _don(k, ma, giam=0)
		la("đơn a", _la_khach(lambda: D.dung(duoi, "100000")).get("ok"), 1)
		la("đơn b theo số cũ trên trang thì dừng", (_la_khach(lambda: D.dung(duoi_b, "100000")).get("ok"), diem_otp._so_du(k.khach)), (0, 20000))
		la("đơn b phần còn lại", _la_khach(lambda: D.dung(duoi_b, "20000")).get("ok"), 1)
		_khop("đơn b", k, b, 20000, 210000, 0)
		_keo()
		v = _vd(a)
		la("tiền thu khi giao", flt(v.tien_thu_ho), 130000.0)
		frappe.db.set_value("Van Don", v.name, "booking_id", "XE1117", update_modified=False)
		_la_khach(lambda: D.bo(duoi))
		_khop("đã gọi xe thì giữ nguyên", k, a, 100000, 130000, 0)
		frappe.db.set_value(C.DT, a, "giao_luc", "%s 10:00:00" % add_days(today(), -30), update_modified=False)
		la("trả khi nhận: lưới định kỳ không đụng", D.quet_tra_diem([a]), 0)
