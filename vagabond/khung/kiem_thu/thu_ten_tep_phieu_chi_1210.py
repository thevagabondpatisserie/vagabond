"""v1210: tệp trên phiếu chi chỉ mang tên "uỷ nhiệm chi" khi thật là uỷ nhiệm chi; phiếu trả trước ghi sổ
theo ngày tiền ra; giám đốc duyệt xong thì phiếu vẫn nằm ở Việc cần làm của kế toán.

Phần thuần ở đây; tệp, bút toán, danh sách thật ở kiem_that cùng tên."""
from unittest import mock as um

import frappe as fr

from vagabond import duyet_chi as dc
from vagabond import ten_ho_so as th
from vagabond import tra_truoc as tt
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1210 loại giấy của tệp trên phiếu chi: chỉ các ô uỷ nhiệm chi mới là uỷ nhiệm chi, tệp khác là chứng từ")
def _bang():
	la("theo ô", [th.loai_giay("Payment Entry", o, "x.jpg") for o in ("vgb_chi_unc", "vgb_thu_unc", "vgb_thu_unc_tep", "", None, "tep_dinh_kem")],
		["uy-nhiem-chi", "uy-nhiem-chi", "uy-nhiem-chi", "chung-tu", "chung-tu", "chung-tu"])
	from vagabond.thu_tien import O_UNC
	la("mọi ô UNC mà phép đếm UNC khách gửi nhận đều có trong bảng", [th.LOAI_THEO_O.get(("Payment Entry", o)) for o in O_UNC], ["uy-nhiem-chi"] * len(O_UNC))
	la("lệnh chi xuất từ lô", th.loai_giay("Vagabond Lo Chi", "", "lo-chi-GIA-ban-1.xlsx"), "chung-tu")


@ca("v1210 tên gốc tự nói là uỷ nhiệm chi: nhận có dấu, không dấu, gạch nối; không nhận chữ nằm giữa từ khác")
def _ten_goc():
	for t in ("UNC-MB-FTGIA1-LC.pdf", "Uỷ nhiệm chi 01.pdf", "Uỷ-nhiệm-chi.jpg", "uynhiemchi.pdf", "ck unc gia.png", "Payment Order.pdf"):
		dung("là UNC: " + t, th.ten_la_unc(t))
	for t in ("phieu-xuat-kho.jpg", "uncle.pdf", "FUNC.pdf", "hoa don.pdf", "", None):
		dung("không là UNC: %s" % t, not th.ten_la_unc(t))


@ca("v1210 ngày ghi sổ phiếu trả trước là ngày tiền ra: nhiều dòng thì dòng cuối; chưa đủ tiền hay không phải trả trước thì giữ ngày phiếu")
def _ngay():
	pe = fr._dict(name="APP-GIA-1", paid_amount=900000.0)

	def chay(bc, chi=900000.0, neo=True):
		with um.patch.object(tt, "neo_phieu", lambda d: {"don": ["DMH-GIA"]} if neo else None), \
				um.patch.object(fr.db, "get_value", lambda *a, **k: "2027-01-05"):
			return dc._ngay_tien_ra(pe, bc, chi)
	la("ngày dòng cuối", chay({"ngay": "2027-01-04", "ma_gd": "BT"}), "2027-01-04")
	la("dòng gộp cả lô: ngày của dòng", chay({"ngay": "", "ma_gd": "BT", "lo": "LC-GIA"}), "2027-01-05")
	la("ghi sổ sớm, chưa có sao kê", chay({"ngay": "", "ma_gd": ""}, chi=0.0), None)
	la("ghi sổ sớm khi tiền mới về một phần", chay({"ngay": "2027-01-04", "ma_gd": "BT"}, chi=400000.0), None)
	la("phiếu chi khác", chay({"ngay": "2027-01-04", "ma_gd": "BT"}, neo=False), None)


@ca("v1210 việc cần làm: phiếu trả trước đã duyệt chi nằm ở nhóm chờ chuyển tiền của kế toán; Thu mua không thấy")
def _viec():
	phieu = [{"name": "APP-GIA-%d" % i, "buoc_phieu_chi": b, "ten_ncc": "NCC GIA", "tong_tien": 1000, "cho_ngay": n}
		for i, (b, n) in enumerate(((tt.TT_CHO_FIN, 1), (tt.TT_CHO_GD, 1), (tt.TT_DA_DUYET_CHI, 1), (tt.TT_DA_DUYET_CHI, 9), (tt.TT_DA_GHI_SO, 0)))]
	with um.patch.object(tt, "gom_phieu", lambda **k: phieu):
		xem = lambda vai: [(x["ma"][-1], x["buoc"], x["tt"]) for x in vcl._viec_tra_truoc(set(vai))]  # noqa: E731
		la("kế toán", xem(vcl.VAI_KE_TOAN), [("0", "cho_duyet", "cho_duyet"), ("2", "cho_chi", "cho_chi"), ("3", "cho_chi", "tre_hen")])
		la("giám đốc", [x[0] for x in xem(vcl.VAI_GIAM_DOC)], ["0", "1", "2", "3"])
		la("thu mua", xem(vcl.VAI_THU_MUA - vcl.VAI_KE_TOAN - vcl.VAI_GIAM_DOC), [])


@ca("v1210 dòng sao kê mang mã phiếu: khác tài khoản chi thì chỉ cách đổi tài khoản, đã dùng cho chứng từ khác thì không ghi, chuyển nhiều lần thì cộng phần còn")
def _bo_dong():
	d = lambda con, dung_tk=True: {"dung_tk": dung_tk, "tk": "TK GIA B", "con": con}  # noqa: E731
	la("một dòng đủ", dc.ly_do_bo_dong(1000000, [d(1000000)]), "")
	la("hai lần đủ", dc.ly_do_bo_dong(1000000, [d(400000), d(600000)]), "")
	dung("khác tài khoản", "TK GIA B" in dc.ly_do_bo_dong(1000000, [d(1000000, False)]))
	dung("một trong hai dòng khác tài khoản", "Chọn tài khoản chi" in dc.ly_do_bo_dong(1000000, [d(1000000), d(5, False)]))
	dung("đã dùng một phần", "chỉ còn 400.000 đ" in dc.ly_do_bo_dong(1000000, [d(400000)]))
	dung("đã dùng hết", dc.ly_do_bo_dong(1000000, [d(0)]))
