"""v1352 Nút Xuất Excel ở Bảng chấm công (chip Tuần, Tháng): mỗi nhân viên một dòng, mỗi ngày một cột.

Kế toán 01/01/2027: "xuất bảng chấm công phải theo ngày chứ không tính chung", anh Việt đồng ý cùng ngày. Trang đầu dùng
ĐÚNG trang chấm công của tệp tính lương (tep_luong_mau, mẫu Phòng Nhân sự), số lấy từ cùng nguồn bang_ns.du_lieu; khác ở
chỗ tải được khi chưa khoá kỳ, theo phạm vi và bộ lọc của người xuất, và chỉ rõ ngày quên chấm để sửa trước khi khoá.
Trang hai giữ bảng số tổng như trước. Tệp không có lương, số giấy tờ, số tài khoản.
"""
import datetime

QUEN, CHO_DUYET, KHONG_PHEP = "?", "CD", "KP"
DAU = {"quen_vao": QUEN, "quen_ra": QUEN, "phat_sinh": CHO_DUYET, "nghi_khong_phep": KHONG_PHEP}
THU_TU = (QUEN, CHO_DUYET, KHONG_PHEP)


def dau_ngay(dong):
	"""THUẦN: {ngày trong tháng: dấu} của những ngày cần để ý: quên chấm (?), lượt chấm hay Ca phát sinh chờ duyệt
	nên giờ còn có thể bị bỏ (CD), nghỉ không phép (KP). Ngày có nhiều dấu thì lấy dấu đứng trước."""
	ra = {}
	for x in dong or []:
		k, moi = int(str(x["ngay"])[8:10]), DAU.get(x.get("k"))
		if moi != QUEN and int(x.get("cho_xac_nhan") or 0):
			moi = CHO_DUYET
		if moi and (k not in ra or THU_TU.index(moi) < THU_TU.index(ra[k])):
			ra[k] = moi
	return ra


def trong_lam(n, d):
	"""THUẦN: ngày d nằm trong thời gian người này làm việc (từ ngày vào tới ngày nghỉ việc)."""
	return not (n.get("ngay_vao") and str(d) < n["ngay_vao"]) and not (n.get("ngay_nghi") and str(d) > n["ngay_nghi"])


def o_le(n, cham, le, co_ca, hom_nay):
	"""THUẦN: các ngày ghi PH: lễ đã tới, người toàn thời gian đang làm việc, ngày đó không có ca nào ở bất kỳ nơi nào, không có ô khác."""
	if not str(n.get("loai") or "").lower().startswith("toàn"):
		return {}
	return {d.day: "PH" for d in le if d <= hom_nay and d.day not in cham and str(d) not in co_ca and trong_lam(n, d)}


def tach_thu_viec(dong, tong_cong, la_thu_viec):
	"""THUẦN: (công thử việc, công chính thức), cộng lại đúng bằng tong_cong. Người chuyển chính thức giữa kỳ mà có Ca phát sinh
	thì để trống cả hai: công Ca phát sinh có trần cả tháng, không chia được theo ngày."""
	co = [x for x in dong or [] if float(x.get("cong") or 0) > 0]
	if not co or not tong_cong:
		return None, None
	thu = [x for x in co if la_thu_viec(x["ngay"])]
	if len(thu) == len(co):
		return tong_cong, None
	if not thu:
		return None, tong_cong
	if any(int(x.get("phat_sinh") or 0) for x in co):
		return None, None
	a = round(sum(float(x["cong"]) for x in thu), 3)
	return a, round(tong_cong - a, 3)


# ------------------------------------------------------------- phần chạm Frappe

def _nghi_ca_ky(d0, d1):
	"""Nhân viên có yêu cầu nghỉ đã duyệt trong kỳ: nghỉ cả tháng thì không có ca nào nhưng vẫn phải có dòng trong bảng công."""
	import frappe
	from vagabond import yeu_cau_ns as yc
	return set(frappe.get_all(yc.DT, filters={"loai": "nghi", "trang_thai": yc.DA_DUYET, "tu_ngay": ["<=", d1], "den_ngay": [">=", d0]},
		pluck="nhan_vien", limit_page_length=0))


def so_lieu(kq, du_nguoi=False):
	"""Số liệu của trang theo ngày. kq: lam_bang_cong tuần hay tháng, đã lọc theo quyền và bộ lọc. du_nguoi: người xem cả tiệm và
	không lọc gì, thì thêm người nghỉ phép cả kỳ (trừ người Kế toán chọn ẩn khỏi tệp Phòng Nhân sự)."""
	from vagabond import bang_ns, cham_cong as cc, nghi_tuan_ns, tang_ca, yeu_cau_ns as yc
	d0, d1, hn, cd = cc.ngay(kq["tu"]), cc.ngay(kq["den"]), cc._hom_nay(), cc._cd()
	ngay_ds = [d0 + datetime.timedelta(days=i) for i in range((d1 - d0).days + 1)]
	theo = {n["nhan_vien"]: n for n in kq["nguoi"]}
	them = _nghi_ca_ky(d0, d1) - set(theo) if du_nguoi else set()
	du = bang_ns.du_lieu(kq["thang"], chi_nv=set(theo) | them, them_nv=set(theo), bang=theo, khoang=(d0, d1))
	nguoi = sorted(du["nguoi"], key=lambda n: (n["bo_phan"] or "", n["ho_ten"] or "", n["ma"]))
	le = [d for d in ngay_ds if tang_ca.la_le(d, cd.get("ngay_le"), cd.get("bo_le"))]
	ca_le = {}
	if le and nguoi:
		for r in cc.dong_lich({"ngay": ["in", le], "nhan_vien": ["in", [n["nhan_vien"] for n in nguoi]], "trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]}):
			ca_le.setdefault(r.nhan_vien, set()).add(str(r.ngay))
	la_thang = kq["che_do"] == "thang"
	nghi = nghi_tuan_ns.cua([n["nhan_vien"] for n in nguoi]) if la_thang and kq["thang"] >= nghi_tuan_ns.TU_THANG else None
	dau = {}
	for n in nguoi:
		nv = n["nhan_vien"]
		dong, o = (theo.get(nv) or {}).get("dong") or [], du["cham"][nv]
		o.update(o_le(n, o, le, ca_le.get(nv, ()), hn))
		dau[nv] = dau_ngay(dong)
		n["cong_thu_viec"], n["cong_chinh_thuc"] = tach_thu_viec(dong, n.get("cong"),
			lambda d, n=n: yc.dang_thu_viec(n.get("het_thu_viec"), n.get("ngay_chinh_thuc"), cc.ngay(d)))
		if nghi is not None and str(n.get("loai") or "").lower().startswith("toàn"):
			n["cong_chuan"] = nghi_tuan_ns.ngay_cong(d0, len(ngay_ds), nghi_tuan_ns.so_ngay(nghi.get(nv), kq["thang"]))
		if not la_thang:   # số phép là số của cả tháng, không đặt cạnh công một tuần
			n["phep_thang"] = n["phep_con"] = None
	return dict(du, nguoi=nguoi, ngay_ds=ngay_ds, le={d.day for d in le}, dau=dau, hom_nay=hn)


def lam_tep(kq, tong_hop, ghi_chu, du_nguoi=False):
	"""Tệp Excel (bytes): trang theo ngày, rồi trang số tổng. tong_hop: các dòng của cham_cong.bang_xuat, chưa có ghi chú."""
	import io
	from openpyxl import Workbook
	from vagabond import tep_luong_mau as tm
	wb = Workbook()
	wb.remove(wb.active)
	tm.dung_cham(wb, so_lieu(kq, du_nguoi), ghi_chu)
	w = wb.create_sheet("Tong hop")
	for dong in [[ghi_chu]] + tong_hop:
		w.append([tm.an_toan(x) for x in dong])
	b = io.BytesIO()
	wb.save(b)
	return b.getvalue()
