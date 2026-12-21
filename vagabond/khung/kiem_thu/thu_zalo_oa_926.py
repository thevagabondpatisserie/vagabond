# -*- coding: utf-8 -*-
"""v926 (anh Việt 21/12/2026): Zalo OA báo lỗi ảo, và đo tin mời mua không có nhóm đối chứng.

Ca chốt:
  - đăng Bài viết Zalo OA: hỏi mã bài gặp -214 "Media is being processed" là Zalo còn xử
    lý ảnh, hỏi tiếp tới khi có mã bài, không báo lỗi; lỗi khác vẫn "chưa rõ" như cũ;
  - -214 tới hết trần chờ: đọc danh sách bài OA, thấy bài vừa tạo (đúng tiêu đề, tạo sau
    mốc) thì Đã đăng; không thấy thì câu báo nói Zalo đang xử lý ảnh, "chưa rõ";
  - bài cũ trùng tiêu đề (tạo trước mốc) không được nhận là bài vừa tạo;
  - báo cáo tuần có dòng "Mua trong 7 ngày sau tin" cho Báo điểm và các thẻ không có
    nhóm đối chứng, chạy câu SQL thật trên sqlite: chỉ tin đã đủ 7 ngày, đơn huỷ, trả
    hàng không tính, so với 7 ngày trước tin;
  - câu "chưa đủ dữ liệu" nói rõ chỉ đo cho thẻ có nhóm đối chứng.
"""

import datetime as dt
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import mxh as m  # noqa: E402
from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu import thu_bai_dang_666 as t6  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_645_sql import Kho  # noqa: E402

fr = zk.frappe
# kenh_zalo nạp get_url lúc import; bản giả chưa có thì thêm (như thu_bao_tri_838), để ca
# chạy riêng lẻ được.
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test"


class _Dong(object):
	"""Đồng hồ giả thay mô đun time của mxh: mỗi lần đọc giờ trôi 3 giây, để vòng hỏi chạy
	hết trần chờ mà không đợi thật (t6._zl vá sleep thành không làm gì)."""

	def __init__(self):
		self.t = 1_766_000_000.0

	def time(self):
		self.t += 3
		return self.t

	def sleep(self, s):
		pass


def _zl(mang):
	with um.patch.object(m, "time", _Dong()):
		return t6._zl(mang)


@ca("v926 Zalo OA: -214 lúc hỏi mã bài là đang xử lý ảnh, hỏi tiếp tới khi có mã bài, không báo lỗi")
def _dang_xu_ly_roi_xong():
	lan = {"v": 0}

	def mang(pt, url, than):
		if url.endswith("create"):
			return t6._Tra({"error": 0, "data": {"token": "T1"}})
		lan["v"] += 1
		if lan["v"] <= 4:
			return t6._Tra({"error": -214, "message": "Media is being processed. Please wait for a moment"})
		return t6._Tra({"error": 0, "data": {"id": "A7"}})
	ra, n = _zl(mang)
	la("Đã đăng với mã bài", ra, ("A7", ""))
	la("tạo đúng một lần", [g[1] for g in n].count("create"), 1)


def _mang_het_tran(truoc, sau):
	"""Mạng giả: tạo xong, verify luôn -214; danh sách bài OA là `truoc` trước lệnh tạo,
	`sau` sau lệnh tạo (None = Zalo báo lỗi khi đọc danh sách)."""
	da_tao = {"v": False}

	def mang(pt, url, than):
		if url.endswith("create"):
			da_tao["v"] = True
			return t6._Tra({"error": 0, "data": {"token": "T1"}})
		if url.endswith("getslice"):
			ds = sau if da_tao["v"] else truoc
			return t6._Tra({"error": -32, "message": "x"}) if ds is None else t6._Tra({"error": 0, "data": {"medias": ds}})
		return t6._Tra({"error": -214, "message": "Media is being processed"})
	return mang


MOC = int(1_766_000_000 * 1000)
CU = {"id": "CU", "title": "Tiêu đề", "create_date": 1000}
CU_GAN = {"id": "CU_GAN", "title": "Tiêu đề", "create_date": MOC - 60000}  # bài cũ trùng tiêu đề đăng 60 giây trước
MOI = {"id": "MOI", "title": " Tiêu  đề ", "create_date": MOC + 3000}


@ca("v926 Zalo OA: -214 tới hết trần chờ, danh sách bài OA có bài vừa tạo thì Đã đăng; không có thì báo đang xử lý ảnh, chưa rõ")
def _het_tran():
	ra, n = _zl(_mang_het_tran([CU], [MOI, CU]))
	la("nhận bài vừa tạo, bỏ bài cũ trùng tiêu đề", ra, ("MOI", ""))
	dung("chờ quá trần 90 giây cũ", sum(1 for g in n if g[1] == "verify") > 2 * m.CHO_XU_LY_GIAY // m.NHIP_HOI_GIAY)

	ra, n = _zl(_mang_het_tran([CU], [CU]))
	dung("chưa rõ, nói Zalo đang xử lý ảnh", isinstance(ra, m.LoiDang) and ra.ro is False and "đang xử lý ảnh" in ra.chu)
	dung("không còn câu 'từ chối bài'", isinstance(ra, m.LoiDang) and "từ chối" not in ra.chu)
	la("không tạo lại", [g[1] for g in n].count("create"), 1)


@ca("v926 Codex PR 898: bài cùng tiêu đề đăng ngay trước lượt này (trong 2 phút lùi) không bị nhận là bài vừa tạo; đọc danh sách trước khi tạo lỗi thì không nhận bài nào")
def _bai_cu_trong_moc_lui():
	ra, _ = _zl(_mang_het_tran([CU_GAN], [CU_GAN]))
	dung("bài cũ 60 giây trước không được nhận, vẫn chưa rõ", isinstance(ra, m.LoiDang) and ra.ro is False)
	ra, _ = _zl(_mang_het_tran([CU_GAN], [MOI, CU_GAN]))
	la("có cả bài mới thì nhận đúng bài mới", ra, ("MOI", ""))
	ra, _ = _zl(_mang_het_tran(None, [MOI, CU_GAN]))
	dung("không đọc được danh sách trước khi tạo: không nhận bài nào", isinstance(ra, m.LoiDang) and ra.ro is False)


@ca("v926 Zalo OA: lỗi khác -214 lúc hỏi mã bài vẫn là chưa rõ ngay, không chờ thêm")
def _loi_khac():
	def mang(pt, url, than):
		if url.endswith("create"):
			return t6._Tra({"error": 0, "data": {"token": "T1"}})
		return t6._Tra({"error": -201, "message": "x"})
	ra, n = _zl(mang)
	dung("chưa rõ, giữ câu cũ", isinstance(ra, m.LoiDang) and ra.ro is False and "chưa xác nhận" in ra.chu)
	la("hỏi một lần", [g[1] for g in n].count("verify"), 1)


@ca("v926 tìm bài vừa tạo: đúng tiêu đề và tạo sau mốc; thiếu giờ tạo hay dữ liệu lạ thì không nhận")
def _tim_bai():
	ds = [None, {"id": "A", "title": "T", "create_date": "x"}, {"id": "B", "title": "T", "create_date": 50},
		{"id": "", "title": "T", "create_date": 500}, {"id": "D", "title": "T", "create_date": 600}, {"id": "C", "title": "T", "create_date": 500}]
	la("bài đúng, bỏ bài đã có trước", m.tim_bai_vua_tao(ds, "T", 100, {"D"}), "C")
	la("khác tiêu đề", m.tim_bai_vua_tao(ds, "K", 100, set()), "")
	la("danh sách rỗng", m.tim_bai_vua_tao(None, "T", 0, set()), "")
	la("chưa biết bài đã có trước thì không nhận", m.tim_bai_vua_tao(ds, "T", 100, None), "")
	la("mã lỗi số", (m.ma_loi_zalo({"error": "-214"}), m.ma_loi_zalo({"error": "x"}), m.ma_loi_zalo(None)), (-214, None, None))


LUC = dt.datetime(2026, 12, 21, 9, 7)


@ca("v926 báo cáo tuần: Mua trong 7 ngày sau tin (câu SQL thật trên sqlite): chỉ tin đã đủ 7 ngày, bỏ đơn huỷ, trả hàng, so với 7 ngày trước tin")
def _mua_sau_tin_sql():
	kho = Kho()
	gui = lambda ma, kh, truoc, kb="bao_diem", tt=zk.TT_GUI: kho.them("tabVagabond Tin Zalo Khach", name=ma, khoa=ma, kich_ban=kb,
		khach=kh, trang_thai=tt, creation=LUC - dt.timedelta(days=truoc), luc_gui=LUC - dt.timedelta(days=truoc))
	hd = lambda ma, kh, truoc, tien, **k: kho.them("tabSales Invoice", name=ma, customer=kh, docstatus=k.get("ds", 1),
		grand_total=tien, creation=LUC - dt.timedelta(days=truoc), is_return=k.get("tra", 0), vgb_huy=k.get("huy", 0))
	gui("T1", "K1", 9)
	hd("H1", "K1", 6, 500000)      # mua ngày thứ 3 sau tin: tính
	hd("H1b", "K1", 5, 200000)     # đơn thứ hai cùng khách: vẫn một khách
	gui("T2", "K2", 8)
	hd("H2", "K2", 10, 300000)     # mua 2 ngày TRƯỚC tin: chỉ vào cột trước tin
	gui("T3", "K3", 10)
	hd("H3", "K3", 7, 900000, huy=1)   # đơn huỷ: không tính
	hd("H3b", "K3", 6, 100000, tra=1)  # trả hàng: không tính
	hd("H3c", "K3", 8, 100000, ds=0)   # nháp: không tính
	gui("T4", "K4", 3)             # mới 3 ngày: chưa đủ 7 ngày, không vào mẫu số
	hd("H4", "K4", 1, 400000)
	gui("T5", "K5", 9, tt=zk.TT_BO)    # bỏ qua: không tính
	gui("T6", "K6", 9, kb="sau_mua")  # tin cảm ơn: không đo ở đây
	hd("H6", "K6", 6, 100000)
	gui("T7", "K7", 40)            # quá 30 ngày: không tính
	# Codex PR 898 711df07: bill quầy lưu nháp 11 ngày trước, ghi sổ (dòng tích điểm) 6 ngày
	# trước; tin 9 ngày trước. Mua thật là lúc ghi sổ: sau tin, không phải trước tin.
	gui("T11", "K11", 9, kb="nhac_diem")
	hd("H11", "K11", 11, 300000)
	kho.them("tabVagabond So Diem", name="D11", hoa_don="H11", khach="K11", loai="Tich tu hoa don", diem=300,
		creation=LUC - dt.timedelta(days=6))
	# K13 (Codex 2bafe2a): đơn Pancake dựng khi Đã nhận 10 ngày trước, tích điểm 8 ngày trước,
	# tin 9 ngày trước: mua là lúc nhận (trước tin), không phải lúc tích điểm.
	gui("T13", "K13", 9, kb="nhac_diem")
	kho.them("tabSales Invoice", name="H13", customer="K13", docstatus=1, grand_total=500000,
		creation=LUC - dt.timedelta(days=10), custom_pancake_id="PC-13")
	kho.them("tabVagabond So Diem", name="D13", hoa_don="H13", khach="K13", loai="Tich tu hoa don", diem=500,
		creation=LUC - dt.timedelta(days=8))
	# K12: dòng tích điểm loại khác không phải mốc mua (đơn tạo 8 ngày trước, trước tin 1 ngày).
	gui("T12", "K12", 7.5, kb="nhac_diem")
	hd("H12", "K12", 8, 100000)
	kho.them("tabVagabond So Diem", name="D12", hoa_don="H12", khach="K12", loai="Dung diem", diem=-50,
		creation=LUC - dt.timedelta(days=2))
	# Codex PR 898: K8 nhận hai tin nhắc hạn (19 và 9 ngày trước), mua một lần 6 ngày trước
	# (chỉ trong cửa sổ tin sau): một khách, đã mua. K9 nhận hai tin cách 2 ngày, một đơn nằm
	# trong cửa sổ cả hai tin: một khách.
	gui("T8a", "K8", 19, kb="nhac_han")
	gui("T8b", "K8", 9, kb="nhac_han")
	hd("H8", "K8", 6, 250000)
	gui("T9a", "K9", 12, kb="nhac_han")
	gui("T9b", "K9", 10, kb="nhac_han")
	hd("H9", "K9", 8, 150000)
	# K10: tin 15 và 9 ngày trước, mua 12 ngày trước (sau tin đầu 3 ngày, trước tin sau 3
	# ngày): đã mua sau tin; "trước tin" tính theo tin ĐẦU nên không vào cột trước tin.
	gui("T10b", "K10", 9, kb="nhac_han")
	gui("T10a", "K10", 15, kb="nhac_han")
	hd("H10", "K10", 12, 100000)
	with um.patch.object(fr.db, "sql", kho.sql):
		so = zk._so_mua_sau_tin(LUC)
	la("Báo điểm: 3 khách đủ 7 ngày, 1 mua sau, 1 mua trước", so.get("bao_diem"), {"n": 3, "sau": 1, "truoc": 1})
	la("không đo tin cảm ơn", "sau_mua" in so, False)
	la("bill ghi sổ muộn tính theo lúc ghi sổ; đơn Pancake theo lúc nhận; dòng điểm khác loại không đổi mốc", so.get("nhac_diem"), {"n": 3, "sau": 1, "truoc": 2})
	la("khách nhận nhiều tin đếm một khách, mua sau bất kỳ tin nào là đã mua, trước tin theo tin đầu",
		so.get("nhac_han"), {"n": 3, "sau": 3, "truoc": 0})
	with um.patch.object(fr.db, "sql", kho.sql):
		tin = zk.soan_bao_cao_tuan(zk._so_bao_cao_tuan(LUC), LUC.date())
	dung("câu có dòng mua sau tin", "Báo điểm Club đang có: 3 khách, 1 khách mua (33%); 7 ngày trước tin 1 khách mua (33%)" in tin)
	dung("nói rõ không có nhóm đối chứng", "không có nhóm đối chứng" in tin)
	dung("không gạch dài", "\u2014" not in tin and "\u2013" not in tin)


@ca("v926 báo cáo tuần: chưa đủ dữ liệu đối chứng thì nói thẻ nào mới đo được; không có tin đủ 7 ngày thì không in dòng mua sau tin")
def _cau_chua_du():
	tin = zk.soan_bao_cao_tuan({"gui": {"bao_diem": 5}}, LUC.date())
	dung("chưa đủ dữ liệu, kể thẻ có đối chứng", "chưa đủ dữ liệu" in tin and "Mời khách lâu chưa quay lại" in tin and "Đơn thứ hai" in tin)
	dung("không có dòng mua sau tin", "sau tin" not in tin)
	la("thẻ đo mua sau tin không có thẻ có đối chứng", [k for k in zk.KB_MUA_SAU_TIN if k in zk.KB_DO_HIEU_QUA], [])
	dung("Báo điểm có trong danh sách đo", "bao_diem" in zk.KB_MUA_SAU_TIN)


@ca("v926 Codex PR 905: báo cáo ưu đãi đi qua đúng bộ lọc tiền của tin Marketing lúc gửi mà không mất dòng nào; số khách mua sau tin, số mã vẫn tới nhóm")
def _qua_bo_loc_tien():
	from vagabond import kenh_zalo

	so = {"gui": {"bao_diem": 1095}, "loi": 1, "ma_phat": 30, "ma_dung": 12, "giam": 1200000, "doanh_thu": 9800000,
		"hq": {"nhan": [0, 0], "dc": [0, 0]}, "sau_tin": {"bao_diem": {"n": 900, "sau": 45, "truoc": 20}}}
	goi = []
	with um.patch.object(zk, "_bay_gio", lambda: LUC), um.patch.object(zk, "_so_bao_cao_tuan", lambda luc: so), \
			um.patch.object(kenh_zalo, "bao_hoac_ghi_loi", lambda *a, **k: goi.append(k) or ["x"]), \
			um.patch.object(fr.db, "commit", lambda: None, create=True):
		zk.bao_cao_tuan()
	ma_tin, tin = goi[0]["ma_tin"], goi[0]["noi_dung"]
	dung("tin Marketing bị cấm hiện tiền (bộ lọc chạy lúc gửi)", kenh_zalo.khong_duoc_tien(ma_tin))
	sach, bo = kenh_zalo.bo_dong_tien(tin)
	la("bộ lọc không phải bỏ chỗ nào", bo, 0)
	dung("dòng mua sau tin còn sau bộ lọc", "Báo điểm Club đang có: 900 khách, 45 khách mua (5%); 7 ngày trước tin 20 khách mua (2%)" in sach)
	dung("số mã còn sau bộ lọc", "Mã ưu đãi: phát 30, khách đã dùng 12" in sach)
	la("đủ số dòng", len(sach.split("\n")), len(tin.split("\n")))


@ca("v926 Codex PR 898 711df07 (quét cùng loại): Hiệu quả 30 ngày cũng lấy lúc ghi sổ của bill quầy lưu nháp làm mốc mua")
def _hq_30_ngay_ghi_so_muon():
	kho = Kho()
	kho.them("tabVagabond Tin Zalo Khach", name="TQ", khoa="TQ", kich_ban="quay_lai", khach="KQ", trang_thai=zk.TT_GUI,
		creation=LUC - dt.timedelta(days=33), luc_gui=LUC - dt.timedelta(days=33))
	# Bill tạo nháp 34 ngày trước (trước tin), ghi sổ, tích điểm 30 ngày trước (3 ngày sau tin).
	kho.them("tabSales Invoice", name="HQ", customer="KQ", docstatus=1, grand_total=200000, creation=LUC - dt.timedelta(days=34))
	kho.them("tabVagabond So Diem", name="DQ", hoa_don="HQ", khach="KQ", loai="Tich tu hoa don", diem=200,
		creation=LUC - dt.timedelta(days=30))
	with um.patch.object(fr.db, "sql", kho.sql), um.patch.object(zk, "KB_DO_HIEU_QUA", ("quay_lai",)):
		so = zk._so_bao_cao_tuan(LUC)
	la("khách nhận tin đã mua lại", so["hq"]["nhan"], [1, 1])
	dung("một nguồn mốc mua cho hai câu", zk.MOC_MUA_SQL.count("Tich tu hoa don") == 1)
