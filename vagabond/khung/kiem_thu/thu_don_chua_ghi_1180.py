# -*- coding: utf-8 -*-
"""v1180 (lỗi nhân viên báo 29/12/2026): mỗi tối một tin đơn chưa ghi sổ, đơn tặng nhắc riêng đúng người giữ việc.
Đơn, tên, tài khoản trong ca đều bịa."""
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la
from vagabond.khung.kiem_thu.thu_tin_zalo_604 import nap

gia_lap()
from vagabond import don_chua_ghi as dcg, hang_tang as ht  # noqa: E402


class D(dict):
	__getattr__ = dict.get


def don(ten, ly_do="san_sang", chang="", **k):
	return D(dict(name=ten, ly_do=ly_do, chang_tang=chang, vgb_pt_thanh_toan="Hàng tặng" if chang else "Tiền mặt", hom_nay=1,
		posting_date="2026-12-29", grand_total=10000, custom_pancake_display_id="P" + ten, owner="", vgb_tang_ly_do=""), **k)


@ca("v1180 mỗi đơn rơi đúng một dòng: máy đang ghi, máy kẹt, chờ người, và ba tay của đơn tặng theo chặng")
def _chia():
	ds = [don("A"), don("B"), don("C", "chua_ve_tien"), don("T1", "tang_chua_khai", "chua_khai"), don("T2", "tang_tu_choi", "tu_choi"),
		don("T3", "tang_cho_duyet", "cho_quan_ly"), don("T4", "tang_cho_duyet", "cho_duyet"), don("T5", "san_sang", "cho_ghi_so")]
	n = dcg.chia(ds, {"A"})
	la("chia", {k: [r.name for r in v] for k, v in n.items()}, {"dang_ghi": ["A"], "may_ket": ["B", "T5"], "nguoi": ["C"],
		"tang_khai": ["T1", "T2"], "tang_ql": ["T3"], "tang_gd": ["T4"]})
	la("không rơi, không trùng", sum(map(len, n.values())), len(ds))
	tieu, dong = dcg.soan_tin_toi(n, {"chua_ve_tien": "Máy chưa nhận ra tiền"})
	la("tiêu đề bằng số trên màn", tieu, "Còn 8 đơn chưa ghi sổ, 80.000 đ")
	dung("đơn tặng không đổ cho Sales", "4 đơn tặng: máy đã nhắc riêng người đang giữ việc." in dong)
	dung("đơn đang ghi nói rõ không phải làm", "1 đơn máy đang ghi, không cần làm gì." in dong)
	la("chỉ còn đơn tặng hoặc đang ghi thì không có tin chung", dcg.soan_tin_toi(dcg.chia([ds[0], ds[3]], {"A"}), {}), None)


def _nhac(ds, ql=("ql1@vi.du", "ql2@vi.du")):
	goi = []
	kz = NS(bao_hoac_ghi_loi=lambda loai, cd, tieu, dong, **k: goi.append(dict(k, tieu=tieu, dong=dong)))
	g = dict(nowdate=lambda: "2026-12-29", frappe=NS(utils=NS(get_url=lambda p: "https://x" + p)))
	hang = NS(ds_quan_ly=lambda: [{"u": u, "gd": 0} for u in ql] + [{"u": "gd@vi.du", "gd": 1}], nguoi_lap=lambda n, chu: chu or "")
	import vagabond
	with patch.dict(sys.modules, {"vagabond.kenh_zalo": kz, "vagabond.hang_tang": hang}), \
			patch.object(vagabond, "kenh_zalo", kz, create=True), patch.object(vagabond, "hang_tang", hang, create=True):
		nap("ban_hang.py", "_nhac_don_tang", g)(dcg.chia(ds))
	return goi


@ca("v1180 nhắc đơn tặng: chưa khai về người lập, qua một ngày hoặc không rõ người lập thêm quản lý cửa hàng, chờ quản lý về đúng người được chọn, chờ duyệt về Giám đốc; không tin nào vào nhóm")
def _nhac_dung_nguoi():
	goi = _nhac([don("M", "x", "chua_khai", owner="nv1@vi.du"), don("C", "x", "tu_choi", owner="nv2@vi.du", posting_date="2026-12-28", vgb_tang_y_kien="Sai món"),
		don("K", "x", "chua_khai"), don("Q", "x", "cho_quan_ly", vgb_tang_ql="ql1@vi.du"), don("G", "x", "cho_duyet")])
	la("người nhận và mã tin", [(x["ma_tin"], x["nguoi_giu"]) for x in goi], [("bh_tang_can_khai", ["nv1@vi.du"]),
		("bh_tang_can_khai", ["nv2@vi.du"]), ("bh_tang_can_khai", ["ql1@vi.du", "ql2@vi.du"]), ("bh_tang_cho_ql", ["ql1@vi.du"]),
		("bgd_tang_cho_duyet", [])])
	dung("không vào nhóm, chỉ người giữ", all(x["vao_nhom"] == 0 and x["chi_giu"] == 1 for x in goi))
	la("mỗi người mỗi ngày một khoá", len({x["khoa"] for x in goi}), len(goi))
	la("một đơn thì link mở thẳng đơn", goi[0]["link"], "https://x/don-con-treo?mo=M")
	dung("bị từ chối nói rõ ý kiến", "bị từ chối: Sai món" in goi[1]["dong"][0])
	dung("tin quản lý kê hai đơn, không kê đơn mới hôm nay", goi[2]["tieu"] == "Còn 2 đơn tặng chưa khai xong" and "#PM" not in str(goi[2]["dong"]))
	dung("không lộ tiền trong tin Bán hàng", not any("10.000" in str(x["dong"]) + x["tieu"] for x in goi))
	la("không có đơn tặng thì im", _nhac([don("A")]), [])


@ca("v1180 đơn chưa khai xong không tính là chờ duyệt: thiếu lý do, thiếu ảnh đền bù, chưa chọn quản lý; đủ rồi hoặc đã duyệt thì không")
def _chua_khai():
	du = dict(docstatus=0, vgb_pt_thanh_toan="Hàng tặng", vgb_tang_loai="noi_bo", vgb_tang_ma_ly_do="N1", vgb_tang_ly_do="Thử món, kiểm mẻ")
	f = ht.chua_khai_xong
	la("đủ, quà không cần quản lý", f(dict(du, vgb_tang_ql_tt=ht.QL_KHONG_CAN)), False)
	la("chờ quản lý mà chưa chọn ai", f(dict(du, vgb_tang_ql_tt=ht.QL_CHO)), True)
	la("đã chọn quản lý", f(dict(du, vgb_tang_ql_tt=ht.QL_CHO, vgb_tang_ql="ql1@vi.du")), False)
	la("trống lý do", f(dict(du, vgb_tang_ly_do="")), True)
	bu = dict(du, vgb_tang_loai="den_bu", vgb_tang_ma_ly_do="D3", vgb_tang_ly_do="Bánh hỏng, sai mẫu: Khách Thử")
	la("đền bù không ảnh", (f(bu, 0), f(bu, 1)), (True, False))
	la("đã duyệt, đã ghi sổ, từ chối thì thôi", (f(dict(du, vgb_tang_ly_do="", vgb_tang_duyet=ht.TT_DUYET)),
		f(dict(du, vgb_tang_ly_do="", docstatus=1)), f(dict(du, vgb_tang_ly_do="", vgb_tang_duyet=ht.TT_TU_CHOI))), (False,) * 3)


@ca("v1180 máy chỉ tự kéo đơn Sales của ngày trước, bill quầy đã đủ điều kiện vẫn để lượt của quầy")
def _khong_keo_quay():
	import inspect
	import frappe
	import vagabond
	from vagabond import ghi_so_dieu_kien
	f = nap("ban_hang.py", "_duoc_tu_keo", dict(vagabond.__dict__, getdate=frappe.utils.getdate, ghi_so_dieu_kien=ghi_so_dieu_kien, SO_NGAY_KEO=7))
	r = don("S", posting_date="2026-12-28", hom_nay=0, vgb_quay="", customer="K1")
	dung("bill quầy không kéo", not f(D(r, vgb_quay="TCV"), "2026-12-29"))
	la("đơn Sales như cũ", bool(f(r, "2026-12-29")), True)
	dung("chữ ký giữ", list(inspect.signature(f).parameters)[:2] == ["r", "hom_nay"])
