# -*- coding: utf-8 -*-
"""v1334: đếm bánh cuối ngày giữ Ra ca (anh Việt 01/01/2027: "nếu mà không làm thì sẽ không check out được"). Dữ liệu giả.
Chặn, tắt công tắc, báo kẹt, máy đọc lỗi của mọi việc khoá đã chạy ở thu_viec_he_thong_1163; ở đây là ai phải đếm, món nào.
"""
import datetime
import subprocess
import unittest.mock as um
from contextlib import contextmanager
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import cham_cong as cc, diem_ban, kiem_cuoi_ngay as K, kiem_kho, mua_vu_dem, viec_he_thong as ht  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
NAY = "2027-01-02"
TU = "2027-01-01 22:30:00"


def _t(gio, ngay=NAY):
	return datetime.datetime.fromisoformat("%s %s:00" % (ngay, gio))


@ca("v1334: ai đứng quầy nào đọc ở Cài đặt điểm bán; quầy tắt, điểm không có quầy thì bỏ; đứng nhiều quầy thì theo điểm làm của ca hôm nay")
def _quay():
	ds = [{"ma": "Q1", "bat": 1, "co_quay": 1, "nhan_vien": ["a", "ql"]}, {"ma": "Q2", "bat": 1, "co_quay": 1, "nhan_vien": ["b", "ql"]},
		{"ma": "Q3", "bat": 0, "co_quay": 1, "nhan_vien": ["a"]}, {"ma": "ONL", "bat": 1, "co_quay": 0, "nhan_vien": ["a"]}]
	la("một quầy", ht.quay_dem(ds, "a"), {"Q1": ["a", "ql"]})
	la("người lạ", ht.quay_dem(ds, "x"), {})
	hai = ht.quay_dem(ds, "ql")
	la("hai quầy", sorted(hai), ["Q1", "Q2"])
	mot = {"a": "Q1", "b": "Q2"}
	la("cùng điểm làm với người quầy 1", ht.quay_cua_ca(hai, mot, ["a"]), ["Q1"])
	la("không ai cùng điểm làm thì không đoán", ht.quay_cua_ca(hai, mot, []), [])
	la("một quầy thì khỏi hỏi lịch", ht.quay_cua_ca({"Q1": ["a"]}, {}, []), ["Q1"])


@contextmanager
def _tiem(lich, vai, quyen_sales=True, ds=None, bay_gio="22:30", ngay=NAY):
	"""Lịch giả chạy qua ĐÚNG _noi_dem, _con_nguoi. lich: [(nv, điểm, bộ phận, vào, ra)]; tài khoản của NV-x là x."""
	ds = ds or [{"ma": "Q1", "bat": 1, "co_quay": 1, "nhan_vien": ["a", "b", "pc"]}]
	dong = [_fr._dict(name="L%d" % i, nhan_vien="NV-" + n, diem=d, bo_phan=bp, ngay=ngay, gio_vao="06:00", gio_ra="22:30", vao_luc=v, ra_luc=r)
		for i, (n, d, bp, v, r) in enumerate(lich)]

	def loc(f, *a):
		def khop(r, k, v):
			return str(r.get(k)) in [str(x) for x in v[1]] if isinstance(v, list) else str(r.get(k)) == str(v)
		return [r for r in dong if all(khop(r, k, v) for k, v in f.items() if k != "trang_thai")]
	with um.patch.object(cc, "dong_lich", loc), um.patch.object(cc, "_nghi_va_xin", lambda ds: {}), um.patch.object(diem_ban, "ds", lambda chi_bat=False: ds), \
			um.patch.object(cc, "khung_ca", lambda *a: (_t("06:00", ngay), _t("22:30", ngay))), \
			um.patch.object(_fr, "get_roles", lambda u=None: vai.get(u, []), create=True), um.patch.object(_fr, "has_permission", lambda *a, user=None, **k: quyen_sales is True or user in (quyen_sales or ()), create=True), \
			um.patch.object(_fr, "db", um.MagicMock(get_value=lambda dt, loc, o: loc["nhan_vien"][3:])), \
			um.patch.object(_fr, "get_all", lambda *a, filters=None, **k: [_fr._dict(nguoi_dung=u, nhan_vien="NV-" + u) for u in filters["nguoi_dung"][1]]):
		def boi(nv, diem="d1", bp="Thu ngân - KT", vao=NAY + " 14:00:00", luc=None, het=None):
			luc = luc or _t(bay_gio)
			return _fr._dict(user=nv, nv="NV-" + nv, bo_phan=bp, diem=diem, ngay=ngay, nay=NAY, bay_gio=luc, het=het or luc, vao=ht._ra_luc(vao), vai=set(vai.get(nv, [])))
		yield boi


QL = ["Sales Manager"]


@ca("v1334: chỉ giữ người về sau cùng trong những người ĐẾM ĐƯỢC ở quầy; người không có quyền đếm thì không bị giữ")
def _ai():
	vao = NAY + " 14:00:00"
	vai = {"a": QL, "b": QL, "pc": []}
	lich = [("a", "d1", "Thu ngân - KT", vao, None), ("pc", "d1", "Pha chế - KT", vao, None)]
	with _tiem(lich, vai) as b:
		la("người pha chế còn ở lại mà không đếm được: vẫn là việc của thu ngân", ht._noi_dem(b("a")), ["Q1"])
	with _tiem(lich[1:], vai) as b:
		la("pha chế về sau cùng cũng không bị giữ việc mình không làm được", ht._noi_dem(b("pc")), [])
	with _tiem(lich + [("b", "d1", "Quản lý cửa hàng - KT", vao, None)], vai) as b:
		la("còn người đếm được, dù khác bộ phận: về bình thường", ht._noi_dem(b("a")), [])
	with _tiem(lich + [("b", "d1", "Quản lý cửa hàng - KT", vao, NAY + " 20:00:00")], vai) as b:
		la("người kia về trước: tới lượt mình", ht._noi_dem(b("a")), ["Q1"])
	ds = [{"ma": "Q1", "bat": 1, "co_quay": 1, "nhan_vien": ["a", "ql"]}, {"ma": "Q2", "bat": 1, "co_quay": 1, "nhan_vien": ["b", "ql"]}]
	with _tiem([("ql", "d1", "Quản lý cửa hàng - KT", vao, None), ("a", "d1", "Thu ngân - KT", vao, NAY + " 20:00:00"), ("b", "d2", "Phục vụ - KT", vao, NAY + " 21:00:00")],
			{"a": QL, "b": QL, "ql": QL}, ds=ds) as b:
		la("quản lý đứng hai quầy: chỉ quầy của ca hôm nay", ht._noi_dem(b("ql", bp="Quản lý cửa hàng - KT")), ["Q1"])
	# Codex #1408: quản lý hai quầy đang đứng quầy 2 thì không nhận hộ việc đếm của quầy 1.
	hai = [("a", "d1", "Thu ngân - KT", vao, None), ("ql", "d2", "Quản lý cửa hàng - KT", vao, None), ("b", "d2", "Phục vụ - KT", vao, NAY + " 21:00:00")]
	with _tiem(hai, {"a": QL, "b": QL, "ql": QL}, ds=ds) as b:
		la("mỗi người giữ đúng quầy mình đang đứng", (ht._noi_dem(b("a")), ht._noi_dem(b("ql", "d2", "Quản lý cửa hàng - KT"))), (["Q1"], ["Q2"]))
	with _tiem([hai[0], ("ql", "d1") + hai[1][2:]], {"a": QL, "b": QL, "ql": QL}, ds=ds) as b:
		la("quản lý đứng cùng quầy 1 thì nhận việc được", ht._noi_dem(b("a")), [])


@ca("v1334: Sales về sau cùng đếm tủ Sales; còn đồng nghiệp Sales hay không có quyền ghi thì không giữ")
def _sales():
	vao = NAY + " 08:00:00"
	mot = [("s", "bep", "Sales - KT", vao, None)]
	with _tiem(mot, {}) as b:
		la("một mình", ht._noi_dem(b("s", "bep", "Sales - KT")), ["SALES"])
	with _tiem(mot + [("s2", "nha", "Sales - KT", vao, None)], {}) as b:
		la("còn đồng nghiệp ở điểm khác", ht._noi_dem(b("s", "bep", "Sales - KT")), [])
	with _tiem(mot, {}, quyen_sales=False) as b:
		la("không ghi được số đếm", ht._noi_dem(b("s", "bep", "Sales - KT")), [])
	# Codex #1408: đồng nghiệp Sales không ghi được số đếm thì không nhận việc thay.
	with _tiem(mot + [("s2", "nha", "Sales - KT", vao, None)], {}, quyen_sales=("s",)) as b:
		la("chỉ mình ghi được", (ht._noi_dem(b("s", "bep", "Sales - KT")), ht._noi_dem(b("s2", "nha", "Sales - KT"))), (["SALES"], []))
	# Codex #1408: qua 0 giờ bảng Sales ngày cũ đã khoá, không còn chỗ ghi số nên không giữ; quầy vẫn mở lại ngày được nên vẫn giữ.
	khuya = _t("00:10", "2027-01-03")
	with _tiem(mot, {}) as b:
		la("Sales qua nửa đêm", ht._noi_dem(b("s", "bep", "Sales - KT", luc=khuya)), [])
		la("quên Ra ca, máy chấm lúc khuya theo giờ hết ca: vẫn tính", ht._noi_dem(b("s", "bep", "Sales - KT", luc=khuya, het=_t("22:30"))), ["SALES"])
	with _tiem([("a", "d1", "Thu ngân - KT", NAY + " 14:00:00", None)], {"a": QL}) as b:
		la("quầy qua nửa đêm", ht._noi_dem(b("a", luc=khuya)), ["Q1"])


@ca("v1334: món chưa đếm thì còn, đếm hết thì xong; ca vào làm trước lúc bật thì không giữ; ca chưa bấm Vào tính theo ngày")
def _mon():
	with _tiem([("a", "d1", "Thu ngân - KT", NAY + " 14:00:00", None)], {"a": QL}) as b, um.patch.object(K, "_ten_noi", lambda d: "Quầy thử"):
		with um.patch.object(K, "con_phai_dem", lambda d, n: (["M1", "M2"], ["M3"])):
			x = ht._dem_banh(b("a"), TU)
			la("còn hai món, mở thẳng tấm", (x["con"], x["xong"], x["mo"]), (["Q1|%s|M1" % NAY, "Q1|%s|M2" % NAY], ["Q1|%s|M3" % NAY], {"loai": "dem_banh", "ma": "Q1|" + NAY}))
			la("vào ca trước lúc bật", ht._dem_banh(b("a", vao="2027-01-01 14:00:00"), TU), None)
			dung("ca sau chưa bấm Vào ca vẫn giữ", ht._dem_banh(b("a", vao=None), TU)["con"])
			la("ca sau chưa bấm Vào, bật giữa ngày đó thì thôi", ht._dem_banh(b("a", vao=None), NAY + " 12:00:00"), None)
			la("còn sót tới giờ", ht.con_treo("dem_banh", ["Q1|%s|M1" % NAY, "Q1|%s|M9" % NAY]), ["Q1|%s|M1" % NAY])
		with um.patch.object(K, "con_phai_dem", lambda d, n: ([], ["M1"])):
			la("đếm hết", ht._dem_banh(b("a"), TU)["con"], [])
		with um.patch.object(K, "con_phai_dem", lambda d, n: ([], [])):
			la("tủ không có gì thì không có việc", ht._dem_banh(b("a"), TU), None)
	la("quên Ra ca: món chưa đếm vẫn tính, không lọc theo giờ lập phiếu", ht._chi_trong_ca("dem_banh", {"con": ["Q1|x|M"], "xong": []}, _t("22:30"))["con"], ["Q1|x|M"])


@ca("v1334: bật đếm bánh thì không hiện thêm dòng đếm bánh mùa; tắt đi thì dòng đếm bánh mùa hiện lại")
def _mot_dong():
	cd = lambda k: ht.lay({"dem_banh": {"che_do": k, "tu": TU}, "dem_mua": {"che_do": 1, "tu": TU}})
	nguon = {m: (lambda b, tu: {"con": ["SALES|x|X"], "mo": {}}) for m in ht.MA}
	with um.patch.object(ht, "NGUON", nguon), um.patch.object(ht, "_boi_canh", lambda *a: _fr._dict()):
		la("bật, tắt", [sorted(ht.doc({"name": "L"}, cd(k), "u", _t("22:00"))) for k in (2, 0)], [["dem_banh"], ["dem_mua"]])


@ca("v1334: danh sách phải đếm lấy đúng tấm Đếm bánh: món không có số thì bỏ, đã chốt mà chưa đếm vẫn là chưa đếm, chưa ai mở bảng thì theo tồn hôm trước, bánh mùa chỉ tính một lần")
def _danh_sach():
	def r(ma, **k):
		return _fr._dict(dict({"ma_hang": ma, "ton_dau": 0, "da_kiem": 0, "da_ban": 0, "hong": 0, "dieu_chinh": 0, "co_the_ban": 0}, **k))
	phieu = _fr._dict(tinh_trang=kiem_kho.TT_CHOT, dong=[r("M1", ton_dau=3), r("M2", ton_dau=2, da_kiem=1, kiem_tay=0), r("M3")])
	kho = {"KKD-Q1-" + NAY: phieu}
	with um.patch.object(_fr, "db", um.MagicMock(exists=lambda dt, t: t in kho)), um.patch.object(kiem_kho, "da_ban", lambda d, n: {}), um.patch.object(_fr, "get_doc", lambda dt, t: kho[t]), \
			um.patch.object(K, "getdate", lambda d: str(d)[:10]), um.patch.object(kiem_kho, "getdate", lambda d: str(d)[:10]):
		la("quầy", K.con_phai_dem("Q1", NAY), (["M1"], ["M2"]))
		truoc = _fr._dict(dong=[r("M1", co_the_ban=4), r("M2", co_the_ban=0)])
		with um.patch.object(kiem_kho, "_phieu_truoc", lambda d, n: truoc):
			la("chưa ai mở bảng", K.con_phai_dem("Q2", NAY), (["M1"], []))
		with um.patch.object(kiem_kho, "_phieu_truoc", lambda d, n: None):
			la("quầy mới tinh", K.con_phai_dem("Q2", NAY), ([], []))
		kho["KB-" + NAY] = _fr._dict(tinh_trang="Da chot", dong=[r("S1", ton_d1=2), r("S2", ton_d1=2, da_dem=1), r("MUA1", ton_d1=5), r("S3")])
		with um.patch.object(K, "_dong_mua", lambda n: {"MUA1": {}, "MUA2": {}}), um.patch.object(mua_vu_dem, "con_phai_dem", lambda n: (["MUA1"], ["MUA2"])):
			la("tủ Sales", K.con_phai_dem("SALES", NAY), (["MUA1", "S1"], ["MUA2", "S2"]))
			kho["KB-" + NAY].dong.append(r("HOP", sx=10))
			kho["KB-" + NAY].ngay = NAY
			la("dòng có số thì phải đếm", K.con_phai_dem("SALES", NAY)[0], ["MUA1", "S1", "HOP"])
			with um.patch.object(mua_vu_dem, "hop_nay", lambda n: {"HOP"}), um.patch.object(K, "_dong_mua", lambda n: {}), um.patch.object(K, "_ten_noi", lambda d: "Sales"), \
					um.patch.object(K, "_ten_nguoi", lambda ds: {}), um.patch.object(K, "_dong", lambda s, d, n: {"ma": d.ma_hang, "ten": d.ma_hang, "size": "", "ket": None}):
				la("v1419 hộp quà thêm tay vào bảng ngày: không giữ Ra ca, không lên tấm đếm, không tính ở màn Hôm nay, màn cũ gửi số thì bỏ",
					("HOP" in K.con_phai_dem("SALES", NAY)[0], "HOP" in [x["ma"] for x in K._bang("SALES", kho["KB-" + NAY])["dong"]], K._noi(True, "Sales", kho["KB-" + NAY])["can"],
						K._luu_mua(NAY, [{"ma": "HOP", "so": {"dem_sx": 0}}, {"ma": "S1", "so": {"dem_sx": 2}}])[0]), (False, False, 3, [{"ma": "S1", "so": {"dem_sx": 2}}]))


@ca("v1334: trang Kiểm bánh thật: link của quầy mở được tấm Đếm bánh đúng ngày; chốt khi còn món chưa đếm thì nói trước (hanh_vi/dem_banh_ra_ca_1334.js)")
def _man():
	kq = subprocess.run(["node", str(GOC / "vagabond/khung/kiem_thu/hanh_vi/dem_banh_ra_ca_1334.js")], capture_output=True, text=True, timeout=60)
	dung(kq.stdout[-1500:] + kq.stderr[-800:], kq.returncode == 0)
