"""v1266: hoá đơn bán tách doanh thu 5112, 5113 và ghi phải thu theo kênh. Ca bench cùng tên trong kiem_that."""
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import hach_toan_ban as B
from vagabond.khung.kiem_thu.nen import ca, dung, la


class D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__

	def set(self, k, v):
		self[k] = v

	def set_status(self):
		self["dat_tt"] = 1

	def db_set(self, v, update_modified=True):
		self.update(v)


@ca("v1266 số tài khoản doanh thu theo nhóm, nhóm cha và món riêng")
def _():
	la("bánh lạnh theo nhóm cha", B.so_doanh_thu("X", ["Bánh lạnh", "Thành phẩm Bánh", "Bán ra"]), "5112")
	la("nước", B.so_doanh_thu("X", ["Trà", "Thành phẩm Nước"]), "5112")
	la("phí giao", B.so_doanh_thu("DVBH00001", ["Dịch vụ Bán hàng"]), "5113")
	la("khoá học", B.so_doanh_thu("X", ["Khoá học Sonneto"]), "5113")
	la("bánh thiết kế riêng nằm nhóm tiệc", B.so_doanh_thu("BAEV00001", ["Event - Catering"]), "5112")
	la("nến", B.so_doanh_thu("X", ["Phụ kiện cho bánh", "Bán ra"]), "5111")
	la("không nhóm", B.so_doanh_thu("X", []), "5111")


@ca("v1266 tài khoản dòng: khai riêng thắng, kế toán chọn tài khoản khác thì giữ, lùi trước mốc về mặc định")
def _():
	so = {"5111": "A1", "5112": "A2", "5113": "A3"}
	la("bật", B.chon_tk_dong("A1", True, None, "5112", so, "A1"), "A2")
	la("trống", B.chon_tk_dong(None, True, None, "5113", so, "A1"), "A3")
	la("khai riêng", B.chon_tk_dong("A1", True, "R", "5112", so, "A1"), "R")
	la("kế toán chọn 711", B.chon_tk_dong("K711", True, None, "5112", so, "A1"), "K711")
	la("chưa có 5112 thì giữ", B.chon_tk_dong("A1", True, None, "5112", {"5111": "A1"}, "A1"), "A1")
	la("trước mốc, đang 5112", B.chon_tk_dong("A2", False, None, "5112", so, "A1"), "A1")
	la("trước mốc, đang mặc định", B.chon_tk_dong("A1", False, None, "5112", so, "A1"), "A1")
	la("trước mốc, trống", B.chon_tk_dong(None, False, None, "5112", so, "A1"), None)


@ca("v1266 phần đối tác giữ: bán lấy phần còn phải thu, trả hàng không quá tiền tờ gốc còn lại")
def _():
	la("bán", B.phan_doi_tac(780000, 0, 0), 780000)
	la("đã ứng đủ", B.phan_doi_tac(0, 0, 0), 0)
	la("trả hết", B.phan_doi_tac(0, 1, -100, 100), -100)
	la("trả lần hai", B.phan_doi_tac(0, 1, -100, 100, -60), -40)
	la("đã trả hết", B.phan_doi_tac(0, 1, -100, 100, -100), 0)


def _dong(no, tk="131", kh="KH", co=0):
	return D(account=tk, party_type="Customer", party=kh, debit=no, credit=co, debit_in_account_currency=no,
		debit_in_transaction_currency=no, against_voucher="HD", against_voucher_type="Sales Invoice", due_date="x", cost_center="CC")


@ca("v1266 chia dòng Nợ: đủ thì đổi cả dòng, một phần thì tách hai, sai chiều hay sai khách thì không đụng")
def _():
	with patch.object(B, "frappe", NS(_dict=D)):
		dt = D(account="511", debit=0, credit=100)
		ra = B.chia_dong_no([_dong(108), dt], "131", "KH", "1311", 108)
		la("một dòng đối tác", (ra[0].account, ra[0].party, ra[0].party_type, ra[0].against_voucher, ra[0].debit, ra[0].cost_center),
			("1311", None, None, None, 108, "CC"))
		la("dòng khác nguyên", ra[1], dt)
		ra = B.chia_dong_no([_dong(100)], "131", "KH", "1311", 70)
		la("tách hai", [(d.account, d.party, d.debit, d.debit_in_account_currency, d.debit_in_transaction_currency) for d in ra],
			[("131", "KH", 30, 30, 30), ("1311", None, 70, 70, 70)])
		ra = B.chia_dong_no([_dong(-50)], "131", "KH", "1311", -50)
		la("trả hàng", (ra[0].account, ra[0].debit), ("1311", -50))
		ra = B.chia_dong_no([_dong(0, co=50)], "131", "KH", "1311", -50)
		la("dòng khách ghi bên Có", (ra[0].debit, ra[0].credit), (-50, 0.0))
		la("khác khách", B.chia_dong_no([_dong(100, kh="K2")], "131", "KH", "1311", 100), None)
		la("sai chiều", B.chia_dong_no([_dong(-100)], "131", "KH", "1311", 100), None)
		la("không đủ", B.chia_dong_no([_dong(50)], "131", "KH", "1311", 100), None)


def _hd(**k):
	d = D(docstatus=1, name="HD", customer="KH", company="CT", currency="VND", conversion_rate=1, posting_date="2027-01-02",
		vgb_pt_thanh_toan="GrabFood", outstanding_amount=108000, grand_total=108000, debit_to="131", flags={})
	d.update(k)
	return d


def _chay(d, van_don=False, goc=None, da=(), hong=False):
	log = []

	def tk(ct, pt):
		if hong:
			raise ValueError("hỏng")
		return {"GrabFood": "1311", "OnePay": "1315"}.get(pt)
	f = NS(_dict=D, get_cached_value=lambda *a: "VND", log_error=lambda *a, **k: log.append(a), get_traceback=lambda: "",
		get_all=lambda *a, **k: list(da), db=NS(exists=lambda *a: van_don, get_value=lambda *a, **k: goc))
	with patch.object(B, "frappe", f), patch.object(B, "_moc", lambda o: "2027-01-01"), patch.object(B, "tk_kenh", tk):
		B.dat_phai_thu(d)
	return (d.get(B.O_TK), d.get(B.O_TIEN), d.outstanding_amount), log


@ca("v1266 chốt phải thu: đúng kênh từ ngày bật; các trường hợp giữ 131")
def _():
	la("Grab", _chay(_hd())[0], ("1311", 108000, 0))
	giu = (None, 0, 108000)
	for nhan, k in (("chuyển khoản", dict(vgb_pt_thanh_toan="Chuyển khoản")), ("trước ngày", dict(posting_date="2026-12-31")),
			("hàng tặng", dict(vgb_tang_so_cai=1)), ("phiếu quà", dict(vgb_phieu_qua="P")), ("ngoại tệ", dict(currency="USD")),
			("nhiều dòng", dict(vgb_thanh_toan_nhieu=[D(so_tien=1)])), ("POS lõi", dict(is_pos=1)), ("mở sổ", dict(is_opening="Yes"))):
		la(nhan, _chay(_hd(**k))[0], giu)
	la("máy điền theo cọc, còn thu khi giao", _chay(_hd(vgb_pt_do_may=1), van_don=True)[0], giu)
	la("người chọn thì theo người", _chay(_hd(vgb_pt_do_may=0), van_don=True)[0], ("1311", 108000, 0))
	la("dấu client gửi lên bị bỏ", _chay(_hd(vgb_pt_thanh_toan="Công nợ", vgb_tk_doi_tac="1311", vgb_tien_doi_tac=5))[0], giu)


@ca("v1266 lỗi đọc tài khoản không chặn ghi sổ: giữ 131 và ghi nhật ký")
def _():
	kq, log = _chay(_hd(), hong=True)
	la("giữ 131", kq, (None, 0, 108000))
	la("có nhật ký", len(log), 1)


@ca("v1266 trả hàng: app giao đồ ăn theo tờ gốc; thẻ, tờ gốc 131 và luồng Hoàn tiền giữ Có khách")
def _():
	def tra(goc, **k):
		return _chay(_hd(is_return=1, return_against="G", grand_total=-108000, outstanding_amount=-108000, **k), goc=goc)[0]
	g = D(vgb_tk_doi_tac="1311", vgb_tien_doi_tac=108000, vgb_pt_thanh_toan="GrabFood")
	la("Grab", tra(g), ("1311", -108000, 0))
	giu = (None, 0, -108000)
	la("luồng Hoàn tiền", tra(g, flags={"vgb_hoan_tien_khach": True}), giu)
	la("OnePay", tra(D(g, vgb_tk_doi_tac="1315", vgb_pt_thanh_toan="OnePay")), giu)
	la("tờ gốc 131", tra(D(vgb_pt_thanh_toan="GrabFood")), giu)


@ca("v1266 bản đồ sổ không có dòng khách để chuyển: giữ nguyên sổ, bỏ dấu, không ném lỗi")
def _():
	d = _hd(vgb_tk_doi_tac="1311", vgb_tien_doi_tac=108000)
	with patch.object(B, "frappe", NS(_dict=D, log_error=lambda *a: None)):
		dong = [_dong(1, tk="khác")]
		la("giữ", B.doi_so_cai(d, dong), dong)
	la("bỏ dấu", (d.get(B.O_TK), d.get(B.O_TIEN)), (None, 0))
	dung("không dấu thì trả nguyên danh sách", B.doi_so_cai(_hd(), dong) is dong)


@ca("v1266 tiền thu khi giao tính như trước khi tách kênh; phí Grab Dine-Out dùng tài khoản GrabFood")
def _():
	la("cộng phần đối tác", B.con_no_ke_ca_doi_tac({"outstanding_amount": 0, B.O_TIEN: 500}), 500)
	la("tờ trả hàng không cộng", B.con_no_ke_ca_doi_tac({"outstanding_amount": 0, B.O_TIEN: -500}), 0)
	from vagabond import can_tru_phi, thu_tien
	hoi = []
	with patch.object(thu_tien, "tk_tien_thu", lambda ct, pt: (hoi.append(pt), (None, None))[1]):
		can_tru_phi._tk_cho("CT", "Grab Dine-Out")
	la("hỏi hình thức", hoi, ["GrabFood"])
	from vagabond import van_don
	dung("vận đơn đọc ô tiền đối tác", B.O_TIEN in van_don.COT_HOA_DON_THU)
