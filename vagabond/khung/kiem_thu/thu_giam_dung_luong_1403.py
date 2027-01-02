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


class _DbThu:
	"""Hàng đợi thư giả: [tên, giờ tạo, trạng thái, nội dung]. Lọc đúng theo tham số của câu lệnh thật."""

	def __init__(self, thu):
		self.thu, self.chung, self.lenh = {t[0]: list(t) for t in thu}, {}, []

	def sql(self, cau, tham=None):
		c = " ".join(cau.split())
		self.lenh.append(c)
		dung("mọi câu lệnh đều lọc Sent", "status = 'Sent'" in c)
		if c.startswith("select name"):
			dung("đủ vế con trỏ", "and (creation > %s or (creation = %s and name > %s)) order by creation, name limit %s" in c)
			moc, nguong, tao, _t, ten, gioi = tham
			return [(t[0], t[1]) for t in sorted(self.thu.values(), key=lambda t: (t[1], t[0]))
				if t[2] == "Sent" and t[1] < str(moc) and len(t[3]) > nguong and (t[1], t[0]) > (tao, ten)][:gioi]
		if c.startswith("select message"):
			t = self.thu[tham[0]]
			return [(t[3],)] if t[2] == "Sent" else []
		self.thu[tham[1]][3] = tham[0]
		return []

	def get_global(self, k):
		return self.chung.get(k)

	def commit(self):
		self.lenh_commit = True


@ca("v1403 chỉ thư trạng thái Sent quá 7 ngày; thư còn chờ giữ tệp để gửi lại được")
def _thu_db():
	to = _thu(to=100000)
	db = _DbThu([("cu", "2026-08-07 10:00:00", "Sent", to), ("moi", "2026-08-08 10:00:00", "Sent", to),
		("cho", "2026-08-01 10:00:00", "Not Sent", to), ("loi", "2026-08-01 10:00:00", "Error", to)])
	with patch.object(dd.frappe, "db", db), patch.object(dd.ghi_moc, "ghi", db.chung.__setitem__):
		la("gọn một thư", dd.bo_tep_thu_da_gui(), 1)
		la("lượt hai không còn gì", dd.bo_tep_thu_da_gui(), 0)
	dung("thư cũ đã nhẹ", len(db.thu["cu"][3]) < 2000)
	for k in ("moi", "cho", "loi"):
		la("để nguyên thư " + k, db.thu[k][3], to)


@ca("v1403 Codex 5121033064: thư to không có tệp bỏ được không chặn thư phía sau")
def _thu_khong_ket():
	anh, to = _thu(cach="inline", to=100000), _thu(to=100000)
	db = _DbThu([("a%d" % i, "2026-08-01 10:00:0%d" % i, "Sent", anh) for i in range(3)] + [("b", "2026-08-02 10:00:00", "Sent", to)])
	with patch.object(dd.frappe, "db", db), patch.object(dd.ghi_moc, "ghi", db.chung.__setitem__):
		la("đêm một chỉ gặp ảnh chèn", dd.bo_tep_thu_da_gui(tran=2), 0)
		la("đêm hai tới thư có tệp", dd.bo_tep_thu_da_gui(tran=2), 1)


def _dong(bang, ten, idx, **nd):
	return [bang, dict(nd, name=ten, idx=idx)]


def _thue_hai_mon(ma_a, ma_b, pt_a, pt_b):
	p = ma_a[0]
	return [_dong("items", ma_a, 1, item_code="A", qty=1), _dong("items", ma_b, 2, item_code="B", qty=1),
		_dong("item_wise_tax_details", p + "t1", 1, item_row=ma_a if pt_a == 5 else ma_b, rate=5, amount=50),
		_dong("item_wise_tax_details", p + "t2", 2, item_row=ma_b if pt_a == 5 else ma_a, rate=10, amount=100)]


@ca("v1403 Codex 5121033060: thuế chuyển từ món này sang món kia là đổi thật, giữ cả hai phía")
def _thue_doi_mon():
	cu, moi = _thue_hai_mon("c1", "c2", 5, 10), _thue_hai_mon("m1", "m2", 10, 5)
	d = json.loads(dd.gon_du_lieu(json.dumps({"added": moi, "removed": cu}))[0])
	la("hai món y hệt được bỏ, hai dòng thuế giữ", [x[0] for x in d["added"] + d["removed"]], ["item_wise_tax_details"] * 4)
	d = json.loads(dd.gon_du_lieu(json.dumps({"added": _thue_hai_mon("m1", "m2", 5, 10), "removed": cu}))[0])
	la("dựng lại y hệt thì bỏ hết", (d["added"], d["removed"]), ([], []))
	vong = lambda p: [_dong("x", p + "1", 1, tro=p + "2"), _dong("x", p + "2", 2, tro=p + "1")]
	la("trỏ vòng thì để nguyên, không treo", dd.gon_du_lieu(json.dumps({"added": vong("m"), "removed": vong("c")})), (None, 0))


@ca("v1403 Codex 5121033056: đổi thứ tự nguyên liệu công thức còn dấu vết và còn hiện trong lịch sử")
def _doi_thu_tu():
	from vagabond.cong_thuc import dich_version

	nl = lambda ten, i, ma: _dong("items", ten, i, item_code=ma, item_name=ma, qty=100, uom="Gram")
	d = _Ver(ref_doctype="BOM", data=json.dumps({"changed": [], "row_changed": [],
		"added": [nl("m1", 1, "B"), nl("m2", 2, "A"), nl("m3", 3, "C")], "removed": [nl("c1", 1, "A"), nl("c2", 2, "B"), nl("c3", 3, "C")]}))
	dd.gon_khi_ghi(d)
	g = json.loads(d.data)
	la("giữ thứ tự mới", [(x[1]["idx"], x[1]["item_code"]) for x in g["added"]], [(1, "B"), (2, "A")])
	la("giữ thứ tự cũ", [(x[1]["idx"], x[1]["item_code"]) for x in g["removed"]], [(1, "A"), (2, "B")])
	dung("lịch sử trên app vẫn có lần sửa", len(dich_version(d.data)) > 0)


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
