# -*- coding: utf-8 -*-
"""v801 quầy thu hộ tiền đơn đặt bánh web cho Sales (anh Việt chọn hướng A 13/12/2026).

Bẫy thật trên site trước bản này: khách đặt web tại quầy, trả tiền mặt hoặc quẹt
thẻ của quầy; hoá đơn Sales ghi Tiền mặt, két quầy thừa, ca Sales thiếu, cuối ngày
ghi tay "D1 giữ tiền mặt". Ca chốt:

  - Trạng thái và số còn phải thu là MỘT phép cho màn quầy, cửa thu, biên nhận,
    cổng thẻ (thanh_toan_web._con gọi đúng hàm này).
  - Cửa thu chặn: đơn huỷ, quầy đã thu (bấm hai lần), khách đã trả online, hoá đơn
    đã ghi sổ, cách thu không phải tiền mặt/quẹt thẻ, số trên màn đã cũ, thiếu mã
    chuẩn chi khi quẹt thẻ.
  - Bất biến: tiền vào két đúng MỘT lần. Ca quầy cộng, ca Sales dời phần đó ra
    ngoài két; Sales đổi tay sang phương thức khác thì không dời (để lộ ra).
  - Hoá đơn Sales mang phương thức quầy thu; trả một phần online thì để Sales chọn.
  - Biên nhận khách hiện Đã thanh toán, ẩn nút trả online.
  - Phiếu nộp quỹ đường ngày: cùng luật với ca.
  - Màn quầy (76-don-giao-quay.js) chạy THẬT trong node: lọc, đếm, nút đúng trạng thái.
"""

import json
import os
import subprocess
import sys
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu import loc_gon_ma
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import thanh_toan_web_thuan as ttt  # noqa: E402
from vagabond import thu_ho_quay as q  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

PT = [
	{"ten": "Tiền mặt", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": "Chuyển khoản", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": "Chuyển khoản - Shinhan", "quay": 1, "online": 0, "tien_ve": "ngay"},
	{"ten": "Thẻ - ShinhanBank", "quay": 1, "online": 1, "tien_ve": "ngay", "mau": r"^[A-Z0-9]{6}$", "loi": "Mã chuẩn chi 6 ký tự."},
	{"ten": "OnePay", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": "Grab Dine-Out", "quay": 1, "online": 0, "tien_ve": "sau"},
	{"ten": "Công nợ", "quay": 1, "online": 1, "tien_ve": "cong_no"},
]
SNAP = {"phi": {"trang_thai": "tu_lay"}, "uu_dai": {"giam": 50000}, "mon": [{"ma": "GIA-BANH", "ten": "Bánh giả", "sl": 1}]}


def _don(**k):
	d = {"name": "DW-2612-00001", "trang_thai": "Da nhan", "thanh_toan": "atm", "tien_banh": 754000,
		"trang_thai_phi": "tu_lay", "vgb_tt_trang_thai": "", "vgb_tt_da_thu": 0, "vgb_kenh": None,
		"pancake_display_id": "90001", "pancake_id": "90001"}
	d.update(k)
	return d


@ca("v801 trạng thái thu và số còn phải thu: một phép; huỷ, quầy đã thu, đã trả online là 0; trả online một phần thì còn phần thiếu")
def _():
	la("chưa thu", (q.trang_thai(_don()), q.con_phai_thu(_don(), SNAP)), (q.TT_CHUA, 704000.0))
	la("đúng số thu online của đơn web", q.con_phai_thu(_don(), SNAP), float(ttt.so_tien_online(_don(), SNAP)))
	la("huỷ", (q.trang_thai(_don(trang_thai="Da huy")), q.con_phai_thu(_don(trang_thai="Da huy"), SNAP)), (q.TT_HUY, 0.0))
	qd = _don(**{q.O_SO: 704000, q.O_QUAY: "TCV", q.O_PT: "Tiền mặt"})
	la("quầy đã thu", (q.trang_thai(qd), q.con_phai_thu(qd, SNAP)), (q.TT_QUAY, 0.0))
	on = _don(vgb_tt_trang_thai="Da thu", vgb_tt_da_thu=704000)
	la("đã trả online", (q.trang_thai(on), q.con_phai_thu(on, SNAP)), (q.TT_ONLINE, 0.0))
	th = _don(vgb_tt_trang_thai="Thu thieu", vgb_tt_da_thu=200000)
	la("trả online một phần", (q.trang_thai(th), q.con_phai_thu(th, SNAP)), (q.TT_THIEU, 504000.0))
	la("ô số thu hộ 0 (đã gỡ) là chưa thu", q.trang_thai(_don(**{q.O_SO: 0})), q.TT_CHUA)


@ca("v801 cách quầy được thu: tiền mặt và quẹt thẻ có ở cả quầy lẫn đơn online; không chuyển khoản, OnePay, Grab, công nợ")
def _():
	la("danh sách", q.pt_duoc_thu(PT), ["Tiền mặt", "Thẻ - ShinhanBank"])
	la("Cài đặt tắt quẹt thẻ online thì không có", q.pt_duoc_thu([dict(PT[3], online=0), PT[0]]), ["Tiền mặt"])
	la("rỗng", q.pt_duoc_thu(None), [])


@ca("v801 cửa thu chặn đúng: kênh quầy, huỷ, bấm hai lần, đã trả online, đã ghi sổ, cách lạ, số cũ, thiếu hoặc sai mã chuẩn chi")
def _():
	ok = q.loi_thu(_don(), SNAP, "Tiền mặt", PT, 704000)
	la("thu được", ok, "")
	dung("đơn giao của quầy", "Đơn giao của quầy" in q.loi_thu(_don(vgb_kenh="WEBORDER"), SNAP, "Tiền mặt", PT, 704000))
	dung("đơn huỷ", "đã huỷ" in q.loi_thu(_don(trang_thai="Da huy"), SNAP, "Tiền mặt", PT, 704000))
	l2 = q.loi_thu(_don(**{q.O_SO: 704000, q.O_QUAY: "TCV", q.O_LUC: "2026-12-13 14:10:00"}), SNAP, "Tiền mặt", PT, 704000)
	dung("bấm lần hai nói quầy nào đã thu: " + l2, "TCV" in l2 and "lần hai" in l2 and "14:10" in l2)
	dung("đã trả online", "online" in q.loi_thu(_don(vgb_tt_trang_thai="Da thu", vgb_tt_da_thu=704000), SNAP, "Tiền mặt", PT, 704000))
	dung("hoá đơn đã ghi sổ", "ghi sổ" in q.loi_thu(_don(), SNAP, "Tiền mặt", PT, 704000, hd_da_ghi_so=True))
	dung("chuyển khoản không phải cách quầy thu", "Chọn một cách thu" in q.loi_thu(_don(), SNAP, "Chuyển khoản", PT, 704000))
	dung("số trên màn đã cũ", "đã cũ" in q.loi_thu(_don(vgb_tt_trang_thai="Thu thieu", vgb_tt_da_thu=200000), SNAP, "Tiền mặt", PT, 704000))
	la("số mới thì thu được", q.loi_thu(_don(vgb_tt_trang_thai="Thu thieu", vgb_tt_da_thu=200000), SNAP, "Tiền mặt", PT, 504000), "")
	dung("quẹt thẻ thiếu mã", "mã chuẩn chi" in q.loi_thu(_don(), SNAP, "Thẻ - ShinhanBank", PT, 704000, ""))
	la("quẹt thẻ mã sai dạng", q.loi_thu(_don(), SNAP, "Thẻ - ShinhanBank", PT, 704000, "12345"), "Mã chuẩn chi 6 ký tự.")
	la("mã có khoảng trắng, chữ thường vẫn nhận", q.loi_thu(_don(), SNAP, "Thẻ - ShinhanBank", PT, 704000, " f7 2162 "), "")
	dung("đã đủ thì không còn gì phải thu",
		q.loi_thu(_don(vgb_tt_trang_thai="Thu thieu", vgb_tt_da_thu=703500), SNAP, "Tiền mặt", PT, 500) != "")


@ca("v801 ghi và gỡ khoản thu: ô đủ, nhật ký giữ dấu ai thu, ai gỡ và vì sao")
def _():
	g = q.gia_tri_thu("TCV", "Thẻ - ShinhanBank", 704000, " f72162", "thungan@gia", "2026-12-13 14:10:00")
	la("ô", (g[q.O_QUAY], g[q.O_PT], g[q.O_SO], g[q.O_MA], g[q.O_BOI]), ("TCV", "Thẻ - ShinhanBank", 704000, "F72162", "thungan@gia"))
	la("tiền mặt không mang mã", q.gia_tri_thu("TCV", "Tiền mặt", 1, "ABC", "x", "2026-12-13")[q.O_MA], "")
	r = _don(**g)
	h = q.gia_tri_huy(r, "  bấm nhầm đơn  ", "qlch@gia", "2026-12-13 15:00:00")
	la("gỡ xoá ô, số về 0", (h[q.O_QUAY], h[q.O_PT], h[q.O_SO]), (None, None, 0))
	nk = json.loads(h[q.O_NK])
	la("nhật ký hai dòng", [x["viec"] for x in nk], ["thu", "huy"])
	la("dòng gỡ giữ số và lý do", (nk[1]["so"], nk[1]["ly_do"], nk[1]["boi"]), (704000.0, "bấm nhầm đơn", "qlch@gia"))
	la("sau gỡ là chưa thu", q.trang_thai(_don(**h)), q.TT_CHUA)
	la("nhật ký hỏng đọc ra rỗng", q.doc_nhat_ky("{x"), [])


@ca("v801 bất biến: tiền vào két đúng một lần, ca quầy cộng, ca Sales dời ra ngoài két")
def _():
	quay = {"Tiền mặt": 1000000.0}
	for k, v in q.gom_theo_pt([{q.O_PT: "Tiền mặt", q.O_SO: 704000}, {q.O_PT: "Thẻ - ShinhanBank", q.O_SO: 300000},
			{q.O_PT: "Tiền mặt", q.O_SO: 0}]).items():
		quay[k] = quay.get(k, 0.0) + v
	la("ca quầy", quay, {"Tiền mặt": 1704000.0, "Thẻ - ShinhanBank": 300000.0})
	sales = {}
	tach = {"Tiền mặt": 704000.0}
	la("dời đủ", q.chuyen_khoi_ket(tach, dict(tach), "Tiền mặt", 704000), 704000.0)
	for k, v in tach.items():
		sales[k] = sales.get(k, 0.0) + v
	la("ca Sales: tiền mặt về 0, dòng ngoài két mang số đó", sales, {"Tiền mặt": 0.0, q.PT_NGOAI_KET: 704000.0})
	ket = quay["Tiền mặt"] + sales["Tiền mặt"]
	la("két hai bên cộng lại đúng tiền mặt thật (1.000.000 quầy bán + 704.000 thu hộ)", ket, 1704000.0)
	t2 = {"Chuyển khoản": 704000.0}
	la("Sales đổi tay sang chuyển khoản thì không dời", (q.chuyen_khoi_ket(t2, dict(t2), "Tiền mặt", 704000), t2), (0.0, {"Chuyển khoản": 704000.0}))
	t3 = {"Tiền mặt": 500000.0, "Chuyển khoản": 204000.0}
	q.chuyen_khoi_ket(t3, dict(t3), "Tiền mặt", 704000)
	la("tờ nhiều cách trả chỉ dời phần đúng cách", t3, {"Tiền mặt": 0.0, "Chuyển khoản": 204000.0, q.PT_NGOAI_KET: 500000.0})
	from vagabond import ca_quay
	la("một nguồn tên dòng ngoài két", ca_quay.PT_THU_HO, q.PT_NGOAI_KET)


@ca("v801 hoá đơn Sales mang phương thức quầy thu; trả một phần online hay phí giao trả sau thì để Sales chọn; chưa thu hộ thì đi đường online cũ")
def _():
	qd = _don(**{q.O_SO: 704000, q.O_PT: "Thẻ - ShinhanBank", q.O_MA: "F72162"})
	la("quầy quẹt thẻ", q.pt_hoa_don(qd), ("Thẻ - ShinhanBank", "F72162"))
	la("chưa thu hộ", q.pt_hoa_don(_don()), None)
	la("có phần online", q.pt_hoa_don(dict(qd, vgb_tt_da_thu=200000)), ("", ""))
	la("phí giao trả sau", q.pt_hoa_don(dict(qd, phi_sau=True)), ("", ""))


@ca("v801 thanh_toan_web dùng đúng một phép: _con theo thu_ho_quay, pt_hoa_don ưu tiên khoản quầy thu, biên nhận Đã thanh toán")
def _():
	from vagabond import thanh_toan_web as tw
	qd = types.SimpleNamespace(**_don(snapshot=json.dumps(SNAP), **{q.O_SO: 704000, q.O_PT: "Tiền mặt", q.O_QUAY: "TCV"}))
	qd.get = lambda k, m=None: getattr(qd, k, m)
	la("_con = 0 khi quầy đã thu (cổng thẻ OnePay không mở giao dịch mới)", tw._con(qd), 0.0)
	cho = types.SimpleNamespace(**_don(snapshot=json.dumps(SNAP)))
	cho.get = lambda k, m=None: getattr(cho, k, m)
	la("_con chưa thu", tw._con(cho), 704000.0)
	with patch.object(tw, "tien_cho_hoa_don", return_value=dict(_don(**{q.O_SO: 704000, q.O_PT: "Tiền mặt"}), phi_sau=False)):
		la("pt_hoa_don ưu tiên quầy", tw.pt_hoa_don("90001", "90001"), ("Tiền mặt", ""))
	with patch.object(tw, "tien_cho_hoa_don", return_value=dict(_don(vgb_tt_trang_thai="Da thu", vgb_tt_da_thu=704000,
			vgb_tt_cach="OnePay", vgb_tt_ma_gd=json.dumps([{"gd": "DW1-1", "so": 704000, "loai": "the"}])), phi_sau=False)):
		la("đơn trả online đi đường cũ", tw.pt_hoa_don("90001", "90001"), ("OnePay", "DW1-1"))
	k = ttt.khoi_bien_nhan("atm", ttt.tien_ban_ghi(_don(), SNAP), "", 0, "", False)
	k["the"] = {"duong": "/tra-the?x"}
	b = q.khoi_bien_nhan(k, _don(**{q.O_SO: 704000, q.O_PT: "Tiền mặt"}))
	la("biên nhận", (b["trang_thai"], b["con"], b["cach_thu"], "the" in b), ("da_thu", 0, "Tiền mặt tại cửa hàng", False))
	la("chưa thu thì giữ nguyên", q.khoi_bien_nhan(k, _don())["trang_thai"], "cho")
	kh = dict(k, trang_thai="huy")
	la("đơn huỷ giữ huỷ", q.khoi_bien_nhan(kh, _don(**{q.O_SO: 1}))["trang_thai"], "huy")


@ca("v801 phiếu nộp quỹ đường ngày: Sales bớt phần quầy đã thu hộ tiền mặt, quầy thêm vào ngày thu")
def _():
	from vagabond import nop_quy
	rows = [{"name": "SI-1", "posting_date": "2026-12-16", "grand_total": 704000, "vgb_pt_thanh_toan": "Tiền mặt"},
		{"name": "SI-2", "posting_date": "2026-12-16", "grand_total": 300000, "vgb_pt_thanh_toan": "Tiền mặt"},
		{"name": "SI-3", "posting_date": "2026-12-16", "grand_total": 500000, "vgb_pt_thanh_toan": "Chuyển khoản"}]
	sales = q.dieu_chinh_tien_mat_ngay(rows, {"SI-1": ("Tiền mặt", 704000), "SI-3": ("Tiền mặt", 500000)}, [])
	la("Sales chỉ còn tiền mặt thật cầm", nop_quy.gom_tien_mat(sales)[1], 300000.0)
	quay = q.dieu_chinh_tien_mat_ngay([{"name": "HD-Q", "posting_date": "2026-12-13", "grand_total": 1000000, "vgb_pt_thanh_toan": "Tiền mặt"}], {},
		[{"ngay": "2026-12-13", "pt": "Tiền mặt", "so": 704000}, {"ngay": "2026-12-13", "pt": "Thẻ - ShinhanBank", "so": 1}])
	la("quầy cộng ngày thu", nop_quy.gom_tien_mat(quay)[1], 1704000.0)


class _Phieu(dict):
	"""Phiếu nộp quỹ giả đủ cho nop_quy.sua đọc và ghi ô."""

	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		self[k] = v

	def set(self, k, v):
		self[k] = v

	def append(self, k, v):
		self.setdefault(k, []).append(v)


@ca("v801 Codex #756: phiếu nộp quỹ LẬP và SỬA dùng cùng số kỳ vọng với màn xem trước (có khoản quầy thu hộ); không còn chỗ gom tiền mặt từ bill thô")
def _():
	import re

	from vagabond import diem_ban, nop_quy

	rows = [{"name": "HD-Q", "posting_date": "2026-12-13", "grand_total": 1000000, "vgb_pt_thanh_toan": "Tiền mặt"}]
	ho = [{"ngay": "2026-12-13", "pt": "Tiền mặt", "so": 704000}]
	diem = {"ma": "QKT", "ten": "Quầy giả", "ten_ngan": "Quầy giả", "quay": 1}
	with patch.object(nop_quy, "_kiem_quyen", return_value=None), \
		patch.object(diem_ban, "theo_ma", return_value=diem), \
		patch.object(nop_quy, "_phieu_trum", return_value=[]), \
		patch.object(nop_quy, "_bill_tien_mat", return_value=rows), \
		patch.object(q, "dong_quay_theo_ngay", return_value=ho):
		xem = nop_quy.doanh_thu_diem("QKT", nop_quy.PV_NGAY, "2026-12-13")
		la("xem trước gồm khoản thu hộ", xem["tong_tien_mat"], 1704000.0)
		lap = nop_quy.tao_theo_ngay("QKT", json.dumps({"500000": 1}), nop_quy.PV_NGAY, "2026-12-13", anh_minh_chung="/files/coc.jpg")
		la("lập phiếu: kỳ vọng bằng số xem trước", lap.get("ky_vong"), 1704000.0)
		doc = _Phieu(name="NQ-KT", trang_thai="Nháp", tong_thuc_nhan=1704000, tu_ngay="2026-12-12", den_ngay="2026-12-12",
			nguon_ky_vong=nop_quy.NG_NGAY, pham_vi=nop_quy.PV_NGAY, diem_ban="QKT", tien_ky_vong=0, ly_do_lech="")
		import frappe
		with patch.object(nop_quy.giam_doc_sua_huy, "chan", return_value=None), \
			patch.object(nop_quy.giam_doc_sua_huy, "doc_ly_do", side_effect=lambda x: x), \
			patch.object(frappe, "get_doc", return_value=doc):
			try:
				nop_quy.sua("NQ-KT", "đổi ngày nộp", tu_ngay="2026-12-13", den_ngay="2026-12-13", pham_vi=nop_quy.PV_NGAY)
			except Exception:
				pass
		la("sửa phiếu: kỳ vọng bằng số xem trước", float(doc.tien_ky_vong), 1704000.0)
	src = open(os.path.join(GOC, "vagabond", "nop_quy.py"), encoding="utf-8").read()
	la("không còn chỗ gom tiền mặt từ bill thô", re.findall(r"gom_tien_mat\(\s*_bill_tien_mat", src), [])


@ca("v801 Codex #756: Chat tư vấn, Quản lý đơn hàng đặt trước, tin xác nhận đơn thấy đơn quầy đã thu hộ là đã trả đủ")
def _():
	import frappe

	from vagabond import hop_thu_don as hd
	from vagabond import so_don
	from vagabond import tin_xac_nhan_don as tx
	from vagabond.khung.kiem_thu.nen import Doi

	la("phép gộp: quầy đã thu là Da thu", q.tt_thu_gop(_don(**{q.O_SO: 704000})), ttt.TT_DA_THU)
	la("phép gộp: chưa thu giữ trạng thái online", q.tt_thu_gop(_don(vgb_tt_trang_thai="Thieu")), "Thieu")
	la("phép gộp: huỷ không thành đã thu", q.tt_thu_gop(_don(trang_thai="Da huy", **{q.O_SO: 1})), "")
	hoi = {}

	def get_all(dt, filters=None, fields=None, **k):
		hoi[dt] = list(fields or [])
		if dt == "Vagabond Don Web":
			return [Doi(name="DW-1", trang_thai="Da nhan", vgb_tt_trang_thai="", **{q.O_SO: 704000}),
				Doi(name="DW-2", trang_thai="Da nhan", vgb_tt_trang_thai="", **{q.O_SO: 0})]
		return []
	ds = [Doi(name="D%d" % i, ma_don="9000%d" % i, phieu_dat="", link_tt="https://x/banh/xong/t", _p={"don_web": "DW-%d" % i, "thanh_toan": "chuyen_khoan"})
		for i in (1, 2)]
	with patch.object(frappe, "get_all", get_all):
		r = hd.tien_cac_don(ds)
	la("Chat tư vấn: quầy thu hộ là đã trả", [r["D%d" % i]["ma"] for i in (1, 2)], ["da_tra", "cho_tra"])
	dung("Chat tư vấn đọc ô thu hộ", q.O_SO in hoi.get("Vagabond Don Web", []))
	sql = []

	def doc_sql(cau, *a, **k):
		sql.append(cau)
		return [Doi(name="DW-1", trang_thai="Da nhan", vgb_tt_trang_thai="", **{q.O_SO: 704000})]
	with patch.object(frappe.db, "sql", doc_sql, create=True):
		r2 = hd.tien_cac_don(ds[:1], khoa=True)
	la("Chat tư vấn đọc có khoá: quầy thu hộ là đã trả", r2["D1"]["ma"], "da_tra")
	dung("đọc có khoá lấy ô thu hộ", any(q.O_SO in c for c in sql))

	sn = json.dumps({"mon": [], "diem_lay_ten": "Quầy giả"})
	web = [Doi(name="DW-1", trang_thai="Da nhan", ho_ten="Khách giả", dien_thoai="0900000001", ngay_nhan="2026-12-13 15:00:00", tu_lay=1,
		thanh_toan="cash", tien_banh=704000, snapshot=sn, pancake_id="P1", pancake_display_id="90001", vgb_kenh="", vgb_tt_trang_thai="",
		**{q.O_SO: 704000})]
	with patch.object(frappe, "get_all", lambda dt, **k: (hoi.__setitem__("sd", k.get("fields")) or web) if dt == "Vagabond Don Web" else []), \
		patch.object(so_don, "diem_giao_web", return_value="TCV"):
		dd = so_don._doc_web("2026-12-13", "2026-12-13", [{"ma": "QKT", "ten": "Quầy giả"}])
	la("Quản lý đơn: không còn tiền thu khi giao, trạng thái đã thu", (dd[0]["thu"], dd[0]["_thu"]), (0, "Da thu"))
	dung("Quản lý đơn đọc ô thu hộ", q.O_SO in (hoi.get("sd") or []))
	la("tin xác nhận: đã thanh toán", tx.gia_tri(_don(**{q.O_SO: 704000}), SNAP, {}, "")["trang_thai"], tx.nhan_thanh_toan(ttt.TT_DA_THU))


_NODE = r"""
var vm = require('vm'), fs = require('fs');
var c = { console: console, h: function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (x) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[x]; }); },
  money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
  anhMon: function (u) { return '<img data-anh="' + (u || '') + '">'; },
  posChipNut: function (a, ch, on) { return '<button ' + a + ' style="line-height:1.2"' + (on ? ' data-on' : '') + '>' + ch + '</button>'; },
  kmHangChip: function (x) { return x; } };
vm.createContext(c);
vm.runInContext(GON, c);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), c);
var ds = [
  { ma: 'DW-2612-00001', pc: '90001', tt: 'chua_thu', tt_chu: 'Chưa thu', ten: 'Khách Giả', sdt: '0900000001', tu_lay: 1, noi: 'Cửa hàng', nhan: '2026-12-16 07:00', con: 704000, tong: 704000, mon: [{ ten: 'Bánh giả', sl: 1, anh: '/files/a.png' }] },
  { ma: 'DW-2612-00002', pc: '90002', tt: 'quay_da_thu', tt_chu: 'Quầy đã thu', ten: 'Lê Giả', sdt: '0900000002', tu_lay: 0, noi: 'Q1', nhan: '2026-12-17 09:00', con: 0, so: 300000, quay: 'TCV', pt: 'Tiền mặt', thu_luc: '2026-12-13 14:10', tong: 300000, mon: [] },
  { ma: 'DW-2612-00003', pc: '', tt: 'da_tra_online', tt_chu: 'Đã trả online', ten: 'Trần Giả', sdt: '0900000003', tu_lay: 1, con: 0, tong: 100000, mon: [{ ten: 'Tiramisu giả', sl: 2 }] }
];
var kq = {};
kq.loc = [c.tdwLoc(ds, 'chua_thu', '', '').length, c.tdwLoc(ds, '', 'giao', '').length, c.tdwLoc(ds, '', '', 'tiramisu').length,
  c.tdwLoc(ds, '', '', '90002').length, c.tdwLoc(ds, '', '', '0000003').length];
var d = c.tdwDem(ds); kq.dem = [d[''], d.chua_thu, d.quay_da_thu, d.con, d.quay];
kq.ma = [c.tdwLaMa('DW-2612-09565'), c.tdwLaMa('dw261209565'), c.tdwLaMa('99976'), c.tdwLaMa('lan'), c.tdwLaMa('12')];
kq.ngay = c.tdwNgay('2026-12-16 07:00');
var t1 = c.tdwThe(ds[0]), t2 = c.tdwThe(ds[1]), t3 = c.tdwThe(ds[2]);
kq.the = [t1.indexOf('data-tdwthu') >= 0, t1.indexOf('704.000 đ') >= 0, t1.indexOf('data-anh="/files/a.png"') >= 0,
  t2.indexOf('data-tdwthu') >= 0, t2.indexOf('data-tdwgo') >= 0, t2.indexOf('TCV') >= 0,
  t3.indexOf('data-tdwthu') >= 0, t3.indexOf('data-tdwgo') >= 0, t3.indexOf('Không thu thêm') >= 0];
process.stdout.write(JSON.stringify(kq));
"""


@ca("v801 màn Thu tiền đơn web chạy thật trong node: lọc, đếm, nút Thu chỉ ở đơn chưa thu, nút Gỡ chỉ ở đơn quầy đã thu, có ảnh món")
def _():
	tep = os.path.join(GOC, "vagabond", "public", "js", "bep", "76-don-giao-quay.js")
	r = subprocess.run(["node", "-e", "var TEP=%s, GON=%s;%s" % (json.dumps(tep), json.dumps(loc_gon_ma.ma()), _NODE)], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + r.stderr[-400:], r.returncode == 0)
	if r.returncode:
		return
	k = json.loads(r.stdout)
	la("lọc trạng thái, cách nhận, món, số Pancake, số điện thoại", k["loc"], [1, 1, 1, 1, 1])
	la("đếm: tổng, chưa thu, quầy đã thu, còn phải thu, quầy đã thu tiền", k["dem"], [3, 1, 1, 704000, 300000])
	la("nhận ra mã đơn để tìm ngoài khoảng ngày", k["ma"], [True, True, True, False, False])
	la("ngày", k["ngay"], "16/12 07:00")
	la("nút đúng trạng thái", k["the"], [True, True, True, False, True, True, False, False, True])


if __name__ == "__main__":
	sys.exit(0)
