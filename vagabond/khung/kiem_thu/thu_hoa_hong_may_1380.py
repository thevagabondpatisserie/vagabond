# -*- coding: utf-8 -*-
"""v1384 máy tự tính hoa hồng Sales, Marketing, Quản lý cửa hàng (chính sách anh Việt duyệt 03/12/2026).

Các con số mong đợi lấy từ ví dụ trong docs/de-xuat-chinh-sach-hoa-hong-11-2026.md. Người, đơn là dữ liệu giả.
"""
import datetime

from vagabond.khung.kiem_thu import nen
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import hoa_hong_may as m
from vagabond import kpi, phi_giao

TR = 1000000
D = datetime.date


def _so(**thang):
	"""doc_so từ doanh thu theo ngày: {"bo_online": {"2027-01-10": 650}} đơn vị triệu."""
	def doc(tu, den):
		ra = dict.fromkeys(m.O_SO, 0.0)
		for o, ds in thang.items():
			ra[o] = float(sum(v for d, v in ds.items() if str(tu) <= d <= str(den)) * TR)
		return ra
	return doc


def _chuoi(vai, doc, cac_ky, giu=(D(2027, 1, 1), None), muc=None, **kw):
	truoc, ra = [], []
	for ky in cac_ky:
		k = m.tinh_phieu(vai, ky, giu, doc, muc or dict(m.MUC), truoc, **kw)
		ra.append(k)
		if k:
			truoc.append(k)
	return ra


Q1 = ("2027-01", "2027-02", "2027-03")


@ca("v1384 Sales: dời đơn qua tháng không được lợi, hai cách bán cùng tổng quý ra cùng một số tiền")
def _quy():
	deu = _so(bo_online={"2027-01-10": 600, "2027-02-10": 600, "2027-03-10": 700})
	doi = _so(bo_online={"2027-01-10": 650, "2027-02-10": 550, "2027-03-10": 700})
	la("bán đều", [k["hoa_hong"] for k in _chuoi(m.SALES, deu, Q1)], [0, 0, 3 * TR])
	ra = _chuoi(m.SALES, doi, Q1)
	la("dời 50 triệu", [k["hoa_hong"] for k in ra], [1500000, 0, 1500000])
	la("chỉ tháng cuối quý quyết toán", [k["quyet_toan"] for k in ra], [0, 0, 1])
	la("tổng các dòng bằng số phải trả", [sum(d["tien"] for d in k["dong"]) for k in ra], [k["hoa_hong"] for k in ra])
	la("tính lại tháng cuối ra cùng số", m.tinh_phieu(m.SALES, "2027-03", (D(2027, 1, 1), None), doi, dict(m.MUC), ra[:2])["hoa_hong"], 1500000)


@ca("v1384 Sales: tạm tính quá tay thì tháng sau trừ dần vào hoa hồng, không ra số âm, không trừ lương")
def _chi_thua():
	doc = _so(bo_online={"2027-01-10": 800, "2027-02-10": 300, "2027-03-10": 300, "2027-04-10": 700, "2027-05-10": 800})
	ra = _chuoi(m.SALES, doc, Q1 + ("2027-04", "2027-05"))
	la("số trả", [k["hoa_hong"] for k in ra], [6 * TR, 0, 0, 0, 3 * TR])
	la("còn phải trừ", [k["no_sau"] for k in ra], [0, 0, 6 * TR, 3 * TR, 0])
	dung("phiếu nói rõ không trừ lương", any("không trừ lương" in x for x in ra[2]["nhac"]))


@ca("v1384 làm không trọn quý: mốc và trần theo số ngày, nghỉ việc quyết toán ngay, không đòi lại phần thừa")
def _khong_tron():
	giu = (D(2027, 1, 1), D(2027, 2, 15))
	doc = _so(bo_online={"2027-01-10": 600, "2027-02-10": 400, "2027-02-20": 900})
	ra = _chuoi(m.SALES, doc, Q1, giu)
	la("46/90 ngày: 3% x (1.000 trừ 920)", ra[1]["hoa_hong"], 2400000)
	la("hết giữ vị trí thì không có phiếu", ra[2], None)
	thua = _so(bo_online={"2027-01-10": 800, "2027-02-10": 200})
	la("đổi vị trí: phần thừa trừ dần", [k["no_sau"] for k in _chuoi(m.SALES, thua, Q1[:2], giu)], [0, 3600000])
	la("nghỉ việc: không đòi lại", [k["no_sau"] for k in _chuoi(m.SALES, thua, Q1[:2], giu, nghi_viec=True)], [0, 0])
	vao = m.tinh_phieu(m.SALES, "2027-01", (D(2027, 1, 17), None), _so(bo_online={"2027-01-20": 300}), dict(m.MUC))
	la("vào giữa tháng: mốc 600 x 15/31", vao["hoa_hong"], round(0.03 * (300 - 600 * 15 / 31) * TR))


@ca("v1384 Marketing: quảng cáo càng đắt tỷ lệ càng giảm đều, tính cả bánh ổ online lẫn nhận tại quầy")
def _marketing():
	def bo(qc):
		doc = _so(bo_online={"2027-01-10": 600}, bo_d1={"2027-01-11": 200}, qc={"2027-01-12": qc})
		return m.tinh_phieu(m.MARKETING, "2027-01", (D(2027, 1, 1), None), doc, dict(m.MUC))
	la("8%, 10%, 12,5%, 15%, 20%", [bo(x)["hoa_hong"] for x in (64, 80, 100, 120, 160)],
		[3000000, 3000000, 2250000, 1500000, 1500000])
	dung("quá 100 triệu thì nhắc xem giám đốc duyệt chưa", any("duyệt trước" in x for x in bo(120)["nhac"]))
	dung("trong mức thì không nhắc", not any("duyệt trước" in x for x in bo(100)["nhac"]))
	def app(km):
		doc = _so(app={"2027-01-10": 450 * (1 - km)}, app_km={"2027-01-10": 450 * km})
		return m.tinh_phieu(m.MARKETING, "2027-01", (D(2027, 1, 1), None), doc, dict(m.MUC))["hoa_hong"]
	la("khuyến mãi 15%, 18%, 21%, 25%", [app(x) for x in (.15, .18, .21, .25)], [3825000, 1845000, 0, 0])


@ca("v1384 Quản lý cửa hàng: 5% bánh ổ và bánh theo mùa nhận tại quầy, ShopeeFood chưa khai chỉ tiêu thì không đoán")
def _cua_hang():
	doc = _so(bo_d1={"2027-01-10": 40}, mua_d1={"2027-01-10": 10}, shopee={"2027-01-10": 60}, bo_online={"2027-01-10": 900})
	giu = (D(2027, 1, 1), None)
	k = m.tinh_phieu(m.CUA_HANG, "2027-01", giu, doc, dict(m.MUC))
	la("5% x 50 triệu", k["hoa_hong"], 2500000)
	dung("nói rõ chưa khai", any("chưa khai" in d["cach"] for d in k["dong"]))
	la("chỉ tiêu 50 triệu", m.tinh_phieu(m.CUA_HANG, "2027-01", giu, doc, dict(m.MUC, ch_sp_ct=50 * TR))["hoa_hong"], 2600000)
	la("chỉ tiêu 0 là tính từ đồng đầu", m.tinh_phieu(m.CUA_HANG, "2027-01", giu, doc, dict(m.MUC, ch_sp_ct=0))["hoa_hong"], 3100000)


@ca("v1384 trần: giới thiệu nằm trong 6 triệu một tháng, bánh theo mùa 4 triệu tính gộp cả mùa")
def _tran():
	doc = _so(bo_online={"2027-01-10": 1000}, mua_online={"2027-01-10": 1000, "2027-02-10": 1000})
	giu = (D(2027, 1, 1), None)
	k = m.tinh_phieu(m.SALES, "2027-01", giu, doc, dict(m.MUC), (), 1 * TR)
	la("12 triệu còn 5 vì đã có 1 triệu giới thiệu", k["thuong"], 5 * TR)
	la("tổng các dòng", sum(d["tien"] for d in k["dong"]), k["hoa_hong"])
	la("mùa Tết hai tháng chỉ 4 triệu", [x["mua"] for x in _chuoi(m.SALES, doc, Q1[:2])], [3 * TR, 1 * TR])
	la("tháng 11, 12 một mùa; tháng 1 mùa khác", (m.mua_cua("2026-11") == m.mua_cua("2026-12"), m.mua_cua("2026-12") == m.mua_cua("2027-01")), (True, False))


def _hd(**k):
	return dict({"posting_date": "2027-01-05", "custom_nguon": "Pancake", "discount_amount": 0}, **k)


@ca("v1384 xếp hoá đơn: trừ giảm giá, bỏ phí giao, tờ hoàn mang số âm, hàng tặng và nội bộ không tính")
def _xep():
	mon = [{"item_code": "A", "item_group": m.NHOM_BO, "amount": 800000}, {"item_code": "B", "item_group": "Bánh nướng", "amount": 200000},
		{"item_code": m.MA_PHI_GIAO, "item_group": "Dịch vụ Bán hàng", "amount": 50000}]
	d = m.xep_hoa_don(_hd(discount_amount=100000), mon, "TCV")
	la("bánh ổ, món kèm sau giảm 10%", (round(d["bo"]), round(d["kem"]), d["d1"]), (720000, 180000, 1))
	la("giao tận nơi và lấy ở điểm Sales không phải đơn của quầy", [m.xep_hoa_don(_hd(), mon, x)["d1"] for x in ("", "SALES", "sales")], [0, 0, 0])
	tra = m.xep_hoa_don(_hd(), [{"item_code": "B", "item_group": "Bánh nướng", "amount": -200000}], "", 1)
	s = m.gom([m.xep_hoa_don(_hd(), mon), tra], {}, "2027-01-01", "2027-01-31")
	la("trả lại món kèm của đơn bánh ổ", (round(s["bo_online"]), round(s["kem_online"])), (800000, 0))
	la("món kèm bán lẻ không kèm bánh ổ", m.gom([m.xep_hoa_don(_hd(), mon[1:])], {}, "2027-01-01", "2027-01-31")["kem_online"], 0)
	la("app giao hàng", (lambda x: (x["kenh"], x["shopee"], round(x["tong"]), round(x["km"])))(m.xep_hoa_don(
		_hd(custom_nguon="ShopeeFood", discount_amount=200000), mon[:2])), ("app", 1, 800000, 200000))
	la("bill tại quầy không vào", m.xep_hoa_don(_hd(custom_nguon="Tại chỗ"), mon)["kenh"], "khac")
	la("giảm hết cả đơn", m.xep_hoa_don(_hd(discount_amount=2000000), mon)["bo"], 0)
	la("bị loại", [m.bi_loai({k: 1}) for k in ("vgb_huy", "vgb_noi_bo", "vgb_qua_tang", "vgb_tang_loai", "custom_hop_dong")] + [m.bi_loai(_hd())],
		[True] * 5 + [False])
	la("mã phí giao một nguồn", m.MA_PHI_GIAO, phi_giao.MA_PHI_GIAO)


@ca("v1384 kế toán bỏ khoản app của một tháng: tháng đó và quyết toán quý đều không tính, tháng khác giữ nguyên")
def _bo_app():
	hd = [m.xep_hoa_don(_hd(custom_nguon="ShopeeFood", posting_date=d), [{"item_code": "A", "item_group": "Bánh nướng", "amount": 1000000}])
		for d in ("2027-01-05", "2027-02-05")] + [m.xep_hoa_don(_hd(), [{"item_code": "A", "item_group": m.NHOM_BO, "amount": 700000}])]
	s = m.gom(hd, {}, "2027-01-01", "2027-03-31", {"2027-01"})
	la("chỉ còn app tháng 2, bánh ổ tháng 1 còn nguyên", (s["app"], s["shopee"], s["bo_online"]), (1000000, 1000000, 700000))
	la("không bỏ tháng nào", m.gom(hd, {}, "2027-01-01", "2027-03-31")["app"], 2000000)


def _ban(ngay, trieu, goc=None):
	d = m.xep_hoa_don(_hd(posting_date=ngay), [{"item_code": "A", "item_group": m.NHOM_BO, "amount": trieu * TR}])
	return dict(d, goc=goc) if goc else d


def _da_tra(ky, thuong, vai=m.SALES, mua=0, **o):
	return dict({"ky": ky, "vai": vai, "thuong": thuong, "mua": mua, "gt": 0, "no_sau": 0}, **o)


@ca("v1384 trả hàng sau khi đổi người: thu người đã nhận tiền theo tỷ lệ tiền hoàn trên tiền đơn (F2b, F2c), không trừ người mới, mỗi tờ một lần, chưa trả thì không thu")
def _tra_sau_ban_giao():
	hd = [_ban("2027-01-10", 800), _ban("2027-02-10", 700), _ban("2027-02-20", -100, "2027-01-10"), _ban("2027-03-05", -50, "2027-01-10")]
	a, b = (D(2027, 1, 1), D(2027, 1, 31)), (D(2027, 2, 1), None)
	muc = lambda ky: dict(m.MUC)
	la("người mới tháng 2", m.tinh_phieu(m.SALES, "2027-02", b, lambda t, d: m.gom(hd, {}, t, d), dict(m.MUC))["hoa_hong"], 3 * TR)
	# Đơn duy nhất 800 triệu đã trả 5,4 triệu: trả 100 thu 675.000, trả thêm 50 thu 337.500.
	cu = [_da_tra("2027-01", 5400000)]
	thu = lambda t, d, cu=cu: m.thu_hoi(m.SALES, a, hd, {}, muc, cu, t, d)
	la("thu đúng người cũ, từng tháng", (thu("2027-01-31", "2027-02-28"), thu("2027-02-28", "2027-03-31")), (675000, 337500))
	la("gộp hai tháng bằng tổng", thu("2027-01-31", "2027-03-31"), 1012500)
	la("không có hàng trả mới thì 0", thu("2027-03-31", "2027-04-30"), 0)
	la("chưa trả đồng nào thì không thu", (thu("2027-01-31", "2027-03-31", []), thu("2027-01-31", "2027-03-31", [_da_tra("2027-01", 0)])), (0, 0))
	het = hd[:2] + [_ban("2027-02-20", -800, "2027-01-10")]
	la("trả hết đơn thì thu đúng số đã trả, không hơn", m.thu_hoi(m.SALES, a, het, {}, muc, cu, "2027-01-31", "2027-02-28"), 5400000)
	la("tờ trả phiếu cũ đã trừ rồi thì nền là phần còn lại", m.thu_hoi(m.SALES, a, hd, {}, muc, [_da_tra("2027-01", 2400000, hoan_den="2027-02-28")], "2027-02-28", "2027-03-31"),
		round(2400000 * 50 / 700))
	k = m.tinh_phieu(m.CUA_HANG, "2027-02", (D(2027, 2, 1), None), _so(bo_d1={"2027-02-10": 20}), dict(m.MUC), thu=3 * TR)
	la("trừ vào hoa hồng vị trí mới, còn lại mang sang", (k["hoa_hong"], k["no_sau"]), (0, 2 * TR))
	la("trả hàng trước khi chốt phiếu thì trừ ngay vào phiếu đó", [m.gom([_ban("2027-01-05", 100), _ban("2027-02-03", -40, "2027-01-05")], {}, "2027-01-01",
		"2027-01-31", (), x)["bo_online"] for x in ("2027-02-05", "2027-02-02")], [60 * TR, 100 * TR])


@ca("v1384 mỗi khoản chia theo tiền của khoản đó: đơn app, món kèm, ShopeeFood, tháng bị bỏ khoản app")
def _thu_tung_khoan():
	giu, muc = (D(2027, 1, 1), D(2027, 3, 31)), (lambda k: dict(m.MUC, ch_sp_ct=50 * TR))
	def app(ngay, trieu, goc=None):
		d = m.xep_hoa_don(_hd(posting_date=ngay, custom_nguon="ShopeeFood"), [{"item_code": "B", "item_group": "Bánh nướng", "amount": trieu * TR}])
		return dict(d, goc=goc) if goc else d
	hd = [_ban("2027-01-10", 2000), app("2027-01-11", 300), app("2027-04-10", -30, "2027-01-11")]
	# Bánh ổ 1,5% x 200 = 3 triệu, app 1% x 300 = 3 triệu. Trả 30 trên 300 triệu app: 10% của 3 triệu.
	thu = lambda cu: m.thu_hoi(m.MARKETING, giu, hd, {}, muc, cu, "2027-03-31", "2027-04-30")
	la("app", thu([_da_tra("2027-03", 6 * TR, m.MARKETING)]), 300000)
	la("bị trần còn một nửa thì thu một nửa", thu([_da_tra("2027-03", 3 * TR, m.MARKETING)]), 150000)
	la("tháng đã bỏ khoản app thì đơn app không có gì để thu", thu([_da_tra("2027-01", 3 * TR, m.MARKETING, app_bo=1)]), 0)
	la("ShopeeFood vượt chỉ tiêu: 1% x 250 triệu, trả 10%", m.thu_hoi(m.CUA_HANG, giu, hd, {}, muc, [_da_tra("2027-01", 2500000, m.CUA_HANG)], "2027-03-31", "2027-04-30"), 250000)


@ca("v1384 giới thiệu nằm trong trần: một mình cũng không quá 6 triệu một tháng, 18 triệu một quý")
def _tran_gioi_thieu():
	giu, doc = (D(2027, 1, 1), None), _so(bo_online={"2027-01-10": 1000})
	k = m.tinh_phieu(m.SALES, "2027-01", giu, doc, dict(m.MUC), (), 7 * TR)
	la("giới thiệu 7 triệu chỉ trả 6", (k["gt"], k["thuong"]), (6 * TR, 0))
	dung("phiếu ghi phần vượt", any("vượt trần" in x for x in k["nhac"]))
	cu = [{"ky": ky, "vai": m.SALES, "thuong": 6 * TR, "mua": 0, "gt": 0, "no_sau": 0} for ky in Q1[:2]]
	k = m.tinh_phieu(m.SALES, "2027-03", giu, _so(), dict(m.MUC), cu, 20 * TR)
	la("quý: 12 triệu đã trả, giới thiệu chỉ còn 6", k["gt"], 6 * TR)
	la("phần đã trả thừa trừ luôn vào giới thiệu, còn lại mang sang", (k["gt_tra"], k["hoa_hong"], k["no_sau"]), (0, 0, 6 * TR))
	la("đổi số kỳ trước thì dấu vân đổi", m.dau_van(cu) == m.dau_van([dict(cu[0], thuong=0), cu[1]]), False)


@ca("v1384 vẫn giữ vị trí mà đơn quý trước bị trả: thu lại đúng phần quý đó; nợ trừ cả vào giới thiệu")
def _tra_don_quy_truoc():
	hd = [_ban("2027-01-10", 1900), _ban("2027-04-20", -100, "2027-01-10")]
	giu, ky4 = (D(2027, 1, 1), None), m.dau_ky_tinh(m.SALES, "2027-04")
	thu = m.thu_hoi(m.SALES, (giu[0], D(2027, 3, 31)), hd, {}, lambda k: dict(m.MUC), [_da_tra("2027-03", 3 * TR)], "2027-03-31", "2027-04-30")
	la("3 triệu x 100 / 1.900", (str(ky4), thu), ("2027-04-01", round(3 * TR / 19)))
	la("giữa quý: Sales tính từ đầu quý, cửa hàng từ đầu tháng", [str(m.dau_ky_tinh(v, "2027-05")) for v in (m.SALES, m.CUA_HANG)], ["2027-04-01", "2027-05-01"])
	doc = lambda a, b: m.gom(hd, {}, a, b)
	la("không trừ thêm lần nữa vào doanh thu quý này", doc("2027-04-01", "2027-04-30")["bo_online"], 0)
	thu = 3 * TR
	k = m.tinh_phieu(m.SALES, "2027-04", giu, doc, dict(m.MUC), (), 1 * TR, thu=thu)
	la("giới thiệu 1 triệu trừ hết, nợ còn 2", (k["hoa_hong"], k["gt_tra"], k["no_sau"]), (0, 0, 2 * TR))
	no = [{"ky": "2027-03", "vai": m.SALES, "thuong": 0, "mua": 0, "gt": 0, "no_sau": 6 * TR}]
	k = m.tinh_phieu(m.SALES, "2027-04", giu, _so(), dict(m.MUC), no, 6 * TR)
	la("nợ 6, giới thiệu 6: không trả, hết nợ", (k["hoa_hong"], k["gt_tra"], k["no_sau"], k["gt"]), (0, 0, 0, 6 * TR))
	k = m.tinh_phieu(m.SALES, "2027-04", giu, _so(bo_online={"2027-04-10": 700}), dict(m.MUC), [dict(no[0], no_sau=1 * TR)], 2 * TR)
	la("trừ hoa hồng trước, giới thiệu giữ đủ", (k["hoa_hong"], k["gt_tra"], k["no_sau"]), (2 * TR, 2 * TR, 0))
	la("tổng các dòng", sum(d["tien"] for d in k["dong"]), k["hoa_hong"])


@ca("v1384 hàng trả qua nhiều quý: quý nào thu quý đó; thưởng mùa vụ của mùa đã hết thu theo tỷ lệ, mùa đang chạy không thu ở đây")
def _tra_nhieu_quy():
	muc, giu = (lambda k: dict(m.MUC)), (D(2027, 1, 1), None)
	hd = [_ban("2027-01-10", 1900), _ban("2027-04-10", 2000), _ban("2027-04-20", -95, "2027-01-10"), _ban("2027-07-20", -100, "2027-04-10")]
	cu = [_da_tra("2027-03", 3 * TR), _da_tra("2027-06", 6 * TR)]
	thu = lambda cuoi, t, d: m.thu_hoi(m.SALES, (giu[0], cuoi), hd, {}, muc, cu, t, d)
	la("tháng 4 thu quý I 5% của 3, tháng 7 thu quý II 5% của 6", (thu(D(2027, 3, 31), "2027-03-31", "2027-04-30"), thu(D(2027, 6, 30), "2027-06-30", "2027-07-31")), (150000, 300000))

	def mua(ngay, trieu, goc=None):
		d = m.xep_hoa_don(_hd(posting_date=ngay), [{"item_code": "M", "item_group": m.NHOM_MUA, "amount": trieu * TR}])
		return dict(d, goc=goc) if goc else d
	ban = [mua("2027-07-10", 2000), mua("2027-10-10", 1000)]
	cu = [_da_tra("2027-07", 0, mua=4 * TR), _da_tra("2027-10", 0), _da_tra("2027-12", 0)]
	tra = lambda hd, nay, cu=cu: m.thu_hoi_mua([(m.SALES, giu)], hd, muc, cu, "2027-12-31", "2028-01-31", nay)
	la("mùa đã trả 4 triệu cho 3.000: trả 300 thu 10%", tra(ban + [mua("2028-01-10", -300, "2027-07-10")], "Tết 2028"), 400000)
	la("trả hết đơn tháng 10 thu một phần ba", tra(ban + [mua("2028-01-10", -1000, "2027-10-10")], "Tết 2028"), round(4 * TR / 3))
	la("mùa đang chạy không thu ở đây", tra(ban + [mua("2028-01-10", -300, "2027-07-10")], "Trung thu 2027"), 0)
	la("mùa chưa trả thì không thu", tra(ban + [mua("2028-01-10", -300, "2027-07-10")], "Tết 2028", []), 0)
	la("đọc đủ mùa và quý", [m.dau_mua(k) for k in ("2027-10", "2027-11", "2027-09", "2027-02")], ["2027-07", "2027-10", "2027-07", "2027-01"])


def _mot_nam(cac, rd):
	"""Một năm bán giả có trả hàng rải rác: số máy trả cộng dồn trừ cho số đúng theo chính sách, phải bằng 0.

	cac: các lần giữ vị trí của một người [(vai, (từ, tới))], tới None là giữ tới hết."""
	hd = []
	# Giám đốc đổi mức giữa năm: mức Sales, Marketing và trần từ đầu quý, có lúc nằm giữa mùa Trung thu.
	ban = [{"tu": "2027-%02d-01" % t, "muc": {"tran_mua": rd.choice([3, 4, 6]) * TR, "tran_thang": rd.choice([5, 6, 8]) * TR, "sl_mua": rd.choice([.2, .3, .5]),
		"mk_mua": rd.choice([.2, .3]), "sl_pt": rd.choice([2, 3])}} for t in (4, 7, 10)] + [{"tu": "2027-%02d-01" % t, "muc": {"ch_pt": rd.choice([3, 5])}} for t in (5, 8, 11)] + [{"tu": "2000-01-01", "muc": {"ch_sp_ct": 30 * TR}}]
	muc = lambda k: m.muc_cua(ban, k)  # noqa: E731
	qc = {"2027-%02d-05" % i: rd.choice([0, 60, 90]) * TR for i in range(1, 13)}
	bo_app = {"2027-%02d" % i for i in range(1, 13) if rd.random() < .3}
	for i in range(36):
		ngay = "2027-%02d-%02d" % (i // 3 + 1, rd.randint(1, 28))
		app = i % 3 == 2
		bo, mua = (0, rd.choice([200, 500, 1500]) * TR) if rd.random() < .4 else (rd.choice([200, 400, 700]) * TR, 0)
		g = dict(ngay=ngay, kenh="dat", shopee=0, d1=rd.random() < .3, bo=bo, mua=mua, kem=20 * TR if bo else 0, co_bo=1, tong=0, km=0)
		if app:
			g.update(kenh="app", shopee=rd.random() < .5, bo=0, mua=0, kem=0, tong=rd.choice([40, 100]) * TR, km=rd.choice([5, 15]) * TR)
		hd.append(g)
		if rd.random() < .4:
			p = rd.choice([.3, .6, 1])
			hd.append(dict(g, ngay=str(D.fromisoformat(ngay) + datetime.timedelta(rd.randint(1, 120))), goc=ngay,
				**{o: -g[o] * p for o in ("bo", "mua", "kem", "tong", "km")}))
	thang = ["2027-%02d" % i for i in range(1, 13)] + ["2028-%02d" % i for i in range(1, 7)]
	truoc, tra = [], 0
	for ky in thang:
		i = next(i for i, (_v, g) in enumerate(cac) if m.giao(*m.dau_cuoi(ky), *g))
		vai, giu, da = cac[i][0], cac[i][1], cac[:i + 1]
		den = m.dau_cuoi(ky)[1]
		toi = den + datetime.timedelta(rd.randint(0, 8))
		co = [h for h in hd if h["ngay"] <= str(toi)]
		thu = 0
		if truoc:
			tu = m.hoan_toi(truoc[-1])
			thu = sum(m.thu_hoi(v, g, co, qc, muc, truoc, tu, toi) for v, g in [(vai, (giu[0], m.dau_ky_tinh(vai, ky) - datetime.timedelta(1)))] + cac[:i]) + m.thu_hoi_mua(
				da, co, muc, truoc, tu, toi, m.mua_cua(ky))
		k = m.tinh_phieu(vai, ky, giu, lambda a, b: m.gom(co, qc, a, b, bo_app, toi), muc(ky), truoc,
			rd.choice([0, 0, 2 * TR]) if ky < "2028" else 0, thu=thu, mua_ca=m.mua_duoc(da, co, muc, m.mua_cua(ky), toi, den))
		k.update(app_bo=ky in bo_app, hoan_den=str(toi))
		truoc.append(k)
		tra += k["hoa_hong"] + k["gt_tra"]
	# Số đúng, tính thẳng từng tờ trả: tờ phiếu chốt kỳ đã thấy thì trừ vào doanh thu kỳ đó; tờ sau đó thu theo tỷ lệ tiền.
	dung_, tra_hang = 0, [h for h in hd if h.get("goc")]
	rong = lambda o, h: sum(h[x] for x in o)
	for v, g in cac:
		for q in ([thang[i:i + 3] for i in range(0, 18, 3)] if v in m.THEO_QUY else [[k] for k in thang]):
			ky = (m.dau_cuoi(q[0])[0], m.dau_cuoi(q[-1])[1])
			kt = m.giao(*ky, *g)
			if not kt:
				continue
			p = [p for p in truoc if p["ky"] in q and p["vai"] == v and m.giao(*m.dau_cuoi(p["ky"]), *g)]
			he, chot = float(len(q)) * m.so_ngay(kt) / m.so_ngay(ky), p[-1]["hoan_den"]
			s = m.gom([dict(h, ngay=h.get("goc") or h["ngay"]) for h in hd if not h.get("goc") or h["ngay"] <= chot], qc, *kt, bo_app)
			dong = [d["tien"] for d in m.tinh_thuong(v, s, muc(q[-1]), he)]
			gt = sum(x["gt"] for x in p)
			duoc = min(muc(q[-1])["tran_thang"] * he - gt, sum(dong))
			dung_ += duoc + gt
			for h in tra_hang:
				if h["ngay"] <= chot or not m.trong(h["goc"], kt) or not sum(dong) or (h["kenh"] == "app" and h["goc"][:7] in bo_app):
					continue
				x = {m.SALES: (0 if h["d1"] else h["bo"], 0 if h["d1"] else h["kem"]), m.MARKETING: (h["bo"], h["tong"] if h["kenh"] == "app" else 0),
					m.CUA_HANG: (rong(("bo", "mua"), h) if h["d1"] and h["kenh"] == "dat" else 0, h["tong"] if h["shopee"] and h["kenh"] == "app" else 0)}[v]
				nen = {m.SALES: (s["bo_online"], s["kem_online"]), m.MARKETING: (s["bo_online"] + s["bo_d1"], s["app"]), m.CUA_HANG: (s["bo_d1"] + s["mua_d1"], s["shopee"])}[v]
				dung_ += sum(duoc * d / sum(dong) * r / n for d, r, n in zip(dong, x, nen) if n > 0)
	for ten in {m.mua_cua(k) for k in thang}:
		p = [p for p in truoc if m.mua_cua(p["ky"]) == ten]
		ty = lambda h: next((muc((h.get("goc") or h["ngay"])[:7])["sl_mua" if v == m.SALES else "mk_mua"] / 100.0 * h["mua"] for v, g in cac
			if v in m.THEO_QUY and m.trong(h.get("goc") or h["ngay"], g) and not (v == m.SALES and h["d1"])), 0.0)
		cua = [h for h in hd if h["mua"] and m.mua_cua(h.get("goc") or h["ngay"]) == ten]
		ca = sum(ty(h) for h in cua if not h.get("goc") or h["ngay"] <= p[-1]["hoan_den"])
		duoc = min(muc(p[-1]["ky"])["tran_mua"], ca)
		dung_ += duoc + (sum(duoc * ty(h) / ca for h in cua if h.get("goc") and h["ngay"] > p[-1]["hoan_den"]) if ca else 0)
	return tra - truoc[-1]["no_sau"] - dung_


@ca("v1384 một năm bán giả có hàng trả qua tháng, qua quý, qua mùa, có người đổi vị trí: cộng dồn máy trả đúng bằng số theo chính sách")
def _khop_ca_nam():
	import random
	rd = random.Random(1380)
	dau, moc = D(2027, 1, 1), [D(2027, 2, 1), D(2027, 9, 1), D(2027, 11, 1)]
	ds = [[(v, (dau, None))] for v in m.VAI]
	for a, b, c, d in ((m.SALES, m.MARKETING, m.CUA_HANG, m.SALES), (m.CUA_HANG, m.SALES, m.MARKETING, m.CUA_HANG), (m.MARKETING, m.CUA_HANG, m.SALES, m.MARKETING)):
		hom = [x - datetime.timedelta(1) for x in moc]
		ds.append([(a, (dau, hom[0])), (b, (moc[0], hom[1])), (c, (moc[1], hom[2])), (d, (moc[2], None))])
	# Rời đi rồi quay lại đúng vị trí cũ trong cùng một quý.
	for a, b in ((m.SALES, m.MARKETING), (m.MARKETING, m.SALES), (m.SALES, m.CUA_HANG)):
		ds.append([(a, (dau, D(2027, 1, 31))), (b, (D(2027, 2, 1), D(2027, 2, 28))), (a, (D(2027, 3, 1), None))])
	for cac in ds:
		la("lệch lớn nhất trong 25 năm giả, %s" % ", ".join(m.VAI[v] for v, _g in cac), round(max(abs(_mot_nam(cac, rd)) for _ in range(25)), -2), 0)


@ca("v1384 đổi mức: Sales, Marketing từ đầu quý sau, cửa hàng từ đầu tháng sau; số 0 khác ô trống; phiếu tháng cũ giữ mức cũ")
def _doi():
	la("ngày áp", [str(m.hieu_luc_som_nhat(n, "2027-02-10")) for n in ("chung", m.SALES, m.CUA_HANG)], ["2027-04-01", "2027-04-01", "2027-03-01"])
	la("cuối năm", str(m.hieu_luc_som_nhat(m.SALES, "2027-12-31")), "2028-01-01")
	ban, doi = m.doi_muc([], {"sl_pt": 2.5, "ch_pt": 4.0, "sl_kem": 5.0}, "2027-02-10")
	la("ô không đổi thì không ghi", [x[0] for x in doi], ["sl_pt", "ch_pt"])
	la("tháng 3 cửa hàng đã đổi, Sales chưa", (m.muc_cua(ban, "2027-03")["ch_pt"], m.muc_cua(ban, "2027-03")["sl_pt"]), (4.0, 3.0))
	la("tháng 4", m.muc_cua(ban, "2027-04")["sl_pt"], 2.5)
	la("tháng 2 giữ mức cũ", m.muc_cua(ban, "2027-02"), dict(m.MUC))
	la("lưu lại lần hai không sinh gì", m.doi_muc(ban, {"sl_pt": 2.5, "ch_pt": 4.0}, "2027-02-11"), (ban, []))
	ban2, _d = m.doi_muc(ban, {"sl_pt": 0.0}, "2027-02-12")
	la("0 là không có khoản này", m.muc_cua(ban2, "2027-04")["sl_pt"], 0.0)
	ban3, _d = m.doi_muc([], {"ch_sp_ct": 50 * TR}, "2027-02-03")
	la("chỉ tiêu khai lần đầu dùng luôn cho phiếu tháng 1 đang chờ", m.muc_cua(ban3, "2027-01")["ch_sp_ct"], 50 * TR)
	la("lần sau đổi thì từ tháng sau", [x[3] for x in m.doi_muc(ban3, {"ch_sp_ct": 60 * TR}, "2027-02-20")[1]], ["2027-03-01"])


@ca("v1384 mức sai và người giữ vị trí sai thì chặn lúc lưu")
def _chan():
	la("mức gốc đạt", m.loi_muc(dict(m.MUC)), [])
	for k, v in (("sl_pt", None), ("sl_pt", -1), ("sl_pt", 101), ("mk_qc_re", 20), ("mk_km_du", 21), ("mk_pt_thap", 2)):
		dung("%s = %s" % (k, v), m.loi_muc(dict(m.MUC, **{k: v})))
	n = lambda u, v, tu, den="": {"nguoi": u, "vai": v, "tu": tu, "den": den}
	la("nối tiếp nhau", m.loi_nguoi([n("a@x", m.SALES, "2027-01-01", "2027-02-15"), n("b@x", m.SALES, "2027-02-16"), n("c@x", m.MARKETING, "2027-01-01")]), [])
	dung("hai người một vị trí", "hai người" in m.loi_nguoi([n("a@x", m.SALES, "2027-01-01"), n("b@x", m.SALES, "2027-03-01")])[0])
	dung("một người hai vị trí cùng tháng", m.loi_nguoi([n("a@x", m.SALES, "2027-01-01", "2027-01-10"), n("a@x", m.MARKETING, "2027-01-20")]))
	la("đổi vị trí từ đầu tháng sau", m.loi_nguoi([n("a@x", m.SALES, "2027-01-01", "2027-01-31"), n("a@x", m.MARKETING, "2027-02-01")]), [])
	dung("thiếu ngày", m.loi_nguoi([n("a@x", m.SALES, "")]))
	la("người của kỳ", [x[0] for x in m.nguoi_cua_ky([n("a@x", m.SALES, "2027-01-01", "2027-02-15"), n("b@x", m.SALES, "2027-02-16")], "2027-02")], ["a@x", "b@x"])


@ca("v1384 phiếu máy tính không bị phép bậc thang cũ đè; từ kỳ 01/2027 bậc thang cũ ngừng trả hoa hồng")
def _duong_cu():
	class P(dict):
		__getattr__ = dict.get
		__setattr__ = dict.__setitem__
	p = P(bo=m.SALES, hoa_hong=1234, hoa_hong_tho=1234, ky="2027-01")
	la("giữ nguyên số máy tính", kpi.tinh_lai(p).hoa_hong, 1234)
	for ky, co in (("2026-12", True), ("2027-01", False)):
		x = P(bo="sales", ky=ky, cac_dong=[P(k="dt", dat=500 * TR, muc_tieu=350 * TR, trong_so=100, nguon="may")])
		la("bậc thang kỳ " + ky, kpi.tinh_lai(x, kpi.gop_cau_hinh(None)).hoa_hong > 0, co)


@ca("v1384 kỳ có hơn 500 hoá đơn, đơn gốc và tờ trả nằm hai lô đọc khác nhau: dòng hàng của đơn gốc chỉ cộng một lần")
def _doc_qua_mot_lo():
	from unittest.mock import patch

	from vagabond import hoa_hong_lap as lap

	def to(ten, **o):
		return nen.Doi({**dict.fromkeys(lap.O_HD), "name": ten, "posting_date": "2027-01-10", "custom_nguon": m.NGUON_DAT, "discount_amount": 0, **o})
	hd = [to("HD%03d" % i) for i in range(500)] + [to("TRA", is_return=1, return_against="HD000", posting_date="2027-01-20")]
	dong = {h.name: nen.Doi(parent=h.name, item_code="B", item_group=m.NHOM_BO, amount=-40 if h.is_return else 100) for h in hd}

	def lay(dt, filters=None, **_k):
		if dt == "Sales Invoice Item":
			return [dong[x] for x in dict.fromkeys(filters["parent"][1])]
		if dt == "Sales Invoice":
			return [h for h in hd if "name" not in filters or h.name in filters["name"][1]]
		return []
	with patch.object(lap.frappe, "get_all", lay, create=True), patch.object(lap, "_co", lambda dt, o: list(o)):
		ra, _kr = lap.doc_hoa_don("2027-01-01", "2027-01-31")
	la("500 đơn 100, trả 40", (len(ra), ra[0]["bo"], sum(x["bo"] for x in ra)), (501, 100, 500 * 100 - 40))
