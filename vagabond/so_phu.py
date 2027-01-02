# -*- coding: utf-8 -*-
"""Đối chiếu sổ phụ ngân hàng với giao dịch SePay và sổ cái (v1268, anh Việt 30/12/2026).

Kế toán thả sổ phụ vào màn Nhập sao kê đang có. Máy đọc số dư đầu, cuối kỳ, so từng dòng
với Bank Transaction, so phát sinh với sổ cái, rồi chỉ đúng khoản thiếu hay lệch.

KHÔNG ghi sổ cái ở bất kỳ đâu trong tệp này. Thứ duy nhất được ghi là mốc chốt số dư của
màn Tiền hiện có (tai_chinh.ghi_moc), khi Kế toán bấm. Khoản chênh cũ do kế toán trưởng
quyết cách ghi."""

import re
from bisect import bisect_right
from datetime import date, timedelta

BT = "Bank Transaction"
NHAN_DAU = ("so du dau", "opening balance", "beginning balance", "so du ban dau")
NHAN_CUOI = ("so du cuoi", "closing balance", "ending balance")
GHI_CHU = "Sổ phụ ngân hàng"
MAU = 60  # số dòng mỗi danh sách gửi ra màn
SO_CAP_CHU = 300000  # tối đa chừng này cặp được so chữ mỗi lượt đối chiếu, quá thì ghép theo thứ tự


# ================================================================ THUẦN

def gon_ma(x):
	return re.sub(r"\s+", "", str(x if x is not None else ""))


def ngay_vn(n):
	p = str(n or "")[:10].split("-")
	return "/".join(reversed(p)) if len(p) == 3 else ""


def dong(x):
	return int(round(float(x or 0)))


def cung_tien(d, s):
	return dong(d.get("tien_vao")) == dong(s.get("vao")) and dong(d.get("tien_ra")) == dong(s.get("ra"))


def _chu(x):
	from vagabond.nhap_sao_ke import bo_dau

	return re.sub(r"[^a-z0-9]", "", bo_dau(x))


def _ba_chu(x):
	"""Các cụm ba ký tự của nội dung: so độ giống bằng tập hợp, nhanh hơn so từng ký tự."""
	return frozenset(x[i:i + 3] for i in range(max(len(x) - 2, 1))) if x else frozenset()


def _giong(a, b):
	return 2.0 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


def _tim_theo_ma(so):
	"""Trả hàm mã -> [vị trí dòng sổ mang mã đó] (số tham chiếu, khoá SePay, hoặc nằm trong
	nội dung). Dò nội dung trên một chuỗi gộp nên không phải quét từng cặp."""
	theo, dau, gop, dai = {}, [], [], 0
	for j, s in enumerate(so):
		tid = gon_ma(s.get("tid")).upper()
		for m in {gon_ma(s.get("ref")).upper(), tid, tid[6:] if tid.startswith("OCBSK-") else ""} - {""}:
			theo.setdefault(m, []).append(j)
		x = gon_ma(s.get("mo_ta")).upper()
		dau.append(dai)
		gop.append(x)
		dai += len(x) + 1
	chuoi = "\n".join(gop)

	def tim(m):
		ra = set(theo.get(m, ()))
		if len(m) >= 10:  # mã ngắn không dò trong nội dung
			k = chuoi.find(m)
			while k >= 0:
				ra.add(bisect_right(dau, k) - 1)
				k = chuoi.find(m, k + 1)
		return sorted(ra)
	return tim


def ghep(ds, so, tu=None, den=None, huy=None):
	"""Ghép một-một dòng sổ phụ với dòng trong sổ. THUẦN.

	Ba lượt, lượt chắc đi trước: cùng số giao dịch và cùng tiền; cùng ngày cùng tiền; cùng
	tiền lệch một ngày (SePay ghi giờ báo, ngân hàng ghi ngày hạch toán).
	`huy`: {i: tên} dòng tệp mang đúng mã một khoản kế toán đã huỷ. Các dòng này ghép SAU CÙNG, chỉ với dòng
	sổ còn dư, để không chiếm mất dòng sổ của khoản khác cùng ngày cùng tiền (Codex #1327).
	Trả {cap: [(i, name)], lech_ngay: [(i, name, ngày sổ)], thieu: [i], thua: [dòng sổ], trung_tep: [i],
	huy: {i: tên} dòng thiếu vì đã huỷ, nằm trong thieu}.
	"""
	ngay = [d["ngay"] for d in ds]
	tu, den = tu or (min(ngay) if ngay else ""), den or (max(ngay) if ngay else "")
	thay, trung = set(), []
	for i, d in enumerate(ds):
		# Hai dòng y hệt nhau chỉ là một khi có mã hoặc số dư chứng minh; ngân hàng
		# không ghi mã thì số dư sau mỗi dòng phân biệt hai lần chuyển thật.
		k = (d["ngay"], dong(d["tien_vao"]), dong(d["tien_ra"]), gon_ma(d.get("so_gd")), _chu(d.get("noi_dung")),
			dong(d.get("so_du")) if d.get("co_so_du") else None)
		if k in thay:
			trung.append(i)
		thay.add(k)
	bo_trung = set(trung)
	huy = {i: t for i, t in (huy or {}).items() if i not in bo_trung}
	con = [i for i in range(len(ds)) if i not in bo_trung and i not in huy]
	tien_d = [(dong(d["tien_vao"]), dong(d["tien_ra"])) for d in ds]
	tien_s = [(dong(s.get("vao")), dong(s.get("ra"))) for s in so]
	chu_d, chu_s = [_chu(d.get("noi_dung")) for d in ds], [_chu(s.get("mo_ta")) for s in so]
	theo_ngay, tim = {}, _tim_theo_ma(so)
	for j, s in enumerate(so):
		theo_ngay.setdefault((tien_s[j], s["ngay"]), []).append(j)
	da, cap, lech, ba, cap_con = set(), [], [], {}, [SO_CAP_CHU]

	def chu3(loai, k, x):
		if (loai, k) not in ba:
			ba[(loai, k)] = _ba_chu(x)
		return ba[(loai, k)]

	def luot(ung_vien, ghi):
		"""ung_vien(i) trả [khoá rổ]; mọi dòng sổ trong rổ đều hợp với dòng i."""
		nonlocal con
		# xong: dòng -> vị trí dòng sổ; chu: chiều ngược lại. Hết lượt mới ghi ra kết quả.
		xong, chu, ro_cua, da_truoc = {}, {}, {i: ung_vien(i) for i in con}, frozenset(da)

		def chot_cap(i, j):
			xong[i], chu[j] = j, i
			da.add(j)
		# Nội dung y hệt ghép trước: phần lớn dòng xong ở đây, không phải chấm điểm.
		y_het = {}
		for k in {k for ro in ro_cua.values() for k in ro}:
			for j in ro_lay(k):
				if chu_s[j] and j not in da:
					y_het.setdefault((k, chu_s[j]), []).append(j)
		for i in con:
			for k in ro_cua[i]:
				j = next((x for x in y_het.get((k, chu_d[i]), ()) if x not in da), None)
				if j is not None:
					y_het[(k, chu_d[i])].remove(j)
					chot_cap(i, j)
					break
		# Còn lại: nội dung giống nhau nhất ghép trước, để dòng bị báo thiếu đúng là dòng
		# thiếu. Nhóm quá đông thì ghép theo thứ tự: số khoản thiếu vẫn đúng.
		conlai = {k: [j for j in ro_lay(k) if j not in da] for k in {k for i in con if i not in xong for k in ro_cua[i]}}
		nhom = {}
		for i in con:
			if i not in xong:
				nhom.setdefault(tien_d[i], []).append(i)
		for ii in nhom.values():
			so_cap = sum(len(conlai[k]) for i in ii for k in ro_cua[i])
			if so_cap <= cap_con[0]:
				uv = [(i, j) for i in ii for k in ro_cua[i] for j in conlai[k]]
				if len(uv) > 1:
					cap_con[0] -= so_cap
					uv = [x[1:] for x in sorted((-_giong(chu3("d", i, chu_d[i]), chu3("s", j, chu_s[j])), i, j) for i, j in uv)]
				for i, j in uv:
					if i not in xong and j not in da:
						chot_cap(i, j)
				continue
			# Ngày cũ trước, lấy rổ cũ trước: hai ngày không tranh hết dòng của nhau.
			for i in sorted(ii, key=lambda x: (ds[x]["ngay"], x)):
				for k in ro_cua[i]:
					while conlai[k] and conlai[k][0] in da:
						conlai[k].pop(0)
					if conlai[k]:
						chot_cap(i, conlai[k].pop(0))
						break
		# Còn dòng chưa có cặp thì thử đổi cặp dây chuyền: chỉ báo thiếu khi không cách nào
		# ghép thêm được, vì dòng bị báo thiếu sẽ được ghi thêm vào sổ (Codex #1307).
		tham, tham_ro = set(), set()
		for i in con:
			if i in xong:
				continue
			cho, tu_dau, dich = [i], {}, None
			for x in cho:
				for k in ro_cua[x]:
					if k in tham_ro:
						continue
					tham_ro.add(k)
					for j in ro_lay(k):
						if j in tham or j in da_truoc:
							continue
						tham.add(j)
						tu_dau[j] = x
						if j not in chu:
							dich = j
							break
						cho.append(chu[j])
					if dich is not None:
						break
				if dich is not None:
					break
			if dich is None:
				continue  # rổ đã dò mà bí thì các dòng sau khỏi dò lại
			while dich is not None:
				x = tu_dau[dich]
				truoc = xong.get(x)
				chot_cap(x, dich)
				dich = truoc
			tham, tham_ro = set(), set()
		for i in sorted(xong):
			ghi(i, so[xong[i]])
		con = [i for i in con if i not in xong]

	ro_ma = {}

	def ro_lay(k):
		return ro_ma[k] if k in ro_ma else theo_ngay.get(k, ())

	def theo_ma(i):
		m = gon_ma(ds[i].get("so_gd")).upper()
		if not m:
			return []
		k = ("ma", tien_d[i], m)
		if k not in ro_ma:
			ro_ma[k] = [j for j in tim(m) if tien_s[j] == tien_d[i]]
		return [k]

	def ngay_lech(i):
		n = _ngay(ds[i]["ngay"])
		return [(tien_d[i], str(n + timedelta(days=x))) for x in (-1, 1)]

	def ba_luot():
		luot(theo_ma, lambda i, s: cap.append((i, s["name"])))
		luot(lambda i: [(tien_d[i], ds[i]["ngay"])], lambda i, s: cap.append((i, s["name"])))
		luot(ngay_lech, lambda i, s: lech.append((i, s["name"], s["ngay"])))
	ba_luot()
	if huy:
		thieu, con = con, sorted(huy)
		ba_luot()
		huy, con = {i: huy[i] for i in con}, sorted(thieu + con)
	return {"cap": sorted(cap), "lech_ngay": sorted(lech), "thieu": con, "trung_tep": trung, "huy": huy,
		"thua": sorted((s for j, s in enumerate(so) if j not in da and tu <= s["ngay"] <= den),
			key=lambda s: (s["ngay"], s["name"]))}


def _ngay(x):
	return date(*[int(p) for p in str(x)[:10].split("-")])


def so_du_theo_cot(ds):
	"""Số dư đầu, cuối kỳ suy từ cột Số dư. THUẦN.

	Tệp có thể xếp cũ trước hoặc mới trước: thử cả hai chiều, chiều nào nối số dư được
	nhiều hơn thì đúng. `dut` là chỗ số dư không nối tiếp, tức tệp thiếu dòng ở đó.
	"""
	if not ds or not all(d.get("co_so_du") for d in ds):
		return None

	def cho_dut(x):
		return [k for k in range(1, len(x)) if abs(x[k - 1]["so_du"] + x[k]["tien_vao"] - x[k]["tien_ra"] - x[k]["so_du"]) >= 1]
	xuoi, nguoc = list(ds), list(reversed(ds))
	if ds[0]["ngay"] > ds[-1]["ngay"]:
		xuoi, nguoc = nguoc, xuoi
	a, b = cho_dut(xuoi), cho_dut(nguoc)
	x, dut = (nguoc, b) if len(b) < len(a) and ds[0]["ngay"] == ds[-1]["ngay"] else (xuoi, a)
	if dut and ds[0]["ngay"] != ds[-1]["ngay"]:
		# Trong một ngày ngân hàng có khi xếp ngược chiều so với cả tệp.
		y = _dao_trong_ngay(x)
		c = cho_dut(y)
		if len(c) < len(dut):
			x, dut = y, c
	return {"dau": x[0]["so_du"] - x[0]["tien_vao"] + x[0]["tien_ra"], "cuoi": x[-1]["so_du"],
		"dut": [{"ngay": x[k]["ngay"], "lech": x[k]["so_du"] - (x[k - 1]["so_du"] + x[k]["tien_vao"] - x[k]["tien_ra"]),
			"noi_dung": x[k]["noi_dung"]} for k in dut]}


def _dao_trong_ngay(ds):
	theo = {}
	for d in ds:
		theo.setdefault(d["ngay"], []).append(d)
	return [d for n in sorted(theo) for d in reversed(theo[n])]


def _so_trong(o):
	"""Số tiền trong một ô, None khi ô không phải số tiền."""
	from vagabond.nhap_sao_ke import doc_so

	if isinstance(o, bool) or o is None or hasattr(o, "strftime"):
		return None
	if isinstance(o, (int, float)):
		return float(o)
	t = re.sub(r"(vnd|vnđ|đ)\.?\s*$", "", str(o).strip(), flags=re.I).strip()
	return doc_so(t) if re.match(r"^[(+-]?\s*\d[\d.,\s]*\)?$", t) else None


def dau_tep(bang):
	"""Kỳ, số dư đầu, số dư cuối ngân hàng ghi ngoài bảng giao dịch. THUẦN.

	Nhãn và số có thể chung một ô, số nằm ô bên phải, hoặc số nằm ngay dòng dưới."""
	from vagabond.nhap_sao_ke import bo_dau, chuan_ten_cot, doc_ngay, tim_dong_dau

	ra = {"tu": "", "den": "", "dau": None, "cuoi": None}
	td, bd = tim_dong_dau(bang)
	for i, r in enumerate(bang):
		r = list(r or [])
		if i == td:
			continue
		if td >= 0 and i > td and "ngay" in bd and bd["ngay"] < len(r) and doc_ngay(r[bd["ngay"]]):
			continue
		if not ra["tu"]:
			t = " ".join(doc_ngay(o) if hasattr(o, "strftime") else bo_dau(o) for o in r if o is not None)
			n = r"(\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}-\d{2}-\d{2})"
			m = re.search(r"(?:tu|from)\D{0,40}?" + n + r"\D{0,40}?" + n, t)
			if m and doc_ngay(m.group(1)) and doc_ngay(m.group(1)) <= doc_ngay(m.group(2)):
				ra["tu"], ra["den"] = doc_ngay(m.group(1)), doc_ngay(m.group(2))
		for j, o in enumerate(r):
			t = chuan_ten_cot(o)
			for khoa, nhan in (("dau", NHAN_DAU), ("cuoi", NHAN_CUOI)):
				if ra[khoa] is not None or not any(x in t for x in nhan):
					continue
				so = _so_trong(str(o).rsplit(":", 1)[1]) if ":" in str(o) else None
				if so is None:
					ben = next((x for x in r[j + 1:] if str(x if x is not None else "").strip()), None)
					so = _so_trong(ben)
				if so is None and i + 1 < len(bang) and i + 1 != td and j < len(bang[i + 1] or []):
					so = _so_trong(bang[i + 1][j])
				ra[khoa] = so
	return ra


def tom_tat(ds, dau):
	"""Kỳ, tổng vào ra, số dư đầu cuối, tệp có tự cân không. THUẦN."""
	ngay = [d["ngay"] for d in ds]
	cot = so_du_theo_cot(ds)
	vao, ra = sum(d["tien_vao"] for d in ds), sum(d["tien_ra"] for d in ds)
	d = dau["dau"] if dau["dau"] is not None else (cot["dau"] if cot else None)
	c = dau["cuoi"] if dau["cuoi"] is not None else (cot["cuoi"] if cot else None)
	if d is None and c is not None:
		d = c - vao + ra
	elif c is None and d is not None:
		c = d + vao - ra
	# Tệp chỉ tự chứng minh được khi có cột số dư hoặc có đủ cả hai đầu.
	kiem = bool(cot) or (dau["dau"] is not None and dau["cuoi"] is not None)
	lech = round(d + vao - ra - c, 2) if d is not None else 0.0
	if dau["cuoi"] is not None and cot and abs(cot["cuoi"] - dau["cuoi"]) >= 1:
		lech = lech or round(cot["cuoi"] - dau["cuoi"], 2)
	return {"tu_ky": dau["tu"] or min(ngay), "den_ky": dau["den"] or max(ngay), "tu": min([dau["tu"]] * bool(dau["tu"]) + [min(ngay)]), "den": max(dau["den"], max(ngay)),
		"co_ky": 1 if dau["den"] else 0, "vao": vao, "ra": ra, "dau": d, "cuoi": c,
		"can": 1 if kiem and abs(lech) < 1 and not (cot and cot["dut"]) else 0, "kiem_duoc": 1 if kiem else 0,
		"lech_can": lech, "dut": (cot["dut"] if cot else [])[:5]}


def kiem_bang_so(kq, g, so):
	"""Tệp không có cột Số dư (MB Biz) tự nó chưa chứng minh được là đủ dòng. Nhưng khi MỌI dòng tệp khớp một-một
	với giao dịch SePay báo và hai bên không dư khoản nào, thì đó là hai nguồn độc lập cùng nói đủ dòng. THUẦN.

	Dòng sổ do chính màn này nhập từ sổ phụ (mã OCBSK-) không phải nguồn độc lập, có một dòng như vậy là không tính."""
	from vagabond.nhap_sao_ke import TIEN_TO

	if kq["kiem_duoc"] or kq["cuoi"] is None or g["thieu"] or g["thua"] or g["trung_tep"]:
		return 0
	khop = {x[1] for x in g["cap"] + g["lech_ngay"]}
	return 1 if khop and not any(s["name"] in khop and str(s.get("tid") or "").startswith(TIEN_TO) for s in so) else 0


def loi_chot(kq, hom_nay):
	"""Vì sao chưa chốt được số dư cuối kỳ. THUẦN. Rỗng là chốt được."""
	if kq["cuoi"] is None:
		return "Tệp không có số dư đầu hay cuối kỳ. Vui lòng tải bản sổ phụ có cột Số dư."
	if not kq["kiem_duoc"]:
		return "Tệp chỉ có một đầu số dư nên máy chưa tự kiểm được số dư cuối kỳ. Muốn chốt số dư thì tải bản có cột Số dư."
	if not kq["can"]:
		return "Số dư đầu cộng vào trừ ra chưa bằng số dư cuối: tệp đang thiếu dòng. Vui lòng tải lại đủ kỳ."
	if kq["den"] >= str(hom_nay)[:10]:
		return "Kỳ sổ phụ còn trong ngày hôm nay. Vui lòng tải lại khi đã qua ngày."
	if kq["thua"]:
		return "Có %d khoản trong sổ mà sổ phụ không có. Vui lòng xem lại các khoản đó trước." % kq["so_thua"]
	return ""


def lech_so_cai(kq, sc):
	"""Tách chênh lệch cuối kỳ giữa ngân hàng và sổ cái thành ba phần cộng lại đúng. THUẦN."""
	if kq["dau"] is None:
		return None
	dau = round(kq["dau"] - sc["dau"], 2)
	vao = round(kq["vao"] - sc["no"], 2)
	ra = round(kq["ra"] - sc["co"], 2)
	return {"dau": dau, "vao": vao, "ra": ra, "cuoi": round(kq["cuoi"] - (sc["dau"] + sc["no"] - sc["co"]), 2)}


# ================================================================ CHẠM HỆ

import frappe
from frappe.utils import cint, flt, getdate, nowdate


def tai_khoan_cua_tep(bang):
	"""Bank Account có số tài khoản ghi ở phần đầu tệp. Không thấy, hoặc thấy nhiều hơn một
	(bảng có cột tài khoản đối ứng) thì "". Chỉ đọc phần trên dòng tiêu đề."""
	from vagabond.nhap_sao_ke import tim_dong_dau

	td, _ = tim_dong_dau(bang)
	so = set()
	for r in bang[:max(td, 0)]:
		for o in r or []:
			if isinstance(o, float) and o.is_integer():
				o = int(o)
			so |= set(re.findall(r"\d{6,}", re.sub(r"(?<=\d)[ .-](?=\d)", "", str(o if o is not None else ""))))
			so |= set(re.findall(r"\d{6,}", str(o if o is not None else "")))
	if not so:
		return ""
	cua = tk_cua_tiem()
	co = [r["name"] for r in frappe.get_all("Bank Account", fields=["name", "bank_account_no"],
		filters={"bank_account_no": ("in", sorted(so))}, limit_page_length=0)
		if r["name"] in cua]
	return co[0] if len(set(co)) == 1 else ""


def tk_cua_tiem():
	"""Tài khoản ngân hàng của tiệm, đúng danh sách và thứ tự của màn Tiền hiện có và bảng Số dư ngân
	hàng so với sổ cái. Bank Account còn chứa tài khoản nhận tiền của nhà cung cấp, nhân viên: sao kê không vào đó."""
	from vagabond import tai_chinh

	return [n["bank_account"] for n in tai_chinh._cac_nguon({})
		if n["loai"] == tai_chinh.LOAI_NH and n.get("bank_account")]


def _so_cai(tai_khoan, tu, den):
	"""Sổ cái của tài khoản gắn với Bank Account: số dư trước ngày `tu`, phát sinh tới `den`."""
	tk = frappe.db.get_value("Bank Account", tai_khoan, "account")
	if not tk:
		return None
	r = frappe.db.sql("""select
		coalesce(sum(if(posting_date<%(tu)s, debit-credit, 0)),0),
		coalesce(sum(if(posting_date>=%(tu)s, debit, 0)),0),
		coalesce(sum(if(posting_date>=%(tu)s, credit, 0)),0)
		from `tabGL Entry` where account=%(tk)s and is_cancelled=0 and posting_date<=%(den)s""",
		{"tk": tk, "tu": str(tu), "den": str(den)})[0]
	return {"tk": tk, "dau": flt(r[0]), "no": flt(r[1]), "co": flt(r[2])}


def _chua_gan(tai_khoan, tu, den):
	"""Tiền ngân hàng đã báo mà chưa gắn chứng từ, trong kỳ."""
	r = frappe.db.sql("""select coalesce(sum(if(deposit>0, unallocated_amount, 0)),0),
		coalesce(sum(if(withdrawal>0, unallocated_amount, 0)),0), count(*)
		from `tabBank Transaction` where docstatus=1 and bank_account=%s and unallocated_amount>0.5
		and date between %s and %s""", (tai_khoan, str(tu), str(den)))[0]
	return {"vao": flt(r[0]), "ra": flt(r[1]), "so": cint(r[2])}


def _so_app(tai_khoan, den, moc):
	"""Số dư app tính tới hết ngày `den`, từ mốc chốt gần nhất không sau ngày đó."""
	from vagabond import tai_chinh

	stk = frappe.db.get_value("Bank Account", tai_khoan, "bank_account_no")
	m = tai_chinh.moc_moi_nhat([x for x in moc if x["nguon"] == "nh:%s" % stk and str(x["ngay_chot"]) <= str(den)])
	m = m.get("nh:%s" % stk)
	if not m:
		return None
	r = frappe.db.sql("""select coalesce(sum(deposit),0), coalesce(sum(withdrawal),0) from `tabBank Transaction`
		where docstatus=1 and bank_account=%s and date>%s and date<=%s""", (tai_khoan, str(m["ngay_chot"]), str(den)))[0]
	return {"so": tai_chinh.so_du_tu_moc(m, flt(r[0]), flt(r[1])), "moc": str(m["ngay_chot"]),
		"so_phu": 1 if str(m.get("ghi_chu") or "").startswith(GHI_CHU) else 0}


def ghep_tep(tai_khoan, bang, ds):
	"""(tóm tắt tệp, kết quả ghép với sổ). MỘT nguồn cho Xem trước, Ghi và chốt số dư: cùng kỳ ghi
	trên đầu tệp, cùng cách ghép, nên Ghi không thêm dòng nào ngoài các dòng đã hiện ở Xem trước."""
	from vagabond import nhap_sao_ke

	kq = tom_tat(ds, dau_tep(bang))
	so, bo = (nhap_sao_ke._dong_so(tai_khoan, ds, kq["tu"], kq["den"], da_huy=x) for x in (False, True))
	huy = nhap_sao_ke.bo_da_huy(ds, [nhap_sao_ke.khoa_dong(d)[:120] for d in ds], {}, bo, so) if bo else {}
	# Khoản sổ phụ không có chỉ tính trong kỳ ghi trên đầu tệp: MB xếp vài dòng cuối tháng trước vào tệp tháng này,
	# lấy ngày sớm nhất của tệp thì cả ngày cuối tháng trước bị báo thừa.
	g = ghep(ds, so, kq["tu_ky"], kq["den_ky"], huy)
	if kiem_bang_so(kq, g, so):
		kq.update(can=1, kiem_duoc=1, theo_sepay=1)
	return kq, g


def doi_chieu_tep(tai_khoan, bang, ds, xem_so_cai=True):
	"""So một tệp sổ phụ với sổ. Trả (kết quả cho màn, kết quả ghép). Không ghi gì."""
	from vagabond import tai_chinh

	kq, g = ghep_tep(tai_khoan, bang, ds)
	kq.update(so_thieu=len(g["thieu"]), so_thua=len(g["thua"]), so_lech_ngay=len(g["lech_ngay"]),
		so_khop=len(g["cap"]), thua=[{"ngay": s["ngay"], "so_gd": s["ref"], "noi_dung": s["mo_ta"], "tien_vao": s["vao"],
			"tien_ra": s["ra"]} for s in g["thua"][:MAU]],
		lech_ngay=[dict(ds[i], vi_sao="sổ ghi ngày %s" % ngay_vn(n)) for i, _t, n in g["lech_ngay"][:MAU]])
	kq["loi_chot"] = loi_chot(kq, nowdate())
	if xem_so_cai:
		app = _so_app(tai_khoan, kq["den"], tai_chinh._cac_moc())
		if app and kq["cuoi"] is not None:
			app["lech"] = round(kq["cuoi"] - app["so"], 2)
		kq["app"] = app
		sc = _so_cai(tai_khoan, kq["tu"], kq["den"])
		if sc:
			sc["lech"] = lech_so_cai(kq, sc)
			sc["chua_gan"] = _chua_gan(tai_khoan, kq["tu"], kq["den"])
		kq["so_cai"] = sc
	return kq, g


def chot(tai_khoan, kq):
	"""Thêm mốc chốt số dư cuối kỳ cho màn Tiền hiện có. Bấm hai lần không thêm mốc thứ hai."""
	from vagabond import tai_chinh

	if kq["loi_chot"]:
		frappe.throw(kq["loi_chot"])
	stk = frappe.db.get_value("Bank Account", tai_khoan, "bank_account_no", for_update=True)
	nguon = "nh:%s" % stk
	# Đọc mốc SAU khoá và đọc bản mới nhất (for update): hai người bấm cùng lúc chỉ ra một mốc.
	cu = frappe.db.sql("select so_du from `tab" + tai_chinh.DT_MOC + "` where nguon=%s and ngay_chot=%s "
		"order by luc desc, name desc limit 1 for update", (nguon, kq["den"]))
	if cu and abs(flt(cu[0][0]) - kq["cuoi"]) < 1:
		return {"ok": 1, "da_co": 1, "ngay": kq["den"], "so_du": kq["cuoi"]}
	tai_chinh.ghi_moc(nguon, getdate(kq["den"]), kq["cuoi"], "%s kỳ %s tới %s" % (GHI_CHU, ngay_vn(kq["tu"]), ngay_vn(kq["den"])))
	return {"ok": 1, "da_co": 0, "ngay": kq["den"], "so_du": kq["cuoi"]}


def ngay_mac_dinh(hom_nay):
	"""Nửa đầu tháng là lúc khoá sổ tháng trước, nên mở sẵn ngày cuối tháng trước. THUẦN."""
	h = _ngay(hom_nay)
	return str(h.replace(day=1) - timedelta(days=1)) if h.day <= 15 else str(h)


def bang_so_du(ngay=None):
	"""Từng tài khoản ngân hàng: số dư thật, số dư sổ cái, chênh lệch tới hết một ngày."""
	from vagabond import tai_chinh

	hom = nowdate()
	d = tai_chinh.doc_ngay(ngay) if ngay else None
	d = str(d or ngay_mac_dinh(hom))
	if d > hom:
		frappe.throw("Vui lòng chọn ngày không sau hôm nay.")
	bao, moc, ra = tai_chinh._sepay_so_bao(), tai_chinh._cac_moc(), []
	for n in tai_chinh._cac_nguon(bao):
		if n["loai"] != tai_chinh.LOAI_NH or not n.get("bank_account"):
			continue
		tk = n["bank_account"]
		x = {"ma": tk, "ten": n["ten"], "that": None, "nguon": "Chưa có số dư thật, cần thả sổ phụ", "tt": "cho"}
		app = _so_app(tk, d, moc)
		if app:
			x["that"] = app["so"]
			x["nguon"] = ("Theo sổ phụ tới %s" if app["so_phu"] and app["moc"] == d else "Tính từ số chốt ngày %s") % ngay_vn(app["moc"])
		if n["so_bao"] > 0 and n["dong_bo"]:
			# SePay báo số dư lúc này; lùi về ngày cần xem bằng phát sinh sau ngày đó.
			v, r, _k = tai_chinh._phat_sinh_nh(tk, d)
			sp = round(n["so_bao"] - v + r, 2)
			if app is None:
				x["that"], x["nguon"] = sp, "Theo số dư ngân hàng báo hôm nay"
			elif abs(sp - app["so"]) >= tai_chinh.NGUONG_KHOP:
				x["lech_bao"] = round(sp - app["so"], 2)
		sc = _so_cai(tk, d, d)
		if sc:
			x["so_cai"] = round(sc["dau"] + sc["no"] - sc["co"], 2)
			x["tk"] = str(sc["tk"]).split(" - ")[0]
			if x["that"] is not None:
				x["lech"] = round(x["that"] - x["so_cai"], 2)
				x["tt"] = "khop" if abs(x["lech"]) < 1 else "lech"
			x["chua_gan"] = _chua_gan(tk, "2000-01-01", d)
		ra.append(x)
	return {"ngay": d, "hom_nay": hom, "ds": ra}


def soat_hang_ngay():
	"""Sáng mỗi ngày: tài khoản ngân hàng có báo số dư (Shinhan) mà lệch số app tính thì báo
	Kế toán. Cùng một số lệch chỉ báo một lần. Chưa chốt số dư đầu thì chưa có gì để so."""
	from vagabond import tai_chinh, thong_bao
	from vagabond.viec_can_lam import VAI_KE_TOAN

	hom, moc, ds, da_bao = nowdate(), tai_chinh._cac_moc(), [], 0
	for n in tai_chinh._cac_nguon(tai_chinh._sepay_so_bao()):
		if n["loai"] != tai_chinh.LOAI_NH or not n["dong_bo"]:
			continue
		app = _so_app(n["bank_account"], hom, moc)
		kq = tai_chinh.doi_chieu(app and app["so"], n["so_bao"])
		if kq["tt"] != "lech":
			continue
		k = "vgb_sp_lech_%s" % n["bank_account"]
		if frappe.cache().get_value(k) == dong(kq["lech"]):
			continue
		ds.append((k, n["ten"], kq["lech"]))
	for k, ten, lech in ds:
		kq = thong_bao.bao_cho_vai(VAI_KE_TOAN, "Số dư %s lệch" % ten,
			"App %s ngân hàng %s đ. Thả sổ phụ vào Nhập sao kê, máy chỉ đúng khoản thiếu."
			% ("cao hơn" if lech > 0 else "thấp hơn", "{:,}".format(abs(dong(lech))).replace(",", ".")), "/nhap-sao-ke", tag=k)
		# Chưa tới máy nào thì không đánh dấu đã báo: sáng hôm sau thử lại.
		if cint((kq or {}).get("gui")):
			da_bao += 1
			frappe.cache().set_value(k, dong(lech), expires_in_sec=30 * 86400)
	return da_bao
