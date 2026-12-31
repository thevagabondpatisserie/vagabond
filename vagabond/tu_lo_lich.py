"""v953 Nhân viên tự lo lịch: tự nhận ca còn thiếu người, tự nhường ca cho đồng nghiệp.

Anh Việt chốt 22/12/2026: nhận ca còn chỗ là vào lịch luôn, nhường ca không ai duyệt, quản lý chỉ xử chỗ
thiếu. Chỉ người hôm đó không có ca mới nhận được. v1008 (anh Việt 24/12/2026: "đủ 48 giờ thì vẫn tự nhận thêm
thì có sao đâu"): bỏ mức chặn theo giờ tuần khi người tự nhận; giờ chuẩn tuần chỉ giữ cho máy đề xuất lịch
(de_xuat_lich). Chưa có người nhận thì ca vẫn là của người cũ; sắp tới giờ mà chưa ai nhận thì
báo người phụ trách. Mặc định TẮT, bật theo từng bộ phận ở Cài đặt chấm công. Không đụng cách tính công.
"""

import datetime

import frappe

from vagabond import bo_phan_chung
from vagabond import cham_cong as cc

BAO_TRUOC_GIO = 24
COT = "name, ngay, nhan_vien, ho_ten, bo_phan, diem, ca, ten_ca, gio_vao, gio_ra, nghi_giua, trang_thai, phat_sinh, vao_luc, ra_luc, nhuong_luc, nhuong_tu, chu_ca"


# ------------------------------------------------------------- thuần

def phut_lam(r):
	"""THUẦN: số phút làm theo giờ ca, trừ nghỉ giữa ca. Ca phát sinh không có giờ ra dự kiến và
	ca đã duyệt nghỉ không đi làm nên tính 0."""
	if int(r.get("phat_sinh") or 0) or r.get("nghi_ca"):
		return 0
	a, b = cc.khung_ca(r["ngay"], r["gio_vao"], r["gio_ra"])
	return max(0, int((b - a).total_seconds() // 60) - int(r.get("nghi_giua") or 0)) if a else 0


def phut_tuan(ds, d, bo=None):
	"""THUẦN: tổng phút đã có lịch trong tuần của ngày d, bỏ dòng bo."""
	bd = cc.dau_tuan(d)
	return sum(phut_lam(r) for r in ds if r.get("ma") != bo and cc.dau_tuan(r["ngay"]) == bd)


def chu_gio(p):
	return ("%.1f" % (p / 60.0)).rstrip("0").rstrip(".").replace(".", ",")


def ly_do_khong_nhan(moi, ds, nghi, toi_da_gio=None):
	"""THUẦN: vì sao một người không nhận được ca moi; rỗng là nhận được. ds: các dòng lịch đang có của người
	đó quanh tuần (không gồm đăng ký, đã huỷ); nghi: các ngày đã được duyệt nghỉ. toi_da_gio: chỉ máy tự xếp
	mới truyền; người tự nhận hoặc người phụ trách chọn thì không chặn theo giờ tuần (v1008)."""
	d = str(cc.ngay(moi["ngay"]))
	if d in {str(x) for x in nghi or []}:
		return "Bạn đã được duyệt nghỉ hoặc đã báo không làm được ngày này."
	khac = [r for r in ds if r.get("ma") != moi.get("ma")]
	if any(str(cc.ngay(r["ngay"])) == d for r in khac):
		return "Hôm đó bạn đã có ca."
	if cc.trung_gio(dict(moi, nhan_vien="x"), [dict(r, nhan_vien="x") for r in khac]):
		return "Trùng giờ với ca qua đêm bạn đã có."
	tong = phut_tuan(khac, d) + phut_lam(moi)
	if toi_da_gio is not None and tong > int(toi_da_gio) * 60:
		return "Nhận thêm là %s giờ tuần này, quá %d giờ." % (chu_gio(tong), int(toi_da_gio))
	return ""


def ly_do_khong_nhuong(r, bay_gio, co_don):
	"""THUẦN: vì sao ca này không nhường, không chuyển được."""
	if r.get("trang_thai") != cc.DA_GUI or int(r.get("phat_sinh") or 0):
		return "Chỉ nhường được ca đã có trong Lịch làm việc."
	if r.get("vao_luc") or r.get("ra_luc"):
		return "Ca này đã có giờ chấm nên không nhường được."
	bd, _kt = cc.khung_ca(r["ngay"], r["gio_vao"], r["gio_ra"])
	if not bd or bd <= bay_gio:
		return "Ca này đã bắt đầu nên không nhường được."
	if co_don:
		return "Ca này đang có đơn xin nghỉ, đi muộn hoặc đổi ca. Huỷ đơn rồi nhường ca."
	return ""


# ------------------------------------------------------------- đọc

def cai_dat_bp(cd, bo_phan):
	"""THUẦN: (đang bật tự lo lịch?, số giờ chuẩn một tuần) của một bộ phận."""
	v = (cd.get("bo_phan") or {}).get(bo_phan) or {}
	gio = v.get("gio_tuan")
	return bool(int(v.get("tu_lo") or 0)), cc.GIO_TUAN if gio is None else int(gio)


def _co_don(ma):
	from vagabond import yeu_cau_ns as yc
	return bool(frappe.db.get_value(yc.DT, {"lich_ca": ma, "trang_thai": ["in", list(yc.DANG_CHO)]}, "name")
		or frappe.db.get_value(yc.DT, {"lich_ca_doi": ma, "trang_thai": ["in", list(yc.DANG_CHO)]}, "name")
		or frappe.db.get_value(yc.DT, {"lich_ca": ma, "trang_thai": yc.DA_DUYET, "loai": ["in", ["nghi", "di_muon", "ve_som"]]}, "name"))


def _kem_nghi(ds):
	nghi = cc.ma_nghi(ds)
	return [dict(r, ma=r.name, nghi_ca=1 if r.name in nghi else 0) for r in ds]


def _lich(nvs, d0, d1):
	"""{nhân viên: [dòng lịch]} từ một ngày trước d0 tới một ngày sau d1 (ca qua đêm)."""
	ra = {n: [] for n in nvs}
	mot = datetime.timedelta(days=1)
	for r in _kem_nghi(cc.dong_lich({"nhan_vien": ["in", list(nvs) or [""]], "ngay": ["between", [d0 - mot, d1 + mot]], "trang_thai": ["in", [cc.NHAP, cc.DA_GUI, cc.CHO_DUYET]]})):
		ra[r["nhan_vien"]].append(r)
	return ra


def _lich_khoa(nv, d):
	"""Khoá người rồi đọc lịch cả tuần của người đó bằng phép đọc có khoá: hai lượt nhận cùng lúc thì lượt
	sau thấy ca lượt trước vừa ghi (đọc thường vẫn thấy bản chụp cũ của giao dịch)."""
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", nv)
	bd = cc.dau_tuan(d)
	return _kem_nghi(frappe.db.sql("select " + COT + " from `tab" + cc.DT_LICH + "` where nhan_vien=%s and ngay between %s and %s and trang_thai in %s for update",
		(nv, bd - datetime.timedelta(days=1), bd + datetime.timedelta(days=7), (cc.NHAP, cc.DA_GUI, cc.CHO_DUYET)), as_dict=True))


def so_dung_ca(d, bo_phan, ca, diem):
	"""Số người thật sự đứng ca, đọc có khoá: gọi SAU khi khoá bộ phận thì thấy cả ca người khác vừa ghi."""
	co = frappe.db.sql("select name from `tab" + cc.DT_LICH + "` where ngay=%s and bo_phan=%s and ca=%s and ifnull(diem, '')=%s and ifnull(phat_sinh, 0)=0 and trang_thai in %s for update",
		(d, bo_phan, ca, diem or "", (cc.NHAP, cc.DA_GUI)), as_dict=True)
	return len(co) - len(cc.ma_nghi(co))


def _nghi(d0, d1, nvs):
	"""Ngày không xếp, không mời nhận ca: đã duyệt nghỉ, hoặc người đó báo không làm được (v1234)."""
	from vagabond import de_xuat_lich
	from vagabond import yeu_cau_ns as yc
	ra = {k: list(v) for k, v in (yc.nghi_trong(d0, d1, nvs) or {}).items()}
	for k, v in de_xuat_lich.ban_trong(d0, d1, nvs).items():
		ra[k] = ra.get(k, []) + v
	return ra


def _dang_mo(r):
	"""Dòng ca đang nhường, cho màn Lịch làm việc của người khác."""
	return {"ma": r.name, "ten_ngay": cc.ten_ngay(r.ngay, cc._hom_nay()), "ten_ca": r.ten_ca or "", "gio": "%s - %s" % (r.gio_vao, r.gio_ra), "diem": r.diem or "", "ho_ten": r.ho_ten or ""}


def cho_dang_ky(hs, cd, bd, lua_chon, lich, nghi, som):
	"""Phần thêm của màn Đăng ký ca khi bộ phận bật tự lo lịch: mỗi ca còn thiếu mấy người và vì sao không nhận được."""
	bat, toi_da = cai_dat_bp(cd, hs.bo_phan)
	if not bat:
		return {"tu_lo": 0}
	so = {c["ma"]: cc.so_nguoi_ca(cd, hs.bo_phan, c) for c in cd["ca"]}
	nghi_c = {c["ma"]: c.get("nghi_giua") for c in cd["ca"]}
	rieng = (cd.get("bo_phan") or {}).get(hs.bo_phan) or {}
	# Ca ngoài danh sách ca riêng của bộ phận: không mời tự nhận, màn không hiện.
	ngoai = {c["ma"] for c in cd["ca"] if cc.co_so_rieng(cd, hs.bo_phan) and rieng.get("ca_can") and c["ma"] not in rieng["ca_can"]}
	kt = bd + datetime.timedelta(days=6)
	co, cua = {}, {}
	ds = cc.dong_lich({"ngay": ["between", [bd, kt]], "bo_phan": hs.bo_phan, "trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0})
	da_nghi = cc.ma_nghi(ds)
	for r in ds:
		k = "%s#%s|%s" % (r.ngay, r.ca or "", r.diem or "")
		co[k] = co.get(k, 0) + (0 if r.name in da_nghi else 1)
		if r.nhan_vien == hs.nhan_vien and r.trang_thai == cc.DA_GUI:
			cua[k] = {"ma": r.name, "nhuong": 1 if r.nhuong_luc else 0}
	bg = cc._bay_gio()
	cho = {}
	for i in range(7):
		d = bd + datetime.timedelta(days=i)
		for o in lua_chon:
			k = "%s#%s" % (d, o["k"])
			moi = {"ngay": d, "gio_vao": o["vao"], "gio_ra": o["ra"], "nghi_giua": nghi_c.get(o["ca"])}
			ly = "Quá hạn nhận ca." if d < som or cc.khung_ca(d, o["vao"], o["ra"])[0] <= bg else ly_do_khong_nhan(moi, lich, nghi)
			cho[k] = {"thieu": max(0, so[o["ca"]][0] - co.get(k, 0)), "con": max(0, so[o["ca"]][1] - co.get(k, 0)), "mo": 1 if so[o["ca"]][1] else 0, "ngoai": 1 if o["ca"] in ngoai else 0, "ly_do": ly, "cua_toi": cua.get(k)}
	return {"tu_lo": 1, "gio_toi_da": toi_da, "gio_tuan": chu_gio(phut_tuan(lich, bd)), "cho": cho}


def cho_lich_toi(hs, cd, tu, den, hn):
	"""Phần thêm của màn Lịch làm việc: ca đồng nghiệp đang nhường mà mình nhận được, ca mình đã nhường xong."""
	bat = cai_dat_bp(cd, hs.bo_phan)[0]
	# Ca qua nhiều tay (A nhường B, B nhường C): cả người chủ ca và người nhường gần nhất đều thấy đã có người nhận.
	da = {r.name: r for o in ("chu_ca", "nhuong_tu") for r in cc.dong_lich({o: hs.nhan_vien, "ngay": ["between", [max(tu, hn), den]], "trang_thai": cc.DA_GUI}) if r.nhan_vien != hs.nhan_vien}
	xong = [dict(_dang_mo(r)) for r in sorted(da.values(), key=lambda r: (str(r.ngay), str(r.gio_vao)))]
	if not bat:
		return {"tu_lo": 0, "ca_moi": [], "da_nhuong": xong}
	mo = [r for r in cc.dong_lich({"bo_phan": hs.bo_phan, "ngay": [">=", hn], "nhuong_luc": ["is", "set"], "trang_thai": cc.DA_GUI})
		if r.nhan_vien != hs.nhan_vien and not ly_do_khong_nhuong(r, cc._bay_gio(), False)]
	ra = []
	if mo:
		d1 = max(cc.ngay(r.ngay) for r in mo) + datetime.timedelta(days=6)
		lich = _lich([hs.nhan_vien], cc.dau_tuan(hn), d1)[hs.nhan_vien]
		nghi = _nghi(hn, d1, [hs.nhan_vien]).get(hs.nhan_vien) or []
		for r in mo:
			moi = dict(r, ma=r.name)
			if not ly_do_khong_nhan(moi, lich, nghi):
				ra.append(dict(_dang_mo(r), gio_sau=chu_gio(phut_tuan(lich, r.ngay) + phut_lam(moi))))
	return {"tu_lo": 1, "ca_moi": ra, "da_nhuong": xong}


def nguoi_nhan_duoc(r):
	"""Đồng nghiệp cùng bộ phận nhận được ca đang nhường, người ít giờ tuần đó đứng trước."""
	nv = [n for n in cc._nhan_vien_bp(r.bo_phan) if n["nhan_vien"] != r.nhan_vien]
	ma = [n["nhan_vien"] for n in nv]
	bd = cc.dau_tuan(r.ngay)
	lich, nghi = _lich(ma, bd, bd + datetime.timedelta(days=6)), _nghi(cc.ngay(r.ngay), cc.ngay(r.ngay), ma)
	ds = [n for n in nv if not ly_do_khong_nhan(dict(r, ma=r.name), lich[n["nhan_vien"]], nghi.get(n["nhan_vien"]))]
	return sorted(ds, key=lambda n: (phut_tuan(lich[n["nhan_vien"]], r.ngay), n["ho_ten"]))


# ------------------------------------------------------------- báo

def _bao(nguoi, tieu_de, than, duong, khoa):
	"""Chuông trên app, sau khi ghi xong. Không bao giờ làm hỏng thao tác."""
	from vagabond import thong_bao
	for u in sorted({x for x in nguoi if x and x != frappe.session.user}):
		frappe.db.after_commit.add(lambda u=u: thong_bao.gui(u, tieu_de, than[:240], duong, khoa))


def _tai_khoan(nvs):
	from vagabond import ho_so_nhan_su as hs_m
	return frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", list(nvs) or [""]], "nguoi_dung": ["is", "set"]}, pluck="nguoi_dung")


def phu_trach_cua(cd, r):
	"""THUẦN: tài khoản người phụ trách bộ phận của ca; chưa chọn ai thì người phụ trách điểm làm."""
	ds = list(((cd.get("bo_phan") or {}).get(r.get("bo_phan")) or {}).get("phu_trach") or [])
	return ds or [d["phu_trach"] for d in cd.get("diem") or [] if d["ma"] == r.get("diem") and d.get("phu_trach")]


def _chu_ca(r):
	return "%s %s, %s - %s" % (r.ten_ca or "Ca", cc.ten_ngay(r.ngay), r.gio_vao, r.gio_ra)


def _bao_phu_trach(cd, r, vi_sao):
	_bao(phu_trach_cua(cd, r), "Ca nhường chưa có người nhận", "%s của %s. %s" % (_chu_ca(r), r.ho_ten, vi_sao), "/bep/xep-lich", "nhuong-%s" % r.name)


# ------------------------------------------------------------- ghi

def _toi_bat():
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản này chưa nối với hồ sơ nhân viên.")
	cd = cc._cd()
	return hs, cd, cai_dat_bp(cd, hs.bo_phan)[0]


def _doc_khoa(ma):
	r = frappe.db.sql("select " + COT + " from `tab" + cc.DT_LICH + "` where name=%s for update", (ma or "",), as_dict=True)
	if not r:
		frappe.throw("Ca này không còn trong lịch. Mở lại màn để xem lịch mới.")
	return r[0]


def _ghi_vet(ma, chu):
	"""Vết ai nhường, ai nhận, giữ trên dòng lịch để người phụ trách tra lại."""
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": cc.DT_LICH, "reference_name": ma, "content": chu}).insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def nhan_ca(ngay_ca=None, k=None):
	"""Nhận một ca còn thiếu người: vào lịch luôn (Đã gửi), không chờ duyệt. Khoá bộ phận rồi mới đếm chỗ."""
	hs, cd, bat = _toi_bat()
	if not bat or not cd["dang_ky_ca"]:
		frappe.throw("Bộ phận của bạn chưa mở tự nhận ca. Hỏi người phụ trách.")
	d = cc.ngay(ngay_ca)
	o = next((x for x in cc.lua_chon_dang_ky(cd, hs.bo_phan) if x["k"] == k), None)
	if not d or not o:
		frappe.throw("Ca này không còn trong danh sách. Mở lại màn rồi chọn lại.")
	c = next(x for x in cd["ca"] if x["ma"] == o["ca"])
	if d < cc._hom_nay() + datetime.timedelta(days=int(cd["dang_ky_truoc_ngay"] or 0)) or cc.khung_ca(d, c["vao"], c["ra"])[0] <= cc._bay_gio():
		frappe.throw("Đã quá hạn nhận ca này.")
	bo_phan_chung.khoa(hs.bo_phan)
	if so_dung_ca(d, hs.bo_phan, c["ma"], o["diem"]) >= cc.so_nguoi_ca(cd, hs.bo_phan, c)[1]:
		frappe.throw("Ca này đã đủ người. Chọn ca khác.")
	moi = {"ngay": d, "gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c["nghi_giua"]}
	loi = ly_do_khong_nhan(moi, _lich_khoa(hs.nhan_vien, d), _nghi(d, d, [hs.nhan_vien]).get(hs.nhan_vien))
	if loi:
		frappe.throw(loi)
	# Đăng ký cũ của đúng ca này (gửi trước khi bộ phận bật tự lo lịch) nay vào lịch thì bỏ, không để hai dòng.
	for r in cc.dong_lich({"nhan_vien": hs.nhan_vien, "ngay": d, "ca": c["ma"], "trang_thai": cc.DANG_KY}):
		if (r.diem or "") == (o["diem"] or ""):
			frappe.delete_doc(cc.DT_LICH, r.name, ignore_permissions=True, force=True)
	doc = cc.dong_moi(d, hs, c, o["diem"], cc.DA_GUI)
	frappe.db.set_value(cc.DT_LICH, doc.name, "da_xem", 1, update_modified=False)  # tự mình nhận thì không nhắc xem
	return {"ma": doc.name}


@frappe.whitelist(methods=["POST"])
def nhuong_ca(ma=None):
	"""Nhường một ca của mình: ca vẫn là của mình tới khi có người nhận. Báo đồng nghiệp nhận được."""
	hs, cd, bat = _toi_bat()
	if not bat:
		frappe.throw("Bộ phận của bạn chưa mở nhường ca. Dùng Nhờ làm thay hoặc hỏi người phụ trách.")
	r = _doc_khoa(ma)
	if r.nhan_vien != hs.nhan_vien:
		frappe.throw("Không thấy ca của bạn.", frappe.PermissionError)
	if r.bo_phan != hs.bo_phan:
		frappe.throw("Ca này thuộc bộ phận cũ của bạn. Báo người phụ trách.")
	loi = ly_do_khong_nhuong(r, cc._bay_gio(), _co_don(r.name))
	if loi:
		frappe.throw(loi)
	ds = nguoi_nhan_duoc(r)
	if r.nhuong_luc:
		return {"moi": len(ds)}
	frappe.db.set_value(cc.DT_LICH, r.name, {"nhuong_luc": cc._bay_gio(), "nhuong_bao": 0 if ds else 1})
	_ghi_vet(r.name, "%s nhường ca." % hs.ho_ten)
	if ds:
		_bao(_tai_khoan([n["nhan_vien"] for n in ds]), "Có ca đang nhường", "%s nhường %s. Ai bấm nhận trước thì ca chuyển sang người đó." % (hs.ho_ten, _chu_ca(r)), "/bep/lich-lam-viec", "nhuong-%s" % r.name)
	else:
		_bao_phu_trach(cd, r, "Hôm đó cả bộ phận đều đã có ca hoặc nghỉ.")
	return {"moi": len(ds)}


@frappe.whitelist(methods=["POST"])
def thoi_nhuong(ma=None):
	"""Không nhường nữa. Đã có người nhận thì báo, không lấy lại được."""
	hs = cc.toi()
	r = _doc_khoa(ma)
	if not hs or r.nhan_vien != hs.nhan_vien or r.trang_thai != cc.DA_GUI:
		frappe.throw("Ca này đã có người nhận hoặc không còn trong lịch của bạn.")
	frappe.db.set_value(cc.DT_LICH, r.name, {"nhuong_luc": None, "nhuong_bao": 0})
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def nhan_nhuong(ma=None):
	"""Nhận ca đồng nghiệp đang nhường: ca chuyển sang mình luôn. Hai người bấm cùng lúc thì người sau được báo."""
	hs, cd, bat = _toi_bat()
	# Khoá bộ phận trước như nhan_ca: hai người nhận chéo ca của nhau không khoá vòng nhau.
	bo_phan_chung.khoa(hs.bo_phan)
	r = _doc_khoa(ma)
	if not r.nhuong_luc or r.trang_thai != cc.DA_GUI:
		frappe.throw("Ca này đã có người khác nhận hoặc không còn nhường.")
	if r.nhan_vien == hs.nhan_vien:
		frappe.throw("Đây là ca của bạn. Muốn giữ lại thì bấm Thôi nhường.")
	if not bat or r.bo_phan != hs.bo_phan:
		frappe.throw("Chỉ người cùng bộ phận nhận được ca này.", frappe.PermissionError)
	loi = ly_do_khong_nhuong(r, cc._bay_gio(), _co_don(r.name)) or \
		ly_do_khong_nhan(dict(r, ma=r.name), _lich_khoa(hs.nhan_vien, r.ngay), _nghi(cc.ngay(r.ngay), cc.ngay(r.ngay), [hs.nhan_vien]).get(hs.nhan_vien))
	if loi:
		frappe.throw(loi)
	frappe.db.set_value(cc.DT_LICH, r.name, {"nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "loai_nv": hs.loai_nv or "", "nhuong_luc": None, "nhuong_bao": 0, "da_xem": 1,
		"nhuong_tu": r.nhan_vien, "nhuong_tu_ten": r.ho_ten, "chu_ca": r.chu_ca or r.get("nhuong_tu") or r.nhan_vien})
	_ghi_vet(r.name, "%s nhận ca của %s." % (hs.ho_ten, r.ho_ten))
	_bao(_tai_khoan([r.nhan_vien]), "Ca của bạn đã có người nhận", "%s nhận %s." % (hs.ho_ten, _chu_ca(r)), "/bep/lich-lam-viec", "nhuong-%s" % r.name)
	return {"ok": 1}


def bao_chua_ai_nhan(chi_ma=None, bay_gio=None):
	"""Việc nền 15 phút một lần: ca đang nhường còn dưới 24 giờ là bắt đầu mà chưa ai nhận thì báo người phụ
	trách, mỗi ca một lần. chi_ma: ca bench chỉ đưa dòng lịch của ca, không đọc bản ghi thật."""
	bg = cc.luc(bay_gio) or cc._bay_gio()
	han = bg + datetime.timedelta(hours=BAO_TRUOC_GIO)
	cd, n = cc._cd(), 0
	for x in cc.dong_lich({"nhuong_luc": ["is", "set"], "nhuong_bao": 0, "trang_thai": cc.DA_GUI, "ngay": ["between", [bg.date(), han.date()]]}, chi_ma):
		r = _doc_khoa_neu_con(x.name)
		bd = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)[0] if r else None
		if not bd or not bg < bd <= han:
			continue
		frappe.db.set_value(cc.DT_LICH, r.name, "nhuong_bao", 1)
		_bao_phu_trach(cd, r, "Còn dưới %d giờ là tới ca. Xếp người khác hoặc báo người này vẫn đi làm." % BAO_TRUOC_GIO)
		n += 1
	return {"bao": n}


def _doc_khoa_neu_con(ma):
	r = frappe.db.sql("select " + COT + ", nhuong_bao from `tab" + cc.DT_LICH + "` where name=%s for update", (ma,), as_dict=True)
	return r[0] if r and r[0].nhuong_luc and not r[0].nhuong_bao and r[0].trang_thai == cc.DA_GUI else None
