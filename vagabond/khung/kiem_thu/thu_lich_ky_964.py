"""v964 Lịch marketing nhìn cả tháng, cả quý: kỳ, ngày trống và màn /bep chạy thật trong node (dữ liệu giả)."""
import json
import os
import subprocess

from vagabond import bai_dang as bd
from vagabond import ke_hoach_marketing as K
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v964 kỳ tháng, quý: đầu, cuối, kỳ trước, kỳ sau qua năm và tháng hai")
def _ky():
	def k(xem, moc):
		r = K.ky_lich(xem, moc)
		return (r["tu"].isoformat(), r["den"].isoformat(), r["ten"], r["truoc"], r["sau"])
	la("tháng 12", k("thang", "2026-12-22"), ("2026-12-01", "2026-12-31", "Tháng 12/2026", "2026-11-01", "2027-01-01"))
	la("tháng 2 năm nhuận", k("thang", "2028-02-29"), ("2028-02-01", "2028-02-29", "Tháng 02/2028", "2028-01-01", "2028-03-01"))
	la("quý 4", k("quy", "2026-12-31"), ("2026-10-01", "2026-12-31", "Quý 4/2026", "2026-07-01", "2027-01-01"))
	la("quý 1", k("quy", "2027-03-31"), ("2027-01-01", "2027-03-31", "Quý 1/2027", "2026-10-01", "2027-04-01"))


@ca("v964 ngày trống: hôm nay trở đi chưa có bài; ngày đã qua không gọi là trống; có bài chắc thì xanh")
def _muc():
	m = lambda d, *tt: K.muc_ngay(d, "2026-12-22", tt, bd.TT_DA_DUYET)
	la("chưa có bài", [m("2026-12-21"), m("2026-12-22"), m("2026-12-23")], ["qua", "trong", "trong"])
	la("có bài", [m("2026-12-23", bd.TT_NHAP), m("2026-12-23", bd.TT_CHO), m("2026-12-23", bd.TT_NHAP, bd.TT_HEN), m("2026-12-20", bd.TT_XONG), m("2026-12-23", bd.TT_TAY)],
		["dang_soan", "dang_soan", "chac", "chac", "chac"])


@ca("v964 giờ điền sẵn không trùng bài đang có: giờ vàng kín thì giờ khác, kín cả ngày thì để trống (Codex #947)")
def _gio():
	from datetime import datetime
	vang, bg = ["07:30", "11:30", "19:30"], datetime(2026, 12, 22, 17, 0)
	g = lambda d, *gio: K.gio_dien(d, list(gio), vang, bg)
	la("ngày trống, còn một giờ vàng", [g("2026-12-23"), g("2026-12-23", "07:30", "11:30")], ["07:30", "19:30"])
	kin = g("2026-12-23", *vang)
	la("kín giờ vàng: giờ khác, còn trống thật", (kin not in vang, bd.khung_trong("2026-12-23", vang, [kin], bg)), (True, [kin]))
	la("kín cả ngày", g("2026-12-23", *["%02d:00" % h for h in range(6, 23)]), "")
	la("hôm nay: giờ đã qua không lấy", [g("2026-12-22"), K.gio_dien("2026-12-22", [], vang, datetime(2026, 12, 22, 21, 30))], ["19:30", ""])


@ca("v964 màn lịch tháng, quý chạy thật: ô ngày, kỳ trước sau, soạn bài đúng giờ, thêm việc đúng kế hoạch, trả lời muộn")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "lich_ky_964.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("mở Lịch là tháng này, đủ ô, lệch đúng thứ", k["thang"], ["thang", "", 31, 1])
	la("câu ngày trống lấy từ máy chủ", k["trong"], [True, True])
	la("sang quý, lùi, tới, lọc thương hiệu gửi đúng", k["goi"], [["quy", "", ""], ["quy", "2026-07-01", ""], ["quy", "2027-01-01", ""], ["quy", "2027-01-01", "sonneto"]])
	la("ô quý đủ 44 điểm", k["o_quy"], True)
	la("ngày qua chỉ xem, không thêm", k["qua"], [False, False])
	la("ngày trống: bấm hai lần một bài, đúng giờ vàng", k["soan"], [1, "2026-12-23 11:30", "BD-MOI"])
	la("tạo bài hỏng thì hộp ngày còn mở", k["soan_loi"], [True, True])
	la("rời màn lúc đang tạo thì không kéo sang màn soạn", k["soan_roi"], True)
	la("thêm việc: mở đúng kế hoạch, hạn điền sẵn", k["viec"], ["KHM-2", "2026-12-23", "KHM-2", True])
	la("chưa có kế hoạch nào đang mở thì sang form lập", k["viec_trong"], True)
	la("lập kế hoạch từ dịp của ngày", k["dip"], ["letang", "Giáng sinh 2026", "2026-12-24"])
	la("mở bài, mở kế hoạch từ ngày", k["mo"], ["BD-1", "KHM-1"])
	dung("ngày nhiều bài thì gập phần sau", k["gap"])
	la("trả lời muộn không vẽ đè kỳ mới", k["muon"], True)
