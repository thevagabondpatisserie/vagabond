# -*- coding: utf-8 -*-
"""v1200 Kiểm bánh cuối ngày (anh Việt chọn trọn ba đợt 29/12/2026): đếm kín, nối Nhận bánh, chỉ chỗ lệch.

Phép tính ở kiem_cuoi_ngay_thuan.py; bấm trên màn ở hanh_vi/dem_banh_1200.js và mot_man_don_hang_1090.js;
ghi thật trên ERPNext ở kiem_that/thu_kiem_cuoi_ngay_1200.py. Dữ liệu giả.
"""

import json
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import hom_nay_gd_thuan as H, kiem_banh, kiem_cuoi_ngay_thuan as T, kiem_kho  # noqa: E402
from vagabond.trang_don_thuan import dang_giao  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
O = kiem_kho.O_NHAP


def _nem(ham, *a):
	try:
		ham(*a)
	except ValueError:
		return True
	return False


@ca("v1200 đọc số đếm: trống là chưa đếm, 0 là đếm được không, số sai thì từ chối")
def _so():
	la("trống", [T.doc_so(x) for x in (None, "", "  ", True)], [None] * 4)
	la("số", [T.doc_so(x) for x in (0, "0", " 12 ", 9999)], [0, 0, 12, 9999])
	la("sai", [_nem(T.doc_so, x) for x in ("-1", "1.5", "10000", "ba", 1.5)], [True] * 5)
	la("tách cỡ", [T.tach_size(x) for x in ("Bánh A, size 12cm", "Bánh A size 16 cm (sỉ)", "Bánh B", None)],
		[("Bánh A", "12cm"), ("Bánh A (sỉ)", "16cm"), ("Bánh B", ""), ("", "")])


@ca("v1200 quầy: đếm xong bán tiếp không thành lệch, và tồn ngày mai bớt đúng phần bán sau lúc đếm")
def _quay():
	r = {"da_kiem": 1, "kiem_tay": 6, "da_ban": 4, "ban_luc_dem": 4, "dem_luc": "x", "co_the_ban": 6}
	la("chưa bán thêm", (kiem_kho.sau_dem(r), kiem_kho.ton_sang_mai(r)), (0, 6))
	r.update(da_ban=6, co_the_ban=4)
	la("bán thêm 2", (kiem_kho.sau_dem(r), kiem_kho.ton_sang_mai(r)), (2, 4))
	la("lệch tính tại lúc đếm", kiem_kho.tinh_lech(6, True, 4 + 2), 0)
	r.update(da_ban=3)
	la("bill huỷ sau khi đếm không làm số âm", kiem_kho.sau_dem(r), 0)
	la("đếm từ trước bản này (không giờ) thì như cũ", kiem_kho.ton_sang_mai({"da_kiem": 1, "kiem_tay": 6, "da_ban": 9, "co_the_ban": 1}), 6)
	la("chưa đếm thì theo số máy", kiem_kho.ton_sang_mai({"da_kiem": 0, "kiem_tay": 0, "co_the_ban": 5}), 5)


def _dong(**k):
	return dict({"ton_cu": 0, "ton_d2": 0, "ton_d1": 0, "sx": 10, "huy": 0, "da_dat": 0, "phat_sinh": 0, "don_khac": 0, "chua_roi": 0}, **k)


@ca("v1200 tủ Sales: đơn chưa ai chở thì bánh còn trong tủ; giữ chỗ và chờ chốt không trừ")
def _tu():
	don = [["1", "BA1", 2, 1], ["2", "BA1", 1, 1], ["3", "BA1", 1, 1], ["4", "BA1", 1, 3], ["5", "BA1", 4, 1]]
	vd = {"1": {"trang_thai": "Chờ giao", "roi_bep_luc": None}, "2": {"trang_thai": "Đã giao"}, "3": {"trang_thai": "Đang giao", "roi_bep_luc": "2026-12-29 10:00:00"}}
	la("đơn 1 và 5 còn trong tủ, 2 3 đã đi, 4 chưa có vận đơn nhưng khách đã nhận", T.chua_roi(don, vd, dang_giao), {"BA1": 6})
	hong = "Không giao được"
	di = [T.da_roi_tu(dict({"trang_thai": hong}, **k), 1, dang_giao) for k in ({"roi_bep_luc": "2026-12-29 10:00:00"}, {"kenh": "Ahamove", "tracking_url": "https://vi.du/1"}, {}, {"kenh": "Shipper nội bộ"})]
	la("không giao được: đã đi thì vẫn là đã rời tủ, chưa đi thì còn trong tủ", di, [True, True, False, False])
	v5 = [["6", "BA1", 1, 1]]
	for tt, ten in ((hong, "giao hỏng"), ("Đã giao", "sau đó giao được")):
		x = _dong(sx=5, da_dat=1, chua_roi=T.chua_roi(v5, {"6": {"trang_thai": tt, "roi_bep_luc": "2026-12-29 10:00:00"}}, dang_giao).get("BA1", 0), da_dem=1, dem_sx=4, dem_roi=1)
		la(ten + ": làm 5, đi 1, đếm 4 là khớp và mai còn 4", (T.lech_sales(x), [y[1] for y in kiem_banh.chuyen_ton(x, "2026-12-29", 1)]), (0, [0, 0, 4]))
	roi, v = "2026-12-29 10:00:00", lambda tt, r=None: {"pancake_id": 7, "trang_thai": tt, "roi_bep_luc": r}
	for ten, ds, mong in (("huỷ vận đơn sau khi bánh đi", [v("Huỷ", roi)], {}), ("huỷ vận đơn trước khi đi", [v("Huỷ")], {"BA1": 1}),
			("huỷ rồi lập vận đơn mới chưa đi", [v("Huỷ", roi), v("Chờ giao")], {"BA1": 1}), ("vận đơn mới đã đi, sau đó mới sửa vận đơn huỷ", [v("Đang giao", roi), v("Huỷ", roi)], {}),
			("vận đơn huỷ sửa sau vận đơn chờ", [v("Chờ giao"), v("Huỷ", roi)], {"BA1": 1}), ("trả về chờ giao sau khi đã đi", [v("Chờ giao", roi)], {}), ("không vận đơn", [], {"BA1": 1})):
		la(ten, T.chua_roi([["7", "BA1", 1, 1]], T.chon_van_don(ds), dang_giao), mong)
	d = _dong(da_dat=5, phat_sinh=1, chua_roi=4, giu_cho=2, cho_chot=1, huy=1)
	la("đã rời tủ", T.da_di(d), 3)
	la("không quá số đơn đã trừ", T.con_giu(_dong(da_dat=2, chua_roi=9)), 2)
	d.update(da_dem=1, dem_sx=7, dem_roi=3)
	la("tủ còn 7 là khớp", T.lech_sales(d), 0)
	d.update(dem_sx=6)
	la("thiếu 1", T.lech_sales(d), -1)
	d.update(chua_roi=2)
	la("đếm xong xe chở thêm 2: vẫn đúng thiếu 1", T.lech_sales(d), -1)
	la("chưa đếm thì không có lệch", T.lech_sales(_dong()), 0)


@ca("v1200 tủ Sales chuyển sang ngày mai: chưa đếm y như cũ, đã đếm theo số đếm từng ngày làm")
def _chuyen():
	d = _dong(ton_d1=3, sx=5, da_dat=4, chua_roi=1, nsx_d1="2026-12-28")
	la("chưa đếm: trừ hết đơn, lô cũ trước", [x[1] for x in kiem_banh.chuyen_ton(d, "2026-12-29", 4)], [0, 0, 4])
	d.update(da_dem=1, dem_d1=1, dem_sx=3, dem_roi=3)
	la("đã đếm 4, bớt 1 bánh của khách chưa lấy", [x[1] for x in kiem_banh.chuyen_ton(d, "2026-12-29", 4)], [0, 0, 3])
	la("bán thêm 2 sau chốt thì bớt tiếp 2", [x[1] for x in kiem_banh.chuyen_ton(d, "2026-12-29", 6)], [0, 0, 1])
	d.update(chua_roi=0)
	la("xe chở nốt sau lúc đếm: tổng không đổi", [x[1] for x in kiem_banh.chuyen_ton(d, "2026-12-29", 4)], [0, 0, 3])
	la("không bao giờ âm", [x[1] for x in kiem_banh.chuyen_ton(_dong(da_dem=1, dem_sx=0, da_dat=9), "2026-12-29", 9)], [0, 0, 0])


@ca("v1206 bánh vào tủ sau lúc đếm: bỏ số đếm cũ để đếm lại; ghi bù cho món đang dư thì giữ số đếm")
def _dem_cu():
	from types import SimpleNamespace as N
	from vagabond import kiem_cuoi_ngay as K

	class D(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__

		def set(self, k, v):
			self[k] = v

	def sales(cu, moi, tt="Dang ban"):
		goc = D(_dong(name="d1", da_dem=1, dem_roi=0, **cu))
		d = D(goc, **moi)
		K.bo_dem_cu_sales(D(dong=[d], tinh_trang=tt), N(dong=[goc]))
		return d.da_dem, [x[1] for x in kiem_banh.chuyen_ton(d, "2026-12-29", 0)][2]
	la("đếm 5, bếp làm thêm 3: đếm lại, mai 8 chứ không phải 5", sales({"sx": 5, "dem_sx": 5}, {"sx": 8}), (0, 8))
	la("đếm 8 đang dư 3, ghi bù Bếp làm: giữ số đếm, khớp", sales({"sx": 5, "dem_sx": 8}, {"sx": 8}), (1, 8))
	la("tồn hôm qua tăng sau lúc đếm cũng đếm lại", sales({"sx": 5, "dem_sx": 5}, {"ton_d1": 2})[0], 0)
	la("không đổi số vào thì món thiếu vẫn giữ số đếm", sales({"sx": 5, "dem_sx": 4}, {"huy": 0}), (1, 4))
	la("giảm số vào thì giữ số đếm", sales({"sx": 5, "dem_sx": 4}, {"sx": 3}), (1, 4))
	la("bảng đã chốt thì để yên", sales({"sx": 5, "dem_sx": 5}, {"sx": 8}, "Da chot")[0], 1)

	def quay(dem, them, **k):
		r = D(dict({"da_kiem": 1, "kiem_tay": dem, "dem_luc": "x", "nhap_1": 5, "da_ban": 0, "ban_luc_dem": 0}, **k))
		vao = r.nhap_1
		r.nhap_2 = them
		return K.bo_dem_cu_quay(r, vao), r.da_kiem
	la("quầy: đếm 5, nhận thêm 3", quay(5, 3), (True, 0))
	la("quầy: đếm 8, ghi bù đợt 3 cái", quay(8, 3), (False, 1))
	la("quầy: đã bán 2 sau lúc đếm vẫn nhận ra", quay(5, 3, da_ban=2), (True, 0))
	la("quầy: chưa đếm", quay(0, 3, da_kiem=0), (False, 0))


@ca("v1200 các ô phải đếm: một ngày làm một ô, nhiều ngày làm mỗi ngày một ô; đếm 0 vẫn là dấu vết của dòng")
def _lo():
	chu = lambda v: str(v)[8:10] + "/" + str(v)[5:7]
	la("một lô", T.cac_lo(_dong(), "2026-12-29", chu), [{"o": "dem_sx", "nhan": ""}])
	la("hai lô", T.cac_lo(_dong(ton_d1=2, nsx_d1="2026-12-28"), "2026-12-29", chu), [{"o": "dem_d1", "nhan": "Làm ngày 28/12"}, {"o": "dem_sx", "nhan": "Làm ngày 29/12"}])
	la("không có gì vẫn có một ô", len(T.cac_lo(_dong(sx=0), "2026-12-29", chu)), 1)
	dung("đã đếm 0 thì không xoá dòng", kiem_banh.co_dau_vet({"da_dem": 1}))
	dung("chưa đếm thì như cũ", not kiem_banh.co_dau_vet({}))


@ca("v1200 đơn trong ngày lưu trên bảng: không có tên hay số điện thoại khách, bỏ đơn huỷ")
def _don():
	dons = [{"id": 7, "status": 1, "bill_full_name": "Khách Giả", "items": [{"quantity": 2, "variation_info": {"display_id": "BA1"}}, {"quantity": 1, "variation_info": {"display_id": "BA1"}}, {"quantity": 1, "variation_info": {"display_id": "PK1"}}]},
		{"id": 8, "status": 6, "items": [{"quantity": 5, "variation_info": {"display_id": "BA1"}}]}]
	ds = T.don_cua_ngay(dons, lambda m: m.startswith("BA"), kiem_banh.BO_QUA_TT)
	la("chỉ mã, số, trạng thái", ds, [["7", "BA1", 3, 1]])
	la("đọc lại", T.doc_don(json.dumps(ds)), ds)
	la("hỏng thì rỗng", [T.doc_don(x) for x in ("", None, "{", '{"a":1}', '[[1,2]]')], [[]] * 5)


def _noi(so, noi, nhan):
	return T.noi_dot(dict({k: 0 for k in O}, **so), T.doc_noi(noi), nhan, O)


@ca("v1200 nối Nhận bánh: chạy lại không cộng thêm, sửa xoá thì đổi theo, không bao giờ đè ô quầy gõ tay")
def _nhan():
	so, noi, hoi = _noi({}, "", {1: 6, 2: 4})
	la("đợt vào đúng ô", (so["nhap_1"], so["nhap_2"], hoi), (6, 4, []))
	so2, noi2, _h = _noi(so, json.dumps(noi), {1: 6, 2: 4})
	la("chạy lại y nguyên", (so2, noi2), (so, noi))
	so3, noi3, _h = _noi(so, json.dumps(noi), {1: 5})
	la("sửa đợt 1, xoá đợt 2", (so3["nhap_1"], so3["nhap_2"], noi3["o"]), (5, 0, {"nhap_1": [1]}))
	so, noi, hoi = _noi({"nhap_1": 6}, "", {1: 6})
	la("quầy đã gõ tay, dù số bằng nhau: hỏi, không cộng, không nối", (so["nhap_1"], so["nhap_2"], noi["o"], hoi), (6, 0, {}, [1]))
	cung = T.tra_loi_chuyen(so, noi, 1, "nhap_1", O)
	s, n, h = _noi(so, json.dumps(cung), {1: 7})
	la("cùng chuyến: ô theo sổ nhận", (s["nhap_1"], s["nhap_2"], h), (7, 0, []))
	khac = T.tra_loi_chuyen(so, noi, 1, "", O)
	s, n, h = _noi(so, json.dumps(khac), {1: 6})
	la("chuyến khác: thêm ô mới, ô tay giữ nguyên", (s["nhap_1"], s["nhap_2"], h), (6, 6, []))
	s, n, h = _noi(s, json.dumps(n), {1: 6, 2: 3})
	la("đã trả lời thì đợt sau không hỏi lại", (s["nhap_3"], h), (3, []))
	bo = T.go_noi(T.doc_noi(json.dumps(n)), "nhap_2")
	s2, _n, h = _noi(dict(s, nhap_2=9), json.dumps(bo), {1: 6, 2: 3})
	la("quầy tự sửa ô đã nối: theo số tay, không kéo lại, không hỏi, không thêm ô khác", ([s2[k] for k in O], h), ([6, 9, 3, 0, 0, 0], []))
	s, n, h = _noi({}, "", {i: 1 for i in range(1, 9)})
	la("hơn sáu đợt thì gộp vào ô cuối, đủ tổng", (sum(s.values()), s["nhap_6"], h), (8, 3, []))
	day = {k: 1 for k in O}
	s, n, h = _noi(day, "", {1: 5})
	n = T.tra_loi_chuyen(day, n, 1, "", O)
	s, n, h = _noi(day, json.dumps(n), {1: 5})
	la("sáu ô đều gõ tay, bảo chuyến khác: thôi hỏi, không đè", (s, h), (day, []))


@ca("v1200 gợi ý nhầm cỡ, ghép ảnh phiếu đếm: chỉ điền sẵn chỗ chắc chắn")
def _goi_y():
	ds = [{"ma": "A12", "ten": "Bánh A, size 12cm", "lech": -1, "da_dem": 1}, {"ma": "A16", "ten": "Bánh A, size 16cm", "lech": 1, "da_dem": 1},
		{"ma": "A20", "ten": "Bánh A, size 20cm", "lech": 3, "da_dem": 1}, {"ma": "B16", "ten": "Bánh B, size 16cm", "lech": 1, "da_dem": 1}]
	la("cỡ lệch ngược, khớp số đứng trước", [x["size"] for x in T.nham_size("A12", ds)], ["16cm", "20cm"])
	la("không lệch thì không gợi ý", T.nham_size("A12", [dict(ds[0], lech=0)] + ds[1:]), [])
	o = [("A12", "dem_sx"), ("A16", "dem_d1"), ("A16", "dem_sx")]
	so, la_ = T.ghep_anh(o, {"dong": [{"stt": 1, "so": 4}, {"stt": "2", "so": 0}, {"stt": 3, "so": None}, {"stt": 9, "so": 5, "ten": "Bánh lạ"}, {"stt": None, "ten": " Bánh  viết tay ", "so": "2"}]})
	la("số", so, {"A12": {"dem_sx": 4}, "A16": {"dem_d1": 0}})
	la("dòng viết thêm", la_, [{"ten": "Bánh lạ", "so": 5}, {"ten": "Bánh viết tay", "so": 2}])
	la("hai số khác nhau cho một ô thì để trống", T.ghep_anh(o, {"dong": [{"stt": 1, "so": 4}, {"stt": 1, "so": 5}, {"stt": 1, "so": 4}]})[0], {})
	la("trả lời hỏng", [T.ghep_anh(o, x) for x in (None, [], {"dong": ["x"]}, {"dong": [{"stt": True, "so": 1}]})], [({}, [])] * 4)


@ca("v1200 dòng Kiểm bánh ở màn Hôm nay: lệch đã có lý do thì thôi nhắc, chưa có bảng thì bỏ dòng")
def _hom_nay():
	n = lambda **k: dict({"ten": "Sales", "chot": 1, "can": 10, "dem": 10, "lech": 0}, **k)
	la("xong", (T.tom_tat([n()])["mau"], T.tom_tat([n()])["chu"]), ("g", "Không lệch"))
	la("còn lệch", (T.tom_tat([n(), n(lech=2)])["mau"], T.tom_tat([n(), n(lech=2)])["chu"]), ("y", "2 món lệch"))
	la("chưa đếm", T.tom_tat([n(dem=0, chot=0)])["chu"], "Chưa đếm")
	la("không bảng", (T.tom_tat([]), T.tom_tat([n(can=0)]), H.kiem_banh(None, "x")), (None, None, None))
	d = H.kiem_banh(dict(T.tom_tat([n(dem=8)]), ngay="2026-12-28"), "2026-12-29")
	la("dòng", (d["mo"], d["ten"], d["chu"]), ("KBD", "Kiểm bánh cuối ngày hôm qua: đếm 8/10 món, 1/1 nơi đã chốt", "Đếm chưa đủ"))
	la("nằm ở thẻ Sales", [x["ma"] for x in H.bo_phan({"chat": 0}, None, d)[0]["dong"]], ["chat", "kiem_banh"])
	la("không có thì thẻ như cũ", [x["ma"] for x in H.bo_phan({"chat": 0})[0]["dong"]], ["chat"])


@ca("v1200 bấm thật tấm Đếm bánh: số máy không có trong câu trả lời của món chưa đếm, rời ô là lưu, không thay ô đang gõ")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/dem_banh_1200.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node: " + (r.stdout + r.stderr)[-1500:], r.returncode, 0)
	s = (GOC / "vagabond/trang/kiem-banh.js").read_text(encoding="utf-8")
	dung("ô Kiểm tay mở tấm đếm, không gõ tại chỗ cạnh ô CÒN", re.search(r'data-truong"\) === "kiem_tay"\) \{ moDem\(', s))
	h = (GOC / "vagabond/trang/kiem-banh.html").read_text(encoding="utf-8")
	la("hai nút ở hai tab", [h.count('id="kb-dem"'), h.count('id="kk-dem"'), h.count('id="kk-hoi"')], [1, 1, 1])


@ca("v1200 cửa phiếu đếm: món chưa đếm không kèm số máy, số đã bán hay số còn (dò câu trả lời thật)")
def _kin():
	from vagabond import kiem_cuoi_ngay as K

	import datetime
	d = _dong(ma_hang="BA1", ten_banh="Bánh A, size 12cm", ton_d1=3, nsx_d1=datetime.date(2026, 12, 28), da_dat=4)
	x = K._dong(True, d, datetime.date(2026, 12, 29))
	la("khoá", sorted(x), ["co", "hinh", "ket", "lo", "ma", "size", "ten"])
	la("không số", (x["ket"], [y["so"] for y in x["lo"]]), (None, [None, None]))
	d.update(da_dem=1, dem_d1=0, dem_sx=8, dem_roi=4)
	x = K._dong(True, d, datetime.date(2026, 12, 29))
	la("đếm rồi mới có", (x["ket"]["may"], x["ket"]["dem"], x["ket"]["lech"], [y["so"] for y in x["lo"]]), (9, 8, -1, [0, 8]))


@ca("v1200 trường mới: máy ghi, người không sửa tay trên Desk, mốc modified đã đẩy")
def _truong():
	for dt, ten in (("vagabond_kiem_kho_dong", ["dem_luc", "dem_boi", "ban_luc_dem", "ly_do_lech", "nguon_nhap"]),
			("kiem_banh_dong", ["chua_roi", "da_dem", "dem_cu", "dem_d2", "dem_d1", "dem_sx", "dem_roi", "dem_luc", "dem_boi", "ly_do_lech"]),
			("kiem_banh_ngay", ["don_trong_ngay"])):
		j = json.loads((GOC / "vagabond/vagabond/doctype" / dt / (dt + ".json")).read_text(encoding="utf-8"))
		co = {f["fieldname"]: f for f in j["fields"]}
		la(dt, [t for t in ten if not (co.get(t) or {}).get("read_only")], [])
		la(dt + " field_order", [t for t in ten if t not in (j.get("field_order") or ten)], [])
		dung(dt + " modified", j["modified"] >= "2026-12-29")


@ca("v1200 tủ Sales: không có quyền thì mọi cửa dừng TRƯỚC khi đọc bảng hay gọi máy đọc ảnh")
def _quyen():
	from unittest.mock import patch

	import frappe
	from vagabond import kiem_cuoi_ngay as K

	hoi, cham = [], []

	def khong(dt, ptype="read", *a, **k):
		hoi.append((dt, ptype))
		return False

	with patch.object(frappe, "has_permission", khong, create=True), patch.object(K, "_mo", lambda *a, **k: cham.append("bang") or {}), \
			patch.object(K, "_luot", lambda: cham.append("luot")), patch.object(K, "getdate", lambda *a: "2026-12-29"), \
			patch.object(frappe, "PermissionError", PermissionError, create=True):
		for ten, them in (("doc_phieu", {"anh": "/private/files/x.jpg"}), ("luu_dem", {"dong": '[{"ma":"BA1","so":null}]'}), ("luu_ly_do", {"ma_hang": "BA1"}),
				("phieu_dem", {}), ("cho_lech", {"ma_hang": "BA1"})):
			try:
				getattr(K, ten)("SALES", "2026-12-29", **them)
				loi = ""
			except Exception as e:
				loi = str(e)
			dung(ten + ": " + loi, "chưa có quyền" in loi)
	la("không đọc bảng, không tốn lượt", cham, [])
	la("cửa ghi hỏi quyền ghi", [x[1] for x in hoi], ["write"] * 3 + ["read"] * 2)


@ca("v1249 trang riêng Kiểm bánh, bán thành phẩm bánh ổ theo giao diện mới của app (giám đốc chê 30/12/2026, lần hai trong ngày)")
def _giao_dien():
	app = (GOC / "vagabond/public/js/bep/81-ui-b.js").read_text(encoding="utf-8").lower()
	for ten, goc in (("kiem-banh", "kb"), ("btp", "bt")):
		h = (GOC / ("vagabond/trang/%s.html" % ten)).read_text(encoding="utf-8")
		js = (GOC / ("vagabond/trang/%s.js" % ten)).read_text(encoding="utf-8")
		mau = dict(re.findall(r"--(muc|chu2|chu3|robin|robin-chu|xong|cho|loi):(#[0-9A-Fa-f]{6})", h))
		la(ten + " đủ bảng màu", len(mau), 8)
		la(ten + " màu nào cũng là màu của app", [k for k, v in mau.items() if v.lower() not in app], [])
		la(ten + " hết màu xanh và phông cũ", re.findall(r"(?i)#0d9488|#0f8a7e|#16a34a|#1d4ed8", h + js), [])
		dung(ten + " đầu màn có nút tròn lùi, tải lại", 'class="%s-back"' % goc in h and 'id="%s-tai"' % goc in h)
		dung(ten + " dùng phông của app", "/assets/vagabond/fonts/ui/be-vietnam-pro-vietnamese-400-normal.woff2" in h)
		la(ten + " không dùng hình cảm xúc thay biểu tượng", re.findall("[\U0001F300-\U0001FAFF]", h + js), [])
		la(ten + " không dùng hộp xổ của trình duyệt (luật 2b.2)", re.findall(r"<select|<option|createElement\(.select", h + js), [])
		la(ten + " tấm trượt không viết kiểu thẳng trong mã", js.count("cssText"), 0)


@ca("v1299 từ 20:00 món chưa đếm ở quầy: số Còn, Đã bán không rời máy chủ; đếm món nào hiện món đó (anh Việt chọn 31/12/2026)")
def _an_con():
	from datetime import datetime as D
	from types import SimpleNamespace as N
	from unittest.mock import patch

	class R(dict):
		__getattr__ = dict.get

	r = R(ma_hang="BA1", ton_dau=5, nhap_1=2, da_ban=3, co_the_ban=4, theo_doi=1)
	ngay, toi, trua = "2026-12-31", D(2026, 12, 31, 20, 0), D(2026, 12, 31, 19, 59, 59)
	an = lambda luc, chot=False, **k: kiem_kho.an_con(R(r, **k), ngay, luc, chot)
	la("19:59:59 còn hiện, 20:00 và 23:59 giấu", [an(x) for x in (trua, toi, D(2026, 12, 31, 23, 59))], [False, True, True])
	la("đã đếm thì hiện, kể cả đếm được 0", an(toi, da_kiem=1, kiem_tay=0), False)
	la("món không có số nào thì không cần đếm", an(toi, ton_dau=0, nhap_1=0, da_ban=0, co_the_ban=0), False)
	la("món bán lố ra số 0 vẫn giấu", an(toi, da_ban=7, co_the_ban=0), True)
	mai = D(2027, 1, 1, 9, 0)
	la("phiếu hôm qua: mở lại thì giấu, đã chốt thì xem được", (an(mai), an(mai, True)), (True, False))
	la("chốt trong tối rồi vẫn giấu tới hết ngày", an(D(2026, 12, 31, 22, 0), True), True)
	la("phiếu ngày mai mở trước", kiem_kho.an_con(r, "2027-01-01", toi), False)

	doc = N(diem="TCV", ngay=ngay, tinh_trang=kiem_kho.TT_BAN)
	with patch.object(kiem_kho, "now_datetime", lambda: toi):
		o = kiem_kho._ra_dong(r, doc)
		la("câu trả lời không có số", (o["an_con"], o["co_the_ban"], o["da_ban"], o["ton_dau"]), (1, None, None, 5))
		la("không còn khoá nào mang số Còn hay Đã bán", [k for k, v in o.items() if v in (3, 4) and not isinstance(v, bool)], [])
		o = kiem_kho._ra_dong(R(r, da_kiem=1, kiem_tay=4), doc)
		la("đếm xong hiện ngay", (o["an_con"], o["co_the_ban"], o["da_ban"]), (0, 4, 3))
	with patch.object(kiem_kho, "now_datetime", lambda: trua):
		la("ban ngày như cũ", (kiem_kho._ra_dong(r, doc)["co_the_ban"], kiem_kho.ma_an_con("Q", ngay)), (4, set()))


@ca("v1337 món đếm trước 18:00: tới giờ thì coi như chưa đếm, NVHTN giấu số Còn từ 18:00; lúc chốt hỏi lại một lần, đồng ý vẫn chốt được")
def _dem_som():
	import json
	from datetime import datetime as D
	from types import SimpleNamespace as N
	from unittest.mock import patch

	from vagabond import kiem_cuoi_ngay as K

	class R(dict):
		__getattr__ = dict.get

	ngay = "2026-12-31"
	r = R(ma_hang="BA1", ten_banh="Bánh Một", ton_dau=5, nhap_1=2, da_ban=3, co_the_ban=4, theo_doi=1, da_kiem=1, kiem_tay=6, ban_luc_dem=1, dem_luc="2026-12-31 10:18:24")
	luc = lambda h, m=0, d=31: D(2026, 12, d, h, m)
	som = lambda x, **k: kiem_kho.dem_som(R(r, **k), ngay, x)
	la("17:59 chưa nhắc, 18:00 nhắc", (som(luc(17, 59)), som(luc(18))), ("", "10:18"))
	la("đếm 17:59 là sớm, đúng 18:00 là cuối ngày", [som(luc(21), dem_luc="2026-12-31 " + x) for x in ("17:59:59", "18:00:00", "19:14:17")], ["17:59", "", ""])
	la("giờ dạng datetime", som(luc(21), dem_luc=luc(10, 18)), "10:18")
	la("đếm bản cũ không có giờ, món chưa đếm, món không có số nào: không nhắc", (som(luc(21), dem_luc=None), som(luc(21), da_kiem=0),
		som(luc(21), ton_dau=0, nhap_1=0, da_ban=0, kiem_tay=0)), ("", "", ""))
	la("phiếu hôm qua không mời đếm lại", kiem_kho.dem_som(r, ngay, D(2027, 1, 1, 21, 0)), "")
	la("đếm trước nửa đêm cho phiếu hôm nay", som(luc(21), dem_luc="2026-12-30 22:00:00"), "22:00")

	la("giờ riêng", [kiem_kho.gio_an(x) for x in ("NVHTN", "nvhtn", "TCV", None)], [18, 18, 20, 20])
	phieu = lambda diem, tt=kiem_kho.TT_BAN: N(diem=diem, ngay=ngay, tinh_trang=tt)
	an = lambda diem, x, o=r: kiem_kho.an_con_phieu(o, phieu(diem), x)
	la("NVHTN 17:59, 18:00; District 1 19:59, 20:00", [an("NVHTN", luc(17, 59)), an("NVHTN", luc(18)), an("TCV", luc(19, 59)), an("TCV", luc(20))], [False, True, False, True])
	la("chưa đếm cũng theo giờ riêng", an("NVHTN", luc(18), R(r, da_kiem=0)), True)
	la("đếm lại rồi thì hiện", an("NVHTN", luc(19), R(r, dem_luc="2026-12-31 18:30:00")), False)

	with patch.object(kiem_kho, "now_datetime", lambda: luc(19)), patch.object(K, "now_datetime", lambda: luc(19)):
		o = kiem_kho._ra_dong(r, phieu("NVHTN"))
		la("dòng: còn mỗi giờ đếm cũ", [o[k] for k in ("an_con", "co_the_ban", "da_ban", "da_kiem", "kiem_tay", "lech", "sau_dem", "dem_luc", "dem_som")], [1, None, None, 0, 0, 0, 0, "", "10:18"])
		dong = [{"ma": "BA1", "ket": {"dem": 6}, "lo": [{"o": "kiem_tay", "so": 6}]}]
		K._giau_dem_som(R(diem="NVHTN", ngay=ngay, tinh_trang=kiem_kho.TT_BAN, dong=[r]), dong)
		la("tấm Đếm bánh: như chưa đếm", dong, [{"ma": "BA1", "ket": None, "dem_lai": "10:18", "lo": [{"o": "kiem_tay", "so": None}]}])
		dong = [{"ma": "BA1", "ket": {"dem": 6}, "lo": [{"o": "kiem_tay", "so": 6}]}]
		K._giau_dem_som(R(diem="TCV", ngay=ngay, tinh_trang=kiem_kho.TT_BAN, dong=[r]), dong)
		la("District 1 lúc 19:00 chưa giấu", dong[0]["ket"], {"dem": 6})
	la("tồn ngày mai không đổi phép: số đếm trừ phần bán sau", kiem_kho.ton_sang_mai(r), 4)

	class Phieu(R):
		def save(self, **k):
			self["luu"] = 1

	def chot(x, dong_y=0, **k):
		p = Phieu(name="P", diem="NVHTN", ngay=ngay, tinh_trang=kiem_kho.TT_BAN, dong=[R(r, **k), R(r, ma_hang="BA2", dem_luc="2026-12-31 18:40:00")])
		p.__class__ = type("PhieuGhi", (Phieu,), {"__setattr__": lambda s, a, v: s.__setitem__(a, v)})

		class Dung(Exception):
			pass

		def het(*a):
			raise Dung()
		with patch.object(kiem_kho, "_chan_neu_khong_duoc_sua", lambda: None), patch.object(kiem_kho, "_lay_hoac_tao", lambda d, n: p), \
				patch.object(kiem_kho, "_tinh_lai", lambda d: False), patch.object(kiem_kho, "now_datetime", lambda: x), patch.object(kiem_kho, "getdate", lambda v=None: str(v or ngay)), \
				patch.object(kiem_kho, "_ten_hang", lambda ds: {}), patch.object(kiem_kho, "add_days", het), patch.object(kiem_kho.frappe, "session", N(user="thu@x.invalid"), create=True):
			try:
				return kiem_kho.chot("NVHTN", ngay, dong_y), p.get("luu")
			except Dung:
				return "chot", p.get("luu")
	kq, luu = chot(luc(19, 59))
	la("hỏi lại, chưa ghi gì", (kq["hoi_lai"], kq["dem_lai"], luu), (1, 1, None))
	dung("chỉ kể món đếm sớm", kq["cau_hoi"].startswith("1 món đếm trước 18:00, chưa đếm lại: Bánh Một."))
	la("đồng ý thì chốt", chot(luc(19, 59), 1), ("chot", 1))
	la("đếm lại đủ thì chốt thẳng", chot(luc(19, 59), dem_luc="2026-12-31 19:10:00"), ("chot", 1))
	dung("trước 17:00 vẫn là câu hỏi chốt sớm như cũ", "chưa tới giờ đóng cửa" in json.dumps(chot(luc(16))[0], ensure_ascii=False))
	la("nhiều món thì kể ba tên", "A, B, C và 2 món khác." in kiem_kho.cau_dem_lai(["A", "B", "C", "D", "E"]), True)
	la("không có món nào thì không nhắc", kiem_kho.cau_dem_lai([]), "")
	la("đúng ba món", "A, B, C." in kiem_kho.cau_dem_lai(["A", "B", "C"]), True)


@ca("v1299 bấm trên màn Kiểm bánh của quầy: món đang giấu không có số Còn, phép tính, không lọt vào chip Còn hàng hay Hết")
def _an_con_man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/an_so_con_1296.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node: " + (r.stdout + r.stderr)[-1500:], r.returncode, 0)
