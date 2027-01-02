"""Một dòng sao kê chỉ được gạch cho MỘT chứng từ. THUẦN, không chạm Frappe.

Vì sao có tệp này
-----------------
Một dòng sao kê là MỘT lần tiền vào hoặc rời tài khoản. Cho hai chứng từ
cùng trỏ vào nó là khai hai lần cho một lần chuyển tiền: sổ sách cộng ra
nhiều hơn số tiền có thật trong ngân hàng.

Tầng đối soát dùng chung `doi_soat_sepay.py` (v295) đã có cơ chế chiếm dụng
cho hai luồng tiền RA. Nhưng hai luồng tiền VÀO lớn nhất của tiệm thì chưa
có gì cả:

  ban_hang._sepay_theo_ma_bill   bill quầy, dò mã VGBxxxxx
  cong_no._sepay_theo_ma_cn      phiếu công nợ, dò mã CN và DNTT

Ba đường một dòng sao kê bị gạch hai lần
----------------------------------------
1. HAI CHỨNG TỪ MANG CÙNG MỘT MÃ. Bảng kết quả gom theo MÃ chứ không theo
   chứng từ, nên hai hoá đơn cùng mã tham chiếu đều đọc ra cùng một số tiền,
   và cả hai đều qua được cửa "đã nhận đủ tiền chưa" rồi ghi sổ.

2. MỘT DÒNG SAO KÊ MANG HAI MÃ KHÁC NHAU. Khách trả hai bill trong một lần
   chuyển, nội dung ghi "VGBAAAAA VGBBBBBB". Vòng lặp cũ cộng TOÀN BỘ số tiền
   cho từng mã tìm thấy, nên mỗi bill đều tưởng mình đã được trả đủ.

3. MỘT DÒNG SAO KÊ MANG CÙNG MỘT MÃ HAI LẦN. Ngân hàng đôi khi vừa để mã
   trong nội dung vừa để trong ô tham chiếu. `findall` không gộp trùng nên
   số tiền bị cộng hai lần cho chính chứng từ đó.

Ba phép ở dưới bịt cả ba, và kiểm thử được mà không cần site.
"""

import re

from vagabond import ma_bill, so_don_erp_thuan


def ma_trong_dong(mo_ta, ds_ma_muon, mau):
	"""Các mã KHÁC NHAU xuất hiện trong một dòng sao kê.

	  mo_ta       nội dung chuyển khoản, đã ghép cả ô tham chiếu
	  ds_ma_muon  các mã đang đi tìm; rỗng nghĩa là nhận mọi mã đúng mẫu
	  mau         biểu thức chính quy nhận dạng một mã

	Trả về danh sách đã sắp xếp và ĐÃ GỘP TRÙNG. Gộp trùng là điều số 3 ở
	trên: cùng một mã nằm hai chỗ trong một dòng vẫn chỉ là một lần trả tiền.
	"""
	chu = str(mo_ta or "").upper()
	if isinstance(mau, str):
		mau = re.compile(mau)
	hop = {str(m).strip().upper() for m in (ds_ma_muon or []) if str(m or "").strip()}
	thay = set()
	for m in mau.findall(chu):
		m = str(m).strip().upper()
		if not m:
			continue
		if hop and m not in hop:
			continue
		thay.add(m)
	return sorted(thay)


def dong_nhap_nhang(ds_ma):
	"""Dòng sao kê này có mang nhiều hơn một mã chứng từ không?

	Mang hai mã nghĩa là máy KHÔNG biết chia số tiền đó cho ai. Cộng đủ cho
	cả hai là nhân đôi tiền; chia đôi là đoán bừa. Đường đúng là để nguyên
	cho người nhìn rồi khớp tay.
	"""
	return len(ds_ma or []) > 1


def tach_gd(chuoi):
	"""Đọc danh sách mã giao dịch từ một ô văn bản. Bỏ trùng, giữ thứ tự."""
	ra = []
	for d in str(chuoi or "").replace(",", "\n").splitlines():
		d = d.strip()
		if d and d not in ra:
			ra.append(d)
	return ra


def gom_gd(ds):
	"""Ghép danh sách mã giao dịch thành một ô văn bản, mỗi mã một dòng."""
	ra = []
	for d in ds or []:
		d = str(d or "").strip()
		if d and d not in ra:
			ra.append(d)
	return "\n".join(ra)


def gd_dung_hai_lan(dang_giu, da_co_chu):
	"""Những mã giao dịch mà chứng từ này định giữ nhưng người khác giữ rồi.

	  dang_giu    danh sách mã giao dịch chứng từ này định ghi nhận
	  da_co_chu   dict {ma_giao_dich: mô tả người đang giữ}

	Trả về danh sách [(ma_giao_dich, chủ hiện tại)], sắp xếp để câu báo lỗi
	không đổi thứ tự giữa hai lần chạy.
	"""
	ra = []
	for m in tach_gd("\n".join(str(x or "") for x in (dang_giu or []))):
		chu = (da_co_chu or {}).get(m)
		if chu:
			ra.append((m, chu))
	return sorted(ra)


def nha_duoc(dang_giu, tien, ma, can):
	"""Bill đang giữ các dòng `dang_giu` có nhả được dòng `ma` mà vẫn đủ `can` không. THUẦN (v1271).

	Khách sau quét mã QR của bill trước nên một mã nhận hai lần tiền, bill trước giữ cả hai. Thiếu số tiền
	của bất kỳ dòng nào thì không nhả: không đoán."""
	con = [x for x in tach_gd("\n".join(str(x or "") for x in (dang_giu or []))) if x != ma]
	if ma not in (dang_giu or []) or not con or any(x not in (tien or {}) for x in con):
		return False
	return float(can or 0) > 0 and sum(float(tien[x] or 0) for x in con) >= float(can) - 1


def cong_tien(dong, ds_ma_muon, mau):
	"""Cộng tiền theo mã, bỏ qua dòng nhập nhằng. Phép THUẦN của cả hai luồng.

	  dong  danh sách dict, mỗi dict là một dòng sao kê:
	        {"ten": mã dòng, "mo_ta": nội dung, "tien": số tiền}

	Trả về (theo_ma, bo_qua):
	  theo_ma  {mã: {"nhan": tiền, "so_gd": số dòng, "gd": [mã dòng]}}
	  bo_qua   danh sách dòng bị bỏ vì mang nhiều mã, để màn hình chỉ ra cho
	           người khớp tay chứ không im lặng nuốt mất
	"""
	theo_ma, bo_qua = {}, []
	for g in dong or []:
		ds = ma_trong_dong(g.get("mo_ta"), ds_ma_muon, mau)
		if not ds:
			continue
		if dong_nhap_nhang(ds):
			bo_qua.append({"ten": g.get("ten"), "ma": ds, "tien": g.get("tien")})
			continue
		m = ds[0]
		o = theo_ma.setdefault(m, {"nhan": 0.0, "so_gd": 0, "gd": []})
		o["nhan"] += float(g.get("tien") or 0)
		o["so_gd"] += 1
		if g.get("ten") and g["ten"] not in o["gd"]:
			o["gd"].append(g["ten"])
	return theo_ma, bo_qua


def ghi_nhieu_ma(mo_ta):
	"""Một lần chuyển có ghi hơn một mã khác nhau không: bill với bill, hay bill với đơn đặt trước. THUẦN."""
	chu = str(mo_ta or "").upper()
	return len(set(ma_bill.RE_MA.findall(chu)) | set(so_don_erp_thuan.RE_MA.findall(chu)) | so_don_erp_thuan.ma_so_trong(chu)) > 1


def danh_dau_nhieu_ma(theo_ma, bo_qua, dong):
	"""v1197: ghi thêm vào từng mã phần tiền RÕ, tại chỗ. THUẦN.

	cong_tien chỉ nhận ra mã thứ hai khi mã đó cũng đang được hỏi. Hỏi một mã thì dòng
	"MÃ-A MÃ-B" được cộng trọn cho A. `nhan`, `gd` giữ nguyên cho cửa ghi sổ; chỗ BÁO đã đủ
	tiền và chỗ tự chốt bill đọc ba khoá này qua `phan_ro`:
	  ro        tiền của các dòng chỉ ghi một mã
	  gd_ro     tên các dòng đó
	  nhieu_ma  1 khi có dòng ghi hơn một mã
	"""
	ro = {g.get("ten"): float(g.get("tien") or 0) for g in dong or [] if not ghi_nhieu_ma(g.get("mo_ta"))}
	for o in theo_ma.values():
		o["gd_ro"] = [t for t in o["gd"] if t in ro]
		o["ro"] = sum(ro[t] for t in o["gd_ro"])
		o["nhieu_ma"] = 1 if len(o["gd_ro"]) < len(o["gd"]) else 0
	for b in bo_qua or []:
		for m in b.get("ma") or []:
			theo_ma.setdefault(m, {"nhan": 0.0, "so_gd": 0, "gd": [], "ro": 0.0, "gd_ro": []})["nhieu_ma"] = 1
	return theo_ma


def tien_theo_tk(ds_gd):
	"""[(Bank Account, số tiền)] của các giao dịch ngân hàng đã khớp một bill."""
	import frappe

	ds_gd = tach_gd("\n".join(str(x or "") for x in (ds_gd or [])))
	if not ds_gd:
		return []
	return [(r[0], r[1]) for r in frappe.db.sql(
		"select bank_account, deposit from `tabBank Transaction` where name in %(ds)s", {"ds": tuple(ds_gd)})]


def phan_ro(g):
	"""(tiền rõ, các dòng rõ, có dòng ghi nhiều mã không). Kết quả từ đường khớp khác không có dấu thì coi là rõ. THUẦN."""
	g = g or {}
	if "ro" not in g:
		return float(g.get("nhan") or 0), list(g.get("gd") or []), 0
	return float(g["ro"] or 0), list(g.get("gd_ro") or []), int(g.get("nhieu_ma") or 0)


def co_dong_chua_ro(dong, ma_tham_chieu):
	"""Trong các dòng sao kê một bill sẽ nhận có dòng nào chưa rõ của bill nào không. THUẦN.

	dong: [(nội dung, số tham chiếu ngân hàng)]. Dòng ghi hơn một mã là chưa rõ, trừ khi người đã gắn tay đúng số
	tham chiếu của dòng đó vào bill: gắn tay là đã đối soát (luật 29/12/2026)."""
	ma = re.sub(r"\s+", "", str(ma_tham_chieu or "")).upper()
	return any(ghi_nhieu_ma(mo_ta) and not (ma and re.sub(r"\s+", "", str(so or "")).upper() == ma) for mo_ta, so in dong or [])


def tien_so_don(theo_don, r, nhieu_ma):
	"""Tiền dò theo ô số đơn của một bill. Bill quầy mang chính mã bill ở ô đó, nên đường này đọc lại đúng những
	dòng đường mã bill đã đọc. v1197: khoản tiền ghi hai mã thì bỏ, không để nó báo đủ thay (issue #1202). THUẦN."""
	don = str(r.get("custom_pancake_display_id") or "").strip()
	if nhieu_ma and ma_bill.RE_MA.fullmatch(don.upper()):
		return {}
	return (theo_don or {}).get(don) or {}


# ------------------------------------------------- chon duong khop cho mot bill
#
# Anh Viet 27/08/2026, bill HDB-26-08-03877 cua don Pancake 92564: man hinh
# bao "ngan hang moi nhan 0 d tren tong 945.000 d" trong khi tien da ve tu
# 25/08. Man quay chi biet hoi MOT duong la ma bill quay VGBxxxxx, con bill
# do tra qua tai khoan ao MB do Pancake cap, khop bang mach S<shop>O<don>T.
#
# Nay hoi nhieu duong roi chon. Phep chon nam o day vi no THUAN, va vi cai
# can canh khong phai la cach doc co so du lieu ma la LUAT chon: du tien thi
# lay duong gach IT DONG SAO KE NHAT.
#
# Vi sao it dong nhat chu khong phai nhieu tien nhat: gach dung mot dong
# 945.000 cho bill 945.000 la sach. Gach ba dong cong lai thanh 1.200.000 de
# tra bill 945.000 la keo them hai dong cua nguoi khac vao, va nhung dong do
# se thieu khi bill kia can den.


def chon_duong_khop(cac_duong, can):
	"""THUAN: trong cac duong khop, chon duong DU TIEN va it dong nhat.

	`cac_duong` la danh sach cap (ten_duong, ket_qua), moi ket qua co khoa
	`nhan` va `gd`. Khong duong nao du thi tra duong NHIEU TIEN NHAT, de cau
	bao loi noi dung con thieu bao nhieu chu khong noi bang 0.
	"""
	def _so(x):
		try:
			return float(x or 0)
		except (TypeError, ValueError):
			return 0.0

	co = [(t, k) for t, k in (cac_duong or []) if k and _so(k.get("nhan"))]
	if not co:
		return "", {}
	nguong = _so(can) - 1
	du = [(t, k) for t, k in co if _so(k.get("nhan")) >= nguong]
	if du:
		return min(du, key=lambda x: (len(x[1].get("gd") or []), -_so(x[1].get("nhan"))))
	return max(co, key=lambda x: _so(x[1].get("nhan")))
