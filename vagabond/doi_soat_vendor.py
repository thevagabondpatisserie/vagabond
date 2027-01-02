# -*- coding: utf-8 -*-
"""#420 v579: cửa máy chủ của đối soát vendor (tải tay, email, xem, đối chiếu).

Anh Việt 06/10/2026: "Sửa triệt để, cầm đầu codex nhé" và chốt qua câu hỏi:
làm trọn một lần (đủ mười nguồn, nối từng hoá đơn, email tự nhận); kế toán
bấm nhận thì CHỈ LƯU VÀ ĐỐI CHIẾU, không lập phiếu, không bút toán phí.

Luồng một tệp (tải tay hay đính kèm email đều đi đúng một đường _nhan_byte):
  byte -> doi_soat_doc (bảng ô) -> doi_soat_mau (dòng chuẩn) ->
  doi_soat_khop.xem_truoc (mới / đã có / lỗi) -> ghi Vagabond Doi Soat Nguon
  + các Vagabond Doi Soat Dong mới -> nối hoá đơn / vận đơn / hoá đơn mua ->
  dò tiền về ngân hàng.

Chống trùng ở tầng cơ sở dữ liệu, không chỉ ở bước xem trước:
- sha256 của tệp là duy nhất trên Doi Soat Nguon: cùng tệp tải hai lần (hay
  tải tay rồi email lại gửi) chỉ có một nguồn.
- khoá sự kiện là duy nhất trên Doi Soat Dong: báo cáo ngày và báo cáo tháng
  cùng chứa một giao dịch thì lần nhận sau thành "đã có".
Không có gì ở đây tạo Payment Entry, Journal Entry hay gạch Bank Transaction.
"""

import base64
import json
import re
from contextlib import contextmanager
from datetime import date, timedelta

import frappe

from vagabond import doi_soat_doc as tep_doc
from vagabond import doi_soat_khop as khop
from vagabond import doi_soat_mau as mau_bc
from vagabond import ghi_moc
from vagabond import so_don_erp_thuan

from vagabond.bo_loc_luu import dieu_kien, qua, tri
from vagabond.bo_loc_luu import khop_loc as khop_nhieu

DT_NGUON = "Vagabond Doi Soat Nguon"
DT_DONG = "Vagabond Doi Soat Dong"
# v655: nguồn kế toán đã xác nhận xong (trước gọi là "Đã khép").
TT_HOAN_TAT = "Đã hoàn tất"
# Codex #450 vòng 14: sự kiện một nguồn có trong báo cáo nhưng đã nhận ở nguồn
# khác (không ghi lại thành dòng). Giữ để tổng của bất kỳ tập nguồn nào cũng
# đúng phần các báo cáo đó thể hiện, mỗi sự kiện một lần.
DT_TRUNG = "Vagabond Doi Soat Trung"
DUOI = (".csv", ".txt", ".xlsx", ".xlsm", ".xls", ".pdf", ".zip")

# Tên miền người gửi báo cáo, theo sheet Doi_Soat_Tong_Hop của tiệm.
TEN_MIEN_VENDOR = ("greensm.com", "xanhsm.com", "grab.com", "grabtaxi.com", "onepay.vn", "payoo.com.vn",
	"shopeefood.vn", "shopee.vn", "shinhan.com.vn", "be.com.vn")
VENDOR_THEO_MIEN = {"greensm.com": "Xanh SM", "xanhsm.com": "Xanh SM", "grab.com": "Grab", "grabtaxi.com": "Grab",
	"onepay.vn": "OnePay", "payoo.com.vn": "Payoo", "shopeefood.vn": "ShopeeFood", "shopee.vn": "ShopeeFood",
	"shinhan.com.vn": "Shinhan", "be.com.vn": "Be for Business"}
_TU_BAO_CAO = ("bao cao", "sao ke", "doi soat", "bien ban", "statement", "settlement", "report", "tam ung",
	"thanh toan")
# v649: thông báo kỹ thuật của đối tác (bảo trì, nâng cấp, gián đoạn) không phải báo cáo.
_TU_THONG_BAO_KY_THUAT = ("bao tri", "maintenance", "nang cap he thong", "gian doan", "tam ngung dich vu",
	"ngung dich vu",
	# v678 (site thật 19/11, 20/11): OnePay "Lich nghi le Ngay Van hoa Viet Nam",
	# "Thông báo lịch tạm ứng doanh số dịp nghỉ lễ" là lịch nghỉ, không phải báo cáo.
	"nghi le", "lich nghi")
_TU_BAO_CAO_MANH = ("bao cao", "sao ke", "doi soat", "bien ban", "statement", "settlement", "report")

# Mode of Payment / nguồn đơn trên hoá đơn bán ứng với từng kiểu nối.
PT_THEO_KIEU = {
	"payoo": ("Thẻ - Payoo",), "shinhan": ("Thẻ - ShinhanBank",), "onepay": ("OnePay",),
	# Báo cáo GrabFood gồm cả đơn Grab Dine-Out (mã GD-). Bill Dine-Out ghi ở
	# quầy với phương thức Grab Dine-Out, không mang nguồn GrabFood.
	"grab": ("Grab Dine-Out",),
}
# Tiền tố mã của từng nhóm ứng viên, để lượt nối theo tiền không ghép đơn
# Dine-Out (GD-) với bill giao hàng (GF-) chỉ vì trùng số tiền.
TIEN_TO_THEO_KIEU = {"grab": {"nguon": "GF-", "pt": "GD-"}}
NGUON_THEO_KIEU = {
	"grab": ("GrabFood", "Grab", "Grab Online"), "shopee": ("ShopeeFood",),
	"greensm": ("GreenSM Food", "GreenSM"),
	# v765: bill beFood mang nguồn đơn BeFood (ban_hang: "Be" -> "BeFood").
	"befood": ("BeFood",),
}


# ------------------------------------------------------------ phần thuần

def la_thu_vendor(nguoi_gui):
	"""Thư từ tên miền vendor đã khai. THUẦN."""
	s = (nguoi_gui or "").strip().lower()
	if "<" in s and ">" in s:
		s = s[s.index("<") + 1:s.index(">")]
	mien = s.rsplit("@", 1)[-1] if "@" in s else ""
	return any(mien == m or mien.endswith("." + m) for m in TEN_MIEN_VENDOR)


def vendor_theo_thu(nguoi_gui):
	"""THUẦN. Tên vendor đoán từ tên miền người gửi, để nguồn lỗi vẫn hiện đúng nhóm."""
	s = (nguoi_gui or "").strip().lower()
	if "<" in s and ">" in s:
		s = s[s.index("<") + 1:s.index(">")]
	mien = s.rsplit("@", 1)[-1] if "@" in s else ""
	return next((v for m, v in VENDOR_THEO_MIEN.items() if mien == m or mien.endswith("." + m)), "")


def thu_co_bao_cao(tieu_de, noi_dung):
	"""THUẦN. Codex #446 H2: thư vendor không có tệp đọc được nhưng tiêu đề hay
	thân thư nói tới báo cáo, sao kê, đối soát, thanh toán thì phải hiện cho
	kế toán thấy, không được im lặng như thư quảng cáo."""
	from vagabond.doi_soat_mau import chuan

	td = chuan(tieu_de or "")
	# v649: thư OnePay "Thong bao bao tri he thong Ngan hang VietinBank và SeABank"
	# (11/11/2026) có chữ "thanh toán" trong thân nên bị coi là thư báo cáo, dựng
	# nguồn lỗi và nhắn nhóm Kế toán sai. Tiêu đề là thông báo kỹ thuật mà không
	# nói tới báo cáo thì không phải thư báo cáo.
	if any(t in td for t in _TU_THONG_BAO_KY_THUAT) and not any(t in td for t in _TU_BAO_CAO_MANH):
		return False
	chu = chuan((tieu_de or "") + " " + re.sub(r"<[^>]+>", " ", noi_dung or "")[:5000])
	return any(t in chu for t in _TU_BAO_CAO)


def tom_tat(kq, xt):
	"""Bản tóm tắt gửi về màn hình (không kèm dữ liệu cá nhân). THUẦN."""
	moi = [x["dong"] for x in xt["dong"] if x["trang_thai"] == "moi"]
	return dict(
		mau=kq["mau"], ten_mau=mau_bc.TEN_MAU.get(kq["mau"], kq["mau"] or "Mẫu chưa nhận"),
		vendor=kq["vendor"], nhom=khop.NHOM_TEN.get(kq["nhom"], ""), tu_ngay=kq["tu_ngay"],
		den_ngay=kq["den_ngay"], ngay_tien_ve=kq["ngay_tien_ve"], trang_thai=xt["trang_thai"],
		so=xt["so"], tong=xt["tong"], tong_tep=kq.get("tong") or {}, loi=xt["loi"][:20],
		canh_bao=xt["canh_bao"][:10], ghi_chu_don_vi=kq.get("ghi_chu_don_vi") or "",
		dau_tep=(kq.get("them") or {}).get("dau_tep") or [],
		dong_loi=[dict(vi_tri=x["vi_tri"], ly_do=x.get("ly_do", ""), tho=_tho_ngan(x)) for x in xt["dong"]
			if x["trang_thai"] == "loi"][:50],
		mau_dong=[dict(ngay=d["ngay"], loai=d["loai"], ma=d["ma_don"] or d["ma_su_kien"][:30],
			tien=d["tien_hang"], phi=d["phi"], nhan=d["thuc_nhan"], mo_ta=d["mo_ta"]) for d in moi[:30]])


def _tho_ngan(x):
	"""v651: chữ gốc của dòng lỗi (tối đa 3 mảnh, mỗi mảnh 200 ký tự) để kế toán
	nhìn thấy dòng máy đọc ra và kỹ thuật tái hiện được mà không cần tệp gốc."""
	return [str(v)[:200] for v in (x.get("tho") or [])][:3]


def _so_vn(n):
	return "{:,}".format(int(n or 0)).replace(",", ".")


# ------------------------------------------------------------ quyền

def _chan(ghi=False):
	"""Đọc: kế toán và giám đốc. Nhận tệp: kế toán và giám đốc. Máy chủ chặn
	thật; ô trên app chỉ ẩn cho gọn."""
	from vagabond.viec_can_lam import VAI_GIAM_DOC, VAI_KE_TOAN

	if not (set(frappe.get_roles()) & (VAI_KE_TOAN | VAI_GIAM_DOC)):
		frappe.throw("Đối soát nhà cung cấp chỉ mở cho Kế toán và Giám đốc. Cần dùng thì báo quản trị hệ thống cấp chức vụ.",
			frappe.PermissionError)


def _cong_ty():
	return frappe.defaults.get_global_default("company") or frappe.get_all("Company", pluck="name", limit=1)[0]


def _cong_ty_demo():
	"""Pháp nhân demo ERPNext tự dựng lúc cài (Global Defaults). Site thật
	07/10/2026 có "The Vagabond (Demo)" nằm cạnh pháp nhân thật.
	Lỗi đọc thì NÉM RA (Codex #452): nuốt thành "" thì hộp thư khai pháp nhân
	demo bị coi là pháp nhân thật và thư vendor ghi nhầm vào đó."""
	return frappe.db.get_single_value("Global Defaults", "demo_company") or ""


def bo_demo(tat_ca, demo, mac_dinh):
	"""THUẦN. v585: bỏ pháp nhân demo khỏi danh sách được xem và được nhận tệp,
	trừ khi nó là pháp nhân mặc định hoặc là pháp nhân duy nhất."""
	if not demo or demo == mac_dinh or not (set(tat_ca) - {demo}):
		return list(tat_ca)
	return [c for c in tat_ca if c != demo]


def _cong_ty_xem():
	"""Codex #446 H1: các pháp nhân người đang dùng được xem (theo User
	Permission của Company). Mọi danh sách, đếm và chi tiết đối soát lọc theo
	đây; không có pháp nhân nào thì trả [""] để truy vấn ra rỗng."""
	from frappe.permissions import get_user_permissions

	tat_ca = bo_demo(frappe.get_all("Company", pluck="name"), _cong_ty_demo(),
		frappe.defaults.get_global_default("company"))
	duoc = {x.get("doc") for x in (get_user_permissions(frappe.session.user).get("Company") or [])}
	return chon_cong_ty(tat_ca, duoc)


def chon_cong_ty(tat_ca, duoc):
	"""THUẦN. Không có User Permission Company thì xem tất cả; có thì chỉ các
	pháp nhân được cấp. Rỗng trả [""] để truy vấn `in` ra rỗng chứ không lỗi."""
	return [c for c in tat_ca if not duoc or c in duoc] or [""]


def _chan_cong_ty(cong_ty):
	if cong_ty not in _cong_ty_xem():
		frappe.throw("Nguồn đối soát này thuộc pháp nhân anh/chị chưa được xem.", frappe.PermissionError)


def cong_ty_nhan(gui, duoc):
	"""THUẦN. Codex #450 vòng 16: pháp nhân nhận tệp tải tay phải rõ ràng,
	không lặng lẽ lấy pháp nhân mặc định của site. duoc là các pháp nhân người
	dùng được xem. Có gửi thì phải nằm trong đó; không gửi thì chỉ tự chọn khi
	người dùng có đúng một pháp nhân. Trả (pháp nhân, lời báo, lỗi quyền?)."""
	duoc = [c for c in duoc if c]
	gui = (gui or "").strip()
	if not duoc:
		return "", "Tài khoản chưa được cấp pháp nhân nào. Báo quản trị hệ thống cấp quyền pháp nhân.", True
	if gui:
		if gui in duoc:
			return gui, "", False
		return "", "Pháp nhân này anh/chị chưa được xem. Chọn lại pháp nhân nhận tệp.", True
	if len(duoc) == 1:
		return duoc[0], "", False
	return "", "Chọn pháp nhân nhận tệp trước khi xem trước hay nhận.", False


_TIEN_TO_CONG_TY = re.compile(r"^\s*(chi nhánh\s+)?(công ty|cty)\s+(tnhh|cổ phần|cp)?\s*(một thành viên|mtv)?\s*", re.I)
TOI_DA_NHAN_CHIP = 16


def nhan_ngan_cong_ty(ds):
	"""THUẦN. Codex #450 vòng 17: nhãn chip pháp nhân tối đa 16 ký tự, không
	trùng nhau (AGENTS.md mục 18). ds: [(tên đầy đủ, viết tắt)]. Bỏ tiền tố
	chung "CÔNG TY TNHH ..."; phần còn lại vừa 16 ký tự thì dùng, không thì
	dùng viết tắt của Company. Nhãn trùng nhau thì đổi sang viết tắt. Tên đầy
	đủ vẫn là giá trị gửi lên và nằm trong title của chip."""
	def cat(x):
		x = (x or "").strip()
		return x if len(x) <= TOI_DA_NHAN_CHIP else x[:TOI_DA_NHAN_CHIP - 1] + "…"

	ra = {}
	for ten, viet_tat in ds:
		gon = _TIEN_TO_CONG_TY.sub("", ten or "").strip()
		ra[ten] = gon if gon and len(gon) <= TOI_DA_NHAN_CHIP else cat(viet_tat or gon or ten)
	vt = dict(ds)
	# Vòng 18: đổi sang viết tắt có thể đụng nhãn của pháp nhân khác, nên đếm
	# lại sau mỗi lượt đổi cho tới khi không còn gì đổi được.
	for _ in range(len(ra)):
		dem = {}
		for v in ra.values():
			dem[v] = dem.get(v, 0) + 1
		doi = False
		for ten in ra:
			if dem[ra[ten]] > 1 and vt.get(ten) and cat(vt[ten]) != ra[ten]:
				ra[ten] = cat(vt[ten])
				doi = True
		if not doi:
			break
	# Còn trùng (viết tắt cũng trùng hoặc không có): thêm số thứ tự theo thứ tự
	# danh sách, vẫn trong 16 ký tự, không đụng nhãn nào khác.
	da = set()
	for ten, _vt in ds:
		nhan = ra[ten]
		if nhan in da:
			khac = set(ra.values())
			k = 2
			while True:
				duoi = " " + str(k)
				thu = nhan[:TOI_DA_NHAN_CHIP - len(duoi)].rstrip("… ") + duoi
				if thu not in da and thu not in khac:
					break
				k += 1
			nhan = ra[ten] = thu
		da.add(nhan)
	return ra


def _cong_ty_nhan(gui):
	ct, loi, quyen = cong_ty_nhan(gui, _cong_ty_xem())
	if loi:
		frappe.throw(loi, frappe.PermissionError if quyen else frappe.ValidationError)
	return ct


def tep_da_co(da, cong_ty, doc_lai=True):
	"""THUẦN. da: nguồn cùng mã băm (có name, trang_thai, company) hoặc None.
	Mã băm là duy nhất trên cả site, nên tệp đã nhận vào pháp nhân KHÁC thì
	không nhận lại, cũng không đọc lại vào nguồn của pháp nhân kia (Codex #450
	vòng 16). Trả "moi", "doc_lai", "da_co" hoặc "phap_nhan_khac"."""
	if not da:
		return "moi"
	lay = da.get if isinstance(da, dict) else (lambda k: getattr(da, k, None))
	if lay("company") != cong_ty:
		return "phap_nhan_khac"
	if doc_lai and khop.doc_lai_duoc(lay("trang_thai")):
		return "doc_lai"
	return "da_co"


# ------------------------------------------------------------ tải tay

@frappe.whitelist()
def tai_len(ten=None, noi_dung=None):
	"""Cất tệp riêng tư, trả đường dẫn để xem trước rồi nhận."""
	_chan(True)
	ten = (ten or "").strip() or "doi-soat"
	if not ten.lower().endswith(DUOI):
		frappe.throw("Chỉ nhận tệp CSV, Excel (.xlsx, .xls), PDF hoặc .zip. Tải đúng tệp gốc vendor gửi qua email.")
	noi = (noi_dung or "").strip()
	if "," in noi and noi[:5].lower() == "data:":
		noi = noi.split(",", 1)[1]
	try:
		byte = base64.b64decode(noi)
	except Exception:
		frappe.throw("Tệp gửi lên hỏng giữa đường. Chọn lại tệp rồi thử lại.")
	if not byte:
		frappe.throw("Tệp rỗng. Kiểm lại tệp vendor gửi.")
	if len(byte) > tep_doc.TOI_DA_BYTE:
		frappe.throw("Tệp quá 20 MB. Chia theo kỳ rồi tải từng tệp.")
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "content": noi, "decode": True, "is_private": 1})
	f.flags.ignore_permissions = True
	try:
		f.insert(ignore_permissions=True)
	except frappe.ValidationError:
		raise
	except Exception:
		# Frappe mở thử PDF trước khi cất (dò mã chạy ngầm); PDF hỏng làm thư
		# viện đọc PDF nổ lỗi kỹ thuật. Báo bằng lời của người dùng.
		frappe.log_error(title="Đối soát vendor: cất tệp tải lên %s" % ten)
		frappe.throw("Không cất được tệp này: tệp bị hỏng hoặc không mở được. Tải lại tệp gốc từ email vendor rồi thử lại.")
	frappe.db.commit()
	return {"file_url": f.file_url, "ten": ten}


def _doc_file(file_url):
	"""Codex #450 vòng 16: chỉ đọc tệp do CHÍNH người đang dùng tải lên (lối
	tai_len cất tệp riêng tư, chủ là người tải). Không nhận đường dẫn tệp riêng
	tư của người khác dù biết đường dẫn. Tệp trùng nội dung dùng chung đường
	dẫn nhưng mỗi người tải có bản ghi File của mình, nên lọc chủ vẫn tìm ra."""
	ten = frappe.db.get_value("File", {"file_url": file_url, "owner": frappe.session.user}, "name") if file_url else None
	if not ten:
		frappe.throw("Không thấy tệp vừa tải. Tải lại tệp rồi thử lại.")
	f = frappe.get_doc("File", ten)
	noi = f.get_content()
	return f.file_name, noi if isinstance(noi, bytes) else noi.encode("utf-8")


def _doc_va_xem(ten, byte, cong_ty):
	"""Trả [(tệp con, kq mẫu, xem trước)]. Lỗi đọc tệp thành kq rỗng có lý do."""
	try:
		ds = tep_doc.doc_tep(ten, byte, mat_khau=_mat_khau_tep())
	except tep_doc.LoiTep as e:
		kq = mau_bc.ket_qua("", "", "", "")
		kq["loi"].append(str(e))
		return [(dict(ten=ten, sha256=tep_doc.bam(byte), loai=""), kq, khop.xem_truoc(kq, cong_ty))]
	ra = []
	for t in ds:
		if t.get("loai") == "loi":
			kq = mau_bc.ket_qua("", "", "", "")
			kq["loi"].append(t.get("loi") or "Tệp trong gói nén đọc không được.")
			ra.append((t, kq, khop.xem_truoc(kq, cong_ty)))
			continue
		kq = mau_bc.doc(t)
		da_nhan = _da_nhan(cong_ty, kq)
		ra.append((t, kq, khop.xem_truoc(kq, cong_ty, da_nhan)))
	return ra


def _mat_khau_tep():
	"""v641: mật khẩu mở tệp anh tự khai (PDF sao kê thẻ, ZIP Shinhan POS)."""
	try:
		s = frappe.get_doc("Vagabond Settings")
		return tuple(m for m in (s.get_password("ds_mk_pdf_the", raise_exception=False),
			s.get_password("ds_mk_zip_pos", raise_exception=False)) if m)
	except Exception:
		return ()


def _da_nhan(cong_ty, kq):
	"""Snapshot {khoá: dấu nội dung} của các sự kiện tệp này đã có trong DB."""
	khoa_ds = [khop.khoa(cong_ty, kq["vendor"], kq["tai_khoan"] or "-", d["ma_su_kien"]) for d in kq["dong"]]
	ra = {}
	for i in range(0, len(khoa_ds), 500):
		for r in frappe.get_all(DT_DONG, filters={"khoa": ["in", khoa_ds[i:i + 500]]}, fields=["khoa", "dau_noi_dung"]):
			ra[r.khoa] = r.dau_noi_dung
	return ra


@frappe.whitelist()
def xem_truoc(file_url=None, cong_ty=None):
	"""Đọc tệp và nói sẽ nhận gì vào pháp nhân đã chọn; không ghi gì."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", lambda: None)
	_chan()
	cong_ty = _cong_ty_nhan(cong_ty)
	ten, byte = _doc_file(file_url)
	ra = []
	for t, kq, xt in _doc_va_xem(ten, byte, cong_ty):
		tt = tom_tat(kq, xt)
		tt["ten_tep"] = t["ten"]
		da = frappe.db.get_value(DT_NGUON, {"sha256": t["sha256"]}, ["name", "trang_thai", "company", "duong_vao",
			"kenh_nhan"], as_dict=True)
		kieu = tep_da_co(da, cong_ty)
		if kieu != "phap_nhan_khac" and da_tu_choi_khoa(da, "Tải tay", {"duong_vao": "Chờ duyệt"}):
			# Codex #544 vòng 2: nói trước là tệp đã bị từ chối, không mời Nhận.
			kieu = "da_co"
			tt["tu_choi"] = 1
		tt["da_co"] = da.name if kieu == "da_co" else ""
		tt["doc_lai"] = da.name if kieu == "doc_lai" else ""
		tt["phap_nhan_khac"] = 1 if kieu == "phap_nhan_khac" else 0
		tt["cong_ty"] = cong_ty
		ra.append(tt)
	return ra


@frappe.whitelist()
def nhan(file_url=None, cong_ty=None, ly_do=None):
	"""Nhận tệp đã xem trước vào pháp nhân đã chọn: đọc lại ở máy chủ (không
	tin số máy khách gửi).

	v641 (anh Việt 06/11/2026): tải tay vẫn giữ nhưng "có duyệt": người tải ghi
	lý do (đối tác không gửi thư...), nguồn mang nhãn Chờ duyệt và vào Việc cần
	làm của giám đốc; người tải không tự duyệt được."""
	_chan(True)
	ly_do = (ly_do or "").strip()
	if len(ly_do) < 5:
		frappe.throw("Ghi lý do tải tay (ví dụ: đối tác không gửi thư ngày 04/11) để giám đốc duyệt.")
	cong_ty = _cong_ty_nhan(cong_ty)
	ten, byte = _doc_file(file_url)
	return _nhan_byte(ten, byte, "Tải tay", file_url=file_url, cong_ty=cong_ty,
		them=dict(duong_vao="Chờ duyệt", ly_do_tai_tay=ly_do[:500]))


KHOA_DOI_CHIEU = "vgb_doi_soat_vendor"


@contextmanager
def khoa_doi_chieu(db=None, cho=60):
	"""Codex #446: mọi lượt nhận tệp và đối chiếu chạy nối tiếp nhau.

	Hai lượt song song (hai thư cùng đến, kế toán bấm lúc thư đang đọc) cùng
	đọc "giao dịch ngân hàng / hoá đơn nào còn trống" trước khi bên kia ghi,
	rồi cùng nhận một giao dịch hay một hoá đơn. Khoá có tên của MariaDB giữ
	qua commit, nên: lấy khoá, commit để mở ảnh dữ liệu mới (không dùng ảnh
	đọc từ trước khi chờ khoá), làm việc, commit, rồi mới nhả khoá.
	"""
	db = db or frappe.db
	r = db.sql("select get_lock(%s, %s)", (KHOA_DOI_CHIEU, cho))
	if not r or r[0][0] != 1:
		frappe.throw("Đang có lượt đối soát khác chạy. Đợi ít phút rồi bấm lại.")
	try:
		db.commit()
		yield
		db.commit()
	finally:
		db.sql("select release_lock(%s)", (KHOA_DOI_CHIEU,))


def _nhan_byte(ten, byte, kenh, file_url=None, communication=None, chi_mau_quen=False, bo_qua=None, doc_lai=True,
		cong_ty=None, them=None):
	"""bo_qua: nếu là list, ghi tên tệp con bị bỏ qua vì chưa nhận ra mẫu
	hay đọc lỗi (chỉ khi chi_mau_quen), để xu_ly_thu quyết có ghi lại không.
	doc_lai=False: nguồn đã có thì dừng ở mã băm kể cả khi đang lỗi (lượt
	quét thư mỗi giờ không ghi lại mãi một tệp chưa có mẫu).
	cong_ty: tải tay luôn gửi pháp nhân đã kiểm quyền; thư tự đến (không có
	người dùng) mới lấy pháp nhân mặc định của site.
	them: trường ghi thêm lên nguồn (v641: đường vào, thư gốc, lý do tải tay)."""
	with khoa_doi_chieu():
		cong_ty = cong_ty or _cong_ty()
		ket = []
		for t, kq, xt in _doc_va_xem(ten, byte, cong_ty):
			if chi_mau_quen and not kq["mau"]:
				if bo_qua is not None:
					bo_qua.append(t["ten"])
				continue
			da = frappe.db.get_value(DT_NGUON, {"sha256": t["sha256"]}, ["name", "trang_thai", "company", "kenh_nhan",
				"duong_vao"], as_dict=True)
			kieu = tep_da_co(da, cong_ty, doc_lai)
			nang = nang_cap_tu_thu(da, kenh, them) if kieu != "phap_nhan_khac" else ""
			if kieu != "phap_nhan_khac" and da_tu_choi_khoa(da, kenh, them):
				# Codex #544 vòng 2: nguồn giám đốc đã từ chối là kết luận cuối.
				# Tải lại, thư kênh cũ hay thư không chữ ký cùng tệp đều dừng ở
				# mã băm (kể cả nguồn đang Lỗi tệp, Cần xử lý), không về Chờ duyệt.
				ket.append(dict(name=da.name, trang_thai=da.trang_thai, da_co=1, tu_choi=1, ten_tep=t["ten"]))
				continue
			if nang == "doc_lai":
				# Tệp tải tay bị từ chối (dòng đã thôi tính) nay về đúng từ thư có
				# chữ ký: đọc lại vào nguồn cũ để dòng tính lại.
				kieu = "doc_lai"
			elif nang == "nang":
				# v641: cùng một tệp (cùng mã băm) đã tải tay, nay về qua thư có
				# chữ ký số: nguồn tải tay được xác thực bằng chính tệp gốc.
				frappe.db.set_value(DT_NGUON, da.name, dict(them, kenh_nhan=kenh), update_modified=False)
			if kieu == "phap_nhan_khac":
				# Không lộ tên nguồn của pháp nhân kia, không ghi gì.
				ket.append(dict(name="", trang_thai="", da_co=1, phap_nhan_khac=1, ten_tep=t["ten"]))
				continue
			if kieu == "da_co":
				ket.append(dict(name=da.name, trang_thai=da.trang_thai, da_co=1, ten_tep=t["ten"]))
				continue
			ket.append(_ghi_nguon(cong_ty, t, kq, xt, kenh, file_url, communication, co_san=da.name if da else None,
				**({"them": them} if them else {})))
	return ket


def da_tu_choi_khoa(da, kenh, them):
	"""THUẦN (Codex #544 vòng 2). Nguồn đã có bị giám đốc từ chối thì KHÔNG được
	đọc lại hay ghi đè, trừ đúng một lối: cùng tệp về qua hộp thư đối soát với
	chữ ký số hợp lệ của đối tác (đường vào Từ thư). Trả True là phải dừng."""
	if not da:
		return False
	lay = da.get if isinstance(da, dict) else (lambda k: getattr(da, k, None))
	if lay("duong_vao") != "Từ chối":
		return False
	return nang_cap_tu_thu(da, kenh, them) != "doc_lai"


def nang_cap_tu_thu(da, kenh, them):
	"""THUẦN (v641). Tệp đã có trên máy (da) nay về qua hộp thư đối soát.
	Trả "nang" (gắn thư, đổi sang Từ thư), "doc_lai" (nguồn đã bị từ chối nên
	phải đọc lại) hoặc "" (không làm gì)."""
	if not da or kenh != "Hộp thư đối soát" or not them or (them.get("duong_vao") != "Từ thư"):
		return ""
	lay = da.get if isinstance(da, dict) else (lambda k: getattr(da, k, None))
	if lay("kenh_nhan") == "Hộp thư đối soát" and lay("duong_vao") not in ("Chờ duyệt", "Từ chối"):
		return ""
	return "doc_lai" if lay("duong_vao") == "Từ chối" else "nang"


def _bo_dong_cu(name):
	"""Codex #450: đọc lại một nguồn (sau khi sửa mẫu) thì bản đọc mới là bản
	có hiệu lực. Dòng của bản cũ KHÔNG xoá: chuyển thành dòng "Đã thay", tách
	khỏi nguồn (nguon_cu giữ nguồn gốc), khoá đổi thành "thay:<tên dòng>" (khoá
	gốc giữ ở khoa_cu) để bản mới ghi được cùng sự kiện. Liên kết hoá đơn, vận
	đơn giữ nguyên làm vết; mọi truy vấn "đã dùng" bỏ qua dòng Đã thay.
	Trả lịch sử số dòng các lần đọc của nguồn."""
	cu = frappe.db.get_value(DT_NGUON, name, ["du_lieu", "so_dong", "thuc_nhan"], as_dict=True) or {}
	try:
		lich_su = (json.loads(cu.get("du_lieu") or "{}").get("lan_doc_truoc") or [])
	except ValueError:
		lich_su = []
	luc = frappe.utils.now()
	so = frappe.db.count(DT_DONG, {"nguon": name})
	frappe.db.sql("""update `tab%s` set khoa_cu=khoa, khoa=concat('thay:', name), nguon_cu=nguon, nguon=NULL,
		trang_thai_khop=%%s, thay_luc=%%s where nguon=%%s""" % DT_DONG, (khop.DA_THAY, luc, name))
	# Quan hệ "có trong báo cáo" của bản đọc cũ là dữ liệu dẫn xuất, dựng lại
	# ngay từ bản đọc mới.
	frappe.db.delete(DT_TRUNG, {"nguon": name})
	lich_su.append(dict(luc=str(luc), so_dong=so, thuc_nhan=cu.get("thuc_nhan")))
	return lich_su[-50:]


_KIEU_SO = ("Int", "Float", "Currency", "Percent", "Check")
_O_SO_NGUON = None


def o_so_nguon():
	"""Tên các ô số của Nguồn đối soát, đọc một lần từ JSON doctype trong app
	(một nguồn duy nhất cho mọi lối ghi lại nguồn)."""
	global _O_SO_NGUON
	if _O_SO_NGUON is None:
		import os

		p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vagabond", "doctype",
			"vagabond_doi_soat_nguon", "vagabond_doi_soat_nguon.json")
		with open(p, encoding="utf-8") as f:
			_O_SO_NGUON = frozenset(x["fieldname"] for x in json.load(f)["fields"] if x.get("fieldtype") in _KIEU_SO)
	return _O_SO_NGUON


def so_khong_rong(truong, o_so):
	"""THUẦN: ô số mang None thì về 0, đúng như Frappe tự làm lúc insert.

	Site thật 07/11/2026 (sau deploy v643): bấm Đọc lại thư gốc nguồn
	ShopeeFood DSN-2611-06355 hỏng "Column 'tong_tep' cannot be null". Tệp
	ShopeeFood không in dòng tổng nên tổng trên tệp là None; lần nhận đầu đi
	qua insert (None thành 0) nên không lộ, còn đọc lại một nguồn có sẵn ghi
	bằng db_set, tức câu UPDATE thẳng, mà cột số của MariaDB là NOT NULL.
	Lỗi có từ v583 với mọi mẫu không in dòng tổng."""
	return {k: (0 if v is None and k in o_so else v) for k, v in truong.items()}


def _ghi_nguon(cong_ty, t, kq, xt, kenh, file_url, communication, co_san=None, them=None):
	lich_su = None
	if co_san:
		# Codex #544 vòng 2, lớp thứ hai: mọi lối ghi lại một nguồn đã từ chối
		# (kể cả lối gọi mới sau này) dừng tại đây, trước khi gỡ dòng cũ.
		cu = frappe.db.get_value(DT_NGUON, co_san, ["name", "duong_vao", "kenh_nhan"], as_dict=True)
		if cu and da_tu_choi_khoa(cu, kenh, them):
			frappe.throw("Tệp này đã bị giám đốc từ chối, không nhận lại được. Đối tác gửi lại qua hộp thư đối soát (có chữ ký số) thì máy tự nhận.")
		# Gỡ dòng bản cũ TRƯỚC rồi mới xem trước lại: nếu không, dòng cũ cùng
		# khoá bị tính là "đã có" và bản đọc mới không ghi được dòng đúng.
		lich_su = _bo_dong_cu(co_san)
		xt = khop.xem_truoc(kq, cong_ty, _da_nhan(cong_ty, kq))
	tong_tep = (kq.get("tong") or {}).get("thuc_nhan")
	so = xt["so"]
	ly_do = "; ".join(xt["loi"][:5])
	if so["loi"]:
		ly_do = ("%s dòng lỗi. " % so["loi"]) + ly_do
	truong = dict(
		company=cong_ty, nhom=khop.NHOM_TEN.get(kq["nhom"]) or "Tiền bán",
		vendor=kq["vendor"] or "Mẫu chưa nhận", mau=kq["mau"], ten_mau=mau_bc.TEN_MAU.get(kq["mau"], ""),
		tai_khoan=kq["tai_khoan"], tu_ngay=kq["tu_ngay"] or None, den_ngay=kq["den_ngay"] or None,
		ngay_tien_ve=kq["ngay_tien_ve"] or None, trang_thai=xt["trang_thai"], ly_do=ly_do[:1000],
		kenh_nhan=kenh, ten_tep=(t["ten"] or "")[:140], tep=file_url, sha256=t["sha256"],
		communication=communication, phien_ban=mau_bc.PHIEN_BAN, so_dong=len(kq["dong"]),
		so_moi=so["moi"], so_trung=so["trung"], so_loi=so["loi"], tien_hang=xt["tong"]["tien_hang"],
		phi=xt["tong"]["phi"], thuc_nhan=xt["tong"]["thuc_nhan"], tong_tep=tong_tep,
		trang_thai_tien="Chưa đối chiếu",
		du_lieu=json.dumps(dict(loi=xt["loi"], canh_bao=xt["canh_bao"], tong=kq.get("tong"), them=kq.get("them"),
			ghi_chu_don_vi=kq.get("ghi_chu_don_vi"), dong_loi=[dict(vi_tri=x["vi_tri"], ly_do=x.get("ly_do", ""),
				tho=_tho_ngan(x)) for x in xt["dong"] if x["trang_thai"] == "loi"][:300], lan_doc_truoc=lich_su or None,
			ban_sua=khop.ban_sua(xt, kq["nhom"], kq["vendor"], kq["tai_khoan"]) or None),
			ensure_ascii=False, default=str),
	)
	# v641: đường vào. Tải tay và lối email cũ (chỉ nhận ra đối tác bằng ô người
	# gửi, giả được) đều chờ giám đốc duyệt; thư có chữ ký mang "Từ thư".
	truong.update(them or ({"duong_vao": "Chờ duyệt"} if kenh in ("Tải tay", "Email") else {}))
	if co_san:
		# Codex #446 H4: nguồn lỗi hay cần xử lý được đọc lại bằng chính tệp
		# đó (sau khi sửa mẫu hoặc cài thư viện). Cập nhật đúng bản ghi cũ,
		# dòng đã có cùng nội dung thành "đã có", chỉ thêm dòng mới.
		nguon = frappe.get_doc(DT_NGUON, co_san)
		giu = giu_khi_doc_lai({k: getattr(nguon, k, None) for k in ("kenh_nhan", "duong_vao", "ly_do_tai_tay")}, kenh)
		nguon.db_set(so_khong_rong({k: v for k, v in truong.items() if k not in ("sha256", "company") + giu}, o_so_nguon()))
		nguon.reload()
	else:
		nguon = frappe.get_doc(dict(doctype=DT_NGUON, **truong))
	frappe.db.savepoint("ds_nguon")
	try:
		if not co_san:
			nguon.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		# Hai lượt nhận cùng tệp chạy song song: lượt sau dừng ở đây, không
		# lùi các tệp khác trong cùng gói zip đã ghi.
		frappe.db.rollback(save_point="ds_nguon")
		ten = frappe.db.get_value(DT_NGUON, {"sha256": t["sha256"]}, "name")
		return dict(name=ten, trang_thai="", da_co=1, ten_tep=t["ten"])
	trung_ve_sau = 0
	trung = [x["dong"] for x in xt["dong"] if x["trang_thai"] == "trung"]
	for x in xt["dong"]:
		if x["trang_thai"] != "moi":
			continue
		d = x["dong"]
		frappe.db.savepoint("ds_dong")
		try:
			_chen_dong(nguon.name, cong_ty, kq["nhom"], kq["vendor"], kq["tai_khoan"], d)
		except frappe.DuplicateEntryError:
			# Nguồn khác vừa nhận cùng sự kiện giữa lúc xem trước và lúc ghi.
			frappe.db.rollback(save_point="ds_dong")
			trung_ve_sau += 1
			trung.append(d)
	_ghi_trung(nguon.name, cong_ty, [(d["khoa"], d["thuc_nhan"]) for d in trung])
	if trung_ve_sau:
		nguon.db_set({"so_moi": so["moi"] - trung_ve_sau, "so_trung": so["trung"] + trung_ve_sau})
	_doi_chieu(nguon.name)
	from vagabond import doi_soat_thu

	doi_soat_thu.sau_khi_ghi(nguon.name, moi=not co_san)
	return dict(name=nguon.name, trang_thai=nguon.trang_thai, da_co=0, ten_tep=t["ten"])


def giu_khi_doc_lai(cu, kenh):
	"""THUẦN (v641). Trường KHÔNG được ghi đè khi đọc lại một nguồn đã có:
	nguồn từ hộp thư (đã có chữ ký) đọc lại bằng tệp tải tay cùng mã băm thì
	vẫn là nguồn từ thư; nguồn đã duyệt hay từ chối giữ nguyên kết luận duyệt."""
	giu = ()
	if cu.get("kenh_nhan") == "Hộp thư đối soát" and kenh != "Hộp thư đối soát":
		giu += ("kenh_nhan", "duong_vao", "thu", "tep", "communication")
	elif cu.get("duong_vao") in ("Đã duyệt",) and kenh != "Hộp thư đối soát":
		giu += ("duong_vao",)
	if cu.get("ly_do_tai_tay"):
		giu += ("ly_do_tai_tay",)
	return giu


def _chen_dong(ten_nguon, cong_ty, nhom, vendor, tai_khoan, d):
	"""Ghi một dòng sự kiện đang hiệu lực. Dùng chung cho lượt nhận tệp và
	"Dùng bản sửa", để hai lối ghi cùng một bộ trường."""
	dong = frappe.get_doc(dict(
		doctype=DT_DONG, nguon=ten_nguon, company=cong_ty, nhom=nhom, vendor=vendor,
		tai_khoan=tai_khoan, khoa=d["khoa"], dau_noi_dung=d["dau_noi_dung"],
		ma_su_kien=(d["ma_su_kien"] or "")[:140], ngay=d["ngay"] or None, gio=d.get("gio"),
		ngay_tien_ve=d.get("ngay_tien_ve") or None, loai=d["loai"], merchant=(d.get("merchant") or "")[:140],
		diem_ban=d.get("diem_ban"), ma_don=(d.get("ma_don") or "")[:140], ma_tham_chieu=(d.get("ma_tham_chieu") or "")[:140],
		ma_can_cu=(d.get("ma_can_cu") or "")[:140], hoa_don_nguon=(d.get("hoa_don") or "")[:140],
		mo_ta=(d.get("mo_ta") or "")[:140], nguoi=(d.get("nguoi") or "")[:140], giao_hang=1 if d.get("giao_hang") else 0,
		tien_hang=d["tien_hang"], giam_gia=d.get("giam_gia") or 0, phi=d.get("phi") or 0, dieu_chinh=d.get("dieu_chinh") or 0,
		thue=d.get("thue") or 0, thuc_nhan=d["thuc_nhan"], trang_thai_khop="Chưa nối"))
	dong.insert(ignore_permissions=True, ignore_links=True)
	return dong


def _ghi_trung(ten_nguon, cong_ty, cap):
	"""Ghi quan hệ nguồn có sự kiện đã nhận ở nguồn khác: cap là [(khoá, tiền)]."""
	if not cap:
		return
	luc, ai = frappe.utils.now(), frappe.session.user
	frappe.db.bulk_insert(DT_TRUNG, ["name", "creation", "modified", "owner", "modified_by", "docstatus",
		"nguon", "company", "khoa", "thuc_nhan"],
		[(frappe.generate_hash(length=12), luc, luc, ai, ai, 0, ten_nguon, cong_ty, k, t) for k, t in cap])


def nguon_sau_ban_sua(nguon, du_lieu, khoa_dung, tien):
	"""Số đếm, tiền và trạng thái của nguồn sau khi một dòng xung đột được
	dùng. THUẦN. tien là {tien_hang, phi, thuc_nhan} của dòng đó."""
	e = next(x for x in du_lieu.get("ban_sua") or [] if x["khoa"] == khoa_dung)
	dong_loi = [x for x in du_lieu.get("dong_loi") or [] if x.get("vi_tri") != e["vi_tri"]]
	so_loi = max(int(nguon.get("so_loi") or 0) - 1, 0)
	ra = dict(so_loi=so_loi, so_moi=int(nguon.get("so_moi") or 0) + 1,
		tien_hang=float(nguon.get("tien_hang") or 0) + float(tien.get("tien_hang") or 0),
		phi=float(nguon.get("phi") or 0) + float(tien.get("phi") or 0),
		thuc_nhan=float(nguon.get("thuc_nhan") or 0) + float(tien.get("thuc_nhan") or 0))
	if nguon.get("trang_thai") == "Cần xử lý" and not so_loi and not (du_lieu.get("loi") or []):
		ra.update(trang_thai="Đã nhận", ly_do="")
	elif so_loi:
		ra["ly_do"] = (("%s dòng lỗi. " % so_loi) + "; ".join((du_lieu.get("loi") or [])[:5]))[:1000]
	return ra, dong_loi


# ------------------------------------------------------------ đối chiếu

@frappe.whitelist()
def doi_chieu_lai(name=None):
	_chan(True)
	_chan_cong_ty(frappe.db.get_value(DT_NGUON, name, "company"))
	with khoa_doi_chieu():
		_doi_chieu(name)
	_chan()
	return _doc_chi_tiet(name)


@frappe.whitelist()
def xac_nhan_noi(name=None):
	"""Codex #450: kế toán xác nhận một gợi ý "Nối theo tiền" là đúng. Chỉ
	lưu xác nhận trên dòng đối soát, không tạo chứng từ. Đối chiếu lại về sau
	giữ nguyên dòng đã xác nhận."""
	_chan(True)
	d = frappe.db.get_value(DT_DONG, name, ["name", "nguon", "company", "trang_thai_khop", "sales_invoice"], as_dict=True)
	if not d or not d.nguon:
		frappe.throw("Không thấy dòng đối soát này. Tải lại màn hình.")
	_chan_cong_ty(d.company)
	with khoa_doi_chieu():
		d = frappe.db.get_value(DT_DONG, name, ["name", "nguon", "trang_thai_khop", "sales_invoice", "payment_entry"],
			as_dict=True)
		if d.trang_thai_khop != "Nối theo tiền" or not d.sales_invoice:
			frappe.throw("Dòng này không còn là gợi ý nối theo tiền (có thể vừa được đối chiếu lại). Tải lại màn hình.")
		if not _goi_y_con_dung(name):
			frappe.throw("Hoá đơn %s không còn hợp lệ (đã huỷ, đổi tiền hoặc đổi ngày bán). Bấm Đối chiếu lại để máy tìm lại." % d.sales_invoice)
		kieu = _kieu_nguon(d.nguon)
		# v808: khoá theo phiếu thu như bộ khớp (khop.khoa_dong); hai lần cà cùng bill không chặn nhau.
		khac = khop.nguon_trung_noi(d, frappe.get_all(DT_DONG, filters={"sales_invoice": d.sales_invoice, "name": ["!=", name],
			"trang_thai_khop": ["in", list(khop.GIU_HOA_DON)]}, fields=["nguon", "sales_invoice", "payment_entry"],
			limit_page_length=0), kieu, _kieu_nguon)
		if khac:
			frappe.throw("Hoá đơn %s đã nối chắc với một dòng của nguồn %s. Bấm Đối chiếu lại để máy tìm lại." % (d.sales_invoice, khac))
		frappe.db.set_value(DT_DONG, name, {"trang_thai_khop": "Đã nối", "xac_nhan_boi": frappe.session.user,
			"xac_nhan_luc": frappe.utils.now(), "ghi_chu_khop": "Kế toán xác nhận nối theo tiền với %s." % d.sales_invoice},
			update_modified=False)
		_dem_noi(frappe.get_doc(DT_NGUON, d.nguon))
		from vagabond import doi_soat_thu

		doi_soat_thu.kiem_xac_nhan(d.nguon)
	return dict(ok=1, nguon=d.nguon)


@frappe.whitelist()
def dung_ban_sua(name=None, khoa=None, dau_cu=None):
	"""Codex #450 vòng 14: vendor gửi lại một sự kiện đã nhận với nội dung khác
	(Grab đổi thẻ/ví thành tiền mặt). Kế toán bấm "Dùng bản sửa": dòng cũ thôi
	hiệu lực (Đã thay, giữ nguyên để tra), bản sửa thành dòng hiệu lực của nguồn
	này, rồi đối chiếu lại cả hai nguồn. Không tạo chứng từ.

	dau_cu: dấu nội dung của bản đang tính mà màn hình đã cho kế toán so
	(Codex #450 vòng 15). Trong lúc đó phiên khác có thể đã dùng một bản sửa
	khác cho cùng sự kiện; dấu không còn khớp thì chặn, bắt tải lại để so."""
	_chan(True)
	n0 = frappe.db.get_value(DT_NGUON, name, ["name", "company"], as_dict=True)
	if not n0 or not khoa:
		frappe.throw("Không thấy nguồn đối soát này. Tải lại màn hình.")
	_chan_cong_ty(n0.company)
	with khoa_doi_chieu():
		nguon = frappe.get_doc(DT_NGUON, name)
		if getattr(nguon, "duong_vao", None) == "Từ chối":
			# Codex #544 F3: tệp giám đốc đã từ chối không được thay sự kiện của
			# nguồn khác. Kiểm TRONG khoá, trước mọi thay đổi.
			frappe.throw("Nguồn này đã bị giám đốc từ chối, không dùng bản sửa của nó được. Tải lại màn hình.")
		du_lieu = json.loads(nguon.du_lieu or "{}")
		e = next((x for x in du_lieu.get("ban_sua") or [] if x["khoa"] == khoa and not x.get("da_dung")), None)
		if not e:
			frappe.throw("Bản sửa này không còn chờ xác nhận. Tải lại màn hình.")
		d = e["dong"]
		cu = frappe.db.get_value(DT_DONG, {"khoa": khoa}, ["name", "nguon", "dau_noi_dung", "thuc_nhan"], as_dict=True)
		if cu and cu.dau_noi_dung == d["dau_noi_dung"]:
			frappe.throw("Sự kiện này đã mang đúng nội dung bản sửa. Tải lại màn hình.")
		if (cu.dau_noi_dung if cu else "") != (dau_cu or ""):
			frappe.throw("Bản đang tính của sự kiện này vừa đổi (có thể đã dùng một bản sửa khác). Tải lại màn hình để so lại.")
		luc = frappe.utils.now()
		if cu:
			frappe.db.sql("""update `tab%s` set khoa_cu=khoa, khoa=concat('thay:', name), nguon_cu=nguon, nguon=NULL,
				trang_thai_khop=%%s, thay_luc=%%s where name=%%s""" % DT_DONG, (khop.DA_THAY, luc, cu.name))
			if cu.nguon and cu.nguon != name:
				# Báo cáo cũ vẫn có sự kiện này (bản trước khi sửa) trong tổng của nó.
				_ghi_trung(cu.nguon, nguon.company, [(khoa, cu.thuc_nhan)])
		moi = _chen_dong(name, nguon.company, e["nhom"], e["vendor"], e["tai_khoan"], d)
		if cu:
			frappe.db.set_value(DT_DONG, cu.name, {"thay_bang": moi.name, "ghi_chu_khop": "Thay bằng bản sửa ở nguồn %s." % name},
				update_modified=False)
		so, dong_loi = nguon_sau_ban_sua(nguon.as_dict(), du_lieu, khoa, d)
		e.update(da_dung=1, luc=str(luc), boi=frappe.session.user, thay=cu.name if cu else "")
		du_lieu["dong_loi"] = dong_loi
		nguon.db_set(dict(so, du_lieu=json.dumps(du_lieu, ensure_ascii=False, default=str)))
		_doi_chieu(name)
		if cu and cu.nguon and cu.nguon != name:
			_doi_chieu(cu.nguon)
	return dict(ok=1, nguon=name)


# Ba con số tiền của một dòng đối tác mà khop.cung_tien cần. MỘT NGUỒN cho mọi
# chỗ chuyển dòng đối tác thành dữ liệu so tiền (Codex #551: một chỗ thiếu thực
# nhận là bill sàn chỉ khớp theo thực nhận bị kết luận sai).
TRUONG_TIEN = ("tien_hang", "giam_gia", "thuc_nhan")


def _tien_dong(r):
	"""{tien_hang, giam_gia, thuc_nhan} số nguyên của dòng đối tác r (dict hoặc
	bản ghi Frappe). Thiếu trường là lỗi của câu truy vấn, không âm thầm coi là 0."""
	return {k: int((r[k] if isinstance(r, dict) else getattr(r, k)) or 0) for k in TRUONG_TIEN}


def _goi_y_con_dung(name):
	"""Codex #450: lúc kế toán bấm xác nhận, hoá đơn gợi ý phải CÒN là ứng viên
	hợp lệ, cùng một phép kiểm với lượt đối chiếu (khop.xac_nhan_con_dung)."""
	d = frappe.db.get_value(DT_DONG, name, ["nguon", "ngay", "tien_hang", "giam_gia", "thuc_nhan", "sales_invoice",
		"payment_entry"], as_dict=True)
	n = frappe.db.get_value(DT_NGUON, d.nguon, ["mau", "company"], as_dict=True)
	kieu = khop.KIEU_THEO_MAU.get(n.mau)
	if not kieu or not d.ngay:
		return False
	lech = khop.cua_so_ngay(kieu)
	uv = _ung_vien_hd(kieu, frappe.utils.add_days(d.ngay, -lech), frappe.utils.add_days(d.ngay, lech), n.company)
	return khop.xac_nhan_con_dung(kieu, dict(_tien_dong(d), sales_invoice=d.sales_invoice,
		payment_entry=d.get("payment_entry")), uv)


def _doi_chieu(name):
	nguon = frappe.get_doc(DT_NGUON, name)
	tien_cu = nguon.trang_thai_tien
	if nguon.get("duong_vao") == "Từ chối":
		# v641: nguồn giám đốc đã từ chối không còn dòng tính, không đối chiếu lại.
		return
	dong = frappe.get_all(DT_DONG, filters={"nguon": name}, fields=["*"], order_by="ngay asc, gio asc",
		limit_page_length=20000)
	if nguon.nhom == "Tiền bán":
		_noi_hoa_don_ban(nguon, dong)
		_tien_ve(nguon)
	elif nguon.nhom == "Chuyến đi":
		_noi_chuyen(nguon, dong)
		nguon.db_set("trang_thai_tien", "Không áp dụng")
	elif nguon.nhom == "Thẻ tín dụng":
		_ky_the(nguon)
		_noi_the(nguon, dong)
		nguon.db_set("trang_thai_tien", "Không áp dụng")
	else:
		_tong_hop(nguon)
		nguon.db_set("trang_thai_tien", "Không áp dụng")
	_dem_noi(nguon)
	from vagabond import doi_soat_thu

	doi_soat_thu.sau_doi_chieu(name, tien_cu)
	# Codex #544 vòng 4: kết quả đối chiếu đổi thì xác nhận cũ của kế toán hết hiệu lực.
	doi_soat_thu.kiem_xac_nhan(name)


def _dem_noi(nguon):
	"""Số dòng đã nối / chưa nối của nguồn. Một nguồn: khop.DA_NOI và
	khop.KHONG_TINH_CHUA_NOI (Nối theo tiền còn chờ xác nhận nên chưa nối)."""
	dem = frappe.db.sql("""select sum(trang_thai_khop in %%(da)s), sum(trang_thai_khop not in %%(khong)s)
		from `tab%s` where nguon=%%(n)s""" % DT_DONG, dict(da=khop.DA_NOI, khong=khop.KHONG_TINH_CHUA_NOI, n=nguon.name))[0]
	nguon.db_set({"so_da_noi": int(dem[0] or 0), "so_chua_noi": int(dem[1] or 0)})


def _noi_hoa_don_ban(nguon, dong):
	kieu = khop.KIEU_THEO_MAU.get(nguon.mau)
	ban = [d for d in dong if d.loai in ("ban", "hoan")]
	if not kieu or not ban:
		for d in dong:
			if d.loai not in ("ban", "hoan"):
				frappe.db.set_value(DT_DONG, d.name, "trang_thai_khop", "Không áp dụng", update_modified=False)
		return
	# v655: cửa sổ đọc ứng viên gồm cả khoảng nới của lượt nối theo mã (OnePay 45 ngày).
	lech = khop.cua_so_ngay(kieu)
	tu = frappe.utils.add_days(min(str(d.ngay) for d in ban), -lech)
	den = frappe.utils.add_days(max(str(d.ngay) for d in ban), lech)
	uv = _ung_vien_hd(kieu, tu, den, nguon.company)
	# Hoá đơn đã nối với dòng của nguồn khác thì không đưa vào lại (một đối một toàn hệ).
	# Hoá đơn đã nối CHẮC (theo mã hoặc đã xác nhận) với dòng của nguồn khác thì
	# không đưa vào lại. Gợi ý nối theo tiền chưa xác nhận không giữ hoá đơn.
	# Codex #450: giữ theo TỪNG KÊNH thanh toán. Một bill trả nửa Payoo nửa
	# Shinhan có hai chân thanh toán; nguồn Payoo nối chân Payoo không được chặn
	# nguồn Shinhan nối chân Shinhan của cùng bill.
	# v808 (#761): giữ theo KHOÁ ứng viên (phiếu thu cho lần cà thẻ thu nợ, hoá
	# đơn cho bill thường), để dòng nối lần cà thứ nhất không chặn lần cà thứ hai.
	da_noi = {khop.khoa_dong(r) for r in frappe.get_all(DT_DONG, filters={"sales_invoice": ["in", [u["name"] for u in uv] or [""]],
		"nguon": ["!=", nguon.name], "trang_thai_khop": ["in", list(khop.GIU_HOA_DON)]},
		fields=["sales_invoice", "nguon", "payment_entry"], limit_page_length=0)
		if _kieu_nguon(r.nguon) == kieu}
	# Dòng kế toán đã xác nhận: còn đúng (hoá đơn còn hợp lệ, cùng tiền) thì giữ
	# nguyên và hoá đơn không đưa cho dòng khác; không còn đúng thì bỏ xác nhận
	# và đối chiếu lại như dòng thường, ghi rõ lý do.
	xac_nhan, hong_xn = set(), set()
	for d in dong:
		if not d.get("xac_nhan_boi"):
			continue
		if khop.xac_nhan_con_dung(kieu, dict(_tien_dong(d), sales_invoice=d.sales_invoice,
				payment_entry=d.get("payment_entry")), uv):
			xac_nhan.add(d.name)
			da_noi.add(khop.khoa_dong(d))
		else:
			hong_xn.add(d.name)
	uv = [u for u in uv if khop.khoa_ung_vien(u) not in da_noi]
	# Codex #450: dòng đã xác nhận còn đúng KHÔNG vào lượt khớp, để nó không
	# "chiếm" một hoá đơn cùng tiền khác của dòng chưa nối.
	can_khop = [d for d in dong if d.name not in xac_nhan]
	dong_ds = [dict(_tien_dong(d), loai=d.loai, ngay=str(d.ngay), ma_tham_chieu=d.ma_tham_chieu or "") for d in can_khop]
	if kieu == "onepay":
		# v740: khoản trả thẻ trên web mang mã đơn web, gắn số đơn Pancake của đơn đó.
		gan_so_don_web(dong_ds)
	kq = khop.khop_hoa_don(kieu, dong_ds, uv, hd_theo_so=_hd_theo_so(kieu, dong_ds, nguon.company))
	for i, d in enumerate(can_khop):
		r = kq.get(i)
		if not r:
			continue
		cap = {"trang_thai_khop": r["trang_thai"], "sales_invoice": r["hoa_don"] or None, "ghi_chu_khop": r["ghi_chu"]}
		cap["payment_entry"] = r.get("pe") or None
		if d.name in hong_xn:
			cap.update(xac_nhan_boi=None, xac_nhan_luc=None, ghi_chu_khop=("Hoá đơn %s đã xác nhận trước đây nay không còn "
				"hợp lệ (đã huỷ hoặc đổi tiền); xem lại. " % d.sales_invoice) + (r["ghi_chu"] or ""))
		frappe.db.set_value(DT_DONG, d.name, cap, update_modified=False)


DT_DON_WEB = "Vagabond Don Web"


def _hd_theo_so(kieu, dong_ds, cong_ty):
	"""v839: {số đơn Pancake: {name, docstatus}} hoá đơn bán (nháp hay đã ghi sổ,
	chưa huỷ) cho các dòng OnePay có số đơn, để ghi chú dòng không nối được nói
	đúng tình trạng (khop.ghi_chu_chua_hoa_don). Chỉ đọc, không dùng để nối.
	Có cả hoá đơn đã ghi sổ thì lấy hoá đơn đó. Đọc đủ theo lô 500."""
	so = sorted({khop.ma_rieng_cua_dong(kieu, d) for d in dong_ds} - {""})
	if not so:
		return {}
	meta = frappe.get_meta("Sales Invoice")
	if not meta.has_field("custom_pancake_display_id"):
		return {}
	loc = {"docstatus": ["in", [0, 1]], "company": cong_ty}
	if meta.has_field("vgb_huy"):
		loc["vgb_huy"] = 0
	ra = {}
	for i in range(0, len(so), 500):
		for r in frappe.get_all("Sales Invoice", filters=dict(loc, custom_pancake_display_id=["in", [y for x in so[i:i + 500] for y in khop.cac_dang_so_don(x)]]),
				fields=["name", "docstatus", "custom_pancake_display_id"], order_by="creation desc", limit_page_length=0):
			k = khop.so_don_pancake(r.custom_pancake_display_id)
			if k not in ra or (r.docstatus == 1 and ra[k]["docstatus"] != 1):
				ra[k] = dict(name=r.name, docstatus=r.docstatus)
	return ra


def gan_so_don_web(dong):
	"""v740: dòng bảng kê OnePay mang mã đơn web (DW261209108-1, khách trả thẻ
	ngay trên web) thì gắn số đơn Pancake của đơn web vào ô "so_don_web", để
	khop.so_don_dong_onepay đọc ra số đơn như dòng S<shop>O<số>T. Đơn web chưa
	có mã Pancake (hay đơn giao của quầy, không có Pancake) thì để rỗng. Đọc
	đủ, theo lô 500. Trả lại chính danh sách."""
	from vagabond import thanh_toan_web_thuan as ttt

	theo_ten = {}
	for d in dong or []:
		ma = khop.ma_don_web_onepay(d.get("ma_tham_chieu"))
		if ma and ttt.ten_dw(ma):
			theo_ten.setdefault(ttt.ten_dw(ma), []).append(d)
	if not theo_ten or not frappe.db.exists("DocType", DT_DON_WEB):
		return dong
	ten = sorted(theo_ten)
	for i in range(0, len(ten), 500):
		for r in frappe.get_all(DT_DON_WEB, filters={"name": ["in", ten[i:i + 500]]},
				fields=["name", "pancake_display_id"], limit_page_length=0):
			so = khop.so_don_pancake(r.get("pancake_display_id"))
			for d in theo_ten.get(r.name, []):
				d["so_don_web"] = so
	return dong


def ma_onepay_don_web(cac_so):
	"""v740: tiền tố mã giao dịch OnePay (DW261209108-) của các đơn web mang
	các số đơn Pancake này, để đọc dòng bảng kê của khoản trả thẻ trên web."""
	from vagabond import thanh_toan_web_thuan as ttt

	so = sorted({y for x in cac_so or [] for y in khop.cac_dang_so_don(x)})
	# v1085: đơn trong sổ đơn ERP trả thẻ thì mã giao dịch là chính mã đơn, VGB2612E0001-<lần>.
	erp = [x + "-" for x in so if so_don_erp_thuan.la_ma(x)]
	if not so or not frappe.db.exists("DocType", DT_DON_WEB):
		return erp
	ten = frappe.get_all(DT_DON_WEB, filters={"pancake_display_id": ["in", so]}, pluck="name", limit_page_length=0)
	return sorted({ttt.ma_dw(t) + "-" for t in ten if ttt.ma_dw(t)} | set(erp))


def _kieu_nguon(ten, cong_ty=None):
	"""Kênh thanh toán (khop.KIEU_THEO_MAU) của một nguồn."""
	return khop.KIEU_THEO_MAU.get(frappe.db.get_value(DT_NGUON, {"name": ten, "company": cong_ty} if cong_ty is not None else ten, "mau") or "")


def _dk_hd(co_ngay_ban, co_huy):
	"""Điều kiện chung cho hoá đơn bán làm ứng viên nối. THUẦN.

	Codex #450: bill nháp duyệt ngày sau thì posting_date đổi sang ngày ghi sổ,
	ngày bán thật giữ ở vgb_ngay_ban. Báo cáo vendor ghi theo ngày bán, nên
	chọn và trả ngày theo ngày bán (một nguồn: vagabond.ngay_ban)."""
	from vagabond import ngay_ban
	dk = ["s.docstatus=1", "s.company=%(ct)s",
		ngay_ban.dk_khoang_sql("s") if co_ngay_ban else "s.posting_date between %(tu)s and %(den)s"]
	if co_huy:
		dk.append("ifnull(s.vgb_huy, 0)=0")
	return " and ".join(dk), (ngay_ban.bieu_ngay_sql("s") if co_ngay_ban else "s.posting_date")


# Ca kiểm (bench) đặt danh sách phiếu thu POS của ca vào đây để đường đối soát
# chỉ đọc đúng các phiếu đó, không đọc phiếu thật trên site. Chạy thật: None.
_CHI_PHIEU_POS = {"ds": None}


def _ung_vien_hd(kieu, tu, den, cong_ty):
	"""Hoá đơn bán đã ghi sổ, chưa huỷ mềm, trong khoảng NGÀY BÁN, đúng nguồn/phương thức."""
	# Codex #446 H1: chỉ hoá đơn của đúng pháp nhân nguồn (s.company=%(ct)s trong _dk_hd).
	meta = frappe.get_meta("Sales Invoice")
	dk, bieu_ngay = _dk_hd(meta.has_field("vgb_ngay_ban"), meta.has_field("vgb_huy"))
	co_ma = meta.has_field("vgb_ma_tham_chieu")
	# v647: quầy của bill để đối chiếu ngược theo điểm bán (bill_doi_tac).
	quay = ", s.vgb_quay" if meta.has_field("vgb_quay") else ""
	# v648: s.total là tổng TRƯỚC giảm của bill, để so với bill sàn ghi khuyến mại (khop.cung_tien).
	cot = "s.name, %s as ngay, s.grand_total, s.rounded_total, s.total%s%s" % (bieu_ngay, ", s.vgb_ma_tham_chieu" if co_ma else "", quay)
	tham = dict(tu=tu, den=den, ct=cong_ty)
	ra = []
	tt = TIEN_TO_THEO_KIEU.get(kieu, {})
	if kieu in NGUON_THEO_KIEU and meta.has_field("custom_nguon"):
		ds = frappe.db.sql("select %s from `tabSales Invoice` s where %s and s.custom_nguon in %%(nguon)s limit 5000"
			% (cot, dk), dict(tham, nguon=tuple(NGUON_THEO_KIEU[kieu])), as_dict=True)
		ma_tt = _ma_dong_tt([r.name for r in ds])
		for r in ds:
			ra.append(dict(name=r.name, ngay=str(r.ngay), tien=int(round(r.rounded_total or r.grand_total or 0)),
				tien_goc=int(round(r.total or 0)), ma=[r.get("vgb_ma_tham_chieu") or ""] + ma_tt.get(r.name, []),
				tien_to=tt.get("nguon", ""), quay=r.get("vgb_quay") or ""))
	pt = PT_THEO_KIEU.get(kieu, ())
	if not pt:
		return ra
	da_co = {u["name"] for u in ra}
	# Một bill trả nhiều kênh: lấy đúng dòng thanh toán của phương thức này.
	dong_tt = frappe.db.sql("""select d.parent, d.so_tien, d.ma_tham_chieu, %s as ngay%s
		from `tabVagabond Dong Thanh Toan` d join `tabSales Invoice` s on s.name = d.parent
		where d.parenttype='Sales Invoice' and d.pt in %%(pt)s and %s""" % (bieu_ngay, quay, dk), dict(tham, pt=pt), as_dict=True) \
		if frappe.db.table_exists("Vagabond Dong Thanh Toan") else []
	co_dong = set()
	for r in dong_tt:
		if r.parent in da_co:
			continue
		co_dong.add(r.parent)
		ra.append(dict(name=r.parent, ngay=str(r.ngay), tien=int(round(r.so_tien or 0)), ma=[r.ma_tham_chieu or ""],
			tien_to=tt.get("pt", ""), quay=r.get("vgb_quay") or ""))
	if meta.has_field("vgb_pt_thanh_toan"):
		for r in frappe.db.sql("select %s from `tabSales Invoice` s where %s and s.vgb_pt_thanh_toan in %%(pt)s limit 5000"
				% (cot, dk), dict(tham, pt=tuple(pt)), as_dict=True):
			if r.name in co_dong or r.name in da_co:
				continue
			ra.append(dict(name=r.name, ngay=str(r.ngay), tien=int(round(r.rounded_total or r.grand_total or 0)),
				tien_goc=int(round(r.total or 0)), ma=[r.get("vgb_ma_tham_chieu") or ""], tien_to=tt.get("pt", ""),
				quay=r.get("vgb_quay") or ""))
	# v808 (#761): bill còn nợ khách trả bằng cà thẻ tại quầy. Tiền đi qua máy thẻ
	# vào ngày THU nên báo cáo thẻ có dòng ngày đó; MỖI LẦN CÀ là một ứng viên
	# (khoá theo phiếu thu, khop.khoa_ung_vien), kể cả tờ đã có chân thẻ lúc bán.
	# Chỉ nối dòng, không lập chứng từ, nên không ghi thu lần hai.
	if kieu in ("shinhan", "payoo"):
		from vagabond import thu_no_quay

		ra.extend(thu_no_quay.ung_vien_doi_soat(pt, tu, den, cong_ty, tt.get("pt", ""), chi_phieu=_CHI_PHIEU_POS.get("ds")))
	if kieu == "onepay":
		_gan_so_don_pancake(ra, meta)
	return ra


def _gan_so_don_pancake(ra, meta):
	"""v655: gắn số đơn Pancake (khop.so_don_pancake, một nguồn) vào ứng viên
	OnePay, cả bill trả một kênh lẫn chân OnePay của bill nhiều kênh. Đọc đủ,
	theo lô 500, không cắt."""
	ten = sorted({u["name"] for u in ra})
	cot = ["name", "remarks"] + (["custom_pancake_display_id"] if meta.has_field("custom_pancake_display_id") else [])
	so = {}
	for i in range(0, len(ten), 500):
		for r in frappe.get_all("Sales Invoice", filters={"name": ["in", ten[i:i + 500]]}, fields=cot, limit_page_length=0):
			so[r.name] = khop.so_don_pancake(r.get("custom_pancake_display_id"), r.get("remarks"))
	for u in ra:
		u["so_don"] = so.get(u["name"], "")
		if u["so_don"]:
			u["ma"] = list(u.get("ma") or []) + [u["so_don"]]


# ------------------------------------------------------------ v647 bill -> báo cáo đối tác

KIEU_BILL = ("shinhan", "payoo", "grab", "shopee", "greensm", "befood")
NGAY_BILL = 14


def mau_theo_kieu(kieu):
	return [m for m, k in khop.KIEU_THEO_MAU.items() if k == kieu]


def du_lieu_bill(tu, den, cong_ty_ds, hom_nay=None, chi_doc=False):
	"""Đối chiếu ngược từng bill thẻ/sàn trong [tu, den] với báo cáo đối tác.
	Codex #550: mỗi pháp nhân một lượt riêng (báo cáo của pháp nhân A không phủ
	bill của pháp nhân B). Đọc ba thứ rồi để khop.doi_chieu_bill kết luận:
	  bill   _ung_vien_hd của từng kênh (cùng tập ứng viên chiều xuôi dùng)
	  noi    dòng đối tác đã nối bill (Đã nối, Lệch tiền, Nối theo tiền)
	  phu    ngày, điểm có báo cáo đã nhận (bỏ nguồn bị từ chối)."""
	hom_nay = hom_nay or frappe.utils.nowdate()
	ra = []
	for ct in cong_ty_ds:
		ra.extend(_du_lieu_bill_ct(tu, den, ct, hom_nay, chi_doc=True) if chi_doc else _du_lieu_bill_ct(tu, den, ct, hom_nay))
	return ra


def _du_lieu_bill_ct(tu, den, ct, hom_nay, chi_doc=False):
	from vagabond import diem_ban

	bill, ma_quay = [], diem_ban.tra_ma_quay()
	for kieu in KIEU_BILL:
		for u in _ung_vien_hd(kieu, tu, den, ct):
			bill.append(dict(name=u["name"], pe=u.get("pe") or "", kieu=kieu, ngay=u["ngay"], tien=u["tien"], tien_goc=u.get("tien_goc"), ma=u["ma"],
				tien_to=u.get("tien_to") or "", diem=ma_quay(u.get("quay") or ""), company=ct))
	if not bill:
		return []
	ten = list({b["name"] for b in bill})
	noi = {}
	for i in range(0, len(ten), 500):
		# Dòng Đã thay (bản cũ vendor đã sửa) không thuộc tập vì trạng thái nằm ngoài ba trạng thái nối (khop.DA_THAY).
		for r in frappe.get_all(DT_DONG, filters={"sales_invoice": ["in", ten[i:i + 500]], **({"company": ct} if chi_doc else {}),
				"trang_thai_khop": ["in", [t for t in ("Đã nối", "Lệch tiền", "Nối theo tiền") if t != khop.DA_THAY]]},
				fields=["sales_invoice", "trang_thai_khop", "tien_hang", "giam_gia", "thuc_nhan", "ma_tham_chieu", "nguon", "vendor",
				"payment_entry"], limit_page_length=0):
			kieu = _kieu_nguon(r.nguon, cong_ty=ct) if chi_doc else _kieu_nguon(r.nguon)
			if not kieu:
				continue
			tien = khop.tien_so_sanh(kieu, _tien_dong(r))
			cu = noi.get((khop.khoa_dong(r), kieu))
			# Bill có nhiều dòng đối tác (hiếm): dòng Đã nối thắng.
			if not cu or cu["trang_thai_khop"] != "Đã nối":
				noi[(khop.khoa_dong(r), kieu)] = dict(trang_thai_khop=r.trang_thai_khop, tien=tien,
					ma=r.ma_tham_chieu or "", vendor=r.vendor, **_tien_dong(r))
	phu, cho_chon = set(), []
	dm = diem_doi_tac()
	den_phu = frappe.utils.add_days(den, 3)
	for kieu in KIEU_BILL:
		maus = mau_theo_kieu(kieu)
		if not maus:
			continue
		nguon = frappe.get_all(DT_NGUON, filters={"mau": ["in", maus], "trang_thai": "Đã nhận", "company": ct,
			"tu_ngay": ["<=", den_phu], "den_ngay": [">=", tu]},
			fields=["name", "tu_ngay", "den_ngay", "tai_khoan", "duong_vao"], limit_page_length=2000)
		nguon = [n for n in nguon if n.duong_vao != "Từ chối" and n.tu_ngay and n.den_ngay]
		diem = {}
		if nguon and kieu not in khop.KIEU_PHU_MOI_DIEM:
			for r in frappe.get_all(DT_DONG, filters={"nguon": ["in", [n.name for n in nguon]], **({"company": ct} if chi_doc else {}), "diem_ban": ["is", "set"],
					"trang_thai_khop": ["!=", khop.DA_THAY]},
					fields=["nguon", "diem_ban"], group_by="nguon, diem_ban", limit_page_length=5000):
				diem.setdefault(r.nguon, set()).add(r.diem_ban)
			# Codex #550: giao dịch đã nhận ở nguồn trước (tệp gửi lại, tệp gộp
			# nhiều cửa hàng) không có dòng riêng; phạm vi của nguồn là hợp của
			# dòng riêng và cửa hàng của giao dịch gốc qua bảng Trùng.
			for t, d in (_diem_qua_trung([n.name for n in nguon], ct) if chi_doc else _diem_qua_trung([n.name for n in nguon])).items():
				diem.setdefault(t, set()).update(d)
		for n in nguon:
			ds_diem = {"*"} if kieu in khop.KIEU_PHU_MOI_DIEM else set(diem.get(n.name) or ())
			if kieu == "grab":
				ds_diem.add(_diem_grab(n.tai_khoan))
			ds_diem.discard("")
			if not ds_diem and not dm.get(kieu):
				ds_diem = {"*"}
			# Kênh có cửa hàng riêng mà chưa xác định được phạm vi: nguồn không phủ
			# cửa hàng nào (bill chờ báo cáo), không coi là phủ mọi cửa hàng.
			d = str(n.tu_ngay)
			while d <= str(n.den_ngay):
				for x in ds_diem:
					phu.add((kieu, d, x))
				d = frappe.utils.add_days(d, 1)
		# Codex #550: giữ chính các dòng chưa phân định để chỉ bill là ứng viên của chúng mới chờ chọn.
		for r in frappe.get_all(DT_DONG, filters={"nguon": ["in", [n.name for n in nguon] or [""]], **({"company": ct} if chi_doc else {}),
				"trang_thai_khop": ["in", [t for t in ("Nhiều chứng từ",) if t != khop.DA_THAY]], "ngay": ["between", [tu, den_phu]]},
				fields=["ngay", "ma_tham_chieu"] + list(TRUONG_TIEN), limit_page_length=5000):
			# Codex #551: dòng chờ chọn mang đủ ba con số tiền như chiều xuôi, để bill
			# sàn chỉ khớp theo thực nhận vẫn là ứng viên (không thành Không có).
			cho_chon.append(dict(_tien_dong(r), kieu=kieu, ngay=str(r.ngay), ma_tham_chieu=r.ma_tham_chieu or ""))
	return khop.doi_chieu_bill(bill, noi, phu, cho_chon, hom_nay, dm)


def _diem_qua_trung(ten_nguon, cong_ty=None):
	"""{nguồn: tập điểm bán} đọc qua bảng Trùng tới dòng gốc cùng khoá."""
	if not ten_nguon:
		return {}
	khoa = {}
	for r in frappe.get_all(DT_TRUNG, filters={"nguon": ["in", ten_nguon], **({"company": cong_ty} if cong_ty is not None else {})}, fields=["nguon", "khoa"],
			limit_page_length=20000):
		if r.khoa:
			khoa.setdefault(r.khoa, set()).add(r.nguon)
	ra, ds = {}, list(khoa)
	for i in range(0, len(ds), 500):
		for r in frappe.get_all(DT_DONG, filters={"khoa": ["in", ds[i:i + 500]], "diem_ban": ["is", "set"], **({"company": cong_ty} if cong_ty is not None else {})},
				fields=["khoa", "diem_ban"], limit_page_length=5000):
			for t in khoa.get(r.khoa, ()):
				ra.setdefault(t, set()).add(r.diem_ban)
	return ra


def diem_doi_tac():
	"""Điểm bán có cửa hàng riêng bên từng đối tác, đọc từ danh mục ánh xạ cửa
	hàng của bộ đọc báo cáo (một nguồn duy nhất, Codex #550)."""
	from vagabond import doi_soat_mau as m

	ra = {}
	for kieu, bang in (("grab", m.GRAB_DIEM), ("shopee", m.SHOPEE_DIEM), ("greensm", m.GREENSM_DIEM),
			("befood", m.BEFOOD_DIEM)):
		ra[kieu] = {v for v in bang.values() if v}
	return ra


def _diem_grab(tai_khoan):
	from vagabond.doi_soat_mau import GRAB_DIEM

	return GRAB_DIEM.get(str(tai_khoan or "").split(":", 1)[-1], "")


BILL_MOI_TRANG = 200
# Khoảng ngày dài nhất một lần đối chiếu (mỗi ngày đọc mọi bill thẻ/sàn).
BILL_NGAY_TOI_DA = 92


@frappe.whitelist()
def bill_doi_tac(ky=None, tu=None, den=None, diem=None, trang_thai=None, kieu=None, tim=None, trang=0, chi_dem=0):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_bill_doi_tac(ky=ky, tu=tu, den=den, diem=diem, trang_thai=trang_thai, kieu=kieu, tim=tim, trang=trang, chi_dem=chi_dem, cong_ty=ct, chi_doc=ct is not None)


def _doc_bill_doi_tac(ky=None, tu=None, den=None, diem=None, trang_thai=None, kieu=None, tim=None, trang=0, chi_dem=0, cong_ty=None, chi_doc=False):
	"""Màn "Bill chưa khớp đối tác": từng bill thu ngân chọn thẻ/sàn, đối chiếu
	với báo cáo đối tác. ky là chip ngày dùng chung (khung/cong_cu_ds.khoang_ky);
	Mọi ngày là 14 ngày tới hôm qua. Codex #550: phân trang, ô tìm theo mã bill
	hoặc mã chuẩn chi, khoảng ngày dài quá BILL_NGAY_TOI_DA thì cắt và báo lại."""
	from vagabond.khung.cong_cu_ds import khoang_ky

	hom = frappe.utils.nowdate()
	a, b = khoang_ky(ky, hom, tu, den)
	den = str(b or frappe.utils.add_days(hom, -1))[:10]
	tu = str(a or frappe.utils.add_days(den, -(NGAY_BILL - 1)))[:10]
	cat = 0
	if tu < frappe.utils.add_days(den, -(BILL_NGAY_TOI_DA - 1)):
		tu, cat = frappe.utils.add_days(den, -(BILL_NGAY_TOI_DA - 1)), 1
	ds = du_lieu_bill(tu, den, [cong_ty], hom, chi_doc=True) if chi_doc else du_lieu_bill(tu, den, _cong_ty_xem(), hom)
	dem = {}
	for x in ds:
		dem[x["trang_thai"]] = dem.get(x["trang_thai"], 0) + 1
	can = sum(dem.get(t, 0) for t in khop.TT_BILL_CAN_XU_LY)
	if frappe.utils.cint(chi_dem):
		return dict(can_xu_ly=can, dem=dem, tu=tu, den=den)
	hang = [x for x in ds if (not trang_thai and x["trang_thai"] in khop.TT_BILL_CAN_XU_LY)
		or trang_thai == "tat_ca" or (trang_thai and khop_nhieu(trang_thai, x["trang_thai"]))]
	t = (tim or "").strip().upper()
	if t:
		hang = [x for x in hang if t in x["name"].upper() or any(t in str(m).upper() for m in x.get("ma") or [])]
	dem_diem, dem_kieu = {}, {}
	for x in hang:
		dem_diem[x["diem"]] = dem_diem.get(x["diem"], 0) + 1
		dem_kieu[x["kieu"]] = dem_kieu.get(x["kieu"], 0) + 1
	hang = [x for x in hang if khop_nhieu(diem, x["diem"]) and khop_nhieu(kieu, x["kieu"])]
	hang.sort(key=lambda x: (x["ngay"], x["name"]), reverse=True)
	so = max(0, frappe.utils.cint(trang))
	dau = so * BILL_MOI_TRANG
	from vagabond import diem_ban

	return dict(hang=hang[dau:dau + BILL_MOI_TRANG], con=max(0, len(hang) - dau - BILL_MOI_TRANG), tong_hang=len(hang),
		dem=dem, can_xu_ly=can, dem_diem=dem_diem, dem_kieu=dem_kieu, ten_diem=diem_ban.ten_diem(),
		ten_kieu=khop.TEN_KIEU, tu=tu, den=den, cat=cat, moi_trang=BILL_MOI_TRANG)


def _ma_dong_tt(ten):
	"""{hoá đơn: [mã tham chiếu các dòng thanh toán]} đọc theo lô (v1146, trước đây mỗi bill một câu)."""
	ra = {}
	if not ten or not frappe.db.table_exists("Vagabond Dong Thanh Toan"):
		return ra
	ten = list(ten)
	for i in range(0, len(ten), 500):
		for r in frappe.get_all("Vagabond Dong Thanh Toan", filters={"parent": ["in", ten[i:i + 500]], "parenttype": "Sales Invoice"},
				fields=["parent", "ma_tham_chieu"], limit_page_length=0):
			if r.ma_tham_chieu:
				ra.setdefault(r.parent, []).append(r.ma_tham_chieu)
	return ra


def _tien_ve(nguon):
	"""Dò giao dịch tiền vào khớp tổng thực nhận của nguồn (chỉ đọc)."""
	if not nguon.thuc_nhan or nguon.mau == "onepay_thang" or nguon.mau == "shinhan_thang":
		# Báo cáo tháng gộp nhiều đợt trả; mỗi đợt đã đối chiếu ở báo cáo ngày.
		nguon.db_set({"trang_thai_tien": "Không áp dụng"})
		return
	if nguon.trang_thai != "Đã nhận":
		# Codex #450: nguồn còn dòng lỗi thì tổng thực nhận chỉ là phần đọc được;
		# dò tiền về bằng tổng đó dễ gặp nhầm một giao dịch khác cùng số.
		nguon.db_set({"trang_thai_tien": "Chưa đối chiếu", "giao_dich_ngan_hang": ""})
		_ghi_them(nguon.name, tien_ve="Nguồn còn dòng cần xử lý; đối chiếu tiền về sau khi đọc đủ dòng.")
		return
	x = _vao_tien_ve(nguon)
	if not x:
		nguon.db_set({"trang_thai_tien": "Chưa thấy tiền về", "giao_dich_ngan_hang": ""})
		return
	can_ve = int(round(nguon.thuc_nhan))
	# v673 (chị Dung 18/11/2026): kế toán đã chọn giao dịch cho nguồn trùng số
	# tiền. Lượt dò lại mỗi giờ và Đối chiếu lại giữ lựa chọn khi giao dịch vẫn
	# qua đủ luật ứng viên; không còn (nguồn khác vừa giữ, giao dịch bị huỷ) thì
	# bỏ lựa chọn và đối chiếu như máy, ghi rõ lý do.
	chon = _chon_tien_ve(nguon)
	bo_chon = ""
	if chon:
		g = khop.con_hop_le(nguon.mau, chon.get("gd"), x["tu"], x["den"], x["gd"], x["da_dung"], **x["luat"])
		if g:
			tt, ghi = khop.ket_qua_chon(can_ve, g)
			if tt == "Lệch tiền về" and nguon.mau == "grabfood":
				# v1413 (anh Việt 02/01/2027): kế toán chọn tay đúng giao dịch thì máy vẫn
				# tự giải thích phần thiếu vì voucher làm lại, chỉ xét giao dịch đã chọn.
				gt = _voucher_lam_lai(nguon, can_ve, dict(x, gd=[y for y in x["gd"] if y["name"] == g["name"]]),
					str(nguon.ngay_tien_ve or ""))
				if gt:
					tt, ghi = gt[0], "Kế toán chọn giao dịch %s. %s" % (g["name"], gt[2])
			nguon.db_set({"trang_thai_tien": tt, "giao_dich_ngan_hang": "\n".join(g.get("ten") or [g["name"]])})
			_ghi_them(nguon.name, tien_ve=ghi, lech_tien=dict(gd=g["name"], nhan=g["tien"], bao=can_ve)
				if tt == "Lệch tiền về" else None)
			return
		bo_chon = "Giao dịch %s kế toán đã chọn không còn dùng được (đã gắn cho nguồn khác hoặc bị huỷ); máy đối chiếu lại. " % (
			chon.get("gd") or "")
		_ghi_them(nguon.name, tien_ve_chon=None)
	ngay_ve = str(nguon.ngay_tien_ve or "")
	tt, ds, ghi = khop.khop_ngan_hang(nguon.mau, can_ve, x["tu"], x["den"], x["gd"], x["da_dung"],
		ly_do_tay=x["ly_do_tay"], ngay_ve=ngay_ve, **x["luat"])
	if nguon.mau == "grabfood" and tt in khop.CHO_TIEN_VE and not x["ly_do_tay"]:
		gt = _voucher_lam_lai(nguon, can_ve, x, ngay_ve)
		if gt:
			tt, ds, ghi = gt
	ghi = bo_chon + ghi
	# Codex #450: chỉ khi khớp chắc mới ghi vào giao_dich_ngan_hang (Shinhan một đợt có
	# thể nhiều khoản, mỗi máy thẻ một khoản, mỗi tên một dòng)
	# (trường này là danh sách giao dịch đã dùng cho mọi nguồn khác). Gợi ý của
	# "Lệch tiền về" nằm trong ghi chú.
	nguon.db_set({"trang_thai_tien": tt, "giao_dich_ngan_hang": "\n".join(ds) if tt == khop.GIU_GIAO_DICH else ""})
	# v641: số của lần lệch (tin Zalo "Lệch tiền về" cần hai con số thật).
	gan = [g for g in x["gd"] if g["name"] in ds] if tt == "Lệch tiền về" else []
	_ghi_them(nguon.name, tien_ve=ghi, lech_tien=dict(gd=", ".join(g["name"] for g in gan), nhan=sum(g["tien"] for g in gan),
		bao=int(round(nguon.thuc_nhan))) if gan else None)


def _voucher_lam_lai(nguon, can_ve, x, ngay_ve):
	"""v1383: tiền GrabFood thiếu đúng bằng lượt voucher Dine-Out bị làm lại
	(khop.giai_thich_voucher). Đủ dấu thì nguồn tính là đã thấy tiền, lượt bỏ đi ghi
	"Không áp dụng" kèm lý do, không bắt ai tìm bill cho nó. Chỉ đổi trạng thái đối
	soát, không tạo chứng từ. Trả (trạng thái, [giao dịch], ghi chú) hoặc None."""
	dung, khong, _m = khop._ung_vien_tien_ve(nguon.mau, x["tu"], x["den"], x["gd"], x["da_dung"], **x["luat"])
	dong = [dict(name=r.name, ma=r.ma_don, gio=r.gio, nhan=int(round(r.thuc_nhan or 0)), bill=r.sales_invoice,
		trong=r.trang_thai_khop in ("Không thấy chứng từ", "Không áp dụng"))
		for r in frappe.get_all(DT_DONG, filters={"nguon": nguon.name, "loai": "ban", "ma_don": ["like", "GD-%"]},
			fields=["name", "ma_don", "gio", "thuc_nhan", "sales_invoice", "trang_thai_khop"], limit_page_length=0)]
	kq = khop.giai_thich_voucher(can_ve, dung + khong, dong, ngay_ve)
	if not kq:
		return None
	g, bo = kq
	for d in bo:
		frappe.db.set_value(DT_DONG, d["name"], {"trang_thai_khop": "Không áp dụng", "ghi_chu_khop":
			"Lượt voucher bị làm lại: lượt sau đã có bill, Grab ghi lượt này trong báo cáo nhưng không chuyển tiền."},
			update_modified=False)
	_dem_noi(nguon)
	return khop.GIU_GIAO_DICH, [g["name"]], "Ngân hàng nhận %s, ít hơn báo cáo %s: đúng bằng %s lượt voucher Dine-Out (%s) bị làm lại, Grab không trả tiền lượt đó." % (
		khop._vn(g["tien"]), khop._vn(can_ve - g["tien"]), len(bo), ", ".join(str(d["gio"])[:5] for d in bo))


def _vao_tien_ve(nguon):
	"""Đầu vào chung của lượt khớp tiền về: cửa sổ ngày, giao dịch tiền vào,
	giao dịch nguồn khác đã giữ và luật kỳ của nguồn. Máy tự khớp (_tien_ve) và
	kế toán chọn tay (chon_tien_ve) cùng đọc ở đây. None khi nguồn chưa có ngày."""
	goc = nguon.ngay_tien_ve or nguon.den_ngay
	if not goc:
		return None
	tu = frappe.utils.add_days(goc, -1)
	den = frappe.utils.add_days(goc, 6)
	gd = [dict(name=r.name, ngay=str(r.date), tien=int(round(r.deposit or 0)),
		mo_ta=" ".join(x for x in (r.description, r.reference_number) if x))
		for r in frappe.get_all("Bank Transaction", filters=dict({"docstatus": 1, "date": ["between", [tu, den]],
			"deposit": [">", 0]}, **({"company": nguon.company} if frappe.get_meta("Bank Transaction").has_field("company") else {})), fields=["name", "date", "deposit", "description", "reference_number"],
			order_by="date asc, name asc", limit_page_length=5000)]
	da_dung = set()
	# Codex #446 F2: một giao dịch đã gắn cho nguồn bất kỳ (mọi vendor) thì
	# không đưa cho nguồn khác nữa. Shinhan không có mẫu nội dung, lọc theo
	# vendor sẽ để Shinhan "thấy tiền về" bằng giao dịch của Payoo cùng số.
	for r in frappe.get_all(DT_NGUON, filters={"name": ["!=", nguon.name],
			"giao_dich_ngan_hang": ["is", "set"], "den_ngay": [">=", frappe.utils.add_days(goc, -60)]},
			pluck="giao_dich_ngan_hang"):
		da_dung.update(x for x in (r or "").split("\n") if x)
	co_tien_mat = bool(frappe.db.count(DT_DONG, {"nguon": nguon.name, "mo_ta": ["like", "%tiền mặt"]}))
	bi_thay = bool(frappe.db.count(DT_DONG, {"nguon_cu": nguon.name, "thay_bang": ["is", "set"]}))
	return dict(tu=str(tu), den=str(den), gd=gd, da_dung=da_dung,
		ly_do_tay=khop.ly_do_khong_tu_nhan(nguon.mau, co_tien_mat, bi_thay),
		luat=dict(ky=_ky_tien_ve(nguon),
			ma_chuyen=_ma_chuyen(nguon), tai_khoan=getattr(nguon, "tai_khoan", "") or ""))


def _ky_tien_ve(nguon):
	"""(từ, đến) để so với ngày ghi trong nội dung chuyển khoản. Shinhan ghi ngày TRẢ
	TIỀN nên lấy ngày tiền về của báo cáo (v1383); đối tác khác ghi ngày của kỳ bán."""
	if khop.nhom_tien_ve(nguon.mau or "") == "shinhan":
		n = str(nguon.ngay_tien_ve or "")
		return (n, n) if n else None
	return (str(nguon.tu_ngay or ""), str(nguon.den_ngay or "")) if getattr(nguon, "tu_ngay", None) and nguon.den_ngay else None


def _chon_tien_ve(nguon):
	"""Lựa chọn giao dịch tiền về kế toán đã lưu ({gd, boi, luc}) hoặc None."""
	try:
		d = json.loads(getattr(nguon, "du_lieu", None) or "{}") or {}
	except (ValueError, TypeError):
		return None
	c = d.get("tien_ve_chon") if isinstance(d, dict) else None
	return c if isinstance(c, dict) and c.get("gd") else None


def _ung_vien_cua(nguon):
	"""Giao dịch kế toán được chọn cho nguồn (đọc trong khoá khi dùng để ghi)."""
	if nguon.nhom != "Tiền bán" or nguon.trang_thai != "Đã nhận" or not nguon.thuc_nhan:
		return []
	x = _vao_tien_ve(nguon)
	if not x:
		return []
	return khop.ung_vien_chon(nguon.mau, int(round(nguon.thuc_nhan)), x["tu"], x["den"], x["gd"], x["da_dung"],
		**x["luat"])


def _chon_duoc(nguon):
	"""Màn chi tiết có nút Chọn tiền về khi: nguồn đang Cần chọn tiền về, hoặc
	kế toán đã chọn (để đổi hay bỏ lựa chọn)."""
	return nguon.trang_thai_tien == "Cần chọn tiền về" or bool(_chon_tien_ve(nguon))


@frappe.whitelist()
def ung_vien_tien_ve(name=None):
	"""v673: các giao dịch tiền vào kế toán được chọn cho một nguồn trùng số tiền."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", lambda: None)
	_chan()
	n = frappe.get_doc(DT_NGUON, name)
	_chan_cong_ty(n.company)
	if not _chon_duoc(n):
		frappe.throw("Nguồn này không còn chờ chọn tiền về. Tải lại màn hình.")
	can_ve = int(round(n.thuc_nhan or 0))
	chon = _chon_tien_ve(n) or {}
	return dict(can_ve=can_ve, chon=chon.get("gd") or "", ds=[dict(g, cung_so=g["tien"] == can_ve)
		for g in _ung_vien_cua(n)][:30])


@frappe.whitelist()
def chon_tien_ve(name=None, gd=None):
	"""v673 (chị Dung 18/11/2026): kế toán chọn giao dịch tiền về cho nguồn mà
	máy không tự chọn (nhiều giao dịch cùng số, hoặc có lý do không tự nhận).
	Đọc lại nguồn và ứng viên SAU khi giữ khoá đối chiếu, để một lượt nhận tệp
	hay dò lại chạy cùng lúc không làm hai nguồn giữ chung một giao dịch."""
	_chan(True)
	_chan_ke_toan()
	_chan_cong_ty(frappe.db.get_value(DT_NGUON, name, "company"))
	gd = (gd or "").strip()
	if not gd:
		frappe.throw("Chọn một giao dịch tiền vào.")
	with khoa_doi_chieu():
		nguon = frappe.get_doc(DT_NGUON, name)
		if not _chon_duoc(nguon):
			frappe.throw("Nguồn này không còn chờ chọn tiền về (máy vừa đối chiếu lại). Tải lại màn hình.")
		if gd not in [g["name"] for g in _ung_vien_cua(nguon)]:
			frappe.throw("Giao dịch %s không còn chọn được: đã gắn cho nguồn khác hoặc không thuộc đợt này. Tải lại màn hình." % gd)
		_ghi_them(name, tien_ve_chon=dict(gd=gd, boi=frappe.session.user, luc=str(frappe.utils.now_datetime())[:19]))
		_tien_ve(frappe.get_doc(DT_NGUON, name))
		from vagabond import doi_soat_thu

		doi_soat_thu.kiem_xac_nhan(name)
	_chan()
	return _doc_chi_tiet(name)


@frappe.whitelist()
def bo_chon_tien_ve(name=None):
	"""v673: bỏ giao dịch kế toán đã chọn (chọn nhầm); máy đối chiếu lại như cũ."""
	_chan(True)
	_chan_ke_toan()
	_chan_cong_ty(frappe.db.get_value(DT_NGUON, name, "company"))
	with khoa_doi_chieu():
		nguon = frappe.get_doc(DT_NGUON, name)
		if not _chon_tien_ve(nguon):
			frappe.throw("Nguồn này chưa có giao dịch kế toán chọn. Tải lại màn hình.")
		_ghi_them(name, tien_ve_chon=None)
		_tien_ve(frappe.get_doc(DT_NGUON, name))
		from vagabond import doi_soat_thu

		doi_soat_thu.kiem_xac_nhan(name)
	_chan()
	return _doc_chi_tiet(name)


def _chan_ke_toan():
	"""Chọn tiền về là quyết định của kế toán (cùng luật nút Xác nhận nguồn)."""
	from vagabond import doi_soat_thu
	from vagabond.viec_can_lam import VAI_KE_TOAN

	if not (doi_soat_thu._vai() & VAI_KE_TOAN) and not doi_soat_thu.la_giam_doc():
		frappe.throw("Chỉ Kế toán chọn được giao dịch tiền về.", frappe.PermissionError)


def _ma_chuyen(nguon):
	"""Mã đợt trả OnePay (PVS...) đọc từ tab Summary của thông báo tạm ứng, lưu
	trong du_lieu.them.ma_chuyen lúc nhận tệp. Shinhan (v1383): các máy thẻ (MID) có
	trong báo cáo, cách nhau dấu phẩy. Rỗng khi không có."""
	try:
		them = (json.loads(getattr(nguon, "du_lieu", None) or "{}") or {}).get("them") or {}
		if khop.nhom_tien_ve(nguon.mau or "") == "shinhan":
			return ",".join(str(m) for m in them.get("mid") or [])
		return str(them.get("ma_chuyen") or "")
	except (ValueError, TypeError, AttributeError):
		return ""


def _ghi_them(name, **k):
	cu = frappe.db.get_value(DT_NGUON, name, "du_lieu")
	try:
		d = json.loads(cu or "{}")
	except ValueError:
		d = {}
	d.update(k)
	frappe.db.set_value(DT_NGUON, name, "du_lieu", json.dumps(d, ensure_ascii=False, default=str), update_modified=False)


def _noi_chuyen(nguon, dong):
	"""Chuyến giao hàng nối Vận đơn theo mã đặt chuyến; chuyến có số hoá đơn
	riêng (Grab for Business) nối Hoá đơn mua theo ký hiệu + số."""
	# 01/01/2027: cuốc Sales đặt ở app của hãng rồi ghi lại (cuoc_ngoai.py). Nối theo mã, thiếu mã thì theo ngày và tiền.
	from vagabond import cuoc_ngoai

	ngay = sorted(str(d.ngay)[:10] for d in dong if d.get("ngay"))
	vd = cuoc_ngoai.khop_cuoc([d for d in dong if d.loai in ("chuyen", "dieu_chinh")],
		cuoc_ngoai.cuoc_cho_sao_ke(frappe.utils.add_days(ngay[0], -2), frappe.utils.add_days(ngay[-1], 2)),
		cuoc_ngoai.HANG_THEO_MAU.get(nguon.mau)) if ngay else {}
	pi_meta = frappe.get_meta("Purchase Invoice")
	# v797: hoá đơn mua tự lên từ hoá đơn đầu vào giữ số hoá đơn ở ô Số hoá
	# đơn nhà cung cấp (bill_no); custom_hddt_so là ô của hoá đơn bán, site
	# không có trên hoá đơn mua nên trước đây chuyến Grab không bao giờ nối.
	o_so = khop.o_so_hoa_don_mua(pi_meta.has_field("custom_hddt_so"))
	ncc = _ncc_theo_mau(nguon.mau)
	hd_ky = _hoa_don_ky(nguon, ncc)
	for d in dong:
		if d.loai not in ("chuyen", "phi_quan_ly", "dieu_chinh"):
			continue
		cap = {"van_don": None, "purchase_invoice": None}
		v = vd.get(d.name)
		if v:
			cap["van_don"] = v[0]["don"][0]
		if d.hoa_don_nguon and "#" in d.hoa_don_nguon:
			ky, so = d.hoa_don_nguon.split("#", 1)
			# Codex #450: chỉ hoá đơn mua của đúng người bán (số hoá đơn không
			# duy nhất giữa các người bán). Chưa có nhà cung cấp mang MST thì
			# không đoán, để dòng thiếu hoá đơn mua.
			loc = dict({"docstatus": ["<", 2], "company": nguon.company, o_so: ["in", khop.so_hoa_don_bien_the(so)],
				"supplier": ["in", ncc or [""]]}, **_loc_pi_con_hieu_luc(pi_meta))
			ung = frappe.get_all("Purchase Invoice", filters=loc, fields=["name", "grand_total", "posting_date"] + (
				["custom_hddt_ky_hieu"] if pi_meta.has_field("custom_hddt_ky_hieu") else []), limit_page_length=5)
			ung = [u for u in ung if not u.get("custom_hddt_ky_hieu") or ky.endswith(u.custom_hddt_ky_hieu) or u.custom_hddt_ky_hieu.endswith(ky[-6:])]
			ung = khop.loc_nam_ky_hieu(ung, ky)
			if len(ung) == 1:
				cap["purchase_invoice"] = ung[0].name
		cap["trang_thai_khop"], cap["ghi_chu_khop"] = khop.chung_tu_chuyen(
			d.giao_hang, d.hoa_don_nguon, cap["van_don"], cap["purchase_invoice"], hd_ky)
		if v:
			cap["ghi_chu_khop"] = " ".join(x for x in (cap["ghi_chu_khop"], cuoc_ngoai.ghi_chu_cuoc(d, *v)) if x)
		# v797: lượt mỗi giờ đối chiếu lại cả nguồn chuyến (vài trăm dòng): chỉ
		# ghi dòng có đổi.
		if any((d.get(k) or None) != (v or None) for k, v in cap.items()):
			frappe.db.set_value(DT_DONG, d.name, cap, update_modified=False)


def _hoa_don_ky(nguon, ncc):
	"""Nguồn xuất một hoá đơn cả kỳ (Be, Xanh SM): tìm hoá đơn mua của đúng
	người bán, cùng tổng tiền, sau kỳ. Trả None nếu nguồn không theo kiểu này,
	ngược lại dict(pi, nhieu) dùng cho chung_tu_chuyen; ghi kèm vào nguồn để
	màn chi tiết hiện."""
	if nguon.mau not in KY_MOT_HOA_DON:
		return None
	hop = []
	if nguon.den_ngay and nguon.thuc_nhan:
		pi = frappe.get_all("Purchase Invoice", filters=dict({"docstatus": ["<", 2], "company": nguon.company, "supplier": ["in", ncc or [""]],
			"posting_date": ["between", [nguon.tu_ngay, frappe.utils.add_days(nguon.den_ngay, 40)]]},
			**_loc_pi_con_hieu_luc(frappe.get_meta("Purchase Invoice"))),
			fields=["name", "grand_total", "posting_date"], limit_page_length=50)
		hop, gop = khop.chon_hoa_don_ky(pi, nguon.thuc_nhan)
	else:
		gop = False
	if gop:
		# v797: người bán tách hoá đơn cả kỳ thành vài hoá đơn cùng ngày (Be
		# tháng 11/2026 xuất ba hoá đơn) mà cộng lại đúng tổng kỳ.
		_ghi_them(nguon.name, hoa_don_ky=hop, hoa_don_ky_ghi_chu="Các hoá đơn mua cùng ngày cộng đúng tổng tiền: " + " + ".join(hop))
		return dict(pi=", ".join(hop), nhieu=hop)
	_ghi_them(nguon.name, hoa_don_ky=hop, hoa_don_ky_ghi_chu=(
		"Hoá đơn mua cùng tổng tiền: " + ", ".join(hop)) if hop else "Chưa thấy hoá đơn mua cùng tổng tiền của kỳ.")
	return dict(pi=hop[0] if len(hop) == 1 else None, nhieu=hop)


# Nguồn chuyến đi xuất MỘT hoá đơn cho cả kỳ (không có số hoá đơn từng chuyến).
KY_MOT_HOA_DON = ("be", "xanh_taxi")


def _loc_pi_con_hieu_luc(pi_meta):
	"""Codex #450: hoá đơn mua huỷ mềm (chung_tu.danh_dau_huy: vẫn nháp, vgb_huy=1)
	không phải chứng từ. Một chỗ cho mọi lần tìm hoá đơn mua của chuyến đi."""
	return {"vgb_huy": 0} if pi_meta.has_field("vgb_huy") else {}


def _ncc_theo_mau(mau):
	mst = khop.MST_NCC.get(mau)
	return frappe.get_all("Supplier", filters={"tax_id": mst}, pluck="name") if mst else []


def _ky_the(nguon):
	"""Dựng phương trình số dư thẻ với sao kê kỳ trước cùng tài khoản."""
	d = json.loads(nguon.du_lieu or "{}")
	truoc = frappe.get_all(DT_NGUON, filters={"mau": nguon.mau, "tai_khoan": nguon.tai_khoan, "company": nguon.company,
		"den_ngay": ["<", nguon.tu_ngay], "name": ["!=", nguon.name]}, fields=["du_lieu"],
		order_by="den_ngay desc", limit_page_length=1)
	tong_truoc = json.loads(truoc[0].du_lieu or "{}").get("tong") if truoc else None
	kt = khop.ky_the(d.get("tong"), tong_truoc)
	if kt.get("du") is None:
		# v878: bảng gõ tay mượn kết quả dư nợ của bản sao kê gốc cùng kỳ.
		uv = frappe.get_all(DT_NGUON, filters={"company": nguon.company, "nhom": nguon.nhom, "name": ["!=", nguon.name],
			"mau": ["!=", nguon.mau], "trang_thai": "Đã nhận",
			"tu_ngay": ["<=", nguon.den_ngay], "den_ngay": [">=", nguon.tu_ngay]},
			fields=["name", "tu_ngay", "den_ngay", "du_lieu", "duong_vao"], limit_page_length=20)
		ban = khop.ban_pdf_cung_ky(nguon.tu_ngay, nguon.den_ngay, [dict(name=u.name, tu_ngay=u.tu_ngay, den_ngay=u.den_ngay,
			ky_the=json.loads(u.du_lieu or "{}").get("ky_the"), the=_the_nguon(u.name, u.du_lieu))
			for u in uv if (u.duong_vao or "") not in ("Chờ duyệt", "Từ chối")], the=_the_nguon(nguon.name, nguon.du_lieu))
		if ban:
			kt = khop.ky_the_theo_ban_goc(kt, ban)
	_ghi_them(nguon.name, ky_the=kt)


def _the_nguon(ten, du_lieu):
	"""Bốn số cuối các thẻ của một nguồn sao kê thẻ: ô them.the lúc đọc tệp, không
	có thì lấy từ căn cước giao dịch các dòng."""
	from vagabond import chi_phi_meta as M

	the = (json.loads(du_lieu or "{}").get("them") or {}).get("the") or []
	if not the:
		the = [(M.tach_su_kien(m) or {}).get("the4") for m in frappe.get_all(DT_DONG, filters={"nguon": ten, "trang_thai_khop": ["!=", khop.DA_THAY]},
			pluck="ma_su_kien", limit_page_length=0)]
	return {str(x)[-4:] for x in the if x}


def ket_qua_noi_the(dong, theo_meta, chung_tu=None):
	"""THUẦN (v839, chị Dung 16/12/2026). Trạng thái nối của từng dòng sao kê thẻ.
	theo_meta: {tên dòng: (trạng thái, ghi chú, khoá)} từ chi_phi_meta.dong_the_theo_meta,
	MỘT nguồn với màn Chi phí Meta (cùng khoá giao dịch, dòng trùng giữa bản gõ tay
	và bản từ thư nối cùng một chứng từ). Dòng trả nợ thẻ, lãi là Không áp dụng.
	Chi khác không thuộc Meta (v866): chung_tu {tên dòng: chứng từ chi thẻ hay None}
	từ chi_the_khac.je_theo_gd; ghi sổ rồi là Đã nối, nháp hay chưa có là Chưa nối.
	Trả {tên dòng: (trạng thái, ghi chú)} chỉ cho dòng đổi so với hiện tại."""
	from vagabond import chi_phi_meta as M
	from vagabond import chi_the_khac as CK

	chung_tu = chung_tu or {}

	ra = {}
	for d in dong:
		lay = d.get if isinstance(d, dict) else (lambda k, d=d: getattr(d, k, None))
		if lay("trang_thai_khop") == khop.DA_THAY:
			continue
		loai = lay("loai")
		if lay("name") in theo_meta:
			moi = tuple(theo_meta[lay("name")][:2])
		elif loai in ("thanh_toan", "lai"):
			moi = ("Không áp dụng", "Trả nợ thẻ hay lãi: không cần chứng từ chi." if loai == "thanh_toan" else
				"Lãi thẻ: kế toán ghi chi phí lãi khi trả nợ thẻ.")
		elif M.la_meta((M.tach_su_kien(lay("ma_su_kien")) or {}).get("dv") or lay("mo_ta")):
			moi = ("Chưa nối", "Giao dịch Meta chưa có ở màn Chi phí Meta (sao kê chưa duyệt hoặc tháng chưa mở).")
		else:
			moi = CK.trang_thai_chung_tu(chung_tu.get(lay("name")))
		if (lay("trang_thai_khop"), lay("ghi_chu_khop") or "") != moi:
			ra[lay("name")] = moi
	return ra


def _noi_the(nguon, dong):
	"""v839: nối dòng sao kê thẻ với chứng từ theo luồng Chi phí Meta. Chỉ đổi
	trạng thái đối soát, không lập hay sửa chứng từ."""
	from vagabond import chi_phi_meta as M

	cac_ky = set()
	for d in dong:
		sk = M.tach_su_kien(d.ma_su_kien)
		if sk and sk.get("ngay_gd"):
			cac_ky.add(str(sk["ngay_gd"])[:7])
	theo_meta = M.dong_the_theo_meta(nguon.company, cac_ky) if cac_ky else {}
	chung_tu = _chung_tu_chi_the(nguon.company, [d for d in dong if d.name not in theo_meta])
	for ten, (tt, gc) in ket_qua_noi_the(dong, theo_meta, chung_tu).items():
		frappe.db.set_value(DT_DONG, ten, {"trang_thai_khop": tt, "ghi_chu_khop": gc}, update_modified=False)


def _chung_tu_chi_the(cty, dong):
	"""v866: {tên dòng: chứng từ chi thẻ (nháp hay đã ghi sổ) hay None} cho dòng chi
	không thuộc Meta, theo khoá giao dịch của chi_phi_meta.gop_giao_dich (một nguồn
	với màn Chi phí Meta và nút Soạn chứng từ chi)."""
	from vagabond import chi_phi_meta as M
	from vagabond import chi_the_khac as CK

	can = [d.name for d in dong if CK.la_chi_khac(d.loai, (M.tach_su_kien(d.ma_su_kien) or {}).get("dv") or d.mo_ta)]
	if not can:
		return {}
	cac_ky = {str((M.tach_su_kien(d.ma_su_kien) or {}).get("ngay_gd") or "")[:7] for d in dong if d.name in set(can)}
	khoa = {}
	cac_gd = []
	for g in CK.giao_dich_the(cty, cac_ky):
		if g.get("can_quyet"):
			continue
		if any(t in set(can) for t in g.get("bang_chung") or []):
			cac_gd.append(g)
		for ten in g.get("bang_chung") or []:
			khoa[ten] = g["khoa"]
	je = CK.je_theo_gd(cty, cac_gd)
	return {t: je.get(khoa.get(t)) for t in can}


def _tong_hop(nguon):
	"""Biên bản tháng OnePay: so tổng biên bản với các thông báo ngày đã nhận."""
	d = json.loads(nguon.du_lieu or "{}")
	kenh = (d.get("them") or {}).get("kenh") or ""
	tien = frappe.db.sql("""select coalesce(sum(tien_hang),0), coalesce(sum(phi),0), coalesce(sum(thuc_nhan),0), count(*)
		from `tab%s` where vendor='OnePay' and company=%%s and ma_su_kien like %%s and ngay_tien_ve between %%s and %%s
		and trang_thai_khop!=%%s""" % DT_DONG,
		(nguon.company, "%s:%%" % kenh, nguon.tu_ngay, frappe.utils.add_days(nguon.den_ngay, 5), khop.DA_THAY))[0]
	bb = d.get("tong") or {}
	lech = {k: int(bb.get(k) or 0) - int(v or 0) for k, v in zip(("tien_hang", "phi", "thuc_nhan"), tien[:3])}
	_ghi_them(nguon.name, doi_bien_ban=dict(da_nhan=dict(tien_hang=int(tien[0]), phi=int(tien[1]),
		thuc_nhan=int(tien[2]), so_dong=int(tien[3])), lech=lech, khop=not any(lech.values())))


# ------------------------------------------------------------ đọc cho màn hình

@frappe.whitelist()
def ds(nhom=None, trang_thai=None, vendor=None, tim=None, ky=None, tu=None, den=None, trang=0, duong=None, buoc=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_ds(nhom=nhom, trang_thai=trang_thai, vendor=vendor, tim=tim, ky=ky, tu=tu, den=den, trang=trang, duong=duong, buoc=buoc, cong_ty=ct, chi_doc=ct is not None)


def _doc_ds(nhom=None, trang_thai=None, vendor=None, tim=None, ky=None, tu=None, den=None, trang=0, duong=None, buoc=None, cong_ty=None, chi_doc=False):
	"""Danh sách nguồn + số cho thẻ tóm tắt và ba hàng chip (máy chủ đếm).

	v641: thêm chip Đường vào (duong: từ thư, chờ duyệt...) và lọc theo bước
	đang kẹt (buoc 3..6, dải Tiến độ). Mỗi dòng mang sáu bước (doi_soat_thu).

	ky là khoá chip ngày dùng chung (khung/cong_cu_ds.khoang_ky), lọc theo
	ngày cuối kỳ của báo cáo. Nguồn lỗi chưa đọc ra kỳ chỉ hiện ở "Mọi ngày".
	"""
	from vagabond.khung.cong_cu_ds import khoang_ky

	ct = ([cong_ty] if cong_ty is not None else _cong_ty_xem())
	# Codex #450: số trên thẻ, chip nhóm, chip nguồn đếm trong CÙNG phạm vi với
	# danh sách (pháp nhân, kỳ, ô tìm), chỉ bỏ đúng tầng chip đó ra: thẻ trạng
	# thái giữ nhóm và nguồn đang chọn, chip nhóm bỏ nhóm và nguồn, chip nguồn
	# bỏ nguồn. Bấm thẻ nào thì danh sách ra đúng số trên thẻ đó.
	loc_chung = {"company": ["in", ct]}
	a, b = khoang_ky(ky, frappe.utils.nowdate(), tu, den)
	if a or b:
		loc_chung["den_ngay"] = ["between", [a or "2000-01-01", b or "2100-12-31"]]
	or_loc = None
	if tim:
		t = "%%%s%%" % tim.strip()
		or_loc = [["ten_tep", "like", t], ["vendor", "like", t], ["name", "like", t]] + ([] if chi_doc else [["tai_khoan", "like", t]])
	from vagabond import doi_soat_thu as dst

	loc = dict(loc_chung)
	if nhom:
		loc["nhom"] = nhom
	if vendor:
		loc["vendor"] = dieu_kien(vendor)
	# Chọn nhiều hay loại trừ: mỗi mã là một bộ điều kiện trên nhiều cột, không ghép được vào một filters,
	# nên tính ra danh sách tên như khi lọc theo bước.
	nhieu = any(t[0] or len(t[1]) > 1 for t in (tri(trang_thai), tri(duong)))
	if not nhieu:
		loc.update(loc_trang_thai(trang_thai))
	trang = int(trang or 0)
	truong_tat_ca = ["name", "nhom", "vendor", "trang_thai", "trang_thai_tien", "so_chua_noi", "thuc_nhan",
		"kenh_nhan", "duong_vao", "so_da_noi", "kiem_so_du", "phi_vuot", "xac_nhan_luc", "xac_nhan_boi"]
	if not nhieu:
		loc.update(dst.loc_duong(duong))
	if buoc or nhieu:
		# Lọc theo bước đang kẹt: tính ở máy chủ trên đúng phạm vi đang xem
		# (lượt đọc thêm này chỉ chạy khi đang lọc theo bước).
		pv = frappe.get_all(DT_NGUON, filters=loc, or_filters=or_loc, fields=truong_tat_ca, limit_page_length=0)
		chon = [r["name"] for r in pv if (not buoc or buoc_ket(r, buoc)) and hop_trang_thai(r, trang_thai) and hop_duong(r, duong)]
		loc["name"] = ["in", chon or [""]]
	hang = frappe.get_all(DT_NGUON, filters=loc, or_filters=or_loc, fields=["name", "nhom", "vendor", "ten_mau",
		"tu_ngay", "den_ngay", "ngay_tien_ve", "trang_thai", "trang_thai_tien", "thuc_nhan", "so_dong", "so_moi",
		"so_trung", "so_loi", "so_da_noi", "so_chua_noi", "kenh_nhan", "ten_tep", "creation", "duong_vao", "kiem_so_du",
		"phi_vuot", "xac_nhan_luc", "xac_nhan_boi"],
		# v584: Frappe v16 chỉ nhận tên trường trong order_by của get_all, không
		# nhận hàm (coalesce làm màn Đối soát lỗi 417 trên site thật). Nguồn
		# chưa đọc ra kỳ (den_ngay trống) xếp cuối; chip Cần xử lý vẫn lọc ra.
		order_by="den_ngay desc, creation desc", start=trang * 50, page_length=51)
	for r in hang:
		b = dst.buoc_nguon(r)
		r["buoc"], r["buoc_hien"], r["buoc_ghi"] = b["tt"], b["hien"], b["ghi"]
		r["duong"] = dst.duong_vao(r)
	tat_ca = frappe.get_all(DT_NGUON, filters=loc_chung, or_filters=or_loc, fields=truong_tat_ca, limit_page_length=0)
	dem, dem_vendor = dem_nguon(tat_ca, nhom, vendor)
	pham_vi = [r for r in tat_ca if (not nhom or r["nhom"] == nhom) and khop_nhieu(vendor, r["vendor"])]
	dem_duong = {}
	for r in [r for r in pham_vi if hop_trang_thai(r, trang_thai)]:
		k = dst.duong_vao(r)
		dem_duong[k] = dem_duong.get(k, 0) + 1
	dem_duong["tat_ca"] = sum(dem_duong.values())
	dem_b = dst.dem_buoc([r for r in pham_vi if hop_duong(r, duong)])
	# Codex #450 vòng 16: các pháp nhân được nhận tệp tải tay (màn Tải file
	# hiện chip chọn khi có từ hai pháp nhân trở lên).
	return dict(hang=hang[:50], con=len(hang) > 50, dem=dem, vendor=sorted(dem_vendor.keys() - {"tat_ca"}),
		dem_duong=dem_duong, dem_buoc=dem_b,
		dem_vendor=dem_vendor, tong=tong_tien(tat_ca, nhom, vendor, trang_thai, (lambda ten: _tong_duy_nhat(ten, cong_ty)) if chi_doc else _tong_duy_nhat),
		cong_ty_nhan=[c for c in ct if c],
		nhan_cong_ty=nhan_ngan_cong_ty([(c.name, c.abbr) for c in frappe.get_all("Company",
			filters={"name": ["in", [c for c in ct if c] or [""]]}, fields=["name", "abbr"])]))


def buoc_ket(r, buoc):
	"""THUẦN (v641). Nguồn r đang kẹt (vàng hoặc đỏ) đúng ở bước buoc."""
	from vagabond import doi_soat_thu as dst

	try:
		k = int(buoc)
	except (TypeError, ValueError):
		return False
	if not 1 <= k <= 6:
		return False
	b = dst.buoc_nguon(r)
	return b["hien"] == k and b["tt"][k - 1] in ("v", "d")


def loc_trang_thai(trang_thai):
	"""Bộ lọc của một khoá trạng thái (thẻ hay chip). THUẦN. Cùng nghĩa với dem_nguon."""
	if trang_thai == "Cần xử lý":
		return {"trang_thai": ["in", ["Cần xử lý", "Lỗi tệp"]]}
	if trang_thai == khop.NHOM_CHO_TIEN:
		# Codex #450: thẻ "Chờ tiền về" đếm cả ba trạng thái chờ thì bấm vào
		# cũng lọc đủ ba, không chỉ một.
		return {"trang_thai_tien": ["in", list(khop.CHO_TIEN_VE)]}
	if trang_thai in khop.CHO_TIEN_VE:
		return {"trang_thai_tien": trang_thai}
	if trang_thai == "Chưa nối đủ":
		return {"so_chua_noi": [">", 0]}
	# v655: anh Việt đổi chữ "Đã khép" thành "Đã hoàn tất"; app cũ còn trong bộ
	# nhớ máy vẫn gửi khoá cũ nên nhận cả hai.
	if trang_thai in (TT_HOAN_TAT, "Đã khép"):
		return {"xac_nhan_luc": ["is", "set"]}
	return {}


def khop_loc(r, loc):
	"""Một nguồn có thuộc bộ lọc kiểu Frappe không. THUẦN (các dạng ds dùng)."""
	for k, v in loc.items():
		x = r.get(k)
		if isinstance(v, list):
			if v[0] == "in" and x not in v[1]:
				return False
			if v[0] == ">" and not ((x or 0) > v[1]):
				return False
			if v[0] == "is" and bool(x) != (v[1] == "set"):
				return False
		elif x != v:
			return False
	return True


def hop_trang_thai(r, trang_thai):
	"""Nguồn r có qua bộ lọc trạng thái không, kể cả chọn nhiều và loại trừ. THUẦN."""
	return qua(trang_thai, lambda k: khop_loc(r, loc_trang_thai(k)))


def hop_duong(r, duong):
	"""Như hop_trang_thai, cho chip Đường vào. THUẦN."""
	from vagabond import doi_soat_thu as dst

	return qua(duong, lambda k: khop_loc(r, dst.loc_duong(k)))


def _tong_duy_nhat(ten, cong_ty=None):
	"""Tổng thực nhận của tập nguồn ten, mỗi sự kiện một lần (Codex #450 vòng
	14). Cùng nghĩa với khop.tong_duy_nhat: dòng hiệu lực của các nguồn trong
	tập, cộng sự kiện các nguồn đó có trong báo cáo nhưng dòng hiệu lực nằm
	ở nguồn ngoài tập (hoặc đã thôi hiệu lực)."""
	if not ten:
		return 0.0
	t = frappe.db.sql("""select coalesce(sum(x.t), 0) from (
			select d.thuc_nhan t from `tab%(dong)s` d where d.nguon in %%(n)s%(dk_d)s
			union all
			select max(m.thuc_nhan) t from `tab%(trung)s` m where m.nguon in %%(n)s%(dk_m)s
				and not exists (select 1 from `tab%(dong)s` d2 where d2.khoa = m.khoa and d2.nguon in %%(n)s%(dk_d2)s)
			group by m.khoa) x""" % dict(dong=DT_DONG, trung=DT_TRUNG,
			dk_d=" and d.company=%(ct)s" if cong_ty is not None else "",
			dk_m=" and m.company=%(ct)s" if cong_ty is not None else "",
			dk_d2=" and d2.company=%(ct)s" if cong_ty is not None else ""),
		{"n": tuple(ten), **({"ct": cong_ty} if cong_ty is not None else {})})
	return float(t[0][0] or 0)


def tong_tien(rows, nhom=None, vendor=None, trang_thai=None, tinh=None):
	"""Codex #450: thẻ tóm tắt có tổng thực nhận theo nhóm/nguồn đang chọn, và
	"Tổng theo bộ lọc" khi đang lọc trạng thái. THUẦN, cùng bộ lọc với danh sách.

	Vòng 14: tinh(tên các nguồn) trả tổng mỗi sự kiện một lần trên ĐÚNG tập
	nguồn đang thấy (báo cáo ngày và tháng chồng nhau không cộng hai lần, chỉ
	thấy báo cáo tháng thì vẫn ra đủ tổng báo cáo tháng)."""
	chung = [r for r in rows if (not nhom or r.get("nhom") == nhom) and khop_nhieu(vendor, r.get("vendor"))]
	ra = dict(tat_ca=float(tinh([r["name"] for r in chung])))
	if any(loc_trang_thai(k) for k in tri(trang_thai)[1]):
		ra["theo_loc"] = float(tinh([r["name"] for r in chung if hop_trang_thai(r, trang_thai)]))
	return ra


def dem_nguon(rows, nhom=None, vendor=None):
	"""Đếm cho thẻ và chip. THUẦN. rows là mọi nguồn trong phạm vi chung
	(pháp nhân, kỳ, ô tìm). Trả (dem, dem_vendor)."""
	dem, dem_vendor = {}, {}
	for r in rows:
		nh, vd = r.get("nhom") or "", r.get("vendor") or ""
		dem["nhom:" + nh] = dem.get("nhom:" + nh, 0) + 1
		if (nhom or "Tiền bán") == nh:
			dem_vendor[vd] = dem_vendor.get(vd, 0) + 1
		if (nhom and nh != nhom) or not khop_nhieu(vendor, vd):
			continue
		dem["tat_ca"] = dem.get("tat_ca", 0) + 1
		if r.get("trang_thai") in ("Cần xử lý", "Lỗi tệp"):
			dem["Cần xử lý"] = dem.get("Cần xử lý", 0) + 1
		ttt = r.get("trang_thai_tien")
		if ttt in khop.CHO_TIEN_VE:
			dem[ttt] = dem.get(ttt, 0) + 1
			dem[khop.NHOM_CHO_TIEN] = dem.get(khop.NHOM_CHO_TIEN, 0) + 1
		if (r.get("so_chua_noi") or 0) > 0:
			dem["Chưa nối đủ"] = dem.get("Chưa nối đủ", 0) + 1
		if r.get("xac_nhan_luc"):
			dem[TT_HOAN_TAT] = dem.get(TT_HOAN_TAT, 0) + 1
	# App cũ (trước v655) đọc số đếm theo khoá cũ.
	if TT_HOAN_TAT in dem:
		dem["Đã khép"] = dem[TT_HOAN_TAT]
	dem_vendor["tat_ca"] = sum(dem_vendor.values())
	return dem, dem_vendor


@frappe.whitelist()
def chi_tiet(name=None, loc=None, trang=0):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_chi_tiet(name=name, loc=loc, trang=trang, cong_ty=ct, chi_doc=ct is not None)


def _doc_chi_tiet(name=None, loc=None, trang=0, cong_ty=None, chi_doc=False):
	if chi_doc:
		_kiem_nguon_doc(name, cong_ty)
	n = frappe.get_doc(DT_NGUON, name)
	if not chi_doc:
		_chan_cong_ty(n.company)
	d = json.loads(n.du_lieu or "{}")
	f = {"nguon": name, **({"company": cong_ty} if chi_doc else {})}
	if loc == "chua_noi":
		f["trang_thai_khop"] = ["not in", list(khop.KHONG_TINH_CHUA_NOI)]
	elif loc == "da_noi":
		f["trang_thai_khop"] = ["in", list(khop.DA_NOI)]
	trang = int(trang or 0)
	dong = frappe.get_all(DT_DONG, filters=f, fields=["name", "ngay", "gio", "loai", "ma_don", "ma_tham_chieu",
		"mo_ta", "nguoi", "tien_hang", "giam_gia", "phi", "thuc_nhan", "trang_thai_khop", "sales_invoice",
		"purchase_invoice", "van_don", "ghi_chu_khop", "diem_ban", "ma_su_kien"], order_by="ngay asc, gio asc",
		start=trang * 100, page_length=101)
	_co_soan_chi(n, dong)
	ra = dict(nguon=dict((k, n.get(k)) for k in ("name", "nhom", "vendor", "ten_mau", "tai_khoan", "tu_ngay",
		"den_ngay", "ngay_tien_ve", "trang_thai", "ly_do", "kenh_nhan", "ten_tep", "tep", "so_dong", "so_moi",
		"so_trung", "so_loi", "tien_hang", "phi", "thuc_nhan", "tong_tep", "trang_thai_tien", "giao_dich_ngan_hang",
		"so_da_noi", "so_chua_noi", "creation", "communication", "duong_vao", "thu", "ly_do_tai_tay", "duyet_boi",
		"duyet_luc", "ly_do_duyet", "xac_nhan_boi", "xac_nhan_luc", "kiem_so_du", "phi_vuot")),
		buoc=_buoc_ct(n), can_cu=_can_cu_doc(n, cong_ty) if chi_doc else _can_cu(n), quyen=_quyen_ct(n), doc_lai_tep=1 if doc_lai_tep_duoc(n) else 0,
		them=dict(loi=d.get("loi") or [], canh_bao=d.get("canh_bao") or [], dong_loi=(d.get("dong_loi") or [])[:100],
			tien_ve=d.get("tien_ve") or "", ky_the=d.get("ky_the"), doi_bien_ban=d.get("doi_bien_ban"),
			tien_ve_chon=(d.get("tien_ve_chon") or {}).get("gd") or "" if isinstance(d.get("tien_ve_chon"), dict) else "",
			chon_tien_ve=_chon_duoc(n),
			hoa_don_ky=d.get("hoa_don_ky_ghi_chu") or "", ghi_chu_don_vi=d.get("ghi_chu_don_vi") or "",
			dau_tep=(d.get("them") or {}).get("dau_tep") or [], ban_sua=[] if chi_doc else _ban_sua_hien(n, d),
			phi_vuot=_phi_vuot_ct(d)),
		dong=dong[:100], con=len(dong) > 100)
	if chi_doc:
		from urllib.parse import urlencode
		ra["nguon"]["tai_khoan"] = ""
		ra["nguon"]["giao_dich_ngan_hang"] = ""
		ra["nguon"]["communication"] = ""
		ra["nguon"]["tep"] = ("/api/method/vagabond.doi_soat_vendor.tai_tep_nguon?" + urlencode({"name": name})) if n.tep else ""
		ra["doc_lai_tep"] = 0
		ra["quyen"] = dict(duyet=0, cua_minh=0, xac_nhan=0)
		for k in ("tien_ve", "tien_ve_chon", "dau_tep", "dong_loi"):
			ra["them"][k] = [] if k in ("dau_tep", "dong_loi") else ""
		ra["them"]["chon_tien_ve"] = False
	return ra


def soan_chi_duoc(nhom, loai, ma_su_kien, mo_ta, trang_thai_khop, co_quyen):
	"""THUẦN (v866). Dòng sao kê thẻ có nút Soạn chứng từ chi: chi (hay hoàn) không
	thuộc Meta, chưa có chứng từ đã ghi sổ, người xem có quyền lập."""
	from vagabond import chi_phi_meta as M
	from vagabond import chi_the_khac as CK

	if nhom != "Thẻ tín dụng" or not co_quyen or trang_thai_khop in ("Đã nối", khop.DA_THAY):
		return False
	return CK.la_chi_khac(loai, (M.tach_su_kien(ma_su_kien) or {}).get("dv") or mo_ta)


def _co_soan_chi(n, dong):
	from vagabond import but_toan_nhap as BN

	co = bool(set(frappe.get_roles()) & set(BN.QUYEN_LAP))
	for d in dong:
		d["soan_chi"] = 1 if soan_chi_duoc(n.nhom, d.get("loai"), d.get("ma_su_kien"), d.get("mo_ta"),
			d.get("trang_thai_khop"), co) else 0
		d.pop("ma_su_kien", None)


def _buoc_ct(n):
	from vagabond import doi_soat_thu as dst

	b = dst.buoc_nguon(n.as_dict())
	b["ten"] = list(dst.TEN_BUOC)
	return b


def _can_cu(n):
	from vagabond import doi_soat_thu as dst

	r = dst.can_cu(n.as_dict())
	if r:
		r["sha256"] = (r.get("sha256") or "")[:4] + "…" + (r.get("sha256") or "")[-4:]
	return r


def _quyen_ct(n):
	"""Nút trên màn chi tiết. Máy chủ vẫn chặn thật ở từng hàm."""
	from vagabond import doi_soat_thu as dst
	from vagabond.viec_can_lam import VAI_KE_TOAN

	gd = dst.la_giam_doc()
	cho = n.get("duong_vao") == "Chờ duyệt" or (n.kenh_nhan in ("Tải tay", "Email") and not n.get("duong_vao"))
	return dict(duyet=1 if gd and cho and not (n.owner == frappe.session.user and n.kenh_nhan != "Hộp thư đối soát") else 0,
		cua_minh=1 if (cho and n.owner == frappe.session.user and n.kenh_nhan != "Hộp thư đối soát") else 0,
		xac_nhan=1 if (set(frappe.get_roles()) & VAI_KE_TOAN or gd) else 0)


def _phi_vuot_ct(d):
	from vagabond import doi_soat_thu as dst

	phi_the = (d.get("them") or {}).get("phi_the")
	if phi_the is None:
		return None
	ch = dst.cau_hinh()
	tong, ct = dst.phi_vuot(phi_the, ch["bieu"], ch["nguong_phi"])
	return dict(tong=tong, ct=ct)


def _ban_sua_hien(n, du_lieu):
	"""Codex #544 F3: nguồn đã bị từ chối thì không bày bản sửa chờ chọn."""
	lay = n.get if hasattr(n, "get") else (lambda k: getattr(n, k, None))
	if lay("duong_vao") == "Từ chối":
		return []
	return _ban_sua_cho(du_lieu)


def _ban_sua_cho(du_lieu):
	"""Bản sửa còn chờ kế toán chọn, kèm nội dung đang hiệu lực để so."""
	ra = []
	for e in [x for x in du_lieu.get("ban_sua") or [] if not x.get("da_dung")][:50]:
		cu = frappe.db.get_value(DT_DONG, {"khoa": e["khoa"]}, ["nguon", "mo_ta", "thuc_nhan", "ngay", "dau_noi_dung"],
			as_dict=True) or {}
		d = e["dong"]
		ra.append(dict(khoa=e["khoa"], vi_tri=e["vi_tri"], ma=d.get("ma_don") or d.get("ma_su_kien"), ngay=d.get("ngay"),
			dau_cu=cu.get("dau_noi_dung") or "",
			moi=dict(mo_ta=d.get("mo_ta") or "", thuc_nhan=d.get("thuc_nhan")),
			cu=dict(nguon=cu.get("nguon") or "", mo_ta=cu.get("mo_ta") or "", thuc_nhan=cu.get("thuc_nhan")) if cu else None))
	return ra


@frappe.whitelist()
def cua_hoa_don(si=None):
	"""Các dòng vendor đã nối với một hoá đơn bán (vùng Đối soát trên hoá đơn)."""
	_chan()
	return frappe.get_all(DT_DONG, filters={"sales_invoice": si, "company": ["in", _cong_ty_xem()],
		"trang_thai_khop": ["!=", khop.DA_THAY]}, fields=["name", "nguon", "vendor", "ngay",
		"ma_don", "tien_hang", "giam_gia", "phi", "thuc_nhan", "trang_thai_khop", "ghi_chu_khop", "ngay_tien_ve"])


@frappe.whitelist()
def suc_khoe():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_suc_khoe(cong_ty=ct, chi_doc=ct is not None)


def _doc_suc_khoe(cong_ty=None, chi_doc=False):
	"""Mỗi nguồn: lần nhận gần nhất, kỳ mới nhất, số nguồn cần xử lý, số chưa
	thấy tiền về. Nguồn chưa từng nhận hiện "Chưa có", không hiện số 0."""
	ra = []
	ct = ([cong_ty] if cong_ty is not None else _cong_ty_xem())
	for vendor, nhom in mau_bc.nguon_suc_khoe():
		r = frappe.db.sql("""select max(den_ngay), max(creation), sum(trang_thai in ('Cần xử lý','Lỗi tệp')),
			sum(trang_thai_tien in %%(cho)s), count(*) from `tab%s`
			where vendor=%%(v)s and company in %%(ct)s""" % DT_NGUON, dict(v=vendor, ct=ct, cho=khop.CHO_TIEN_VE))[0]
		ra.append(dict(vendor=vendor, nhom=khop.NHOM_TEN.get(nhom), ky_moi=str(r[0] or ""),
			nhan_luc=str(r[1] or ""), can_xu_ly=int(r[2] or 0), chua_tien=int(r[3] or 0), so_nguon=int(r[4] or 0)))
	return ra


# ------------------------------------------------------------ email

def khi_co_thu(doc, method=None):
	"""Hook Communication.after_insert: thư từ vendor thì xếp việc đọc đính kèm
	SAU khi lưu xong (đính kèm được ghi sau insert). Không bao giờ làm hỏng
	việc nhận thư: mọi lỗi nuốt ở đây chỉ vì đây là hook của hạ tầng thư."""
	try:
		if doc.communication_type != "Communication" or doc.sent_or_received != "Received":
			return
		if not la_thu_vendor(doc.sender):
			return
		frappe.enqueue("vagabond.doi_soat_vendor.xu_ly_thu", queue="long", enqueue_after_commit=True,
			job_id="doi-soat-thu-%s" % doc.name, deduplicate=True, comm=doc.name)
	except Exception:
		frappe.log_error(title="Đối soát vendor: xếp việc đọc thư")


def _byte_tep(ten_file):
	byte = frappe.get_doc("File", ten_file).get_content()
	return byte.encode("utf-8") if isinstance(byte, str) else byte


def xu_ly_thu(comm):
	ket = []
	try:
		cong_ty = _cong_ty_cua_thu(comm)
	except Exception:
		# Codex #452: đọc hộp thư lỗi thì KHÔNG đoán pháp nhân mặc định (ghi
		# sai pháp nhân không ai biết). Ghi log và bỏ lượt này; lượt quét mỗi
		# giờ đọc lại thư trong 2 ngày nên thư sẽ được thử lại.
		frappe.log_error(title="Đối soát vendor: không đọc được pháp nhân của hộp thư nhận %s" % comm)
		return ket
	sot = []  # đính kèm có tệp chưa nhận ra mẫu hoặc đọc lỗi
	for f in frappe.get_all("File", filters={"attached_to_doctype": "Communication", "attached_to_name": comm},
			fields=["name", "file_name", "file_url"]):
		if not (f.file_name or "").lower().endswith(DUOI):
			continue
		try:
			bo_qua = []
			ket.extend(_nhan_byte(f.file_name, _byte_tep(f.name), "Email", file_url=f.file_url,
				communication=comm, chi_mau_quen=True, bo_qua=bo_qua, cong_ty=cong_ty))
			if bo_qua:
				sot.append((f, set(bo_qua)))
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Đối soát vendor: đọc đính kèm %s" % f.file_name)
	c = None
	if sot or not ket:
		c = frappe.db.get_value("Communication", comm, ["subject", "content", "sender"], as_dict=True)
	# Codex #450: thư đã chắc là thư báo cáo (có tệp nhận ra mẫu, hoặc tiêu
	# đề/thân thư nói là báo cáo) thì mọi đính kèm đọc lỗi hay chưa có mẫu đều
	# hiện ở Cần xử lý, không lặng lẽ bỏ. Thư quảng cáo không có tệp nào nhận
	# ra mẫu thì vẫn bỏ qua như cũ. Đi lại đúng một lối _nhan_byte: tệp con đã
	# nhận ở lượt đầu dừng ở mã băm, chỉ tệp con bị bỏ qua được ghi thêm.
	if sot and (ket or (c and thu_co_bao_cao(c.subject, c.content))):
		for f, ten_bo_qua in sot:
			try:
				# Chỉ lấy tệp con đã bị bỏ qua (tệp con đã nhận ở lượt đầu không
				# lặp lại). Tệp con lỗi đã ghi từ lượt quét trước trả da_co, vẫn
				# tính vào ket để không sinh thêm nguồn "thân thư" thừa.
				ket.extend(r for r in _nhan_byte(f.file_name, _byte_tep(f.name), "Email", file_url=f.file_url,
					communication=comm, doc_lai=False, cong_ty=cong_ty) if r.get("ten_tep") in ten_bo_qua)
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="Đối soát vendor: ghi đính kèm chưa có mẫu %s" % f.file_name)
	if not ket and c and thu_co_bao_cao(c.subject, c.content):
		ket.extend(_ghi_thu_khong_tep(comm, c, cong_ty))
	return ket


def cong_ty_thu(cua_hop_thu, mac_dinh, demo):
	"""THUẦN. v585: thư vendor vào pháp nhân của hộp thư nhận (ô Công ty trên
	Email Account); hộp thư chưa khai hoặc khai pháp nhân demo thì về pháp
	nhân mặc định của site như trước."""
	if cua_hop_thu and cua_hop_thu != demo:
		return cua_hop_thu
	return mac_dinh


def _cong_ty_cua_thu(comm):
	"""Lỗi đọc thì NÉM RA cho xu_ly_thu ghi log; chỉ hộp thư đọc được mà chưa
	khai hoặc khai demo mới về pháp nhân mặc định.
	Codex #452: lấy Communication.company TRƯỚC (ERPNext ghi pháp nhân của hộp
	thư lúc NHẬN thư, chỉ đọc), để quản trị đổi pháp nhân của hộp thư sau đó
	thì báo cáo cũ quét lại vẫn vào đúng pháp nhân cũ. Thư cũ chưa có ô này
	mới đọc pháp nhân hiện tại của hộp thư."""
	thu = frappe.db.get_value("Communication", comm, ["company", "email_account"], as_dict=True) or {}
	ct = thu.get("company")
	if not ct and thu.get("email_account"):
		ct = frappe.db.get_value("Email Account", thu.get("email_account"), "company")
	if ct and not frappe.db.exists("Company", ct):
		ct = None
	return cong_ty_thu(ct, _cong_ty(), _cong_ty_demo())


def _ghi_thu_khong_tep(comm, c, cong_ty=None):
	"""Thư báo cáo không có tệp đọc được (báo cáo nằm trong thân thư hoặc tệp
	chưa có mẫu): lưu một nguồn "Lỗi tệp" có lý do, để hiện ở Cần xử lý."""
	with khoa_doi_chieu():
		cong_ty = cong_ty or _cong_ty()
		sha = tep_doc.bam(("than-thu:" + comm).encode("utf-8"))
		if frappe.db.exists(DT_NGUON, {"sha256": sha}):
			return []
		kq = mau_bc.ket_qua("", "", vendor_theo_thu(c.sender), "")
		kq["loi"].append("Thư báo cáo của vendor không có tệp đọc được (báo cáo nằm trong thân thư hoặc tệp chưa có mẫu). "
			"Tải bản CSV hoặc Excel gốc từ cổng vendor rồi bấm Tải file.")
		t = dict(ten=(c.subject or "Thư vendor không có tệp")[:140], sha256=sha, loai="")
		return [_ghi_nguon(cong_ty, t, kq, khop.xem_truoc(kq, cong_ty), "Email", None, comm)]


@frappe.whitelist()
def quet_email(so_ngay=3):
	"""Đọc lại đính kèm của thư vendor trong N ngày (nút "Nhận lại từ email" và
	lượt quét mỗi giờ). Tệp đã nhận thì dừng ở mã băm, không nhận hai lần."""
	if frappe.session.user != "Administrator":
		_chan(True)
	so_ngay = max(1, min(int(so_ngay or 3), 31))
	dem = 0
	for c in frappe.get_all("Communication", filters={"sent_or_received": "Received", "communication_type": "Communication",
			"creation": [">=", frappe.utils.add_days(frappe.utils.nowdate(), -so_ngay)]}, fields=["name", "sender"],
			limit_page_length=2000):
		if la_thu_vendor(c.sender):
			dem += len(xu_ly_thu(c.name))
	return dict(so_tep=dem)


def quet_moi_gio():
	frappe.set_user("Administrator")
	quet_email(2)
	try:
		may_doc_lai()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Đối soát: máy đọc lại tệp")
	do_lai_tien_ve()
	try:
		doi_chieu_lai_dong()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Đối soát: đối chiếu lại dòng chưa nối")
	try:
		from vagabond import doi_soat_thu

		doi_soat_thu.may_xac_nhan()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Đối soát: máy xác nhận nguồn đủ năm bước")


# v1383 (anh Việt 01/01/2027 "máy lo hết mấy này đi chứ em"): bộ đọc tệp sửa xong thì
# trước đây phải có người bấm Đọc lại từng nguồn, nên 55 báo cáo nằm lỗi từ tháng 10
# dù mẫu đọc đã sửa từ tháng 11. Nay mỗi giờ máy tự đọc lại, mới nhất trước; mỗi nguồn
# một lần cho mỗi phiên bản bộ đọc (ô phien_ban), nên không lặp mãi.
TOI_DA_DOC_LAI = 15


def may_doc_lai(toi_da=None, chi=None):
	"""Đọc lại tệp ĐÃ LƯU của nguồn Lỗi tệp, Cần xử lý được đọc bằng bộ đọc cũ. Nội dung
	tệp không đổi nên đường vào, kết luận duyệt giữ nguyên. chi: danh sách nguồn (ca bench)."""
	loc = {"trang_thai": ["in", list(khop.CAN_DOC_LAI)], "phien_ban": ["!=", mau_bc.PHIEN_BAN],
		"duong_vao": ["!=", "Từ chối"], "tep": ["is", "set"]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	so, tot = 0, 0
	for n in frappe.get_all(DT_NGUON, filters=loc, fields=["name", "company", "kenh_nhan", "trang_thai", "tep", "ten_tep",
			"duong_vao", "sha256", "thu"], order_by="den_ngay desc, name desc", limit_page_length=toi_da or TOI_DA_DOC_LAI):
		so += 1
		try:
			_doc_lai_tep_luu(n)
			tot += frappe.db.get_value(DT_NGUON, n.name, "trang_thai") == "Đã nhận"
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "Đối soát: máy đọc lại tệp %s" % n.name)
		# Đọc được hay không thì bộ đọc này cũng đã thử: lượt sau nhường nguồn khác.
		frappe.db.set_value(DT_NGUON, n.name, "phien_ban", mau_bc.PHIEN_BAN, update_modified=False)
		frappe.db.commit()
	return dict(so=so, tot=tot)


def _doc_lai_tep_luu(n):
	"""Đọc lại đúng tệp đã lưu của nguồn n vào chính nguồn đó (cùng mã băm)."""
	f = frappe.get_all("File", filters={"file_url": n.tep}, pluck="name", order_by="creation asc", limit_page_length=1)
	if not f:
		frappe.throw("Không còn tệp đã lưu của nguồn này. Tải lại tệp gốc bằng nút Tải file.")
	doc = frappe.get_doc("File", f[0])
	noi = doc.get_content()
	noi = noi if isinstance(noi, bytes) else noi.encode("utf-8")
	ten = n.ten_tep or doc.file_name
	if n.get("sha256") and n.sha256 not in [t["sha256"] for t, _kq, _xt in _doc_va_xem(ten, noi, n.company)]:
		# Tệp nén có tên khác tên tệp con: đọc theo tên tệp đã lưu.
		ten = doc.file_name
		if n.sha256 not in [t["sha256"] for t, _kq, _xt in _doc_va_xem(ten, noi, n.company)]:
			frappe.throw("Tệp đã lưu không còn đúng tệp đã nhận. Tải lại tệp gốc bằng nút Tải file.")
	them = dict(thu=n.get("thu"), duong_vao=n.duong_vao) if n.kenh_nhan == "Hộp thư đối soát" else None
	return _nhan_byte(ten, noi, n.kenh_nhan, file_url=n.tep, cong_ty=n.company, **({"them": them} if them else {}))


# v655 (13/11/2026): dòng bán chưa nối được lúc đọc báo cáo (OnePay khách trả
# trước, đơn nhận sau mới có hoá đơn; nguồn đối chiếu trước khi luật so tiền
# đổi) thì kẹt mãi vì chỉ nút Đối chiếu lại mới chạy lại. Lượt mỗi giờ đối
# chiếu lại các nguồn Tiền bán còn dòng chưa nối trong 30 ngày gần đây.
NGAY_NOI_LAI = 30
TOI_DA_NOI_LAI = 60
# v797 (12/12/2026, chị Dung báo): nguồn Chuyến đi (Grab for Business, Xanh SM,
# Be) tải tay đầu tháng thì lúc đọc chưa có hoá đơn mua của kỳ (người bán xuất
# hoá đơn sau kỳ, _hoa_don_ky tìm tới 40 ngày sau kỳ), dòng kẹt "0/454 đã nối"
# mãi vì lượt mỗi giờ chỉ đối chiếu lại Tiền bán. Nay lượt mỗi giờ đối chiếu lại
# cả Chuyến đi, cửa sổ đủ dài để phủ hạn xuất hoá đơn sau kỳ.
NHOM_NOI_LAI = ("Tiền bán", "Chuyến đi", "Thẻ tín dụng")
# v839: dòng thẻ nối theo bút toán Chi phí Meta; kế toán ghi sổ bút toán tháng
# sau kỳ sao kê, nên đối chiếu lại sao kê thẻ trong một năm (vài nguồn một tháng).
NGAY_NOI_LAI_NHOM = {"Tiền bán": NGAY_NOI_LAI, "Chuyến đi": 60, "Thẻ tín dụng": 400}


# Lần đối chiếu lại gần nhất của từng nguồn ({tên nguồn: giờ}), lưu bền trong
# Default Value để mỗi lượt xoay vòng hết hàng chờ (Codex #562).
MOC_NOI_LAI = "vgb_doi_chieu_lai_luot"


def con_trong_cua_so(r, hom_nay, tu_ngay=None):
	"""THUẦN: nguồn r còn trong cửa sổ đối chiếu lại của nhóm nó không. Bản vá
	(tu_ngay) dùng một mốc cho mọi nhóm."""
	den = str(r.get("den_ngay") or "")[:10]
	if not den:
		return False
	if tu_ngay:
		return den >= str(tu_ngay)[:10]
	ngay = NGAY_NOI_LAI_NHOM.get(r.get("nhom"))
	if ngay is None:
		return False
	return den >= str(date.fromisoformat(str(hom_nay)[:10]) - timedelta(days=ngay))


def chon_nguon_noi_lai(ds, toi_da, lan_thu=None):
	"""THUẦN: các nguồn cần đối chiếu lại dòng, bỏ nguồn giám đốc từ chối, tối
	đa `toi_da`. Nguồn CHƯA thử lần nào trước, rồi nguồn thử lâu nhất; cùng mức
	thì mới nhất trước (dễ vừa có hoá đơn).

	Codex #562 (P2): trước đây chỉ xếp mới nhất trước; 60 nguồn mới nhất còn
	kẹt thì lượt nào cũng chọn lại đúng 60 nguồn đó, nguồn cũ hơn không bao giờ
	tới lượt cho tới khi rơi khỏi cửa sổ 30 ngày. lan_thu: {tên: giờ thử gần nhất}."""
	lan = lan_thu or {}
	ra = [r for r in ds if r.get("duong_vao") != "Từ chối" and khop.can_noi_lai(r)]
	ra.sort(key=lambda r: (str(r.get("den_ngay") or ""), r.get("name") or ""), reverse=True)
	ra.sort(key=lambda r: str(lan.get(r.get("name")) or ""))
	return ra[:max(0, int(toi_da))]


def ghi_lan_thu(lan_thu, da_thu, gio, con_hieu_luc):
	"""THUẦN: sổ lần thử mới sau một lượt: nguồn vừa thử ghi `gio`, bỏ nguồn
	không còn trong hàng chờ để sổ không phình."""
	con = set(con_hieu_luc)
	ra = {k: v for k, v in (lan_thu or {}).items() if k in con}
	for t in da_thu:
		ra[t] = gio
	return ra


def _doc_lan_thu():
	try:
		v = json.loads(frappe.db.get_default(MOC_NOI_LAI) or "{}")
		return v if isinstance(v, dict) else {}
	except Exception:
		return {}


def doi_chieu_lai_dong(hom_nay=None, tu_ngay=None, toi_da=None):
	"""Đối chiếu lại (đúng như nút Đối chiếu lại) các nguồn Tiền bán và Chuyến
	đi (v797) đã nhận còn dòng chưa nối. Chỉ đổi trạng thái đối soát, không tạo hay sửa chứng từ. Dòng
	kế toán đã xác nhận giữ nguyên theo luật của _noi_hoa_don_ban. tu_ngay: bản
	vá chạy một lần (từ 01/10/2026)."""
	hom = hom_nay or frappe.utils.nowdate()
	tu = tu_ngay or frappe.utils.add_days(hom, -max(NGAY_NOI_LAI_NHOM.values()))
	ds = frappe.get_all(DT_NGUON, filters={"nhom": ["in", list(NHOM_NOI_LAI)], "trang_thai": "Đã nhận",
		"den_ngay": [">=", tu]}, fields=["name", "nhom", "duong_vao", "so_chua_noi", "den_ngay", "kiem_so_du"], limit_page_length=0)
	ds = [r for r in ds if khop.can_noi_lai(r) and con_trong_cua_so(r, hom, tu_ngay)]
	lan_thu = _doc_lan_thu()
	chon = chon_nguon_noi_lai(ds, TOI_DA_NOI_LAI if toi_da is None else toi_da, lan_thu)
	doi, da_thu = 0, []
	for r in chon:
		da_thu.append(r.name)
		try:
			# Cùng khoá với lượt nhận tệp và nút Đối chiếu lại; khoá commit để mở
			# ảnh dữ liệu mới, nên đọc lại nguồn SAU khi có khoá.
			with khoa_doi_chieu():
				n = frappe.db.get_value(DT_NGUON, r.name, ["trang_thai", "duong_vao", "so_chua_noi", "nhom", "kiem_so_du"],
					as_dict=True)
				if not n or n.nhom not in NHOM_NOI_LAI or n.trang_thai != "Đã nhận" or n.duong_vao == "Từ chối" \
						or not khop.can_noi_lai(n):
					continue
				_doi_chieu(r.name)
				if int(frappe.db.get_value(DT_NGUON, r.name, "so_chua_noi") or 0) != int(n.so_chua_noi or 0):
					doi += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "Đối soát: đối chiếu lại dòng %s" % r.name)
	if tu_ngay is None:
		# Bản vá chạy một lần (tu_ngay) không ghi sổ xoay vòng của lượt mỗi giờ.
		# Đọc lại sổ SAU khoá ngay trước khi ghi: lượt chồng nhau thì giữ phần
		# lượt kia ghi.
		try:
			with khoa_doi_chieu():
				moi = ghi_lan_thu(_doc_lan_thu(), da_thu, str(frappe.utils.now_datetime()), [r.name for r in ds])
				ghi_moc.ghi(MOC_NOI_LAI, json.dumps(moi, sort_keys=True), ghi_moc.MAC_DINH)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "Đối soát: ghi sổ xoay vòng đối chiếu lại")
	return dict(so_nguon=len(chon), doi=doi)


# v647 (10/11/2026): tiền về sau lúc đọc báo cáo (ShopeeFood về trưa hôm sau) thì
# nguồn kẹt "Chưa thấy tiền về" vì _tien_ve chỉ chạy lúc đọc hay khi bấm đối
# chiếu lại. Lượt mỗi giờ dò lại các nguồn còn chờ tiền.
# v1383: 120 ngày, để tiền đã về từ lâu mà máy chưa biết cách khớp (Shinhan trả hai
# khoản) tự khớp được; nguồn khớp rồi thì ra khỏi hàng nên lượt sau nhẹ lại.
NGAY_DO_LAI = 120
TOI_DA_DO_LAI = 300


def do_lai_tien_ve(hom_nay=None):
	"""Chạy lại _tien_ve cho nguồn Tiền bán còn chờ tiền về. Giữ nguyên mọi luật
	của _tien_ve (giao dịch đã dùng, chỉ giữ khi khớp đúng một, lý do kế toán
	phải tự chọn). Đổi sang "Đã thấy tiền về" thì chỉ đổi trạng thái, không gửi
	tin; lệch thật thì vào tin gom 08:30 (doi_soat_thu.nhac_sang)."""
	hom = hom_nay or frappe.utils.nowdate()
	ds = frappe.get_all(DT_NGUON, filters={"nhom": "Tiền bán", "trang_thai": "Đã nhận",
		"trang_thai_tien": ["in", list(khop.CHO_TIEN_VE)], "den_ngay": [">=", frappe.utils.add_days(hom, -NGAY_DO_LAI)]},
		fields=["name", "duong_vao"], order_by="den_ngay asc, name asc", limit_page_length=TOI_DA_DO_LAI)
	doi = 0
	for r in ds:
		if r.get("duong_vao") == "Từ chối":
			continue
		try:
			# Codex #550: cùng khoá với lượt nhận tệp và nút Đối chiếu lại; khoá
			# commit để mở ảnh dữ liệu mới, nên đọc lại nguồn SAU khi có khoá.
			with khoa_doi_chieu():
				nguon = frappe.get_doc(DT_NGUON, r.name)
				cu = nguon.trang_thai_tien
				if cu not in khop.CHO_TIEN_VE or nguon.get("duong_vao") == "Từ chối":
					continue
				_tien_ve(nguon)
				moi = frappe.db.get_value(DT_NGUON, r.name, "trang_thai_tien")
			if moi != cu:
				doi += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "Đối soát: dò lại tiền về %s" % r.name)
	return dict(so_nguon=len(ds), doi=doi)


# ------------------------------------------------------------ v641: hộp thư doisoat@, duyệt, xác nhận

@frappe.whitelist()
def hop_thu():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_hop_thu(cong_ty=ct, chi_doc=ct is not None)


def _doc_hop_thu(cong_ty=None, chi_doc=False):
	"""Khối Hộp thư đối soát trên màn chính (trạng thái, đếm hôm nay)."""
	from vagabond import doi_soat_thu

	ra = doi_soat_thu.hop_thu_tom_tat(([cong_ty] if cong_ty is not None else _cong_ty_xem()))
	if chi_doc:
		for r in ra.get("thieu", []):
			r["tai_khoan"] = ""
	return ra


@frappe.whitelist()
def ds_thu(loai="chan"):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	return _doc_ds_thu(loai=loai, cong_ty=ct, chi_doc=ct is not None)


def _doc_ds_thu(loai="chan", cong_ty=None, chi_doc=False):
	"""Ba thẻ: thư bị chặn, thư chưa về, nguồn chờ giám đốc duyệt."""
	from vagabond import doi_soat_thu

	if loai not in ("chan", "chua_ve", "tai_tay"):
		loai = "chan"
	# Codex #544 F2: cùng phạm vi pháp nhân với danh sách nguồn.
	ra = doi_soat_thu.ds_thu(loai, ([cong_ty] if cong_ty is not None else _cong_ty_xem()))
	if chi_doc:
		for r in ra.get("ds", []):
			r["tai_khoan"] = ""
			if loai == "chan":
				r["nguon_doc"] = frappe.db.get_value(DT_NGUON, {"thu": r["name"], "company": cong_ty}, "name") or ""
	return ra


@frappe.whitelist()
def doc_hop_thu_ngay():
	"""Nút "Đọc hộp thư ngay": đọc thư mới bây giờ, không chờ lịch 15 phút."""
	_chan(True)
	from vagabond import doi_soat_thu

	ch = doi_soat_thu.cau_hinh()
	if not ch["bat"]:
		frappe.throw("Hộp thư đối soát đang tắt. Quản trị bật ở Cài đặt lõi, mục Hộp thư đối soát.")
	return doi_soat_thu.doc_tat_ca(ch)


@frappe.whitelist()
def thu_ket_noi():
	from vagabond import doi_soat_thu

	return doi_soat_thu.thu_ket_noi()


@frappe.whitelist()
def tai_thu_goc(name=None):
	"""Tải bản gốc .eml của một thư để tự kiểm (chỉ đọc)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", lambda: None)
	_chan()
	from vagabond import doi_soat_thu

	ct = frappe.db.get_value(doi_soat_thu.DT_THU, name, "company")
	if ct is None:
		frappe.throw("Không thấy thư này. Tải lại màn hình.")
	_chan_cong_ty(ct)
	return doi_soat_thu.thu_goc(name)


@frappe.whitelist()
def doc_lai_thu(name=None):
	"""Nút "Đọc lại thư" trên thư Lỗi xử lý (Codex #544 vòng 2)."""
	_chan(True)
	from vagabond import doi_soat_thu

	ct = frappe.db.get_value(doi_soat_thu.DT_THU, name, "company")
	if ct is None:
		frappe.throw("Không thấy thư này. Tải lại màn hình.")
	_chan_cong_ty(ct)
	return doi_soat_thu.doc_lai_thu(name)


def doc_lai_tep_duoc(n):
	"""THUẦN (v839). Nguồn tải tay đang Lỗi tệp hay Cần xử lý, còn tệp đã lưu,
	chưa bị giám đốc từ chối thì đọc lại được bằng chính tệp đó (sau khi máy có
	mẫu mới, ví dụ beFood tải ngày 09/12 trước khi có mẫu). Nguồn từ hộp thư
	dùng "Đọc lại thư gốc" (kiểm lại chữ ký số)."""
	lay = n.get if isinstance(n, dict) else (lambda k: getattr(n, k, None))
	return bool(lay("tep")) and lay("kenh_nhan") != "Hộp thư đối soát" and lay("duong_vao") != "Từ chối" \
		and khop.doc_lai_duoc(lay("trang_thai"))


@frappe.whitelist()
def doc_lai_tep(name=None):
	"""v839: nút "Đọc lại tệp" của nguồn tải tay lỗi. Đọc lại đúng tệp đã lưu
	của nguồn vào chính nguồn đó (cùng mã băm). Kết luận duyệt và lý do tải tay
	giữ nguyên (giu_khi_doc_lai): nội dung không đổi nên không phải duyệt lại."""
	_chan(True)
	n = frappe.db.get_value(DT_NGUON, name, ["name", "company", "kenh_nhan", "trang_thai", "tep", "ten_tep", "duong_vao", "sha256"],
		as_dict=True) if name else None
	if not n:
		frappe.throw("Không thấy nguồn này. Tải lại màn hình.")
	_chan_cong_ty(n.company)
	if not doc_lai_tep_duoc(n):
		frappe.throw("Nguồn này không cần đọc lại (đã đọc được, đã bị từ chối hoặc không còn tệp lưu).")
	ket = _doc_lai_tep_luu(n)
	return dict(ket=ket, trang_thai=frappe.db.get_value(DT_NGUON, n.name, "trang_thai"),
		vendor=frappe.db.get_value(DT_NGUON, n.name, "vendor"))


@frappe.whitelist()
def duyet_nguon(name=None):
	from vagabond import doi_soat_thu

	return doi_soat_thu.duyet(name)


@frappe.whitelist()
def tu_choi_nguon(name=None, ly_do=None):
	from vagabond import doi_soat_thu

	return doi_soat_thu.tu_choi(name, ly_do)


@frappe.whitelist()
def xac_nhan_nguon(name=None):
	from vagabond import doi_soat_thu

	return doi_soat_thu.xac_nhan(name)


def _cong_ty_doc():
	from vagabond.viec_can_lam import VAI_GIAM_DOC, VAI_KE_TOAN
	if set(frappe.get_roles()) & (VAI_KE_TOAN | VAI_GIAM_DOC):
		return None
	from vagabond.ncc import _cong_ty_doc as cong_ty
	return cong_ty()


def _kiem_nguon_doc(name, cong_ty):
	if frappe.db.get_value(DT_NGUON, name, "company") != cong_ty:
		frappe.throw("Nguồn đối soát không thuộc công ty đang xem.", frappe.PermissionError)


def _can_cu_doc(n, cong_ty):
	from vagabond.doi_soat_thu import DT_THU
	if not n.get("thu"):
		return None
	if frappe.db.get_value(DT_THU, n.thu, "company") != cong_ty:
		return None
	return _can_cu(n)


@frappe.whitelist()
def tai_thu_nguon(name):
	"""Nhận mã nguồn, kiểm thư thuộc nguồn và cùng công ty trước metadata."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond import doi_soat_thu as thu
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	if ct is not None:
		_kiem_nguon_doc(name, ct)
	n = frappe.db.get_value(DT_NGUON, name, ["company", "thu"], as_dict=True)
	if not n or not n.thu:
		frappe.throw("Nguồn đối soát không có thư gốc.", frappe.PermissionError)
	if ct is None:
		_chan_cong_ty(n.company)
	if frappe.db.get_value(thu.DT_THU, n.thu, "company") != n.company:
		frappe.throw("Thư không thuộc nguồn đối soát đang xem.", frappe.PermissionError)
	return thu.thu_goc(n.thu)


@frappe.whitelist()
def tai_tep_nguon(name):
	"""Chỉ tải tệp đã gắn đúng nguồn đối soát, không nhận URL từ máy khách."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSVN", _chan)
	ct = _cong_ty_doc()
	if ct is not None:
		_kiem_nguon_doc(name, ct)
	n = frappe.db.get_value(DT_NGUON, name, ["company", "tep", "thu", "communication", "kenh_nhan", "owner"], as_dict=True)
	if not n or not n.tep:
		frappe.throw("Nguồn đối soát không có tệp.", frappe.PermissionError)
	if ct is None:
		_chan_cong_ty(n.company)
	from vagabond.doi_soat_thu import DT_THU
	quan_he = [{"attached_to_doctype": DT_NGUON, "attached_to_name": name}]
	if n.thu and frappe.db.get_value(DT_THU, n.thu, "company") == n.company:
		quan_he.append({"attached_to_doctype": DT_THU, "attached_to_name": n.thu})
	if n.communication and _cong_ty_cua_thu(n.communication) == n.company:
		quan_he.append({"attached_to_doctype": "Communication", "attached_to_name": n.communication})
	# Tệp tải tay cũ chưa gắn vào nguồn: URL do lúc nhận lưu, chủ tệp phải
	# đúng người lập nguồn. Không đổi quyền hoặc gắn lại tệp quá khứ.
	if n.kenh_nhan == "Tải tay" and n.owner:
		quan_he.append({"owner": n.owner, "attached_to_doctype": ["is", "not set"], "attached_to_name": ["is", "not set"]})
	for lien in quan_he:
		ma_file = frappe.db.get_value("File", dict(file_url=n.tep, **lien), "name")
		if ma_file:
			break
	else:
		frappe.throw("Tệp không thuộc nguồn đối soát đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", ma_file)
	frappe.local.response.update(type="download", filename=f.file_name, filecontent=f.get_content())
