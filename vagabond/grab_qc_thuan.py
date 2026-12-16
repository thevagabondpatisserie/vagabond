# -*- coding: utf-8 -*-
"""v830 #760 M06b: phương án quảng cáo GrabFood dạng nháp và cổng chặn tạo, phép thuần.

Không chạm Frappe, không gọi Grab. Phần chạm hệ ở grab_qc.py.

Ba phần:
1. Lập nháp phương án: chọn món đang có hàng và có lãi, từ khoá không tên thương
   hiệu, lịch chạy, ngân sách, số đơn hoà vốn, kịch bản lãi khi tài trợ và khi tự trả.
2. Cổng chặn tạo: liệt kê đúng lý do còn chặn (chưa có API chính thức, chưa biết số
   dư, dưới ngưỡng, chiến dịch dùng chung, tín dụng hết hạn, phí ngoài gói, trần chi
   thật, vượt ngưỡng kiểm, gia hạn, tăng ngân sách, chưa có chính sách tự chạy, dừng
   khẩn). Mọi ngưỡng là tham số, không viết cứng con số.
3. Lượt gửi lệnh tạo hoặc dừng qua một cổng nối (adapter): chống tạo trùng khi mất
   phản hồi, dừng xong phải đọc lại trạng thái, có nhật ký. Hiện cổng nối duy nhất là
   KhongCoApi (Grab chưa có API quảng cáo chính thức cho đối tác), mọi lệnh bị chặn.
"""

import datetime
import math
import re

TOI_DA_MON = 5
TOI_DA_TU_KHOA = 10
SO_NGAY_QUAN_SAT = 28

TT_NHAP = "Nháp"
TT_THAY = "Đã thay"

# Lý do chặn chung khi không có API chính thức (giữ một nguồn chữ cho màn và PR).
KHONG_API = ("Grab chưa có API quảng cáo chính thức cho đối tác Việt Nam: API đối tác GrabFood chỉ có "
	"khuyến mãi giảm giá, không có quảng cáo. Phương án chỉ là nháp, người làm tay trên app Grab Merchant.")

THUONG_HIEU = ("vagabond", "the vagabond", "patisserie", "pâtisserie")

# Từ chung để khách tìm, không chứa tên tiệm. Khoá là chữ thường không dấu.
TU_CHUNG = {
	"croissant": ["croissant", "bánh sừng bò"],
	"pain au chocolat": ["pain au chocolat", "bánh sừng bò sô cô la"],
	"tart": ["bánh tart"],
	"cookie": ["cookie", "bánh quy"],
	"cake": ["bánh kem"],
	"banh kem": ["bánh kem"],
	"mousse": ["bánh mousse"],
	"cheesecake": ["cheesecake", "bánh phô mai"],
	"brownie": ["brownie"],
	"baguette": ["bánh mì baguette"],
	"sourdough": ["bánh mì sourdough"],
	"coffee": ["cà phê"],
	"ca phe": ["cà phê"],
}

_BO_DAU = str.maketrans(
	"àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ",
	"aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd")


def d(x):
	if x is None or x == "":
		return None
	if isinstance(x, datetime.datetime):
		return x.date()
	if isinstance(x, datetime.date):
		return x
	return datetime.date.fromisoformat(str(x)[:10])


def so(x):
	"""Số tiền: None giữ None (chưa biết), không đổi thành 0."""
	if x is None or x == "":
		return None
	try:
		return int(round(float(x)))
	except (TypeError, ValueError):
		return None


def _dt(x):
	return "{:,}".format(int(x)).replace(",", ".")


def khong_dau(s):
	return str(s or "").lower().translate(_BO_DAU)


# ------------------------------------------------------------ chọn món


def chon_mon(mon_ds, so_ngay, he_so_tang=0.0, toi_da=TOI_DA_MON):
	"""Chọn món cho phương án.

	mon_ds: [{item, ten, so_luong, so_ngay_ban, doanh_thu_rong, gia_von, co_hang_kho, ton_kho}]
	  doanh_thu_rong: tiền thực nhận phân bổ cho món (sau phí sàn, trước thuế), None là chưa đủ;
	  gia_von: giá vốn thực tế từ sổ kho, None là chưa đủ căn cứ;
	  ton_kho: tồn ở kho bán hiện tại, None là chưa đọc được.
	Nhu cầu = bán trung bình mỗi ngày x số ngày chạy x (1 + hệ số tăng).
	Trả (chọn, loại): mỗi món kèm lai_moi_phan, nhu_cau, ly_do."""
	chon, loai = [], []
	for m in mon_ds:
		sl = float(m.get("so_luong") or 0)
		ngay = max(1, int(m.get("so_ngay_ban") or SO_NGAY_QUAN_SAT))
		r = dict(m)
		dtr, gv = so(m.get("doanh_thu_rong")), so(m.get("gia_von"))
		if sl <= 0:
			r["ly_do"] = "Chưa bán qua GrabFood trong %d ngày." % ngay
			loai.append(r)
			continue
		if dtr is None or gv is None:
			r["ly_do"] = "Chưa đủ giá vốn thực tế hoặc tiền thực nhận để tính lãi."
			loai.append(r)
			continue
		lai = (dtr - gv) / sl
		r["lai_moi_phan"] = int(round(lai))
		nhu_cau = int(math.ceil(sl / ngay * so_ngay * (1 + (he_so_tang or 0)) - 1e-9))
		r["nhu_cau"] = nhu_cau
		if lai <= 0:
			r["ly_do"] = "Lãi mỗi phần %s đ, không có lãi." % _dt(round(lai))
			loai.append(r)
			continue
		if m.get("co_hang_kho"):
			ton = m.get("ton_kho")
			if ton is None:
				r["ly_do"] = "Chưa đọc được tồn kho ở kho bán."
				loai.append(r)
				continue
			if float(ton) < nhu_cau:
				r["ly_do"] = "Tồn %s phần, cần khoảng %s phần cho %d ngày." % (_dt(ton), _dt(nhu_cau), so_ngay)
				loai.append(r)
				continue
			r["ly_do"] = "Lãi %s đ mỗi phần, tồn %s đủ cho %d ngày." % (_dt(round(lai)), _dt(ton), so_ngay)
		else:
			r["ly_do"] = "Lãi %s đ mỗi phần, món làm theo đơn (không giữ tồn)." % _dt(round(lai))
		chon.append(r)
	chon.sort(key=lambda r: (-(r["lai_moi_phan"] * float(r.get("so_luong") or 0)), str(r.get("item"))))
	for r in chon[toi_da:]:
		r["ly_do"] = "Ngoài %d món lãi tổng cao nhất." % toi_da
		loai.append(r)
	return chon[:toi_da], loai


def ton_bo_mon(thanh_phan, ton):
	"""Số bộ món làm được từ tồn thành phần: min(tồn / số lượng mỗi bộ).
	thanh_phan: [(mã, số lượng mỗi bộ, có theo tồn kho)]; ton: {mã: tồn}, thiếu mã là chưa đọc.
	Thành phần không theo tồn kho thì không giới hạn. Không có thành phần nào theo tồn: None."""
	so_bo = None
	for ma, sl, la_kho in thanh_phan:
		if not la_kho:
			continue
		if ma not in ton or ton[ma] is None or not sl or float(sl) <= 0:
			return None
		n = math.floor(float(ton[ma]) / float(sl) + 1e-9)
		so_bo = n if so_bo is None else min(so_bo, n)
	return so_bo


def tu_khoa(chon):
	"""Từ khoá tìm kiếm không chứa tên thương hiệu, lấy từ tên món và từ chung."""
	ra = []

	def them(x):
		x = re.sub(r"\s+", " ", str(x or "").strip().lower())
		if x and x not in ra and not any(b in khong_dau(x) for b in THUONG_HIEU):
			ra.append(x)

	for m in chon:
		ten = str(m.get("ten") or "")
		kd = khong_dau(ten)
		for k, ds in TU_CHUNG.items():
			if k in kd:
				for x in ds:
					them(x)
		sach = ten
		for b in sorted(THUONG_HIEU, key=len, reverse=True):
			sach = re.sub(re.escape(b), " ", sach, flags=re.I)
		them(re.sub(r"[()\[\]/|,.-]+", " ", sach))
	return ra[:TOI_DA_TU_KHOA]


# ------------------------------------------------------------ lịch, ngân sách


def lich(tu_ngay, so_ngay):
	tu = d(tu_ngay)
	return [tu + datetime.timedelta(days=i) for i in range(int(so_ngay))]


def doi_chung_du_kien(ngay_chay, ngay_loai=()):
	"""Ngày cùng thứ trước và sau đợt chạy dùng để so (một tuần trước, một tuần sau).
	Ngày lễ bị bỏ, lùi thêm một tuần. Trả {'truoc': [...], 'sau': [...]}."""
	loai = set(ngay_loai or ())
	chay = set(ngay_chay)
	truoc, sau = [], []
	for x in ngay_chay:
		for tuan in (1, 2):
			y = x - datetime.timedelta(days=7 * tuan)
			if y not in loai and y not in chay:
				truoc.append(y)
				break
		for tuan in (1, 2):
			y = x + datetime.timedelta(days=7 * tuan)
			if y not in loai and y not in chay:
				sau.append(y)
				break
	return {"truoc": sorted(truoc), "sau": sorted(sau)}


def hoa_von(chi_phi, lai_moi_don):
	if chi_phi is None or not lai_moi_don or lai_moi_don <= 0:
		return None
	return int(math.ceil(chi_phi / float(lai_moi_don) - 1e-9))


def kich_ban(tang_ds, lai_moi_don, chi_phi, tiem_chiu):
	"""Lãi tăng thêm theo số đơn tăng giả định.
	tài trợ: lãi tăng - phần tiệm chịu; tự trả: lãi tăng - toàn bộ chi phí.
	tiem_chiu: None là chưa biết phần tài trợ, khi đó lãi khi tài trợ để None."""
	if lai_moi_don is None:
		return []
	return [{"tang_don": t, "lai_tang": int(t * lai_moi_don),
		"lai_tai_tro": None if tiem_chiu is None else int(t * lai_moi_don - tiem_chiu),
		"lai_tu_tra": int(t * lai_moi_don - (chi_phi or 0))} for t in tang_ds]


def phuong_an(mon_ds, tu_ngay, so_ngay, ngan_sach_ngay, lai_moi_don, tai_tro_ngay=None, he_so_tang=0.0, ngay_loai=()):
	"""Bản nháp phương án. Số tiền trước thuế.
	tai_tro_ngay: phần Grab tài trợ mỗi ngày (gói tín dụng); None là chưa biết."""
	ns = so(ngan_sach_ngay) or 0
	n = int(so_ngay)
	ngay = lich(tu_ngay, n)
	chon, loai = chon_mon(mon_ds, n, he_so_tang)
	tong = ns * n
	tt = so(tai_tro_ngay)
	tiem_chiu = None if tt is None else max(0, tong - min(tt, ns) * n)
	hv = hoa_von(tong, lai_moi_don)
	tang = sorted(set(x for x in ([hv - 1, hv, hv + 1] if hv else [1, 2, 3]) if x > 0))
	return {
		"tu_ngay": ngay[0].isoformat(), "den_ngay": ngay[-1].isoformat(), "so_ngay": n,
		"ngay_chay": [x.isoformat() for x in ngay],
		"doi_chung": {k: [x.isoformat() for x in v] for k, v in doi_chung_du_kien(ngay, ngay_loai).items()},
		"ngan_sach_ngay": ns, "tong_ngan_sach": tong, "tai_tro": None if tt is None else min(tt, ns) * n,
		"tiem_chiu": tiem_chiu, "lai_moi_don": so(lai_moi_don), "hoa_von_don": hv,
		"kich_ban": kich_ban(tang, so(lai_moi_don), tong, tiem_chiu),
		"mon": [{k: r.get(k) for k in ("item", "ten", "anh", "lai_moi_phan", "ton_kho", "nhu_cau", "ly_do")} for r in chon],
		"mon_loai": [{k: r.get(k) for k in ("item", "ten", "anh", "ly_do")} for r in loai],
		"tu_khoa": tu_khoa(chon),
	}


# ------------------------------------------------------------ cổng chặn tạo


def cong_tao(pa, tk, cs, truoc=None):
	"""Danh sách lý do còn chặn tạo quảng cáo thật. Rỗng nghĩa là đủ điều kiện.

	pa: phương án (phuong_an). tk: trạng thái tài khoản Grab đọc được
	  {api_chinh_thuc, so_du, chien_dich_chung (True/False/None), tin_dung_het_han, phi_ngoai_goi}.
	cs: chính sách {nguong_so_du, nguong_kiem, tran_that, cho_tu_chay, dung_khan, kiem_da_duyet}.
	truoc: phương án đã chạy trước đó cùng cửa hàng (để chặn gia hạn, tăng ngân sách).
	Giá trị None là chưa biết và luôn chặn: không coi thiếu là 0."""
	tk, cs = tk or {}, cs or {}
	ly = []
	if tk.get("api_chinh_thuc") is not True:
		ly.append(KHONG_API)
	if cs.get("dung_khan"):
		ly.append("Đang bật dừng khẩn.")
	if not pa.get("den_ngay"):
		ly.append("Thiếu ngày kết thúc cố định.")
	tong = so(pa.get("tong_ngan_sach"))
	tran = so(cs.get("tran_that"))
	if tran is None or tran <= 0:
		ly.append("Trần chi thật đang là 0 đ.")
	elif tong is None or tong > tran:
		ly.append("Ngân sách %s đ vượt trần chi thật %s đ." % (_dt(tong or 0), _dt(tran)))
	nk = so(cs.get("nguong_kiem"))
	if nk is None:
		ly.append("Chưa có ngưỡng kiểm ngân sách trong chính sách.")
	elif tong is not None and tong > nk and not cs.get("kiem_da_duyet"):
		ly.append("Ngân sách %s đ vượt ngưỡng kiểm %s đ, cần giám đốc duyệt riêng." % (_dt(tong), _dt(nk)))
	sd, nsd = so(tk.get("so_du")), so(cs.get("nguong_so_du"))
	if sd is None:
		ly.append("Chưa biết số dư tài khoản quảng cáo Grab.")
	elif nsd is None:
		ly.append("Chưa có ngưỡng số dư tối thiểu trong chính sách.")
	elif sd < nsd:
		ly.append("Số dư %s đ thấp hơn ngưỡng %s đ." % (_dt(sd), _dt(nsd)))
	cdc = tk.get("chien_dich_chung")
	if cdc is None:
		ly.append("Chưa rõ còn chiến dịch dùng chung tài khoản hay không.")
	elif cdc:
		ly.append("Còn chiến dịch dùng chung tài khoản chưa xử lý.")
	hh = d(tk.get("tin_dung_het_han"))
	if hh is None:
		ly.append("Chưa biết hạn gói tín dụng quảng cáo.")
	elif pa.get("den_ngay") and hh < d(pa["den_ngay"]):
		ly.append("Gói tín dụng hết hạn %s, trước ngày kết thúc." % hh.strftime("%d/%m/%Y"))
	if tk.get("phi_ngoai_goi") is None:
		ly.append("Chưa biết phí ngoài gói tín dụng.")
	if truoc:
		if pa.get("den_ngay") and truoc.get("den_ngay") and d(pa["den_ngay"]) > d(truoc["den_ngay"]) \
				and d(pa["tu_ngay"]) <= d(truoc["den_ngay"]):
			ly.append("Không được gia hạn đợt đang chạy.")
		if so(pa.get("ngan_sach_ngay")) and so(truoc.get("ngan_sach_ngay")) is not None \
				and so(pa["ngan_sach_ngay"]) > so(truoc["ngan_sach_ngay"]) and d(pa["tu_ngay"]) <= d(truoc["den_ngay"]):
			ly.append("Không được tăng ngân sách đợt đang chạy.")
	if not cs.get("cho_tu_chay"):
		ly.append("Tự chạy chưa có chính sách được duyệt riêng.")
	return ly


# ------------------------------------------------------------ gửi lệnh qua cổng nối


class LoiMatPhanHoi(Exception):
	"""Gửi đi nhưng không nhận được trả lời: không biết bên kia đã làm hay chưa."""


class KhongCoApi(object):
	"""Cổng nối hiện tại: Grab chưa có API quảng cáo chính thức, mọi lệnh bị chặn."""
	co_api = False

	def tao(self, khoa, pa):
		raise RuntimeError(KHONG_API)

	def tim(self, khoa):
		raise RuntimeError(KHONG_API)

	def dung(self, ma):
		raise RuntimeError(KHONG_API)

	def trang_thai(self, ma):
		raise RuntimeError(KHONG_API)


def _cuoi(nhat_ky, khoa):
	ds = [x for x in nhat_ky if x.get("khoa") == khoa]
	return ds[-1] if ds else None


def gui_tao(khoa, pa, cong, nhat_ky, chan, luc=None):
	"""Tạo quảng cáo cho phương án `khoa` qua cổng nối, không bao giờ tạo hai lần.

	chan: danh sách lý do chặn (cong_tao); còn lý do là không gửi.
	nhat_ky: danh sách ghi nối tiếp (bên gọi giữ khoá khi đọc và ghi).
	Mất phản hồi: ghi 'Không rõ'; lượt sau phải tìm theo khoá trước, không thấy thì
	dừng chờ người kiểm, không tự gửi lại."""
	def ghi(kq, **them):
		x = dict(khoa=khoa, viec="tao", ket_qua=kq, luc=luc, **them)
		nhat_ky.append(x)
		return x
	if chan:
		return ghi("Bị chặn", ly_do=list(chan))
	# Lượt bị chặn không gửi gì đi: bỏ qua khi tìm kết quả gửi trước, kẻo một lượt chặn
	# chen giữa làm quên lần đã tạo (Thành công) hay lần mất phản hồi (Không rõ).
	cu = _cuoi([x for x in nhat_ky if x.get("viec") == "tao" and x.get("ket_qua") != "Bị chặn"], khoa)
	if cu and cu["ket_qua"] == "Thành công":
		return dict(cu, lap_lai=True)
	if cu and cu["ket_qua"] == "Đang gửi":
		return {"khoa": khoa, "ket_qua": "Đang có lượt khác", "lap_lai": True}
	if cu and cu["ket_qua"] in ("Không rõ", "Chờ người kiểm"):
		try:
			ma = cong.tim(khoa)
		except Exception as e:  # noqa: BLE001 - lỗi cổng nối là kết quả cần ghi
			return ghi("Chờ người kiểm", ly_do=[str(e)])
		if ma:
			return ghi("Thành công", ma=ma, tim_lai=True)
		return ghi("Chờ người kiểm", ly_do=["Lần gửi trước mất phản hồi, tìm theo khoá không thấy. Không tự gửi lại."])
	ghi("Đang gửi")
	try:
		ma = cong.tao(khoa, pa)
	except LoiMatPhanHoi as e:
		return ghi("Không rõ", ly_do=[str(e) or "Mất phản hồi khi tạo."])
	except Exception as e:  # noqa: BLE001
		return ghi("Lỗi", ly_do=[str(e)])
	return ghi("Thành công", ma=ma)


def gui_dung(khoa, ma, cong, nhat_ky, luc=None):
	"""Dừng quảng cáo `ma` rồi luôn đọc lại trạng thái; chỉ ghi Đã dừng khi đọc thấy đã dừng."""
	def ghi(kq, **them):
		x = dict(khoa=khoa, viec="dung", ma=ma, ket_qua=kq, luc=luc, **them)
		nhat_ky.append(x)
		return x
	ly = []
	try:
		cong.dung(ma)
	except LoiMatPhanHoi as e:
		ly.append(str(e) or "Mất phản hồi khi dừng.")
	except Exception as e:  # noqa: BLE001
		return ghi("Lỗi", ly_do=[str(e)])
	try:
		tt = cong.trang_thai(ma)
	except Exception as e:  # noqa: BLE001
		return ghi("Chưa xác nhận dừng", ly_do=ly + [str(e)])
	if tt == "Đã dừng":
		return ghi("Đã dừng", ly_do=ly)
	return ghi("Chưa xác nhận dừng", ly_do=ly + ["Đọc lại trạng thái: %s." % tt])
