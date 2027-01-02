"""v718 trên ERPNext thật: gắn dòng sao kê cho bút toán tay, bỏ gắn, và màn Sao kê chưa có chứng từ.

Bản giả không thấy được cách lõi phân bổ một bút toán chạm HAI tài khoản ngân hàng vào dòng sao
kê của từng tài khoản (allocate_payment_entries đọc sổ cái), cũng không thấy lõi gỡ phần đối
chiếu khi huỷ bút toán. Ca dựng hai tài khoản ngân hàng công ty GIẢ (một đồng bộ sao kê, một
không), bút toán và sao kê của riêng ca, trong điểm lưu của bench.

Không đọc, không sửa bản ghi thật (Codex #654, luật bench #592). Mã đang kiểm có ba nguồn đọc
TOÀN HỆ; `_DongBo` thay cả ba bằng nguồn của riêng ca và ghi lại mọi lần nguồn toàn hệ bị gọi:
  - danh sách tài khoản ngân hàng công ty (sao_ke_cho.bank_account_cong_ty): chỉ tài khoản của ca;
  - "dòng sao kê này đang thuộc chứng từ nào" (ban_hang._gd_co_chu_toan_he, đọc hoá đơn bán, phiếu
    thu chi của cả hệ): trả theo bảng của ca, và chỉ nhận dòng sao kê thuộc tài khoản của ca;
  - bảng tài khoản ảo của điểm bán (doi_soat_ck.bang_dau_he): bảng rỗng.
Ra khỏi `_DongBo`, ca chốt "không nguồn toàn hệ nào bị gọi". Luật "đã có chủ thì chặn" có ca
thuần riêng (thu_sao_ke_but_toan_718.py); ở đây chỉ kiểm cửa gắn dừng cả lượt khi nguồn báo có chủ.

Cổng kế toán (H10.5): gắn sao kê KHÔNG ghi sổ. Ca đối chiếu sổ cái của bút toán trước và sau khi
gắn, bỏ gắn: đúng tài khoản, đúng chiều Nợ/Có, đúng số tiền, không thêm bớt dòng nào. Bút toán do
kế toán lập và ghi sổ ở màn Bút toán (but_toan.tao, but_toan.ghi_so) như trước bản này.
"""
import json
import unittest.mock as um

import frappe
from frappe.utils import flt, today

from vagabond import but_toan as bt
from vagabond import but_toan_sao_ke as bsk
from vagabond import doi_soat_sepay as dss
from vagabond import sao_ke_cho
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cau_loi, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _hai_tk():
	"""Hai tài khoản ngân hàng công ty giả, mỗi cái một tài khoản sổ cái riêng."""
	goc = _tk_ngan_hang(cong_ty())
	return _tai_khoan_cong_ty_moi(goc), _tai_khoan_cong_ty_moi(goc)


class _DongBo(object):
	"""Cách ly ca khỏi dữ liệu thật: xem đầu tệp.

	dong_bo: tài khoản của ca được coi là đang đồng bộ sao kê. cua_ca: mọi tài khoản của ca.
	chu: {tên dòng sao kê: câu nói ai đang giữ} mà ca muốn nguồn "đã có chủ" trả về."""

	def __init__(self, dong_bo, cua_ca):
		self.ba, self.cua_ca, self.chu, self.ngoai = list(dong_bo), list(cua_ca), {}, []
		self.hoa_don = ()  # v1396: hoá đơn bán của ca; câu đọc thật vẫn chạy, chỉ trong các tên này

	def _bank_account(self):
		return frappe.get_all("Bank Account", filters={"name": ["in", [b.name for b in self.cua_ca]]},
			fields=["name", "account", "bank", "bank_account_no", "disabled", "company"], order_by="name", limit_page_length=0)

	def _chu(self, gds, *a, **k):
		ten = sorted({str(g.get("ten") or "") for g in gds or [] if g.get("ten")})
		cua = set(frappe.get_all("Bank Transaction", filters={"name": ["in", ten or [""]],
			"bank_account": ["in", [b.name for b in self.cua_ca]]}, pluck="name", limit_page_length=0))
		la_ = [t for t in ten if t not in cua]
		if la_:
			self.ngoai.append("hỏi chủ của %d dòng sao kê ngoài ca" % len(la_))
		return {t: self.chu[t] for t in ten if t in cua and t in self.chu}

	def _get_all(self, doctype, *a, **k):
		loc = k.get("filters") if "filters" in k else (a[0] if a else None)
		if doctype == "Bank Account" and isinstance(loc, dict) and "is_company_account" in loc and "name" not in loc:
			self.ngoai.append("đọc mọi tài khoản ngân hàng công ty")
		return self._get_all_that(doctype, *a, **k)

	def __enter__(self):
		from vagabond import ban_hang, doi_soat_ck, khop_cong_no, may_soan_sao_ke

		nhan = {b.name: "KT · %s" % str(b.bank_account_no)[-4:] for b in self.ba}
		chip = [{"ma": b.name, "nhan": nhan[b.name], "ten_day_du": "Ngân hàng kiểm thử"} for b in self.ba]
		self._get_all_that = frappe.get_all
		no_that, so_that = khop_cong_no.dang_no, khop_cong_no.theo_so
		self.v = [um.patch.object(dss, "nhan_tai_khoan", lambda: (dict(nhan), list(chip), [])),
			um.patch.object(sao_ke_cho, "tk_cong_ty", lambda: {b.name for b in self.ba}),
			um.patch.object(sao_ke_cho, "bank_account_cong_ty", self._bank_account),
			um.patch.object(ban_hang, "_gd_co_chu_toan_he", self._chu),
			um.patch.object(dss, "chu_cua_giao_dich", lambda *a, **k: self.ngoai.append("hỏi chủ toàn hệ (chu_cua_giao_dich)") or {}),
			um.patch.object(doi_soat_ck, "bang_dau_he", lambda: doi_soat_ck.bang_dau({}, {})),
			# v1348: hoá đơn mua còn nợ đọc toàn hệ; ca nào cần thì tự thay bằng hoá đơn của ca.
			um.patch.object(may_soan_sao_ke, "_hoa_don_mua", lambda *a, **k: []),
			um.patch.object(khop_cong_no, "dang_no", lambda cty: no_that(cty, trong=self.hoa_don)),
			um.patch.object(khop_cong_no, "theo_so", lambda cty, so: so_that(cty, so, trong=self.hoa_don)),
			um.patch.object(frappe, "get_all", self._get_all)]
		for v in self.v:
			v.start()
		return self

	def __exit__(self, loai, *a):
		for v in self.v:
			v.stop()
		if loai is None:
			la("không nguồn toàn hệ nào bị gọi trong ca", self.ngoai, [])


def _sao_ke(ba, vao=0, ra=0, noi_dung="KIEM THAT 718"):
	g = frappe.get_doc({"doctype": "Bank Transaction", "date": today(), "bank_account": ba.name,
		"deposit": vao, "withdrawal": ra, "currency": "VND", "description": noi_dung,
		"reference_number": "KIEM-718-" + frappe.generate_hash(length=7),
		"transaction_id": "KIEM-718-" + frappe.generate_hash(length=12)})
	g.insert(ignore_permissions=True)
	_DA_TAO.append((g.doctype, g.name))
	g.submit()
	return g


def _but_toan(tk_no, tk_co, tien, dien_giai="Chuyển tiền giữa hai tài khoản KIEM THAT 718"):
	d = frappe.get_doc({"doctype": "Journal Entry", "voucher_type": "Journal Entry", "company": cong_ty(),
		"posting_date": today(), "user_remark": dien_giai, "accounts": [
			{"account": tk_no, "debit_in_account_currency": tien, "credit_in_account_currency": 0},
			{"account": tk_co, "debit_in_account_currency": 0, "credit_in_account_currency": tien}]})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	d.submit()
	return d


def _so_cai(ma):
	return sorted((r.account, flt(r.debit), flt(r.credit)) for r in frappe.get_all("GL Entry",
		filters={"voucher_type": "Journal Entry", "voucher_no": ma, "is_cancelled": 0}, fields=["account", "debit", "credit"]))


def _lien_ket(g, ma):
	g = frappe.get_doc("Bank Transaction", g.name)
	return g, [r for r in g.payment_entries if r.payment_document == "Journal Entry" and r.payment_entry == ma]


def _doi_chieu_khac(cua_ca):
	"""Số dòng đối chiếu của các dòng sao kê KHÔNG thuộc ca: phải giữ nguyên suốt ca."""
	return frappe.db.sql("select count(*) from `tabBank Transaction Payments` where parent not in %s",
		(tuple(cua_ca) or ("",),))[0][0]


def _nem(nhan, ham, co_chu):
	try:
		ham()
	except Exception as e:
		frappe.clear_messages()
		dung("%s: %s" % (nhan, cau_loi(e)), co_chu in cau_loi(e))
		return
	dung(nhan + ": phải bị chặn", False)


@ca("v718 bench: bút toán chuyển tiền giữa hai tài khoản gắn vào dòng sao kê tiền vào; gợi ý đúng một dòng; sổ cái giữ nguyên; bấm lại không gắn đôi; bỏ gắn trả dòng về")
def _gan_va_bo():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]):
		je = _but_toan(a.account, b.account, 200000000)
		g = _sao_ke(a, vao=200000000, noi_dung="CHUYEN TIEN NOI BO KIEM THAT 718")
		khac = _doi_chieu_khac([g.name])
		gl = _so_cai(je.name)
		la("sổ cái bút toán: Nợ tài khoản nhận, Có tài khoản chuyển", gl, sorted([(a.account, 200000000.0, 0.0), (b.account, 0.0, 200000000.0)]))

		sk = bsk.tinh(frappe.get_doc("Journal Entry", je.name))
		la("hai phía: tài khoản đồng bộ chưa gắn, tài khoản kia không cần gắn",
			[(p["tk"], p["chieu"], p["trang_thai"], p["gan_duoc"]) for p in sk["phia"]],
			[(a.account, "vao", "chua", 1), (b.account, "ra", "khong_dong_bo", 0)])
		la("gợi ý đúng dòng của ca", (sk["phia"][0]["goi_y"] or {}).get("name"), g.name)
		la("danh sách: chưa gắn", bsk.tom_tat_ds([{"name": je.name, "posting_date": today(), "docstatus": 1}]), {je.name: "chua"})
		dung("tin 08:00 và màn đang thấy dòng này", g.name in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		uv = bsk.ung_vien(je.name, a.account)
		la("màn chọn: thấy dòng của ca, dùng được, đủ tiền", [(r["name"], r["dung_duoc"], r["con_lai"]) for r in uv["rows"] if r["name"] == g.name],
			[(g.name, 1, 200000000.0)])
		la("màn chọn: cần gắn đúng số của phía", (uv["so_tien"], uv["chon_bo"]), (200000000.0, 1))
		bc = sao_ke_cho.but_toan_cho(g.name)
		la("gắn bút toán có sẵn: thấy bút toán của ca, đúng số tiền", [(r["ma"], r["dung_tien"], r["con"]) for r in bc["rows"]], [(je.name, 1, 200000000.0)])

		kq = bsk.gan(je.name, a.account, json.dumps([{"name": g.name, "phan_bo": 200000000}]))
		la("gắn xong", kq["ok"], 1)
		g2, dong = _lien_ket(g, je.name)
		la("một dòng đối chiếu, đủ tiền, loại Matched", [(flt(r.allocated_amount), r.reconciliation_type) for r in dong], [(200000000.0, "Matched")])
		la("dòng sao kê hết phần chưa đối chiếu", flt(g2.unallocated_amount), 0.0)
		la("sổ cái bút toán không đổi sau khi gắn", _so_cai(je.name), gl)
		la("bút toán vẫn đã ghi sổ", frappe.db.get_value("Journal Entry", je.name, "docstatus"), 1)
		sk = bsk.tinh(frappe.get_doc("Journal Entry", je.name))
		la("phía đã gắn đủ, có nút Bỏ gắn, hết gợi ý", (sk["phia"][0]["trang_thai"], sk["phia"][0]["gan"][0]["bo_duoc"], sk["phia"][0]["goi_y"], sk["tom_tat"]),
			("du", 1, None, "du"))
		dung("dòng rời tin 08:00 và màn", g.name not in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		la("gắn bút toán có sẵn: bút toán đã đủ thì không còn trong danh sách", sao_ke_cho.but_toan_cho(g.name)["rows"], [])

		_nem("bấm gắn lần hai", lambda: bsk.gan(je.name, a.account, json.dumps([{"name": g.name, "phan_bo": 200000000}])), "đã gắn đủ")
		la("vẫn một dòng đối chiếu", len(_lien_ket(g, je.name)[1]), 1)

		kq = bsk.bo_gan(je.name, g.name)
		g3, dong = _lien_ket(g, je.name)
		la("bỏ gắn: dòng sao kê trả đủ tiền, hết liên kết", (kq["ok"], len(dong), flt(g3.unallocated_amount)), (1, 0, 200000000.0))
		la("bỏ gắn lần hai: trả lời đã bỏ, không lỗi", bsk.bo_gan(je.name, g.name).get("da_lam_roi"), 1)
		la("sổ cái bút toán không đổi sau khi bỏ gắn", _so_cai(je.name), gl)
		dung("dòng trở lại tin 08:00 và màn", g.name in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		la("dấu vết gắn và bỏ gắn trên bút toán", frappe.db.count("Comment", {"reference_doctype": "Journal Entry", "reference_name": je.name,
			"content": ["like", "%ắn sao kê%"]}), 2)
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g.name]), khac)


@ca("v718 bench: tiền ra tách hai lệnh ngân hàng, dòng lớn hơn chỉ lấy phần cần; sai tổng, sai chiều, dòng đã có chủ thì dừng cả lượt, không gắn dở")
def _tach_lenh_va_chan():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]) as cl:
		je = _but_toan(b.account, a.account, 100000)
		g1, g2 = _sao_ke(a, ra=60000, noi_dung="LENH A KIEM THAT 718"), _sao_ke(a, ra=70000, noi_dung="LENH B KIEM THAT 718")
		gv = _sao_ke(a, vao=100000, noi_dung="TIEN VAO KIEM THAT 718")
		khac = _doi_chieu_khac([g1.name, g2.name, gv.name])
		gl = _so_cai(je.name)
		sk = bsk.tinh(frappe.get_doc("Journal Entry", je.name))
		la("phía tiền ra, không có dòng nào đúng 100.000 nên không gợi ý", [(p["chieu"], p["goi_y"]) for p in sk["phia"] if p["tk"] == a.account], [("ra", None)])

		gui = lambda ds: bsk.gan(je.name, a.account, json.dumps(ds))
		_nem("thiếu tiền", lambda: gui([{"name": g1.name, "phan_bo": 60000}]), "cần gắn đúng 100.000 đ")
		_nem("vượt phần còn dùng được của dòng", lambda: gui([{"name": g1.name, "phan_bo": 100000}]), "chỉ còn dùng được 60.000 đ")
		_nem("dòng tiền vào cho phía tiền ra", lambda: gui([{"name": gv.name, "phan_bo": 100000}]), "là tiền vào")
		cl.chu[g2.name] = "hồ sơ thanh toán APP-KIEM-THAT"
		_nem("dòng đã có chủ", lambda: gui([{"name": g1.name, "phan_bo": 60000}, {"name": g2.name, "phan_bo": 40000}]), "APP-KIEM-THAT")
		la("màn chọn cũng nói dòng đã có chủ, không cho chọn", [(r["dung_duoc"], "APP-KIEM-THAT" in (r.get("vi_sao_khong") or ""))
			for r in bsk.ung_vien(je.name, a.account)["rows"] if r["name"] == g2.name], [(0, True)])
		cl.chu.clear()
		la("mọi lượt bị chặn đều không gắn dở dòng nào", [len(_lien_ket(g, je.name)[1]) for g in (g1, g2, gv)], [0, 0, 0])

		gui([{"name": g1.name, "phan_bo": 60000}, {"name": g2.name, "phan_bo": 40000}])
		la("hai dòng nhận đúng phần", [flt(_lien_ket(g, je.name)[1][0].allocated_amount) for g in (g1, g2)], [60000.0, 40000.0])
		la("dòng lớn hơn còn 30.000 chưa đối chiếu", [flt(_lien_ket(g, je.name)[0].unallocated_amount) for g in (g1, g2)], [0.0, 30000.0])
		la("sổ cái bút toán không đổi", _so_cai(je.name), gl)
		la("phía đã đủ", [p["trang_thai"] for p in bsk.tinh(frappe.get_doc("Journal Entry", je.name))["phia"] if p["tk"] == a.account], ["du"])
		con = [x for x in sao_ke_cho.tien_ra(0, {a.name}) if x["ten"] in (g1.name, g2.name)]
		la("màn còn đúng phần 30.000 của dòng lớn", [(x["ten"], flt(x["con"])) for x in con], [(g2.name, 30000.0)])
		la("đối chiếu của dòng sao kê ngoài ca giữ nguyên", _doi_chieu_khac([g1.name, g2.name, gv.name]), khac)


@ca("v718 bench: huỷ bút toán ở màn Bút toán thì lõi gỡ dòng sao kê đã gắn, dòng trở lại danh sách chưa có chứng từ; bút toán nháp không gắn được")
def _huy_va_nhap():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]):
		je = _but_toan(a.account, b.account, 3210000)
		g = _sao_ke(a, vao=3210000)
		bsk.gan(je.name, a.account, json.dumps([{"name": g.name, "phan_bo": 3210000}]))
		la("đã gắn", flt(_lien_ket(g, je.name)[0].unallocated_amount), 0.0)
		bt.huy(je.name, "Kiểm thật 718: huỷ để xem dòng sao kê có rời ra")
		g2, dong = _lien_ket(g, je.name)
		la("huỷ bút toán: hết liên kết, dòng sao kê trả đủ tiền", (len(dong), flt(g2.unallocated_amount)), (0, 3210000.0))
		dung("dòng trở lại tin 08:00 và màn", g.name in [x["ten"] for x in sao_ke_cho.tien_vao(0, {a.name})])
		la("bút toán đã huỷ không còn khối sao kê", bsk.tinh(frappe.get_doc("Journal Entry", je.name)), None)
		nhap = frappe.get_doc({"doctype": "Journal Entry", "voucher_type": "Journal Entry", "company": cong_ty(), "posting_date": today(),
			"user_remark": "Nháp KIEM THAT 718", "accounts": [
				{"account": a.account, "debit_in_account_currency": 3210000}, {"account": b.account, "credit_in_account_currency": 3210000}]})
		nhap.insert(ignore_permissions=True)
		_DA_TAO.append((nhap.doctype, nhap.name))
		_nem("bút toán nháp", lambda: bsk.gan(nhap.name, a.account, json.dumps([{"name": g.name, "phan_bo": 3210000}])), "đã ghi sổ")
		la("nháp: không gắn dòng nào", len(_lien_ket(g, nhap.name)[1]), 0)


@ca("v718 bench: màn Sao kê chưa có chứng từ bày đúng khoản của ca với nhóm việc của tin 08:00, đếm chip theo chiều; mẫu chuyển tiền thấy tài khoản ngân hàng công ty của ca")
def _man():
	a, b = _hai_tk()
	with _DongBo([a], [a, b]):
		gv = _sao_ke(a, vao=200000000, noi_dung="CHUYEN TIEN NOI BO KIEM THAT 718")
		gr = _sao_ke(a, ra=456000, noi_dung="RETAIL VISA KIEM THAT 718")
		gb = _sao_ke(b, vao=999000, noi_dung="TAI KHOAN KHONG DONG BO KIEM THAT 718")
		kq = sao_ke_cho.danh_sach()
		cua_ca = {r["name"]: r for r in kq["rows"] if r["name"] in (gv.name, gr.name, gb.name)}
		la("chỉ dòng của tài khoản chính đồng bộ", sorted(cua_ca), sorted([gv.name, gr.name]))
		la("dòng tiền vào: nhóm chuyển nội bộ, mời lập bút toán, đúng tài khoản sổ cái",
			(cua_ca[gv.name]["chieu"], cua_ca[gv.name]["nhom"], cua_ca[gv.name]["but_toan_duoc"], cua_ca[gv.name]["tk"], cua_ca[gv.name]["tien"]),
			("vao", "noi_bo", 1, a.account, 200000000.0))
		la("dòng tiền ra: nhóm thẻ Visa", (cua_ca[gr.name]["chieu"], cua_ca[gr.name]["nhom"], cua_ca[gr.name]["tien"]), ("ra", "the", 456000.0))
		la("đếm chip chiều của ca", (kq["dem_chieu"]["vao"], kq["dem_chieu"]["ra"], kq["so_dong"]), (1, 1, 2))
		la("lọc tiền ra", [r["name"] for r in sao_ke_cho.danh_sach(chieu="ra")["rows"]], [gr.name])
		la("tìm theo số tiền", [r["name"] for r in sao_ke_cho.danh_sach(tu_khoa="456.000")["rows"]], [gr.name])
		tk = {x["tk"] for x in bt._tk_ngan_hang_cty(cong_ty())}
		dung("mẫu chuyển tiền thấy hai tài khoản ngân hàng công ty của ca", a.account in tk and b.account in tk)
