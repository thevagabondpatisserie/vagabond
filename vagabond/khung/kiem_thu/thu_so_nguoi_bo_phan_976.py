"""v976 Số người mỗi ca riêng của từng bộ phận. Ca khai chung cả cửa hàng cần 5 người, bộ phận có 3 người thì lúc nào
cũng bị báo thiếu và mời nhận thêm. Dữ liệu giả."""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_lich_tu_chay_955 import NV, D, T, _cd, _r


def _rieng(so=5, **k):
	cd = _cd()
	cd["ca"] = [dict(c, so_nguoi=so) for c in cd["ca"]]
	cd["bo_phan"]["BP1"].update(k)
	return cd


@ca("v976 một nguồn số người: chưa khai riêng thì theo ca; khai riêng thì theo bộ phận, 0 vẫn là 0; ca không chọn là 0; bộ phận khác không đổi")
def _nguon():
	c = {"ma": "fs", "so_nguoi": 5}

	def so(bp="BP1", **k):
		return cc.so_nguoi_ca({"bo_phan": {"BP1": k}}, bp, c)
	la("theo ca", (so(), so(can_ca=None, ca_can=["ft"]), cc.so_nguoi_ca({}, "BP1", c)), ((5, 5),) * 3)
	la("riêng", (so(can_ca=1, toi_da_ca=2), so(can_ca=1), so(can_ca=0, toi_da_ca=2), so(can_ca=0)), ((1, 2), (1, 1), (0, 2), (0, 0)))
	la("chọn ca", (so(can_ca=1, ca_can=["fs"]), so(can_ca=1, ca_can=["ft"]), so(can_ca=1, ca_can=[])), ((1, 1), (0, 0), (1, 1)))
	la("bộ phận khác", so("BP2", can_ca=1), (5, 5))


@ca("v976 lưu số người riêng: màn cũ không gửi thì giữ; xoá trống là về số của ca; số lạ, tối đa ít hơn cần, ca không có thì chặn; ca đã xoá mà từng chọn thì giữ")
def _luu():
	def luu(v, cu=None):
		loi, r = cc.kiem_cai_dat({"bo_phan": {"BP1": v}}, {"ca": [{"ma": "fs"}, {"ma": "ft"}], "bo_phan": {"BP1": cu or {}}})
		return loi or tuple(r["bo_phan"]["BP1"][k] for k in ("can_ca", "toi_da_ca", "ca_can"))
	du = {"can_ca": 1, "toi_da_ca": 2, "ca_can": ["fs", "fs"]}
	la("lưu, bỏ ca trùng", luu(du), (1, 2, ["fs"]))
	la("số không giữ là không", luu({"can_ca": 0, "toi_da_ca": ""}), (0, None, []))
	la("màn cũ", luu({}, dict(du, ca_can=["fs"])), (1, 2, ["fs"]))
	la("xoá trống", luu({"can_ca": None, "toi_da_ca": None, "ca_can": []}, du), (None, None, []))
	dung("số lạ", all("từ 0 tới 50" in str(luu({"can_ca": x})) for x in (-1, 51, "abc")))
	dung("tối đa ít hơn cần", "không được ít hơn" in luu({"can_ca": 2, "toi_da_ca": 1}))
	dung("thiếu số cần", "trước khi ghi số tối đa" in luu({"toi_da_ca": 1}))
	dung("ca lạ", "không còn trong danh sách" in luu({"can_ca": 1, "ca_can": ["zz"]}))
	la("ca đã xoá từng chọn", luu({"can_ca": 1, "ca_can": ["cu"]}, {"ca_can": ["cu"]}), (1, None, ["cu"]))


@ca("v976 ca chung cần 5, bộ phận cần 1 tối đa 2: đủ một người là hết báo thiếu; tự nhận được tới người thứ hai; lặp lịch tới hai người; ca không chọn không báo thiếu, không cho tự nhận")
def _chay():
	cd = _rieng(can_ca=1, toi_da_ca=2, ca_can=["fs"])
	ds = [_r("L%d" % i, str(T + datetime.timedelta(days=i)), "E1", nhuong_luc=None) for i in range(6)] + [_r("L9", "2026-12-28", "E2", "ft", nhuong_luc=None)]
	hs = D(name="H3", nhan_vien="E3", ho_ten="E3", bo_phan="BP1", loai_nv="")
	lc = cc.lua_chon_dang_ky(cd, "BP1")
	bg = datetime.datetime(2026, 12, 20, 9, 0)
	with patch.object(cc, "dong_lich", lambda *a, **k: ds), patch.object(cc, "_nghi_va_xin", lambda m: {}), patch.object(cc, "_bay_gio", lambda: bg), patch.object(cc, "_hom_nay", lambda: bg.date()):
		la("chỉ Chủ Nhật thiếu một", [(x["ngay"], x["ca"], x["thieu"]) for x in lt.cho_trong(cd, "BP1", T)], [("2027-01-03", "fs", 1)])
		la("số chung thì báo thiếu ảo cả tuần", sum(x["thieu"] for x in lt.cho_trong(_rieng(), "BP1", T)), 7 * 10 - 7)
		cho = tl.cho_dang_ky(hs, cd, T, lc, [], [], bg.date())["cho"]
		la("đủ mà còn nhận một; ca không chọn thì ẩn", [[cho["2026-12-28#" + k][o] for o in ("thieu", "con", "mo", "ngoai")] for k in ("fs|d1", "ft|d1")], [[0, 1, 1, 0], [0, 0, 0, 1]])

		def nhan(k, co):
			with patch.object(cc, "toi", lambda: hs), patch.object(cc, "_cd", lambda: cd), patch.object(tl.bo_phan_chung, "khoa", lambda b: None), patch.object(tl, "so_dung_ca", lambda *a: co), \
					patch.object(tl, "_lich_khoa", lambda *a: []), patch.object(tl, "_nghi", lambda *a: {}), patch.object(cc, "dong_lich", lambda *a, **q: []), patch.object(cc, "dong_moi", lambda *a: D(name="M1")):
				try:
					return tl.nhan_ca("2026-12-28", k)["ma"]
				except Exception as e:
					return str(e)
		la("người thứ hai nhận được, người thứ ba thì không", (nhan("fs|d1", 1), nhan("fs|d1", 2)), ("M1", "Ca này đã đủ người. Chọn ca khác."))
		la("ca không chọn", nhan("ft|d1", 0), "Ca này đã đủ người. Chọn ca khác.")

	truoc = [_r("P%d" % i, "2026-12-21", n) for i, n in enumerate(("E1", "E2", "E4"))]
	toi, them = [_r("Q1", "2026-12-22", "E1", "ft")], []
	nv = NV + [dict(NV[0], nhan_vien="E4", ho_ten="E4")]
	with patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: nv), patch.object(cc, "dong_lich", lambda *a, **k: truoc), patch.object(cc, "dong_moi", lambda d, h, *a: them.append(h.nhan_vien) or D(name="M1")), \
			patch.object(tl, "so_dung_ca", lambda *a: len(them)), patch.object(tl, "_nghi", lambda *a: {}), patch.object(tl, "_lich_khoa", lambda *a: []), \
			patch.object(lt, "_can_bang", lambda *a: None):  # phép chuyển ca có ca kiểm riêng ở v1005
		lt._lap(cd, "BP1", T)
		la("lặp tới tối đa hai", them, ["E1", "E2"])
		truoc[:] = toi
		for ten, c, can in (("ca không chọn", cd, []), ("tối đa 0", _rieng(can_ca=0), []), ("ca chung chưa khai số người thì vẫn lặp", _rieng(0), ["E1"])):
			them.clear()
			lt._lap(c, "BP1", T)
			la("Codex #960 " + ten, them, can)
