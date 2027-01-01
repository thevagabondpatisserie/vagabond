"""#358 (anh Việt 22/09/2026): máy gợi ý, người chốt.

Hai đường cũ làm hoá đơn kẹt hoặc sai:
  - dựng phiếu mua: máy đoán ra Món mà chưa biết quy đổi đơn vị thì chặn CẢ
    tờ (tờ 287914 Kamereo kẹt 9 ngày, thử 944 lần vì dòng phí 30.000 đ);
  - gắn Món: chưa biết quy đổi thì gắn tạm hệ số 1 rồi nhắc "nhớ khai".
Nay: dựng vẫn ra phiếu nháp, dòng đó trống mã kèm lời đoán; người chọn Món,
gõ hệ số thì máy ghi luôn vào bảng quy đổi của Món.

Phần trình duyệt kiểm ở hanh_vi/go_tay_358.js."""
import ast
from pathlib import Path
from types import SimpleNamespace

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond import dvt_mua
from vagabond.dvt_mua import can_nguoi_khai_he_so, mon_may_doan, dvt_tren_hoa_don
from vagabond.dvt_mua import dvt_ncc_cua_dong
from vagabond.minvoice_chung_tu import mo_ta_dong

GOC = Path(__file__).resolve().parents[2]
MA_MC = (GOC / "minvoice_chung_tu.py").read_text()
MA_DCM = (GOC / "doi_chieu_mua.py").read_text()


def _ham(ma, ten):
	return [n for n in ast.parse(ma).body if isinstance(n, ast.FunctionDef) and n.name == ten]


@ca("#358 thuần: khi nào hỏi người hệ số, khi nào ghi vào Món")
def _quyet():
	la("đã biết quy đổi thì gắn", can_nguoi_khai_he_so("Lần", True, None), "dung")
	la("nhà cung cấp không ghi đơn vị thì gắn", can_nguoi_khai_he_so("", False, None), "dung")
	la("chưa biết, chưa gõ thì hỏi", can_nguoi_khai_he_so("Lần", False, None), "hoi")
	la("gõ 0 vẫn hỏi", can_nguoi_khai_he_so("Lần", False, 0), "hoi")
	la("gõ âm vẫn hỏi", can_nguoi_khai_he_so("Lần", False, -2), "hoi")
	la("gõ chữ vẫn hỏi", can_nguoi_khai_he_so("Lần", False, "abc"), "hoi")
	la("gõ vô hạn vẫn hỏi", can_nguoi_khai_he_so("Lần", False, "inf"), "hoi")
	la("gõ số dương thì khai", can_nguoi_khai_he_so("BOX", False, "1000"), "khai")
	# Codex #358 P1: hệ số chỉ nhận khi đúng Món đã được hỏi.
	la("đúng Món đã hỏi thì khai", can_nguoi_khai_he_so("BOX", False, 1000, "NVLT00141", "NVLT00141"), "khai")
	la("hỏi Món A mà gắn Món B thì hỏi lại", can_nguoi_khai_he_so("Lần", False, 1, "NVLT00141", "DVTI00014"), "hoi")
	la("gửi hệ số không nói cho Món nào thì hỏi lại", can_nguoi_khai_he_so("Lần", False, 1, "NVLT00141", None), "hoi")
	la("đã biết quy đổi thì lệch Món cũng không sao", can_nguoi_khai_he_so("Lần", True, 1, "NVLT00141", "DVTI00014"), "dung")


@ca("Codex #358 vòng 7: đơn vị nhà cung cấp ghi có ô riêng trên dòng phiếu")
def _o_dvt_ncc():
	than = MA_MC.split("def _dong_pi(")[1].split("\ndef ")[0]
	dung("dòng phiếu mang ô đơn vị nhà cung cấp", '"vgb_dvt_ncc"' in than)
	dung("dòng phiếu mang ô Món máy đoán", '"vgb_mon_may_doan"' in than)
	o2 = [t for t in __import__("vagabond.minvoice_chung_tu", fromlist=["x"]).TRUONG_MOI.get("Purchase Invoice Item", [])
		if t["fieldname"] == "vgb_mon_may_doan"]
	la("ô lời đoán được khai để Migrate dựng", len(o2), 1)
	dung("trống thì ghi rõ là không ghi", "dvt_mua.KHONG_GHI" in than)
	from vagabond import minvoice_chung_tu as mc
	o = [t for t in mc.TRUONG_MOI.get("Purchase Invoice Item", []) if t["fieldname"] == "vgb_dvt_ncc"]
	la("ô được khai để Migrate dựng", len(o), 1)
	la("ô chỉ đọc", o[0]["read_only"], 1)
	# gan_ma_hang đọc ô này trước, không đọc mô tả nữa.
	dung("gắn Món đọc ô riêng", 'd.get("vgb_dvt_ncc")' in MA_DCM)


@ca("Codex #358 P1: 'Nos' trên dòng trống mã là đơn vị lót, không phải đơn vị nhà cung cấp")
def _dvt_lot():
	may = {"ten": "Hạt dẻ", "dvt": "BOX", "goi_y_mon": "NVLT00141", "goi_y_dvt_kho": "Gram"}
	la("hoá đơn có ghi đơn vị thì lấy đơn vị đó", dvt_ncc_cua_dong(mo_ta_dong(may), "Nos"), "BOX")
	la("hoá đơn KHÔNG ghi đơn vị: trả rỗng, không lấy Nos", dvt_ncc_cua_dong("Hạt dẻ", "Nos"), "")
	la("đơn vị thật trên ô uom vẫn dùng", dvt_ncc_cua_dong("Hạt dẻ", "BOX"), "BOX")
	la("nhà cung cấp ghi đúng chữ Nos thì vẫn là Nos", dvt_ncc_cua_dong("Hạt dẻ (Nos)", "Nos"), "Nos")
	# Codex #358 vòng 6: TÊN HÀNG cũng có thể kết thúc bằng ngoặc.
	la("tên hàng có ngoặc, hoá đơn không ghi đơn vị: rỗng",
		dvt_ncc_cua_dong("Hạt dẻ (500g)", "Nos", "Hạt dẻ (500g)"), "")
	la("tên hàng có ngoặc, hoá đơn có ghi đơn vị: lấy đơn vị",
		dvt_ncc_cua_dong("Hạt dẻ (500g) (BOX)", "Nos", "Hạt dẻ (500g)"), "BOX")
	# Ô riêng do máy ghi lúc dựng phiếu là nguồn duy nhất khi có (vòng 7).
	la("ô riêng thắng mọi phép đọc mô tả",
		dvt_ncc_cua_dong("Hạt dẻ (500g) (BOX)", "Nos", "Hạt dẻ (500g)", "BAO"), "BAO")
	# Codex #358 vòng 24: tên nhà cung cấp dài hơn 140 ký tự thì ô
	# `ten_hang_ncc` chỉ giữ 140 ký tự đầu, cắt tiền tố xong vẫn còn ĐUÔI TÊN.
	# Dòng dựng trước v518 không có ô riêng nên đi đúng đường này.
	ten_dai = "Trái cherry Calada size 10 nhập khẩu Chile đóng thùng xốp giữ lạnh giao trong ngày " \
		"cho bếp Vagabond quận Phú Nhuận, lô hàng tháng chín (500g)"
	dung("tên dài hơn 140 ký tự", len(ten_dai) > 140)
	la("đuôi tên bị cắt KHÔNG được coi là đơn vị",
		dvt_ncc_cua_dong(ten_dai, None, ten_dai[:140]), "")
	la("cùng tên đó mà hoá đơn CÓ ghi đơn vị thì vẫn đọc được",
		dvt_ncc_cua_dong(ten_dai + " (BAO)", None, ten_dai[:140]), "")
	# Codex #358 vòng 25: tên lưu dài ĐÚNG 140 ký tự là tên đụng trần ô, không
	# biết còn đuôi hay không, nên phần trong ngoặc còn lại không đáng tin.
	ten_140 = "A" * 140
	la("tên đụng trần ô: coi như chưa biết đơn vị",
		dvt_ncc_cua_dong(ten_140 + "(500g)", None, ten_140), "")
	la("tên đụng trần ô, mô tả có ngoặc đơn vị thật: vẫn không đoán",
		dvt_ncc_cua_dong(ten_140 + " (BAO)", None, ten_140), "")
	# Codex #358 vòng 26: không đọc mô tả nữa, NHƯNG ô đơn vị của dòng là câu
	# trả lời rõ ràng thì vẫn nhận, đừng bắt người khai lại cái đã biết.
	la("tên đụng trần mà ô đơn vị của dòng là đơn vị thật: vẫn dùng",
		dvt_ncc_cua_dong(ten_140 + "(500g)", "BOX", ten_140), "BOX")
	la("tên đụng trần mà ô đơn vị chỉ là đơn vị lót: vẫn rỗng",
		dvt_ncc_cua_dong(ten_140 + "(500g)", "Nos", ten_140), "")
	# Tên ngắn hơn trần thì lưu đủ, đọc đơn vị như thường.
	ten_ngan = "A" * 139
	la("tên chưa đụng trần thì đọc đơn vị như thường",
		dvt_ncc_cua_dong(ten_ngan + " (BAO)", None, ten_ngan), "BAO")
	la("tên chưa đụng trần, nguồn không ghi đơn vị: rỗng",
		dvt_ncc_cua_dong(ten_ngan + "(500g)", None, ten_ngan + "(500g)"), "")
	# Lời đoán của máy nằm giữa tên và ngoặc đơn vị, không được làm hỏng phép cắt.
	may = {"ten": "Hạt dẻ (500g)", "dvt": "BAO", "goi_y_mon": "NVLT1", "goi_y_dvt_kho": "Gram"}
	la("có lời đoán ở giữa vẫn đọc đúng đơn vị",
		dvt_ncc_cua_dong(mo_ta_dong(may), None, "Hạt dẻ (500g)"), "BAO")
	may2 = {"ten": "Hạt dẻ (500g)", "goi_y_mon": "NVLT1", "goi_y_dvt_kho": "Gram"}
	la("có lời đoán mà nguồn không ghi đơn vị: vẫn rỗng",
		dvt_ncc_cua_dong(mo_ta_dong(may2), None, "Hạt dẻ (500g)"), "")
	la("ô riêng ghi là không ghi thì đúng là không ghi",
		dvt_ncc_cua_dong("Hạt dẻ (500g) (BOX)", "Nos", "Hạt dẻ (500g)", dvt_mua.KHONG_GHI), "")
	la("tên hàng có ngoặc, có lời đoán kèm đơn vị",
		dvt_ncc_cua_dong(mo_ta_dong({"ten": "Hạt dẻ (500g)", "dvt": "BAO", "goi_y_mon": "NVLT1", "goi_y_dvt_kho": "Gram"}), "Nos", "Hạt dẻ (500g)"), "BAO")
	# Không đơn vị thì gắn theo đơn vị kho hệ số 1, KHÔNG hỏi và KHÔNG khai quy đổi.
	# Hàng tồn kho mà hoá đơn không ghi đơn vị: KHÔNG hỏi Nos, cũng KHÔNG
	# lấy đơn vị kho hệ số 1 (Codex #358 vòng 7).
	d = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ (500g)", uom="Nos", ten_hang_ncc="Hạt dẻ (500g)")
	gan, ghi, _ = _nap_gan(d, la_kho=1)
	kq = gan("HDM-1", 1, "NVLT00141")
	la("không gắn thẳng, trả cờ mở đường sửa theo hoá đơn gốc", kq.get("can_nguon"), 1)
	dung("nói rõ vì sao", "không ghi đơn vị" in kq.get("loi_nhan", ""))
	la("không lưu gì, không ghi quy đổi nào vào Món", (ghi["khai"], ghi["luu"]), ([], 0))
	la("dòng vẫn trống mã", d.item_code, "")
	# Dịch vụ thì vẫn gắn theo đơn vị của Món, hệ số 1, như lúc dựng phiếu.
	d2 = _Dong(idx=1, name="R1", item_code="", description="Phí ship", uom="Nos", ten_hang_ncc="Phí ship")
	gan2, ghi2, _ = _nap_gan(d2, la_kho=0)
	kq = gan2("HDM-1", 1, "DVBH00001")
	la("dịch vụ: không hỏi", kq.get("can_he_so"), None)
	la("dịch vụ: đơn vị kho hệ số 1", (d2.item_code, d2.uom, d2.conversion_factor), ("DVBH00001", "Set", 1.0))
	la("dịch vụ: không khai quy đổi", ghi2["khai"], [])


@ca("#358 thuần: lời đoán ghi lên mô tả không làm mất đơn vị gốc, và đọc lại được")
def _mo_ta():
	x = {"ten": "Phí dịch vụ", "dvt": "Lần", "goi_y_mon": "DVTI00014", "goi_y_dvt_kho": "Set"}
	s = mo_ta_dong(x)
	la("đơn vị gốc vẫn đọc được ở cuối", dvt_tren_hoa_don(s), "Lần")
	la("đọc lại được Món máy đoán", mon_may_doan(s), "DVTI00014")
	la("dòng thường giữ khuôn cũ", mo_ta_dong({"ten": "Bắp", "dvt": "Kg"}), "Bắp (Kg)")
	la("không có lời đoán thì rỗng", mon_may_doan("Bắp (Kg)"), "")


def _nap_tra(quy_doi):
	ham = _ham(MA_MC, "_tra_ma_hang")
	f = SimpleNamespace(db=SimpleNamespace(
		get_value=lambda dt, ten, o=None: {"disabled": 0, "stock_uom": "Set"}.get(o) if dt == "Item" else None,
		exists=lambda dt, ten: dt == "UOM" and ten == "Lần"))
	env = dict(frappe=f, quy_doi_theo_ma=quy_doi)
	import sys
	sys.modules.setdefault("vagabond.quy_cach_ncc", SimpleNamespace(tim_mon=lambda *a: "DVTI00014"))
	exec(compile(ast.Module(body=ham, type_ignores=[]), "minvoice_chung_tu.py", "exec"), env)
	return env["_tra_ma_hang"]


@ca("#358 dựng phiếu: đoán ra Món mà chưa biết quy đổi thì KHÔNG chặn tờ, dòng trống mã kèm lời đoán")
def _dung_khong_chan():
	import sys
	cu = sys.modules.get("vagabond.quy_cach_ncc")
	sys.modules["vagabond.quy_cach_ncc"] = SimpleNamespace(tim_mon=lambda *a: "DVTI00014")
	try:
		tra = _nap_tra(lambda *a: None)
		x = {"ten": "Phí dịch vụ", "dvt": "Lần", "ma": ""}
		la("không ném lỗi, dòng trống mã, giữ đơn vị gốc", tra(x, "0315000500", "KAMEREO"), (None, "Lần", 1))
		la("lời đoán ghi lên dòng", (x.get("goi_y_mon"), x.get("goi_y_dvt_kho")), ("DVTI00014", "Set"))
		tra2 = _nap_tra(lambda *a: ("Lần", 1))
		la("biết quy đổi thì gắn như cũ", tra2({"ten": "Phí dịch vụ", "dvt": "Lần", "ma": ""}, "0315000500", "KAMEREO"), ("DVTI00014", "Lần", 1))
	finally:
		if cu is not None:
			sys.modules["vagabond.quy_cach_ncc"] = cu
		else:
			sys.modules.pop("vagabond.quy_cach_ncc", None)
	dung("đường gắn lại mã người đã chọn vẫn ném lỗi rõ", "Cần khai quy cách mua" in MA_MC.split("def don_vi_theo_ma(")[1].split("\ndef ")[0])


class _Dong(dict):
	def __getattr__(s, k):
		return s.get(k)

	def __setattr__(s, k, v):
		s[k] = v


def _nap_gan(dong, quy_doi_co=None, la_kho=1, map_co=None, cua_nguon=True, danh_muc=("Thùng", "Lần", "BOX", "Kg"), no_uom_map=0, no_danh_muc=0):
	"""Chạy THẬT gan_ma_hang với frappe giả. quy_doi_co: {đơn vị: hệ số} đã khai trên Món.

	`cua_nguon`: cửa "Sửa mã theo hóa đơn gốc" có mở cho tờ này không. Tờ trả
	hàng thì đóng (Codex #358 vòng 19)."""
	quy_doi_co = dict(quy_doi_co or {})
	ghi = {"luu": 0, "khai": [], "uom_moi": [], "commit": 0, "map": [], "uom_map": [], "map_moi": []}
	doc = SimpleNamespace(name="HDM-1", docstatus=0, supplier="NCC giả", items=[dong], flags=SimpleNamespace(),
		save=lambda: ghi.__setitem__("luu", ghi["luu"] + 1), add_comment=lambda *a: None)

	class Loi(Exception):
		pass

	def throw(m, *a, **k):
		raise Loi(m)

	def get_doc(a, b=None):
		if a == "Purchase Invoice":
			return doc
		if isinstance(a, dict) and a.get("doctype") == "UOM":
			return SimpleNamespace(flags=SimpleNamespace(), insert=lambda **k: ghi["uom_moi"].append(a["uom_name"]))
		# Ánh xạ NCC mới: Frappe đặt tên ngay khi insert, ghi nhớ đơn vị cần tên đó.
		return SimpleNamespace(flags=SimpleNamespace(), name="MAP-MOI",
			insert=lambda **k: ghi["map_moi"].append(a))

	def get_value(dt, ten, o=None):
		if dt == "Item":
			return {"stock_uom": "Set", "is_stock_item": la_kho}.get(o)
		if dt == "MInvoice NCC Map" and map_co:
			return map_co["item_code"] if o == "item_code" else map_co["name"]
		return None

	def _get_all(dt, **k):
		if dt != "UOM":
			return []
		if no_danh_muc:
			raise RuntimeError("mất kết nối")
		return list(danh_muc)

	def set_value(dt, ten, o=None, v=None):
		if o == "vgb_uom":
			if no_uom_map:
				raise RuntimeError("mất cột vgb_uom")
			ghi["uom_map"].append((ten, v))
		else:
			ghi["map"].append((dt, ten, o, v))

	f = SimpleNamespace(throw=throw, get_doc=get_doc, session=SimpleNamespace(user="uyen@vgb"),
		log_error=lambda *a, **k: None, get_traceback=lambda: "",
		get_all=_get_all,
		db=SimpleNamespace(
			exists=lambda dt, t=None: dt == "Item" or (dt == "UOM" and t in danh_muc),
			get_value=get_value, set_value=set_value,
			commit=lambda: ghi.__setitem__("commit", ghi["commit"] + 1)))
	dv = SimpleNamespace(
		dvt_tren_hoa_don=dvt_mua.dvt_tren_hoa_don, goi_y_don_vi=lambda s: "", cung_don_vi=lambda a, b: a == b,
		dvt_ncc_cua_dong=dvt_mua.dvt_ncc_cua_dong,
		chan_hang_kho_khong_dvt=dvt_mua.chan_hang_kho_khong_dvt,
		can_nguoi_khai_he_so=dvt_mua.can_nguoi_khai_he_so,
		he_so_cua_mon=lambda ma, d: quy_doi_co.get(d, 0.0), mon_may_doan=dvt_mua.mon_may_doan)

	def ghi_quy_doi(ma, d, hs, kho):
		quy_doi_co[d] = hs
		ghi["khai"].append((ma, d, hs))
	dv.cach_go_thieu_dvt = dvt_mua.cach_go_thieu_dvt
	env = dict(frappe=f, dvt_mua=dv, _kiem_quyen=lambda: None, _lam_duoc=lambda: True,
		_cua_nguon_mo=lambda doc: bool(cua_nguon),
		cint=lambda n: int(n or 0), flt=lambda n: float(n or 0), nowdate=lambda: "2026-09-22",
		chon_phieu_nhap=SimpleNamespace(xep_tu_noi=lambda ncc: ghi.setdefault("xep", []).append(ncc)),
		_ghi_quy_doi=ghi_quy_doi, _mst_cua_to=lambda d: "0315000500" if map_co else "")
	# CHẠY THẬT cả mấy hàm phụ, không thay bằng bản giả: thay bằng bản giả thì
	# sửa hỏng hàm thật ca kiểm vẫn xanh (đột biến 22/09, điều 17b).
	ham = (_ham(MA_DCM, "_kiem_dvt_danh_muc") + _ham(MA_DCM, "_nho_uom_map")
		+ _ham(MA_DCM, "_ds_don_vi") + _ham(MA_DCM, "gan_ma_hang"))
	for n in ham:
		n.decorator_list = []
	exec(compile(ast.Module(body=ham, type_ignores=[]), "doi_chieu_mua.py", "exec"), env)
	return env["gan_ma_hang"], ghi, Loi


@ca("#358 gắn Món: chưa khai đơn vị thì HỎI, không lưu gì; gõ hệ số thì ghi vào Món rồi gắn đúng hệ số đó")
def _gan_hoi_roi_khai():
	d = _Dong(idx=3, name="R3", item_code="", description="Phí dịch vụ (Lần)", uom="Nos", ten_hang_ncc="Phí dịch vụ")
	gan, ghi, _ = _nap_gan(d, la_kho=0)
	kq = gan("HDM-1", 3, "DVTI00014")
	la("hỏi hệ số, đơn vị lấy theo hoá đơn gốc", (kq.get("can_he_so"), kq.get("dvt_ncc"), kq.get("dvt_kho"), kq.get("de_xuat")), (1, "Lần", "Set", 1))
	la("chưa lưu phiếu, chưa khai, dòng vẫn trống", (ghi["luu"], ghi["khai"], d.item_code), (0, [], ""))
	kq = gan("HDM-1", 3, "DVTI00014", he_so=1, he_so_cho="DVTI00014")
	la("ghi hệ số vào Món", ghi["khai"], [("DVTI00014", "Lần", 1.0)])
	la("dòng mang đúng đơn vị và hệ số vừa khai", (d.item_code, d.uom, d.conversion_factor), ("DVTI00014", "Lần", 1.0))
	la("không báo chưa khai đơn vị nữa", kq.get("chua_khai_don_vi"), 0)


@ca("#358 gắn Món: hàng tồn kho không đề xuất hệ số 1; Món đã khai thì gắn luôn không hỏi")
def _gan_kho_va_da_khai():
	d = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ (BOX)", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan, ghi, _ = _nap_gan(d, la_kho=1)
	la("hàng kho: không gợi ý 1", gan("HDM-1", 1, "NVLT00141").get("de_xuat"), 0)
	d2 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ (BOX)", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan2, ghi2, _ = _nap_gan(d2, quy_doi_co={"BOX": 1000.0})
	kq = gan2("HDM-1", 1, "NVLT00141")
	la("đã khai thì gắn luôn", (kq.get("can_he_so"), d2.uom, d2.conversion_factor, ghi2["khai"]), (None, "BOX", 1000.0, []))
	d3 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ (BOX)", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan3, ghi3, _ = _nap_gan(d3)
	gan3("HDM-1", 1, "NVLT00141", he_so=0, he_so_cho="NVLT00141")
	la("gõ 0 không ghi gì", (ghi3["khai"], ghi3["luu"], d3.item_code), ([], 0, ""))


@ca("Codex #358 P1: hỏi hệ số cho Món A rồi gắn Món B kèm hệ số cũ thì máy chủ HỎI LẠI cho B, không ghi gì vào B")
def _doi_mon_sau_khi_hoi():
	d = _Dong(idx=3, name="R3", item_code="", description="Phí dịch vụ (Lần)", uom="Nos", ten_hang_ncc="Phí dịch vụ")
	gan, ghi, _ = _nap_gan(d, la_kho=1)
	la("hỏi cho Món A", gan("HDM-1", 3, "DVTI00014").get("can_he_so"), 1)
	kq = gan("HDM-1", 3, "NVLT00141", he_so=1, he_so_cho="DVTI00014")
	la("gắn Món B kèm hệ số của A: hỏi lại cho B", (kq.get("can_he_so"), kq.get("item_code")), (1, "NVLT00141"))
	la("không ghi gì vào Món B, dòng vẫn trống", (ghi["khai"], ghi["luu"], d.item_code), ([], 0, ""))
	kq = gan("HDM-1", 3, "NVLT00141", he_so=1)
	la("gửi hệ số không kèm Món đã hỏi: cũng hỏi lại", (kq.get("can_he_so"), ghi["khai"]), (1, []))


@ca("Codex #358 P2: máy đoán Món X theo ghi nhớ, người chọn Món Y thì ghi nhớ đổi sang Y")
def _sua_ghi_nho():
	may = {"ten": "Phí dịch vụ", "dvt": "Lần", "goi_y_mon": "DVTI00014", "goi_y_dvt_kho": "Set"}
	d = _Dong(idx=3, name="R3", item_code="", description=mo_ta_dong(may), uom="Lần", ten_hang_ncc="Phí dịch vụ")
	gan, ghi, _ = _nap_gan(d, quy_doi_co={"Lần": 1.0}, map_co={"name": "76jk41445u", "item_code": "DVTI00014"})
	gan("HDM-1", 3, "DVBH00001")
	la("ghi nhớ trỏ sang Món người chọn", ghi["map"], [("MInvoice NCC Map", "76jk41445u", "item_code", "DVBH00001")])
	# Hoá đơn CÓ ghi đơn vị thì cửa này không được đụng ô đơn vị của ánh xạ:
	# ô đó là lựa chọn quy cách của người quản lý ánh xạ (Codex #358 vòng 20).
	la("không đụng đơn vị của ánh xạ", ghi["uom_map"], [])
	# Người chọn đúng Món máy đoán thì không đụng ghi nhớ.
	d2 = _Dong(idx=3, name="R3", item_code="", description=mo_ta_dong(may), uom="Lần", ten_hang_ncc="Phí dịch vụ")
	gan2, ghi2, _ = _nap_gan(d2, quy_doi_co={"Lần": 1.0}, map_co={"name": "76jk41445u", "item_code": "DVTI00014"})
	gan2("HDM-1", 3, "DVTI00014", he_so=1, he_so_cho="DVTI00014")
	la("chọn đúng lời đoán: giữ nguyên ghi nhớ", ghi2["map"], [])
	# Codex #358 vòng 9: người sửa ô mô tả mất dấu lời đoán, ô riêng vẫn giữ.
	d4 = _Dong(idx=3, name="R3", item_code="", description="Phí dịch vụ (Lần)", uom="Lần",
		ten_hang_ncc="Phí dịch vụ", vgb_mon_may_doan="DVTI00014")
	gan4, ghi4, _ = _nap_gan(d4, quy_doi_co={"Lần": 1.0}, map_co={"name": "76jk41445u", "item_code": "DVTI00014"})
	gan4("HDM-1", 3, "DVBH00001")
	la("đọc lời đoán từ ô riêng nên vẫn sửa ghi nhớ", ghi4["map"],
		[("MInvoice NCC Map", "76jk41445u", "item_code", "DVBH00001")])
	# Ghi nhớ trỏ Món khác (không phải nguồn của lời đoán) thì không tự đè.
	d3 = _Dong(idx=3, name="R3", item_code="", description=mo_ta_dong(may), uom="Lần", ten_hang_ncc="Phí dịch vụ")
	gan3, ghi3, _ = _nap_gan(d3, quy_doi_co={"Lần": 1.0}, map_co={"name": "76jk41445u", "item_code": "NVLT9"})
	gan3("HDM-1", 3, "DVBH00001")
	la("ghi nhớ không phải nguồn lời đoán: không đè", ghi3["map"], [])


@ca("Codex #358 P1: dòng máy đoán mà người chưa chốt thì KHÔNG ghi sổ được, ở mọi đường ghi sổ")
def _chan_ghi_so_may_doan():
	may = {"ten": "Phí dịch vụ", "dvt": "Lần", "goi_y_mon": "DVTI00014", "goi_y_dvt_kho": "Set"}
	ds = [
		{"idx": 1, "item_code": "NVLT1", "description": "Bắp (Kg)"},
		{"idx": 2, "item_code": "", "description": mo_ta_dong(may), "vgb_mon_may_doan": "DVTI00014"},
		{"idx": 3, "item_code": "", "description": "Phí ship (Lần)"},
	]
	la("chỉ dòng mang lời đoán mà còn trống mã", dvt_mua.dong_may_doan_chua_chot(ds), [(2, "DVTI00014")])
	# Codex #358 vòng 9: người sửa ô mô tả là mất dấu lời đoán, nhưng ô riêng
	# vẫn giữ nên hàng rào ghi sổ không lọt.
	ds[1]["description"] = "Phí dịch vụ"
	ds[1]["vgb_mon_may_doan"] = "DVTI00014"
	la("sửa mô tả vẫn chặn vì còn ô riêng", dvt_mua.dong_may_doan_chua_chot(ds), [(2, "DVTI00014")])
	ds[1]["description"] = mo_ta_dong(may)
	# Codex #358 vòng 10: gõ thẳng mã vào ô Mã hàng trên lưới Desk KHÔNG
	# phải là đã chốt, vì hệ số quy đổi lúc đó vẫn là 1.
	ds[1]["item_code"] = "DVTI00014"
	la("gõ tay mã mà dấu còn thì vẫn chặn", dvt_mua.dong_may_doan_chua_chot(ds), [(2, "DVTI00014")])
	# Hai cửa chốt Món (gắn Món, sửa theo hoá đơn gốc) xoá dấu thì mới hết chặn.
	ds[1]["vgb_mon_may_doan"] = ""
	la("chốt qua đúng cửa thì hết chặn", dvt_mua.dong_may_doan_chua_chot(ds), [])
	dung("cửa gắn Món xoá dấu", 'd.vgb_mon_may_doan = ""' in MA_DCM)
	# Codex #358 vòng 11: người gõ thẳng mã vào lưới Desk thì cửa chốt vẫn
	# phải nhận dòng đó, không thì hàng rào chặn mà không có đường đi tiếp.
	d = _Dong(idx=3, name="R3", item_code="DVTI00014", description="Phí dịch vụ (Lần)", uom="Lần",
		ten_hang_ncc="Phí dịch vụ", vgb_mon_may_doan="DVTI00014")
	gan, ghi, _ = _nap_gan(d, quy_doi_co={"Lần": 1.0})
	kq = gan("HDM-1", 3, "DVTI00014")
	la("nhận dòng đã có mã mà còn dấu, và xoá dấu", (kq.get("item_code"), d.vgb_mon_may_doan), ("DVTI00014", ""))
	# Codex #358 vòng 13: đổi sang Món khác Món đang mang thì ghi nhớ theo người.
	d5 = _Dong(idx=3, name="R3", item_code="DVTI00014", description="Phí dịch vụ (Lần)", uom="Lần",
		ten_hang_ncc="Phí dịch vụ", vgb_mon_may_doan="DVTI00014")
	gan5, ghi5, _ = _nap_gan(d5, quy_doi_co={"Lần": 1.0}, map_co={"name": "76jk41445u", "item_code": "NVLT9"})
	gan5("HDM-1", 3, "DVBH00001")
	la("ghi nhớ theo Món người chốt", ghi5["map"],
		[("MInvoice NCC Map", "76jk41445u", "item_code", "DVBH00001")])
	# Cột trong bảng phải được dựng cùng lúc khai ô, không thì "Unknown column".
	ma_tt = (GOC / "truong_tu_them.py").read_text()
	dung("khai ô xong dựng luôn cột", "frappe.db.updatedb(dt)" in ma_tt)
	# Codex #358: dựng cột hỏng mà vẫn báo xong là site lên bản mới với bảng
	# hỏng, mọi lần lưu doctype đó nổ. Phải để Migrate đỏ ngay.
	# Chạy THẬT nhánh soát cột với frappe giả: có cột thì im, thiếu cột thì ném.
	ham_tt = [n for n in ast.parse(ma_tt).body if isinstance(n, ast.FunctionDef) and n.name == "_dung_nhom"]
	class LoiCot(Exception):
		pass
	def _lam(co_cot, no_soat=0, la_single=0, co_bang=1, no_bang=0, no_dt=0):
		def nem(m, *a, **k):
			raise LoiCot(m)

		def has_column(dt, o):
			if no_soat:
				raise RuntimeError("mất kết nối")
			return co_cot

		def _bang(dt):
			if no_bang:
				raise RuntimeError("mất kết nối")
			return bool(co_bang)

		def _doc_dt(dt, n, o=None):
			if no_dt:
				raise RuntimeError("mất kết nối")
			return 1 if la_single else 0
		env = dict(cint=int, frappe=SimpleNamespace(
			throw=nem, log_error=lambda *a, **k: None, get_traceback=lambda: "",
			db=SimpleNamespace(updatedb=lambda dt: None, has_column=has_column,
				table_exists=_bang, get_value=_doc_dt)))
		import sys as _s
		_s.modules.setdefault("frappe.custom.doctype.custom_field.custom_field",
			SimpleNamespace(create_custom_fields=lambda *a, **k: None))
		exec(compile(ast.Module(body=ham_tt, type_ignores=[]), "truong_tu_them.py", "exec"), env)
		import importlib
		env["KHONG_CO_COT"] = importlib.import_module("vagabond.truong_tu_them").KHONG_CO_COT
		return env["_dung_nhom"]({"Purchase Invoice Item": [
			{"fieldname": "vgb_dvt_ncc", "fieldtype": "Data"},
			# Ô chia màn hình không có cột, soát cột không được báo thiếu oan.
			{"fieldname": "sec_thu", "fieldtype": "Section Break"},
			# Ô bảng con cũng không có cột ở bảng cha (bench 22/09: vgb_thanh_toan_nhieu).
			{"fieldname": "bang_con_thu", "fieldtype": "Table", "options": "X"},
		]}, "thu")
	_lam(True)
	try:
		_lam(False)
		dung("thiếu cột thì Migrate dừng", False)
	except LoiCot as e:
		dung("lời dừng nói rõ ô nào, bảng nào", "vgb_dvt_ncc" in str(e) and "Purchase Invoice Item" in str(e))
		dung("không báo oan ô chia màn hình", "sec_thu" not in str(e))
		dung("không báo oan ô bảng con", "bang_con_thu" not in str(e))
	# Soát không xong (mất kết nối) cũng phải dừng, không được coi là đã có cột.
	try:
		_lam(True, no_soat=1)
		dung("soát hỏng thì Migrate cũng dừng", False)
	except LoiCot:
		pass
	# DocType kiểu Single cất giá trị ở bảng Singles, không có cột: không soát.
	_lam(False, la_single=1)
	# Bench CI 22/09/2026: doctype tự tạo trên Desk không có trên site mới
	# dựng. Không có bảng thì không có gì để soát, không được chặn Migrate.
	_lam(False, co_bang=0)
	# Codex #358 vòng 19: hỏi không ra khác với trả lời là không. Hai phép đọc
	# hồ sơ nổ thì phải DỪNG, không được im lặng bỏ soát.
	for cach in ("no_bang", "no_dt"):
		try:
			_lam(True, **{cach: 1})
			dung("hỏi không ra (%s) thì Migrate cũng dừng" % cach, False)
		except LoiCot as e:
			dung("lời dừng nói rõ vì sao (%s)" % cach, "không soát được cột" in str(e))
	pi_js = (GOC / "public" / "js" / "purchase_invoice.js").read_text()
	dung("màn Desk liệt kê cả dòng còn dấu",
		"var choChot = function (d) { return !(d.item_code || '').trim() || (d.vgb_mon_may_doan || '').trim(); };" in pi_js)
	# Codex #358 vòng 12: màn app đọc dấu từ so_sanh, nên so_sanh phải trả ô đó.
	than_ss = MA_DCM.split("def _doc_so_sanh(")[1].split("\ndef ")[0]
	dung("so_sanh trả dấu máy đoán cho từng dòng", '"vgb_mon_may_doan": str(r.get("vgb_mon_may_doan")' in than_ss)
	dung("nút chỉ hiện khi còn dòng chờ chốt",
		"!(d.item_code || '').trim() || (d.vgb_mon_may_doan || '').trim(); }) &&" in pi_js)
	ma_sua = (GOC / "sua_ma_hoa_don.py").read_text()
	dung("cửa sửa theo hoá đơn gốc cũng xoá dấu", "d.vgb_mon_may_doan = ''" in ma_sua)
	# Gác ở before_submit nên mọi đường ghi sổ (Desk, app, ghi_so_thang) đều đi qua.
	from vagabond import hooks
	la("gác đứng đầu before_submit của Hoá đơn mua",
		hooks.doc_events["Purchase Invoice"]["before_submit"][0], "vagabond.doi_chieu_mua.chan_ghi_so_may_doan")
	ham = _ham(MA_DCM, "chan_ghi_so_may_doan")
	class Loi(Exception):
		pass
	def nem_loi(m):
		raise Loi(m)
	env = dict(frappe=SimpleNamespace(throw=nem_loi), dvt_mua=dvt_mua)
	exec(compile(ast.Module(body=ham, type_ignores=[]), "doi_chieu_mua.py", "exec"), env)
	class _D(dict):
		def get(self, k, m=None):
			return dict.get(self, k, m)
	ds[1]["item_code"] = ""
	doc = SimpleNamespace(items=[_D(x) for x in ds])
	try:
		env["chan_ghi_so_may_doan"](doc, "before_submit")
		dung("phải chặn", False)
	except Loi as e:
		dung("lời chặn nói rõ dòng và Món máy đoán", "Dòng 2" in str(e) and "DVTI00014" in str(e))
	doc = SimpleNamespace(items=[_D(ds[0]), _D(ds[2])])
	env["chan_ghi_so_may_doan"](doc, "before_submit")


@ca("#358 gợi ý Món: lời đoán của máy đứng đầu danh sách")
def _goi_y_dau():
	than = MA_DCM.split("def goi_y_mon(")[1].split("\n@frappe")[0]
	i0 = than.find("mon_may_doan(")
	i1 = than.find("_phieu_ung_vien(doc)")
	dung("đọc lời đoán trên dòng trước phiếu nhập", 0 < i0 < i1)
	# Codex #358 vòng 10: gợi ý cũng đọc ô riêng trước, không chỉ mô tả.
	i2 = than.find('d.get("vgb_mon_may_doan")')
	dung("gợi ý đọc ô riêng trước phiếu nhập", 0 < i2 < i1)
	dung("ưu tiên 0", '"uu_tien": 0' in than)


@ca("Codex #358 vòng 19 thuần: cửa nguồn đóng thì không được mời người sang đó")
def _cua_nguon():
	from vagabond.sua_ma_hoa_don import cua_nguon_mo
	from vagabond.dvt_mua import cach_go_thieu_dvt as go
	g = {"chi_tiet": []}
	la("tờ nháp có nguồn: mở", cua_nguon_mo(0, 0, g), True)
	la("tờ TRẢ HÀNG: đóng", cua_nguon_mo(0, 1, g), False)
	la("tờ đã ghi sổ: đóng", cua_nguon_mo(1, 0, g), False)
	la("tờ mất liên kết nguồn: đóng", cua_nguon_mo(0, 0, None), False)
	la("docstatus rác coi như nháp", cua_nguon_mo("x", 0, g), True)
	# Ba đường gỡ khi hoá đơn gốc không ghi đơn vị cho dòng hàng kho.
	la("còn cửa nguồn thì sang đó", go(True, "", None), "nguon")
	la("cửa nguồn đóng thì hỏi người", go(False, "", None), "hoi")
	la("người đã khai đơn vị và hệ số thì dùng luôn", go(False, "Thùng", 24), "khai")
	la("khai được ưu tiên cả khi còn cửa nguồn", go(True, "Thùng", 24), "khai")
	la("gõ đơn vị mà quên hệ số thì vẫn hỏi", go(False, "Thùng", 0), "hoi")
	la("gõ hệ số mà quên đơn vị thì vẫn hỏi", go(False, "  ", 24), "hoi")
	la("hệ số vô hạn không nhận", go(False, "Thùng", "inf"), "hoi")
	la("hệ số chữ không nhận", go(False, "Thùng", "abc"), "hoi")


@ca("Codex #358 vòng 19: tờ trả hàng không bị chỉ sang cửa đóng, người khai đơn vị là gắn được")
def _tra_hang_van_go_duoc():
	d = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan, ghi, _ = _nap_gan(d, la_kho=1, cua_nguon=0)
	kq = gan("HDM-TRA", 1, "NVLT00141")
	la("KHÔNG mời sang cửa nguồn", kq.get("can_nguon"), None)
	la("hỏi đơn vị ngay tại chỗ", (kq.get("can_dvt"), kq.get("dvt_kho")), (1, "Set"))
	dung("nói rõ tờ này không đi cửa nguồn được", "không đi được cửa sửa theo hoá đơn gốc" in kq.get("loi_nhan", ""))
	la("chưa lưu gì", (ghi["luu"], ghi["khai"], d.item_code), (0, [], ""))
	# Người gõ "Thùng" và 1 Thùng = 24 Set.
	kq = gan("HDM-TRA", 1, "NVLT00141", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùng")
	la("ghi quy đổi vào Món", ghi["khai"], [("NVLT00141", "Thùng", 24.0)])
	la("dòng mang đúng đơn vị người khai", (d.item_code, d.uom, d.conversion_factor), ("NVLT00141", "Thùng", 24.0))
	la("KHÔNG tự lập đơn vị mới trong danh mục", ghi["uom_moi"], [])
	# Codex #358 vòng 20: đơn vị người chốt phải vào ánh xạ, không thì tờ sau
	# vẫn trống đơn vị và người phải khai lại y hệt.
	la("ghi nhớ mang luôn đơn vị vừa chốt", ghi["uom_map"], [])


@ca("Codex #358 vòng 19: đơn vị khai kèm phải đúng Món đã hỏi, không thì hỏi lại và không ghi gì")
def _dvt_khai_lech_mon():
	d = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan, ghi, _ = _nap_gan(d, la_kho=1, cua_nguon=0)
	la("hỏi cho Món A", gan("HDM-TRA", 1, "NVLT00141").get("can_dvt"), 1)
	kq = gan("HDM-TRA", 1, "NVLT00999", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùng")
	la("khai của Món A không dùng cho Món B", kq.get("can_dvt"), 1)
	la("không ghi gì vào Món B", (ghi["khai"], ghi["luu"], d.item_code), ([], 0, ""))
	kq = gan("HDM-TRA", 1, "NVLT00141", he_so=24, dvt_khai="Thùng")
	la("gửi đơn vị không nói cho Món nào: hỏi lại", (kq.get("can_dvt"), ghi["khai"]), (1, []))
	# Còn cửa nguồn thì vẫn ưu tiên cửa nguồn, không đổi hành vi cũ.
	d2 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan2, ghi2, _ = _nap_gan(d2, la_kho=1, cua_nguon=1)
	la("tờ thường vẫn sang cửa nguồn", gan2("HDM-1", 1, "NVLT00141").get("can_nguon"), 1)


@ca("Codex #358 vòng 19: một nguồn duy nhất cho phép mở cửa nguồn, không chép lại")
def _mot_nguon_cua():
	than = MA_DCM.split("def _cua_nguon_mo(")[1].split("\ndef ")[0]
	dung("doi_chieu_mua hỏi sua_ma_hoa_don", "sua_ma_hoa_don.sua_theo_nguon_duoc" in than)
	gan = MA_DCM.split("def gan_ma_hang(")[1].split("\ndef ")[0]
	dung("gắn Món không tự đọc is_return", "is_return" not in gan)
	ma_sm = (GOC / "sua_ma_hoa_don.py").read_text()
	lc = ma_sm.split("def lua_chon(")[1].split("\ndef ")[0]
	dung("lua_chon dùng đúng phép chung", "cua_nguon_mo(" in lc)
	dung("lua_chon hỏi cả is_return qua phép chung",
		"cua_nguon_mo(doc.docstatus, doc.get('is_return'), g)" in lc)


@ca("Codex #358 vòng 20: không tự lập đơn vị mới, và đơn vị người chốt được ghi nhớ cùng Món")
def _dvt_phai_co_trong_danh_muc():
	# Gõ nhầm "Thùngg": không có trong danh mục thì DỪNG, không lập đơn vị rác.
	d = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan, ghi, Loi = _nap_gan(d, la_kho=1, cua_nguon=0)
	kq = gan("HDM-TRA", 1, "NVLT00141")
	la("màn hình nhận cả danh mục để chọn", kq.get("dvt_ds"), ["Thùng", "Lần", "BOX", "Kg"])
	try:
		gan("HDM-TRA", 1, "NVLT00141", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùngg")
		dung("đơn vị lạ thì phải dừng", False)
	except Loi as e:
		dung("nói rõ nhờ kế toán thêm vào danh mục", "danh mục Đơn vị tính" in str(e))
	la("không lập đơn vị nào, không ghi quy đổi, chưa lưu", (ghi["uom_moi"], ghi["khai"], ghi["luu"]), ([], [], 0))
	# Đơn vị có thật thì gắn được, và ánh xạ NCC nhớ luôn đơn vị đó.
	d2 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan2, ghi2, _ = _nap_gan(d2, la_kho=1, cua_nguon=0,
		map_co={"name": "76jk41445u", "item_code": "NVLT00141"})
	gan2("HDM-TRA", 1, "NVLT00141", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùng")
	la("v1356 gắn xong thì xếp lượt nối các tờ khác đúng một lần; lần bị hỏi lại thì không", (len(ghi2.get("xep", [])), ghi.get("xep")), (1, None))
	la("ghi quy đổi vào Món", ghi2["khai"], [("NVLT00141", "Thùng", 24.0)])
	la("ánh xạ NCC nhớ luôn đơn vị vừa chốt", ghi2["uom_map"], [("76jk41445u", "Thùng")])
	# Nhà cung cấp này chưa có ánh xạ nào: đường LẬP MỚI cũng phải nhớ đơn vị.
	d4 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan4, ghi4, _ = _nap_gan(d4, la_kho=1, cua_nguon=0, map_co={"name": "", "item_code": ""})
	gan4("HDM-TRA", 1, "NVLT00141", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùng")
	la("ánh xạ mới lập cũng mang đơn vị", ghi4["uom_map"], [("MAP-MOI", "Thùng")])
	# Codex #358 vòng 21: ghi nhớ hỏng thì phải DỪNG, không được báo xong nửa
	# vời rồi để tờ sau kế toán khai lại đúng câu đó.
	d5 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan5, ghi5, Loi5 = _nap_gan(d5, la_kho=1, cua_nguon=0, no_uom_map=1,
		map_co={"name": "76jk41445u", "item_code": "NVLT00141"})
	try:
		gan5("HDM-TRA", 1, "NVLT00141", he_so=24, he_so_cho="NVLT00141", dvt_khai="Thùng")
		dung("ghi nhớ hỏng thì phải dừng", False)
	except Loi5 as e:
		dung("nói rõ cả lượt được hoàn lại", "hoàn lại" in str(e))
	la("không chốt sổ lượt hỏng", ghi5["commit"], 0)
	# Codex #358 vòng 22: đọc danh mục không ra thì nói thẳng, không trả danh
	# mục rỗng rồi để màn hình đổ oan cho kế toán là chưa khai đơn vị nào.
	d6 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan6, ghi6, Loi6 = _nap_gan(d6, la_kho=1, cua_nguon=0, no_danh_muc=1)
	try:
		gan6("HDM-TRA", 1, "NVLT00141")
		dung("đọc danh mục không ra thì phải dừng", False)
	except Loi6 as e:
		dung("nói rõ chưa đọc được danh mục", "Chưa đọc được danh mục" in str(e))
	# Dòng hoá đơn CÓ ghi đơn vị thì không đụng ô đơn vị của ánh xạ.
	d3 = _Dong(idx=1, name="R1", item_code="", description="Hạt dẻ (BOX)", uom="Nos", ten_hang_ncc="Hạt dẻ")
	gan3, ghi3, _ = _nap_gan(d3, la_kho=1,
		map_co={"name": "76jk41445u", "item_code": "NVLT00141"})
	gan3("HDM-1", 1, "NVLT00141", he_so=1000, he_so_cho="NVLT00141")
	la("đường cũ: ghi quy đổi như trước", ghi3["khai"], [("NVLT00141", "BOX", 1000.0)])
	la("đường cũ: không đụng đơn vị của ánh xạ", ghi3["uom_map"], [])
	# Một nguồn duy nhất cho phép kiểm danh mục.
	dung("cửa khai đơn vị dùng chung phép kiểm", MA_DCM.count("def _kiem_dvt_danh_muc(") == 1
		and MA_DCM.count("_kiem_dvt_danh_muc(") == 4)
	dung("không còn chỗ nào tự lập UOM", '"doctype": "UOM"' not in MA_DCM)
	# DÒ CHUỖI, không phải kiểm thử (điều 16). Dùng ở đây vì dây nối nằm trong
	# `scrDcmXem` - một màn dựng cả trang, bộ giả lập node không dựng nổi. Hành
	# vi của hộp chọn thì có ca chạy thật trong hanh_vi/go_tay_358.js.
	app_js = (GOC / "public" / "js" / "bep" / "18-doi-chieu-may-in.js").read_text()
	dung("nút gắn mã mang theo Món kế toán đã gõ",
		"data-mahien=\"' + h(String(r.item_code || ''))" in app_js)
	dung("bấm nút thì đưa Món đó vào hộp chọn",
		"dcmGanMaHang(name, g.getAttribute('data-dcmgan'), g.getAttribute('data-mahien'))" in app_js)
	# Codex #358 vòng 23: màn đối chiếu cũng phải đọc Ô RIÊNG. Ca thật: tên
	# hàng "Hạt dẻ (500g)" mà hoá đơn không ghi đơn vị thì dò mô tả ra "500g",
	# rồi nút Khai đơn vị ghi vĩnh viễn quy đổi "500g" bịa vào Món.
	la("tên hàng có ngoặc, nguồn không ghi đơn vị: không được ra 500g",
		dvt_mua.dvt_ncc_cua_dong("Hạt dẻ (500g)", None, "Hạt dẻ (500g)", dvt_mua.KHONG_GHI), "")
	la("nguồn có ghi đơn vị thì vẫn ra đúng đơn vị đó",
		dvt_mua.dvt_ncc_cua_dong("Hạt dẻ (500g) (BAO)", None, "Hạt dẻ (500g)", "BAO"), "BAO")
	than_ss = MA_DCM.split("def _doc_so_sanh(")[1].split("\ndef ")[0]
	dung("màn đối chiếu đọc ô riêng chứ không dò lại mô tả",
		'r.get("vgb_dvt_ncc")' in than_ss and "dvt_tren_hoa_don(r.get" not in than_ss)
	than_hd = MA_DCM.split("def _dong_hd(")[1].split("\ndef ")[0]
	dung("phép đọc dòng lấy đủ ô riêng", '"vgb_dvt_ncc"' in than_hd and '"ten_hang_ncc"' in than_hd)


@ca("v1221: đơn vị trên hoá đơn viết dấu tách rời vẫn là đơn vị đã khai trong Món")
def _dau_tach_roi():
	import unicodedata
	for ten in ("Túi", "Gói", "Hộp", "Thùng", "Lốc", "Cuộn", "Bịch", "Kiện"):
		roi = unicodedata.normalize("NFD", ten)
		dung("chuỗi thử thật sự khác nhau: " + ten, roi != ten)
		la("so được: " + ten, dvt_mua.cung_don_vi(roi, ten), True)
		la("so được chữ hoa: " + ten, dvt_mua.cung_don_vi(roi.upper(), ten), True)
		la("gợi ý như chữ thường: " + ten, dvt_mua.goi_y_don_vi(roi), dvt_mua.goi_y_don_vi(ten))
	la("khác đơn vị vẫn khác", dvt_mua.cung_don_vi(unicodedata.normalize("NFD", "Túi"), "Gói"), False)
