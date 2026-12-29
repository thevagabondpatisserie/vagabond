"""v1183 dòng dưới tên món trên đơn mua: Nhãn hiệu, Xuất xứ, Quy cách thay tên dài trên hoá đơn nhà cung cấp.

Anh Việt 29/12/2026. Bẫy phải giữ: rút tên mà mất hạng, mất giống ("35% béo", "nấm nâu") thì nhà cung cấp giao
nhầm; ghi nhớ vào ánh xạ mà đổi mốc sửa thì ánh xạ nối nhầm thắng lại hoá đơn đúng. Hãng, giá trong ca là giả.
"""

import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond import bao_bi as bb
from vagabond import dac_diem_hang as dd
from vagabond import in_don_mua as im
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _may(ten, hieu, dvt, cf, kho="Gram"):
	return {dd.HIEU: dd.nhan_hieu(ten, hieu), dd.CACH: dd.quy_cach(ten, dvt, cf, kho)}


def _dong(mon, ten, hieu="", dvt="Hộp", cf=1000, kho="Gram", nguoi=None, xu=""):
	return dd.viet(dd.dong(mon, ten, dict(_may(ten, hieu, dvt, cf, kho), **{dd.XU: xu}), nguoi)).split("\n")


@ca("v1183 quy cách máy đọc: theo đơn vị đang đặt, số có dấu phẩy, thùng mấy hộp; nhiều cỡ thì không đoán")
def _quy_cach():
	for ten, dvt, cf, kho, mong in (
			("Kem sữa Mẫu 1L x 12", "Hộp", 1000, "ML", "Hộp 1 lít, thùng 12 hộp"), ("Kem 12x1L", "Hộp", 1000, "ML", "Hộp 1 lít, thùng 12 hộp"),
			("Kem 12x1L", "Thùng", 12000, "ML", "Thùng 12 lít"), ("Sữa Mẫu 946ml", "Hộp", 946, "ML", "Hộp 946 ml"),
			("Nước táo 1L", "Hộp", 1000, "Gram", "Hộp 1 lít"), ("Bơ 5*2kg", "Thùng", 10000, "Gram", "Thùng 10 kg"),
			("Sữa chua 100g x 4 Hộp", "Vỉ", 400, "Gram", "Vỉ 400 g"), ("Kem đặc 48x405g", "Lon", 385, "Gram", "Lon 385 g"),
			("Quả tươi 2.5kg/ thùng", "Kg", 1000, "Gram", "Thùng 2,5 kg"), ("Đường mẫu 12Kg", "Kg", 1000, "Gram", "Loại 12 kg"),
			("Quả đông lạnh túi 1kg", "Kg", 1000, "Gram", "Túi 1 kg"), ("Hộp 500g hay 1kg", "Kg", 1000, "Gram", ""), ("Tỏi xay", "Kg", 1000, "Gram", ""),
			("Đĩa tròn", "Thùng", 1000, "Cái", "Thùng 1.000 cái"), ("Trứng", "Vỉ", 30, "PCS", "Vỉ 30 cái"), ("Trứng", "Quả", 1, "PCS", ""), ("Túi rác", "Kg", 1, "Kg", "")):
		la("%s, %s" % (ten, dvt), dd.quy_cach(ten, dvt, cf, kho), mong)


@ca("v1183 dòng dưới tên món: có nhãn hiệu thì thôi in tên dài; hạng, phần trăm còn thiếu tự vào Quy cách")
def _co_hieu():
	la("đủ ba dòng", _dong("Sữa thanh trùng 4,3% béo", "Sữa Tươi Mẫu Hiệu Fresh Milk (4.3 Deluxe) 946ml", "Mẫu Hiệu", cf=946, kho="ML", xu="Nhật Bản"),
		["Nhãn hiệu: Mẫu Hiệu", "Xuất xứ: Nhật Bản", "Quy cách: Hộp 946 ml"])
	la("35,1% không được mất", _dong("Kem tươi whipping", "Kem Mẫu 35,1 % Chất Béo 1 Lít", "Mẫu", kho="ML"), ["Nhãn hiệu: Mẫu", "Quy cách: Hộp 1 lít, 35,1%"])
	la("tên món đã ghi phần trăm thì không nhắc lại", _dong("Sữa 3,5% béo", "Sữa béo 3,5 % MẪU 1 lít", "Mẫu", kho="ML"), ["Nhãn hiệu: Mẫu", "Quy cách: Hộp 1 lít"])
	la("hạng MOK4 còn trên đơn", _dong("Bột trà MK4", "Bột trà Mẫu MOK4", "Mẫu", "Kg"), ["Nhãn hiệu: Mẫu", "Quy cách: MOK4"])
	la("số bột", _dong("Bột mì", "Bột mì Mẫu số 13 25kg", "Mẫu", "Bao", 25000), ["Nhãn hiệu: Mẫu", "Quy cách: Bao 25 kg, số 13"])
	la("chọn hãng dài nhất có trong tên", dd.nhan_hieu("Chocolate - Mẫu Chef - 1kg", "Mẫu; Mẫu Chef; Hãng Khác"), "Mẫu Chef")
	la("chưa có tên hàng thì không bịa", dd.dong("Sữa", "", {dd.HIEU: "Mẫu"}), [])


@ca("v1183 CỔNG CHẶN mất loại hàng: chưa đọc ra nhãn hiệu mà tên gốc còn chữ riêng thì vẫn in tên gốc")
def _giu_ten_goc():
	la("nấm nâu", _dong("Nấm mỡ tươi", "Nấm Mỡ Nâu (Vỉ 200g)", "", "Vỉ", 200), ["Quy cách: Vỉ 200 g", "Tên hàng: Nấm Mỡ Nâu (Vỉ 200g)"])
	la("giống táo", _dong("Trái táo tươi, Apple", "TÁO MẪU S90", "", "Kg"), ["Quy cách: S90", "Tên hàng: TÁO MẪU S90"])
	la("hãng trong tên khác hãng đã khai", _dong("Dầu hạt cải", "Dầu Hạt Cải Hiệu Lạ 1L", "Mẫu", "Chai", kho="ML"),
		["Quy cách: Chai 1 lít", "Tên hàng: Dầu Hạt Cải Hiệu Lạ 1L"])
	la("chữ trùng tên món thì không cần nhắc", _dong("Tỏi xay, Minced garlic", "Tỏi Xay", "", "Kg"), [""])
	x = {dd.HIEU: "", dd.XU: "Đà Lạt", dd.CACH: ""}
	la("Thu mua chỉ ghi xuất xứ: chữ Nâu vẫn còn", _dong("Nấm mỡ tươi", "Nấm Mỡ Nâu (Vỉ 200g)", "", "Vỉ", 200, nguoi=x), ["Xuất xứ: Đà Lạt", "Tên hàng: Nấm Mỡ Nâu (Vỉ 200g)"])


@ca("v1183 phần Thu mua ghi thắng máy, kể cả khi để trống; xoá mất phần trăm béo thì tên gốc hiện lại, không sửa chữ của người")
def _nguoi():
	n = {dd.HIEU: "Mẫu Excellence", dd.XU: "Pháp", dd.CACH: "Hộp 1 lít"}
	la("theo người", _dong("Kem tươi", "Kem Mẫu 1L x 12", "Mẫu", kho="ML", nguoi=n), ["Nhãn hiệu: Mẫu Excellence", "Xuất xứ: Pháp", "Quy cách: Hộp 1 lít"])
	la("thiếu 35%", _dong("Kem tươi", "Kem Mẫu 35% 1L", "Mẫu", kho="ML", nguoi=n)[-2:], ["Quy cách: Hộp 1 lít", "Tên hàng: Kem Mẫu 35% 1L"])
	la("để trống quy cách là đã chọn", _dong("Kem tươi", "Kem Mẫu 1L", "Mẫu", kho="ML", nguoi=dict(n, **{dd.CACH: ""})), ["Nhãn hiệu: Mẫu Excellence", "Xuất xứ: Pháp"])
	nho = dd.viet([(k, "") for k in dd.NGUOI_GHI], giu_trong=True)
	la("ghi nhớ giữ cả ô trống", dict(dd.doc(nho)), dict.fromkeys(dd.NGUOI_GHI, ""))
	la("đọc rồi viết lại không đổi", dd.viet(dd.doc("Nhãn hiệu: A: B\nchữ tay")), "Nhãn hiệu: A: B\nchữ tay")
	la("người gửi", [dd.doc_gui(x) for x in ("", '{"Nhãn hiệu":["C"," A \\n B "],"Xuất xứ":["Ý"," Ý"]}', '{"Xuất xứ":["",""]}')], [None, {dd.HIEU: ("C", "A B")}, None])
	for hong in ("[1]", "{", '{"Xuất xứ":["","%s"]}' % ("x" * 101), '{"Xuất xứ":"Ý"}', '{"Lạ":["","x"]}'):
		try:
			dd.doc_gui(hong)
			dung("phải từ chối " + hong[:20], False)
		except ValueError:
			pass


@ca("v1183 hai người sửa cùng hộp: hai ô khác nhau thì giữ cả hai, cùng một ô thì báo, không ghi đè (Codex #1187)")
def _hai_nguoi():
	hien = {dd.HIEU: "Mẫu", dd.XU: "Pháp", dd.CACH: "Hộp 1 lít"}
	la("người sau chỉ sửa quy cách, xuất xứ người trước vừa ghi còn nguyên", dd.ghep(hien, {dd.CACH: ("Hộp 1 lít", "Hộp 2 lít")}), dict(hien, **{dd.CACH: "Hộp 2 lít"}))
	la("hai người ghi giống nhau", dd.ghep(hien, {dd.XU: ("", "Pháp")}), hien)
	la("xoá trắng một ô", dd.ghep(hien, {dd.XU: ("Pháp", "")})[dd.XU], "")
	for gui, chu in (({dd.XU: ("", "Ý")}, 'thành "Pháp"'), ({dd.XU: ("Ý", "Mỹ")}, "Pháp")):
		try:
			dd.ghep(hien, gui)
			dung("phải báo", False)
		except ValueError as e:
			dung(str(e), "Ô Xuất xứ vừa có người sửa" in str(e) and chu in str(e))
	la("nhớ cho đơn sau: đơn này có quyền ghi khác ánh xạ", dd.ghep(hien, {dd.XU: ("", "Ý")}, False)[dd.XU], "Ý")
	la("ô chưa ai đụng thì không nhớ, quy cách đơn sau vẫn theo đơn vị đặt", dd.de_nho({}, {dd.HIEU: "Mẫu", dd.CACH: "Hộp 1 lít"}, {dd.XU: ("", "Pháp")}, True), {dd.HIEU: "Mẫu", dd.XU: "Pháp"})
	la("chưa rõ nhãn hiệu thì không chốt là trống", dd.de_nho({}, {}, {dd.XU: ("", "Pháp")}, True), {dd.XU: "Pháp"})
	la("ô nhớ từ trước giữ nguyên", dd.de_nho({dd.CACH: ""}, hien, {dd.XU: ("Pháp", "Ý")}, True), {dd.HIEU: "Mẫu", dd.XU: "Ý", dd.CACH: ""})


@ca("v1183 bao bì: ô Quy cách trên Món tách thành Quy cách, Chất liệu, In ấn, không rơi chữ nào")
def _bao_bi():
	for chu, mong in (
			("150x150x150 mm, Ivory 350gsm, in 2 màu 1 mặt, cán mờ 1 mặt, cửa sổ", ["Quy cách: 150x150x150 mm, cửa sổ", "Chất liệu: Ivory 350gsm", "In ấn: In 2 màu 1 mặt, cán mờ 1 mặt"]),
			("240x240 mm, Couche 150gsm,bồi carton 1600gsm, ép kim silver", ["Quy cách: 240x240 mm", "Chất liệu: Couche 150gsm, bồi carton 1600gsm", "In ấn: Ép kim silver"]),
			("400x260 cm, Giấy Kraft trắng 210gsm ép kim logo", ["Quy cách: 400x260 cm", "Chất liệu: Giấy Kraft trắng 210gsm", "In ấn: Ép kim logo"]),
			("Vải không dệt 80gsm, in logo 2 mặt màu trắng, 29 x 30 x 27 cm", ["Quy cách: 29 x 30 x 27 cm", "Chất liệu: Vải không dệt 80gsm", "In ấn: In logo 2 mặt màu trắng"]),
			("285x290 mm, giấy Kraft 210gsm in theo thiết kế, dập nổi 2 mặt, quai giấy quấn, 2,5 cm", ["Quy cách: 285x290 mm, quai giấy quấn, 2,5 cm", "Chất liệu: Giấy Kraft 210gsm", "In ấn: In theo thiết kế, dập nổi 2 mặt"]),
			("11.5x10x8.5 cm, màu nâu", ["Quy cách: 11.5x10x8.5 cm, màu nâu"]), ("", [])):
		o = dd.tach_bao_bi(chu)
		la(chu[:40], [x for x in dd.viet(o).split("\n") if x], mong)
		la("đủ chữ", sorted(" ".join(v for _n, v in o).lower().replace(",", " ").split()), sorted(chu.lower().replace(",", " ").split()))
	o = dd.tach_bao_bi("150x150 mm, Ivory 350gsm")
	la("tên dài của nhà in không in lại", dd.viet(dd.dong("Hộp nhỏ", "Hộp Bánh Size Nhỏ 150x150 mm", {}, None, o)).split("\n"), ["Quy cách: 150x150 mm", "Chất liệu: Ivory 350gsm"])
	la("chưa có tên hàng vẫn in thông số", len(dd.dong("Hộp nhỏ", "", {}, None, o)), 2)


GOC = "<tr><td>{{ row.item_code }}</td><td>{{ row.item_name }}</td><td>{{ \"{:,.0f}\".format(row.qty) }}</td><td>{{ \"{:,.0f}\".format(tt.tien) }}</td></tr>"


@ca("v1183 mẫu in đơn mua: mẫu mới và mẫu đã chèn kiểu cũ đều nâng được, giữ kho giao và lời dặn, chạy lại không đổi")
def _mau_in():
	cu = im.chen_kho_giao(bb.chen_vao_mau_in(GOC.replace("{{ row.item_name }}", "{{ row.item_name }}" + th.IN_CU)))
	for ten, goc in (("mới", GOC), ("đã chèn kiểu cũ", cu)):
		moi = im.chen_kho_giao(bb.chen_vao_mau_in(th.chen_vao_mau_in(goc)))
		la(ten, (moi.count(th.DAU_MOI), "row.vgb_hang_mua" in moi, moi.count("<b>{{ row.item_name }}"), moi.count("row." + bb.O_DAN + " |"), moi.count("vgb_kho_giao")), (1, False, 1, 1, 1))
		la(ten + ", thẻ cân", (moi.count("<b>") - moi.count("</b>"), moi.count("{% if") - moi.count("{% endif"), moi.count("{% for") - moi.count("{% endfor")), (0, 0, 0))
		la(ten + ", chạy lại", im.chen_kho_giao(bb.chen_vao_mau_in(th.chen_vao_mau_in(moi))), moi)
	la("mẫu bị sửa khác đi thì không đoán", th.chen_vao_mau_in(GOC.replace("{{ row.item_name }}", "{{ row.item_name }}{{ row.vgb_hang_mua }}")), None)
	so = im.sua_so(GOC)
	dung("ô số", "vgb_so_in(row.qty, 3)" in so and "vgb_so_in(tt.tien)" in so and "format(" not in so)
	la("chạy lại", im.sua_so(so), so)
	la("số in", [im.vgb_so_in(*x) for x in ((2916000,), (2.5, 3), (60, 3), (1000, 3), (0,), (None, 3), (1234.56,))], ["2.916.000", "2,5", "60", "1.000", "0", "0", "1.235"])
	la("đơn cũ in tên hàng như trước", (dd.vgb_dac_diem_in({"vgb_hang_mua": "Tên <dài>"}), dd.vgb_dac_diem_in({})), ([("", "Tên <dài>")], []))


class _R(dict):
	name = property(lambda s: s["name"])
	set = dict.__setitem__


class _Don(dict):
	def __init__(s, dong, truoc=None):
		super().__init__(docstatus=0, supplier="A", items=dong)
		s.truoc = truoc

	def is_new(s):
		return s.truoc is None

	def get_doc_before_save(s):
		return s.truoc


@ca("v1183 lưu đơn nháp: đổi tên hàng, đơn vị thì tính lại, người sửa đúng ô này thì giữ; tính hỏng không để sót dòng của hàng cũ")
def _hook():
	def r(ten="1", hang="X", chu="Nhãn hiệu: X", dvt="Hộp"):
		return _R(name=ten, item_code="M", vgb_hang_mua=hang, uom=dvt, conversion_factor=1, vgb_dac_diem=chu)

	def chay(moi, cu=None, tinh=lambda ds: ["Nhãn hiệu: " + d["hang"] for d in ds], ncc="A"):
		with um.patch.object(dd, "tinh", tinh), um.patch.object(dd.frappe, "log_error", lambda *a, **k: None), um.patch.object(dd.frappe, "get_traceback", lambda: "", create=True):
			d = _Don([moi], _Don([cu]) if cu else None)
			d["supplier"] = ncc
			dd.dien_don_mua(d)
		return moi["vgb_dac_diem"]

	la("đơn mới còn trống", chay(r(chu="")), "Nhãn hiệu: X")
	la("đơn mới đã có thì giữ", chay(r(chu="Nhãn hiệu: Tay")), "Nhãn hiệu: Tay")
	la("đổi tên hàng", chay(r(hang="Y"), r()), "Nhãn hiệu: Y")
	la("đổi đơn vị", chay(r(dvt="Thùng", chu="Nhãn hiệu: Cũ"), r(chu="Nhãn hiệu: Cũ")), "Nhãn hiệu: X")
	la("đổi tên và người tự ghi", chay(r(hang="Y", chu="Nhãn hiệu: Tay"), r()), "Nhãn hiệu: Tay")
	la("không đổi gì", chay(r(chu="Nhãn hiệu: Tay"), r(chu="Nhãn hiệu: Tay")), "Nhãn hiệu: Tay")
	la("đổi nhà cung cấp thì tính lại", chay(r(chu="Nhãn hiệu: Cũ"), r(chu="Nhãn hiệu: Cũ"), ncc="B"), "Nhãn hiệu: X")
	la("đổi nhà cung cấp mà người tự ghi thì giữ", chay(r(chu="Nhãn hiệu: Tay"), r(chu="Nhãn hiệu: Cũ"), ncc="B"), "Nhãn hiệu: Tay")
	la("tính hỏng", chay(r(hang="Y"), r(), um.Mock(side_effect=RuntimeError("x"))), "")
	d = _Don([r(chu="")])
	d["docstatus"] = 1
	with um.patch.object(dd, "tinh", lambda ds: ["Nhãn hiệu: SAI"]):
		dd.dien_don_mua(d)
	la("đơn đã xác nhận thì hook không đụng", d["items"][0]["vgb_dac_diem"], "")
	from vagabond import hooks
	mon = hooks.doc_events["Purchase Order"]["validate"]
	dung("chạy sau khi điền tên hàng, trước khi ghi mô tả", mon.index("vagabond.ten_hang_ncc.dien_don_mua")
		< mon.index("vagabond.dac_diem_hang.dien_don_mua") < mon.index("vagabond.ten_hang_ncc.ghi_mo_ta"))


@ca("v1183 ghi nhớ vào ánh xạ: đúng nhà cung cấp, đúng tên, KHÔNG đổi mốc sửa để ánh xạ nối nhầm không thắng lại hoá đơn")
def _nho():
	ghi = []
	ax = [_A(name="1", mst="111", ten="kem x", chu="Nhãn hiệu: X\nXuất xứ: Pháp"), _A(name="2", mst="222", ten="kem x"), _A(name="3", mst="111", ten="kem xy")]
	with um.patch.object(dd, "_anh_xa", lambda t, khoa_dong=False: ax if khoa_dong else []), \
			um.patch.object(dd.frappe.db, "get_value", lambda *a, **k: "111-001"), \
			um.patch.object(dd.frappe.db, "set_value", lambda *a, **k: ghi.append((a, k)), create=True):
		la("giữ xuất xứ người khác vừa ghi", dd.nho("A", "Kem X", {dd.CACH: ("", "Hộp")}, {}), {dd.HIEU: "X", dd.XU: "Pháp", dd.CACH: "Hộp"})
		la("chưa nối tên hàng thì báo lại", dd.nho("A", "Kem lạ", {dd.CACH: ("", "Hộp")}, {}), None)
		try:
			dd.nho("A", "Kem X", {dd.XU: ("", "Ý")}, {}, True)
			dung("Gom: người khác vừa ghi cùng ô thì phải báo", False)
		except ValueError as e:
			dung(str(e), "Pháp" in str(e))
	la("đúng một dòng, đúng chữ", [(a[1], a[3]) for a, _k in ghi], [("1", "Nhãn hiệu: X\nXuất xứ: Pháp\nQuy cách: Hộp")])
	la("giữ mốc sửa", [k.get("update_modified") for _a, k in ghi], [False])


class _A(dict):
	__getattr__ = dict.get


@ca("v1183 CỔNG CHẶN: nhà cung cấp chưa khai mã số thuế không lấy nhầm phần ghi của bên khác; người không phải Thu mua không ghi được")
def _cong_chan():
	from vagabond import hang_duoc_mua, quyen_phan_he

	class _Cam(Exception):
		pass

	d = {"ma": "M", "ten_mon": "Kem", "ncc": "A", "hang": "Kem X", "dvt": "Hộp", "he_so": 1000, "dvt_kho": "ML"}
	ax = [_A(name="1", mst="", ten="kem x", chu="Nhãn hiệu: Của bên khác", ma="M")]
	with um.patch.object(dd, "_anh_xa", lambda *a, **k: ax), um.patch.object(dd, "_xuat_xu", lambda m: ({}, {})), \
			um.patch.object(dd, "bao_bi_cua", lambda m: {}), um.patch.object(hang_duoc_mua, "doc", lambda m: {}), \
			um.patch.object(dd.frappe, "get_all", lambda *a, **k: [_A(name="A", tax_id="")], create=True):
		dung("không lấy của bên khác", "bên khác" not in dd.tinh([d])[0])
	with um.patch.object(quyen_phan_he, "chan_neu_khong_thu_mua", um.Mock(side_effect=_Cam())), \
			um.patch.object(dd, "nho", um.Mock(side_effect=AssertionError("đã ghi"))):
		try:
			dd.luu("M", "A", "Kem X", "{}")
			dung("phải bị chặn", False)
		except _Cam:
			pass


@ca("v1183 màn (node): dòng Nhãn hiệu, hộp sửa ba ô, chỉ gửi khi có sửa")
def _man():
	t = Path(__file__).resolve().parent / "hanh_vi" / "dac_diem_hang_1183.js"
	r = subprocess.run(["node", str(t)], capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or r.stdout)[-600:], r.returncode, 0)
