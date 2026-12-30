"""v1229 (anh Việt 30/12/2026 "Lại lỗi nữa nè em. Bàn với codex xong rồi sửa triệt để đi"): Sức khoẻ hệ thống chỉ đưa
lên việc cần người của tiệm làm; lỗi của bản cũ và lỗi kỹ thuật gom riêng. Kèm hai lỗi gốc đọc thấy trong nhật ký:
địa chỉ "12 Đ. ..." bị coi là số tiền, khách Meta không cho đọc hồ sơ thì mất tên. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")
from vagabond import hop_thu_khach as H  # noqa: E402
from vagabond import hop_thu_thuan as HT  # noqa: E402
from vagabond import kenh_zalo as K  # noqa: E402
from vagabond import suc_khoe as S  # noqa: E402
from vagabond import suc_khoe_thuan as T  # noqa: E402

BAN = datetime.datetime(2099, 3, 1, 22, 58)
SANG = datetime.datetime(2099, 3, 2, 8, 44)


def _p(moc, phut):
	return moc + datetime.timedelta(minutes=phut)


def _q(dong, moc=BAN):
	return {q["pham_vi"]: q for q in S._nguon_loi_lap(SANG, dong, moc_ban=moc) if q["tt"] != T.ON}


@ca("v1229 lỗi của bản cũ: sau cập nhật chưa lặp lại thì thôi ghi Đang lỗi; lặp lại thì hiện lại")
def _ban_cu():
	cu, moi = _p(BAN, -300), _p(BAN, 60)
	thieu = "Zalo: chưa có nhóm nhận tin Tin giả"
	q = _q([(thieu, cu), ("thong_bao: gui that bai", cu)])
	la("cả hai đã qua bản mới", [q[n]["tt"] for n in ("kenh_zalo", "thong_bao")], [T.THEO_DOI] * 2)
	dung("nói rõ mốc và không giao việc", q["kenh_zalo"]["hanh_dong"].startswith(T.KHONG_VIEC) and "22:58 01/03" in q["kenh_zalo"]["hanh_dong"])
	la("bản mới vẫn thiếu nhóm: cần quản trị chọn", _q([(thieu, cu), (thieu, moi)])["kenh_zalo"]["tt"], T.LOI)
	la("vài phút đầu máy cũ còn chạy nốt", _q([(thieu, _p(BAN, T.PHUT_DOI_BAN))])["kenh_zalo"]["tt"], T.THEO_DOI)
	la("qua mốc chờ là của bản mới", _q([(thieu, _p(BAN, T.PHUT_DOI_BAN + 1))])["kenh_zalo"]["tt"], T.LOI)
	la("không đọc được mốc: coi là đang lỗi", _q([(thieu, cu)], None)["kenh_zalo"]["tt"], T.LOI)
	la("dòng không rõ giờ: coi là đang lỗi", _q([(thieu, None)])["kenh_zalo"]["tt"], T.LOI)


@ca("v1229 cổng chặn: lỗi tiền, hoá đơn, bán hàng và việc của người trong tiệm KHÔNG bao giờ bị thu gọn, kể cả ngay sau cập nhật")
def _khong_giau():
	cu = _p(BAN, -20)
	for td in ("ban_hang tu ghi so: HDB-GIA", "Vagabond: phát hành cuối ngày 2099-03-01", "Vagabond: bù HĐĐT 2099-03-01", "Vagabond: Pancake tu choi don GIA"):
		la(td, [q["tt"] for q in _q([(td, cu)] * 5).values()], [T.LOI])
	la("đơn lệch tổng: bản mới không sửa hộ đơn", _q([("ban_hang: lech tong don Pancake", cu)])["ban_hang"]["tt"], T.LOI)
	i = [c[0] for c in T.CHUYEN_LOI].index(T.DAU_THIEU_NHOM)
	la("thiếu dấu của bản mới thì không coi là lỗi cũ", T.cho_ai({"so": 1, "chuyen": {i: 1}}, T.NHE), T.LOI)
	la("200 lỗi lạ", _q([("mo_dun_la: hỏng", cu)] * 200)["mo_dun_la"]["tt"], T.LOI)
	la("mọi chuyện nặng đã biết đều không bị thu gọn", [c[0] for i, c in enumerate(T.CHUYEN_LOI) if c[1] >= T.NANG
		and T.cho_ai({"so": 1, "chuyen": {i: 1}, "sau_ban": False}, c[1]) != T.LOI], [])
	la("chỉ lỗi khai rõ mới được thu gọn, mỗi tên khai khớp một chuyện đã biết", (T.CHI_KY_THUAT, T.HET_NHO_BAN_MOI,
		[t for t in T.CHI_KY_THUAT + T.HET_NHO_BAN_MOI if t not in [c[0] for c in T.CHUYEN_LOI]]),
		(("zalo_phat_hanh: khong doc duoc ban tin",), ("Zalo: chưa có nhóm nhận", "thong_bao: gui that bai"), []))
	# Codex #1255: câu mở đầu "Kỹ thuật ..." nhưng người trong tiệm vẫn có việc.
	moi = _p(BAN, 60)
	la("máy không nhận thông báo, còn lặp trên bản mới: cần người bật lại", _q([("thong_bao: gui that bai", moi)] * 5)["thong_bao"]["tt"], T.LOI)
	q = _q([("chi_phi_ai: có lượt gọi chưa ghi vào sổ", cu)] * 5)["chi_phi_ai"]
	la("tiền AI ghi thiếu: vẫn phải đối chiếu dù bản mới đã lên", (q["tt"], "đối chiếu tiền AI" in q["hanh_dong"]), (T.LOI, True))
	la("mọi việc giao cho người, trừ loại hết nhờ bản mới, đều không bị thu gọn", [c[0] for i, c in enumerate(T.CHUYEN_LOI)
		if c[3] and c[0] not in T.CHI_KY_THUAT + T.HET_NHO_BAN_MOI and T.cho_ai({"so": 1, "chuyen": {i: 1}, "sau_ban": False}, c[1]) != T.LOI], [])


@ca("v1229 lỗi chỉ kỹ thuật xử được: vào nhóm riêng, không nhãn Mới, chip không vàng; thành việc của người thì báo Mới")
def _ky_thuat():
	moi = _p(BAN, 60)
	q = _q([("mo_dun_la: hỏng", moi)] * 40)["mo_dun_la"]
	la("40 lỗi lạ", (q["tt"], q["muc"]), (T.KY_THUAT, T.VUA))
	a, v = T.hop_nhat(None, q, SANG)
	la("mở mà không báo", (v, T.nen_bao(v, None, a)), ("mo", False))
	la("tái phát cũng không báo", T.nen_bao("tai_phat", a, a), False)
	k = T.cho_man([a], {m: T.ON for m, _, _, _ in T.NGUON}, SANG, SANG)
	la("không đứng trong danh sách sự cố", (k["su_co"], [d["pham_vi"] for d in k["ky_thuat"]], k["tong"], k["so_moi"]), ([], ["mo_dun_la"], "x", 0))
	b, v = T.hop_nhat(a, dict(q, tt=T.LOI), SANG)
	la("thành việc của người: báo Mới dù cùng mức", (v, T.nen_bao(v, a, b)), ("nang", True))
	# Codex #1255: đã báo đúng mức này trước lần cập nhật, thu gọn rồi lặp lại thì phải gắn Mới lại.
	da = dict(a, tt=T.THEO_DOI, muc_da_bao=T.VUA)
	b2, v = T.hop_nhat(da, dict(q, tt=T.LOI), SANG)
	la("đã báo trước khi thu gọn, nay cần người lại", (v, T.nen_bao(v, da, b2)), ("nang", True))
	la("vẫn chống báo trùng khi đang cần người", T.nen_bao("nang", dict(b2, muc_da_bao=T.VUA), b2), False)
	c, v = T.hop_nhat(dict(b, can_xem=1), q, SANG)
	la("về lại kỹ thuật: bỏ nhãn Mới", (v, c["can_xem"]), ("giu", 0))
	dung("hết lặp thì vẫn tự đóng", T.la_su_co(q) and T.tu_dong(a, True, SANG)[1] == "het")
	k = T.cho_man([a, b], {}, SANG, SANG)
	la("có việc của người thì vẫn vàng", (k["tong"], len(k["su_co"]), len(k["ky_thuat"])), ("y", 1, 1))


@ca("v1229 vừa cập nhật app: lịch trễ một nhịp không mở sự cố; quá 30 phút vẫn trễ thì báo; lịch hỏng thật vẫn báo")
def _vua_cap_nhat():
	def doc(phut, cuoi, nk=None):
		viec = [{"name": "v", "method": "vagabond.ca1229.viec", "frequency": "Cron", "cron_format": "*/2 * * * *", "stopped": 0,
			"last_execution": cuoi, "creation": _p(BAN, -9000)}]
		return [q["tt"] for q in S._nguon_tac_vu(_p(BAN, phut), viec, nk or {}, moc_ban=BAN) if q["pham_vi"]]
	la("5 phút sau cập nhật", doc(5, _p(BAN, -10)), [T.THIEU_NGUON])
	la("31 phút sau vẫn trễ", doc(31, _p(BAN, -10)), [T.CU])
	la("lịch hỏng thật", doc(5, _p(BAN, 4), {"v": {"Failed": _p(BAN, 4)}}), [T.LOI])
	# Codex #1255: quá hạn mà nhật ký đã ghi hỏng thì là hỏng thật, không được miễn.
	la("quá hạn kèm lần hỏng chưa phục hồi", doc(5, _p(BAN, -15), {"v": {"Failed": _p(BAN, -15), "Complete": _p(BAN, -40)}}), [T.CU])
	la("quá hạn, lần hỏng đã phục hồi", doc(5, _p(BAN, -15), {"v": {"Failed": _p(BAN, -40), "Complete": _p(BAN, -15)}}), [T.THIEU_NGUON])
	la("mốc ở tương lai hay không có thì không tính", (T.vua_cap_nhat(_p(BAN, 5), BAN), T.vua_cap_nhat(None, BAN)), (False, False))


@ca("v1229 tồn bánh tươi: thẻ nêu tên bánh, số cái, từng kho")
def _ton_banh():
	d = [{"ma": "BANH-GIA-1", "ten": "Bánh giả A", "kho": k, "sl": n, "gt": 1000, "cuoi": "2099-02-01"} for k, n in (("Kho giả 1 - TV", 7), ("Kho giả 2 - TV", 30))]
	c = T.danh_gia_ton_banh_cu(d, SANG)["anh_huong"]
	dung("đủ tên, số, kho", "Bánh giả A (30 ở Kho giả 2, 7 ở Kho giả 1)" in c)
	nhieu = [dict(d[0], ma="M%d" % i, ten="Bánh %d" % i) for i in range(5)]
	dung("nhiều món thì gọn", "2 món khác" in T.danh_gia_ton_banh_cu(nhieu, SANG)["anh_huong"])
	dung("thiếu tên thì dùng mã", "BANH-GIA-1 (7 ở" in T.danh_gia_ton_banh_cu([dict(d[0], ten=None)], SANG)["anh_huong"])


@ca("v1229 tin Zalo: 'Đ.' là Đường thì giữ nguyên dòng địa chỉ; số tiền thật vẫn bị bỏ")
def _dia_chi():
	for c in ("Giao: 12 Đ. Tên Giả, Phường Giả", "Giao: 45/12 Đ. số 5", "Giao: 120Đ. Tên Giả", "Giao: 12 đ. số 8", "Giao: 7 Đ Ấp Giả"):
		la(c, K.bo_dong_tien("Đơn web mới\n" + c), ("Đơn web mới\n" + c, 0))
	for c in ("Tổng 500.000 đ", "Tổng 500.000 Đ", "Tổng 50000đ", "Phí 25.000 đ Khách tự trả", "Phí 1.500 đ Khách", "Thu 1500000 Đ. Khách giả", "Thu 300,000 VND",
			"Thu 200 đ ạ", "Giao: 12 Đ. Tên Giả, thu 500.000 đ"):
		la(c, K.bo_dong_tien("Tiêu đề\n" + c), ("Tiêu đề", 1))


@ca("v1229 tên khách: Meta từ chối hồ sơ thì đọc tên trong hội thoại, đúng người; cả hai đường hỏng mới ghi nhật ký")
def _ten_khach():
	def nguoi(*ds):
		return {"data": [{"id": "t_gia", "participants": {"data": [{"id": i, "name": n} for i, n in ds]}}]}
	la("không lấy tên Trang", HT.ten_tu_hoi_thoai(nguoi(("trang", "Trang giả")), "k1"), {})
	la("trả rỗng", [HT.ten_tu_hoi_thoai(x, "k1") for x in (None, {}, {"data": [{}]})], [{}] * 3)

	def chay(kenh, tra):
		goi, ghi, nk = [], [], []

		def graph(pt, duong, kenh=None, params=None):
			goi.append((duong, (params or {}).get("platform")))
			if duong == "k1":
				raise H.LoiGui("Meta từ chối")
			return tra
		db = types.SimpleNamespace(get_value=lambda *a, **k: types.SimpleNamespace(kenh=kenh, ma_khach_kenh="k1", khach=None, ten_kenh_khach=""),
			set_value=lambda dt, ten, cap, **k: ghi.append(cap), commit=lambda: None)
		from vagabond import loi_gian
		with um.patch.object(H, "_graph_trang", graph), um.patch.object(H.frappe, "db", db), um.patch.object(H, "cd", lambda: {}), \
				um.patch.object(H.P, "qua_pancake", lambda *a: False), um.patch.object(H, "bao_man", lambda *a: None), \
				um.patch.object(H.frappe, "get_traceback", lambda *a, **k: "", create=True), um.patch.object(loi_gian, "ghi", lambda *a, **k: nk.append(a[0])):
			H.lay_ten("HT-GIA")
		return goi, ghi, nk
	la("Facebook", chay("facebook", nguoi(("trang", "Trang giả"), ("k1", "Khách giả"))),
		([("k1", None), ("me/conversations", "messenger")], [{"ten_kenh_khach": "Khách giả", "ten_hien": "Khách giả"}], []))
	la("Instagram hỏi đúng nền tảng", chay("instagram", nguoi(("k1", "Khách giả")))[0][1], ("me/conversations", "instagram"))
	la("cả hai hỏng: giữ tên tạm, ghi nhật ký", chay("facebook", {"data": []})[1:], ([], ["hop_thu_khach: chưa lấy được tên khách"]))
