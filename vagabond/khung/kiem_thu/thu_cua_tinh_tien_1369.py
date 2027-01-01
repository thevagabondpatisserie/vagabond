# -*- coding: utf-8 -*-
"""v1369: chỉ thu ngân và quản lý tính tiền ở quầy; đã chấm Ra ca thì phiên đăng nhập cũ hết quyền."""
import ast
import os
import subprocess
from datetime import datetime
from pathlib import Path

from vagabond import cua_tinh_tien as C
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[2]
G = datetime(2027, 1, 1, 14, 30)


@ca("v1369 cửa Tính tiền: thu ngân, quản lý, giám đốc vào được; Sales, kế toán, marketing, phục vụ thì không")
def _():
	def qua(vai, bp):
		return C.xet("TCV", vai, bp, False) == ""
	la("được vào", [qua(["Sales User"], "Thu ngân - TV"), qua(["Sales User"], "Thu ngân"), qua([], "Quản lý cửa hàng - TV"),
		qua([C.VAI_QLCH], ""), qua(["Giám đốc"], ""), qua(["System Manager"], "")], [True] * 6)
	la("bị chặn", [qua(["Sales User", "Sales Manager"], "Sales - TV"), qua(["Accounts Manager"], "Kế toán - TV"),
		qua(["Sales User"], "Marketing - TV"), qua(["Sales User"], "Phục vụ - TV"), qua(["Sales User"], ""), qua(None, None)], [False] * 6)
	la("điểm không có quầy giữ cửa cũ", C.xet("", ["Sales User"], "Sales - TV", True), "")
	la("kế toán chỉ qua khi đối soát hoặc bill ngày trước", C.xet("TCV", ["Accounts User"], "Kế toán - TV", True, True), "")
	la("cờ kế toán không mở cho Sales", C.xet("TCV", ["Sales User"], "Sales - TV", False, True), C.CAU_QUYEN)


@ca("v1369 Ra ca: phiên mở trước lượt Ra ca hết quyền, đăng nhập lại dùng được, người không chấm công không bị khoá")
def _():
	som, tre = datetime(2027, 1, 1, 7, 30), datetime(2027, 1, 1, 14, 31)
	la("phiên từ sáng", C.phien_het_ca("Ra ca", G, som), True)
	la("đúng lúc Ra ca", C.phien_het_ca("Ra ca", G, G), True)
	la("đăng nhập lại", C.phien_het_ca("Ra ca", G, tre), False)
	la("phiên cũ không ghi giờ", C.phien_het_ca("Ra ca", G, None), True)
	la("đang trong ca, nghỉ giữa ca, vào lại, chưa chấm lần nào",
		[C.phien_het_ca(x, G, som) for x in ("Vào ca", "Nghỉ giữa ca", "Vào lại", "", None)], [False] * 5)
	la("không chấm công", C.phien_het_ca(None, None, None), False)
	la("thu ngân đã Ra ca", C.xet("TCV", ["Sales User"], "Thu ngân - TV", True), C.CAU_HET_CA)
	la("quản lý đã Ra ca cũng vậy", C.xet("TCV", [C.VAI_QLCH], "", True), C.CAU_HET_CA)


@ca("v1369 mọi thao tác quầy đều qua cửa, TRƯỚC lần ghi đầu tiên")
def _():
	can = {"ban_hang.py": ["tao_don_tay", "pos_chot", "pos_xoa", "pos_sua_don", "pos_luu_don", "pos_ds_bill", "pos_chot_ca", "_gan_tien_vao"],
		"ca_quay.py": ["mo_ca", "chot_ca"], "goi_mon_ban.py": ["nhan", "tu_choi"], "uu_dai_ban.py": ["ap_quay", "bo_quay"]}
	ghi = {"save", "insert", "submit", "set_value", "commit", "db_set", "sql", "delete"}
	for tep, ds in can.items():
		ham = {n.name: n for n in ast.parse((GOC / tep).read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef)}
		for ten in ds:
			goi = [n for n in ast.walk(ham[ten]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
			cua = [n.lineno for n in goi if n.func.attr in ("kiem", "kiem_bill") and getattr(n.func.value, "id", "") == "cua_tinh_tien"]
			la("%s.%s có đúng một cửa" % (tep, ten), len(cua), 1)
			dung("%s.%s: cửa đứng trước mọi lần ghi" % (tep, ten), all(n.lineno > cua[0] for n in goi if n.func.attr in ghi))


@ca("v1369 màn Tính tiền chạy thật: Sales không thấy quầy, Ra ca thì cất giỏ rồi đăng xuất, ca sau lấy lại giỏ")
def _():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "gia_lap_trang.js"), "--cua-tinh-tien"],
		capture_output=True, text=True, timeout=120)
	la("mã trả về", (r.returncode, r.stderr[-1500:] if r.returncode else ""), (0, ""))
