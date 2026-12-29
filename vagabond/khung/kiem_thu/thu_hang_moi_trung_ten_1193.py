"""v1201: hàng mới chưa có hoá đơn, hai nhãn hiệu trùng một tên trên hoá đơn, quy cách bao bì (anh Việt 29/12/2026).

Bẫy phải giữ: hàng mới không có tên để nối nên ba ô dễ bị máy điền đè; hai nhãn hiệu cùng tên, cùng giá dễ bị
gộp thành một dòng, nhà cung cấp chỉ giao một thứ. Nhãn hiệu, giá trong ca là giả."""

import json
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond import dac_diem_hang as dd
from vagabond import gop_dong_mua as gdm
from vagabond import hang_duoc_mua
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_dac_diem_hang_1183 import _A, _Don, _R
from vagabond.khung.kiem_thu.thu_sai_hang_1164 import F, M, _sua
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import X, _chot

H, U, C = dd.HIEU, dd.XU, dd.CACH


def _loi(f, *a):
	try:
		f(*a)
	except ValueError as e:
		return str(e)
	return ""


@ca("v1201 một tên giữ nhiều nhãn hiệu: ô nhớ cũ đọc như trước; thêm nhãn hiệu không đè hàng cũ, kể cả khi chưa ai ghi gì")
def _nhieu_bo():
	cu = "Nhãn hiệu: A\nXuất xứ:\nQuy cách: Hộp"
	la("một bộ, giữ nhãn để trống", (dd.cac_bo(cu), dd.viet_cac_bo(dd.cac_bo(cu))), ([{H: "A", U: "", C: "Hộp"}], cu))
	la("trống", (dd.cac_bo(""), dd.cac_bo("\n \n")), ([], []))
	hai, bo = dd.sua_bo(dd.cac_bo(cu), {H: ("", "B"), U: ("", "Ý")}, {H: "A", C: "Hộp"}, True, True)
	la("hai bộ, viết ra đọc lại không đổi", (hai, dd.cac_bo(dd.viet_cac_bo(hai)), bo), ([{H: "A", U: "", C: "Hộp"}, {H: "B", U: "Ý", C: ""}], hai, {H: "B", U: "Ý", C: ""}))
	la("chưa ai ghi: nhãn hiệu máy đọc được phải còn trong danh sách", dd.sua_bo([], {H: ("", "B")}, {H: "A", C: "Hộp"}, True, True)[0], [{H: "A"}, {H: "B", C: ""}])
	la("chọn đúng bộ", [dd.chon_bo(hai, h)[H] for h in ("b", "A", "lạ", None)], ["B", "A", "A", "A"])
	la("sửa đúng bộ đang mở", dd.sua_bo(hai, {U: ("Ý", "Mỹ")}, {H: "B", U: "Ý"}, True)[0], [hai[0], {H: "B", U: "Mỹ", C: ""}])
	la("đổi nhãn hiệu của một bộ", [o[H] for o in dd.sua_bo(hai, {H: ("B", "B2")}, {H: "B", U: "Ý"}, True)[0]], ["A", "B2"])
	la("hai người cùng đổi giống nhau thì không sinh thêm", dd.sua_bo([hai[0], {H: "B2", U: "Ý"}], {H: ("B", "B2")}, {H: "B", U: "Ý"}, True)[0], [hai[0], {H: "B2", U: "Ý"}])
	for gui, hien, them, chu in (({H: ("", "a")}, {H: "A"}, True, "đã có trong danh sách"), ({H: ("B", "A")}, {H: "B", U: "Ý"}, False, "đã có trong danh sách"),
			({U: ("", "Ý")}, {H: "A"}, True, "còn trống"), ({H: ("C", "D")}, {H: "C"}, False, "vừa có người sửa"), ({U: ("Đức", "Mỹ")}, {H: "B"}, False, "vừa có người sửa")):
		loi = _loi(dd.sua_bo, hai, gui, hien, True, them)
		dung("%s: %s" % (gui, loi), chu in loi and loi.startswith("Ô "))
	la("hai người thêm hai nhãn hiệu khác nhau thì giữ cả hai", [o[H] for o in dd.sua_bo(hai, {H: ("", "D")}, {H: "A"}, True, True)[0]], ["A", "B", "D"])


@ca("v1201 thêm nhãn hiệu mà để trống Xuất xứ: Gom và Đơn mua cùng theo xuất xứ đã ghi của nhãn hiệu đó; Quy cách để trống thì trống thật")
def _xuat_xu_trong():
	gui = dd.doc_gui({H: ["", "B"], C: ["", ""]})
	bo = dd.bo_them(gui)
	la("bộ vừa thêm", (bo, dd.sua_bo([{H: "A"}], gui, {H: "A"}, True, True)[1]), ({H: "B", C: ""}, bo))
	d = {"ma": "M", "ten_mon": "Kem", "ncc": "A", "hang": "Kem", "dvt": "Hộp", "he_so": 1000, "dvt_kho": "ML"}
	with um.patch.object(dd, "_anh_xa", lambda *a, **k: []), um.patch.object(dd, "_xuat_xu", lambda m: ({("M", "b"): "Mỹ"}, {})), \
			um.patch.object(dd, "bao_bi_cua", lambda m: {}), um.patch.object(hang_duoc_mua, "doc", lambda m: {}), \
			um.patch.object(dd.frappe, "get_all", lambda *a, **k: [_A(name="A", tax_id="1")], create=True):
		la("ra dòng đơn", dd.tinh([dict(d, nguoi=bo), dict(d, nguoi=dict(bo, **{H: "Lạ"})), dict(d, nguoi=dict(bo, **{U: "Ý"}))]),
			["Nhãn hiệu: B\nXuất xứ: Mỹ", "Nhãn hiệu: Lạ", "Nhãn hiệu: B\nXuất xứ: Ý"])
	with um.patch.object(dd, "bo_them", um.Mock(wraps=dd.bo_them)) as dem:
		loi, _r, buoc = _sua(300000, M, gui=json.dumps({H: ["", "B"]}))
		la("không bấm thêm thì không qua đây", (loi != "", dem.call_count), (True, 0))


@ca("v1201 hoá đơn về: chép nhãn hiệu sang tên thật, không đè bộ đã ghi; huỷ rồi lập lại không sinh thêm")
def _chep():
	b, d = {H: "B", U: "Ý", C: "Túi 1 kg"}, {H: "D", U: "", C: ""}
	la("tên chưa ghi gì", dd.chen_bo([], b, {}), [b])
	la("chưa rõ nhãn hiệu, đã ghi xuất xứ: giữ chữ người ghi", dd.chen_bo([{U: "Mỹ"}], b, {}), [{H: "B", U: "Mỹ", C: "Túi 1 kg"}])
	la("tên đã là hàng khác", dd.chen_bo([], b, {H: "A"}), [{H: "A"}, b])
	hai = dd.chen_bo(dd.chen_bo([], b, {}), d, {})
	la("hai nhãn hiệu cùng một tên", hai, [b, d])
	la("lập lại", dd.chen_bo(dd.chen_bo(hai, b, {}), d, {}), hai)
	la("không đè ô đã ghi", dd.chen_bo([{H: "b", U: "Mỹ"}, d], b, {})[0], {H: "b", U: "Mỹ", C: "Túi 1 kg"})

	def chay(dong, pn, chu="", tra=False, hong=None, mst="111"):
		ghi, nk = [], []
		doc_ = {"supplier": "A", "is_return": int(tra), "items": dong}
		with um.patch.object(dd, "_anh_xa", hong or (lambda t, khoa_dong=False: [_A(name="AX", mst="111", ten="tên thật", chu=chu, ma="M"), _A(name="AX2", mst="222", ten="tên thật", chu="", ma="M")])), \
				um.patch.object(dd.frappe, "get_all", lambda *a, **k: pn), um.patch.object(dd.frappe.db, "get_value", lambda *a, **k: mst), \
				um.patch.object(hang_duoc_mua, "doc", lambda m: {}), um.patch.object(dd.frappe.db, "savepoint", lambda *a: None, create=True), \
				um.patch.object(dd.frappe, "QueryDeadlockError", _Ket, create=True), um.patch.object(dd.frappe, "get_traceback", lambda: "", create=True), \
				um.patch.object(dd.frappe.db, "rollback", lambda **k: nk.append("lùi"), create=True), um.patch.object(dd.frappe, "log_error", lambda *a, **k: nk.append("log")), \
				um.patch.object(dd.frappe.db, "set_value", lambda *a, **k: ghi.append((a[1], a[3], k.get("update_modified"))), create=True):
			dd.chep_tu_phieu_nhap(doc_)
		return ghi, nk

	hd = [{"pr_detail": "P1", "ten_hang_ncc": "Tên Thật"}, {"pr_detail": "P2", "ten_hang_ncc": "Tên thật"}]
	pn = [_A(name="P1", vgb_dac_diem=dd.viet(list(b.items())), vgb_hang_mua=""), _A(name="P2", vgb_dac_diem="Nhãn hiệu: D", vgb_hang_mua=None)]
	la("hai dòng, đúng nhà cung cấp, giữ mốc sửa", chay(hd, pn), ([("AX", dd.viet_cac_bo(hai), False)], []))
	la("hàng đã có tên lúc đặt thì không chép: chữ đó hệ thống tự đọc", chay(hd[:1], [dict(pn[0], vgb_hang_mua="Tên cũ") and _A(dict(pn[0], vgb_hang_mua="Tên cũ"))])[0], [])
	la("hoá đơn trả hàng, chưa nối phiếu nhập, nhà chưa khai mã số thuế", (chay(hd, pn, tra=True), chay([{"ten_hang_ncc": "x"}], pn), chay(hd, pn, mst="")), (([], []),) * 3)
	la("hỏng thì ghi log, không chặn ghi sổ", chay(hd, pn, hong=um.Mock(side_effect=RuntimeError("x"))), ([], ["lùi", "log"]))
	try:
		chay(hd, pn, hong=um.Mock(side_effect=_Ket()))
		dung("cơ sở dữ liệu đã lùi cả lượt thì phải báo hỏng", False)
	except _Ket:
		pass


class _Ket(Exception):
	pass


@ca("v1201 đơn nháp hàng mới: đổi đơn vị thì ba ô còn nguyên; đổi món, đổi nhà cung cấp, chọn tên hàng thì bỏ; máy không điền tên hãng cũ")
def _don_nhap():
	chu = "Nhãn hiệu: Mới\nXuất xứ: Ý\nQuy cách: Bao 5 kg"

	def r(**k):
		return _R(dict(dict(name="1", item_code="M", vgb_hang_mua="", uom="Kg", conversion_factor=1000, vgb_dac_diem=chu), **k))

	def chay(moi, ncc="A"):
		with um.patch.object(dd, "tinh", lambda ds: ["TÍNH LẠI" for _d in ds]):
			d = _Don([moi], _Don([r()]))
			d["supplier"] = ncc
			dd.dien_don_mua(d)
		return moi["vgb_dac_diem"]

	la("đổi đơn vị, hệ số", chay(r(uom="Bao", conversion_factor=5000)), chu)
	la("đổi món, nhà cung cấp, chọn tên", [chay(r(item_code="N")), chay(r(), "B"), chay(r(vgb_hang_mua="Kem"))], ["TÍNH LẠI"] * 3)
	la("dòng ra đủ ba ô dù chưa có tên", dd.viet(dd.dong("Bột", "", {}, dict(dd.doc(chu)))), chu)
	la("nhận ra hàng mới", [dd.bo_hang_moi(*x) is not None for x in ((chu, ""), (chu, "Tên"), ("Quy cách: 10x10", ""), ("", ""))], [True, False, False, False])

	class _Dg(dict):
		__getattr__ = dict.get
		set = dict.__setitem__

	class _Dm(_Dg):
		is_new = lambda s: True  # noqa: E731

	lc = [{"ten": "Kem hãng cũ", "ncc": "A", "he_so": 0}]
	ds = [_Dg(item_code="M", vgb_hang_mua="", vgb_dac_diem=c) for c in (chu, "")]
	with um.patch.object(th, "lua_chon", lambda m: {"M": lc}):
		th.dien_don_mua(_Dm(docstatus=0, supplier="A", items=ds))
	la("chỉ dòng trống mới điền tên hãng cũ", [x.vgb_hang_mua for x in ds], ["", "Kem hãng cũ"])
	x = _Dg(item_code="M", vgb_hang_mua="", uom="Kg")
	with um.patch.object(th, "lua_chon", lambda m: {"M": [{"ten": "", "moi": 1, "ncc": "A", "he_so": 0, "dd": chu}] + lc}):
		th.dien_don_mua(_Dm(docstatus=0, supplier="A", items=[x]))
	la("lần đặt gần nhất là hàng mới thì theo hàng mới", (x.vgb_hang_mua, x.vgb_dac_diem), ("", chu))


@ca("v1201 CỔNG CHẶN hai nhãn hiệu cùng tên, cùng giá từ hai phiếu xin: đúng hai dòng, phần từng phiếu không đổi")
def _gop():
	d = [{"item_code": "M", "uom": "Kg", "conversion_factor": 1, "warehouse": "K", "rate": 10, th.O_HANG: "T", dd.O: "Nhãn hiệu: " + h, "qty": q,
		"material_request": "YC%d" % i, "material_request_item": "r%d" % i, "schedule_date": "2026-12-30"} for i, (h, q) in enumerate((("A", 3), ("B", 2), ("A", 1)))]
	ra = gdm.gop(d)
	la("hai dòng, cùng nhãn hiệu vẫn gộp", [(x[dd.O], x["qty"]) for x in ra], [("Nhãn hiệu: A", 4), ("Nhãn hiệu: B", 2)])
	lua = {"KEM": [dict(ten=X, ncc="A", dvt="Hộp", he_so=1000, gia=100.0, ngay="2026-12-20", khac_hang=0, hieu=h) for h in ("A1", "B1")]}
	with um.patch.object(dd, "tinh", lambda ds: ["Nhãn hiệu: %s" % x["hieu"] for x in ds]):
		kq, don, _ = _chot([{"ma": "KEM", "sl": 5000, "ten": X, "ncc": "A", "hieu": "A1"}, {"ma": "KEM", "sl": 1000, "ten": X, "ncc": "A", "hieu": "B1"}], lua=lua)
		la("chốt", (kq.get("loi"), [(x.qty, x.vgb_hang_mua, x.vgb_dac_diem, x.rate, x.material_request_item) for x in don[0].items]),
			(None, [(5.0, X, "Nhãn hiệu: A1", 100000, "r1"), (1.0, X, "Nhãn hiệu: B1", 100000, "r2")]))
		kq, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ten": X, "ncc": "A"}], lua=lua)
		dung("màn cũ không nói nhãn hiệu nào: không đoán", "không còn trong danh sách" in kq.get("loi", "") and not don)


@ca("v1201 chốt hàng mới: ba ô lên đơn, không có tên hoá đơn giả, giá Thu mua gõ; thiếu nhãn hiệu thì báo")
def _chot_moi():
	bo = {H: "Mới", U: "Ý", C: "Hộp 1 lít"}
	kq, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ncc": "A", "moi": bo, "gia": 90}])
	la("một dòng gộp hai phiếu", (kq.get("loi"), [(x.qty, x.rate, x.get("vgb_hang_mua"), x.vgb_dac_diem, x.vgb_gop_phieu) for x in don[0].items]),
		(None, [(6000.0, 90, None, dd.viet(list(bo.items())), '[["r1", "YC-1", 5000.0], ["r2", "YC-2", 1000.0]]')]))
	for moi, chu in (({H: " ", U: "Ý"}, "còn trống Nhãn hiệu"), ({H: "x" * 101}, "dài quá"), ("abc", "chưa đọc được"), ({"Lạ": "x"}, "chưa đọc được")):
		kq, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ncc": "A", "moi": moi}])
		dung("%s: %s" % (str(moi)[:20], kq.get("loi")), chu in kq.get("loi", "") and not don)


def _lua(don, chu="", ten="Kem Hộp", hieu_may=None):
	o = {"ten": ten, "ncc": "A", "dvt": "", "he_so": 0.0, "gia": 7.0, "ngay": "2026-12-01"}
	with um.patch.object(dd, "_anh_xa", lambda *a, **k: [_A(mst="111", ten=th.khoa(ten), chu=chu)]), um.patch.object(dd, "don_mua_gan_nhat", lambda *a: don), \
			um.patch.object(dd.frappe, "get_all", lambda *a, **k: [_A(name="A", tax_id="111-001")]), \
			um.patch.object(dd, "tinh", lambda ds: [dd.viet(list((hieu_may or {H: d.get("hieu") or ""}).items())) for d in ds]):
		return dd.them_lua_chon({"M": [o]}, {"M"}, {}, {"M": {"Hộp": 1000}}, {"M": "ML"})["M"]


def _dong(hieu, ten="", ngay="2026-12-20", gia=5000, cach="Hộp 1 lít", cf=1000, ncc="A"):
	return _A(ma="M", ten=ten, ncc=ncc, bo={H: hieu, U: "", C: cach}, dvt="Hộp", cf=cf, dvt_kho="ML", gia=gia, ngay=ngay)


@ca("v1201 danh sách chọn: mỗi nhãn hiệu một dòng, giá theo đơn mua gần nhất của đúng nhãn hiệu; hàng mới hiện tới khi có hoá đơn")
def _danh_sach():
	rut = lambda ds: [(o["ten"], o.get("hieu"), o["gia"], o["ngay"], o.get("moi")) for o in ds]  # noqa: E731
	hai = "Nhãn hiệu: A\n\nNhãn hiệu: B"
	la("một nhãn hiệu: như cũ", rut(_lua([], "Nhãn hiệu: A")), [("Kem Hộp", None, 7.0, "2026-12-01", None)])
	la("hai nhãn hiệu, B vừa mua", rut(_lua([_dong("B", "Kem Hộp"), _dong("B", "Kem hộp", "2026-12-10", 1)], hai)),
		[("Kem Hộp", "B", 5.0, "2026-12-20", None), ("Kem Hộp", "A", 7.0, "2026-12-01", None)])
	cung = [_dong("B", "Kem Hộp"), _dong("A", "Kem Hộp", gia=9000)]
	la("hai nhãn hiệu đặt cùng ngày: đơn lập sau đứng trước, cả khi đứng sau trong ô nhớ", [[o["hieu"] for o in _lua(d, hai)] for d in (cung, cung[::-1])], [["B", "A"], ["A", "B"]])
	la("máy chọn sẵn đúng nhãn hiệu, đúng giá của đơn đó", [(o["hieu"], o["gia"]) for o in [th.mac_dinh(_lua(cung, hai), "A")]], [("B", 5.0)])
	la("hàng mới đặt sau cùng trong ngày thì đứng đầu", [o["hieu"] for o in _lua([_dong("Mới")] + cung, hai)], ["Mới", "B", "A"])
	la("nhãn hiệu mới thêm chưa mua lần nào thì chưa có giá", rut(_lua([], hai))[1], ("Kem Hộp", "B", 0.0, "", None))
	moi = _lua([_dong("Mới"), _dong("Mới", gia=9, ngay="2026-12-02"), _dong("Mới", cach="Hộp 2 lít", cf=2000), _dong("Bên khác", ncc="Z")])
	la("hàng mới, mỗi nhãn hiệu và quy cách một dòng; đơn vị không còn trên món thì để trống", [(o["hieu"], o["bo"][C], o["dvt"], o["he_so"], o["gia"]) for o in moi if o.get("moi")],
		[("Mới", "Hộp 1 lít", "Hộp", 1000, 5.0), ("Mới", "Hộp 2 lít", "", 0.0, 2.5)])
	la("tên thật đã có đúng nhãn hiệu, quy cách thì thôi hiện", len(_lua([_dong("Mới")], hieu_may={H: "MỚI", C: "Hộp 1lít"})), 1)
	la("tìm: hai nhãn hiệu phải nói rõ", [(th.tim(_lua([], hai), "kem hộp", "A", h) or {}).get("hieu") for h in ("b", "A", "C", None)], ["B", "A", None, None])
	don = [_dong("B", "Kem Hộp"), _dong("A", "Kem Hộp")]
	la("máy chọn sẵn nhãn hiệu mua gần nhất", dd._xep_gan_nhat(dd.cac_bo(hai), don, "A", "Kem hộp")[0][H], "B")


@ca("v1201 nối hoá đơn: hai nhãn hiệu cùng tên hay cùng chưa có tên thì dòng giá gần nhất đứng trước; một nhãn hiệu giữ thứ tự cũ")
def _noi():
	d = lambda n, h, g, t="": {"name": n, th.O_HANG: t, dd.O: "Nhãn hiệu: " + h if h else "", "rate": g, "hs": 1}  # noqa: E731
	la("theo giá", [[r["name"] for r in th.xep_dong_nhap([d("1", "A", 10, t), d("2", "B", 20, t)], "T", 20)] for t in ("", "T")], [["2", "1"], ["2", "1"]])
	la("một nhãn hiệu", [r["name"] for r in th.xep_dong_nhap([d("1", "A", 10), d("2", "a", 20), d("3", "", 20)], "T", 20)], ["1", "2", "3"])


@ca("v1201 sửa trên đơn mua: hàng mới ghi lên dòng, không ghi ánh xạ; đổi về không ghi tên thì bỏ; thêm nhãn hiệu cùng tên; quy cách bao bì")
def _sua_don():
	gui = json.dumps({H: ["", "Mới"], C: ["", "Bao 5 kg"]})

	def sua(gia, ten="", gui=None, **k):
		thu = {}
		goc = __import__("vagabond.sua_don_mua", fromlist=["x"]).sua
		from vagabond import sua_don_mua as sd

		with um.patch.object(sd, "sua", lambda *a, **kw: goc(*a, **dict(kw, **k))):
			loi, r, buoc = _sua(gia, ten, gui=gui, tra=thu)
		return loi, r.vgb_hang_mua, r.vgb_dac_diem, [b for b in buoc if b[0] == "nhớ"]

	la("hàng mới", sua(300000, "", gui, moi=1, hieu=""), ("", "", "Nhãn hiệu: Mới\nQuy cách: Bao 5 kg", []))
	dung("thiếu nhãn hiệu", "Nhãn hiệu" in sua(300000, "", None, moi=1, hieu="")[0])
	la("không ghi tên hàng", sua(300000, "", None, moi=0), ("", "", "", []))
	la("chọn hàng mới khác cùng nhãn hiệu: theo đúng ba ô gửi lên, không theo bộ nào khác", sua(300000, "", json.dumps({H: ["", "Mới"], C: ["", "Hộp 2 lít"]}), moi=1, hieu="Mới")[2],
		"Nhãn hiệu: Mới\nQuy cách: Hộp 2 lít")
	with um.patch.object(dd, "bo_them", um.Mock(wraps=dd.bo_them)) as dem:
		loi, ten, chu, nho = sua(300000, M, json.dumps({H: ["", "Khác"], U: ["", "Ý"]}), them=1)
	la("Đơn mua dùng chung cách dựng bộ với Gom", dem.call_count, 1)
	la("thêm nhãn hiệu cùng tên: dòng mang nhãn hiệu mới, nhớ kiểu thêm", (loi, ten, chu, nho[0][-1]), ("", M, "Nhãn hiệu: Khác", True))
	la("màn cũ không gửi gì thêm", sua(190000, F), ("", F, "Nhãn hiệu: " + F, []))


@ca("v1201 CỔNG CHẶN quy cách bao bì: chỉ mã bao bì, người khác vừa sửa thì báo, chỉ Thu mua ghi được")
def _quy_cach():
	from vagabond import quyen_phan_he

	class _Loi(Exception):
		pass

	def nem(x, *a, **k):
		raise _Loi(x)

	def ghi(cu, moi, dang="10x10 mm", bao_bi=True):
		ra = []
		with um.patch.object(dd, "qc_bao_bi", lambda m: {"BB": dang} if bao_bi else {}), um.patch.object(hang_duoc_mua, "ma_chung_cua", lambda m: {}), \
				um.patch.object(dd.frappe.db, "has_column", lambda *a: True, create=True), um.patch.object(dd.frappe.db, "sql", lambda *a, **k: [[dang]]), \
				um.patch.object(dd.frappe.db, "set_value", lambda *a, **k: ra.append(a[1:]), create=True), um.patch.object(dd.frappe, "throw", nem), \
				um.patch.object(dd.frappe.utils, "escape_html", lambda x: x, create=True), um.patch.object(dd.frappe, "get_doc", lambda *a: um.Mock()):
			try:
				dd.ghi_quy_cach("BB", cu, moi)
			except _Loi as e:
				return str(e)[:40], ra
		return "", ra

	la("ghi", ghi("10x10 mm", " 12x12  mm "), ("", [("BB", "custom_quy_cach", "12x12 mm")]))
	la("người kia đã ghi đúng vậy", ghi("cũ", "10x10 mm"), ("", []))
	kho = {"CON": {"custom_quy_cach": "10x10"}, "CHUNG": {"custom_quy_cach": "20x20"}}
	doc_kho = lambda m: {x: {"quy_cach": (kho[x]["custom_quy_cach"] or kho["CHUNG"]["custom_quy_cach"])} for x in m}  # noqa: E731
	with um.patch.object(dd, "qc_bao_bi", lambda m: {x: doc_kho([x])[x]["quy_cach"] for x in m}), um.patch.object(hang_duoc_mua, "ma_chung_cua", lambda m: {"CON": "CHUNG"}), \
			um.patch.object(dd.frappe.db, "has_column", lambda *a: True, create=True), um.patch.object(dd.frappe.db, "sql", lambda q, m, **k: [[kho[m]["custom_quy_cach"]]]), \
			um.patch.object(dd.frappe.db, "get_value", lambda dt, m, *a, **k: kho[m]), um.patch.object(dd.frappe.db, "set_value", lambda dt, m, o, v, **k: kho[m].update({o: v})), \
			um.patch.object(dd.frappe.utils, "escape_html", lambda x: x, create=True), um.patch.object(dd.frappe, "get_doc", lambda *a: um.Mock()):
		la("mã con xoá trắng thì theo mã chung, trả đúng chữ đang áp dụng, mã chung giữ nguyên", (dd.ghi_quy_cach("CON", "10x10", ""), dict(kho["CHUNG"])), ("20x20", {"custom_quy_cach": "20x20"}))
	for x in (ghi("cũ", "12x12"), ghi("10x10 mm", "12", bao_bi=False), ghi("10x10 mm", "x" * 141)):
		dung("không ghi: " + x[0], x[0] and not x[1])
	with um.patch.object(quyen_phan_he, "chan_neu_khong_thu_mua", um.Mock(side_effect=_Loi("cấm"))), um.patch.object(dd, "ghi_quy_cach", um.Mock(side_effect=AssertionError("đã ghi"))):
		try:
			dd.luu_quy_cach("BB", "", "x")
			dung("phải bị chặn", False)
		except _Loi:
			pass


@ca("v1201 màn (node): ghi hàng mới, thêm nhãn hiệu cùng tên, quy cách bao bì ngay trong hộp sửa giá")
def _man():
	t = Path(__file__).resolve().parent / "hanh_vi" / "hang_moi_trung_ten_1193.js"
	r = subprocess.run(["node", str(t)], capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or r.stdout)[-700:], r.returncode, 0)
