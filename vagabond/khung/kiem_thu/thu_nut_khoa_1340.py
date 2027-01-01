# -*- coding: utf-8 -*-
"""v1340: việc nào cũng có nút Khoá Ra ca, Chỉ nhắc, Tắt (anh Việt 01/01/2027: "Có nút đó vào trong tất cả các việc để chủ động
thêm bớt. Em khỏi cần phải deploy", "Ví dụ như là việc gửi giấy bếp sản xuất"). Dữ liệu giả. Đường Ra ca thật ở
kiem_that/thu_nut_khoa_1340.
"""
import datetime
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import cong_viec as cv, viec_he_thong as ht  # noqa: E402
from vagabond.khung.kiem_thu.thu_viec_he_thong_1163 import _bat, _ra, _So  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
NAY, BG = "2027-01-01", "2027-01-01 14:00:00"


def _q(ma="q1", **k):
	return dict({"ma": ma, "ten": "Việc " + ma, "hoat_dong": 1, "chan_ra": 1, "viec": [{"ma": "v1", "ten": "A"}], "tu_ngay": "2026-12-01", "tu_luc": ""}, **k)


def _nac(khoi):
	return {q["ma"]: cv.che_do(q) for q in khoi["quy_tac"]}


@ca("v1340: lên bản mới không tự khoá ai: công tắc chung cũ đang tắt thì mọi việc thành Chỉ nhắc, đang bật hay chưa chỉnh thì giữ nguyên")
def _khoi_cu():
	qt = [_q("q1"), _q("q2", chan_ra=0), _q("q3", hoat_dong=0)]
	la("đang tắt", _nac(cv.lay_cai_dat({"cai_dat": {"chan_ra": 0}, "quy_tac": qt})), {"q1": 1, "q2": 1, "q3": 0})
	for ten, cd in (("đang bật", {"chan_ra": 1}), ("chưa chỉnh", {}), ("rỗng", {"chan_ra": None})):
		la(ten, _nac(cv.lay_cai_dat({"cai_dat": cd, "quy_tac": qt})), {"q1": 2, "q2": 1, "q3": 0})
	dung("không còn công tắc chung", "chan_ra" not in cv.lay_cai_dat({"cai_dat": {"chan_ra": 0}})["cai_dat"])
	la("khối gốc không bị sửa", qt[0]["chan_ra"], 1)


@ca("v1340: bấm khoá một việc trên khối cũ thì đúng việc đó khoá, lưu rồi đọc lại vẫn khoá, việc khác vẫn Chỉ nhắc")
def _doi_nac():
	cu = {"cai_dat": {"chan_ra": 0, "muc_dat": 7}, "quy_tac": [_q("q1"), _q("q2")], "he_thong": {"chot_ket": {"che_do": 2, "tu": BG}}}
	loi, m = cv.kiem_khoi({"che_do": {"q1": 2}}, cu, {}, NAY, BG)
	la("lưu", (loi, _nac(m), _nac(cv.lay_cai_dat(m)), m["cai_dat"], m["he_thong"]), ("", {"q1": 2, "q2": 1}, {"q1": 2, "q2": 1}, {"muc_dat": 7}, cu["he_thong"]))
	la("khoá, nhắc qua lại không giao lại từ đầu", [(q["tu_ngay"], q["tu_luc"]) for q in m["quy_tac"]], [("2026-12-01", "")] * 2)
	loi, t = cv.kiem_khoi({"che_do": {"q1": 0}}, m, {}, NAY, BG)
	la("tắt", (_nac(t), cv.viec_bi_bo(m, t)), ({"q1": 0, "q2": 1}, {("q1", "v1")}))
	loi, b = cv.kiem_khoi({"che_do": {"q1": 1}}, t, {}, NAY, BG)
	la("bật lại thì giao từ lúc này", (_nac(b)["q1"], b["quy_tac"][0]["tu_luc"]), (1, BG))
	for ten, g in (("việc đã xoá", {"qx": 1}), ("nấc lạ", {"q1": 3}), ("chữ", {"q1": "2"}), ("bool", {"q1": True}), ("không phải khối", [1])):
		dung(ten + " bị từ chối", cv.kiem_khoi({"che_do": g}, m, {}, NAY, BG)[0])


@ca("v1340: sửa việc ở form mà chỉ đổi nút thì giữ mốc giao; đổi giờ thì giao từ lúc lưu")
def _moc():
	la("đổi nút", cv._moc_ap(_q(chan_ra=0), _q(tu_luc="x"), NAY, BG), ("2026-12-01", "x"))
	from vagabond.khung.kiem_thu.thu_cong_viec_752 import _v
	la("màn hiện theo nút hiện tại, không theo ô chép lúc giao", [cv.cho_man_nv(_fr._dict(_v(chan_ra=c, han_tu="2026-12-08 14:00:00", bang_chung="", ho_ten_xong="", ly_do="")), BG, k)["chan_ra"] for c, k in ((0, {"q1"}), (1, set()))], [1, 0])
	la("đổi giờ", cv._moc_ap(_q(tu="21:00"), _q(tu_luc="x"), NAY, BG), (NAY, BG))


@ca("v1340: việc Sales Chỉ nhắc thì không tính điểm; Khoá thì giữ Ra ca, làm xong có điểm, kẹt thì báo lý do ra được")
def _sales_khoa():
	for ma in ht.MA_SALES:
		la(ma + " xong", _ra(_bat(**{ma: 2}), {ma: []})[2].dong[ma]["trang_thai"], cv.XONG)
		so = _So()
		so.luu(None, ma, {"trang_thai": cv.KHONG, "ly_do": "Khách hẹn mai", "gia_tri": '["P1"]', "luc_xong": BG}, None, BG)
		la(ma + " kẹt", _ra(_bat(**{ma: 2}), {ma: ["P1"]}, so=so)[0], "ra")
	la("việc trong ngày không thành Xong muộn", ht.con_treo("cho_tra", ["V1"]), ["V1"])
	# Đếm bánh chỉ nhắc mà đếm bánh mùa khoá thì nút khoá phải còn tác dụng.
	tu_sales = "SALES|%s|M" % NAY
	for dem, mua, mong in ((1, 2, False), (2, 2, True), (1, 1, True), (0, 1, False)):
		_r, the, _s, _n = _ra(_bat(dem_banh=dem, dem_mua=mua), {"dem_banh": [tu_sales], "dem_mua": ["P1"]})
		la("đếm bánh %s, bánh mùa %s: bánh mùa được gộp" % (dem, mua), "ht:dem_mua" not in [x["ma"] for x in the["ds"]], mong)
	# Codex #1420: bật đếm bánh giữa ca thì người đã vào ca chưa bị tính đếm bánh, hay chỉ đếm quầy: bánh mùa vẫn phải giữ.
	for ten, nguon in (("bật giữa ca", None), ("đọc đếm bánh hỏng", ValueError("x")), ("chỉ đếm quầy", ["Q1|%s|M" % NAY])):
		ra, _the, _s, _n = _ra(_bat(dem_banh=2, dem_mua=2), {"dem_banh": nguon, "dem_mua": ["P1"]})
		dung(ten + ": " + ra, ht.TEN["dem_mua"] in ra)
	with um.patch.dict(ht.NGUON, {"dem_banh": lambda b, tu: {"con": [], "xong": [tu_sales], "mo": {}}, "dem_mua": lambda b, tu: {"con": ["P1"], "mo": {}}}), \
			um.patch.object(ht, "_boi_canh", lambda *a: _fr._dict()):
		la("tủ Sales đếm xong rồi thì bánh mùa không hiện lại", list(ht.doc({"name": "L"}, _bat(dem_banh=2, dem_mua=1), "u", BG)), ["dem_banh"])


@ca("v1340: báo Không làm được chỉ nhận khi việc đang Khoá; mọi việc đều báo được")
def _bao_khong():
	from vagabond import cham_cong as cc

	def bao(ma, cd):
		loi = None
		with um.patch.object(cv, "cai_dat", lambda: {"he_thong": cd, "cai_dat": {"bao_khong": 0}}), um.patch.object(cc, "ca_sap_ra", lambda *a: [_fr._dict(name="LC-1")]), \
				um.patch.object(ht, "doc", lambda *a, **k: {ma: {"con": ["P1"], "mo": {}}}), um.patch.object(ht, "_da_ghi", lambda d: {}), \
				um.patch.object(ht, "_luu", lambda *a: None), um.patch.object(_fr, "session", _fr._dict(user="u@example.com"), create=True):
			try:
				return ht.bao_khong(_fr._dict(nhan_vien="NV-1", ho_ten="A"), "ht:" + ma, "Kẹt thật", BG)["viec"]["k"]
			except _fr.ValidationError as e:
				loi = str(e)
		return loi
	for ma in ht.MA:
		la(ma, bao(ma, _bat(**{ma: 2})), "khong")
	dung("chỉ nhắc", "không giữ Ra ca" in bao("khach_cho", _bat(khach_cho=1)))


def _to(ten, **k):
	return _fr._dict(dict({"name": ten, "ten": "Món " + ten, "nhan_boi": None, "nop_luc": None, "bo_luc": None}, **k))


@ca("v1340 giấy bếp: người nhận món nào lo món đó, còn lại của người về sau cùng; món đã ghi là xong, món quản lý bỏ thì không tính")
def _giay():
	to = [_to("a", nhan_boi="u1"), _to("b"), _to("c", nop_luc=BG), _to("d", bo_luc=BG), _to("e", nhan_boi="u2")]
	ten = lambda x: ([t.name for t in x[0]], [t.name for t in x[1]])  # noqa: E731
	la("còn đồng nghiệp", ten(ht.phan_giay(to, "u1", False)), (["a"], []))
	la("về sau cùng", ten(ht.phan_giay(to, "u1", True)), (["a", "b", "e"], ["c"]))
	la("chưa nhận gì, còn đồng nghiệp", ten(ht.phan_giay(to, "u9", False)), ([], []))


@ca("v1340 giấy bếp: bộ phận khác, chưa bật đọc ảnh, ca vào trước lúc bật hay hôm nay không có món thì không giữ ai")
def _giay_khong():
	def doc(bp="Bếp Mẫu - TV", anh=1, tu="2027-01-01 05:00:00", to=(_to("a"),), con=False):
		b = _fr._dict(bo_phan=bp, ngay=NAY, user="u1", vao=datetime.datetime(2027, 1, 1, 6), bay_gio=BG, het=BG)
		with um.patch("vagabond.giay_nop._ten_bep", lambda x: "Bếp Mẫu" if x.startswith("Bếp") else ""), um.patch("vagabond.giay_nop.dang_doc_anh", lambda: anh), \
				um.patch("vagabond.giay_nop.cac_to", lambda *a: list(to)), um.patch.object(ht, "_con_nguoi", lambda b, moi_diem=False: con):
			return ht._giay_bep(b, tu)
	la("có việc", doc(), {"con": ["a"], "xong": [], "mo": {"loai": "giay_bep"}})
	for ten, k in (("bộ phận khác", {"bp": "Sales - TV"}), ("chưa đọc ảnh", {"anh": 0}), ("vào trước lúc bật", {"tu": "2027-01-01 07:00:00"}), ("không có món", {"to": ()}), ("còn đồng nghiệp", {"con": True})):
		la(ten, doc(**k), None)


@ca("v1340: quầy bán thêm sau lần mở bảng cuối thì lúc Ra ca vẫn thấy món phải đếm, không ghi gì vào bảng; bảng đã chốt giữ số lúc chốt (Codex #1420)")
def _ban_them():
	from vagabond import kiem_cuoi_ngay as K, kiem_kho as kk

	class Dong(_fr._dict):
		__setattr__ = dict.__setitem__  # như dòng thật: gán ô thì get() đọc ra

	class Bang(_fr._dict):
		def append(self, o, d):
			self[o].append(_r(**d))

		def save(self, **k):
			raise AssertionError("không được ghi lúc Ra ca")

	def _r(**k):
		return Dong(dict({"ton_dau": 0, "da_kiem": 0, "kiem_tay": 0, "da_ban": 0, "hong": 0, "dieu_chinh": 0, "co_the_ban": 0, "lech": 0}, **k))

	def doc(tt, ban, co=True):
		b = Bang(tinh_trang=tt, diem="Q1", ngay=NAY, dong=[_r(ma_hang="M1"), _r(ma_hang="M2")])
		with um.patch.object(_fr, "db", um.MagicMock(exists=lambda *a: co)), um.patch.object(_fr, "get_doc", lambda *a: b), um.patch.object(kk, "da_ban", lambda d, n: ban), \
				um.patch.object(kk, "la_banh", lambda m: m != "CAPHE"), um.patch.object(kk, "_ten_hang", lambda ds: {}), um.patch.object(kk, "_phieu_truoc", lambda d, n: None), \
				um.patch.object(K, "getdate", lambda d: str(d)[:10]), um.patch.object(kk, "getdate", lambda d: str(d)[:10]):
			return K.con_phai_dem("Q1", NAY)
	la("chưa bán", doc("Dang mo", {}), ([], []))
	la("bán món có dòng, món chưa có dòng; cà phê không phải bánh", doc("Dang mo", {"M1": 1, "M9": 2, "CAPHE": 5}), (["M1", "M9"], []))
	la("đã chốt", doc(kk.TT_CHOT, {"M1": 1}), ([], []))
	la("chưa ai mở bảng", doc("", {"M9": 2, "CAPHE": 5}, co=False), (["M9"], []))
	for co in (True, False):
		la("bán rồi trả hết thì không phải đếm, có bảng hay chưa: %s" % co, doc("Dang ban", {"M1": 0, "M9": 0.0}, co=co), ([], []))


@ca("v1340: bật lại Tự giao cho Sales thì việc đang Khoá giữ Khoá")
def _tu_giao():
	from vagabond import dieu_hanh_sales as d
	luu = {}
	with um.patch.object(cv, "_tho", lambda khoa=False: {"he_thong": {"phan_cong": {"che_do": 2, "tu": BG}}}), um.patch.object(cv, "_ban", lambda khoa=False: 1), \
			um.patch.object(cv, "_cc", lambda: _fr._dict(DT_CD="X")), um.patch.object(d, "now_datetime", lambda: BG), um.patch.object(_fr, "db", um.MagicMock()) as db:
		db.sql.return_value = [[1]]
		db.set_single_value = lambda dt, o: luu.update(o)
		d._luu(d.T.GIAO)
	import json
	x = ht.lay(json.loads(luu["cong_viec"])["he_thong"])
	la("giữ khoá", [x[m]["che_do"] for m in ht.MA_SALES], [1, 2, 1])


@ca("v1340 màn Giao việc tự động và hộp việc thật (hanh_vi/nut_khoa_1340.js)")
def _man():
	kq = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/nut_khoa_1340.js")], capture_output=True, text=True, timeout=60)
	dung(kq.stdout + kq.stderr[-500:], kq.returncode == 0)
