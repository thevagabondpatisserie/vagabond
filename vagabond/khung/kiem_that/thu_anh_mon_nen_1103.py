"""v1103 trên ERPNext thật: ảnh món quá nửa tiếng trả ngay, việc nền thay bản nhớ (Redis thật).

Mã hàng, danh sách chờ và khoá đều mang tên riêng của ca; Pancake và hàng đợi là bản giả, không đọc bản ghi thật."""
import json
import time
import types
from unittest.mock import patch

import frappe

from vagabond import kiem_banh as kb
from vagabond.khung.kiem_that.nen import ca, la


@ca("v1103: ảnh món quá nửa tiếng trả ngay, một việc nền hỏi lại đủ các mã và nhả khoá")
def _nen():
	r = "CA1103" + frappe.generate_hash(length=8)
	ma, xep, hoi = [r + "a", r + "b"], [], []

	def get(url, params=None, timeout=None):
		hoi.append(params["search"])
		return types.SimpleNamespace(json=lambda: {"data": [{"display_id": params["search"], "images": ["https://vidu.test/moi.jpg"],
			"product": {"note_product": "Mô tả giả"}}]})
	c, kho = types.SimpleNamespace(pancake_shop_id="GIA"), frappe.cache()
	with patch.multiple(kb, KHOA_SP_CHO=r + "cho", KHOA_SP_DANG=r + "dang", _mang=lambda: types.SimpleNamespace(get=get), cfg=lambda: c, key=lambda *a: "k"), \
			patch.object(frappe, "enqueue", lambda *a, **k: xep.append(a[0])):
		try:
			for m in ma:
				kho.set_value("vgb:sp:" + m, json.dumps({"anhs": ["https://vidu.test/cu.jpg"], "mo_ta": "", "luc": time.time() - kb.CACHE_SP_GIAY - 5}), expires_in_sec=300)
			la("trả ngay", [kb._sp_pancake(c, "k", m)["anhs"][0] for m in ma], ["https://vidu.test/cu.jpg"] * 2)
			la("không hỏi trong lượt của khách, một việc nền", (hoi, xep), ([], ["vagabond.kiem_banh.hoi_lai_sp_nen"]))
			frappe.get_attr(xep[0])()
			la("hỏi đủ", sorted(hoi), ma)
			la("bản mới", [kb._sp_pancake(c, "k", m)["anhs"][0] for m in ma], ["https://vidu.test/moi.jpg"] * 2)
			la("nhả khoá", kho.set(kho.make_key(r + "dang"), 1, nx=True, ex=30), True)
		finally:
			for k in ["vgb:sp:" + m for m in ma] + [r + "cho", r + "dang"]:
				kho.delete_value(k)
