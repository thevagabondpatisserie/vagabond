"""v955 Lịch tự chạy mỗi tuần: lặp lịch người toàn thời gian, nhắc, mời, gửi, thiếu mới báo.

Anh Việt chốt 22/12/2026 ("Tự lo hết, quản lý xử chỗ thiếu", "Đừng gây thêm việc cho quản lý"). Bật theo từng
bộ phận đã bật Nhân viên tự lo lịch, mặc định TẮT. Người phụ trách chọn ngày giờ gửi một lần; mọi mốc khác
tính lùi từ đó. Mỗi bước chạy đúng một lần cho mỗi bộ phận mỗi tuần, ghi ở doctype Vagabond Tuan Lich.
Không đụng lịch người phụ trách đã xếp tay, không đụng cách tính công.
"""

import datetime

import frappe

from vagabond import bo_phan_chung
from vagabond import cham_cong as cc
from vagabond import tu_lo_lich as tl

DT = "Vagabond Tuan Lich"
BUOC = ("lap", "nhac", "moi", "gui")
TEN_BUOC = {"lap": "Lặp lịch tuần trước", "nhac": "Nhắc người chưa có ca", "moi": "Mời người còn rảnh", "gui": "Gửi lịch"}
GIO_MOI = 18
NGHI_GIUA_CA = 12   # giờ nghỉ tối thiểu nên có giữa hai ca khi máy chọn người dời ca
TOAN_TG = "Toàn thời gian"
DU_NGUOI = "Ca này đã đủ người hoặc đã qua. Mở lại màn để xem chỗ còn thiếu."


# ------------------------------------------------------------- thuần

def cai_dat_chay(cd, bo_phan):
	"""THUẦN: (thứ gửi 0 tới 6, giờ gửi) của bộ phận đang bật lịch tự chạy; chưa bật thì None."""
	v = (cd.get("bo_phan") or {}).get(bo_phan) or {}
	if not int(v.get("tu_lo") or 0) or not int(v.get("tu_chay") or 0):
		return None
	thu = v.get("gui_thu")
	return cc.GUI_THU if thu is None else int(thu), v.get("gui_gio") or cc.GUI_GIO


def moc_gio(tuan, thu, gio):
	"""THUẦN: giờ chạy từng bước cho lịch của tuần bắt đầu ngày tuan (gửi trong tuần liền trước)."""
	p = cc.phut(gio)
	gui = datetime.datetime.combine(tuan - datetime.timedelta(days=7 - thu), datetime.time(p // 60, p % 60))
	return {"lap": gui - datetime.timedelta(days=3), "nhac": gui - datetime.timedelta(days=2),
		"moi": datetime.datetime.combine(gui.date() - datetime.timedelta(days=1), datetime.time(GIO_MOI, 0)), "gui": gui}


def buoc_can(moc, da, bay_gio):
	"""THUẦN: các bước phải chạy lúc này. da: các bước đã chạy.
	- Bước đứng trước bước đã chạy thì thôi, không chạy ngược.
	- Bật muộn: chỉ lặp lịch và bước nhắc, mời gần nhất, không dồn nhiều tin một lúc.
	- Bật sau giờ gửi của tuần này thì để tuần sau, không gửi ngay một lịch chưa ai kịp xem."""
	if not da and bay_gio >= moc["gui"]:
		return []
	xong = max([BUOC.index(b) for b in da] or [-1])
	den = [b for i, b in enumerate(BUOC) if i > xong and bay_gio >= moc[b]]
	if "gui" in den:
		return [b for b in den if b in ("lap", "gui")]
	return [b for b in den if not (b == "nhac" and "moi" in den)]


def chu_tuan(tuan):
	return "%s - %s" % (tuan.strftime("%d/%m"), (tuan + datetime.timedelta(days=6)).strftime("%d/%m"))


def chu_cho(ds, n=3):
	"""THUẦN: "Part Tối Thứ Năm 31/12 thiếu 1; ... và 2 chỗ nữa" cho tin báo."""
	dau = "; ".join("%s %s thiếu %d" % (x["ten_ca"], x["ten_ngay"], x["thieu"]) for x in ds[:n])
	con = sum(x["thieu"] for x in ds[n:])
	return dau + ("; và %d chỗ nữa" % con if con else "")


# ------------------------------------------------------------- đọc

def cho_trong(cd, bo_phan, tuan):
	"""Các ca còn thiếu người trong tuần. Chỉ tính ca, điểm mà bộ phận đang thật sự dùng (có người làm tuần
	trước hoặc tuần này): ca khai chung cho mọi điểm không bị báo thiếu ở điểm bộ phận không làm."""
	ds = cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tuan - datetime.timedelta(days=7), tuan + datetime.timedelta(days=6)]],
		"trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0})
	nghi = cc.ma_nghi(ds)
	dung, co = set(), {}
	for r in ds:
		dung.add((r.ca, r.diem or ""))
		if r.name not in nghi:
			k = (cc.ngay(r.ngay), r.ca, r.diem or "")
			co[k] = co.get(k, 0) + 1
	khai = {c["ma"]: c for c in cd["ca"]}
	ra = []
	for i in range(7):
		d = tuan + datetime.timedelta(days=i)
		for o in cc.lua_chon_dang_ky(cd, bo_phan):
			c = khai[o["ca"]]
			thieu = cc.so_nguoi_ca(cd, bo_phan, c)[0] - co.get((d, o["ca"], o["diem"] or ""), 0)
			if thieu > 0 and (o["ca"], o["diem"] or "") in dung:
				ra.append({"ngay": str(d), "ten_ngay": cc.ten_ngay(d), "ca": o["ca"], "diem": o["diem"] or "", "ten_ca": c["ten"], "ten_diem": o.get("ten_diem") or "",
					"gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c.get("nghi_giua"), "thieu": thieu})
	return ra


def nguoi_ranh(cd, bo_phan, tuan, ds_cho):
	"""([người, số giờ đã có, các chỗ nhận được]) của bộ phận, người ít giờ đứng trước. Cùng luật với tự nhận ca:
	hôm đó chưa có ca, không nghỉ. Không chặn theo giờ tuần (v1008)."""
	nv = cc._nhan_vien_bp(bo_phan)
	ma = [n["nhan_vien"] for n in nv]
	den = tuan + datetime.timedelta(days=6)
	lich, nghi = tl._lich(ma, tuan, den), tl._nghi(tuan, den, ma)
	ra = []
	for n in nv:
		cua = lich[n["nhan_vien"]]
		ra.append({"nhan_vien": n["nhan_vien"], "ho_ten": n["ho_ten"], "loai_nv": n["loai_nv"], "phut": tl.phut_tuan(cua, tuan),
			"co_ca": any(tuan <= cc.ngay(r["ngay"]) <= den for r in cua),
			"nhan_duoc": [x for x in ds_cho if not tl.ly_do_khong_nhan(x, cua, nghi.get(n["nhan_vien"]))]})
	return sorted(ra, key=lambda x: (x["phut"], x["ho_ten"]))


def _khoa_ma(bo_phan, tuan):
	return "%s|%s" % (tuan, bo_phan)


def _da_chay(r):
	return [b for b in BUOC if r and r.get(b + "_luc")]


def _dong_tuan(ds_bp, tuan):
	cot = ["name", "bo_phan", "tuan"] + [b + x for b in BUOC for x in ("_luc", "_so")]
	return {r.bo_phan: r for r in frappe.get_all(DT, filters={"name": ["in", [_khoa_ma(b, tuan) for b in ds_bp] or [""]]}, fields=cot, limit_page_length=0)}


def _cho_con_kip(cd, ds):
	"""Các chỗ nhân viên còn tự nhận được: chưa quá hạn nhận ca của Cài đặt."""
	if not cd["dang_ky_ca"]:
		return []
	som = cc._hom_nay() + datetime.timedelta(days=int(cd["dang_ky_truoc_ngay"] or 0))
	return [x for x in ds if cc.ngay(x["ngay"]) >= som]


def cho_xep_lich(cd, ds_xem, ds_duoc, tuan, diem, pv):
	"""Phần thêm của màn Xếp lịch. tu_chay: từng bộ phận đang xem, hệ thống đã làm tới đâu và còn chỗ nào thiếu
	sau khi gửi. thieu_sau: đang xem tuần này mà tuần sau đã gửi còn thiếu thì chỉ đường tới đúng chỗ."""
	from vagabond.onboard import _ten_bp
	hn = cc._hom_nay()
	bat = {b: cai_dat_chay(cd, b) for b in set(ds_xem) | set(ds_duoc)}
	ra, sau = [], []
	mot = datetime.timedelta(days=7)
	if tuan > cc.dau_tuan(hn) - mot:
		dong = _dong_tuan([b for b in ds_xem if bat[b]], tuan)
		for b in ds_xem:
			r = dong.get(b)
			if not bat[b] or (tuan > cc.dau_tuan(hn) + mot and not r):
				continue
			if tuan == cc.dau_tuan(hn) and not r:
				continue
			moc, da = moc_gio(tuan, *bat[b]), _da_chay(r)
			cuoi = max([BUOC.index(x) for x in da] or [-1])
			con_thieu = [x for x in cho_trong(cd, b, tuan) if cc.ngay(x["ngay"]) >= hn and (not diem or x["diem"] in ("", diem))] if "gui" in da else []
			ra.append({"bo_phan": b, "ten": _ten_bp(b), "da_gui": 1 if "gui" in da else 0, "thieu": con_thieu,
				"buoc": [{"k": k, "ten": TEN_BUOC[k], "luc": "%s, %s" % (cc.ten_ngay(moc[k]), moc[k].strftime("%H:%M")), "so": int(r.get(k + "_so") or 0) if r else 0,
					"tt": "xong" if k in da else "bo_qua" if i < cuoi else "cho"} for i, k in enumerate(BUOC)]})
	if tuan == cc.dau_tuan(hn):
		ds = [b for b in ds_duoc if bat[b]]
		for b, r in _dong_tuan(ds, tuan + mot).items():
			if "gui" not in _da_chay(r):
				continue
			dem = {}
			for x in cho_trong(cd, b, tuan + mot):
				if cc._trong_pham_vi({"bo_phan": b, "diem": x["diem"]}, pv):
					dem[x["diem"]] = dem.get(x["diem"], 0) + x["thieu"]
			sau += [{"bo_phan": b, "ten": _ten_bp(b), "diem": d, "so": n} for d, n in sorted(dem.items())]
	return {"tu_chay": ra, "thieu_sau": sau}


# ------------------------------------------------------------- các bước

def _lap(cd, bo_phan, tuan):
	"""Người toàn thời gian lặp lại lịch tuần trước thành Nháp. Ca đã nhường thì lặp cho người chủ ca đầu tiên.
	Ngày đã có ca, đã duyệt nghỉ, ca đã đủ người, không còn dùng hoặc quá giờ chuẩn tuần thì bỏ. Rồi dời ca chỗ dư sang chỗ trống (_can_bang). Trả (số ca đã lặp, tin phải báo)."""
	nv = {n["nhan_vien"]: frappe._dict(n) for n in cc._nhan_vien_bp(bo_phan) if n["loai_nv"] == TOAN_TG}
	khai, lc = {c["ma"]: c for c in cd["ca"]}, cc.lua_chon_dang_ky(cd, bo_phan)
	toi_da, mot = tl.cai_dat_bp(cd, bo_phan)[1], datetime.timedelta(days=7)
	nghi = tl._nghi(tuan, tuan + datetime.timedelta(days=6), list(nv))
	da_lap = []
	for r in cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tuan - mot, tuan - datetime.timedelta(days=1)]], "trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0}):
		ai = nv.get(r.chu_ca or r.nhuong_tu or r.nhan_vien)
		if not ai or not any(o["ca"] == r.ca and (not r.diem or o["diem"] == r.diem) for o in lc):
			continue
		c, d = khai[r.ca], cc.ngay(r.ngay) + mot
		moi = {"ngay": d, "gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c["nghi_giua"]}
		if tl.ly_do_khong_nhan(moi, tl._lich_khoa(ai.nhan_vien, d), nghi.get(ai.nhan_vien), toi_da):
			continue
		# Quản lý đã xếp tay hoặc đồng nghiệp đã tự nhận đủ chỗ thì không thêm người thứ hai. 0 là ca chưa khai số người.
		het = cc.so_nguoi_ca(cd, bo_phan, c)[1]
		# Bộ phận không cần ca này (không chọn ca, hoặc tối đa 0) thì không tự lặp; người phụ trách xếp tay từng tuần (Codex #960).
		if not het and cc.co_so_rieng(cd, bo_phan):
			continue
		if het and tl.so_dung_ca(d, bo_phan, c["ma"], r.diem) >= het:
			continue
		da_lap.append({"ma": cc.dong_moi(d, ai, c, r.diem, cc.NHAP).name, "ngay": d, "ai": ai, "ca": c["ma"], "diem": r.diem or ""})
	_can_bang(cd, bo_phan, tuan, da_lap, nghi, toi_da)
	return len(da_lap), []


def nghi_ngan(x, ds):
	"""THUẦN: nhận chỗ x thì có hai ca cách nhau dưới NGHI_GIUA_CA giờ không (đóng cửa tối, mở cửa sáng hôm sau)."""
	a, b = cc.khung_ca(x["ngay"], x["gio_vao"], x["gio_ra"])
	for r in ds:
		c, d = cc.khung_ca(r["ngay"], r["gio_vao"], r["gio_ra"]) if not r.get("nghi_ca") else (None, None)
		if c and max(a - d, c - b) < datetime.timedelta(hours=NGHI_GIUA_CA):
			return True
	return False


def _can_bang(cd, bo_phan, tuan, da_lap, nghi, toi_da):
	"""v1008 (anh Việt 24/12/2026: "Lại còn bắt quản lý đi dời 2 ca nữa"): ca trống mà ca khác dư người thì
	chuyển một người từ ca dư sang. Chỉ đụng dòng Nháp máy vừa lặp trong lượt này, không đụng ca xếp tay; cùng
	điểm, vẫn đúng luật nhận ca nên không ai thêm giờ. Ưu tiên người không phải làm hai ca sát nhau, cùng loại
	ca, ngày gần nhất. Không ai chuyển được thì để trống cho nhân viên tự nhận."""
	khai = {c["ma"]: c for c in cd["ca"]}
	for x in cho_trong(cd, bo_phan, tuan):
		d = cc.ngay(x["ngay"])
		# cho_trong đọc thường: có người vừa tự nhận ca này thì số đó đã cũ. Đếm lại bằng phép đọc có khoá trước mỗi lần chuyển (Codex #980).
		while tl.so_dung_ca(d, bo_phan, x["ca"], x["diem"]) < cc.so_nguoi_ca(cd, bo_phan, khai[x["ca"]])[0]:
			ung = []
			for y in da_lap:
				if y["diem"] != x["diem"] or tl.so_dung_ca(y["ngay"], bo_phan, y["ca"], y["diem"]) <= cc.so_nguoi_ca(cd, bo_phan, khai[y["ca"]])[0]:
					continue
				lich = [r for r in tl._lich_khoa(y["ai"].nhan_vien, d) if r.get("ma") != y["ma"]]
				if not tl.ly_do_khong_nhan(x, lich, nghi.get(y["ai"].nhan_vien), toi_da):
					ung.append(((nghi_ngan(x, lich), y["ca"] != x["ca"], abs((y["ngay"] - d).days), str(y["ngay"]), y["ai"].nhan_vien), y))
			if not ung:
				break
			y = min(ung, key=lambda u: u[0])[1]
			frappe.delete_doc(cc.DT_LICH, y["ma"], ignore_permissions=True, force=True)
			y.update({"ma": cc.dong_moi(d, y["ai"], khai[x["ca"]], x["diem"], cc.NHAP).name, "ngay": d, "ca": x["ca"]})


def _nhac(cd, bo_phan, tuan):
	"""Nhắc người chưa có ca nào trong tuần mà còn chỗ nhận được."""
	ds = [x for x in nguoi_ranh(cd, bo_phan, tuan, _cho_con_kip(cd, cho_trong(cd, bo_phan, tuan))) if not x["co_ca"] and x["nhan_duoc"]]
	return len(ds), [([x["nhan_vien"]], "Bạn chưa có ca tuần %s" % chu_tuan(tuan), "Còn %d ca bạn nhận được. Mở Đăng ký ca, bấm Nhận ca là vào lịch luôn." % len(x["nhan_duoc"])) for x in ds]


def _moi(cd, bo_phan, tuan):
	"""Mời mọi người còn nhận được một trong các chỗ trống, kể cả người đã có ca ngày khác."""
	ds = [x for x in nguoi_ranh(cd, bo_phan, tuan, _cho_con_kip(cd, cho_trong(cd, bo_phan, tuan))) if x["nhan_duoc"]]
	return len(ds), [([x["nhan_vien"]], "Tuần %s còn ca trống" % chu_tuan(tuan), "%s. Mở Đăng ký ca để nhận." % chu_cho(x["nhan_duoc"], 2)) for x in ds]


def _gui(cd, bo_phan, tuan):
	"""Nháp thành Đã gửi, báo người có ca; còn thiếu mới báo người phụ trách."""
	ds = cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tuan, tuan + datetime.timedelta(days=6)]], "trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0})
	n = cc.gui_dong([r for r in ds if r.trang_thai == cc.NHAP])
	tin = [(sorted({r.nhan_vien for r in ds}), "Đã có lịch tuần %s" % chu_tuan(tuan), "Mở Lịch làm việc để xem ca của bạn.", "/bep/lich-lam-viec")]
	thieu = cho_trong(cd, bo_phan, tuan)
	if thieu:
		nguoi = sorted({u for x in thieu for u in tl.phu_trach_cua(cd, {"bo_phan": bo_phan, "diem": x["diem"]})})
		tin.append((None, "Tuần %s còn %d chỗ chưa ai nhận" % (chu_tuan(tuan), sum(x["thieu"] for x in thieu)), chu_cho(thieu) + ". Mở Xếp lịch để chọn người.", "/bep/xep-lich", nguoi))
	return n, tin


LAM = {"lap": _lap, "nhac": _nhac, "moi": _moi, "gui": _gui}


def _ban_tin(bo_phan, tuan, tin):
	for t in tin:
		tl._bao(t[4] if len(t) > 4 else tl._tai_khoan(t[0]), t[1], t[2], t[3] if len(t) > 3 else "/bep/dang-ky-ca", "lich-%s" % _khoa_ma(bo_phan, tuan))


def _mot_bo_phan(cd, bo_phan, tuan, bay_gio):
	"""Khoá bộ phận rồi mới đọc các bước đã chạy: hai lượt việc nền chồng nhau không lặp lịch hai lần."""
	bo_phan_chung.khoa(bo_phan)
	ma, moc = _khoa_ma(bo_phan, tuan), moc_gio(tuan, *cai_dat_chay(cd, bo_phan))
	r = frappe.db.sql("select name, lap_luc, nhac_luc, moi_luc, gui_luc from `tab" + DT + "` where name=%s for update", (ma,), as_dict=True)
	viec = buoc_can(moc, _da_chay(r[0] if r else None), bay_gio)
	if not viec:
		return [], []
	if not r:
		frappe.get_doc({"doctype": DT, "khoa": ma, "bo_phan": bo_phan, "tuan": tuan}).insert(ignore_permissions=True)
	tin = []
	for b in viec:
		n, t = LAM[b](cd, bo_phan, tuan)
		tin += t
		frappe.db.set_value(DT, ma, {b + "_luc": bay_gio, b + "_so": n})
	return viec, tin


def chay(chi_bp=None, bay_gio=None):
	"""Việc nền 15 phút một lần. chi_bp: ca bench chỉ đưa bộ phận của ca, không đụng bộ phận thật."""
	bg = cc.luc(bay_gio) or cc._bay_gio()
	tuan = cc.dau_tuan(bg.date()) + datetime.timedelta(days=7)
	cd, ra = cc._cd(), {}
	bat = [bp for bp in cd.get("bo_phan") or {} if cai_dat_chay(cd, bp) and (chi_bp is None or bp in chi_bp)]
	con_dung = bo_phan_chung.ma_hop_le() if bat else {}
	for bp in sorted(b for b in bat if b in con_dung):
		if not buoc_can(moc_gio(tuan, *cai_dat_chay(cd, bp)), _da_chay(_dong_tuan([bp], tuan).get(bp)), bg):
			continue
		frappe.db.savepoint("vgb_lich_chay")
		try:
			viec, tin = _mot_bo_phan(cd, bp, tuan, bg)
		except Exception:
			# Một bộ phận hỏng không chặn bộ phận khác; lượt sau chạy lại bước chưa xong.
			frappe.db.rollback(save_point="vgb_lich_chay")
			frappe.log_error(title="Lịch tự chạy hỏng: %s" % bp, message=frappe.get_traceback())
			continue
		_ban_tin(bp, tuan, tin)
		if viec:
			ra[bp] = viec
		if not frappe.flags.get("vagabond_kiem_that"):
			frappe.db.commit()
	return ra


# ------------------------------------------------------------- người phụ trách xử chỗ thiếu

def _cho_cua(cd, bo_phan, ngay_ca, ca, diem):
	d = cc.ngay(ngay_ca)
	x = next((x for x in cho_trong(cd, bo_phan, cc.dau_tuan(d)) if (x["ngay"], x["ca"], x["diem"]) == (str(d), ca, diem or "")), None) if d and d >= cc._hom_nay() else None
	if not x:
		frappe.throw(DU_NGUOI)
	return d, x


@frappe.whitelist()
def nguoi_cho(bo_phan=None, ngay_ca=None, ca=None, diem=None):
	"""Người nhận được một chỗ còn thiếu, người ít giờ tuần đó đứng trước."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSXL", lambda: None)
	cc._kiem_quan_ly("xep_lich")
	cc._kiem_pham_vi_xep(diem, bo_phan)
	cd = cc._cd()
	d, x = _cho_cua(cd, bo_phan, ngay_ca, ca, diem)
	return [{"nhan_vien": n["nhan_vien"], "ho_ten": n["ho_ten"], "loai_nv": n["loai_nv"], "gio": tl.chu_gio(n["phut"])}
		for n in nguoi_ranh(cd, bo_phan, cc.dau_tuan(d), [x]) if n["nhan_duoc"]]


@frappe.whitelist(methods=["POST"])
def xep_vao(bo_phan=None, ngay_ca=None, ca=None, diem=None, nhan_vien=None):
	"""Xếp một người vào chỗ còn thiếu: vào lịch Đã gửi luôn và báo người đó, không phải gửi lại cả tuần."""
	cc._kiem_quan_ly("xep_lich")
	cc._kiem_pham_vi_xep(diem, bo_phan)
	cd = cc._cd()
	bo_phan_chung.khoa(bo_phan)
	d, x = _cho_cua(cd, bo_phan, ngay_ca, ca, diem)
	# Đếm lại bằng phép đọc có khoá: người khác vừa lấp chỗ này thì phép đọc thường vẫn thấy còn trống.
	if tl.so_dung_ca(d, bo_phan, ca, x["diem"]) >= cc.so_nguoi_ca(cd, bo_phan, next(c for c in cd["ca"] if c["ma"] == ca))[0]:
		frappe.throw(DU_NGUOI)
	if nhan_vien not in [n["nhan_vien"] for n in cc._nhan_vien_bp(bo_phan)]:
		frappe.throw("Người này không thuộc bộ phận của ca.")
	loi = tl.ly_do_khong_nhan(x, tl._lich_khoa(nhan_vien, d), tl._nghi(d, d, [nhan_vien]).get(nhan_vien))
	if loi:
		frappe.throw(loi.replace("Bạn đã", "Người này đã").replace("bạn đã", "người này đã").replace("bạn", "người này"))
	ma = cc._xep_them(str(d), ca, nhan_vien, diem)["ma"]
	cc.gui_dong([frappe._dict(name=ma)])
	tl._bao(tl._tai_khoan([nhan_vien]), "Bạn có thêm ca", "%s %s, %s - %s." % (x["ten_ca"], x["ten_ngay"], x["gio_vao"], x["gio_ra"]), "/bep/lich-lam-viec", "them-%s" % ma)
	return {"ma": ma}
