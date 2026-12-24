"""v1022 Chấm công hỏi một câu khi bấm lệch, trên ERPNext THẬT: ô mới có thật, lượt chấm ghi đúng ca, giờ làm thêm chỉ
vào bảng công sau khi có người duyệt, 4G chỉ cho bộ phận được bật.

Cổng kế toán H10.5: chọn "tôi làm thêm" chỉ GỬI tăng ca, giờ hệ số vẫn chờ người phụ trách hay Kế toán duyệt như v957.
Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo, ở tháng sau nữa; cài đặt là khối giả qua patch.
"""

import contextlib
import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import cham_hoi as ch
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi
from vagabond.khung.kiem_that.thu_tang_ca_957 import _loi, _thu_hai

WIFI, BON_G = "203.0.113.77", "198.51.100.77"
DY = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
O_LICH = ["vao_luc", "ra_luc", "nghi_tu", "vang", "ra_truoc", "khong_tc", "cho_xac_nhan"]


@contextlib.contextmanager
def _dung(so=1, **them):
	"""Người giả, cài đặt giả (chỉ Wifi, bật Tăng ca). Trả hộp có hàm xếp ca, bấm chấm, đọc ca."""
	tag = uuid.uuid4().hex[:6]
	_hs, nv, bp, ho = _nguoi(tag, so)
	cd = _cd(**dict({"tang_ca": 1, "ngay_le": [], "chup_anh": 0, "chi_thiet_bi": 1, "kiem": "wifi", "ngoai_vi_tri_cho_duyet": 1,
		"bo_phan": {bp: {"phu_trach": ["Administrator"], "toi_da": 1}}}, **them))
	cd["diem"][0].update({"ip": [WIFI], "vi_do": 10.0, "kinh_do": 106.0})
	h = frappe._dict(cd=cd, bp=bp, ho=ho, nv=nv, ip=WIFI, bg=None, tb="b" * 20 + tag, ngay=[_thu_hai() + datetime.timedelta(days=i) for i in range(3)])

	def xep(i, ca=0, **o):
		ma = cc.dong_moi(h.ngay[i], ho[0], cd["ca"][ca], "d-km", cc.DA_GUI).name
		nen._DA_TAO.append((cc.DT_LICH, ma))
		if o:
			frappe.db.set_value(cc.DT_LICH, ma, o)
		return ma

	def bam(i, gio, y=None, vt=(None, None)):
		h.bg = cc.luc("%s %s:00" % (h.ngay[i], gio))
		r = cc._cham(ho[0], DY, cd, h.tb, vt[0], vt[1], None, "Máy thử", bay_gio=h.bg, y=y)
		if r.get("lich_ca"):
			nen._DA_TAO.append((cc.DT_LICH, r["lich_ca"]))
		return r

	h.xep, h.bam = xep, bam
	h.doc = lambda ma: frappe.db.get_value(cc.DT_LICH, ma, O_LICH, as_dict=True)
	h.don = lambda ma, loai: frappe.get_all(yc.DT, filters={"lich_ca": ma, "loai": loai}, fields=["name", "trang_thai", "so_phut", "gio_ra", "ly_do"], order_by="creation asc")
	h.tinh = lambda ma: cc.tinh_nhieu(cc.dong_lich({"name": ma}), cd, cc.luc("%s 23:00:00" % h.ngay[2]))[0][1]
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ho[0]), patch.object(cc, "_ip", lambda: h.ip), \
			patch.object(cc, "_bay_gio", lambda: h.bg), patch.object(cc, "_vai", lambda: {"Employee"}), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {bp}, set())):
		yield h


def _gio(x):
	return str(x)[11:16] if x else None


@ca("v1022 thật: làm thêm rồi bấm Ra ca MỘT lần, chọn Đúng tôi làm thêm: ra đúng ca chính, tăng ca gửi sẵn nhưng chưa duyệt thì chưa vào bảng công; duyệt xong mới có giờ hệ số; chỉ về trễ thì không gửi gì")
def _lam_them():
	with _dung() as h:
		a, b = h.xep(0), h.xep(1)
		h.bam(0, "05:58")
		r = h.bam(0, "20:33", "lam_them")
		la("ra đúng ca chính, 6 giờ sau ca", (r["loai"], r["lich_ca"], _gio(h.doc(a).ra_luc)), ("Ra ca", a, "20:33"))
		d = h.don(a, "tang_ca")
		la("đã gửi, chờ duyệt, tròn 15 phút", [(x.trang_thai, x.so_phut) for x in d], [(yc.CHO_DUYET, 360)])
		dung("biên nhận nói đã gửi", "Đã gửi tăng ca 6 giờ" in r["them"])
		la("chưa duyệt: đủ công, chưa có giờ hệ số", (h.tinh(a)["k"], h.tinh(a)["cong"], h.tinh(a).get("tc_phut")), ("dung_gio", 1.0, None))
		frappe.db.set_value(yc.DT, d[0].name, "nguoi_gui", "Guest")
		yc.xu_ly(d[0].name, "duyet")
		la("duyệt rồi mới vào bảng công", (h.tinh(a)["tc_phut"], h.tinh(a)["cong"]), (360, 1.0))
		h.bam(1, "05:58")
		r = h.bam(1, "15:30", "ve_tre")
		la("chỉ về trễ", (h.don(b, "tang_ca"), h.doc(b).khong_tc, r["them"]), ([], 1, ""))
		la("không đẻ Ca phát sinh", frappe.db.count(cc.DT_LICH, {"nhan_vien": h.nv[0], "phat_sinh": 1}), 0)


@ca("v1022 thật: hết mức 40 giờ tháng thì lượt Ra ca vẫn ghi, không gửi tăng ca, có câu báo")
def _het_muc():
	with _dung() as h:
		a = h.xep(0)
		k = yc._tao({"loai": "tang_ca", "nhan_vien": h.nv[0], "ho_ten": h.ho[0].ho_ten, "bo_phan": h.bp, "ngay": h.ngay[0], "so_phut": 40 * 60, "he_so": 1.5, "ly_do": "Ca kiểm",
			"nguoi_gui": "Guest", "cap_can": 1, "trang_thai": yc.DA_DUYET})
		nen._DA_TAO.append((yc.DT, k.name))
		h.bam(0, "05:58")
		r = h.bam(0, "16:30", "lam_them")
		la("Ra ca vẫn ghi", (r["loai"], _gio(h.doc(a).ra_luc), h.don(a, "tang_ca")), ("Ra ca", "16:30", []))
		dung("có câu báo", "hết mức tăng ca" in r["them"])


@ca("v1022 thật: ra ca rồi vào lại nối tiếp ca cũ, không thêm Ca phát sinh; nghỉ giữa ca rồi vào lại chỉ trừ phần quá phút nghỉ của ca; quên Ra ca sau khi vào lại vẫn tính tới lần ra trước")
def _vao_lai():
	with _dung() as h:
		a, b = h.xep(0), h.xep(1)
		h.bam(0, "06:00")
		h.bam(0, "14:32")
		r = h.bam(0, "14:40")
		x = h.doc(a)
		la("vào lại đúng ca", (r["loai"], r["lich_ca"], x.ra_luc, [(_gio(p), _gio(q)) for p, q in cc.ds_vang(x)], _gio(x.ra_truoc)), (cc.VAO_LAI, a, None, [("14:32", "14:40")], "14:32"))
		la("quên Ra ca sau đó: vẫn đủ công", (h.tinh(a)["k"], h.tinh(a)["cong"]), ("dung_gio", 1.0))
		h.bam(0, "16:38", "lam_them")
		la("làm thêm trừ 8 phút vắng: 120 phút", [x.so_phut for x in h.don(a, "tang_ca")], [120])
		h.bam(1, "06:00")
		la("bấm Nghỉ giữa ca", (h.bam(1, "10:00", "nghi")["loai"], _gio(h.doc(b).nghi_tu), h.doc(b).ra_luc), (cc.NGHI_GIUA, "10:00", None))
		la("vào lại", h.bam(1, "11:00")["loai"], cc.VAO_LAI)
		h.bam(1, "14:30")
		la("ca khai nghỉ 30, vắng 60: trừ thêm 30 phút", h.tinh(b)["gio"], 7.5)
		la("không có Ca phát sinh nào", frappe.db.count(cc.DT_LICH, {"nhan_vien": h.nv[0], "phat_sinh": 1}), 0)


@ca("v1022 thật: nghỉ mà không bấm Vào lại, hết ca mới bấm thì chờ người duyệt; hệ thống không tự duyệt dù đúng Wifi; từ chối thì tính tới lúc bắt đầu nghỉ, không mất cả ca")
def _nghi_khong_vao():
	from vagabond import tu_duyet_cham as td
	with _dung() as h:
		a = h.xep(0)
		h.bam(0, "06:00")
		h.bam(0, "10:00", "nghi")
		r = h.bam(0, "14:31")
		la("Ra ca, chờ duyệt", (r["loai"], r["cho_xac_nhan"], cc.CHUA_VAO_LAI in r["ly_do"]), ("Ra ca", 1, True))
		d = h.don(a, "xac_nhan")
		la("hệ thống không tự duyệt", td.chay([d[0].name], h.bg), [])
		doc = frappe.get_doc(yc.DT, d[0].name)
		yc._khi_tu_choi(doc)
		la("từ chối: về sớm lúc 10:00", (h.tinh(a)["k"], h.tinh(a)["gio"]), ("ve_som", 3.5))


@ca("v1022 thật (Codex 996): từ chối lượt Vào lại thì ca tính đúng tới lúc ra trước đó, không trừ khoảng vắng nằm sau giờ ra")
def _tu_choi_vao_lai():
	with _dung() as h:
		a = h.xep(0)
		h.bam(0, "06:00")
		h.bam(0, "10:00", "nghi")
		h.ip = BON_G
		la("vào lại bằng mạng lạ: chờ duyệt", h.bam(0, "11:00")["cho_xac_nhan"], 1)
		yc._khi_tu_choi(frappe.get_doc(yc.DT, h.don(a, "xac_nhan")[0].name))
		la("ra 10:00, 4 giờ trừ 30 phút nghỉ khai", (_gio(h.doc(a).ra_luc), h.tinh(a)["gio"]), ("10:00", 3.5))
		b = h.xep(1)
		h.ip = WIFI
		h.bam(1, "06:00")
		h.ip = BON_G
		la("ra ca bằng mạng lạ: chờ duyệt", h.bam(1, "14:32")["cho_xac_nhan"], 1)
		h.ip = WIFI
		h.bam(1, "14:40")
		h.bam(1, "17:00")
		yc._khi_tu_choi(frappe.get_doc(yc.DT, h.don(b, "xac_nhan")[0].name))
		x = h.doc(b)
		la("từ chối lượt ra cũ: giữ giờ ra 17:00, ca hết chờ", (_gio(x.vao_luc), _gio(x.ra_luc), x.cho_xac_nhan), ("06:00", "17:00", 0))
		c = h.xep(2)
		h.bam(2, "06:00")
		h.ip = BON_G
		la("nghỉ bằng mạng lạ: chờ duyệt", h.bam(2, "10:00", "nghi")["cho_xac_nhan"], 1)
		h.ip = WIFI
		h.bam(2, "11:00")
		h.bam(2, "14:30")
		yc._khi_tu_choi(frappe.get_doc(yc.DT, h.don(c, "xac_nhan")[0].name))
		x = h.doc(c)
		la("từ chối lượt Nghỉ: không trừ khoảng vắng đó nữa", (_gio(x.ra_luc), cc.ds_vang(x), h.tinh(c)["gio"]), ("14:30", [], 8.0))


@ca("v1022 thật: đến quá sớm rồi vào ca: Ca phát sinh đóng ở giờ vào ca, hết giờ ảo 23:59; lúc đến quên bấm thì lượt về là Ra ca")
def _som():
	with _dung() as h:
		a, b = h.xep(0), h.xep(1)
		ps = h.bam(0, "04:30")["lich_ca"]
		r = h.bam(0, "05:50")
		la("vào ca chính", (r["loai"], r["lich_ca"], _gio(h.doc(a).vao_luc), _gio(h.doc(ps).ra_luc)), ("Vào ca", a, "05:50", "05:50"))
		h.bam(0, "14:31")
		la("ca phát sinh 1,33 giờ, ca chính đủ công", (round(h.tinh(ps)["gio"], 2), h.tinh(a)["cong"]), (1.33, 1.0))
		r = h.bam(1, "14:20", "quen_vao")
		la("quên vào", (r["loai"], r["lich_ca"], h.doc(b).vao_luc, _gio(h.doc(b).ra_luc)), ("Ra ca", b, None, "14:20"))
		r = h.bam(1, "14:22", "quen_vao")
		la("trả lời Đang về lần nữa: vẫn là Ra ca, không ghi giờ vào", (r["loai"], r["lich_ca"], h.doc(b).vao_luc, _gio(h.doc(b).ra_luc)), ("Ra ca", b, None, "14:22"))
		the = ch.the_thieu(h.ho[0], cc.tinh_nhieu(cc.dong_lich({"name": b}), h.cd, h.bg), h.cd, h.bg)
		la("thẻ hỏi giờ đến", (the["ma"], the["dau"], [(x["gio"], x["ngay"]) for x in the["goi_y"]]), (b, "vao", [("06:00", 0)]))


@ca("v1022 thật: khai bù giờ về: giờ của lần ra trước ghi ngay; giờ tự khai thành yêu cầu Bổ sung công chờ duyệt, chưa đổi giờ công; gửi hai lần, ca người khác, giờ chưa tới đều bị chặn")
def _bu():
	with _dung(2) as h:
		v = {"vao_luc": "%s 06:00:00"}
		a = h.xep(0, vao_luc=v["vao_luc"] % h.ngay[0], ra_truoc="%s 14:32:00" % h.ngay[0])
		b = h.xep(1, vao_luc=v["vao_luc"] % h.ngay[1])
		h.bg = cc.luc("%s 09:00:00" % h.ngay[2])
		k = ch.bu_gio(a, "ra", "14:32")
		la("ghi ngay", (k["ghi"], h.tinh(a)["k"], [x.trang_thai for x in h.don(a, "bo_sung")]), (1, "dung_gio", [yc.DA_DUYET]))
		dung("khai lần nữa bị chặn", "đủ giờ" in _loi(ch.bu_gio, a, "ra", "15:00"))
		k = ch.bu_gio(b, "ra", "14:30")
		la("chờ duyệt, chưa đổi giờ công", (k["ghi"], h.tinh(b)["k"], [x.trang_thai for x in h.don(b, "bo_sung")]), (0, "quen_ra", [yc.CHO_DUYET]))
		dung("gửi hai lần bị chặn", "đang chờ" in _loi(ch.bu_gio, b, "ra", "14:45"))
		h.bg = cc.luc("%s 15:00:00" % h.ngay[1])
		dung("giờ chưa tới", "chưa tới" in _loi(ch.bu_gio, b, "ra", "15:30"))
		with patch.object(cc, "toi", lambda: h.ho[1]):
			dung("ca người khác", "Không thấy ca của bạn" in _loi(ch.bu_gio, b, "ra", "14:30"))


@ca("v1022 thật (Codex 996): giờ giao xong đơn cuối chỉ lấy đơn trong đúng ca; đơn của ca tối không thành bằng chứng giờ về của ca sáng")
def _giao_dung_ca():
	from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _don
	with _dung() as h:
		n = h.ngay[0]
		a = h.xep(0, vao_luc="%s 06:00:00" % n)
		b = h.xep(0, gio_vao="18:00", gio_ra="22:00", vao_luc="%s 18:02:00" % n)

		def giao(ma, gio):
			ten = _don(ma, str(n), shipper="Administrator")
			nen._DA_TAO.append(("Van Don", ten))
			frappe.db.set_value("Van Don", ten, {"trang_thai": "Đã giao", "giao_luc": "%s %s:00" % (n, gio)}, update_modified=False)
		k = lambda ma: _gio(ch.giao_cuoi("Administrator", cc.dong_lich({"name": ma})[0]))
		giao("1022A", "20:00")
		la("chỉ có đơn ca tối", (k(a), k(b)), (None, "20:00"))
		giao("1022B", "14:10")
		la("có đơn ca sáng", (k(a), k(b)), ("14:10", "20:00"))


@ca("v1022 thật QT-33: bộ phận bật 4G: Ra ca xa điểm làm ghi ngay, Vào ca xa điểm làm chờ duyệt, ở điểm làm thì ghi ngay; bộ phận không bật thì 4G vẫn chờ duyệt")
def _bon_g():
	xa, gan = (10.5, 106.5), (10.0, 106.0)
	with _dung() as h:
		h.xep(0), h.xep(1)
		h.ip = BON_G
		la("chưa bật", h.bam(0, "06:00", vt=gan)["cho_xac_nhan"], 1)
		h.cd["bo_phan"][h.bp]["cham_4g"] = 1
		la("ra ca ở xa", h.bam(0, "14:30", vt=xa)["cho_xac_nhan"], 0)
		la("vào ca ở xa", h.bam(1, "05:55", vt=xa)["cho_xac_nhan"], 1)
		la("ra ca không có định vị", h.bam(1, "14:30")["cho_xac_nhan"], 1)
		h.xep(2)
		la("vào ca ở điểm làm", h.bam(2, "05:55", vt=gan)["cho_xac_nhan"], 0)
