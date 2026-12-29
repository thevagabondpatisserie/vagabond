# -*- coding: utf-8 -*-
"""v1073 công thức hộp bánh theo mùa ghi được bánh con (anh Việt chọn trên thẻ 26/12/2026).

Hộp Tết trước đây chỉ ghi được hộp, túi nên giá vốn thiếu bánh. Ngoại lệ hẹp của QT-32: chỉ bánh
đã khai ở Định mức của đúng hộp đó. Bánh con trừ bằng chính cái bánh, ở kho nhập hộp.
Dữ liệu giả cùng dạng.
"""

import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import bao_bi_sx as B  # noqa: E402
from vagabond import cong_thuc as ct  # noqa: E402
from vagabond import de_xuat_cong_thuc as dx  # noqa: E402
from vagabond import hop_qua as hq  # noqa: E402
from vagabond import nguyen_lieu_ke_hoach as nk  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALES = "Kho Sales Thử - TV"
NL = "Pastry - Nguyên liệu - TV"
TP = "Pastry - Thành phẩm - TV"
HOP, B1, B2, LA = "BASS90001", "BASS90011", "BASS90012", "BASS90099"
DM = [{"ma_hop": HOP, "ma_banh": B1}, {"ma_hop": HOP, "ma_banh": B2}, {"ma_hop": HOP, "ma_banh": HOP},
	{"ma_hop": HOP, "ma_banh": "CCDC90002"}, {"ma_hop": HOP, "ma_banh": "DVMV90001"}]


def _khai():
	def doc(dt, filters=None, **k):
		assert dt == "Vagabond Mua Vu Dinh Muc" and filters["parenttype"] == "Vagabond Mua Vu", (dt, filters)
		return [Doi(d) for d in DM if d["ma_hop"] in filters["ma_hop"][1]]
	return um.patch.object(frappe, "get_all", doc, create=True)


@ca("v1073 bánh con của hộp: một nguồn Định mức; món thường, mã trống thì rỗng; hộp không chứa chính nó")
def _nguon():
	with _khai():
		la("hộp", hq.banh_con_cua_hop(HOP), {B1, B2})
		la("món thường", hq.banh_con_cua_hop(B1), set())
		la("trống", (hq.banh_con_cua_hop(None), hq.banh_con_theo_hop([])), (set(), {}))
	la("gộp mã hai dòng, bỏ dòng rác", hq.gom_banh([{"ma": B1, "ten": "Bánh Một", "sl": 1, "dvt": "Cái"},
		{"ma": B1, "sl": 1}, {"ma": "", "sl": 3}, {"ma": B2, "sl": 0}]), [{"ma": B1, "ten": "Bánh Một", "sl": 2.0, "dvt": "Cái"}])


@ca("v1073 cổng QT-32: công thức hộp chỉ nhận bánh đã khai Định mức; bánh khác, công cụ và món thường vẫn bị chặn")
def _chan():
	nem = []

	def chay(mon, ma):
		nem.clear()
		with _khai(), um.patch.object(dx, "ngoai_nhom", lambda cac, bao_bi=False: [(m, m) for m in sorted(cac) if not m.startswith("NVLT")]), \
				um.patch.object(dx, "chan_ngoai_nhom", lambda loi: nem.extend(loi)):
			ct._chan_nhom(mon, ma)
		return list(nem)

	la("hộp với bánh đã khai và nguyên liệu", chay(HOP, [B1, B2, "NVLT90001", None]), [])
	r = chay(HOP, [B1, LA])
	la("bánh chưa khai bị chặn, bánh đã khai thì không", (r[0].startswith(LA), any(x.startswith(B1) for x in r)), (True, False))
	dung("chỉ đúng chỗ khai", "Định mức" in r[-1] and "Kiểm bánh theo mùa" in r[-1])
	dung("công cụ vẫn bị chặn", chay(HOP, ["CCDC90001"])[0].startswith("CCDC90001"))
	# Codex PR 1053: Định mức nhận mã bất kỳ, công cụ và dịch vụ lỡ khai vào đó vẫn bị chặn.
	r = chay(HOP, [B1, "CCDC90002", "DVMV90001"])
	la("mã không phải bánh nằm trong Định mức vẫn bị chặn", (r[0][:9], r[1][:9], len(r)), ("CCDC90002", "DVMV90001", 3))
	dung("món khác không nhờ được Định mức của hộp", chay(LA, [B1])[0].startswith(B1))


@ca("v1073 dòng bánh con trong công thức: không phân rã, bỏ công thức con; dòng khác giữ nguyên; bản đã huỷ không đụng")
def _co():
	def bom(ds=0, mon=HOP):
		return Doi(docstatus=ds, item=mon, items=[
			Doi(item_code=B1, do_not_explode=0, bom_no="BOM-CON", is_phantom_item=1),
			Doi(item_code=LA, do_not_explode=0, bom_no="BOM-LA", is_phantom_item=0)])
	with _khai():
		d = bom()
		hq.giu_dong_banh_con(d)
		la("bánh con", (d["items"][0].do_not_explode, d["items"][0].bom_no, d["items"][0].is_phantom_item), (1, "", 0))
		la("dòng khác", (d["items"][1].do_not_explode, d["items"][1].bom_no), (0, "BOM-LA"))
		for x in (bom(ds=2), bom(mon=LA)):
			hq.giu_dong_banh_con(x)
			la("không đụng", x["items"][0].bom_no, "BOM-CON")
	from vagabond import hooks
	h = hooks.doc_events["BOM"]["before_validate"]
	la("hook chạy cuối, sau luật điểm bán", h[-1], "vagabond.hop_qua.giu_dong_banh_con")


@ca("v1073 kho trừ bánh con: về kho nhập hộp kể cả kho Thành phẩm bếp; kho người chọn và luồng kho dở dang giữ nguyên")
def _kho():
	bao, tin = [], []

	def lenh(fg, skip=1, wip=0, nguon=NL):
		d = Doi(docstatus=0, production_item=HOP, fg_warehouse=fg, skip_transfer=skip, from_wip_warehouse=wip, required_items=[
			Doi(item_code=B1, source_warehouse=nguon), Doi(item_code="NVLT90001", source_warehouse=NL)])
		with _khai(), um.patch.multiple(B, _bo_loc_bao_bi=lambda ma: (lambda m: False), _ten_ma=lambda ds: ", ".join(ds), _thieu_cua_phieu=lambda *a: []):
			bao.append(B._dat_kho_lenh(d))
		return [x.source_warehouse for x in d.required_items]
	la("nhập Kho Sales", lenh(SALES), [SALES, NL])
	la("nhập kho Thành phẩm bếp", lenh(TP), [TP, NL])
	la("báo đúng dòng đã đổi", bao, [[(B1, NL, SALES)], [(B1, NL, TP)]])
	la("kho trống", lenh(SALES, nguon=None), [SALES, NL])
	la("người chọn kho khác", lenh(SALES, nguon="Kho Khác Thử - TV"), ["Kho Khác Thử - TV", NL])
	la("người chọn kho Thành phẩm", lenh(SALES, nguon=TP), [TP, NL])
	la("qua kho dở dang", lenh(SALES, skip=0), [NL, NL])

	def phieu(tp, skip=1, wip=0, mon=HOP):
		d = Doi(docstatus=0, purpose="Manufacture", work_order="LSX-THU-1", items=[
			Doi(item_code=B1, s_warehouse=NL), Doi(item_code="NVLT90001", s_warehouse=NL),
			Doi(item_code=mon, t_warehouse=tp, is_finished_item=1)])
		w = {"skip_transfer": skip, "from_wip_warehouse": wip, "source_warehouse": NL}
		with _khai(), um.patch.multiple(B, _bo_loc_bao_bi=lambda ma: (lambda m: False), _ten_ma=lambda ds: ", ".join(ds), _thieu_cua_phieu=lambda *a: []), \
				um.patch.object(frappe.db, "get_value", lambda dt, ten, cot, **k: {c: w[c] for c in cot}, create=True), \
				um.patch.object(frappe, "msgprint", lambda c, **k: tin.append(c), create=True):
			B.phieu_dat_kho(d)
		return [x.get("s_warehouse") for x in d["items"]]
	la("phiếu, Kho Sales", phieu(SALES), [SALES, NL, None])
	la("phiếu, kho Thành phẩm bếp", phieu(TP), [TP, NL, None])
	dung("máy báo mã và kho đã đổi", len(tin) == 2 and B1 in tin[1] and TP in tin[1])
	la("phiếu qua kho dở dang", phieu(TP, wip=1), [NL, NL, None])
	la("phiếu món thường", phieu(TP, mon=LA), [NL, NL, None])


@ca("v1073 kế hoạch có cả bánh con và hộp: nguyên liệu bánh con chỉ xin một lần, ở lệnh của bánh con")
def _ke_hoach():
	def cong():
		return {"BOM-H": {"so_ra": 1, "dong": [{"ma": B1, "sl": 2, "bom": ""}, {"ma": "NVLT90002", "sl": 1, "bom": ""}]},
			"BOM-B": {"so_ra": 1, "dong": [{"ma": "NVLT90001", "sl": 10, "bom": ""}]}}
	goc = [(HOP, "BOM-H"), (B1, "BOM-B")]
	viec = [{"ma": HOP, "bom": "BOM-H", "sl": 5}, {"ma": B1, "bom": "BOM-B", "sl": 10}]

	def can(c):
		return {k[0]: v["can"] for k, v in nk.no_cong_thuc(viec, c, {B1: "BOM-B"}, {HOP: "pastry", B1: "pastry"}, {}).items()}
	la("chưa bỏ thì nhân đôi", can(cong())["NVLT90001"], 200.0)
	c = cong()
	nk.bo_banh_con(c, goc, {HOP: {B1}})
	la("bỏ rồi: một lần, nguyên liệu riêng của hộp còn", can(c), {"NVLT90001": 100.0, "NVLT90002": 5.0})


@ca("v1073 màn sửa công thức: nút Thêm bánh trong hộp điền đúng số cho mẻ, không vẽ lại ô đang gõ, đọc hỏng vẫn dùng được màn")
def _man():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "cong_thuc_hop_1073.js")],
		capture_output=True, text=True, cwd=os.path.dirname(GOC))
	la("màn thật: " + r.stdout + r.stderr, r.returncode, 0)
