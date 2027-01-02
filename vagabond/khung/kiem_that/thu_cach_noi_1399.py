# -*- coding: utf-8 -*-
"""v1399 chạy THẬT: Cách nói với khách lưu bản, lịch sử, tài liệu chờ duyệt trên Frappe thật (anh Việt 02/01/2027).

Ca không đọc bản đang có trên site: _cua_ca đổi khoá loại và khoá bản sang tên riêng của ca, nên mọi câu đọc, ghi của
cach_noi chỉ thấy dữ liệu giả của ca, luôn bắt đầu từ ý gốc trong tệp. Để chắc điều đó, ca dựng sẵn một bản giả đã
đủ 25 ý và một tài liệu giả ngoài phạm vi, rồi so lại chúng không đổi. Không gọi mô hình. Chữ giả."""

import json
from contextlib import contextmanager
import unittest.mock as um

import frappe

from vagabond import cach_noi as N
from vagabond import cach_noi_thuan as C
from vagabond import hop_thu_khach as hk
from vagabond import skill_tra_loi as SK
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _loi(f):
	try:
		f()
		return "ok"
	except Exception as e:
		return type(e).__name__ + ": " + str(e)


def _nguoi(vai):
	d = frappe.get_doc({"doctype": "User", "email": "kt1399-%s@example.test" % frappe.generate_hash(length=8), "first_name": "Kiểm cách nói",
		"enabled": 1, "send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", d.name))
	return d.name


def _dau_vet():
	"""Dấu vết mọi bản ngoài phạm vi ca. Chỉ so mã băm, không đưa nội dung vào ca."""
	return frappe.db.sql("select name, modified, md5(concat_ws('|', loai, so, khoa, trang_thai, y)) from `tab%s` where loai in (%%s, %%s) order by name" % N.DT,
		("Bản dùng", "Tài liệu"))


@contextmanager
def _cua_ca():
	"""Nguồn đọc, ghi của cach_noi chỉ còn dữ liệu của ca. Ô loại là Select nên lúc lõi kiểm lựa chọn thì trả về tên thật,
	các ô còn lại vẫn kiểm như thường."""
	ma = "kt1399-%s" % frappe.generate_hash(length=8)
	day = [{"ma": "day-%d" % i, "chu": "Ý giả số %d của bản ngoài ca." % i} for i in range(C.SO_Y)]
	so = (frappe.db.sql("select max(so) from `tab%s` where loai = %%s" % N.DT, ("Bản dùng",))[0][0] or 0) + 1
	for g in ({"loai": "Bản dùng", "so": so, "y": json.dumps(day)}, {"loai": "Tài liệu", "trang_thai": "Chờ duyệt", "tep_ten": "Ngoài ca", "y": json.dumps(day[:1])}):
		frappe.get_doc(dict(g, doctype=N.DT, khoa="%s-ngoai-%s" % (ma, g["loai"]))).insert(ignore_permissions=True)
	truoc, that = _dau_vet(), {ma + "-b": "Bản dùng", ma + "-t": "Tài liệu"}
	lop = type(frappe.new_doc(N.DT))
	goc = lop._validate_selects

	def kiem_chon(self):
		loai = self.loai
		self.loai = that.get(loai, loai)
		try:
			return goc(self)
		finally:
			self.loai = loai

	with um.patch.object(N, "BAN", ma + "-b"), um.patch.object(N, "TAI_LIEU", ma + "-t"), um.patch.object(N, "KHOA_BAN", ma + "-%d"), \
			um.patch.object(lop, "_validate_selects", kiem_chon), um.patch.object(frappe.db, "commit", lambda *a, **k: None):
		d = N.xem()
		la("ca bắt đầu từ ý gốc, không thấy bản và tài liệu ngoài ca", (d["goc"], d["ban"], d["tai_lieu"], [x["chu"] for x in d["y"]], N.dang_dung()),
			(1, "", [], SK.muc_d()[1], None))
		yield d
	la("bản và tài liệu ngoài ca giữ nguyên", _dau_vet(), truoc)


@ca("v1399 thật: sửa là trợ lý dùng ngay, màn cũ không đè bản mới, quay lại bản cũ, chữ <bánh> giữ nguyên; Sales chỉ xem")
def _luu():
	with _cua_ca() as d:
		y = [{"ma": x["ma"], "chu": x["chu"]} for x in d["y"]] + [{"ma": "", "chu": 'Khách chờ lâu (ca 1399): xin lỗi một câu.\n- "Dạ <bánh> tới ngay ạ."'}]
		r = N.luu(json.dumps(y), d["ban"])
		la("một bản mới", (r["doi"], r["ban"] != d["ban"], len(r["y"])), (1, True, len(d["y"]) + 1))
		la("ngoặc nhọn không bị lọc", r["y"][-1]["chu"], y[-1]["chu"])
		dung("trợ lý đọc ngay", "(ca 1399)" in SK.skill(y=N.dang_dung()))
		dung("màn cũ lưu đè bị chặn", "vừa đổi" in _loi(lambda: N.luu(json.dumps(y[:2]), d["ban"])))
		la("lưu y nguyên không đẻ bản", N.luu(json.dumps(r["y"]), r["ban"])["ban"], r["ban"])
		ls = N.lich_su()
		la("lịch sử: bản đang dùng đứng đầu, bản gốc đứng cuối", [(x["ten"], x["dang"]) for x in ls], [(r["ban"], 1), ("goc", 0)])
		g = N.ve_ban("goc", r["ban"])
		la("về bản gốc", [x["chu"] for x in g["y"]], SK.muc_d()[1])
		v = N.ve_ban(r["ban"], g["ban"])
		dung("về lại bản sửa", "(ca 1399)" in v["y"][-1]["chu"])
		sales = _nguoi([v for v in hk.VAI_XEM if v not in hk.VAI_CAI][:1])
		frappe.set_user(sales)
		try:
			la("Sales xem được, không sửa được", N.xem()["duoc_sua"], 0)
			dung("Sales lưu bị chặn", "PermissionError" in _loi(lambda: N.luu("[]", v["ban"])))
			dung("Sales không ghi thẳng bảng", "PermissionError" in _loi(lambda: frappe.get_doc({"doctype": N.DT, "loai": N.BAN, "so": 999999, "khoa": N.KHOA_BAN % 999999}).insert()))
		finally:
			frappe.set_user("Administrator")


@ca("v1399 thật: ý rút từ tài liệu nằm chờ, duyệt từng ý mới vào trợ lý, duyệt lại lần hai bị chặn, bỏ thì không vào; lỗi mô hình báo rõ")
def _tai_lieu():
	from vagabond import hop_thu_tro_ly as TLY

	chu = ("Lắng nghe khách nói hết câu rồi mới tư vấn. " * 20).encode()
	tra = json.dumps({"y": [{"chu": "Nghe hết câu (ca 1399 a).", "ly_do": "x", "thay": 1}, {"chu": "Nhắc tên khách (ca 1399 b).", "thay": 1},
		{"chu": "Ý dở (ca 1399 c).", "thay": 0}]})
	with _cua_ca(), um.patch.object(frappe, "enqueue", lambda *a, **k: None):
		d = N.nhan_tai_lieu("Cham_soc khach.txt", chu)
		ten, so = d["ten"], len(d["y"])
		cua = lambda r: next(t for t in r["tai_lieu"] if t["ten"] == ten)  # noqa: E731
		la("đang đọc, tên gọn", (cua(d)["trang_thai"], cua(d)["tep"]), ("Đang đọc", "Cham soc khach"))
		with um.patch.object(TLY, "_goi", lambda *a, **k: tra):
			N.rut(ten)
		d = N.xem()
		la("ba ý chờ duyệt", (cua(d)["trang_thai"], len(cua(d)["y"])), ("Chờ duyệt", 3))
		dung("chưa duyệt thì trợ lý chưa dùng", "ca 1399" not in SK.skill(y=N.dang_dung()))
		la("không giữ chữ tài liệu sau khi đọc", frappe.db.get_value(N.DT, ten, "chu_tep") or "", "")
		a, b, c = [x["ma"] for x in cua(d)["y"]]
		r = N.xu_ly(ten, "duyet", a, "Nghe hết câu, đã sửa (ca 1399 a).", d["ban"])
		la("thay đúng ý đầu, số ý giữ nguyên", (r["y"][0]["chu"], len(r["y"])), ("Nghe hết câu, đã sửa (ca 1399 a).", so))
		dung("duyệt lần hai bị chặn", "đã được xử lý" in _loi(lambda: N.xu_ly(ten, "duyet", a, None, r["ban"])))
		r = N.xu_ly(ten, "bo", c, None, r["ban"])
		r = N.xu_ly(ten, "duyet", None, None, r["ban"])
		la("ý thứ hai cùng thay ý đầu: thêm mới, không đè ý đã duyệt", (len(r["y"]), cua(r)["trang_thai"]), (so + 1, "Đã xem"))
		s = SK.skill(y=N.dang_dung())
		la("vào trợ lý: a, b; không có c", ("(ca 1399 a)" in s, "(ca 1399 b)" in s, "(ca 1399 c)" in s), (True, True, False))
		d = N.nhan_tai_lieu("loi.txt", chu)
		ten = d["ten"]
		with um.patch.object(TLY, "_goi", lambda *a, **k: "xin lỗi"), um.patch.object(frappe, "log_error", lambda *a, **k: None):
			N.rut(ten)
		la("lỗi", cua(N.xem())["trang_thai"], "Lỗi")
