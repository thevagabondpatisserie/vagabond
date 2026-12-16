# -*- coding: utf-8 -*-
"""v837: phiếu chi trả trước vẽ theo khuôn hồ sơ APP (anh Việt duyệt ảnh 16/12/2026).

Chuỗi duyệt bốn bước của phiếu chi dựng từ vết Workflow của Frappe. Ca chạy
phép thuần `duyet_chi.dung_chuoi_duyet`. Dữ liệu giả. Màn chạy thật nằm ở
hanh_vi/go_hoa_don_830.js (ca v837).
"""

from vagabond.khung.kiem_thu.nen import ca, la


def _v(buoc, ai, luc):
	return {"content": buoc, "owner": ai, "creation": luc}


@ca("v837 chuỗi duyệt: đủ bốn bước, tên và ngày đúng bước, ghi sổ đọc người xác nhận chuyển tiền")
def _du_buoc():
	from vagabond import duyet_chi as dc

	vet = [_v(dc.TT_CHO_FIN, "lap@gia", "2026-12-10 09:00:00"),
		_v(dc.TT_CHO_GD, "kt@gia", "2026-12-10 10:00:00"),
		_v(dc.TT_DA_DUYET_CHI, "gd@gia", "2026-12-10 15:00:00")]
	ra = dc.dung_chuoi_duyet(vet, "Người lập giả", "2026-12-10", "Kế toán giả", "2026-12-11 08:00:00", True)
	la("bốn bước", [(x["ma"], x["xong"], x["ai"], x["luc"]) for x in ra], [
		("lap", 1, "Người lập giả", "2026-12-10"),
		("fin", 1, "kt@gia", "2026-12-10"),
		("gd", 1, "gd@gia", "2026-12-10"),
		("chi", 1, "Kế toán giả", "2026-12-11")])


@ca("v837 chuỗi duyệt: bị trả lại rồi gửi lại thì dấu duyệt lượt cũ không còn")
def _tra_lai():
	from vagabond import duyet_chi as dc

	vet = [_v(dc.TT_CHO_FIN, "lap@gia", "2026-12-10 09:00:00"),
		_v(dc.TT_CHO_GD, "kt@gia", "2026-12-10 10:00:00"),
		_v(dc.TT_TRA_LAI, "gd@gia", "2026-12-10 15:00:00"),
		_v(dc.TT_CHO_FIN, "lap@gia", "2026-12-11 09:00:00")]
	ra = dc.dung_chuoi_duyet(list(reversed(vet)), "Người lập giả", "2026-12-10", "", None, False)
	la("chỉ còn bước lập xong", [x["xong"] for x in ra], [1, 0, 0, 0])
	vet.append(_v(dc.TT_CHO_GD, "kt2@gia", "2026-12-11 10:00:00"))
	ra = dc.dung_chuoi_duyet(vet, "Người lập giả", "2026-12-10", "", None, False)
	la("kế toán duyệt lại ở lượt mới", (ra[1]["xong"], ra[1]["ai"], ra[1]["luc"]), (1, "kt2@gia", "2026-12-11"))


@ca("v837 chuỗi duyệt: chưa ghi sổ thì bước chuyển tiền chưa xong, nội dung có thẻ HTML vẫn nhận")
def _chua_ghi_so():
	from vagabond import duyet_chi as dc

	ra = dc.dung_chuoi_duyet([_v("<p>%s</p>" % dc.TT_CHO_GD, "kt@gia", "2026-12-10 10:00:00")],
		"", "2026-12-10", "Kế toán giả", "2026-12-11", False)
	la("kế toán xong, chuyển tiền chưa", [(x["ma"], x["xong"], x["ai"]) for x in ra[1:]],
		[("fin", 1, "kt@gia"), ("gd", 0, ""), ("chi", 0, "")])
	la("vết rỗng", [x["xong"] for x in dc.dung_chuoi_duyet(None, "", "", "", "", False)], [1, 0, 0, 0])


@ca("v837 thêm chứng từ (Thu mua Uyên 16/12): người lập, Thu mua, kế toán được; người khác, phiếu huỷ, phiếu thu thì không")
def _them_chung_tu():
	from vagabond import duyet_chi as dc

	def d(nguoi="tm@gia", chu="tm@gia", vai=(), ds=1, pt="Pay", bt="Supplier"):
		return dc.duoc_them_chung_tu(nguoi, chu, vai, ds, pt, bt)

	la("người lập phiếu", d(), True)
	la("Thu mua không lập phiếu", d(nguoi="tm2@gia", vai=["Purchase User"]), True)
	la("kế toán", d(nguoi="kt@gia", vai=["Accounts User"]), True)
	la("người khác không vai", d(nguoi="ban@gia", vai=["Sales User"]), False)
	la("người dùng rỗng không trùng chủ rỗng", d(nguoi="", chu=""), False)
	la("phiếu đã huỷ", d(ds=2), False)
	la("phiếu thu", d(pt="Receive"), False)
	la("phiếu chi cho khách", d(bt="Customer"), False)
