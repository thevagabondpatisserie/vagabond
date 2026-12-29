"""v1198: giám đốc duyệt phiếu trả trước đã đủ uỷ nhiệm chi và sao kê thì máy ghi sổ, rồi báo nhà cung cấp.

Anh Việt chọn 29/12/2026. Phần thuần và thứ tự gọi ở đây; sổ cái thật ở kiem_that cùng tên; màn thật ở
hanh_vi/go_hoa_don_830.js.
"""
from unittest import mock as um

import frappe as fr

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import lo_chi
from vagabond import lo_chi_tra_truoc as tt
from vagabond import thu_tra_truoc as th
from vagabond import tu_ghi_nhan_app as tg
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1198 máy tự ghi chặt hơn kế toán bấm ở lô: dòng gộp, dòng đã dùng một phần, thiếu vai thì không ghi; không nối được sao kê thì ném lỗi để lùi")
def _dieu_kien():
	goi = []

	def chay(bc=None, con=9000000.0, vai=None, noi="", tu_dong=True, buoc=dc.TT_DA_DUYET_CHI):
		pe = fr._dict(name="APP-GIA-1", docstatus=0, paid_amount=9000000.0, workflow_state=buoc, flags=fr._dict())
		bc = dict({"chi": 9000000.0, "so_gd": 1, "ma_gd": "BT-R", "lo": "", "vi_sao": ""}, **(bc or {}))
		goi.clear()
		with um.patch.object(fr, "get_doc", lambda *a, **k: pe), um.patch.object(dc, "tien_ra", lambda t: bc), \
				um.patch.object(dc, "_so_unc", lambda d: 1), um.patch.object(dc, "ly_do_dong_rieng", lambda p, b: ""), \
				um.patch.object(dc, "_con_cho_phieu", lambda g, khoa=False: con), \
				um.patch.object(fr, "get_roles", lambda *a: list(dc.VAI_FIN) if vai is None else vai), \
				um.patch.object(dc, "ghi_so_da_chuyen", lambda d: goi.append(("ghi", bool(d.flags.get("vgb_may_tu_ghi"))))), \
				um.patch.object(dc, "noi_sao_ke", lambda t: noi), um.patch.object(dc, "noi_va_ghi_vet", lambda t: goi.append("noi")):
			try:
				return tt.ghi_nhan("APP-GIA-1", 9000000, tu_dong=tu_dong)
			except Exception as e:
				return "LOI " + str(e)
	la("đủ: ghi một lần, mang dấu máy ghi", (chay(), goi), ("", [("ghi", True)]))
	for ten, k in (("dòng gộp cả lô", {"bc": {"lo": "LC-GIA-1"}}), ("dòng đã dùng một phần", {"con": 100.0}),
			("người duyệt không có vai kế toán", {"vai": ["AP Giám đốc"]}), ("giám đốc chưa ký", {"buoc": dc.TT_CHO_GD})):
		ly = chay(**k)
		dung("%s: có lý do, không ghi, nhận %r" % (ten, ly), ly and not ly.startswith("LOI") and not goi)
	dung("không nối được thì ném lỗi", chay(noi="hết tiền").startswith("LOI"))
	la("kế toán bấm ở lô: dòng gộp vẫn ghi được", (chay(bc={"lo": "LC-GIA-1"}, tu_dong=False), goi), ("", [("ghi", False), "noi"]))


@ca("v1198 thứ tự: ghi sổ, lưu, đóng lô, rồi mới gửi thư; chưa đủ điều kiện thì không lưu, không thư; câu lý do gọi đúng tên phiếu và nút")
def _thu_tu():
	goi = []
	with um.patch.object(fr.db, "get_value", lambda dt, t, o, **k: 0 if o == "docstatus" else "BT-GIA"), \
			um.patch.object(fr.db, "commit", lambda: goi.append("luu")), um.patch.object(lo_chi, "_lo_khac", lambda t: "LC-GIA-1"), \
			um.patch.object(lo_chi, "dong_lo_xong", lambda t: goi.append("lo")), \
			um.patch.object(th, "tu_gui", lambda t: goi.append("thu") or {"gui": 1}):
		with um.patch.object(tt, "ghi_nhan", lambda t, tu_dong: goi.append("ghi") or ""):
			la("kết quả", tg._lam_phieu("APP-GIA-1"), ("", {"but_toan": "APP-GIA-1", "thu": {"gui": 1}}))
		la("thứ tự", goi, ["ghi", "luu", "lo", "thu"])
		goi.clear()
		with um.patch.object(tt, "ghi_nhan", lambda t, tu_dong: "Kế toán mở hồ sơ bấm Ghi nhận đã thanh toán."):
			la("câu lý do", tg._lam_phieu("APP-GIA-1")[0], "Kế toán mở phiếu bấm Xác nhận đã chuyển tiền.")
		la("không lưu, không thư", goi, [])
	fr.flags.pop("vgb_tu_ghi_nhan_gd", None)


@ca("v1198 thư tự gửi không bao giờ làm hỏng lượt ghi sổ, và phiếu trả công nợ không có thư này")
def _thu_an_toan():
	from vagabond import tra_truoc
	with um.patch.object(fr, "get_doc", lambda *a, **k: fr._dict(name="A")), um.patch.object(fr, "log_error", lambda *a, **k: None), \
			um.patch.object(hs, "_tu_gui_thu_bao", lambda d: {"gui": 1}):
		with um.patch.object(tra_truoc, "neo_phieu", lambda p: None):
			la("phiếu khác", th.tu_gui("A"), {})
		with um.patch.object(tra_truoc, "neo_phieu", lambda p: {"don": ["PO-GIA"]}):
			with um.patch.object(th, "cho_thu", side_effect=RuntimeError("hỏng")):
				r = th.tu_gui("A")
			dung("hỏng thì trả lý do", r["gui"] == 0 and "hỏng" in r["vi_sao"])


@ca("v1198 dấu đã gửi đọc từ vết; gửi thử không tính; tin đổi bước nói đúng ai ghi sổ")
def _chu():
	la("địa chỉ từ vết", th.toi_tu_vet(th.VET_DA_GUI + "a@ncc.example.com, CC b@ncc.example.com, kèm 1 tệp"), "a@ncc.example.com")
	la("gửi thử không phải dấu", th.toi_tu_vet("Xếp hàng gửi thử thư tới a@ncc.example.com"), "")
	dung("tiêu đề thử", th.tieu_de("T", "A", 1).startswith("[GỬI THỬ] ") and "trả trước" in th.tieu_de("T", "A"))
	may = dc.dong_tin_buoc(dc.TT_DA_GHI_SO, 1000, "N", "Giám đốc Mẫu", "BT-1", 1)
	dung("máy ghi: %s" % may, "máy đã ghi sổ" in may[1] and "Giám đốc Mẫu đã chuyển tiền" not in may[1])
	dung("người bấm", "Kế toán Mẫu đã chuyển tiền" in dc.dong_tin_buoc(dc.TT_DA_GHI_SO, 1000, "N", "Mẫu", "BT-1")[1])


@ca("v1199 Codex #1218: giám đốc duyệt ở màn Lô chi cũng thử tự ghi, sau khi chữ ký đã lưu; ký hỏng thì không thử")
def _duyet_o_lo():
	for hong in (0, 1):
		goi, buoc = [], {"PE-GIA-1": lo_chi.HS_CHO_GD}
		lo = fr._dict(name="LC-GIA-1", ban=1, trang_thai=lo_chi.TT_DA_XUAT, dong=[fr._dict(ho_so="PE-GIA-1", ket_qua=lo_chi.DAT, ly_do="", loai_ct=lo_chi.DT_PE)])

		def ky(ten):
			goi.append("ky")
			if hong:
				raise fr.ValidationError("chưa ký được")
		with um.patch.object(lo_chi, "_mo", lambda ma: lo), um.patch.object(lo_chi, "_chan", lambda *a: None), \
				um.patch.object(lo_chi, "_kiem_ban", lambda *a: None), um.patch.object(lo_chi, "_tt_ho_so", lambda t, l: buoc[t]), \
				um.patch.object(lo_chi, "_luu", lambda l: None), um.patch.object(lo_chi, "_vet", lambda *a: None), \
				um.patch.object(lo_chi, "_cho_man", lambda l: {}), um.patch.object(tt, "gd_duyet", ky), \
				um.patch.object(tg, "thu_sau_duyet", lambda t: goi.append("thu " + t)), um.patch.object(fr.db, "commit", lambda: goi.append("luu")), \
				um.patch.object(fr.db, "rollback", lambda *a, **k: goi.append("lui")):
			kq = lo_chi.gd_duyet("LC-GIA-1", 1)["ket_qua"]
		la("kết quả", [x["ok"] for x in kq], [0 if hong else 1])
		la("thứ tự", goi[1:4], ["ky", "lui", "luu"] if hong else ["ky", "luu", "thu PE-GIA-1"])
