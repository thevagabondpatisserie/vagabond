"""v728 (anh Việt 07/12/2026): tệp /llms.txt cho trợ lý AI: tóm tắt tiệm (tên, địa chỉ, giờ mở cửa),
các nhóm bánh, cách đặt và link các trang chính. Mọi dòng lấy từ dữ liệu đang chạy (cửa hàng và câu
chữ ở Biên tập web, bánh đang bán, bánh của mùa), không có danh sách viết tay ở đây nên tự đổi theo
dữ liệu. Phép thuần: llms_txt. Phần chạm Frappe ở www/vgb_llms.py."""
from vagabond import in_san_web as w

GOC = "https://thevagabondpatisserie.com"
TIEM = "The Vagabond Pâtisserie"
# Trang chính và khoá câu mô tả của trang đó trong sổ nhãn (noi_dung_web.NHAN, nhóm Google).
TRANG = (("/", "seo_td_trang_chu", "seo_mt_trang_chu"), ("/dat-truoc", "seo_td_dat_truoc", "seo_mt_dat_truoc"), ("/in-season", "", ""),
	("/uu-dai", "seo_td_uu_dai", "seo_mt_uu_dai"), ("/dat-ban", "", "seo_mt_dat_ban"), ("/thanh-vien", "", "seo_mt_thanh_vien"),
	("/banh-si", "", ""), ("/tuyen-dung", "seo_td_tuyen_dung", "seo_mt_tuyen_dung"), ("/blog", "blog_td", "blog_mt"), ("/giao-hang-doi-tra", "", "seo_mt_giao_hang_doi_tra"))
TEN_TRANG = {"/in-season": "tab_season", "/dat-ban": "nut_dat_ban", "/thanh-vien": "nut_thanh_vien", "/banh-si": "ct630_banh_si"}


def _mot_dong(s):
	return " ".join(str(s or "").split())


def llms_txt(nd, ton, mua, bay=None, goc=GOC, duong_mon=None):
	"""THUẦN: nội dung tệp /llms.txt (Markdown theo quy ước llmstxt.org). nd: nội dung đã xuất bản
	(noi_dung_web.cong_khai); ton: kiem_banh.co_the_ban_hom_nay(); mua: mua_vu.hang_theo_mua();
	duong_mon(khoá): link trang /mon của một bánh theo mùa."""
	nd, mua = nd or {}, mua or {}
	nhan = nd.get("nhan") or {}
	t = w._chu(nd)
	chu = lambda k: _mot_dong(nhan.get(k)) if k else ""
	ra = ["# " + TIEM, ""]
	if chu("seo_mt_trang_chu"):
		ra += ["> " + chu("seo_mt_trang_chu"), ""]
	ra.append("## Cửa hàng")
	ra.append("- Tên: " + TIEM)
	ch = [c for c in ((nd.get("thong_tin") or {}).get("cua_hang") or []) if c.get("hien") and c.get("loai") != "bep"]
	for c in ch:
		dong = "- %s: %s" % (_mot_dong(c.get("ten")), _mot_dong(c.get("dia_chi")))
		if _mot_dong(c.get("gio_mo_cua")):
			dong += ". Giờ mở cửa: " + _mot_dong(c["gio_mo_cua"])
		if w.an_toan(c.get("chi_duong")):
			dong += ". Chỉ đường: " + c["chi_duong"]
		ra.append(dong)
	dia_chi = _mot_dong(t("dat_banh_2f7b911ea", ""))
	if dia_chi and not ch:
		ra.append("- " + dia_chi)
	lh = nd.get("lien_he") or (nd.get("thong_tin") or {}).get("lien_he") or {}
	for k, ten in (("email", "Email"), ("zalo", "Zalo"), ("facebook", "Facebook"), ("instagram", "Instagram"), ("tiktok", "TikTok")):
		v = _mot_dong(lh.get(k))
		if v and (k == "email" or w.an_toan(v)):
			ra.append("- %s: %s" % (ten, v))
	ra += ["- Website: " + goc + "/", ""]
	dm = w.danh_muc(ton)
	banh = []
	for c in dm["cakes"]:
		co = any((dm["hom_nay"].get(s["id"]) or 0) > 0 or (dm["truoc"].get(s["id"]) or 0) > 0 for s in c["sizes"])
		if not co or c.get("chi_dot"):
			continue
		gia = [s["p"] for s in c["sizes"] if s.get("p")]
		ten = _mot_dong(w._t_mon(nd, c["sizes"][0]["id"], "ten", c["k"]))
		dong = "- [%s](%s/banh/%s)" % (ten, goc, w.slug(c["k"]))
		if gia:
			dong += ": %s %s" % (t("dat_banh_c826c3782", "từ"), w.tien_vn(min(gia)))
		if c.get("desc"):
			dong += ". " + w.cat_chu(c["desc"], 160)
		banh.append(dong)
	if banh:
		ra += ["## " + _mot_dong(t("dat_banh_29bae8a2d", "Bánh ổ sinh nhật"))] + banh + [""]
	if mua.get("co"):
		ds = []
		for g in w.nhom_mua(mua):
			sizes = g.get("sizes") or []
			if not sizes:
				continue
			ten = _mot_dong(w._t_mon(nd, sizes[0].get("ma"), "ten", g.get("ten")))
			duong = (duong_mon(g.get("khoa")) if duong_mon else "") or "/in-season/" + w.quote(str(g.get("khoa") or ""), safe="")
			gia = [s.get("gia") for s in sizes if s.get("gia")]
			dong = "- [%s](%s%s)" % (ten, goc, duong)
			if gia:
				dong += ": %s %s" % (t("dat_banh_c826c3782", "từ"), w.tien_vn(min(gia)))
			if g.get("mo_ta"):
				dong += ". " + w.cat_chu(g["mo_ta"], 160)
			ds.append(dong)
		if ds:
			ra += ["## %s: %s" % (_mot_dong(t("tab_season", "In season")), _mot_dong(mua.get("ten_mua")))] + ds + [""]
	cach = [chu(k) for k in ("seo_mt_dat_truoc", "seo_mt_giao_hang_doi_tra", "seo_mt_dat_ban") if chu(k)]
	if cach:
		ra += ["## Cách đặt"] + ["- " + x for x in cach] + [""]
	ra.append("## Các trang chính")
	for duong, k_td, k_mt in TRANG:
		if duong == "/in-season" and not mua.get("co"):
			continue
		ten = chu(k_td).split(" · ")[0] or _mot_dong(t(TEN_TRANG.get(duong, ""), "")) or chu(k_mt).split(":")[0] or duong
		ra.append("- [%s](%s%s)%s" % (ten, goc, "" if duong == "/" else duong, ": " + chu(k_mt) if chu(k_mt) else ""))
	return "\n".join(ra).rstrip("\n") + "\n"
