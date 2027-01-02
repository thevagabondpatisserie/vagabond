"""v1375: phiếu kiểm kê ghi sổ muộn. 01/01/2027 kế toán bấm ghi sổ hơn tám lần không được: máy lấy giờ bấm nút làm giờ kiểm kê,
câu lỗi bị câu phụ che, phiếu trên 100 dòng báo Đã ghi sổ khi chưa vào sổ, và phiếu chờ duyệt khoá luôn phiếu chuyển hàng về.

Dữ liệu trong ca là giả. Đường ghi sổ thật ở kiem_that/thu_ghi_so_kiem_ke_1375.
"""
import subprocess
import unittest.mock as um
from pathlib import Path
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

import frappe as _fr  # noqa: E402

from vagabond import kiem_ke as kk  # noqa: E402

GOI = Path(__file__).resolve().parents[2]
D = "2026-12-31"


class P(NS):
	def get(self, k, d=None):
		return getattr(self, k, d)

	def get_doc_before_save(self):
		return self.get("cu")


@ca("v1375: mốc vào sổ: chốt đúng ngày kiểm lấy giờ chốt; chốt hôm sau lấy cuối ngày kiểm; phiếu hôm nay chưa chốt thì chưa có mốc")
def _moc():
	with um.patch.object(kk, "nowdate", lambda: "2027-01-01"):
		la("giờ chốt", kk.moc_so_kho(P(ngay_kiem=D, vgb_chot_luc=D + " 22:09:33.120000")), (D, "22:09:33.120000", "chot"))
		la("chốt hôm sau", kk.moc_so_kho(P(ngay_kiem=D, vgb_chot_luc="2027-01-01 20:31:00")), (D, "23:59:59", "cuoi_ngay"))
		la("phiếu cũ không có giờ chốt", kk.moc_so_kho(P(ngay_kiem=D)), (D, "23:59:59", "cuoi_ngay"))
		la("hôm nay", kk.moc_so_kho(P(ngay_kiem="2027-01-01")), None)


@ca("v1375: giờ chốt do máy chủ giữ: mở lại hôm sau rồi chốt lại vẫn giữ giờ đếm của ngày kiểm, màn gửi giờ khác lên không ăn")
def _giu_gio():
	def chot(nay, truoc, tu="Đang kiểm", den="Chờ duyệt"):
		d = P(ngay_kiem=D, ghi_chu=None, trang_thai=den, vgb_chot_luc="2030-01-01 00:00:00", cu=P(trang_thai=tu, vgb_chot_luc=truoc))
		with um.patch.object(_fr.utils, "now", lambda: nay, create=True):
			kk.chup_lai_khi_chot(d)
		return d.vgb_chot_luc
	la("lần đầu", chot(D + " 22:09:00", None), D + " 22:09:00")
	la("đếm lại cùng ngày", chot(D + " 22:30:00", D + " 22:09:00"), D + " 22:30:00")
	la("hôm sau mở lại", chot("2027-01-01 21:07:00", D + " 22:09:00"), D + " 22:09:00")
	la("quản lý chuyển Đã chốt không đổi giờ", chot("2027-01-01 21:31:00", D + " 22:09:00", "Chờ duyệt", "Đã chốt"), D + " 22:09:00")
	la("đang đếm dở không đặt giờ", chot(D + " 20:00:00", None, "Đang kiểm", "Đang kiểm"), None)


@ca("v1375: kể đủ món âm một lượt, dừng ở lần kiểm kê sau")
def _mon_am():
	dong = [P(item_code=m, item_name="Bánh " + m, so_luong=s, dvt="Món") for m, s in (("A", 0), ("B", 4), ("C", 0), ("E", 5))]

	def s(ma, so, gio, loai="Stock Entry"):
		return {"item_code": ma, "actual_qty": so, "posting_datetime": "2027-01-01 " + gio, "voucher_type": loai}
	sau = [s("A", -1, "09:00:00"), s("A", -3, "10:00:00"), s("B", -4, "09:00:00"), s("C", 0, "08:00:00", "Stock Reconciliation"), s("C", -2, "09:00:00"),
		s("E", 10, "08:00:00"), s("E", -12, "09:00:00")]
	am = kk.mon_am_sau_moc(dong, sau)
	la("chỉ A âm", [(x["ma"], x["dem"], x["thieu"], x["ngay"]) for x in am], [("A", 0, 4, "2027-01-01")])
	cau = kk.cau_mon_am(am, D)
	dung("có tên, số, ngày", "Bánh A: đếm 0, từ 01/01/2027 bị thiếu 4 Món" in cau and "sau ngày 31/12/2026" in cau)
	la("nhiều món thì nói còn bao nhiêu", "và 5 món nữa" in kk.cau_mon_am(am * 20, D), True)


@ca("v1375: phiếu đã chốt chỉ khoá chứng từ từ mốc đếm trở về trước; đang đếm thì vẫn khoá hết")
def _khoa():
	def thu(trang_thai, ngay, gio, chot=None):
		ds = [[P(name="KK-1", kho="K", trang_thai=trang_thai, ngay_kiem=D, ghi_chu=None, vgb_chot_luc=chot)], [P(parent="KK-1", item_code="M")]]
		for d in ds:
			for p in d:
				type(p).__getitem__ = lambda self, k: getattr(self, k)
		doc = P(posting_date=ngay, posting_time=gio, items=[P(item_code="M", t_warehouse="K")])
		with um.patch.object(_fr, "get_all", lambda *a, **k: ds.pop(0)), um.patch.object(kk, "nowdate", lambda: "2027-01-01"), \
				um.patch.object(kk, "getdate", lambda x: __import__("datetime").date.fromisoformat(str(x))), \
				um.patch.object(_fr, "db", NS(get_value=lambda *a: "Món")):
			try:
				kk.chan_khi_dang_kiem(doc)
				return "qua"
			except _fr.ValidationError:
				return "chặn"
	la("chờ duyệt, hàng về hôm sau", thu("Chờ duyệt", "2027-01-01", "9:22:17"), "qua")
	la("chờ duyệt, ghi lùi vào ngày kiểm", thu("Chờ duyệt", D, "20:00:00"), "chặn")
	la("chốt 22:09, xuất 23:30 cùng ngày", thu("Chờ duyệt", D, "23:30:00", D + " 22:09:00"), "qua")
	la("đang kiểm", thu("Đang kiểm", "2027-01-01", "9:22:17"), "chặn")


@ca("v1375: phiếu trên 100 dòng nộp tại chỗ, không xếp việc chạy nền")
def _tren_100():
	for n, mong in ((100, "submit"), (101, "_submit")):
		goi = []
		kk._nop_dieu_chinh(NS(items=[0] * n, insert=lambda: None, submit=lambda: goi.append("submit"), _submit=lambda: goi.append("_submit")), False)
		la("%d dòng" % n, goi, [mong])


@ca("v1375: ghi các món còn lại: máy chủ tự tính món âm, món đó về chưa đếm và giữ lại số đếm ở ghi chú")
def _de_rieng():
	from vagabond import chung_tu

	dong = [P(item_code=m, item_name="Bánh " + m, so_luong=3, da_dem=1, dvt="Món", ghi_chu="") for m in ("A", "B")]
	doc, vet = P(name="KK-1", kho="K", items=dong), []
	am = [{"item_code": "A", "actual_qty": -5, "posting_datetime": "2027-01-01 09:00:00", "voucher_type": "Stock Entry"}]
	with um.patch.object(_fr, "db", NS(sql=lambda *a, **k: am)), um.patch.object(chung_tu, "_ghi_vet", lambda *a: vet.append(a[2])):
		con = kk._de_rieng_mon_am(doc, dong, D + " 23:59:59")
		la("còn B", [r.item_code for r in con], ["B"])
		la("A về chưa đếm, còn số đếm", (dong[0].da_dem, dong[0].ghi_chu[:5]), (0, "Đếm 3"))
		dung("để lại vết", "Bánh A" in vet[0])
		dong[0].da_dem = 1
		nem("mọi món đều âm thì báo, không ghi phiếu rỗng", lambda: kk._de_rieng_mon_am(doc, dong[:1], D + " 23:59:59"), _fr.ValidationError)


@ca("v1375: màn hiện câu chặn thật, không hiện câu nhắc phụ đứng trước")
def _cau_loi():
	r = subprocess.run(["node", str(GOI / "khung/kiem_thu/hanh_vi/ghi_so_kiem_ke_1375.js")], capture_output=True, text=True, timeout=60)
	la(r.stderr[-400:], r.returncode, 0)
