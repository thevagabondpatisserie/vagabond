"""v1421: anh Việt chọn 02/01/2027, phiếu Kho D1, Kho NVHTN tự đếm lệch dưới 2 triệu thì vào sổ luôn.

Dữ liệu trong ca là giả. Đường ghi sổ thật, đối chiếu Nợ 1381, Có 3381 ở kiem_that/thu_kiem_ke_cua_hang_1421.
"""
import subprocess
import unittest.mock as um
from pathlib import Path
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

if not hasattr(_fr.utils, "get_url"):
	_fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import giao_viec, hooks, kiem_ke as kk, tin_kho, viec_can_lam  # noqa: E402

KHO = "Kho D1 - TV"
NAY = "2027-01-03"


class P(NS):
	def get(self, k, d=None):
		return getattr(self, k, d)

	def check_permission(self, *a):
		pass


def _phieu(**k):
	o = dict(name="KK-1", kho=KHO, ghi_chu="Đếm tối", trang_thai="Chờ duyệt", ngay_kiem=NAY, vgb_may_chia=0, vgb_cua_hang_dem=0, stock_reconciliation=None,
		items=[P(item_code="A", item_name="Ly mẫu", so_luong=9, da_dem=1, ton_he_thong=10)])
	o.update(k)
	return P(**o)


def _dau(moi, cu, giu=(KHO,), duyet=False):
	"""Chạy móc lưu phiếu, trả dấu máy chủ đặt."""
	moi.get_doc_before_save = lambda: cu
	with um.patch.object(kk, "nowdate", lambda: NAY), um.patch.object(kk, "duoc_duyet", lambda: duyet), um.patch.object(viec_can_lam, "_kho_cua", lambda *a: list(giu)):
		kk.giu_dau_cua_hang(moi)
	return moi.vgb_cua_hang_dem


@ca("v1421: chỉ người giữ Kho D1, Kho NVHTN chốt đúng ngày kiểm thì phiếu được vào sổ luôn; màn gửi sẵn dấu không có tác dụng")
def _ai_duoc():
	dang = lambda **k: _phieu(trang_thai="Đang kiểm", **k)
	la("người giữ kho chốt", _dau(_phieu(), dang()), 1)
	nv = "Kho NVHTN - TV"
	la("Kho NVHTN", _dau(_phieu(kho=nv), dang(kho=nv), giu=(nv,)), 1)
	la("người ghi sổ được tự chốt", _dau(_phieu(), dang(), giu=(), duyet=True), 1)
	la("người không giữ kho, màn gửi sẵn dấu", _dau(_phieu(vgb_cua_hang_dem=1), dang(), giu=("Kho NVHTN - TV",)), 0)
	la("kho khác", _dau(_phieu(kho="Kho tổng 307 - TV"), dang(kho="Kho tổng 307 - TV"), giu=("Kho tổng 307 - TV",), duyet=True), 0)
	la("đếm cho ngày trước", _dau(_phieu(ngay_kiem="2027-01-02"), dang(ngay_kiem="2027-01-02")), 0)
	la("phiếu đếm bao bì bánh mùa", _dau(_phieu(ghi_chu=kk.GHI_CHU_BAO_BI % NAY), dang(ghi_chu=kk.GHI_CHU_BAO_BI % NAY)), 0)
	la("lập thẳng ở Chờ duyệt, không qua bước đếm", _dau(_phieu(vgb_cua_hang_dem=1), None), 0)
	la("phiếu huỷ mở thẳng sang chốt", _dau(_phieu(), _phieu(trang_thai="Đã huỷ", vgb_cua_hang_dem=1)), 0)
	la("còn đang đếm", _dau(dang(vgb_cua_hang_dem=1), dang()), 0)


@ca("v1421: chốt rồi mà đổi số, đổi kho, đổi ngày hay mở lại thì mất dấu; lưu lại nguyên vẹn và lúc máy ghi sổ thì giữ")
def _giu_dau():
	cu = _phieu(vgb_cua_hang_dem=1)
	la("lưu lại nguyên vẹn", _dau(_phieu(), cu), 1)
	la("máy ghi sổ xong", _dau(_phieu(trang_thai="Đã ghi sổ"), cu), 1)
	la("đổi số", _dau(_phieu(items=[P(item_code="A", so_luong=8, da_dem=1)]), cu), 0)
	la("đổi kho", _dau(_phieu(kho="Kho NVHTN - TV"), cu), 0)
	la("đổi ngày", _dau(_phieu(ngay_kiem="2027-01-02"), cu), 0)
	la("mở lại", _dau(_phieu(trang_thai="Đang kiểm"), cu), 0)
	la("phiếu cũ chưa có dấu thì không tự có", _dau(_phieu(), _phieu()), 0)
	dung("nối vào móc lưu", "vagabond.kiem_ke.giu_dau_cua_hang" in hooks.doc_events["Phieu Kiem Ke"]["before_validate"])


@ca("v1421: tiền lệch là thiếu cộng thừa, không bù trừ; hàng theo lô tính theo dòng đếm; đúng 2 triệu là đã phải chờ")
def _muc():
	r = lambda d, v: {"voucher_detail_no": d, "stock_value_difference": v}
	la("không bù trừ", kk.tong_lech([r("a", -1600000), r("b", 600000)]), 2200000)
	la("lô ra hết rồi vào lại", kk.tong_lech([r("a", -5000000), r("a", 4900000)]), 100000)
	la("không dòng nào", kk.tong_lech([]), 0)

	def chan(v):
		with um.patch.object(_fr, "get_all", lambda *a, **k: [r("a", v)], create=True):
			try:
				kk._chan_qua_muc(NS(name="PKK-1"))
				return "qua"
			except kk.LechQuaMuc:
				return "chờ"
	la("quanh mức", [chan(v) for v in (1999999, -1999999, 2000000, -2000000, 5000000)], ["qua", "qua", "chờ", "chờ", "chờ"])


def _vao(doc, ghi):
	nk, dat = [], []
	db = NS(commit=lambda: nk.append("commit"), rollback=lambda **k: nk.append("rollback"), set_value=lambda *a, **k: dat.append(a[2:4]))
	with um.patch.object(_fr, "db", db), um.patch.object(_fr, "get_doc", lambda *a, **k: doc), um.patch.object(_fr.utils, "strip_html", lambda x: x, create=True), \
			um.patch.object(_fr, "message_log", [], create=True), um.patch.object(kk, "_duoc_dem", lambda: None), um.patch.object(kk, "_vao_tu_dong", lambda kho: {}), \
			um.patch.object(kk, "_ghi_so", lambda ten, vao, tu_dong=False: ghi(nk)), um.patch.object(tin_kho, "bao_dem_chua_vao_so", lambda d, ly: nk.append("báo:" + ly)):
		return kk.vao_so_cua_hang(doc.name), nk, dat


@ca("v1421: dưới mức thì vào sổ; từ mức trở lên thì lùi hết, bỏ dấu để nhịp nền không thử lại, báo kế toán; bấm lại không ghi lần hai")
def _cua_vao_so():
	ghi_duoc = lambda nk: (nk.append("ghi"), {"name": "PKK-1", "khong_doi": False})[1]
	kq, nk, dat = _vao(_phieu(vgb_cua_hang_dem=1), ghi_duoc)
	la("vào sổ", (kq["da_ghi"], kq["name"], nk, dat), (1, "PKK-1", ["ghi", "commit"], []))

	def qua(nk):
		raise kk.LechQuaMuc("Phiếu lệch từ 2 triệu trở lên.")
	kq, nk, dat = _vao(_phieu(vgb_cua_hang_dem=1), qua)
	la("chờ kế toán", (kq["da_ghi"], nk, dat), (0, ["rollback", "báo:Phiếu lệch từ 2 triệu trở lên.", "commit"], [("vgb_cua_hang_dem", 0)]))

	def thieu_gia(nk):
		raise _fr.ValidationError("chưa có giá vốn")
	kq, nk, dat = _vao(_phieu(vgb_cua_hang_dem=1), thieu_gia)
	la("món chưa có giá vốn: giữ số, nói lý do", (kq["da_ghi"], kq["ly_do"], dat), (0, "chưa có giá vốn", []))
	la("không có dấu thì không ghi", _vao(_phieu(), ghi_duoc)[:2], ({"ok": 1, "da_ghi": 0, "ly_do": ""}, []))
	la("đã ghi sổ thì trả kết quả cũ", _vao(_phieu(vgb_cua_hang_dem=1, trang_thai="Đã ghi sổ", stock_reconciliation="PKK-9"), ghi_duoc)[:2],
		({"ok": 1, "da_ghi": 1, "name": "PKK-9", "khong_doi": False}, []))


@ca("v1421: phiếu máy sắp ghi sổ thì không giao, không nhắn ai duyệt; phiếu chờ kế toán thì vẫn có; nhịp nền chỉ ghi phiếu còn dấu")
def _khong_nhac_thua():
	def nhan(p):
		ra = []
		with um.patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: ra.append(k.get("ma_tin"))):
			tin_kho.khi_doi_phieu_kiem_ke(p)
		return ra
	la("máy sắp ghi", nhan(_phieu(vgb_cua_hang_dem=1)), [])
	la("chờ kế toán", nhan(_phieu()), ["kho_kiem_ke_cho_duyet"])
	dung("giao việc hỏi cùng một hàm", "kiem_ke.may_vao_so_duoc(doc)" in Path(giao_viec.__file__).read_text(encoding="utf-8"))
	ghi = []
	ds = [_phieu(vgb_cua_hang_dem=1), _phieu(name="KK-2")]
	for p in ds:
		P.__getitem__ = P.get
	with um.patch.object(_fr, "get_all", lambda *a, **k: ds, create=True), um.patch.object(_fr.utils, "add_days", lambda *a: NAY, create=True), \
			um.patch.object(kk, "nowdate", lambda: NAY), um.patch.object(kk, "_thu_ghi_so", lambda ten, kho: ghi.append(ten)):
		kk.ghi_so_dem_con_lai()
	la("chỉ phiếu còn dấu", ghi, ["KK-1"])


@ca("v1421: màn Kiểm kê, người giữ kho chốt thì lưu rồi gọi ghi sổ; rớt mạng lúc ghi sổ không mở lại phiếu; kho khác như cũ")
def _man():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "kiem_ke_cua_hang_1421.js")], capture_output=True, text=True, timeout=60)
	dung((r.stdout + r.stderr)[-1500:], r.returncode == 0)
