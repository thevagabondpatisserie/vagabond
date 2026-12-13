"""Ca kiểm v800: vai riêng "VGB - Cài đặt nhân sự" mở các màn Cài đặt nhân sự cho người không phải
Kế toán, giám đốc (anh Việt 13/12/2026: quản lý cửa hàng không thấy nút Cài đặt nhân sự).

Chạy THẬT các cửa máy chủ (cham_cong, onboard, bo_phan_ns, cong_viec, bao_cao_ns) với vai giả: qua cửa thì
hàm đi tiếp tới chỗ đọc cơ sở dữ liệu, ở đó ca chặn bằng một lỗi đánh dấu. Các màn KHÔNG thuộc Cài đặt
nhân sự (Báo cáo nhân sự) vẫn chỉ Kế toán và giám đốc. Hàm trình duyệt chạy bằng node. Dữ liệu giả."""

import json
import os
import subprocess
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import onboard, bo_phan_ns, cong_viec, bao_cao_ns, vai_cua_hang

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAI_MOI = "VGB - Cài đặt nhân sự"
QLCH = ["VGB - Quản lý cửa hàng", "Sales Manager", "Sales User"]


class _Chan(Exception):
	"""Ném bởi frappe.throw: cửa từ chối."""


class _QuaCua(Exception):
	"""Ném khi hàm đã qua cửa và chạm cơ sở dữ liệu."""


def _qua_cua(ham, vai):
	"""'qua' khi cửa cho qua (hàm chạm tới cơ sở dữ liệu), 'chan' khi cửa từ chối."""
	def throw(m, *a, **k):
		raise _Chan(m)

	def db_cham(*a, **k):
		raise _QuaCua()
	db = NS(sql=db_cham, get_value=db_cham, get_all=db_cham, exists=db_cham)
	f = cc.frappe
	with patch.object(f, "get_roles", lambda u=None: list(vai), create=True), \
			patch.object(f, "throw", throw, create=True), \
			patch.object(f, "db", db, create=True), \
			patch.object(f, "get_all", db_cham, create=True), \
			patch.object(f, "get_doc", db_cham, create=True), \
			patch.object(f, "PermissionError", Exception, create=True), \
			patch.object(f, "session", NS(user="nguoi@example.com"), create=True), \
			patch.object(cc, "_cd", db_cham), \
			patch.object(onboard, "_cai_dat_tho", db_cham):
		try:
			ham()
		except _Chan:
			return "chan"
		except _QuaCua:
			return "qua"
	return "qua"


CUA_CAI_DAT = (
	("cham_cong.cai_dat_xem", lambda: cc.cai_dat_xem()),
	("cham_cong.cai_dat_luu", lambda: cc.cai_dat_luu(du_lieu="{}", ban=None, lay_ip_cho="")),
	("cham_cong.ds_nguoi", lambda: cc.ds_nguoi()),
	("onboard.cai_dat_xem", lambda: onboard.cai_dat_xem()),
	("onboard.cai_dat_luu", lambda: onboard.cai_dat_luu(du_lieu="{}")),
	("bo_phan_ns.ds", lambda: bo_phan_ns.ds()),
	("cong_viec.cai_dat_xem", lambda: cong_viec.cai_dat_xem()),
	("bao_cao_ns.cai_dat_tong_quan", lambda: bao_cao_ns.cai_dat_tong_quan()),
)


@ca("v800 la_cai_dat_ns: Kế toán, giám đốc hoặc vai VGB - Cài đặt nhân sự; quản lý cửa hàng thường thì không")
def _thuan():
	la("tên vai một nguồn", cc.VAI_CAI_DAT_NS, VAI_MOI)
	dung("vai riêng", cc.la_cai_dat_ns(QLCH + [VAI_MOI]))
	dung("Kế toán", cc.la_cai_dat_ns(["Accounts Manager"]))
	dung("giám đốc", cc.la_cai_dat_ns(["Giám đốc"]))
	la("quản lý cửa hàng không có vai riêng", cc.la_cai_dat_ns(QLCH), False)
	la("Phòng Nhân sự không tự có", cc.la_cai_dat_ns(["VGB - Phòng Nhân sự"]), False)
	la("không có vai", cc.la_cai_dat_ns([]), False)
	la("vai riêng KHÔNG thành Kế toán, giám đốc", cc.la_ke_toan_gd([VAI_MOI]), False)


@ca("v800 chạy THẬT mọi cửa của Cài đặt nhân sự: vai riêng qua, quản lý cửa hàng không có vai bị chặn, Kế toán vẫn qua")
def _cua_that():
	for ten, ham in CUA_CAI_DAT:
		la(ten + ": vai riêng", _qua_cua(ham, QLCH + [VAI_MOI]), "qua")
		la(ten + ": quản lý cửa hàng", _qua_cua(ham, QLCH), "chan")
		la(ten + ": Kế toán", _qua_cua(ham, ["Accounts Manager"]), "qua")


@ca("v800 vai riêng KHÔNG mở các màn ngoài Cài đặt nhân sự: Báo cáo nhân sự vẫn chỉ Kế toán và giám đốc")
def _ngoai_pham_vi():
	ham = lambda: bao_cao_ns.bao_cao_tong_quan()
	la("Báo cáo nhân sự: vai riêng", _qua_cua(ham, QLCH + [VAI_MOI]), "chan")
	la("Báo cáo nhân sự: Kế toán", _qua_cua(ham, ["Accounts Manager"]), "qua")


@ca("v800 vai được dựng lúc migrate (BANG_VAI), cùng tên với máy chủ và app")
def _dung_vai():
	la("BANG_VAI có vai", [m for m in vai_cua_hang.BANG_VAI if m["vai"] == cc.VAI_CAI_DAT_NS],
		[{"vai": VAI_MOI, "ho_so": "", "them_san": ()}])
	src = open(os.path.join(GOC, "public", "js", "bep", "82-onboard.js"), encoding="utf-8").read()
	dung("app dùng đúng tên vai", "var VAI_CAI_DAT_NS = '%s';" % VAI_MOI in src)


def _node(js):
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr)
	return json.loads(r.stdout)


def _cat(src, dau):
	i = src.index("\n" + dau)
	return src[i + 1:src.index("\n}\n", i) + 2]


@ca("v800 app: ô Cài đặt nhân sự và các màn cài đặt mở theo coMoCaiDatNs; Báo cáo, Mời nhân viên, ô Nhân viên giữ coQuyenCaiDatNs")
def _app():
	b = os.path.join(GOC, "public", "js", "bep")
	ob = open(os.path.join(b, "82-onboard.js"), encoding="utf-8").read()
	i = ob.index("var OB_VAI_CAI_DAT")
	dau = ob[i:ob.index("\n", ob.index("function coMoCaiDatNs("))]
	js = ("var vai=[];function hasRole(v){return vai.indexOf(v)>=0;}" + dau +
		";var kq={};[[%s],[%s],[%s]].forEach(function(v,i){vai=v;kq[i]=[coMoCaiDatNs(),coQuyenCaiDatNs()];});"
		"process.stdout.write(JSON.stringify(kq));") % (
		",".join(json.dumps(x) for x in QLCH + [VAI_MOI]), ",".join(json.dumps(x) for x in QLCH), '"Accounts Manager"')
	kq = _node(js)
	la("vai riêng: mở Cài đặt, không thành Kế toán", kq["0"], [True, False])
	la("quản lý cửa hàng", kq["1"], [False, False])
	la("Kế toán", kq["2"], [True, True])
	# Cổng của từng màn cài đặt đi qua coMoCaiDatNs.
	for tep, ham in (("82-onboard.js", "async function scrNsCaiDat("), ("91-cai-dat-cham-cong.js", "async function scrCdCc("),
			("93-quyen-ns.js", "async function scrQuyenNs("), ("94-nhan-su-them.js", "async function scrNsCdGom(")):
		than = _cat(open(os.path.join(b, tep), encoding="utf-8").read(), ham)
		dung(tep + ": cổng là coMoCaiDatNs", "if (!coMoCaiDatNs())" in than and "coQuyenCaiDatNs()" not in than)
	tc = open(os.path.join(b, "02-trang-chu.js"), encoding="utf-8").read()
	dung("trang chủ: ô Cài đặt nhân sự theo coMoCaiDatNs", "(coMoCaiDatNs() ? card('⚙️', 'Cài đặt nhân sự'" in tc)
	dung("trang chủ: ô Báo cáo nhân sự vẫn theo coQuyenCaiDatNs", "(coQuyenCaiDatNs() ? card('📈', 'Báo cáo nhân sự'" in tc)
	ns = open(os.path.join(b, "94-nhan-su-them.js"), encoding="utf-8").read()
	js = (_cat(ns, "function nsgNhomDuoc(") + "var N=[{k:'chung'},{k:'quyen'},{k:'hh'}];"
		"process.stdout.write(JSON.stringify([nsgNhomDuoc(N,true).map(function(x){return x.k;}),nsgNhomDuoc(N,false).map(function(x){return x.k;})]));")
	la("nhóm Hoa hồng chỉ hiện khi có quyền KPI", _node(js), [["chung", "quyen", "hh"], ["chung", "quyen"]])
