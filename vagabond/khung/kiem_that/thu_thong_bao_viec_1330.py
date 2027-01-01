# -*- coding: utf-8 -*-
"""Bench v1330: thông báo có việc cần làm chạy THẬT: ai còn nợ, đọc, làm xong, hỏi lại, nhắc đúng người, tự nhắc trước hạn một lần, sửa tin, quyền.
Người, bộ phận, tin đều do ca tạo; không gửi gì ra điện thoại."""

import datetime
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import getdate

from vagabond import bang_tin as B, cham_cong as cc
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bang_tin_1262 import _chan, _don, _la_ai
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk


@ca("v1330 thật: tin có việc, có hạn trong một bộ phận: tờ lắc tới khi làm xong; người ghim thấy đúng ai còn nợ; nhắc không lặp, không nhắc người đã xong; bộ phận khác không đọc, không trả lời được")
def _viec():
	from vagabond import ho_so_nhan_su as hs_m

	hs, nv, bp, _ho = _nguoi("BV" + uuid.uuid4().hex[:5], 4)
	tk = [_tk("tb%d-1330" % i, ["Employee"]) for i in range(3)]
	for h, u in zip(hs, tk):
		frappe.db.set_value(hs_m.DT, h, "nguoi_dung", u)
	ql, ngoai = _tk("ql1330", ["Employee"]), _tk("ngoai1330", ["Employee"])
	mai, tuan = str(getdate() + datetime.timedelta(days=1)), str(getdate() + datetime.timedelta(days=7))
	bao = []
	with patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {bp} if frappe.session.user == ql else set(), set())), patch.object(B, "_bao", lambda ds, t: bao.append(sorted(ds))):
		_la_ai(ql, lambda: B.ghim("chung", "bo_phan", bp, None, "Kiểm 1330", "<p><b>a</b><script>x</script></p>", tuan, viec="Bấm nhận ca", han=mai, bao=1, dinh_dang=1))
		_don(B.DT, {"tieu_de": "Kiểm 1330"})
		ma = frappe.db.get_value(B.DT, {"tieu_de": "Kiểm 1330"})
		to = lambda u: next((x for x in _la_ai(u, B.lay)["to"] if x.get("tin") == ma), None)  # noqa: E731
		la("báo đúng ba người trong bộ phận, không báo người ghim", bao, [sorted(tk)])
		x = to(tk[0])
		la("tờ của người nhận", (x["lac"], x["chip"], x["viec"], x["html"], x["muc"], x["sua"]), (2, "Hạn ngày mai", "Bấm nhận ca", "<p><b>a</b></p>", 0, None))
		la("người ghim thì không lắc, bộ phận khác không thấy", (to(ql)["lac"], to(ql)["chip"], to(ngoai)), (0, "", None))
		_la_ai(tk[0], lambda: (B.xem(ma), B.xem(ma)))
		la("mở hai lần vẫn một dòng", frappe.db.count(B.DT_XEM, {"tin": ma, "nguoi": tk[0]}), 1)
		_don(B.DT_XEM, {"tin": ma})
		la("đọc rồi mà chưa làm, sát hạn thì còn lắc", to(tk[0])["lac"], 2)
		_la_ai(tk[0], lambda: B.tra(ma, "xong"))
		la("làm xong thì đứng yên, xuống cuối", (to(tk[0])["lac"], to(tk[0])["chip"], to(tk[0])["muc"]), (0, "Đã làm xong", 7))
		_la_ai(tk[1], lambda: B.tra(ma, "hoi", "Chỗ nào?"))
		_don(B.DT_XEM, {"tin": ma})
		d = _la_ai(ql, lambda: B.theo_doi(ma))
		la("ai còn nợ: người đang hỏi đứng đầu, một nhân viên chưa có tài khoản", ([(r["u"], r["xem"], r["xong"], r["hoi"]) for r in d["dong"]], d["tong"], d["xem"], d["xong"], d["khong_tk"]),
			([(tk[1], 1, 0, "Chỗ nào?"), (tk[2], 0, 0, ""), (tk[0], 1, 1, "")], 3, 2, 1, 1))
		la("trả lời", _la_ai(ql, lambda: B.dap(ma, tk[1], "Tầng hai"))["dong"][1]["u"], tk[1])
		la("người hỏi thấy câu trả lời", to(tk[1])["dap"], "Tầng hai")
		_la_ai(ql, lambda: _chan("trả lời người chưa hỏi", lambda: B.dap(ma, tk[2], "x"), "chưa hỏi"))
		bao.clear()
		la("vừa ghim có báo thì lịch 9 giờ không báo dồn, không đánh dấu đã nhắc", (B.nhac_han([ma]), frappe.db.count(B.DT_XEM, {"tin": ma, "nhac_han": ["is", "set"]})), (0, 0))
		frappe.db.sql("update `tab%s` set creation=%%s where name=%%s" % B.DT, (frappe.utils.now_datetime() - datetime.timedelta(hours=4), ma))
		la("quản lý vừa bấm Nhắc thì lịch cũng hoãn", (_la_ai(ql, lambda: B.nhac(ma))["gui"], B.nhac_han([ma])), (2, 0))
		frappe.db.sql("update `tab%s` set nhac_luc=null where tin=%%s" % B.DT_XEM, (ma,))
		bao.clear()
		la("tự nhắc trước hạn, mỗi hạn một lần", (B.nhac_han([ma]), B.nhac_han([ma]), bao[0]), (2, 0, sorted(tk[1:])))
		_don(B.DT_XEM, {"tin": ma})
		la("bấm nhắc ngay sau đó thì không nhắc dồn", _la_ai(ql, lambda: B.nhac(ma)), {"gui": 0, "vua": 2})
		frappe.db.sql("update `tab%s` set nhac_luc=null where tin=%%s" % B.DT_XEM, (ma,))
		la("nhắc tay", (_la_ai(ql, lambda: B.nhac(ma)), bao[-1]), ({"gui": 2, "vua": 0}, sorted(tk[1:])))
		for u, ten, ham in ((ngoai, "bộ phận khác đọc", lambda: B.xem(ma)), (ngoai, "bộ phận khác trả lời", lambda: B.tra(ma, "xong")), (tk[0], "người nhận xem ai đã đọc", lambda: B.theo_doi(ma)),
				(tk[0], "người nhận nhắc", lambda: B.nhac(ma)), (tk[0], "người nhận dùng AI", lambda: B.viet_gon("x", "y" * 50))):
			_la_ai(u, lambda: _chan(ten, ham))
		bao.clear()
		sua = lambda **k: _la_ai(ql, lambda: B.ghim(**dict(dict(loai="chung", pham_vi="bo_phan", bo_phan=bp, tieu_de="Kiểm 1330", noi_dung="<p>b</p>", den_ngay=tuan, viec="Bấm nhận ca", han=mai, bao=1, dinh_dang=1, ma=ma), **k)))  # noqa: E731
		sua()
		la("sửa chữ: không báo lại, dấu đã xong còn nguyên", (bao, to(tk[0])["xong"], to(tk[0])["html"], frappe.db.count(B.DT, {"tieu_de": "Kiểm 1330"})), ([], 1, "<p>b</p>", 1))
		sua(viec="Bấm nhận ca và báo quản lý")
		la("đổi việc: báo lại, mọi người đọc lại, làm lại", (bao, to(tk[0])["xem"], to(tk[0])["xong"], to(tk[0])["lac"]), ([sorted(tk)], 0, 0, 2))
		_la_ai(tk[0], lambda: _chan("người nhận sửa tin", lambda: B.ghim("chung", "bo_phan", bp, None, "x", "", tuan, ma=ma)))
		# Tin chỉ hiện ngày mai (theo thứ): hôm nay KHÔNG nhắc, KHÔNG tiêu mất lượt nhắc của ngày mai.
		thu_mai, thu_nay = (str((getdate() + datetime.timedelta(days=i)).weekday()) for i in (1, 0))
		bao.clear()
		frappe.db.sql("update `tab%s` set nhac_han=null, nhac_luc=null where tin=%%s" % B.DT_XEM, (ma,))
		sua(loai="nhac", thu=thu_mai, viec="Bấm nhận ca sớm")
		la("đổi việc vào ngày không hiện thì chưa báo; sáng cũng không nhắc, không đánh dấu", (bao, B.nhac_han([ma]), frappe.db.count(B.DT_XEM, {"tin": ma, "nhac_han": ["is", "set"]})), ([], 0, 0))
		_la_ai(ql, lambda: _chan("nhắc tay ngày không hiện", lambda: B.nhac(ma), "không hiện"))
		frappe.db.sql("update `tab%s` set thu=%%s where name=%%s" % B.DT, (thu_nay, ma))
		la("tới ngày hiện thì nhắc đủ, một lần", (B.nhac_han([ma]), B.nhac_han([ma])), (3, 0))
		frappe.db.sql("update `tab%s` set viec='', han=null, creation=%%s where name=%%s" % B.DT, (getdate() - datetime.timedelta(days=7), ma))
		frappe.db.sql("update `tab%s` set nhac_luc=null where tin=%%s" % B.DT_XEM, (ma,))
		la("tin nhắc theo thứ bật báo: mỗi ngày hiện báo một lần", (B.nhac_han([ma]), B.nhac_han([ma])), (3, 0))
		_la_ai(ql, lambda: B.go(ma))
		_la_ai(ql, lambda: _chan("sửa tin đã gỡ", sua, "đã gỡ"))
		la("tin đã gỡ thì không tự nhắc", B.nhac_han([ma]), 0)
	_chan("tạo dòng đọc thẳng", lambda: frappe.get_doc({"doctype": B.DT_XEM, "khoa": uuid.uuid4().hex, "tin": "x"}).insert(ignore_permissions=True))
	dung("lịch tự chạy trong ca thì dừng, không đụng tin thật", B.nhac_han() == 0)


@ca("v1330 thật: app bản cũ còn mở gửi chữ trơn thì tin vẫn ghim đúng, không có thẻ lạ; tin riêng thì báo, tin chung thì không")
def _cu():
	gd, nhan = _tk("gd1330", ["Giám đốc"]), _tk("nhan1330", ["Employee"])
	mai, bao = str(getdate() + datetime.timedelta(days=1)), []
	khung = {"cong_ty": 1, "bo_phan": [], "nguoi": [{"ma": nhan, "ten": "x", "bo_phan": "x"}]}
	with patch.object(B, "khung_ghim", lambda: khung), patch.object(B, "_bao", lambda ds, t: bao.append(ds)):
		_la_ai(gd, lambda: B.ghim("chung", "nguoi", None, nhan, "Kiểm 1330 cũ riêng", "a < b\nc", mai))
		_la_ai(gd, lambda: B.ghim("chung", "cong_ty", None, None, "Kiểm 1330 cũ chung", "", mai))
	_don(B.DT, {"tieu_de": ["like", "Kiểm 1330 cũ%"]})
	x = next(x for x in _la_ai(nhan, B.lay)["to"] if x["ten"] == "Kiểm 1330 cũ riêng")
	la("nội dung", (x["html"], x["phu"], x["lac"], x["chip"]), ("<p>a &lt; b</p><p>c</p>", "a < b\nc", 1, "Chưa đọc"))
	la("báo", bao, [[nhan]])
