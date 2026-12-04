"""Ca kiểm v718: gắn sao kê cho bút toán tay và màn Sao kê chưa có chứng từ (anh Việt 04/12/2026).

Tin 08:00 nhắc mãi một khoản chuyển tiền giữa hai tài khoản dù kế toán đã lập và ghi sổ bút
toán: bút toán không nối được vào dòng sao kê. Ca ở đây chốt phép thuần (phía ngân hàng, trạng
thái, gợi ý duy nhất, kiểm lượt gắn, lọc và đếm của màn) và chạy màn thật trong DOM giả.
Ghi sổ thật và phân bổ của lõi ERPNext kiểm ở tầng bench (kiem_that/thu_sao_ke_but_toan_718).
Dữ liệu trong ca là dữ liệu giả.
"""

import re
import subprocess
import unittest.mock as um
from datetime import date
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import but_toan as bt
from vagabond import but_toan_sao_ke as B
from vagabond import tien_chua_chung_tu as T

GOC = Path(__file__).resolve().parents[3]
MB, SH, QUY = "11211 - MB - TV", "11212 - Shinhan - TV", "1111 - Tiền mặt - TV"
TK = {MB: {"bank_account": ["MB-MAU"], "nhan": "MB · 0000", "dong_bo": 1},
	SH: {"bank_account": [], "nhan": "Shinhan · 0001", "dong_bo": 0}}


@ca("v718 phía ngân hàng: chuyển tiền giữa hai tài khoản ra hai phía đúng chiều; dòng không phải ngân hàng bỏ qua; nhiều dòng cùng tài khoản gộp; Nợ bằng Có thì không còn phía")
def _phia():
	p = B.phia_ngan_hang([{"tk": MB, "no": 200000000, "co": 0}, {"tk": SH, "no": 0, "co": 200000000}], TK)
	la("hai phía", [(x["tk"], x["chieu"], x["tien"], x["dong_bo"]) for x in p],
		[(MB, "vao", 200000000.0, 1), (SH, "ra", 200000000.0, 0)])
	p = B.phia_ngan_hang([{"tk": QUY, "no": 5000000, "co": 0}, {"tk": MB, "no": 0, "co": 5000000}], TK)
	la("rút tiền về quỹ: chỉ phía MB, tiền ra", [(x["tk"], x["chieu"]) for x in p], [(MB, "ra")])
	p = B.phia_ngan_hang([{"tk": MB, "no": 0, "co": 300000}, {"tk": MB, "no": 0, "co": 700000}, {"tk": "6428", "no": 1000000, "co": 0}], TK)
	la("hai dòng cùng tài khoản gộp một phía", [(x["chieu"], x["tien"]) for x in p], [("ra", 1000000.0)])
	p = B.phia_ngan_hang([{"tk": MB, "no": 500000, "co": 0}, {"tk": MB, "no": 0, "co": 200000}], TK)
	la("vừa Nợ vừa Có cùng tài khoản: cộng trị tuyệt đối như lõi, chiều hỗn hợp", [(x["chieu"], x["tien"]) for x in p], [("hon_hop", 700000.0)])
	dung("phía hỗn hợp không gắn ở app", "Đối chiếu ngân hàng trên Desk" in B.kiem_chon(B.gop_da_gan(p, [])[0], [{"name": "BT-1", "phan_bo": 700000}], {"BT-1": _tt()}))
	la("dòng toàn số 0 thì không có phía", B.phia_ngan_hang([{"tk": MB, "no": 0, "co": 0}], TK), [])
	la("không có tài khoản ngân hàng", B.phia_ngan_hang([{"tk": "642", "no": 1, "co": 0}], TK), [])
	la("không đụng bảng tài khoản gốc", TK[MB]["bank_account"], ["MB-MAU"])


@ca("v718 trạng thái gắn: chưa, một phần, đủ; tài khoản không đồng bộ và bút toán trước mốc 01/11 thì không cần gắn; tóm tắt cho danh sách")
def _trang_thai():
	la("chưa", B.trang_thai(200000000, 0, 1), "chua")
	la("một phần", B.trang_thai(200000000, 150000000, 1), "mot_phan")
	la("đủ", B.trang_thai(200000000, 200000000, 1), "du")
	la("lệch dưới nửa đồng coi là đủ", B.trang_thai(200000000, 199999999.6, 1), "du")
	la("không đồng bộ", B.trang_thai(200000000, 0, 0), "khong_dong_bo")
	la("trước mốc", B.trang_thai(200000000, 0, 1, False), "khong_dong_bo")
	phia = B.phia_ngan_hang([{"tk": MB, "no": 200000000, "co": 0}, {"tk": SH, "no": 0, "co": 200000000}], TK)
	g = B.gop_da_gan(phia, [{"tk": MB, "tien": 150000000, "name": "BT-1"}, {"tk": "khác", "tien": 9, "name": "BT-9"}])
	la("phần đã gắn chỉ cộng đúng tài khoản", [(x["da_gan"], x["con"], x["trang_thai"], len(x["gan"])) for x in g],
		[(150000000.0, 50000000.0, "mot_phan", 1), (0.0, 200000000.0, "khong_dong_bo", 0)])
	la("tóm tắt: gắn một phần vẫn là chưa", B.tom_tat(g), "chua")
	la("tóm tắt: phía cần gắn đã đủ", B.tom_tat(B.gop_da_gan(phia, [{"tk": MB, "tien": 200000000}])), "du")
	la("tóm tắt: không phía nào cần gắn thì rỗng", B.tom_tat(B.gop_da_gan(phia[1:], [])), "")
	la("đếm chip", B.dem_tom_tat({"A": "chua", "B": "du", "C": "chua", "D": ""}), {"chua": 2, "du": 1})
	la("nhãn có đủ bốn trạng thái, có dấu", sorted(B.NHAN_TRANG_THAI.values()),
		["Chưa gắn sao kê", "Gắn một phần", "Không cần gắn", "Đã gắn sao kê"])


@ca("v718 gợi ý: chỉ khi ĐÚNG MỘT dòng đúng số tiền, lệch tối đa 3 ngày, chưa ai giữ; hai dòng cùng đạt thì không gợi ý (hệ thống không đoán theo số tiền)")
def _goi_y():
	uv = [{"name": "BT-1", "con_lai": 200000000, "ngay": "2026-11-10", "chu": ""},
		{"name": "BT-2", "con_lai": 200000000, "ngay": "2026-11-20", "chu": ""},
		{"name": "BT-3", "con_lai": 199000000, "ngay": "2026-11-10", "chu": ""},
		{"name": "BT-4", "con_lai": 200000000, "ngay": "2026-11-11", "chu": "hồ sơ thanh toán APP-MAU"}]
	la("một dòng đạt", (B.goi_y_duy_nhat(uv, 200000000, "2026-11-10") or {}).get("name"), "BT-1")
	la("mốc 3 ngày: 13/11 còn, 14/11 hết", [bool(B.goi_y_duy_nhat(uv[:1], 200000000, d)) for d in ("2026-11-13", "2026-11-14", "2026-11-07", "2026-11-06")],
		[True, False, True, False])
	la("hai dòng cùng đạt: không gợi ý", B.goi_y_duy_nhat(uv + [dict(uv[0], name="BT-5", ngay="2026-11-12")], 200000000, "2026-11-10"), None)
	la("dòng đã có chủ không tính", B.goi_y_duy_nhat(uv[3:], 200000000, "2026-11-10"), None)
	la("dòng còn dùng được ít hơn không tính", B.goi_y_duy_nhat(uv[2:3], 200000000, "2026-11-10"), None)
	la("qua tháng: 30/11 và 02/12 lệch 2 ngày", bool(B.goi_y_duy_nhat([dict(uv[0], ngay="2026-12-02")], 200000000, "2026-11-30")), True)
	la("ngày bút toán hỏng thì không gợi ý", B.goi_y_duy_nhat(uv, 200000000, ""), None)


def _tt(**k):
	g = {"con_lai": 200000000, "bank_account": "MB-MAU", "chieu": "vao", "xac_nhan": 1, "vnd": 1, "chu": "", "da_gan": 0}
	g.update(k)
	return g


@ca("v718 kiểm lượt gắn (đọc sau khoá): tổng phải ĐÚNG phần còn chưa gắn; chặn dòng khác tài khoản, ngược chiều, đã có chủ, đã gắn, vượt phần còn dùng được, chọn trùng")
def _kiem_chon():
	p = B.gop_da_gan(B.phia_ngan_hang([{"tk": MB, "no": 200000000, "co": 0}], TK), [])[0]
	mot = [{"name": "BT-1", "phan_bo": 200000000}]
	la("một dòng đủ", B.kiem_chon(p, mot, {"BT-1": _tt()}), "")
	hai = [{"name": "BT-1", "phan_bo": 150000000}, {"name": "BT-2", "phan_bo": 50000000}]
	la("ngân hàng tách hai lệnh đủ tiền", B.kiem_chon(p, hai, {"BT-1": _tt(con_lai=150000000), "BT-2": _tt(con_lai=50000000)}), "")
	la("dòng lớn hơn, chỉ lấy phần cần", B.kiem_chon(p, mot, {"BT-1": _tt(con_lai=350000000)}), "")
	dung("thiếu tiền", "cần gắn đúng 200.000.000 đ" in B.kiem_chon(p, hai[:1], {"BT-1": _tt()}))
	dung("thừa tiền", "cộng 250.000.000 đ" in B.kiem_chon(p, [mot[0], hai[1]], {"BT-1": _tt(), "BT-2": _tt()}))
	dung("khác tài khoản", "tài khoản khác" in B.kiem_chon(p, mot, {"BT-1": _tt(bank_account="MB-QUY")}))
	dung("ngược chiều", "là tiền ra" in B.kiem_chon(p, mot, {"BT-1": _tt(chieu="ra")}))
	dung("đã có chủ nói tên chủ", "hồ sơ thanh toán APP-MAU" in B.kiem_chon(p, mot, {"BT-1": _tt(chu="hồ sơ thanh toán APP-MAU")}))
	dung("đã gắn vào chính bút toán này", "đã gắn vào bút toán này" in B.kiem_chon(p, mot, {"BT-1": _tt(da_gan=1)}))
	dung("vượt phần còn dùng được", "chỉ còn dùng được 120.000.000 đ" in B.kiem_chon(p, mot, {"BT-1": _tt(con_lai=120000000)}))
	dung("chưa xác nhận", "chưa xác nhận" in B.kiem_chon(p, mot, {"BT-1": _tt(xac_nhan=0)}))
	dung("ngoại tệ", "không phải tiền đồng" in B.kiem_chon(p, mot, {"BT-1": _tt(vnd=0)}))
	dung("không còn dòng", "Không còn dòng sao kê" in B.kiem_chon(p, mot, {}))
	dung("chọn trùng", "hai lần" in B.kiem_chon(p, mot + mot, {"BT-1": _tt()}))
	dung("không chọn gì", "ít nhất một dòng" in B.kiem_chon(p, [], {}))
	dung("phần bằng 0", "không hợp lệ" in B.kiem_chon(p, [{"name": "BT-1", "phan_bo": 0}], {"BT-1": _tt()}))
	du = B.gop_da_gan(B.phia_ngan_hang([{"tk": MB, "no": 200000000, "co": 0}], TK), [{"tk": MB, "tien": 200000000}])[0]
	dung("phía đã đủ", "đã gắn đủ" in B.kiem_chon(du, mot, {"BT-1": _tt()}))
	kdb = B.gop_da_gan(B.phia_ngan_hang([{"tk": SH, "no": 0, "co": 200000000}], TK), [])[0]
	dung("tài khoản không đồng bộ", "chưa đồng bộ sao kê" in B.kiem_chon(kdb, mot, {"BT-1": _tt()}))
	dung("bút toán không có phía này", "không có dòng tài khoản ngân hàng" in B.kiem_chon(None, mot, {"BT-1": _tt()}))
	mp = B.gop_da_gan(B.phia_ngan_hang([{"tk": MB, "no": 200000000, "co": 0}], TK), [{"tk": MB, "tien": 150000000}])[0]
	la("gắn một phần rồi: chỉ cần phần còn lại", B.kiem_chon(mp, [{"name": "BT-2", "phan_bo": 50000000}], {"BT-2": _tt(con_lai=50000000)}), "")


def _g(ten, tien, ngay, mo_ta, tk="MB-MAU"):
	return {"ten": ten, "tien": tien, "con": tien, "ngay": ngay, "mo_ta": mo_ta, "tk": tk}


NHAN = {"MB-MAU": ("MB · 0000", MB)}


@ca("v718 màn Sao kê chưa có chứng từ: mỗi dòng mang nhóm việc của tin 08:00 (một nguồn); chỉ nhóm chuyển nội bộ, thẻ, thuế, chưa rõ mới mời lập bút toán")
def _dong_man():
	d = T.dong_man(_g("BT-1", 200000000, "2026-11-10", "CHUYEN TIEN  NOI BO\nMAU"), "vao", 200000000, NHAN)
	la("dòng chuyển nội bộ", (d["nhom"], d["ten_nhom"], d["viec"], d["but_toan_duoc"], d["tk"], d["nhan_ngan_hang"], d["mo_ta"]),
		("noi_bo", "Chuyển nội bộ giữa tài khoản công ty", "Kế toán lập bút toán chuyển tiền ở Bút toán rồi bấm Gắn sao kê.", 1, MB, "MB · 0000", "CHUYEN TIEN NOI BO MAU"))
	la("tên nhóm và việc trùng tin", T.soan_vao([{"tien": 1, "ngay": "2026-11-10", "mo_ta": "NOI BO"}])[1][1],
		"%s: 1 khoản, 1 đ. %s" % (d["ten_nhom"], d["viec"]))
	theo = lambda mo, chieu: T.dong_man(_g("X", 1000, "2026-11-10", mo), chieu, 1000, NHAN)
	la("nhóm nào lập bút toán", [(theo(m, c)["nhom"], theo(m, c)["but_toan_duoc"]) for m, c in (
		("GRAB KIEM THU", "vao"), ("S1O2T KIEM THU", "vao"), ("KHOAN LA", "vao"),
		("RETAIL VISA FACEBK KIEM THU", "ra"), ("RETAIL VISA OPENAI KIEM THU", "ra"), ("NOP THUE KIEM THU", "ra"), ("TT HD NCC KIEM THU", "ra"), ("KHOAN LA", "ra"))],
		[("doi_tac", 0), ("pancake", 0), ("khac", 1), ("meta_the", 0), ("the", 1), ("thue", 1), ("ncc", 0), ("khac", 1)])
	la("tài khoản chưa khai sổ cái thì không mời lập bút toán", T.dong_man(_g("X", 1, "2026-11-10", "KHOAN LA", "TK-LA"), "vao", 1, NHAN)["but_toan_duoc"], 0)
	dung("việc của nhóm chưa rõ là một câu trọn, không còn dấu hai chấm treo", T.dong_man(_g("X", 1, "2026-11-10", "KHOAN LA"), "ra", 1, NHAN)["viec"] == "Kế toán xác định từng khoản.")
	dung("tin 08:00 nhóm chưa rõ chỉ cách gắn khi đã lập bút toán", "bấm Gắn sao kê" in T.KHAC_VAO[2] and "bấm Gắn sao kê" in T.KHAC_RA[2])
	dung("tin trừ thẻ chỉ cách gắn", "bấm Gắn sao kê" in dict((k, v) for k, _t, v, _m in T.NHOM_RA)["the"])


@ca("v718 lọc và đếm của màn: đếm chip chiều không theo chip chiều, đếm chip nhóm theo chiều đang chọn; khoảng ngày 7 và 30; tìm theo nội dung và số tiền; hơn 20 dòng không rơi dòng")
def _loc_man():
	ds = [T.dong_man(_g("V1", 200000000, "2026-11-10", "NOI BO MAU"), "vao", 200000000, NHAN),
		T.dong_man(_g("V2", 5995000, "2026-12-01", "S1O2T MAU"), "vao", 5995000, NHAN),
		T.dong_man(_g("R1", 9243102, "2026-11-28", "RETAIL VISA OPENAI MAU"), "ra", 9243102, NHAN),
		T.dong_man(_g("R2", 1000000, "2026-12-03", "KHOAN LA MAU"), "ra", 1000000, NHAN)]
	k = T.loc_man(ds, hom_nay="2026-12-04")
	la("không lọc", (k["so_dong"], k["dem_chieu"], [r["name"] for r in k["rows"]], k["tong"]),
		(4, {"": 4, "vao": 2, "ra": 2}, ["V1", "R1", "V2", "R2"], {"vao": 205995000.0, "ra": 10243102.0}))
	la("nhóm chưa rõ đứng cuối hàng chip", [x["ma"] for x in k["dem_nhom"]][-1], "khac")
	k = T.loc_man(ds, chieu="ra", hom_nay="2026-12-04")
	la("lọc tiền ra: chip chiều giữ số, chip nhóm theo chiều", (k["dem_chieu"], sorted(x["ma"] for x in k["dem_nhom"]), [r["name"] for r in k["rows"]]),
		({"": 4, "vao": 2, "ra": 2}, ["khac", "the"], ["R1", "R2"]))
	k = T.loc_man(ds, chieu="ra", nhom="the", hom_nay="2026-12-04")
	la("lọc nhóm: chip nhóm giữ số", ([x["so"] for x in k["dem_nhom"]], [r["name"] for r in k["rows"]], k["tong"]), ([1, 1], ["R1"], {"vao": 0, "ra": 9243102.0}))
	la("7 ngày tính cả ngày mốc 27/11 thì loại 10/11", sorted(r["name"] for r in T.loc_man(ds, so_ngay=7, hom_nay="2026-12-04")["rows"]), ["R1", "R2", "V2"])
	la("30 ngày lấy cả 10/11", T.loc_man(ds, so_ngay=30, hom_nay="2026-12-04")["so_dong"], 4)
	la("khoảng ngày lạ về từ mốc", T.loc_man(ds, so_ngay=999, hom_nay="2026-12-04")["so_ngay"], 0)
	la("tìm nội dung không phân biệt hoa thường", [r["name"] for r in T.loc_man(ds, tu_khoa="openai")["rows"]], ["R1"])
	la("tìm số tiền có dấu chấm", [r["name"] for r in T.loc_man(ds, tu_khoa="5.995.000")["rows"]], ["V2"])
	la("tìm tên nhóm", [r["name"] for r in T.loc_man(ds, tu_khoa="chuyển nội bộ")["rows"]], ["V1"])
	nhieu = [T.dong_man(_g("N%02d" % i, 1000 + i, "2026-11-15", "KHOAN LA %d" % i), "vao", 1000 + i, NHAN) for i in range(45)]
	k = T.loc_man(nhieu)
	la("45 dòng: đủ 45, lớn trước", (k["so_dong"], len(k["rows"]), k["rows"][0]["name"], k["dem_chieu"]["vao"]), (45, 45, "N44", 45))


@ca("v718 bút toán: khoảng ngày chỉ nhận mốc có chip; có mẫu Chuyển tiền giữa hai tài khoản ngân hàng; hai tin 08:00 và màn dùng chung phép đọc sao_ke_cho, trỏ về màn mới")
def _mot_nguon():
	la("mốc ngày", [bt.so_ngay_hop_le(v) for v in (30, "90", 180, 45, None, "x", 0)], [30, 90, 180, 60, 60, 60, 60])
	m = bt.MAU_THEO_KEY["chuyen_ngan_hang"]
	la("mẫu chuyển tiền: người chọn tài khoản, không gắn cứng số hiệu", (m["ten"], m["chon_ngan_hang"], m["dong"]),
		("Chuyển tiền giữa hai tài khoản ngân hàng", 1, []))
	vao = (GOC / "vagabond" / "tin_ban_hang.py").read_text()
	ra = (GOC / "vagabond" / "tin_tai_chinh.py").read_text()
	i, j = vao.index("def nhac_tien_chua_gan"), ra.index("def nhac_tien_ra")
	than_vao, than_ra = vao[i:i + 1400], ra[j:j + 1100]
	dung("tin tiền vào đọc qua sao_ke_cho, không còn tự hỏi bảng sao kê", "sao_ke_cho.tien_vao(GIO_CHUA_GAN)" in than_vao and "tabBank Transaction" not in than_vao)
	dung("tin tiền ra đọc qua sao_ke_cho, không còn tự hỏi bảng sao kê", "sao_ke_cho.tien_ra(GIO_CHUA_GAN)" in than_ra and "tabBank Transaction" not in than_ra)
	dung("hai tin trỏ về màn Sao kê chưa có chứng từ", '"/sao-ke-chua-co-chung-tu"' in than_vao and '"/sao-ke-chua-co-chung-tu"' in than_ra)
	js = (GOC / "vagabond" / "public" / "js" / "bep" / "02-trang-chu.js").read_text()
	dung("đường dẫn trong tin có trong bảng đường của app", "'sao-ke-chua-co-chung-tu': 'SKCHO'" in js and "if (k === 'SKCHO') return go(scrSaoKeCho);" in js)
	sk = (GOC / "vagabond" / "sao_ke_cho.py").read_text()
	dung("màn đọc đúng hai hàm của tin, chỉ khác số giờ", "tien_vao(0, tk)" in sk and "tien_ra(0, tk)" in sk)
	b = (GOC / "vagabond" / "but_toan_sao_ke.py").read_text()
	g = b[b.index("def gan("):b.index("def bo_gan(")]
	dung("gắn: khoá dòng sao kê rồi khoá bút toán, rồi mới đọc và kiểm", g.index("_khoa_bt(") < g.index("for_update=True") < g.index("_phia_cua(d, tk)") < g.index("kiem_chon("))
	dung("gắn: phần còn dùng được đọc trong khoá", "bs.con_lai(g, d, khoa=True)" in g)
	dung("gắn và bỏ gắn chỉ nhận POST", b.count('@frappe.whitelist(methods=["POST"])') == 2)
	# Codex #654: tài khoản ngân hàng công ty đọc ở MỘT hàm, để ca bench thay được bằng tài khoản của ca.
	btp = (GOC / "vagabond" / "but_toan.py").read_text()
	la("ba tệp của bản này: chỉ sao_ke_cho.bank_account_cong_ty tự đọc bảng Bank Account theo tài khoản công ty",
		[t.count('"is_company_account"') for t in (sk, b, btp)], [1, 0, 0])
	dung("khối sao kê của bút toán và mẫu chuyển tiền gọi hàm chung", "sao_ke_cho.bank_account_cong_ty()" in b and "sao_ke_cho.bank_account_cong_ty()" in btp)
	kt = (GOC / "vagabond" / "khung" / "kiem_that" / "thu_sao_ke_but_toan_718.py").read_text()
	dung("ca bench thay ba nguồn đọc toàn hệ và chốt không nguồn nào bị gọi", all(x in kt for x in (
		'um.patch.object(sao_ke_cho, "bank_account_cong_ty"', 'um.patch.object(ban_hang, "_gd_co_chu_toan_he"',
		'um.patch.object(doi_soat_ck, "bang_dau_he"', 'la("không nguồn toàn hệ nào bị gọi trong ca", self.ngoai, [])')))


class _Vat(dict):
	"""Bản ghi giả: đọc được cả kiểu thuộc tính lẫn kiểu khoá."""

	__getattr__ = dict.get


class _HeGia(object):
	"""Frappe giả cho hai phép đọc có trần số dòng (Codex #654, sổ mẫu lỗi loại 2).

	Trần trong câu hỏi được TÔN TRỌNG như cơ sở dữ liệu thật: get_all cắt theo limit_page_length,
	sql_list cắt theo "limit N". Mã còn trần thì kết quả thiếu đúng như trên site."""

	def __init__(self, sao_ke=(), but_toan=()):
		self.sao_ke, self.but_toan, self.db = list(sao_ke), list(but_toan), self

	def get_roles(self):
		return ["Accounts Manager"]

	def get_all(self, doctype, filters=None, fields=None, order_by=None, limit_page_length=20, **k):
		if doctype == "Bank Transaction":
			ds = [dict(g) for g in self.sao_ke]
		else:
			ten = set(filters["name"][1])
			ds = [{"name": j["name"], "posting_date": j["posting_date"], "user_remark": j["name"], "title": "",
				"vgb_cap_ung_bt": "", "vgb_bo_sao_ke": ""} for j in self.but_toan if j["name"] in ten]
		return ds[:limit_page_length] if limit_page_length else ds

	def get_doc(self, doctype, ten):
		if doctype == "Bank Transaction":
			return _Vat(next(g for g in self.sao_ke if g["name"] == ten))
		j = next(x for x in self.but_toan if x["name"] == ten)
		return _Vat(name=ten, posting_date=j["posting_date"], docstatus=1, accounts=[
			_Vat(account=MB, debit_in_account_currency=j["tien"], credit_in_account_currency=0),
			_Vat(account=SH, debit_in_account_currency=0, credit_in_account_currency=j["tien"])])

	def get_value(self, doctype, ten, truong, **k):
		return MB

	def sql_list(self, cau, ts=None):
		ten = [j["name"] for j in self.but_toan]
		m = re.search(r"limit\s+(\d+)", cau, re.I)
		return ten[:int(m.group(1))] if m else ten

	def sql(self, cau, ts=None, as_dict=False):
		ten = set(ts["ten"])
		return [_Vat(parent=j["name"], account=MB, no=j["tien"], co=0) for j in self.but_toan if j["name"] in ten]


@ca("v718 hơn 20 dòng sao kê cùng số tiền (Codex #654): 19 dòng đầu đã có chủ, còn HAI dòng dùng được thì không gợi ý; còn đúng một thì gợi ý dòng đó dù nó đứng thứ 21")
def _goi_y_khong_cat():
	from vagabond import bo_sao_ke_db as bs

	gds = [{"name": "SK-%02d" % i, "date": "2026-11-10", "description": "MAU %02d" % i, "reference_number": "",
		"bank_account": "MB-MAU", "tien": 200000000.0} for i in range(1, 22)]
	d = _Vat(name="PKT-MAU-1", posting_date=date(2026, 11, 10))
	p = {"tk": MB, "trang_thai": "chua", "bank_account": ["MB-MAU"], "chieu": "vao", "con": 200000000.0}

	def chay(co_chu):
		with um.patch.object(B, "frappe", _HeGia(sao_ke=gds)), um.patch.object(B, "add_days", lambda n, k: n, create=True), \
				um.patch.object(B, "flt", float, create=True), um.patch.object(bs, "con_lai", lambda g, doc, khoa=False: 200000000.0), \
				um.patch.object(B, "_chu_toan_he", lambda ds: {x: "phiếu mẫu" for x in co_chu}):
			return (B._goi_y(d, p) or {}).get("name")

	la("19 dòng đầu có chủ, dòng 20 và 21 đều dùng được: không gợi ý", chay(["SK-%02d" % i for i in range(1, 20)]), None)
	la("20 dòng đầu có chủ, chỉ dòng 21 dùng được: gợi ý đúng dòng 21", chay(["SK-%02d" % i for i in range(1, 21)]), "SK-21")
	la("không dòng nào có chủ: 21 dòng cùng đạt, không gợi ý", chay([]), None)


@ca("v718 Gắn bút toán có sẵn với hơn 400 bút toán trên một tài khoản (Codex #654, cùng loại): bút toán cũ nhất đúng số tiền vẫn được tìm thấy và đứng đầu; đếm đủ phần còn lại")
def _but_toan_cho_khong_cat():
	from vagabond import sao_ke_cho as S

	# Mới trước, cũ sau, như câu hỏi của màn. Bút toán thứ 450 (cũ nhất) là cái đúng số tiền.
	jes = [{"name": "PKT-%04d" % i, "posting_date": "2026-11-%02d" % (30 - i % 28), "tien": 1000.0 + i} for i in range(1, 450)]
	jes.append({"name": "PKT-0450", "posting_date": "2026-11-02", "tien": 200000000.0})
	g = {"name": "SK-MAU", "bank_account": "MB-MAU", "deposit": 200000000.0, "withdrawal": 0, "unallocated_amount": 200000000.0,
		"docstatus": 1, "date": "2026-11-10"}
	he = _HeGia(sao_ke=[g], but_toan=jes)
	with um.patch.object(S, "frappe", he), um.patch.object(B, "frappe", he), um.patch.object(bt, "_kiem", lambda *a, **k: None), \
			um.patch.object(B, "_tk_ngan_hang", lambda: TK), um.patch.object(B, "_lien_ket", lambda ds: []):
		kq = S.but_toan_cho("SK-MAU")
	la("bút toán đúng số tiền đứng đầu dù là cái thứ 450", (kq["rows"][0]["ma"], kq["rows"][0]["dung_tien"]), ("PKT-0450", 1))
	la("bày 60, báo còn 390, không rơi bút toán nào", (len(kq["rows"]), kq["con_nua"]), (60, 390))


@ca("v718 màn Bút toán (khối Sao kê ngân hàng, chip danh sách, mẫu chuyển tiền) và màn Sao kê chưa có chứng từ chạy thật trong DOM giả (hanh_vi/sao_ke_718.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/sao_ke_718.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	dung("ca hành vi đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0 and "0 ca hong" in r.stdout)
