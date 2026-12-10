# -*- coding: utf-8 -*-
"""v621: tin Zalo tự động cho khách (sau mua hàng, sinh nhật, lâu chưa quay lại).

Anh Việt 29/10/2026 chốt: tự động hoàn toàn có trần và giờ gửi; tin khuyến mãi
chỉ gửi khách đã đồng ý nhận tin Zalo. Luật Zalo kiểm cùng ngày: mọi tin qua máy
phải theo mẫu đã duyệt; tin khuyến mãi cần hạn mức tháng (OA hiện 0) và khách
phải từng nhận tin chăm sóc.

Mỗi ca chốt một đường lỗi có thật:
  - gửi trùng (hai lượt quét, hai lượt gửi);
  - phát voucher khi Zalo không cho gửi (mã nằm im, khách không biết);
  - gửi cho khách đã rút đồng ý giữa lúc quét và lúc gửi;
  - sai kiểu tham số làm Zalo từ chối cả tin;
  - gửi ngoài giờ (Zalo cấm 22h tới 6h), vượt trần;
  - hoá đơn huỷ sau khi tích điểm vẫn nhận tin cảm ơn.
Phần chạm hệ chạy trên lớp Frappe giả, vá đúng lời gọi hàm thật dùng.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402

D8 = dt.date


class D(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v


# ------------------------------------------------------------ phần thuần

@ca("v621 giờ gửi: kẹp vào 6h tới 20h (v645: anh Việt không gửi sau 8PM), đảo chỗ khi gõ ngược, trong giờ tính nửa mở")
def _gio():
	la("gõ ngược", zk.gio_hop_le(20, 8), (8, 20))
	# v645 (anh Việt 08/11/2026): trần đổi 22h -> 20h.
	la("0 tới 24 bị kẹp", zk.gio_hop_le(0, 24), (6, 20))
	la("gõ 22 cũng chỉ tới 20", zk.gio_hop_le(8, 22), (8, 20))
	dung("20:30 ngoài giờ dù gõ 8-22", not zk.trong_gio(dt.datetime(2026, 10, 29, 20, 30), 8, 22))
	la("chữ và rỗng về mặc định", zk.gio_hop_le("abc", ""), (8, 20))
	la("bằng nhau về mặc định", zk.gio_hop_le(9, 9), (8, 20))
	luc = dt.datetime(2026, 10, 29, 19, 59)
	dung("19:59 trong 8-20", zk.trong_gio(luc, 8, 20))
	dung("20:00 ngoài 8-20", not zk.trong_gio(luc.replace(hour=20, minute=0), 8, 20))
	dung("23h không bao giờ trong giờ dù gõ 0-24", not zk.trong_gio(luc.replace(hour=23), 0, 24))
	dung("5h không bao giờ trong giờ dù gõ 0-24", not zk.trong_gio(luc.replace(hour=5), 0, 24))


@ca("v621 sinh nhật: đúng N ngày nữa, qua năm, người sinh 29/02 được chúc 28/02 năm thường")
def _sinh_nhat():
	dung("trước 3 ngày", zk.den_sinh_nhat("1990-11-01", D8(2026, 10, 29), 3))
	dung("không phải hôm khác", not zk.den_sinh_nhat("1990-11-02", D8(2026, 10, 29), 3))
	dung("qua năm: sinh 01/01, gửi 29/12", zk.den_sinh_nhat("1985-01-01", D8(2026, 12, 29), 3))
	dung("đúng ngày khi đặt 0", zk.den_sinh_nhat("1990-10-29", D8(2026, 10, 29), 0))
	dung("29/02 năm thường là 28/02", zk.den_sinh_nhat("1992-02-29", D8(2027, 2, 25), 3))
	dung("29/02 năm nhuận vẫn là 29/02", not zk.den_sinh_nhat("1992-02-29", D8(2028, 2, 25), 3))
	dung("ngày sinh hỏng", not zk.den_sinh_nhat("abc", D8(2026, 10, 29), 3))
	la("quét 28/02 năm thường gồm cả người sinh 29/02", zk.ngay_sinh_can_quet(D8(2027, 2, 28)), [(2, 28), (2, 29)])
	la("năm nhuận thì không", zk.ngay_sinh_can_quet(D8(2028, 2, 28)), [(2, 28)])


@ca("v621 lâu chưa quay lại: vắng đủ N ngày trong cửa sổ 3 ngày; khoá theo ngày mua cuối")
def _quay_lai():
	dung("đúng 60", zk.vang_mat_du("2026-08-30", D8(2026, 10, 29), 60))
	dung("62 vẫn trong cửa sổ", zk.vang_mat_du("2026-08-28", D8(2026, 10, 29), 60))
	dung("63 ra khỏi cửa sổ (đã có lượt trước)", not zk.vang_mat_du("2026-08-27", D8(2026, 10, 29), 60))
	dung("59 chưa đủ", not zk.vang_mat_du("2026-08-31", D8(2026, 10, 29), 60))
	dung("N = 0 là tắt", not zk.vang_mat_du("2026-08-30", D8(2026, 10, 29), 0))
	la("khoá sau mua theo hoá đơn", zk.khoa_tin("sau_mua", "K1", "HDB-1"), "sau_mua:HDB-1")
	la("khoá sinh nhật theo năm", zk.khoa_tin("sinh_nhat", "K1", moc=2026), "sinh_nhat:K1:2026")
	la("khoá quay lại theo ngày mua cuối", zk.khoa_tin("quay_lai", "K1", moc=D8(2026, 8, 30)), "quay_lai:K1:2026-08-30")


@ca("v621 tên trên tin: số điện thoại hay rỗng thành Quý khách; chữ hoa toàn bộ thành chữ thường có hoa đầu")
def _ten():
	la("số điện thoại", zk.ten_goi("0901 486 556"), "Quý khách")
	la("rỗng", zk.ten_goi("  "), "Quý khách")
	la("hoa toàn bộ", zk.ten_goi("NGUYỄN  VĂN AN"), "Nguyễn Văn An")
	la("giữ nguyên tên thường", zk.ten_goi("Lan Anh"), "Lan Anh")


@ca("v621 tham số mẫu: đúng kiểu Zalo đòi (số, ngày, chữ có trần); thiếu tham số bắt buộc thì không gửi")
def _tham_so():
	ts = [{"name": "ten_khach", "type": "STRING", "maxLength": 30}, {"name": "tong_tien", "type": "NUMBER", "maxLength": 20},
		{"name": "ngay_mua", "type": "DATE", "maxLength": 20}, {"name": "hang", "type": "STRING", "maxLength": 5},
		{"name": "ghi_chu", "type": "STRING", "maxLength": 30, "require": False}]
	data, thieu = zk.du_lieu_mau({"ten_khach": "Lan", "tong_tien": "1.450.000đ", "ngay_mua": "29/10/2026 15:30", "hang": "EXPLORER"}, ts)
	la("dữ liệu", data, {"ten_khach": "Lan", "tong_tien": "1450000", "ngay_mua": "29/10/2026", "hang": "EXPLO"})
	la("không thiếu (ô không bắt buộc bỏ qua)", thieu, [])
	_, thieu = zk.du_lieu_mau({"ten_khach": "Lan"}, ts)
	la("thiếu ba tham số bắt buộc", thieu, ["tong_tien", "ngay_mua", "hang"])
	la("số thật", zk.chuan_tham_so(9000.0, "NUMBER", 20), "9000")
	la("ngày ISO", zk.chuan_tham_so("2026-11-30", "DATE", 20), "30/11/2026")
	la("số 0", zk.so_chuoi("0đ"), "0")


@ca("v661 mức giảm trên màn Tin Zalo tự động: lấy đúng câu của khuyen_mai.mo_ta_muc_giam (một nguồn với màn Khuyến mãi và web), trần giảm hiện cho cả giảm số tiền; nối thêm hoá đơn tối thiểu, số món tối thiểu; không chương trình hay không giá trị thì để trống")
def _muc_giam():
	from vagabond import khuyen_mai
	la("phần trăm có trần", zk.mo_ta_muc_giam({"kieu_giam": "Phan tram", "gia_tri": 10, "giam_toi_da": 70000}), "Giảm 10%, tối đa 70.000đ")
	la("phần trăm lẻ, không trần", zk.mo_ta_muc_giam({"kieu_giam": "Phan tram", "gia_tri": 12.5, "giam_toi_da": 0}), "Giảm 12,5%")
	la("số tiền kèm tối thiểu", zk.mo_ta_muc_giam({"kieu_giam": "So tien", "gia_tri": 50000, "hd_toi_thieu": 300000}),
		"Giảm 50.000đ, hoá đơn từ 300.000đ")
	# Codex #571: khuyen_mai.tinh áp trần cho MỌI kiểu giảm; 50.000 mà trần 30.000 thì khách chỉ được 30.000.
	la("số tiền có trần nhỏ hơn giá trị", zk.mo_ta_muc_giam({"kieu_giam": "So tien", "gia_tri": 50000, "giam_toi_da": 30000}),
		"Giảm 50.000đ, tối đa 30.000đ")
	la("đủ các phần", zk.mo_ta_muc_giam({"kieu_giam": "Phan tram", "gia_tri": 10, "giam_toi_da": 70000, "hd_toi_thieu": 200000,
		"sl_toi_thieu": 2}), "Giảm 10%, tối đa 70.000đ, hoá đơn từ 200.000đ, đơn từ 2 món")
	la("đồng giá", zk.mo_ta_muc_giam({"cach_thuc": "Dong gia", "gia_dong": 99000}), "Đồng giá 99.000đ")
	la("nhân điểm không phải mức giảm", zk.mo_ta_muc_giam({"cach_thuc": khuyen_mai.CACH_NHAN_DIEM, "gia_tri": 2}), "")
	la("không chương trình", zk.mo_ta_muc_giam(None), "")
	la("không giá trị", zk.mo_ta_muc_giam({"kieu_giam": "Phan tram", "gia_tri": 0}), "")
	la("giá trị hỏng", zk.mo_ta_muc_giam({"kieu_giam": "Phan tram", "gia_tri": "abc"}), "")
	for km in ({"kieu_giam": "Phan tram", "gia_tri": 15, "giam_toi_da": 50000}, {"kieu_giam": "So tien", "gia_tri": 40000, "giam_toi_da": 20000},
			{"cach_thuc": "Giam gia mon", "kieu_giam": "Phan tram", "gia_tri": 20}):
		la("trùng câu của màn Khuyến mãi: %s" % km, zk.mo_ta_muc_giam(km), khuyen_mai.mo_ta_muc_giam(km))
	dung("đọc đủ cột chương trình để nói mức giảm", all(c in zk.COT_CTKM for c in ("cach_thuc", "gia_dong", "giam_toi_da", "sl_toi_thieu")))


@ca("v661 Codex #571: lời cạnh nút Sửa mức giảm và sổ tay nói đúng tác động tới voucher đã gửi (lúc tính tiền đọc mức giảm đang ghi ở chương trình), không còn hứa voucher cũ giữ mức cũ")
def _loi_sua_muc_giam():
	import os
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	man = open(os.path.join(goc, "public", "js", "bep", "58-crm.js"), encoding="utf-8").read()
	st = open(os.path.join(goc, "so_tay", "cham-soc-khach.md"), encoding="utf-8").read()
	for ten, chu in (("màn", man), ("sổ tay", st)):
		dung(ten + ": không còn hứa giữ mức cũ", "giữ mức cũ" not in chu)
		dung(ten + ": nói rõ đổi cả voucher đã gửi", "cả voucher đã gửi khách mà khách chưa dùng" in chu)
	la("màn nói ở cả thẻ và tấm Cài đặt", man.count("cả voucher đã gửi khách mà khách chưa dùng"), 2)


@ca("v661 thẻ kịch bản trả mức giảm và tên chương trình đang gắn; tin chăm sóc và tin nhắc mã có sẵn không gắn chương trình thì để trống")
def _the_muc_giam():
	km = {"name": "KM-ND", "ten": "Zalo - Nhắc dịp", "kieu_giam": "Phan tram", "gia_tri": 10, "giam_toi_da": 70000, "bat": 1,
		"cach_ma": "Ma dung mot lan"}
	with um.patch.object(zk, "_doc_ctkm", lambda ten: dict(km) if ten == "KM-ND" else None):
		t = zk._the({"ma": "nhac_dip", "ctkm": "KM-ND", "bat": 1, "han_ngay": 12}, {})
		la("mức giảm", t["muc_giam"], "Giảm 10%, tối đa 70.000đ")
		la("tên chương trình", t["ten_ctkm"], "Zalo - Nhắc dịp")
		la("cần chương trình", t["can_ctkm"], 1)
		t2 = zk._the({"ma": "nhac_dip", "ctkm": "", "bat": 1}, {})
		la("chưa chọn: trống", [t2["muc_giam"], t2["ten_ctkm"], t2["can_ctkm"]], ["", "", 1])
		t3 = zk._the({"ma": "sau_mua", "ctkm": "KM-ND", "bat": 1}, {})
		la("tin chăm sóc: không đọc chương trình", [t3["muc_giam"], t3["ten_ctkm"], t3["can_ctkm"]], ["", "", 0])


@ca("v621 ô voucher: tự viết từ chương trình (phần trăm, số tiền, hoá đơn tối thiểu); ô người điền thắng và bị cắt đúng trần")
def _uu_dai():
	la("phần trăm", zk.mo_ta_uu_dai({"kieu_giam": "Phan tram", "gia_tri": 10}), ("Giảm 10%", "Dùng 1 lần cho 1 hoá đơn"))
	la("số tiền và tối thiểu", zk.mo_ta_uu_dai({"kieu_giam": "So tien", "gia_tri": 50000, "hd_toi_thieu": 300000}),
		("Giảm 50.000đ", "Hoá đơn từ 300.000đ"))
	la("không giá trị: dùng tên chương trình", zk.mo_ta_uu_dai({"ten": "Quà sinh nhật thành viên"})[0], "Quà sinh nhật thành viên")
	t, d = zk.mo_ta_uu_dai({}, "Một ly cà phê và bánh nhỏ cho bạn nhân dịp sinh nhật", "x" * 60)
	la("cắt trong 30 chữ, không để khoảng trắng thừa", t, "Một ly cà phê và bánh nhỏ cho")
	# v646: ô dieu_kien của mọi mẫu thật dài tối đa 30 (trước cắt 40, Zalo cắt cụt).
	la("cắt 30", len(d), 30)


@ca("v621 lỗi Zalo: câu tiếng Việt cho mã hay gặp; lỗi cả lượt gồm hết tiền, hết hạn mức, ngoài giờ")
def _loi():
	m, c = zk.y_nghia_loi({"error": -140, "message": "User not eligible"})
	la("-140", m, -140)
	dung("-140 nói rõ lý do", "chưa nhận tin chăm sóc" in c and c.endswith("(mã -140)"))
	la("thành công", zk.y_nghia_loi({"error": 0}), (0, ""))
	dung("mã lạ dùng câu Zalo", zk.y_nghia_loi({"error": -999, "message": "abc"})[1].startswith("abc"))
	la("trả lời lạ", zk.y_nghia_loi(None)[0], -1)
	for ma in (-115, -137, -144, -1441, -133, -131):
		dung("%s dừng lượt" % ma, ma in zk.LOI_DUNG_LUOT)
	for ma in (-140, -118, -1471):
		dung("%s chỉ là lỗi của một khách" % ma, ma not in zk.LOI_DUNG_LUOT)


@ca("v621 sẵn sàng: tắt, chưa có mẫu, mẫu chưa duyệt, tin khuyến mãi chưa chọn chương trình đều không gửi và nói đúng lý do")
def _san_sang():
	c = {"ma": "sinh_nhat", "bat": 1, "ma_mau": "659377", "mau_trang_thai": "ENABLE", "ctkm": "KM-1"}
	la("đủ", zk.mau_san_sang(c), (True, ""))
	la("tắt", zk.mau_san_sang(dict(c, bat=0))[1], "Kịch bản đang tắt.")
	la("chưa mã mẫu", zk.mau_san_sang(dict(c, ma_mau=" "))[1], "Chưa gắn mã mẫu Zalo.")
	la("đang chờ duyệt", zk.mau_san_sang(dict(c, mau_trang_thai="PENDING_REVIEW"))[1], "Mẫu tin đang chờ zalo duyệt.")
	la("chưa chọn chương trình", zk.mau_san_sang(dict(c, ctkm=""))[1], "Chưa chọn chương trình khuyến mãi để phát voucher.")
	la("sau mua không cần chương trình", zk.mau_san_sang(dict(c, ma="sau_mua", ctkm=""))[0], True)
	la("trần", (zk.con_duoc_gui(300, 120), zk.con_duoc_gui(5, 9), zk.con_duoc_gui("", 0)), (180, 0, 0))


# ------------------------------------------------------------ phần chạm hệ

BAY_GIO = dt.datetime(2026, 10, 29, 10, 0, 0)


def _gd(v):
	if isinstance(v, dt.datetime):
		return v
	return dt.datetime.fromisoformat(str(v)[:19])


# Lưu ý v646: bộ này KHÁC mẫu thật 659376 (thật: ngay_mua DATE, tong_tien CURRENCY) và
# đã che lỗi -1124 lên site. Kiểm theo tham số mẫu thật ở thu_zalo_mau_646.
TS_SAU_MUA = [{"name": n, "type": t, "maxLength": m, "require": True} for n, t, m in (
	("ten_khach", "STRING", 30), ("ma_hoa_don", "STRING", 30), ("ngay_mua", "STRING", 20), ("tong_tien", "NUMBER", 12),
	("diem_tich", "NUMBER", 20), ("tong_diem", "NUMBER", 20), ("hang", "STRING", 30))]
TS_VC = [{"name": n, "type": t, "maxLength": m, "require": True} for n, t, m in (
	("ten_khach", "STRING", 30), ("ten_uu_dai", "STRING", 30), ("dieu_kien", "STRING", 30), ("han_dung", "DATE", 20),
	("ma_voucher", "STRING", 30))]


def _gop(ma):
	"""Bản giả của khach_hang.la_khach_gop cho bộ kiểm: cùng tập tên giỏ chung."""
	m = (ma or "").strip()
	return (not m) or m in ("Khách lẻ Online", "Khách bán lẻ")


class Moi:
	"""Lớp giả cơ sở dữ liệu tối thiểu cho việc gửi: dòng sổ, voucher, hoá đơn."""

	def __init__(self, cau_hinh, rows, ho_so, zalo_tra, si=None, ctkm=None, han_muc=999, da_gui=0):
		self.c, self.rows, self.hs, self.tra = cau_hinh, rows, ho_so, list(zalo_tra)
		self.si = si or {}
		self.ctkm = ctkm or D(name="KM-SN", ten="Quà sinh nhật", cach_ma="Ma dung mot lan", bat=1, kieu_giam="Phan tram", gia_tri=10, hd_toi_thieu=0)
		self.han_muc, self.da_gui = han_muc, da_gui
		self.goi, self.sv, self.chen, self.lay = [], [], [], []
		self.ma_sinh = iter(["VC1", "VC2", "VC3", "VC4"])
		# Đồng hồ: mặc định đứng yên; ca giờ gửi cho nó chạy theo số tin đã gửi.
		self.dong_ho = lambda: BAY_GIO
		# Kết quả câu sql thô (mặc định rỗng); ca mời quay lại đặt lần mua cuối.
		self.sql_tra = []
		# v645: trần một tin ưu đãi mỗi tuần, số đơn đã nhận, mua gần (kiểm riêng ở
		# thu_zalo_uu_dai_645); điểm của đơn đọc qua khach_hang.diem_cua_don.
		self.km_tuan, self.so_don, self.mua_gan = set(), {}, set()
		self.diem = {}

	def get_value(self, dt_, n, cot=None, as_dict=False, **k):
		if dt_ == "Sales Invoice":
			return self.si.get(n)
		if dt_ == "Vagabond CTKM":
			return self.ctkm
		return None

	def get_all(self, dt_, filters=None, fields=None, order_by=None, limit_page_length=None, **k):
		self.lay.append((dt_, filters, limit_page_length))
		ra = [r for r in self.rows if r.trang_thai == zk.TT_CHO]
		return ra[:limit_page_length] if limit_page_length else ra

	def set_value(self, dt_, n, v, *a, **k):
		self.sv.append((dt_, n, v if isinstance(v, dict) else {a[0] if a else "?": v}))
		if dt_ == zk.DT_TIN:
			for r in self.rows:
				if r.name == n and isinstance(v, dict) and "trang_thai" in v:
					r.trang_thai = v["trang_thai"]

	def get_doc(self, d, *a, **k):
		moi = self

		class Doc(D):
			def insert(self, **kk):
				moi.chen.append(dict(self))
				return self
		return Doc(d if isinstance(d, dict) else {"doctype": d})

	def gui_mau(self, c, sdt, mau, data, dau_vet):
		self.goi.append((sdt, mau, data, dau_vet))
		return self.tra.pop(0) if self.tra else {"error": 0, "data": {"msg_id": "m"}}

	def chay(self, ham):
		fr = zk.frappe
		with um.patch.object(zk, "_cau_hinh", lambda ma: dict(self.c, ma=ma) if ma == self.c["ma"] else {"ma": ma, "bat": 0}), \
				um.patch.object(zk, "kiem_mau", lambda ma: dict(self.c, ma=ma)), \
				um.patch.object(zk, "_ho_so", lambda kh: self.hs[kh]), \
				um.patch.object(zk, "_da_gui_hom_nay", lambda ma: self.da_gui), \
				um.patch.object(zk, "_han_muc_km", lambda: self.han_muc), \
				um.patch.object(zk, "_bay_gio", lambda: self.dong_ho()), \
				um.patch.object(zk, "get_datetime", _gd), \
				um.patch.object(zk, "_cfg", lambda: {}), \
				um.patch.object(zk, "_gui_mau", self.gui_mau), \
				um.patch.object(zk, "_sinh_ma", lambda: next(self.ma_sinh)), \
				um.patch.object(zk, "_da_nhan_km_tuan", lambda kh: kh in self.km_tuan), \
				um.patch.object(zk, "_so_don_da_nhan", lambda kh: self.so_don.get(kh, 1)), \
				um.patch.object(zk, "_mua_gan", lambda kh, n: kh in self.mua_gan), \
				um.patch.object(fr.db, "get_value", self.get_value), \
				um.patch.object(fr.db, "get_all", self.get_all), \
				um.patch.object(fr.db, "set_value", self.set_value), \
				um.patch.object(fr.db, "sql", lambda *a, **k: list(self.sql_tra(*a) if callable(self.sql_tra) else self.sql_tra)), \
				um.patch.object(fr, "get_doc", self.get_doc), \
				um.patch.object(zk, "_la_khach_gop", _gop), \
				um.patch.object(zk, "_diem_cua_don", lambda hd: self.diem.get(hd, (1, True))):
			# Vá đúng hai cửa của zk, không nạp khach_hang: khach_hang kéo
			# ban_hang và requests, CI chạy không có requests (giả lập CI tay
			# không). Cửa thật được chốt riêng ở thu_zalo_uu_dai_645 _cua_khach.
			return ham()

	def tt(self):
		return {r.name: r.trang_thai for r in self.rows}

	def voucher_huy(self):
		return [n for d, n, v in self.sv if d == "Vagabond Voucher" and v.get("trang_thai") == "Da huy"]

	def voucher_moi(self):
		return [x["ma"] for x in self.chen if x.get("doctype") == "Vagabond Voucher"]


class SoGia:
	"""Lớp giả frappe.get_all cho sổ tin, Customer, hồ sơ CRM: chạy thật điều
	kiện =, >=, <, in, like (cả dạng dict lẫn danh sách), or_filters, pluck và
	đếm theo trạng thái (group_by)."""

	def __init__(self, bang):
		self.bang = bang
		self.goi = []

	@staticmethod
	def khop(r, dk):
		import re as _re
		cot, toan, gt = dk
		v = r.get(cot)
		if toan == "=":
			return v == gt
		if toan == "in":
			return v in gt
		if toan == ">=":
			return v is not None and str(v) >= str(gt)
		if toan == "<":
			return v is not None and str(v) < str(gt)
		mau = "^" + _re.escape(gt).replace("%", ".*") + "$"
		return v is not None and _re.match(mau, str(v), _re.I) is not None

	def __call__(self, dt_, filters=None, or_filters=None, fields=None, pluck=None, limit_page_length=None, group_by=None, **k):
		self.goi.append(dict(dt=dt_, filters=filters, or_filters=or_filters, fields=fields, group_by=group_by))
		if isinstance(filters, dict):
			filters = [[c, v[0], v[1]] if isinstance(v, list) else [c, "=", v] for c, v in filters.items()]
		ra = [r for r in self.bang.get(dt_, []) if all(self.khop(r, f) for f in (filters or []))]
		if or_filters:
			ra = [r for r in ra if any(self.khop(r, d) for d in or_filters)]
		if group_by:
			# Như Frappe v16: hàm SQL dạng chuỗi trong fields bị chặn, đếm viết {"COUNT": ..., "as": ...} (v769).
			if any(isinstance(f, str) and "(" in f for f in fields or []):
				raise ValueError("SQL functions are not allowed as strings in SELECT")
			ten = next((f.get("as") for f in fields or [] if isinstance(f, dict) and "COUNT" in f), "count")
			dem = {}
			for r in ra:
				dem[r.get(group_by)] = dem.get(r.get(group_by), 0) + 1
			return [D({group_by: g, ten: n}) for g, n in dem.items()]
		if pluck:
			return [r[pluck] for r in ra]
		return ra[:limit_page_length] if limit_page_length else ra


def _cau(ma, **k):
	# v645: doi_chung 0 để các ca cũ giữ nguyên nghĩa (không ai rơi vào nhóm đối chứng);
	# nhóm đối chứng kiểm riêng ở thu_zalo_uu_dai_645.
	c = {"ma": ma, "bat": 1, "doi_chung": 0, "ma_mau": "659376" if ma == "sau_mua" else "659377", "mau_trang_thai": "ENABLE",
		"mau_tham_so": json.dumps(TS_SAU_MUA if ma == "sau_mua" else TS_VC), "mau_gia": "400", "ctkm": "" if ma == "sau_mua" else "KM-SN",
		"tran_ngay": 300, "gio_tu": 8, "gio_den": 20, "han_ngay": 14, "mau_kiem_luc": BAY_GIO}
	c.update(k)
	return c


def _hs(dong_y=True, sdt="84901486556", ten="Lan Anh", sinh_nhat=D8(1990, 11, 1)):
	return {"ten": ten, "sdt84": sdt, "dong_y": dong_y, "diem": 25400, "hang": "EXPLORER", "sinh_nhat": sinh_nhat}


@ca("v621 cảm ơn sau mua: điền đúng bảy tham số đúng kiểu, ghi Đã gửi kèm phí và nhật ký liên hệ; hoá đơn đã huỷ thì bỏ, không gọi Zalo")
def _gui_sau_mua():
	si = {"HDB-1": D(docstatus=1, posting_date=D8(2026, 10, 29), posting_time="15:30:12", grand_total=450000),
		"HDB-2": D(docstatus=2, posting_date=D8(2026, 10, 29), posting_time="16:00:00", grand_total=90000)}
	rows = [D(name="T1", khach="K1", hoa_don="HDB-1", diem=9000, khoa="sau_mua:HDB-1", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", hoa_don="HDB-2", diem=1800, khoa="sau_mua:HDB-2", trang_thai="Chờ gửi")]
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs(), "K2": _hs(ten="Bình")}, [], si=si)
	# v645: điểm đọc qua khach_hang.diem_cua_don (đã vào sổ điểm: cộng như cũ).
	m.diem = {"HDB-1": (9000, True)}
	m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho hoá đơn còn hiệu lực", [g[3] for g in m.goi], ["sau_mua:HDB-1"])
	la("tham số", m.goi[0][2], {"ten_khach": "Lan Anh", "ma_hoa_don": "HDB-1", "ngay_mua": "29/10/2026 15:30", "tong_tien": "450000",
		"diem_tich": "9000", "tong_diem": "25400", "hang": "EXPLORER"})
	la("đúng mẫu và số", m.goi[0][:2], ("84901486556", "659376"))
	la("trạng thái", m.tt(), {"T1": "Đã gửi", "T2": "Bỏ qua"})
	v1 = [v for d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Đã gửi"][0]
	la("ghi phí và mã mẫu", (v1["gia"], v1["ma_mau"]), (400.0, "659376"))
	la("không phát voucher cho tin chăm sóc", m.voucher_moi(), [])
	la("nhật ký liên hệ", [(x["khach"], x["kenh"]) for x in m.chen if x.get("doctype") == "Vagabond Lien He Khach"], [("K1", "Zalo OA")])


@ca("v621 tin khuyến mãi: Zalo chưa cấp hạn mức thì KHÔNG phát voucher, KHÔNG gọi Zalo, dòng để chờ")
def _han_muc_0():
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [], han_muc=0)
	tom = m.chay(zk.gui_hang_doi)
	la("không gọi Zalo", m.goi, [])
	la("không phát voucher", m.voucher_moi(), [])
	la("dòng vẫn chờ", m.tt(), {"T1": "Chờ gửi"})
	dung("tóm tắt nói rõ", "hạn mức tin khuyến mãi" in tom["sinh_nhat"])


@ca("v621 tin khuyến mãi: khách rút đồng ý sau lúc quét thì bỏ, không phát mã; khách đủ điều kiện nhận đúng mã vừa phát")
def _dong_y():
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", khoa="sinh_nhat:K2:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs(dong_y=False), "K2": _hs(ten="Bình")}, [])
	m.chay(zk.gui_hang_doi)
	la("trạng thái", m.tt(), {"T1": "Bỏ qua", "T2": "Đã gửi"})
	la("chỉ một mã được phát", m.voucher_moi(), ["VC1"])
	la("tin mang đúng mã và hạn 14 ngày", (m.goi[0][2]["ma_voucher"], m.goi[0][2]["han_dung"]), ("VC1", "12/11/2026"))
	la("ô voucher tự viết", (m.goi[0][2]["ten_uu_dai"], m.goi[0][2]["dieu_kien"]), ("Giảm 10%", "Dùng 1 lần cho 1 hoá đơn"))
	vc = [x for x in m.chen if x.get("doctype") == "Vagabond Voucher"][0]
	la("mã ghi cho đúng khách", (vc["danh_cho"], vc["ctkm"], vc["trang_thai"]), ("K2", "KM-SN", "Chua dung"))
	la("ghi voucher lên dòng sổ", [v.get("voucher") for d, n, v in m.sv if n == "T2" and v.get("trang_thai") == "Đã gửi"], ["VC1"])


@ca("v621 Zalo từ chối một khách (-140): dòng Lỗi kèm câu, voucher vừa phát bị huỷ, lượt đi tiếp; hết hạn mức tháng (-1441): dừng lượt, dòng để chờ")
def _zalo_tu_choi():
	rows = [D(name="T%d" % i, khach="K%d" % i, khoa="sinh_nhat:K%d:2026" % i, trang_thai="Chờ gửi") for i in (1, 2, 3, 4)]
	hs = {"K%d" % i: _hs(ten="Khách %d" % i) for i in (1, 2, 3, 4)}
	m = Moi(_cau("sinh_nhat"), rows, hs, [{"error": -140, "message": "x"}, {"error": 0, "data": {}}, {"error": -1441, "message": "y"}])
	tom = m.chay(zk.gui_hang_doi)
	la("gọi đúng ba lần rồi dừng", len(m.goi), 3)
	la("trạng thái", m.tt(), {"T1": "Lỗi", "T2": "Đã gửi", "T3": "Chờ gửi", "T4": "Chờ gửi"})
	la("huỷ mã của hai tin không đi", m.voucher_huy(), ["VC1", "VC3"])
	loi1 = [v["loi"] for d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Lỗi"][0]
	dung("câu lỗi -140", "(mã -140)" in loi1)
	dung("dòng chờ ghi lý do dừng", any(n == "T3" and "(mã -1441)" in (v.get("loi") or "") for d, n, v in m.sv))
	dung("tóm tắt có dừng lượt", "Dừng lượt" in tom["sinh_nhat"])


@ca("v621 trần mỗi ngày: đã gửi 299 trên trần 300 thì chỉ lấy 1 dòng; đủ trần thì không lấy dòng nào")
def _tran():
	rows = [D(name="T%d" % i, khach="K1", hoa_don="HDB-1", diem=1, khoa="sau_mua:%d" % i, trang_thai="Chờ gửi") for i in (1, 2, 3)]
	si = {"HDB-1": D(docstatus=1, posting_date=D8(2026, 10, 29), posting_time="", grand_total=1)}
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs()}, [], si=si, da_gui=299)
	m.chay(zk.gui_hang_doi)
	la("chỉ một tin", len(m.goi), 1)
	la("giới hạn câu đọc", [x[2] for x in m.lay if x[0] == zk.DT_TIN], [1])
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs()}, [], si=si, da_gui=300)
	tom = m.chay(zk.gui_hang_doi)
	la("đủ trần thì không gửi", m.goi, [])
	la("tóm tắt", tom["sau_mua"], "Đã đủ trần tin hôm nay.")


@ca("v621 không gửi ngoài giờ, khi mẫu chưa duyệt hay khi kịch bản tắt")
def _chan():
	rows = [D(name="T1", khach="K1", hoa_don="HDB-1", diem=1, khoa="sau_mua:HDB-1", trang_thai="Chờ gửi")]
	si = {"HDB-1": D(docstatus=1, posting_date=D8(2026, 10, 29), posting_time="", grand_total=1)}
	for cau, ly_do in ((_cau("sau_mua", gio_tu=11, gio_den=20), "Ngoài giờ gửi."),
			(_cau("sau_mua", mau_trang_thai="PENDING_REVIEW"), "Mẫu tin đang chờ zalo duyệt."),
			(_cau("sau_mua", bat=0), None)):
		m = Moi(cau, [D(r) for r in rows], {"K1": _hs()}, [], si=si)
		tom = m.chay(zk.gui_hang_doi)
		la("không gọi Zalo: %s" % ly_do, m.goi, [])
		la("lý do: %s" % ly_do, tom.get("sau_mua"), ly_do)


@ca("v621 mẫu đòi tham số máy không có: không gửi, dòng Lỗi nói rõ tên tham số, voucher vừa phát bị huỷ")
def _thieu():
	ts = TS_VC + [{"name": "so_ban", "type": "STRING", "maxLength": 10, "require": True}]
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat", mau_tham_so=json.dumps(ts)), rows, {"K1": _hs()}, [])
	m.chay(zk.gui_hang_doi)
	la("không gọi Zalo", m.goi, [])
	la("Lỗi", m.tt(), {"T1": "Lỗi"})
	la("huỷ mã", m.voucher_huy(), ["VC1"])
	dung("câu nêu tên tham số", any("so_ban" in (v.get("loi") or "") for d, n, v in m.sv))


@ca("v621 chương trình không phát mã dùng một lần hay đang tắt: không phát mã, dòng để chờ, tóm tắt chỉ đúng việc cần sửa")
def _ctkm_sai():
	# Từ vòng sửa PR #517: chương trình chưa hợp lệ thì giữ cả kịch bản chờ
	# (sửa chương trình xong lượt sau gửi tiếp), không đánh Lỗi từng khách.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [], ctkm=D(name="KM-X", ten="Tết", cach_ma="Ma co dinh", bat=1))
	tom = m.chay(zk.gui_hang_doi)
	la("không gọi Zalo, không phát mã", (m.goi, m.voucher_moi()), ([], []))
	la("dòng để chờ", m.tt(), {"T1": "Chờ gửi"})
	dung("câu nói cần Mã dùng một lần", "Mã dùng một lần" in (tom.get("sinh_nhat") or ""))


@ca("PR517 Codex: chương trình đã hết hạn hay chưa bắt đầu thì không phát mã, không gửi, dòng để chờ; hạn voucher kẹp theo ngày kết thúc")
def _ctkm_het_han():
	# Tái hiện finding Codex trên 5ed80e8: CTKM vẫn bật nhưng qua den_ngay thì
	# máy vẫn phát mã và gửi tin, trong khi quầy (khuyen_mai._hop_thoi_gian)
	# từ chối chương trình hết hạn: khách nhận quà không dùng được.
	km = dict(name="KM-SN", ten="Quà sinh nhật", cach_ma="Ma dung mot lan", bat=1, kieu_giam="Phan tram", gia_tri=10, hd_toi_thieu=0)
	for them, chu in ((dict(den_ngay=D8(2026, 10, 28)), "hết hạn"), (dict(tu_ngay=D8(2026, 11, 1)), "chưa tới ngày bắt đầu")):
		rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
		m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [], ctkm=D(km, **them))
		tom = m.chay(zk.gui_hang_doi)
		la("%s: không gọi Zalo, không phát mã" % chu, (m.goi, m.voucher_moi()), ([], []))
		la("%s: dòng vẫn chờ" % chu, m.tt(), {"T1": "Chờ gửi"})
		dung("%s: tóm tắt nói rõ" % chu, chu in (tom.get("sinh_nhat") or ""))
	# Chương trình còn 5 ngày, voucher đặt 14 ngày: hạn trên mã và trên tin là ngày kết thúc chương trình.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [], ctkm=D(km, den_ngay=D8(2026, 11, 3)))
	m.chay(zk.gui_hang_doi)
	vc = [x for x in m.chen if x.get("doctype") == "Vagabond Voucher"][0]
	la("hạn mã kẹp theo chương trình", str(vc["han_dung"]), "2026-11-03")
	la("hạn trên tin", m.goi[0][2]["han_dung"], "03/11/2026")
	# Hạn mã mặc định của chương trình (han_ma) ngắn hơn cũng kẹp.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [], ctkm=D(km, han_ma=D8(2026, 11, 1)))
	m.chay(zk.gui_hang_doi)
	la("kẹp theo hạn mã", m.goi[0][2]["han_dung"], "01/11/2026")


@ca("PR517 Codex vòng 7: chương trình giới hạn đối tượng thì khách ngoài phạm vi bị bỏ qua, không phát mã, không gửi; khách trong phạm vi vẫn nhận")
def _doi_tuong_ctkm():
	# Tái hiện finding Codex trên 455adcd: CTKM "Khach chi dinh" chỉ có K2,
	# vậy mà K1 vẫn nhận VC1 và dòng thành Đã gửi; quầy (khuyen_mai.tinh gọi
	# _hop_doi_tuong) sẽ từ chối mã đó.
	fr = zk.frappe
	km = D(name="KM-SN", ten="Quà sinh nhật", cach_ma="Ma dung mot lan", bat=1, kieu_giam="Phan tram", gia_tri=10,
		hd_toi_thieu=0, doi_tuong="Khach chi dinh")
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", khoa="sinh_nhat:K2:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs(), "K2": _hs(ten="Bình")}, [], ctkm=km)
	chi_dinh = {("Vagabond CTKM Khach", "KM-SN", "K2")}

	def co(dt_, dk=None, *a, **k):
		return (dt_, (dk or {}).get("parent"), (dk or {}).get("khach")) in chi_dinh if isinstance(dk, dict) else False
	with um.patch.object(fr.db, "exists", co):
		m.chay(zk.gui_hang_doi)
	la("trạng thái", m.tt(), {"T1": "Bỏ qua", "T2": "Đã gửi"})
	la("chỉ phát mã cho khách được chỉ định", m.voucher_moi(), ["VC1"])
	la("tin chỉ tới khách được chỉ định", [g[2]["ten_khach"] for g in m.goi], ["Bình"])
	ly = [v.get("loi") for d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Bỏ qua"][0]
	dung("lý do nói rõ đối tượng", "đối tượng" in ly and "danh sách chỉ định" in ly)
	# Chương trình theo hạng: khách hạng khác bị bỏ, đúng hạng nhận.
	km2 = D(km, doi_tuong="Theo hang khach", hang_khach="VOYAGER")
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", khoa="sinh_nhat:K2:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs(), "K2": _hs(ten="Bình")}, [], ctkm=km2)
	goc = m.get_value

	def gv(dt_, n, cot=None, *a, **k):
		if dt_ == "Customer" and cot == "vgb_hang":
			return {"K1": "EXPLORER", "K2": "VOYAGER"}.get(n)
		return goc(dt_, n, cot, *a, **k)
	m.get_value = gv
	m.chay(zk.gui_hang_doi)
	la("theo hạng: trạng thái", m.tt(), {"T1": "Bỏ qua", "T2": "Đã gửi"})
	la("theo hạng: một mã", m.voucher_moi(), ["VC1"])
	# Câu cho màn chọn chương trình: người cài biết trước ai bị bỏ qua.
	la("mọi khách không ghi", zk.ghi_doi_tuong(D(doi_tuong="Moi khach")), "")
	la("theo hạng", zk.ghi_doi_tuong(D(doi_tuong="Theo hang khach", hang_khach="VOYAGER\nVAGABONDER")),
		"Chỉ áp cho khách hạng VOYAGER, VAGABONDER, khách khác được bỏ qua")
	la("chỉ định", zk.ghi_doi_tuong(D(doi_tuong="Khach chi dinh")), "Chỉ áp cho khách trong danh sách chỉ định, khách khác được bỏ qua")


@ca("PR517 Codex: lượt bắt đầu sát giờ đóng thì dừng đúng giờ, các dòng còn lại để chờ")
def _het_gio_giua_luot():
	# Tái hiện finding Codex trên 5ed80e8: trong_gio chỉ kiểm một lần trước
	# vòng gửi; lượt bắt đầu 19:59 với nhiều dòng chờ vẫn gửi qua 20:00.
	si = {"HDB-%d" % i: D(docstatus=1, posting_date=D8(2026, 10, 29), posting_time="", grand_total=1) for i in range(1, 6)}
	rows = [D(name="T%d" % i, khach="K1", hoa_don="HDB-%d" % i, diem=1, khoa="sau_mua:HDB-%d" % i, trang_thai="Chờ gửi") for i in range(1, 6)]
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs()}, [], si=si)
	dau = dt.datetime(2026, 10, 29, 19, 59, 0)
	m.dong_ho = lambda: dau + dt.timedelta(seconds=40 * len(m.goi))
	tom = m.chay(zk.gui_hang_doi)
	la("chỉ gửi trước 20:00", len(m.goi), 2)
	la("còn lại để chờ", m.tt(), {"T1": "Đã gửi", "T2": "Đã gửi", "T3": "Chờ gửi", "T4": "Chờ gửi", "T5": "Chờ gửi"})
	dung("tóm tắt nói hết giờ", "Hết giờ gửi" in (tom.get("sau_mua") or ""))


@ca("PR517 Codex: đổi mã mẫu thì xoá trạng thái duyệt và tham số cũ ngay khi lưu; Zalo chưa trả lời thì không gửi")
def _doi_mau():
	# Tái hiện finding Codex trên 5ed80e8: đổi 659377 sang mã khác mà lần hỏi
	# Zalo lỗi mạng thì dòng giữ ENABLE và tham số mẫu cũ, máy gửi bằng mẫu mới
	# với tham số cũ trong sáu giờ.
	from vagabond import crm

	fr = zk.frappe
	db = _cau("sinh_nhat")

	def sv(dt_, n, v, *a, **k):
		if isinstance(v, dict):
			db.update(v)
		else:
			db[v] = a[0] if a else None
	with um.patch.object(crm, "_kiem", lambda vai, viec: None), \
			um.patch.object(zk, "_dam_bao", lambda: None), um.patch.object(zk, "_cau_hinh", lambda ma: dict(db)), \
			um.patch.object(zk, "ds_kich_ban", lambda: "ds"), um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), \
			um.patch.object(zk, "_doc_mau", lambda mau: {"ok": 0, "loi": "Không kết nối được Zalo."}), \
			um.patch.object(fr.db, "set_value", sv):
		zk.luu_kich_ban("sinh_nhat", json.dumps({"ma_mau": "700001"}))
	la("mã mới đã lưu", db["ma_mau"], "700001")
	la("không còn trạng thái duyệt và tham số của mẫu cũ", (db.get("mau_trang_thai"), zk.doc_tham_so(db.get("mau_tham_so"))), ("", []))
	la("không gửi được tới khi Zalo trả lời", zk.mau_san_sang(db)[0], False)
	dung("lý do nói rõ", "Không kết nối được Zalo" in (db.get("mau_ly_do") or ""))
	# Sửa thẳng trên Desk (form doctype) cũng phải xoá như vậy.
	class Doc(D):
		def get_doc_before_save(self):
			return D(ma_mau="659377")
	doc = Doc(_cau("sinh_nhat", ma_mau="700002"))
	zk.truoc_luu_form(doc)
	la("Desk: xoá trạng thái cũ", (doc.get("mau_trang_thai"), doc.get("mau_tham_so")), ("", "[]"))
	doc = Doc(_cau("sinh_nhat", ma_mau="659377"))
	zk.truoc_luu_form(doc)
	la("Desk: không đổi mã thì giữ", doc.get("mau_trang_thai"), "ENABLE")


@ca("PR517 Codex: danh sách chọn chương trình bỏ cái đã hết hạn, ghi ngày kết thúc; thẻ kịch bản nói rõ khi chương trình đã chọn hết hạn")
def _ds_ctkm():
	fr = zk.frappe
	ds_km = [D(name="KM-HET", ten="Hè 2026", cach_ma="Ma dung mot lan", bat=1, den_ngay=D8(2026, 9, 30)),
		D(name="KM-CON", ten="Thu 2026", cach_ma="Ma dung mot lan", bat=1, den_ngay=D8(2026, 11, 30)),
		D(name="KM-MAI", ten="Noel", cach_ma="Ma dung mot lan", bat=1, tu_ngay=D8(2026, 12, 1)),
		D(name="KM-MO", ten="Thành viên", cach_ma="Ma dung mot lan", bat=1),
		D(name="KM-VG", ten="Voyager", cach_ma="Ma dung mot lan", bat=1, doi_tuong="Theo hang khach", hang_khach="VOYAGER")]
	cau = {"sau_mua": _cau("sau_mua"), "sinh_nhat": _cau("sinh_nhat", ctkm="KM-HET"), "quay_lai": _cau("quay_lai", ctkm="KM-CON")}
	with um.patch.object(zk, "_quyen", lambda xem=True: None), um.patch.object(zk, "_dam_bao", lambda: None), \
			um.patch.object(zk, "_cau_hinh", lambda ma: dict(cau.get(ma) or {"ma": ma, "bat": 0})), um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), \
			um.patch.object(zk, "_han_muc", lambda: {}), um.patch.object(zk, "_co_lap", lambda: True), \
			um.patch.object(zk, "_doc_ctkm", lambda ten: {d.name: d for d in ds_km}.get(ten)), \
			um.patch.object(fr.db, "sql", lambda *a, **k: []), \
			um.patch.object(fr, "get_all", lambda *a, **k: [D(x) for x in ds_km]):
		kq = zk.ds_kich_ban()
	la("bỏ chương trình hết hạn", [x["name"] for x in kq["ctkm"]], ["KM-CON", "KM-MAI", "KM-MO", "KM-VG"])
	la("dòng phụ", [x["phu"] for x in kq["ctkm"]], ["Đến hết 30/11/2026", "Bắt đầu 01/12/2026, không giới hạn ngày", "Không giới hạn ngày",
		"Không giới hạn ngày · Chỉ áp cho khách hạng VOYAGER, khách khác được bỏ qua"])
	the = {t["ma"]: t for t in kq["ds"]}
	la("thẻ sinh nhật không sẵn sàng", the["sinh_nhat"]["san_sang"], 0)
	dung("lý do nói hết hạn", "đã hết hạn" in the["sinh_nhat"]["ly_do"])
	la("thẻ quay lại sẵn sàng", the["quay_lai"]["san_sang"], 1)


@ca("PR517 Codex vòng 2: mất kết nối Zalo (-1) thì dừng lượt, dòng để chờ, lượt sau gửi lại; không loại vĩnh viễn")
def _mat_mang():
	# Tái hiện finding Codex trên 87c103b: hai phản hồi -1 làm cả hai dòng
	# thành Lỗi, lượt sau không gửi lại; khoá chống trùng chặn quét lại.
	si = {"HDB-%d" % i: D(docstatus=1, posting_date=D8(2026, 10, 29), posting_time="", grand_total=1) for i in (1, 2)}
	rows = [D(name="T%d" % i, khach="K1", hoa_don="HDB-%d" % i, diem=1, khoa="sau_mua:HDB-%d" % i, trang_thai="Chờ gửi") for i in (1, 2)]
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs()}, [{"error": -1, "message": "Không gọi được Zalo"}, {"error": -1, "message": "Không gọi được Zalo"}], si=si)
	tom = m.chay(zk.gui_hang_doi)
	la("gọi một lần rồi dừng", len(m.goi), 1)
	la("cả hai dòng vẫn chờ", m.tt(), {"T1": "Chờ gửi", "T2": "Chờ gửi"})
	dung("tóm tắt có dừng lượt", "Dừng lượt" in tom["sau_mua"])
	m.tra = []
	m.chay(zk.gui_hang_doi)
	la("lượt sau có mạng thì gửi cả hai", m.tt(), {"T1": "Đã gửi", "T2": "Đã gửi"})
	# Phản hồi không đọc được (không có mã) cũng là lỗi cả lượt.
	rows = [D(name="T1", khach="K1", hoa_don="HDB-1", diem=1, khoa="sau_mua:HDB-1", trang_thai="Chờ gửi")]
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs()}, ["<html>502</html>"], si=si)
	m.chay(zk.gui_hang_doi)
	la("phản hồi lạ: dòng vẫn chờ", m.tt(), {"T1": "Chờ gửi"})
	# Tin khuyến mãi: mã vừa phát bị huỷ, lượt sau phát mã mới.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat"), rows, {"K1": _hs()}, [{"error": -1}])
	m.chay(zk.gui_hang_doi)
	la("huỷ mã của tin không đi", m.voucher_huy(), ["VC1"])
	la("dòng khuyến mãi vẫn chờ", m.tt(), {"T1": "Chờ gửi"})


@ca("PR517 Codex vòng 2: sổ tin tìm ở máy chủ theo tên khách, số điện thoại, hoá đơn, voucher (tìm được cả dòng chưa tải)")
def _tim_tin():
	la("rỗng thì không lọc", zk.dk_tim_tin("  "), [])
	dk = zk.dk_tim_tin("HDB-26-0012")
	dung("tìm hoá đơn", ["hoa_don", "like", "%HDB-26-0012%"] in dk)
	dung("tìm voucher", ["voucher", "like", "%HDB-26-0012%"] in dk)
	dk = zk.dk_tim_tin("0901 486 556")
	dung("số điện thoại gõ kiểu 09 tìm theo 84", ["sdt", "like", "%84901486556%"] in dk)
	dk = zk.dk_tim_tin("6556")
	dung("bốn số cuối", ["sdt", "like", "%6556%"] in dk)
	dung("tên có dấu", ["ten_khach", "like", "%Lan Anh%"] in zk.dk_tim_tin("Lan Anh"))
	la("bỏ dấu % người gõ", zk.dk_tim_tin("50%")[0], ["ten_khach", "like", "%50%"])
	fr = zk.frappe
	goi = []

	def ga(dt_, **k):
		if dt_ == zk.DT_TIN and not k.get("group_by"):
			goi.append(k)
		return []
	with um.patch.object(zk, "_quyen", lambda xem=True: None), um.patch.object(fr, "get_all", ga):
		zk.ds_tin("sau_mua", "", 0, "HDB-1")
		zk.ds_tin("sau_mua", "", 0, "")
	la("có tìm thì gửi or_filters", bool(goi[0].get("or_filters")), True)
	dung("lọc kịch bản vẫn giữ", ["kich_ban", "=", "sau_mua"] in goi[0]["filters"])
	la("không tìm thì không or_filters", goi[1].get("or_filters"), None)


@ca("PR517 Codex vòng 3: tìm tên hay số điện thoại ra cả dòng chờ gửi, bỏ qua (sổ chưa ghi tên, số); tìm trước khi phân trang")
def _tim_dong_cho():
	# Tái hiện finding Codex trên eb38b1f: dòng Chờ gửi chỉ có mã khách, chưa
	# có ten_khach/sdt; tìm theo tên hay số của khách thì không ra dòng đó.
	fr = zk.frappe
	so_tin = [D(name="T1", kich_ban="sau_mua", khach="KH-1", ten_khach=None, sdt=None, hoa_don="HDB-9", voucher=None,
		trang_thai="Chờ gửi", loi="", creation="2026-10-29 10:00:00", luc_gui=None),
		D(name="T2", kich_ban="sau_mua", khach="KH-2", ten_khach="Bình", sdt="84900000002", hoa_don="HDB-8", voucher=None,
		trang_thai="Đã gửi", loi="", creation="2026-10-29 09:00:00", luc_gui="2026-10-29 09:01:00"),
		D(name="T3", kich_ban="sau_mua", khach="KH-3", ten_khach=None, sdt=None, hoa_don="HDB-7", voucher=None,
		trang_thai="Bỏ qua", loi="", creation="2026-10-29 08:00:00", luc_gui=None)]
	# KH-3 chưa có hồ sơ CRM: số chỉ nằm ở Customer.
	khach = {"KH-1": D(name="KH-1", customer_name="Lan Anh", mobile_no="0901486556"), "KH-2": D(name="KH-2", customer_name="Bình", mobile_no="0900000002"),
		"KH-3": D(name="KH-3", customer_name="Cúc", mobile_no="0912345678")}
	ho_so = {"KH-1": D(name="KH-1", sdt="84901486556"), "KH-2": D(name="KH-2", sdt="84900000002")}

	ga = SoGia({zk.DT_TIN: so_tin, "Customer": list(khach.values()), "Vagabond Ho So CRM": list(ho_so.values())})
	with um.patch.object(zk, "_quyen", lambda xem=True: None), um.patch.object(fr, "get_all", ga), um.patch.object(zk, "_bay_gio", lambda: BAY_GIO):
		la("tìm tên ra dòng chờ", [x["khach"] for x in zk.ds_tin("sau_mua", "", 0, "Lan Anh")["ds"]], ["KH-1"])
		la("tìm số 09 ra dòng chờ", [x["khach"] for x in zk.ds_tin("sau_mua", "", 0, "0901486556")["ds"]], ["KH-1"])
		la("tìm 4 số cuối", [x["khach"] for x in zk.ds_tin("sau_mua", "", 0, "6556")["ds"]], ["KH-1"])
		la("khách chưa có hồ sơ CRM: số ở Customer vẫn ra dòng Bỏ qua", [x["khach"] for x in zk.ds_tin("sau_mua", "", 0, "0912 345 678")["ds"]], ["KH-3"])
		la("dòng chờ hiện tên từ hồ sơ khách", zk.ds_tin("sau_mua", "", 0, "Lan Anh")["ds"][0]["ten_khach"], "Lan Anh")
		la("tìm hoá đơn vẫn chạy", [x["khach"] for x in zk.ds_tin("sau_mua", "", 0, "HDB-8")["ds"]], ["KH-2"])
		la("không khớp thì rỗng", zk.ds_tin("sau_mua", "", 0, "Không có ai")["ds"], [])


@ca("PR517 Codex vòng 6: sổ tin lọc khoảng ngày ở máy chủ trước phân trang, trả số đếm trạng thái theo đúng phạm vi lọc")
def _so_tin_ngay_dem():
	# Tái hiện finding Codex trên 87c3551: ds_tin không nhận khoảng ngày và
	# không trả số đếm; chip trạng thái không có số, không lọc được theo ngày.
	fr = zk.frappe
	so_tin = [D(name="T1", kich_ban="sau_mua", khach="KH-1", ten_khach="An", sdt=None, hoa_don="HDB-1", voucher=None,
		trang_thai="Lỗi", loi="x", creation="2026-10-29 10:00:00", luc_gui=None),
		D(name="T2", kich_ban="sau_mua", khach="KH-2", ten_khach="Bình", sdt=None, hoa_don="HDB-2", voucher=None,
		trang_thai="Đã gửi", loi="", creation="2026-10-29 08:00:00", luc_gui="2026-10-29 08:01:00"),
		D(name="T3", kich_ban="sau_mua", khach="KH-3", ten_khach="Cúc", sdt=None, hoa_don="HDB-3", voucher=None,
		trang_thai="Lỗi", loi="y", creation="2026-10-20 09:00:00", luc_gui=None),
		D(name="T4", kich_ban="sinh_nhat", khach="KH-4", ten_khach="Dũng", sdt=None, hoa_don=None, voucher=None,
		trang_thai="Lỗi", loi="z", creation="2026-10-29 09:00:00", luc_gui=None)]
	ga = SoGia({zk.DT_TIN: so_tin, "Customer": [], "Vagabond Ho So CRM": []})
	with um.patch.object(zk, "_quyen", lambda xem=True: None), um.patch.object(fr, "get_all", ga), um.patch.object(zk, "_bay_gio", lambda: BAY_GIO):
		kq = zk.ds_tin("sau_mua", "Lỗi", 0, "", "hom_nay")
		la("hôm nay, Lỗi: chỉ T1", [x["khach"] for x in kq["ds"]], ["KH-1"])
		la("số đếm theo phạm vi hôm nay của kịch bản, không tính chip trạng thái", kq["dem"], {"Lỗi": 1, "Đã gửi": 1, "tat_ca": 2})
		kq = zk.ds_tin("sau_mua", "", 0, "", "tuy_chon", "2026-10-21", "2026-10-19")
		la("tuỳ chọn gõ ngược vẫn ra 20/10", [x["khach"] for x in kq["ds"]], ["KH-3"])
		kq = zk.ds_tin("sau_mua", "", 0, "")
		la("mọi ngày: đủ 3 dòng, đếm đủ", (len(kq["ds"]), kq["dem"]["tat_ca"]), (3, 3))


@ca("PR517 Codex vòng 4: mời quay lại kiểm lại lần mua cuối ngay trước khi gửi; khách vừa mua lại thì bỏ, không phát mã")
def _quay_lai_vua_mua():
	# Tái hiện finding Codex trên 1efc6e5: dòng quay_lai tạo từ lan_cuoi của
	# đêm trước; khách mua lại hôm qua vẫn được phát VC1 và gửi lời mời.
	km = D(name="KM-QL", ten="Mời quay lại", cach_ma="Ma dung mot lan", bat=1, kieu_giam="Phan tram", gia_tri=10, hd_toi_thieu=0)
	rows = [D(name="T1", khach="K1", khoa="quay_lai:K1:2026-08-30", trang_thai="Chờ gửi")]
	m = Moi(_cau("quay_lai", ma_mau="659378", ctkm="KM-QL", so_ngay=60), rows, {"K1": _hs()}, [], ctkm=km)
	m.sql_tra = [(D8(2026, 10, 28),)]
	m.chay(zk.gui_hang_doi)
	la("khách vừa mua: không gọi Zalo, không phát mã", (m.goi, m.voucher_moi()), ([], []))
	la("dòng Bỏ qua", m.tt(), {"T1": "Bỏ qua"})
	dung("lý do nói khách đã quay lại", any("đã quay lại" in (v.get("loi") or "") for d, n, v in m.sv))
	# Vẫn vắng đủ 60 ngày (mua cuối 30/08) thì gửi bình thường.
	rows = [D(name="T1", khach="K1", khoa="quay_lai:K1:2026-08-30", trang_thai="Chờ gửi")]
	m = Moi(_cau("quay_lai", ma_mau="659378", ctkm="KM-QL", so_ngay=60), rows, {"K1": _hs()}, [], ctkm=km)
	m.sql_tra = [(D8(2026, 8, 30),)]
	m.chay(zk.gui_hang_doi)
	la("còn vắng mặt thì gửi", (len(m.goi), m.tt()), (1, {"T1": "Đã gửi"}))
	la("con_vang_mat thuần", (zk.con_vang_mat(D8(2026, 10, 28), D8(2026, 10, 29), 60), zk.con_vang_mat(D8(2026, 8, 30), D8(2026, 10, 29), 60),
		zk.con_vang_mat(None, D8(2026, 10, 29), 60)), (False, True, True))


@ca("PR517 Codex vòng 4: bật kịch bản trên Desk cũng ghi lúc bật; thiếu lúc bật thì quét sau mua chỉ tính từ bây giờ, không gửi bù")
def _bat_tren_desk():
	# Tái hiện finding Codex trên 1efc6e5: bật trên form Desk thì bat_luc
	# rỗng, quét sau mua lùi 48 giờ, gửi bù hoá đơn trước lúc bật.
	class Doc(D):
		def get_doc_before_save(self):
			return D(ma_mau="659376", bat=0)
	doc = Doc(_cau("sau_mua", bat=1, bat_luc=None))
	with um.patch.object(zk, "_bay_gio", lambda: BAY_GIO):
		zk.truoc_luu_form(doc)
	la("Desk bật: ghi lúc bật", doc.get("bat_luc"), BAY_GIO)
	class DocDangBat(D):
		def get_doc_before_save(self):
			return D(ma_mau="659376", bat=1)
	doc = DocDangBat(_cau("sau_mua", bat=1, bat_luc=BAY_GIO - dt.timedelta(days=3)))
	with um.patch.object(zk, "_bay_gio", lambda: BAY_GIO):
		zk.truoc_luu_form(doc)
	la("đang bật sẵn: giữ lúc bật cũ", doc.get("bat_luc"), BAY_GIO - dt.timedelta(days=3))
	fr = zk.frappe
	sv, cau = [], []
	with um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 1, "bat_luc": None}), \
			um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), um.patch.object(zk, "get_datetime", _gd), \
			um.patch.object(fr.db, "sql", lambda q, ts=None, *a, **k: cau.append(ts) or [D(khach="K1", diem=1, hoa_don="HDB-CU")]), \
			um.patch.object(fr.db, "set_value", lambda dt_, n, v, *a, **k: sv.append((n, v, a))):
		n = zk.quet_sau_mua()
	la("thiếu lúc bật: không quét, không dòng nào", (n, cau), (0, []))
	dung("ghi lúc bật là bây giờ", any(x[0] == "sau_mua" and (x[1] == "bat_luc" and x[2][:1] == (BAY_GIO,) or (isinstance(x[1], dict) and x[1].get("bat_luc") == BAY_GIO)) for x in sv))


@ca("PR517 Codex vòng 5: lần mua cuối bỏ hoá đơn trả hàng và hoá đơn huỷ, cùng một điều kiện với hồ sơ CRM")
def _tra_hang():
	# Tái hiện finding Codex trên 436603f: khách mua 30/08, trả hàng 28/10;
	# câu đọc lần mua cuối tính cả hoá đơn trả hàng nên lời mời bị bỏ qua.
	from vagabond import crm

	km = D(name="KM-QL", ten="Mời quay lại", cach_ma="Ma dung mot lan", bat=1, kieu_giam="Phan tram", gia_tri=10, hd_toi_thieu=0)
	rows = [D(name="T1", khach="K1", khoa="quay_lai:K1:2026-08-30", trang_thai="Chờ gửi")]
	m = Moi(_cau("quay_lai", ma_mau="659378", ctkm="KM-QL", so_ngay=60), rows, {"K1": _hs()}, [], ctkm=km)
	cau = []

	def sql(q="", *a):
		cau.append(q)
		if "Sales Invoice" not in q:
			return []
		return [(D8(2026, 8, 30),)] if "is_return" in q else [(D8(2026, 10, 28),)]
	m.sql_tra = sql
	m.chay(zk.gui_hang_doi)
	la("khách chỉ trả hàng, vẫn vắng 60 ngày: gửi lời mời", (len(m.goi), m.tt()), (1, {"T1": "Đã gửi"}))
	q = [x for x in cau if "Sales Invoice" in x][0]
	dung("câu đọc dùng đúng điều kiện chung", crm.DK_HD_MUA in q)
	# Một nguồn: hồ sơ CRM cũng dùng hằng này, không còn chỗ tự viết lại điều kiện.
	import inspect
	nguon = inspect.getsource(crm.tinh_nhom_dem)
	dung("hồ sơ CRM dùng DK_HD_MUA", "DK_HD_MUA" in nguon and "is_return, 0) = 0" not in nguon)


@ca("PR517 Codex vòng 5: tin sinh nhật để chờ qua ngày sinh nhật thì bỏ, không phát mã, không chúc muộn")
def _sinh_nhat_muon():
	# Tái hiện finding Codex trên 436603f: so_ngay = 0, dòng tạo hôm sinh nhật
	# 28/10 mà mất mạng cả ngày; 29/10 máy vẫn phát mã và gửi lời chúc muộn.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat", so_ngay=0), rows, {"K1": _hs(sinh_nhat=D8(1990, 10, 28))}, [])
	m.chay(zk.gui_hang_doi)
	la("qua sinh nhật: không gọi Zalo, không phát mã", (m.goi, m.voucher_moi()), ([], []))
	la("dòng Bỏ qua", m.tt(), {"T1": "Bỏ qua"})
	dung("lý do nói đã qua sinh nhật", any("đã qua sinh nhật" in (v.get("loi") or "") for d, n, v in m.sv))
	# Đúng ngày sinh nhật thì vẫn gửi; khoá năm 2027 cho người sinh 02/01 gửi từ cuối năm.
	rows = [D(name="T1", khach="K1", khoa="sinh_nhat:K1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau("sinh_nhat", so_ngay=0), rows, {"K1": _hs(sinh_nhat=D8(1990, 10, 29))}, [])
	m.chay(zk.gui_hang_doi)
	la("đúng ngày: gửi", m.tt(), {"T1": "Đã gửi"})
	la("thuần", (zk.qua_sinh_nhat(D8(1990, 10, 28), 2026, D8(2026, 10, 29)), zk.qua_sinh_nhat(D8(1990, 1, 2), 2027, D8(2026, 12, 30)),
		zk.qua_sinh_nhat(D8(1992, 2, 29), 2026, D8(2026, 2, 28)), zk.qua_sinh_nhat(None, 2026, D8(2026, 10, 29))), (True, False, False, True))
	# Hồ sơ gửi đọc ngày sinh thật từ Customer (lớp giả Moi thay _ho_so nên chốt riêng ở đây).
	fr = zk.frappe

	def gv(dt_, n, cot=None, as_dict=False, **k):
		if dt_ == "Customer":
			return D({c: {"customer_name": "LAN ANH", "mobile_no": "0901486556", "vgb_diem": 5, "vgb_hang": "EXPLORER",
				"vgb_sinh_nhat": D8(1990, 10, 28)}.get(c) for c in cot})
		return D(sdt="84901486556", dy_zalo="Đồng ý", khong_quang_cao=0)
	with um.patch.object(fr.db, "get_value", gv):
		la("hồ sơ có ngày sinh", zk._ho_so("K1").get("sinh_nhat"), D8(1990, 10, 28))


@ca("v621/v645 quét sau mua: chỉ đơn khách NHẬN từ lúc bật (không gửi bù), mỗi hoá đơn một dòng, quét lại không thêm; bỏ khách lẻ và hàng tặng")
def _quet_sau_mua():
	# v645 (anh Việt 08/11/2026): mốc là lúc khách nhận đơn (DK_DA_NHAN trên hoá
	# đơn), không còn đọc sổ điểm. Điểm lấy qua khach_hang.diem_cua_don (cửa
	# zk._diem_cua_don, vá ở đây để không nạp khach_hang và requests ở CI).
	fr = zk.frappe
	ts_sql, chen, co = [], [], set()

	def sql(q, ts=None, *a, **k):
		ts_sql.append((q, ts))
		return [D(name="HDB-1", khach="K1", docstatus=1, pid=""), D(name="HDB-2", khach="K2", docstatus=0, pid="P2"),
			D(name="HDB-3", khach="Khách bán lẻ", docstatus=1, pid=""), D(name="HDB-4", khach="K4", docstatus=1, pid="")]

	class Doc(D):
		def insert(self, **k):
			chen.append(dict(self))
			co.add(self["khoa"])
			return self
	bat_luc = BAY_GIO - dt.timedelta(hours=2)
	with um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 1, "bat_luc": bat_luc}), \
			um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), um.patch.object(zk, "get_datetime", _gd), \
			um.patch.object(zk, "_la_qua_tang", lambda n: n == "HDB-4"), \
			um.patch.object(zk, "_la_khach_gop", _gop), \
			um.patch.object(zk, "_diem_cua_don", lambda hd: {"HDB-1": (9000, True), "HDB-2": (100, False)}.get(hd, (0, False))), \
			um.patch.object(fr.db, "sql", sql), \
			um.patch.object(fr.db, "exists", lambda dt_, f=None, *a, **k: (f or {}).get("khoa") in co), \
			um.patch.object(fr, "get_doc", lambda d, *a, **k: Doc(d)):
		n1 = zk.quet_sau_mua()
		n2 = zk.quet_sau_mua()
	la("mốc quét là lúc bật, không phải 48 giờ trước", ts_sql[0][1]["tu"], bat_luc)
	dung("câu hỏi gồm điều kiện đã nhận (nháp có mã Pancake)", "custom_pancake_id" in ts_sql[0][0] and "docstatus = 0" in ts_sql[0][0])
	la("lượt đầu hai dòng, lượt sau không thêm", (n1, n2), (2, 0))
	la("dòng chờ", [(x["khoa"], x["trang_thai"], x["diem"]) for x in chen], [("sau_mua:HDB-1", "Chờ gửi", 9000), ("sau_mua:HDB-2", "Chờ gửi", 100)])
	with um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 0}), um.patch.object(fr.db, "sql", sql):
		la("tắt thì không quét", zk.quet_sau_mua(), 0)


@ca("v621 quét sinh nhật: đúng ngày đích, có người sinh 29/02 khi đích là 28/02 năm thường, chỉ khách đã đồng ý; khoá theo năm của ngày đích")
def _quet_sn():
	fr = zk.frappe
	cau, chen = [], []

	def sql(q, ts=None, *a, **k):
		cau.append((q, ts))
		return [D(khach="K9")]

	class Doc(D):
		def insert(self, **k):
			chen.append(dict(self))
			return self
	with um.patch.object(zk, "_cau_hinh", lambda ma: {"ma": ma, "bat": 1, "so_ngay": 3}), \
			um.patch.object(fr.db, "sql", sql), um.patch.object(fr.db, "exists", lambda *a, **k: False), \
			um.patch.object(fr, "get_doc", lambda d, *a, **k: Doc(d)):
		zk.quet_sinh_nhat(D8(2027, 2, 25))
		zk.quet_sinh_nhat(D8(2026, 12, 29))
	la("tham số ngày 28/02/2027", cau[0][1], [2, 28, 2, 29])
	dung("chỉ khách đã đồng ý, không trong Danh sách không quảng cáo", "h.dy_zalo, '') = 'Đồng ý'" in cau[0][0] and "khong_quang_cao, 0) = 0" in cau[0][0])
	la("khoá theo năm của ngày đích", [x["khoa"] for x in chen], ["sinh_nhat:K9:2027", "sinh_nhat:K9:2027"])


@ca("v621 lưu cài đặt: bật lần đầu ghi lúc bật; giờ kẹp; chữ trên ô voucher cắt đúng trần; chương trình lạ bị chặn; vai chỉ xem không lưu được")
def _luu():
	from vagabond import crm

	fr = zk.frappe
	sv = []
	cu = {"ma": "sinh_nhat", "bat": 0, "ma_mau": "659377", "gio_tu": 8, "gio_den": 20, "tran_ngay": 300}
	with um.patch.object(crm, "_kiem", lambda vai, viec: None), \
			um.patch.object(zk, "_dam_bao", lambda: None), um.patch.object(zk, "_cau_hinh", lambda ma: dict(cu)), \
			um.patch.object(zk, "ds_kich_ban", lambda: "ds"), um.patch.object(zk, "_bay_gio", lambda: BAY_GIO), \
			um.patch.object(fr.db, "exists", lambda dt_, n=None, *a, **k: n == "KM-1"), \
			um.patch.object(fr.db, "set_value", lambda dt_, n, v, *a, **k: sv.append(v)):
		zk.luu_kich_ban("sinh_nhat", json.dumps({"bat": 1, "gio_tu": 23, "gio_den": 2, "ten_uu_dai": "x" * 50, "ctkm": "KM-1", "tran_ngay": "abc"}))
		nem("chương trình lạ", lambda: zk.luu_kich_ban("sinh_nhat", {"ctkm": "KM-LA"}))
		nem("kịch bản lạ", lambda: zk.luu_kich_ban("thang_hang", {"bat": 1}))
	v = sv[0]
	la("bật và lúc bật", (v["bat"], v["bat_luc"]), (1, BAY_GIO))
	# v645: trần giờ đóng 20h (anh Việt không gửi sau 8PM).
	la("giờ kẹp và đảo", (v["gio_tu"], v["gio_den"]), (6, 20))
	la("cắt 30", len(v["ten_uu_dai"]), 30)
	la("ô số hỏng giữ số cũ", v["tran_ngay"], 300)

	def cam(vai, viec):
		if vai == crm.CRM_LAP:
			raise fr.ValidationError("không có quyền")
	with um.patch.object(crm, "_kiem", cam):
		nem("vai chỉ xem không lưu", lambda: zk.luu_kich_ban("sau_mua", {"bat": 1}))
		nem("vai chỉ xem không gửi thử", lambda: zk.gui_thu("sau_mua", "0901486556"))


@ca("v621 nhịp 5 phút có khai trong hooks; dòng cấu hình mới luôn TẮT")
def _nhip():
	import ast
	import io
	import os

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	cay = ast.parse(io.open(os.path.join(goc, "hooks.py"), encoding="utf-8").read())
	se = None
	for nut in cay.body:
		if isinstance(nut, ast.Assign) and any(getattr(t, "id", "") == "scheduler_events" for t in nut.targets):
			se = ast.literal_eval(nut.value)
	dung("có trong nhịp 5 phút", "vagabond.zalo_kich_ban.chay_tu_dong" in se["cron"]["*/5 * * * *"])
	fr = zk.frappe
	chen = []

	class Doc(D):
		def insert(self, **k):
			chen.append(dict(self))
			return self
	with um.patch.object(fr.db, "exists", lambda *a, **k: False), um.patch.object(fr, "get_doc", lambda d, *a, **k: Doc(d)):
		zk._dam_bao()
	# v645: thêm tám kịch bản (đền bù ba mức, nhắc dịp, đơn thứ hai, giới thiệu, mốc
	# hai quay lại, nhắc hạn); dòng mới vẫn TẮT, mẫu mới để trống chờ Marketing nộp.
	la("mọi dòng đều tắt", [(x["ma"], x["bat"]) for x in chen], [(k["ma"], 0) for k in zk.KICH_BAN])
	la("gắn sẵn mẫu đã nộp", {x["ma"]: x["ma_mau"] for x in chen if x["ma_mau"]}, {"sau_mua": "659376", "sinh_nhat": "659377", "quay_lai": "659378"})


@ca("v621 cửa gửi theo mẫu (zalo.gui_mau) và gui_tin đều đọc cờ kiểm thật: chạy bộ kiểm tích hợp không bắn tin ra máy khách")
def _co_kiem_that():
	# Đọc thân hàm bằng AST như thu_kiem_that: chặn kiểu "có chuỗi đâu đó
	# trong tệp" thì một dòng chú thích nhắc tên cờ cũng làm ca xanh giả.
	# Không nạp zalo.py vì tệp đó kéo thư viện mạng ở đầu tệp.
	import ast
	import io
	import os

	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	cay = ast.parse(io.open(os.path.join(goc, "zalo.py"), encoding="utf-8").read())
	than = {n.name: ast.dump(n) for n in ast.walk(cay) if isinstance(n, ast.FunctionDef)}
	for ham in ("gui_mau", "gui_tin"):
		dung("zalo.%s đọc cờ kiểm thật" % ham, "vagabond_kiem_that" in than.get(ham, ""))
	# Mọi lối gửi của kịch bản đi qua đúng một cửa _gui_mau -> zalo.gui_mau.
	nguon = io.open(os.path.join(goc, "zalo_kich_ban.py"), encoding="utf-8").read()
	cay2 = ast.parse(nguon)
	goi = [ast.dump(n.func) for n in ast.walk(cay2) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
		and n.func.attr in ("gui_mau", "gui_tin", "post")]
	la("chỉ một lời gọi zalo.gui_mau, không gọi requests trực tiếp", len(goi), 1)
