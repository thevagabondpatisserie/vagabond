"""v1013 thông tin mua bao bì, lời dặn nhà cung cấp, vướng lúc nhận hàng, tổng kết mùa.

Anh Việt duyệt 24/12/2026: mùa nào Kho cũng phải tách tay hộp với đế mà Thu mua không biết
để dặn. Tên, số trong ca đều là giả. Chỗ dễ sai: câu hệ thống tự điền năm ngoái đè lên ô vừa
đổi trên mã; mã mùa sau chép nhầm mã mùa sau nữa; hộp Tết về giữa mùa Noel bị tính cho Noel.
"""

import json
import os
import subprocess
import unittest.mock as um

# Nhập trước danh_muc: tệp này đặt sẵn bản giả của frappe.model.naming.
from vagabond.khung.kiem_thu import thu_ma_trung_992  # noqa: F401,E402
from vagabond import bao_bi as bb
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la

RIENG, LONG = bb.CAU_DONG[bb.THUNG_RIENG], bb.CAU_DONG[bb.LONG_BO]


@ca("v1013 mã mùa mới: đoán phần theo tên, tìm đúng mã mùa gần nhất trước đó, đổi năm của bộ")
def _mua_truoc():
	la("phần", [bb.phan_tu_ten(t) for t in ("Hộp con Tết 2027", "Đế hộp con Tết 2027", "Hộp lớn", "Túi giấy", "Tem dán", "Hộp bánh kem", "Đen", "")],
		["Hộp con", "Đế, khay", "Hộp lớn", "Túi", "Thiệp, tem", "", "", ""])
	ds = [{"name": m, "item_name": t} for m, t in (("A25", "Hộp con Tết 2025"), ("A26", "Hộp con  tết 2026"), ("A28", "Hộp con Tết 2028"),
		("B26", "Hộp lớn Tết 2026"), ("K", "Hộp con Tết"))]
	la("mùa gần nhất, không lấy mùa sau", bb.ma_mua_truoc("Hộp con Tết 2027", ds)["name"], "A26")
	la("không có mùa trước", (bb.ma_mua_truoc("Hộp con Tết 2025", ds), bb.ma_mua_truoc("Hộp con Tết", ds), bb.ma_mua_truoc("Khay Tết 2027", ds)), (None, None, None))
	la("bộ đổi năm", (bb.doi_nam("Hộp Tết 2026", "Hộp con Tết 2027"), bb.doi_nam("Bộ thường", "Hộp con Tết 2027"), bb.doi_nam("", "x")), ("Hộp Tết 2027", "Bộ thường", ""))


@ca("v1013 thông tin mua gửi lên: khoá không gửi thì không đụng, gửi rỗng là xoá, giá trị lạ bị chặn")
def _khai():
	bp = {"Bếp Giả - TV"}
	o, loi = bb.doc_khai(json.dumps({"phan": "Túi", "so": "2", "ngay": 25, "giu": "Bếp Giả - TV", "it_nhat": ""}), bp)
	la("đọc", (o, loi), ({bb.O_PHAN: "Túi", bb.O_SO: 2.0, "lead_time_days": 25, bb.O_GIU: "Bếp Giả - TV", bb.O_IT: 0}, ""))
	la("rỗng là xoá", bb.doc_khai({"phan": "", "giu": "", "ngay": 0}, bp)[0], {bb.O_PHAN: "", bb.O_GIU: "", "lead_time_days": 0})
	for v in ({"phan": "Nắp"}, {"dong": "Bao tải"}, {"giu": "Bộ phận lạ"}, {"so": -1}, {"so": "x"}, {"so": "nan"}, {"it_nhat": "inf"}, {"ngay": 2.5}, {"ngay": 400}, "[1]", "{hỏng"):
		o, loi = bb.doc_khai(v, bp)
		dung("chặn %s" % (v,), o is None and loi)


@ca("v1013 xoá hết thông tin mua rồi lưu: mở lại vẫn trống, không chép mùa trước đè lên")
def _xoa_het():
	from vagabond import danh_muc
	trong = {"phan": "", "bo": "", "so": 0, "giu": "", "dong": "", "ngay": 0, "it_nhat": 0, "banh": ""}
	mua_truoc = dict(trong, phan="Hộp con", bo="Bộ Giả 2027", giu="P", ngay=25, tu="Hộp con Tết 2026")
	kho = _D(name="A27", item_name="Hộp con Tết 2027", item_group=bb.NHOM, stock_uom="Cái")
	vet = []

	def ghi(dt, ma, goi):
		kho.update(goi)
		goi["modified"] = "x"  # ERPNext thật cũng thêm khoá vào gói truyền vào
	db = um.Mock(get_value=lambda dt, ma, o, as_dict=False: _D({k: kho.get(k) for k in o}) if as_dict else kho.get(o), set_value=ghi)
	with um.patch.object(danh_muc, "_kiem_quyen", lambda: None), um.patch.object(danh_muc, "_duoc_tao", lambda: True), \
			um.patch.object(bb, "_ma_bo_phan", lambda: {"P"}), um.patch.object(bb, "_doc_ma", lambda ds: {"A27": kho}), \
			um.patch.object(bb, "goi_y", lambda *a: dict(mua_truoc)), um.patch.object(bb, "cai_dat", dict), um.patch.object(bb.frappe, "db", db), \
			um.patch.object(bb.frappe, "get_doc", lambda *a: um.Mock(add_comment=lambda l, c: vet.append(c)), create=True):
		def mo():
			r = bb.xem("A27")
			return r["v"], r["tu"]
		la("chưa khai thì gợi ý", mo(), ({k: v for k, v in mua_truoc.items() if k != "tu"}, "Hộp con Tết 2026"))
		bb.luu("A27", "{}")
		la("không gửi ô nào thì chưa tính là đã khai", mo()[1], "Hộp con Tết 2026")
		bb.luu("A27", json.dumps(trong))
		la("lưu trống ngay lần đầu", (mo(), vet), ((trong, ""), []))
		bb.luu("A27", json.dumps(dict(trong, phan="Túi", ngay=9)))
		bb.luu("A27", json.dumps(trong))
		la("khai rồi xoá hết", (mo(), len(vet)), ((trong, ""), 2))
		la("mở mã mới", (bb.khai_cho_ma_moi(trong)[bb.O_DA_KHAI], bb.khai_cho_ma_moi(None)), (1, {}))


@ca("v1013 lời dặn điền sẵn: câu Thu mua tự viết thắng, câu tự điền năm ngoái nhường ô trên mã, Kho từng báo phải tách thì dặn thùng riêng")
def _dan():
	la("tự viết", bb.chon_dan(bb.LONG_BO, "Để hộp nằm ngang", True), "Để hộp nằm ngang")
	la("đổi ô trên mã", bb.chon_dan(bb.LONG_BO, RIENG, True), LONG)
	la("chưa khai, từng phải tách", bb.chon_dan("", "", True), RIENG)
	la("chưa khai, xoá ô rồi", bb.chon_dan("", LONG, False), "")
	la("theo nhà cung cấp và mã", bb.doc_dan([{"ma": "A", "dan": " x  y ", "giao": "P"}, {"ma": "A", "ncc": "N2"}, {"ma": "B", "ncc": "N2", "dan": ""}], {"P"}, "N1"),
		({("N1", "A"): ("x y", "P"), ("N2", "B"): ("", "")}, ""))
	dung("bộ phận lạ bị chặn", bb.doc_dan([{"ma": "A", "dan": "", "giao": "Q"}], {"P"})[1])


@ca("v1013 vướng Kho báo: chỉ nhận loại có trong danh sách, có chữ mà chưa chọn là Khác; gom theo nhà cung cấp, nhiều lần đứng trước")
def _vuong():
	la("đọc", bb.doc_vuong("Thiếu;Móp, hư;Thiếu", " 2  bao "), ("Móp, hư; Thiếu", "2 bao", ""))
	la("chỉ có chữ", bb.doc_vuong(None, "về trễ"), ("Khác", "về trễ", ""))
	la("không có gì", bb.doc_vuong("", None), ("", "", ""))
	dung("loại lạ", bb.doc_vuong("Lạ", "")[2])
	p = [{"supplier": "N", "posting_date": d, bb.O_VUONG: v, bb.O_VUONG_GHI: g} for d, v, g in (("2026-12-20", "Thiếu", ""),
		("2026-12-10", "Thiếu; Móp, hư", "bao rách"), ("2026-12-01", "Móp, hư", "cũ"), ("2026-11-01", "Móp, hư", ""))]
	la("gom", [(x["loai"], x["lan"], x["ngay"], x["ghi"]) for x in bb.gom_vuong(p)["N"]],
		[("Móp, hư", 3, "2026-12-10", "bao rách"), ("Thiếu", 2, "2026-12-20", "bao rách")])


@ca("v1013 mùa: Giáng sinh là Noel, Tết Trung thu là Trung thu, hộp Tết về giữa mùa Noel không tính cho Noel")
def _mua():
	la("đọc mùa", [bb.mua_cua(t, n) for t, n in (("Hộp Giáng sinh 2026", None), ("Noel", 2026), ("Hộp Tết Trung thu 2026", None), ("Hộp tết 2027", 2026), ("Hộp tết", None), ("Hộp bánh 2026", None), ("Bún tettnang 2026", None))],
		[("noel", 2026), ("noel", 2026), ("trung_thu", 2026), ("tet", 2027), None, None, None])
	noel = ("noel", 2026)
	la("phiếu", [bb.thuoc_mua(t, noel, tm) for t, tm in ((["Hộp Noel 2026"], 0), (["Hộp Tết 2027"], 1), (["Hộp Tết 2027", "Túi Noel 2026"], 0), ([], 1), (["Hộp thường"], 0))],
		[True, False, True, True, False])


@ca("v1013 tổng kết: phải tách bao bì là đã nhớ, hàng khác và hàng dư là phải chốt; trễ lấy lần giao lâu nhất")
def _tong_ket():
	g = bb.gom_lich_giao([{"ma": "A", "dat_ngay": "2026-11-01", "hen": "2026-11-19", "ve": "2026-11-26"},
		{"ma": "A", "dat_ngay": "2026-11-01", "hen": "2026-11-10", "ve": "2026-11-05"}, {"ma": "B", "dat_ngay": "2026-11-01", "hen": None, "ve": "2026-11-05"},
		{"ma": "C", "dat_ngay": "2026-11-01", "hen": "2026-11-02", "ve": None}])
	la("lịch giao", g, {"A": {"dat": 18, "can": 25, "tre": 7}, "B": {"dat": 4, "can": 4, "tre": 0}})
	d = bb.dong_tong_ket([{"ncc": "N", "loai": bb.PHAI_TACH, "lan": 3, "ghi": "", "bao_bi": True}, {"ncc": "N", "loai": bb.PHAI_TACH, "lan": 1, "ghi": "bột", "bao_bi": False}],
		[dict(g["A"], ten="Túi"), dict(g["B"], ten="Tem")], [{"ten": "hộp con", "dvt": "Cái", "nhan": 2000, "con": 1320}, {"ten": "đế", "dvt": "Cái", "nhan": 10, "con": 0}])
	la("dòng", [(x["tua"], x["phu"], x["xong"]) for x in d], [("N: đóng chung, phải tách", "Kho báo 3 lần", 1), ("N: đóng chung, phải tách", "Kho báo 1 lần. bột", 0),
		("Túi về trễ 7 ngày", "Đặt trước 18 ngày, thực tế cần 25 ngày", 1), ("Còn dư 1.320 cái hộp con", "Đã nhận 2.000, trong kho còn 1.320", 0)])


@ca("v1013 mẫu in đơn mua: chèn được cả khi mẫu đã có hay chưa có tên hàng, chạy lại không đổi, mẫu lạ thì bỏ")
def _mau_in():
	goc = "<tr><td>" + th.O_IN + "</tr>"
	for cu in (goc, th.chen_vao_mau_in(goc)):
		moi = bb.chen_vao_mau_in(cu)
		la("một lần, giữ thẻ đóng", (moi.count("row." + bb.O_DAN + " |"), moi.count("</td>"), moi.count("{% if") - moi.count("{% endif")), (1, 1, 0))
		la("chạy lại", bb.chen_vao_mau_in(moi), moi)
	la("mẫu lạ", (bb.chen_vao_mau_in("<td>x</td>"), bb.chen_vao_mau_in(goc + goc)), (None, None))
	with um.patch.object(bb.frappe.db, "get_value", um.Mock(side_effect=RuntimeError("x"))), um.patch.object(bb.frappe, "log_error", lambda *a, **k: None):
		la("hỏng thì không ngã lượt cập nhật site", bb.them_vao_mau_in(), 0)


class _D(dict):
	__getattr__ = dict.get

	def set(self, k, v):
		self[k] = v


class _Don(_D):
	def __init__(self, moi, xong=(), items=()):
		super().__init__(supplier="N", docstatus=0, items=list(items))
		self["flags"] = {"vgb_dan_xong": xong}
		self["is_new"] = lambda: moi


@ca("v1013 đơn mua: chỉ điền đơn mới, dòng Thu mua đã xem mà để trống thì giữ trống, hỏng thì không chặn đơn")
def _hook():
	def chay(don, tra=None):
		with um.patch.object(bb, "dan_dien_san", tra or (lambda cap: {c: ("Dặn " + c[1], "P") for c in cap})), um.patch.object(bb.frappe, "log_error", lambda *a, **k: None):
			bb.dien_don_mua(don)
		return [(r.get(bb.O_DAN), r.get(bb.O_GIAO)) for r in don["items"]]

	def dong():
		return [_D(item_code="A"), _D(item_code="B"), _D(item_code="C", vgb_dan_ncc="tự gõ")]
	la("mới", chay(_Don(True, ("B",), dong())), [("Dặn A", "P"), (None, None), ("tự gõ", None)])
	la("đơn đã lưu", chay(_Don(False, (), dong())), [(None, None), (None, None), ("tự gõ", None)])
	sua_lai = _Don(True, (), dong())
	sua_lai["amended_from"] = "DMH-GIA-1"
	la("đơn sửa lại từ đơn đã huỷ giữ nguyên ý cũ", chay(sua_lai), [(None, None), (None, None), ("tự gõ", None)])
	la("đọc hỏng", chay(_Don(True, (), dong()), um.Mock(side_effect=RuntimeError("x"))), [(None, None), (None, None), ("tự gõ", None)])


@ca("v1013 app: đặt theo bộ, sửa lời dặn, chép mã mùa trước, báo vướng ở hai màn nhận, tổng kết mùa vừa xong")
def _app():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "bao_bi_1013.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=120)
	la("bao_bi_1013.js", (r.returncode, r.stderr[-600:]), (0, ""))
	la("hai đầu cùng một danh sách vướng", json.loads(r.stdout), bb.VUONG)
	goc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/js/bep/70-gom-mua.js")
	with open(goc, encoding="utf-8") as f:
		js = f.read()
	with open(os.path.join(os.path.dirname(goc), "06-nhap-kho-kiem-ke.js"), encoding="utf-8") as f:
		dung("câu hỏi lúc nhận hàng theo chữ anh Việt chốt", "Hàng hoá có vấn đề gì không?" in f.read())
	dung("câu mẫu trên app trùng câu máy chủ", all(c in js for c in bb.CAU_DONG.values()))
