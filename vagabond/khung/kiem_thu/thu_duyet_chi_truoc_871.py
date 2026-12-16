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


_KQ_MAU = {}


def _kq_mau():
	if not _KQ_MAU:
		import json
		import subprocess
		r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "mau_dnc_871.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ_MAU.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ_MAU


@ca("v871 màn thật (Codex #824): chọn nhà cung cấp, Lưu làm mẫu rồi Lập và gửi: phiếu gửi đúng loại, nhà cung cấp, tiền số; mẫu lưu SAU khi có mã phiếu")
def _man_luu_mau():
	k = _kq_mau()["luu_mau"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("nút đổi chữ báo sẽ lưu", k["nut_doi_chu"], True)
	la("lập một phiếu, gửi luôn", (k["so_lan_tao"], k["gui_luon"]), (1, 1))
	la("loại, nhà cung cấp", (k["loai"], k["ncc"]), (dc.NV_DUYET_TRUOC, "NCC-GIA-ZALO"))
	la("tiền gửi là số", k["so_tien"], 2000000)
	la("lưu mẫu đúng phiếu, đúng tên", (k["so_lan_luu"], k["luu_tham_so"]), (1, {"ma_phieu": "TTNB-GIA-0001", "ten_mau": "Nạp ZBS hàng tháng"}))
	la("lưu mẫu sau khi lập phiếu", k["luu_sau_tao"], True)
	la("phiếu sau không mang cờ lưu mẫu", k["form_moi_sach"], True)


@ca("v871 màn thật (Codex #824): Lấy từ mẫu điền sẵn phiếu, sửa tiền rồi gửi: máy chủ nhận số tiền MỚI, không tự lưu mẫu lại")
def _man_lay_mau():
	k = _kq_mau()["lay_mau"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("điền loại, nhà cung cấp, tên mẫu", (k["loai"], k["ncc"], k["tu_mau"]), (dc.NV_DUYET_TRUOC, "NCC-GIA-ZALO", "Nạp ZBS hàng tháng"))
	la("điền tiền và phân loại", (k["tien_dien"], k["phan_loai"]), ("2.000.000", "Quảng cáo-marketing"))
	la("Duyệt chi trước không mang loại chứng từ cũ", k["bo_loai_ct"], True)
	la("tài khoản nhận lấy lại theo nhà cung cấp", (k["goi_y_tk"], k["so_tk"]), (1, "0000111122"))
	la("màn nhắc đang dùng mẫu", k["nhac_dung_mau"], True)
	la("gửi đúng một phiếu", k["so_lan_tao"], 1)
	la("gửi số tiền đã sửa", (k["gui_loai"], k["gui_ncc"], k["gui_tien"], k["gui_noi_dung"]), (dc.NV_DUYET_TRUOC, "NCC-GIA-ZALO", 2500000, "Nạp Zalo ZBS"))
	la("không tự lưu mẫu", k["khong_luu_mau"], True)


@ca("v871 màn thật: chưa có mẫu thì báo cách tạo, không mở hộp chọn rỗng")
def _man_chua_co_mau():
	k = _kq_mau()["chua_co_mau"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("báo chưa có mẫu", k["bao"], True)
	la("không mở hộp chọn", k["khong_hoi_chon"], True)


@ca("v871 (Codex #824 P1): hồ sơ máy soạn bị từ chối đã nhả phiếu thì không gửi lại được, tránh một phiếu chi hai lần")
def _gui_lai_ho_so_cu():
	from vagabond import ho_so_tt as hs
	dong = [{"de_nghi_chi": "TTNB-1"}, {"de_nghi_chi": ""}, {"de_nghi_chi": "TTNB-2"}]
	# Phiếu 1 đã sang hồ sơ mới B, phiếu 2 là phiếu thường đã nhả: chỉ chặn phiếu 1.
	phieu = {"TTNB-1": {"loai_nghiep_vu": dc.NV_DUYET_TRUOC, "ho_so_tt": "APP-B", "_ho_so_nay": "APP-A"},
		"TTNB-2": {"loai_nghiep_vu": dc.NV_CHI_PHI, "ho_so_tt": None, "_ho_so_nay": "APP-A"}}
	la("chặn phiếu đã rời", hs.phieu_dct_da_roi(dong, phieu), ["TTNB-1"])
	phieu["TTNB-1"]["ho_so_tt"] = None
	la("phiếu chưa duyệt lại cũng chặn", hs.phieu_dct_da_roi(dong, phieu), ["TTNB-1"])
	phieu["TTNB-1"]["ho_so_tt"] = "APP-A"
	la("hồ sơ còn giữ phiếu thì cho gửi", hs.phieu_dct_da_roi(dong, phieu), [])
	src = open(hs.__file__, encoding="utf-8").read()
	i = src.index("\ndef duyet(name, buoc")
	gui = src[i:src.index('elif buoc == "fin"', i)]
	dung("cửa gửi lại gọi hàng rào", "_chan_gui_lai_dct(doc)" in gui)


@ca("v871 (Codex #824 vòng 2): cửa Document/Desk đưa hồ sơ Từ chối, Huỷ sống lại cũng qua hàng rào, đọc cả dòng bản cũ")
def _cua_document():
	from vagabond import ho_so_tt as hs
	src = open(os.path.join(GOC, "vagabond/doctype/vagabond_ho_so_tt/vagabond_ho_so_tt.py"), encoding="utf-8").read()
	v = src[src.index("def validate(self)"):src.index("kiem_app(self)")]
	dung("validate gọi hàng rào khi rời Từ chối/Huỷ", "_chan_gui_lai_dct(self, cu)" in v and '("Tu choi", "Huy")' in v)
	h = open(hs.__file__, encoding="utf-8").read()
	k = h.index("def _chan_gui_lai_dct(")
	dung("hàng rào gộp dòng bản cũ", "cu.dong" in h[k:k + 800])


@ca("v871 (Codex #824 vòng 3): liên kết dòng với phiếu Duyệt chi trước không gỡ được ở mọi trạng thái")
def _khong_go_lien_ket():
	from vagabond import ho_so_tt as hs
	dct = {"TTNB-1"}.__contains__
	la("xoá ô phiếu Duyệt chi trước bị bắt", hs.phieu_dct_bi_go({"TTNB-1", "TTNB-2"}, {"TTNB-2"}, dct), ["TTNB-1"])
	la("gỡ phiếu thường thì không bắt", hs.phieu_dct_bi_go({"TTNB-2"}, set(), dct), [])
	la("giữ nguyên thì không bắt", hs.phieu_dct_bi_go({"TTNB-1"}, {"TTNB-1"}, dct), [])
	la("thêm phiếu thì không bắt", hs.phieu_dct_bi_go(set(), {"TTNB-1"}, dct), [])
	src = open(os.path.join(GOC, "vagabond/doctype/vagabond_ho_so_tt/vagabond_ho_so_tt.py"), encoding="utf-8").read()
	v = src[src.index("def validate(self)"):src.index("kiem_app(self)")]
	dung("validate gọi chốt gỡ liên kết ở mọi trạng thái", "_chan_go_phieu_dct(self, cu)" in v and v.index("_chan_go_phieu_dct(self, cu)") < v.index("if cu_tt in"))
