"""Ca kiểm v728: duyệt một nút trên màn Sao kê chưa có chứng từ (anh Việt duyệt 07/12/2026).

Chị Dung hỏi tiền quẹt thẻ Shinhan về, tiền OnePay tạm ứng và tiền cọc khách doanh nghiệp làm chứng
từ ở đâu. Trước bản này dòng "Shinhan thanh toan cho MID ..." rơi vào Chưa rõ nguồn; nhóm Đối tác
không có nút nào. Ca ở đây chốt phép thuần: nhận đối tác, bút toán máy soạn, dòng của màn, đếm
khoản máy soạn theo bộ lọc, gợi ý phiếu thanh toán hợp đồng; và chạy màn thật trong DOM giả.
Ghi sổ thật, gắn sao kê và phiếu nạp trả trước kiểm ở tầng bench (kiem_that/thu_sao_ke_duyet_728).
Dữ liệu trong ca là dữ liệu giả cùng dạng dòng sao kê thật.
"""

import subprocess
from pathlib import Path

from vagabond import tien_chua_chung_tu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
MB, SH, CHO = "11211 - MB - TV", "11212 - Shinhan - TV", "1131 - Chờ tiền về - TV"
NHAN = {"MB-MAU": ("MB · 0000", MB), "SH-MAU": ("Shinhan · 0001", SH), "LA-MAU": ("Tài khoản lạ", "")}
CHO_TK = {"onepay": (CHO, "Chờ tiền về OnePay · 1131", "OnePay"), "shinhan": (CHO, "Chờ tiền về Thẻ Shinhan POS · 1131", "Thẻ - ShinhanBank")}

SHINHAN_MID = "Shinhan thanh toan cho MID 00000000001 ngay 02/11/2026"
ONEPAY = "PVS0000001 OnePay tam ung VAGABOND VIETQR 0h 20 11 26 den 23h59 22 11 26- Ma GD ACSP/ 00000001"
COC = "TT KT00000 N .INV.PAYMENT FOR 50 PERCENT DEPOSIT KIEM THU CAKES 2026"


@ca("v728: tiền máy quẹt thẻ Shinhan về (Shinhan thanh toan cho MID) thuộc nhóm Tiền đối tác về, không còn rơi vào Chưa rõ nguồn; chuyển nội bộ từ Shinhan vẫn là nội bộ")
def _nhom_shinhan():
	la("Shinhan MID", T.nhom_cua(SHINHAN_MID, T.NHOM_VAO), "doi_tac")
	la("chuyển nội bộ từ Shinhan", T.nhom_cua("VAGABOND CHUYEN TIEN NOI BO TU SHINHAN QUA MB KT00001", T.NHOM_VAO), "noi_bo")
	la("cọc khách vẫn chưa rõ nguồn", T.nhom_cua(COC, T.NHOM_VAO), "khac")
	dung("việc cần làm nói nút Duyệt và ghi sổ", "Duyệt và ghi sổ" in [v for k, _t, v, _m in T.NHOM_VAO if k == "doi_tac"][0])


@ca("v728: đối tác của dòng tiền vào theo nội dung sao kê, khoá trùng phí đối tác (can_tru_phi.DOI_TAC); dòng ngoài nhóm đối tác không có đối tác (v764: beFood có đối tác)")
def _doi_tac():
	from vagabond import can_tru_phi as P

	mau = [(SHINHAN_MID, "shinhan"), (ONEPAY, "onepay"), ("Payoo TT TD ngay 13 11 15 11 2026 VAGABOND TONG", "payoo"),
		("Grab TT 100000001 2000000000000001 The Vagabond Patisserie Cafe", "grab"),
		("SHOPEEPAY CHUYEN TIEN 1000000000000000001 ShopeeFood thanh toan tu don", "shopee"),
		("kt00000001+GSM TT tien rut vi MC 051126", "greensm"), ("XANH SM NGON THANH TOAN KY MAU", "greensm"),
		("1000001 beFood thanh toan ky 05112026 06112026", "befood"), (COC, None),
		("VAGABOND CHUYEN TIEN NOI BO TU SHINHAN QUA MB KT00001", None),
		("VAGABOND CHUYEN TIEN NOI BO TIEN ONEPAY VE MB KT00002", None)]
	la("đối tác từng dòng", [T.doi_tac_cua(m) for m, _k in mau], [k for _m, k in mau])
	dung("mọi khoá đều có trong bảng đối tác của phí", all(k in P.DOI_TAC for k, _m in T.DOI_TAC_SAO_KE))
	la("dòng Xanh SM nằm nhóm đối tác (trước đây rơi Chưa rõ)", T.nhom_cua("XANH SM NGON THANH TOAN KY MAU", T.NHOM_VAO), "doi_tac")


@ca("v728: bút toán máy soạn: Nợ ngân hàng, Có tài khoản chờ tiền về, đúng số tiền làm tròn đồng; thiếu tài khoản, số không dương, hai tài khoản trùng thì không soạn")
def _but_toan():
	la("hai dòng cân", T.but_toan_doi_tac(MB, CHO, 31250000.4), [{"tk": MB, "no": 31250000, "co": 0}, {"tk": CHO, "no": 0, "co": 31250000}])
	la("thiếu tài khoản chờ", T.but_toan_doi_tac(MB, None, 1000), [])
	la("thiếu tài khoản ngân hàng", T.but_toan_doi_tac("", CHO, 1000), [])
	la("số tiền 0", T.but_toan_doi_tac(MB, CHO, 0), [])
	la("số âm", T.but_toan_doi_tac(MB, CHO, -5), [])
	la("hai tài khoản trùng", T.but_toan_doi_tac(MB, MB, 1000), [])


@ca("v728: dòng của màn: đối tác đã khai tài khoản thì Máy soạn sẵn kèm hai dòng có nhãn; chưa khai thì có đối tác mà không soạn; tiền ra, tài khoản chưa nối sổ cái thì không soạn")
def _dong_man():
	g = {"ten": "SK-1", "tk": "SH-MAU", "mo_ta": SHINHAN_MID, "ngay": "2026-11-02", "con": 45000000.0}
	r = T.dong_man(g, "vao", 45000000.0, NHAN, CHO_TK)
	la("Shinhan MID: nhóm, đối tác, máy soạn", (r["nhom"], r["doi_tac"], r["hinh_thuc"], r["may_soan"], r["but_toan_duoc"]),
		("doi_tac", "shinhan", "Thẻ - ShinhanBank", 1, 0))
	la("hai dòng: Nợ Shinhan, Có chờ tiền về, có nhãn", [(x["tk"], x["no"], x["co"], x["nhan"]) for x in r["soan"]],
		[(SH, 45000000, 0, "Shinhan · 0001"), (CHO, 0, 45000000, "Chờ tiền về Thẻ Shinhan POS · 1131")])
	r = T.dong_man(dict(g, mo_ta="Grab TT 100000001 MAU", tk="MB-MAU"), "vao", 9000000, NHAN, CHO_TK)
	la("Grab chưa khai tài khoản chờ", (r["doi_tac"], r["hinh_thuc"], r["may_soan"], r["soan"]), ("grab", "", 0, []))
	r = T.dong_man(dict(g, tk="LA-MAU"), "vao", 45000000, NHAN, CHO_TK)
	la("tài khoản ngân hàng chưa nối sổ cái", (r["doi_tac"], r["may_soan"]), ("shinhan", 0))
	r = T.dong_man(dict(g, mo_ta="VGB TT QC SHOPEE"), "ra", 3000000, NHAN, CHO_TK)
	la("tiền ra không có đối tác", (r["doi_tac"], r["may_soan"]), ("", 0))
	r = T.dong_man(dict(g, mo_ta=COC, tk="MB-MAU"), "vao", 29000000, NHAN, CHO_TK)
	la("cọc khách: chưa rõ, lập bút toán được, không máy soạn", (r["nhom"], r["but_toan_duoc"], r["may_soan"]), ("khac", 1, 0))
	r = T.dong_man(g, "vao", 45000000.0, NHAN)
	la("không truyền tài khoản chờ (tin 08:00 cũ): không soạn", r["may_soan"], 0)


@ca("v728: đếm khoản máy soạn theo ĐÚNG bộ lọc đang xem (nút Duyệt N khoản): lọc nhóm khác, lọc ngày, ô tìm đều đổi số")
def _dem_may_soan():
	ds = [T.dong_man({"ten": "SK-%d" % i, "tk": "MB-MAU", "mo_ta": m, "ngay": n, "con": t}, "vao", t, NHAN, CHO_TK)
		for i, (m, n, t) in enumerate([(ONEPAY, "2026-11-23", 30000000.0), (SHINHAN_MID, "2026-12-05", 45000000.0),
			("Grab TT 100000001 MAU", "2026-12-05", 9000000.0), (COC, "2026-12-04", 29000000.0)])]
	la("tất cả", T.loc_man(ds, hom_nay="2026-12-07")["may_soan"], {"so": 2, "tien": 75000000.0})
	la("lọc Chưa rõ", T.loc_man(ds, nhom="khac", hom_nay="2026-12-07")["may_soan"], {"so": 0, "tien": 0})
	la("lọc 7 ngày", T.loc_man(ds, so_ngay=7, hom_nay="2026-12-07")["may_soan"], {"so": 1, "tien": 45000000.0})
	la("ô tìm mã đợt OnePay", T.loc_man(ds, tu_khoa="PVS0000001", hom_nay="2026-12-07")["may_soan"], {"so": 1, "tien": 30000000.0})


@ca("v728: gợi ý phiếu thanh toán hợp đồng cho tiền cọc: mã hợp đồng trong nội dung đứng trước, rồi đúng số còn phải thu; khác cả hai thì không gợi ý; mã quá ngắn không tính")
def _goi_y_phieu():
	phieu = [{"name": "PTHD-1", "ma_sach": "HD26120001", "con": 10000000.0}, {"name": "PTHD-2", "ma_sach": "HD26120002", "con": 29000000.0},
		{"name": "PTHD-3", "ma_sach": "HD26120003", "con": 5000000.0}, {"name": "PTHD-4", "ma_sach": "HD1", "con": 1.0}]
	ra = T.goi_y_phieu_hd(phieu, 29000000.4, "TT COC HD-2612-0001 KIEM THU HD1")
	la("thứ tự và lý do", [(p["name"], p["co_ma"], p["dung_tien"]) for p in ra], [("PTHD-1", 1, 0), ("PTHD-2", 0, 1)])
	la("không khớp gì", T.goi_y_phieu_hd(phieu, 123, "KHONG MA"), [])


@ca("v728: danh sách gửi lên cửa duyệt cả loạt: bỏ trùng, bỏ rỗng, sắp theo tên để hai lượt song song khoá cùng thứ tự; chuỗi hỏng thành rỗng")
def _doc_ds():
	from vagabond import sao_ke_duyet as D

	la("bỏ trùng, sắp", D.doc_ds('["SK-3", "SK-1", "SK-3", "", " SK-2 "]'), ["SK-1", "SK-2", "SK-3"])
	la("chuỗi hỏng", D.doc_ds("{khong phai json"), [])
	la("danh sách thật", D.doc_ds(["B", "A"]), ["A", "B"])


@ca("v728 màn Sao kê chưa có chứng từ: Máy soạn sẵn, Duyệt và ghi sổ, duyệt cả loạt, tiền khách trả trước chạy thật trong DOM giả (hanh_vi/sao_ke_duyet_728.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/sao_ke_duyet_728.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	dung("ca hành vi đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0 and "0 ca hong" in r.stdout)


@ca("v728 Codex #670: màn Tiền khách trả trước có bản nháp tự lưu: mở lại còn khách, phiếu hợp đồng; ảnh không lưu; ghi sổ xong xoá nháp (hanh_vi/sao_ke_tra_truoc_ban_nhap_728.js)")
def _ban_nhap():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/sao_ke_tra_truoc_ban_nhap_728.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	dung("ca bản nháp đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0 and "PASS 728" in r.stdout)


@ca("v729 (chị Dung): tài khoản phải thu thì dòng chọn khách hàng, phải trả thì nhà cung cấp, tài khoản khác không chọn (but_toan.loai_ben)")
def _loai_ben():
	from vagabond import but_toan as BT

	la("ba loại", [BT.loai_ben(k) for k in ("Receivable", "Payable", "Bank", "", None)], ["Customer", "Supplier", "", "", ""])


@ca("v729 Codex #670 vòng 3: huỷ phiếu nạp trừ lại phiếu thanh toán hợp đồng: Đã thu về Chờ thu, thu một phần còn phần cũ, không xuống dưới 0, phiếu đã huỷ giữ Đã huỷ (sao_ke_duyet.da_thu_sau_huy)")
def _huy_phieu_nap():
	from vagabond import sao_ke_duyet as SKD

	f = lambda *a: SKD.da_thu_sau_huy(*a, "Cho thu", "Da thu")
	la("đã thu đủ rồi huỷ", f(25000000, 25000000, 25000000, "Da thu"), (0.0, "Cho thu"))
	la("hai lần thu, huỷ một", f(25000000, 10000000, 25000000, "Da thu"), (15000000.0, "Cho thu"))
	la("huỷ lớn hơn số đã thu", f(5000000, 10000000, 25000000, "Cho thu"), (0.0, "Cho thu"))
	la("còn đủ sau huỷ (thu dư trước đó)", f(30000000, 5000000, 25000000, "Da thu"), (25000000.0, "Da thu"))
	la("phiếu đã huỷ giữ nguyên trạng thái", f(25000000, 25000000, 25000000, "Huy"), (0.0, "Huy"))
	la("phiếu 0 đồng không thành Đã thu", f(0, 0, 0, "Cho thu"), (0.0, "Cho thu"))
