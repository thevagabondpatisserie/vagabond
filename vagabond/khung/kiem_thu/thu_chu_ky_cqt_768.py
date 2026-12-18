# -*- coding: utf-8 -*-
"""v768 chữ ký số cơ quan thuế trên hoá đơn mua (kế toán báo 10/12/2026).

Ca chốt:
  - đọc mã CQT (MCCQT) và chữ ký trong DSCKS của XML Thông tư 78, có và không
    namespace, ký hiệu có mẫu số đứng đầu;
  - hoá đơn không mã (ký hiệu K) và máy tính tiền (ký tự thứ tư M) KHÔNG bị báo
    thiếu chữ ký CQT, vì luật không có chữ ký đó;
  - có mã mà thiếu chữ ký CQT, hay thiếu thẻ MCCQT, thì báo thiếu;
  - XML kéo từ M-Invoice phải đúng MST người bán, số, ký hiệu và người mua là
    công ty, sai thì không đính và đếm lần hỏng;
  - XML đủ rồi thì không gọi M-Invoice; chạy hai lần không đính hai tệp;
  - XML email thiếu chữ ký thì XML M-Invoice đính thêm với đuôi -MINV, không đè;
  - email vừa đính XML vào hoá đơn mua thì ô Chữ ký CQT được ghi ngay;
  - chip Thiếu chữ ký trên màn Hoá đơn mua vào đếm đúng, không đếm tờ huỷ.
"""

import base64
import io
import json
import types
import unittest.mock as um
import zipfile

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import chu_ky_cqt as c  # noqa: E402
from vagabond import hoa_don_thu as h  # noqa: E402

MST_BAN = "0312345678"
MST_MUA = "0316000000"


def xml(kh="C26TPH", so="00001234", ban=MST_BAN + "-001", mua=MST_MUA, mccqt="M1-26-ABCDE-00000000001",
		ky_cqt=True, ky_nban=True, ns=True, mau="1"):
	"""XML hoá đơn giả cùng dạng Thông tư 78 (dữ liệu giả)."""
	ky = '<Signature xmlns="http://www.w3.org/2000/09/xmldsig#"><SignatureValue>AAAA</SignatureValue></Signature>'
	s = ('<?xml version="1.0" encoding="UTF-8"?><HDon%s><DLHDon Id="data"><TTChung><PBan>2.1.0</PBan>'
		'<KHMSHDon>%s</KHMSHDon><KHHDon>%s</KHHDon><SHDon>%s</SHDon><NLap>2026-12-01</NLap></TTChung>'
		'<NDHDon><NBan><Ten>CONG TY GIA</Ten><MST>%s</MST></NBan><NMua><Ten>Nguoi mua gia</Ten><MST>%s</MST></NMua>'
		'<TToan><TgTTTBSo>1080000</TgTTTBSo></TToan></NDHDon></DLHDon>%s<DSCKS><NBan>%s</NBan><NMua/><CQT>%s</CQT></DSCKS></HDon>') % (
		' xmlns="http://example/tt78"' if ns else "", mau, kh, so, ban, mua,
		("<MCCQT Id=\"Id-1\">%s</MCCQT>" % mccqt) if mccqt is not None else "",
		ky if ky_nban else "", ky if ky_cqt else "")
	return s.encode("utf-8")


def _tt(b):
	return c.trang_thai_xml(c.doc_chu_ky(b))


@ca("v768 THUẦN: đọc mã CQT và chữ ký, không báo thiếu hoá đơn không mã và máy tính tiền")
def _thuan():
	x = c.doc_chu_ky(xml())
	la("đọc mã CQT, chữ ký CQT, chữ ký người bán", (x["mccqt"], x["ky_cqt"], x["ky_nban"], x["so"]),
		("M1-26-ABCDE-00000000001", True, True, "00001234"))
	la("có mã, có ký CQT", _tt(xml()), c.CK_CO)
	la("không namespace vẫn đọc được", _tt(xml(ns=False)), c.CK_CO)
	la("có mã mà thiếu chữ ký CQT", _tt(xml(ky_cqt=False)), c.CK_THIEU)
	la("có chữ ký CQT mà thiếu thẻ MCCQT", _tt(xml(mccqt=None)), c.CK_THIEU)
	la("thẻ MCCQT rỗng là thiếu", _tt(xml(mccqt="")), c.CK_THIEU)
	la("không mã (K) không bị báo thiếu", _tt(xml(kh="K26TPH", mccqt=None, ky_cqt=False)), c.CK_KHONG_MA)
	la("máy tính tiền có mã, không ký CQT", _tt(xml(kh="C26MPH", ky_cqt=False, ky_nban=False)), c.CK_MTT)
	la("máy tính tiền thiếu mã là thiếu", _tt(xml(kh="C26MPH", mccqt=None, ky_cqt=False)), c.CK_THIEU)
	la("chữ ký người bán đặt nhầm chỗ CQT không tính", _tt(xml(ky_cqt=False, ky_nban=True)), c.CK_THIEU)
	la("ký hiệu có mẫu số đứng đầu", (c.ky_hieu_goc("1C26MPH"), c.ky_hieu_goc(" c26tph "), c.ky_hieu_goc("C26TPH")),
		("C26MPH", "C26TPH", "C26TPH"))
	la("không phải hoá đơn: chưa có XML", (c.doc_chu_ky(b"<a><b>1</b></a>"), c.trang_thai_xml(None)), (None, c.CK_CHUA))
	la("tốt nhất trong nhiều tệp", (c.tot_nhat([c.CK_THIEU, c.CK_CO]), c.tot_nhat([]), c.tot_nhat([c.CK_CHUA, c.CK_THIEU])),
		(c.CK_CO, c.CK_CHUA, c.CK_THIEU))
	dung("có ký CQT tốt hơn thiếu", c.tot_hon(c.CK_CO, c.CK_THIEU) and not c.tot_hon(c.CK_THIEU, c.CK_CO))
	dung("ô trống tính như chưa có XML", c.tot_hon(c.CK_THIEU, None) and not c.tot_hon(c.CK_CHUA, ""))
	la("tên tệp: trùng cả -MINV thì -MINV2, -MINV3 (Codex #705)",
		(c.ten_tep_minv("XMLHD-A.xml", ["XMLHD-A.xml", "XMLHD-A-MINV.xml"]),
			c.ten_tep_minv("XMLHD-A.xml", ["XMLHD-A.xml", "XMLHD-A-MINV.xml", "XMLHD-A-MINV2.xml"])),
		("XMLHD-A-MINV2.xml", "XMLHD-A-MINV3.xml"))
	la("tên tệp: chưa trùng giữ tên chuẩn, trùng thì đuôi -MINV",
		(c.ten_tep_minv("XMLHD-C26TPH-1234.xml", ["khac.xml"]), c.ten_tep_minv("XMLHD-C26TPH-1234.xml", ["XMLHD-C26TPH-1234.xml"])),
		("XMLHD-C26TPH-1234.xml", "XMLHD-C26TPH-1234-MINV.xml"))


@ca("v768 THUẦN: bóc XML M-Invoice trả về và kiểm đúng hoá đơn trước khi đính")
def _boc_khop():
	b = xml()
	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as f:
		f.writestr("doc.txt", "x")
		f.writestr("hd/1234.xml", b)
	la("XML trần", c.boc_xml(b), b)
	la("XML có BOM", c.boc_xml(b"\xef\xbb\xbf" + b), b"\xef\xbb\xbf" + b)
	la("gói zip lấy tệp .xml", c.boc_xml(z.getvalue()), b)
	la("JSON bọc base64", c.boc_xml(json.dumps({"data": base64.b64encode(b).decode()}).encode()), b)
	la("PDF không phải XML", c.boc_xml(b"%PDF-1.4 x"), None)
	la("JSON báo lỗi không phải XML", c.boc_xml(b'{"code":401,"message":"Unauthorized"}'), None)
	la("rỗng", (c.boc_xml(b""), c.boc_xml(None)), (None, None))
	hd = {"mst_doi_tac": MST_BAN, "so_hd": "1234", "ky_hieu": "C26TPH"}
	x = c.doc_chu_ky(b)
	la("đúng hoá đơn: không lý do (bỏ chi nhánh, số 0 đầu)", c.khop_hd(x, hd, [MST_MUA]), None)
	dung("sai MST người bán", "MST người bán" in c.khop_hd(x, dict(hd, mst_doi_tac="0399999999"), [MST_MUA]))
	dung("sai số", "số hoá đơn" in c.khop_hd(x, dict(hd, so_hd="1235"), [MST_MUA]))
	dung("sai ký hiệu", "ký hiệu" in c.khop_hd(x, dict(hd, ky_hieu="C25TPH"), [MST_MUA]))
	dung("người mua không phải công ty", "không phải MST công ty" in c.khop_hd(x, hd, ["0317777777"]))
	dung("không phải XML", "không phải XML" in c.khop_hd(None, hd, [MST_MUA]))
	dung("Codex #705: XML không ghi MST người mua thì không nhận", "không ghi MST người mua" in (c.khop_hd(c.doc_chu_ky(xml(mua="")), hd, [MST_MUA]) or ""))
	dung("Codex #705: chưa khai MST công ty thì không nhận", "Tax ID" in (c.khop_hd(x, hd, []) or ""))


class Kho(object):
	"""Hoá đơn mua, tệp đính, M-Invoice giả cho phần chạm hệ."""

	def __init__(self):
		self.tep, self.loi, self.goi = [], [], []
		self.pi = {"ACC-PINV-2026-00901": Doi(custom_minvoice_id="MI-1", vgb_chu_ky_cqt=None, vgb_xml_lan_keo=0)}
		self.mi = {"MI-1": Doi(name="MI-1", ky_hieu="C26TPH", so_hd="1234", mst_doi_tac=MST_BAN)}
		self.tra = xml()

	def dinh(self, ten, b, pi="ACC-PINV-2026-00901"):
		self.tep.append({"name": "F%d" % (len(self.tep) + 1), "file_name": ten, "attached_to_doctype": "Purchase Invoice",
			"attached_to_name": pi, "content": b})

	def get_doc(self, a, b=None, **k):
		if isinstance(a, dict):
			kho = self

			class F(Doi):
				flags = Doi()

				def insert(s, **k):
					s["name"] = "F%d" % (len(kho.tep) + 1)
					kho.tep.append(dict(s))
					return s
			return F(a)
		f = [x for x in self.tep if x["name"] == b][0]
		return types.SimpleNamespace(get_content=lambda: f["content"])

	def get_all(self, dt_, filters=None, fields=None, **k):
		if dt_ == "File":
			return [Doi(name=x["name"], file_name=x["file_name"]) for x in self.tep
				if x["attached_to_doctype"] == filters["attached_to_doctype"] and x["attached_to_name"] == filters["attached_to_name"]]
		if dt_ == "Company":
			return [Doi(tax_id=MST_MUA)]
		return []

	def exists(self, dt_, f=None, *a, **k):
		if dt_ == "File":
			return any(all(x.get(kk) == vv for kk, vv in f.items()) for x in self.tep)
		return False

	def get_value(self, dt_, ten, truong=None, as_dict=False, **k):
		if dt_ == h.DT_HD:
			return self.mi.get(ten)
		if dt_ == "Purchase Invoice":
			d = self.pi.get(ten)
			return d.get(truong) if d is not None else None
		return None

	def set_value(self, dt_, ten, gia_tri, update_modified=True):
		self.pi[ten].update(gia_tri)

	def tai(self, hid):
		self.goi.append(hid)
		return (self.tra, "") if self.tra else (None, "HTTP 404")


def _chay(kho, ham):
	db = types.SimpleNamespace(exists=kho.exists, get_value=kho.get_value, set_value=kho.set_value,
		sql=lambda q, *a, **k: [(1,)] if "lock" in q else [], commit=lambda: None, rollback=lambda: None)
	meta = types.SimpleNamespace(has_field=lambda f: True)
	vs = [um.patch.object(fr, "get_doc", kho.get_doc), um.patch.object(fr, "get_all", kho.get_all), um.patch.object(fr, "db", db),
		um.patch.object(fr, "get_meta", lambda dt_: meta, create=True), um.patch.object(c, "_tai_xml", kho.tai),
		um.patch.object(fr, "log_error", lambda *a, **k: kho.loi.append(a)),
		um.patch.object(fr, "get_traceback", lambda *a, **k: "tb", create=True)]
	for v in vs:
		v.start()
	try:
		return ham()
	finally:
		for v in reversed(vs):
			v.stop()


PI = "ACC-PINV-2026-00901"


@ca("v768 kéo XML M-Invoice: chỉ PDF thì đính XML có ký CQT; chạy lại không đính hai lần, không gọi lại")
def _keo():
	kho = Kho()
	kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("đã kéo, có ký CQT", (kq["keo"], kq["tt"], kq["vet"]), (1, c.CK_CO, ""))
	la("đính đúng tên chuẩn vào hoá đơn mua", [(x["attached_to_doctype"], x["file_name"]) for x in kho.tep],
		[("Purchase Invoice", h.ten_xml("C26TPH", "1234"))])
	la("ô Chữ ký CQT và số lần hỏng", (kho.pi[PI]["vgb_chu_ky_cqt"], kho.pi[PI]["vgb_xml_lan_keo"]), (c.CK_CO, 0))
	kq2 = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("lần hai: không gọi M-Invoice, không thêm tệp", (len(kho.goi), len(kho.tep), kq2["keo"], kq2["tt"]), (1, 1, 0, c.CK_CO))


@ca("v768 XML email đủ thì không gọi M-Invoice; không mã thì không gọi; email thiếu ký thì đính thêm -MINV")
def _email():
	kho = Kho()
	kho.dinh(h.ten_xml("C26TPH", "1234"), xml())
	_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("XML email có ký: không gọi M-Invoice", (kho.goi, kho.pi[PI]["vgb_chu_ky_cqt"]), ([], c.CK_CO))
	kho = Kho()
	kho.dinh("XMLHD-K26TPH-1234.xml", xml(kh="K26TPH", mccqt=None, ky_cqt=False))
	_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("hoá đơn không mã: đủ, không gọi M-Invoice", (kho.goi, kho.pi[PI]["vgb_chu_ky_cqt"]), ([], c.CK_KHONG_MA))
	kho = Kho()
	kho.dinh(h.ten_xml("C26TPH", "1234"), xml(ky_cqt=False))
	_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("email thiếu ký CQT: giữ tệp email, đính thêm bản M-Invoice đuôi -MINV",
		sorted(x["file_name"] for x in kho.tep), sorted([h.ten_xml("C26TPH", "1234"), h.ten_xml("C26TPH", "1234")[:-4] + "-MINV.xml"]))
	la("tệp email không bị đè", [x["content"] for x in kho.tep if x["file_name"] == h.ten_xml("C26TPH", "1234")], [xml(ky_cqt=False)])
	la("ô ghi có ký CQT", kho.pi[PI]["vgb_chu_ky_cqt"], c.CK_CO)
	kho = Kho()
	kho.dinh(h.ten_xml("C26TPH", "1234"), xml(ky_cqt=False))
	kho.tra = xml(ky_cqt=False)
	_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("M-Invoice cũng thiếu ký: không đính bản không tốt hơn", (len(kho.tep), kho.pi[PI]["vgb_chu_ky_cqt"]), (1, c.CK_THIEU))
	la("M-Invoice cũng thiếu ký: tính lần hỏng, để tờ này thôi chiếm chỗ tờ mới", (kho.pi[PI]["vgb_xml_lan_keo"], kq["keo"]), (2, 0))
	dung("báo rõ xin nhà cung cấp bản có mã", "xin nhà cung cấp" in kq["vet"])


@ca("v768 XML M-Invoice sai hoá đơn, sai người mua, hay tải hỏng: không đính, đếm lần hỏng, báo lý do")
def _sai():
	for nhan, tra, chu in (("sai số hoá đơn", xml(so="00009999"), "số hoá đơn"),
			("sai người bán", xml(ban="0399999999"), "MST người bán"),
			("người mua không phải công ty", xml(mua="0317777777"), "không phải MST công ty"),
			("XML không ghi MST người mua (Codex #705)", xml(mua=""), "không ghi MST người mua"),
			("M-Invoice trả lỗi", None, "HTTP 404")):
		kho = Kho()
		kho.tra = tra
		kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
		la(nhan + ": không đính tệp nào", kho.tep, [])
		la(nhan + ": ô ghi chưa có XML, lần hỏng 1", (kho.pi[PI]["vgb_chu_ky_cqt"], kho.pi[PI]["vgb_xml_lan_keo"]), (c.CK_CHUA, 1))
		dung(nhan + ": lý do nói rõ", chu in kq["vet"])
		if tra is None:
			# v904: tải hỏng không ghi Error Log từng tờ; quet() gom một dòng giãn (thu_loi_gian_903).
			dung(nhan + ": báo tải hỏng cho nhịp, không ghi Error Log từng tờ", kq["tai_hong"] and kho.loi == [])
		else:
			dung(nhan + ": ghi Error Log cho kỹ thuật", len(kho.loi) == 1 and not kq["tai_hong"])
	kho = Kho()
	kho.tra = None
	for _ in range(3):
		_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("hỏng ba lần thì đếm ba", kho.pi[PI]["vgb_xml_lan_keo"], 3)
	kho.tra = xml()
	_chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("tải được thì xoá đếm hỏng", (kho.pi[PI]["vgb_xml_lan_keo"], kho.pi[PI]["vgb_chu_ky_cqt"]), (0, c.CK_CO))
	kho = Kho()
	del kho.mi["MI-1"]
	kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	dung("không có hoá đơn M-Invoice: không gọi, báo lý do", kho.goi == [] and "Không có hoá đơn M-Invoice" in kq["vet"])


@ca("v768 email vừa đính XML vào hoá đơn mua: ô Chữ ký CQT ghi ngay; lỗi đánh giá không làm hỏng việc khớp")
def _sau_email():
	kho = Kho()
	kho.dinh(h.ten_xml("C26TPH", "1234"), xml(kh="C26MPH", ky_cqt=False))
	la("ghi ngay theo XML email", (_chay(kho, lambda: c.sau_dinh_email(PI)), kho.pi[PI]["vgb_chu_ky_cqt"]), (c.CK_MTT, c.CK_MTT))
	dung("không gọi M-Invoice", kho.goi == [])
	kho = Kho()

	def hong(*a, **k):
		raise RuntimeError("đọc tệp hỏng")
	with um.patch.object(c, "danh_gia", hong):
		la("lỗi chỉ vào Error Log", (_chay(kho, lambda: c.sau_dinh_email(PI)), len(kho.loi)), (None, 1))
	from vagabond.khung.kiem_thu import thu_hoa_don_thu_653 as t653

	k653 = t653.Kho()
	k653.pi = "ACC-PINV-2026-00888"
	goi = []
	d = h.doc_thu_hd(t653._thu("HD-cqt", [("hd.xml", t653.XML, ("application", "xml"))]),
		__import__("vagabond.doi_soat_thu", fromlist=["x"]).doc_thu)
	with um.patch.object(c, "sau_dinh_email", lambda pi: goi.append(pi)):
		t653._chay(k653, lambda: h.xu_ly_thu(d, 31))
	la("khớp email gọi ghi ô Chữ ký CQT đúng hoá đơn mua", goi, ["ACC-PINV-2026-00888"])


@ca("v768 chip Thiếu chữ ký trên Hoá đơn mua vào: đếm thiếu và chưa có XML, bỏ tờ huỷ, chưa kiểm không tính")
def _chip():
	from vagabond import ke_toan as kt

	dung("có chip Thiếu chữ ký", any(n["k"] == "thieu_ky" and n["ten"] == "Thiếu chữ ký" for n in kt.NHOM_MUA))
	dung("chip ngắn dưới 16 ký tự", all(len(n["ten"]) <= 16 for n in kt.NHOM_MUA))
	la("tờ thiếu ký", kt._thieu_ky({c.TRUONG: c.CK_THIEU, "docstatus": 1}), True)
	la("tờ chưa có XML", kt._thieu_ky({c.TRUONG: c.CK_CHUA, "docstatus": 0}), True)
	la("tờ đủ", [kt._thieu_ky({c.TRUONG: t, "docstatus": 1}) for t in c.CK_DAT], [False, False, False])
	la("tờ huỷ không tính", (kt._thieu_ky({c.TRUONG: c.CK_CHUA, "docstatus": 2}),
		kt._thieu_ky({c.TRUONG: c.CK_CHUA, "docstatus": 1, "vgb_huy": 1})), (False, False))
	la("chưa kiểm (ô trống) không tính", kt._thieu_ky({c.TRUONG: None, "docstatus": 1}), False)
	dung("khung HDM không mang chip màn /bep không đọc được",
		all(x["k"] != "thieu_ky" for x in kt.BANG_HOA_DON_MUA["chip"]) if isinstance(kt.BANG_HOA_DON_MUA, dict) else True)
	la("ô mới dựng trên hoá đơn mua, cho sửa sau ghi sổ, không chép khi nhân bản",
		[(f["fieldname"], f.get("allow_on_submit"), f.get("no_copy"), f.get("read_only")) for f in c.TRUONG_MOI["Purchase Invoice"]],
		[(c.TRUONG, 1, 1, 1), (c.TRUONG_LAN, 1, 1, 1)])


@ca("v768 Codex #705: trùng cả tên chuẩn và -MINV vẫn lưu bản đủ; tệp không lưu được thì ô không báo đủ")
def _trung_ten():
	ten = h.ten_xml("C26TPH", "1234")
	kho = Kho()
	kho.dinh(ten, xml(ky_cqt=False))
	kho.dinh(ten[:-4] + "-MINV.xml", xml(ky_cqt=False))
	kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("đính thêm -MINV2, ô có ký CQT", (kho.tep[-1]["file_name"], len(kho.tep), kq["tt"]), (ten[:-4] + "-MINV2.xml", 3, c.CK_CO))
	la("đọc lại từ tệp cũng có ký CQT", _chay(kho, lambda: c.danh_gia(PI)), c.CK_CO)
	kho = Kho()
	kho.dinh(ten, xml(ky_cqt=False))
	with um.patch.object(h, "_dinh", lambda *a, **k: None):
		kq = _chay(kho, lambda: c.xu_ly(PI, "MI-1"))
	la("không lưu được tệp: ô vẫn thiếu, tính lần hỏng", (kq["tt"], kho.pi[PI]["vgb_chu_ky_cqt"], kho.pi[PI]["vgb_xml_lan_keo"]),
		(c.CK_THIEU, c.CK_THIEU, 1))
	dung("báo chưa lưu được tệp", "chưa lưu được tệp" in kq["vet"])


@ca("v768 Codex #705: XML đính tay vào hoá đơn không nối M-Invoice được đánh giá (hook File, nút Tải XML)")
def _dinh_tay():
	ten = "ACC-PINV-2026-00950"
	kho = Kho()
	kho.pi[ten] = Doi(custom_minvoice_id="", vgb_chu_ky_cqt=None, vgb_xml_lan_keo=0)
	kho.dinh("hoa-don-tay.xml", xml(), pi=ten)
	_chay(kho, lambda: c.sau_dinh_tep(Doi(attached_to_doctype="Purchase Invoice", attached_to_name=ten, file_name="hoa-don-tay.xml")))
	la("đính tay XML đủ: ô có ký CQT", kho.pi[ten]["vgb_chu_ky_cqt"], c.CK_CO)
	kho.pi[ten]["vgb_chu_ky_cqt"] = None
	_chay(kho, lambda: c.sau_dinh_tep(Doi(attached_to_doctype="Purchase Invoice", attached_to_name=ten, file_name="anh.pdf")))
	_chay(kho, lambda: c.sau_dinh_tep(Doi(attached_to_doctype="Sales Invoice", attached_to_name=ten, file_name="a.xml")))
	la("tệp PDF hay chứng từ khác: không đụng", kho.pi[ten]["vgb_chu_ky_cqt"], None)
	kq = _chay(kho, lambda: c.tai_xml(ten))
	la("nút Tải XML trên tờ không nối M-Invoice: đọc XML đính tay, không gọi M-Invoice", (kq["ok"], kq["tt"], kho.goi), (1, c.CK_CO, []))
	kho2 = Kho()
	kho2.pi[ten] = Doi(custom_minvoice_id="", vgb_chu_ky_cqt=None, vgb_xml_lan_keo=0)
	kq = _chay(kho2, lambda: c.tai_xml(ten))
	dung("không nối M-Invoice, chưa có XML: báo đính tay", kq["ok"] == 0 and "Đính XML tay" in kq["loi"])
	from vagabond import hooks
	dung("hook File.after_insert gọi đánh giá", "vagabond.chu_ky_cqt.sau_dinh_tep" in hooks.doc_events["File"]["after_insert"])
