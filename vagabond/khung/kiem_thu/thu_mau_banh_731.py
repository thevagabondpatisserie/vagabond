# -*- coding: utf-8 -*-
"""v731 (anh Việt duyệt plan 07/12/2026): màu bánh Candle trên web và lịch sử
đơn bánh của thành viên.

Màu bánh: danh mục có các món "Chọn bánh màu <màu>, Size <cỡ> cm"; Sales thêm
món đó thành một dòng riêng dưới bánh Candle. Trang khách cho chọn màu theo
từng chiếc, máy chủ CHỐT lại dòng món màu từ danh sách chiếc (không tin dòng
màu và số lượng trình duyệt gửi), cùng cách với thiệp ép kim v681.

Lịch sử đơn: trước v731 trang hỏi Pancake 30 kết quả trang đầu nên khách mua
nhiều mất đơn mới và không thấy đơn mua tại cửa hàng. Nay đọc hoá đơn của
đúng khách, chia trang 20 đơn.

Mỗi ca chốt một bẫy có thật: trình duyệt gửi dòng màu giả, màu của cỡ khác,
tên món màu bị đọc thành một chiếc bánh 16 cm khi tính dĩa nĩa, màu gốc chưa
có bên Pancake làm rớt cả đơn, đọc thiếu khi hơn 20 hoá đơn, một đơn hiện hai
lần, khách này thấy đơn khách kia. Dữ liệu trong ca là dữ liệu GIẢ cùng dạng.
"""

import json
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import sys  # noqa: E402
import types  # noqa: E402

_rl = types.ModuleType("frappe.rate_limiter")
_rl.rate_limit = lambda *a, **k: (lambda f: f)
sys.modules.setdefault("frappe.rate_limiter", _rl)

from vagabond import bien_nhan_web as bn  # noqa: E402
from vagabond import chiec_banh as cb  # noqa: E402
from vagabond import lich_su_don as ls  # noqa: E402
from vagabond import mau_banh as mb  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
HV = GOC / "vagabond/khung/kiem_thu/hanh_vi"


def _mon(ma, ten, gia):
	return {"item_code": ma, "item_name": ten, "standard_rate": gia}


DANH_MUC = [
	_mon("MAU12-GOC", "Chọn bánh màu Xanh Dương, Size 12 cm", 0), _mon("MAU12-DO", "Chọn bánh màu Đỏ, Size 12 cm", 100000),
	_mon("MAU12-HONG", "Chọn bánh màu Hồng, Size 12 cm", 100000),
	_mon("MAU16-GOC", "Chọn bánh màu Xanh Dương, Size 16 cm", 0), _mon("MAU16-DO", "Chọn bánh màu Đỏ, Size 16 cm", 120000),
	_mon("MAU16-HONG", "Chọn bánh màu Hồng, Size 16 cm", 120000),
	_mon("MAU18-GOC", "Chọn bánh màu Xanh Dương, Size 18 cm", 0), _mon("MAU18-DO", "Chọn bánh màu Đỏ, Size 18 cm", 150000),
	_mon("MAU18-HONG", "Chọn bánh màu Hồng, Size 18 cm", 150000),
	# Cỡ 30 chỉ có Đỏ, không có màu gốc 0 đ: chưa mở chọn màu cho cỡ này.
	_mon("MAU30-DO", "Chọn bánh màu Đỏ, Size 30 cm", 300000),
]
CO = {"BAWC00139": 12, "BAWC00140": 16, "BAWC00141": 18, "BAWC00151": 30}
BANG = mb.bang_theo_ma(CO, mb.bang_theo_co(DANH_MUC))


def _hang(*cap):
	return [{"variation_id": ma, "quantity": sl} for ma, sl in cap]


def _gon(hang):
	return [(h["variation_id"], h["quantity"]) for h in hang]


# ------------------------------------------------------------------ màu bánh: thuần

@ca("v731 màu bánh: đọc tên món 'Chọn bánh màu <màu>, Size <cỡ> cm' chịu hoa thường, khoảng trắng; tên món khác không phải món màu")
def _():
	la("chuẩn", mb.tach_mon_mau("Chọn bánh màu Xanh Dương, Size 16 cm"), ("Xanh Dương", 16))
	la("hoa thường, thừa trắng", mb.tach_mon_mau("  chọn bánh  màu  Đỏ ,size 12cm "), ("Đỏ", 12))
	la("bánh thường", mb.tach_mon_mau("Bánh Ổ CANDLE, size 16cm"), None)
	la("thiếu cỡ", mb.tach_mon_mau("Chọn bánh màu Đỏ"), None)
	la("rỗng", (mb.tach_mon_mau(""), mb.tach_mon_mau(None)), (None, None))


@ca("v731 bảng màu: màu gốc 0 đ đứng đầu mỗi cỡ; cỡ không có màu gốc (30 cm chỉ có Đỏ) không mở chọn màu; món trùng màu giữ một; giá âm hay giá rác bị bỏ")
def _():
	theo_co = mb.bang_theo_co(DANH_MUC + [_mon("MAU16-DO-2", "Chọn bánh màu đỏ, Size 16 cm", 999000),
		_mon("MAU16-AM", "Chọn bánh màu Tím, Size 16 cm", -5), _mon("MAU16-RAC", "Chọn bánh màu Đen, Size 16 cm", "abc")])
	la("ba cỡ", sorted(theo_co), [12, 16, 18])
	la("cỡ 16", [(d["ma"], d["mau"], d["gia"]) for d in theo_co[16]],
		[("MAU16-GOC", "Xanh Dương", 0), ("MAU16-DO", "Đỏ", 120000), ("MAU16-HONG", "Hồng", 120000)])
	la("bảng theo mã bánh, bánh 30 cm không có", sorted(BANG), ["BAWC00139", "BAWC00140", "BAWC00141"])
	la("mã màu gốc", sorted(mb.ma_mau_goc(BANG)), ["MAU12-GOC", "MAU16-GOC", "MAU18-GOC"])
	la("gửi trang khách", mb.cho_web(BANG)["BAWC00140"][1], {"ma": "MAU16-DO", "mau": "Đỏ", "gia": 120000})
	la("danh mục chưa có món màu", mb.bang_theo_ma(CO, mb.bang_theo_co([])), {})


@ca("v731 máy chủ chốt màu: mỗi chiếc Candle đúng một dòng màu; dòng màu và số lượng trình duyệt gửi bị bỏ; màu của cỡ khác hay mã lạ về màu gốc; chiếc gửi thiếu tính màu gốc")
def _():
	gui = _hang(("BAWC00140", 3), ("MAU16-DO", 9), ("MAU18-DO", 2), ("BAPK00005", 1))
	sach = mb.bo_dong_mau(gui, BANG)
	la("bỏ dòng màu trình duyệt gửi", _gon(sach), [("BAWC00140", 3), ("BAPK00005", 1)])
	chiec = [{"ma": "BAWC00140", "mau": "MAU16-DO"}, {"ma": "BAWC00140", "mau": "MAU18-DO"}]
	hang, ch = mb.chot(sach, chiec, BANG)
	la("một Đỏ, hai màu gốc (một chiếc màu cỡ khác, một chiếc gửi thiếu)", _gon(hang),
		[("BAWC00140", 3), ("BAPK00005", 1), ("MAU16-GOC", 2), ("MAU16-DO", 1)])
	la("chiếc ghi mã và tên màu", [(c["mau"], c["mau_ten"]) for c in ch], [("MAU16-DO", "Đỏ"), ("MAU16-GOC", "Xanh Dương")])
	la("số dòng màu bằng số bánh", sum(sl for ma, sl in _gon(hang) if ma in mb.ma_mau(BANG)), 3)
	# Gửi thừa chiếc: chỉ tính đúng số bánh trong giỏ.
	thua = [{"ma": "BAWC00140", "mau": "MAU16-HONG"}] * 5
	la("thừa chiếc", _gon(mb.chot(_hang(("BAWC00140", 2)), thua, BANG)[0]), [("BAWC00140", 2), ("MAU16-HONG", 2)])
	la("trang cũ không gửi chiếc: mọi bánh màu gốc", mb.chot(_hang(("BAWC00139", 2)), None, BANG),
		([{"variation_id": "BAWC00139", "quantity": 2}, {"variation_id": "MAU12-GOC", "quantity": 2}], None))
	# Bánh không có bảng màu: giỏ giữ nguyên, chiếc không mang khoá màu.
	hang, ch = mb.chot(_hang(("BAWC00135", 1)), [{"ma": "BAWC00135", "mau": "MAU16-DO"}], BANG)
	la("bánh khác", (_gon(hang), ch), ([("BAWC00135", 1)], [{"ma": "BAWC00135"}]))
	# Bảng màu rỗng (đọc danh mục hỏng): đơn vẫn đi, không dòng màu.
	hang, ch = mb.chot(_hang(("BAWC00140", 1)), [{"ma": "BAWC00140", "mau": "MAU16-DO"}], {})
	la("bảng rỗng", (_gon(hang), ch), ([("BAWC00140", 1)], [{"ma": "BAWC00140"}]))


@ca("v731 chiếc bánh: khoá mau trình duyệt gửi được giữ (cắt 40 ký tự), chiếc không gửi thì rỗng")
def _():
	ra = cb.chuan_chiec([{"ma": "BAWC00140", "mau": " MAU16-DO "}, {"ma": "BAWC00140", "mau": "x" * 90}, {"ma": "BAWC00140"}],
		[{"variation_id": "BAWC00140", "quantity": 3}])
	la("ba chiếc", [c["mau"] for c in ra], ["MAU16-DO", "x" * 40, ""])


@ca("v731 một nguồn giá: bảng màu gửi trang khách và giá tính đơn cùng đọc ô giá bán của món (standard_rate), không nơi nào tự đặt số")
def _():
	nguon = (GOC / "vagabond/mau_banh.py").read_text(encoding="utf-8")
	for so in ("100000", "120000", "150000", "100_000", "120_000", "150_000", "100.000", "120.000", "150.000"):
		dung("không ghi cứng phụ phí " + so, so not in nguon)
	import frappe
	cu = frappe.get_all
	goi = []

	def get_all(dt, **kw):
		goi.append((dt, kw.get("fields")))
		if kw["filters"]["item_name"][1].startswith("Chọn bánh màu"):
			return DANH_MUC
		return [_mon("BAWC00140", "Bánh Ổ CANDLE, size 16cm", 880000), _mon("BAWC00199", "Bánh Ổ CANDLELIGHT khác, size 16cm", 1),
			_mon("BAWC00198", "Bánh Ổ Candle không ghi cỡ", 1)]
	try:
		frappe.get_all = get_all
		# Tên món đi qua đúng hai hàm thật của trang đặt bánh (tách cỡ, khoá bánh).
		bang = mb.doc_bang()
	finally:
		frappe.get_all = cu
	la("chỉ bánh Candle, đúng cỡ", {k: [d["ma"] for d in v] for k, v in bang.items()}, {"BAWC00140": ["MAU16-GOC", "MAU16-DO", "MAU16-HONG"]})
	dung("đọc đúng ô giá bán", all("standard_rate" in f for _dt, f in goi))


# ------------------------------------------------------------------ tao_don THẬT

def _tao_don(bang, pancake_thieu=()):
	from vagabond.khung.kiem_thu.thu_don_web_367 import _Tra, _moi_truong_tao_don
	vet, tao_don = _moi_truong_tao_don(lambda v: _Tra(200, {"data": {"id": "1"}}))
	tao_don.__globals__["_uuid_tu_ma"] = lambda c, k, ma: None if ma in pancake_thieu else "uuid-" + ma

	def goi(**don):
		from vagabond.khung.kiem_thu.thu_don_web_367 import _don
		with um.patch.object(mb, "doc_bang_an_toan", lambda: bang):
			return tao_don(_don(**don))
	return vet, goi


def _dong(vet):
	return [(x["variation_id"].replace("uuid-", ""), x["quantity"]) for x in vet.body["items"]]


@ca("v731 tao_don THẬT: trình duyệt gửi 9 dòng Đỏ cho 2 bánh Candle, chỉ một chiếc chọn Đỏ thì Pancake nhận một Đỏ và một màu gốc; ảnh chụp ghi màu từng chiếc; dĩa nĩa tặng không bị tên 'Size 16 cm' của món màu đội lên")
def _():
	vet, goi = _tao_don(BANG)
	kq = goi(items=_hang(("BAWC00140", 2), ("MAU16-DO", 9), ("BAPK00020", 20), ("BAPK00018", 20)),
		chiec=[{"ma": "BAWC00140", "co": False, "mau": "MAU16-DO", "ten": "CANDLE · Ø 16cm"}, {"ma": "BAWC00140", "co": False, "mau": "MAU12-DO"}])
	la("đơn thành", kq.get("ok"), 1)
	co_mau = _dong(vet)
	la("dòng màu máy chủ chốt", [d for d in co_mau if d[0].startswith("MAU")], [("MAU16-GOC", 1), ("MAU16-DO", 1)])
	sn = json.loads(vet.truong["snapshot"])
	la("ảnh chụp từng chiếc", [(c["mau"], c["mau_ten"]) for c in sn["chiec"]], [("MAU16-DO", "Đỏ"), ("MAU16-GOC", "Xanh Dương")])
	la("món trong ảnh chụp", sorted((m["ma"], m["sl"]) for m in sn["mon"] if m["ma"].startswith("MAU")), [("MAU16-DO", 1), ("MAU16-GOC", 1)])
	# Cùng giỏ, bảng màu rỗng: phần còn lại của đơn (bánh, dĩa, nĩa) phải y hệt.
	vet0, goi0 = _tao_don({})
	goi0(items=_hang(("BAWC00140", 2), ("BAPK00020", 20), ("BAPK00018", 20)), chiec=[{"ma": "BAWC00140", "co": False}, {"ma": "BAWC00140", "co": False}])
	la("dĩa nĩa và bánh không đổi vì có dòng màu", [d for d in co_mau if not d[0].startswith("MAU")], _dong(vet0))
	dung("ảnh chụp bánh không màu không mang khoá màu", all("mau" not in c for c in json.loads(vet0.truong["snapshot"])["chiec"]))


@ca("v731 tao_don THẬT: màu gốc 0 đ chưa có bên Pancake thì bỏ dòng đó và ghi lỗi cho kỹ thuật, đơn vẫn đi; màu có phụ phí chưa có bên Pancake thì dừng đơn, không âm thầm bỏ tiền")
def _():
	vet, goi = _tao_don(BANG, pancake_thieu=("MAU16-GOC",))
	kq = goi(items=_hang(("BAWC00140", 2)), chiec=[{"ma": "BAWC00140", "co": False, "mau": "MAU16-DO"}, {"ma": "BAWC00140", "co": False}])
	la("đơn thành", kq.get("ok"), 1)
	la("chỉ còn dòng Đỏ", [d for d in _dong(vet) if d[0].startswith("MAU")], [("MAU16-DO", 1)])
	dung("có ghi lỗi cho kỹ thuật", any("màu bánh gốc" in str(x) for x in vet.log))
	sn = json.loads(vet.truong["snapshot"])
	la("ảnh chụp vẫn ghi màu chiếc", [c["mau_ten"] for c in sn["chiec"]], ["Đỏ", "Xanh Dương"])
	vet2, goi2 = _tao_don(BANG, pancake_thieu=("MAU16-DO",))
	kq2 = goi2(items=_hang(("BAWC00140", 1)), chiec=[{"ma": "BAWC00140", "co": False, "mau": "MAU16-DO"}])
	la("màu có phí thiếu mã: dừng", (kq2.get("ok"), kq2.get("ly_do")), (0, "khong_tim_thay_ma_hang"))
	dung("chưa gửi Pancake", "post" not in vet2.su)


@ca("v731 tao_don THẬT: giỏ chỉ có dòng món màu (không có bánh) là giỏ rỗng; bánh không có bảng màu đặt như trước")
def _():
	vet, goi = _tao_don(BANG)
	kq = goi(items=_hang(("MAU16-DO", 2)))
	la("giỏ rỗng", (kq.get("ok"), kq.get("ly_do")), (0, "gio_hang_rong"))
	vet, goi = _tao_don(BANG)
	goi(items=_hang(("BAWC00135", 1)), chiec=[{"ma": "BAWC00135", "co": False, "mau": "MAU16-DO"}])
	la("bánh khác không có dòng màu", [d for d in _dong(vet) if d[0].startswith("MAU")], [])



@ca("v731 Codex #673: khoá chống trùng chỉ theo dữ liệu khách gửi, không theo việc đọc được bảng màu hay không (gửi lại lúc bảng màu đọc hỏng vẫn ra đúng khoá cũ, không đặt trùng); đổi màu một chiếc thì khoá đổi")
def _():
	def khoa(bang, **don):
		vet, goi = _tao_don(bang)
		la("đơn thành", goi(**don).get("ok"), 1)
		return vet.truong["khoa_chong_trung"], _dong(vet)
	# Trang mở từ trước v731: không gửi dòng màu, không gửi màu từng chiếc. Máy chủ tự thêm màu gốc.
	cu = dict(items=_hang(("BAWC00140", 2), ("BAPK00020", 4)), chiec=[{"ma": "BAWC00140", "co": False}, {"ma": "BAWC00140", "co": False}])
	k1, d1 = khoa(BANG, **cu)
	k2, d2 = khoa({}, **cu)
	dung("lần đầu có dòng màu gốc, lần đọc hỏng thì không", ("MAU16-GOC", 2) in d1 and not any(m.startswith("MAU") for m, _sl in d2))
	la("trang cũ: cùng yêu cầu cùng khoá dù bảng màu đọc hỏng", k2, k1)
	# Trang mới gửi đúng dòng màu: đọc được hay không vẫn một khoá.
	moi = dict(items=_hang(("BAWC00140", 2), ("MAU16-DO", 1), ("MAU16-GOC", 1), ("BAPK00020", 20), ("BAPK00018", 20)),
		chiec=[{"ma": "BAWC00140", "co": False, "mau": "MAU16-DO"}, {"ma": "BAWC00140", "co": False, "mau": "MAU16-GOC"}])
	la("trang mới: cùng yêu cầu cùng khoá dù bảng màu đọc hỏng", khoa({}, **moi)[0], khoa(BANG, **moi)[0])
	# Khách đổi chiếc thứ hai sang Đỏ rồi gửi lại: là đơn khác.
	doi = dict(items=_hang(("BAWC00140", 2), ("MAU16-DO", 2)),
		chiec=[{"ma": "BAWC00140", "co": False, "mau": "MAU16-DO"}, {"ma": "BAWC00140", "co": False, "mau": "MAU16-DO"}])
	dung("đổi màu thì khoá đổi", khoa(BANG, **doi)[0] != khoa(BANG, **moi)[0])


# ------------------------------------------------------------------ trang khách và máy chủ cùng số

def _node(tep, *tham_so):
	r = subprocess.run(["node", str(HV / tep)] + list(tham_so), cwd=GOC, capture_output=True, text=True, timeout=120)
	la("chạy được " + tep, (r.returncode, (r.stderr or "")[-600:]), (0, ""))
	return r.stdout


@ca("v731 trang đặt bánh chạy thật (hanh_vi/mau_banh_731.mjs): chọn màu ở bảng chi tiết, đổi màu từng chiếc, đổi size giữ màu theo tên, tải lại trang, mua lại; dòng trang gửi và tiền trang tính TRÙNG số máy chủ chốt")
def _():
	kq = json.loads(_node("mau_banh_731.mjs", json.dumps(mb.cho_web(BANG), ensure_ascii=False)))
	la("bánh khác không có hàng Màu bánh", (kq["khac"]["so_mau"], kq["khac"]["nut"] == kq["khac"]["gia"], len(kq["khac"]["gui"]["hang"])), (0, True, 1))
	la("bảng chi tiết: màu gốc chọn sẵn", kq["sheet"]["mau"],
		[["Xanh Dương", 0, True, "màu sẵn"], ["Đỏ", 120000, False, "+120.000 đ"], ["Hồng", 120000, False, "+120.000 đ"]])
	la("nút Thêm cộng phụ phí màu", (kq["sheet"]["nut_goc"], kq["sheet"]["nut_do"]), (880000, 1000000))
	la("mã màu của cỡ khác bị từ chối", kq["mot_do_mot_goc"]["sau_ma_sai"], "MAU16-DO")
	la("giỏ hiện màu từng chiếc", kq["mot_do_mot_goc"]["dong_gio"], ["Đỏ", "Xanh Dương"])
	la("đổi size giữ màu theo tên", kq["doi_size"]["chiec"], [["BAWC00141", "MAU18-DO"], ["BAWC00141", "MAU18-GOC"]])
	la("đổi màu ở bảng: mọi chiếc theo màu mới, chiếc thêm cũng vậy", kq["doi_mau_bang"]["chiec"], [["BAWC00141", "MAU18-HONG"]] * 3)
	la("tải lại trang giữ màu từng chiếc", kq["tai_lai"]["sau"]["chiec"], [["BAWC00140", "MAU16-DO"], ["BAWC00140", "MAU16-GOC"]])
	la("mua lại: màu còn bán thì giữ, màu đã ngừng về màu gốc", kq["mua_lai"]["hang"][1:], [{"variation_id": "MAU16-GOC", "quantity": 1}, {"variation_id": "MAU16-DO", "quantity": 1}])
	la("Codex #673 mua lại gộp vào dòng đã có: chiếc cũ giữ màu, chiếc thêm theo màu đơn cũ, màu đã ngừng về màu gốc",
		kq["mua_lai_gop"]["chiec"], [["BAWC00140", "MAU16-HONG"], ["BAWC00140", "MAU16-DO"], ["BAWC00140", ""]])
	la("Codex #673 mua lại gộp: dòng màu gửi đi", sorted(_gon([h for h in kq["mua_lai_gop"]["hang"] if h["variation_id"].startswith("MAU")])),
		[("MAU16-DO", 1), ("MAU16-GOC", 1), ("MAU16-HONG", 1)])
	la("Codex #673 vòng 2: thêm cùng bánh vào dòng đã có thì chiếc mới giữ màu vừa chọn, chiếc cũ giữ nguyên",
		(kq["them_trung"]["so_dong"], kq["them_trung"]["so_luong"], [m for _ma, m in kq["them_trung"]["chiec"]]),
		(1, 4, ["MAU16-GOC", "MAU16-DO", "MAU16-HONG", "MAU16-HONG"]))
	la("bảng rỗng: không hàng Màu bánh, không dòng màu", (kq["rong"]["so_mau"], len(kq["rong"]["gui"]["hang"])), (0, 1))
	gia = {"BAWC00135": kq["khac"]["gia"], "BAWC00139": 650000, "BAWC00140": 880000, "BAWC00141": 1100000}
	gia.update({d["ma"]: d["gia"] for ds in BANG.values() for d in ds})
	for ten in ("hai_do", "mot_do_mot_goc", "doi_size", "doi_mau_bang", "mua_lai", "mua_lai_gop", "them_trung"):
		g = kq[ten] if "hang" in kq[ten] else kq[ten]["sau"]
		chiec = [{"ma": ma, "mau": mau} for ma, mau in g["chiec"]]
		hang, _ch = mb.chot(mb.bo_dong_mau(g["hang"], BANG), chiec, BANG)
		la(ten + ": dòng trang gửi trùng dòng máy chủ chốt", sorted(_gon(hang)), sorted(_gon(g["hang"])))
		la(ten + ": tiền trang tính trùng tiền máy chủ", sum(gia[ma] * sl for ma, sl in _gon(hang)), g["tien"])


@ca("v731 cấu hình trang khách có bảng màu; đọc danh mục hỏng thì trả bảng rỗng và ghi lỗi, không làm hỏng cả cấu hình")
def _():
	from vagabond import don_web
	with um.patch.object(mb, "doc_bang", lambda: BANG):
		la("bảng gửi trang", don_web._mau_banh_web()["BAWC00139"][0], {"ma": "MAU12-GOC", "mau": "Xanh Dương", "gia": 0})

	def hong():
		raise RuntimeError("giả lập đọc danh mục hỏng")
	with um.patch.object(mb, "doc_bang", hong):
		la("hỏng thì rỗng", don_web._mau_banh_web(), {})
	nguon = (GOC / "vagabond/don_web.py").read_text(encoding="utf-8")
	dung("cau_hinh_web trả khoá mau_banh", '"mau_banh": _mau_banh_web()' in nguon)


# ------------------------------------------------------------------ biên nhận

@ca("v731 biên nhận: màu ghi theo từng chiếc; màu gốc 0 đ không thành dòng riêng; màu có phụ phí là dòng có giá để các dòng cộng lại khớp tiền bánh; đơn cũ không có màu giữ nguyên dạng")
def _():
	snap = {"mon": [{"ma": "BAWC00140", "ten": "Bánh Ổ CANDLE, size 16cm", "sl": 2, "gia": 880000},
			{"ma": "MAU16-GOC", "ten": "Chọn bánh màu Xanh Dương, Size 16 cm", "sl": 1, "gia": 0},
			{"ma": "MAU16-DO", "ten": "Chọn bánh màu Đỏ, Size 16 cm", "sl": 1, "gia": 120000}],
		"chiec": [{"ma": "BAWC00140", "ten": "CANDLE · Ø 16cm", "co": False, "thiep": "khong", "mau": "MAU16-DO", "mau_ten": "Đỏ"},
			{"ma": "BAWC00140", "ten": "CANDLE · Ø 16cm", "co": False, "thiep": "khong", "mau": "MAU16-GOC", "mau_ten": "Xanh Dương"}]}
	dong = bn.dong_don(snap)
	la("hai dòng: bánh và màu có phí", [(d["loai"], d["ten"], d["gia"]) for d in dong],
		[("banh", "CANDLE · Ø 16cm", bn.dinh_tien(1760000)), ("them", "Chọn bánh màu Đỏ, Size 16 cm", bn.dinh_tien(120000))])
	la("màu từng chiếc", [c.get("mau") for c in dong[0]["chiec"]], ["Đỏ", "Xanh Dương"])
	cu = bn.dong_don({"mon": [{"ma": "BAWC00139", "ten": "Bánh", "sl": 1, "gia": 650000}], "chiec": [{"ma": "BAWC00139", "co": False, "thiep": "khong"}]})
	dung("đơn không màu không có khoá mau", "mau" not in cu[0]["chiec"][0])
	# Dòng 0 đ KHÔNG phải màu của chiếc nào (món tặng khác) thì vẫn hiện như trước.
	la("dòng 0 đ khác vẫn hiện", [d["ma"] for d in bn.dong_don({"mon": [{"ma": "QUA-1", "ten": "Quà", "sl": 1, "gia": 0}], "chiec": []})], ["QUA-1"])
	js = (GOC / "vagabond/public/web_vue/trang/app.js").read_text(encoding="utf-8")
	chu = json.loads((GOC / "vagabond/public/web_order/chu-mac-dinh.json").read_text(encoding="utf-8"))
	dung("trang biên nhận lấy chữ màu từ bảng chữ", "chu('bn731_mau'" in js and chu["bn731_mau"]["nhom"] == "bien_nhan")


# ------------------------------------------------------------------ lịch sử đơn: thuần

def _hd(i, ngay, ma_hien="", **them):
	d = {"name": "HD-GIA-%03d" % i, "posting_date": ngay, "rounded_total": 450000 + i, "grand_total": 450000.4 + i, "ma_hien": ma_hien, "ma_pk": ""}
	d.update(them)
	return d


def _pk(ma, ngay, trang_thai="Đang giao", mau="vang", **them):
	d = {"ma_don": ma, "ma_hien": ma, "ngay_dat": ngay, "trang_thai": trang_thai, "mau_trang_thai": mau, "tong": 500000,
		"mon": [{"ma": "BAWC00139", "ten": "Bánh thử", "sl": 1}]}
	d.update(them)
	return d


@ca("v731 lịch sử đơn: hoá đơn online ghép trạng thái Pancake cùng số đơn; đơn tại cửa hàng không có số đơn; không có Pancake thì đơn đã qua ngày là Hoàn tất, chưa tới ngày là Đang chuẩn bị")
def _():
	hd = [_hd(1, "2026-12-09", "97001"), _hd(2, "2026-12-01", "96950"), _hd(3, "2026-11-20"), _hd(4, "2026-12-07", "", ma_pk="pk-4")]
	don = ls.ghep(hd, {"HD-GIA-001": [{"ma": "BAWC00139", "ten": "Bánh thử", "sl": 2}]}, [_pk("96950", "2026-11-29", "Đã giao", "xanh")], "2026-12-07")
	la("thứ tự mới nhất trước", [d["ngay_dat"] for d in don], ["2026-12-09", "2026-12-07", "2026-12-01", "2026-11-20"])
	theo = {d["ngay_dat"]: d for d in don}
	la("chưa tới ngày nhận", (theo["2026-12-09"]["trang_thai"], theo["2026-12-09"]["mau_trang_thai"], theo["2026-12-09"]["kenh"]), ("Đang chuẩn bị", "vang", "online"))
	la("đúng ngày nhận chưa phải đã xong", theo["2026-12-07"]["trang_thai"], "Đang chuẩn bị")
	la("ghép trạng thái Pancake", (theo["2026-12-01"]["trang_thai"], theo["2026-12-01"]["ma_don"]), ("Đã giao", "96950"))
	la("mua tại cửa hàng", (theo["2026-11-20"]["kenh"], theo["2026-11-20"]["ma_don"], theo["2026-11-20"]["trang_thai"]), ("tiem", "", "Hoàn tất"))
	la("tiền làm tròn của hoá đơn", theo["2026-12-09"]["tong"], 450001)
	la("món của hoá đơn", theo["2026-12-09"]["mon"], [{"ma": "BAWC00139", "ten": "Bánh thử", "sl": 2}])
	dung("không lộ số hoá đơn nội bộ", "HD-GIA" not in json.dumps(don))
	la("đơn online đã qua ngày, Pancake không còn trả", ls.trang_thai_hoa_don("online", "2026-02-28", "2026-03-01")["nhan"], "Hoàn tất")
	la("cuối tháng, cuối năm", (ls.trang_thai_hoa_don("online", "2026-12-31", "2026-12-31")["nhan"], ls.trang_thai_hoa_don("online", "2026-12-31", "2027-01-01")["nhan"]), ("Đang chuẩn bị", "Hoàn tất"))


@ca("v731 lịch sử đơn: đơn vừa đặt chưa có hoá đơn vẫn hiện từ Pancake; đơn Pancake đã có hoá đơn ở trang sau (hoặc hoá đơn đã huỷ) không hiện hai lần; đơn Pancake đã huỷ không đưa lên như đơn mới")
def _():
	hd = [_hd(1, "2026-12-01", "96950")]
	pk = [_pk("97100", "2026-12-07", "Đơn mới"), _pk("96950", "2026-11-29"), _pk("90010", "2026-09-18", "Đã giao", "xanh"),
		_pk("97090", "2026-12-06", "Đã huỷ", "xam"), _pk("96000", "2026-11-01", "Đã giao", "xanh")]
	la("số đơn phải hỏi thêm hệ thống", ls.ma_pancake_chua_khop(hd, pk), ["90010", "96000", "97090", "97100"])
	don = ls.ghep(hd, {}, pk, "2026-12-07", ma_da_co=["90010"])
	la("đơn hiện", [(d["ma_don"], d["trang_thai"]) for d in don], [("97100", "Đơn mới"), ("96950", "Đang giao"), ("96000", "Đã giao")])
	la("khoá từng dòng khác nhau", len({d["khoa"] for d in don}), 3)


@ca("v731 lịch sử đơn: dòng hàng gộp cùng mã trong một hoá đơn, giữ thứ tự, bỏ phí giao hàng và dòng số lượng 0")
def _():
	dong = [{"parent": "A", "item_code": "BAWC00139", "item_name": "Bánh thử", "qty": 1}, {"parent": "A", "item_code": "PHI-GIAO", "item_name": "Phí giao", "qty": 1},
		{"parent": "A", "item_code": "BAWC00139", "item_name": "Bánh thử", "qty": 2}, {"parent": "A", "item_code": "BKMN00011", "item_name": "", "qty": 1.0},
		{"parent": "B", "item_code": "BKMN00011", "item_name": "Bánh lá", "qty": 0}, {"parent": "B", "item_code": "", "item_name": "rác", "qty": 1}]
	la("gộp", ls.gop_mon(dong, ("PHI-GIAO",)), {"A": [{"ma": "BAWC00139", "ten": "Bánh thử", "sl": 3}, {"ma": "BKMN00011", "ten": "BKMN00011", "sl": 1}], "B": []})


# ------------------------------------------------------------------ lịch sử đơn: chia trang

class _Kho:
	"""Bảng hoá đơn giả: đọc đúng theo khách, vị trí bắt đầu và số dòng như câu SQL."""

	def __init__(self, hd):
		self.hd = hd
		self.goi = []

	def doc(self, khach, bat_dau, so_dong):
		self.goi.append((khach, bat_dau, so_dong))
		ds = sorted((h for h in self.hd if h["kh"] == khach), key=lambda h: (h["posting_date"], h["name"]), reverse=True)
		return [dict(h) for h in ds[bat_dau:bat_dau + so_dong]]

	def va(self):
		return um.patch.multiple(ls, _doc_hoa_don=self.doc, _dem_hoa_don=lambda kh: sum(1 for h in self.hd if h["kh"] == kh),
			_doc_mon=lambda ten: {t: [{"ma": "BAWC00139", "ten": "Bánh thử", "sl": 1}] for t in ten},
			_ma_da_co=lambda kh, ds: sorted({h["ma_hien"] for h in self.hd if h["kh"] == kh and h["ma_hien"] in ds}),
			_gan_anh=lambda don: don)


@ca("v731 lịch sử đơn 45 hoá đơn: ba trang 20, 20, 5 không sót, không lặp; trang cuối báo hết; khách khác không lẫn vào; tổng số đơn đúng 45")
def _():
	hd = [_hd(i, "2026-%02d-%02d" % (9 + i // 20, 1 + i % 20), str(96000 + i) if i % 3 else "", kh="KH-GIA-1") for i in range(45)]
	hd += [_hd(100 + i, "2026-11-%02d" % (1 + i), str(97000 + i), kh="KH-GIA-2") for i in range(5)]
	kho = _Kho(hd)
	thay, con = [], []
	with kho.va():
		for bat_dau in (0, 20, 40):
			t = ls.trang("KH-GIA-1", bat_dau, [], "2026-12-07")
			thay += [d["khoa"] for d in t["don"]]
			con.append((len(t["don"]), t["con_nua"], t["so_don"]))
	la("ba trang", con, [(20, 1, 45), (20, 1, 45), (5, 0, 45)])
	la("đủ 45, không lặp", (len(thay), len(set(thay))), (45, 45))
	la("đúng hoá đơn của khách", set(thay), {ls.khoa_dong(h["name"]) for h in hd if h["kh"] == "KH-GIA-1"})
	la("mỗi lượt đọc dư một dòng để biết còn trang sau", [g[2] for g in kho.goi], [21, 21, 21])


@ca("v731 lịch sử đơn: đơn Pancake cũ đã có hoá đơn ở trang hai không chen lên trang đầu; đơn vừa đặt cộng vào tổng số đơn; khách chưa có hồ sơ chỉ có đơn Pancake")
def _():
	hd = [_hd(i, "2026-11-%02d" % (28 - i), str(96000 + i), kh="KH-GIA-1") for i in range(25)]
	kho = _Kho(hd)
	pk = [_pk("97100", "2026-12-07", "Đơn mới"), _pk("96024", "2026-11-04", "Đã giao", "xanh"), _pk("96001", "2026-11-27", "Đang giao")]
	with kho.va():
		t = ls.trang("KH-GIA-1", 0, pk, "2026-12-07")
		la("21 dòng: 20 hoá đơn và một đơn vừa đặt", (len(t["don"]), t["don"][0]["ma_don"], t["con_nua"], t["so_don"]), (21, "97100", 1, 26))
		dung("đơn 96024 chờ ở trang hai", "96024" not in [d["ma_don"] for d in t["don"]])
		la("trạng thái Pancake ghép vào hoá đơn trang đầu", [d["trang_thai"] for d in t["don"] if d["ma_don"] == "96001"], ["Đang giao"])
		t2 = ls.trang("KH-GIA-1", 20, pk, "2026-12-07")
		la("trang hai có 96024 đúng một lần", [d["ma_don"] for d in t2["don"]].count("96024"), 1)
		la("khách chưa có hồ sơ", [d["ma_don"] for d in ls.trang("", 0, pk[:1], "2026-12-07")["don"]], ["97100"])
		la("không đọc hoá đơn khi không có khách", [g for g in kho.goi if not g[0]], [])


# ------------------------------------------------------------------ cửa thành viên

def _tv():
	from vagabond import thanh_vien as tv
	return tv


class _D(dict):
	__getattr__ = dict.get


@ca("v731 cửa thành viên: Pancake hỏng mà có hoá đơn thì lịch sử vẫn hiện; Pancake hỏng và không có gì để hiện thì báo lỗi, không giả làm lịch sử rỗng; đọc hoá đơn hỏng thì báo lỗi")
def _():
	tv = _tv()

	def pk_hong(*a, **k):
		raise RuntimeError("giả lập Pancake hỏng")
	don = [{"khoa": "k1", "ma_don": "96001"}]
	with um.patch.object(tv, "cfg", lambda: _D(pancake_shop_id="CUA-HANG-GIA")), um.patch.object(tv, "key", lambda c, f: "khoa-gia"), \
			um.patch.object(tv, "_dn", lambda: types.SimpleNamespace(_don_pancake=pk_hong)):
		with um.patch.object(ls, "trang", lambda kh, bd, pk: {"don": list(don), "con_nua": 0, "so_don": 1}):
			r = tv._lich_su("KH-GIA-1", "0900000001")
			la("vẫn hiện hoá đơn", (len(r["don"]), r["loi"], r["chua_mo"]), (1, False, False))
		with um.patch.object(ls, "trang", lambda kh, bd, pk: {"don": [], "con_nua": 0, "so_don": 0}):
			la("không có gì để hiện: báo lỗi", tv._lich_su("KH-GIA-1", "0900000001")["loi"], True)

		def hd_hong(*a):
			raise RuntimeError("giả lập đọc hoá đơn hỏng")
		with um.patch.object(ls, "trang", hd_hong):
			la("đọc hoá đơn hỏng", tv._lich_su("KH-GIA-1", "0900000001")["loi"], True)
	# Chưa nối Pancake: khách có hồ sơ vẫn xem được hoá đơn; khách chưa có hồ sơ thì báo chưa khả dụng.
	with um.patch.object(tv, "cfg", lambda: _D(pancake_shop_id="")), um.patch.object(tv, "key", lambda c, f: ""), \
			um.patch.object(ls, "trang", lambda kh, bd, pk: {"don": list(don) if kh else [], "con_nua": 0, "so_don": 1 if kh else 0}):
		la("có hồ sơ", (tv._lich_su("KH-GIA-1", "0900000001")["chua_mo"], len(tv._lich_su("KH-GIA-1", "0900000001")["don"])), (False, 1))
		la("chưa có hồ sơ", tv._lich_su(None, "0900000001")["chua_mo"], True)
	# Bench PR #673 (cửa web_khach_245): chưa nối Pancake mà khách có hồ sơ nhưng chưa có hoá đơn nào thì
	# không được nói "chưa có đơn": đơn online chưa thành hoá đơn không đọc được, nên báo chưa khả dụng.
	with um.patch.object(tv, "cfg", lambda: _D(pancake_shop_id="")), um.patch.object(tv, "key", lambda c, f: ""), \
			um.patch.object(ls, "trang", lambda kh, bd, pk: {"don": [], "con_nua": 0, "so_don": 0}):
		r = tv._lich_su("KH-GIA-1", "0900000001")
		la("có hồ sơ, chưa có hoá đơn, chưa nối Pancake", (r["chua_mo"], r["loi"], r["don"]), (True, False, []))


@ca("v731 nút Xem thêm (don_them): khách lấy theo phiên đăng nhập, không nhận mã khách từ trình duyệt; chưa đăng nhập thì từ chối; trang sau không gọi Pancake; vị trí rác về trang hai")
def _():
	tv = _tv()
	import inspect
	la("chỉ nhận vị trí bắt đầu", list(inspect.signature(tv.don_them).parameters), ["bat_dau"])
	goi = []

	def trang(kh, bd, pk):
		goi.append((kh, bd, pk))
		return {"don": [{"khoa": "k21"}], "con_nua": 0, "so_don": 21}

	def pk_cam(*a, **k):
		raise AssertionError("trang sau không được gọi Pancake")
	dn = types.SimpleNamespace(_sdt_noi_dia=lambda so: so, _don_pancake=pk_cam)
	chung = [um.patch.object(tv, "_khong_cache", lambda: None), um.patch.object(tv, "_dn", lambda: dn), um.patch.object(tv, "cfg", lambda: _D(pancake_shop_id="CUA-HANG-GIA")),
		um.patch.object(tv, "key", lambda c, f: "khoa-gia"), um.patch.object(ls, "trang", trang),
		um.patch.object(tv, "_khach_cua_so", lambda so: ({"name": "KH-GIA-1"} if so == "0900000001" else None, ""))]
	import frappe
	cu = getattr(frappe.utils, "cint", None)
	frappe.utils.cint = lambda v: int(v) if str(v).lstrip("-").isdigit() else 0
	for p in chung:
		p.start()
	try:
		with um.patch.object(tv, "_so_phien", lambda: ""):
			la("chưa đăng nhập", tv.don_them(20), {"ok": 0, "ly_do": "chua_dang_nhap"})
		with um.patch.object(tv, "_so_phien", lambda: "0900000001"):
			r = tv.don_them("20")
			la("trang hai của đúng khách trong phiên", (r["ok"], r["don"], r["don_con_nua"], goi[-1][:2]), (1, [{"khoa": "k21"}], 0, ("KH-GIA-1", 20)))
			tv.don_them("rác")
			tv.don_them(-5)
			la("vị trí rác không thành trang đầu", [g[1] for g in goi[-2:]], [1, 1])
		dung("chưa đăng nhập thì không đọc gì", all(g[0] == "KH-GIA-1" for g in goi))
	finally:
		for p in chung:
			p.stop()
		if cu is None:
			del frappe.utils.cint
		else:
			frappe.utils.cint = cu


@ca("v731 đơn Pancake mang số đơn hiển thị (ma_hien) cùng cách lấy với hoá đơn, để lịch sử ghép đúng")
def _():
	nguon = (GOC / "vagabond/dang_nhap.py").read_text(encoding="utf-8")
	dung("ma_hien theo display_id", '"ma_hien": str(o.get("display_id") or o.get("id") or "")' in nguon)
	hd = (GOC / "vagabond/ban_hang.py").read_text(encoding="utf-8")
	dung("hoá đơn lấy cùng cách", 'did = str(o.get("display_id") or o.get("id") or "")' in hd)


@ca("v731 trang thành viên chạy thật trong node (hanh_vi/thanh_vien_731.js): đơn tại cửa hàng, Xem thêm không lặp, lỗi mạng bấm lại được, Mua lại giữ màu")
def _():
	out = _node("thanh_vien_731.js")
	dung("đủ 8 ca", "8 ca đạt, 0 ca hỏng" in out)
