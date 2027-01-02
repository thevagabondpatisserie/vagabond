# -*- coding: utf-8 -*-
"""Bước nào tới lượt Kế toán thì hiện ở màn Việc cần làm của Kế toán (v1361).

Anh Việt 01/01/2027: "Kế toán hiện trong màn việc cần làm nhé"; "Cứ tới bước nào của người nào thì nó
phải hiện vào đúng màn cần làm của người đó chứ". Trước bản này các bước dưới chỉ nằm ở màn riêng và ở tin
Zalo, kế toán phải tự mở từng màn mới biết còn việc:

  kt_sao_ke    Sao kê chưa có chứng từ: khoản máy soạn sẵn chờ Duyệt, khoản còn phải tự lập;
  kt_hoa_don   Đối chiếu hoá đơn mua: chờ ghi sổ, lệch tiền, chờ đối chiếu, không thấy phiếu nhập;
  kt_don_treo  Đơn còn treo: đơn ngày cũ đã đủ điều kiện, chỉ chờ ghi sổ; đơn sót hoá đơn (soat_tu_don, v1401);
  kt_soat_tien Đơn thời Pancake còn nợ, tiền về không rõ là cọc cũ hay khách trả thêm (v1389);
  kt_but_toan  Bảng kê 242 và Chi phí Meta: khoản chờ khai số tháng, bút toán tháng chờ ghi sổ.

Mỗi NHÓM việc là một dòng, không phải mỗi chứng từ một dòng: mấy chục khoản sao kê sẽ đẩy trôi hồ sơ
chờ duyệt. Số liệu đọc lại từ chính hàm của màn đích (một nguồn), nên làm xong ở màn đó là dòng tự mất.

Chỉ ĐỌC. Ghi sổ vẫn do kế toán bấm ở màn đích.
"""

import frappe
from frappe.utils import cint, flt

NGAY_HOA_DON = 60
NGAY_DON = 14
HAN_NHO = 300
LOAI = ("kt_sao_ke", "kt_hoa_don", "kt_don_treo", "kt_soat_tien", "kt_but_toan")

# Câu việc cần làm của từng nhóm sao kê, ngắn hơn câu của tin 08:00 vì bấm vào là tới đúng nhóm đó.
VIEC_SAO_KE = {
	"pancake": "Gắn vào đơn hoặc lập hoá đơn cho đơn đó",
	"meta_the": "Ghi sổ bút toán tháng ở Đối soát chi phí Meta",
	"ncc": "Nối với phiếu chi đã lập",
	"lo_chi": "Ghi nhận lô chi đã trừ tiền",
}
VIEC_SAO_KE_KHAC = "Lập bút toán, hoặc gắn bút toán đã có"

NHOM_HOA_DON = (
	("cho_ghi_so", "chờ ghi sổ", "Đã nối đủ phiếu nhập, kiểm rồi ghi sổ"),
	("lech", "lệch tiền với phiếu nhập", "Xem chỗ lệch rồi khớp và ghi sổ"),
	("cho_doi_chieu", "chờ đối chiếu", "Nối phiếu nhập máy tìm sẵn rồi ghi sổ"),
	("khong_thay", "không thấy phiếu nhập", "Dịch vụ thì ghi sổ thẳng, hàng thì chờ kho nhập"),
)


# ------------------------------------------------------------- phép thuần


def _dong(loai, ma, nhom, tieu, phu, ds, tt="cho_lam", **them):
	"""THUẦN: một dòng việc gom từ ds = [{"ngay", "tien"}]. `ngay` là chứng từ cũ nhất, màn xếp cũ trước.

	Không có trạng thái trễ hẹn: làm trước làm sau do kế toán sắp xếp (anh Việt 01/01/2027)."""
	ngay = min([str(d.get("ngay") or "")[:10] for d in ds if d.get("ngay")] or [""])
	return dict({"loai": loai, "ma": ma, "nhom": nhom, "tieu": tieu, "phu": phu, "ngay": ngay,
		"tien": sum(flt(d.get("tien")) for d in ds), "so": len(ds), "tt": tt}, **them)


def gom_sao_ke(ds, hom_nay, ky_meta=()):
	"""THUẦN: dòng việc từ các khoản của màn Sao kê chưa có chứng từ (tcc.dong_man).

	Khoản máy soạn sẵn gom MỘT dòng vì màn đích có nút duyệt cả loạt. Khoản chưa tới lúc (Meta tháng chưa
	hết, tiền đặt trước của đơn chưa giao) không phải việc hôm nay nên bỏ, cùng phép với tin 08:00.
	ky_meta: tháng Meta đã có bút toán nháp chờ ghi sổ. Việc đó đã là một dòng riêng (dong_meta), không đếm hai lần."""
	from vagabond.tien_chua_chung_tu import chua_toi_luc

	soan, nhom = [], {}
	for d in ds or []:
		if cint(d.get("may_soan")):
			soan.append(d)
		elif d.get("nhom") == "meta_the" and str(d.get("ngay") or "")[:7] in ky_meta:
			continue
		elif not chua_toi_luc(d.get("nhom"), d.get("ngay"), hom_nay):
			nhom.setdefault((d.get("chieu") or "", d.get("nhom") or ""), []).append(d)
	ten = "Sao kê chưa có chứng từ"
	ra = []
	if soan:
		ra.append(_dong("kt_sao_ke", "sao_ke_may_soan", ten, "%d khoản máy soạn sẵn, chờ Duyệt" % len(soan),
			"Kiểm từng khoản rồi bấm Duyệt", soan, "cho_duyet", chieu="", nhom_sk=""))
	for (chieu, k), gs in sorted(nhom.items(), key=lambda x: (-len(x[1]), x[0])):
		ra.append(_dong("kt_sao_ke", "sao_ke_%s_%s" % (chieu, k), ten,
			"%d khoản tiền %s: %s" % (len(gs), "vào" if chieu == "vao" else "ra", gs[0].get("ten_nhom") or "Chưa rõ"),
			VIEC_SAO_KE.get(k, VIEC_SAO_KE_KHAC), gs, chieu=chieu, nhom_sk=k))
	return ra


def gom_hoa_don(ds):
	"""THUẦN: dòng việc từ các tờ của màn Đối chiếu hoá đơn mua, mỗi nhóm còn việc một dòng."""
	ra = []
	for k, chu, viec in NHOM_HOA_DON:
		gs = [{"ngay": d.get("posting_date"), "tien": d.get("grand_total")} for d in ds or [] if d.get("nhom") == k]
		if gs:
			ra.append(_dong("kt_hoa_don", "hoa_don_" + k, "Hoá đơn mua vào", "%d hoá đơn mua %s" % (len(gs), chu),
				viec, gs, nhom_hd=k))
	return ra


def gom_don_treo(ds):
	"""THUẦN: đơn ngày cũ đã đủ điều kiện mà chưa ghi sổ. Đơn hôm nay để chuỗi cuối ngày lo."""
	gs = [{"ngay": d.get("posting_date"), "tien": d.get("grand_total")} for d in ds or []
		if d.get("ly_do") == "san_sang" and not cint(d.get("hom_nay"))]
	return [_dong("kt_don_treo", "don_treo_san_sang", "Hoá đơn bán ra", "%d đơn đủ điều kiện, chờ ghi sổ" % len(gs),
		"Mở từng đơn kiểm ngày lập rồi ghi sổ", gs)] if gs else []


def gom_don_sot(ds):
	"""THUẦN: một dòng cho mọi đơn sót hoá đơn, mở màn Đơn còn treo ở phần Đơn sót."""
	return [_dong("kt_don_treo", "don_sot", "Hoá đơn bán ra", "%d đơn sót hoá đơn" % len(ds),
		"Mở từng đơn: lập hoá đơn, hoặc ghi lý do rồi đánh dấu đã soát", ds, mo="don_sot")] if ds else []


def gom_soat_tien(ds):
	"""THUẦN: một dòng cho mọi đơn còn phải soát tiền, bấm vào mở đơn giao sớm nhất. ds: cua_don.don_cho_soat."""
	gs = [{"ngay": d.get("giao_luc"), "tien": flt(d.get("phai_tra")) - flt(d.get("da_tra"))} for d in ds or []]
	return [_dong("kt_soat_tien", "soat_tien", "Đơn cần soát tiền", "%d đơn chưa rõ khách trả thêm hay là tiền cọc" % len(gs),
		"Mở đơn %s, xem sao kê rồi bấm Ghi đã trả, nhập tổng khách đã chuyển khoản" % ds[0]["name"], gs, don=ds[0]["name"])] if gs else []


def _chu_ky(ky):
	return "%s/%s" % (ky[5:7], ky[:4])


def dong_242(khoan_cho, can, tt, ky):
	"""THUẦN: việc của Bảng kê 242. khoan_cho: khoản chờ khai số tháng; can: khoản cần phân bổ tháng ky;
	tt: trạng thái bút toán tháng ky. Bút toán kế toán đã tự bỏ nháp thì không nhắc lập lại."""
	from vagabond import but_toan_nhap as BN

	ten, ra = "Chi phí trả trước 242", []
	if khoan_cho:
		ra.append(_dong("kt_but_toan", "ke_242_cho_khai", ten, "%d khoản chờ khai số tháng" % len(khoan_cho),
			"Khai số tháng phân bổ cho từng khoản", khoan_cho, mo="khai_242"))
	gs = [{"ngay": "", "tien": c.get("so_tien")} for c in can or []]
	if tt in (BN.TT_NHAP, BN.TT_SUA_TAY):
		ra.append(_dong("kt_but_toan", "ke_242_" + ky, ten, "Bút toán phân bổ tháng %s chờ ghi sổ" % _chu_ky(ky),
			"Kiểm bản nháp rồi bấm Ghi sổ", gs, "cho_duyet", mo="thang_242", ky=ky))
	elif tt == BN.TT_CHUA and gs:
		ra.append(_dong("kt_but_toan", "ke_242_" + ky, ten, "Phân bổ tháng %s chưa lập bút toán" % _chu_ky(ky),
			"%d khoản cần phân bổ: bấm Lập bút toán nháp" % len(gs), gs, mo="thang_242", ky=ky))
	return ra


def dong_meta(cac_ky):
	"""THUẦN: [(kỳ, trạng thái bút toán)] ra các tháng Meta máy đã soạn nháp, chờ kế toán ghi sổ."""
	from vagabond import but_toan_nhap as BN

	return [_dong("kt_but_toan", "meta_" + ky, "Chi phí Meta", "Bút toán Meta tháng %s chờ ghi sổ" % _chu_ky(ky),
		"Kiểm bản nháp rồi bấm Ghi sổ bút toán", [], "cho_duyet", mo="meta", ky=ky)
		for ky, tt in cac_ky if tt in (BN.TT_NHAP, BN.TT_SUA_TAY)]


# ------------------------------------------------------------- chạm hệ


def _hom_nay():
	from frappe.utils import nowdate

	return str(nowdate())


def _ky_nhap(loai, cty):
	"""Mọi kỳ còn bút toán nháp chưa ghi sổ, mới trước. Nháp để quá tháng không được rơi khỏi Việc cần làm (Codex #1434)."""
	from vagabond import but_toan_nhap as BN

	ds = frappe.get_all(BN.DT, filters={"loai": loai, "company": cty, "journal_entry": ["is", "set"]},
		fields=["ky", "journal_entry"], limit_page_length=0)
	if not ds:
		return []
	nhap = set(frappe.get_all("Journal Entry", filters={"name": ["in", [d.journal_entry for d in ds]], "docstatus": 0},
		pluck="name", limit_page_length=0))
	return sorted({d.ky for d in ds if d.journal_entry in nhap}, reverse=True)


def _ky_meta():
	"""[(kỳ, trạng thái bút toán)] chi phí Meta của tháng này, ba tháng trước và mọi kỳ cũ hơn còn nháp."""
	from vagabond import but_toan_nhap as BN
	from vagabond import chi_phi_meta as M

	cty, nay = M._cty(), BN.ky_cua(_hom_nay())
	gan = [BN.cong_thang(nay, -i) for i in range(4)]
	return [(ky, BN.tinh_trang(BN.doc_ban_ghi(BN.LOAI_META, cty, ky))[0])
		for ky in gan + [k for k in _ky_nhap(BN.LOAI_META, cty) if k not in gan]]


def sao_ke():
	from vagabond import sao_ke_cho

	return gom_sao_ke(sao_ke_cho.moi_khoan(), _hom_nay(), {d["ky"] for d in dong_meta(_ky_meta())})


def hoa_don():
	from vagabond import doi_chieu_mua

	# tran=None: đếm và cộng trên ĐỦ các tờ, không phải phần màn bày (màn cắt 300 tờ mới nhất).
	kq = doi_chieu_mua._doc_danh_sach(NGAY_HOA_DON, nhom="|".join(k for k, _c, _v in NHOM_HOA_DON), tran=None)
	return gom_hoa_don(kq.get("hd"))


def don_treo():
	from vagabond import ban_hang, soat_tu_don

	return gom_don_treo(ban_hang._quet_don_treo(NGAY_DON)) + gom_don_sot(soat_tu_don.cho_viec())


def but_toan():
	from vagabond import but_toan_nhap as BN
	from vagabond import chi_phi_242 as P

	cty = P._cty()
	truoc = BN.cong_thang(BN.ky_cua(_hom_nay()), -1)
	can, _cho = P._can_thang(cty, truoc)
	khoan = P.khoan_cho_khai(cty)
	tt = lambda ky: BN.tinh_trang(BN.doc_ban_ghi(BN.LOAI_242, cty, ky))[0]
	ra = dong_242(khoan, can, tt(truoc), truoc)
	# Tháng liền trước là kỳ nhắc lập; nháp của tháng này hay tháng cũ hơn vẫn phải còn tới khi ghi sổ hoặc bỏ.
	for ky in _ky_nhap(BN.LOAI_242, cty):
		if ky != truoc and tt(ky) in (BN.TT_NHAP, BN.TT_SUA_TAY):
			ra += dong_242([], P._can_thang(cty, ky)[0], tt(ky), ky)
	return ra + dong_meta(_ky_meta())


def soat_tien():
	from vagabond import cua_don

	return gom_soat_tien(cua_don.don_cho_soat())


HAM = {"kt_sao_ke": sao_ke, "kt_hoa_don": hoa_don, "kt_don_treo": don_treo, "kt_soat_tien": soat_tien, "kt_but_toan": but_toan}


def _cong_ty():
	from vagabond import xuat_kho

	return xuat_kho._cong_ty() or ""


def viec(loai):
	"""Việc của một loại. Màn đọc tươi để làm xong là mất ngay; con số trên chuông và trang chủ
	(frappe.flags.vcl_chi_dem) dùng bản nhớ HAN_NHO giây, vì trang chủ hỏi số này mỗi lần mở."""
	# Bút toán đọc theo công ty của người đang dùng nên khoá phải mang công ty (Codex #1434).
	khoa = "vgb_viec_ke_toan:%s:%s" % (loai, _cong_ty())
	if frappe.flags.get("vcl_chi_dem"):
		nho = frappe.cache().get_value(khoa)
		if nho is not None:
			return nho
	ra = HAM[loai]()
	frappe.cache().set_value(khoa, ra, expires_in_sec=HAN_NHO)
	return ra
