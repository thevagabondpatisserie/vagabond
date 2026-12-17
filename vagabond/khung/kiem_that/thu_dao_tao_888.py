"""v888 ca TÍCH HỢP: Pâtisserie University trên ERPNext thật (dao_tao.py).

Hai doctype mới có thật; lượt trả lời chỉ ghi qua cờ của app; khoá unique chống ghi hai lần; đề hôm nay
ổn định sau khi trả lời; đáp án chỉ gửi sau khi trả lời; câu chưa duyệt không ra đề.
Luật bench #592: câu hỏi và nhân viên là dữ liệu giả của ca, mọi bản ghi vào _DA_TAO, mọi lượt đọc truyền
cau_loc là câu của ca nên không đọc kho câu hỏi thật.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import dao_tao as dt
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _chuyen

BG = datetime.datetime(2026, 12, 17, 9, 0, 0)


def _ho(hs):
	return frappe._dict(frappe.db.get_value(hs_m.DT, hs, ["name", "nhan_vien", "ho_ten"], as_dict=True))


def _cau(tag, i, **k):
	c = {"doctype": dt.DT_CAU, "cau_hoi": "Câu thử %s %d?" % (tag, i), "chu_de": list(dt.CHU_DE)[i % 7], "do_kho": "de", "trang_thai": "dung",
		"lua_chon_a": "Đáp án đúng", "lua_chon_b": "Đáp án sai", "dap_an": "a", "giai_thich": "Lời giải thử %d" % i}
	c.update(k)
	d = frappe.get_doc(c)
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((dt.DT_CAU, d.name))
	return d.name


@ca("v888 thật: câu hỏi sai bị chặn ở mọi đường ghi; lượt trả lời ghi thẳng bị chặn, ghi qua app thì được")
def _ghi():
	tag = uuid.uuid4().hex[:6]
	for sai in ({"dap_an": "c"}, {"lua_chon_b": ""}, {"do_kho": "rat_kho"}, {"chu_de": "bong_da"}):
		try:
			_cau(tag, 1, **sai)
			dung("câu sai phải bị chặn " + str(sai), False)
		except frappe.ValidationError:
			frappe.clear_messages()
	ma = _cau(tag, 2, dap_an="A")
	la("đáp án viết hoa được chuẩn hoá", frappe.db.get_value(dt.DT_CAU, ma, "dap_an"), "a")
	hs, _nv, _bp, _t, _d = _chuyen(tag, so=1)
	a = _ho(hs[0])
	try:
		x = frappe.get_doc({"doctype": dt.DT_LUOT, "nhan_vien": a.nhan_vien, "ngay": BG.date(), "cau_hoi": ma, "chon": "a", "dung": 1, "luc": BG})
		x.insert(ignore_permissions=True)
		nen._DA_TAO.append((dt.DT_LUOT, x.name))
		dung("ghi thẳng lượt phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()


@ca("v888 thật: đề 3 câu ổn định, đáp án chỉ gửi sau khi trả lời, bấm lại không ghi hai lần, quá 3 câu và câu ngoài đề bị chặn, câu chưa duyệt không ra đề")
def _de():
	tag = uuid.uuid4().hex[:6]
	hs, _nv, _bp, _t, _d = _chuyen(tag, so=1)
	a = _ho(hs[0])
	kho = [_cau(tag, i) for i in range(6)]
	cho = _cau(tag, 9, trang_thai="cho_duyet")
	loc = kho + [cho]
	hn = BG.date()
	de = dt._de_hom_nay(a, hn, loc)
	la("đủ 3 câu, không có câu chờ duyệt", (len(de), cho in de), (3, False))
	la("đề ổn định khi gọi lại", dt._de_hom_nay(a, hn, loc), de)
	r = dt._tra_loi(a, de[0], "a", BG, loc)
	la("trả lời đúng", (r["dung"], r["dap_an"]), (1, "a"))
	r2 = dt._tra_loi(a, de[0], "b", BG, loc)
	la("bấm lại giữ kết quả lần đầu, không đổi", (r2["dung"], r2["chon"], r2.get("lap")), (1, "a", 1))
	la("một lượt trong bảng", frappe.db.count(dt.DT_LUOT, {"nhan_vien": a.nhan_vien, "ngay": hn}), 1)
	la("đề không đổi sau khi trả lời một câu", dt._de_hom_nay(a, hn, loc), de)
	r3 = dt._tra_loi(a, de[1], "b", BG, loc)
	la("trả lời sai", r3["dung"], 0)
	dt._tra_loi(a, de[2], "a", BG, loc)
	for m in dt._de_hom_nay(a, hn, loc):
		nen._DA_TAO.append((dt.DT_LUOT, frappe.db.get_value(dt.DT_LUOT, {"nhan_vien": a.nhan_vien, "cau_hoi": m}, "name")))
	ngoai = [m for m in kho if m not in de][0]
	try:
		dt._tra_loi(a, ngoai, "a", BG, loc)
		dung("câu ngoài đề / quá 3 câu phải bị chặn", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	la("vẫn 3 lượt", frappe.db.count(dt.DT_LUOT, {"nhan_vien": a.nhan_vien, "ngay": hn}), 3)
	try:
		dt._tra_loi(a, cho, "a", BG, loc)
		dung("câu chưa duyệt không trả lời được", False)
	except frappe.ValidationError:
		frappe.clear_messages()
	with patch.object(cc, "toi", lambda: a):
		# Hàm whitelist không nhận bộ lọc từ máy khách: chỉ kiểm lỗi đáp án lạ, không đọc kho thật.
		try:
			dt.tra_loi(de[0], "z")
			dung("đáp án lạ bị chặn", False)
		except frappe.ValidationError:
			frappe.clear_messages()


@ca("v888 thật: hôm sau câu đúng không hỏi lại, câu sai được hỏi lại; chuỗi tính từ lượt thật")
def _hom_sau():
	tag = uuid.uuid4().hex[:6]
	hs, _nv, _bp, _t, _d = _chuyen(tag, so=1)
	a = _ho(hs[0])
	kho = [_cau(tag, i) for i in range(8)]
	d1 = BG.date()
	de1 = dt._de_hom_nay(a, d1, kho)
	dt._tra_loi(a, de1[0], "a", BG, kho)
	dt._tra_loi(a, de1[1], "b", BG, kho)
	dt._tra_loi(a, de1[2], "a", BG, kho)
	for m in de1:
		nen._DA_TAO.append((dt.DT_LUOT, frappe.db.get_value(dt.DT_LUOT, {"nhan_vien": a.nhan_vien, "cau_hoi": m}, "name")))
	d2 = d1 + datetime.timedelta(days=1)
	de2 = dt._de_hom_nay(a, d2, kho)
	dung("hôm sau không hỏi lại câu đã đúng", de1[0] not in de2 and de1[2] not in de2)
	dung("hôm sau hỏi lại câu đã sai", de1[1] in de2)
	la("chuỗi ngày: hôm sau còn 1", dt.chuoi([x.ngay for x in frappe.get_all(dt.DT_LUOT, filters={"nhan_vien": a.nhan_vien}, fields=["ngay"])], d2), 1)
