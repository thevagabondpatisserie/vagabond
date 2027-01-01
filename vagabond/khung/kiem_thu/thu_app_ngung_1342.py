"""v1342: app ngưng đúng giờ vào ca (sáng 31/12/2026) thì người chờ bấm được tính đúng giờ, người tới trễ thật thì không."""
import datetime
import os
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from vagabond import app_ngung as an
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _t(x, ngay="2027-01-05"):
	return datetime.datetime.fromisoformat("%s %s" % (ngay, x if x.count(":") == 2 else x + ":00"))


TU, DEN = _t("04:58"), _t("05:04")


def _lui(thu_muc, giay):
	"""Giả lần chạm cuối cách đây bấy nhiêu giây."""
	luc = time.time() - giay
	os.utime(os.path.join(thu_muc, an.TEP_NHIP), (luc, luc))


@ca("v1342 bù giờ: ca bắt đầu đúng lúc app ngưng và bấm trong 10 phút sau khi app chạy lại; mọi trường hợp khác giữ giờ bấm")
def _luat():
	def bu(bat_dau, bam, ds=((TU, DEN),)):
		return bool(an.lan_duoc_bu(list(ds), bat_dau, bam))
	for ten, bat_dau, bam, mong in (
		("ca 05:00 bấm ngay khi chạy lại", "05:00", "05:04", True),
		("bấm phút thứ 10", "05:00", "05:14", True),
		("bấm quá 10 phút", "05:00", "05:14:01", False),
		("ca bắt đầu đúng lúc vừa ngưng", "04:58", "05:05", True),
		("ca bắt đầu đúng lúc chạy lại", "05:04", "05:05", True),
		("ca bắt đầu trước khi ngưng: lúc đó app vẫn bấm được", "04:57", "05:05", False),
		("ca bắt đầu sau khi chạy lại", "05:05", "05:06", False),
		("đến sớm, bấm trước giờ ca", "05:04", "05:03", False),
		("bấm được giữa lúc ghi là ngưng thì giờ bấm là thật", "05:00", "05:02", False),
		("đúng giờ thì không có gì phải bù", "05:04", "05:04", False),
	):
		la(ten, bu(_t(bat_dau), _t(bam)), mong)
	la("chưa từng ngưng", bu(_t("05:00"), _t("05:05"), ()), False)
	la("ca không có giờ", an.lan_duoc_bu([(TU, DEN)], None, _t("05:05")), None)
	la("lần ngưng hôm trước không tính cho hôm nay", bu(_t("05:00", "2027-01-06"), _t("05:05", "2027-01-06")), False)
	nua_dem = [(_t("23:57", "2027-01-31"), _t("00:03", "2027-02-01"))]
	la("ca 00:00, ngưng vắt qua nửa đêm cuối tháng", bu(_t("00:00", "2027-02-01"), _t("00:06", "2027-02-01"), nua_dem), True)
	la("lần ngưng cũ hơn vẫn tìm ra", bu(_t("05:00"), _t("05:06"), ((TU, DEN), (_t("12:00"), _t("12:10")))), True)


@ca("v1342 máy chập chờn thì nối thành một lần ngưng; ngưng lại sau khi đã chạy ổn thì là lần khác; chỉ giữ 50 lần")
def _noi():
	la("nối", an.them_lan([(TU, _t("05:01"))], _t("05:02"), _t("05:08")), [(TU, _t("05:08"))])
	la("lần khác", an.them_lan([(TU, DEN)], _t("05:07"), _t("05:12")), [(TU, DEN), (_t("05:07"), _t("05:12"))])
	ds = []
	for i in range(an.GIU + 5):
		dau = TU + datetime.timedelta(hours=i)
		ds = an.them_lan(ds, dau, dau + datetime.timedelta(minutes=5))
	la("giữ các lần mới nhất", (len(ds), ds[-1][0]), (an.GIU, TU + datetime.timedelta(hours=an.GIU + 4)))


@ca("v1342 nhịp sống: lần đầu chỉ tạo tệp, im chưa tới 3 phút không ghi, im lâu thì ghi đúng khoảng và chỉ ghi một lần")
def _nhip():
	with tempfile.TemporaryDirectory() as goc:
		d = os.path.join(goc, "moi")
		la("lần đầu", (an.dap(d, lambda: DEN), an.doc(d)), (None, []))
		_lui(d, an.NGUONG_GIAY - 5)
		la("im 175 giây", (an.dap(d, lambda: DEN), an.doc(d)), (None, []))
		dung("nhịp đã được chạm lại, không cộng dồn khoảng im", an._im_lau(os.path.join(d, an.TEP_NHIP)) < 5)
		_lui(d, 360)

		def cho_khoa(f):
			os.utime(os.path.join(d, an.TEP_NHIP))
			return True
		with patch.object(an, "_khoa", cho_khoa):
			la("lượt khác ghi xong trong lúc mình chờ khoá thì thôi", (an.dap(d, lambda: DEN), an.doc(d)), (None, []))
		_lui(d, 360)
		tu, den = an.dap(d, lambda: DEN)
		dung("ngưng từ 04:58 (lệch tối đa 2 giây)", abs((tu - TU).total_seconds()) <= 2)
		la("tới lúc lượt gọi đầu tiên vào được, đọc lại từ tệp đúng như vậy", (den, an.doc(d)), (DEN, [(tu, DEN)]))
		la("lượt kế tiếp không ghi nữa", (an.dap(d, lambda: DEN), len(an.doc(d))), (None, 1))


@ca("v1342 nhiều lượt gọi cùng ập vào lúc app chạy lại, ở nhiều tiến trình: chỉ một lần ngưng, lượt nào xong cũng đọc được lần đó")
def _cung_luc():
	# Mã con giữ khoá lâu hơn bình thường để các tiến trình thật sự chồng lên nhau.
	ma = ("import sys,time,datetime;from vagabond import app_ngung as an;g=an._ghi;"
		"an._ghi=lambda *a:(time.sleep(0.3),g(*a));d=sys.argv[1];"
		"time.sleep(max(0,float(sys.argv[2])-time.time()));an.dap(d,datetime.datetime.now);print(len(an.doc(d)))")
	with tempfile.TemporaryDirectory() as d:
		an.dap(d, lambda: DEN)
		_lui(d, 360)
		hen = str(time.time() + 1.5)
		con = [subprocess.Popen([sys.executable, "-B", "-c", ma, d, hen], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for _ in range(5)]
		la("mỗi tiến trình thấy đúng một lần", [c.communicate(timeout=30)[0].strip() for c in con], ["1"] * 5)
		la("trên tệp cũng một lần", len(an.doc(d)), 1)
		dung("lần ngưng dài 6 phút, không bị tiến trình sau kéo ngắn lại", (an.doc(d)[0][1] - an.doc(d)[0][0]).total_seconds() >= 359)


@ca("v1342 hook chạy ở mọi lượt gọi: một tiến trình chỉ chạm tệp một lần mỗi 20 giây, và lỗi nào cũng không làm hỏng lượt gọi")
def _hook():
	goi = []
	with tempfile.TemporaryDirectory() as d, patch.object(an, "_thu_muc", lambda: d), patch.dict(an._lan_cuoi, {}, clear=True):
		with patch.object(an, "dap", lambda *a: goi.append(a[0])):
			for giay in (1000, 1005, 1019, 1020, 1021):
				with patch.object(an.time, "monotonic", lambda: giay):
					an.truoc_request()
		la("năm lượt trong 21 giây chỉ chạm hai lần", goi, [d, d])
		an._lan_cuoi.clear()

		def hong(*a):
			raise OSError("đĩa đầy")
		with patch.object(an, "dap", hong):
			la("hỏng thì im lặng đi tiếp", an.truoc_request(), None)
	with patch.object(an, "_thu_muc", hong):
		la("không đọc được thì không bù, lượt chấm vẫn ghi", (an.truoc_request(), an.bu_gio_vao(_t("05:00"), _t("05:05"))), (None, None))
	with tempfile.TemporaryDirectory() as d:
		with open(os.path.join(d, an.TEP_SO), "w") as f:
			f.write("{hỏng")
		la("tệp hỏng", an.doc(d), [])
	from vagabond import hooks
	dung("hook đã đăng ký", "vagabond.app_ngung.truoc_request" in hooks.before_request)
