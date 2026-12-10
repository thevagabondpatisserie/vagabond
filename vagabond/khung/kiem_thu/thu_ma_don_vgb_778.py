# -*- coding: utf-8 -*-
"""v778 mã đơn chat VGB2612D0123 thay CHT2612D0123 (anh Việt chọn 10/12/2026).

Chốt: đơn mới ra mã VGB; đơn cũ CHT vẫn khớp tiền sao kê, vẫn trả thẻ OnePay;
mã đơn chat không lẫn với mã bill bán lẻ VGBxxxxx (hai chiều); hình dạng mã chỉ
khai ở ma_don_chat.py. Dữ liệu giả.
"""

import random
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import don_chat_erp as dce  # noqa: E402
from vagabond import khop_sao_ke as ks  # noqa: E402
from vagabond import ma_bill  # noqa: E402
from vagabond import ma_don_chat as mdc  # noqa: E402
from vagabond import onepay  # noqa: E402
from vagabond import onepay_dat  # noqa: E402
from vagabond import ung_truoc_don as utd  # noqa: E402

GOC = Path(__file__).resolve().parents[2]


@ca("v778 mã đơn chat mới VGB + yymm + D + 4 số; đọc được cả mã VGB mới lẫn CHT cũ; tháng sai, mã bill, mã rác không phải mã đơn chat")
def _dang_ma():
	la("đơn đầu tháng 12/2026", dce.ma_tiep_theo("", "2026-12-10"), "VGB2612D0001")
	la("số chạy tiếp", dce.ma_tiep_theo("VGB2612D0122", "2026-12-10"), "VGB2612D0123")
	la("mã CHT cũ không làm nhảy số VGB", dce.ma_tiep_theo("CHT2612D0122", "2026-12-10"), "VGB2612D0001")
	la("tiền tố đơn mới", dce.TIEN_TO_MA, "VGB")
	dung("don_chat_erp dùng đúng mẫu của ma_don_chat", dce.RE_MA is mdc.RE_MA)
	for m in ("VGB2612D0123", "CHT2612D0042", " vgb2701d0001 ", "VGB2610D9999", "CHT0000D0001"):
		dung("là mã đơn chat: %s" % m.strip(), mdc.la_ma(m))
	for m in ("VGB2613D0001", "VGB2600D0001", "VGB26120123", "VGBK7M2P", "TCVQ4PFX", "VGB2612D012", "XYZ2612D0001", ""):
		dung("không phải mã đơn chat: %r" % m, not mdc.la_ma(m))


@ca("v778 mã đơn chat không lẫn mã bill bán lẻ: bill không bao giờ khớp mẫu đơn chat, mã đơn chat không bao giờ khớp mẫu bill, kể cả khi ngân hàng nuốt dấu cách")
def _khong_lan_bill():
	rd = random.Random(778)
	bill = ["%s%s" % (tt, "".join(rd.choice(ma_bill.CHU_SINH) for _ in range(ma_bill.DAI_DUOI)))
		for tt in ma_bill.TIEN_TO_NHAN for _ in range(3000)]
	don = [mdc.ma_tiep_theo("%sD%04d" % (mdc.dau_thang("20%02d-%02d-01" % (y, m))[:-1], n), "20%02d-%02d-01" % (y, m))
		for y in (26, 27, 29, 35) for m in range(1, 13) for n in (0, 41, 998, 9998)]
	dung("đủ mã đơn mẫu (4 năm x 12 tháng x 4 số)", len(don) == 192 and all(mdc.la_ma(x) for x in don))
	# Bill nằm cạnh số: "CK VGB3333D 4567" -> gột thành VGB3333D4567. Tháng 33 không có.
	dinh = [ks.got("CK %s %04d %s" % (b, rd.randrange(10000), b)) for b in bill[:4000]]
	dung("không bill nào (kể cả dính số phía sau) bị đọc thành mã đơn chat",
		not any(mdc.RE_MA.search(x) for x in bill + dinh))
	dung("không mã đơn chat nào bị đọc thành mã bill",
		not any(ma_bill.RE_MA.search(ks.got("CK %s THE VAGABOND" % x)) for x in don))


@ca("v778 OnePay: mã giao dịch thẻ của đơn VGB và đơn CHT cũ đều tách ra mã đơn, đều trỏ ô vgb_cht_ma; mã bill không đi đường trả thẻ đơn đặt trước")
def _onepay():
	for ma in ("VGB2612D0123", "CHT2612D0042"):
		gd = onepay.ma_gd(ma, 2)
		la("mã giao dịch %s" % ma, gd, ma + "-2")
		la("tách lại mã đơn từ %s" % gd, onepay.ma_phieu_cua_gd(gd), ma)
		dung("%s là mã đơn đặt trước nhận thẻ" % ma, onepay_dat.la_ma_don(ma))
		la("ô mang mã của %s" % ma, onepay_dat.truong_ma(ma), "vgb_cht_ma")
	la("mã thiết kế riêng giữ ô cũ", onepay_dat.truong_ma("TKR26120001"), "vgb_tkr_ma")
	for ma in ("VGBK7M2P", "VGB2613D0001"):
		dung("%s không phải mã đơn đặt trước" % ma, not onepay_dat.la_ma_don(ma) and onepay_dat.truong_ma(ma) is None)
		la("%s không tách được mã giao dịch" % ma, onepay.ma_phieu_cua_gd(ma + "-1"), "")


@ca("v778 khớp tiền sao kê: dòng mang mã VGB lập phiếu cho đơn VGB, dòng mang mã CHT cũ vẫn lập cho đơn cũ; dòng có thêm mã bill vẫn nhận; dòng mang hai mã đơn chat thì để khớp tay")
def _khop_sao_ke():
	def gd(ten, mo_ta, tien=500000, ngay="2026-12-10"):
		return {"name": ten, "mo_ta": mo_ta, "tien": tien, "date": ngay}
	ds = [
		gd("BT-1", "MBVCB.123.CK VGB2612D0123 THE VAGABOND"),
		gd("BT-2", "CHT2612D0042 chuyen tien banh"),
		gd("BT-3", "VGB2612D0123 VGBK7M2P gop bill"),
		gd("BT-4", "VGB2612D0123 CHT2612D0042 hai don"),
		gd("BT-5", "VGB2612D01234 sai so"),
		gd("BT-6", "VGB2612D0124"),
	]
	nhan, xem = utd.chon_giao_dich(ds, "VGB2612D0123", dce.RE_MA, {}, 0, 5000000, 0, "số tiền đơn")
	la("đơn VGB nhận dòng mang đúng mã, kể cả dòng có thêm mã bill", [x["gd"]["name"] for x in nhan], ["BT-1", "BT-3"])
	la("dòng hai mã đơn chat để khớp tay", [x["gd"] for x in xem], ["BT-4"])
	nhan, xem = utd.chon_giao_dich(ds, "CHT2612D0042", dce.RE_MA, {}, 0, 5000000, 0, "số tiền đơn")
	la("đơn CHT cũ vẫn nhận dòng mang mã CHT", [x["gd"]["name"] for x in nhan], ["BT-2"])
	la("dòng hai mã cũng để khớp tay cho đơn cũ", [x["gd"] for x in xem], ["BT-4"])


@ca("v778 mã SePay theo đơn: VGB...L2 tới L9 vẫn trong 15 ký tự Shinhan nhận, và vẫn dò ra mã đơn trong nội dung")
def _sepay():
	for lan in range(1, 10):
		m = dce.ma_don_sepay("VGB2612D0123", lan)
		dung("lần %d: %s dài %d" % (lan, m, len(m)), 6 <= len(m) <= 15 and m.isalnum())
		dung("lần %d: nội dung %s vẫn thấy mã đơn" % (lan, m), ks.co_ma("CK %s" % m, "VGB2612D0123"))


@ca("v778 một nguồn: không tệp Python nào ngoài ma_don_chat.py tự viết mẫu mã đơn chat (VGB[0-9] hay CHT[0-9])")
def _mot_nguon():
	mau = re.compile(r"(?:VGB|CHT)\[0-9\]")
	lac = []
	for p in sorted((GOC).rglob("*.py")):
		if "kiem_thu" in p.parts or "kiem_that" in p.parts or p.name == "ma_don_chat.py":
			continue
		if mau.search(p.read_text(encoding="utf-8")):
			lac.append(str(p.relative_to(GOC)))
	la("tệp tự viết mẫu mã đơn chat", lac, [])
