"""v1269: hai đơn cùng món ghi sổ cùng lúc. Lượt phải chờ khoá đọc tồn theo số mới nhất, không theo
ảnh chụp dữ liệu có từ trước khi chờ. Thứ tự khoá thật với hai tiến trình nằm ở
bench_thu/kho_tang_243.anh_chup_cu; ở đây chỉ chốt phép chọn số và chỗ gọi."""
import sys
from unittest.mock import patch

from .nen import ca, dung, la
from .thu_tru_kho_bu_550 import A, D, Hop, KHO, NS, tb
from vagabond import hach_toan_kho as hk


def _kho(cau_khoa, theo_so, theo_gio=None):
	"""Bin trả `cau_khoa` qua câu khoá; sổ kho đọc thường trả ảnh chụp cũ."""
	cau = []

	def sql(q, a=None, **k):
		cau.append(q)
		return [(cau_khoa,)] if cau_khoa is not None and "for update" in q else []

	def ton(ma, kho, ngay=None, gio=None):
		cau.append("so")
		return theo_so if ngay is None else theo_gio
	return cau, (patch.object(hk.frappe, "db", NS(sql=sql)),
		patch.dict(sys.modules, {"erpnext": NS(), "erpnext.stock": NS(), "erpnext.stock.utils": NS(get_stock_balance=ton)}))


def _chay(ham, *a, **k):
	cau, (p1, p2) = _kho(*a, **k)
	with p1, p2:
		return ham(), cau


@ca("v1269 trừ bù: đơn trước vừa lấy 4 trong 5 bánh thì đơn sau thấy còn 1, không thấy 5")
def _tru_bu():
	kq, cau = _chay(lambda: tb._ton({A: 4}, khoa=True), 1, 5)
	la("tồn theo câu khoá", kq, {A: 1.0})
	dung("khoá trước, đọc sổ sau", "for update" in cau[0] and cau[1] == "so")
	la("màn chỉ xem thì không khoá", _chay(lambda: tb._ton({A: 4}), 1, 5), ({A: 5.0}, ["so"]))


@ca("v1269 xét tồn: lấy số nhỏ nhất của Bin, tồn hiện tại và tồn lúc bán; Bin bằng 0 không bị bỏ qua")
def _nho_nhat():
	def ham():
		return hk.ton_sau_khoa("M", KHO, "2027-01-01", "10:00:00")
	la("Bin nhỏ nhất", _chay(ham, 1, 5, 5)[0], 1.0)
	la("Bin 0", _chay(ham, 0, 5, 5)[0], 0.0)
	la("lúc bán nhỏ nhất", _chay(ham, 9, 8, 2)[0], 2.0)
	la("hiện tại nhỏ nhất", _chay(ham, 9, 3, 8)[0], 3.0)
	la("chưa có Bin thì theo sổ kho", _chay(ham, None, 0, 0)[0], 0.0)


@ca("v1269 đường ghi sổ hoá đơn: tồn ảnh chụp đủ mà Bin đã hết thì ghi sổ không trừ kho, chờ trừ bù")
def _xet_ton():
	for so, con in (((1, 5, 5), "còn 1"), ((9, 9, 2), "còn 2")):
		_xet_mot(so, con)


def _xet_mot(so, con):
	bo, chia = [], []
	doc = D(update_stock=1, posting_date="2027-01-02", posting_time="10:00:00", packed_items=[],
		items=[D(item_code="M", warehouse=KHO, stock_qty=4)])
	from vagabond import hang_tang_kho
	with patch.object(hk.frappe, "get_cached_value", lambda *a: 1, create=True), \
			patch.object(hang_tang_kho, "chia_lo_xuat", lambda *a: chia.append(a)), \
			patch.object(hk, "_bo_tru_kho", lambda d, ly_do: bo.append(ly_do)):
		_chay(lambda: hk.xet_ton(doc), *so)
	la("không chia lô", chia, [])
	dung("lý do nêu " + con, len(bo) == 1 and con in bo[0])


@ca("v1269 hai lượt trừ bù cùng một hoá đơn: lượt chờ khoá thấy lượt kia đã trừ thì dừng, không lập phiếu thứ hai")
def _hai_luot():
	def chay(**moi):
		h = Hop({A: 4}, {A: 7})
		h.si.update(docstatus=1, vgb_ly_do_chua_tru_kho="Thiếu hàng")
		dong = D({o: h.si.get(o) for o in tb.O_TRU_BU})
		dong.update(moi)

		class Khoa(list):
			def append(self, a):
				list.append(self, a)
				return [dong] if a == (h.si.name,) else None
		h.khoa = Khoa()
		return h, h.chay()
	for ten, moi in (("đã đủ", {"vgb_chua_tru_kho": 0}), ("một phần", {"vgb_tru_bu": "Một phần"}),
			("phần còn chờ đổi", {"vgb_ly_do_chua_tru_kho": "Còn chờ hàng về: 1"}), ("đã huỷ", {"docstatus": 2})):
		h, r = chay(**moi)
		la(ten + ": không lập phiếu, không ghi hoá đơn", (h.phieu, h.ghi, r["ok"]), ([], [], 1))
		dung(ten + ": báo lượt khác", "lượt khác" in r["bo_qua"])
	h, r = chay()
	la("không ai chen vào thì trừ bình thường", h.phieu, [("PXD-1", {A: 4.0})])
	dung("trừ bù đọc tồn có khoá", h.ton_khoa is True)
	for a, b in ((None, ""), ("", None), (0, None)):
		dung("NULL, rỗng, 0 là một", not tb.luot_khac_vua_tru({"vgb_tru_bu": a}, {"vgb_tru_bu": b}))
