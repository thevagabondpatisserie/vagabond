# -*- coding: utf-8 -*-
"""v780 Lô chi MB: máy kiểm hồ sơ APP, xuất tệp lô, đối chiếu sau chi.

Anh Việt chốt chín quyết định ngày 10/12/2026. Ca chốt:
  - năm mức, nặng nhất thắng; từng luật công nợ nhà cung cấp ra đúng mức;
  - ngưỡng là Cài đặt, ô trống là mặc định, 0 là giá trị người dùng chọn;
  - THỨ TỰ LINH HOẠT: hồ sơ chờ giám đốc vào lô được như hồ sơ đã duyệt;
  - bản lô: đổi một ô dữ liệu chi là sang bản mới, chấp nhận của bản cũ hết
    hiệu lực, kế toán duyệt và xuất tệp bằng bản cũ thì bị từ chối;
  - tệp XLSX: dữ liệu từ A3, chặn công thức, đọc lại đếm dòng, cộng tiền, dò mã;
  - sau chi: một dòng đúng số là khớp, chờ giám đốc khi hồ sơ chưa duyệt,
    tách hai dòng là cần đối chiếu;
  - "Ghi nhận các dòng đã khớp" đi đúng điều kiện v727 và đúng thân ghi nhận
    của kế toán, không đường ghi sổ mới; hồ sơ chưa duyệt không bị ghi.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import json
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402

D = dt.date
CD = dict(lc.MAC_DINH)
HOM = D(2026, 12, 10)


def _x(**doi):
	x = {
		"trang_thai": "Da duyet", "loai": "NCC", "so_tien": 5000000, "phai_chuyen": 5000000,
		"hoa_don": [{"ten": "PI-GIA-1", "docstatus": 1, "con_no": 5000000, "so_tien": 5000000}],
		"khoan_khong_hd": 0, "nhap": [{"hoa_don": "PI-GIA-1", "co_nhap": 1, "sl_hd": 10, "tien_hd": 5000000, "sl_nhap": 10, "tien_nhap": 5000000}],
		"stk": "0001112223", "ds_tk_ncc": [{"so": "0001112223", "sua": D(2026, 6, 1), "nh": "NGAN HANG GIA - Chi nhanh gia"}], "ncc_khac": [],
		"ngan_hang_chuan": "NGAN HANG GIA - Chi nhanh gia", "da_chi": 0, "so_gd_chi": 0, "lo_khac": "", "trung": [],
		"nhac_mb": [], "ma_mat": False, "co_email": True, "hom_nay": HOM,
		# v816: tài khoản chi của dòng và của lô (một nguồn, MB).
		"nguon": {"tk": "112-GIA-MB", "ten": "MB-GIA-0001", "mb": True}, "nguon_lo": "112-GIA-MB",
	}
	x.update(doi)
	return x


def _kq(**doi):
	return lc.kiem_dong(_x(**doi), CD)


@ca("v780 lô chi: hồ sơ sạch là Đạt; nặng nhất thắng (Bị chặn > Chưa kiểm > Cần xem > Đạt)")
def _muc():
	la("sạch", _kq()["ket_qua"], lc.DAT)
	la("gộp rỗng là Đạt", lc.gop_muc([]), lc.DAT)
	la("chặn thắng xem", lc.gop_muc([(lc.XEM, "a"), (lc.CHAN, "b"), (lc.CHUA, "c")]), lc.CHAN)
	la("chưa kiểm thắng xem", lc.gop_muc([(lc.XEM, "a"), (lc.CHUA, "c")]), lc.CHUA)


@ca("v780 lô chi: thứ tự linh hoạt, hồ sơ chờ giám đốc vào lô như đã duyệt; chưa qua kế toán, đã thanh toán, loại lạ thì chặn")
def _trang_thai():
	la("chờ giám đốc", _kq(trang_thai="Cho giam doc")["ket_qua"], lc.DAT)
	la("chờ kế toán bị chặn", _kq(trang_thai="Cho ke toan")["ket_qua"], lc.CHAN)
	la("đã thanh toán bị chặn", _kq(trang_thai="Da thanh toan")["ket_qua"], lc.CHAN)
	# v816: hoàn ứng vào lô được (anh Việt 14/12/2026); loại lạ vẫn chặn.
	la("loại không chuyển bằng lô bị chặn", _kq(loai="Loai la gia")["ket_qua"], lc.CHAN)


@ca("v780 lô chi: số tiền, hoá đơn, chưa tính được số phải chuyển")
def _tien():
	la("số lô khác số phải chuyển", _kq(so_tien=5000002)["ket_qua"], lc.CHAN)
	la("lệch 1 đồng vẫn đạt", _kq(so_tien=5000001, hoa_don=[])["ket_qua"], lc.DAT)
	la("chưa tính được là Chưa kiểm", _kq(phai_chuyen=None)["ket_qua"], lc.CHUA)
	la("hoá đơn chưa ghi sổ", _kq(hoa_don=[{"ten": "PI-X", "docstatus": 0, "con_no": 0, "so_tien": 1}])["ket_qua"], lc.CHAN)
	la("trả vượt dư nợ", _kq(hoa_don=[{"ten": "PI-X", "docstatus": 1, "con_no": 4000000, "so_tien": 5000000}])["ket_qua"], lc.CHAN)
	la("khoản chưa có hoá đơn là Cần xem", _kq(khoan_khong_hd=1)["ket_qua"], lc.XEM)
	la("số 0 bị chặn", _kq(so_tien=0, phai_chuyen=0, hoa_don=[])["ket_qua"], lc.CHAN)


@ca("v780 lô chi: khoản từ 100 triệu luôn Cần xem; ngưỡng là Cài đặt, 0 là tắt")
def _nguong():
	la("99.999.999 đạt", _kq(so_tien=99999999, phai_chuyen=99999999, hoa_don=[], nhap=[])["ket_qua"], lc.DAT)
	la("100 triệu cần xem", _kq(so_tien=100000000, phai_chuyen=100000000, hoa_don=[], nhap=[])["ket_qua"], lc.XEM)
	cd0 = dict(CD, lo_chi_nguong_xem=0.0)
	la("ngưỡng 0 là tắt luật", lc.kiem_dong(_x(so_tien=300000000, phai_chuyen=300000000, hoa_don=[], nhap=[]), cd0)["ket_qua"], lc.DAT)


@ca("v780 lô chi: lệch phiếu nhập 2% tối đa 200.000 đ, số lượng và tiền tính riêng")
def _lech_nhap():
	def n(**d):
		g = {"hoa_don": "PI-1", "co_nhap": 1, "sl_hd": 100, "tien_hd": 5000000, "sl_nhap": 100, "tien_nhap": 5000000}
		g.update(d)
		return lc.kiem_nhap([g], CD)[0]
	la("lệch tiền 2% của 5 triệu (100.000) chưa vượt", n(tien_hd=5100000), [])
	la("lệch tiền 100.001 vượt", len(n(tien_hd=5100001)), 1)
	la("hoá đơn 50 triệu lệch 300.000 (dưới 2%) vẫn vượt trần 200.000", len(n(tien_nhap=50000000, tien_hd=50300000)), 1)
	la("lệch số lượng 3% riêng, tiền khớp", len(n(sl_hd=103)), 1)
	la("cả hai cùng lệch ra hai câu", len(n(sl_hd=103, tien_hd=5300000)), 2)
	ra, _n = lc.kiem_nhap([{"hoa_don": "PI-KG", "co_nhap": 1, "sl_hd": 1.4, "tien_hd": 200000, "sl_nhap": 1, "tien_nhap": 200000}], CD)
	la("số lượng lẻ 1 kg với 1,4 kg (lệch 40%, dưới 0,5 đơn vị) vẫn Cần xem", len(ra), 1)
	ra, _n = lc.kiem_nhap([{"hoa_don": "PI-KG", "co_nhap": 1, "sl_hd": 1.01, "tien_hd": 200000, "sl_nhap": 1, "tien_nhap": 200000}], CD)
	la("số lượng lẻ lệch 1% dưới ngưỡng 2% thì qua", len(ra), 0)
	la("tiền vẫn có dung sai nửa đồng", lc.lech_vuot(1000000, 1000000.4, 0), False)
	ra, nhac = lc.kiem_nhap([{"hoa_don": "PI-DV", "co_nhap": 0}], CD)
	la("hoá đơn dịch vụ không nối phiếu nhập: chỉ nhắc", (ra, len(nhac)), ([], 1))
	# v1025: dùng chung phép so với màn Rà hồ sơ của giám đốc.
	chia = {"co_nhap": 1, "mon": "Bột giả", "sl_nhap": 4, "tien_nhap": 1600000, "sl_moi_hd": 4}
	la("một phiếu nhập chia hai hoá đơn không báo lệch", lc.kiem_nhap([dict(chia, hoa_don="PI-1", sl_hd=1, tien_hd=400000),
		dict(chia, hoa_don="PI-2", sl_hd=3, tien_hd=1200000)], CD), ([], []))
	ra, nhac = lc.kiem_nhap([dict(chia, hoa_don="PI-1", sl_hd=4, tien_hd=1300000)], CD)
	la("hoá đơn thấp hơn phiếu nhập chỉ nhắc", (ra, len(nhac)), ([], 1))
	la("Cần xem lên dòng", _kq(nhap=[{"hoa_don": "PI-1", "co_nhap": 1, "sl_hd": 100, "tien_hd": 5300000, "sl_nhap": 100, "tien_nhap": 5000000}])["ket_qua"], lc.XEM)


@ca("v780 lô chi: tài khoản nhận phải có trong danh sách của NCC; mới sửa trong 30 ngày Cần xem; trùng NCC khác, ngân hàng lạ bị chặn")
def _tai_khoan():
	la("tài khoản lạ", _kq(stk="0009998887")["ket_qua"], lc.CHAN)
	la("chưa có số", _kq(stk="")["ket_qua"], lc.CHAN)
	la("sửa 29 ngày trước", _kq(ds_tk_ncc=[{"so": "0001112223", "sua": HOM - dt.timedelta(days=29), "nh": "NGAN HANG GIA - Chi nhanh gia"}])["ket_qua"], lc.XEM)
	la("sửa đúng 30 ngày trước thì qua", _kq(ds_tk_ncc=[{"so": "0001112223", "sua": HOM - dt.timedelta(days=30), "nh": "NGAN HANG GIA - Chi nhanh gia"}])["ket_qua"], lc.DAT)
	la("cùng số với NCC khác", _kq(ncc_khac=["NCC-GIA-2"])["ket_qua"], lc.CHAN)
	la("ngân hàng không khớp danh mục", _kq(ngan_hang_chuan="")["ket_qua"], lc.CHAN)
	k = _kq(ngan_hang_chuan="NGAN HANG KHAC GIA - Chi nhanh gia")
	la("đúng số nhưng ngân hàng hồ sơ khác ngân hàng đã khai cho số đó: chặn", (k["ket_qua"], "khác ngân hàng đã khai" in " ".join(c for _m, c in lc.kiem_tk(
		"0001112223", _x()["ds_tk_ncc"], [], "NGAN HANG KHAC GIA - Chi nhanh gia", HOM, CD))), (lc.CHAN, True))
	hai = [{"so": "0001112223", "sua": D(2026, 6, 1), "nh": "NGAN HANG KHAC GIA - Chi nhanh gia"}, {"so": "0001112223", "sua": D(2026, 6, 1), "nh": "NGAN HANG GIA - Chi nhanh gia"}]
	la("cùng số khai ở hai ngân hàng: khớp một cặp là qua", _kq(ds_tk_ncc=hai)["ket_qua"], lc.DAT)
	la("tài khoản đã khai chưa ghi ngân hàng: Cần xem", _kq(ds_tk_ncc=[{"so": "0001112223", "sua": D(2026, 6, 1), "nh": ""}])["ket_qua"], lc.XEM)
	cd = dict(CD, lo_chi_tk_moi_ngay=0)
	la("cài 0 ngày là tắt luật tài khoản mới", lc.kiem_dong(_x(ds_tk_ncc=[{"so": "0001112223", "sua": HOM, "nh": "NGAN HANG GIA - Chi nhanh gia"}]), cd)["ket_qua"], lc.DAT)


@ca("v780 lô chi: chống trả hai lần (sao kê đã có tiền ra mang mã, đang ở lô khác, trùng NCC cùng số tiền)")
def _trung():
	la("đã ra đủ tiền", _kq(da_chi=5000000, so_gd_chi=1)["ket_qua"], lc.CHAN)
	la("đã ra một phần", _kq(da_chi=2000000, so_gd_chi=1)["ket_qua"], lc.XEM)
	la("lô khác giữ", _kq(lo_khac="LC-261210-001")["ket_qua"], lc.CHAN)
	la("trùng số tiền", _kq(trung=["APP-GIA-2"])["ket_qua"], lc.XEM)
	la("nội dung mất mã", _kq(ma_mat=True)["ket_qua"], lc.CHAN)
	la("cắt chữ là Cần xem", _kq(nhac_mb=["Nội dung dài quá 140 ký tự nên đã cắt bớt"])["ket_qua"], lc.XEM)
	k = _kq(co_email=False)
	la("thiếu email chỉ nhắc", (k["ket_qua"], len(k["nhac"])), (lc.DAT, 1))


@ca("v780 lô chi: Cài đặt đọc tabSingles, ô trống là mặc định, 0 là giá trị đã chọn, chữ hỏng bỏ qua")
def _cai_dat():
	hang = [("lo_chi_lech_pt", "0"), ("lo_chi_nguong_xem", ""), ("lo_chi_tk_moi_ngay", "45"), ("lo_chi_lech_tran", "abc")]
	with um.patch.object(fr.db, "sql", lambda *a, **k: hang):
		c = lc.cai_dat()
	la("0 giữ nguyên", c["lo_chi_lech_pt"], 0.0)
	la("trống là mặc định", c["lo_chi_nguong_xem"], 100000000.0)
	la("số ngày là số nguyên", c["lo_chi_tk_moi_ngay"], 45)
	la("chữ hỏng là mặc định", c["lo_chi_lech_tran"], 200000.0)


def _dong(**doi):
	d = {"ho_so": "APP-GIA-1", "so_tk": "0001112223", "ten_nhan": "CONG TY GIA", "ngan_hang": "NGAN HANG GIA",
		"so_tien": 5000000, "noi_dung": "VAGABOND APP-GIA-1 THANH TOAN"}
	d.update(doi)
	return d


@ca("v780 lô chi: bản lô đổi khi đổi BẤT KỲ ô dữ liệu chi, thứ tự, thêm bớt hồ sơ; không đổi thì giữ bản")
def _ban():
	goc = [_dong(), _dong(ho_so="APP-GIA-2", noi_dung="VAGABOND APP-GIA-2 THANH TOAN")]
	dau = lc.dau_van_tay(goc)
	la("bản đầu", lc.ban_moi(0, "", dau), 1)
	la("không đổi giữ bản", lc.ban_moi(3, dau, lc.dau_van_tay([dict(x) for x in goc])), 3)
	for k, v in (("so_tk", "0001112224"), ("ten_nhan", "CONG TY KHAC"), ("ngan_hang", "NGAN HANG KHAC"), ("so_tien", 5000001), ("noi_dung", "VAGABOND APP-GIA-1")):
		moi = [dict(goc[0], **{k: v}), goc[1]]
		la("đổi %s sang bản mới" % k, lc.ban_moi(3, dau, lc.dau_van_tay(moi)), 4)
	la("đảo thứ tự sang bản mới", lc.ban_moi(3, dau, lc.dau_van_tay(goc[::-1])), 4)
	la("bớt hồ sơ sang bản mới", lc.ban_moi(3, dau, lc.dau_van_tay(goc[:1])), 4)


@ca("v780 lô chi: kế toán duyệt chỉ khi không còn Bị chặn, Chưa kiểm, và mọi Cần xem đã chấp nhận ĐÚNG bản này")
def _duyet():
	la("rỗng", len(lc.ly_do_chua_duyet([], 1)), 1)
	la("đạt hết", lc.ly_do_chua_duyet([{"ho_so": "A", "ket_qua": lc.DAT}], 2), [])
	la("cần xem đã chấp nhận bản 2", lc.ly_do_chua_duyet([{"ho_so": "A", "ket_qua": lc.XEM, "chap_nhan_ban": 2}], 2), [])
	la("chấp nhận bản 1 không dùng cho bản 2", len(lc.ly_do_chua_duyet([{"ho_so": "A", "ket_qua": lc.XEM, "chap_nhan_ban": 1}], 2)), 1)
	la("bị chặn", len(lc.ly_do_chua_duyet([{"ho_so": "A", "ket_qua": lc.CHAN, "chap_nhan_ban": 2}], 2)), 1)
	la("chưa kiểm", len(lc.ly_do_chua_duyet([{"ho_so": "A", "ket_qua": lc.CHUA}], 2)), 1)


@ca("v780 lô chi: mã LC-YYMMDD-NNN kế tiếp trong ngày, bỏ mã ngày khác và mã hỏng")
def _ma():
	la("đầu ngày", lc.ma_lo(HOM, []), "LC-261210-001")
	la("kế tiếp", lc.ma_lo(HOM, ["LC-261210-001", "LC-261210-007", "LC-261209-099", "LC-261210-abc"]), "LC-261210-008")
	la("31/12", lc.ma_lo(D(2026, 12, 31), []), "LC-261231-001")


@ca("v780 lô chi: sau chi một dòng đúng số là khớp; hồ sơ chờ giám đốc thì chờ duyệt; tách hai dòng là cần đối chiếu")
def _sau_chi():
	la("đã ghi", lc.sau_chi("Da thanh toan", 5, 5, 1)[0], "ghi")
	la("chưa ra", lc.sau_chi("Da duyet", 5000000, None, None)[0], "chua")
	la("khớp", lc.sau_chi("Da duyet", 5000000, 5000000, 1)[0], "khop")
	la("tiền đã ra, chờ giám đốc", lc.sau_chi("Cho giam doc", 5000000, 5000000, 1)[0], "cho_gd")
	la("tách hai dòng", lc.sau_chi("Da duyet", 5000000, 5000000, 2)[0], "lech")
	la("sai số", lc.sau_chi("Da duyet", 5000000, 4999000, 1)[0], "lech")


@ca("v780 lô chi: tệp chặn công thức ở đầu ô, STT đúng thứ tự")
def _bang():
	b = lc.bang_tep([_dong(ten_nhan="=HYPERLINK(1)"), _dong(ho_so="APP-GIA-2", noi_dung="+-@VAGABOND APP-GIA-2")])
	la("bỏ dấu bằng", b[0][2], "HYPERLINK(1)")
	la("bỏ cả chuỗi + - @", b[1][5], "VAGABOND APP-GIA-2")
	la("STT", [r[0] for r in b], [1, 2])
	la("số tiền là số nguyên", b[0][4], 5000000)


@ca("v780 lô chi: tệp XLSX dữ liệu từ A3, đọc lại đếm dòng, cộng tiền, dò mã (máy có openpyxl)")
def _tep():
	try:
		import openpyxl  # noqa: F401
	except ImportError:
		dung("CI không có openpyxl: tệp dựng ở máy có thư viện", True)
		return
	from vagabond import khop_sao_ke  # noqa: F401
	dong = [_dong(ho_so="APP-261210-000001", noi_dung="VAGABOND APP-261210-000001 THANH TOAN"),
		_dong(ho_so="APP-261210-000002", noi_dung="VAGABOND APP-261210-000002 THANH TOAN", so_tk="0012345678", so_tien=1234567)]
	b = lc.dung_tep("LC-261210-001", 2, dong)
	la("đọc lại khớp", lc.doc_lai_tep(b, 2, 6234567, ["APP-261210-000001", "APP-261210-000002"]), [])
	la("sai tổng thì báo", len(lc.doc_lai_tep(b, 2, 6234568, ["APP-261210-000001", "APP-261210-000002"])), 1)
	la("sai số dòng thì báo", len(lc.doc_lai_tep(b, 3, 6234567, ["APP-261210-000001", "APP-261210-000002"])), 1)
	la("mã lệch thì báo", len(lc.doc_lai_tep(b, 2, 6234567, ["APP-261210-000009", "APP-261210-000002"])), 1)
	import io

	from openpyxl import load_workbook
	ws = load_workbook(io.BytesIO(b)).worksheets[0]
	la("tên cột ở dòng 2", ws.cell(row=2, column=2).value, "Số tài khoản")
	la("số tài khoản giữ số 0 đầu, dạng chữ", (ws.cell(row=4, column=2).value, ws.cell(row=4, column=2).number_format), ("0012345678", "@"))
	la("dòng dữ liệu đầu ở A3", ws.cell(row=3, column=1).value, 1)


class _Lo(types.SimpleNamespace):
	def is_new(self):
		return False

	def set(self, k, v):
		setattr(self, k, list(v))

	def append(self, k, v):
		getattr(self, k).append(fr._dict(v))

	def save(self, **k):
		_LUU.append(self.ban)

	def add_comment(self, *a, **k):
		pass


_LUU = []


@ca("v780 lô chi: dữ liệu chi đổi giữa lúc xem và lúc bấm thì kế toán duyệt bị từ chối, lô sang bản mới (đọc dưới khoá)")
def _duyet_ban_cu():
	lo = _Lo(name="LC-261210-001", ban=2, dau_van_tay="cu", trang_thai=lc.TT_NHAP, dong=[fr._dict(ho_so="APP-GIA-1", ket_qua=lc.DAT, chap_nhan_ban=0)],
		ke_toan_ban=0, xuat_ban=0, flags=fr._dict())
	khoa = []

	def kiem(l):
		l.dau_van_tay = "moi"
		l.ban = 3
		return l
	with um.patch.object(lc, "_mo", lambda ma: (khoa.append(ma), lo)[1]), um.patch.object(lc, "_kiem_lai", kiem), \
			um.patch.object(lc, "_vai", lambda: {"Accounts User"}), um.patch.object(lc, "_cho_man", lambda l: {}):
		nem("bấm duyệt bản 2 khi đã sang bản 3", lambda: lc.ke_toan_duyet("LC-261210-001", 2))
	la("đọc dưới khoá", khoa, ["LC-261210-001"])
	la("không ghi lần duyệt", lo.ke_toan_ban, 0)
	la("lưu bản mới", _LUU[-1], 3)


@ca("v780 lô chi: xuất tệp chỉ khi kế toán đã duyệt đúng bản hiện tại; một lệnh thì hướng dẫn chuyển thẳng")
def _xuat():
	def lam(**doi):
		g = dict(name="LC-261210-001", ban=2, dau_van_tay="x", trang_thai=lc.TT_KT_DUYET, ke_toan_ban=2, xuat_ban=0, tep_xuat="",
			dong=[fr._dict(ho_so="A", ket_qua=lc.DAT, chap_nhan_ban=0), fr._dict(ho_so="B", ket_qua=lc.DAT, chap_nhan_ban=0)], flags=fr._dict())
		g.update(doi)
		return _Lo(**g)
	with um.patch.object(lc, "_kiem_lai", lambda l: l), um.patch.object(lc, "_vai", lambda: {"Accounts User"}), \
			um.patch.object(lc, "_cho_man", lambda l: {}):
		with um.patch.object(lc, "_mo", lambda ma: lam(ke_toan_ban=1)):
			nem("kế toán duyệt bản 1, đang bản 2", lambda: lc.xuat_tep("LC", 2))
		with um.patch.object(lc, "_mo", lambda ma: lam(dong=[fr._dict(ho_so="A", ket_qua=lc.DAT, chap_nhan_ban=0)])):
			try:
				lc.xuat_tep("LC", 2)
				dung("một lệnh phải dừng", False)
			except Exception as e:
				dung("một lệnh: câu hướng dẫn MB", "2 lệnh" in str(e))
		with um.patch.object(lc, "_mo", lambda ma: lam(dong=[fr._dict(ho_so="A", ket_qua=lc.DAT), fr._dict(ho_so="B", ket_qua=lc.CHAN)])):
			nem("dòng vừa kiểm lại thành Bị chặn", lambda: lc.xuat_tep("LC", 2))
		with um.patch.object(lc, "_mo", lambda ma: lam(trang_thai=lc.TT_HUY)):
			nem("lô đã huỷ", lambda: lc.xuat_tep("LC", 2))


@ca("v780 lô chi: Ghi nhận các dòng đã khớp đi đúng điều kiện v727 và đúng thân ghi nhận của kế toán; hồ sơ chưa duyệt không ghi; một dòng hỏng không chặn dòng khác")
def _ghi_nhan():
	from vagabond import ho_so_tt as hs
	from vagabond import tu_ghi_nhan_app as tg
	lo = _Lo(name="LC-1", ban=1, trang_thai=lc.TT_DA_XUAT, flags=fr._dict(), dong=[
		fr._dict(ho_so="APP-A", so_tien=100), fr._dict(ho_so="APP-B", so_tien=200),
		fr._dict(ho_so="APP-C", so_tien=300), fr._dict(ho_so="APP-D", so_tien=400)])
	tt = {"APP-A": "Da duyet", "APP-B": "Cho giam doc", "APP-C": "Da duyet", "APP-D": "Da duyet"}
	ghi, lui, ngay = [], [], []

	def xet(ten):
		if ten == "APP-C":
			return "Chưa đính uỷ nhiệm chi."
		fr.flags["vgb_tu_ghi_nhan_gd"] = "BT-GIA-" + ten
		return ""

	def ghi_nhan(ten, **k):
		if ten == "APP-D":
			raise fr.ValidationError("ERPNext từ chối")
		ghi.append((ten, k.get("ma_giao_dich")))
		ngay.append(k.get("ngay"))
		return {"but_toan": "PE-GIA"}
	with um.patch.object(fr, "get_doc", lambda dt_, ten=None, **k: lo if dt_ == lc.DT else fr._dict(name=ten, so=tt[ten])), \
			um.patch.object(fr.db, "get_value", lambda dt_, ten, f, **k: tt[ten]), \
			um.patch.object(fr.db, "rollback", lambda **k: lui.append(k)), \
			um.patch.object(fr, "get_all", lambda *a, **k: ["APP-B"]), \
			um.patch.object(hs, "_so_phai_chuyen", lambda d, do=2: {"con": {"APP-A": 100, "APP-B": 200, "APP-C": 300, "APP-D": 400}[d.name]}), \
			um.patch.object(hs, "_do_chinh_xac", lambda *a: 2), um.patch.object(hs, "_ghi_vet", lambda *a: None), \
			um.patch.object(hs, "_ghi_nhan_da_tra", ghi_nhan), um.patch.object(tg, "_xet", xet), \
			um.patch.object(lc, "_vai", lambda: {"Accounts User"}), um.patch.object(lc, "_mo", lambda ma: lo), \
			um.patch.object(lc, "_cho_man", lambda l: {}):
		kq = lc.ghi_nhan_khop("LC-1")["ket_qua"]
	la("chỉ APP-A được ghi, đúng dòng sao kê", ghi, [("APP-A", "BT-GIA-APP-A")])
	la("v861: lô chưa có bảng MB thì không tự đặt ngày, để thân ghi nhận lấy ngày sao kê (v858)", ngay, [None])
	la("kết quả từng dòng", [(x["ho_so"], x["ok"]) for x in kq], [("APP-A", 1), ("APP-B", 0), ("APP-C", 0), ("APP-D", 0)])
	dung("APP-C báo đúng lý do v727", "uỷ nhiệm chi" in kq[2]["cau"])
	la("lùi điểm lưu cho dòng thiếu UNC và dòng hỏng", len(lui), 2)
	la("còn APP-B chưa xong nên lô chưa Xong", lo.trang_thai, lc.TT_DA_XUAT)
	with um.patch.object(lc, "_vai", lambda: {"AP Giám đốc"}):
		nem("chỉ kế toán bấm được", lambda: lc.ghi_nhan_khop("LC-1"))


@ca("v780 lô chi: không có đường ghi sổ mới (lo_chi.py không tự lập bút toán, không gọi submit)")
def _khong_ghi_so():
	import inspect
	from vagabond import lo_chi_tra_truoc as tt
	# v1026: lô đọc phiếu trả trước nên có nhắc tên doctype Payment Entry; vẫn cấm
	# TẠO hay ghi sổ nó ở cả hai mô đun.
	for mo, nguon in (("lo_chi", inspect.getsource(lc)), ("lo_chi_tra_truoc", inspect.getsource(tt))):
		for cam in ("new_doc(PE", "new_doc(DT_PE", "new_doc(\"Payment Entry", "\"doctype\": PE", "\"doctype\": DT_PE", "\"doctype\": \"Payment Entry",
				"Journal Entry", ".submit(", "_tao_but_toan"):
			dung("%s không có %s" % (mo, cam), cam not in nguon)


def _lo_gd(dong):
	return _Lo(name="LC-GD", ban=1, dau_van_tay="x", trang_thai=lc.TT_DA_XUAT, ke_toan_ban=1, xuat_ban=1, gd_ban=0, flags=fr._dict(), dong=dong)


def _chay_gd(lo, tt, hong=()):
	from vagabond import ho_so_tt as hs
	goi = []

	def duyet(ten, buoc):
		goi.append((ten, buoc))
		if ten in hong:
			raise fr.ValidationError("Người duyệt đã ký cấp kế toán")
		tt[ten] = "Da duyet"
	with um.patch.object(lc, "_mo", lambda ma: lo), um.patch.object(lc, "_kiem_lai", lambda l: l), \
			um.patch.object(lc, "_vai", lambda: {"AP Giám đốc"}), um.patch.object(lc, "_cho_man", lambda l: {}), \
			um.patch.object(fr.db, "get_value", lambda dt_, ten, f, **k: tt[ten]), um.patch.object(hs, "duyet", duyet):
		kq = lc.gd_duyet("LC-GD", 1)["ket_qua"]
	return kq, goi


@ca("v780 Codex #721 P1 (đúng ca Codex nêu): kế toán chuyển trước, sao kê đã về đủ, dòng Bị chặn vì tiền đã ra; giám đốc duyệt lô vẫn duyệt được hồ sơ")
def _gd_sau_chi():
	k = _kq(da_chi=5000000, so_gd_chi=1, trang_thai="Cho giam doc")
	la("chặn chuyển lần hai", k["ket_qua"], lc.CHAN)
	la("không chặn duyệt", k["ket_qua_duyet"], lc.DAT)
	la("dữ liệu chi sai vẫn chặn duyệt", _kq(da_chi=5000000, so_gd_chi=1, stk="0009998887")["ket_qua_duyet"], lc.CHAN)
	ly = json.dumps({"ly_do": [], "nhac": [], "kq_duyet": lc.DAT})
	lo = _lo_gd([fr._dict(ho_so="APP-A", ket_qua=lc.CHAN, ly_do=ly), fr._dict(ho_so="APP-B", ket_qua=lc.CHAN, ly_do=json.dumps({"kq_duyet": lc.CHAN}))])
	kq, goi = _chay_gd(lo, {"APP-A": "Cho giam doc", "APP-B": "Cho giam doc"})
	la("chỉ duyệt APP-A", goi, [("APP-A", "gd")])
	la("kết quả", [(x["ho_so"], x["ok"]) for x in kq], [("APP-A", 1), ("APP-B", 0)])
	la("dòng cũ chưa có kq_duyet dùng mức chung", lc.muc_duyet("", lc.CHAN), lc.CHAN)
	la("chip dòng chuyển trước", lc.nhan_dong(lc.CHAN, lc.DAT, "cho_gd"), "Tiền đã đi")
	la("chip dòng bị chặn thật", lc.nhan_dong(lc.CHAN, lc.CHAN, "cho_gd"), "Bị chặn")


@ca("v780 Codex #721 P2 (đúng ca Codex nêu): một hồ sơ duyệt hỏng thì lô KHÔNG ghi Giám đốc đã duyệt bản, bấm lại được; xong hết mới ghi")
def _gd_mot_dong_hong():
	ok = json.dumps({"kq_duyet": lc.DAT})
	lo = _lo_gd([fr._dict(ho_so="APP-A", ket_qua=lc.DAT, ly_do=ok), fr._dict(ho_so="APP-B", ket_qua=lc.DAT, ly_do=ok)])
	tt = {"APP-A": "Cho giam doc", "APP-B": "Cho giam doc"}
	kq, goi = _chay_gd(lo, tt, hong=("APP-B",))
	la("APP-A duyệt, APP-B hỏng", [(x["ho_so"], x["ok"]) for x in kq], [("APP-A", 1), ("APP-B", 0)])
	la("lô chưa ghi giám đốc duyệt", lo.gd_ban, 0)
	kq, goi = _chay_gd(lo, tt)
	la("bấm lại: APP-A đã duyệt từ trước, chỉ gọi APP-B", goi, [("APP-B", "gd")])
	la("xong hết thì ghi bản", lo.gd_ban, 1)
