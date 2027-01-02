"""v1085 Khách trả thẻ OnePay cho đơn trong sổ đơn ERP, tầng khung.

Dựng thao tác thật: khách bấm Thanh toán bằng thẻ, OnePay báo một hay nhiều lần, đơn bị huỷ hay đã trả chỗ khác giữa chừng;
đối soát bảng kê OnePay đọc được mã đơn. Ghi thật trên ERPNext ở kiem_that/thu_the_so_don_1085. Dữ liệu giả."""

import json
import unittest.mock as um
from contextlib import ExitStack

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import _mo_dun_gia, frappe
from vagabond.khung.kiem_thu.thu_so_don_erp_965 import SP, THE

from vagabond import doi_soat_khop as K  # noqa: E402
from vagabond import onepay as op  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402
from vagabond import the_so_don as T  # noqa: E402

MA = "VGB2612E0042"


class _So:
	"""Một đơn trong sổ (tổng 200.000 đ), ghi qua đúng phép ap_than của app."""

	def __init__(self, quay=0, **than):
		self.o = S.ap_than({}, dict({"bill_full_name": "Khách Giả", "bill_phone_number": "0900000001", "items": [{"variation_id": "A", "quantity": 2}],
			"shipping_address": {"address": "1 Đường Bịa"}}, **than), SP, THE)
		self.nk, self.quay, self.xong, self.bao, self.quen, self.khoa = None, quay, [], [], [], 0
		self.db, self.sao_ke = self, 0

	def sql(self, cau, ts=None, as_dict=False):
		assert "for update" in cau
		self.khoa += 1
		return [{"name": MA, "onepay_gd": self.nk}] if ts[0] == MA else []

	def set_value(self, dt, ma, o, v, **k):
		assert (dt, ma, o) == (S.DT, MA, "onepay_gd")
		self.nk = v

	def exists(self, dt, ma):
		return ma == MA

	def quet(self, ds):
		"""Sao kê vừa về mà nhịp 5 phút chưa ghi lên đơn."""
		if self.sao_ke and ds == [MA]:
			self.sua(MA, {"bank_payments": {"BT-1": self.sao_ke}})

	def commit(self):
		pass

	def sua(self, ma, than):
		self.o = S.ap_than(self.o, dict(than), SP, THE)
		return self.o


def _chay(s, ham, bat=True):
	loi = []

	def nem(m, *a, **k):
		raise ValueError(m)

	with ExitStack() as st:
		for p in (um.patch.object(frappe, "db", s, create=True), um.patch.object(frappe, "throw", nem, create=True), um.patch.object(frappe, "local", type("L", (), {"request_ip": "1.1.1.1"})(), create=True),
				um.patch.object(T.cua_don, "doc", lambda ma: dict(s.o)), um.patch.object(T.cua_don, "sua", s.sua), um.patch.object(T.cua_don, "xong_tien", lambda ma, bao=True: s.xong.append(ma)), um.patch.object(T.cua_don, "quet_tien", s.quet),
				um.patch.object(op, "dung_duoc", lambda c=None: bat), um.patch.object(op, "cau_hinh", lambda: {}), um.patch.object(op, "khoa_phieu", lambda ma: "0" * 16),
				um.patch.object(op, "link_phieu", lambda ma: "https://vi-du.test/tra-the/" + ma), um.patch.object(op, "tham_so_tra", lambda c, ma, tien, *a, **k: (ma, tien)), um.patch.object(op, "url_tra", lambda c, ts: ts),
				_mo_dun_gia("thu_ho_quay", da_thu_theo_don=lambda ds: {MA: {"so": s.quay}} if s.quay else {}, con_sau_quay=lambda o, k: max(0, S.so(o["con_thu"]) - k["so"])),
				_mo_dun_gia("kenh_zalo", bao=lambda *a, **k: s.bao.append((a[2], a[3], k["khoa"]))), _mo_dun_gia("trang_don", quen_tien=lambda ma: s.quen.append(ma), link_cua_ma=lambda ma: "")):
			st.enter_context(p)
		try:
			return ham(), loi
		except ValueError as e:
			return None, [str(e)]


def _kq(ma, tien, ok=True, ky=True):
	return {"hop_le": ky, "thanh_cong": ok, "ma": ma, "so_tien": float(tien), "ma_onepay": "OP1", "the": "VC", "ma_kq": "0" if ok else "7"}


@ca("v1085 thẻ cho đơn VGB: tạo giao dịch đúng số còn phải trả; OnePay báo ba lần (trang về, IPN, tra cứu) chỉ cộng tiền một lần, đơn thành đủ tiền, báo khách một lần")
def _mot_lan():
	s = _So(cash=50000)
	r, loi = _chay(s, lambda: T.tao_gd(MA, "0" * 16))
	la("giao dịch", (r["url"], loi), ((MA + "-1", 150000.0), []))
	for i in range(3):
		_chay(s, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", 150000), "ipn"))
	la("tiền trên đơn", (s.o["charged_by_onepay"], s.o["cash"], s.o["prepaid"], s.o["con_thu"]), (150000, 50000, 200000, 0))
	la("báo khách một lần, không báo kế toán", (s.xong, s.bao), ([MA], []))
	la("nhật ký", [(g["trang_thai"], g["so_ghi"], g["du"]) for g in json.loads(s.nk)], [("da_ghi", 150000.0, 0.0)])
	dung("khách về trang thấy đã trả ngay", s.quen and s.khoa >= 4)


@ca("v1085 thẻ cho đơn VGB: chữ ký sai, giao dịch lạ, số tiền khác số đã gửi, thẻ bị từ chối thì KHÔNG cộng tiền; bị từ chối rồi trả lại bằng giao dịch mới")
def _khong_ghi():
	s = _So()
	_chay(s, lambda: T.tao_gd(MA, "0" * 16))
	for ten, kq in (("chữ ký sai", _kq(MA + "-1", 200000, ky=False)), ("giao dịch lạ", _kq(MA + "-9", 200000)), ("lệch số", _kq(MA + "-1", 1000)), ("từ chối", _kq(MA + "-1", 200000, ok=False))):
		_chay(s, lambda: T.ghi_nhan_the(MA, kq, "ipn"))
		la(ten, (S.so(s.o.get("charged_by_onepay")), s.o["con_thu"], s.xong), (0, 200000, []))
	la("từ chối thì đóng giao dịch", json.loads(s.nk)[0]["trang_thai"], "that_bai")
	r, _l = _chay(s, lambda: T.tao_gd(MA, "0" * 16))
	la("lần hai mang số mới", r["url"], (MA + "-2", 200000.0))
	_chay(s, lambda: T.ghi_nhan_the(MA, _kq(MA + "-2", 200000), "trang_ve"))
	la("ghi được", (s.o["charged_by_onepay"], s.o["con_thu"]), (200000, 0))


@ca("v1085 thẻ về sau khi đơn huỷ, hay khách đã trả chỗ khác: không cộng quá đơn, kế toán nhận tin hoàn đúng số dư một lần")
def _du():
	s = _So()
	_chay(s, lambda: T.tao_gd(MA, "0" * 16))
	s.sua(MA, {"transfer_money": 150000})
	for i in range(2):
		_chay(s, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", 200000), "ipn"))
	la("chỉ cộng phần thiếu", (s.o["charged_by_onepay"], s.o["prepaid"], s.o["con_thu"]), (50000, 200000, 0))
	la("một tin hoàn 150.000", (len(s.bao), "150.000" in s.bao[0][0], "trả dư" in s.bao[0][1][2], s.bao[0][2]), (1, True, True, "onepay:%s-1" % MA))
	h = _So()
	_chay(h, lambda: T.tao_gd(MA, "0" * 16))
	h.o["status"] = S.DA_HUY[0]
	_chay(h, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", 200000), "ipn"))
	la("đơn huỷ không cộng, hoàn cả", (S.so(h.o.get("charged_by_onepay")), h.xong, "200.000" in h.bao[0][0], "đã huỷ" in h.bao[0][1][2]), (0, [], True, True))


@ca("v1085 số Sales gõ ở ô trả trước không nuốt khoản thẻ; quầy đã thu hộ thì khách chỉ trả phần còn lại")
def _tra_truoc():
	s = _So(prepaid=50000)
	r, _l = _chay(s, lambda: T.tao_gd(MA, "0" * 16))
	la("còn 150.000", r["url"][1], 150000.0)
	_chay(s, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", 150000), "ipn"))
	la("đủ tiền", (s.o["prepaid"], s.o["con_thu"], s.xong), (200000, 0, [MA]))
	q = _So(quay=80000)
	r, _l = _chay(q, lambda: T.tao_gd(MA, "0" * 16))
	la("trừ phần quầy", r["url"][1], 120000.0)
	_chay(q, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", 120000), "ipn"))
	la("đủ cùng phần quầy", (q.o["charged_by_onepay"], q.xong), (120000, [MA]))


@ca("v1117 khách vừa chuyển khoản mà đơn chưa kịp ghi: bấm thẻ thì ghi tiền trước, đủ rồi không mở cổng thẻ, thiếu thì chỉ thu phần thiếu")
def _vua_chuyen():
	s = _So()
	s.sao_ke = 200000
	r, loi = _chay(s, lambda: T.tao_gd(MA, "0" * 16))
	dung("đã trả đủ: %s" % loi, r is None and "đã được thanh toán" in loi[0] and s.nk is None)
	s = _So()
	s.sao_ke = 80000
	la("còn thiếu", _chay(s, lambda: T.tao_gd(MA, "0" * 16))[0]["url"][1], 120000.0)


@ca("v1117 khách mở cổng thẻ rồi mới dùng điểm: thẻ về theo số cũ thì nhận đủ để trả lại điểm, không bắt kế toán hoàn; đơn đã trả chỗ khác thì vẫn hoàn")
def _the_roi_diem():
	from vagabond import diem_don

	# (tên, chuyển khoản trước khi mở thẻ, quầy thu hộ, điểm, chuyển khoản sau khi dùng điểm, tiền thẻ ghi vào đơn, số tin hoàn)
	for ten, truoc, quay, diem, ck, ghi, tin in (("dùng điểm sau", 0, 0, 80000, 0, 200000, 0), ("đã chuyển khoản đủ", 0, 0, 80000, 120000, 0, 1),
			("Codex #1098: điểm bù hết phần thiếu", 150000, 0, 50000, 0, 50000, 0), ("bù hết rồi còn chuyển khoản thêm", 150000, 0, 50000, 50000, 0, 1),
			("quầy đã thu một phần", 0, 50000, 50000, 0, 100000, 1)):
		s = _So(quay=quay)
		if truoc:
			s.sua(MA, {"cash": truoc})
		_chay(s, lambda: T.tao_gd(MA, "0" * 16))
		the = 200000 - truoc - quay
		s.o = S.tinh_tien(dict(s.o, giam_diem=diem, diem_tru=diem))
		if ck:
			s.sua(MA, {"transfer_money": ck})
		with um.patch.object(diem_don, "_hoa_don_ghi_so", lambda ma: False), um.patch.object(T.cua_don, "doc", lambda ma: None):
			that = s.o
			s.o = dict(that, tien_diem=diem)
			_chay(s, lambda: T.ghi_nhan_the(MA, _kq(MA + "-1", the), "ipn"))
		la(ten, (int(S.so(s.o.get("charged_by_onepay"))), len(s.bao)), (ghi, tin))


@ca("v1117 hoá đơn của đơn trả cả chuyển khoản lẫn thẻ: đủ hai dòng đúng số tiền; trả một kênh thì như cũ; đơn Pancake không đổi")
def _hai_kenh():
	import ast
	from pathlib import Path
	from types import SimpleNamespace as Doi

	from vagabond import gia_pancake, pt_thanh_toan

	# Nạp đúng các hàm từ mã nguồn: đầu tệp bán hàng kéo thư viện mạng, máy CI không có.
	ten = ("_dien_dong_thanh_toan", "_bu_dong_thanh_toan", "_vnd", "_lich_su_thanh_toan", "dong_thanh_toan_pancake", "_doan_thanh_toan", "PT_KENH")
	cay = ast.parse((Path(__file__).resolve().parents[2] / "ban_hang.py").read_text(encoding="utf-8"))
	than = [n for n in cay.body if getattr(n, "name", None) in ten or isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in ten]
	g = {"cint": lambda v: int(v or 0), "flt": lambda v: float(v or 0), "gia_pancake": gia_pancake, "pt_thanh_toan": pt_thanh_toan}
	exec(compile(ast.Module(body=than, type_ignores=[]), "ban_hang.py", "exec"), g)
	B = Doi(pt_thanh_toan=pt_thanh_toan, dong_thanh_toan_pancake=g["dong_thanh_toan_pancake"], _doan_thanh_toan=g["_doan_thanh_toan"])
	ck = {"type": "mbbank", "amount": 50000, "date": "2026-12-31 10:00:00", "result_code": "00"}
	hai = {"so_don_erp": 1, "charged_by_onepay": 150000, "payment_purchase_histories": [ck]}
	with um.patch.object(B.pt_thanh_toan, "theo_khoa_pancake", lambda k: {"mbbank": "Chuyển khoản", "onepay": "OnePay"}.get(k, "")):
		la("hai dòng", [(x["pt"], x["so_tien"]) for x in B.dong_thanh_toan_pancake(hai)], [("Chuyển khoản", 50000.0), ("OnePay", 150000.0)])
		la("không gộp thành một kênh", B._doan_thanh_toan(hai)[0], "")
		la("chỉ thẻ", B._doan_thanh_toan({"so_don_erp": 1, "charged_by_onepay": 200000})[0], "OnePay")
		la("chỉ chuyển khoản", B._doan_thanh_toan({"so_don_erp": 1, "payment_purchase_histories": [ck]})[0], "Chuyển khoản")
		la("đơn Pancake giữ nguyên", B.dong_thanh_toan_pancake(dict(hai, so_don_erp=0)), [])

		class HD(dict):
			"""Hoá đơn mới: tổng tiền chỉ có sau khi lưu."""
			def set(hd, o, v):
				hd[o] = v

			def append(hd, o, v):
				hd.setdefault(o, []).append(v)

			def save(hd):
				hd["luu"], hd["grand_total"] = hd.get("luu", 0) + 1, hd["phai_tra"]

		for ten, o, tong, mong in (("hai kênh: đủ hai dòng ngay lúc tạo", hai, 200000, (2, [("Chuyển khoản", 50000.0), ("OnePay", 150000.0)])), ("một kênh: không lưu lần hai", {"so_don_erp": 1, "charged_by_onepay": 200000}, 200000, (1, [])),
				("lệch tổng: để trống", hai, 210000, (1, []))):
			hd = HD(phai_tra=tong)
			g["_dien_dong_thanh_toan"](hd, o)
			hd.save()
			g["_bu_dong_thanh_toan"](hd, o)
			la(ten, (hd["luu"], [(x["pt"], x["so_tien"]) for x in hd.get("vgb_thanh_toan_nhieu") or []]), mong)


@ca("v1085 gửi link thẻ và mở trang: đơn huỷ, đủ tiền, dưới 10.000 đ, OnePay tắt thì chặn có câu; khoá sai thì như không có đơn")
def _chan():
	for ten, s, bat, chu in (("huỷ", _So(), True, "đã huỷ"), ("đủ", _So(cash=200000), True, "nhận đủ tiền"), ("ít", _So(cash=195000), True, "tối thiểu"), ("tắt", _So(), False, "đang tắt")):
		if ten == "huỷ":
			s.o["status"] = S.DA_HUY[0]
		r, loi = _chay(s, lambda: T.link_the(MA), bat)
		dung("%s: %s" % (ten, loi), r is None and chu in loi[0])
		r, loi = _chay(s, lambda: T.tao_gd(MA, "0" * 16), bat)
		dung("khách bấm khi %s: %s" % (ten, loi), r is None and loi and s.nk is None)
	la("gửi được", _chay(_So(), lambda: T.link_the(MA))[0], (200000.0, "https://vi-du.test/tra-the/" + MA))
	la("khoá sai", (_chay(_So(), lambda: T.tim_don(MA, "1" * 16))[0], _chay(_So(), lambda: T.tim_don(MA, None))[0]), (None, None))


@ca("v1085 bảng kê OnePay: mã giao dịch VGB...-1 ra đúng số đơn, hoá đơn ghi mã hay ghi số đều khớp; số đơn Pancake sáu chữ số, mã đơn chat chữ D không lẫn")
def _doi_soat():
	la("số đơn của dòng", [K.so_don_dong_onepay({"ma_tham_chieu": x}) for x in (MA + "-1", "vgb2612e0042-12", "VGB2612E0042", "VGB2612D0042-1", "S1O101450T9")][:4], ["26120042", "26120042", "", ""])
	la("khớp với số trên hoá đơn", K.so_don_pancake(MA), "26120042")
	la("các dạng", (K.cac_dang_so_don(MA), K.cac_dang_so_don("26120042"), K.cac_dang_so_don("101450"), K.cac_dang_so_don("")), (["26120042", MA], ["26120042", MA], ["101450"], []))
	la("mã giao dịch", (op.ma_phieu_cua_gd(MA + "-3"), T.la_ma_don(MA), T.la_ma_don("VGB2612D0042")), (MA, True, False))
