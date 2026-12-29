"""v1164 tên và giá của một hàng khác không được chạy sang món này; Thu mua sửa được giá, tên hàng.

Thu mua báo 28/12/2026: ánh xạ máy dò nối nhầm tên hạng MK4 vào món hạng F50. Mỗi hoá đơn Thu mua đều sửa
lại đúng món, nhưng Gom yêu cầu mua vẫn theo ánh xạ: đơn F50 mang tên và giá của MK4, lại không sửa được.
Mọi tên, giá trong ca là giả.
"""

import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond import bang_gia_nhap as bg
from vagabond import dac_diem_hang as dd
from vagabond import gia_don_mua as gd
from vagabond import sua_don_mua as sd
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import X, _chot, _lua, _Po

F, M = "Bột trà mẫu F50", "Bột trà mẫu MOK4"


@ca("v1164 tên hàng là món nào: hoá đơn mới hơn ánh xạ thắng; ánh xạ sửa sau, mã đã ngừng, thiếu mốc giờ thì theo ánh xạ")
def _theo_chung_tu():
	ax = [{"mst": "1", "ten": M, "ma": "TRA-F", "luc": "2026-07-01 10:00:00"}]
	def hd(ma, luc, ten=M, mst="1"):
		return {"mst": mst, "ten": ten, "ma": ma, "luc": luc}

	song = {"TRA-F", "TRA-M"}
	k = ("1", th.khoa(M))
	tro, dong = th.mon_theo_chung_tu(ax, [hd("TRA-M", "2026-12-17 08:00:00"), hd("TRA-F", "2026-06-01 08:00:00")], song)
	la("hoá đơn mới hơn: tên là của món người đã chọn, dòng cũ cũng theo", (tro[k], dong), ("TRA-M", ["TRA-M", "TRA-M"]))
	tro, dong = th.mon_theo_chung_tu([dict(ax[0], luc="2026-12-20 10:00:00")], [hd("TRA-M", "2026-12-17 08:00:00")], song)
	la("người sửa ánh xạ sau hoá đơn: theo ánh xạ", (tro[k], dong), ("TRA-F", ["TRA-F"]))
	tro, dong = th.mon_theo_chung_tu(ax, [hd("TRA-CU", "2026-12-17 08:00:00")], song)
	la("hoá đơn mang mã đã ngừng, đã gom: theo ánh xạ", (tro[k], dong), ("TRA-F", ["TRA-F"]))
	la("thiếu mốc giờ: theo ánh xạ", th.mon_theo_chung_tu(ax, [hd("TRA-M", "")], song)[1], ["TRA-F"])
	la("nhà khác cùng tên thì không dính", th.mon_theo_chung_tu(ax, [hd("TRA-M", "2026-12-17", mst="2")], song), ({k: "TRA-F"}, ["TRA-M"]))
	la("hai ánh xạ cùng tên: theo dòng sửa sau", th.mon_theo_chung_tu([dict(ax[0], ma="A"), dict(ax[0], ma="B", luc="2026-08-01")], [], song)[0], {k: "B"})
	tro, dong = th.mon_theo_chung_tu(ax, [hd("TRA-M", "2026-12-17"), hd("TRA-F", "2026-12-10")], song)
	la("một tên chia nhiều món (nến số): mỗi dòng giữ món của nó", dong, ["TRA-M", "TRA-F"])


@ca("v1164 đọc hạng trong tên: MOK4 là MK4, GM50 là F50, F50 khác MOK4; quy cách, số thùng, 100%, thuế không phải hạng")
def _hang():
	for a, b in ((F, M), ("Bột mì số 8", "Bột mì mẫu số 13 25kg"), ("Chocolate đen 70,5%", "Socola mẫu 54,5% 2.5kg")):
		dung("khác hạng: %s, %s" % (a, b), th.khac_hang(a, b))
	for a, b in (("Trà MK4", M), (F, "Trà mẫu GM50"), (F, "Trà mẫu 1kg"), ("Kem sữa", "Kem mẫu 35% 1L"), ("Bơ lạt 82%", "Bơ mẫu 84% 5*2kg"),
			("Nến số 5", "Nến số 5 T12 H50"), ("Lon 400 ml", "Lon mẫu 820g x12"), ("Puree dâu 100%", "Dâu nghiền mẫu 10% đường"),
			("Bột mì số 13", "BỘT MÌ MẪU 13 PR 25KG TX 06"), ("Sữa 3,5% béo", "Sữa mẫu 3,5% VAT 8%"), ("", M), (None, None)):
		dung("không kết luận: %s, %s" % (a, b), not th.khac_hang(a, b))


def _o(ten, gia, khac=0, ngay="2026-12-01"):
	return {"ten": ten, "ncc": "A", "dvt": "Kg", "he_so": 1000.0, "gia": gia, "ngay": ngay, "khac_hang": khac}


@ca("v1164 tên khác hạng không tự điền, giá chung bị lẫn thì lấy lại giá đúng hạng; không có thì để trống chứ không lấy giá sai")
def _mac_dinh():
	sai, dg = _o(M, 300, 1, "2026-12-17"), _o(F, 190)
	la("bỏ tên khác hạng dù mua gần hơn", th.mac_dinh([sai, dg], "A")["ten"], F)
	la("chỉ có tên khác hạng: không đoán", th.mac_dinh([sai], "A"), None)
	la("giá chung là giá của hạng kia", [th.gia_chung_dung(300, x) for x in ([sai, dg], [sai], [dg], [])], [190.0, 0.0, 300.0, 300.0])
	la("giá chung đúng thì giữ", (th.gia_chung_dung(195, [sai, dg]), th.gia_chung_dung(190, [sai, dg])), (195.0, 190.0))
	la("người chọn tay tên khác hạng: đúng giá của tên đó", th.gia_mot_don_vi_kho(sai, [sai, dg], 190), 300.0)


@ca("v1164 Chốt: giá Thu mua sửa tay vào đơn, theo từng phần; giá hỏng thì từ chối; Không ghi tên hàng tới được đơn")
def _chot_gia():
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "ten": X, "ncc": "A", "gia": 95}])
	la("giá sửa theo hộp", (r.get("loi"), [(x.qty, x.uom, x.rate) for x in don[0].items]), (None, [(6.0, "Hộp", 95000)]))
	for hong in (0, -5, "abc", 1e13):
		r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "gia": hong}])
		dung("từ chối giá %s, không lập đơn" % hong, "Giá mua của món" in r.get("loi", "") and not don)
	r, don, _ = _chot([{"ma": "KEM", "sl": 6000, "khong_ten": 1}])
	la("hook điền tên hàng bỏ qua món này", (r.get("loi"), don[0].flags.get("vgb_khong_ten"), don[0].items[0].get("vgb_hang_mua")), (None, ("KEM",), None))
	d = _Po(docstatus=0, supplier="A", flags={"vgb_khong_ten": ("KEM",)}, items=[_Po(item_code="KEM")])
	d["is_new"] = lambda: True
	with um.patch.object(th, "lua_chon", lambda m: _lua()):
		th.dien_don_mua(d)
	la("để trống", d["items"][0].get("vgb_hang_mua"), None)
	lua = {"KEM": [dict(_lua()["KEM"][0], gia=105.0, khac_hang=1)]}
	_r, don, _ = _chot([{"ma": "KEM", "sl": 6000}], lua=lua)
	la("giá chung là giá hạng khác: đơn không mang giá đó", don[0].items[0].rate, None)


@ca("v1164 đơn giá 0 không điền giá lần mua hàng khác hạng; Bảng giá nhập không nhận giá đó")
def _gia_khac():
	lan = [{"ncc": "A", "ngay": "2026-12-17", "luc": "1", "gia": 300, "khac_hang": True}, {"ncc": "B", "ngay": "2026-12-01", "luc": "1", "gia": 190}]
	la("lần đúng hạng dù của nhà khác", gd.chon_lan(lan, "A")["gia"], 190)
	la("không còn lần nào", gd.chon_lan(lan[:1], "A"), None)
	with um.patch.object(th, "ten_de_so", lambda m: {"TRA-F": F}):
		doc = _Po(posting_date="2026-12-17", bill_no="1", supplier="A", items=[_Po(item_code="TRA-F", ten_hang_ncc=M, uom="Kg", conversion_factor=1000, rate=3000)])
		la("bỏ qua, ghi lý do", bg._chay(doc)["bo_qua"], {bg.BO_KHAC_HANG: 1})


class _Dm(_Po):
	pass


def _sua(gia, ten="", cu=300000, hang=M, lien=(), gui=None, bao_bi=False, nho={"Nhãn hiệu": "Mẫu"}, tra=None, **o):
	"""Chạy thật sua_don_mua.sua trên đơn giả. Trả (lỗi, dòng, các bước đã chạy)."""
	r = _Dm(name="R1", idx=1, item_code="TRA-F", uom="Kg", conversion_factor=1000, stock_uom="Gram", rate=cu, price_list_rate=150000,
		margin_type="Amount", margin_rate_or_amount=110000, vgb_hang_mua=hang, vgb_dac_diem="Nhãn hiệu: Cũ", description=th.mo_ta_moi("Ghi chú", hang))
	d, buoc = _Dm(name="PO-1", docstatus=1, status="To Receive and Bill", supplier="A", items=[r], flags=_Dm()), []
	d["add_comment"] = lambda loai, chu: buoc.append(("ghi chú", chu))
	d.update(o)
	with um.patch.object(sd, "_quyen", lambda: None), um.patch.object(sd, "_lien", lambda x: list(lien)), \
			um.patch.object(sd, "_ghi_don_da_xac_nhan", lambda x: buoc.append("ghi")), um.patch.object(sd.frappe, "get_doc", lambda *a, **k: d), \
			um.patch.object(sd.frappe.db, "sql", lambda q, *a, **k: buoc.append("khoá") or [("PO-1",)] if "for update" in q else []), \
			um.patch.object(sd.frappe.utils, "fmt_money", lambda v, precision=0: "%.0f" % v, create=True), \
			um.patch.object(sd.frappe.utils, "escape_html", lambda x: x, create=True), \
			um.patch.object(dd, "tinh", lambda ds: ["Nhãn hiệu: %s" % ((x["nguoi"] or {}).get("Nhãn hiệu") or x["hang"]) if x["hang"] else "" for x in ds]), \
			um.patch.object(dd, "qc_bao_bi", lambda m: {"TRA-F": "10x10 mm"} if bao_bi else {}), \
			um.patch.object(dd, "nho", lambda *a: buoc.append(("nhớ",) + a) or nho), \
			um.patch.object(th, "lua_chon", lambda m: {"TRA-F": [_o(F, 190), dict(_o("Tên nhà khác", 5), ncc="B")]}):
		try:
			kq = sd.sua("PO-1", "R1", gia, ten, gia_cu=300000, ten_cu=M, dac_diem=gui)
			if tra is not None:
				tra.update(kq)
			return "", r, buoc
		except Exception as e:
			return str(e), r, buoc


@ca("v1164 sửa giá, tên hàng trên đơn đã xác nhận: khoá đơn trước, đủ ô giá, mô tả đổi theo, để lại ghi chú")
def _sua_don():
	loi, r, buoc = _sua(190000, F)
	la("không lỗi, khoá trước khi ghi", (loi, buoc[:2]), ("", ["khoá", "ghi"]))
	la("giá, không còn phần chênh cũ", (r.rate, r.price_list_rate, r.margin_type, r.margin_rate_or_amount), (190000.0, 190000.0, "", 0))
	la("tên, mô tả gửi nhà cung cấp", (r.vgb_hang_mua, M in r.description, "Ghi chú" in r.description), (F, False, True))
	dung("ghi chú nói từ giá nào sang giá nào", "300000" in buoc[2][1] and "190000" in buoc[2][1])
	la("đổi hàng thì nhãn hiệu cũ không sót lại", (r.vgb_dac_diem, [b for b in buoc if b[0] == "nhớ"]), ("Nhãn hiệu: " + F, []))
	loi, r, _b = _sua(190000, "")
	la("bỏ tên hàng thì bỏ luôn ba dòng", r.vgb_dac_diem, "")
	with um.patch.object(dd, "tinh", lambda ds: ["" for _x in ds]), um.patch.object(dd, "qc_bao_bi", lambda m: {}), um.patch.object(sd, "_quyen", lambda: None), um.patch.object(sd, "khoa_vi", lambda d: ""), \
			um.patch.object(sd.frappe, "get_doc", lambda *a, **k: _Dm(name="PO-1", supplier="A", items=[r])), \
			um.patch.object(th, "lua_chon", lambda m: {"TRA-F": [_o(F, 190), dict(_o("Tên nhà khác", 5), ncc="B")]}):
		la("hộp sửa chỉ đưa tên của đúng nhà cung cấp, giá theo Kg", [(x["ten"], x["gia"]) for x in sd.xem("PO-1", "R1")["hang"]], [(F, 190000.0)])
		with um.patch.object(th, "lua_chon", lambda m: {"TRA-F": [dict(_o(F, 190), gia=33.3333 / 1000)]}):
			la("giá nhiều số lẻ: máy chủ không làm tròn trước (Codex #1162)", sd.xem("PO-1", "R1")["hang"][0]["gia"], 33.3333)
		ax = lambda *t: [_Dm(charge_type=k, account_head=tk, rate=m, included_in_print_rate=g, add_deduct_tax="Add") for k, tk, m, g in t]  # noqa: E731
		for ten, thue, rieng, mong in (
				("chưa gồm VAT", ax(("On Net Total", "1331", 8, 0)), "", (0, 190000.0)),
				("đã gồm VAT 8%: quy ra giá có thuế", ax(("On Net Total", "1331", 8, 1)), "", (1, 205200.0)),
				("món có mức riêng 10%", ax(("On Net Total", "1331", 0, 1)), '{"1331": 10}', (1, 209000.0)),
				("món có mức riêng 0%", ax(("On Net Total", "1331", 8, 1)), '{"1331": 0}', (1, 190000.0)),
				("kèm phí cộng ngoài", ax(("On Net Total", "1331", 8, 1), ("Actual", "phí", 0, 0)), "", (1, 205200.0)),
				("thuế tính chồng dòng trước: không đoán giá", ax(("On Previous Row Total", "1331", 8, 1)), "", (1, 0.0))):
			r["item_tax_rate"] = rieng
			for tien, he in (("VND", 1), (None, 1), ("USD", 0)):
				with um.patch.object(sd.frappe, "get_doc", lambda *a, **k: _Dm(name="PO-1", supplier="A", company="CT", currency=tien, items=[r], taxes=thue)), \
						um.patch.object(sd.frappe, "get_cached_value", lambda dt, n, o: "VND", create=True):
					x = sd.xem("PO-1", "R1")
					la("%s, đơn %s" % (ten, tien), (x.get("gom"), x["hang"][0]["ten"], x["hang"][0]["gia"]), (mong[0], F, mong[1] * he))
	la("bỏ tên hàng", (loi, r.vgb_hang_mua, "Hàng đặt" in r.description), ("", "", False))


@ca("v1183 đơn đã xác nhận: chỉ sửa giá thì không đụng ba dòng; sửa ba ô thì ghi dòng và nhớ cho đơn sau; bao bì thì không nhớ")
def _sua_dac_diem():
	gui = '{"Nhãn hiệu":["Cũ","Mẫu"],"Xuất xứ":["","Nhật Bản"]}'
	loi, r, buoc = _sua(190000, M)
	la("chỉ sửa giá", (loi, r.vgb_dac_diem, [b[0] for b in buoc if b[0] == "nhớ"]), ("", "Nhãn hiệu: Cũ", []))
	loi, r, buoc = _sua(300000, M, gui=gui)
	la("giá, tên giữ nguyên mà vẫn lưu", (loi, r.vgb_dac_diem, r.rate), ("", "Nhãn hiệu: Mẫu", 300000.0))
	la("nhớ đúng nhà cung cấp, đúng tên", [b[1:3] for b in buoc if b[0] == "nhớ"], [("A", M)])
	dung("ghi chú có dòng mới", any(b[0] == "ghi chú" and "Nhãn hiệu: Mẫu" in b[1] for b in buoc))
	loi, r, buoc = _sua(300000, M, gui='{"Nhãn hiệu":["Của lúc trước","Mẫu"]}')
	dung("người khác vừa sửa đúng ô đó thì không ghi đè: " + loi, "Nhãn hiệu vừa có người sửa thành \"Cũ\"" in loi and buoc == ["khoá"] and r.vgb_dac_diem == "Nhãn hiệu: Cũ")
	for nho, mong in (({"Xuất xứ": "Nhật Bản"}, 1), (None, 0)):
		tra = {}
		loi, r, buoc = _sua(300000, M, gui=gui, nho=nho, tra=tra)
		la("báo có nhớ được cho đơn sau không", (loi, tra["nho"], r.vgb_dac_diem), ("", mong, "Nhãn hiệu: Mẫu"))
	loi, r, buoc = _sua(300000, M, gui=gui, bao_bi=True)
	la("bao bì", (loi, r.vgb_dac_diem, buoc), ("", "Nhãn hiệu: Cũ", ["khoá"]))
	loi, r, buoc = _sua(300000, M, gui="[")
	dung("gửi hỏng: " + loi, "chưa đọc được" in loi and "ghi" not in buoc)
	loi, r, buoc = _sua(300000, M, gui=gui, lien=[("phiếu nhập", "PN-1")])
	dung("có phiếu nhập thì không nhớ, không ghi: " + loi, "PN-1" in loi and buoc == ["khoá"])


@ca("v1164 CỔNG CHẶN sửa đơn mua: đã có phiếu nhập, hoá đơn, phiếu trả trước, đơn đóng, giá hỏng, tên lạ, người khác vừa sửa thì không ghi gì")
def _sua_chan():
	for ten, kq, co in (("có phiếu nhập", _sua(1, F, lien=[("phiếu nhập", "PN-1")]), "phiếu nhập PN-1"), ("đã huỷ", _sua(1, F, docstatus=2), "đã huỷ"),
			("đã đóng", _sua(1, F, status="Closed"), "đã đóng"), ("giá 0", _sua(0, F), "lớn hơn 0"), ("giá chữ", _sua("x", F), "lớn hơn 0"),
			("giá vô hạn", _sua("inf", F), "lớn hơn 0"), ("tên bịa", _sua(1, "Bịa"), "không còn trong danh sách"),
			("tên của nhà cung cấp khác", _sua(1, "Tên nhà khác"), "không còn trong danh sách"),
			("người khác vừa sửa giá", _sua(1, F, cu=250000), "vừa có người sửa"), ("người khác vừa sửa phần lẻ", _sua(1, F, cu=300000.004), "vừa có người sửa"), ("người khác vừa đổi tên", _sua(1, F, hang=F), "vừa có người sửa")):
		dung("%s: %s" % (ten, kq[0]), co in kq[0] and "ghi" not in kq[2])
	la("chưa nối gì thì sửa được, nháp cũng vậy", [sd.ly_do_khoa({"docstatus": x, "status": "Draft"}, []) for x in (0, 1)], ["", ""])


@ca("v1164 màn Gom và đơn mua (node): đổi, bỏ tên hàng; giá sửa tay đi vào tiền tạm tính và đơn; hộp sửa kiểm giá rồi mới gửi")
def _man():
	t = Path(__file__).resolve().parent / "hanh_vi" / "sua_gia_mua_1164.js"
	r = subprocess.run(["node", str(t)], capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or r.stdout)[-600:], r.returncode, 0)


@ca("v1164 nguyên app (node): bấm Sửa ở dòng đơn mua, chọn tên, Lưu; Gom yêu cầu mua sửa giá rồi Chốt; số gửi máy chủ đúng")
def _nguyen_app():
	t = Path(__file__).resolve().parent / "gia_lap_trang.js"
	r = subprocess.run(["node", str(t), "--sua-gia-mua"], capture_output=True, text=True, timeout=60)
	la("node: " + (r.stderr or r.stdout)[-600:], r.returncode, 0)
