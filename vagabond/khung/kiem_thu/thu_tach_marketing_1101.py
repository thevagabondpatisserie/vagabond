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
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "tach_marketing_1101.js"), json.dumps(bo)],
		capture_output=True, text=True, timeout=120)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	return json.loads(r.stdout)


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
	r = subprocess.run(["node", "-e", """
const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');
const a=s.indexOf("k: 'MKT'");const b=s.indexOf('keys:',a);const c=s.indexOf(']',b);
process.stdout.write(JSON.stringify(eval('('+s.slice(s.indexOf('[',b),c+1)+')')));
""", os.path.join(GOC, "public", "js", "bep", "02-trang-chu.js")], capture_output=True, text=True, timeout=30)
	la("đọc được danh sách ô", r.returncode, 0)
	la("đúng các ô Marketing", json.loads(r.stdout), O_MKT)
