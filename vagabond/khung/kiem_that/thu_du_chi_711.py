"""v711 (#646, Codex PR #647): giám đốc duyệt đợt dự chi thì APP đứng ở bước Nháp,
kế hoạch đã duyệt vẫn được giữ cho tới khi APP đi tiếp.

Cách ly (luật bench #592): đợt dựng tay, CHỈ gồm hoá đơn của ca. Không gọi
`du_chi.soan` (hàm đó đọc mọi hoá đơn còn nợ của site). `du_chi.chot` chỉ chạm
đúng đợt được gọi. Mọi phép đọc đều lọc về hoá đơn của ca, và cuối mỗi ca có phép
kiểm chứng minh các đợt, các hồ sơ thanh toán khác của site giữ nguyên.
"""
import frappe
from frappe.utils import add_days, getdate, now_datetime, today

from vagabond import du_chi, ho_so_tt as hs, lich_du_chi, phan_bo_app
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua
from vagabond.khung.kiem_that.thu_phan_bo_app import _chan

APP = "Vagabond Ho So TT"


def _dot(hd, so_tra, trang_thai):
	"""Một đợt chỉ có MỘT dòng: hoá đơn của ca. Mã đợt riêng của ca, không đụng mã thật."""
	d = frappe.new_doc(du_chi.DT)
	d.ma = "DC-KT711-%s" % frappe.generate_hash(length=6)
	d.ngay_dot = add_days(today(), 7)
	d.trang_thai = trang_thai
	d.nguoi_lap = frappe.session.user
	if trang_thai == du_chi.TT_DA_DUYET:
		d.gd_boi, d.gd_luc = frappe.session.user, now_datetime()
	no = float(hd.outstanding_amount)
	d.append("dong", {"nha_cung_cap": hd.supplier, "ten_ncc": hd.supplier_name, "hoa_don": hd.name, "so_hd_ncc": hd.bill_no,
		"ngay_hd": hd.posting_date, "han_du_tinh": d.ngay_dot, "con_no": no, "dang_giu": 0, "co_the_tra": no,
		"so_tra": so_tra, "gia_han": no - so_tra})
	d.tong_de_nghi, d.tong_tra, d.tong_gia_han = no, so_tra, no - so_tra
	d.flags.vgb_du_chi = True
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _dau_ngoai(dot, ds_app=()):
	"""Dấu của mọi đợt và mọi hồ sơ thanh toán KHÔNG thuộc ca: số bản ghi và lần sửa cuối."""
	a = frappe.db.sql("select count(*), max(modified) from `tabVagabond Dot Chi` where name!=%s", (dot,))[0]
	loc = tuple(ds_app) or ("",)
	b = frappe.db.sql("select count(*), max(modified) from `tabVagabond Ho So TT` where name not in %s", (loc,))[0]
	return [tuple(str(x) for x in a), tuple(str(x) for x in b)]


def _giu_cua(hd):
	return du_chi.dong_dot_giu(hoa_don=[hd])


@ca("v711 Codex #647: giám đốc duyệt đợt, chốt THẬT lập APP ở Nháp, không chữ ký duyệt, đúng người lập và số tiền; APP nháp chưa trả được; kế hoạch vẫn được giữ, gửi duyệt APP thì chuyển sang phan_bo_app giữ")
def _chot_ra_app_nhap():
	hd = _hoa_don_mua(10000000)
	dot = _dot(hd, 6000000, du_chi.TT_DA_DUYET)
	truoc = _dau_ngoai(dot.name)
	kq = du_chi.chot(dot.name)
	la("lập đúng một APP, không lỗi", (len(kq["lap"]), kq["loi"], kq["con"]), (1, [], 0))
	app = frappe.get_doc(APP, kq["lap"][0])
	_DA_TAO.append((app.doctype, app.name))
	la("APP đứng ở bước Nháp", app.trang_thai, hs.TT_NHAP)
	la("APP không mang chữ ký duyệt nào của đợt", [bool(app.fin_boi), bool(app.fin_luc), bool(app.gd_boi), bool(app.gd_luc)], [False] * 4)
	la("APP đứng tên người lập đợt", app.nguoi_tao, dot.nguoi_lap)
	la("APP đúng nhà cung cấp, hoá đơn, số trả của đợt", (app.nha_cung_cap, [(d.hoa_don, float(d.so_tien)) for d in app.dong], float(app.tong_tien)),
		(hd.supplier, [(hd.name, 6000000.0)], 6000000.0))
	la("APP mang dấu nguồn là đợt", app.ghi_chu, du_chi.ghi_chu_app(dot.name))
	dot.reload()
	la("đợt Đã chốt, dòng trỏ về APP", (dot.trang_thai, dot.dong[0].ho_so_app), (du_chi.TT_DA_CHOT, app.name))
	# Chưa qua luồng duyệt APP thì chưa trả được, và sổ chưa có gì.
	dung("APP nháp không đánh dấu đã trả được", bool(_chan(lambda: hs.danh_dau_da_tra(app.name, gui_thu=0))))
	hd.reload()
	la("dư nợ hoá đơn giữ nguyên", float(hd.outstanding_amount), 10000000.0)
	la("không có bút toán thanh toán nào trỏ về hoá đơn", frappe.db.count("Payment Entry Reference", {"reference_name": hd.name}), 0)
	app.reload()
	la("sau lần thử trả, APP vẫn Nháp", app.trang_thai, hs.TT_NHAP)
	# Kế hoạch đã duyệt vẫn được giữ trong lúc bổ sung chứng từ.
	la("APP nháp chưa nằm trong phần phan_bo_app giữ", phan_bo_app.dang_giu_chi_tiet(hoa_don=[hd.name]), {})
	giu = _giu_cua(hd.name)
	la("dòng đợt vẫn giữ kế hoạch 6 triệu", [(r["dot"], float(r["so_tra"]), r["ho_so_app"]) for r in giu], [(dot.name, 6000000.0, app.name)])
	la("một hoá đơn một đợt: hoá đơn vẫn thuộc đợt này", du_chi._hd_trong_dot_khac("", [hd.name]).get(hd.name), dot.name)
	# Lịch dự chi dùng đúng hàm này (ca khung chốt _dot_dong gọi du_chi.dong_dot_giu). Ghép lịch
	# THUẦN từ dòng của ca: 6 triệu ngày đợt là kế hoạch đã duyệt, 4 triệu còn lại dời đợt kế.
	hom = getdate(today())
	muc = lich_du_chi.ghep_muc(hom, add_days(hom, 60),
		[{"hoa_don": hd.name, "ncc": hd.supplier, "ten_ncc": hd.supplier_name, "co_the_tra": 10000000, "han": hom}], giu, [], [], [], set())
	la("Lịch dự chi vẫn có 6 triệu của đợt, không quay về đề xuất cả 10 triệu", sorted((x["nguon"], float(x["so_tien"])) for x in muc), [("dot", 6000000.0), ("may", 4000000.0)])
	# Thu mua gửi duyệt APP: từ đây phan_bo_app giữ, dòng đợt thôi giữ (không đếm hai lần).
	app.trang_thai = hs.TT_CHO_FIN
	app.save(ignore_permissions=True)
	la("APP đã gửi duyệt: dòng đợt thôi giữ", _giu_cua(hd.name), [])
	la("APP đã gửi duyệt: phan_bo_app giữ đúng 6 triệu", sum(float(v) for v in phan_bo_app.dang_giu_chi_tiet(hoa_don=[hd.name]).values()), 6000000.0)
	dung("đợt đã chốt thì chốt lại bị chặn, không lập APP thứ hai", bool(_chan(lambda: du_chi.chot(dot.name))))
	la("không có APP thứ hai cho hoá đơn của ca", frappe.db.count("Vagabond Ho So TT Dong", {"hoa_don": hd.name}), 1)
	la("mọi đợt và hồ sơ thanh toán khác của site giữ nguyên", _dau_ngoai(dot.name, [app.name]), truoc)


@ca("v711: đợt nháp chỉ giữ hoá đơn đang chọn trả (số trả 0 không giữ); huỷ đợt thì thôi giữ")
def _nhap_giu_dong_dang_chon():
	hd = _hoa_don_mua(4000000)
	dot = _dot(hd, 0, du_chi.TT_NHAP)
	truoc = _dau_ngoai(dot.name)
	la("dòng số trả 0 vẫn là dòng của đợt nháp", [float(r["so_tra"]) for r in _giu_cua(hd.name)], [0.0])
	la("nhưng không giữ hoá đơn khỏi đợt khác", du_chi._hd_trong_dot_khac("", [hd.name]).get(hd.name), None)
	frappe.db.set_value(du_chi.DT_DONG, dot.dong[0].name, {"so_tra": 4000000, "gia_han": 0})
	la("chọn trả thì hoá đơn thuộc đợt này", du_chi._hd_trong_dot_khac("", [hd.name]).get(hd.name), dot.name)
	la("đang xét chính đợt này thì không tự chặn mình", du_chi._hd_trong_dot_khac(dot.name, [hd.name]).get(hd.name), None)
	du_chi.duyet(dot.name, "huy")
	la("đợt đã huỷ", frappe.db.get_value(du_chi.DT, dot.name, "trang_thai"), du_chi.TT_HUY)
	la("huỷ đợt thì hoá đơn trở lại cho đợt khác", (du_chi._hd_trong_dot_khac("", [hd.name]).get(hd.name), _giu_cua(hd.name)), (None, []))
	la("mọi đợt và hồ sơ thanh toán khác của site giữ nguyên", _dau_ngoai(dot.name), truoc)
