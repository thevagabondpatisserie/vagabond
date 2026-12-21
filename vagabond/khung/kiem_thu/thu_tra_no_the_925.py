"""Ca kiểm v925: ngân hàng tự trừ nợ thẻ tín dụng (anh Việt chọn 21/12/2026, "Bỏ APP, máy soát hồ sơ và ghi sổ").

Thẻ tín dụng Shinhan tự trừ nợ từ tài khoản ngân hàng vào ngày đến hạn, nên không lập hồ sơ thanh
toán. Khoản tiền ra đúng số Đến hạn thanh toán của một kỳ sao kê thẻ thì màn Sao kê chưa có chứng
từ bày bút toán máy soạn Nợ phải trả thẻ / Có ngân hàng. Ca chốt phép thuần; ghi sổ thật ở bench
(kiem_that/thu_tra_no_the_925). Dữ liệu giả cùng dạng.
"""

from vagabond import tien_chua_chung_tu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

SH, THE = "11212 - Shinhan - TV", "3411 - Phải trả thẻ - TV"
NHAN = {"SH-MAU": ("Shinhan · 0001", SH)}
KY = {"ma": "DSN-GIA-1", "den_han": 38384995, "tu": "2026-11-30", "den": "2026-12-15", "nhan": "Sao kê thẻ ngày 30/11, hạn 10/12"}


def _g(ngay="2026-12-10", mo_ta="TRICH NO TU DONG THE TIN DUNG KIEM THU"):
	return {"ten": "BT-GIA-1", "tk": "SH-MAU", "ngay": ngay, "mo_ta": mo_ta}


def _nt(ky=None, je=None, tk=THE):
	return {"ky": [KY] if ky is None else ky, "tk_the": tk, "nhan_the": "Phải trả thẻ tín dụng", "je": je or []}


@ca("v925 cửa sổ trả nợ: từ ngày sao kê tới 5 ngày sau hạn; thiếu ngày thì không có cửa sổ")
def _cua_so():
	la("thường", T.cua_so_tra_no("2026-11-30", "2026-12-10"), ("2026-11-30", "2026-12-15"))
	la("qua tháng, cuối tháng 2", T.cua_so_tra_no("2027-02-01", "2027-02-28"), ("2027-02-01", "2027-03-05"))
	la("thiếu hạn", T.cua_so_tra_no("2026-11-30", ""), (None, None))
	la("thiếu ngày sao kê", T.cua_so_tra_no("", "2026-12-10"), (None, None))
	la("ngày sao kê sau cả cửa sổ", T.cua_so_tra_no("2026-12-30", "2026-12-10"), (None, None))


@ca("v925 khớp kỳ sao kê thẻ: đúng số Đến hạn và trong cửa sổ; một kỳ đọc hai bản là một; hai kỳ khác nhau thì không đoán")
def _khop():
	la("đúng số, đúng ngày", T.ky_tra_no_khop("2026-12-10", 38384995, [KY])["ma"], "DSN-GIA-1")
	la("đầu cửa sổ", T.ky_tra_no_khop("2026-11-30", 38384995, [KY])["ma"], "DSN-GIA-1")
	la("cuối cửa sổ", T.ky_tra_no_khop("2026-12-15", 38384995, [KY])["ma"], "DSN-GIA-1")
	la("quá cửa sổ một ngày", T.ky_tra_no_khop("2026-12-16", 38384995, [KY]), None)
	la("trước ngày sao kê", T.ky_tra_no_khop("2026-11-29", 38384995, [KY]), None)
	la("lệch một đồng", T.ky_tra_no_khop("2026-12-10", 38384994, [KY]), None)
	la("trả một phần", T.ky_tra_no_khop("2026-12-10", 20000000, [KY]), None)
	la("một kỳ hai bản", T.ky_tra_no_khop("2026-12-10", 38384995, [KY, dict(KY, ma="DSN-GIA-2")])["ma"], "DSN-GIA-1")
	la("hai kỳ khác ngày cùng số", T.ky_tra_no_khop("2026-12-10", 38384995, [KY, dict(KY, ma="DSN-GIA-3", tu="2026-12-01")]), None)
	la("kỳ đến hạn 0 không khớp", T.ky_tra_no_khop("2026-12-10", 0, [dict(KY, den_han=0)]), None)
	la("không có kỳ", T.ky_tra_no_khop("2026-12-10", 38384995, []), None)


@ca("v925 màn: khoản ngân hàng tự trừ đúng số Đến hạn thành nhóm Trả nợ thẻ, máy soạn Nợ phải trả thẻ / Có ngân hàng")
def _man():
	r = T.dong_man(_g(), "ra", 38384995, NHAN, None, None, no_the=_nt())
	la("nhóm", (r["nhom"], r["ten_nhom"], r["ky_the"]), ("tra_no_the", "Ngân hàng tự trừ nợ thẻ tín dụng", "DSN-GIA-1"))
	la("máy soạn hai dòng", (r["may_soan"], [(x["tk"], x["no"], x["co"]) for x in r["soan"]]), (1, [(THE, 38384995, 0), (SH, 0, 38384995)]))
	la("nhãn dòng", [x["nhan"] for x in r["soan"]], ["Phải trả thẻ tín dụng", "Shinhan · 0001"])
	dung("việc nói Duyệt và ghi sổ", "Duyệt và ghi sổ" in r["viec"])
	# Khoản tiền ra khác số: giữ nhóm theo chữ như cũ, không soạn.
	k = T.dong_man(_g(mo_ta="CHUYEN KHOAN KIEM THU"), "ra", 1000000, NHAN, None, None, no_the=_nt())
	la("khác số: nhóm cũ, không soạn", (k["nhom"], k["may_soan"]), ("khac", 0))
	# Tiền vào cùng số không phải trả nợ thẻ.
	v = T.dong_man(_g(), "vao", 38384995, NHAN, {}, None, no_the=_nt())
	dung("tiền vào cùng số không thành trả nợ thẻ", v["nhom"] != "tra_no_the")


@ca("v925 màn: kế toán đã ghi tay bút toán trả nợ cùng số trong cửa sổ thì không soạn thêm, chỉ nhắc gắn sao kê")
def _da_ghi_tay():
	r = T.dong_man(_g(), "ra", 38384995, NHAN, None, None, no_the=_nt(je=[{"ma": "JV-GIA-9", "tien": 38384995, "ngay": "2026-12-10"}]))
	la("không soạn, chỉ ra bút toán cũ", (r["nhom"], r["may_soan"], r["but_toan_co_san"]), ("tra_no_the", 0, "JV-GIA-9"))
	dung("việc nói Gắn sao kê", "Gắn sao kê" in r["viec"])
	# Bút toán cùng số nhưng ngoài cửa sổ kỳ (kỳ khác) không chặn.
	n = T.dong_man(_g(), "ra", 38384995, NHAN, None, None, no_the=_nt(je=[{"ma": "JV-GIA-8", "tien": 38384995, "ngay": "2026-10-10"}]))
	la("bút toán kỳ khác không chặn", n["may_soan"], 1)


@ca("v925 màn: thiếu tài khoản phải trả thẻ hay tài khoản ngân hàng chưa nối sổ cái thì vẫn nhận nhóm nhưng không soạn")
def _thieu_tk():
	r = T.dong_man(_g(), "ra", 38384995, NHAN, None, None, no_the=_nt(tk=None))
	la("thiếu 3411", (r["nhom"], r["may_soan"]), ("tra_no_the", 0))
	r = T.dong_man(dict(_g(), tk="LA"), "ra", 38384995, {"LA": ("Tài khoản lạ", "")}, None, None, no_the=_nt())
	la("ngân hàng chưa nối sổ cái", (r["nhom"], r["may_soan"]), ("tra_no_the", 0))


@ca("v925 đếm màn: chip nhóm Trả nợ thẻ có đếm, khoản máy soạn tính vào nút duyệt cả loạt")
def _dem():
	r = T.dong_man(_g(), "ra", 38384995, NHAN, None, None, no_the=_nt())
	k = T.loc_man([r], "ra", "", 0, "", "2026-12-21")
	la("chip nhóm", [(x["ma"], x["so"]) for x in k["dem_nhom"]], [("tra_no_the", 1)])
	la("máy soạn", k["may_soan"], {"so": 1, "tien": 38384995})
