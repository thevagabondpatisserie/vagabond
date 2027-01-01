# -*- coding: utf-8 -*-
"""v1361: không mở mã hàng theo set, combo đi từ mã một cái (anh Việt 01/01/2027). Dữ liệu giả."""
import os
import subprocess

from vagabond import de_xuat_mon as dx
from vagabond import ma_theo_set as ms
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1361 tên nhiều cái gộp lại bị nhận ra, kèm số cái và tên một cái")
def _set():
	for ten, so, le in (
			("Bánh mì chuột, set 10 cái, CGT", 10, "Bánh mì chuột, CGT"), ("Canelé assorted box, Set 6 bánh", 6, "Canelé assorted box"),
			("Bánh Choux Mẫu, SET 3 cái", 3, "Bánh Choux Mẫu"), ("Set 10 Dĩa & Nĩa Gỗ", 10, "Dĩa & Nĩa Gỗ"), ("Combo 4 bánh Mẫu Tart", 4, "Bánh Mẫu Tart"),
			("Combo 4 dĩa nĩa", 4, "dĩa nĩa"), ("HỘP 8 BÁNH SCONE (Mứt dâu)", 8, "Bánh SCONE (Mứt dâu)"), ("Bánh Mẫu, hộp 6", 6, "Bánh Mẫu"), ("Bánh Mẫu hộp 6 cái", 6, "Bánh Mẫu"),
			("Bánh Mẫu x10", 10, "Bánh Mẫu"), ("Bánh Mẫu (6 cái)", 6, "Bánh Mẫu"), ("Combo Bánh Mẫu", 0, "Bánh Mẫu"), ("Set đôi bánh Mẫu", 0, "Bánh Mẫu"),
			("Bánh Mẫu, 110 gram, set 3 cái", 3, "Bánh Mẫu, 110 gram")):
		k = ms.doc(ten)
		dung("nhận ra: " + ten, k)
		la(ten, (k["so"], k["ten_le"]), (so, le))


@ca("v1361 không chặn nhầm: cỡ, khối lượng, set trà, số người, số lượng một, chữ giống")
def _khong_nham():
	for ten in ("Trà Mẫu, Set trà 2 người, Nóng/Hot", "Bánh Ổ Mẫu, size 12cm", "Bánh Mẫu 30 x 11 cm", "Khăn 70 x 70 cm", "Bánh Mẫu, 110 gram", "Cookie hộp 250 g",
			"Cookie hũ 200g", "Túi 1 kg", "Hộp 2,5 kg", "Bánh Mẫu, 1 cái", "Hộp 1 cái", "Bánh Số 8", "Mille crêpe 20 lớp", "Bánh 2 tầng", "Sunset 2", "Nến xoắn (vỉ 6 cây)",
			"Bánh Mẫu, slice", "Nước Mẫu, 500 ml", "Hộp bánh năm 2027", "Bánh ổ 6 người", "Set 4 người", "12cm x 5cm", ""):
		la("không chặn: " + ten, ms.doc(ten), None)
	la("hộp bánh theo mùa giữ mã riêng", ms.doc_nhom(ms.NHOM_HOP_MUA, "Hộp bánh Mẫu, Hộp 9 cái"), None)
	la("dịch vụ, khoá học", [ms.doc_nhom(n, "Gói 5 buổi, 2 cái") for n in ("Dịch vụ", "Khoá học Sonneto")], [None, None])
	la("hàng mua vào theo luật đóng gói riêng", ms.doc_nhom("Bao bì", "Túi, 50 cái"), None)
	dung("nhóm bánh thì chặn", ms.doc_nhom("Bánh nướng", "Bánh Mẫu, Hộp 9 cái"))


@ca("v1361 câu báo chỉ đúng mã một cái đang có, số lượng, và không chỉ sang mã set hay combo khác")
def _cau():
	ds = [{"ma": "BANU90001", "ten": "Bánh mì Mẫu"}, {"ma": "BAWS90002", "ten": "Bánh mì Mẫu, set 5 cái"}, {"ma": "KMCB90003", "ten": "Bánh mì Mẫu"},
		{"ma": "BACF90004", "ten": "Canelé Matcha"}, {"ma": "BACF90005", "ten": "Canelé Vani"}]
	la("đúng tên, khác hoa thường", [d["ma"] for d in ms.chon_le("Bánh mì mẫu, CGT", ds)], ["BANU90001"])
	la("nhiều cỡ thì mã bắt đầu bằng tên", [d["ma"] for d in ms.chon_le("Bánh ổ Mẫu", [{"ma": "A1", "ten": "Bánh Ổ Mẫu, size 12cm"}, {"ma": "A2", "ten": "Bánh Ổ Mẫu, size 16cm"}])], ["A1", "A2"])
	la("một chữ thì không đoán", ms.chon_le("Canelé", ds), [])
	k = ms.doc("Bánh mì Mẫu, set 10 cái")
	c = ms.cau(k, ms.chon_le(k["ten_le"], ds))
	dung("có mã và số lượng", "BANU90001 (Bánh mì Mẫu)" in c and "số lượng 10" in c and "Khuyến mãi - combo" in c)
	dung("chưa có mã thì bảo tạo mã một cái", 'Tạo mã một cái "Bánh mì Mẫu" trước' in ms.cau(k))


class _Co(dict):
	def __init__(self, **k):
		super().__init__(**k)
		self.flags = {}


@ca("v1361 hook Item: mã mới và đổi tên thành set bị chặn; mã set cũ sửa được; combo tự cấp mã đi qua")
def _hook():
	import frappe
	import unittest.mock as um
	from vagabond import ma_trung

	class Loi(Exception):
		pass

	def nem(c, **k):
		raise Loi(c)

	def chan(moi, cu="", co=False, **k):
		d = _Co(**k)
		if co:
			d.flags["vgb_tu_combo"] = True
		try:
			ms.kiem_mon(d, moi, cu)
		except Loi as e:
			return str(e)
		return ""
	with um.patch.object(frappe, "throw", nem), um.patch.object(ms, "_ma_le", lambda t: []), um.patch.object(ma_trung, "la_nguyen_lieu", lambda n: n == "Nguyên vật liệu Thô"):
		b = "Bánh nướng"
		dung("mã mới", "chỉ mở cho một cái" in chan(True, item_group=b, item_name="Bánh Mẫu, set 3 cái"))
		dung("đổi tên", chan(False, "Bánh Mẫu", item_group=b, item_name="Bánh Mẫu, set 3 cái"))
		la("mã set cũ sửa tên", chan(False, "Bánh Mẫu set 3 cái", item_group=b, item_name="Bánh Mẫu, set 3 cái"), "")
		la("mã một cái", chan(True, item_group=b, item_name="Bánh Mẫu"), "")
		la("nguyên liệu", chan(True, item_group="Nguyên vật liệu Thô", item_name="Bánh tráng, 10 cái"), "")
		la("nhóm combo và mã KMCB ở nhóm khác", [chan(True, item_group=ms.NHOM_COMBO, item_name="Bữa sáng"), chan(True, item_group=b, item_code="KMCB9", item_name="Bữa sáng")], [ms.CAU_COMBO] * 2)
		la("màn combo cấp", chan(True, co=True, item_group=ms.NHOM_COMBO, item_code="KMCB9", item_name="Combo 6 bánh Mẫu"), "")
		la("sửa mã combo cũ", chan(False, "Combo A", item_group=ms.NHOM_COMBO, item_name="Combo B"), "")


@ca("v1361 cửa lưu Item thật sự gọi phép chặn, không chỉ màn của app")
def _noi():
	from vagabond.khung.kiem_thu.thu_ma_trung_992 import _Db, _luu
	import unittest.mock as um
	with um.patch.object(ms, "_ma_le", lambda t: []):
		dung("tên theo set", "chỉ mở cho một cái" in _luu(_Db([]), item_code="M", item_name="Bánh Mẫu, set 3 cái", item_group="Bánh nướng"))
		la("tên một cái", _luu(_Db([]), item_code="M", item_name="Bánh Mẫu", item_group="Bánh nướng"), "")


@ca("v1361 đề xuất món: size Hộp nhiều cái và tên ghi set bị chặn trước khi gửi, hộp theo mùa vẫn đi")
def _de_xuat():
	import unittest.mock as um
	with um.patch.object(ms, "_ma_le", lambda t: []), um.patch("vagabond.ma_trung.la_nguyen_lieu", lambda n: False):
		mot, hop = [{"k": ""}], [{"k": "cai:6"}]
		dung("tên", dx._theo_set("Bánh khô", "Canelé hộp 6 cái", mot)["o_ten"] == 1)
		dung("size", dx._theo_set("Bánh khô", "Canelé Mẫu", hop)["o_ten"] == 0)
		la("một cái", dx._theo_set("Bánh khô", "Canelé Mẫu", mot + [{"k": "gram:50"}]), None)
		la("hộp theo mùa", dx._theo_set(ms.NHOM_HOP_MUA, "Hộp Mẫu", hop), None)
	loi = dx.chuan_phieu({"ten_mon": "Canelé Mẫu hộp 6 cái", "nhom": "Bánh khô", "cac_size": [{"k": "", "gia_ban": 1000}]})[1]
	la("không mời chuyển Hộp 6 cái xuống mục Size", loi, [])


@ca("v1361 màn: báo lúc gõ, đổi tên một chạm, ẩn Hộp nhiều cái, combo cấp mã khi lưu (node)")
def _node():
	tep = os.path.join(os.path.dirname(__file__), "hanh_vi", "ma_theo_set_1361.js")
	kq = subprocess.run(["node", tep], capture_output=True, text=True, timeout=180)
	dung("ca node đạt: " + (kq.stdout + kq.stderr)[-900:], kq.returncode == 0)
