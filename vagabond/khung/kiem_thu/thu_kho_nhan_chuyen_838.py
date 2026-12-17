# -*- coding: utf-8 -*-
"""v838 (anh Việt chọn A, B, C ngày 16/12/2026, "màn điều chuyển nhìn cũng xấu
quá, không giống với giao diện hiện tại").

- A: tab Chờ nhận của màn Nhập kho gom phiếu nháp theo nhà cung cấp, một chuyến
  xác nhận một lần (nhan_hang.ghi_nhieu_phieu); phiếu nháp quá 7 ngày có chip đỏ
  Quá hạn và mặc định "Không về lần này" ở màn nhận gộp.
- B: màn Lập phiếu điều chuyển (vẽ lại theo giao diện mới) điền theo Phiếu yêu
  cầu sản xuất của cửa hàng, nối từng dòng vào dòng phiếu yêu cầu.
- C: món hay chuyển giữa hai kho điền sẵn số 0.

Ca ở đây chốt phép thuần phía máy chủ và chạy màn THẬT trong node
(hanh_vi/kho_nhan_chuyen_838.js). Ca bench: kiem_that/thu_kho_nhan_chuyen_838.py.
"""
import json
import os
import subprocess
from datetime import date

from vagabond import chuyen_nhanh as cn
from vagabond import nhan_hang, xuat_kho
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@ca("v838 chon_ngay: hôm nay, ngày mai, cả hai; chip lạ coi như cả hai; qua cuối tháng, cuối năm")
def _():
	la("hôm nay", cn.chon_ngay("2026-12-16", "hom_nay"), ["2026-12-16"])
	la("ngày mai", cn.chon_ngay(date(2026, 12, 16), "mai"), ["2026-12-17"])
	la("cả hai qua năm mới", cn.chon_ngay("2026-12-31", "ca_hai"), ["2026-12-31", "2027-01-01"])
	la("cuối tháng 2", cn.chon_ngay("2027-02-28", "mai"), ["2027-03-01"])
	la("chip lạ", cn.chon_ngay("2026-12-16", "xyz"), ["2026-12-16", "2026-12-17"])


@ca("v838 con_cua_dong + gom_theo_mon: trừ phần đã giao, cộng theo món qua nhiều phiếu, điền theo tồn, bỏ món kho xuất hết hàng")
def _():
	dong = [
		{"ten": "R1", "phieu": "MR-1", "ma": "CROI", "sl": 10},
		{"ten": "R2", "phieu": "MR-2", "ma": "CROI", "sl": 6},
		{"ten": "R3", "phieu": "MR-2", "ma": "TART", "sl": 4},
		{"ten": "R4", "phieu": "MR-1", "ma": "BAGU", "sl": 2},
	]
	con = cn.con_cua_dong(dong, {"R1": 4, "R4": 2})
	la("R4 giao đủ thì bỏ, R1 còn 6", [(x["ten"], x["con"]) for x in con], [("R1", 6.0), ("R2", 6.0), ("R3", 4.0)])
	d, bo = cn.gom_theo_mon(con, {"CROI": 8, "TART": 0})
	la("CROI xin 12, tồn 8 điền 8, nối hai phiếu", [(x["ma"], x["xin"], x["ton"], x["sl"], x["phieu"]) for x in d],
		[("CROI", 12.0, 8.0, 8.0, ["MR-1", "MR-2"])])
	la("TART kho xuất hết hàng thì không điền", bo, ["TART"])
	la("không có dòng", cn.gom_theo_mon([], {}), ([], []))


@ca("v838 mon_hay_chuyen_tu: đếm số PHIẾU khác nhau, từ 2 lần, xếp nhiều lần trước, cắt tối đa")
def _():
	dong = [{"ma": "A", "phieu": "P1"}, {"ma": "A", "phieu": "P1"}, {"ma": "B", "phieu": "P1"}, {"ma": "B", "phieu": "P2"},
		{"ma": "C", "phieu": "P1"}, {"ma": "C", "phieu": "P2"}, {"ma": "C", "phieu": "P3"}, {"ma": "", "phieu": "P4"}]
	la("A hai dòng một phiếu tính một lần nên bỏ", cn.mon_hay_chuyen_tu(dong), [("C", 3), ("B", 2)])
	la("tối đa 1 món", cn.mon_hay_chuyen_tu(dong, toi_da=1), [("C", 3)])


@ca("v838 doc_ds_phieu: JSON, chuỗi phẩy, list; bỏ rỗng, bỏ trùng giữ thứ tự")
def _():
	la("JSON", cn.doc_ds_phieu('["MR-2", "MR-1", "MR-2"]'), ["MR-2", "MR-1"])
	la("chuỗi phẩy", cn.doc_ds_phieu("MR-1, ,MR-3"), ["MR-1", "MR-3"])
	la("rỗng", (cn.doc_ds_phieu(""), cn.doc_ds_phieu(None)), ([], []))


@ca("v838 chia_theo_yeu_cau nhiều phiếu: mỗi dòng nối đúng phiếu của dòng yêu cầu, phần vượt không nối; dòng cũ (một phiếu) vẫn chạy")
def _():
	ra = xuat_kho.chia_theo_yeu_cau([{"ma": "CROI", "sl": 9}],
		[{"ten": "R1", "phieu": "MR-1", "ma": "CROI", "con": 4}, {"ten": "R2", "phieu": "MR-2", "ma": "CROI", "con": 3}])
	la("4 vào MR-1, 3 vào MR-2, 2 không nối", [(x["sl"], x["mr_item"], x["phieu"]) for x in ra],
		[(4.0, "R1", "MR-1"), (3.0, "R2", "MR-2"), (2.0, "", "")])
	ra = xuat_kho.chia_theo_yeu_cau([{"ma": "BOT", "sl": 1}], [{"ten": "R9", "ma": "BOT", "con": 5}])
	la("dòng yêu cầu điều chuyển cũ không có phieu", [(x["sl"], x["mr_item"], x["phieu"]) for x in ra], [(1.0, "R9", "")])


@ca("v838 doc_nhieu_phieu: xếp theo tên phiếu (khoá cùng thứ tự), bỏ phần tử rỗng, chặn trùng phiếu và lô rỗng")
def _():
	ds = nhan_hang.doc_nhieu_phieu(json.dumps([{"doc": {"name": "PNK-2"}, "dong": [1]}, {"doc": {}}, {"doc": {"name": "PNK-1"}, "dong": [2]}]))
	la("xếp theo tên", [(t, d) for t, _doc, d in ds], [("PNK-1", [2]), ("PNK-2", [1])])
	for vao, chu in ((json.dumps([{"doc": {"name": "P"}}, {"doc": {"name": "P"}}]), "hai lần"), ("[]", "Chưa có phiếu")):
		try:
			nhan_hang.doc_nhieu_phieu(vao)
		except Exception as e:
			dung("chặn: " + chu, chu in str(e))
		else:
			raise AssertionError("phải chặn " + chu)


_KQ = {}


def _kq():
	if not _KQ:
		r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "kho_nhan_chuyen_838.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v838 app thuần: quá hạn sau 7 ngày, gom theo nhà cung cấp (đếm món, ngày cũ nhất, số phiếu quá hạn), lọc chip ngày, ghép giỏ không đè số đã gõ")
def _():
	t = _kq()["thuan"]
	la("7 ngày chưa quá hạn, 8 ngày quá hạn, trống không quá hạn", t["qua_han"], [False, True, False])
	la("gom NCC", [[g["ncc"], g["phieu"], g["mon"], g["cu"], g["qh"]] for g in t["gom"]],
		[["N1", ["P1", "P3"], 3, "2026-11-30", 1], ["N2", ["P2"], 4, "2026-12-15", 0]])
	la("chip Tất cả, Hôm nay, Quá 7 ngày", t["loc"], [["A", "B", "C"], ["A"], ["B"]])
	la("món hay chuyển không đè số 3, theo yêu cầu thì ghi đè 7; món để 0 không gửi", t["ghep"],
		[1, 0, [["A", 7, 9], ["B", 0, None]], [{"ma": "A", "sl": 7}]])


@ca("v838 màn nhận gộp thật: đọc ba phiếu, phiếu quá hạn tắt sẵn, xác nhận một lần gửi ghi_nhieu_phieu đúng phiếu, đúng dòng, ảnh chung; bật lại thì gửi cả ba; còn một phiếu thì đi đường cũ")
def _():
	k = _kq()["nhan_gop"]
	la("đọc đủ ba phiếu", k["doc_ba_phieu"], ["PNK-GIA-A", "PNK-GIA-B", "PNK-GIA-C"])
	la("mỗi phiếu có đầu mục", k["co_dau_phieu"], [True, True, True])
	dung("phiếu quá hạn mặc định Không về lần này", k["phieu_qua_han_tat_san"])
	la("Codex #807: nhận gộp không lấy tệp phiếu đầu làm tệp chung", k["o_anh_trong"], ["", ""])
	la("Codex #807: chưa tải tệp mới thì không gửi ô tệp nào (tệp riêng của từng phiếu giữ nguyên)", k["lan0"],
		[["PNK-GIA-A", []], ["PNK-GIA-B", []]])
	la("lần 1: gửi A, B (bỏ C quá hạn), đúng dòng; ảnh vừa tải gắn mọi phiếu, ô biên bản không gửi",
		[(x["ten"], x["anh"], x["o_tep"], x["dong"]) for x in k["lan1"]],
		[("PNK-GIA-A", "/files/anh-gia.jpg", ["custom_hinh_nhan_hang_1"], [["PNK-GIA-A-R1", 10], ["PNK-GIA-A-R2", 5]]),
		 ("PNK-GIA-B", "/files/anh-gia.jpg", ["custom_hinh_nhan_hang_1"], [["PNK-GIA-B-R1", 2]])])
	la("lần 1 không gọi từng phiếu", k["lan1_khong_goi_tung_phieu"], 0)
	la("bật lại C: gửi cả ba", k["lan2"], ["PNK-GIA-A", "PNK-GIA-B", "PNK-GIA-C"])
	la("còn một phiếu có số: ghi_phieu_nhap như cũ", k["lan3"], ["PNK-GIA-B", ["PNK-GIA-B-R1"]])
	la("bản nháp giữ các phiếu đang tắt", k["ban_nhap_tat"], ["PNK-GIA-A", "PNK-GIA-C"])
	la("khoá bản nháp không phụ thuộc thứ tự mở", k["khoa_ban_nhap"], "PNK-GIA-A+PNK-GIA-B")


@ca("v838 màn một phiếu giữ nguyên: không có đầu mục phiếu, gửi ghi_phieu_nhap đúng dòng, không gọi đường gộp")
def _():
	k = _kq()["mot_phieu"]
	dung("không có đầu mục", k["khong_dau_phieu"])
	la("gửi đúng", k["goi"], ["PNK-GIA-A", [["PNK-GIA-A-R1", 10], ["PNK-GIA-A-R2", 5]]])
	la("một phiếu vẫn gửi đủ ba ô tệp như cũ", k["o_tep"], ["custom_hinh_nhan_hang_1", "custom_hinh_nhan_hang_2", "custom_scan_bien_ban"])
	la("không gọi gộp", k["khong_goi_gop"], 0)


@ca("v838 màn Lập phiếu điều chuyển thật: không còn ô select, nhớ kho, chip ngày đổi số phiếu, Điền theo yêu cầu nối phiếu, món hay chuyển không đè số, lưu bỏ món 0 và gửi phiếu nối; Bỏ nối thì không gửi")
def _():
	k = _kq()["dieu_chuyen"]
	dung("không còn ô select", k["khong_select"])
	la("gợi ý theo kho đã nhớ", [k["goi_y_dung_kho"]["kho_xuat"], k["goi_y_dung_kho"]["kho_nhan"]], ["Baker - Thành phẩm - GIA", "Kho Cửa hàng - GIA"])
	dung("nút cả hai ngày 3 phiếu: " + k["nut_dien_yc"], "(3 phiếu)" in k["nut_dien_yc"])
	dung("chip Hôm nay còn 2 phiếu: " + k["nut_dien_yc_hom_nay"], "(2 phiếu)" in k["nut_dien_yc_hom_nay"])
	la("điền gửi đúng ngày đã chọn", k["dien_yc_gui"]["ngay"], "hom_nay")
	la("nối hai phiếu yêu cầu", k["noi_phieu"], ["MR-GIA-1", "MR-GIA-2"])
	la("giỏ: CROI giữ 12, BAGU thêm số 0", k["gio"], [["CROI", 12], ["BAGU", 0]])
	la("lưu: bỏ món 0, gửi phiếu nối", (k["luu"]["yeu_cau_ch"], k["luu"]["dong"]), (["MR-GIA-1", "MR-GIA-2"], [{"ma": "CROI", "sl": 12}]))
	la("Bỏ nối thì không gửi phiếu nối", k["bo_noi_gui"], "")
	la("Codex #807: mở từ Soạn hàng (kho xuất) thì tự điền dòng của phiếu yêu cầu", k["soan_hang"], {"goi": 1, "gio": [["BOT", 15]]})


@ca("v838 Codex #807 vòng 2: đã Điền theo yêu cầu rồi rời màn, mở phiếu MỚI bằng Lập thẳng, nút + hay Soạn hàng thì bỏ nối phiếu yêu cầu cũ; chỉ vẽ lại màn thì giữ")
def _():
	p = _kq()["dieu_chuyen"]["phieu_moi"]
	la("trước khi rời đang nối hai phiếu", p["truoc"], ["MR-GIA-1", "MR-GIA-2"])
	la("Lập thẳng phiếu sang kho khác: lưu không gửi phiếu yêu cầu cũ", p["lap_thang"], {"kho_nhan": "Kho Cửa hàng 2 - GIA", "yeu_cau_ch": ""})
	la("nút + bắt đầu phiếu trống, không nối", p["nut_cong"], [[], 0])
	la("Soạn hàng: chỉ giữ phiếu yêu cầu vừa mở, không nối phiếu cũ", p["soan_hang"], [[], "MR-GIA-DC", "Kho Cửa hàng 2 - GIA"])
	la("vẽ lại màn (quay về từ chọn hàng) vẫn giữ nối", p["ve_lai_giu"], ["MR-GIA-1", "MR-GIA-2"])


@ca("v838 Codex #840 P2 (loại 1): đường ghi sổ khoá độc quyền đầu phiếu rồi dòng phiếu yêu cầu, sau đó mới đọc phần đã giao bằng phép đọc có khoá; đường xem không khoá")
def _():
	from vagabond.khung.kiem_thu.nen import Doi
	nhat = []

	def sql(q, v=None, as_dict=False):
		q = " ".join(q.split())
		nhat.append(q)
		if "from `tabMaterial Request` where" in q:
			return [Doi(name="MR-GIA-1", docstatus=1, material_request_type="Manufacture", status="Pending",
				set_warehouse="Kho Nhận - GIA", schedule_date="2026-12-17")]
		if "tabMaterial Request Item" in q:
			return [Doi(ten="R1", phieu="MR-GIA-1", ma="CROI", sl=10)]
		if "tabStock Entry Detail" in q:
			return [Doi(ten="R1", sl=4)]
		return []

	def get_all(dt, **kw):
		nhat.append("get_all " + dt)
		return [Doi(name="MR-GIA-1", docstatus=1, material_request_type="Manufacture", status="Pending",
			set_warehouse="Kho Nhận - GIA", schedule_date="2026-12-17")]

	cu_sql, cu_ga = cn.frappe.db.sql, cn.frappe.get_all
	cn.frappe.db.sql, cn.frappe.get_all = sql, get_all
	try:
		kq = cn.dong_con_yeu_cau_ch(["MR-GIA-1"], "Kho Nhận - GIA", khoa=True)
		ghi = list(nhat)
		del nhat[:]
		cn.dong_con_yeu_cau_ch(["MR-GIA-1"], "Kho Nhận - GIA")
		xem = list(nhat)
	finally:
		cn.frappe.db.sql, cn.frappe.get_all = cu_sql, cu_ga
	la("còn chờ 10 - 4 = 6", [(d["ten"], d["con"]) for d in kq], [("R1", 6.0)])
	dung("ghi sổ: không đọc đầu phiếu bằng get_all (ảnh chụp cũ)", not [q for q in ghi if q.startswith("get_all")])
	dau = [q for q in ghi if "from `tabMaterial Request` where" in q]
	dong = [q for q in ghi if "tabMaterial Request Item" in q]
	giao = [q for q in ghi if "tabStock Entry Detail" in q]
	dung("ghi sổ: đầu phiếu khoá độc quyền ngay lần đọc đầu (không khoá chia sẻ rồi nâng, tránh deadlock)",
		len(dau) == 1 and dau[0].endswith("for update") and ghi.index(dau[0]) == 0)
	dung("ghi sổ: dòng phiếu yêu cầu for update", len(dong) == 1 and dong[0].endswith("for update"))
	dung("ghi sổ: phần đã giao đọc có khoá, SAU khoá dòng", len(giao) == 1 and giao[0].endswith("lock in share mode")
		and ghi.index(giao[0]) > ghi.index(dong[0]))
	dung("đường xem: không khoá gì", not [q for q in xem if "for update" in q or "lock in share mode" in q])
