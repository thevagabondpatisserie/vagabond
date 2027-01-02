"""v1292: hoá đơn khách trả ngay một phần, còn lại công nợ, gom được vào phiếu đòi nợ.

Sales báo 31/12/2026: màn Công nợ phải thu cho tích tờ trả hỗn hợp, bấm gom thì
báo "không phải hoá đơn công nợ". Màn quét hai đường (cờ Công nợ, dòng thanh toán
Công nợ), cửa lập phiếu chỉ đọc cờ. Chạy thật bang_khach_no, lap_phieu_doi_no,
qr_no_cua_khach trên Frappe giả của thu_codex_531. Đường ghi sổ thật ở
kiem_that/thu_gom_no_hon_hop_1292.py. Dữ liệu giả.
"""
import json
from unittest import mock

import frappe as _fr

from vagabond.khung.kiem_thu import thu_codex_531 as c531
from vagabond.khung.kiem_thu.nen import ca, dung, la

DONG = [{"pt": "Chuyển khoản", "so_tien": 700000}, {"pt": "Công nợ", "so_tien": 300000}]


class _HonHop(c531._CongNo):
	"""Thêm phiếu thu nháp: pe = [(tên, số tham chiếu, đã huỷ, hoá đơn, tiền
	[, đã ghi sổ, dấu thu lúc ghi sổ, phiếu đòi nợ])]."""

	def __init__(self, hd, pe=()):
		super().__init__(hd)
		self.pe = [tuple(x) + (0, 0, None)[len(x) - 5:] for x in pe]

	def get_all(self, dt, filters=None, fields=None, **k):
		f = filters or {}
		if dt == "Payment Entry Reference":
			return [_fr._dict(reference_name=x[3], allocated_amount=x[4], parent=x[0]) for x in self.pe if x[3] in f["reference_name"][1]]
		if dt == "Payment Entry":
			return [_fr._dict(name=x[0], reference_no=x[1], docstatus=x[5], vgb_thu_luc_ghi_so=x[6], vgb_bo_cong_no=x[7]) for x in self.pe if x[0] in f["name"][1] and x[2] == f["vgb_huy"]]
		if dt == "Sales Invoice" and f.get("outstanding_amount"):
			return [_fr._dict(h) for h in self.hd.values() if h["name"] in f["name"][1] and h["outstanding_amount"] > 0.5]
		return super().get_all(dt, filters, fields, **k)


def _to(con=1000000):
	return dict(c531._hd_no("SI-H", 1000000, con), vgb_pt_thanh_toan="Chuyển khoản")


def _chay(g, viec, ve=None, dong=None):
	from vagabond import cong_no, thu_tien as tt
	d = {"SI-H": DONG} if dong is None else dong
	with c531._gan(c531._gan_cong_no(g, ["Sales Manager"], ve) + [
			mock.patch.object(cong_no, "xem_phieu", lambda ten: {"name": ten}),
			mock.patch.object(cong_no, "_doc_xem_phieu", lambda ten, **k: {"name": ten}),
			mock.patch.object(tt, "bang_dong_cua", lambda ds: {k: v for k, v in d.items() if k in ds}),
			mock.patch.object(tt, "si_co_dong_cong_no", lambda: {k for k, v in d.items() if any(x["pt"] == "Công nợ" for x in v)})]):
		return viec(cong_no)


def _no(cn):
	kh = cn.bang_khach_no()["khach"]
	return kh[0]["hd"][0] if kh else None


NHAP = ("PE-1", "THU:SI-H:ghi_so|Chuyển khoản", 0, "SI-H", 700000)


@ca("v1292 tờ trả ngay 700.000, còn 300.000 công nợ: tích trên màn rồi gom được, phiếu đòi đúng 300.000")
def _gom_duoc():
	g = _HonHop([_to()], [NHAP])
	o = _chay(g, _no)
	la("màn hiện", (o["tien"], o["da_thu"]), (300000.0, 700000.0))
	_chay(g, lambda cn: cn.tao_phieu("SI00012", json.dumps(["SI-H"])))
	la("phiếu đòi", [(d.hoa_don, d.so_tien) for d in g.phieu["CN-1"].dong], [("SI-H", 300000.0)])


@ca("v1292 tờ không có phần công nợ nào vẫn không gom được, không phiếu nào sinh ra")
def _khong_no():
	for dong in ({}, {"SI-H": [{"pt": "Chuyển khoản", "so_tien": 700000}, {"pt": "Tiền mặt", "so_tien": 300000}]}):
		g = _HonHop([_to()])
		try:
			_chay(g, lambda cn: cn.lap_phieu_doi_no("SI00012", ["SI-H"]), dong=dong)
			loi = ""
		except _fr.ValidationError as e:
			loi = str(e)
		dung("chặn: " + loi, "không phải hoá đơn công nợ" in loi)
		la("không phiếu", g.phieu, {})


@ca("v1292 tiền trả ngay đã về, phiếu thu còn nháp: vẫn đòi đủ 300.000, không trừ hai lần; khoản nợ về mới trừ")
def _khong_tru_hai_lan():
	def ve(so, *cac):
		return {"SI-H": {"phan_bo": so, "da_xac_minh": 1, "cac_pe": list(cac)}}
	# Kế toán đã gắn giao dịch ngân hàng: số tham chiếu không còn là khoá lúc ghi sổ.
	gan = ("PE-1", "FTGIA0001", 0, "SI-H", 700000, 0, 1)
	o = _chay(_HonHop([_to()], [gan]), _no, ve(700000, "PE-1"))
	la("chỉ phần trả ngay đã về", (o["tien"], o["da_ve"]), (300000.0, 0.0))
	o = _chay(_HonHop([_to()], [gan]), _no, ve(800000, "PE-1", "PE-2"))
	la("về thêm 100.000 của khoản nợ", (o["tien"], o["da_ve"]), (200000.0, 100000.0))
	la("cả hai đã về", _chay(_HonHop([_to()], [gan]), _no, ve(1000000, "PE-1", "PE-2")), None)
	la("khoản nợ về trước, phần trả ngay chưa gắn giao dịch", _chay(_HonHop([_to()], [NHAP]), _no, ve(300000, "PE-2")), None)


@ca("v1292 khách trả xong khoản nợ, sổ cái chỉ còn phiếu thu nháp của phần trả ngay: không đòi lại 700.000; phiếu nháp đã huỷ thì không tính")
def _khong_doi_lai():
	la("hết nợ", _chay(_HonHop([_to(700000)], [NHAP]), _no), None)
	xong = _chay(_HonHop([_to(300000)], [NHAP + (1, 1)]), _no)
	la("phần trả ngay đã ghi sổ: còn đúng khoản nợ", xong["tien"], 300000.0)
	huy = NHAP[:2] + (1,) + NHAP[3:]
	la("nháp huỷ: sổ còn nợ vẫn thấy", _chay(_HonHop([_to(700000)], [huy]), _no)["tien"], 300000.0)
	# Phần trả ngay đã gắn giao dịch và xác minh: không trừ hai lần để giấu phiếu đòi nợ thiếu phiếu thu.
	g = _HonHop([_to()], [("PE-1", "FTGIA0001", 0, "SI-H", 700000, 0, 1)])
	from vagabond import thu_tien as tt
	with mock.patch.object(tt, "phieu_thu_nhap", lambda **k: [{"pe": "PE-1", "tien": 700000, "gd": "BT", "ma_gd": "FTGIA0001",
			"da_xac_minh": 1, "hd": [("SI-H", 700000)]}]):
		la("khoản nợ chưa có phiếu thu thì vẫn báo", _chay(g, lambda cn: cn._hd_chua_co_phieu_thu(["SI-H"])), {"SI-H"})
	g = _HonHop([_to(700000)], [NHAP])
	with mock.patch.object(tt, "phieu_thu_nhap", lambda **k: []):
		la("phiếu đòi nợ không báo thiếu phiếu thu", _chay(g, lambda cn: cn._hd_chua_co_phieu_thu(["SI-H"])), set())
		g.pe = []
		la("không có phiếu nháp, khoản nợ chưa có phiếu nào: vẫn báo", _chay(g, lambda cn: cn._hd_chua_co_phieu_thu(["SI-H"])), {"SI-H"})


@ca("v1292 khách sỉ bấm Thanh toán qua QR: tờ trả hỗn hợp vào phiếu cùng tờ công nợ, QR đòi đúng phần còn nợ")
def _qr():
	g = _HonHop([_to(), c531._hd_no("SI-2", 500000, 500000)], [NHAP])
	r = _chay(g, lambda cn: cn.qr_no_cua_khach("SI00012"))
	la("một phiếu, 800.000", [p["qr"]["so_tien"] for p in r["phieu"]], [800000])


@ca("v1292 tờ thuần công nợ giữ nguyên phép cũ: tiền về bao nhiêu trừ bấy nhiêu")
def _thuan_no():
	from vagabond import thu_tien as tt
	la("về thêm", tt.ve_vao_no({"phan_bo": 100000, "cac_pe": ["PE-9"]}, None), 100000.0)
	la("chưa về", tt.ve_vao_no(None, {}), 0.0)
	la("nợ cả tờ", tt.con_no_cua(1000000, 400000, [], "Công nợ"), 400000.0)


@ca("v1292 phiếu thu phần trả ngay chưa từng lập được: tiền khoản nợ về hay đã ghi sổ thì hết đòi, không bắt trả lại")
def _thieu_phieu_tra_ngay():
	ve = {"SI-H": {"phan_bo": 300000, "da_xac_minh": 1, "cac_pe": ["PE-2"]}}
	la("về, còn nháp", _chay(_HonHop([_to()]), _no, ve), None)
	for ref, chu in (("FTGIA0002", "CN-1"), ("THU:SI-H:phieu:CN-1:tay:x|Chuyển khoản", None)):
		pe = ("PE-2", ref, 0, "SI-H", 300000, 1, 0, chu)
		la("đã ghi sổ " + ref[:6], _chay(_HonHop([_to(700000)], [pe]), _no), None)
		pe = pe[:4] + (100000,) + pe[5:]
		la("ghi sổ một phần " + ref[:6], _chay(_HonHop([_to(900000)], [pe]), _no)["tien"], 200000.0)
	# Phiếu đòi nợ đã thu đủ: không báo thiếu phiếu thu, không báo chờ ghi sổ, sổ của khoản nợ đã sạch nên thư nhận tiền đi được.
	from vagabond import thu_tien as tt
	phieu = _fr._dict(dong=[_fr._dict(hoa_don="SI-H")])
	for tra, thieu in ((300000, []), (100000, ["SI-H"])):
		g = _HonHop([_to(1000000 - tra)], [("PE-2", "FTGIA0002", 0, "SI-H", tra, 1, 0, "CN-1")])
		with mock.patch.object(tt, "phieu_thu_nhap", lambda **k: []):
			la("trả %d: thiếu phiếu thu, còn nợ trên sổ" % tra, _chay(g, lambda cn: (sorted(cn._hd_chua_co_phieu_thu(["SI-H"])),
				cn._hd_con_no_so_cai(phieu))), (thieu, thieu))
	g = _HonHop([_to()], [("PE-2", "FTGIA0002", 0, "SI-H", 300000, 0, 0, "CN-1")])
	with mock.patch.object(tt, "phieu_thu_nhap", lambda **k: [{"pe": "PE-2", "tien": 300000, "gd": "BT", "ma_gd": "FTGIA0002",
			"da_xac_minh": 1, "hd": [("SI-H", 300000)]}]):
		la("nháp đã xác minh: đủ phiếu thu nhưng sổ còn nợ", _chay(g, lambda cn: (cn._hd_chua_co_phieu_thu(["SI-H"]),
			cn._hd_con_no_so_cai(phieu))), (set(), ["SI-H"]))
	pe = ("PE-3", "FTGIA0003", 0, "SI-H", 700000, 1)
	la("phiếu không rõ nguồn: theo sổ cái như trước", _chay(_HonHop([_to(300000)], [pe]), _no)["tien"], 300000.0)


@ca("v1292 dấu phiếu thu lúc ghi sổ: máy đặt, đổi số tham chiếu vẫn giữ, người không tự gắn được")
def _dau():
	from vagabond import thu_tien as tt

	def luu(ref, cu=None, dau=0, o="vgb_thu_luc_ghi_so", tay=0, may=""):
		d = _fr._dict(doctype="Payment Entry", name="PE-1", reference_no=ref, vgb_thu_luc_ghi_so=dau, vgb_thu_cong_no=tay, flags={tt.CO_MAY_GHI_PHAN: may},
			references=[_fr._dict(reference_doctype="Sales Invoice", reference_name="SI-H")])
		d.is_new = lambda: cu is None
		d.set = lambda k, v: d.update({k: v})
		with mock.patch.object(_fr.db, "get_value", lambda *a, **k: _fr._dict(cu or {})):
			tt.giu_dau_ghi_so(d)
		return d[o]
	la("lúc sinh", luu(NHAP[1]), 1)
	la("phiếu cũ chưa có dấu, đổi sang số giao dịch", luu("FTGIA0001", {"reference_no": NHAP[1], "vgb_thu_luc_ghi_so": 0}), 1)
	la("sửa lần nữa", luu("FTGIA0009", {"reference_no": "FTGIA0001", "vgb_thu_luc_ghi_so": 1}), 1)
	la("tự gắn tay thì bỏ", luu("FTGIA0002", None, 1), 0)
	la("khoá của hoá đơn khác", luu("THU:SI-H2:ghi_so|Chuyển khoản"), 0)
	la("v1390 dấu trả công nợ: máy đặt, lưu lại vẫn giữ, tự gắn tay thì bỏ", [luu("FT1", o=tt.O_TRA_NO, may="no"),
		luu("FT1", {"reference_no": "FT1", tt.O_TRA_NO: 1}, o=tt.O_TRA_NO), luu("FT1", o=tt.O_TRA_NO, tay=1)], [1, 1, 0])
	la("máy thu phần trả ngay: dấu trả ngay, không dấu trả nợ", [luu("FT1", may="ngay"), luu("FT1", o=tt.O_TRA_NO, may="ngay")], [1, 0])


@ca("v1292 phiếu gom tờ trả hỗn hợp thiếu phiếu thu phần trả ngay (nợ 300.000) và tờ nợ 500.000: thu 800.000 chia đúng 300.000 và 500.000, không dồn vào một tờ")
def _chia_dung_no():
	from vagabond import thu_tien as tt

	def thu(tien, pe=(), con=1000000):
		g = _HonHop([_to(con), c531._hd_no("SI-2", 500000, 500000)], pe)
		ghi, doc = [], _fr._dict(name="CN-1", ma_phieu="CN-1", flags=_fr._dict())
		cu = g.get_all
		g.get_all = lambda dt, *a, **k: [_fr._dict(hoa_don=x) for x in ("SI-H", "SI-2")] if dt == "Vagabond Cong No Dong" else cu(dt, *a, **k)
		nhap = {}
		for x in g.pe:
			if not x[5]:
				nhap[x[3]] = nhap.get(x[3], 0) + x[4]
		with mock.patch.object(tt, "ghi_thu_tien", lambda si, d, **k: ghi.append((si, d[0]["so_tien"])) or [si]), \
				mock.patch.object(tt, "phan_bo_nhap_theo_hd", lambda ds, **k: nhap):
			_chay(g, lambda cn: cn.ghi_thu_cho_phieu(doc, so_tien=tien, chat=True))
		return ghi
	la("thu đủ", thu(800000), [("SI-H", 300000.0), ("SI-2", 500000.0)])
	la("có phiếu thu phần trả ngay: như cũ", thu(800000, [NHAP]), [("SI-H", 300000.0), ("SI-2", 500000.0)])
	tra = ("PE-2", "THU:SI-H:phieu:CN-1:a|Chuyển khoản", 0, "SI-H", 100000)
	la("đã trả 100.000, còn nháp", thu(700000, [tra]), [("SI-H", 200000.0), ("SI-2", 500000.0)])
	la("nháp trả nợ và nháp trả ngay", thu(700000, [NHAP, tra]), [("SI-H", 200000.0), ("SI-2", 500000.0)])
	la("đã trả 100.000, đã ghi sổ", thu(700000, [tra + (1,)], 900000), [("SI-H", 200000.0), ("SI-2", 500000.0)])


@ca("v1292 khớp theo giao dịch ngân hàng: cũng chia theo phần công nợ từng tờ; phiếu nháp đã phủ hết phần nợ thì lần sửa dừng, nêu tên phiếu")
def _chia_theo_gd():
	from vagabond import cong_no as cn, thu_tien as tt
	from vagabond.khung.kiem_thu import thu_cong_no_571 as c571
	cu, moi = c571.HD[1].name, c571.HD[0].name
	dong = {cu: [{"pt": "Chuyển khoản", "so_tien": 3750000}, {"pt": "Công nợ", "so_tien": 1000000}]}
	doc_khoa = []

	def tach(ds, khoa=False):
		doc_khoa.append(khoa)
		return {}
	gan = [mock.patch.object(tt, "bang_dong_cua", lambda ds: {k: v for k, v in dong.items() if k in ds}),
		mock.patch.object(tt, "tach_phieu_thu", tach), mock.patch.object(cn, "_tien_da_ve_theo_hd", lambda *a: {})]
	gd = c571.Doi(c571.GD, deposit=3850000.0, unallocated_amount=3850000.0)
	_nk, tra = c571._dung_he()
	try:
		with c531._gan(gan):
			kq = tt.lap_phieu_thu_theo_gd([cu, moi], gd, 3850000)
	finally:
		tra()
	la("tờ hỗn hợp 1.000.000, tờ nợ 2.850.000", kq["hd"], [(cu, 1000000.0), (moi, 2850000.0)])
	la("đọc phiếu thu sau khoá hoá đơn", doc_khoa, [True])
	# Khớp sao kê theo số hoá đơn (không qua phiếu đòi nợ): tờ khách trả ngay đủ mà phiếu thu chưa lập được vẫn thu được.
	from vagabond import may_soan_sao_ke as ms
	dong[cu] = [{"pt": "Chuyển khoản", "so_tien": 4750000}]
	gd = c571.Doi(c571.GD, deposit=4750000.0, unallocated_amount=4750000.0)
	nk, tra = c571._dung_he()
	try:
		with c531._gan(gan):
			kq = ms.ghi_thu(gd, {"hoa_don": cu, "cac_hoa_don": [cu], "phan": "ca_to", "tien": 4750000})
	finally:
		tra()
	la("sao kê thường lập phiếu cho cả tờ", (kq["ok"], [x[0] for x in nk].count("insert")), (1, 1))
	dong[cu] = [{"pt": "Chuyển khoản", "so_tien": 3750000}, {"pt": "Công nợ", "so_tien": 1000000}]
	nhap = [c571.Doi(reference_name=cu, allocated_amount=1000000.0), c571.Doi(reference_name=moi, allocated_amount=2850000.0)]
	_nk, tra = c571._dung_he(nhap=nhap)
	try:
		with c531._gan(gan + [mock.patch.object(tt, "phieu_nhap_cua_hd", lambda ds: {x: ["PE-GIA"] for x in ds})]):
			cn._chan_sua_vuong_nhap("CN-1", [cu, moi])
		loi = ""
	except _fr.ValidationError as e:
		loi = str(e)
	finally:
		tra()
	dung("dừng, nêu phiếu nháp: " + loi, "PE-GIA" in loi)
