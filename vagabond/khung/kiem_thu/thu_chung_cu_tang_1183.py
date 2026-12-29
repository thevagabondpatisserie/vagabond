# -*- coding: utf-8 -*-
"""v1183: đơn Hàng tặng khai đủ, đúng giá bảng giá, và màn duyệt chia Đủ chứng cứ / Cần xem.
Đơn, khách, mã trong ca đều bịa."""
import subprocess
import sys
from datetime import date
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import chung_cu_tang as cc, hang_tang as ht  # noqa: E402

TOT = dict(ly_do_du=True, cau_ly_do="Marketing: báo mẫu", loai="marketing", ma_ly_do="N1", so_anh=0, don_goc="", khach_that=True,
	ql_tt="Quản lý đã duyệt", ql="ql@vi.du", nguoi_xin="nv@vi.du", ql_khop=True, qua_dot=False, ql_gd=False,
	tien=0, gia=(1, "Khớp bảng giá"), lan_nhan=0, lan_xin=0, tong=300000)


def _xet(**k):
	kq = cc.ket(cc.xet(dict(TOT, **k)))
	return kq["du"], [m["k"] for m in kq["muc"] if m["dat"] != 1]


@ca("v1183 đủ chứng cứ chỉ khi MỌI mục đạt; mỗi mục hỏng hay chưa đọc được đều đẩy đơn sang Cần xem")
def _tung_muc():
	la("đơn tốt", _xet(), (1, []))
	for ten, doi, muc in [
		("thiếu lý do", dict(ly_do_du=False), "ly_do"),
		("quản lý chưa duyệt", dict(ql_tt="Chờ quản lý"), "quan_ly"),
		("không cần quản lý mà không phải quà đợt", dict(ql_tt="Không cần"), "quan_ly"),
		("tự xin tự duyệt", dict(ql="nv@vi.du"), "quan_ly"),
		("đơn đổi sau khi quản lý duyệt", dict(ql_khop=False), "quan_ly"),
		("khách đã trả tiền", dict(tien=100000), "tien"),
		("chưa đọc được sao kê", dict(tien=None), "tien"),
		("đền bù thiếu ảnh", dict(loai="den_bu", don_goc="HD-1"), "loai"),
		("đền bù chưa đọc được ảnh", dict(loai="den_bu", so_anh=None, don_goc="HD-1"), "loai"),
		("đền bù khách lẻ", dict(loai="den_bu", so_anh=1, khach_that=False, lan_nhan=None), "loai"),
		("đền bù không có đơn gốc", dict(loai="den_bu", so_anh=1, don_goc=""), "loai"),
		("đền bù chưa đọc được đơn gốc", dict(loai="den_bu", so_anh=1, don_goc=None), "loai"),
		("loại Khác", dict(loai="khac"), "loai"),
		("giá lệch", dict(gia=(0, "x")), "gia"),
		("giá chưa đọc được", dict(gia=None), "gia"),
		("người xin quá nhiều", dict(lan_xin=15), "tan_suat"),
		("người nhận quá nhiều", dict(ma_ly_do="V1", lan_nhan=2), "tan_suat"),
		("không đếm được người nhận", dict(ma_ly_do="V1", lan_nhan=None), "tan_suat"),
		("trên mức tiền", dict(tong=2000001), "gia_tri"),
	]:
		du, thieu = _xet(**doi)
		dung(ten, du == 0 and muc in thieu)
	la("đền bù đủ ảnh và đơn gốc", _xet(loai="den_bu", so_anh=1, don_goc="#D1", ma_ly_do="D1")[0], 1)
	la("quà theo đợt không cần quản lý", _xet(qua_dot=True, ql_tt="Không cần")[0], 1)
	la("giám đốc tự lập", _xet(ql_gd=True, ql_tt="Không cần")[0], 1)
	la("không có mục nào thì không phải là đủ", cc.ket([])["du"], 0)


@ca("v1183 giá từng dòng: giá riêng của điểm đứng trước giá chung; combo, món chưa có giá, khách sỉ là chưa xác minh chứ không phải đạt")
def _gia():
	d = lambda ma, rate, **k: dict(item_code=ma, item_name=ma, rate=rate, **k)
	chung, diem = {"A": 100, "B": 50}, {"A": 120}
	la("khớp giá điểm", cc.gia_dong([d("A", 120), d("B", 50)], diem, chung)[0], 1)
	la("giá chung khi điểm đã có giá riêng là lệch", cc.gia_dong([d("A", 100)], diem, chung)[0], 0)
	la("món không giá", cc.gia_dong([d("C", 10), d("B", 50)], diem, chung)[0], None)
	la("combo", cc.gia_dong([d("A", 1, combo=True)], diem, chung)[0], None)
	la("khách sỉ", cc.gia_dong([d("A", 1)], diem, chung, khong_tra=True)[0], None)
	la("lệch thắng chưa biết", cc.gia_dong([d("C", 10), d("B", 49)], diem, chung)[0], 0)
	la("phí giao không xét", cc.gia_dong([d("SHIP", 9), d("B", 50)], diem, chung, bo_qua=("SHIP",))[0], 1)


@ca("v1183 đếm số lần tặng: 90 ngày tính tới ngày đơn, bỏ chính nó và đơn sau nó, khách gộp trả chưa đếm được")
def _dem():
	r = lambda n, k, x, ng: dict(name=n, customer=k, nguoi_xin=x, ngay=ng)
	don = dict(r("X", "K1", "a@vi.du", date(2026, 12, 29)), khach_that=True)
	cung = [r("X", "K1", "a@vi.du", date(2026, 12, 29)), r("1", "K1", "b@vi.du", date(2026, 9, 30)), r("2", "K1", "a@vi.du", date(2026, 9, 29)),
		r("3", "K2", "a@vi.du", date(2026, 12, 29)), r("4", "K1", "a@vi.du", date(2026, 12, 30))]
	la("nhận 1, xin 1", cc.dem_lan(don, cung), (1, 1))
	la("khách gộp", cc.dem_lan(dict(don, khach_that=False), cung), (None, 1))


@ca("v1183 dấu chứng cứ: đổi khách, lý do, quản lý, ảnh, giá món thì lệch; tiền và số lần chỉ tính phần xấu đi; đơn duyệt bằng dấu cũ giữ nguyên")
def _dau():
	goc = ("K", "marketing", "M1", "ly do", "ql", ["/a", "/b"], [("A", 1, 100)])
	d = cc.dau(*goc)
	la("thứ tự ảnh không đổi dấu", cc.dau("K", "marketing", "M1", "ly do", "ql", ["/b", "/a"], [("A", 1.0, 100.0)]), d)
	for i, moi in enumerate(["K2", "khac", "M2", "khác", "ql2", ["/a"], [("A", 1, 90)]]):
		dung("đổi mục %d" % i, cc.doi_tren_to(cc.goi_dau(d, 0, False), cc.dau(*(goc[:i] + (moi,) + goc[i + 1:]))))
	dung("đơn cũ không có dấu", not cc.doi_tren_to("", d) and cc.doi_ngoai_to("", 5, True) == (False, ""))
	g = cc.goi_dau(d, 100, False)
	dung("trong giới hạn Data 140", len(cc.goi_dau(d, 999999999999, True)) < 140)
	la("không đổi", cc.doi_ngoai_to(g, 100, False), (False, ""))
	la("tiền giảm", cc.doi_ngoai_to(g, 0, False), (False, ""))
	la("tiền thêm", cc.doi_ngoai_to(g, 101, False)[0], True)
	la("vượt số lần", cc.doi_ngoai_to(g, 100, True)[0], True)
	la("đã vượt sẵn lúc duyệt", cc.doi_ngoai_to(cc.goi_dau(d, 0, True), 0, True), (False, ""))
	phai, cau = cc.doi_ngoai_to(g, None, False)
	dung("sao kê tạm không đọc được: chưa ghi sổ nhưng không mất quyết định duyệt", not phai and cau)
	la("lúc duyệt chưa đọc được thì không hỏi lại", cc.doi_ngoai_to(cc.goi_dau(d, None, False), None, False), (False, ""))


@ca("v1183 lý do: phải là lý do chọn sẵn và đủ phần điền kèm; gõ tay thì chưa đủ")
def _ly_do():
	for ma, _lo, nhan, can in ht.LY_DO_SAN:
		_l, ly, loi = ht.soan_ly_do(ma, "Tên giả đầy đủ 01/01, tặng dịp khai trương")
		la("soạn được " + ma, loi, "")
		dung("lý do soạn đúng thì đủ: " + ma, ht.ly_do_du(ma, ly)[0])
		if can and can != "tay":
			dung("thiếu phần kèm: " + ma, not ht.ly_do_du(ma, nhan)[0])
	dung("gõ tay", not ht.ly_do_du("", "tặng khách quen")[0] and not ht.ly_do_du("", "")[0])


class Dong(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v

	def set(self, k, v):
		self[k] = v


class To(Dong):
	def is_new(self):
		return bool(self.get("moi"))


def _to(**k):
	return To(dict(name="HD-GIA", docstatus=0, vgb_huy=0, vgb_pt_thanh_toan="Hàng tặng", custom_nguon="Zalo", vgb_quay="",
		discount_amount=20000, additional_discount_percentage=5, vgb_giam_diem=10000, vgb_giam_ud=1, vgb_ud_ban="x", vgb_km="CT",
		items=[Dong(item_code="A", rate=1, discount_amount=9, discount_percentage=9, margin_rate_or_amount=1, description=""),
			Dong(item_code="B", rate=7, description="◈ combo"), Dong(item_code="C", rate=3, description=""),
			Dong(item_code="DVBH00001", rate=30000, description="")]), **k)


def _chay(to, nguon=False, no=None):
	import vagabond
	goi = []
	otp = NS(_ha_diem=lambda si, f, ly: goi.append(("diem", f(5, 1))))
	km = NS(tra_luot_hoa_don=lambda n: goi.append(("luot", n)))

	def bang(d, dong):
		if no:
			raise RuntimeError("bịa")
		return {"A": 100}, {"A": 80, "B": 50, "DVBH00001": 1}, nguon
	with patch.dict(sys.modules, {"vagabond.diem_otp": otp, "vagabond.khuyen_mai": km, "vagabond.ban_hang": NS(DAU_COMBO="◈")}), \
			patch.object(vagabond, "diem_otp", otp, create=True), patch.object(vagabond, "khuyen_mai", km, create=True), \
			patch.object(cc, "gia_cua_don", bang):
		ht.truoc_khi_cong_tong(to)
	return goi, [d["rate"] for d in to["items"]]


@ca("v1183 đơn đổi sang tặng: trả điểm và lượt một lần, bỏ mọi khoản giảm TRƯỚC khi cộng tổng, giá theo bảng giá; combo, phí giao, món chưa có giá giữ nguyên")
def _hook():
	to = _to()
	goi, gia = _chay(to)
	la("trả điểm về 0 và lượt", goi, [("diem", 0), ("luot", "HD-GIA")])
	la("giá", gia, [100, 7, 3, 30000])
	la("hết giảm", [to.get(o) for o in ("discount_amount", "additional_discount_percentage", "vgb_giam_diem", "vgb_giam_ud", "vgb_ud_ban", "vgb_km")], [0, 0, 0, 0, "", ""])
	la("giảm ở dòng về 0", [to["items"][0][o] for o in ("discount_amount", "discount_percentage", "margin_rate_or_amount")], [0, 0, 0])
	la("lưu lần hai không trả thêm", _chay(to)[0], [])
	la("đơn đã duyệt không đụng giá", _chay(_to(vgb_tang_duyet="Đã duyệt"))[1], [1, 7, 3, 30000])
	# Nhịp đồng bộ dựng lại dòng theo giá Pancake: đơn đã duyệt giữ giá lúc duyệt theo từng món, món mới thì không.
	duyet = lambda: To(_to(vgb_tang_duyet="Đã duyệt"), get_doc_before_save=lambda: _to(items=[Dong(item_code="A", rate=100), Dong(item_code="C", rate=9)]))  # noqa: E731
	with patch.object(ht.frappe.local, "vgb_dong_bo", True, create=True):
		la("đồng bộ giữ giá đã duyệt", _chay(duyet())[1], [100, 7, 9, 30000])
	la("người sửa giá thì không bị đè", _chay(duyet())[1], [1, 7, 3, 30000])
	la("khách sỉ giữ giá", _chay(_to(), nguon=True)[1], [1, 7, 3, 30000])
	la("đơn lập ở Desk không có nguồn giữ giá", _chay(_to(custom_nguon=""))[1], [1, 7, 3, 30000])
	la("không đọc được bảng giá thì giữ giá, không chặn lưu", _chay(_to(), no=1)[1], [1, 7, 3, 30000])
	for ten, doi in [("đơn bán thường", dict(vgb_pt_thanh_toan="Tiền mặt")), ("đã huỷ", dict(vgb_huy=1)), ("đã ghi sổ", dict(docstatus=1))]:
		t = _to(**doi)
		dung(ten + " không bị đụng", _chay(t) == ([], [1, 7, 3, 30000]) and t["discount_amount"] == 20000)
	la("đơn mới tinh chưa có gì để trả", _chay(_to(moi=1))[0], [])


@ca("v1183 chứng cứ hỏng cả lượt thì đơn nằm ở Cần xem; chỉ gắn cho đơn đang chờ duyệt hoặc chờ quản lý")
def _gan():
	ds = [{"name": "A", "chang": "cho_duyet"}, {"name": "B", "chang": "cho_quan_ly"}, {"name": "C", "chang": "chua_khai"}, {"name": "D", "chang": "hoan_tat"}]

	def no(ten):
		raise RuntimeError("bịa")
	with patch.object(cc, "doc", no):
		ht._gan_chung_cu(ds)
	la("cần xem", [(r["chung_cu"]["du"] if "chung_cu" in r else "-") for r in ds], [0, 0, "-", "-"])


@ca("v1183 hành vi trên app thật: hai mục, chọn tất cả, duyệt lần lượt có xét lại, đơn hỏng báo riêng; Nhập đơn tay Hàng tặng bỏ giảm giá và mở thẳng đơn")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/duyet_tang_1183.cjs"], capture_output=True, text=True)
	dung("ca node: " + (r.stderr or r.stdout)[-900:], r.returncode == 0)


@ca("v1185 màn duyệt đơn tặng: nút Duyệt có sẵn trên thẻ, chạm một lần là mở, không tải lại danh sách, không kẹt ở câu đang đọc")
def _man_1185():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/duyet_tang_1185.cjs"], capture_output=True, text=True)
	dung("ca node: " + (r.stderr or r.stdout)[-900:], r.returncode == 0)


@ca("v1185 ảnh món trong chi tiết đơn tặng: có ảnh thì kèm, đọc ảnh hỏng vẫn đủ món")
def _anh_mon_1185():
	from vagabond import phan_tich
	mon = [{"item_code": "B1", "qty": 1}, {"item_code": "B2", "qty": 2}, {"item_code": None, "qty": 3}]
	with patch.object(phan_tich, "_anh_mon", lambda ds: {"B1": "/files/a.jpg", "B2": None}):
		la("ảnh", [m["anh"] for m in ht._gan_anh_mon(mon)], ["/files/a.jpg", "", ""])

	def hong(ds):
		raise RuntimeError("bịa")
	with patch.object(phan_tich, "_anh_mon", hong):
		la("vẫn đủ món", [(m["qty"], m["anh"]) for m in ht._gan_anh_mon(mon)], [(1, ""), (2, ""), (3, "")])


@ca("v1185 con_thieu khớp đúng điều kiện máy chủ từ chối duyệt; chưa chọn quản lý là chưa khai xong nhưng không thiếu ô nào")
def _con_thieu_1185():
	L = next(k for k in ht.NHAN_LOAI if not ht.can_anh(k))
	A = next(iter(ht.LOAI_CAN_ANH))

	def to(ten, **k):
		return dict({"name": ten, "docstatus": 0, "vgb_tang_ly_do": "Tặng khách thử bánh", "vgb_tang_loai": L,
			"vgb_tang_duyet": "Chờ duyệt", "vgb_tang_ql_tt": ht.QL_CHO, "vgb_tang_ql": "ql@vagabond.test"}, **k)
	ds = [to("DU"), to("KHONG_QL", vgb_tang_ql=""), to("LY_DO", vgb_tang_ly_do=""), to("ANH", vgb_tang_loai=A), to("CO_ANH", vgb_tang_loai=A)]
	with patch.object(ht, "dem_anh", lambda can: {t: (1 if t == "CO_ANH" else 0) for t in can}):
		ht.gan_chua_khai(ds)
	la("từng đơn", [(d["name"], d["chua_khai"], d["con_thieu"]) for d in ds],
		[("DU", 0, []), ("KHONG_QL", 1, []), ("LY_DO", 1, ["ly_do"]), ("ANH", 1, ["anh"]), ("CO_ANH", 0, [])])


@ca("v1185 ô số ở đầu màn: số đơn và số tiền cùng phạm vi, lọc một chặng không làm tiền chặng khác về 0, vẫn theo điểm và loại")
def _o_so_1185():
	def hang(ten, chang, tien, diem, loai):
		return {"name": ten, "chang_tang": chang, "grand_total": tien, "vgb_quay": diem, "vgb_tang_loai": loai, "docstatus": 0,
			"vgb_tang_duyet": "Chờ duyệt", "creation": "2026-12-29 08:00:00", "posting_date": "2026-12-29"}
	L1, L2 = ht.LOAI_TANG[0][0], ht.LOAI_TANG[1][0]

	def doc(**k):
		ds = [hang("A", "cho_duyet", 100, "D1", L1), hang("B", "cho_duyet", 20, "D3", L1), hang("C", "cho_quan_ly", 70, "D1", L1),
			hang("D", "cho_quan_ly", 5, "D1", L2), hang("E", "cho_ghi_so", 9, "D1", L1)]
		with patch.object(ht.frappe, "get_all", lambda *a, **kw: ds), patch.object(ht, "gan_chua_khai", lambda d: d), \
				patch.object(ht, "_diem_cua_don", lambda q: q), patch.object(ht.ten_nguoi, "gan", lambda *a: None), \
				patch.object(ht, "duoc_duyet", lambda *a: False), patch.object(ht, "_ten_diem", lambda: []):
			kq = ht._doc_ds_don(**k)
		dc = kq["dem_chang"]
		return [r["name"] for r in kq["dong"]], [(dc.get(c, 0), kq[t]) for c, t in (("cho_duyet", "tien_cho"), ("cho_quan_ly", "tien_cho_ql"), ("cho_ghi_so", "tien_duyet"))]
	la("không lọc", doc(), (list("ABCDE"), [(2, 120), (2, 75), (1, 9)]))
	la("chọn Chờ giám đốc", doc(chang="cho_duyet"), (["A", "B"], [(2, 120), (2, 75), (1, 9)]))
	la("chọn Chờ quản lý", doc(chang="cho_quan_ly"), (["C", "D"], [(2, 120), (2, 75), (1, 9)]))
	la("theo điểm bán", doc(chang="cho_duyet", diem="D1"), (["A"], [(1, 100), (2, 75), (1, 9)]))
	la("theo loại", doc(chang="cho_duyet", loai=L2), ([], [(0, 0), (1, 5), (0, 0)]))
