# -*- coding: utf-8 -*-
"""v1043 (anh Việt 25/12/2026): quà cho những đơn đặt đầu tiên của mùa.

Ca chốt: chia đúng số suất theo giờ đặt, chung đơn web và đơn Sales, có tính đơn cũ, bỏ đơn huỷ; đơn đã giữ suất
không bị đơn sớm hơn vào sau đẩy ra; ghi chú thêm đúng một lần và không mất chữ Sales đã gõ; web chỉ bỏ câu
nhắc quà. Phần chạm hệ thật ở kiem_that/thu_qua_don_dau_1043.py. Dữ liệu GIẢ."""
import json
import sys
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import google_merchant as gm  # noqa: E402
from vagabond import in_san_web as isw  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402
from vagabond import qua_don_dau as q  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402

MA = "BASS-THU-1"
MOC = 1798563600  # 30/12/2026 00:00 giờ Việt Nam


def _don(ma, luc, status=1, sl=1, hang=MA):
	return {"id": ma, "status": status, "inserted_at": luc, "items": [{"quantity": sl, "variation_info": {"display_id": hang}}]}


def _moi(kq):
	return [p for p, _luc in kq["moi"]]


@ca("v1043 chia suất: xếp theo giờ đặt, đơn thứ 151 không được, đơn huỷ, đơn xoá và đơn không có hộp không tính; hơn 100 đơn vẫn đủ")
def _():
	dons = [_don("D%03d" % i, MOC - 100000 + i) for i in range(160)][::-1]
	dons += [_don("HUY", MOC - 200000, 6), _don("XOA", MOC - 200000, 7), _don("KHAC", MOC - 200000, hang="BASS-THU-2"), _don("KHONG", MOC - 200000, sl=0)]
	kq = q.chon(dons, set(), MA, 150, MOC)
	la("đúng 150 đơn sớm nhất", _moi(kq), ["D%03d" % i for i in range(150)])
	la("đơn mới chưa xác nhận vẫn tính", _moi(q.chon([_don("A", MOC - 5, 0)], set(), MA, 150, MOC)), ["A"])


@ca("v1043 hạn đặt: 23:59:59 ngày 29/12 được, 00:00 ngày 30/12 thì không; giờ đặt không đọc được thì không hứa quà; để trống hạn là không hạn")
def _():
	la("mốc hạn đúng nửa đêm giờ Việt Nam", q.unix_tu_iso("2026-12-29T17:00:00"), MOC)
	dons = [_don("KIP", "2026-12-29T16:59:59"), _don("TRE", "2026-12-29T17:00:00"), _don("HONG", "")]
	la("có hạn", _moi(q.chon(dons, set(), MA, 150, MOC)), ["KIP"])
	la("không hạn", _moi(q.chon(dons, set(), MA, 150, None)), ["KIP", "TRE"])


@ca("v1043 đơn web tính giờ khách bấm gửi, một đơn không đếm hai lần")
def _():
	dons = [_don("SALES", MOC - 50), _don("WEB", MOC - 10), _don("WEB", MOC - 10)]
	la("web gửi trước", _moi(q.chon(dons, set(), MA, 1, MOC, {"WEB": MOC - 60})), ["WEB"])
	la("đủ hai đơn", _moi(q.chon(dons, set(), MA, 5, MOC, {"WEB": MOC - 60})), ["WEB", "SALES"])


@ca("v1043 giữ suất: đơn đã được tặng không bị đẩy ra; huỷ đơn hoặc bỏ hộp thì suất sang đơn đang chờ; đơn vắng mặt chưa bị trả suất; chạy lại không đổi gì")
def _():
	dons = [_don("CU", MOC - 90), _don("GIU", MOC - 50), _don("CHO", MOC - 40)]
	kq = q.chon(dons, {"GIU"}, MA, 1, MOC)
	la("đơn sớm hơn vào sau không đẩy đơn đã hứa", (_moi(kq), kq["tra"]), ([], []))
	kq = q.chon([_don("GIU", MOC - 50, 6), _don("CHO", MOC - 40)], {"GIU"}, MA, 1, MOC)
	la("huỷ thì trả suất cho đơn chờ", (_moi(kq), kq["tra"]), (["CHO"], ["GIU"]))
	kq = q.chon([_don("GIU", MOC - 50, hang="KHAC"), _don("CHO", MOC - 40)], {"GIU"}, MA, 1, MOC)
	la("bỏ hộp khỏi đơn cũng trả suất", (_moi(kq), kq["tra"]), (["CHO"], ["GIU"]))
	kq = q.chon([_don("CHO", MOC - 40)], {"GIU"}, MA, 1, MOC)
	la("vắng mặt vẫn giữ suất, chờ soát", (_moi(kq), kq["tra"], kq["vang"]), ([], [], ["GIU"]))
	la("chạy lại", _moi(q.chon(dons, {"CU", "GIU", "CHO"}, MA, 150, MOC)), [])
	la("hạ số đơn xuống dưới số đã tặng không thu lại", (q.chon(dons, {"CU", "GIU"}, MA, 1, MOC)["tra"], _moi(q.chon(dons, {"CU", "GIU"}, MA, 1, MOC))), ([], []))
	la("đã tặng nhiều hơn số khai, còn nhiều đơn chờ", _moi(q.chon(dons + [_don("C%d" % i, MOC - 9) for i in range(4)], {"CU", "GIU", "CHO"}, MA, 1, MOC)), [])


@ca("v1043 dòng ghi chú: thêm một lần, giữ chữ Sales, câu Sales gõ tay thì không thêm; gỡ chỉ gỡ dòng máy viết")
def _():
	d = q.dong_ghi(" khăn  bandana ")
	la("câu", d, "Tặng khăn bandana")
	la("trống", (q.them_dong(None, d), q.them_dong(" ", d)), (d, d))
	mot = q.them_dong("Giao cổng sau", d)
	la("nối dưới", mot, "Giao cổng sau\nTặng khăn bandana")
	la("lần hai không thêm", q.them_dong(mot, d), mot)
	tay = "nhớ TẶNG khăn bandana màu đỏ"
	la("câu gõ tay", (q.them_dong(tay, d), q.go_dong(tay, d)), (tay, tay))
	la("gỡ", (q.go_dong(mot, d), q.go_dong("a\n\nb", d)), ("Giao cổng sau", "a\n\nb"))


class _Suat(types.SimpleNamespace):
	def db_set(self, k, v=None):
		for a, b in (k if isinstance(k, dict) else {k: v}).items():
			setattr(self, a, b)


def _chay(don, tt=q.GIU, gc=q.CHO_GHI):
	viet, tra = [], []
	kho = dict(don) if don else None

	def ghi(p, than):
		viet.append(than)
		kho.update(than)

	d = _Suat(mua="M", pancake_id="P", trang_thai=tt, ghi_chu=gc, lan_loi=2)
	with patch.object(q, "_doc", lambda p: kho and dict(kho)), patch.object(q, "_viet", ghi), \
			patch.object(q, "_tra_suat", lambda m, p, o: tra.append(p)):
		q._mot_don(d, "Tặng khăn bandana", MA)
	return viet, tra, d.ghi_chu


@ca("v1043 viết lên đơn: hai ô ghi chú, đọc bản mới nhất; đã có thì không gọi ghi; đơn đã giao để yên; đơn vừa huỷ thì trả suất chứ không ghi")
def _():
	o = dict(_don("P", 1), note="Sales vừa gõ", note_print="")
	la("ghi đủ hai ô", _chay(o), ([{"note": "Sales vừa gõ\nTặng khăn bandana", "note_print": "Tặng khăn bandana"}], [], q.DA_GHI))
	co = dict(o, note="Tặng khăn bandana", note_print="Tặng khăn bandana")
	la("đã có", _chay(co), ([], [], q.DA_GHI))
	la("đã giao", _chay(dict(o, status=3)), ([], [], q.KHONG_CAN))
	la("vừa huỷ", _chay(dict(o, status=6))[:2], ([], ["P"]))
	la("không còn đơn", _chay(None)[:2], ([], ["P"]))
	la("gỡ", _chay(dict(co, note="A\nTặng khăn bandana"), q.TRA, q.CHO_GO), ([{"note": "A", "note_print": ""}], [], q.DA_GO))


@ca("v1043 Codex 1: đơn Pancake vừa có người sửa thì chờ yên mới viết; viết xong bị ghi đè mất dòng quà thì coi là chưa xong; chữ Sales còn nguyên")
def _():
	gio = 1798000000
	la("vừa sửa, vừa qua mốc, không có giờ, giờ máy lệch", [q.dang_sua({"updated_at": x}, gio) for x in (gio - 599, gio - 600, None, gio + 30)], [True, False, False, True])
	kho, viet = dict(_don("P", 1), note="cổng trước", note_print="", updated_at=gio - 10), []
	d = _Suat(mua="M", pancake_id="P", trang_thai=q.GIU, ghi_chu=q.CHO_GHI, lan_loi=0)

	def ghi(p, than):
		viet.append(than)
		kho.update(than)

	with patch.object(q, "_doc", lambda p: dict(kho)), patch.object(q, "_viet", ghi), patch.object(q.time, "time", lambda: gio):
		q._mot_don(d, "Tặng khăn bandana", MA)
		la("Sales đang sửa thì chưa viết, vẫn chờ, không tính là lỗi", (viet, d.ghi_chu, d.lan_loi), ([], q.CHO_GHI, 0))
		kho.update(note="cổng sau", updated_at=gio - 700)
		q._mot_don(d, "Tặng khăn bandana", MA)
		la("đơn yên thì giữ chữ mới của Sales", (kho["note"], d.ghi_chu), ("cổng sau\nTặng khăn bandana", q.DA_GHI))
		d.ghi_chu = q.CHO_GHI
		kho.update(note="", note_print="")
		with patch.object(q, "_viet", lambda p, than: kho.update(note="Sales lưu đè")):
			nem("bị ghi đè ngay sau khi viết", lambda: q._mot_don(d, "Tặng khăn bandana", MA), ValueError)
		la("vẫn chờ ghi", d.ghi_chu, q.CHO_GHI)
		q._mot_don(d, "Tặng khăn bandana", MA)
		la("lượt sau đủ cả hai", kho["note"], "Sales lưu đè\nTặng khăn bandana")


@ca("v1043 Codex 1: đơn ERP đọc và nối dòng quà trong cùng một lần khoá, chữ Sales lưu sau lúc máy đọc đơn vẫn còn")
def _():
	from vagabond import cua_don as C

	ma, ghi = "VGB2701E0001", []
	o = dict(_don(ma, 1), note="cổng trước", note_print="")
	so = {"cu": dict(o), "moi": dict(o, note="cổng sau")}
	doc = lambda dt, ten, for_update=False: types.SimpleNamespace(name=ten, du_lieu=json.dumps(so["moi" if for_update else "cu"]), giao_luc=None)  # noqa: E731
	d = _Suat(mua="M", pancake_id=ma, trang_thai=q.GIU, ghi_chu=q.CHO_GHI, lan_loi=0)
	dung("mã đơn ERP", C.la_ma(ma))
	with patch.object(q, "_doc", lambda p: dict(o)), patch.object(q, "_viet", lambda *a: ghi.append("PUT")), \
			patch.object(C.frappe.db, "sql", lambda *a, **k: [(ma,)], create=True), patch.object(C.frappe, "get_doc", doc, create=True), \
			patch.object(C, "_dung", lambda cu, than, giao: (dict(cu, **than), None)), patch.object(C, "_ghi", lambda d, moi, giao: ghi.append(moi["note"])), \
			patch.object(C, "_doi", lambda d: None):
		q._mot_don(d, "Tặng khăn bandana", MA)
		la("một lần ghi, giữ chữ mới nhất", (ghi, d.ghi_chu), (["cổng sau\nTặng khăn bandana"], q.DA_GHI))
		so["moi"].update(note="Tặng khăn bandana", note_print="Tặng khăn bandana")
		ghi.clear()
		q._mot_don(d, "Tặng khăn bandana", MA)
		la("đã có thì không ghi", ghi, [])


@ca("v1043 Codex 2: suất được cấp lại trong lúc việc nền chờ khoá thì việc nền làm theo bản mới, không gỡ nhầm")
def _():
	lam = []
	cu = _Suat(name="S", mua="M", pancake_id="P", trang_thai=q.TRA, ghi_chu=q.CHO_GO, lan_loi=0)
	moi = _Suat(name="S", mua="M", pancake_id="P", trang_thai=q.GIU, ghi_chu=q.CHO_GHI, lan_loi=0)
	f = q.frappe
	with patch.object(f, "get_doc", lambda dt, ten, for_update=False: moi if for_update else cu, create=True), \
			patch.object(f, "get_all", lambda *a, **k: ["S"], create=True), patch.object(f.db, "sql", lambda *a, **k: [("S",)], create=True), \
			patch.object(f.db, "commit", lambda: None, create=True), patch.object(f.db, "rollback", lambda: None, create=True), \
			patch.object(f.db, "get_value", lambda dt, ten, cot, **k: "S" if cot == "name" else types.SimpleNamespace(qua_ten="khăn", qua_ma_hang=MA, qua_mon=""), create=True), \
			patch.dict(sys.modules, {"vagabond.pancake_nhip": types.SimpleNamespace(con_nghi=lambda: False)}), \
			patch.object(sys.modules["vagabond"], "pancake_nhip", types.SimpleNamespace(con_nghi=lambda: False), create=True), \
			patch.object(q, "_mot_don", lambda d, dong, hang, mon: lam.append((d.trang_thai, d.ghi_chu))):
		q.ghi_chu("M")
		la("việc nền thấy bản mới", lam, [(q.GIU, q.CHO_GHI)])
		dung("mọi chỗ đọc dòng suất đều có khoá", q._lay("M", "P") is moi)


@ca("v1043 Codex 3: đơn huỷ còn dòng quà được mở lại lúc đã hết suất thì gỡ dòng quà; được cấp lại suất thì giữ; còn huỷ thì để yên")
def _():
	A, B = _don("A", MOC - 90), _don("B", MOC - 50)
	la("mở lại, suất đã sang B", (_moi(q.chon([A, B], {"B"}, MA, 1, MOC)), q.mo_lai([A, B], {"A"}, [])), ([], ["A"]))
	la("mở lại, được cấp lại", q.mo_lai([A, B], {"A"}, ["A"]), [])
	la("còn huỷ, đơn không nợ dòng quà", q.mo_lai([dict(A, status=6), B], {"A"}, []), [])
	la("mở lại mà bỏ hộp cũng gỡ", q.mo_lai([_don("A", MOC, hang="KHAC")], {"A"}, []), ["A"])
	co = dict(A, note="x\nTặng khăn bandana", note_print="Tặng khăn bandana")
	la("gỡ khi đơn lại bị huỷ thì nhớ còn dòng quà", _chay(dict(co, status=6), q.TRA, q.CHO_GO), ([], [], q.CON_DONG))

	def tra(o, gc):
		d = _Suat(trang_thai=q.GIU, ghi_chu=gc, lan_loi=3, save=lambda **k: None)
		with patch.object(q, "_lay", lambda m, p: d):
			q._tra_suat("M", "A", o)
		return d.ghi_chu

	huy, bo = dict(A, status=6), _don("A", MOC, hang="KHAC")
	la("trả suất vì huỷ", [tra(huy, x) for x in (q.DA_GHI, q.CHO_GHI, q.KHONG_CAN)], [q.CON_DONG, q.CON_DONG, q.KHONG_CAN])
	la("trả suất vì bỏ hộp", [tra(bo, x) for x in (q.DA_GHI, q.CHO_GHI, q.KHONG_CAN)], [q.CHO_GO, q.CHO_GO, q.KHONG_CAN])
	la("đơn không còn", tra(None, q.DA_GHI), q.KHONG_CAN)

	def soat(o, gc=q.CON_DONG):
		d = _Suat(trang_thai=q.TRA, ghi_chu=gc, lan_loi=3)
		with patch.object(q, "_lay", lambda m, p: d), patch.object(q, "_doc", lambda p: o):
			q._soat_vang("M", "A", MA)
		return d.ghi_chu

	la("rời danh sách mùa: mở lại thì gỡ, còn huỷ thì chờ, mất đơn thì thôi", [soat(A), soat(huy), soat(None), soat(A, q.DA_GO)], [q.CHO_GO, q.CON_DONG, q.KHONG_CAN, q.DA_GO])


@ca("v1043 web: còn suất và còn hạn thì giữ câu quà; đủ suất hoặc hết hạn thì bỏ đúng câu đó, khối khác nguyên vẹn; khối chỉ nói về quà thì ẩn")
def _():
	la("còn", (q.con_qua(150, 149, MOC, MOC - 1), q.con_qua(150, 150, MOC, MOC - 1), q.con_qua(150, 0, MOC, MOC), q.con_qua(150, 0, None, MOC)), (True, False, False, True))
	bn = {"id": "a", "loai": "thong_bao", "nhan": "Tết", "tieu_de": "Hộp Thử", "noi_dung": "Tặng khăn bandana cho 150 đơn đặt hàng đầu tiên trước 30/12/2026", "lien_ket": "#/x"}
	khac = {"id": "b", "tieu_de": "Khối khác", "noi_dung": "Câu một. Câu hai."}
	la("còn quà giữ nguyên", q.bo_qua_het([bn, khac], []), [bn, khac])
	ra = q.bo_qua_het([bn, khac], ["khăn bandana"])
	la("chỉ mất câu quà", ra, [dict(bn, noi_dung=""), khac])
	dung("không sửa bản gốc", "bandana" in bn["noi_dung"])
	la("câu khác trong đoạn còn", q.bo_cau("Nhận từ 05/01. Tặng Khăn Bandana hôm nay! Số lượng có hạn.\nDòng hai", "khăn bandana"), "Nhận từ 05/01. Số lượng có hạn.\nDòng hai")
	la("tiêu đề chỉ là quà", q.bo_qua_het([dict(bn, tieu_de="Tặng khăn bandana")], ["khăn bandana"]), [])


@ca("v1043 khai quà: thiếu mã, mã ngoài mùa, số đơn 0 đều báo; bỏ tên quà là ngừng tặng")
def _():
	la("đủ", q.loi_khai("khăn", MA, 150, [MA]), "")
	la("không khai", q.loi_khai(" ", "", 0, []), "")
	dung("thiếu mã", "Bánh được tặng" in q.loi_khai("khăn", "", 150, [MA]))
	dung("ngoài mùa", "chưa có trong bảng" in q.loi_khai("khăn", "X", 150, [MA]))
	dung("số 0", "lớn hơn 0" in q.loi_khai("khăn", MA, 0, [MA]))


@ca("v1161 thẻ Tạo đơn: còn suất và còn hạn thì có dòng quà kèm số còn lại; hết suất hoặc hết hạn thì ẩn, trừ đơn đang sửa đã giữ suất")
def _():
	mua = {"ten": " khăn  bandana ", "ma_hang": MA, "so_don": 150, "han": MOC}
	la("còn", q.dong_the(mua, 20, MOC - 1), {"ma_hang": MA, "ten": "Khăn bandana", "dong": "Tặng khăn bandana", "con": 130, "co_suat": 0, "mon": "", "ten_mon": "", "anh": ""})
	la("hết suất, hết hạn, không khai", [q.dong_the(mua, 150, MOC - 1), q.dong_the(mua, 1, MOC), q.dong_the(dict(mua, ten=""), 1, 1), q.dong_the(dict(mua, ma_hang=""), 1, 1)], [None] * 4)
	r = q.dong_the(mua, 151, MOC, True)
	la("đơn đang sửa đã giữ suất", (r["con"], r["co_suat"]), (0, 1))
	la("không khai hạn", q.dong_the(dict(mua, han=None), 0, MOC * 2)["con"], 150)


@ca("v1161 thẻ Tạo đơn: đọc suất hỏng thì vẫn mở được thẻ, chỉ thiếu dòng quà và có ghi lỗi")
def _():
	ghi = []

	def hong(*a, **k):
		raise RuntimeError("hỏng")

	gia = types.SimpleNamespace(get_all=hong, log_error=lambda **k: ghi.append(k["title"]), get_traceback=lambda: "x")
	with patch.object(q, "frappe", gia):
		la("rỗng", (q.cho_the("VGB-THU"), len(ghi)), ([], 1))


@ca("v1043 đổi tên thẻ: link cũ /in-season/eau-de-mui vẫn mở đúng hộp ở trang in sẵn và trang Google; link mơ hồ thì không đoán")
def _():
	moi = w.duong_dan_nhom('Hộp bánh dứa Tết 2027 "Eau de Mùi"')
	la("khoá mới", moi, "hop-banh-dua-tet-2027-eau-de-mui")
	la("link cũ", w.khoa_con_dung([moi, "banh-khac"], "eau-de-mui"), moi)
	la("đúng khoá", w.khoa_con_dung([moi], moi), moi)
	la("mơ hồ, một chữ, không trọn chữ, rỗng", [w.khoa_con_dung(ds, d) for ds, d in (([moi, "tui-eau-de-mui"], "eau-de-mui"), ([moi], "mui"), ([moi], "au-de-mui"), ([moi], ""))], ["", "", "", ""])
	ds = [{"ma": "H1", "gia": 5, "khoa_nhom": moi, "nguon": gm.NGUON_MUA, "ten": "H", "con": gm.CON}, {"ma": "H2", "gia": 9, "khoa_nhom": "", "nguon": gm.NGUON_MUA, "ten": "K", "con": gm.CON}]
	la("trang Google", ((gm.tim_theo_duong(ds, "eau-de-mui") or {}).get("ma"), gm.tim_theo_duong(ds, "khong-co")), ("H1", None))
	d = {"co": 1, "ten_mua": "Tết", "luat": {}, "mon": [], "nhom": [{"khoa": moi, "ten": "Hộp Thử", "sizes": [{"ma": "H1", "gia": 5, "con": 3, "het": 0}]}]}
	dung("trang in sẵn", "Hộp Thử" in isw.html_mua_chi_tiet(d, {"nhan": {}}, "eau-de-mui"))
	la("trang in sẵn, link lạ", isw.html_mua_chi_tiet(d, {"nhan": {}}, "khong-co"), "")


def _don_erp(*them):
	sp = {MA: {"ten": "Hộp Giả", "gia": 500000}, "KHAN": {"ten": "Khăn Giả", "gia": 60000}, "BANH": {"ten": "Bánh Giả", "gia": 100000}}
	return S.ap_than({}, {"items": [{"variation_id": MA, "quantity": 2}] + list(them), "note": "cổng trước"}, sp, {}), sp


@ca("v1161 khăn là một món: thêm đúng một dòng giảm 100 phần trăm, khách không trả thêm đồng nào, chạy lại không thêm; gỡ thì về như cũ")
def _():
	o, sp = _don_erp({"variation_id": "BANH", "quantity": 1})
	cu = dict(o, note="cổng trước\nTặng khăn", note_print="Tặng khăn")
	p = S.ap_than(cu, q.than_mon(cu, True, "Tặng khăn", "KHAN", MA), sp, {})
	la("dòng quà", [(x["variation_id"], x["quantity"], x["total_discount"], x["is_bonus_product"], x["qua_cho"]) for x in p["items"][2:]], [("KHAN", 1, 60000, True, MA)])
	la("khách phải trả không đổi", (p["total_price_after_sub_discount"], p["con_thu"]), (o["total_price_after_sub_discount"], o["con_thu"]))
	la("thay dòng ghi chú cũ", (p["note"], p["note_print"]), ("cổng trước", ""))
	la("chạy lại", q.than_mon(p, True, "Tặng khăn", "KHAN", MA), {})
	g = S.ap_than(p, q.than_mon(p, False, "Tặng khăn", "KHAN", MA), sp, {})
	la("gỡ", ([x["variation_id"] for x in g["items"]], g["total_price"]), ([MA, "BANH"], o["total_price"]))
	la("gỡ lần nữa", q.than_mon(g, False, "Tặng khăn", "KHAN", MA), {})


@ca("v1161 Sales sửa đơn: màn không gửi lại, gửi đổi số hay gửi trùng thì khăn vẫn đúng một phần; khăn khách mua thêm vẫn tính tiền; bỏ hộp thì bỏ khăn")
def _():
	o, sp = _don_erp()
	p = S.ap_than(o, q.than_mon(o, True, "Tặng khăn", "KHAN", MA), sp, {})
	xem = lambda items: [(x["variation_id"], x["quantity"], x["total_discount"]) for x in S.ap_than(p, {"items": items}, sp, {})["items"]]  # noqa: E731
	hop, qua = {"variation_id": MA, "quantity": 3}, {"variation_id": "KHAN", "quantity": 4, "is_bonus_product": True, "discount_each_product": 100, "is_discount_percent": True}
	la("thẻ không biết có khăn", xem([hop]), [(MA, 3, 0), ("KHAN", 1, 60000)])
	la("gửi lại đổi số", xem([hop, qua]), [(MA, 3, 0), ("KHAN", 1, 60000)])
	la("khách mua thêm", xem([hop, {"variation_id": "KHAN", "quantity": 2}]), [(MA, 3, 0), ("KHAN", 2, 0), ("KHAN", 1, 60000)])
	la("bỏ hộp", xem([{"variation_id": "BANH", "quantity": 1}, qua]), [("BANH", 1, 0)])
	la("đơn không có quà không đổi", S.giu_qua_mua([qua], o["items"]), [qua])


@ca("v1161 khai món quà: trùng bánh được tặng thì báo")
def _():
	dung("trùng", "phải khác" in q.loi_khai("khăn", MA, 5, [MA], MA))
	la("đúng, để trống", (q.loi_khai("khăn", MA, 5, [MA], "KHAN"), q.loi_khai("khăn", MA, 5, [MA])), ("", ""))
