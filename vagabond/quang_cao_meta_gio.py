# -*- coding: utf-8 -*-
"""Màn Quảng cáo Meta: số theo khung giờ, theo chiến dịch, gợi ý và nút Áp dụng
ngân sách (anh Việt duyệt 09/12/2026, chọn B "Có nút Áp dụng").

Vì sao có tệp này
--------------------------------------------------------------------
Minh Vũ (Marketing) muốn biết giờ nào quảng cáo ra khách để dồn tiền vào giờ đó,
và chiến dịch nào tốn tiền. Connector Meta trong claude.ai hay rớt đăng nhập, nên
anh chọn đường API bằng mã người dùng hệ thống, nằm ngay trong phân hệ Marketing.

Cách làm
--------------------------------------------------------------------
- Đọc Meta lúc mở màn (không lưu bảng mới): một lời gọi insights theo giờ từng
  chiến dịch, một lời gọi theo chiến dịch, một lời gọi danh sách chiến dịch để biết
  ngân sách ngày. Kết quả giữ đệm 1 giờ. Dùng mã đọc (ads_read) của màn Chi phí
  quảng cáo Meta.
- Meta KHÔNG trả lượt mua ngoài Meta (Pixel, web, Conversions API) khi chia theo
  giờ (breakdown loại 1 trong tài liệu Insights API). Vì vậy khung giờ không có số
  đơn: so theo giá mỗi tin nhắn, chỉ tính tiền của chiến dịch có ra tin trong
  khoảng. Cả khoảng không có tin thì mọi khung là Theo dõi, không coi thiếu số là 0
  đơn (Codex #698 vòng 2).
- "Đơn" là lượt mua Meta ghi nhận (Pixel và Conversions API). Từ v762 gồm cả đơn
  chat, đơn quầy đã báo về Meta (meta_don_that.py), nên đây là đơn thật.
- Xếp loại chiến dịch so với giá mỗi đơn chung của cả khoảng: rẻ hơn 20% là Ra
  khách tốt, đắt hơn 50% hoặc tiêu nhiều mà không ra đơn là Tốn tiền. Ít hơn 5 đơn
  cả khoảng thì so theo tin nhắn. Khung giờ luôn so theo tin nhắn (xem trên).
- Gợi ý tối đa 3, dựng từ số (không bịa): tăng 20% ngân sách chiến dịch tốt nhất,
  giảm 20% chiến dịch tốn nhất, khung giờ tốn tiền, khung giờ tốt.
- Nút Áp dụng đổi NGÂN SÁCH NGÀY của chiến dịch thật trên Meta, có chặn:
  * mã riêng quyền ads_management (giám đốc tự tạo, tự dán), thiếu thì không có nút;
  * chỉ Marketing, Giám đốc, System Manager;
  * mỗi lần đổi không quá 20%, mỗi chiến dịch tối đa một lần trong 24 giờ;
  * đọc lại ngân sách trên Meta dưới khoá trước khi đổi; khác số người dùng đã
    thấy thì dừng (ai đó vừa đổi trong Ads Manager);
  * đổi xong đọc lại từ Meta, ghi nhật ký người bấm, số cũ, số mới, số đọc lại;
  * lần gửi chưa xác minh được (đọc lại lệch, lỗi mạng lúc gửi) ghi Chưa khớp và
    vẫn tính vào 24 giờ chờ, vì Meta có thể đã đổi thật.
- Khung giờ chỉ là gợi ý: Meta chỉ chặn giờ ở nhóm quảng cáo dùng ngân sách trọn
  đời, máy không tự đổi lịch. Marketing chỉnh rồi bấm Đã chỉnh để lưu lại.

- Đề xuất tháng (anh Việt chọn 02/01/2027): danh sách việc giám đốc, Marketing nhập tay
  cho cả tháng, nằm trên cùng thẻ Gợi ý. Nội dung là dữ liệu trên site, không nằm
  trong mã. Đã chỉnh, Bỏ qua ghi cùng nhật ký với gợi ý máy, không hết hạn 7 ngày.

Phần THUẦN ở trên, phần chạm Frappe ở dưới dòng `import frappe`.
"""

import hashlib
import json
import re
from datetime import timedelta

# Mỗi khung là [giờ đầu, giờ cuối) theo múi giờ tài khoản quảng cáo.
KHUNG = ((0, 6), (6, 9), (9, 12), (12, 15), (15, 18), (18, 21), (21, 24))
TRAN_DOI = 0.2
CACH_GIO_AP = 24
# v805 (#760): TIN, MUA và rut_ket_qua gom về quang_cao_meta, dùng chung với lượt
# đọc 07:13 và bản tin sáng. Giữ tên ở đây để nơi gọi cũ không đổi.
from vagabond import quang_cao_meta as _QM  # noqa: E402

TIN, MUA, rut_ket_qua = _QM.TIN, _QM.MUA, _QM.rut_ket_qua
MUC_TIEU_NHAN_BIET = {"OUTCOME_AWARENESS", "BRAND_AWARENESS", "REACH", "VIDEO_VIEWS"}
DANG_CHAY = {"ACTIVE"}
MIN_DON = 5
# Nhật ký Áp dụng tính vào 24 giờ chờ: đã đổi, hoặc đã gửi mà chưa xác minh được.
KQ_DA_GUI = ("Thành công", "Chưa khớp")
DEM = "vgb_qcm_gio2"


# Đề xuất tháng: đủ cho một tháng làm việc, và vừa các ô nhật ký (140 ký tự).
DX_TOI_DA_VIEC = 20
DX_DAI_VIEC = 140
DX_DAI_LY_DO = 500


def chuan_thang(s):
	"""'2027-01' hợp lệ thì trả nguyên, sai dạng thì "". THUẦN."""
	s = str(s or "").strip()
	return s if re.fullmatch(r"20[0-9]{2}-(0[1-9]|1[0-2])", s) else ""


def thang_lech(thang, lech):
	"""Tháng cách `thang` một số tháng: ('2027-01', -1) -> '2026-12'. THUẦN."""
	n = int(thang[:4]) * 12 + int(thang[5:]) - 1 + lech
	return "%04d-%02d" % (n // 12, n % 12 + 1)


def ma_viec_thang(thang, viec):
	"""Mã theo tên việc: sửa lý do hay đổi thứ tự thì giữ trạng thái, đổi tên việc là việc mới. THUẦN."""
	gon = " ".join(str(viec or "").split()).lower()
	return "thang:%s:%s" % (thang, hashlib.sha256(gon.encode("utf-8")).hexdigest()[:16])


def doc_viec_thang(thang, noi_dung):
	"""Mỗi dòng 'Việc | Lý do' thành một việc. Trả (danh sách, câu lỗi). THUẦN."""
	ra, da_co = [], set()
	for dong in str(noi_dung or "").splitlines():
		viec, _, ly_do = dong.partition("|")
		viec, ly_do = " ".join(viec.split()), " ".join(ly_do.split())
		if not viec and not ly_do:
			continue
		if not viec:
			return [], "Có dòng chỉ có lý do. Ghi việc cần làm trước dấu |."
		if len(viec) > DX_DAI_VIEC:
			return [], "Việc \"%s...\" dài quá %d ký tự. Chuyển bớt chữ sang sau dấu |." % (viec[:40], DX_DAI_VIEC)
		if len(ly_do) > DX_DAI_LY_DO:
			return [], "Lý do của việc \"%s\" dài quá %d ký tự." % (viec[:40], DX_DAI_LY_DO)
		ma = ma_viec_thang(thang, viec)
		if ma in da_co:
			return [], "Việc \"%s\" đang ghi hai lần. Gộp lại thành một dòng." % viec[:60]
		da_co.add(ma)
		ra.append({"ma": ma, "tieu_de": viec, "ly_do": ly_do})
	if len(ra) > DX_TOI_DA_VIEC:
		return [], "Mỗi tháng tối đa %d việc, đang có %d." % (DX_TOI_DA_VIEC, len(ra))
	return ra, ""


def _so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def gio_tu_nhan(s):
	"""'15:00:00 - 15:59:59' -> 15. Sai dạng thì None. THUẦN."""
	try:
		g = int(str(s or "").strip()[:2])
	except ValueError:
		return None
	return g if 0 <= g <= 23 else None


def gio_rong():
	return [{"gio": g, "tien": 0, "tin": 0, "tien_tin": 0} for g in range(24)]


def gop_gio(dong):
	"""24 giờ, mỗi giờ tiền, tin, và tiền của chiến dịch có ra tin trong cả khoảng
	(tien_tin). Không có số đơn: Meta không trả lượt mua ngoài Meta khi chia theo giờ,
	thiếu số không được hiểu là 0 đơn. Dòng không có campaign_id coi là một chiến
	dịch. THUẦN."""
	ra, ds, tin_cd = gio_rong(), [], {}
	for r in dong or []:
		g = gio_tu_nhan(r.get("hourly_stats_aggregated_by_advertiser_time_zone"))
		if g is None:
			continue
		cd = str(r.get("campaign_id") or "")
		tin = rut_ket_qua(r.get("actions"))["tin"]
		ds.append((g, cd, int(round(_so(r.get("spend")))), tin))
		tin_cd[cd] = tin_cd.get(cd, 0) + tin
	for g, cd, tien, tin in ds:
		ra[g]["tien"] += tien
		ra[g]["tin"] += tin
		if tin_cd.get(cd):
			ra[g]["tien_tin"] += tien
	return ra


def chi_so(tong_don):
	"""So theo đơn khi cả khoảng có từ 5 đơn, ít hơn thì theo tin nhắn. THUẦN."""
	return "don" if int(tong_don or 0) >= MIN_DON else "tin"


def xep_loai(tien, kq, tb, tong_tien):
	"""tot / theo / ton so với giá mỗi kết quả chung tb. THUẦN.
	Tiêu dưới 5% tổng mà chưa ra kết quả thì còn Theo dõi, chưa đủ để kết luận."""
	tien, kq = _so(tien), int(kq or 0)
	if tien <= 0:
		return "theo"
	if kq <= 0:
		return "ton" if tong_tien and tien >= 0.05 * tong_tien else "theo"
	if not tb:
		return "theo"
	gia = tien / kq
	if gia <= 0.8 * tb:
		return "tot"
	if gia >= 1.5 * tb:
		return "ton"
	return "theo"


def tong(ds):
	t = {"tien": 0, "tin": 0, "don": 0, "doanh_thu": 0}
	for r in ds or []:
		for k in t:
			t[k] += int(r.get(k) or 0)
	return t


def _cong(ds, k):
	return sum(int(x.get(k) or 0) for x in ds or [])


def gia_tin_khung(ds):
	"""Giá mỗi tin chung của các giờ (khung): tiền chiến dịch ra tin chia số tin. THUẦN."""
	tin = _cong(ds, "tin")
	return _cong(ds, "tien_tin") / tin if tin else 0


def gop_khung(gio24):
	"""Bảy khung giờ, mỗi khung tiền, phần trăm tiền, tin, tiền chiến dịch ra tin,
	loại. So theo giá mỗi tin của chiến dịch ra tin; cả khoảng không có tin thì mọi
	khung là Theo dõi. THUẦN."""
	tien, tin, tien_tin = _cong(gio24, "tien"), _cong(gio24, "tin"), _cong(gio24, "tien_tin")
	tb = gia_tin_khung(gio24)
	ra = []
	for a, b in KHUNG:
		s = [g for g in gio24 or [] if a <= g["gio"] < b]
		k = {"dau": a, "cuoi": b, "tien": _cong(s, "tien"), "tin": _cong(s, "tin"), "tien_tin": _cong(s, "tien_tin")}
		k["phan_tram"] = int(round(k["tien"] * 100.0 / tien)) if tien else 0
		k["loai"] = xep_loai(k["tien_tin"], k["tin"], tb, tien_tin) if tin else "theo"
		ra.append(k)
	return ra


def doc_chien_dich(dong_insight, dong_cd):
	"""Ghép số insights theo chiến dịch với ngân sách ngày, trạng thái. THUẦN."""
	cd = {str(c.get("id")): c for c in (dong_cd or [])}
	ra = []
	for r in dong_insight or []:
		ma = str(r.get("campaign_id") or "")
		c = cd.get(ma) or {}
		kq = rut_ket_qua(r.get("actions"), r.get("action_values"))
		ns = c.get("daily_budget")
		ra.append({
			"ma": ma, "ten": str(r.get("campaign_name") or c.get("name") or ma)[:140],
			"muc_tieu": str(r.get("objective") or c.get("objective") or ""),
			"tien": int(round(_so(r.get("spend")))), "tin": kq["tin"], "don": kq["don"], "doanh_thu": kq["doanh_thu"],
			"bam": int(_so(r.get("clicks"))),
			"ngan_sach_ngay": int(_so(ns)) if ns not in (None, "") else None,
			"dang_chay": 1 if str(c.get("effective_status") or "") in DANG_CHAY else 0,
		})
	ra.sort(key=lambda x: -x["tien"])
	return ra


def xep_loai_cd(ds, chi=None):
	t = tong(ds)
	chi = chi or chi_so(t["don"])
	tb = (t["tien"] / t[chi]) if t[chi] else 0
	for r in ds:
		r["loai"] = "xam" if r.get("muc_tieu") in MUC_TIEU_NHAN_BIET else xep_loai(r["tien"], r[chi], tb, t["tien"])
	return ds


def lam_tron(x):
	"""Ngân sách tròn nghìn đồng. THUẦN."""
	return int(round(_so(x) / 1000.0)) * 1000


def kiem_muc_doi(cu, moi, tran=TRAN_DOI):
	"""Lý do không cho đổi, rỗng là được. Cho lệch 1.000đ do làm tròn. THUẦN."""
	cu, moi = _so(cu), _so(moi)
	if cu <= 0:
		return "Chiến dịch này không đặt ngân sách ngày ở cấp chiến dịch."
	if moi <= 0 or moi != int(moi):
		return "Ngân sách mới không hợp lệ."
	if abs(moi - cu) > cu * tran + 1000:
		return "Mỗi lần chỉ được đổi tối đa %d%% ngân sách." % int(tran * 100)
	if moi == cu:
		return "Ngân sách mới bằng ngân sách hiện tại."
	return ""


def _k(v):
	return "{:,}".format(int(round(_so(v) / 1000.0))).replace(",", ".") + "k"


def _tr(v):
	return ("%.1f" % (_so(v) / 1e6)).replace(".", ",") + " tr"


def goi_y(khung, cds, so_ngay, chi=None):
	"""Tối đa 3 gợi ý dựng từ số. Gợi ý ngân sách có hanh_dong để nút Áp dụng dùng;
	gợi ý khung giờ không có (Meta không đổi được giờ bằng một nút). THUẦN."""
	t = tong(cds)
	chi = chi or chi_so(t["don"])
	ten_kq = "đơn" if chi == "don" else "tin"
	tb = (t["tien"] / t[chi]) if t[chi] else 0
	ra = []
	tot = [c for c in cds if c.get("loai") == "tot" and c.get("dang_chay") and c.get("ngan_sach_ngay")]
	tot.sort(key=lambda c: (-c[chi], c["tien"]))
	if tot:
		c = tot[0]
		moi = lam_tron(c["ngan_sach_ngay"] * (1 + TRAN_DOI))
		if kiem_muc_doi(c["ngan_sach_ngay"], moi):
			moi = int(c["ngan_sach_ngay"] * (1 + TRAN_DOI))
		ra.append({"ma": "tang:%s" % c["ma"], "loai": "tot", "tieu_de": "Tăng ngân sách %s" % c["ten"],
			"ly_do": "%d ngày: %d %s, %s mỗi %s, rẻ hơn mức chung %s. Đề xuất tăng 20%%: %s lên %s mỗi ngày." % (
				so_ngay, c[chi], ten_kq, _k(c["tien"] / c[chi]), ten_kq, _k(tb), _k(c["ngan_sach_ngay"]), _k(moi)),
			"hanh_dong": {"chien_dich": c["ma"], "tai_khoan": c.get("tai_khoan"), "ten": c["ten"], "cu": c["ngan_sach_ngay"], "moi": moi}})
	ton = [c for c in cds if c.get("loai") == "ton" and c.get("dang_chay")]
	ton.sort(key=lambda c: -c["tien"])
	if ton:
		c = ton[0]
		ly = "%d ngày tiêu %s, %s" % (so_ngay, _tr(c["tien"]), ("%d %s, %s mỗi %s" % (c[chi], ten_kq, _k(c["tien"] / c[chi]), ten_kq))
			if c[chi] else "chưa ra %s nào" % ten_kq)
		if c.get("ngan_sach_ngay"):
			moi = lam_tron(c["ngan_sach_ngay"] * (1 - TRAN_DOI))
			if kiem_muc_doi(c["ngan_sach_ngay"], moi):
				moi = int(c["ngan_sach_ngay"] * (1 - TRAN_DOI)) + 1
			ra.append({"ma": "giam:%s" % c["ma"], "loai": "ton", "tieu_de": "Giảm ngân sách %s" % c["ten"],
				"ly_do": ly + ". Đề xuất giảm 20%%: %s xuống %s mỗi ngày, hoặc xem lại nội dung trước khi tăng tiền." % (
					_k(c["ngan_sach_ngay"]), _k(moi)),
				"hanh_dong": {"chien_dich": c["ma"], "tai_khoan": c.get("tai_khoan"), "ten": c["ten"], "cu": c["ngan_sach_ngay"], "moi": moi}})
		else:
			ra.append({"ma": "xem:%s" % c["ma"], "loai": "ton", "tieu_de": "Xem lại chiến dịch %s" % c["ten"],
				"ly_do": ly + ". Ngân sách đặt ở nhóm quảng cáo nên chỉnh trong Ads Manager.", "hanh_dong": None})
	# Khung giờ so theo tin nhắn của chiến dịch ra tin (Meta không trả đơn theo giờ).
	tbk = gia_tin_khung(khung)
	kt = [k for k in khung if k.get("loai") == "ton"]
	kt.sort(key=lambda k: -k["tien_tin"])
	if kt:
		k = kt[0]
		ra.append({"ma": "khung:%d-%d" % (k["dau"], k["cuoi"]), "loai": "ton",
			"tieu_de": "Bớt tiền khung %dh-%dh" % (k["dau"], k["cuoi"]),
			"ly_do": "%dh-%dh chiến dịch tin nhắn tiêu %s trong %d ngày, %s (mức chung %s mỗi tin). "
				"Chỉ chặn được giờ ở nhóm quảng cáo dùng ngân sách trọn đời." % (
				k["dau"], k["cuoi"], _tr(k["tien_tin"]), so_ngay,
				("ra %d tin, %s mỗi tin" % (k["tin"], _k(k["tien_tin"] / k["tin"]))) if k["tin"] else "chưa ra tin nào",
				_k(tbk)), "hanh_dong": None})
	kg = [k for k in khung if k.get("loai") == "tot"]
	kg.sort(key=lambda k: -k["tin"])
	if kg:
		k = kg[0]
		ra.append({"ma": "khung:%d-%d" % (k["dau"], k["cuoi"]), "loai": "tot",
			"tieu_de": "Dồn tiền vào khung %dh-%dh" % (k["dau"], k["cuoi"]),
			"ly_do": "%dh-%dh ra %d trên %d tin, %s mỗi tin, rẻ hơn mức chung %s." % (
				k["dau"], k["cuoi"], k["tin"], _cong(khung, "tin"), _k(k["tien_tin"] / k["tin"]), _k(tbk)),
			"hanh_dong": None})
	return ra[:3]


def soan_tin_tuan(ten_tk, goi):
	"""Dòng tin Zalo nhóm Marketing sáng thứ Hai. THUẦN."""
	if not goi:
		return []
	return ["%s: %d gợi ý" % (ten_tk, len(goi))] + ["- %s. %s" % (g["tieu_de"], g["ly_do"]) for g in goi]


TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": "sec_meta_ngan_sach", "fieldtype": "Section Break", "insert_after": "meta_don_that_quay",
			"label": "Nút Áp dụng ngân sách quảng cáo Meta"},
		{"fieldname": "meta_ads_ma_sua", "fieldtype": "Password", "insert_after": "sec_meta_ngan_sach",
			"label": "Mã sửa ngân sách quảng cáo (quyền ads_management)",
			"description": "Giám đốc tự tạo trong Business Manager rồi tự dán vào đây. Có mã này thì thẻ Gợi ý của màn "
				"Quảng cáo Meta có nút Áp dụng, đổi ngân sách ngày của chiến dịch, mỗi lần tối đa 20%. Để trống là chỉ gợi ý."},
	],
}


# ------------------------------------------------------------------ phần chạm Frappe
import frappe  # noqa: E402
from frappe.utils import add_to_date, getdate, now_datetime, nowdate  # noqa: E402

from vagabond import quang_cao_meta as Q  # noqa: E402

DT_NK = "Vagabond Doi Ngan Sach QC"
DT_DX = "Vagabond De Xuat Thang QC"
QUYEN_AP = {"System Manager", "Giám đốc", "AP Giám đốc", "Marketing"}
MA_TIN_TUAN = "mkt_meta_goi_y"
HAN_DEM = 3600


def _ma_sua():
	from frappe.utils.password import get_decrypted_password

	try:
		return get_decrypted_password(Q.CAI_DAT, Q.CAI_DAT, "meta_ads_ma_sua", raise_exception=False) or ""
	except Exception:
		return ""


def _khoang(so_ngay=None, tu=None, den=None):
	den = getdate(den) if den else getdate(nowdate()) - timedelta(days=1)
	if tu:
		tu = getdate(tu)
	else:
		n = int(so_ngay or 14)
		tu = den - timedelta(days=max(1, min(n, 90)) - 1)
	if tu > den:
		tu, den = den, tu
	return tu, den


def _tai_khoan(tk):
	cfg, _ = Q._cau_hinh()
	ds = cfg.get("tai_khoan") or []
	if tk:
		tk = (Q.chuan_tai_khoan(tk) or [None])[0]
		if tk not in ds:
			frappe.throw("Tài khoản quảng cáo này chưa khai ở Cài đặt, mục Chi phí quảng cáo Meta.")
		return [tk]
	return ds


def _doc_trang(url, params, ma):
	ra = []
	for _ in range(Q.TOI_DA_TRANG):
		j = Q._goi(url, params, ma)
		ra.extend(j.get("data") or [])
		nxt = (j.get("paging") or {}).get("next") or ""
		if not nxt:
			return ra
		if not Q.url_ke_hop_le(nxt):
			raise Q.LoiMeta(Q.LOI_TU_CHOI, "Trang kế tiếp không thuộc máy chủ Meta.")
		url, params = nxt, None
	raise Q.LoiMeta(Q.LOI_DU_LIEU, "Quá nhiều trang.")


def _doc_meta(tk, tu, den, ma, phien):
	"""Ba lời gọi đọc cho một tài khoản, giữ đệm 1 giờ."""
	khoa = "%s:%s:%s:%s" % (DEM, tk, tu, den)
	dem = frappe.cache().get_value(khoa)
	if dem:
		return dem
	goc = "https://%s/%s/%s" % (Q.HOST, phien, tk)
	tr = json.dumps({"since": str(tu), "until": str(den)})
	gio = _doc_trang(goc + "/insights", {"level": "campaign", "fields": "campaign_id,spend,actions", "time_range": tr,
		"breakdowns": "hourly_stats_aggregated_by_advertiser_time_zone", "limit": Q.GIOI_HAN_TRANG, "access_token": ma}, ma)
	ins = _doc_trang(goc + "/insights", {"level": "campaign", "time_range": tr, "limit": Q.GIOI_HAN_TRANG,
		"fields": "campaign_id,campaign_name,objective,spend,actions,action_values,clicks", "access_token": ma}, ma)
	cds = _doc_trang(goc + "/campaigns", {"fields": "id,name,objective,daily_budget,effective_status",
		"limit": Q.GIOI_HAN_TRANG, "access_token": ma}, ma)
	ra = {"gio": gop_gio(gio), "cd": doc_chien_dich(ins, cds), "luc": str(now_datetime())[:16]}
	frappe.cache().set_value(khoa, ra, expires_in_sec=HAN_DEM)
	return ra


def _gom(tks, tu, den):
	ma = Q._ma()
	if not ma:
		frappe.throw("Chưa có mã truy cập Meta. Giám đốc dán ở Cài đặt lõi và API, mục Chi phí quảng cáo Meta.")
	phien = Q._phien_ban()
	gio = gio_rong()
	cds, loi, luc = [], [], []
	for tk in tks:
		try:
			d = _doc_meta(tk, tu, den, ma, phien)
		except Q.LoiMeta as e:
			loi.append("%s: %s" % (tk, Q.CAU_LOI.get(e.loai) or str(e)))
			continue
		for g in d["gio"]:
			for k in ("tien", "tin", "tien_tin"):
				gio[g["gio"]][k] += g[k]
		for c in d["cd"]:
			cds.append(dict(c, tai_khoan=tk))
		luc.append(d["luc"])
	return gio, cds, loi, (min(luc) if luc else "")


def _trang_thai_goi_y(ma_list, so_ngay=7):
	"""Lần bấm mới nhất của từng gợi ý. so_ngay None: không giới hạn (việc của tháng)."""
	if not ma_list:
		return {}
	ra = {}
	loc = {"ma_goi_y": ["in", ma_list]}
	if so_ngay is not None:
		loc["luc"] = [">=", add_to_date(now_datetime(), days=-so_ngay)]
	for r in frappe.get_all(DT_NK, filters=loc,
			fields=["ma_goi_y", "loai", "ket_qua", "luc", "nguoi"], order_by="luc desc", limit_page_length=0):
		ra.setdefault(r.ma_goi_y, {"loai": r.loai, "ket_qua": r.ket_qua, "luc": str(r.luc)[:16], "nguoi": r.nguoi})
	return ra


@frappe.whitelist()
def tong_hop(so_ngay=14, tai_khoan=None, tu=None, den=None):
	"""Ba thẻ Chiến dịch, Khung giờ, Gợi ý của màn Quảng cáo Meta, một lần đọc."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("QCMETA", lambda: Q._kiem_xem())
	tu, den = _khoang(so_ngay, tu, den)
	tks = _tai_khoan(tai_khoan)
	gio, cds, loi, luc = _gom(tks, tu, den)
	t = tong(cds)
	chi = chi_so(t["don"])
	khung = gop_khung(gio)
	xep_loai_cd(cds, chi)
	so_ngay = (den - tu).days + 1
	gy = goi_y(khung, cds, so_ngay, chi)
	tt = _trang_thai_goi_y([g["ma"] for g in gy])
	for g in gy:
		g["trang_thai"] = tt.get(g["ma"])
	ttk = Q._trang_thai()
	return {"tu": str(tu), "den": str(den), "luc": luc, "loi": loi, "chi_so": chi, "tong": t,
		"tai_khoan": [{"ma": k, "ten": (ttk.get(k) or {}).get("ten") or k} for k in (Q._cau_hinh()[0].get("tai_khoan") or [])],
		"gio": gio, "khung": khung, "chien_dich": cds, "goi_y": gy,
		"duoc_ap": 1 if (set(frappe.get_roles()) & QUYEN_AP) and _ma_sua() else 0,
		"co_ma_sua": 1 if _ma_sua() else 0,
		"duoc_danh_dau": 1 if set(frappe.get_roles()) & QUYEN_AP else 0}


def _ghi_nk(**gt):
	d = frappe.get_doc(dict(doctype=DT_NK, nguoi=frappe.session.user, luc=now_datetime(), **gt))
	d.flags.vgb_qc = True
	d.insert(ignore_permissions=True)
	return d.name


@frappe.whitelist(methods=["POST"])
def danh_dau(ma_goi_y, loai, tieu_de=None):
	"""Đã chỉnh (Marketing tự chỉnh trong Ads Manager) hoặc Bỏ qua một gợi ý."""
	if not (set(frappe.get_roles()) & QUYEN_AP):
		frappe.throw("Bạn chưa có quyền ghi nhận gợi ý quảng cáo.", frappe.PermissionError)
	if loai not in ("Đã chỉnh", "Bỏ qua"):
		frappe.throw("Lựa chọn không hợp lệ.")
	ten = _ghi_nk(loai=loai, ma_goi_y=str(ma_goi_y or "")[:140], ten_chien_dich=str(tieu_de or "")[:140], ket_qua="Đã ghi")
	return {"ok": 1, "ten": ten}


def _tra_thang(thang):
	d = frappe.db.get_value(DT_DX, thang, ["noi_dung", "luc"], as_dict=True) or {}
	viec, _ = doc_viec_thang(thang, d.get("noi_dung"))
	tt = _trang_thai_goi_y([v["ma"] for v in viec], so_ngay=None)
	for v in viec:
		v["trang_thai"] = tt.get(v["ma"])
	nay = nowdate()[:7]
	return {"thang": thang, "thang_nay": nay, "cac_thang": [thang_lech(nay, i) for i in (-1, 0, 1)], "viec": viec,
		"noi_dung": d.get("noi_dung") or "", "luc": str(d.get("luc") or ""),
		"duoc_sua": 1 if set(frappe.get_roles()) & QUYEN_AP else 0}


@frappe.whitelist()
def de_xuat_thang(thang=None):
	"""Khối Đề xuất tháng trên thẻ Gợi ý. Không đọc Meta."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("QCMETA", lambda: Q._kiem_xem())
	if thang and not chuan_thang(thang):
		frappe.throw("Tháng không hợp lệ.")
	return _tra_thang(chuan_thang(thang) or nowdate()[:7])


@frappe.whitelist(methods=["POST"])
def luu_de_xuat_thang(thang, noi_dung="", luc_cu=""):
	"""Lưu cả danh sách việc của một tháng. luc_cu: bản người lưu đang thấy, khác là có người vừa sửa."""
	if not (set(frappe.get_roles()) & QUYEN_AP):
		frappe.throw("Bạn chưa có quyền sửa đề xuất tháng. Giám đốc hoặc Marketing sửa được.", frappe.PermissionError)
	thang = chuan_thang(thang)
	if not thang:
		frappe.throw("Tháng không hợp lệ.")
	viec, loi = doc_viec_thang(thang, noi_dung)
	if loi:
		frappe.throw(loi)
	gon = "\n".join(v["tieu_de"] + (" | " + v["ly_do"] if v["ly_do"] else "") for v in viec)
	khoa = "vgb_qc_dx_%s" % thang
	if not (frappe.db.sql("select get_lock(%s, 10)", (khoa,)) or [[0]])[0][0]:
		frappe.throw("Đang có người lưu đề xuất tháng này. Thử lại sau ít phút.")
	try:
		co = frappe.db.get_value(DT_DX, thang, "luc", for_update=True)
		if str(co or "") != str(luc_cu or ""):
			frappe.throw("Có người vừa sửa đề xuất tháng này. Chép lại phần đang gõ, bấm Huỷ để xem bản mới rồi sửa tiếp.")
		d = frappe.get_doc(DT_DX, thang) if co else frappe.get_doc({"doctype": DT_DX, "thang": thang})
		d.update({"noi_dung": gon, "nguoi": frappe.session.user, "luc": now_datetime()})
		d.flags.vgb_qc = True
		d.save(ignore_permissions=True)
		# Ghi chắc TRƯỚC khi nhả khoá để người lưu sau thấy bản này.
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	return _tra_thang(thang)


def _doc_ngan_sach(cd, ma, phien):
	j = Q._goi("https://%s/%s/%s" % (Q.HOST, phien, cd), {"fields": "daily_budget,account_id,name", "access_token": ma}, ma)
	return j


def _dat_ngan_sach(cd, moi, ma, phien):
	if Q.requests is None:
		# Chưa gửi gì đi: lỗi chắc chắn, không phải Chưa khớp.
		raise Q.LoiMeta(Q.LOI_TU_CHOI, "Máy chủ thiếu thư viện requests.")
	url = "https://%s/%s/%s" % (Q.HOST, phien, cd)
	try:
		r = Q.requests.post(url, data={"daily_budget": str(int(moi)), "access_token": ma}, timeout=Q.HAN_GIO,
			allow_redirects=False)
	except Exception as e:
		raise Q.LoiMeta(Q.LOI_MANG, Q.che(type(e).__name__, ma))
	try:
		j = r.json()
	except Exception:
		j = None
	if r.status_code == 200 and isinstance(j, dict) and "error" not in j:
		return
	e = (j or {}).get("error") if isinstance(j, dict) else None
	raise Q.LoiMeta(Q.phan_loai_loi((e or {}).get("code"), (e or {}).get("error_subcode"), r.status_code),
		Q.che("HTTP %s: %s" % (r.status_code, (e or {}).get("error_user_msg") or (e or {}).get("message") or ""), ma)[:300])


@frappe.whitelist(methods=["POST"])
def ap_dung(tai_khoan, chien_dich, cu, moi, ma_goi_y=None):
	"""Nút Áp dụng: đổi ngân sách ngày của MỘT chiến dịch trên Meta."""
	if not (set(frappe.get_roles()) & QUYEN_AP):
		frappe.throw("Bạn chưa có quyền đổi ngân sách quảng cáo.", frappe.PermissionError)
	ma = _ma_sua()
	if not ma:
		frappe.throw("Chưa có mã sửa ngân sách. Giám đốc dán ở Cài đặt lõi và API, mục Nút Áp dụng ngân sách quảng cáo Meta.")
	tk = _tai_khoan(tai_khoan)[0]
	cd = str(chien_dich or "").strip()
	if not cd.isdigit():
		frappe.throw("Mã chiến dịch không hợp lệ.")
	cu, moi = int(float(cu or 0)), int(float(moi or 0))
	ly = kiem_muc_doi(cu, moi)
	if ly:
		frappe.throw(ly)
	khoa = "vgb_qc_ns_%s" % cd
	if not (frappe.db.sql("select get_lock(%s, 10)", (khoa,)) or [[0]])[0][0]:
		frappe.throw("Đang có người đổi ngân sách chiến dịch này. Thử lại sau ít phút.")
	try:
		# Tính cả lần đã gửi mà chưa xác minh (Chưa khớp): Meta có thể đã đổi thật (Codex #698 vòng 2).
		if frappe.db.exists(DT_NK, {"chien_dich": cd, "loai": "Áp dụng", "ket_qua": ["in", list(KQ_DA_GUI)],
				"luc": [">=", add_to_date(now_datetime(), hours=-CACH_GIO_AP)]}):
			frappe.throw("Chiến dịch này vừa đổi ngân sách (hoặc đã gửi mà chưa xác minh được) trong 24 giờ qua. "
				"Xem số trong Ads Manager, chờ Meta học xong rồi mới đổi tiếp.")
		phien = Q._phien_ban()
		try:
			hien = _doc_ngan_sach(cd, ma, phien)
		except Q.LoiMeta as e:
			frappe.throw("Không đọc được ngân sách trên Meta: %s" % (Q.CAU_LOI.get(e.loai) or str(e)))
		if "act_" + str(hien.get("account_id") or "") != tk:
			frappe.throw("Chiến dịch không thuộc tài khoản quảng cáo đang xem.")
		that = int(float(hien.get("daily_budget") or 0))
		if that != cu:
			frappe.throw("Ngân sách trên Meta đang là %s, khác số trên màn (%s): có người vừa đổi trong Ads Manager. "
				"Mở lại màn rồi xem gợi ý mới." % (_k(that), _k(cu)))
		ten = str(hien.get("name") or cd)[:140]
		try:
			_dat_ngan_sach(cd, moi, ma, phien)
		except Q.LoiMeta as e:
			# Lỗi mạng, máy chủ Meta lỗi: lời gọi có thể đã tới Meta. Ghi Chưa khớp để vẫn chờ 24 giờ.
			mo_ho = e.loai in (Q.LOI_MANG, Q.LOI_MAY_CHU)
			_ghi_nk(loai="Áp dụng", ma_goi_y=str(ma_goi_y or "")[:140], tai_khoan=tk, chien_dich=cd, ten_chien_dich=ten,
				ngan_sach_cu=cu, ngan_sach_moi=moi, ket_qua="Chưa khớp" if mo_ho else "Lỗi", loi=str(e)[:300])
			frappe.db.commit()
			frappe.cache().delete_keys("%s:%s" % (DEM, tk))
			if mo_ho:
				frappe.throw("Không chắc Meta đã nhận ngân sách mới (%s). Mở Ads Manager kiểm lại; 24 giờ sau mới đổi tiếp được."
					% (Q.CAU_LOI.get(e.loai) or str(e)))
			frappe.throw("Meta chưa nhận ngân sách mới: %s" % (Q.CAU_LOI.get(e.loai) or str(e)))
		try:
			doc_lai = int(float(_doc_ngan_sach(cd, ma, phien).get("daily_budget") or 0))
		except Q.LoiMeta:
			doc_lai = None
		kq = "Thành công" if doc_lai == moi else "Chưa khớp"
		ten_nk = _ghi_nk(loai="Áp dụng", ma_goi_y=str(ma_goi_y or "")[:140], tai_khoan=tk, chien_dich=cd, ten_chien_dich=ten,
			ngan_sach_cu=cu, ngan_sach_moi=moi, ngan_sach_doc_lai=doc_lai, ket_qua=kq)
		# Ghi chắc nhật ký TRƯỚC khi nhả khoá: người bấm sau phải thấy lần đổi này (chặn 24 giờ).
		frappe.db.commit()
		frappe.cache().delete_keys("%s:%s" % (DEM, tk))
		return {"ok": 1 if kq == "Thành công" else 0, "doc_lai": doc_lai, "nhat_ky": ten_nk,
			"loi_nhan": ("Meta đã nhận ngân sách mới %s mỗi ngày." % _k(moi)) if kq == "Thành công"
				else "Đã gửi nhưng đọc lại Meta chưa thấy số mới. Mở Ads Manager kiểm lại."}
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def gui_goi_y_tuan():
	"""Nhịp sáng thứ Hai: gợi ý 14 ngày gửi từng người Marketing (mã tin mkt_meta_goi_y)."""
	from vagabond import kenh_zalo, nguoi_giu

	cfg, loi = Q._cau_hinh()
	if not cfg.get("bat") or loi:
		return
	tu, den = _khoang(14)
	tt = Q._trang_thai()
	for tk in cfg.get("tai_khoan") or []:
		try:
			gio, cds, l, _ = _gom([tk], tu, den)
			if l:
				continue
			t = tong(cds)
			chi = chi_so(t["don"])
			khung = gop_khung(gio)
			xep_loai_cd(cds, chi)
			dong = soan_tin_tuan((tt.get(tk) or {}).get("ten") or tk, goi_y(khung, cds, 14, chi))
			if dong:
				kenh_zalo.bao("ban_tin", "ban_hang", "Gợi ý quảng cáo Meta tuần này", dong=dong,
					link="/chi-phi-quang-cao-meta", khoa="meta_goi_y:%s:%s" % (tk, nowdate()), ma_tin="mkt_meta_goi_y",
					nguoi_giu=nguoi_giu.nhom_marketing())
		except Exception:
			frappe.log_error(title="Gợi ý quảng cáo Meta tuần: lỗi", message="Tài khoản %s" % tk)
