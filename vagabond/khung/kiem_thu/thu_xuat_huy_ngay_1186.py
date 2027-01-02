# -*- coding: utf-8 -*-
"""v1186 phiếu xuất huỷ lưu xong là trừ kho ngay; giám đốc nhận bảng hàng huỷ mỗi tuần (anh Việt
chọn "Phiếu nào cũng ghi ngay" 29/12/2026). Dữ liệu trong ca là dữ liệu giả."""

import contextlib
import json
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import tai_chinh as tc  # noqa: E402
from vagabond import tin_kho as tk  # noqa: E402
from vagabond import tin_tai_chinh as ttc  # noqa: E402
from vagabond import huy_btp, xuat_kho  # noqa: E402
from vagabond.khung.kiem_thu.thu_su_co_290 import D  # noqa: E402

DAY = Path(__file__).resolve().parent


def _lap(hong=False):
	"""Chạy luu_xuat_huy thật, trả (kết quả hay câu lỗi, thứ tự các bước, phiếu)."""
	vet = []

	class Phieu(D):
		def append(self, o, d):
			self.setdefault(o, []).append(d)

		def insert(self, **k):
			vet.append("lưu")

		def submit(self):
			vet.append("ghi sổ")
			if hong:
				raise ValueError("kho không đủ")
	p = Phieu(name="PXD-GIA-1", flags=D(), docstatus=0)
	with patch.object(xuat_kho, "_duoc_xuat", lambda: None), patch.object(huy_btp, "khoa_kho", lambda k: contextlib.nullcontext()), \
			patch.object(huy_btp, "tinh", lambda kho, sach, *a: {"dong": sach, "chua": [], "lan_dem": [], "bo": 1}), \
			patch.object(xuat_kho, "_cong_ty", lambda: "CT"), patch.object(xuat_kho, "_tk_chi_phi", lambda c: "6328"), \
			patch.object(xuat_kho, "_phieu_moi", lambda *a: p), patch.object(fr.db, "commit", lambda: vet.append("chốt"), create=True):
		try:
			kq = xuat_kho.luu_xuat_huy(kho="Kho Giả", ly_do="Hết hạn sử dụng", dong=json.dumps([{"ma": "BANH-GIA", "sl": 2}]))
		except ValueError as e:
			kq = str(e)
	return kq, vet, p


@ca("v1186 xuất huỷ: lưu là ghi sổ ngay; ghi sổ hỏng thì không chốt, không để lại phiếu nháp")
def _ghi_ngay():
	kq, vet, p = _lap()
	la("lưu, ghi sổ rồi mới chốt", vet, ["lưu", "ghi sổ", "chốt"])
	la("trả trạng thái thật", kq["trang_thai"], "Đã ghi sổ")
	la("món và tài khoản", [(x["item_code"], x["qty"], x["s_warehouse"], x["expense_account"]) for x in p["items"]], [("BANH-GIA", 2.0, "Kho Giả", "6328")])
	kq, vet, _p = _lap(hong=True)
	la("lỗi báo ra, không chốt", (kq, vet), ("kho không đủ", ["lưu", "ghi sổ"]))


@ca("v1186 xuất huỷ ghi ngay thì nhóm Kho không nhận tin chờ ghi sổ; phiếu nháp kiểu cũ vẫn nhắc")
def _khong_nhac():
	goi = []
	p = _lap()[2]
	p.update(purpose="Material Issue", vgb_ly_do_huy="Hết hạn sử dụng", from_warehouse="Kho Giả")
	with patch.object(tk.kenh_zalo, "bao", lambda *a, **k: goi.append(k["ma_tin"])):
		tk.khi_lap_phieu_kho(p)
		la("ghi ngay: im", goi, [])
		p.flags.clear()
		tk.khi_lap_phieu_kho(p)
	la("nháp: nhắc", goi, ["kho_huy_cho_ghi_so"])


def _d(phieu, kho, ly, ma, sl, tien, lap="2026-12-22 21:00:00"):
	return {"phieu": phieu, "kho": kho, "ly_do": ly, "ma": ma, "ten": "Bánh " + ma, "sl": sl, "dvt": "Món", "tien": tien, "lap": lap}


@ca("v1186 bảng hàng huỷ tuần: tổng, tuần trước, phiếu cũ mới ghi sổ, theo kho, lý do, món; hỏng và rỗng nói rõ")
def _bang():
	ds = [_d("P1", "Kho Giả - TV", "Hết hạn", "A", 2, 50000), _d("P1", "Kho Giả - TV", "Hết hạn", "B", 1, 90000),
		_d("P2", "Kho Hai - TV", "Khác", "A", 3, 75000, lap="2026-11-02 08:00:00")]
	ra = ttc.soan_huy(ds, [_d("P0", "Kho Giả - TV", "Khác", "A", 1, 25000)], "2026-12-21")
	la("tổng và tuần trước", ra[0], "Hàng huỷ: 215.000 đ, 2 phiếu (tuần trước 25.000 đ)")
	la("phiếu cũ", ra[1], "Trong đó phiếu lập từ các tuần trước, tuần này mới ghi sổ: 1 phiếu, 75.000 đ")
	dung("kho xếp theo tiền", ra[2].startswith("Huỷ theo kho: ") and ra[2].index("140.000 đ") < ra[2].index("75.000 đ"))
	la("lý do", ra[3], "Huỷ theo lý do: Hết hạn 140.000 đ; Khác 75.000 đ")
	la("món cộng qua các phiếu", ra[4], "Huỷ nhiều tiền nhất: Bánh A 5 Món, 125.000 đ; Bánh B 1 Món, 90.000 đ")
	nhieu = ttc.soan_huy([_d("P1", "K - TV", "Khác", "M%d" % i, 1, 1000 + i) for i in range(12)], None, "2026-12-21")
	dung("12 món: nêu 5, đếm phần còn lại, tổng đủ cả 12", nhieu[-1].endswith("; và 7 món khác 7.021 đ") and "12.066 đ, 1 phiếu" in nhieu[0])
	dung("món thứ sáu không nêu tên", "Bánh M7 " in nhieu[-1] and "Bánh M6 " not in nhieu[-1])
	dung("tuần trước đọc hỏng thì không bịa số", "tuần trước" not in nhieu[0])
	la("đọc hỏng", ttc.soan_huy(None, None, "2026-12-21"), ["Hàng huỷ: chưa đọc được"])
	la("không có phiếu", ttc.soan_huy([], [], "2026-12-21"), ["Hàng huỷ: không có phiếu nào"])


@ca("v1186 bảng hàng huỷ nằm trọn trong tin Zalo 2.000 ký tự dù nhiều kho, nhiều lý do, tên dài (Codex #1197)")
def _vua_tin():
	from vagabond import kenh_zalo as kz
	ds = [_d("P%d" % i, "Bếp thử nghiệm số %d - Bán thành phẩm - TV" % (i % 20), "Lý do huỷ khá dài dòng của tiệm số %d" % (i % 9),
		"Tên bánh rất dài để thử cắt chữ trên tin %d" % i, 1234.5, 123456789 + i, lap="2026-11-02 08:00:00") for i in range(60)]
	so = 9876543210
	phan = {"phai_thu": so, "ncc": (so, so - 1), "cho_chi": {"so": 150, "tien": so, "so_cho_duyet": 99, "tien_cho_duyet": so},
		"tra_truoc": so, "du_bao": {"cuoi_ky": -so, "theo_tuan": {"qua_han": so}, "chua_chot": 6}, "huy": ds, "huy_truoc": ds}
	td, dong = ttc.soan_tuan("2026-12-21", "2026-12-27", {"vao": so, "ra": so, "rong": -so}, {"vao": so, "ra": so}, phan)
	tin = kz.soan_tin("ban_tin", td, dong, link="https://app.vagabond.test/tai-chinh-cong-ty")
	dung("không bị cắt: %d ký tự" % len(tin), len(tin) <= kz.TOI_DA_KY_TU and all(d in tin for d in dong))
	dung("phần gộp có số và tiền", "; và 15 kho khác " in tin and "; và 4 lý do khác " in tin and "; và 55 món khác " in tin)


@ca("v1186 tỉ lệ bánh huỷ của tháng và bảng tuần cùng đọc một hàm")
def _mot_nguon():
	ds = [_d("P1", "K1", "Khác", "A", 1, 100), _d("P2", "K1", "Khác", "B", 1, 50), _d("P2", "K2", "Khác", "B", 1, 7)]
	with patch.object(tc, "dong_huy", lambda tu, den: ds), patch.object(fr.db, "sql", lambda *a, **k: [], create=True):
		la("cộng theo kho", tc._hao_hut_so("2026-12-01", "2026-12-31")[2], {"K1": 150.0, "K2": 7.0})
	cau = []
	with patch.object(fr.db, "sql", lambda q, gt=None, **k: cau.append((q.count("%s"), "e.name in %s" in q, gt)) or [], create=True):
		for p in (None, ["P1", "P2"], []):
			tc.dong_huy("2026-12-01", "2026-12-31", phieu=p)
	la("bản tin đọc mọi phiếu; ca bench lọc đúng phiếu ngay trong câu đọc, danh sách rỗng thì không đọc phiếu nào", cau, [
		(2, False, ("2026-12-01", "2026-12-31")), (3, True, ("2026-12-01", "2026-12-31", ("P1", "P2"))),
		(3, True, ("2026-12-01", "2026-12-31", ("",)))])


@ca("v1186 màn Xuất huỷ: không còn phiếu chờ thì mở tab Đã ghi sổ; nút lưu hỏi lại kho, món trước khi trừ, không đồng ý thì không gửi")
def _man():
	node = shutil.which("node")
	dung("có node", bool(node))
	r = subprocess.run([node, str(DAY / "hanh_vi" / "xuat_huy_ngay_1186.js")], capture_output=True, text=True, timeout=120)
	dung("chạy được: " + r.stderr[-600:], r.returncode == 0)
	k = json.loads(r.stdout.strip().splitlines()[-1])
	la("tab mở đầu khi không có phiếu chờ", k["tab_khong_cho"], "xong")
	la("tab mở đầu khi còn phiếu cũ", k["tab_con_cho"], "cho")
	la("chữ trên màn lập phiếu", (k["nut"], k["chu_cu"]), ("Lưu phiếu, trừ kho ngay", False))
	la("không đồng ý: chưa gửi, phiếu còn nguyên, bấm lại được", k["khong_dong_y"], [0, True, 1])
	la("hỏi đúng kho, nút đỏ", (k["hoi"][0], k["hoi"][2], k["hoi"][3]), ("Trừ hàng khỏi Kho Giả - GIA?", "Trừ kho ngay", True))
	dung("nêu lý do, món, số lượng", "Khác, 1 món:" in k["hoi"][1] and "- Món A: 2 Cái" in k["hoi"][1])
	la("gửi một lần đúng kho, món", (k["gui"]["kho"], json.loads(k["gui"]["dong"]), k["lan"]), ("Kho Giả - GIA", [{"ma": "A", "sl": 2}], 1))
	la("báo sau khi lưu", (k["bao"], k["tab_sau"]), ("Đã ghi sổ PXD-GIA-1, tồn kho đã trừ.", "xong"))
