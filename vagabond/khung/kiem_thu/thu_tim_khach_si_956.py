"""v956 Tìm khách sỉ: phép thuần và màn chạy thật trên app_bep.js. Dữ liệu giả."""

import json
import os
import subprocess

from vagabond import tim_khach_si as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

HN = "2026-12-22"


def _o(**x):
	return T.chuan(dict({"ten": "Quán mẫu", "kieu": "Sân vườn", "ngay_hen": "2026-12-23", "phu_trach": "a@mau.invalid"}, **x))


@ca("v956 khách sỉ: chuẩn hoá ô, số điện thoại một dạng, ô thiếu nói đúng tên")
def _o_thieu():
	la("số một dạng", [T.chuan_so(x) for x in ("090 000 0001", "+84 900000001", "028 3800 0001", "+84 28 3800 0001", "", None)],
		["0900000001", "0900000001", "02838000001", "02838000001", "", ""])
	d = _o(ten="  Quán   mẫu ", kieu="lạ", uoc_mua="5.000.000", ban_do=" https://a.invalid/x ")
	la("gọn ô", (d["ten"], d["kieu"], d["uoc_mua"], d["ban_do"]), ("Quán mẫu", "", 5000000, "https://a.invalid/x"))
	la("đủ", T.thieu(_o(), HN), [])
	la("trống", T.thieu(T.chuan({}), HN), ["Tên quán", "Kiểu quán", "Ngày hẹn liên hệ", "Người phụ trách"])
	la("sai", [len(T.thieu(_o(**x), HN)) for x in ({"sdt": "123"}, {"ban_do": "javascript:alert(1)"}, {"ban_do": 'https://a"onclick=x'}, {"uoc_mua": "-5"}, {"uoc_mua": "2000000000"},
		{"ngay_hen": "2026-12-21"}, {"ngay_hen": "2027-12-23"})], [1] * 7)
	la("biên đúng", [T.thieu(_o(**x), HN) for x in ({"ngay_hen": HN}, {"ngay_hen": "2027-12-22"}, {"uoc_mua": 0}, {"uoc_mua": 10 ** 9})], [[]] * 4)
	la("hẹn cũ đã trễ không đổi thì vẫn sửa được ô khác", T.thieu(_o(ngay_hen="2026-12-01"), HN, T.TT_LH, "2026-12-01"), [])
	la("quán đã đóng không cần hẹn", T.thieu(_o(ngay_hen=""), HN, T.TT_DAT), [])


@ca("v956 khách sỉ: lần liên hệ phải có kết quả, lời quán, ngày hẹn khi còn theo; tin nhắc gom")
def _lan():
	la("còn theo cần hẹn từ hôm nay", [bool(T.sai_lan_goi(*x, HN)) for x in ((T.TT_LH, "đang nghĩ", ""), (T.TT_THU, "đang nghĩ", "2026-12-21"), (T.TT_LH, "đang nghĩ", HN), (T.TT_THU, "đang nghĩ", "2027-01-05"))],
		[True, True, False, False])
	la("đã chốt không cần hẹn", [T.sai_lan_goi(x, "chốt rồi", "", HN) for x in (T.TT_DAT, T.TT_KHONG)], ["", ""])
	dung("không quay về Chưa gọi", T.sai_lan_goi(T.TT_CHUA, "đang nghĩ", HN, HN))
	dung("không hợp phải ghi vì sao", "vì sao" in T.sai_lan_goi(T.TT_KHONG, " ", "", HN))
	ds = [{"ten": "Q%d" % i, "khu_vuc": "KV" if i else "", "ngay_hen": "2026-12-20" if i else HN} for i in range(8)]
	td, dong = T.tin_nhac(ds, HN)
	la("tin gom", (td, len(dong), dong[0], dong[1], dong[-1]), ("8 quán sỉ tới hẹn liên hệ", 7, "Q0: hẹn hôm nay", "Q1, KV: trễ 2 ngày", "và 2 quán nữa"))


@ca("v956 màn Tìm khách sỉ chạy thật: danh sách, thêm quán, xung đột, ghi lần liên hệ, trả lời muộn")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "tim_khach_si_956.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("địa chỉ", k["dia_chi"], ["TKS-26-0001", "", ""])
	dung("dòng danh sách", all(x in k["ds"] for x in ("Dùng thử", "Trễ hẹn 2 ngày", "Chưa liên hệ lần nào", "6.000.000 đ/tháng")))
	la("lọc gửi đúng", k["loc"], ["mo", "toi_hen", "toi", 1])
	la("form thiếu không gửi", k["thieu"], [0, "Còn thiếu: Tên quán, Kiểu quán."])
	la("gửi một lần, đủ ô, mặc định hẹn mai và mình giữ", k["gui"], [1, "Quán mới", "Brunch", "2026-12-23", "mkt@vagabond.invalid", True])
	la("nháp mở lại cùng khoá", k["nhap"], True)
	la("xung đột", k["xung_dot"], ["Tên tôi sửa", "Khu mới", 9, 0])
	la("ghi thiếu không gửi", k["ghi_thieu"], [0, 0, 0])
	la("gửi hỏng chữ còn, cùng khoá, xong đóng ô", k["ghi"], ["quán thích vị bơ", True, "2026-12-25", None])
	la("đã đặt không gửi hẹn", k["dat"], ["Đã đặt", ""])
	la("link lạ không thành nút, số có nút gọi", k["nut"], [False, True])
	la("trả lời muộn không vẽ đè", k["muon"], True)
	la("nhật ký 60 lần chỉ bày ba lần, còn lại gập", k["nk"], [3, True, True])
	la("rời form lúc đang gửi: không dựng, không lùi màn; xung đột thì chữ còn", k["roi"], [[True] * 4] * 3)
	la("chuyện khách sỉ", k["si"], [True, True, True, ""])
