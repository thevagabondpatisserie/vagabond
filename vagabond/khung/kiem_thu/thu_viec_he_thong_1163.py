# -*- coding: utf-8 -*-
"""v1163: việc trên hệ thống trong thẻ Việc của ca (anh Việt 28/12/2026: "Cả 8 việc: khoá 3, nhắc 5", "nhớ cho công tắc
để tắt"). Dữ liệu trong ca là giả. Đường Ra ca thật chạy ở kiem_that/thu_viec_he_thong_1163.
"""
import datetime
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import bao_cham_cong as bc, cong_viec as cv, viec_he_thong as ht  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
NAY = "2026-12-29"
BG = NAY + " 14:00:00"
TU = "2026-12-28 23:30:00"


def _t(gio):
	return datetime.datetime.fromisoformat("%s %s:00" % (NAY, gio))


def _bat(**cd):
	return ht.lay({ma: {"che_do": k, "tu": TU} for ma, k in cd.items()})


@ca("v1163: tám việc, khoá được đúng ba, v1334 thêm đếm bánh; cài mới là khoá 4, nhắc 5; ba việc Sales của v1229 tắt sẵn; chưa có mốc thì coi như tắt")
def _cai_dat():
	la("chín việc cộng ba việc Sales, bốn khoá", (len(ht.MA) - len(ht.MA_SALES), sorted(ht.KHOA_DUOC), set(ht.NGUON) == set(ht.MA)), (9, ["chot_ket", "dem_banh", "giao_hang", "nhan_hang"], True))
	md = ht.lay(ht.mac_dinh(BG))
	la("mặc định", sorted(x["che_do"] for ma, x in md.items() if ma not in ht.MA_SALES), [1] * 5 + [2] * 4)
	la("việc Sales tắt cho tới khi bật Tự giao", [md[ma]["che_do"] for ma in ht.MA_SALES], [0, 0, 0])
	la("chưa bật bao giờ", {x["che_do"] for x in ht.lay(None).values()} | {x["che_do"] for x in cv.lay_cai_dat({})["he_thong"].values()}, {0})
	la("thiếu mốc là tắt, chế độ lạ là tắt, việc nhắc không thành khoá",
		[ht.lay({"nhan_hang": {"che_do": 2}})["nhan_hang"]["che_do"], _bat(nhan_hang=9)["nhan_hang"]["che_do"], _bat(khach_cho=2)["khach_cho"]["che_do"]], [0, 0, 1])


@ca("v1163: đổi từng việc một, việc khác giữ nguyên; tắt rồi bật lại thì tính từ lúc bật, đổi khoá sang nhắc thì giữ mốc")
def _doi():
	cu = ht.mac_dinh(TU)
	loi, m = ht.doi(cu, {"nhan_hang": 0}, BG)
	la("tắt một việc", (loi, m["nhan_hang"]["che_do"], m["chot_ket"]["che_do"]), ("", 0, 2))
	la("bật lại", ht.doi(m, {"nhan_hang": 2}, BG)[1]["nhan_hang"], {"che_do": 2, "tu": BG})
	la("khoá sang nhắc", ht.doi(cu, {"nhan_hang": 1}, BG)[1]["nhan_hang"], {"che_do": 1, "tu": TU})
	for ten, g in (("việc lạ", {"abc": 1}), ("việc nhắc đòi khoá", {"khach_cho": 2}), ("chế độ lạ", {"nhan_hang": 5}), ("chữ", {"nhan_hang": "2"}), ("không phải khối", [1])):
		dung(ten + " bị từ chối", ht.doi(cu, g, BG)[0])
	# Lưu phần khác của khối Công việc không được làm mất cài đặt này.
	loi, k = cv.kiem_khoi({"cai_dat": {"chan_ra": 1}}, {"he_thong": cu}, {}, NAY, BG)
	la("lưu công tắc chung", (loi, k["he_thong"]), ("", cu))
	la("lưu qua khối chung", cv.kiem_khoi({"he_thong": {"giao_hang": 0}}, {"he_thong": cu}, {}, NAY, BG)[1]["he_thong"]["giao_hang"]["che_do"], 0)


@ca("v1191: người quên Ra ca chỉ chịu phiếu lập trước hay đúng giờ hết ca; không rõ giờ lập thì không tính")
def _loc_truoc():
	luc = {"a": _t("14:29"), "b": _t("14:30"), "c": _t("14:31"), "d": None}
	la("lọc", ht.loc_truoc(["a", "b", "c", "d", "e"], luc, _t("14:30")), ["a", "b"])
	for ten, tin, mong in (("khách nhắn hai tin, đợi từ tin đầu", [("10:00", 0), ("11:00", 0)], "10:00"),
			("đã trả lời rồi nhắn tiếp thì tính từ tin sau", [("10:00", 0), ("10:30", 1), ("12:00", 0)], "12:00"),
			("đã trả lời hết", [("10:00", 0), ("10:30", 1)], None), ("trả lời sau lúc ghi thì lúc đó vẫn đợi", [("10:00", 0), ("17:30", 1)], "10:00"),
			("nhắn sau lúc ghi", [("17:30", 0)], None), ("không còn tin", [], None)):
		la(ten, ht.cho_tu_luc([(_t(g), ra) for g, ra in tin], _t("17:00")), mong and _t(mong))


@ca("v1163: chốt két là việc của người về sau cùng: còn đồng nghiệp đang làm hay sắp vào ca thì không giữ người về trước")
def _nguoi_sau():
	def r(nv, bd, kt, vao=None, ra=None):
		return {"nhan_vien": nv, "bd": _t(bd), "kt": _t(kt), "vao_luc": vao, "ra_luc": ra}
	toi = r("A", "06:00", "14:00", "06:00")
	for ten, nhom, luc, mong in (("một mình", [], "14:00", False), ("người sau đã vào", [r("B", "14:00", "22:00", "13:55")], "14:00", True),
			("người sau trễ 60 phút", [r("B", "14:00", "22:00")], "15:00", True), ("người sau trễ quá 60 phút", [r("B", "14:00", "22:00")], "15:01", False),
			("người kia đã về", [r("B", "06:00", "14:00", "06:00", "13:50")], "14:00", False), ("ca người kia đã hết mà không tới", [r("B", "13:30", "14:00")], "14:10", False),
			("ca phát sinh không có giờ, đang làm", [dict(r("B", "06:00", "14:00", "06:00"), bd=None, kt=None)], "14:00", True)):
		la(ten, ht.con_nguoi_sau("A", [toi] + nhom, _t(luc)), mong)


class _So:
	"""Sổ Vagabond Viec Ca giả: chỉ giữ dòng mà _luu ghi."""
	def __init__(self):
		self.dong = {}

	def luu(self, r, ma, gt, cu, bg):
		self.dong[ma] = _fr._dict(self.dong.get(ma) or {}, name=ma, ma_viec=ma, ten_viec=ht.TEN[ma], cau_hinh=ht.MA_CH, han_den=bg)
		self.dong[ma].update(gt)
		return self.dong[ma]


def _ra(cd, nguon, chan_ra=0, so=None, viec=()):
	"""Chạy thật kiem_ra_ca và cho_cua_toi, chỉ thay phần đọc và ghi dữ liệu. nguon: {mã: [phiếu] | None | lỗi}."""
	so, nk = so or _So(), []

	def mot(ma):
		def f(b, tu):
			x = nguon.get(ma)
			if isinstance(x, Exception):
				raise x
			return None if x is None else {"con": list(x), "mo": {"loai": ma}}
		return f
	khoi = dict(cv.lay_cai_dat({"cai_dat": {"chan_ra": chan_ra, "chan_dem": 0}}), he_thong=cd)
	dong = [_fr._dict(name="LC-1", ngay=NAY, bo_phan="Phục vụ - TV", diem="d1", nhan_vien="NV-1", vao_luc=NAY + " 06:00:00")]
	with um.patch.object(cv, "cai_dat", lambda: khoi), um.patch.object(cv, "dam_bao", lambda *a: 0), um.patch.object(cv, "viec_cua_dong", lambda r: list(viec)), \
			um.patch.object(ht, "NGUON", {m: mot(m) for m in ht.MA}), um.patch.object(ht, "_boi_canh", lambda *a: _fr._dict()), \
			um.patch.object(ht, "_da_ghi", lambda dong: dict(so.dong)), um.patch.object(ht, "_luu", so.luu), \
			um.patch.object(_fr, "db", um.MagicMock()), um.patch.object(_fr, "session", _fr._dict(user="nv@example.com"), create=True), \
			um.patch.object(_fr, "log_error", lambda *a, **k: nk.append(a[-1])), um.patch.object(_fr, "get_traceback", lambda: "", create=True), \
			um.patch.object(_fr.utils, "now_datetime", lambda: _t("14:00"), create=True):
		the = cv.cho_cua_toi(None, dong, BG)
		try:
			cv.kiem_ra_ca(dong)
			ra = "ra"
		except _fr.ValidationError as e:
			ra = str(e)
		return ra, the, so, nk


@ca("v1163: ba việc khoá: còn phiếu thì chặn Ra ca dù công tắc chung đang tắt, xử lý xong thì ra được, không ai phải bấm Đã xong")
def _khoa():
	for ma in sorted(ht.KHOA_DUOC):
		ra, the, so, _n = _ra(_bat(**{ma: 2}), {ma: ["P1", "P2"]})
		dung("%s chặn: %s" % (ma, ra), ht.TEN[ma] + " (còn 2 " in ra and "Không làm được" in ra)
		la(ma + ": thẻ khoá nút, chưa ghi điểm", (the["con_chan"], the["chan_bat"], the["ds"][0]["mau"], so.dong), (1, 1, "r", {}))
		ra, the, so, _n = _ra(_bat(**{ma: 2}), {ma: []})
		la(ma + ": hết phiếu", (ra, the["con_chan"], the["chan_bat"], the["xong"], so.dong[ma]["trang_thai"], so.dong[ma]["ho_ten_xong"]),
			("ra", 0, 0, 1, cv.XONG, "Máy tự kiểm"))
	la("ca này không dính việc đó: không có dòng, không có điểm", _ra(_bat(nhan_hang=2), {"nhan_hang": None})[:2], ("ra", None))


@ca("v1163: chuyển sang Chỉ nhắc hay Tắt thì không giữ ai nữa; tắt là không hiện, không tính điểm")
def _tat():
	for ma in ht.MA_SALES:
		ra, the, so, _n = _ra(_bat(**{ma: 1}), {ma: ["P1"]})
		la(ma + " của v1229: hiện trên thẻ, vẫn ra ca, không ghi điểm ai", (ra, the["con_chan"], len(the["ds"]), so.dong), ("ra", 0, 1, {}))
	for ma in [x for x in ht.MA if x not in ht.MA_SALES]:
		ra, the, so, _n = _ra(_bat(**{ma: 1}), {ma: ["P1"]})
		la(ma + " chỉ nhắc: vẫn ra, còn sót được ghi", (ra, the["con_chan"], the["chan_bat"], len(the["ds"]), so.dong[ma]["trang_thai"], ht.doc_ma(so.dong[ma]["gia_tri"])),
			("ra", 0, 0, 1, cv.CHUA, ["P1"]))
		ra, the, so, _n = _ra(_bat(**{ma: 0}), {ma: ["P1"]})
		la(ma + " tắt: ra được, không hiện, không ghi", (ra, the, so.dong), ("ra", None, {}))


@ca("v1163: máy đọc một việc bị lỗi thì ghi lỗi và bỏ qua việc đó, không giữ người, việc khác vẫn kiểm")
def _loi():
	ra, the, so, nk = _ra(_bat(nhan_hang=2, giao_hang=2), {"nhan_hang": RuntimeError("hỏng"), "giao_hang": []})
	la("ra được, việc kia vẫn ghi", (ra, sorted(so.dong), len(the["ds"])), ("ra", ["giao_hang"], 1))
	dung("có ghi lỗi", nk and all("nhan_hang" in x for x in nk))
	with um.patch.object(ht, "cac_dong", side_effect=RuntimeError("hỏng")):
		la("lỗi ngoài dự kiến", _ra(_bat(nhan_hang=2), {"nhan_hang": ["P1"]})[0], "ra")


@ca("v1163: kẹt thật: báo lý do thì Ra ca được, việc vẫn 0 điểm tới khi quản lý chấp nhận; phiếu xong thì thành Xong")
def _ket():
	so = _So()
	so.luu(None, "nhan_hang", {"trang_thai": cv.KHONG, "ly_do": "Hàng chưa tới", "gia_tri": '["P1"]', "luc_xong": BG}, None, BG)
	ra, the, so, _n = _ra(_bat(nhan_hang=2), {"nhan_hang": ["P1"]}, so=so)
	la("ra được, giữ lý do", (ra, the["con_chan"], the["ds"][0]["k"], so.dong["nhan_hang"]["ly_do"]), ("ra", 0, "khong", "Hàng chưa tới"))
	v = so.dong["nhan_hang"]
	la("điểm: chờ xét 0, chấp nhận thì không tính, không chấp nhận 0",
		[cv.tinh_viec(dict(v, xet=x), BG)["diem"] for x in ("", cv.CHAP_NHAN, cv.KHONG_CHAP_NHAN)], [0, None, 0])
	la("việc thường chờ xét vẫn như cũ", cv.tinh_viec(dict(v, cau_hinh="q-1"), BG)["diem"], None)
	la("phiếu xong sau đó", _ra(_bat(nhan_hang=2), {"nhan_hang": []}, so=so)[2].dong["nhan_hang"]["trang_thai"], cv.XONG)
	la("quản lý đã xét hay đã chấm thì máy không ghi đè", [ht.ket_qua_moi(x, [], BG) for x in ({"trang_thai": cv.KHONG, "xet": cv.CHAP_NHAN}, {"trang_thai": cv.XONG, "diem_qly": "0"})], [None, None])


@ca("v1163 (Codex #1157): đơn giao cùng ngày bật mà lập trước giờ bật thì không tính; đơn đặt trước giao từ hôm sau vẫn tính")
def _moc_giao():
	def d(ten, giao, lap):
		return _fr._dict(name=ten, trang_thai="Đang giao", ngay_giao=giao, creation=lap, ma_don=ten, khach="Khách giả")
	ds = [d("truoc", NAY, NAY + " 08:00:00"), d("sau", NAY, NAY + " 14:00:01"), d("dat_truoc", "2026-12-30", "2026-12-20 09:00:00")]
	with um.patch.object(_fr, "get_all", lambda *a, **k: ds):
		b = _fr._dict(user="u", nay="2026-12-30")
		la("bật lúc 14 giờ", ht._giao_hang(b, BG)["con"], ["sau", "dat_truoc"])
		ds[1:] = []
		la("chỉ có đơn trước lúc bật thì không có việc", ht._giao_hang(b, BG), None)


@ca("v1163 (Codex #1157): giữ đủ mã còn sót dù nhiều phiếu; phiếu cuối chưa xử lý thì chưa phải Xong muộn; tin báo đúng số")
def _nhieu_phieu():
	ma = ["P%d" % i for i in range(1, 121)]
	so = _ra(_bat(nhan_hang=1), {"nhan_hang": ma})[2]
	v = so.dong["nhan_hang"]
	la("đủ mã", ht.doc_ma(v["gia_tri"]), ma)
	la("tin", ht.cau_con_sot([v]), "Còn sót: Nhận hàng chuyển tới 120")


@ca("v1163 (Codex #1157): hai ca nối tiếp: lý do báo ở ca nào cũng được đọc khi Ra ca, trùng việc thì ca sau thắng")
def _da_ghi_hai_ca():
	ds = [_fr._dict(name="V2", lich_ca="LC-2", ma_viec="nhan_hang"), _fr._dict(name="V1", lich_ca="LC-1", ma_viec="nhan_hang"), _fr._dict(name="V3", lich_ca="LC-1", ma_viec="giao_hang")]
	hoi = []
	with um.patch.object(_fr, "get_all", lambda dt, filters=None, **k: hoi.append(filters["lich_ca"]) or ds):
		x = ht._da_ghi([{"name": "LC-1"}, {"name": "LC-2"}])
	la("đọc cả hai ca", (hoi, x["nhan_hang"].name, x["giao_hang"].name), ([["in", ["LC-1", "LC-2"]]], "V2", "V3"))


@ca("v1163 (Codex #1161): một phiếu thì mở thẳng, nhiều phiếu thì gửi đủ từng phiếu; Thu mua có cả yêu cầu lẫn đơn mua thì chọn được cả hai")
def _duong_mo():
	d = [_fr._dict(name="P%d" % i) for i in (1, 2)]
	la("một", ht._mo("nhap_kho", [ht._dong_mo("Phiếu nhập", d[0])]), {"loai": "nhap_kho", "ma": "P1"})
	x = ht._mo("nhap_kho", [ht._dong_mo("Phiếu nhập", i, NAY + " 00:00:00", "Kho") for i in d])
	la("hai", (x["ma"], [i["ma"] for i in x["ds"]], x["ds"][0]), ("", ["P1", "P2"], {"ma": "P1", "ten": "Phiếu nhập P1", "ngay": NAY, "phu": "Kho"}))
	from vagabond import gom_mua
	b = _fr._dict(bo_phan="Thu mua - TV", nay=NAY)
	for mr, po, mong in ((["MR1"], [], {"loai": "gom_mua", "ma": ""}), ([], ["PO1"], {"loai": "don_mua", "ma": "PO1"}), (["MR1"], ["PO1"], ["gom_mua", None])):
		with um.patch.object(gom_mua, "dong_cho_gom", lambda: [{"phieu": "MR1"}], create=True), um.patch.object(_fr, "get_all", lambda *a, **k: list(mr)), \
				um.patch.object(ht, "_don_mua_no", lambda **k: list(po)):
			x = ht._thu_mua(b, TU)
		la("thu mua %s %s" % (mr, po), [i.get("loai") for i in x["mo"]["ds"]] if x["mo"].get("ds") else x["mo"], mong)


@ca("v1163 (Codex #1161): báo Không làm được giữa ca chưa phải kết quả cuối; ghi xong thì là đã chốt")
def _chot():
	sau = NAY + " 17:00:00"
	bao = {"trang_thai": cv.KHONG, "luc_xong": BG, "han_den": BG}
	la("chưa có, mới báo, đã ghi, việc khác đã ghi", [ht.da_chot(x) for x in ({}, {"a": bao}, {"a": dict(bao, han_den=sau)}, {"a": bao, "b": {"trang_thai": cv.CHUA, "han_den": sau}})],
		[False, False, True, True])


@ca("v1163: điểm lúc Ra ca: xong 10, còn sót 0, xử lý xong trong 24 giờ là Xong muộn 5; không tự bấm Đã xong được")
def _diem():
	sau = NAY + " 15:00:00"
	la("ba mức", [cv.tinh_viec({"cau_hinh": ht.MA_CH, "trang_thai": t, "han_den": BG, "luc_xong": sau}, sau)["diem"] for t in (cv.XONG, cv.CHUA, cv.XONG_MUON)], [10, 0, 5])
	hs = _fr._dict(nhan_vien="NV-1", ho_ten="Người Thử")
	with um.patch.object(cv, "_doc_khoa", lambda ma: {"name": ma, "cau_hinh": ht.MA_CH, "trang_thai": cv.CHUA}):
		try:
			cv._danh_dau(hs, "VC-1", "xong", None, None, None, BG)
			dung("phải từ chối bấm tay", False)
		except _fr.ValidationError as e:
			dung("câu báo", "máy tự biết xong" in str(e))
	with um.patch.object(cv, "_hs", lambda: hs):
		try:
			cv.danh_dau("ht:nhan_hang", "xong")
			dung("phải từ chối", False)
		except _fr.ValidationError as e:
			dung("câu báo", "máy tự biết xong" in str(e))


@ca("v1163: tin Ra ca cho quản lý ghi còn sót việc gì ngay dòng hai, một tin duy nhất; xong hết thì không có dòng này")
def _tin():
	ds = [{"ten_viec": "Nhận hàng chuyển tới", "trang_thai": cv.KHONG, "ly_do": "máy treo", "gia_tri": '["P1"]'},
		{"ten_viec": "Trả lời khách đang chờ", "trang_thai": cv.CHUA, "gia_tri": '["H1","H2","H3"]'}, {"ten_viec": "Chốt két", "trang_thai": cv.XONG, "gia_tri": "[]"}]
	cau = ht.cau_con_sot(ds)
	la("câu", cau, "Còn sót: Nhận hàng chuyển tới 1, kẹt: máy treo; Trả lời khách đang chờ 3")
	luot = {"loai": "Ra ca", "luc": BG, "ho_ten": "Người Thử", "cho_xac_nhan": 0}
	r = {"ten_ca": "Ca Sáng", "gio_vao": "06:00", "gio_ra": "14:00", "vao_luc": NAY + " 06:00:00", "ra_luc": BG}
	_td, than = bc.soan(luot, [r], "Phục vụ", "Quầy", [{}], cau)
	la("đứng dòng hai", than.split("\n")[1], cau)
	dung("xong hết thì không có", "Còn sót" not in bc.soan(luot, [r], "Phục vụ", "Quầy", [{}], ht.cau_con_sot(ds[2:]))[1])


@ca("v1163: không bày mã nội bộ hay chữ cấm; màn thẻ và màn cài đặt chạy đúng khi bấm")
def _man():
	chu = " ".join(ht.TEN.values()) + " ".join(ht.CACH.values())
	dung("chữ", "anh chị" not in chu.lower() and "shipper" not in chu.lower())
	kq = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/viec_he_thong_1163.js")], capture_output=True, text=True, timeout=60)
	dung("hành vi màn:\n" + kq.stdout[-1500:] + kq.stderr[-500:], kq.returncode == 0)
