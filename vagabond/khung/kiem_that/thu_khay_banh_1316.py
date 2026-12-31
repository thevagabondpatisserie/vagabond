# -*- coding: utf-8 -*-
"""v1316 trên ERPNext thật: ảnh khay bánh điền sẵn số đếm.

Câu tầng khung không trả lời được: câu tìm món ngoài bảng có đúng cột không, ảnh mẫu đọc từ tệp thật được không, ảnh
khay có đính đúng vào bảng của ngày không, ảnh của người khác có bị từ chối không, bảng có bị ghi số nào không (phải KHÔNG).
Máy đọc ảnh được giả ở đúng cửa mo_hinh_ai.goi. Điểm bán, món, ảnh dựng riêng trong ca, dữ liệu giả.
"""

import json
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import patch

import frappe
from frappe.utils import cint, nowdate

from vagabond import dem_khay_banh as D, diem_ban, doc_so_cong_thuc, kiem_cuoi_ngay as K, kiem_kho, mo_hinh_ai, nhan_banh as nb
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_sx_1015 import _luu, _mon, _uom
from vagabond.khung.kiem_that.thu_cong_thuc_hop_1073 import _nhom
from vagabond.khung.kiem_that.thu_kiem_cuoi_ngay_1200 import _chan, _so_cai
from vagabond.khung.kiem_that.thu_tem_nhan_banh_1091 import _kho


def _tep(mau, rieng):
	from PIL import Image

	b = BytesIO()
	Image.new("RGB", (320, 240), mau).save(b, "JPEG")
	f = frappe.get_doc({"doctype": "File", "file_name": "khay-thu-%s.jpg" % chu_thu(8), "content": b.getvalue(), "is_private": rieng}).insert(ignore_permissions=True)
	_DA_TAO.append(("File", f.name))
	return f


def _banh(dau, ten):
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": dau + chu_thu(6).upper(), "item_name": "Bánh ngoài thử %s %s" % (ten, chu_thu()),
		"item_group": _nhom(nb.GOC_HANG), "stock_uom": _uom(), "is_stock_item": 1, "is_sales_item": 1, "vgb_ly_do_ma_rieng": "Loại hàng khác hẳn"})).name


@ca("v1316 chụp khay bánh ở quầy: điền sẵn đúng món, không ghi số nào vào bảng, ảnh nằm lại trên bảng của ngày làm bằng chứng")
def _khay():
	ngay = nowdate()
	q = {"ma": "K" + chu_thu(6).upper(), "ten": "Quầy thử", "ten_ngan": "Quầy thử", "quay": 1, "bat": 1, "kho_tang": _kho("Kho quầy thử")}
	a, b = [_mon("%s thử %s" % (t, chu_thu()), _nhom(nb.GOC_HANG)) for t in ("Bánh một", "Bánh hai")]
	mau, khay = _tep("red", 0), _tep("blue", 1)
	frappe.db.set_value("Item", a, "image", mau.file_url)
	hoi, so_cai = [], _so_cai()
	with patch.object(diem_ban, "ds", lambda chi_bat=False: [q]), patch.object(kiem_kho, "da_ban", lambda d, n: {}):
		doc = kiem_kho._lay_hoac_tao(q["ma"], ngay)
		_DA_TAO.append((kiem_kho.DT, doc.name))
		for m in (a, b):
			doc.append("dong", {"ma_hang": m, "ten_banh": m, "nhap_1": 654, "theo_doi": 1})
		doc.save(ignore_permissions=True)
		stt = {x["ma"]: i for i, x in enumerate(D.mon_hoi(K._bang(q["ma"], kiem_kho._lay_hoac_tao(q["ma"], ngay))), 1)}
		dung("đủ món của bảng", a in stt and b in stt)

		def may(rq, khoa, mo_hinh, dung_than, *x, **k):
			hoi.append(dung_than(mo_hinh)["messages"][0]["content"])
			tra = {"loai": [{"stt": stt[a], "so": 5, "hang": [3, 2], "chac": True}, {"stt": stt[b], "so": 2, "hang": [2], "chac": False}]}
			return SimpleNamespace(status_code=200, json=lambda: {"content": [{"type": "text", "text": "```json\n%s\n```" % json.dumps(tra)}]}), mo_hinh

		with patch.object(mo_hinh_ai, "goi", may), patch.object(doc_so_cong_thuc, "_khoa", lambda: "khoa-gia"), patch.object(K, "_luot", lambda *x: True):
			r = D.doc(q["ma"], ngay, khay.file_url)
			la("điền món chắc, món chưa chắc để người ghi", (r["so"], [(x["ma"], x["so"]) for x in r["xem"]]), ({a: {"kiem_tay": 5}}, [(b, 2)]))
			dung("ảnh mẫu đọc được từ tệp thật, có tấm lưới gửi kèm: %s" % r["mau"], r["mau"] >= 1 and [x["type"] for x in hoi[0]][:2] == ["image", "image"])
			dung("số trong bảng không gửi cho máy", "654" not in hoi[0][-1]["text"])
			la("ảnh nằm trên bảng của ngày", frappe.db.get_value("File", khay.name, ["attached_to_doctype", "attached_to_name", "is_private"]), (kiem_kho.DT, doc.name, 1))
			la("bảng chưa có lượt đếm nào", [(cint(x.da_kiem), cint(x.kiem_tay)) for x in frappe.get_doc(kiem_kho.DT, doc.name).dong if x.ma_hang in (a, b)], [(0, 0)] * 2)
			frappe.db.set_value("File", khay.name, "owner", "Guest")
			dung("ảnh của người khác thì từ chối", "Không thấy ảnh khay" in _chan(D.doc, q["ma"], ngay, khay.file_url))
			la("không hỏi máy lần nào nữa", len(hoi), 1)
		# Đầu mã riêng của ca, chưa món nào trên site dùng: câu tìm chỉ gặp đúng món ca vừa tạo.
		dau = next(x for x in ("BAQ" + c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ") if not frappe.db.exists("Item", {"name": ["like", x + "%"]}))
		co_anh, khong_anh, trong_bang = [_banh(dau, t) for t in ("có ảnh", "không ảnh", "trong bảng")]
		for m in (co_anh, trong_bang):
			frappe.db.set_value("Item", m, "image", mau.file_url)
		la("món ngoài bảng: đúng món cùng đầu mã, có ảnh, chưa nằm trong bảng", [(x["ma"], x["hinh"], x["ngoai"]) for x in D._mon_ngoai({trong_bang})], [(co_anh, mau.file_url, 1)])
	la("không sinh dòng sổ cái, sổ kho nào", _so_cai(), so_cai)
