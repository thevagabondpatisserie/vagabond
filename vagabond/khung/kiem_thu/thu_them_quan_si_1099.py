# -*- coding: utf-8 -*-
"""v1099: nút Thêm quán ở màn Khách sỉ web (anh Việt 27/12/2026).

Chốt:
  1. chỉ Sales và giám đốc thêm được; dữ liệu qua cùng phép kiểm của form trang Bánh sỉ;
  2. tạo đăng ký Chờ duyệt, nhu cầu "Sales thêm", không gửi bảng giá, không báo nhóm;
  3. gửi lại cùng mã lần gửi trả đúng đăng ký cũ; số đã có đăng ký chờ duyệt thì trả đăng ký đó;
     số đã là số đặt sỉ của khách khác thì chặn;
  4. hook phiếu đăng ký nhận bản Sales thêm, vẫn chặn bản tạo tay;
  5. danh sách loại hình, lượng trên màn trùng máy chủ.
Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import json
import os
import re
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402

MA = "123e4567-e89b-42d3-a456-426614174000"
OK = {"ten_quan": "Cà phê Thử Nghiệm", "sdt": "0900 000 123", "mst": "", "loai_hinh": "cafe", "luong": "50_200"}


class _Kho(object):
	"""Bảng đăng ký và khách trong bộ nhớ cho một ca."""

	def __init__(self, dk=None, khach=None, nguoi=None):
		self.dk = {d["name"]: dict(d) for d in (dk or [])}
		self.khach = list(khach or [])
		self.nguoi = list(nguoi or [])
		self.chen = []

	def exists(self, dt, name=None):
		return dt == bs.DT_DK and name in self.dk

	def get_all(self, dt, filters=None, pluck=None, **k):
		def hop(x):
			return all((x.get(a) in b[1]) if isinstance(b, list) else x.get(a) == b for a, b in (filters or {}).items())
		nguon = self.dk.values() if dt == bs.DT_DK else self.nguoi if dt == bs.DT_NGUOI else self.khach
		ra = [_fr._dict(x) for x in nguon if hop(x)]
		return [x[pluck] for x in ra] if pluck else ra

	def get_value(self, dt, name, cot, as_dict=False, **k):
		d = self.dk.get(name)
		return _fr._dict({c: d.get(c) for c in cot}) if d else None

	def get_doc(self, d):
		kho = self

		class Doc(_fr._dict):
			def insert(self, **k):
				bs.kiem_phieu_dang_ky(self)
				kho.chen.append(dict(self))
				kho.dk[self["name"]] = dict(self, creation="2026-12-27 15:10:00")

			def is_new(self):
				return True
		x = Doc(d)
		x.flags = _fr._dict()
		return x


def _chay(kho, du_lieu=OK, ma=MA, vai=("Sales User",)):
	gui = []
	with mock.patch.object(bs, "_vai", lambda: set(vai)), mock.patch.object(_fr.db, "exists", kho.exists), \
			mock.patch.object(_fr, "get_all", kho.get_all), mock.patch.object(_fr.db, "get_value", kho.get_value), \
			mock.patch.object(_fr.db, "table_exists", lambda *a: True, create=True), \
			mock.patch.object(_fr, "get_doc", kho.get_doc), mock.patch.object(_fr.db, "commit", lambda: None), \
			mock.patch.object(bs, "_bao_dang_ky", lambda *a: gui.append(a)), \
			mock.patch("vagabond.gia_si.gui_bang_gia", lambda *a: gui.append(a) or (1, "Đã gửi")):
		import json
		return bs.them_quan(json.dumps(du_lieu, ensure_ascii=False), ma), gui


@ca("v1099 Thêm quán: Sales tạo đăng ký Chờ duyệt nhu cầu Sales thêm, cùng phép kiểm form web, không gửi bảng giá, không báo nhóm")
def _():
	kho = _Kho()
	r, gui = _chay(kho)
	la("đăng ký", [r.trang_thai, r.nhu_cau, r.sdt, r.ten_quan, r.loai_hinh, r.luong_tuan],
		["Chờ duyệt", bs.NHU_CAU_SALES, "0900000123", "Cà phê Thử Nghiệm", "Quán cà phê", "50 - 200 cái"])
	la("một bản ghi", len(kho.chen), 1)
	la("không gửi bảng giá, không báo nhóm", gui, [])
	nem("số bàn bị chặn như form web", lambda: _chay(_Kho(), dict(OK, sdt="0283 822 9999"), ma=MA.replace("1", "2")))
	nem("thiếu loại hình", lambda: _chay(_Kho(), dict(OK, loai_hinh="")))
	nem("mã lần gửi sai dạng", lambda: _chay(_Kho(), ma="abc"))


@ca("v1099 Thêm quán: chỉ Sales và giám đốc; Kho, Bếp bị chặn")
def _():
	nem("vai Kho", lambda: _chay(_Kho(), vai=("Stock User",)))
	r, _g = _chay(_Kho(), vai=("Giám đốc",))
	la("giám đốc thêm được", r.trang_thai, "Chờ duyệt")


@ca("v1099 Thêm quán: bấm lại cùng mã lần gửi trả đúng đăng ký cũ; số đã chờ duyệt trả đăng ký đó; số đã là khách sỉ web thì chặn")
def _():
	kho = _Kho()
	r1, _g = _chay(kho)
	r2, _g = _chay(kho)
	la("cùng bản ghi", [r1.name, r2.name, len(kho.chen)], [r1.name, r1.name, 1])
	la("không trả khoá nội dung", "bam_noi_dung" in r1, False)
	nem("Codex PR 1084: cùng mã lần gửi mà Sales đã sửa tên, số thì báo, không âm thầm trả bản cũ",
		lambda: _chay(kho, dict(OK, ten_quan="Tên đã sửa", sdt="0900 000 456")))
	la("vẫn một bản ghi", len(kho.chen), 1)
	r3, _g = _chay(kho, dict(OK, ten_quan="Tên khác"), ma=MA.replace("a456", "b456"))
	la("số đang chờ duyệt: mở đăng ký đó", [r3.name, r3.get("da_co"), len(kho.chen)], [r1.name, 1, 1])
	kho = _Kho(khach=[{"name": "KH-SI-1", "customer_name": "Quán Thử", "vgb_si_web": 1, "vgb_si_sdt": "0900000123"}])
	nem("số đã là khách sỉ web", lambda: _chay(kho))
	la("không tạo gì", kho.chen, [])


@ca("v1099 phiếu đăng ký: bản Sales thêm được nhận, bản tạo tay vẫn bị chặn")
def _():
	class D(_fr._dict):
		def is_new(self):
			return True
	bs.kiem_phieu_dang_ky(D(flags=_fr._dict(sales_them=True), trang_thai="Chờ duyệt"))
	nem("tạo tay", lambda: bs.kiem_phieu_dang_ky(D(flags=_fr._dict())))


@ca("v1099 màn Thêm quán: loại hình và lượng bánh trên màn trùng mã và chữ của máy chủ")
def _():
	src = open(os.path.join(os.path.dirname(bs.__file__), "public", "js", "bep", "64-banh-si.js"), encoding="utf-8").read()

	def doc(ten):
		m = re.search(r"var %s = (\[.*?\]\]);" % ten, src)
		return [tuple(x) for x in eval(m.group(1))]
	la("loại hình", doc("BSI_LOAI_HINH"), list(bs.LOAI_HINH))
	la("lượng", doc("BSI_LUONG"), list(bs.LUONG))
	dung("có nút Thêm quán ở màn Khách sỉ web", "bsiSheetThemQuan" in src.split("async function scrKhachSiWeb")[1].split("\nfunction ")[0])


@ca("v1099 giấy phép kinh doanh: tên tệp theo quy ước mã khách, loại giấy, tên quán, số thứ tự; tải lần hai không đè tên cũ")
def _():
	la("lần đầu", bs.ten_gpkd("KH-0001", "Cà phê Thử Nghiệm", [], "jpg"), "KH-0001_giay-phep-kd_ca-phe-thu-nghiem_1.jpg")
	la("lần hai", bs.ten_gpkd("KH-0001", "Cà phê Thử Nghiệm", ["KH-0001_giay-phep-kd_ca-phe-thu-nghiem_1.jpg"], "pdf"),
		"KH-0001_giay-phep-kd_ca-phe-thu-nghiem_2.pdf")
	from vagabond import ten_ho_so
	la("loại giấy có chữ trên màn", ten_ho_so.LOAI.get(bs.LOAI_GPKD), "Giấy phép kinh doanh")


def _chay_gpkd(ds_url, vai=("Sales User",), tep=None):
	from vagabond import tep_dinh_kem, ten_ho_so
	ghi, gan = [], []
	tep = tep if tep is not None else [_fr._dict(name="F1", file_url="/private/files/a.jpg", file_name="IMG_0001.jpg")]

	def get_value(dt, name, cot, as_dict=False, **k):
		return _fr._dict(name="KH-0001", customer_name="Cà phê Thử Nghiệm") if dt == "Customer" and name == "KH-0001" else None

	class Kh(object):
		def add_comment(self, *a):
			ghi.append(("comment",) + a)
	with mock.patch.object(bs, "_vai", lambda: set(vai)), mock.patch.object(_fr.db, "get_value", get_value), \
			mock.patch.object(tep_dinh_kem, "gan_vao", lambda *a: gan.append(a) or tep_dinh_kem.doc_ds(a[3])), \
			mock.patch.object(ten_ho_so, "cot", lambda: [ten_ho_so.O_TEN, ten_ho_so.O_LOAI]), \
			mock.patch.object(_fr, "get_all", lambda *a, **k: tep), \
			mock.patch.object(_fr.db, "set_value", lambda *a, **k: ghi.append(a)), \
			mock.patch.object(_fr, "get_doc", lambda *a: Kh()), mock.patch.object(_fr.db, "commit", lambda: None):
		return bs.luu_gpkd("KH-0001", ds_url), gan, ghi


@ca("v1099 giấy phép kinh doanh: Sales tải, buộc vào khách đúng ô, tự đổi tên tệp, ô khách giữ tệp mới; thiếu tệp hay vai Kho bị chặn")
def _():
	r, gan, ghi = _chay_gpkd('["/private/files/a.jpg"]')
	la("buộc vào khách", [g[:3] + (g[4],) for g in gan], [("Customer", "KH-0001", bs.O_GPKD, bs.LOAI_GPKD)])
	la("đổi tên tệp", ghi[0], ("File", "F1", {"vgb_ten_ho_so": "KH-0001_giay-phep-kd_ca-phe-thu-nghiem_1.jpg", "vgb_loai_giay": "giay-phep-kd"}))
	la("ô khách", ghi[1], ("Customer", "KH-0001", bs.O_GPKD, "/private/files/a.jpg"))
	la("trả", r, {"ok": 1, "url": "/private/files/a.jpg"})
	nem("không chọn tệp", lambda: _chay_gpkd("[]"))
	nem("vai Kho", lambda: _chay_gpkd('["/private/files/a.jpg"]', vai=("Stock User",)))
	src = open(os.path.join(os.path.dirname(bs.__file__), "public", "js", "bep", "64-banh-si.js"), encoding="utf-8").read()
	dung("màn Giá khách sỉ có dòng giấy phép", "data-bsigpkd" in src.split("async function scrGiaSi")[1].split("\nasync function ")[0])


@ca("v1099 người đặt hàng: chuẩn số, tên gọn, số trùng, số sai, quá 20 người bị chặn; danh sách rỗng được")
def _():
	la("chuẩn", bs.chuan_nguoi_dat([{"ten": "  Chị  Lan ", "chuc_vu": " Kế  toán ", "sdt": "+84 900 000 111"}, {"ten": "", "sdt": "0900000222"}]),
		[{"sdt": "0900000111", "ten": "Chị Lan", "chuc_vu": "Kế toán"}, {"sdt": "0900000222", "ten": "", "chuc_vu": ""}])
	nem("chức vụ quá dài", lambda: bs.chuan_nguoi_dat([{"sdt": "0900000111", "chuc_vu": "x" * 61}]), ValueError)
	la("rỗng", bs.chuan_nguoi_dat([]), [])
	nem("số trùng", lambda: bs.chuan_nguoi_dat([{"sdt": "0900000111"}, {"sdt": "0900 000 111"}]), ValueError)
	nem("số bàn", lambda: bs.chuan_nguoi_dat([{"sdt": "0283 822 9999", "ten": "Quầy"}]), ValueError)
	nem("quá 20", lambda: bs.chuan_nguoi_dat([{"sdt": "09000001%02d" % i} for i in range(21)]), ValueError)
	nem("không phải danh sách", lambda: bs.chuan_nguoi_dat({}), ValueError)


@ca("v1099 người đặt hàng: số chính cũ chưa vào bảng đứng đầu chưa ghi tên; bảng không lặp số chính")
def _():
	la("khách cũ chỉ có số chính", bs.ds_nguoi_dat("0900000111", []), [{"sdt": "0900000111", "ten": "", "chuc_vu": ""}])
	la("bảng có số chính", bs.ds_nguoi_dat("0900000111", [{"sdt": "0900000111", "ten": "Lan", "chuc_vu": "Kế toán"}, {"sdt": "0900000222", "ten": "Minh"}]),
		[{"sdt": "0900000111", "ten": "Lan", "chuc_vu": "Kế toán"}, {"sdt": "0900000222", "ten": "Minh", "chuc_vu": ""}])
	la("số chính đổi, bảng cũ", bs.ds_nguoi_dat("0900000333", [{"sdt": "0900000222", "ten": "Minh"}]),
		[{"sdt": "0900000333", "ten": "", "chuc_vu": ""}, {"sdt": "0900000222", "ten": "Minh", "chuc_vu": ""}])


@ca("v1099 người đặt hàng: số của người đặt thứ hai đăng nhập đúng quán, đơn biết ai đặt; Thêm quán và lưu người đặt chặn số đã thuộc quán khác")
def _():
	kh = {"name": "KH-SI-1", "customer_name": "Quán Thử", "vgb_si_web": 1, "disabled": 0, "vgb_si_sdt": "0900000111",
		"vgb_si_cuoi_ky": 0, "tax_id": ""}
	nguoi = [{"parent": "KH-SI-1", "parenttype": "Customer", "parentfield": bs.O_NGUOI, "sdt": "0900000123", "ten": "Anh Minh", "chuc_vu": "Quản lý"}]
	kho = _Kho(khach=[kh], nguoi=nguoi)

	def gv(dt, name, cot, as_dict=False, **k):
		if dt == "Customer":
			return kh.get(cot) if isinstance(cot, str) else _fr._dict({c: kh.get(c) for c in cot})
		return kho.get_value(dt, name, cot, as_dict, **k)
	with mock.patch.object(_fr, "get_all", kho.get_all), mock.patch.object(_fr.db, "get_value", gv), \
			mock.patch.object(_fr.db, "table_exists", lambda *a: True, create=True):
		k, ly = bs._khach_cua_sdt("0900000123")
		la("đăng nhập bằng số người thứ hai", [k.name if k else None, ly, (k or {}).get("nguoi_dat")],
			["KH-SI-1", "", {"sdt": "0900000123", "ten": "Anh Minh", "chuc_vu": "Quản lý"}])
		la("số chính vẫn đăng nhập", bs._khach_cua_sdt("0900000111")[0].name, "KH-SI-1")
		la("số lạ", bs._khach_cua_sdt("0900000999"), (None, "chua_mo_si"))
		nem("lưu người đặt cho quán khác bằng số của Anh Minh", lambda: bs._chan_trung_sdt("0900000123", "KH-SI-2"))
		bs._chan_trung_sdt("0900000123", "KH-SI-1")
	nem("Thêm quán bằng số của một người đặt", lambda: _chay(kho))
	la("không tạo gì", kho.chen, [])


@ca("v1099 màn người đặt hàng: dòng Người đặt hàng ở màn Giá khách sỉ mở sheet nhiều người, đơn sỉ hiện tên người đặt")
def _():
	src = open(os.path.join(os.path.dirname(bs.__file__), "public", "js", "bep", "64-banh-si.js"), encoding="utf-8").read()
	gia = src.split("async function scrGiaSi")[1].split("\nasync function ")[0]
	dung("màn Giá khách sỉ mở sheet người đặt", "bsiSheetNguoiDat(k" in gia)
	dung("sheet gọi luu_nguoi_dat", "vagabond.banh_si.luu_nguoi_dat" in src.split("function bsiSheetNguoiDat")[1].split("\nfunction ")[0])
	dung("màn đơn hiện người đặt", "r.nguoi_dat" in src)


@ca("v1099 đổi số chính qua luu_khach: số cũ thôi đăng nhập, người đứng đầu giữ tên; mọi chỗ ghi người đặt đi qua _ghi_nguoi_dat")
def _():
	kh = {"name": "KH-SI-1", "vgb_si_sdt": "0900000111"}
	dong = [{"sdt": "0900000111", "ten": "Lan", "chuc_vu": "Kế toán"}, {"sdt": "0900000222", "ten": "Minh", "chuc_vu": ""}]
	ghi = []
	with mock.patch.object(_fr, "get_roles", lambda *a: ["Sales User"], create=True), \
			mock.patch.object(_fr.db, "exists", lambda *a, **k: True), \
			mock.patch.object(_fr.db, "get_value", lambda dt, n, c, *a, **k: kh.get(c)), \
			mock.patch.object(_fr.db, "set_value", lambda *a, **k: None), \
			mock.patch.object(_fr.db, "commit", lambda *a: None, create=True), \
			mock.patch.object(_fr, "get_all", lambda dt, **k: [_fr._dict(r) for r in dong]), \
			mock.patch.object(_fr, "get_doc", lambda *a, **k: mock.MagicMock()), \
			mock.patch.object(bs, "_chan_trung_sdt", lambda *a: None), \
			mock.patch.object(bs, "_ghi_nguoi_dat", lambda k, moi: ghi.append(moi)):
		bs.luu_khach("KH-SI-1", sdt="0900 000 333")
		bs.luu_khach("KH-SI-1", sdt="0900000222")
	la("số mới thay số cũ ở người đứng đầu", ghi[0],
		[{"sdt": "0900000333", "ten": "Lan", "chuc_vu": "Kế toán"}, {"sdt": "0900000222", "ten": "Minh", "chuc_vu": ""}])
	la("đổi sang số của người thứ hai thì không ghi trùng", ghi[1], [{"sdt": "0900000222", "ten": "Lan", "chuc_vu": "Kế toán"}])
	src = open(bs.__file__, encoding="utf-8").read()
	la("chỉ _ghi_nguoi_dat ghi bảng người đặt", src.count("DT_NGUOI, parent="), 1)
	la("ô số chính chỉ đặt ở duyệt khách mới và luu_khach (sau khi qua _ghi_nguoi_dat)", src.count('"vgb_si_sdt"] ='), 2)


def _ham_js(src, ten):
	dau = src.index("function %s(" % ten)
	i, sau = src.index("{", dau), 0
	for j in range(i, len(src)):
		sau += {"{": 1, "}": -1}.get(src[j], 0)
		if not sau:
			return src[dau:j + 1]


@ca("Codex PR 1084 vòng 2: màn Giá khách sỉ tóm người đặt tối đa hai dòng; sheet của phần sỉ cuộn được tới nút Lưu")
def _():
	import subprocess
	bep = os.path.join(os.path.dirname(bs.__file__), "public", "js", "bep")
	src = open(os.path.join(bep, "64-banh-si.js"), encoding="utf-8").read()
	nen_js = open(os.path.join(bep, "00-nen.js"), encoding="utf-8").read()
	ma = _ham_js(nen_js, "h") + "\n" + _ham_js(src, "bsiTomNguoi") + """
var ds = [];
for (var i = 1; i <= 20; i++) ds.push({sdt: '09000001' + (i < 10 ? '0' : '') + i, ten: 'Người ' + i, chuc_vu: i === 1 ? 'Kế toán' : ''});
console.log(JSON.stringify([bsiTomNguoi(ds), bsiTomNguoi(ds.slice(0, 2)), bsiTomNguoi([])]));"""
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la(r.stderr[-500:], r.returncode, 0)
	hai_muoi, hai, rong = json.loads(r.stdout)
	la("20 người: hai dòng", hai_muoi.count("<br>"), 1)
	dung("20 người: báo còn 18 người", "18 người nữa" in hai_muoi and "Người 3 " not in hai_muoi)
	la("2 người: đủ hai dòng", hai.count("<br>"), 1)
	dung("chưa ai", "Chưa có số nào" in rong)
	gia = src.split("async function scrGiaSi")[1].split("\nasync function ")[0]
	dung("màn Giá khách sỉ dùng bản tóm", "bsiTomNguoi(k.nguoi)" in gia and ".join('<br>')" not in gia.split("Người đặt hàng ·")[1][:400])
	# .shb chung để overflow:hidden; cuộn bằng chuột trên Playwright đã đo: bản cũ không tới nút Lưu, bản mới tới.
	dung("sheet phần sỉ cuộn được", "overflow-y:auto" in _ham_js(src, "bsiMoSheet"))
