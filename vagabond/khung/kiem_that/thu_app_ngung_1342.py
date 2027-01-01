"""v1342 app ngưng đúng giờ vào ca, trên ERPNext THẬT: giờ vào ghi đúng giờ ca, lượt chấm giữ giờ bấm thật, Chi tiết ca có
dấu. Người, lịch ca giả do ca tự tạo; sổ app ngưng ở thư mục tạm, không đụng tệp thật của site."""
import datetime
import os
import tempfile
import time
from unittest.mock import patch

import frappe

from vagabond import app_ngung as an
from vagabond import cham_cong as cc
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung, _gio


def _ngung(d, ngay, tu, den):
	an._ghi(d, [tuple(cc.luc("%s %s:00" % (ngay, x)) for x in (tu, den))])


@ca("v1342 thật: app ngưng lúc 06:00 tới 06:06, ca 06:00 bấm 06:08 thì vào ca 06:00, đủ công; bấm trễ hơn, ca phát sinh, giờ đã sửa thì giữ nguyên")
def _bu():
	with tempfile.TemporaryDirectory() as d, patch.object(an, "_thu_muc", lambda: d), _dung() as h:
		a, b = h.xep(0), h.xep(1)
		_ngung(d, h.ngay[0], "05:58", "06:06")
		r = h.bam(0, "06:08")
		la("vào đúng ca, giờ vào là giờ ca", (r["loai"], r["lich_ca"], _gio(h.doc(a).vao_luc)), ("Vào ca", a, "06:00"))
		la("biên nhận nói rõ", (r["luc"], r["them"]), ("06:08", "App ngưng 05:58 tới 06:06 nên giờ vào tính 06:00, không bị trễ."))
		la("lượt chấm giữ giờ bấm thật", _gio(frappe.db.get_value(cc.DT_LUOT, {"lich_ca": a}, "luc")), "06:08")
		nk = cc.nhat_ky_cho_man(frappe.db.get_value(cc.DT_LICH, a, ["nhat_ky_sua", "ly_do_sua", "nguoi_sua"], as_dict=True))
		la("Chi tiết ca có một dòng dấu", [(x["ten"], x["vao_cu"], x["vao_moi"], x["ly_do"]) for x in nk], [("Hệ thống tự ghi", "06:08", "06:00", "App ngưng 05:58 tới 06:06")])
		h.bam(0, "14:05")
		t = h.tinh(a)
		la("ra ca xong: đúng giờ, đủ công", (t["k"], t["cong"], int(t.get("muon") or 0)), ("dung_gio", 1.0, 0))
		_ngung(d, h.ngay[1], "05:58", "06:06")
		r = h.bam(1, "06:17")
		la("bấm quá 10 phút: giữ giờ bấm, không dấu", (_gio(h.doc(b).vao_luc), r["them"], frappe.db.get_value(cc.DT_LICH, b, "nhat_ky_sua") or "[]"), ("06:17", "", "[]"))
		_ngung(d, h.ngay[2], "05:58", "06:06")
		r = h.bam(2, "06:08")
		la("không có lịch thì là Ca phát sinh, giờ bấm thật", (_gio(h.doc(r["lich_ca"]).vao_luc), r["them"]), ("06:08", ""))
	with tempfile.TemporaryDirectory() as d, patch.object(an, "_thu_muc", lambda: d), _dung() as h:
		a = h.xep(0, sua_vao="%s 06:03:00" % h.ngay[0])
		_ngung(d, h.ngay[0], "05:58", "06:06")
		h.bam(0, "06:08")
		la("người quản lý đã ghi giờ vào thì máy không chen vào", (_gio(h.doc(a).vao_luc), frappe.db.get_value(cc.DT_LICH, a, "nhat_ky_sua") or "[]"), ("06:08", "[]"))


@ca("v1342 thật: hook đã đăng ký, gọi qua Frappe sau khi im 6 phút thì ghi đúng giờ của tiệm và không mở giao dịch nào")
def _hook():
	dung("đã đăng ký", "vagabond.app_ngung.truoc_request" in frappe.get_hooks("before_request"))
	from frappe.utils import now_datetime
	with tempfile.TemporaryDirectory() as d, patch.object(an, "_thu_muc", lambda: d), patch.dict(an._lan_cuoi, {}, clear=True), \
			patch.object(frappe, "log_error") as bao:
		frappe.call("vagabond.app_ngung.truoc_request")
		la("lần đầu chưa có gì", an.doc(d), [])
		luc = time.time() - 360
		os.utime(os.path.join(d, an.TEP_NHIP), (luc, luc))
		an._lan_cuoi.clear()
		frappe.call("vagabond.app_ngung.truoc_request")
		tu, den = an.doc(d)[0]
		dung("giờ theo múi giờ của site", abs((now_datetime() - den).total_seconds()) < 5 and abs((den - tu) - datetime.timedelta(minutes=6)) < datetime.timedelta(seconds=3))
		la("dấu cho kỹ thuật đi qua hàng đợi", (bao.call_count, bao.call_args.kwargs.get("defer_insert")), (1, True))
	dung("thư mục thật nằm trong phần riêng tư của site", "/private/" in an._thu_muc())
