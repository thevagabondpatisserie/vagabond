# -*- coding: utf-8 -*-
"""Cong no phai thu: khach si (Ravie...) va khach VIP gom nhieu hoa don
tra mot lan (anh Viet 11/08/2026).

Vong doi:
  ban hang chon phuong thuc "Cong no" + chon khach
    -> hoa don ghi so nhung KHONG coi la da thu tien
    -> man Cong no phai thu: tick khach, tick nhung hoa don con no
    -> sinh mot PHIEU DOI NO co ma rieng + ma QR MB Bank song 7 ngay
    -> gui khach, khach chuyen mot lan
    -> SePay bat duoc noi dung chua ma phieu -> tu khop -> clear cong no

Vi sao mot ma QR cho ca cum hoa don chu khong tung cai: khach si chuyen
mot lan cho ca thang, doi soat tung bill se khong bao gio khop duoc.
"""

import re

import frappe
from frappe.utils import add_days, flt, getdate, nowdate

from vagabond.ban_hang import _kiem_quyen_ban

from vagabond.bo_loc_luu import khop_loc, tri_sach

# v582 (Codex #449 vong 4): Cong no phai thu CHI cho Sales that, Quan ly cua
# hang, Ke toan, Giam doc. Truoc day dung cong ban hang chung (_kiem_quyen_ban)
# nen ai co "Sales User" deu vao duoc, ke ca thu ngan goi Quay, trai voi bang
# quyen anh Viet chot 06/10/2026 (Quay: khong cong no, khong tien ngan hang).
# Hai ham tra khach (tim_khach, thong_tin_xhd) van dung cong ban hang vi man
# Tinh tien cua quay goi chung. Man hinh an o theo coQuyenCongNo() cung tap nay.
QUYEN_CONG_NO_THU = {
	"System Manager", "Giám đốc", "Sales Manager", "VGB - Quản lý cửa hàng",
	"Accounts User", "Accounts Manager",
}


def _kiem_quyen_cong_no():
	if not QUYEN_CONG_NO_THU & set(frappe.get_roles()):
		frappe.throw(
			"Công nợ phải thu chỉ mở cho Sales, Quản lý cửa hàng, Kế toán và Giám đốc. "
			"Cần dùng thì nhờ người quản lý xếp thêm gói Sales trong màn Quản lý người dùng."
		)
from vagabond import chiem_sao_ke, tai_khoan, tim_kiem

# Ma phieu yeu cau thanh toan.
#
# Doi 14/08/2026 theo anh Viet: truoc day la CN + 6 ky tu ngau nhien
# (CNNGRJJF). Ma ngau nhien doc len khong biet cua thang nao, ma khach si
# thi giu to phieu ca thang moi tra. Nay theo thang: DNTT-26-08-00001.
#
# Ma CU VAN PHAI KHOP: nhung phieu da gui cho khach truoc hom nay van dang
# mang ma CNxxxxxx, khach chuyen theo noi dung do. Bo mau cu di la tien ve
# khong ai nhan ra.
RE_MA_CN = re.compile(r"CN[A-Z0-9]{6}")
RE_MA_DNTT = re.compile(r"DNTT[0-9]{9}")
TIEN_TO_DNTT = "DNTT"


def _chuan_ma(chuoi):
	"""Bo moi ky tu khong phai chu va so, viet hoa.

	Can vi ma hien tren phieu la "DNTT-26-08-00001" cho de doc, con noi dung
	chuyen khoan ngan hang tra ve thuong da bi bo dau gach - moi ngan hang
	xu ly mot kieu. So sanh tren ban da chuan hoa thi kieu nao cung khop.
	"""
	return re.sub(r"[^A-Z0-9]", "", str(chuoi or "").upper())

# Ma QR song bao lau. Anh Viet chot 7 ngay: du de ke toan khach si duyet
# chi, ma khong de mot ma treo mai roi khach chuyen nham vao phieu cu.
QR_SO_NGAY = 7

TRANG_THAI_CON_NO = ("Cho thu", "Thu thieu")


def _sinh_ma_cn():
	"""Ma phieu theo thang: DNTT-26-08-00001.

	Dem theo tien to cua thang chu khong dem tong: sang thang 09 thi so lai
	chay tu 00001, giong cach ma hoa don HDB va HDM dang chay.
	"""
	hn = getdate(nowdate())
	tien_to = "%s-%02d-%02d-" % (TIEN_TO_DNTT, hn.year % 100, hn.month)
	cuoi = frappe.db.sql(
		"""select ma_phieu from `tabVagabond Cong No`
		where ma_phieu like %s order by ma_phieu desc limit 1""",
		(tien_to + "%",),
	)
	so = 0
	if cuoi and cuoi[0][0]:
		duoi = str(cuoi[0][0]).rsplit("-", 1)[-1]
		if duoi.isdigit():
			so = int(duoi)
	for _ in range(50):
		so += 1
		ma = "%s%05d" % (tien_to, so)
		if not frappe.db.exists("Vagabond Cong No", {"ma_phieu": ma}):
			return ma
	frappe.throw("Không sinh được mã phiếu yêu cầu thanh toán, vui lòng thử lại.")


def _sepay_theo_ma_cn(ds_ma, cong_ty=None):
	"""Tien SePay da nhan cho tung ma phieu cong no.

	Khach chuyen khoan voi noi dung chua ma CNxxxxxx, ngan hang tra ve
	nguyen chuoi do trong description.
	"""
	# Khoa tra cuu la ma DA CHUAN HOA, gia tri tra ve van la ma goc de cho
	# goi khong phai doi lai.
	theo_chuan = {}
	for m in ds_ma or []:
		goc = str(m or "").strip().upper()
		chuan = _chuan_ma(goc)
		if RE_MA_CN.fullmatch(chuan) or RE_MA_DNTT.fullmatch(chuan):
			theo_chuan[chuan] = goc
	if not theo_chuan:
		# v577 (bench #444): truoc day tra {} mot gia tri, noi goi go hai gia
		# tri nen phieu co ma khong dung mau (DNTT-KT576-..., phieu nhap tay)
		# lam xem_phieu va kiem_sepay no ValueError.
		return {}, []
	# Loc so bo o tang SQL cho nhe, roi loc lai chac chan o Python tren ban
	# da chuan hoa. Loc SQL dung tien to vi dau gach co the bi ngan hang bo.
	mau = "(%s)" % "|".join(
		sorted(set("DNTT" if k.startswith("DNTT") else "CN" for k in theo_chuan))
	)
	try:
		gds = frappe.db.sql(
			"""select name, description, reference_number, deposit, withdrawal
			from `tabBank Transaction`
			where docstatus < 2
			and (upper(description) regexp %s or upper(reference_number) regexp %s)"""
			+ (" and bank_account in (select name from `tabBank Account` where company=%s)" if cong_ty else ""),
			(mau, mau, cong_ty) if cong_ty else (mau, mau),
			as_dict=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_no: doc SePay theo ma phieu")
		return {}, []
	ra, bo_qua = {}, []
	for g in gds:
		mo_ta = _chuan_ma("%s %s" % (g.get("description") or "", g.get("reference_number") or ""))
		thay = set(RE_MA_CN.findall(mo_ta)) | set(RE_MA_DNTT.findall(mo_ta))
		# CHI GIU MA CUA CHINH DOT NAY. Mot dong sao ke nhac hai ma phieu
		# khac nhau thi may khong biet chia tien cho ai; cong du cho ca hai
		# la nhan doi tien. De nguyen cho nguoi khop tay.
		thay = sorted(m for m in thay if theo_chuan.get(m))
		if not thay:
			continue
		if chiem_sao_ke.dong_nhap_nhang(thay):
			bo_qua.append({
				"ten": g.get("name"),
				"ma": [theo_chuan[m] for m in thay],
				"tien": flt(g.get("deposit")) - flt(g.get("withdrawal")),
			})
			continue
		goc = theo_chuan[thay[0]]
		o = ra.setdefault(goc, {"nhan": 0.0, "so_gd": 0, "gd": []})
		o["nhan"] += flt(g.get("deposit")) - flt(g.get("withdrawal"))
		o["so_gd"] += 1
		if g.get("name") and g["name"] not in o["gd"]:
			o["gd"].append(g["name"])
	return ra, bo_qua


def _sepay_cn(ma, cong_ty=None):
	"""Bang ket qua cua MOT ma phieu."""
	theo_ma, _bo = _sepay_theo_ma_cn([ma], cong_ty) if cong_ty else _sepay_theo_ma_cn([ma])
	return theo_ma.get(str(ma or "").strip().upper()) or {}


def _giu_gd(doc, ds_gd):
	"""Cac dong sao ke phieu nay dang giu, sau khi chac chan khong dong nao
	da thuoc ve chung tu khac. Tra ve chuoi de ghi vao `ma_gd`.

	Nem loi kem TEN chung tu dang giu, de nguoi doc biet phai di doi chieu o
	dau chu khong phai doan.
	"""
	ds_gd = chiem_sao_ke.tach_gd("\n".join(str(x or "") for x in (ds_gd or [])))
	if not ds_gd:
		return str(doc.get("ma_gd") or "").strip()
	from vagabond import doi_soat_sepay as dss

	chu = dss.chu_cua_giao_dich(ds_gd, bo_qua_loai="cong_no", bo_qua_phieu=doc.name)
	dung_hai = chiem_sao_ke.gd_dung_hai_lan(ds_gd, chu)
	if dung_hai:
		frappe.throw(
			"Không ghi nhận được cho phiếu %s: %s. Một lần chuyển khoản chỉ được "
			"tính cho một chứng từ. Vui lòng kiểm lại nội dung chuyển khoản, hoặc "
			"báo bộ phận kế toán đối soát tay."
			% (doc.ma_phieu, "; ".join(
				"giao dịch %s đã gạch cho %s" % (m, c) for m, c in dung_hai))
		)
	return chiem_sao_ke.gom_gd(ds_gd)


TRUONG_MOI = {
	"Vagabond Cong No": [
		{
			"fieldname": "ma_gd",
			"label": "Dòng sao kê đã gạch cho phiếu này",
			"fieldtype": "Small Text",
			"insert_after": "da_thu",
			"read_only": 1,
			"description": (
				"Mã các dòng sao kê ngân hàng đã được tính là tiền của phiếu này. "
				"Một dòng sao kê chỉ được gạch cho một chứng từ."
			),
		},
		{
			"fieldname": "nguoi_khop_tay",
			"label": "Người khớp tay",
			"fieldtype": "Data",
			"insert_after": "ma_gd",
			"read_only": 1,
		},
		{
			"fieldname": "ngay_khop_tay",
			"label": "Lúc khớp tay",
			"fieldtype": "Datetime",
			"insert_after": "nguoi_khop_tay",
			"read_only": 1,
		},
	]
}


def _ma_do_cong_no(ho_so):
	g = ho_so.get if hasattr(ho_so, "get") else (lambda k: getattr(ho_so, k, None))
	return str(g("ma_phieu") or "").strip()


def _tien_cong_no(ho_so):
	g = ho_so.get if hasattr(ho_so, "get") else (lambda k: getattr(ho_so, k, None))
	return flt(g("tong_tien") or 0)


def _khai_doi_soat():
	"""Dang ky luong cong no vao so doi soat dung chung (dot 2, v299).

	Day la luong tien VAO dau tien vao so. Hai luong da co deu la tien RA.
	"""
	from vagabond import doi_soat_sepay as dss

	dss.khai(
		loai="cong_no",
		doctype="Vagabond Cong No",
		chieu=dss.VAO,
		ma_do=_ma_do_cong_no,
		so_tien=_tien_cong_no,
		dang_cho={"trang_thai": ["in", ["Cho thu", "Thu thieu"]]},
		ten_man="phiếu công nợ",
		truong_gd="ma_gd",
		# Phieu da huy thi NHA dong sao ke ra: tien do hoac chua ve, hoac da
		# duoc thu bang mot phieu khac.
		loc_chiem={"trang_thai": ["!=", "Huy"]},
		truong_nguoi="nguoi_khop_tay",
		truong_luc="ngay_khop_tay",
		# Codex #400 v5: cua ngo SePay chung kiem quyen theo luong nay.
		quyen_doc=_kiem_quyen_cong_no,
		quyen_ghi=_kiem_quyen_cong_no,
	)


_khai_doi_soat()


def _hd_da_gom():
	"""Hoa don dang nam trong mot phieu doi no chua thu xong - khong duoc
	gom lai lan nua."""
	ds = frappe.db.sql(
		"""select d.hoa_don from `tabVagabond Cong No Dong` d
		inner join `tabVagabond Cong No` p on p.name = d.parent
		where p.trang_thai in ('Cho thu', 'Thu thieu')""",
		as_dict=True,
	)
	return set(r["hoa_don"] for r in ds)


# Các ô hoá đơn mà phép tính nợ đọc. Một danh sách cho mọi nơi đọc hoá đơn nợ.
TRUONG_NO = [
	"name", "customer", "customer_name", "posting_date",
	"grand_total", "outstanding_amount", "vgb_pt_thanh_toan",
	"custom_nguon", "vgb_quay", "vgb_ma_tham_chieu", "vgb_khach_no",
]


def tinh_con_doi(rows, cong_ty=None, khoa=False):
	"""MỘT phép tính số CÒN PHẢI ĐÒI của từng hoá đơn, cho mọi nơi: màn Công nợ
	(bang_khach_no), lập phiếu đòi nợ của Sales (tao_phieu) và của khách sỉ tự
	bấm QR (qr_no_cua_khach), cả hai đi qua lap_phieu_doi_no.

	Codex #531 vòng 4: lap_phieu_doi_no từng lấy nguyên grand_total làm số tiền
	dòng phiếu trong khi màn hiện số còn đòi. Hoá đơn 1.000.000 đã trả 600.000
	thì màn hiện 400.000 nhưng phiếu và QR đòi 1.000.000.

	`rows`: hoá đơn đọc ở máy chủ với các ô TRUONG_NO. Gán `con_no` (thu_tien.
	con_no_cua: dòng thanh toán và dư nợ sổ cái), rồi `con_doi`, `da_ve` (trừ
	tiền đã về đã xác minh, phiếu thu chưa ghi sổ). Trả (dòng còn phải đòi,
	thẻ tiền đã về, tập khách có tiền về) như thu_tien.chia_no_hoa_don."""
	from vagabond import thu_tien as tt

	bang_dong = tt.bang_dong_cua([r["name"] for r in rows])
	# v1292: phiếu thu nháp của phần khách trả ngay trên tờ trả hỗn hợp.
	tach = tt.tach_phieu_thu(list(bang_dong), khoa=True) if khoa else tt.tach_phieu_thu(list(bang_dong))
	for r in rows:
		o = tach.get(r["name"]) or {}
		r["nhap_tra_ngay"] = o.get("nhap_tra_ngay") or {}
		r["con_no"] = tt.con_no_cua(
			r.get("grand_total"), r.get("outstanding_amount"),
			bang_dong.get(r["name"]) or [], r.get("vgb_pt_thanh_toan"),
			sum(r["nhap_tra_ngay"].values()), o.get("tra_no"),
		)
	# Da thu het thi khong con la no, du co con ghi gi di nua.
	rows = [r for r in rows if r["con_no"] > 0]
	# v534 (issue #380): tien khach chuyen DA VE, may da lap phieu thu nhung
	# phieu chua ghi so (thieu uy nhiem chi khach gui). Chi tach ra khi giao
	# dich ngan hang da xac minh doc lap (Codex #381 F4); con lai van la no.
	# Codex #382 vong 8: phan da ve (da xac minh) tru khoi so con phai doi,
	# ke ca khi moi phu mot phan; phu du thi hoa don tach han. Phep thuan.
	ve = _tien_da_ve_theo_hd([r["name"] for r in rows], cong_ty) if cong_ty else _tien_da_ve_theo_hd([r["name"] for r in rows])
	return tt.chia_no_hoa_don(rows, ve)


def con_lap_phieu(rows, nhap, khoa=False):
	"""{hoá đơn: tiền phiếu đòi nợ còn được lập phiếu thu}. MỘT phép cho mọi đường khớp tiền: kế toán khớp tay,
	thẻ OnePay (ghi_thu_cho_phieu), khớp theo giao dịch (thu_tien.lap_phieu_thu_theo_gd).

	Dư sổ cái trừ phiếu thu nháp (`nhap`). Tờ khách trả ngay một phần thì chỉ phần CÔNG NỢ (con_no của
	tinh_con_doi) trừ nháp trả nợ: phiếu thu phần trả ngay chưa từng lập được thì dư sổ cái còn cả phần đó, chia
	theo dư là tiền dồn vào một tờ, tờ khác trong phiếu vẫn bị đòi (Codex #1343).
	khoa=True: nơi gọi đã khoá hoá đơn, đọc phiếu thu bằng khoá để thấy phiếu người trước vừa ghi sổ."""
	from vagabond import thu_tien as tt

	ra = {r["name"]: tt.con_chua_phu(r.get("outstanding_amount"), nhap.get(r["name"])) for r in rows}
	co_dong = tt.bang_dong_cua([k for k, v in ra.items() if v > 0]) or {}
	hon_hop = [frappe._dict(r) for r in rows if co_dong.get(r["name"])]
	if hon_hop:
		tinh_con_doi(hon_hop, khoa=khoa)  # gán con_no và nhap_tra_ngay
	for r in hon_hop:
		tra_no = flt(nhap.get(r.name)) - sum(r.nhap_tra_ngay.values())
		ra[r.name] = min(ra[r.name], tt.con_chua_phu(r.con_no, max(tra_no, 0)))
	return ra


@frappe.whitelist()
def ds_khach_no(tim=""):
	"""Danh sách khách đang còn nợ (màn Công nợ phải thu). Cổng quyền ở đây,
	phép tính ở `bang_khach_no` (v630: trang Bánh sỉ gọi phép tính đó cho
	MỘT khách trong phiên Guest, bài học Codex #517 vòng 8)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	return bang_khach_no(tim, cong_ty=_cong_ty_doc_cn())


def _hd_no_tho(khach=None, cong_ty=None):
	"""Hoá đơn bán đã ghi sổ còn nợ theo hai đường (cờ Công nợ, dòng thanh toán Công
	nợ), CHƯA trừ tờ đã gom vào phiếu đòi nợ. Một nguồn cho màn Công nợ phải thu
	và Lịch dự chi (v654)."""
	from vagabond import thu_tien as tt

	TRUONG = TRUONG_NO
	# v630: lọc một khách ở tầng truy vấn (hai đường chủ nợ), rồi lọc lại chắc
	# chắn ở Python theo đúng luật chủ nợ (vgb_khach_no ưu tiên customer).
	cua_khach = {"or_filters": {"customer": khach, "vgb_khach_no": khach}} if khach else {}
	rows = frappe.get_all(
		"Sales Invoice",
		filters=dict(docstatus=1, vgb_pt_thanh_toan="Công nợ", **({"company": cong_ty} if cong_ty else {})),
		fields=TRUONG,
		order_by="posting_date asc",
		limit_page_length=0,
		**cua_khach
	)
	da_co = {r["name"] for r in rows}
	them = [x for x in tt.si_co_dong_cong_no() if x not in da_co]
	for i in range(0, len(them), 200):
		rows += frappe.get_all(
			"Sales Invoice",
			filters=dict(docstatus=1, name=["in", them[i:i + 200]], **({"company": cong_ty} if cong_ty else {})),
			fields=TRUONG, limit_page_length=0,
			**cua_khach
		)
	if khach:
		rows = [r for r in rows if (r.get("vgb_khach_no") or r.get("customer")) == khach]
	rows.sort(key=lambda r: str(r.get("posting_date") or ""))
	return rows


def hd_con_doi():
	"""Từng hoá đơn bán còn phải đòi (cột con_doi), kể cả tờ đã gom vào phiếu đòi
	nợ chờ thu: Lịch dự chi dùng để tính tiền dự kiến về (anh Việt 13/11). Cùng
	phép tính `tinh_con_doi` của màn Công nợ, không tự tính riêng."""
	rows, _the_ve, _khach_cho = tinh_con_doi(_hd_no_tho())
	return [r for r in rows if flt(r.get("con_doi")) > 0]


def bang_khach_no(tim="", khach=None, cong_ty=None):
	"""Danh sach khach dang con no, kem so tien va so hoa don. KHÔNG cổng quyền:
	chỉ gọi từ cửa đã kiểm quyền (ds_khach_no) hoặc từ phiên khách sỉ đã xác
	thực OTP (`no_cua_khach`, chỉ của chính khách đó).

	`khach` (v630): chỉ đọc hoá đơn mà chủ nợ là khách này (customer, hoặc
	vgb_khach_no khi kế toán gán lại), cùng một phép tính với màn Công nợ.

	Chi tinh hoa don DA GHI SO - hoa don con o ban nhap thi chua phai no.

	SO NO LA PHAN CHUA THU, KHONG PHAI CA TO (anh Viet 04/09/2026)
	--------------------------------------------------------------------
	Ban truoc quet theo CO `vgb_pt_thanh_toan = "Cong no"` roi cong thang
	`grand_total`. Hai cai sai nam trong mot dong:

	  * Cong ca to thi thu bao nhieu cung khong tru ra. Hoa don 92523 tra
	    truoc 21.989.250 tren tong 43.978.500 van bi doi ca 43.978.500.
	  * Doc CO thi to nao co con ghi Cong no la con no, du tien da ve. Ca
	    Ms.Amber: phieu doi no da ghi thu du 21.000.000 ma to hoa don van
	    nam trong danh sach.

	Nay so no tinh boi `thu_tien.con_no_cua`, doc ca dong thanh toan lan
	du no so cai. Doc phan dau `vagabond/thu_tien.py` truoc khi sua cho
	nay: co mot phep `min` o do ganh ca 2.183 to cu chua co chung tu thu
	tien, bo di la man cong no nhay tu 115 trieu len 1,31 ty.

	Quet ca hai duong: to mang co Cong no, VA to co dong thanh toan ghi
	Cong no. Duong thu hai bat duoc to tra hon hop ma phan da thu lon hon
	phan no, vi khi do o phuong thuc chinh ghi ten phuong thuc kia.
	"""
	from vagabond import thu_tien as tt

	rows = _hd_no_tho(khach, cong_ty) if cong_ty else _hd_no_tho(khach)
	da_gom = _hd_da_gom()
	rows, the_ve, khach_cho = tinh_con_doi(rows, cong_ty) if cong_ty else tinh_con_doi(rows)
	khach = {}
	tong_ca_phieu = tt.tong_con_doi(rows)
	cho_ghi_so = {"so_hd": the_ve["so_hd"], "tien": the_ve["tien"], "so_khach": 0}
	for r in rows:
		# Don da ghi so roi moi phat hien gan nham khach le thi ke toan gan
		# chu no vao truong phu vgb_khach_no - khong sua duoc customer nua
		# vi but toan da len so cai. Cot phu nay uu tien hon customer.
		if r.get("vgb_khach_no"):
			r.customer = r.vgb_khach_no
			r.customer_name = (
				frappe.db.get_value("Customer", r.vgb_khach_no, "customer_name") or r.vgb_khach_no
			)
		k = r.customer or "(chưa gắn khách)"
		o = khach.setdefault(
			k,
			{
				"khach": r.customer or "",
				"ten": r.customer_name or r.customer or "(chưa gắn khách)",
				"so_hd": 0,
				"tien": 0.0,
				"cu_nhat": None,
				"hd": [],
			},
		)
		if r.name in da_gom:
			continue
		o["so_hd"] += 1
		o["tien"] += flt(r["con_doi"])
		if not o["cu_nhat"] or str(r.posting_date) < o["cu_nhat"]:
			o["cu_nhat"] = str(r.posting_date)
		o["hd"].append(
			{
				"name": r.name,
				"ngay": str(r.posting_date),
				# `tien` la SO CON PHAI DOI, khong phai tong to. Man hinh bay
				# ca hai de nguoi doc thay ngay to nao da tra mot phan.
				"tien": flt(r["con_doi"]),
				"tong_don": flt(r.grand_total),
				"da_thu": flt(r.grand_total) - flt(r["con_no"]),
				# Tien da ve tai khoan, phieu thu chua ghi so (v534 vong 8):
				# da tru khoi `tien`, so cai chua tru nen khong nam trong da_thu.
				"da_ve": flt(r["da_ve"]),
				"nguon": r.custom_nguon or "",
				"quay": r.vgb_quay or "",
				"ma": r.vgb_ma_tham_chieu or "",
			}
		)
	ra = [v for v in khach.values() if v["so_hd"]]
	# Khach no lau nhat len dau - do la khoan de mat nhat.
	ra.sort(key=lambda x: (x["cu_nhat"] or "9999"))
	hom_nay = getdate(nowdate())
	for v in ra:
		v["so_ngay"] = (hom_nay - getdate(v["cu_nhat"])).days if v["cu_nhat"] else 0
	tong = sum(v["tien"] for v in ra)
	cho_ghi_so["so_khach"] = len(khach_cho)
	# O tim loc o MAY CHU (QT-19), SAU khi da cong tong: the so tren dau man
	# van noi tong no that, khong teo lai theo chu dang go.
	so_khach_tat_ca = len(ra)
	# Codex #382 vong 9: phan loc ra co tong rieng do may chu cong (QT-19).
	ra, tong_loc = tt.loc_khach_no(ra, tim)
	return {
		"khach": ra, "tong": tong, "so_khach_tat_ca": so_khach_tat_ca,
		# v626: tổng nợ kể cả tờ đã gom vào phiếu đòi nợ chờ thu (Tài chính).
		"tong_ca_phieu": tong_ca_phieu,
		"tong_loc": tong_loc, "dang_loc": 1 if (tim or "").strip() else 0,
		# Tien da ve cho ghi so: KHONG cong vao "con phai doi", nhung so cai
		# van ghi la no cho toi khi phieu thu vao so. Man hien ca hai.
		"cho_ghi_so": cho_ghi_so,
	}


NGUON_VE = (
	("cong_no", "Khách công nợ"),
	("chuyen_khoan", "Đơn chuyển khoản"),
)


def _tap_tien_da_ve(nguon="", ky="", tu="", den="", tim="", cong_ty=None):
	"""Mọi phiếu thu nháp ĐÃ XÁC MINH tiền về, kèm số đếm chip. CHỈ ĐỌC.

	Nguồn "Khách công nợ" là phiếu phân bổ vào hoá đơn công nợ (cờ Công nợ
	hoặc có dòng công nợ); còn lại là đơn chuyển khoản. Ngày lọc theo ngày
	TIỀN VỀ trên giao dịch ngân hàng. Phiếu chưa xác minh được thì không vào
	danh sách này (nó vẫn là nợ), chỉ đếm lại kèm lý do hay gặp nhất.
	"""
	from vagabond import thu_tien as tt
	from vagabond.khung.cong_cu_ds import khoang_ky, trong_khoang

	ds = tt.phieu_thu_nhap(cong_ty=cong_ty) if cong_ty else tt.phieu_thu_nhap()
	si = set()
	for p in ds:
		for ten, _ in p["hd"]:
			si.add(ten)
	thong_tin = {}
	for i in range(0, len(si), 150):
		lo = list(si)[i:i + 150]
		for r in frappe.get_all(
			"Sales Invoice", filters=dict(name=["in", lo], **({"company": cong_ty} if cong_ty else {})),
			fields=["name", "customer_name", "vgb_pt_thanh_toan", "posting_date",
				"custom_pancake_display_id", "vgb_khach_no"],
			limit_page_length=0,
		):
			thong_tin[r.name] = r
	co_dong_cn = tt.si_co_dong_cong_no()
	tu_ngay, den_ngay = khoang_ky(ky, nowdate(), tu, den)
	tim = (tim or "").strip().lower()
	dem = {"tat_ca": 0}
	ly_do = {}
	ra = []
	for p in ds:
		if cong_ty and (not p["hd"] or any(ten not in thong_tin for ten, _ in p["hd"])):
			continue
		if not p["da_xac_minh"]:
			ly_do[p["ly_do"]] = ly_do.get(p["ly_do"], 0) + 1
			continue
		hd = [thong_tin.get(ten) for ten, _ in p["hd"] if thong_tin.get(ten)]
		la_cn = any(tt.la_cong_no(h.vgb_pt_thanh_toan) or h.vgb_khach_no or h.name in co_dong_cn for h in hd)
		p["nguon"] = "cong_no" if la_cn else "chuyen_khoan"
		p["ten_khach"] = (hd[0].customer_name if hd else "") or p["ten_khach"]
		p["so_hd"] = len(p["hd"])
		p["hd_dau"] = p["hd"][0][0] if p["hd"] else ""
		p["ma_don"] = (hd[0].custom_pancake_display_id if hd else "") or ""
		p["ngay_hd"] = str(hd[0].posting_date)[:10] if hd else ""
		if not trong_khoang(p["ngay_ve"], tu_ngay, den_ngay):
			continue
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		if tim and not tim_kiem.khop(
				[p["ten_khach"], p["hd_dau"], p["pe"], p["ma_gd"], p["ma_don"]], tim):
			continue
		dem[p["nguon"]] = dem.get(p["nguon"], 0) + 1
		dem["tat_ca"] += 1
		if not khop_loc(nguon, p["nguon"]):
			continue
		if cong_ty:
			p = _tien_ve_doc(p)
		ra.append(p)
	ra.sort(key=lambda p: (p["ngay_ve"], p["pe"]), reverse=True)
	chua = sorted(ly_do.items(), key=lambda x: -x[1])
	return {
		"ra": ra, "dem": dem, "tu": tu_ngay or "", "den": den_ngay or "",
		"chua_xac_minh": sum(ly_do.values()),
		"ly_do_hay_gap": [{"ly_do": k, "so": v} for k, v in chua[:3]],
	}


@frappe.whitelist()
def ds_tien_da_ve(nguon="cong_no", ky="", tu="", den="", tim="", so_dong=200):
	"""Tab "Tiền đã về" của màn Công nợ (v534, issue #380). CHỈ ĐỌC."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	from vagabond import thu_tien as tt

	nguon = tri_sach(nguon, dict(NGUON_VE))
	t = _tap_tien_da_ve(nguon, ky, tu, den, tim, _cong_ty_doc_cn())
	try:
		tran = max(1, min(int(so_dong or 200), 500))
	except (TypeError, ValueError):
		tran = 200
	ra = t["ra"]
	return {
		"dong": ra[:tran], "tong_dong": len(ra), "con_nua": max(0, len(ra) - tran),
		"tien": sum(flt(p["tien"]) for p in ra),
		"dem": t["dem"], "nguon": nguon,
		"cac_nguon": [{"k": k, "ten": ten} for k, ten in NGUON_VE],
		"tu": t["tu"], "den": t["den"],
		"chua_xac_minh": t["chua_xac_minh"], "ly_do_hay_gap": t["ly_do_hay_gap"],
		"ke_toan": 1 if tt.la_ke_toan() else 0,
	}


COT_NO = [
	{"k": "ten", "nhan": "Khách", "kieu": "chu"},
	{"k": "name", "nhan": "Hoá đơn", "kieu": "chu"},
	{"k": "ngay", "nhan": "Ngày hoá đơn", "kieu": "ngay"},
	{"k": "tong_don", "nhan": "Tổng đơn (đ)", "kieu": "tien"},
	{"k": "da_thu", "nhan": "Đã thu (đ)", "kieu": "tien"},
	{"k": "da_ve", "nhan": "Tiền đã về, chờ ghi sổ (đ)", "kieu": "tien"},
	{"k": "tien", "nhan": "Còn phải đòi (đ)", "kieu": "tien"},
	{"k": "nguon", "nhan": "Nguồn", "kieu": "chu"},
]

COT_VE = [
	{"k": "ngay_ve", "nhan": "Ngày tiền về", "kieu": "ngay"},
	{"k": "ten_khach", "nhan": "Khách", "kieu": "chu"},
	{"k": "hd_dau", "nhan": "Hoá đơn", "kieu": "chu"},
	{"k": "ma_don", "nhan": "Mã đơn", "kieu": "chu"},
	{"k": "tien", "nhan": "Số tiền (đ)", "kieu": "tien"},
	{"k": "ma_gd", "nhan": "Mã giao dịch", "kieu": "chu"},
	{"k": "pe", "nhan": "Phiếu thu nháp", "kieu": "chu"},
	{"k": "ten_nguon", "nhan": "Nguồn", "kieu": "chu"},
	{"k": "co_unc", "nhan": "Uỷ nhiệm chi khách gửi", "kieu": "chu"},
]


def xuat_no(tim="", **khac):
	"""Adapter Excel tab Đang nợ (khung/cong_cu_ds.MAN_XUAT). Một dòng một hoá đơn."""
	kq = ds_khach_no(tim=tim)
	dong = []
	for k in kq["khach"]:
		for d in k.get("hd") or []:
			x = dict(d)
			x["ten"] = k.get("ten")
			dong.append(x)
	return ("Cong-no-phai-thu", COT_NO, dong)


def xuat_tien_da_ve(nguon="cong_no", ky="", tu="", den="", tim="", **khac):
	"""Adapter Excel tab Tiền đã về. ĐỦ dòng, không cắt 200."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	nguon = tri_sach(nguon, dict(NGUON_VE))
	t = _tap_tien_da_ve(nguon, ky, tu, den, tim, _cong_ty_doc_cn())
	ten = dict(NGUON_VE)
	for p in t["ra"]:
		p["ten_nguon"] = ten.get(p.get("nguon"), "")
		p["co_unc"] = "Có" if p.get("so_tep") else "Chưa"
	return ("Tien-da-ve-cho-ghi-so", COT_VE, t["ra"])


def _tien_da_ve_theo_hd(cac_si, cong_ty=None):
	"""Hoa don nao co phieu thu nhap da xac minh tien ve, phan bo bao nhieu.

	Mot hoa don co nhieu phieu nhap DA XAC MINH thi CONG lai, moi giao dich
	ngan hang tinh mot lan (Codex #382, xem thu_tien.gom_tien_da_ve). Loi
	doc thi tra rong: man cong no van hien du no nhu cu, khong vi phan moi
	ma trang man.
	"""
	from vagabond import thu_tien as tt

	try:
		ds = tt.phieu_thu_nhap(cac_si=cac_si, cong_ty=cong_ty) if cong_ty else tt.phieu_thu_nhap(cac_si=cac_si)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_no: doc phieu thu nhap")
		return {}
	return tt.gom_tien_da_ve(ds)


@frappe.whitelist()
def tao_phieu(khach=None, hoa_don=None, ghi_chu="", nhieu_khach=0):
	"""Gom nhung hoa don da tick thanh MOT phieu doi no.

	v575: nhieu_khach=1 cho gom hoa don cua nhieu phap nhan (Loan Anh
	05/10/2026, Oshima's va anh Vu Oshima). `khach` la khach dung ten phieu,
	phai co it nhat mot hoa don trong phieu. Xem gom_phap_nhan.py."""
	_kiem_quyen_cong_no()
	doc = lap_phieu_doi_no(khach, hoa_don, ghi_chu, nhieu_khach)
	frappe.db.commit()
	return _doc_xem_phieu(doc.name)


def lap_phieu_doi_no(khach=None, hoa_don=None, ghi_chu="", nhieu_khach=0, nguoi_tao=None):
	"""Lập một phiếu đòi nợ từ các hoá đơn công nợ. KHÔNG cổng quyền, KHÔNG
	commit: cửa gọi (tao_phieu của Sales, hoặc v630 trang Bánh sỉ cho chính
	khách đã xác thực) tự kiểm quyền và tự commit."""
	from vagabond import gom_phap_nhan as gpn
	from vagabond import thu_tien as tt

	khach = (khach or "").strip()
	nhieu_khach = bool(frappe.utils.cint(nhieu_khach))
	if not khach:
		frappe.throw("Chưa chọn khách hàng.")
	if isinstance(hoa_don, str):
		hoa_don = frappe.parse_json(hoa_don or "[]")
	hoa_don = [str(x).strip() for x in (hoa_don or []) if str(x or "").strip()]
	if not hoa_don:
		frappe.throw("Chưa tick hoá đơn nào để gom.")
	da_gom = _hd_da_gom()
	dong = []
	doc_hd = []
	for name in hoa_don:
		if name in da_gom:
			frappe.throw("Hoá đơn %s đã nằm trong một phiếu đề nghị thanh toán khác." % name)
		si = frappe.db.get_value("Sales Invoice", name, TRUONG_NO + ["docstatus"], as_dict=True)
		if not si:
			frappe.throw("Không có hoá đơn %s." % name)
		if si.docstatus != 1:
			frappe.throw("Hoá đơn %s chưa ghi sổ, không gom được." % name)
		doc_hd.append(dict(si, name=name))
	# v1292 (Sales báo 31/12/2026): tờ khách trả ngay một phần, còn lại công nợ
	# cũng gom được, đúng tập hoá đơn màn đang bày.
	co_no = tt.loc_hd_cong_no(doc_hd)
	for si in doc_hd:
		if si["name"] not in co_no:
			frappe.throw("Hoá đơn %s không phải hoá đơn công nợ." % si["name"])
	# Codex #531 vòng 4: số tiền mỗi dòng là số CÒN PHẢI ĐÒI tính ở máy chủ
	# bằng đúng phép của màn Công nợ (tinh_con_doi), không phải cả tờ. Phiếu
	# đã lập trước đây giữ nguyên số của nó (không sửa dữ liệu cũ).
	con_doi = {r["name"]: flt(r["con_doi"]) for r in tinh_con_doi(doc_hd)[0]}
	for si in doc_hd:
		name = si["name"]
		if con_doi.get(name, 0) <= 0.5:
			frappe.throw("Hoá đơn %s đã thu đủ hoặc tiền đã về chờ ghi sổ, không còn số nào để đòi. "
				"Tải lại màn Công nợ rồi chọn lại." % name)
		# Chu no that nam o vgb_khach_no neu ke toan da gan lai sau khi ghi
		# so - cot do uu tien hon customer, giong ben ds_khach_no.
		dong.append(
			{
				"hoa_don": name,
				"khach": gpn.chu_no(si.get("customer"), si.get("vgb_khach_no")),
				"ngay": si.get("posting_date"),
				"nguon": si.get("custom_nguon") or "",
				"so_tien": con_doi[name],
			}
		)
	loi, _cac = gpn.kiem_khach(khach, [(d["hoa_don"], d["khach"]) for d in dong], nhieu_khach)
	if loi:
		frappe.throw(loi)
	doc = frappe.new_doc("Vagabond Cong No")
	doc.ma_phieu = _sinh_ma_cn()
	doc.khach = khach
	doc.ten_khach = frappe.db.get_value("Customer", khach, "customer_name") or khach
	doc.ngay_tao = nowdate()
	doc.han_qr = add_days(nowdate(), QR_SO_NGAY)
	doc.trang_thai = "Cho thu"
	doc.ghi_chu = (ghi_chu or "").strip()
	doc.nguoi_tao = nguoi_tao or frappe.session.user
	for d in dong:
		doc.append("dong", d)
	doc.insert(ignore_permissions=True)
	return doc


def tong_da_nhan(tong_phieu, da_thu, tien_cho):
	"""Tiền phiếu đòi nợ đã nhận, CỘNG DỒN. THUẦN.

	`da_thu` là số đã ghi nhận trên phiếu (mỗi lần khớp tay, mỗi lần SePay
	đều CỘNG thêm, không ghi đè). `tien_cho` là {giao dịch: tiền} của các
	giao dịch SePay mang mã phiếu mà CHƯA được ghi nhận (chưa nằm trong
	ma_gd), để màn hình thấy ngay tiền vừa về trước khi đối chiếu.

	Giữ `da_thu` và `ma_gd` làm nguồn, đúng như dữ liệu cũ đã ghi, nên phiếu
	khớp trước v571 vẫn đọc đúng mà không phải sửa dữ liệu quá khứ (Codex
	#437 vòng 10). Mỗi giao dịch chỉ tính một lần: đã nằm trong ma_gd (theo
	tên hay số tham chiếu) thì không còn trong `tien_cho`.
	"""
	tong = flt(da_thu) + sum(flt(v) for v in (tien_cho or {}).values())
	return max(0.0, min(flt(tong_phieu), tong))


def _gd_chua_ghi(ma_gd, cac_gd):
	"""{tên giao dịch: tiền} của các giao dịch CHƯA nằm trong ma_gd."""
	da = set(chiem_sao_ke.tach_gd(ma_gd))
	ten = [x for x in set(cac_gd or []) if x and x not in da]
	if not ten:
		return {}
	return {r.name: flt(r.deposit) - flt(r.withdrawal) for r in frappe.get_all("Bank Transaction",
		filters={"name": ["in", ten], "docstatus": ["<", 2]},
		fields=["name", "reference_number", "deposit", "withdrawal"], limit_page_length=0)
		if (r.reference_number or "") not in da}


def _da_nhan_phieu(doc, sepay):
	return tong_da_nhan(doc.tong_tien, doc.da_thu, _gd_chua_ghi(doc.get("ma_gd"), (sepay or {}).get("gd")))


def _hd_chua_co_phieu_thu(cac_si):
	"""Hoa don con mot phan no CHUA co phieu thu nao phu that.

	Phieu da ghi so da tru vao outstanding_amount; phieu nhap thi CHI tinh
	phieu da xac minh tien ve (thu_tien.gom_tien_da_ve), dung phep man Tien
	da ve dung. Codex #437 vong 9: tru ca nhap chua xac minh thi phieu cu
	treo lam hoa don trong nhu da xong, khop tay bi tu choi ma khach van o
	Dang no. Rieng buoc lap phieu thi van tru MOI nhap (chong phu trung).
	"""
	from vagabond import thu_tien as tt

	cac_si = [x for x in set(cac_si or []) if x]
	if not cac_si:
		return set()
	con, ngay = _no_so_cai(cac_si)
	if not con:
		return set()
	xm = tt.gom_tien_da_ve(tt.phieu_thu_nhap(cac_si=list(con)))
	return {k for k, v in con.items() if tt.con_chua_phu(v, tt.ve_vao_no(xm.get(k), ngay.get(k))) > 0.5}


def _no_so_cai(cac_si):
	"""Phần CÔNG NỢ còn trên sổ cái của từng hoá đơn đã ghi sổ: ({hoá đơn: tiền}, {hoá đơn: phiếu thu nháp phần trả
	ngay}). Tờ hết nợ không có mặt.

	v1292: tờ khách trả ngay một phần thì phần trả ngay (phiếu thu còn nháp, hay chưa từng lập được) không thuộc phiếu
	đòi nợ. Hỏi chính phép của màn Công nợ (tinh_con_doi), không đọc cả dư sổ cái. Tờ không có dòng thanh
	toán: dư sổ cái như trước."""
	from vagabond import thu_tien as tt

	rows = frappe.get_all("Sales Invoice", filters={"name": ["in", list(cac_si)], "docstatus": 1, "outstanding_amount": [">", 0.5]},
		fields=TRUONG_NO, limit_page_length=0)
	bang_dong = tt.bang_dong_cua([r.name for r in rows]) if rows else {}
	hon_hop = [r for r in rows if bang_dong.get(r.name)]
	if hon_hop:
		tinh_con_doi(hon_hop)  # gán con_no và nhap_tra_ngay
	con = {r.name: flt(r.con_no if bang_dong.get(r.name) else r.outstanding_amount) for r in rows}
	return {k: v for k, v in con.items() if v > 0.5}, {r.name: r.nhap_tra_ngay for r in hon_hop}


@frappe.whitelist()
def ds_phieu(trang_thai=None):
	"""Danh sach phieu doi no, kem tien SePay da ve."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	cty = _cong_ty_doc_cn()
	dk = {}
	if cty:
		dk["name"] = ["in", _phieu_trong_cong_ty(cty) or [""]]
	if trang_thai:
		dk["trang_thai"] = trang_thai
	ds = frappe.get_all(
		"Vagabond Cong No",
		filters=dk,
		fields=[
			"name", "ma_phieu", "khach", "ten_khach", "ngay_tao", "han_qr",
			"tong_tien", "da_thu", "trang_thai", "ghi_chu", "ma_gd",
		],
		order_by="creation desc",
		limit_page_length=200,
	)
	sepay, _bo_qua = _sepay_theo_ma_cn([r.ma_phieu for r in ds], cty) if cty else _sepay_theo_ma_cn([r.ma_phieu for r in ds])
	hom_nay = getdate(nowdate())
	# v571: phieu "Da thu du" ma hoa don van chua co phieu thu nao thi noi ra,
	# vi khach do van nam o tab Dang no.
	du = [r.name for r in ds if r.trang_thai == "Da thu du"]
	hd_phieu = {}
	if du:
		for x in frappe.get_all("Vagabond Cong No Dong", filters={"parent": ["in", du]},
				fields=["parent", "hoa_don"], limit_page_length=0):
			hd_phieu.setdefault(x.parent, []).append(x.hoa_don)
	thieu = _hd_chua_co_phieu_thu([h for v in hd_phieu.values() for h in v])
	# v575: phieu gom nhieu phap nhan thi noi ra tren danh sach.
	khach_dong = {}
	if ds:
		for x in frappe.get_all("Vagabond Cong No Dong", filters={"parent": ["in", [r.name for r in ds]]},
				fields=["parent", "khach"], limit_page_length=0):
			khach_dong.setdefault(x.parent, []).append(x.khach)
	for r in ds:
		g = sepay.get(str(r.ma_phieu or "").upper()) or {}
		r["sepay"] = flt(g.get("nhan"))
		r["da_nhan"] = tong_da_nhan(r.tong_tien, r.da_thu, _gd_chua_ghi(r.get("ma_gd"), g.get("gd")))
		r["con_thieu"] = max(0.0, flt(r.tong_tien) - r["da_nhan"])
		r["thieu_phieu_thu"] = len([h for h in hd_phieu.get(r.name, []) if h in thieu])
		r["het_han"] = bool(r.han_qr and getdate(r.han_qr) < hom_nay)
		r["so_hd"] = frappe.db.count("Vagabond Cong No Dong", {"parent": r.name})
		r["so_khach"] = len(set([k for k in khach_dong.get(r.name, []) if k and k != r.khach])) + 1
	if cty:
		for r in ds:
			r.pop("ma_gd", None)
			r["ghi_chu"] = ""
	return {"phieu": ds}


def _cac_khach_phieu(doc):
	"""v575: cac phap nhan trong phieu, kem ten, so hoa don, so tien."""
	from vagabond import gom_phap_nhan as gpn

	dong = [{"khach": d.get("khach"), "so_tien": d.so_tien} for d in doc.dong]
	ra = gpn.gom_theo_khach(dong, doc.khach)
	ten = {r.name: r.customer_name for r in frappe.get_all("Customer",
		filters={"name": ["in", [x["khach"] for x in ra]]}, fields=["name", "customer_name"], limit_page_length=0)}
	for x in ra:
		x["ten"] = ten.get(x["khach"]) or x["khach"]
	return ra


@frappe.whitelist()
def xem_phieu(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	cty = _cong_ty_doc_cn()
	if cty:
		_kiem_phieu_doc_cn(name, cty)
	return _doc_xem_phieu(name, chi_doc=bool(cty), cong_ty=cty)


def _doc_xem_phieu(name, chi_doc=False, cong_ty=None):
	"""Chi tiet mot phieu doi no kem duong dan ma QR."""
	from vagabond import gom_phap_nhan as gpn

	if not chi_doc:
		_kiem_quyen_cong_no()
	doc = frappe.get_doc("Vagabond Cong No", name)
	sepay = _sepay_cn(doc.ma_phieu, cong_ty) if cong_ty else _sepay_cn(doc.ma_phieu)
	nhan = flt(sepay.get("nhan"))
	return {
		"name": doc.name,
		"ma_phieu": doc.ma_phieu,
		"khach": doc.khach,
		"ten_khach": doc.ten_khach,
		"ngay_tao": str(doc.ngay_tao or ""),
		"han_qr": str(doc.han_qr or ""),
		"het_han": bool(doc.han_qr and getdate(doc.han_qr) < getdate(nowdate())),
		"tong_tien": flt(doc.tong_tien),
		"da_thu": flt(doc.da_thu),
		"sepay": nhan,
		"da_nhan": _da_nhan_phieu(doc, sepay),
		"con_thieu": max(0.0, flt(doc.tong_tien) - _da_nhan_phieu(doc, sepay)),
		"thieu_phieu_thu": len(_hd_chua_co_phieu_thu([d.hoa_don for d in doc.dong]))
		if doc.trang_thai == "Da thu du" else 0,
		"trang_thai": doc.trang_thai,
		"ghi_chu": "" if chi_doc else (doc.ghi_chu or ""),
		# v577: hộp Khớp tay chỉ mời lối "không gắn giao dịch" khi là kế toán;
		# Huỷ phiếu "đã thu đủ" bị kẹt hỏi máy chủ huỷ được không.
		"ke_toan": 1 if _la_ke_toan() else 0,
		"bo_sao_ke_duoc": int(bool(doc.get('vgb_bo_sao_ke')) and _la_ke_toan()),
		"huy_duoc": 0 if chi_doc else 1 if doc.trang_thai != "Da thu du" or huy_duoc_phieu_da_thu(
			doc.get("ma_gd"), _phieu_thu_cua_phieu(doc.name, 1), _gd_da_dung(doc.get("ma_gd")))[0] else 0,
		"so_nhap_hong": len(_phieu_thu_cua_phieu(doc.name, 0, cong_ty)) if cong_ty else len(_phieu_thu_cua_phieu(doc.name, 0)),
		# Codex #444 F1: tiền đã về đủ mà sổ cái còn nợ (phiếu thu nháp chờ
		# kế toán ghi sổ) thì màn KHÔNG được báo "công nợ đã sạch".
		# Codex #444 vòng 3: chỉ đếm hoá đơn CÓ phiếu thu nháp đã xác minh
		# (đang ở tab Tiền đã về); hoá đơn chưa có phiếu thu là thieu_phieu_thu.
		"cho_ghi_so": len(set(_hd_con_no_so_cai(doc)) - set(_hd_chua_co_phieu_thu([d.hoa_don for d in doc.dong])))
		if doc.trang_thai == "Da thu du" else 0,
		# Phieu doi no dung tai khoan ao rieng cua khach si neu da khai: khach
		# si hay chuyen theo noi dung cua ho chu khong theo noi dung minh dat
		# (ca OSHIMA 11/08/2026), nen tach bang TAI KHOAN moi chac.
		"qr": {} if chi_doc else tai_khoan.tk_phieu_no(),
		# v633: link trang trả thẻ OnePay (cùng link in trên phiếu), rỗng khi chưa bật.
		"link_the": "" if chi_doc else _link_the(doc.ma_phieu),
		"cac_khach": _cac_khach_phieu(doc),
		"dong": [
			{
				"hoa_don": d.hoa_don,
				"khach": gpn.khach_dong(d.get("khach"), doc.khach),
				"ngay": str(d.ngay or ""),
				"nguon": d.nguon or "",
				"so_gtgt": _so_hd_gtgt(d.hoa_don),
				"so_tien": flt(d.so_tien),
			}
			for d in doc.dong
		],
	}


# ------------------------------------------------- v630 trang Bánh sỉ (khách)
#
# Trang /banh-si chạy với phiên Guest: khách sỉ đăng nhập OTP chỉ có cookie
# riêng. Hai hàm dưới đây KHÔNG có cổng quyền nhân viên (bài học Codex #517
# vòng 8) và KHÔNG whitelist: chỉ banh_si gọi, với đúng mã khách của phiên đã
# xác thực. Phép tính nợ là CHUNG với màn Công nợ (bang_khach_no), QR là
# CHUNG với phiếu đòi nợ (tk_phieu_no, mã DNTT, SePay tự khớp như hiện nay).


def _phieu_mo_cua(khach, khoa=False):
	"""MỌI phiếu đòi nợ còn mở của một khách. `khoa`: đọc hiện tại có khoá.

	Codex #531 vòng 5: không cắt số phiếu. Đây là NGUỒN tính tổng công nợ và
	danh sách QR; tờ trong phiếu đã bị loại khỏi phần chưa gom (_hd_da_gom),
	nên phiếu bị cắt là tiền biến mất (21 phiếu 100.000 thành 2.000.000).
	Muốn gọn màn thì cắt ở phần hiển thị, không cắt ở đây."""
	ds = frappe.db.sql(
		"""select name from `tabVagabond Cong No` where khach=%s and trang_thai in %s
		order by creation asc""" + (" for update" if khoa else ""),
		(khach, tuple(TRANG_THAI_CON_NO)), as_dict=True)
	return [r["name"] for r in ds]


def no_cua_khach(khach, khoa=False):
	"""Công nợ của MỘT khách: tờ chưa gom phiếu và phiếu đòi nợ còn mở, kèm
	hạn từng tờ. CHỈ ĐỌC, không cổng quyền nhân viên (xem đầu mục).

	khoa=True (Codex #531 vòng 5): dùng sau khoá hàng khách. Danh sách phiếu,
	nội dung phiếu và các dòng phiếu đọc HIỆN TẠI (for update); tờ đã nằm
	trong phiếu đọc hiện tại thì bỏ khỏi phần chưa gom. Đọc thường lúc đó là
	ảnh chụp từ trước lúc chờ khoá: không thấy phiếu lượt bấm trước vừa lập,
	phản hồi báo thành công mà không có QR nào. Hoá đơn (số còn đòi, hạn)
	vẫn đọc thường: lượt bấm QR không ghi gì vào hoá đơn."""
	kq = bang_khach_no(khach=khach)
	o = next((x for x in kq.get("khach") or [] if x.get("khach") == khach), None) or {}
	hd = [{"name": h["name"], "ngay": h["ngay"], "tien": flt(h["tien"])} for h in o.get("hd") or []]
	phieu = []
	gom = set()
	for ten in _phieu_mo_cua(khach, khoa):
		doc = frappe.get_doc("Vagabond Cong No", ten, for_update=True) if khoa else frappe.get_doc("Vagabond Cong No", ten)
		gom.update(d.hoa_don for d in doc.dong)
		da = _da_nhan_phieu(doc, _sepay_cn(doc.ma_phieu))
		con = max(0.0, flt(doc.tong_tien) - da)
		if con <= 0.5:
			continue
		phieu.append({"ma_phieu": doc.ma_phieu, "con_thieu": con, "tong_tien": flt(doc.tong_tien), "da_nhan": da,
			"han_qr": str(doc.han_qr or ""), "hoa_don": [d.hoa_don for d in doc.dong]})
	if khoa:
		hd = [h for h in hd if h["name"] not in gom]
	ten_hd = [h["name"] for h in hd] + [x for p in phieu for x in p["hoa_don"]]
	han = {}
	if ten_hd:
		han = {r.name: str(r.due_date or "") for r in frappe.get_all("Sales Invoice",
			filters={"name": ["in", ten_hd]}, fields=["name", "due_date"], limit_page_length=0)}
	return {"hd": hd, "phieu": phieu, "han": han}


def qr_no_cua_khach(khach):
	"""Khách sỉ bấm "Thanh toán qua QR": tờ công nợ chưa nằm trong phiếu nào
	thì gom thành MỘT phiếu đòi nợ (như Sales bấm ở màn Công nợ), rồi trả QR
	của mọi phiếu còn mở. Khoá hàng khách trước, đọc hiện tại các tờ đã gom,
	nên hai lần bấm cùng lúc không lập hai phiếu cho cùng tờ. Không commit."""
	from vagabond.qr_chuyen_khoan import anh_qr

	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	da_gom = set()
	mo = _phieu_mo_cua(khach, khoa=True)
	if mo:
		da_gom = {r[0] for r in frappe.db.sql(
			"select hoa_don from `tabVagabond Cong No Dong` where parent in %s for update", (tuple(mo),))}
	# Sau khoá: dựng phản hồi bằng đọc hiện tại xuyên suốt (Codex #531 vòng 5).
	n = no_cua_khach(khach, khoa=True)
	chua = [h["name"] for h in n["hd"] if h["name"] not in da_gom]
	if chua:
		# v1292: gồm cả tờ trả hỗn hợp có dòng công nợ, cùng luật lap_phieu_doi_no;
		# phiếu và QR chỉ đòi phần còn nợ.
		lap_phieu_doi_no(khach, chua, "Khách sỉ tự lập trên trang Bánh sỉ để thanh toán qua QR.", 0, "Guest")
		n = no_cua_khach(khach, khoa=True)
	tk = tai_khoan.tk_phieu_no()
	for p in n["phieu"]:
		p["qr"] = {"ngan_hang": tk.get("bank") or "", "stk": tk.get("stk") or "", "ten_tk": tk.get("ten") or "",
			"so_tien": round(p["con_thieu"]), "noi_dung": p["ma_phieu"], "anh": anh_qr(tk, round(p["con_thieu"]), p["ma_phieu"])}
	return n


def _la_ke_toan():
	from vagabond import thu_tien as tt

	return tt.la_ke_toan()


def ghi_thu_cho_phieu(doc, pt="Chuyển khoản", ghi_chu="", so_tien=None, khoa="", dinh=None, chat=False, rong_duoc=False):
	"""Sinh chung tu thu tien cho cac hoa don trong mot phieu doi no.

	VI SAO PHAI CO (anh Viet 04/09/2026)
	--------------------------------------------------------------------
	Truoc ban nay phieu doi no chuyen sang "Da thu du" ma khong sinh chung
	tu nao. Ba hau qua, do duoc tren du lieu that:

	  * Hoa don roi khoi phep loai "dang nam trong phieu cho thu" (phep do
	    chi tinh phieu "Cho thu" va "Thu thieu"), nen QUAY LAI danh sach
	    khach dang no. Dung ca Ms.Amber ngay 04/09.
	  * So cai van ghi khach no. Phieu DNTT-26-09-00001 ghi da thu du
	    21.000.000 ma hoa don HDB-26-08-02800 van du no 21.000.000.
	  * Tien vao ngan hang khong duoc ghi doi ung o dau ca.

	Phan bo theo thu tu hoa don cu truoc: khoan cu la khoan de mat nhat,
	tra duoc dong nao thi tra dong cu nhat truoc.

	Loi o day KHONG duoc lam rot viec danh dau phieu: tien da ve that roi,
	khong the vi mot chung tu chua sinh duoc ma bat ke toan lam lai tu dau.
	Ghi nhat ky va noi ro tren phieu de co nguoi di sinh lai.

	v577: `chat=True` (ke toan khop tay khong giao dich) thi NGUOC LAI: mot
	phieu thu hong la nem ngay, nguoi goi khong danh dau phieu, ca luot lui
	lai. Khong gi lap duoc cung nem. Lieu "khong lam rot" o tren da de lai 17
	phieu thu nhap hong va mot phieu "Da thu du" ma khach van no (ca Loan Anh
	05/10/2026, DNTT-26-10-00004). `dinh(phieu)` dinh UNC truoc khi ghi so.
	"""
	from vagabond import thu_tien as tt

	# v571 (Codex #437 vong 10): chi lap cho PHAN MOI nhan (so_tien), khoa
	# chong trung rieng cho lan nhan do. Truoc day lap theo TOAN BO da_thu
	# va dung chung mot khoa, nen lan tra gop sau bi bo qua.
	con = flt(so_tien) if so_tien is not None else flt(doc.da_thu)
	if con <= 0:
		if chat:
			frappe.throw("Số tiền khớp phải lớn hơn 0.")
		return []
	ds = frappe.get_all(
		"Vagabond Cong No Dong",
		filters={"parent": doc.name},
		fields=["hoa_don"], order_by="idx asc", limit_page_length=0,
	)
	ten = [r["hoa_don"] for r in ds if r.get("hoa_don")]
	if not ten:
		return []
	hd = frappe.get_all(
		"Sales Invoice",
		filters={"name": ["in", ten], "docstatus": 1, "outstanding_amount": [">", 0]},
		fields=TRUONG_NO,
		order_by="posting_date asc", limit_page_length=0,
	)
	ra = []
	# Phan phieu thu NHAP da phu thi khong chia vao lan nua (tra gop).
	con_hd = con_lap_phieu(hd, tt.phan_bo_nhap_theo_hd([h["name"] for h in hd]))
	for h in hd:
		if con <= 0:
			break
		phan = min(con_hd[h["name"]], con)
		if phan <= 0:
			continue
		if chat:
			try:
				ra += tt.ghi_thu_tien(
					h["name"], [{"pt": pt, "so_tien": phan}],
					nguon="phieu:%s%s" % (doc.name, (":" + khoa) if khoa else ""),
					ghi_chu=("Theo phiếu đòi nợ %s. %s" % (doc.ma_phieu or doc.name, ghi_chu)).strip(),
					dinh=dinh,
				)
			except Exception as e:
				frappe.log_error(frappe.get_traceback(), "cong_no: khop tay khong giao dich")
				frappe.throw("Chưa lập được phiếu thu cho hoá đơn %s: %s. Phiếu %s chưa bị đổi gì."
					% (h["name"], frappe.utils.strip_html(str(e) or type(e).__name__)[:300],
						doc.ma_phieu or doc.name))
			con -= phan
			continue
		try:
			ra += tt.ghi_thu_tien(
				h["name"], [{"pt": pt, "so_tien": phan}],
				nguon="phieu:%s%s" % (doc.name, (":" + khoa) if khoa else ""),
				ghi_chu=("Theo phiếu đòi nợ %s. %s" % (doc.ma_phieu or doc.name, ghi_chu)).strip(),
			)
		except Exception as e:
			frappe.log_error(frappe.get_traceback(), "cong_no: sinh chung tu thu tien")
			# v571: giu lai ly do de nguoi bam biet, khong bao "da sach" suong.
			doc.flags.loi_thu = (doc.flags.loi_thu or []) + [
				"%s: %s" % (h["name"], frappe.utils.strip_html(str(e) or type(e).__name__)[:200])]
			continue
		con -= phan
	# v633 (Codex #534 vòng 2): tiền thẻ OnePay đã về thật thì "không còn hoá
	# đơn nào để lập" không phải lỗi: người gọi ghi 0 đ và báo tiền dư. Lỗi lập
	# chứng từ thật vẫn ném ở vòng lặp trên.
	if chat and not ra and not rong_duoc:
		frappe.throw("Các hoá đơn trong phiếu %s không còn phần nợ nào chưa có phiếu thu, "
			"nên không lập phiếu thu nào. Phiếu chưa bị đổi gì." % (doc.ma_phieu or doc.name))
	return ra


@frappe.whitelist()
def kiem_sepay(name):
	"""Doi chieu voi SePay va tu clear cong no khi tien da ve du."""
	_kiem_quyen_cong_no()
	doc = frappe.get_doc("Vagabond Cong No", name)
	truoc = doc.trang_thai
	sepay = _sepay_cn(doc.ma_phieu)
	from vagabond.bo_sao_ke_thu import tu_dong
	ra=tu_dong(doc,sepay.get('gd') or [])
	kq=_doc_xem_phieu(name)
	kq['loi_lap']=ra.get('loi') or []
	return kq


@frappe.whitelist()
def huy_phieu(name, ly_do=""):
	"""Huy phieu de nhung hoa don trong do quay lai danh sach cho gom."""
	_kiem_quyen_cong_no()
	doc = frappe.get_doc("Vagabond Cong No", name, for_update=True)
	if doc.trang_thai == "Huy":
		return {"ok": 1, "da_go_nhap": []}
	if doc.trang_thai == "Da thu du":
		# v577 (ca Ms.Dung DNTT-26-10-00004): phiếu bị đánh dấu "đã thu đủ" bởi
		# lần khớp tay hỏng (không gạch giao dịch, không lập được phiếu thu
		# nào) thì vẫn huỷ được, để gom lại cho đúng.
		duoc, vi_sao = huy_duoc_phieu_da_thu(doc.get("ma_gd"), _phieu_thu_cua_phieu(doc.name, 1),
			_gd_da_dung(doc.get("ma_gd")))
		if not duoc:
			frappe.throw(vi_sao)
	nhap = _phieu_thu_cua_phieu(doc.name, 0)
	from vagabond import thu_tien as tt

	# Codex #444 vòng 2 (AGENTS QT-20): KHÔNG xoá. Gỡ nháp hỏng khỏi hoá đơn,
	# đổi khoá sang "GO:" để không còn khớp mẫu phiếu này, ghi vết trên chính
	# phiếu thu. Phiếu thu nháp ở lại để tra lần khớp hỏng.
	with tt.nang_quyen_lap_phieu():
		for ten in nhap:
			_go_nhap_hong(ten, doc.ma_phieu or doc.name)
	doc.trang_thai = "Huy"
	doc.ghi_chu = ((doc.ghi_chu or "") + "\nHuỷ: " + (ly_do or "")).strip()
	doc.save(ignore_permissions=True)
	nha = chiem_sao_ke.tach_gd(doc.get("ma_gd"))
	if nha:
		# Codex #444 vòng 5: phiếu huỷ không còn giữ giao dịch; ma_gd ở lại để tra.
		doc.add_comment("Comment", "Huỷ phiếu, nhả giao dịch %s: giao dịch về lại danh sách chưa nối để khớp "
			"cho phiếu gom lại. Mã giao dịch vẫn ghi trên phiếu này để tra." % ", ".join(nha))
	if nhap:
		doc.add_comment("Comment", "Huỷ phiếu, gỡ %d phiếu thu nháp hỏng của các lần khớp trước khỏi hoá đơn "
			"(giữ lại để tra, không ghi sổ): %s" % (len(nhap), ", ".join(nhap)))
	frappe.db.commit()
	return {"ok": 1, "da_go_nhap": nhap}


def ghi_chu_go_nhap(ma_phieu, hd):
	"""Dòng ghi vết khi gỡ phiếu thu nháp hỏng khỏi hoá đơn. THUẦN.

	hd: list (hoá đơn, số phân bổ) trước khi gỡ.
	"""
	ds = ", ".join("%s %s đ" % (t, _tien_vn(v)) for t, v in hd) or "không có"
	return ("Gỡ khỏi hoá đơn (%s) khi huỷ phiếu đòi nợ %s: phiếu thu nháp hỏng của lần khớp tay trước, "
		"thiếu uỷ nhiệm chi nên không ghi sổ được. Không ghi sổ phiếu này." % (ds, ma_phieu))


def _go_nhap_hong(ten_pe, ma_phieu):
	"""Gỡ một phiếu thu NHÁP hỏng khỏi hoá đơn, giữ phiếu và ghi vết (QT-20).

	Khoá GO:THU: kèm hook thu_tien.chan_nhap_da_go: phiếu đã gỡ không ghi sổ
	được trên Desk, không đổi khoá về như cũ được (Codex #444 vòng 3).
	"""
	from vagabond import thu_tien as tt
	pe = frappe.get_doc("Payment Entry", ten_pe, for_update=True)
	if int(pe.docstatus or 0) != 0:
		return False
	hd = [(r.reference_name, flt(r.allocated_amount)) for r in (pe.references or [])]
	pe.set("references", [])
	# Khoá máy lập luôn bắt đầu THU: (mẫu tìm ở _phieu_thu_cua_phieu), thêm
	# "GO:" thành đúng tiền tố tt.TIEN_TO_DA_GO.
	pe.reference_no = ("GO:" + (pe.reference_no or ""))[:140]
	pe.remarks = (((pe.remarks or "") + "\n" + ghi_chu_go_nhap(ma_phieu, hd)).strip())[:1000]
	pe.flags.ignore_permissions = True
	pe.flags[tt.CO_MAY_GO_NHAP] = True
	pe.save(ignore_permissions=True)
	return True


def huy_duoc_phieu_da_thu(ma_gd, phieu_thu_da_ghi, gd_da_dung=None):
	"""Phiếu "Đã thu đủ" có huỷ được không. THUẦN. Trả (được, lý do).

	Chỉ huỷ được khi tiền chưa từng gắn vào sổ: không có phiếu thu nào của
	phiếu này đã ghi sổ, và giao dịch ngân hàng đã gạch (ma_gd) chưa lập ra
	phiếu thu nào.

	Codex #444 vòng 5: SePay gạch giao dịch LỚN hơn phiếu (khách trả gộp)
	thì lập phiếu thu hỏng, phiếu vẫn "Đã thu đủ". Trước đây cứ có ma_gd là
	cấm huỷ, khớp lại thì hỏng y như cũ: kẹt vĩnh viễn. Nay giao dịch chưa
	có phiếu thu nào (gd_da_dung rỗng) thì huỷ được; phiếu đã huỷ không còn
	giữ giao dịch (luồng cong_no lọc trạng thái Huy), ma_gd ở lại để tra.
	gd_da_dung=None là chưa biết: giữ luật cũ, không huỷ.
	"""
	if str(ma_gd or "").strip() and (gd_da_dung is None or gd_da_dung):
		return (False, "Phiếu đã gạch giao dịch ngân hàng%s nên không huỷ được. Phiếu thu nháp của giao dịch "
			"nằm ở tab Tiền đã về; sai thì báo kế toán."
			% ((" " + ", ".join(gd_da_dung) + " và giao dịch đã có phiếu thu") if gd_da_dung else ""))
	if phieu_thu_da_ghi:
		return (False, "Phiếu đã có phiếu thu ghi sổ (%s) nên không huỷ được. Báo kế toán."
			% ", ".join(phieu_thu_da_ghi))
	return (True, "")


def _gd_da_dung(ma_gd):
	"""Giao dịch đã gạch cho phiếu (ma_gd) mà ĐÃ có phiếu thu hay đã nối chứng từ.

	Codex #444 vòng 5. Một giao dịch tính là đã dùng khi: Bank Transaction
	đã phân bổ, hoặc có Payment Entry nhận tiền (nháp hay đã ghi) mang đúng
	số tham chiếu (phiếu thu nháp đã gỡ mang khoá GO: nên không tính). Mã
	trong ma_gd không tìm ra giao dịch nào thì coi như đã dùng, cho chắc.
	"""
	ds = chiem_sao_ke.tach_gd(ma_gd)
	if not ds:
		return []
	gd = frappe.get_all("Bank Transaction", filters={"name": ["in", ds]},
		fields=["name", "reference_number", "allocated_amount"], limit_page_length=0)
	thay = {r.name for r in gd} | {(r.reference_number or "") for r in gd}
	ra = [m for m in ds if m not in thay]
	for r in gd:
		ref = (r.reference_number or "").strip()
		if flt(r.allocated_amount) > 0.5 or (ref and frappe.get_all("Payment Entry", filters={
				"docstatus": ["<", 2], "payment_type": "Receive", "reference_no": ref},
				pluck="name", limit_page_length=1)):
			ra.append(r.name)
	return sorted(set(ra))


def _phieu_thu_cua_phieu(ten_phieu, docstatus, cong_ty=None):
	"""Phiếu thu do lối ghi_thu_cho_phieu của phiếu đòi nợ này lập.

	docstatus 0: phiếu NHÁP hỏng. Trước v577 lối đó lập nháp rồi ghi sổ hỏng
	(thiếu UNC) mà không lùi, nên nháp ở lại, giữ phần nợ hoá đơn, chặn mọi
	lần khớp sau. docstatus 1: phiếu đã vào sổ, có thì không huỷ phiếu được.

	Nhận diện bằng khoá chống trùng thu_tien.khoa_chong_trung:
	THU:<hoá đơn>:phieu:<tên>:<khoá lần> hoặc THU:<hoá đơn>:phieu:<tên>|<phương thức>.
	Phiếu thu theo giao dịch ngân hàng mang số giao dịch, không khớp mẫu này.
	"""
	ra = []
	for mau in ("THU:%%:phieu:%s:%%" % ten_phieu, "THU:%%:phieu:%s|%%" % ten_phieu):
		for t in frappe.get_all("Payment Entry", filters={"docstatus": docstatus, "payment_type": "Receive",
				"reference_no": ["like", mau], **({"company": cong_ty} if cong_ty else {})}, pluck="name", limit_page_length=0):
			if t not in ra:
				ra.append(t)
	return ra


@frappe.whitelist()
def tim_khach(tu_khoa=""):
	"""Bang tim khach hang cho o chon khach: tim theo ma, ten, ma so thue,
	so dien thoai tren ho so VA so dien thoai o danh ba lien he.

	Anh Viet 11/08/2026: go "Ravie" hay go so dien thoai deu phai xo ra
	danh sach. Truoc day chi tim theo ma va ten nen go so dien thoai khong
	bao gio ra.
	"""
	_kiem_quyen_ban()
	q = (tu_khoa or "").strip()
	truong = ["name", "customer_name", "tax_id", "customer_group", "mobile_no"]
	if not q:
		ds = frappe.get_all(
			"Customer",
			filters={"disabled": 0},
			fields=truong,
			order_by="customer_name asc",
			limit_page_length=60,
		)
		return {"khach": ds}

	from vagabond import tim_kiem

	ds = frappe.get_all(
		"Customer",
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		filters=tim_kiem.them_loc({"disabled": 0}, "Customer", q,
			["name", "customer_name", "tax_id", "mobile_no"]),
		fields=truong,
		order_by="customer_name asc",
		limit_page_length=40,
	)
	da_co = {r.name for r in ds}

	# Tim theo so dien thoai o danh ba lien he: khach si thuong luu so o
	# nguoi lien he chu khong o ho so cong ty.
	so = re.sub(r"\D", "", q)
	if len(so) >= 6:
		try:
			ten_lh = frappe.get_all(
				"Contact Phone",
				filters={"phone": ["like", "%" + so + "%"]},
				fields=["parent"],
				limit_page_length=60,
			)
			cha = [r.parent for r in ten_lh]
			if cha:
				lk = frappe.get_all(
					"Dynamic Link",
					filters={
						"parent": ["in", cha],
						"link_doctype": "Customer",
						"parenttype": "Contact",
					},
					fields=["link_name"],
					limit_page_length=60,
				)
				them = [r.link_name for r in lk if r.link_name and r.link_name not in da_co]
				if them:
					ds += frappe.get_all(
						"Customer",
						filters={"name": ["in", them], "disabled": 0},
						fields=truong,
						limit_page_length=20,
					)
		except Exception:
			pass
	return {"khach": ds}


@frappe.whitelist()
def thong_tin_xhd(khach=None):
	"""Thong tin xuat hoa don da luu cua mot khach, de man tinh tien dien
	san khoi go lai (anh Viet 11/08/2026)."""
	_kiem_quyen_ban()
	khach = (khach or "").strip()
	if not khach:
		return {}
	c = frappe.db.get_value(
		"Customer",
		khach,
		["customer_name", "tax_id", "customer_primary_address", "customer_primary_contact"],
		as_dict=True,
	) or {}
	dia_chi, email = "", ""
	if c.get("customer_primary_address"):
		a = frappe.db.get_value(
			"Address",
			c["customer_primary_address"],
			["address_line1", "address_line2", "city", "state"],
			as_dict=True,
		) or {}
		dia_chi = ", ".join(
			[x for x in [a.get("address_line1"), a.get("address_line2"), a.get("city"), a.get("state")] if x]
		)
	if c.get("customer_primary_contact"):
		email = frappe.db.get_value("Contact", c["customer_primary_contact"], "email_id") or ""
	if not email:
		# Nhieu khach si khong gan contact chinh - lay dai dien mot email.
		ds = frappe.get_all(
			"Dynamic Link",
			filters={"link_doctype": "Customer", "link_name": khach, "parenttype": "Contact"},
			fields=["parent"],
			limit_page_length=5,
		)
		for d in ds:
			e = frappe.db.get_value("Contact", d.parent, "email_id")
			if e:
				email = e
				break
	return {
		"ten": c.get("customer_name") or "",
		"mst": c.get("tax_id") or "",
		"dia_chi": dia_chi,
		"email": email,
	}


# ------------------------------------------------------- Xuat phieu ra PDF


def _so_hd_gtgt(hoa_don):
	"""So hoa don GTGT tren to hoa don dien tu, dang 'C26MVO 32536'.

	Anh Viet 14/08/2026 khoanh do them cot nay: ke toan ben khach si can so
	hoa don DO de hach toan, con so noi bo HDB-2026-xxxxx chi de minh tra.
	"""
	if not hoa_don:
		return ""
	d = frappe.db.get_value(
		"Sales Invoice", hoa_don,
		["custom_hddt_ky_hieu", "custom_hddt_so"], as_dict=True,
	)
	if not d:
		return ""
	kh = (d.get("custom_hddt_ky_hieu") or "").strip()
	so = str(d.get("custom_hddt_so") or "").strip()
	if kh and so:
		return "%s %s" % (kh, so)
	return so or kh or ""


# Ten day du ngan hang de in tren to gui khach. Anh Viet 14/08/2026: viet
# "MB" khong thoi thi ke toan ben khach khong biet la ngan hang nao.
TEN_NGAN_HANG_DAY_DU = {
	"MB": "MB (Ngân hàng TMCP Quân đội)",
	"VCB": "Vietcombank (Ngân hàng TMCP Ngoại thương Việt Nam)",
	"ICB": "VietinBank (Ngân hàng TMCP Công thương Việt Nam)",
	"BIDV": "BIDV (Ngân hàng TMCP Đầu tư và Phát triển Việt Nam)",
	"TCB": "Techcombank (Ngân hàng TMCP Kỹ thương Việt Nam)",
	"ACB": "ACB (Ngân hàng TMCP Á Châu)",
	"VPB": "VPBank (Ngân hàng TMCP Việt Nam Thịnh Vượng)",
	"OCB": "OCB (Ngân hàng TMCP Phương Đông)",
	"VBA": "Agribank (Ngân hàng NN và PTNT Việt Nam)",
}


def _qr_data_uri(qr, so_tien, noi_dung):
	"""Dựng ảnh tại máy chủ. v630: chỉ còn là tên cũ của phép dùng chung
	`qr_chuyen_khoan.anh_qr` (giữ tên cho bench qr_474 và các chỗ gọi cũ)."""
	from vagabond.qr_chuyen_khoan import anh_qr
	return anh_qr(qr, so_tien, noi_dung)


def _ngay_vn(v):
	if not v:
		return ""
	d = getdate(v)
	return "%02d/%02d/%d" % (d.day, d.month, d.year)


def _tien_vn(v):
	return "{:,.0f}".format(flt(v)).replace(",", ".")


def _chu_so_tien(so):
	"""Doc so tien bang chu. Ke toan khach si hay doi dong nay tren to trinh."""
	so = int(round(flt(so)))
	if so == 0:
		return "Không đồng"
	don_vi = ["", "nghìn", "triệu", "tỷ", "nghìn tỷ"]
	so_chu = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]

	def doc_ba(n, day_du):
		tram, chuc, dv = n // 100, (n // 10) % 10, n % 10
		ra = []
		if tram or day_du:
			ra.append(so_chu[tram] + " trăm")
		if chuc == 0 and dv and (tram or day_du):
			ra.append("lẻ")
		elif chuc == 1:
			ra.append("mười")
		elif chuc > 1:
			ra.append(so_chu[chuc] + " mươi")
		if dv:
			if chuc > 1 and dv == 1:
				ra.append("mốt")
			elif chuc >= 1 and dv == 5:
				ra.append("lăm")
			else:
				ra.append(so_chu[dv])
		return " ".join(x for x in ra if x)

	cum = []
	n = so
	while n > 0:
		cum.append(n % 1000)
		n //= 1000
	phan = []
	for i in range(len(cum) - 1, -1, -1):
		if cum[i] == 0:
			continue
		phan.append(doc_ba(cum[i], i != len(cum) - 1) + (" " + don_vi[i] if don_vi[i] else ""))
	ra = " ".join(phan).strip()
	return (ra[0].upper() + ra[1:] + " đồng") if ra else "Không đồng"


def _phieu_html(name):
	"""To phieu yeu cau thanh toan gui khach, dung khuon ban in Don mua hang.

	Anh Viet 14/08/2026: *"Thêm nút Xuất phiếu sẽ xuất ra phiếu pdf để gửi
	cho bên khách với đầy đủ thông tin mà em thấy là hợp lý nhất, biên soạn
	theo branding của mẫu phiếu PO cho đẹp"*.

	To nay khac han giay de nghi thanh toan ben ho_so_tt: cai kia gui NOI BO
	de xin duyet chi, cai nay gui RA NGOAI cho khach si. Nen o day khong co
	o ky duyet hai cap, ma co khoi thong tin chuyen khoan that to va dong
	so tien bang chu - hai thu ke toan ben khach can de trinh len sep ho.
	"""
	d = _doc_xem_phieu(name)
	qr = d.get("qr") or {}
	esc = frappe.utils.escape_html

	# Xâu phông lấy từ một nơi duy nhất, xem vagabond/phong_chu.py.
	from vagabond.mau_chuan import PHONG
	VIEN = "1px solid #c9c4bd"
	o_th = (
		'style="border:%s;padding:6px 7px;background:#f3f0ec;font-size:10.5px;'
		'font-weight:bold;text-align:center"' % VIEN
	)

	def _td(noi, canh="left", dam=False, khong_ngat=False):
		return (
			'<td style="border:%s;padding:5px 7px;font-size:10.5px;text-align:%s;%s%s">%s</td>'
			% (VIEN, canh, "font-weight:bold;" if dam else "",
			   "white-space:nowrap;" if khong_ngat else "", noi)
		)

	# v575: phieu gom nhieu phap nhan thi moi dong ghi kem ten khach cua
	# chinh hoa don do, de ke toan ben khach biet bill nao cua ai.
	cac_khach = d.get("cac_khach") or []
	ten_khach_dong = {x["khach"]: x["ten"] for x in cac_khach}
	nhieu = len(cac_khach) > 1
	hang = []
	for i, x in enumerate(d.get("dong") or [], 1):
		o_hd = esc(x.get("hoa_don") or "-")
		if nhieu:
			o_hd += '<div style="font-size:9.5px;color:#555;white-space:normal">%s</div>' % esc(
				ten_khach_dong.get(x.get("khach")) or x.get("khach") or "")
		hang.append(
			"<tr>"
			+ _td(str(i), "center")
			+ _td(_ngay_vn(x.get("ngay")) or "-", "center", khong_ngat=True)
			+ _td(o_hd, khong_ngat=True)
			+ _td(esc(x.get("so_gtgt") or "-"), "center", khong_ngat=True)
			+ _td(_tien_vn(x.get("so_tien")), "right", dam=True, khong_ngat=True)
			+ "</tr>"
		)
	if not hang:
		hang.append(
			'<tr><td colspan="5" style="border:%s;padding:10px;text-align:center;'
			'font-size:10.5px;color:#777">Phiếu chưa có hoá đơn nào.</td></tr>' % VIEN
		)

	tong = flt(d.get("tong_tien"))
	da_thu = flt(d.get("sepay"))
	con_thieu = max(0.0, tong - da_thu)

	cuoi = (
		'<tr><td colspan="4" style="border:%s;padding:6px 7px;font-size:11px;'
		'text-align:right;font-weight:bold">TỔNG CỘNG</td>'
		'<td style="border:%s;padding:6px 7px;font-size:12px;text-align:right;'
		'white-space:nowrap;font-weight:bold">%s</td></tr>' % (VIEN, VIEN, _tien_vn(tong))
	)
	if da_thu > 0:
		cuoi += (
			'<tr><td colspan="4" style="border:%s;padding:6px 7px;font-size:11px;'
			'text-align:right">Đã nhận</td>'
			'<td style="border:%s;padding:6px 7px;font-size:11px;text-align:right;'
			'white-space:nowrap">%s</td></tr>'
			'<tr><td colspan="4" style="border:%s;padding:6px 7px;font-size:11px;'
			'text-align:right;font-weight:bold">CÒN PHẢI THANH TOÁN</td>'
			'<td style="border:%s;padding:6px 7px;font-size:12px;text-align:right;'
			'white-space:nowrap;font-weight:bold">%s</td></tr>'
			% (VIEN, VIEN, _tien_vn(da_thu), VIEN, VIEN, _tien_vn(con_thieu))
		)

	def _o_tt(nhan, gt, to=False):
		return (
			'<tr><td style="border:none;padding:3px 0;font-size:11px;color:#555;'
			'width:38%%;vertical-align:top">%s</td>'
			'<td style="border:none;padding:3px 0;font-size:%s;font-weight:bold;'
			'vertical-align:top">%s</td></tr>'
			% (nhan, "14px" if to else "11.5px", gt)
		)

	tien_ck = con_thieu if da_thu > 0 else tong
	anh_qr = _qr_data_uri(qr, tien_ck, d.get("ma_phieu") or "")
	loi_qr = "Không vẽ được mã QR. Vui lòng nhờ nhân viên kiểm tra thư viện tạo ảnh."
	if not anh_qr:
		from vagabond.qr_chuyen_khoan import cau_loi_qr
		loi_qr = cau_loi_qr(qr, tien_ck, d.get("ma_phieu") or "")
	o_qr = (
		'<td style="border:none;width:170px;text-align:center;vertical-align:top;'
		'padding-left:12px">'
		'<img src="%s" width="150" height="150" '
		'style="width:150px !important;height:150px !important">'
		'<div style="font-size:9.5px;color:#555;margin-top:4px">Quét mã để chuyển khoản</div>'
		"</td>" % anh_qr
	) if anh_qr else '<td style="border:none;width:170px;text-align:center;vertical-align:top;padding-left:12px">%s Vui lòng chuyển tay theo thông tin bên cạnh.</td>' % esc(loi_qr)

	khoi_ck = (
		'<div style="border:2px solid #1c1a17;padding:12px 14px;margin-top:14px">'
		'<div style="font-size:11px;font-weight:bold;letter-spacing:.5px;'
		'margin-bottom:7px">THÔNG TIN CHUYỂN KHOẢN</div>'
		'<table style="width:100%;border:none;border-collapse:collapse"><tr>'
		'<td style="border:none;vertical-align:top">'
		'<table style="width:100%;border:none;border-collapse:collapse">'
		+ _o_tt("Ngân hàng:", esc(
			TEN_NGAN_HANG_DAY_DU.get(qr.get("bank") or "", qr.get("bank") or "...............")
		))
		+ _o_tt("Số tài khoản:", esc(qr.get("stk") or "..............."), to=True)
		+ _o_tt("Tên tài khoản:", esc(qr.get("ten") or "..............."))
		+ _o_tt("Số tiền:", _tien_vn(tien_ck) + " đ", to=True)
		+ _o_tt("Nội dung chuyển khoản:", esc(d.get("ma_phieu") or ""), to=True)
		+ "</table></td>"
		+ o_qr
		+ "</tr></table>"
		'<div style="font-size:10px;color:#555;margin-top:8px;line-height:1.5">'
		"Quý khách vui lòng thêm dòng mã nội bộ của The Vagabond vào nội dung "
		"chuyển khoản để đối soát công nợ được thuận tiện.</div></div>"
	)

	# v633 (anh Việt duyệt mẫu 03/11/2026): bật thanh toán thẻ OnePay thì khối
	# chuyển khoản đổi thành "CÁCH THANH TOÁN" hai ô cạnh nhau, khách tự chọn.
	# Tắt hoặc chưa khai đủ thì giữ nguyên khối cũ.
	from vagabond import onepay as op

	if op.dung_duoc():
		khoi_ck = _khoi_hai_cach(qr, tien_ck, d.get("ma_phieu") or "", anh_qr, loi_qr, op.link_phieu(d.get("ma_phieu") or ""))

	ben_nhan = (
		'<table style="width:100%;border:none;border-collapse:collapse">'
		+ _o_tt("Kính gửi:", esc(d.get("ten_khach") or d.get("khach") or ""), to=True)
		# Ben Next, ma khach hang chinh la ten khach nen hai dong se trung
		# nhau. Chi bay dong ma khi no that su khac ten.
		+ (
			_o_tt("Mã khách hàng:", esc(d.get("khach") or ""))
			if (d.get("khach") or "") != (d.get("ten_khach") or "")
			else ""
		)
		+ (
			_o_tt("Gồm hoá đơn của:", "<br>".join(
				"%s (%s hoá đơn)" % (esc(x["ten"]), x["so_hd"]) for x in cac_khach))
			if nhieu
			else ""
		)
		+ _o_tt("Số hoá đơn trong phiếu:", str(len(d.get("dong") or [])))
		+ _o_tt("Hạn thanh toán:", _ngay_vn(d.get("han_qr")) or "...............")
		+ "</table>"
	)

	ghi_chu = ""
	if (d.get("ghi_chu") or "").strip():
		ghi_chu = (
			'<div style="margin-top:12px;font-size:11px"><b>Ghi chú:</b> %s</div>'
			% esc(d["ghi_chu"])
		)

	return (
		'<div style="font-family:%s;color:#1c1a17;font-size:12px;line-height:1.45">'
		'<table style="width:100%%;border:none;border-collapse:collapse"><tr>'
		'<td style="border:none;width:45%%;vertical-align:middle">'
		'<img src="/files/vagabond_logo_print.png" width="150" height="62" '
		'style="width:150px !important;height:62px !important;object-fit:contain">'
		"</td>"
		'<td style="border:none;text-align:right;vertical-align:middle;font-size:9.5px;'
		'color:#444;line-height:1.5">'
		'<b style="font-size:10.5px;color:#1c1a17">CÔNG TY TNHH PATISSERIE VAGABOND</b><br>'
		"MST: 0318561568<br>"
		"9 Trần Cao Vân, Phường Sài Gòn, TP.HCM<br>"
		"www.thevagabondpatisserie.com"
		"</td></tr></table>"
		'<div style="text-align:center;margin:14px 0 2px">'
		'<div style="font-size:19px;font-weight:bold;letter-spacing:1px">'
		"PHIẾU ĐỀ NGHỊ THANH TOÁN</div>"
		'<div style="font-size:11px;color:#555;margin-top:3px">'
		"Số: <b>%s</b> &nbsp;·&nbsp; Ngày %s</div></div>"
		"%s"
		'<table style="width:100%%;border-collapse:collapse;margin-top:12px">'
		"<tr><th %s>STT</th><th %s>Ngày hoá đơn</th><th %s>Số hoá đơn</th>"
		"<th %s>Số hoá đơn GTGT</th><th %s>Số tiền</th></tr>%s%s</table>"
		'<div style="margin-top:8px;font-size:11px">Số tiền bằng chữ: '
		"<i>%s</i></div>"
		"%s%s"
		'<table style="width:100%%;border:none;border-collapse:collapse;margin-top:26px">'
		'<tr><td style="border:none;width:50%%;text-align:center;font-size:11px">'
		'<b>ĐẠI DIỆN BÊN MUA</b><div style="font-size:10px;color:#666;margin-top:2px">'
		"(Ký, ghi rõ họ tên)</div>"
		'<div style="height:58px"></div></td>'
		'<td style="border:none;width:50%%;text-align:center;font-size:11px">'
		"<b>THE VAGABOND PÂTISSERIE</b>"
		'<div style="font-size:10px;color:#666;margin-top:2px">(Ký, ghi rõ họ tên)</div>'
		'<div style="height:58px"></div>'
		'<div style="font-size:10.5px">%s</div></td></tr></table>'
		'<div style="margin-top:14px;font-size:9.5px;color:#777;text-align:center">'
		"Phiếu này được lập từ hệ thống The Vagabond Pâtisserie. "
		"Mọi thắc mắc xin liên hệ bộ phận kinh doanh.</div>"
		"</div>"
	) % (
		PHONG,
		esc(d.get("ma_phieu") or ""), _ngay_vn(d.get("ngay_tao")),
		ben_nhan,
		o_th, o_th, o_th, o_th, o_th,
		"".join(hang), cuoi,
		_chu_so_tien(con_thieu if da_thu > 0 else tong),
		khoi_ck, ghi_chu,
		esc(frappe.db.get_value("User", d.get("nguoi_tao") or frappe.session.user, "full_name") or ""),
	)


def _khoi_hai_cach(qr, tien, ma_phieu, anh_qr_ck, loi_qr, link_the):
	"""Khối "CÁCH THANH TOÁN" trên phiếu gửi khách: ô chuyển khoản (VietQR như
	cũ) và ô thẻ qua OnePay (QR trỏ trang /tra-the của tiệm). Mẫu anh Việt
	duyệt 03/11/2026, bỏ câu về phí thẻ."""
	from vagabond.qr_chuyen_khoan import anh_lien_ket

	esc = frappe.utils.escape_html
	vien = "2px solid #1c1a17"

	def _dong(nhan, gt, to=False):
		return ('<tr><td style="border:none;padding:2px 0;font-size:10.5px;color:#555;width:40%%;vertical-align:top">%s</td>'
			'<td style="border:none;padding:2px 0;font-size:%s;font-weight:bold;vertical-align:top">%s</td></tr>'
			% (nhan, "13px" if to else "11px", gt))

	try:
		anh_the = anh_lien_ket(link_the)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_no: vẽ QR trả thẻ")
		anh_the = ""
	o_qr_ck = ('<img src="%s" width="118" height="118" style="width:118px !important;height:118px !important">' % anh_qr_ck
		if anh_qr_ck else '<div style="font-size:10px;color:#b42318">%s</div>' % esc(loi_qr))
	o_qr_the = ('<img src="%s" width="118" height="118" style="width:118px !important;height:118px !important">' % anh_the
		if anh_the else "")
	the = "".join('<span style="display:inline-block;border:1px solid #c9c4bd;border-radius:3px;padding:1px 5px;'
		'font-size:9px;font-weight:bold;margin:0 2px">%s</span>' % x for x in ("VISA", "Mastercard", "JCB", "AMEX", "ATM nội địa"))
	# In đủ cả khoá ?k=: thiếu khoá thì trang báo không tìm thấy phiếu.
	link_ngan = esc(link_the.split("://", 1)[-1])
	return (
		'<div style="margin-top:14px;font-size:11px;font-weight:bold;letter-spacing:.5px">CÁCH THANH TOÁN '
		'<span style="font-weight:normal;color:#555;letter-spacing:0">(quý khách chọn một trong hai)</span></div>'
		'<table style="width:100%;border:none;border-collapse:separate;border-spacing:0;margin-top:6px"><tr>'
		'<td style="width:48%;vertical-align:top;border:' + vien + ';padding:10px 12px">'
		'<div style="font-size:11.5px;font-weight:bold">1. CHUYỂN KHOẢN NGÂN HÀNG</div>'
		'<div style="font-size:9.5px;color:#555;margin:2px 0 6px">Quét bằng ứng dụng ngân hàng bất kỳ.</div>'
		'<div style="text-align:center">' + o_qr_ck + '</div>'
		'<table style="width:100%;border:none;border-collapse:collapse;margin-top:6px">'
		+ _dong("Ngân hàng:", esc(TEN_NGAN_HANG_DAY_DU.get(qr.get("bank") or "", qr.get("bank") or "...............")))
		+ _dong("Số tài khoản:", esc(qr.get("stk") or "..............."), True)
		+ _dong("Tên tài khoản:", esc(qr.get("ten") or "..............."))
		+ _dong("Nội dung:", esc(ma_phieu), True)
		+ '</table></td>'
		'<td style="width:4%;border:none"></td>'
		'<td style="width:48%;vertical-align:top;border:' + vien + ';padding:10px 12px">'
		'<div style="font-size:11.5px;font-weight:bold">2. THẺ TÍN DỤNG, THẺ GHI NỢ</div>'
		'<div style="font-size:9.5px;color:#555;margin:2px 0 6px">Qua cổng thanh toán OnePay.</div>'
		'<div style="text-align:center">' + o_qr_the + '</div>'
		'<div style="text-align:center;margin-top:5px">' + the + '</div>'
		'<div style="font-size:10px;line-height:1.5;margin-top:6px">Quét mã bằng camera điện thoại, trang thanh toán '
		'hiện đúng số tiền còn phải trả; nhập thông tin thẻ và xác nhận OTP.</div>'
		'<div style="font-size:10px;margin-top:4px;word-break:break-all">Hoặc mở: <b>' + link_ngan + '</b></div>'
		'</td></tr></table>'
		'<table style="width:100%;border-collapse:collapse;margin-top:8px"><tr>'
		'<td style="font-size:11px;padding:6px 10px;background:#f3f0ec;border:1px solid #c9c4bd">Số tiền cần thanh toán: '
		'<b style="font-size:13px">' + _tien_vn(tien) + ' đ</b></td></tr></table>'
		'<div style="font-size:9.5px;color:#555;margin-top:6px;line-height:1.5">Tiền về là phiếu tự chuyển "Đã thanh toán". '
		'Quý khách cũng có thể trả tiền mặt tại cửa hàng 9 Trần Cao Vân.</div>'
	)


@frappe.whitelist()
def xem_truoc_phieu(name):
	"""HTML to phieu de xem truoc tren app truoc khi tai PDF."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	return {"html": _phieu_html_doc(name) if _cong_ty_doc_cn() else _phieu_html(name)}


@frappe.whitelist()
def xuat_phieu(name):
	"""To phieu yeu cau thanh toan ra PDF A4 doc de gui khach."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	from frappe.utils.pdf import get_pdf

	d = xem_phieu(name)
	# Đi qua khung chuẩn: nó chép bộ phông tiếng Việt vào máy chủ rồi ép
	# phông cho cả tờ. Xem vagabond/phong_chu.py.
	from vagabond import mau_chuan

	khung = mau_chuan.khung_trang((_phieu_html_doc(name) if _cong_ty_doc_cn() else _phieu_html(name)), name, le="12mm 10mm")
	noi_dung = get_pdf(khung, options={"page-size": "A4", "orientation": "Portrait"})
	import base64

	return {
		"ten_file": "Phieu-de-nghi-thanh-toan-%s.pdf" % (d.get("ma_phieu") or name),
		"b64": base64.b64encode(noi_dung).decode(),
		"kieu": "application/pdf",
	}


# ------------------------------------- Thu bao khach da chuyen tien thanh cong


def _email_khach(khach):
	"""Email de gui thu bao. Uu tien contact chinh, sau do o email tren khach."""
	if not khach:
		return ""
	ct = frappe.db.sql(
		"""select c.email_id from `tabContact` c
		inner join `tabDynamic Link` l on l.parent = c.name
		where l.link_doctype = 'Customer' and l.link_name = %s
			and ifnull(c.email_id, '') != ''
		order by c.is_primary_contact desc, c.modified desc limit 1""",
		(khach,),
	)
	if ct and ct[0][0]:
		return ct[0][0]
	return frappe.db.get_value("Customer", khach, "email_id") or ""


def _email_thu(doc):
	"""v577: thư báo nhận tiền gửi MỌI pháp nhân trong phiếu, khách đứng tên trước.

	Phiếu gom nhiều pháp nhân (v575) trước đây chỉ gửi khách đứng tên, pháp
	nhân kia không biết công nợ của mình đã tất toán. Trả chuỗi email cách
	nhau dấu phẩy, bỏ trống và trùng.
	"""
	from vagabond import gom_phap_nhan as gpn

	cac = [doc.khach] + [d.get("khach") for d in (doc.dong or [])]
	return ", ".join(gpn.ds_email_thu(cac, _email_khach))


def _ten_kinh_gui(doc):
	"""Tên ở dòng Kính gửi: phiếu gom nhiều pháp nhân thì kể đủ (v577)."""
	ten = doc.ten_khach or doc.khach or "Quý khách"
	try:
		cac = [x["ten"] for x in _cac_khach_phieu(doc)] if doc.get("dong") else []
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		cac = []
	if len(cac) > 1:
		return ", ".join(cac[:-1]) + " và " + cac[-1]
	return ten


def _thu_da_nhan_html(doc, ds_dong):
	"""Thu bao da nhan tien. Di qua khuon thu chung (vagabond/thu_khung.py)."""
	from vagabond import thu_khung as _tk

	esc = _tk.h
	dong = [[esc(x.get("hoa_don") or ""), _tien_vn(x.get("so_tien")) + " đ"] for x in ds_dong]
	than = (
		_tk.doan("Kính gửi <b>%s</b>," % esc(_ten_kinh_gui(doc)))
		+ _tk.doan(
			"%s xác nhận đã nhận được khoản thanh toán <b>%s đ</b> theo phiếu đề nghị "
			"thanh toán <b>%s</b>. Công nợ của quý khách cho các hoá đơn dưới đây đã được "
			"tất toán." % (_tk.TEN_TIEM, _tien_vn(doc.da_thu), esc(doc.ma_phieu or ""))
		)
		+ _tk.bang(
			[("Số hoá đơn", "left"), ("Số tiền", "right")], dong,
			tong=("Tổng cộng", _tien_vn(doc.tong_tien) + " đ"), goc_anh=_tk.goc_anh(),
		)
		+ _tk.doan(
			"Cảm ơn quý khách đã tin tưởng và đồng hành cùng %s. Nếu cần hoá đơn hoặc "
			"chứng từ gì thêm, quý khách cứ trả lời thẳng thư này, bộ phận kinh doanh sẽ "
			"hỗ trợ ngay." % _tk.TEN_TIEM, cach=0,
		)
	)
	return _tk.khung("Đã nhận được thanh toán", than, chan="khach", nhan="Công nợ", banner="da_nhan_thanh_toan")


def _hd_con_no_so_cai(doc):
	"""Hoá đơn của phiếu còn CÔNG NỢ trên sổ cái (phiếu thu nháp của khoản nợ chưa trừ vào đây)."""
	cac = [d.hoa_don for d in (doc.dong or []) if d.hoa_don]
	if not cac:
		return []
	return sorted(_no_so_cai(cac)[0])


def _gui_thu_khi_sach(doc, xep_hang=False):
	"""v577 (Codex #444 F1): thư "đã nhận thanh toán, công nợ đã tất toán" chỉ
	gửi khi sổ cái đã hết nợ mọi hoá đơn của phiếu.

	Khớp theo giao dịch và SePay tự khớp chỉ lập phiếu thu NHÁP: tiền đã về
	nhưng hoá đơn còn nợ trên sổ tới lúc kế toán đính UNC và ghi sổ. Lúc đó
	hook on_submit của phiếu thu (Desk hay app) xếp việc nền gui_thu_nen chạy
	sau commit để gửi (Codex #444 vòng 4, 6).
	"""
	if doc.trang_thai != "Da thu du" or doc.get("email_da_gui"):
		return False
	if _hd_con_no_so_cai(doc):
		return False
	da, _ly_do = _gui_thu_da_nhan(doc, xep_hang=xep_hang)
	return da


def gui_thu_nen(cac_hd):
	"""Việc nền SAU commit (thu_tien.xep_gui_thu): gửi thư cho phiếu đã sạch sổ.

	Codex #444 vòng 6: một cửa cho mọi lối tự gửi (ghi sổ trên Desk hay app,
	khớp tay, SePay). Chạy trong giao dịch riêng của việc nền nên lỗi ở đây
	không chạm tới chứng từ đã lưu.
	"""
	return gui_thu_sau_ghi_so(cac_hd)


GIO_QUET_THU = 48


def hd_cua_phieu_thu_gan_day(tu):
	"""Hoá đơn bán của các phiếu thu đã ghi sổ (sửa lần cuối) từ mốc `tu`."""
	pe = frappe.get_all("Payment Entry", filters={"docstatus": 1, "payment_type": "Receive",
		"modified": [">=", tu]}, pluck="name", limit_page_length=0)
	if not pe:
		return []
	return sorted(set(frappe.get_all("Payment Entry Reference", filters={"parent": ["in", pe],
		"parenttype": "Payment Entry", "reference_doctype": "Sales Invoice"},
		pluck="reference_name", limit_page_length=0)))


def quet_thu_bao_bo_lo():
	"""Nhịp mỗi giờ: lưới an toàn cho thư báo nhận tiền (Codex #444 vòng 7).

	Việc nền gửi thư được xếp SAU commit (thu_tien.xep_gui_thu). Redis lỗi
	đúng lúc đó thì lời xếp mất, không có gì trong cơ sở dữ liệu nhắc lại.
	Nhịp này soát phiếu thu ghi sổ trong GIO_QUET_THU giờ qua và chạy lại
	đúng một cửa gui_thu_sau_ghi_so: phiếu đòi nợ đã thu đủ, sổ sạch, chưa
	gửi thư thì gửi; còn lại bỏ qua. Chỉ soát phiếu thu gần đây nên không
	gửi thư cho phiếu cũ trước v577.
	"""
	from frappe.utils import add_to_date, now_datetime

	hd = hd_cua_phieu_thu_gan_day(add_to_date(now_datetime(), hours=-GIO_QUET_THU))
	if not hd:
		return []
	return gui_thu_sau_ghi_so(hd)


def gui_thu_sau_ghi_so(cac_hd):
	"""Sau khi một phiếu thu vào sổ: phiếu đòi nợ nào vừa sạch sổ thì gửi thư báo."""
	ten = sorted(set(frappe.get_all("Vagabond Cong No Dong", filters={"hoa_don": ["in", list(cac_hd or []) or [""]],
		"parenttype": "Vagabond Cong No"}, pluck="parent", limit_page_length=0)))
	ra = []
	from vagabond.loi_csdl import chet_giao_dich

	for t in ten:
		# Khoá dòng phiếu: hai việc nền cho cùng phiếu (ghi sổ hai phiếu thu
		# liền nhau) chạy nối tiếp, việc sau đọc thấy email_da_gui thì thôi.
		d = frappe.get_doc("Vagabond Cong No", t, for_update=True)
		frappe.db.savepoint("vgb_thu_sau_gs")
		try:
			# Đang giữa request ghi sổ CHƯA commit: xếp hàng, không gửi ngay.
			if _gui_thu_khi_sach(d, xep_hang=True):
				ra.append(t)
		except Exception as e:
			# Codex #444 vòng 5: chạy trong on_submit của phiếu thu. Lỗi làm
			# chết cả giao dịch (deadlock, chờ khoá, mất kết nối) thì bút toán
			# cũng đã mất: phải ném lên để ghi sổ báo lỗi, không báo thành công.
			if chet_giao_dich(e):
				raise
			# Lỗi thường của thư: lùi đúng phần thư (hàng đợi, dấu đã gửi).
			frappe.db.rollback(save_point="vgb_thu_sau_gs")
			frappe.log_error(frappe.get_traceback(), "cong_no: gui thu sau ghi so")
	return ra


def cau_chua_sach_so(so_hd):
	"""Câu báo khi chưa được gửi thư "đã tất toán" vì sổ cái còn nợ (phép thuần)."""
	return ("còn %d hoá đơn chưa hết nợ trên sổ vì phiếu thu chưa ghi sổ. "
		"Máy tự gửi thư khi kế toán đính UNC và ghi sổ xong" % int(so_hd))


def _gui_thu_da_nhan(doc, buoc_gui=False, xep_hang=False):
	"""Gui thu bao da nhan tien. Tra ve (da_gui, ly_do).

	xep_hang (Codex #444 vong 2): goi tu giua mot request CHUA commit (ghi so
	phieu thu) thi KHONG gui ngay ma xep vao Email Queue trong cung giao dich:
	request lui thi thu lui theo, khong bao khach "da tat toan" khi so chua
	ghi; dau email_da_gui cung nam trong giao dich do nen khong gui trung.
	"""
	if doc.get("email_da_gui") and not buoc_gui:
		return False, "đã gửi rồi"
	# Codex #444 vòng 4: MỌI lối gửi (máy tự gửi, nút Thư báo gửi tay) qua
	# đúng một cửa này. Thư nói "công nợ đã tất toán" nên sổ cái phải hết nợ
	# thật; phiếu thu còn nháp (SePay, khớp theo giao dịch) thì chưa gửi.
	con = _hd_con_no_so_cai(doc)
	if con:
		return False, cau_chua_sach_so(len(con))
	email = _email_thu(doc)
	if not email:
		return False, "khách chưa có email trên hệ"
	ds_dong = [
		{"hoa_don": x.hoa_don, "so_tien": flt(x.so_tien)} for x in (doc.dong or [])
	]
	frappe.sendmail(
		recipients=email,
		subject="The Vagabond Pâtisserie - đã nhận thanh toán %s" % (doc.ma_phieu or ""),
		message=_thu_da_nhan_html(doc, ds_dong),
		delayed=bool(xep_hang),
		retry=3,
	)
	try:
		doc.db_set("email_da_gui", 1, update_modified=False)
		doc.db_set("email_gui_toi", email, update_modified=False)
	except Exception as e:
		# Codex #444 vòng 6: deadlock ở đây đã lùi cả thư vừa xếp; nuốt đi thì
		# bình luận "đã gửi" ghi vào giao dịch mới trong khi không thư nào đi.
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
	doc.add_comment("Comment", "Đã gửi thư báo nhận tiền tới %s" % email)
	return True, email


@frappe.whitelist()
def xem_truoc_thu(name):
	"""Xem truoc thu bao da nhan tien, khong gui cho ai."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	if _cong_ty_doc_cn():
		return {"html": _phieu_html_doc(name), "email": "", "chua_sach": ""}
	doc = frappe.get_doc("Vagabond Cong No", name)
	ds_dong = [{"hoa_don": x.hoa_don, "so_tien": flt(x.so_tien)} for x in (doc.dong or [])]
	# Codex #444 vòng 4: màn biết trước khi hỏi "Gửi?" rằng sổ còn nợ.
	con = _hd_con_no_so_cai(doc)
	return {
		"html": _thu_da_nhan_html(doc, ds_dong),
		"email": _email_thu(doc),
		"chua_sach": cau_chua_sach_so(len(con)) if con else "",
	}


@frappe.whitelist()
def gui_thu_da_nhan(name):
	"""Gui tay thu bao da nhan tien, dung khi may gui hut hoac khach bao chua nhan."""
	_kiem_quyen_cong_no()
	doc = frappe.get_doc("Vagabond Cong No", name)
	da, ly_do = _gui_thu_da_nhan(doc, buoc_gui=True)
	if not da:
		frappe.throw("Chưa gửi được: %s." % ly_do)
	return {"ok": 1, "loi_nhan": "Đã gửi thư báo tới %s." % ly_do}


# --------------------------------- Doi chieu SePay bang tay cho phieu cong no


@frappe.whitelist()
def tim_giao_dich_thu(tu_khoa="", so_ngay=120, so_tien=None, chua_noi=0):
	"""Tra cuu giao dich TIEN VE de ke toan tu khop tay vao phieu.

	Anh Viet 14/08/2026: *"Anh nghĩ là thêm phần đối chiếu danh sách sepay
	bằng tay ở đoạn này nữa lỡ đâu máy đối chiếu không được."*

	May doi chieu theo NOI DUNG chuyen khoan. Khach si chuyen tu app ngan
	hang cua cong ty ho, ke toan ben do hay go noi dung theo he thong cua
	ho chu khong theo ma minh dat - luc do may chiu. Man nay la duong lui.

	v577 (ca Loan Anh 05/10/2026, DNTT-26-10-00004): `chua_noi=1` thì KHÔNG
	lọc đúng số tiền nữa mà đưa mọi giao dịch còn tiền chưa nối, giao dịch
	đúng số xếp lên đầu. Khách Kiệt Tác chuyển 9.550.000 đ cho phiếu 8.450.000 đ;
	hộp Khớp tay lọc đúng số nên giao dịch thật không hiện, người bấm buộc
	phải chọn "Không thấy giao dịch".
	"""
	_kiem_quyen_cong_no()
	from vagabond import thu_tien as tt

	chua_noi = frappe.utils.cint(chua_noi)
	loc = {
		"date": [">=", add_days(nowdate(), -int(so_ngay or 120))],
		"docstatus": ["<", 2],
		"deposit": [">", 0],
	}
	if chua_noi:
		# Cùng điều kiện bước lập phiếu (lap_phieu_thu_theo_gd): giao dịch đã
		# xác nhận, chưa nối chứng từ nào. Giao dịch nối dở thì chọn cũng hỏng.
		loc["docstatus"] = 1
		loc["unallocated_amount"] = [">", 0.5]
		loc["allocated_amount"] = ["<", 0.5]
	rows = frappe.get_all(
		"Bank Transaction",
		filters=loc,
		fields=["name", "date", "description", "deposit", "bank_account", "reference_number",
			"unallocated_amount"],
		order_by="date desc, creation desc",
		limit_page_length=0,
	)
	k = (tu_khoa or "").strip().lower()
	muc = flt(so_tien) if so_tien else 0.0
	ra = []
	for r in rows:
		tien = flt(r.get("deposit"))
		if muc and not chua_noi and abs(tien - muc) > 1:
			continue
		mo_ta = r.get("description") or ""
		ma = (r.get("reference_number") or r.get("name") or "").strip()
		if k and not tt.gd_khop_tu_khoa(k, mo_ta, ma, tien):
			continue
		ra.append({
			"ma": ma or r["name"],
			"ngay": str(r["date"] or ""),
			"noi_dung": mo_ta[:300],
			"tien": tien,
			"con": flt(r.get("unallocated_amount")) if chua_noi else tien,
			"tai_khoan": r.get("bank_account") or "",
		})
	if chua_noi and ra:
		# Giao dịch đã có phiếu thu (nháp ở tab Tiền đã về) thì không đưa ra:
		# bước lập phiếu sẽ từ chối vì mã giao dịch đã bị chiếm.
		da_co = set(frappe.get_all("Payment Entry", filters={"docstatus": ["<", 2],
			"payment_type": "Receive", "reference_no": ["in", [x["ma"] for x in ra]]},
			pluck="reference_no", limit_page_length=0))
		ra = tt.xep_gd_khop_tay([x for x in ra if x["ma"] not in da_co], muc)
	return {"rows": ra[:300], "tong": len(ra), "con_nua": max(0, len(ra) - 300)}


@frappe.whitelist()
def khop_tay(name, so_tien, ma_giao_dich="", ghi_chu="", ma_lan="", unc=None, dong=None):
	"""Ghi nhan tay so tien da nhan cho mot phieu.

	Dung khi SePay khong tu khop duoc. Ghi len phieu va de lai dau vet ai
	khop, luc nao, giao dich nao.

	v571 (ca chi Hong, DNTT-26-10-00002, 04/10/2026): co chon giao dich ngan
	hang thi lap NGAY mot phieu thu nhap gop moi hoa don cua phieu theo dung
	giao dich do (thu_tien.lap_phieu_thu_theo_gd), TRUOC khi danh dau phieu.
	Lap khong duoc thi bao loi va khong doi gi, chu khong danh dau "da thu
	du" roi im lang nhu truoc. Phieu da "Da thu du" ma hoa don chua co phieu
	thu thi khop lai duoc, de nguoi lam lai dung viec cu.

	v577 (ca Loan Anh 05/10/2026, DNTT-26-10-00004): loi KHONG gan giao dich
	lap phieu thu ngan hang va ghi so NGAY. Tu ngay chot, phieu thu ngan hang
	khong co UNC dinh kem thi hook chan_thieu_dinh_kem chan ghi so; truoc ban
	nay loi bi nuot tung hoa don, phieu van thanh "Da thu du", 17 phieu thu
	nhap hong o lai, bill van o Dang no. Nay loi do:
	  * chi KE TOAN lam duoc (anh Viet chot 28/09: chi ke toan ghi so phieu thu);
	  * bat buoc dinh UNC khach gui (`unc`), dinh vao tung phieu thu truoc khi
	    ghi so;
	  * mot phieu thu hong la NEM, ca luot lui lai, phieu doi no khong doi.
	"""
	_kiem_quyen_cong_no()
	if dong is not None:
		from vagabond.bo_sao_ke_thu import khop
		return khop(name,dong,ghi_chu,ma_lan)
	from vagabond import thu_tien as tt

	if str(ma_giao_dich or '').strip():
		# Chỉ tra tên trước, chưa khóa PE/phiếu. Cửa bộ khóa BT rồi phiếu.
		import hashlib,json
		ma=str(ma_giao_dich).strip()
		g=tt.tim_giao_dich(ma,khoa=False)
		if not g:frappe.throw('Không tìm thấy giao dịch ngân hàng. Mở lại Khớp SePay để chọn.')
		# Cửa cũ chọn nguyên giao dịch, không tin tổng do client gửi.
		# Chọn một phần dùng dong; cả hai cùng qua cửa bộ dưới khóa.
		ds=[dict(name=g.name,phan_bo=flt(g.deposit))]
		lan=ma_lan or 'cu'+hashlib.sha256(json.dumps(ds,sort_keys=True).encode()).hexdigest()[:32]
		from vagabond.bo_sao_ke_thu import khop
		return khop(name,ds,ghi_chu,lan)
	so_tien = flt(so_tien)
	if so_tien <= 0:
		frappe.throw("Số tiền khớp tay phải lớn hơn 0.")
	# Codex #437 vòng 4: khoá phiếu để hai người khớp cùng phiếu đi lần lượt.
	doc = frappe.get_doc("Vagabond Cong No", name, for_update=True)
	if doc.trang_thai == "Huy":
		frappe.throw("Phiếu đã huỷ, không khớp được.")
	if so_tien > flt(doc.tong_tien) + 1:
		frappe.throw(
			"Phiếu chỉ %s đ mà khớp %s đ. Xem lại số tiền."
			% (_tien_vn(doc.tong_tien), _tien_vn(so_tien))
		)
	# Codex #437 vòng 10: một lần bấm Khớp tay mang một mã lần (màn tạo khi
	# mở hộp). Gửi lại cùng mã (mất phản hồi, bấm lại) thì KHÔNG cộng tiền
	# hay lập phiếu thu lần hai. Phiếu đã khoá ở trên nên hai lời gọi trùng
	# đi lần lượt, lời sau thấy dấu của lời trước.
	ma_lan = str(ma_lan or "").strip()[:40]
	if ma_lan and frappe.db.exists("Comment", {"reference_doctype": "Vagabond Cong No",
			"reference_name": doc.name, "content": ["like", "%%[lần khớp %s]%%" % ma_lan]}):
		return {"ok": 1, "da_lam_roi": 1, "pe": "", "loi": [],
			"loi_nhan": "Lần khớp này đã ghi nhận rồi, không ghi thêm."}
	truoc = doc.trang_thai
	cac_hd = [d.hoa_don for d in doc.dong if d.hoa_don]
	chua_pt = _hd_chua_co_phieu_thu(cac_hd)
	if truoc == "Da thu du" and not chua_pt:
		frappe.throw("Phiếu %s đã thu đủ và mọi hoá đơn đã có phiếu thu." % doc.ma_phieu)
	# Ma giao dich go tay cung phai qua cua chiem dung. Truoc day no chi di
	# vao mot dong nhat ky, nen hai ke toan go cung mot ma len hai phieu thi
	# khong ai bao gi, va khong cau truy van nao tim ra duoc.
	# Goi TRUOC khi lap phieu thu: phieu thu mang ma giao dich se chiem ma do.
	gd = _giu_gd(doc, [ma_giao_dich] if str(ma_giao_dich or "").strip() else [])
	g = tt.tim_giao_dich(ma_giao_dich) if str(ma_giao_dich or "").strip() else None
	# Codex #437 F1: CO chon giao dich ma khong nap duoc (go nham, da huy giua
	# luc liet ke va luc bam) thi DUNG, khong roi xuong loi "khong giao dich"
	# roi danh dau da thu. Tai hien tren 30e2b9d: phieu thanh Da thu du va di
	# loi cu tung hoa don, khong co giao dich nao dung sau.
	if str(ma_giao_dich or "").strip() and not g:
		frappe.throw(
			"Không tìm thấy giao dịch ngân hàng %s (có thể đã huỷ hoặc gõ nhầm). "
			"Mở lại Khớp tay và chọn lại giao dịch; phiếu %s chưa bị đổi gì."
			% (str(ma_giao_dich).strip(), doc.ma_phieu)
		)
	# Codex #439 (U1): SỬA phiếu đã thu đủ bằng lối không giao dịch mà phần
	# còn nợ đã bị phiếu thu NHÁP chưa xác minh phủ hết thì bước lập phiếu
	# (trừ MỌI nháp để chống phủ trùng) không lập được gì. Trước đây vẫn báo
	# "Công nợ đã sạch". Nay DỪNG trước mọi thay đổi và chỉ đúng phiếu nháp.
	tep_unc = None
	if not g:
		# v577: lối không gắn giao dịch chỉ dành cho kế toán, và phải có UNC.
		# Soát TRƯỚC mọi thay đổi, bằng người đang bấm.
		if not tt.la_ke_toan():
			frappe.throw(cau_khong_gd_sales(doc.ma_phieu or doc.name))
		tep_unc = tt.soat_tep_unc_moi(unc)
	if not g and truoc == "Da thu du" and chua_pt:
		_chan_sua_vuong_nhap(doc.ma_phieu or doc.name, chua_pt)
	lap = None
	if g:
		lap = _lap_theo_gd([h for h in cac_hd if h in chua_pt], g, so_tien,
			"Theo phiếu đòi nợ %s. %s" % (doc.ma_phieu or doc.name, (ghi_chu or "").strip()))
	# Số đã nhận CỘNG DỒN (Codex #437 vòng 4, 9, 10): mỗi lần khớp CỘNG phần
	# mới nhận vào da_thu. Giao dịch đã nằm trong ma_gd (lần khớp trước, hay
	# SePay đã ghi) thì không cộng lại: đây là lần sửa phiếu thu, không phải
	# tiền mới.
	da_ghi = set(chiem_sao_ke.tach_gd(doc.get("ma_gd")))
	if g:
		moi = 0.0 if ({g.name, g.reference_number or ""} & da_ghi) else flt(lap.get("tien"))
	else:
		moi = so_tien
	doc.da_thu = min(flt(doc.tong_tien), flt(doc.da_thu) + moi)
	doc.trang_thai = "Da thu du" if flt(doc.da_thu) >= flt(doc.tong_tien) - 1 else "Thu thieu"
	if gd:
		# Ghi cả TÊN giao dịch để SePay theo mã phiếu không tính lại lần nữa.
		doc.ma_gd = chiem_sao_ke.gom_gd(chiem_sao_ke.tach_gd(doc.get("ma_gd")) + chiem_sao_ke.tach_gd(gd)
			+ ([g.name] if g else []))
		doc.nguoi_khop_tay = frappe.session.user
		doc.ngay_khop_tay = frappe.utils.now_datetime()
	doc.save(ignore_permissions=True)
	# Codex #439 (U2): lối không giao dịch LẬP PHIẾU THU TRƯỚC, rồi mới ghi dấu
	# [lần khớp] và commit. Lỗi ngoài phần bắt lỗi từng hoá đơn thì cả lượt
	# lùi lại, dấu lần khớp chưa thành, bấm lại cùng mã lần vẫn làm lại được.
	# Trước đây dấu đã commit trước nên lần thử lại chỉ nhận "đã làm rồi".
	loi = []
	if not lap and (truoc != "Da thu du" or chua_pt):
		# v577: chặt (chat=True): một phiếu thu hỏng là ném, cả lượt lùi lại,
		# phiếu đòi nợ không thành "đã thu" trong khi khách vẫn nợ trên sổ.
		ghi_thu_cho_phieu(doc, "Chuyển khoản", "Kế toán khớp tay.", so_tien=moi,
			khoa="tay:%s" % (ma_lan or frappe.generate_hash(length=8)),
			dinh=tt.ham_dinh_unc(tep_unc) if tep_unc else None, chat=True)
		loi = doc.flags.loi_thu or []
	# Codex #437 vòng 6: có phiếu thu thì ghi ĐÚNG số máy chủ đã phân bổ,
	# không ghi số máy khách gửi lên.
	so_ghi = flt(lap.get("tien")) if lap else so_tien
	doc.add_comment(
		"Comment",
		"Khớp tay %s đ%s, người làm %s%s%s%s"
		% (
			_tien_vn(so_ghi),
			" (giao dịch %s)" % ma_giao_dich if ma_giao_dich else "",
			frappe.session.user,
			". Phiếu thu nháp %s" % lap["pe"] if lap else "",
			". Ghi chú: %s" % ghi_chu if (ghi_chu or "").strip() else "",
			" [lần khớp %s]" % ma_lan if ma_lan else "",
		),
	)
	frappe.db.commit()
	if doc.trang_thai == "Da thu du" and truoc != "Da thu du":
		# Codex #444 vòng 6: một cửa gửi tự động là việc nền sau commit.
		tt.xep_gui_thu([d.hoa_don for d in doc.dong if d.hoa_don])
	return {"ok": 1, "pe": lap["pe"] if lap else "", "loi": loi,
		"loi_nhan": cau_bao_khop_tay(doc.ma_phieu, so_ghi, doc.trang_thai, lap, loi)}


def _lap_theo_gd(cac_hd, g, so_tien, ghi_chu):
	"""Lập phiếu thu NHÁP cho các hoá đơn theo một giao dịch ngân hàng.

	Một nguồn cho cả khớp tay chọn giao dịch và SePay tự khớp (v577, AGENTS
	điều 18). v576 (Codex #442): hoá đơn của nhiều pháp nhân thì mỗi khách
	một phiếu thu nháp cùng giao dịch, chung mã nhóm (tach_khach).
	"""
	from vagabond import gom_phap_nhan as gpn
	from vagabond import thu_tien as tt

	tach = gpn.khop_tung_hoa_don([r.customer for r in frappe.get_all("Sales Invoice",
		filters={"name": ["in", list(cac_hd) or [""]]}, fields=["name", "customer"], limit_page_length=0)])
	return tt.lap_phieu_thu_theo_gd(list(cac_hd), g, so_tien, ghi_chu,
		**({"tach_khach": True} if tach else {}))


def cau_khong_gd_sales(ma_phieu):
	"""Câu báo khi người không phải kế toán chọn khớp tay không gắn giao dịch. THUẦN."""
	return ("Phiếu %s: khớp tay không gắn giao dịch ngân hàng là ghi sổ phiếu thu ngay, nên chỉ kế toán "
		"làm được và phải đính uỷ nhiệm chi khách gửi. Mở lại Khớp tay, gõ tên khách hoặc số tiền vào ô tìm "
		"để tìm giao dịch khách chuyển (khách hay chuyển gộp nhiều phiếu nên số tiền có thể khác). "
		"Vẫn không thấy thì báo kế toán. Phiếu chưa bị đổi gì." % ma_phieu)


def cau_chan_nhap(ma_phieu, nhap):
	"""Câu báo khi phần nợ còn lại đã bị phiếu thu nháp chưa xác minh phủ. THUẦN.

	nhap: {hoá đơn: [phiếu nháp]}.
	"""
	ds = "; ".join("%s: %s" % (hd, ", ".join(pe)) for hd, pe in sorted((nhap or {}).items()) if pe)
	return ("Phiếu %s: phần còn nợ đã có phiếu thu nháp chưa xác minh tiền về (%s), nên khớp tay "
		"không lập thêm phiếu thu để khỏi thu trùng. Vào mục Tiền đã về: gắn đúng giao dịch cho phiếu "
		"nháp đó, hoặc huỷ phiếu nháp sai rồi khớp tay lại. Phiếu nháp hỏng do chính phiếu này lập ở "
		"lần khớp trước thì bấm Huỷ phiếu: máy gỡ các phiếu nháp đó khỏi hoá đơn (giữ lại để tra), hoá đơn về lại Đang nợ để gom lại. "
		"Phiếu chưa bị đổi gì."
		% (ma_phieu, ds or "không rõ phiếu"))


def _chan_sua_vuong_nhap(ma_phieu, chua_pt):
	"""Dừng lần SỬA không giao dịch nếu phiếu nháp chưa xác minh đã phủ hết phần nợ.

	Cùng phép chia của ghi_thu_cho_phieu (con_lap_phieu), nên khi ở đây còn 0
	thì bước lập phiếu chắc chắn không lập được gì.
	"""
	from vagabond import thu_tien as tt

	hd = frappe.get_all("Sales Invoice",
		filters={"name": ["in", list(chua_pt)], "docstatus": 1, "outstanding_amount": [">", 0.5]},
		fields=TRUONG_NO, limit_page_length=0)
	ten = [r["name"] for r in hd]
	if not ten or sum(con_lap_phieu(hd, tt.phan_bo_nhap_theo_hd(ten)).values()) > 0.5:
		return
	frappe.throw(cau_chan_nhap(ma_phieu, tt.phieu_nhap_cua_hd(ten)))


def cau_bao_khop_tay(ma_phieu, so_tien, trang_thai, lap, loi):
	"""Cau bao sau khi khop tay, NOI DUNG viec da xay ra. THUAN.

	v571: truoc day luon bao "Cong no da sach" khi phieu du tien, ke ca khi
	phieu thu cho hoa don hong het, nen Loan Anh tin la xong ma khach van o
	tab Dang no.
	"""
	dau = "Đã ghi nhận %s đ cho phiếu %s." % (_tien_vn(so_tien), ma_phieu)
	if lap:
		return (dau + " Đã lập phiếu thu nháp %s cho %d hoá đơn theo giao dịch %s; các hoá đơn "
			"chuyển sang mục Tiền đã về, chờ kế toán đính UNC khách gửi rồi ghi sổ."
			% (lap["pe"], len(lap.get("hd") or []), lap.get("ma_gd") or ""))
	if loi:
		return (dau + " Nhưng máy CHƯA lập được phiếu thu cho %d hoá đơn nên khách vẫn nằm ở "
			"Đang nợ: %s. Báo kế toán xử lý." % (len(loi), "; ".join(loi)))
	return dau + (" Công nợ đã sạch." if trang_thai == "Da thu du" else "")


# ------------------------------------------------- v633 khách trả thẻ OnePay
#
# Anh Việt 03/11/2026: phiếu đề nghị thanh toán in thêm mã trả bằng thẻ qua
# OnePay; OnePay báo thành công là GHI SỔ NGAY phiếu thu phương thức "OnePay"
# (tài khoản phương thức đó đang khai, 11211 MB Bank). Phần gọi OnePay, chữ ký,
# trang khách nằm ở onepay.py; ở đây chỉ phần ghi tiền vào phiếu.


def con_phai_thu_phieu(name):
	"""Số còn phải thu của một phiếu: cùng phép màn phiếu (xem_phieu.con_thieu)."""
	doc = frappe.get_doc("Vagabond Cong No", name)
	if doc.trang_thai == "Huy":
		return 0.0
	return max(0.0, flt(doc.tong_tien) - _da_nhan_phieu(doc, _sepay_cn(doc.ma_phieu)))


def bien_nhan_the_html(ma_phieu, kq, so_ghi, luc):
	"""Biên nhận giao dịch thẻ đính vào phiếu thu (chứng từ thay UNC). THUẦN."""
	esc = frappe.utils.escape_html
	dong = [
		("Phiếu đề nghị thanh toán", ma_phieu),
		("Mã giao dịch của The Vagabond", kq.get("ma")),
		("Mã giao dịch OnePay", kq.get("ma_onepay")),
		("Loại thẻ", kq.get("the")),
		("Số thẻ", kq.get("so_the")),
		("Số tiền khách trả", _tien_vn(kq.get("so_tien")) + " đ"),
		("Số tiền ghi cho phiếu", _tien_vn(so_ghi) + " đ"),
		("Kết quả", kq.get("cau")),
		("Thời điểm máy nhận kết quả", luc),
		("Chữ ký OnePay", "Đã kiểm, khớp Hash code của merchant"),
	]
	return ("<html><head><meta charset='utf-8'></head><body>"
		"<h3>Biên nhận thanh toán thẻ qua OnePay</h3><table style='border-collapse:collapse'>"
		+ "".join("<tr><td style='border:1px solid #ccc;padding:5px 8px;color:#555'>%s</td>"
			"<td style='border:1px solid #ccc;padding:5px 8px'><b>%s</b></td></tr>" % (esc(a), esc(str(b or "")))
			for a, b in dong)
		+ "</table></body></html>")


def _ham_dinh_bien_nhan(ma_phieu, kq, so_ghi):
	"""Đính biên nhận OnePay vào từng phiếu thu trước khi ghi sổ (hook
	chan_thieu_dinh_kem đòi chứng từ cho phiếu qua tài khoản ngân hàng)."""
	luc = str(frappe.utils.now_datetime())[:19]

	def dinh(pe):
		frappe.get_doc({
			"doctype": "File", "file_name": "onepay-%s.html" % kq.get("ma"), "is_private": 1,
			"attached_to_doctype": "Payment Entry", "attached_to_name": pe.name,
			"content": bien_nhan_the_html(ma_phieu, kq, so_ghi, luc), "vgb_loai_giay": "bien-nhan",
		}).insert(ignore_permissions=True)

	return dinh


def ghi_nhan_the(name, kq, nguon):
	"""Ghi một kết quả OnePay (đã đọc, đã kiểm chữ ký) vào phiếu. Lặp lại được:
	giao dịch đã ghi thì không ghi lần hai. Lỗi lập phiếu thu thì NÉM để người
	gọi lùi lại (IPN không xác nhận, OnePay gọi lại sau)."""
	import json as _json

	from vagabond import onepay as op
	from vagabond import thu_tien as tt

	doc = frappe.get_doc("Vagabond Cong No", name, for_update=True)
	nk = op.doc_nhat_ky(doc.get("onepay_gd"))
	gd = op.tim_gd(nk, kq["ma"])
	if gd and not kq["thanh_cong"]:
		if gd.get("trang_thai") == "cho":
			gd.update(trang_thai="that_bai", ma_kq=kq.get("ma_kq"))
			frappe.db.set_value("Vagabond Cong No", name, "onepay_gd", _json.dumps(nk, ensure_ascii=False),
				update_modified=False)
			frappe.db.commit()
		return {"ok": 1, "ly_do": "khong_thanh_cong", "kq": kq}
	con = max(0.0, flt(doc.tong_tien) - _da_nhan_phieu(doc, _sepay_cn(doc.ma_phieu))) if doc.trang_thai != "Huy" else 0.0
	ghi, so, ly_do = op.xet_ghi_nhan(gd, kq, con)
	if not ghi:
		return {"ok": 1, "ly_do": ly_do, "kq": kq}
	truoc = doc.trang_thai
	if so > 0.5:
		ghi_thu_cho_phieu(doc, op.PT, "Khách trả thẻ qua OnePay, mã giao dịch %s, mã OnePay %s." % (
			kq["ma"], kq.get("ma_onepay") or ""), so_tien=so, khoa="onepay:%s" % kq["ma"],
			dinh=_ham_dinh_bien_nhan(doc.ma_phieu, kq, so), chat=True, rong_duoc=True)
	# Codex #534: số ghi nhận là số phiếu thu ĐÃ GHI SỔ thật của giao dịch này
	# (đọc lại sổ), không phải số dự kiến: hoá đơn bị trả bớt chỗ khác thì
	# phép lập phiếu thu chỉ lập tới dư nợ còn lại, phần OnePay đã thu dư ra.
	pe, da_ghi = _da_ghi_cho_gd(doc, kq["ma"])
	dc = op.doi_chieu_ghi(kq.get("so_tien"), so, da_ghi)
	du = dc["du"]
	if dc["so_ghi"] > 0.5:
		doc.da_thu = min(flt(doc.tong_tien), flt(doc.da_thu) + dc["so_ghi"])
		doc.trang_thai = "Da thu du" if flt(doc.da_thu) >= flt(doc.tong_tien) - 1 else "Thu thieu"
	gd.update(trang_thai="da_ghi", ma_onepay=kq.get("ma_onepay"), the=kq.get("the"), so_ghi=dc["so_ghi"], du=du,
		ghi_luc=str(frappe.utils.now_datetime())[:19], nguon=nguon, phieu_thu=pe)
	doc.onepay_gd = _json.dumps(nk, ensure_ascii=False)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	cau_du = ""
	if du > 0.5:
		cau_du = (" Hoá đơn trong phiếu đã được trả bớt ở chỗ khác nên máy chỉ ghi %s đ; phần dư %s đ khách đã trả qua thẻ,"
			" kế toán hoàn lại hoặc cấn trừ cho khách." % (_tien_vn(dc["so_ghi"]), _tien_vn(du)) if dc["lech"]
			else " Khách trả dư %s đ, kế toán hoàn lại cho khách." % _tien_vn(du))
	doc.add_comment("Comment", "Khách trả thẻ OnePay %s đ (mã giao dịch %s, mã OnePay %s). Phiếu thu đã ghi sổ: %s.%s"
		% (_tien_vn(kq.get("so_tien")), kq["ma"], kq.get("ma_onepay") or "", ", ".join(pe) or "không có", cau_du))
	# Codex #534 vòng 3: bao() ghi dòng chờ gửi TRONG giao dịch hiện tại và chỉ
	# xếp hàng sau commit. Trang về là GET, không ai commit sau hàm này, nên tin
	# phải được ghi TRƯỚC commit dưới đây, không thì mất cùng lượt rollback.
	try:
		from vagabond.kenh_zalo import bao

		bao("thong_bao", "cong_no", "Khách trả thẻ OnePay cho phiếu %s" % doc.ma_phieu, [
			"Khách: %s" % (doc.ten_khach or doc.khach),
			"Số tiền: %s đ, mã OnePay %s" % (_tien_vn(kq.get("so_tien")), kq.get("ma_onepay") or ""),
			"Phiếu thu đã ghi sổ: %s" % (", ".join(pe) or "không có"),
			"Đã ghi vào sổ: %s đ" % _tien_vn(dc["so_ghi"]),
		] + ([cau_du.strip()] if du > 0.5 else []),
			khoa="onepay:%s" % kq["ma"], ma_tin="kt_the_onepay")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		# Giao dịch chết (deadlock, chờ khoá) thì phiếu thu cũng đã mất: ném để
		# IPN không xác nhận, OnePay gọi lại. Lỗi khác chỉ mất tin, tiền vẫn ghi.
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "cong_no: báo tin trả thẻ")
	frappe.db.commit()
	if doc.trang_thai == "Da thu du" and truoc != "Da thu du":
		tt.xep_gui_thu([d.hoa_don for d in doc.dong if d.hoa_don])
	return {"ok": 1, "ly_do": ly_do, "kq": kq, "phieu_thu": pe}


def _da_ghi_cho_gd(doc, ma):
	"""Phiếu thu ĐÃ GHI SỔ của một giao dịch OnePay trên phiếu, đọc theo khoá
	chống trùng mà ghi_thu_cho_phieu -> thu_tien.ghi_thu_tien đặt vào
	reference_no. Đọc lại sổ nên lượt gọi lại (IPN lặp) cũng ra đúng số."""
	from vagabond import onepay as op
	from vagabond import thu_tien as tt

	nguon = "phieu:%s:onepay:%s" % (doc.name, ma)
	khoa = [tt.khoa_chong_trung(d.hoa_don, "%s|%s" % (nguon, op.PT)) for d in (doc.get("dong") or []) if d.hoa_don]
	if not khoa:
		return [], 0.0
	ds = frappe.get_all("Payment Entry", filters={"reference_no": ["in", khoa], "docstatus": 1},
		fields=["name", "paid_amount"], order_by="name asc", limit_page_length=0)
	return [r["name"] for r in ds], sum(flt(r["paid_amount"]) for r in ds)


def _link_the(ma_phieu):
	from vagabond import onepay as op

	try:
		return op.link_phieu(ma_phieu) if op.dung_duoc() else ""
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_no: link trả thẻ")
		return ""


def _cong_ty_doc_cn():
	if QUYEN_CONG_NO_THU & set(frappe.get_roles()):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _phieu_trong_cong_ty(cong_ty, name=None):
	"""Phiếu không có công ty riêng: mọi dòng phải cùng pháp nhân, đúng khách."""
	return [r[0] for r in frappe.db.sql("""select p.name from `tabVagabond Cong No` p
		join `tabVagabond Cong No Dong` d on d.parent=p.name and d.parenttype='Vagabond Cong No'
		left join `tabSales Invoice` h on h.name=d.hoa_don
		where 1=1""" + (" and p.name=%s" if name else "") + """
		group by p.name having count(*) > 0 and sum(case when h.company=%s
		and coalesce(nullif(h.vgb_khach_no,''),h.customer)=coalesce(nullif(d.khach,''),p.khach)
		then 0 else 1 end)=0""", ((name, cong_ty) if name else (cong_ty,)))]


def _kiem_phieu_doc_cn(name, cong_ty):
	if name not in _phieu_trong_cong_ty(cong_ty, name):
		frappe.throw("Phiếu không thuộc công nợ của công ty đang xem.", frappe.PermissionError)


def _tien_ve_doc(p):
	from urllib.parse import urlencode
	out = dict(p)
	files = frappe.get_all("File", filters={"attached_to_doctype": "Payment Entry",
		"attached_to_name": p["pe"], "attached_to_field": "vgb_thu_unc",
		"file_url": ["in", p["tep_unc"] or [""]]}, fields=["name"], limit_page_length=0)
	out["tep_unc"] = ["/api/method/vagabond.cong_no.tai_unc?" + urlencode({
		"phieu": p["pe"], "hoa_don": p["hd_dau"], "tep": f.name}) for f in files]
	for key in ("ma_gd", "gd", "duoi_gd", "nhom", "chu_bo"):
		out[key] = ""
	out["so_tep"] = len(files)
	return out


@frappe.whitelist()
def tai_unc(phieu, hoa_don, tep):
	"""Tải đúng bằng chứng của phiếu thu đang nằm trong tab Tiền đã về."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ncc import _cong_ty_doc
	from vagabond import thu_tien as tt
	kiem_doc_o("CN", _kiem_quyen_cong_no)
	cty = _cong_ty_doc_cn() or _cong_ty_doc()
	rows = tt.phieu_thu_nhap(cac_si=[hoa_don], cong_ty=cty)
	p = next((r for r in rows if r["pe"] == phieu and r["da_xac_minh"]), None)
	if not p:
		frappe.throw("Phiếu thu không thuộc công nợ đang xem.", frappe.PermissionError)
	hds = frappe.get_all("Sales Invoice", filters={"name": ["in", [h for h, _ in p["hd"]]],
		"company": cty, "customer": p["khach"]}, pluck="name", limit_page_length=0)
	if hoa_don not in hds or set(hds) != {h for h, _ in p["hd"]}:
		frappe.throw("Hoá đơn không thuộc khách và công ty của phiếu thu.", frappe.PermissionError)
	f = frappe.get_doc("File", tep)
	if (f.attached_to_doctype != "Payment Entry" or f.attached_to_name != phieu
			or f.attached_to_field != "vgb_thu_unc" or f.file_url not in p["tep_unc"]):
		frappe.throw("Tệp không thuộc phiếu thu đang xem.", frappe.PermissionError)
	frappe.local.response.filename = f.file_name
	frappe.local.response.filecontent = f.get_content()
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "attachment"


def _phieu_html_doc(name):
	"""Bản đọc nội bộ, không dựng QR hoặc đường nhận tiền của khách."""
	d = xem_phieu(name)
	esc = frappe.utils.escape_html
	return '<h2>Phiếu đề nghị thanh toán %s</h2><p>%s</p><table>%s</table><p>Tổng: %s</p>' % (
		esc(d["ma_phieu"]), esc(d["ten_khach"] or d["khach"]),
		"".join('<tr><td>%s</td><td>%s</td></tr>' % (esc(r["hoa_don"]), _tien_vn(r["so_tien"])) for r in d["dong"]),
		_tien_vn(d["tong_tien"]))
