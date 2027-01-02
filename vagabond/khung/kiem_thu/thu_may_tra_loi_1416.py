# -*- coding: utf-8 -*-
"""Anh Việt 02/01/2027: trợ lý tự trả lời thì ngoài danh sách phải nói rõ là máy, không để Sales tưởng đồng nghiệp đã trả lời.
Dữ liệu giả. Cột thật, lọc SQL, mở khách ra xem: kiem_that/thu_may_tra_loi_1416.py."""

import datetime as dt
import json
import os
import subprocess
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo

from vagabond import hop_thu_thuan as t


def _gui(nguon, nguoi, truoc=0, khach_nhan_them=0):
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	h = kho.bang["Vagabond Hoi Thoai"]["HT-1"]
	h.update({"cho_tra_loi": 1, "so_chua_doc": 2, "may_dap": truoc})

	def kenh(_h, _c):
		if khach_nhan_them:
			moi = BAY_GIO + dt.timedelta(seconds=3)
			h.update({"khach_nhan_cuoi": moi, "tin_cuoi": "Còn bánh không", "tin_cuoi_luc": moi, "tin_cuoi_chieu": "Vào"})
		return "mid-1"
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", kenh):
		dung("gửi được", hk.gui_trong_khoa("HT-1", "Dạ em chào", nguon, nguoi, "k1")["ok"])
	return h.get("may_dap"), h["cho_tra_loi"], h["tin_cuoi"]


@ca("v1416 trợ lý tự gửi: bật Máy đã trả lời, dòng xem trước ghi Madeleine; Sales gửi (kể cả gửi câu trợ lý soạn) thì tắt, ghi Bạn; tin hệ thống vẫn để khách chờ")
def _gui_tin():
	la("trợ lý tự gửi", _gui("Trợ lý", None), (1, 0, "Madeleine: Dạ em chào"))
	la("Sales bấm gửi câu trợ lý soạn", _gui("Trợ lý", "s@x", 1), (0, 0, "Bạn: Dạ em chào"))
	la("Sales tự gõ", _gui("Sales", "s@x", 1), (0, 0, "Bạn: Dạ em chào"))
	la("tin hệ thống tự báo: không coi là trả lời, dấu cũ giữ nguyên", _gui("Hệ thống", None, 1), (1, 1, "Tự động: Dạ em chào"))
	la("khách nhắn thêm lúc trợ lý đang gửi: khách vẫn chờ, chưa bật dấu", _gui("Trợ lý", None, 0, 1), (0, 1, "Còn bánh không"))


@ca("v1416 nhãn từng dòng cùng luật với mục lọc: chỉ khách không còn chờ trả lời mới là Máy đã trả lời; hết giờ, chờ thanh toán giữ nhãn chính")
def _nhan():
	g = {"may_dap": 1, "cho_tra_loi": 0, "han_nhan": 2000, "giai_doan": "Tư vấn"}
	f = lambda **k: t.trang_thai_dong(dict(g, **k), 1000)
	la("nhãn", [f(), f(may_dap=0), f(may_dap=None), f(cho_tra_loi=1, so_chua_doc=1), f(cho_tra_loi=1), f(giai_doan="Thanh toán"), f(han_nhan=500), f(hua_nhan_lai=1)],
		[t.TT_MAY, t.TT_DA_TRA_LOI, t.TT_DA_TRA_LOI, t.TT_CHUA_TRA_LOI, t.TT_DA_DOC, t.TT_CHO_TT, t.TT_HET_GIO, t.TT_HUA])
	la("còn dấu", [t.con_may(dict(g)), t.con_may(dict(g, cho_tra_loi=1)), t.con_may(dict(g, may_dap=0))], [1, 0, 0])
	la("chữ, màu, mục lọc", (t.TT_DONG[t.TT_MAY], t.TEN_LOC_TT[t.TT_MAY], t.TT_MAY in t.LOC_TT), (("Máy đã trả lời", "ai"), "Máy đã trả lời", True))
	dk, ts = t.dk_loc(t.TT_MAY, "", 1, "", "s@x", "2027-01-02 20:00:00")
	dung("lọc theo DK_MAY", t.DK_MAY in dk and dk.count("%s") == len(ts))


@ca("v1416 màn Madeleine (chạy thật 97-hop-thu.js): dòng khách, khung chat nói rõ câu nào máy tự gửi")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "may_tra_loi_1416.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", (r.returncode, r.stderr.decode("utf-8")[-400:]), (0, ""))
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("xem trước", k["truoc"], ["Madeleine: Dạ em chào", "Tự động: Dạ em chào", "Bạn: Dạ em chào", "Madeleine: là ai"])
	la("nhãn", k["nhan"], [["Máy đã trả lời"], ["Chờ thanh toán", "Máy đã trả lời"], ["Chờ thanh toán", "Khiếu nại"], ["Chưa trả lời", "Hỏi mua"]])
	la("khung chat", k["khung"], [True, False, False])
