"""v871: Duyệt chi trước (đề nghị nạp tiền) và mẫu lặp hàng tháng, phép thuần."""
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import de_nghi_chi as dc

GOC = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


def phieu(**kw):
	p = dict(loai_nghiep_vu=dc.NV_DUYET_TRUOC, hinh_thuc=dc.HT_NCC, nha_cung_cap="NCC-THU",
		phuong_thuc=dc.PT_CHUYEN_KHOAN, cac_khoan=[dict(so_tien=1250000, noi_dung="Nạp", phan_loai="Quảng cáo-marketing")],
		_so_tep_phieu=0, _ap_quy_tac_317=True)
	p.update(kw)
	return p


@ca("v871 Duyệt chi trước miễn trần 500.000 và không bắt biên nhận lúc đề nghị")
def _mien_tran():
	la("trên trần vẫn qua", dc.ly_do_chan_vat(phieu()), None)
	la("qua cả cửa chặn chung", dc.ly_do_chan(phieu()), None)
	dung("chi phí thường trên trần vẫn bị chặn", dc.ly_do_chan_vat(phieu(loai_nghiep_vu=dc.NV_CHI_PHI)))


@ca("v871 Duyệt chi trước phải trả thẳng một nhà cung cấp bằng chuyển khoản, chưa có hoá đơn")
def _dieu_kien():
	dung("thiếu nhà cung cấp", dc.ly_do_chan(phieu(nha_cung_cap="")))
	dung("hoàn cho nhân viên", dc.ly_do_chan(phieu(hinh_thuc=dc.HT_NHAN_VIEN)))
	dung("tiền mặt", dc.ly_do_chan(phieu(phuong_thuc=dc.PT_TIEN_MAT)))
	dung("gắn tạm ứng", dc.ly_do_chan(phieu(thuoc_tam_ung="TTNB-X")))
	p = phieu(cac_khoan=[dict(so_tien=1, loai_chung_tu="HĐ")], _dm_chung_tu={"HĐ": {"la_hoa_don_vat": 1}})
	dung("đã có hoá đơn VAT", "Chi phí" in (dc.ly_do_chan(p) or ""))


@ca("v871 gửi duyệt: Duyệt chi trước tới thẳng kế toán, loại khác qua mua hàng")
def _buoc():
	la("duyệt chi trước", dc.buoc_khi_gui(dc.NV_DUYET_TRUOC), dc.TT_CHO_KE_TOAN)
	for nv in (dc.NV_CHI_PHI, dc.NV_TAM_UNG, dc.NV_HOAN_UNG, None):
		la("loại %s" % nv, dc.buoc_khi_gui(nv), dc.TT_CHO_DUYET)
	src = open(dc.__file__, encoding="utf-8").read()
	i = src.index("\ndef gui_duyet(")
	j = src.index("\ndef duyet(", i)
	dung("gui_duyet dùng buoc_khi_gui, không đặt cứng Chờ duyệt",
		"buoc_khi_gui(doc.get(\"loai_nghiep_vu\"))" in src[i:j] and "doc.trang_thai = TT_CHO_DUYET" not in src[i:j])


@ca("v871 duyệt khoá dòng phiếu trước khi đọc trạng thái (hai người bấm cùng lúc)")
def _khoa():
	src = open(dc.__file__, encoding="utf-8").read()
	i = src.index("\ndef duyet(")
	than = src[i:src.index("\ndef huy(", i)]
	a = than.index("for update")
	b = than.index("frappe.get_doc(DT, ma_phieu)")
	dung("khoá trước get_doc", a < b)


@ca("v871 mẫu chỉ giữ phần lặp lại, không giữ tệp, hoá đơn, số tài khoản, ngày")
def _mau():
	p = phieu(ngay_can_tt="2026-12-31", so_tk="0001", ten_tk="X", dien_giai="Tháng 12",
		cac_khoan=[dict(noi_dung=" Nạp ZBS ", so_tien=500000, phan_loai="Quảng cáo-marketing",
			loai_chung_tu="", tep='["/private/files/a.png"]', so_hoa_don="9", mst="0101")])
	m = dc.mau_tu_phieu(p)
	la("các ô giữ", (m["loai_nghiep_vu"], m["hinh_thuc"], m["nha_cung_cap"], m["phuong_thuc"], m["dien_giai"]),
		(dc.NV_DUYET_TRUOC, dc.HT_NCC, "NCC-THU", dc.PT_CHUYEN_KHOAN, "Tháng 12"))
	la("khoản gọn", m["cac_khoan"], [dict(noi_dung="Nạp ZBS", so_tien=500000.0, phan_loai="Quảng cáo-marketing", loai_chung_tu="")])
	for o in ("ngay_can_tt", "so_tk", "ten_tk", "ngan_hang"):
		dung("không giữ %s" % o, o not in m)
	la("trần 50 khoản", len(dc.mau_tu_phieu(phieu(cac_khoan=[dict(so_tien=1)] * 80))["cac_khoan"]), 50)


@ca("v871 đối soát Thanh toán nội bộ bỏ phiếu Duyệt chi trước (tiền ra đi qua hồ sơ chi)")
def _doi_soat():
	src = open(dc.__file__, encoding="utf-8").read()
	dung("hàng chờ chi lọc bỏ", '"loai_nghiep_vu": ["!=", NV_DUYET_TRUOC]' in src[src.index("def _phieu_cho_chi"):])
	k = src.index("def _khai_doi_soat")
	dung("đăng ký đối soát lọc bỏ", '"loai_nghiep_vu": ["!=", NV_DUYET_TRUOC]' in src[k:k + 1500])
	la("khớp tay bị chặn", dc._loi_phieu_chua_duyet({"loai_nghiep_vu": dc.NV_DUYET_TRUOC, "trang_thai": dc.TT_HOAN_TAT}), dc.LOI_DCT_DOI_SOAT)
	la("phiếu thường vẫn khớp", dc._loi_phieu_chua_duyet({"loai_nghiep_vu": dc.NV_CHI_PHI, "trang_thai": dc.TT_HOAN_TAT}), None)


@ca("v871 màn dùng đúng chữ loại nghiệp vụ của máy chủ, và doctype nhận giá trị mới")
def _man():
	import json
	js = open(os.path.join(GOC, "public/js/bep/16-mua-hang.js"), encoding="utf-8").read()
	dung("màn so đúng chữ", "'%s'" % dc.NV_DUYET_TRUOC in js)
	dung("có Lấy từ mẫu, Lưu làm mẫu", "dncLayMau" in js and "dncLuuMau" in js and "de_nghi_chi.luu_mau" in js)
	dung("không còn ô gõ mã nhà cung cấp", 'id="dnc_nha_cung_cap"' not in js)
	d = json.load(open(os.path.join(GOC, "vagabond/doctype/vagabond_de_nghi_chi/vagabond_de_nghi_chi.json"), encoding="utf-8"))
	o = [f for f in d["fields"] if f["fieldname"] == "loai_nghiep_vu"][0]
	la("Select đủ loại", o["options"].split("\n"), list(dc.LOAI_NGHIEP_VU))


@ca("v871 phân loại đề nghị đổi sang Loại chi hồ sơ nằm trong danh sách ô nhận (bench bắt)")
def _loai_chi():
	import json
	d = json.load(open(os.path.join(GOC, "vagabond/doctype/vagabond_ho_so_tt_dong/vagabond_ho_so_tt_dong.json"), encoding="utf-8"))
	nhan = [f for f in d["fields"] if f["fieldname"] == "loai_chi"][0]["options"].split("\n")
	for pl in dc.PHAN_LOAI + ("", None):
		dung("%s vào được ô Loại chi" % pl, dc.loai_chi_ho_so(pl) in nhan)
	la("quảng cáo là chi phí", dc.loai_chi_ho_so("Quảng cáo-marketing"), "Chi phi")
	la("nguyên vật liệu là hàng hoá", dc.loai_chi_ho_so("Mua nguyên vật liệu"), "Hang hoa")
	src = open(os.path.join(GOC, "ho_so_tt.py"), encoding="utf-8").read()
	k = src.index("def lap_tu_duyet_chi_truoc")
	dung("hồ sơ máy soạn dùng hàm đổi", "dc.loai_chi_ho_so(" in src[k:k + 2500])
