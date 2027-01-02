# -*- coding: utf-8 -*-
"""v1403: giảm đà tăng cơ sở dữ liệu (anh Việt 02/01/2027, phải tiết kiệm chi phí gói Frappe Cloud).

Bốn việc: gọn lịch sử chụp lặp ngay lúc ghi, gọn lịch sử cũ của bảy loại,
bỏ ruột tệp kèm trong thư đã gửi, gọn tệp bảng mỗi tuần.
Ca của phần gọn lịch sử cũ nằm ở thu_gon_version_619.
"""

import json
from email import message_from_string
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from unittest.mock import patch

from vagabond import don_dep_db as dd
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la


class _Ver(Doi):
	pass


def _lap(**doi):
	return json.dumps({"changed": [["status", "Draft", "Unpaid"]], "row_changed": [],
		"added": [["items", dict({"item_code": "BANH-01", "qty": 2, "name": "m1"}, **doi)]],
		"removed": [["items", {"item_code": "BANH-01", "qty": 2, "name": "c1"}]]})


@ca("v1403 gọn lúc ghi: bỏ cặp y hệt, giữ dòng đổi thật, loại khác để nguyên")
def _luc_ghi():
	d = _Ver(ref_doctype="Sales Invoice", data=_lap())
	dd.gon_khi_ghi(d)
	g = json.loads(d.data)
	la("bỏ cặp", (g["added"], g["removed"]), ([], []))
	la("giữ trường đổi", g["changed"], [["status", "Draft", "Unpaid"]])
	for dt, dl in (("Sales Invoice", _lap(qty=3)), ("Vagabond Gia Si", _lap()), ("Sales Invoice", None), ("Sales Invoice", "hong")):
		d = _Ver(ref_doctype=dt, data=dl)
		dd.gon_khi_ghi(d)
		la("để nguyên %s" % dt, d.data, dl)


@ca("v1403 gọn lúc ghi hỏng thì việc lưu chứng từ vẫn chạy, dữ liệu gốc còn nguyên")
def _luc_ghi_hong():
	d = _Ver(ref_doctype="Sales Invoice", data=_lap())
	with patch.object(dd, "gon_du_lieu", side_effect=RuntimeError("hong")), patch.object(dd.frappe, "log_error") as log:
		dd.gon_khi_ghi(d)
	la("còn nguyên", d.data, _lap())
	la("có ghi lỗi", log.call_count, 1)


@ca("v1403 hook đúng doctype Version, không đặt trên *; gọn tệp chạy rạng sáng Chủ nhật")
def _hook():
	from vagabond import hooks

	dung("có hook lúc ghi", "vagabond.don_dep_db.gon_khi_ghi" in hooks.doc_events["Version"]["before_insert"])
	dung("không đặt trên *", "gon_khi_ghi" not in str(hooks.doc_events.get("*")))
	dung("lịch tuần", "vagabond.don_dep_db.thu_cho_trong" in hooks.scheduler_events["cron"]["50 3 * * 0"])


def _thu(ten="unc-gia.pdf", cach="attachment", to=5000):
	m = MIMEMultipart()
	m["Subject"], m["Message-Id"], m["To"] = "Chứng từ", "<vgb-ncc-1@example.com>", "ncc@example.com"
	m.attach(MIMEText("Kính gửi nhà cung cấp", "plain", "utf-8"))
	t = MIMEApplication(b"x" * to)
	t.add_header("Content-Disposition", cach, filename=ten)
	m.attach(t)
	return m.as_string()


@ca("v1403 thư đã gửi: bỏ ruột tệp, giữ tên tệp, người nhận, mã thư, nội dung")
def _thu_thuan():
	goc = _thu()
	moi, so = dd.bo_tep_trong_thu(goc)
	la("bỏ một tệp", so, 1)
	dung("ngắn hẳn", len(moi) < len(goc) / 4)
	a, b = message_from_string(goc), message_from_string(moi)
	for o in ("Subject", "Message-Id", "To"):
		la("giữ " + o, b[o], a[o])
	la("giữ tên tệp", [p.get_filename() for p in b.walk() if p.get_filename()], ["unc-gia.pdf"])
	la("giữ nội dung", b.get_payload(0).get_payload(decode=True), a.get_payload(0).get_payload(decode=True))
	la("ruột tệp thay bằng một câu", b.get_payload(1).get_payload(decode=True).decode(), dd.RUOT_THAY)
	la("lần hai để nguyên", dd.bo_tep_trong_thu(moi), (None, 0))
	la("ảnh chèn trong thư để nguyên", dd.bo_tep_trong_thu(_thu(cach="inline")), (None, 0))
	for xau in (None, "", 12, "Subject: a\n\nkhong tep"):
		la("không có tệp %r" % (xau,), dd.bo_tep_trong_thu(xau), (None, 0))


@ca("v1403 chỉ thư trạng thái Sent quá 7 ngày; thư còn chờ giữ tệp để gửi lại được")
def _thu_db():
	lenh = []

	class Db:
		def sql(self, cau, tham=None):
			c = " ".join(cau.split())
			lenh.append((c, tham))
			if c.startswith("select name"):
				return [("q1",), ("q2",)]
			if c.startswith("select message"):
				return [(_thu(),)] if tham[0] == "q1" else []
			return []

		def commit(self):
			lenh.append(("commit", None))

	with patch.object(dd.frappe, "db", Db()):
		la("gọn một thư, thư vừa đổi trạng thái thì bỏ qua", dd.bo_tep_thu_da_gui(), 1)
	for c, tham in lenh:
		if c != "commit":
			dung("mọi câu lệnh đều lọc Sent", "status = 'Sent'" in c)
	la("mốc bảy ngày", str(lenh[0][1][0]), "2026-08-08")
	la("một lần ghi", len([1 for c, _ in lenh if c.startswith("update")]), 1)


@ca("v1403 gọn tệp: chọn bảng trống nhiều, chừa bảng lớn và bảng tìm kiếm, trả lại giờ chờ khoá")
def _gon_tep():
	mb = 1024 * 1024
	ds = [("tabA", 10 * mb, 4 * mb), ("tabB", 10 * mb, 7 * mb), ("tabLon", 300 * mb, 9 * mb), ("tabIt", mb, mb),
		("__global_search", 40 * mb, 9 * mb), ("tabRong", None, None)]
	la("chọn đúng, trống nhiều trước", dd.bang_can_thu(ds), ["tabB", "tabA"])
	lenh = []

	class Db:
		def sql(self, cau, tham=None):
			lenh.append((" ".join(cau.split()), tham))
			if "information_schema" in cau:
				return ds
			return [(86400,)]

	def hong(ten):
		if ten == "tabB":
			return False
		raise RuntimeError("mất kết nối")

	with patch.object(dd.frappe, "db", Db()), patch.object(dd, "gon_tep", side_effect=lambda t: t == "tabA"):
		la("bảng bận bỏ qua, bảng sau vẫn chạy", dd.thu_cho_trong(), ["tabA"])
	la("trả lại giờ chờ khoá", lenh[-1], ("set session lock_wait_timeout = %s", (86400,)))
	with patch.object(dd.frappe, "db", Db()), patch.object(dd, "gon_tep", side_effect=hong):
		try:
			dd.thu_cho_trong()
		except RuntimeError:
			pass
	la("lỗi giữa chừng vẫn trả lại", lenh[-1], ("set session lock_wait_timeout = %s", (86400,)))
	with patch.object(dd.frappe, "db", Db()), patch.object(dd, "GIAY_TOI_DA", 0), patch.object(dd, "gon_tep") as g:
		la("hết giờ thì dừng", dd.thu_cho_trong(), [])
	la("không gọn bảng nào", g.call_count, 0)
