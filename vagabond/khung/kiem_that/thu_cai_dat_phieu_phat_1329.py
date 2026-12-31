"""Ca bench v1329: cài đặt phiếu phạt trên ERPNext thật: lưu, đọc lại, số bản, quyền, nhật ký; lập phiếu theo lỗi vừa thêm.

Cài đặt nhân sự của ca là bản RIÊNG (nen.cai_dat_rieng_cho_tep, loại 15): bắt đầu trống, không đọc, không ghi
dòng thật; khung tự so dòng thật trước và ngay sau ca. Người, tài khoản do ca tạo (@example.com).
"""

import json
import uuid

import frappe

from vagabond import cham_cong as cc
from vagabond import phieu_phat_ns as pp
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_phieu_phat_1273 import _chan, _du, _tk

@ca("v1329 cài đặt phiếu phạt trên ERPNext thật: thêm lỗi, đổi số phút lưu và đọc lại đúng; màn cũ bị chặn; nhân viên không mở được; lập phiếu bằng lỗi vừa thêm, xoá lỗi rồi phiếu cũ vẫn huỷ được")
def _luu():
	goc, tag = frappe.session.user, uuid.uuid4().hex[:5]
	loc_nk = {"reference_doctype": cc.DT_CD, "content": ["like", "%" + tag + "%"]}
	hs = _nguoi("PC" + tag, 1)[0]
	u = _tk("ppcd" + tag)
	try:
		x = pp.cai_dat_xem()
		la("chưa cài: mặc định", (x["ban"], x["cd"]["muon_tu"], len(x["cd"]["loi"])), (0, 5, 9))
		ten = "Lỗi thử " + tag
		d = x["cd"]
		d["loi"].insert(0, {"ten": ten, "mo": "", "dung": 1})
		d["muon_tu"] = "0"
		y = pp.cai_dat_luu(json.dumps(d), x["ban"])
		la("đọc lại", (y["ban"], y["cd"]["muon_tu"], y["cd"]["loi"][0]["ten"]), (1, 0, ten))
		la("lưu y nguyên thì không tăng bản", pp.cai_dat_luu(json.dumps(y["cd"]), 1)["ban"], 1)
		_chan("màn cũ", pp.cai_dat_luu, json.dumps(x["cd"]), 0)
		_chan("không gửi số bản", pp.cai_dat_luu, json.dumps(x["cd"]))
		_chan("khối thiếu ô", pp.cai_dat_luu, "{}", 1)
		la("nhật ký", frappe.db.count("Comment", loc_nk), 1)
		dung("màn lập phiếu có lỗi mới", ten in [z["k"] for z in pp.chon()["loi"]])
		r = pp.tao(hs[0], _du(ten))
		nen._DA_TAO.append((pp.DT, r["ma"]))
		d2 = dict(y["cd"], loi=y["cd"]["loi"][1:])
		pp.cai_dat_luu(json.dumps(d2), 1)
		_chan("lỗi đã xoá", pp.tao, hs[0], _du(ten))
		la("phiếu cũ vẫn huỷ được, giữ tên lỗi", (pp.xu_ly(r["ma"], "huy", "Lập thử")["tt"], frappe.db.get_value(pp.DT, r["ma"], "loi")), (pp.HUY, ten))
		frappe.set_user(u)
		_chan("nhân viên mở cài đặt", pp.cai_dat_xem)
		_chan("nhân viên lưu cài đặt", pp.cai_dat_luu, json.dumps(d2), 2)
	finally:
		frappe.set_user(goc)
		for m in frappe.get_all("Comment", filters=loc_nk, pluck="name"):
			frappe.delete_doc("Comment", m, ignore_permissions=True, force=True)


nen.cai_dat_rieng_cho_tep(__name__, cc.DT_CD)
