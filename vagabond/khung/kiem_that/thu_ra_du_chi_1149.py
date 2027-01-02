"""v1149: rà đợt dự chi chờ duyệt đọc bằng cột thật, chỉ đọc, không đổi gì.

Cách ly (luật bench #592): đợt dựng tay chỉ gồm hoá đơn của ca. `ra_du_chi.dot` chỉ
đọc đúng đợt được gọi; cuối ca kiểm mọi đợt, hồ sơ và sổ cái khác giữ nguyên."""
import frappe

from vagabond import du_chi, ra_du_chi
from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_du_chi_711 import _dau_ngoai, _dot
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua


def _so_cai():
	return tuple(str(x) for x in frappe.db.sql("select count(*), max(modified) from `tabGL Entry`")[0])


@ca("v1149 rà đợt dự chi: đợt chờ duyệt trả đúng một dòng của hoá đơn ca, trong dư nợ không bị chặn, vượt dư nợ là Chưa nên duyệt; chỉ đọc")
def _ra_that():
	hd = _hoa_don_mua(10000000)
	dot = _dot(hd, 6000000, du_chi.TT_CHO_GD)
	truoc, so = _dau_ngoai(""), _so_cai()
	k = ra_du_chi.dot(dot.name)["ket"]
	la("một nhà, đúng tiền", [(x["ncc"], x["tien"], x["so_hd"]) for x in k["rows"]], [(hd.supplier, 6000000.0, 1)])
	dung("đọc được, không rơi vào câu chưa rà được: %s" % k["rows"][0]["ly"], not any("chưa rà được" in x["cau"] for x in k["rows"][0]["ly"]))
	dung("trong dư nợ thì không bị chặn: %s" % k["rows"][0]["ly"], k["rows"][0]["muc"] != lc.CHAN)
	la("chỉ đọc", (_dau_ngoai(""), _so_cai()), (truoc, so))
	frappe.db.set_value(du_chi.DT_DONG, dot.dong[0].name, "so_tra", 12000000)
	k = ra_du_chi.dot(dot.name)["ket"]
	la("vượt dư nợ", (k["muc"], k["rows"][0]["muc"]), (lc.CHAN, lc.CHAN))
	m = du_chi.chi_tiet(dot.name)
	dung("màn đợt vẫn đủ khoá", {"so_du", "so_du_thieu", "an_so_du", "dong", "quyen"} <= set(m))
	frappe.db.set_value(du_chi.DT, dot.name, "trang_thai", du_chi.TT_NHAP)
	la("đợt nháp không rà", ra_du_chi.dot(dot.name), {"ket": None})
