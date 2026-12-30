# -*- coding: utf-8 -*-
"""v1230 điện thoại chưa bật thông báo thì khoá app, chừa Vào ca, Ra ca; đơn chờ duyệt trong phân hệ Nhân sự (anh Việt 30/12/2026)."""

import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

DAY = os.path.dirname(os.path.abspath(__file__))


@ca("v1230 màn: khoá đúng máy bật được, chừa Chấm công, bật xong tự mở; đơn chờ duyệt nằm trong Nhân sự")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "khoa_app_1230.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ số ca", re.search(r"6 ca dat, 0 ca hong", r.stdout))


@ca("v1230 máy chủ: công tắc khoá app mặc định bật, tắt được thật, cài đặt cũ chưa có thì hiểu là bật; nhận đúng đăng ký của iPhone")
def _may():
	from vagabond import cham_cong as cc
	from vagabond import thong_bao as tb
	doc = lambda goc: cc.lay_cai_dat(goc)["khoa_app_thong_bao"]
	la("mặc định, cài đặt cũ, tắt, bật", (doc({}), doc({"tang_ca": 0}), doc({"khoa_app_thong_bao": 0}), doc({"khoa_app_thong_bao": 1})), (1, 1, 0, 1))
	la("đăng ký iPhone", [tb.la_iphone(x) for x in ("https://web.push.apple.com/GIA", "https://fcm.googleapis.com/fcm/send/GIA", "https://web.push.apple.com.gia.test/x", "", None)],
		[True, False, False, False, False])
