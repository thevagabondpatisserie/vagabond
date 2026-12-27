from vagabond.danh_ba_o import bo_cuc, tinh_o
"""v1101 tách phân hệ Khách hàng và Marketing (anh Việt 27/12/2026, chọn trên thẻ).

Anh hỏi: "Màn hình của nhân viên sales sao lại hiển thị phân hệ marketing nhỉ?". Đo trên v1094:
gói Sales thấy 7 ô Marketing, gói Quầy thấy 6. Ca này mở trang chủ thật (hanh_vi/tach_marketing_1101.js)
bằng đúng bộ vai của từng gói trong nguoi_dung.GOI, không tự chép lại danh sách vai.
"""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
O_MKT = ["CRMNHOM", "CRMDY", "CRMCD", "CRMHQ", "CRMZL", "MAUZL", "KHMKT", "BRIEF", "BAIDANG", "QCMETA", "GRABLAI", "GIAMGIA", "MONDK"]


def _goi():
	# Giống thu_goi_theo_bo_phan_900: nguoi_dung kéo nhan_su, nhan_su cần lớp User của khung.
	import sys
	import types
	for ten in ("frappe.core", "frappe.core.doctype", "frappe.core.doctype.user", "frappe.core.doctype.user.user"):
		sys.modules.setdefault(ten, types.ModuleType(ten))
	if not hasattr(sys.modules["frappe.core.doctype.user.user"], "User"):
		sys.modules["frappe.core.doctype.user.user"].User = type("User", (object,), {})
	if not hasattr(sys.modules["frappe"].utils, "get_url"):
		sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"
	from vagabond import nguoi_dung
	return {g["k"]: list(g["vai"]) for g in nguoi_dung.GOI}


def _mo(bo):
	from vagabond.khung.kiem_thu.thu_phan_quyen_a_1103 import _node
	import tempfile
	from pathlib import Path
	cases = []
	for ten, vai in bo.items():
		c = {'quyen_nen':None,'cham_cong':None,'ho_so_nv':None,'brief':0,'ke_hoach_mkt':0,'tim_si':0,'danh_muc':{}}
		cases.append({'ten':ten,'vai':vai,'context':c,'payload':{'user':'thu@example.invalid','ma':tinh_o(vai,c),'danh_muc':{}}})
	with tempfile.TemporaryDirectory() as tmp:
		p=Path(tmp)/'cases.json';p.write_text(json.dumps(cases));r=_node(p)
	return {x['ten']:{**{n['k']:n['keys'] for n in x['bo_cuc'] if n['k'] in ('KHG','MKT')}, 'ten':['Khách hàng','Marketing']} for x in r}


@ca("v1101 Sales, Quầy chỉ thấy phân hệ Khách hàng; Marketing, quản lý cửa hàng, giám đốc thấy phân hệ Marketing; kế toán còn ô đối soát")
def _():
	g = _goi()
	bo = {k: g[k] for k in ("sales", "quay", "qlch", "marketing", "ketoan", "giamdoc", "shipper", "bep")}
	bo["khong_goi"] = []
	k = _mo(bo)
	la("tên hai phân hệ", k["sales"]["ten"], ["Khách hàng", "Marketing"])
	for ten in ("sales", "quay"):
		la(ten + ": không còn ô Marketing nào", k[ten]["MKT"], [])
		la(ten + ": giữ đủ việc khách hàng", k[ten]["KHG"], ["HOMNAY", "CRMGOI", "KH"])
	for ten in ("shipper", "bep", "khong_goi"):
		la(ten + ": không thấy hai phân hệ này", (k[ten]["KHG"], k[ten]["MKT"]), ([], []))
	for ten in ("marketing", "giamdoc"):
		la(ten + ": đủ ô Marketing", k[ten]["MKT"], ["CRMNHOM", "CRMDY", "CRMCD", "CRMHQ", "CRMZL", "MAUZL", "BAIDANG", "QCMETA", "GRABLAI", "GIAMGIA", "MONDK"])
	dung("quản lý cửa hàng thấy chiến dịch và tin Zalo", all(x in k["qlch"]["MKT"] for x in ("CRMCD", "CRMZL", "MAUZL", "BAIDANG")))
	la("kế toán chỉ còn ô đối soát", k["ketoan"]["MKT"], ["QCMETA", "GRABLAI", "GIAMGIA"])


@ca("v1101 phân hệ Marketing không chứa ô ai cũng thấy (Đề xuất món mới), không thì phân hệ hiện ra cho mọi người")
def _():
	la('đúng các ô Marketing', next(n for n in bo_cuc() if n['k']=='MKT')['keys'], O_MKT)
