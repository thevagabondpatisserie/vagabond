"""v1300: phiếu trả trước in ra Giấy đề nghị thanh toán cùng mẫu với mọi hồ sơ khác (kế toán xin 31/12/2026).

Phần thuần và tờ in dựng thật từ `ho_so_tt._to_app_html`; chứng từ thật ở kiem_that cùng tên."""
import re
from pathlib import Path

from vagabond import ho_so_tt as hs
from vagabond import phieu_tra_truoc_app as ptt
from vagabond.khung.kiem_thu.nen import ca, dung, la

DON = {"ma": "DMH-GIA-1", "ngay": "2027-01-05", "mon": "Cân tiểu ly giả", "so_mon": 3, "tong": 5000000, "tien": 2500000}


def _so(ds):
	return [(x["so_ct"], x["so_hd_ncc"], x["so_tien"]) for x in ds]


@ca("v1300 dòng trên giấy đề nghị trả trước: tổng các dòng luôn bằng số tiền của phiếu, cả khi đã cấn một phần, mất dòng đơn mua hay nhiều đơn")
def _dong():
	hd = {"ma": "HDM-GIA-1", "ngay": "2027-01-09", "so_ncc": "0009", "don": "DMH-GIA-1", "tien": 1500000}
	la("chưa có hoá đơn", _so(ptt.dong_to([DON], [], 2500000)), [("DMH-GIA-1", "", 2500000)])
	la("cấn một phần", _so(ptt.dong_to([dict(DON, tien=1000000)], [hd], 2500000)), [("DMH-GIA-1", "", 1000000), ("HDM-GIA-1", "0009", 1500000)])
	la("cấn hết thì thôi dòng đơn mua", _so(ptt.dong_to([dict(DON, tien=0)], [dict(hd, tien=2500000)], 2500000)), [("HDM-GIA-1", "0009", 2500000)])
	la("dòng đơn mua bị gỡ: cộng vào đơn duy nhất", _so(ptt.dong_to([dict(DON, tien=0)], [], 2500000)), [("DMH-GIA-1", "", 2500000)])
	hai = ptt.dong_to([DON, dict(DON, ma="DMH-GIA-2", tien=1000000)], [], 4000000)
	la("nhiều đơn còn dư: không đoán", _so(hai), [("DMH-GIA-1", "", 2500000), ("DMH-GIA-2", "", 1000000), ("", "", 500000)])
	nd = ptt.dong_to([DON], [], 2500000)[0]["noi_dung"]
	dung("nội dung nói rõ món, giá trị đơn, chưa có hoá đơn: " + nd, "Cân tiểu ly giả và 2 món khác" in nd and "5.000.000 đ" in nd and "Chưa có hoá đơn" in nd)


def _to(tra_truoc):
	ho = {"ma": "APP-GIA-1", "loai": "Tra truoc" if tra_truoc else "NCC", "ngay": "2027-01-05", "ncc": "NCC GIA", "ten_ncc": "NCC GIA",
		"ten_nhan": "NCC GIA", "stk_nhan": "000111222", "ngan_hang_nhan": "NGAN HANG GIA", "noi_dung_ck": "VAGABOND APP GIA", "tong_tien": 2500000,
		"con_lai": 2500000, "da_tam_ung": 0, "nguoi_tao_ten": "Người Lập", "fin_ten": "Kế Toán", "gd_ten": ""}
	if tra_truoc:
		return hs._to_app_html("APP-GIA-1", {"ho_so": dict(ho, la_phieu_chi=1), "dong": ptt.dong_to([DON], [], 2500000)})
	return hs._to_app_html("APP-GIA-1", {"ho_so": ho, "dong": [{"hoa_don": "HDM-GIA-1", "so_hd_ncc": "0009", "ngay_hd": "2027-01-05", "ben_ban": "",
		"ncc_hd": "NCC GIA", "noi_dung": "", "ghi_chu": "", "so_tien": 2500000, "tong_hd": 2500000, "con_no_luc_lap": 2500000, "con_no_hien_tai": 2500000}]})


@ca("v1300 hai tờ là MỘT khuôn: cùng tiêu đề, cùng số cột, cùng nhãn, cùng ba ô ký; phiếu trả trước chỉ khác tên hai cột chứng từ")
def _mot_khuon():
	tt, hd = _to(True), _to(False)
	nhan = lambda s: re.findall(r"<th[^>]*>(.*?)</th>", s, re.S)  # noqa: E731
	sach = lambda s: re.sub(r"<[^>]*>", "|", s)  # noqa: E731
	la("số cột", (len(nhan(tt)), len(nhan(hd))), (7, 7))
	la("cột khác nhau", [i for i, (a, b) in enumerate(zip(nhan(tt), nhan(hd))) if a != b], [1, 2])
	for x in ("GIẤY ĐỀ NGHỊ THANH TOÁN", "Kính gửi", "Đề nghị thanh toán cho:", "Mã nhà cung cấp:", "Số tài khoản:", "Nội dung chuyển khoản:", "TỔNG CỘNG",
			"NGƯỜI ĐỀ NGHỊ", "KẾ TOÁN TRƯỞNG", "GIÁM ĐỐC", "Người Lập", "Kế Toán", "000111222", "2.500.000"):
		dung("cả hai tờ có: " + x, x in sach(tt) and x in sach(hd))
	dung("trả trước in số đơn mua", "DMH-GIA-1" in tt)
	dung("không còn mẫu cũ", "CHỨNG TỪ THANH TOÁN" not in tt)


@ca("v1300 nút Xem tờ đề nghị của phiếu trả trước đi cùng cửa với hồ sơ, không mở bản in riêng")
def _mot_cua():
	ma = (Path(hs.__file__).resolve().parent / "public" / "js" / "bep" / "19-ho-so-tt.js").read_text(encoding="utf-8")
	dung("không còn printview trong màn hồ sơ", "/printview" not in ma)
	la("hai nút cùng tên", ma.count("👁 Xem tờ đề nghị</button>"), 2)
