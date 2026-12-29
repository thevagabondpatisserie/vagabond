# -*- coding: utf-8 -*-
"""Ca kiểm v1092: gõ tên hãng thì ra món, dù hãng nằm ở ô Thương hiệu chứ không ở tên.

Anh Việt hỏi 27/12/2026: "Dù là ở ô hãng nhưng mà khi tìm keyword thì vẫn ra đúng không?".
Dữ liệu giả cùng dạng, hãng giả, không chép từ site.
"""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu import loc_gon_ma
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import tim_kiem as K, tim_mon as T, tra_ton, xuat_kho  # noqa: E402

BEP = os.path.join(os.path.dirname(os.path.abspath(K.__file__)), "public", "js", "bep")
C = "vgb_ma_chung"
DONG = [
	{"name": "MON00001", K.O_HANG: "Hãng Sao; Biển Xanh", C: ""},
	{"name": "MON00002", K.O_HANG: "Đồng Nội", C: "MON00001"},
	{"name": "MON00003", K.O_HANG: "Cũ Kỹ", C: "MON00001", "disabled": 1},
	{"name": "MON00004", K.O_HANG: "Hãng Sao", C: ""},
	{"name": "MON00005", K.O_HANG: "", C: "MON00001"},
]
TEN = {"MON00001": "Kem sữa béo", "MON00002": "Kem sữa béo loại hộp", "MON00003": "Kem sữa béo bản cũ",
	"MON00004": "Phụ gia bánh mì"}


@ca("v1092 mã chung nhận hãng của mã đã gom, bỏ hãng của mã đã ngừng")
def _ghep():
	h = K.ghep_hang(DONG, C)
	la("mã chung", h["MON00001"], "Hãng Sao; Biển Xanh; Đồng Nội")
	la("mã đã ngừng vẫn giữ hãng của mình", h["MON00003"], "Cũ Kỹ")
	dung("mã không khai hãng thì không có", "MON00005" not in h)


def _theo_hang(q):
	goi = []

	def get_all(dt, filters=None, **k):
		goi.append(dt)
		return [frappe._dict(name=m, item_name=TEN[m]) for m in filters["name"][1]]
	with um.patch.object(K, "hang_cua_mon", lambda: K.ghep_hang(DONG, C)), \
			um.patch.object(K.frappe, "get_all", get_all, create=True):
		return K.ma_theo_hang(q), goi


@ca("v1092 gõ hãng, gõ tên kèm hãng đều ra; chữ không phải hãng thì không hỏi thêm")
def _tim_hang():
	la("hãng", _theo_hang("hang sao")[0], ["MON00001", "MON00004"])
	la("tên kèm hãng", _theo_hang("kem biển xanh")[0], ["MON00001"])
	la("hãng của mã đã gom ra cả mã chung", _theo_hang("dong noi")[0], ["MON00001", "MON00002"])
	la("đúng hãng, sai tên", _theo_hang("phụ gia biển xanh")[0], [])
	la("không đụng hãng nào", _theo_hang("bột mì"), ([], []))
	la("gõ rỗng", _theo_hang("  ")[0], [])


@ca("v1092 ô chọn ERPNext: mã theo hãng đứng sau, vẫn qua bộ lọc của hàm gốc, cắt trang không lặp")
def _desk():
	bang = [["MON00001", "Kem sữa béo"], ["MON00004", "Phụ gia bánh mì"]]  # MON00002 bị bộ lọc loại

	def goi(t, s, n):
		return [h for h in bang if t.lower() in " ".join(h).lower()][s:s + n if n else None]
	hang = ["MON00001", "MON00002", "MON00004"]
	la("mã bị lọc không lọt", [h[0] for h in T.gop_hang([], goi, hang, 0, 20)], ["MON00001", "MON00004"])
	la("không lặp mã đã có", [h[0] for h in T.gop_hang([bang[1]], goi, hang, 0, 20)], ["MON00004", "MON00001"])
	la("trang 1", [h[0] for h in T.gop_hang([], goi, hang, 0, 1)], ["MON00001"])
	la("trang 2", [h[0] for h in T.gop_hang([], goi, hang, 1, 1)], ["MON00004"])


@ca("v1098 máy tự nhớ hãng từ tên hàng đã mua, bỏ chữ trong tên món, chữ bao bì, lời máy đoán")
def _nho_da_mua():
	ten = ["Kem sữa béo %d" % i for i in range(5)] + ["Phụ gia sữa tươi %d" % i for i in range(5)] + ["Trà Núi Tuyết", None]
	mua = [("MON00001", "Kem sữa Núi Tuyết 1L x 12 (Hộp)"), ("MON00001", "KEM SỮA HIỆU NÚI TUYẾT"),
		("MON00004", "Phụ gia Đồng Nội túi 903"), ("MON00004", "Sữa tươi [Máy đoán Món MON00004, chưa biết 1 Túi bằng bao nhiêu Gram] (Túi)"),
		("", "Phí giao Tốc Hành"), ("MON00009", "Sữa tươi hộp"), ("MON00009", None)]
	la("chữ nhớ được, hãng nằm trong tên một món khác vẫn nhớ (Codex #1080)", K.chu_da_mua(mua, ten),
		{"MON00001": "nui tuyet", "MON00004": "dong noi"})


@ca("v1098 dòng hoá đơn máy mới đoán mã, người chưa chốt thì không học cả tên lẫn mô tả (Codex #1080)")
def _doan():
	pi = [frappe._dict(item_code="MON00001", ten_hang_ncc="Kem Sai Hãng", description="Kem Sai Hãng", vgb_mon_may_doan="MON00001"),
		frappe._dict(item_code="MON00004", ten_hang_ncc="Bột Đúng Hãng", description="", vgb_mon_may_doan="")]
	with um.patch.object(K.frappe.db, "exists", lambda *a: True, create=True), \
			um.patch.object(K.frappe.db, "has_column", lambda dt, c: True, create=True), \
			um.patch.object(K.frappe, "get_all", lambda dt, **k: pi if dt == "Purchase Invoice Item" else [], create=True):
		la("chỉ dòng đã chốt", K._ten_da_mua(), [("MON00004", "Bột Đúng Hãng")])


@ca("v1098 hãng từng mua của mã đã gom ra cả mã chung, giữ hãng đã khai; tính lại lịch sử một lần rồi nhớ")
def _nho_vao_bang():
	kho, dem = {}, []

	class Dem:
		get_value = staticmethod(lambda k: kho.get(k))
		set_value = staticmethod(lambda k, v, expires_in_sec=None: kho.update({k: v}) or dem.append(expires_in_sec))
	hoi = []

	def get_all(dt, **k):
		hoi.append(k.get("or_filters"))
		return [frappe._dict(d) for d in DONG]
	local = type("L", (), {})()
	with um.patch.object(K.frappe, "cache", lambda: Dem, create=True), um.patch.object(K.frappe, "local", local, create=True), \
			um.patch.object(K.frappe, "get_all", get_all, create=True), \
			um.patch.object(K.frappe.db, "has_column", lambda *a: True, create=True), \
			um.patch.object(K, "_ten_mon_dang_dung", lambda: list(TEN.values()) * 5), \
			um.patch.object(K, "_ten_da_mua", lambda: [("MON00002", "Kem Núi Tuyết"), ("MON00005", "Kem Gió Biển")]):
		h = K.hang_cua_mon()
		la("mã chung", h["MON00001"], "Hãng Sao; Biển Xanh; Đồng Nội; nui tuyet; gio bien")
		la("mã chưa khai hãng", h["MON00005"], "gio bien")
		la("hỏi cả mã chỉ có lịch sử mua", hoi[0][1], ["name", "in", ["MON00002", "MON00005"]])
		local.vgb_hang_cua_mon = None
		K.hang_cua_mon()
	la("chỉ tính một lần, nhớ 30 phút", dem, [1800])


@ca("v1092 lọc tại chỗ ở máy chủ (Tồn kho, tìm hàng xuất kho) nhận hãng")
def _loc_py():
	r = [{"ten": "Kem sữa béo", "ma": "MON00001", "hang": "Biển Xanh", "ton": 1}, {"ten": "Bột", "ma": "MON00009", "ton": 1}]
	la("tồn kho", [x["ma"] for x in tra_ton.loc(r, tim="bien xanh")], ["MON00001"])
	la("xuất kho", [x["ma"] for x in xuat_kho.loc_va_xep(r, "bien xanh")], ["MON00001"])


@ca("v1092 bảng hãng gửi về máy chỉ có mã người đó được đọc (Codex #1075)")
def _quyen():
	hoi = []

	def get_list(dt, filters=None, **k):
		hoi.append((dt, filters["name"][1]))
		return ["MON00004"]
	with um.patch.object(K, "hang_cua_mon", lambda: K.ghep_hang(DONG, C)), \
			um.patch.object(K.frappe, "get_list", get_list, create=True), \
			um.patch.object(K.frappe, "has_permission", lambda *a, **k: True, create=True):
		la("chỉ mã được đọc", K.hang_theo_ma(), {"MON00004": "Hãng Sao"})
		la("hỏi đủ các mã có hãng", hoi, [("Item", ["MON00001", "MON00002", "MON00003", "MON00004"])])
		with um.patch.object(K.frappe, "has_permission", lambda *a, **k: False, create=True):
			la("không có quyền đọc mã hàng", K.hang_theo_ma(), {})
	la("không quyền thì không hỏi thêm", len(hoi), 1)


@ca("v1092 app chạy nguyên trang: đăng nhập, tự nạp hãng, gõ hãng ở ô chọn mã ra đúng món (Codex #1075)")
def _ca_trang():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tim_theo_hang_1092.js")],
		capture_output=True, text=True, timeout=120)
	la("mã trả về", (r.returncode, "" if r.returncode == 0 else r.stdout + r.stderr), (0, ""))


@ca("v1092 app: vgbKhop thấy MÃ trong mảng thì tính cả hãng, chưa nạp hãng vẫn tìm theo tên")
def _js():
	nen = open(os.path.join(BEP, "00-nen.js"), encoding="utf-8").read()
	gom = open(os.path.join(BEP, "70-gom-mua.js"), encoding="utf-8").read()

	def ham(nguon, ten):
		i = nguon.index("function %s(" % ten)
		return nguon[i:nguon.index("\n}", i) + 2]
	js = loc_gon_ma.ma() + "\n".join([ham(nen, "vgbChuan"), ham(nen, "vgbKhop"), ham(gom, "khmKhoaLoc"), ham(gom, "khmLoc")]) + """
var ra = [vgbKhop(['Kem sữa béo', 'MON00001'], 'bien xanh'), vgbKhop(['Kem sữa béo', 'MON00001'], 'kem')];
vgbKhop.hang = { MON00001: 'Biển Xanh' };
ra.push(vgbKhop(['Kem sữa béo', 'MON00001'], 'kem bien xanh'), vgbKhop(['Bột', 'MON00002', null], 'bien xanh'),
  vgbKhop(['Bột', 'toString'], 'native'),
  khmLoc('nvl', [{ ten: 'Kem', ma: 'MON00001', dung_cho: ['Bánh A'] }, { ten: 'Bột', ma: 'MON00002' }], '', 'bien xanh').length);
console.log(JSON.stringify(ra));"""
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
	la("lỗi node", r.stderr, "")
	la("kết quả", json.loads(r.stdout), [False, True, True, False, False, 1])
