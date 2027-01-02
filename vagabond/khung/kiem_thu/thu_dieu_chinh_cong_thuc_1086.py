# -*- coding: utf-8 -*-
"""v1086: điều chỉnh công thức có món đã ngừng dùng, và ghi sổ bản mới thì bánh theo bản mới.

Bẫy đã gặp trên site 27/12/2026: một nhân còn một nguyên liệu đã ngừng thì nút Điều chỉnh báo lỗi
lõi ngay lúc chép, nên đúng công thức cần thay nguyên liệu lại không sửa được. Dữ liệu giả.
"""

import os
import subprocess

from vagabond import cong_thuc as ct
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CU, MOI, LA = "NVLT90001", "NVLT90002", "NVLT90003"


def _d(ma, sl, dvt="Gram"):
	return {"ma": ma, "ten": ma, "sl": sl, "dvt": dvt}


def _rut(ds):
	return [(d["ma"], d["sl"], d["dvt"]) for d in ds]


@ca("v1086 chép công thức: món đã ngừng đổi sang món thay, giữ số lượng và thứ tự; không có món thay thì giữ dòng để chọn tay")
def _doi():
	thay = {CU: {"ma": MOI, "ten": "Món mới"}, LA: None}
	goc = [_d("A", 1), _d(CU, 105), _d(LA, 3)]
	ds, da, con = ct.doi_mon_ngung(goc, thay, lambda a, b, u: True)
	la("dòng", _rut(ds), [("A", 1, "Gram"), (MOI, 105, "Gram"), (LA, 3, "Gram")])
	la("đã thay", da, [(CU, MOI)])
	la("còn chọn tay", con, [LA])
	la("tên theo món mới, chỉ dòng đổi có dấu", [(d["ten"], d.get("doi")) for d in ds], [("A", None), ("Món mới", 1), (LA, None)])
	la("dòng gốc không bị sửa", goc[1]["ma"], CU)


@ca("v1086 chép công thức: món thay đã có dòng thì cộng vào dòng đó khi cùng đơn vị, khác đơn vị thì để riêng; đơn vị lệch nghĩa thì không tự thay")
def _gop():
	thay = {CU: {"ma": MOI, "ten": "Món mới"}}
	ok = lambda a, b, u: True
	la("món thay đứng trước", _rut(ct.doi_mon_ngung([_d(MOI, 10), _d(CU, 5)], thay, ok)[0]), [(MOI, 15.0, "Gram")])
	la("món thay đứng sau", _rut(ct.doi_mon_ngung([_d(CU, 5), _d(MOI, 10)], thay, ok)[0]), [(MOI, 15.0, "Gram")])
	la("khác đơn vị", _rut(ct.doi_mon_ngung([_d(MOI, 1, "Hộp"), _d(CU, 5)], thay, ok)[0]), [(MOI, 1, "Hộp"), (MOI, 5, "Gram")])
	la("hai dòng sẵn có của món khác không bị gộp", len(ct.doi_mon_ngung([_d("A", 1), _d("A", 2), _d(CU, 5)], thay, ok)[0]), 3)
	ds, da, con = ct.doi_mon_ngung([_d(CU, 2, "Hộp")], thay, lambda a, b, u: u == "Gram")
	la("Hộp lệch cỡ thì để người soạn chọn", (_rut(ds), da, con), ([(CU, 2, "Hộp")], [], [CU]))


@ca("v1086 câu báo gọi tên món, không gọi mã")
def _cau():
	ten = {CU: "Socola cũ", MOI: "Socola mới", LA: "Bột lạ"}
	cau = ct.cau_mon_ngung([(CU, MOI)], [LA], ten)
	dung("đủ hai ý", "Đã thay Socola cũ bằng Socola mới." in cau and "cần chọn món thay: Bột lạ." in cau)
	la("không có gì thì rỗng", ct.cau_mon_ngung([], [], ten), "")


@ca("v1086 tính lại giá từ dưới lên: cha đứng sau con kể cả khi một nhân nằm ở hai tầng, không đụng công thức ngoài nhánh")
def _thu_tu():
	lien = [("BANH", "KEM"), ("BANH", "NHAN"), ("KEM", "NHAN"), ("HOP", "BANH"), ("KHAC", "BOT")]
	la("thứ tự", ct.thu_tu_cha("NHAN", lien), ["KEM", "BANH", "HOP"])
	la("không ai dùng", ct.thu_tu_cha("HOP", lien), [])
	la("dữ liệu vòng thì vẫn dừng", ct.thu_tu_cha("A", [("B", "A"), ("C", "B"), ("B", "C")]), ["B", "C"])
	la("vòng về chính nó thì không tính lại chính nó", ct.thu_tu_cha("A", [("B", "A"), ("A", "B")]), ["B"])


@ca("v1086 màn công thức: dòng đã ngừng hiện ở màn xem và màn sửa, còn dòng đó thì không gửi lưu")
def _man():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "dieu_chinh_cong_thuc_1086.js")],
		capture_output=True, text=True, cwd=os.path.dirname(GOC))
	la("màn thật: " + r.stdout + r.stderr, r.returncode, 0)
