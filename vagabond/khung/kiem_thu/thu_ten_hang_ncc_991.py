"""v991 một mã hàng, nhiều hãng: tên hàng nhà cung cấp trên đơn mua, phiếu nhập, hoá đơn.

Anh Việt chốt 23/12/2026: một mã cho mua, kho, công thức; hãng là tên hàng của nhà
cung cấp. Mọi tên, số trong ca là giả. Chỗ dễ sai: nhập kho gấp đôi vì hai hãng cùng
ghi "Hộp" mà khác cỡ; hoá đơn hãng này nối vào dòng phiếu của hãng kia; tách dòng làm
đơn vượt số đã duyệt; giá hãng này đặt cho hãng kia.
"""

import json
import unittest.mock as um

from vagabond import doi_chieu_mua as dc
from vagabond import duyet_ycmh as dy
from vagabond import gom_mua as gm
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_gop_dong_742 import _gia_lap, _khong_trung
from vagabond.khung.kiem_thu.thu_mua_hddt_227 import To
from vagabond.khung.kiem_thu.thu_viec_tu_dong_646 import _Don, _Dong, _Phieu

X, Y = "Kem sữa Hãng X 1L", "Kem sữa Hãng Y 500ml"


def _lua():
	return th.gom_lua_chon(
		[{"ma": "KEM", "ten": Y, "ncc": ["B"], "dvt": "Hộp 500ml"}],
		[{"ma": "KEM", "ten": X, "ncc": "A", "dvt": "Hộp", "cf": 1000, "gia": 100000, "ngay": "2026-12-20", "dvt_kho": "ML"},
			{"ma": "KEM", "ten": "KEM SỮA  hãng x 1l", "ncc": "A", "dvt": "Hộp", "cf": 1000, "gia": 90000, "ngay": "2026-12-01", "dvt_kho": "ML"},
			{"ma": "KEM", "ten": Y, "ncc": "B", "dvt": "Hộp", "cf": 500, "gia": 60000, "ngay": "2026-12-10", "dvt_kho": "ML"}],
		{"KEM": {"ML": 1, "Hộp": 1000, "Hộp 500ml": 500}}, {"KEM": "ML"})


@ca("v991 lựa chọn tên hàng: gộp ánh xạ với hoá đơn, lần mua gần nhất đứng đầu, giá theo đơn vị kho, đơn vị sai hệ số thì không dùng")
def _lua_chon():
	ds = _lua()["KEM"]
	la("hai tên, tên viết khác hoa thường không thành tên thứ ba", [(o["ten"], o["ncc"]) for o in ds], [(X, "A"), (Y, "B")])
	la("giá lần mới nhất", (ds[0]["gia"], ds[0]["ngay"], ds[0]["dvt"], ds[0]["he_so"]), (100.0, "2026-12-20", "Hộp", 1000))
	la("hoá đơn ghi Hộp 500 mà Món khai Hộp 1000: lấy đơn vị đã đối chiếu", (ds[1]["dvt"], ds[1]["he_so"], ds[1]["gia"]), ("Hộp 500ml", 500, 120.0))
	khac = th.gom_lua_chon([], [{"ma": "KEM", "ten": X, "ncc": "A", "dvt": "Hộp", "cf": 1000, "gia": 1, "ngay": "2026-01-01", "dvt_kho": "Gram"}],
		{"KEM": {"Hộp": 1000}}, {"KEM": "ML"})["KEM"][0]
	la("hoá đơn cũ khác đơn vị kho: giữ tên, bỏ giá và quy cách", (khac["ten"], khac["gia"], khac["dvt"]), (X, 0.0, ""))
	la("mặc định theo đúng nhà cung cấp", th.mac_dinh(ds, "B")["ten"], Y)
	la("nhà chưa từng bán thì không đoán", th.mac_dinh(ds, "C"), None)
	la("nhóm chưa có nhà cung cấp: lần mua gần nhất", th.mac_dinh(ds, "")["ten"], X)
	la("tìm phải đúng cả nhà cung cấp", (th.tim(ds, X, "B"), th.tim(ds, X.upper(), "A")["ten"]), (None, X))


@ca("v991 giá đặt: một tên thì theo giá mua chung (#825), từ hai tên thì theo giá của chính tên đó")
def _gia():
	ds = _lua()["KEM"]
	la("một tên", th.gia_mot_don_vi_kho(ds[0], ds[:1], 105), 105.0)
	la("hai tên", [th.gia_mot_don_vi_kho(o, ds, 105) for o in ds], [100.0, 120.0])
	la("tên chưa có giá: giá chung", th.gia_mot_don_vi_kho(dict(ds[0], gia=0), ds, 105), 105.0)
	la("không ghi tên: giá chung", th.gia_mot_don_vi_kho(None, ds, 105), 105.0)


@ca("v991 rải hai hãng lên các phiếu xin; đơn vị của hãng chỉ dùng khi ra số hộp chẵn")
def _rai():
	la("5000 + 1000, mua X 4000 và Y 2000", th.cat_phan([("r1", 5000), ("r2", 1000)], [(0, 4000), (1, 2000)]),
		[("r1", 0, 4000), ("r1", 1, 1000), ("r2", 1, 1000)])
	la("phần 0 bỏ qua", th.cat_phan([("r1", 10)], [(0, 0), (1, 10)]), [("r1", 1, 10)])
	ds = _lua()["KEM"]
	la("4000 ml là 4 hộp", th.don_vi_dat(4000, ds[0], "ML", 1, "ML"), (4.0, "Hộp", 1000))
	la("4200 ml không chẵn hộp thì giữ đơn vị phiếu xin", th.don_vi_dat(4200, ds[0], "ML", 1, "ML"), (4200.0, "ML", 1.0))
	la("Codex #971: phiếu xin theo Hộp 1000 mà hãng Y hộp 500, mua 750 ml: ghi 750 ml, không ghi 0,75 Hộp",
		th.don_vi_dat(750, ds[1], "Hộp", 1000, "ML"), (750.0, "ML", 1.0))
	la("phiếu xin đúng cỡ của hãng thì giữ số lẻ", th.don_vi_dat(1500, ds[0], "Hộp", 1000, "ML"), (1.5, "Hộp", 1000.0))
	la("theo Lít thì hãng nào cũng đúng", th.don_vi_dat(750, ds[1], "Lít", 1000, "ML"), (0.75, "Lít", 1000.0))
	la("không chọn hãng: như cũ", th.don_vi_dat(750, None, "Hộp", 1000, "ML"), (0.75, "Hộp", 1000.0))
	thung = dict(ds[0], ten="Kem Hãng X 12x1L")
	la("thùng 12 hộp ghi trong tên là đúng cỡ, thùng 6 hộp thì không",
		[th.dung_quy_cach(thung, "Thùng", cf, "ML") for cf in (12000, 6000)], [True, False])
	la("tên không ghi cỡ mà quy cách đã đối chiếu khác", th.dung_quy_cach({"ten": "Kem Hãng Z", "he_so": 500}, "Hộp", 1000, "ML"), False)
	trong = {"ten": "Kem Hãng Z", "he_so": 0}
	la("chưa biết quy cách, tên không ghi cỡ: không có gì để bác", th.dung_quy_cach(trong, "Hộp", 1000, "ML"), True)


@ca("v991 đọc cỡ trong tên hàng: chỉ hỏi khi tên ghi cỡ khác hệ số đang khai của đơn vị đóng gói")
def _co():
	la("12x1L", th.quy_cach_trong_ten("Kem 35% 12x1L"), {1000.0, 12000.0})
	la("0,5 lít", th.quy_cach_trong_ten("Kem 0,5 lít"), {500.0})
	la("35.1% không phải cỡ", th.quy_cach_trong_ten("Kem 35.1% béo"), set())
	dung("hộp 500 ml mà Món khai Hộp 1000", th.lech_quy_cach(Y, "Hộp", 1000, "ML"))
	la("đúng cỡ", th.lech_quy_cach(X, "Hộp", 1000, "ML"), False)
	la("thùng 12 hộp", th.lech_quy_cach("Kem 12x1L", "Thùng", 12000, "ML"), False)
	la("tên không ghi cỡ", th.lech_quy_cach("Kem sữa Hãng Z", "Hộp", 1000, "ML"), False)
	la("mua theo Kg", th.lech_quy_cach("Bột 500g", "Kg", 1000, "Gram"), False)
	la("kho đếm cái", th.lech_quy_cach("Hộp giấy 500ml", "Thùng", 50, "Cái"), False)


@ca("v991 mô tả dòng đơn mua có câu Hàng đặt, đổi tên thì thay chứ không chồng thêm, giữ nguyên mô tả cũ")
def _mo_ta():
	a = th.mo_ta_moi("Kem dùng cho mousse", X)
	dung("có tên", X in a and a.endswith("Kem dùng cho mousse"))
	b = th.mo_ta_moi(a, Y)
	la("chỉ còn tên mới", (X in b, Y in b, b.count(th.NHAN), b.endswith("Kem dùng cho mousse")), (False, True, 1, True))
	la("lưu lại không đổi", th.mo_ta_moi(b, Y), b)


def _chot(so, lua=None, ncc="A", ncc_chon=None, hop=False, kho=("K", "K")):
	dong = [dict(ten="r1", phieu="YC-1", ma="KEM", xin=5000, cf=1, uom="ML", dvt="ML", kho="K", ngay="2026-12-24", cong_ty="TV"),
		dict(ten="r2", phieu="YC-2", ma="KEM", xin=1000, cf=1, uom="ML", dvt="ML", kho="K", ngay="2026-12-25", cong_ty="TV")]
	for d, k in zip(dong, kho):
		d["kho"] = k
	if hop:
		for d in dong:
			d.update(cf=1000, uom="Hộp")
	k = 1000 if hop else 1
	phieu = {"YC-%d" % i: _Phieu("YC-%d" % i, [_Dong(name="r%d" % i, qty=q / k, ordered_qty=0, conversion_factor=k, item_code="KEM", item_name="Kem")])
		for i, q in ((1, 5000), (2, 1000))}
	don = []

	def moi(_dt):
		d = _Don()
		d.name = "PO-%d" % (len(don) + 1)
		don.append(d)
		return d

	with um.patch.object(gm, "_kiem_quyen", lambda: None), um.patch.object(gm, "dong_cho_gom", lambda ma=None: [dict(d) for d in dong]), \
			um.patch.object(gm, "_ncc_cua", lambda m: ({"KEM": ncc} if ncc else {}, {})), um.patch.object(gm, "_gia_anh", lambda m: ({"KEM": 105}, {})), \
			um.patch.object(th, "lua_chon", lambda m: _lua() if lua is None else lua), \
			um.patch.object(gm.frappe, "get_doc", lambda dt_, ten, **k: phieu[ten]), um.patch.object(gm.frappe, "new_doc", moi), \
			um.patch.object(gm.frappe.db, "exists", lambda *a, **k: True), \
			um.patch.object(gm.frappe.db, "rollback", lambda *a, **k: None, create=True), \
			um.patch.object(gm.frappe.utils, "strip_html", lambda x: x, create=True), um.patch.object(dy, "_ghi_vet", lambda *a: None):
		try:
			return gm.chot(ncc, json.dumps(so), ncc_chon, cho={d["ten"]: d["xin"] for d in dong}), don, phieu
		except Exception as e:
			return {"loi": str(e)}, don, phieu


@ca("v991 Chốt mua hai hãng của hai nhà: hai đơn, đúng hộp, đúng giá từng hãng, tổng đặt bằng đúng số duyệt")
def _chot_hai_hang():
	r, don, phieu = _chot([{"ma": "KEM", "sl": 4000, "ten": X, "ncc": "A"}, {"ma": "KEM", "sl": 2000, "ten": Y, "ncc": "B"}])
	la("không lỗi", r.get("loi"), None)
	la("hai đơn, nhà của nhóm trước", (r["cac_don"], [d.supplier for d in don]), (["PO-1", "PO-2"], ["A", "B"]))
	la("đơn A: 4 hộp 1L giá 100.000", [(x.qty, x.uom, x.rate, x.vgb_hang_mua, x.material_request_item) for x in don[0].items],
		[(4.0, "Hộp", 100000, X, "r1")])
	la("đơn B: 4 hộp 500ml giá 60.000 cho hai phiếu", [(x.qty, x.uom, x.rate, x.vgb_hang_mua, x.material_request_item) for x in don[1].items],
		[(4.0, "Hộp 500ml", 60000, Y, None)])
	la("phần của từng phiếu", don[1].items[0].vgb_gop_phieu, '[["r1", "YC-1", 1000.0], ["r2", "YC-2", 1000.0]]')
	la("duyệt đủ hai phiếu", [phieu[p].items[0].sl_duyet for p in ("YC-1", "YC-2")], [5000, 1000])
	la("tổng đặt theo đơn vị kho", sum(x.qty * x.conversion_factor for d in don for x in d.items), 6000)


@ca("v991 Chốt: tên lạ bị từ chối; nhóm chưa có nhà cung cấp mà đã chọn tên hàng thì không hỏi nữa; không gửi tên thì như cũ")
def _chot_khac():
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ten": "Hãng bịa", "ncc": "A"}])
	dung("từ chối tên lạ, không lập đơn", "không còn trong danh sách" in r.get("loi", "") and not don)
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ten": X, "ncc": "B"}])
	dung("đúng tên mà sai nhà cung cấp cũng từ chối", "loi" in r and not don)
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ten": Y, "ncc": "B"}], ncc="")
	la("nhà cung cấp theo tên hàng", (r.get("loi"), [d.supplier for d in don]), (None, ["B"]))
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000}], ncc="")
	dung("không tên, không nhà cung cấp: hỏi", "chưa có nhà cung cấp" in r.get("loi", ""))
	r, don, _ = _chot([{"ma": "KEM", "sl": 750, "ten": Y, "ncc": "B"}], hop=True)
	la("Codex #971: xin theo Hộp 1000, mua hãng hộp 500 số lẻ: đơn ghi 750 ML đúng tiền", (r.get("loi"),
		[(x.qty, x.uom, x.conversion_factor, x.rate) for x in don[0].items]), (None, [(750.0, "ML", 1.0, 120)]))
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000}])
	la("không gửi tên: đơn vị và giá như cũ, hai phiếu cùng kho chung một dòng (v1148)", [(x.qty, x.uom, x.rate, x.get("vgb_hang_mua")) for x in don[0].items],
		[(6000.0, "ML", 105, None)])


class _Po(dict):
	def __getattr__(self, k):
		return self.get(k)

	def set(self, k, v):
		self[k] = v

	def append(self, k, v):
		self[k].append(v)

	def __setattr__(self, k, v):
		self[k] = v


def _hang_rao(items, duyet=6, uom="Kg", cf=1000):
	mr = [_Dong(name="r1", item_name="Kem", item_code="KEM", qty=6, sl_duyet=duyet, nguoi_duyet_dong="u", uom=uom, conversion_factor=cf)]
	po = _Po(docstatus=0, items=[_Dong(material_request_item="r1", **d) for d in items], remarks="")
	with um.patch.object(dy.frappe, "get_all", lambda *a, **k: mr), um.patch.object(dy.frappe, "msgprint", lambda *a, **k: None, create=True):
		dy.dong_bo_don_mua_theo_duyet(po)
		loi = ""
		try:
			dy.chan_don_mua_trai_duyet(po)
		except Exception as e:
			loi = str(e)
	return [(round(d.qty, 4), d.uom) for d in po["items"]], po["remarks"], loi


@ca("v991 hàng rào số duyệt: tách dòng hai hãng, khác đơn vị vẫn tính trên TỔNG của dòng xin")
def _rao():
	h1 = {"uom": "Hộp", "conversion_factor": 1000}
	h5 = {"uom": "Hộp 500ml", "conversion_factor": 500}
	la("4 hộp 1L + 4 hộp 500 = 6 kg: giữ nguyên, không kêu", _hang_rao([dict(h1, qty=4), dict(h5, qty=4)]),
		([(4, "Hộp"), (4, "Hộp 500ml")], "", ""))
	ds, ghi, loi = _hang_rao([dict(h1, qty=4), dict(h5, qty=8)])
	la("vượt tổng thì hạ dòng sau", (ds, loi), ([(4, "Hộp"), (4.0, "Hộp 500ml")], ""))
	dung("có kể ra", "Hạ Kem từ 8 xuống 4" in ghi)
	ds, ghi, loi = _hang_rao([dict(h1, qty=6), dict(h5, qty=2)])
	la("dòng đầu đã đủ thì bỏ dòng sau", ds, [(6, "Hộp")])
	ds, ghi, loi = _hang_rao([dict(uom="Kg", conversion_factor=1000, qty=2)])
	dung("đặt thiếu vẫn nói còn bao nhiêu", "duyệt 6, đơn này mới đặt 2, còn 4" in ghi)
	la("cùng đơn vị, một dòng: như cũ", _hang_rao([dict(uom="Kg", conversion_factor=1000, qty=9)])[0], [(6.0, "Kg")])


@ca("v991 hàng rào validate tự nó chặn tổng hai dòng vượt số duyệt")
def _rao_validate():
	mr = [_Dong(name="r1", item_name="Kem", item_code="KEM", sl_duyet=6, nguoi_duyet_dong="u", uom="Kg", conversion_factor=1000)]
	po = _Po(items=[_Dong(material_request_item="r1", uom="Kg", conversion_factor=1000, qty=4) for _ in range(2)])
	loi = ""
	with um.patch.object(dy.frappe, "get_all", lambda *a, **k: mr):
		try:
			dy.chan_don_mua_trai_duyet(po)
		except Exception as e:
			loi = str(e)
	la("nêu một lần, đúng tổng", loi.count("chỉ duyệt 6 nhưng đơn đang đặt 8"), 1)


def _hd(ten, sl, gia, cf=1000, uom="Hộp"):
	return To(name="ROW", item_code="KEM", item_name="Kem", ten_hang_ncc=ten, qty=sl, rate=gia, amount=sl * gia, uom=uom,
		stock_uom="ML", conversion_factor=cf, description="Kem (%s)" % uom, purchase_receipt="", pr_detail="")


def _pn(*dong):
	return {"P0": [dict(name="R%d" % i, item_code="KEM", item_name="Kem", qty=sl, rate=gia, amount=sl * gia, uom="Hộp",
		stock_uom="ML", conversion_factor=1000, stock_qty=sl * 1000, vgb_hang_mua=ten) for i, (ten, sl, gia) in enumerate(dong)]}


def _noi(hd, pn):
	t = To(name="PI", items=hd)
	t.set("items", t.items)
	with _gia_lap(pn):
		ra = dc._noi(t, ["P0"], True)
	return [d.pr_detail for d in t.items], ra, t


@ca("v991 nối hoá đơn: dòng hãng nào vào đúng dòng phiếu hãng đó dù thứ tự ngược, cùng giá hai hãng cũng không gộp")
def _noi_dung_hang():
	pn = _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 120000))
	noi, ra, t = _noi([_hd("Hãng Y", 5, 120000), _hd("hãng x", 5, 100000)], pn)
	la("ngược thứ tự", (noi, ra["loi"], _khong_trung(t)), (["R1", "R0"], [], True))
	pn = _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 100000))
	noi, ra, t = _noi([_hd("Hãng Y", 5, 100000), _hd("Hãng X", 5, 100000)], pn)
	la("cùng giá: để riêng hai dòng", (noi, len(t.items), ra["da_gop"]), (["R1", "R0"], 2, []))
	noi, ra, t = _noi([_hd("hãng y", 5, 100000)], _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 120000)))
	la("hoá đơn chỉ có hãng Y, giá lại gần hãng X hơn: tên thắng giá", noi, ["R1"])
	noi, ra, t = _noi([_hd("Tên lạ trên hoá đơn", 5, 119000), _hd("Hãng X khác chữ", 5, 100000)], _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 120000)))
	la("tên không khớp thì theo giá gần nhất", noi, ["R1", "R0"])
	noi, ra, t = _noi([_hd("Tên lạ", 5, 100000), _hd("Hãng X", 5, 100000)], _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 120000)))
	la("tên lạ không giành dòng mà dòng khác gọi đúng tên", noi, ["R1", "R0"])


@ca("v991 Codex #971 vòng 2: hoá đơn tách hai dòng cùng hãng thì gộp trong hãng đó, không dính hãng kia")
def _gop_trong_hang():
	pn = _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 100000))
	for ten, thu_tu in (("X, X, Y", (("Hãng X", 2), ("Hãng X", 3), ("Hãng Y", 5))), ("X, Y, X", (("Hãng X", 2), ("Hãng Y", 5), ("hãng x", 3)))):
		noi, ra, t = _noi([_hd(h, sl, 100000) for h, sl in thu_tu], pn)
		la(ten, ([(d.qty, d.pr_detail) for d in t.items], ra["loi"], len(ra["da_gop"])), ([(5, "R0"), (5, "R1")], [], 1))
	noi, ra, t = _noi([_hd("Hãng Y", 1, 100000), _hd("Hãng X", 2, 100000), _hd("Hãng Y", 4, 100000), _hd("Hãng X", 3, 100000)], pn)
	la("cả hai hãng cùng tách", ([(d.qty, d.pr_detail) for d in t.items], ra["loi"]), ([(5, "R1"), (5, "R0")], []))
	noi, ra, t = _noi([_hd("Hãng X", 2, 100000), _hd("", 3, 100000)], pn)
	la("dòng chưa ghi tên đi cùng một hãng: gộp như trước", ([(d.qty, d.pr_detail) for d in t.items], ra["loi"]), ([(5, "R0")], []))
	noi, ra, t = _noi([_hd("Hãng X", 2, 100000), _hd("Hãng Y", 3, 100000)], _pn(("Hãng X", 5, 100000)))
	la("phiếu chỉ một tên: gộp như trước", ([(d.qty, d.pr_detail) for d in t.items], ra["loi"]), ([(5, "R0")], []))
	noi, ra, t = _noi([_hd("Hãng X", 2, 100000), _hd("Hãng X", 3, 100000), _hd("Hãng Y", 5, 120000)], _pn(("Hãng X", 5, 100000), ("Hãng Y", 5, 120000)))
	la("hai hãng khác giá", ([(d.qty, d.pr_detail) for d in t.items], ra["loi"]), ([(5, "R0"), (5, "R1")], []))


@ca("v991 nối hoá đơn: phiếu chưa ghi tên hoặc một tên thì giữ nguyên cách nối cũ, vẫn gộp dòng cùng giá")
def _noi_nhu_cu():
	noi, ra, t = _noi([_hd("Hãng X", 3, 100000), _hd("Hãng Y", 2, 100000)], _pn(("", 5, 100000)))
	la("gộp vào một dòng phiếu", (noi, len(ra["da_gop"])), (["R0"], 1))
	ds = [{"name": "a", "rate": 9, "hs": 1}, {"name": "b", "rate": 1, "hs": 1, "vgb_hang_mua": "X"}]
	la("dưới hai tên thì không xếp lại", [r["name"] for r in th.xep_dong_nhap(ds, "X", 1)], ["a", "b"])


@ca("v991 gắn Món: tên hàng ghi cỡ khác thì hỏi đơn vị, không lưu; trả lời xong thì nhớ riêng cho tên đó; trùng đơn vị khác cỡ bị từ chối")
def _gan():
	from vagabond.khung.kiem_thu import thu_go_tay_358 as g358

	def dong():
		return g358._Dong(idx=1, name="R1", item_code="", description="Kem (Hộp)", uom="Hộp", ten_hang_ncc=Y)

	# Khung 358 trả đơn vị kho "Set"; ca này cần món kho theo ML nên thay phép đọc cỡ bằng chính nó với ML.
	that = th.lech_quy_cach
	with um.patch.object(th, "lech_quy_cach", lambda ten, dvt, hs, kho: that(ten, dvt, hs, "ML")):
		d = dong()
		gan, ghi, Loi = g358._nap_gan(d, quy_doi_co={"Hộp": 1000.0}, danh_muc=("Hộp", "Hộp 500ml"),
			map_co={"name": "MAP-1", "item_code": "KEM"})
		kq = gan("HDM-1", 1, "KEM")
		la("hỏi, chưa lưu", (kq.get("can_dvt"), ghi["luu"], d.item_code), (1, 0, ""))
		dung("câu hỏi nêu cỡ đang khai", "1 Hộp = 1000" in kq["loi_nhan"])
		try:
			gan("HDM-1", 1, "KEM", he_so=500, he_so_cho="KEM", dvt_khai="Hộp")
			loi = ""
		except Loi as e:
			loi = str(e)
		dung("cùng chữ Hộp mà khác cỡ: từ chối", "chọn đơn vị khác" in loi and ghi["khai"] == [])
		gan("HDM-1", 1, "KEM", he_so=500, he_so_cho="KEM", dvt_khai="Hộp 500ml")
		la("dòng mang quy cách mới", (d.item_code, d.uom, d.conversion_factor), ("KEM", "Hộp 500ml", 500.0))
		la("khai vào Món, nhớ cho tên hàng", (ghi["khai"], ghi["uom_map"]), ([("KEM", "Hộp 500ml", 500.0)], [("MAP-1", "Hộp 500ml")]))
		d2 = dong()
		d2.ten_hang_ncc = X
		gan2, ghi2, _ = g358._nap_gan(d2, quy_doi_co={"Hộp": 1000.0})
		la("đúng cỡ thì gắn luôn", (gan2("HDM-1", 1, "KEM").get("can_dvt"), d2.uom), (None, "Hộp"))


@ca("v991 đơn mua mới lập đường nào cũng được điền tên hàng của đúng nhà cung cấp; tên đã chọn, đơn cũ không bị đổi; đọc hỏng không chặn mua")
def _dien():
	def po(moi=True, ncc="B", ten=None):
		d = _Po(docstatus=0, supplier=ncc, items=[_Po(item_code="KEM", vgb_hang_mua=ten)])
		d["is_new"] = lambda: moi
		return d

	with um.patch.object(th, "lua_chon", lambda m: _lua()):
		a, b, c, d = po(), po(ten=X), po(moi=False), po(ncc="C")
		for x in (a, b, c, d):
			th.dien_don_mua(x)
		la("điền, giữ, không đụng đơn cũ, nhà lạ để trống", [x["items"][0].get("vgb_hang_mua") for x in (a, b, c, d)], [Y, X, None, None])
	with um.patch.object(th, "lua_chon", lambda m: _lua()):
		f = po()
		f["items"] = [_Po(item_code="KEM", uom="Hộp", conversion_factor=1000, stock_uom="ML"),
			_Po(item_code="KEM", uom="Hộp 500ml", conversion_factor=500, stock_uom="ML")]
		th.dien_don_mua(f)
		la("Codex #971: dòng Hộp 1000 không mang tên hãng hộp 500", [x.get("vgb_hang_mua") for x in f["items"]], [None, Y])
	with um.patch.object(th, "lua_chon", um.Mock(side_effect=RuntimeError("x"))), um.patch.object(th.frappe, "log_error", lambda *a, **k: None):
		e = po()
		th.dien_don_mua(e)
		la("hỏng thì bỏ qua", e["items"][0].get("vgb_hang_mua"), None)


@ca("v991 bản in đơn mua gửi nhà cung cấp: thêm tên hàng dưới tên món, chạy lại không chồng, mẫu lạ thì không đoán")
def _mau_in():
	cu = "<td>{{ row.item_code }}</td><td>{{ row.item_name }}</td>"
	moi = th.chen_vao_mau_in(cu)
	dung("có dòng dưới tên món, có thoát ký tự (v1183)", "in vgb_dac_diem_in(row) %}" in moi and moi.count("{{ gt | e }}") == 2 and "%%" not in moi)
	la("chạy lại không đổi", th.chen_vao_mau_in(moi), moi)
	la("mẫu lạ", (th.chen_vao_mau_in("<td>x</td>"), th.chen_vao_mau_in(cu + cu)), (None, None))
	with um.patch.object(th.frappe.db, "get_value", um.Mock(side_effect=RuntimeError("x"))), \
			um.patch.object(th.frappe, "log_error", lambda *a, **k: None):
		la("hỏng thì không ngã lượt cập nhật site", th.them_vao_mau_in(), 0)


@ca("v991 app: ô số lượng tự chấm hàng nghìn khi gõ, 7.5 không thành 75, 24.000 không thành 24")
def _o_so_luong():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "o_so_luong_991.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True)
	la("o_so_luong_991.js", (r.returncode, r.stdout.strip() or r.stderr[-400:]), (0, "OK"))
