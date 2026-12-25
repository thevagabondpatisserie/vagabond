"""v964 Mọi đơn thành đơn đặt trước ERP và nối YCSX (anh Việt 22/12/2026), tầng khung.

Phép thuần (don_ve_erp_thuan), hai chỗ không được trừ bánh hai lần (dat_banh), chỗ gọi sau
Vận đơn (van_don), hàm giao diện chạy bằng node. Ghi phiếu đặt thật ở kiem_that/thu_don_ve_erp_964.
Dữ liệu giả."""

import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import don_ve_erp_thuan as t  # noqa: E402

GOC_JS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public", "js", "bep")


def _r(ma="A", qty=2, mr=None, sl=0, ngay="2026-12-24", ngay_yc=None, **k):
	return dict({"item_code": ma, "qty": qty, "delivery_date": ngay, "vgb_ycsx": mr, "vgb_ycsx_sl": sl,
		"vgb_ycsx_ngay": ngay_yc if ngay_yc else (ngay if mr else None)}, **k)


@ca("v964 việc cần làm theo trạng thái Pancake: đơn mới, đã xác nhận thì ghi; đã giao, đã hoàn thì đóng; huỷ thì huỷ; chưa có phiếu mà đã xong hay huỷ thì bỏ qua")
def _viec():
	la("bảng", [t.viec_can_lam(*x) for x in ((0, False, False), (1, True, False), (2, False, False), (3, True, False), (16, True, False),
		(5, True, False), (3, False, False), (6, True, True), (7, False, True))],
		["ghi", "ghi", "ghi", "dong", "dong", "dong", "bo_qua", "huy", "bo_qua"])


@ca("v964 dấu nội dung: đổi số, giá, giảm giá, ngày, khách thì khác; chạy lại y nguyên thì giống (không lập lại phiếu mỗi 5 phút)")
def _ky():
	goc = ([{"item_code": "A", "qty": 2, "rate": 100}], 0, "2026-12-24", "09")
	k = t.chu_ky(*goc)
	la("y nguyên, kiểu số khác", t.chu_ky([{"item_code": "A", "qty": 2.0, "rate": "100"}], None, "2026-12-24 00:00:00", "09"), k)
	for ten, khac in (("số", ([{"item_code": "A", "qty": 3, "rate": 100}],) + goc[1:]), ("giá", ([{"item_code": "A", "qty": 2, "rate": 90}],) + goc[1:]),
			("giảm", (goc[0], 5) + goc[2:]), ("ngày", goc[:2] + ("2026-12-25", "09")), ("khách", goc[:3] + ("08",))):
		dung("đổi " + ten, t.chu_ky(*khac) != k)


@ca("v964 đổi đơn: dấu YCSX theo món sang phiếu thay thế, giữ số lúc lên; bớt hẳn món đã lên thì báo")
def _mang():
	moi = [{"item_code": "A", "qty": 5}, {"item_code": "C", "qty": 1}]
	la("không mất món", t.mang_dau([_r("A", 2, "MR1", 2)], moi), False)
	la("giữ số cũ", (moi[0]["vgb_ycsx"], moi[0]["vgb_ycsx_sl"], moi[1].get("vgb_ycsx")), ("MR1", 2, None))
	la("mất món đã lên", t.mang_dau([_r("B", 1, "MR1", 1)], [{"item_code": "A"}]), True)
	la("mất món chưa lên không tính", t.mang_dau([_r("B", 1)], [{"item_code": "A"}]), False)
	hai = [{"item_code": "A", "qty": 1}, {"item_code": "A", "qty": 1}]
	t.mang_dau([_r("A", 1, "MR1", 1)], hai)
	la("hai dòng cùng mã, một dấu", [x.get("vgb_ycsx") for x in hai], ["MR1", None])


@ca("v964 số còn phải làm: chưa lên là cả dòng, tăng thêm là phần tăng, giảm là 0, dời ngày là cả dòng của ngày mới")
def _can():
	la("bảng", [t.can_them(x) for x in (_r(qty=3), _r(qty=3, mr="M", sl=2), _r(qty=1, mr="M", sl=2), _r(qty=3, mr="M", sl=3),
		_r(qty=3, mr="M", sl=3, ngay_yc="2026-12-23"))], [3, 1, 0, 0, 3])


@ca("v964 tình trạng YCSX của đơn: chưa, một phần, đủ, đổi số, đổi ngày, bớt món, huỷ sau khi lên; đơn không có món bếp làm thì trống")
def _tt():
	T = t.tinh_trang_ycsx
	la("bảng", [T([]), T([_r()]), T([_r(mr="M", sl=2), _r("B")]), T([_r(mr="M", sl=2)]), T([_r(qty=3, mr="M", sl=2)]),
		T([_r(mr="M", sl=2, ngay_yc="2026-12-20")]), T([_r()], mat_mon=1), T([_r(mr="M", sl=2)], huy=True), T([_r()], huy=True), T([], mat_mon=1)],
		["", "chua", "mot_phan", "du", "doi", "doi", "doi", "doi", "", "doi"])


@ca("v964 Codex #948: phiếu chia theo số thật: hạ số thì bỏ đơn không còn đủ, thêm số thì chia tiếp; phần đã có bánh sẵn tính vào; gửi lại y nguyên thì không đổi")
def _chia():
	a, b = _r(qty=2, name="a"), _r(qty=4, name="b")

	def chay(dang, ung, phu):
		bo, them = t.chia_lai(dang, ung, phu)
		return [r["name"] for r in bo], [r["name"] for r in them]
	la("đơn 2 và 4, hạ còn 1", chay([], [a, b], 1), ([], []))
	la("đủ 6", chay([], [a, b], 6), ([], ["a", "b"]))
	da = [dict(_r(qty=2, mr="M", sl=2, name="a"), phan=2), dict(_r(qty=4, mr="M", sl=4, name="b"), phan=4)]
	la("gửi y nguyên", chay(da, da, 6), ([], []))
	la("nháp hạ còn 2", chay(da, da, 2), (["b"], []))
	la("nháp tăng", chay(da[:1], da[:1] + [b], 6), ([], ["b"]))
	la("nháp tăng chưa đủ: phần đã chia không tính lại lần nữa", chay(da[:1], da[:1] + [b], 5), ([], []))
	la("đơn vừa tăng số sau khi lập nháp: giữ dấu cũ, phần thêm chờ", chay([dict(da[0], qty=5)], [dict(da[0], qty=5)], 2), ([], []))
	la("bù", [t.doc_bu(x) for x in ('{"S": ["A"], "_bu": {"A": 3, "B": -1}}', '{"S": ["A"]}', "hỏng", None, '{"_bu": [1]}')], [{"A": 3.0, "B": 0.0}, {}, {}, {}, {}])
	la("bù không lẫn vào danh sách đơn", t.doc_danh_sach('{"S": ["A"], "_bu": {"A": 3}}'), {"S": ["A"]})


@ca("v964 Codex #948: hai phiếu làm cho cùng một dòng đơn, huỷ phiếu nào chỉ mất phần phiếu đó; Đã báo bếp rồi huỷ cũng đúng phần")
def _hai_phieu():
	def sau(r, d):
		return dict(r, **d)

	def xem(r):
		return t.can_them(r), t.tinh_trang_ycsx([r]), t.cac_phieu(r)
	mot = sau(_r(qty=2), t.them_phieu(_r(qty=2), "M1", 99))
	la("phiếu đầu", xem(mot), (0, "du", ["M1"]))
	them = dict(mot, qty=5)
	la("khách thêm 3", xem(them), (3, "doi", ["M1"]))
	hai = sau(them, t.them_phieu(them, "M2", 99))
	la("phiếu sau làm phần thêm", (xem(hai), t.doc_phan(hai)[0]), ((0, "du", ["M1", "M2"]), {"M1": 2, "M2": 3}))
	la("huỷ phiếu đầu: thiếu 2", xem(sau(hai, t.bot_phieu(hai, "M1"))), (2, "mot_phan", ["M2"]))
	bo2 = sau(hai, t.bot_phieu(hai, "M2"))
	la("huỷ phiếu sau: thiếu 3", (xem(bo2), bo2["vgb_ycsx"]), ((3, "mot_phan", ["M1"]), "M1"))
	la("huỷ cả hai", xem(sau(bo2, t.bot_phieu(bo2, "M1"))), (5, "chua", []))
	bao = sau(them, t.chot_bao_bep(them))
	la("báo miệng phần thêm", xem(bao), (0, "du", ["M1"]))
	la("báo miệng rồi huỷ phiếu duy nhất", xem(sau(bao, t.bot_phieu(bao, "M1"))), (5, "chua", []))
	bot = sau(dict(hai, qty=3), t.chot_bao_bep(dict(hai, qty=3)))
	la("khách bớt còn 3, đã báo: trừ ở phiếu sau", (xem(bot), t.doc_phan(bot)[0]), ((0, "du", ["M1", "M2"]), {"M1": 2, "M2": 1}))
	la("rồi huỷ phiếu đầu: thiếu 2", xem(sau(bot, t.bot_phieu(bot, "M1")))[0], 2)
	bao3 = sau(dict(bao, qty=4), t.chot_bao_bep(dict(bao, qty=4)))
	la("bớt sau khi báo miệng: trừ phần báo miệng trước", t.doc_phan(bao3)[0], {"M1": 2, "_bao": 2})
	dua = sau(_r(qty=5), t.them_phieu(_r(qty=5), "M2", 3))
	la("phiếu đầu vừa bị huỷ lúc phiếu sau chờ khoá: phiếu 3 cái chỉ ghi 3, còn thiếu 2", (xem(dua), t.doc_phan(dua)[0]), ((2, "mot_phan", ["M2"]), {"M2": 3}))
	xen = sau(dict(bao, qty=7), t.them_phieu(dict(bao, qty=7), "M2", 99))
	la("có phiếu sau phần báo miệng: bớt vẫn trừ phần báo miệng trước", t.doc_phan(dict(xen, **t.chot_bao_bep(dict(xen, qty=5))))[0], {"M1": 2, "_bao": 1, "M2": 2})
	doi = dict(hai, delivery_date="2026-12-26")
	la("dời ngày: phiếu mới của ngày mới, không cộng phiếu ngày cũ", t.doc_phan(sau(doi, t.them_phieu(doi, "M3", 99)))[0], {"M3": 5})
	la("dời ngày rồi báo bếp", xem(sau(doi, t.chot_bao_bep(doi))), (0, "du", ["M1", "M2"]))


@ca("v964 phiếu lập tay: phủ đơn nhận trước, dừng ở đơn không phủ trọn; dòng đã đủ thì bỏ qua")
def _tay():
	rows = [_r(qty=2, name="1"), _r(qty=1, mr="M", sl=1, name="2"), _r(qty=3, name="3"), _r(qty=1, name="4")]
	la("5 cái", [r["name"] for r in t.chon_theo_so(rows, 5)], ["1", "3"])
	la("4 cái", [r["name"] for r in t.chon_theo_so(rows, 4)], ["1"])
	la("0 cái", t.chon_theo_so(rows, 0), [])


@ca("v964 gợi ý YCSX: gộp theo mã, bỏ mã bảng Kiểm bánh đã có (không cộng đôi), số lẻ làm tròn lên, nêu số đơn")
def _goi_y():
	ds = t.gop_goi_y([_r("A", 2, parent="S1"), _r("A", 1.5, parent="S2"), _r("K", 4, parent="S1"), _r("B", 1, "M", 1, parent="S1")], {"K"}, {"A": "Bánh A"})
	la("một dòng", [(d["ma_hang"], d["ten_banh"], d["can"], d["nguon"]["giai_thich"]) for d in ds], [("A", "Bánh A", 4, "2 đơn chưa lên YCSX")])


@ca("v964 danh sách đơn kèm phiếu: chữ hỏng, kiểu lạ không làm hỏng lượt lưu phiếu")
def _ds():
	la("đọc", [t.doc_danh_sach(x) for x in (None, "", "{hỏng", "[1]", '{"S1": ["A"], "S2": "A"}')], [{}, {}, {}, {}, {"S1": ["A"]}])


@ca("v964 Kiểm bánh không trừ hai lần: đếm giữ chỗ và mẻ đều loại phiếu sinh từ đơn Pancake; đổi phiếu đó không đo lại giữ chỗ")
def _khong_doi():
	from vagabond import dat_banh, kiem_banh

	hoi = {}

	def get_all(dtp, filters=None, **k):
		hoi.setdefault(dtp, filters)
		return []
	with um.patch.object(dat_banh.frappe, "get_all", get_all, create=True):
		dat_banh.dong_phieu_dat("2026-12-24")
	la("lọc phiếu Pancake", hoi["Sales Order"].get("vgb_pc_id"), ["is", "not set"])
	cau = []
	db = types.SimpleNamespace(sql=lambda q, *a, **k: cau.append(q) or [])
	with um.patch.object(dat_banh.frappe, "db", db, create=True), um.patch.object(dat_banh.frappe, "get_all", get_all, create=True), \
			um.patch("vagabond.banh_si.ngay_lam_cua_don", lambda *a: {}), um.patch("vagabond.banh_si.don_khong_tinh", lambda *a: set()):
		try:
			dat_banh.dong_tieu_thu("2026-12-24", "2026-12-25")
		except Exception:
			pass
	dung("câu mẻ loại phiếu Pancake", cau and "ifnull(s.vgb_pc_id, '') = ''" in cau[0])
	goi = []
	with um.patch.object(kiem_banh, "cap_nhat_giu_cho", lambda n: goi.append(n)), um.patch.object(dat_banh, "ngay_nhan_cua", lambda d: ["2026-12-24"] if d else []):
		kiem_banh.khi_doi_phieu_dat(Doi({"vgb_pc_id": "P1"}))
		la("phiếu Pancake", goi, [])
		kiem_banh.khi_doi_phieu_dat(Doi({"vgb_pc_id": None}))
		la("phiếu thường vẫn đo", goi, ["2026-12-24"])


@ca("v964 Vận đơn lưu xong mới tạo đơn đặt trước ERP; phần đó hỏng thì lượt đồng bộ Vận đơn vẫn trả kết quả, không báo lỗi")
def _sau_van_don():
	from vagabond import don_ve_erp, van_don

	viec = []

	def ruot(ngay, den=None, don=None, nha_khoa=None):
		don.append({"id": "P1"})
		viec.append("vd")
		return {"them": 1}
	db = types.SimpleNamespace(savepoint=lambda *a: None, commit=lambda: viec.append("commit"), rollback=lambda **k: viec.append("rollback"))

	def no(ds):
		viec.append(("erp", [o["id"] for o in ds]))
		raise RuntimeError("hỏng")
	import contextlib
	with um.patch.object(van_don, "_khoa_pancake", lambda cho: contextlib.nullcontext()), um.patch.object(van_don, "_dong_bo_pancake_ruot", ruot), \
			um.patch.object(van_don.frappe, "db", db, create=True), um.patch.object(van_don.frappe, "log_error", lambda **k: viec.append("log"), create=True), \
			um.patch.object(van_don.frappe, "get_traceback", lambda: "", create=True), um.patch.object(don_ve_erp, "dong_bo", no):
		la("kết quả", van_don._dong_bo_pancake("2026-12-24"), {"them": 1})
	la("thứ tự", viec, ["vd", "commit", ("erp", ["P1"]), "rollback", "log"])


@ca("v964 công tắc: hai đường lên đơn ERP không bật cùng lúc")
def _hai_cong_tac():
	from vagabond import hop_thu_thuan as ht

	la("bảng", [bool(ht.loi_hai_cong_tac_don(c)) for c in ({}, {"don_ve_erp": 1}, {"len_don_erp": 1}, {"don_ve_erp": 1, "len_don_erp": 1},
		{"don_ve_erp": 0, "len_don_erp": 1})], [False, False, False, True, False])


@ca("v964 màn: phiếu YCSX chỉ kèm đơn của món còn trong phiếu; chip YCSX đúng cho đơn đã giao, huỷ sau khi lên, chưa vào ERP; câu lỗi được thoát HTML")
def _js():
	from vagabond.khung.kiem_thu.thu_so_don_745 import _ham_js

	s4 = open(os.path.join(GOC_JS, "04-tao-phieu.js"), encoding="utf-8").read()
	s63 = open(os.path.join(GOC_JS, "63-don-dat-truoc.js"), encoding="utf-8").read()
	i = s63.index("var SDD_YC = [")
	ma = ("function h(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;');}\n" + _ham_js(s4, "donDatCuaPhieu") + s63[i:s63.index("];", i) + 2] + "\n" +
		"\n".join(_ham_js(s63, x) for x in ("sddYcKhoa", "sddYcTen", "sddYcChip", "sddKhoi", "sddDongXem", "sddKhoiErp")) + """
process.stdout.write(JSON.stringify({
 p: donDatCuaPhieu({ A: ['S1', 'S2'], B: ['S1'], C: ['S3'] }, [{ item_code: 'A' }, { item_code: 'B' }, { item_code: 'A' }]),
 bu: donDatCuaPhieu({ A: ['S1'], B: ['S1'] }, [{ item_code: 'A' }], { A: 3, B: 2 }),
 trong: [donDatCuaPhieu(null, [{ item_code: 'A' }]), donDatCuaPhieu({ A: ['S1'] }, [])],
 k: [{ tt: 'cho_giao', ycsx: 'chua' }, { tt: 'da_giao', ycsx: 'du' }, { tt: 'da_huy', ycsx: 'doi' }, { tt: 'da_huy', ycsx: 'chua' }, { tt: 'cho_giao', erp_loi: 'x', ycsx: 'du' }, { tt: 'cho_giao' }].map(sddYcKhoa),
 chip: [sddYcChip({ tt: 'da_huy', ycsx: 'doi' }), sddYcChip({ tt: 'cho_giao' })],
 khoi: sddKhoiErp({ tt: 'cho_giao', erp_loi: 'Món <b>', so: '' }), doi: sddKhoiErp({ tt: 'cho_giao', so: 'SO-1', ycsx: 'doi', ycsx_phieu: ['MR-1'] }), khong: sddKhoiErp({ tt: 'cho_giao' })
}));""")
	r = subprocess.run(["node", "-e", ma], capture_output=True, timeout=30)
	la("node", (r.returncode, r.stderr.decode()[-300:]), (0, ""))
	k = json.loads(r.stdout.decode())
	la("đơn kèm phiếu", json.loads(k["p"]), {"S1": ["A", "B"], "S2": ["A"]})
	la("phần có bánh sẵn chỉ của món còn trong phiếu", json.loads(k["bu"]), {"S1": ["A"], "_bu": {"A": 3}})
	la("không có gì thì rỗng", k["trong"], ["", ""])
	la("khoá", k["k"], ["chua", "", "doi", "", "loi", ""])
	dung("huỷ sau YCSX", "Huỷ sau YCSX" in k["chip"][0] and k["chip"][1] == "")
	dung("câu lỗi thoát HTML", "Món &lt;b>" in k["khoi"] and "data-sddbao" not in k["khoi"])
	dung("có nút báo bếp, số phiếu", 'data-sddbao="SO-1"' in k["doi"] and "MR-1" in k["doi"])
	la("đơn không thuộc ERP", k["khong"], "")
