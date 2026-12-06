"""v723 (Sales báo 06/12/2026, giám đốc chốt): web bỏ quy tắc mẻ (đợt Refill).

Sales: "số liệu mẻ chỉ mang tính chất tham khảo và có thay đổi", web phải hiện
theo BTP sẵn. Trước bản này, ngày nào nằm trong một đợt Refill thì web lấy số còn
của đợt (kể cả khi BTP sẵn còn nhiều hơn) và đợt mở web nhận đơn tới 13 ngày.

Từ v723:
  - web (thẻ bánh, cửa nhận đơn, cửa giữ hàng, đối chiếu Pancake, ô Web nhận
    của bảng Kiểm bánh) lấy đợt qua refill.hieu_luc_web, luôn rỗng;
  - ngày mai theo phiếu Kiểm bánh ngày mai, ngày kia và ngày thứ ba theo BTP
    sẵn trừ MỌI đơn chưa làm của ba ngày tới, xa hơn không nhận;
  - ô Refill vẫn ở bảng Kiểm bánh làm ghi chú cho bếp (giám đốc chọn giữ).

Dữ liệu giả, không đụng site.
"""

import datetime as dt
import io
import os
import re
import unittest.mock as um
from types import SimpleNamespace as NS

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

from vagabond import refill as rf  # noqa: E402
from vagabond.khung.kiem_thu import thu_refill_646 as t646  # noqa: E402

D8 = dt.date
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@ca("v723 công tắc: web không lấy đợt Refill nào (hieu_luc_web rỗng) dù đợt đang chạy; ô Refill của bếp vẫn đọc đủ đợt")
def _cong_tac():
	dong = [Doi(t646.ROMAN)]
	la("công tắc mặc định tắt", rf.WEB_THEO_REFILL, False)
	la("web: không đợt nào", rf.hieu_luc_web(dong, t646.HN), {})
	la("bếp: vẫn thấy đợt 14/11 tới 20/11", [(x["so"], x["tu"], x["den"]) for x in rf.hieu_luc_tu_dong(dong, t646.HN)["BAWC00068"]],
		[(20, D8(2026, 11, 14), D8(2026, 11, 20))])


@ca("v723 bảng Kiểm bánh: đợt Refill 11 tới 17/11 không còn chiếm ba ô Web nhận; ngày mai theo phiếu, ngày kia và ngày thứ ba theo BTP sẵn trừ mọi đơn chưa làm; ô Refill vẫn còn cho bếp")
def _bang_kiem_banh():
	from vagabond import btp

	# Như ảnh Sales gửi: đợt Refill trùm ba ngày tới, tủ còn 10 vỏ.
	ro = dict(t646.ROMAN, so_btp=10, so_decor=6, refill_tu=D8(2026, 11, 11), refill_den=D8(2026, 11, 17))
	kb = {"KB-2026-11-11": [{"ma_hang": "BAWC00068", "da_dat": 4, "phat_sinh": 0, "cho_chot": 0, "co_the_ban": 3}],
		"KB-2026-11-12": [{"ma_hang": "BAWC00068", "da_dat": 2, "phat_sinh": 0, "cho_chot": 0}]}
	d = t646._chay(t646.Kho([ro], kb), btp.bang_btp, t646._tinh_that(don=[]))["dong"][0]
	la("ba ô Web nhận không còn nguồn đợt refill (trước: 20, 20, 20 theo đợt)", d["web"],
		[["2026-11-11", 3, "phieu"], ["2026-11-12", 4, "btp"], ["2026-11-13", 4, "btp"]])
	la("BTP sẵn còn nhận: 10 trừ đơn 11/11 và 12/11 (trước: 10, đơn trong đợt không trừ)", d["con_nhan"], 4)
	la("ô Refill của bếp còn đủ đợt", [(x["so"], x["tu"], x["den"]) for x in d["refill"]], [(20, "2026-11-11", "2026-11-17")])
	# Pancake lỗi: trước bản này ba ô hiện "?" theo đợt; nay đợt không dính tới web nên số vẫn rõ.
	d = t646._chay(t646.Kho([ro], kb), btp.bang_btp, t646._tinh_that(don=[], loi=True))["dong"][0]
	la("Pancake lỗi: ba ô vẫn theo phiếu và BTP sẵn", [x[1:] for x in d["web"]], [[3, "phieu"], [4, "btp"], [4, "btp"]])


@ca("v723 thẻ web tab Đặt bánh trước: bánh chỉ có đợt Refill (BTP sẵn 0) không lên web; bánh có đợt trùm ngày mai theo Có thể bán của phiếu, không kèm khoảng ngày của đợt")
def _the_web():
	m = t646.du_lieu_web()
	s = {x["ma"]: x for g in m["nhom"] for x in g["sizes"]}
	dung("Roman chỉ có đợt Refill: không lên web (trước: lên, còn 13 theo đợt)", "BAWC00068" not in s)
	ka = dict(t646.KANKIN, so_refill=10, refill_tu=D8(2026, 11, 11), refill_den=D8(2026, 11, 17))
	s = {x["ma"]: x for g in t646.du_lieu_web(kankin=ka)["nhom"] for x in g["sizes"]}
	la("Kankin: ngày mai theo phiếu (3), không có khoảng ngày đợt (trước: 10 theo đợt, chỉ chọn ngày trong đợt)",
		(s["BAWC00123"]["con"], s["BAWC00123"]["con_mai"], "refill" in s["BAWC00123"]), (3, 3, False))
	dung("không size nào mang khoảng ngày Refill", all("refill" not in x for g in t646.du_lieu_web(kankin=ka)["nhom"] for x in g["sizes"]))


@ca("v723 cửa nhận đơn web: ngày trong đợt Refill mà xa hơn 3 ngày tới thì nhắc nhận trong 3 ngày tới (trước: nhận theo đợt); ngày kia theo BTP sẵn, quá số thì chặn")
def _cua_nhan():
	import frappe
	from vagabond import ton_don_web

	h = lambda ma, n: [{"variation_id": ma, "quantity": n}]
	with um.patch.object(ton_don_web, "bao_loi", lambda ng: None), um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True):
		r = t646._chay(t646.Kho([t646.ROMAN]), lambda: ton_don_web.kiem(h("BAWC00068", 2), "2026-11-15"), t646._tinh_that())
		dung("15/11 thuộc đợt nhưng sau 3 ngày tới: nhắc 3 ngày tới", len(r) == 1 and "nhận trong 3 ngày tới" in r[0])
		ka = dict(t646.KANKIN, so_btp=6, so_refill=10, refill_tu=D8(2026, 11, 11), refill_den=D8(2026, 11, 17))
		k = lambda n: t646._chay(t646.Kho([ka], {"KB-2026-11-11": [{"ma_hang": "BAWC00123", "da_dat": 2, "co_the_ban": 3}]}),
			lambda: ton_don_web.kiem(h("BAWC00123", n), "2026-11-12"), t646._tinh_that(don=[]))
		la("ngày kia 12/11 trong đợt: BTP sẵn 6 trừ 2 đơn ngày mai, đặt 4 nhận", k(4), [])
		la("đặt 5: chặn theo BTP sẵn (trước: nhận tới 10 theo đợt)", k(5), ["Kankin 16 ngày 12/11/2026 chỉ còn 4 cái, quý khách đang chọn 5 cái."])


@ca("v723 cửa giữ hàng lúc tạo đơn: không giữ suất Refill nữa; ngày mai trong đợt giữ theo Có thể bán của phiếu ngày mai như bánh thường")
def _giu():
	from vagabond import giu_ton_web as g

	h = [{"variation_id": "BAWC00068", "quantity": 1}]
	(n, giu), hoi = t646._giu_rf([], 1, ["P-1"], h, "2026-11-15")
	la("không giữ suất đợt, không hỏi đơn web theo đợt", (n, giu, hoi), ([], None, []))

	def moi(ctb):
		def sql(q, args=None, **kw):
			if "tabSingles" in q:
				return [("pancake_shop_id",)]
			if "tabKiem Banh Dong" in q:
				return [NS(ma_hang="A", ten_banh="Bánh A", co_the_ban=ctb, da_dat=2)]
			if "tabBTP Banh O Dong" in q:
				return [NS(ma_hang="A", ten_banh="Bánh A", so_decor=3, so_refill=10, refill_tu=D8(2026, 10, 15), refill_den=D8(2026, 10, 21))]
			if "tabVagabond Don Web" in q:
				return []
			raise AssertionError(q)
		return NS(db=NS(sql=sql))
	with um.patch.object(g, "hom_nay", lambda: D8(2026, 10, 14)):
		with um.patch.object(g, "frappe", moi(0)):
			la("ngày mai 15/10 trong đợt, phiếu hết: chặn (trước: bỏ qua, để đợt lo)", bool(g.kiem_va_giu([{"variation_id": "A", "quantity": 1}], "2026-10-15")[0]), True)
		with um.patch.object(g, "frappe", moi(1)):
			n, giu = g.kiem_va_giu([{"variation_id": "A", "quantity": 1}], "2026-10-15")
			la("phiếu còn 1: nhận và giữ theo phiếu", (n, giu["dong"]), ([], {"A": 1}))


@ca("v723 phép con_btp: web bỏ đợt (rf rỗng) thì đơn trong khoảng đợt đã trừ BTP sẵn, KHÔNG trừ thêm phần vượt của đợt lần hai")
def _khong_tru_hai_lan():
	from vagabond import ton_don_web as tw

	nay = D8(2026, 11, 19)
	btp = [Doi(ma_hang="BAWC00201", ten_banh="Tira 12", so_btp=10, so_decor=0, decor_da_lam=0)]
	# Đợt 5 bánh đã nhận 6 đơn (vượt 1); 6 đơn đó đều giao ngày mai 20/11, chưa làm.
	so = {"refill": {"BAWC00201": [{"tu": "2026-11-17", "den": "2026-11-23", "so": 5, "da_dat": 6, "con": -1}]}, "loi": ""}
	kb = [(D8(2026, 11, 20), [Doi(ma_hang="BAWC00201", da_dat=6, phat_sinh=0, cho_chot=0, sx=0)])]
	la("10 vỏ trừ 6 đơn chưa làm còn 4 (trước bản sửa: 3, trừ phần vượt lần hai)", tw.con_btp(btp, kb, nay, {}, so, {})["BAWC00201"][0], 4)
	dot = {"BAWC00201": [{"id": "d1", "so": 5, "tu": D8(2026, 11, 17), "den": D8(2026, 11, 23)}]}
	la("đường cũ (đợt web còn dùng): đơn trong đợt không trừ, chỉ trừ 1 phần vượt", tw.con_btp(btp, kb, nay, dot, so, {})["BAWC00201"][0], 9)


@ca("v723 đối chiếu đơn web với Pancake: đơn dời ngày vào khoảng đợt Refill không còn bị coi là đơn của đợt")
def _doi_chieu():
	import frappe
	from vagabond import doi_chieu_don_web as dc

	goi = []
	with um.patch.object(frappe, "get_single", lambda t: Doi(dong=[Doi(t646.ROMAN)]), create=True), \
			um.patch.object(rf, "tinh", lambda *a, **k: goi.append(1) or {"refill": {}, "loi": ""}):
		f = dc._la_refill(t646.HN)
	la("15/11 trong đợt: không phải ngày của đợt", f("BAWC00068", D8(2026, 11, 15)), False)
	la("không cần đếm Pancake cho đợt", goi, [])


@ca("v723 một nguồn: mọi đường của web lấy đợt qua refill.hieu_luc_web, không gọi thẳng hieu_luc_tu_dong")
def _mot_nguon():
	for tep in ("ton_don_web.py", "giu_ton_web.py", "doi_chieu_don_web.py", "kiem_banh.py", "btp.py"):
		ma = io.open(os.path.join(GOC, tep), encoding="utf-8").read()
		la("%s không gọi hieu_luc_tu_dong" % tep, len(re.findall(r"hieu_luc_tu_dong\(", ma)), 0)
		dung("%s đi qua hieu_luc_web" % tep, "refill.hieu_luc_web(" in ma)
