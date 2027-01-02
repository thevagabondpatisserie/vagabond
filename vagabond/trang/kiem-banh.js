/* Kiem banh ngay v3 - them Cho chot + ten khach (y Loan Anh 01/08); truoc do v2 - them tab cac ngay ke tiep (01/08: anh Viet yeu cau,
   de bep gom san xuat truoc; banh HSD 3 ngay, lam truoc ra dong roi do glaze).
   Chay trong truong `javascript` cua Web Page /kiem-banh.
   Boot trong window load - bai hoc CSRF tu app /bep. */
/* ---------------- O tim, chip nhom banh, chip trang thai (v571) ----------------
   Anh Viet 04/10/2026: "man kiem banh thieu chip loc, chip trang thai, phan
   loai theo nhom banh (Banh nuong, banh lanh, banh kho), o tim kiem san pham
   theo ten theo ma".

   Dung chung cho HAI khoi ben duoi (Kiem banh ngay va Kiem banh theo diem
   ban), nen dat o day mot lan. Phan THUAN (nhom, bo dau, loc, dem) tach rieng
   khoi phan ve de ca kiem chay duoc tren node.

   Nhom lay theo TIEN TO MA, dung bang kiem_banh.TIEN_TO_THEM_TAY dang dung:
   ca hai bang deu khong tra item_group, va tien to ma la cach chinh may chu
   dang chia loai banh. */
var KB_LOC = (function () {
	var NHOM = [
		{ k: "nuong", ten: "Bánh nướng", tien_to: ["BANU"] },
		{ k: "lanh", ten: "Bánh lạnh", tien_to: ["BAEN"] },
		{ k: "kho", ten: "Bánh khô", tien_to: ["BACF"] },
		{ k: "sn", ten: "Bánh sinh nhật", tien_to: ["BAWC"] },
		{ k: "mua", ten: "Hộp theo mùa", tien_to: ["BASS"] },
		{ k: "si", ten: "Bánh sỉ", tien_to: ["BAWS"] },
		{ k: "btp", ten: "Bán thành phẩm", tien_to: ["BTPB", "BTPN"] },
		{ k: "khac", ten: "Khác", tien_to: [] }
	];

	function nhomCua(ma) {
		var m = String(ma || "").toUpperCase();
		for (var i = 0; i < NHOM.length; i++) {
			for (var j = 0; j < NHOM[i].tien_to.length; j++) {
				if (m.indexOf(NHOM[i].tien_to[j]) === 0) return NHOM[i].k;
			}
		}
		return "khac";
	}

	function boDau(s) {
		return String(s == null ? "" : s).toLowerCase()
			.normalize("NFD").replace(/[\u0300-\u036f]/g, "")
			.replace(/\u0111/g, "d").replace(/\s+/g, " ").trim();
	}

	/* Go "banh tra xanh" hay "baen 12" deu ra: moi tu go phai co trong ten
	   HOAC ma, khong can dung thu tu, khong can dau. */
	function khop(d, tim) {
		var tu = boDau(tim).split(" ").filter(Boolean);
		if (!tu.length) return true;
		var kho = boDau((d.ma_hang || "") + " " + (d.ten_banh || ""));
		for (var i = 0; i < tu.length; i++) if (kho.indexOf(tu[i]) < 0) return false;
		return true;
	}

	/* st = {tim, nhom, tt}; cacTT = [{k, ten, loc(d)}]. Tra ve:
	   ds   dong khop CA BA dieu kien, giu thu tu goc
	   demN so dong moi nhom, tinh SAU tim va trang thai (bam chip la thay dung so do)
	   demT so dong moi trang thai, tinh SAU tim va nhom */
	function loc(dsGoc, st, cacTT) {
		st = st || {};
		var ttLoc = null;
		(cacTT || []).forEach(function (t) { if (t.k === st.tt) ttLoc = t.loc; });
		var demN = {}, demT = {}, ds = [];
		(dsGoc || []).forEach(function (d) {
			if (!khop(d, st.tim)) return;
			var n = nhomCua(d.ma_hang);
			var hopTT = !ttLoc || ttLoc(d);
			var hopN = !st.nhom || st.nhom === n;
			if (hopTT) demN[n] = (demN[n] || 0) + 1;
			if (hopN) (cacTT || []).forEach(function (t) { if (t.loc(d)) demT[t.k] = (demT[t.k] || 0) + 1; });
			if (hopTT && hopN) ds.push(d);
		});
		return { ds: ds, demN: demN, demT: demT };
	}

	/* Chia dong theo nhom, dung thu tu NHOM, bo nhom rong. */
	function chiaNhom(ds) {
		var theo = {};
		ds.forEach(function (d) { var n = nhomCua(d.ma_hang); (theo[n] = theo[n] || []).push(d); });
		return NHOM.filter(function (n) { return theo[n.k]; })
			.map(function (n) { return { k: n.k, ten: n.ten, ds: theo[n.k] }; });
	}

	/* Ve thanh loc vao hop `id`. O tim chi dung MOT lan roi giu nguyen, de
	   dang go ma bang ve lai thi khong mat con tro. Hop khong co tren trang
	   (trang cu) thi bo qua, loc khong co tac dung. */
	function veThanh(id, st, kq, tong, cacTT, doi) {
		var hop = document.getElementById(id);
		if (!hop) return;
		var oTim = document.getElementById(id + "-tim");
		if (!oTim) {
			hop.innerHTML = '<input id="' + id + '-tim" class="kb-tim" type="search" autocomplete="off" '
				+ 'placeholder="Tìm tên hoặc mã bánh" aria-label="Tìm bánh">'
				+ '<div id="' + id + '-chip"></div>';
			oTim = document.getElementById(id + "-tim");
			oTim.value = st.tim || "";
			oTim.oninput = function () { doi("tim", oTim.value); };
		}
		/* v1249: mỗi bộ lọc một chip trên một hàng, bấm thì mở bảng chọn (cách của app). */
		var tongN = 0;
		NHOM.forEach(function (n) { tongN += kq.demN[n.k] || 0; });
		var dsN = dsChon("Mọi nhóm", tongN, NHOM.filter(function (n) { return kq.demN[n.k] || st.nhom === n.k; }), kq.demN);
		var dsT = dsChon("Mọi trạng thái", null, cacTT || [], kq.demT);
		var x = '<div class="kb-hang">'
			+ (st.nhom || st.tt || st.tim ? '<button type="button" class="kb-chip kb-lc kb-bo-loc" data-boloc="1">Bỏ lọc</button>' : "")
			+ chipLoc("nhom", "Nhóm bánh", dsN, st.nhom) + chipLoc("tt", "Trạng thái", dsT, st.tt) + "</div>";
		var chipHop = document.getElementById(id + "-chip");
		chipHop.onclick = function (ev) {
			if (ev.target.closest("[data-boloc]")) {
				oTim.value = "";
				doi("tim", ""); doi("nhom", ""); doi("tt", "");
				return;
			}
			var n = ev.target.closest("[data-loc]"), k = n && n.getAttribute("data-loc");
			if (!k) return;
			moChon(k === "nhom" ? "Nhóm bánh" : "Trạng thái", k === "nhom" ? dsN : dsT, st[k] || "", function (v) { doi(k, v); }, function () {
				var c = chipHop.querySelector('[data-loc="' + k + '"]');
				if (c && c.focus) c.focus();
			});
		};
		if (chipHop.__chu === x) return;
		chipHop.innerHTML = x; chipHop.__chu = x;
	}
	/* Các lựa chọn của một bộ lọc, dòng đầu là bỏ bộ lọc đó. */
	function dsChon(moi, tong, ds, dem) {
		return [{ k: "", ten: moi, so: tong }].concat(ds.map(function (n) { return { k: n.k, ten: n.ten, so: dem[n.k] || 0 }; }));
	}
	function chipLoc(k, nhan, ds, dang) {
		var c = ds.filter(function (n) { return n.k === (dang || ""); })[0] || ds[0];
		return '<button type="button" class="kb-chip kb-lc kb-so-ra' + (dang ? " on" : "") + '" data-loc="' + k + '" aria-haspopup="dialog" aria-label="' + nhan + ": " + c.ten + '"><span>'
			+ c.ten + (c.so == null ? "" : " (" + c.so + ")") + "</span></button>";
	}
	/* Bảng chọn trượt từ dưới lên như app (luật 2b.2: không dùng hộp xổ của trình duyệt). Quá 8 lựa chọn thì có ô tìm. */
	function moChon(tieuDe, ds, dang, chon, xong) {
		var ov = document.createElement("div");
		ov.className = "vkb-lop";
		ov.innerHTML = '<div class="vkb-hop vkb-gon" role="dialog" aria-modal="true" aria-label="' + tieuDe + '"><div class="vkb-dau"><b>' + tieuDe + '</b><button type="button" data-dong="1" aria-label="Đóng"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg></button></div>'
			+ (ds.length > 8 ? '<div class="vkb-tim"><input type="search" placeholder="Tìm nhanh" aria-label="Tìm trong ' + tieuDe + '" autocomplete="off"></div>' : "")
			+ '<div class="vkb-ds"></div></div>';
		var g = ov.querySelector(".vkb-ds"), tim = ov.querySelector("input");
		function ve() {
			var tu = boDau(tim ? tim.value : ""), hien = ds.filter(function (n) { return !tu || boDau(n.ten).indexOf(tu) >= 0; });
			g.innerHTML = hien.map(function (n) {
				var on = n.k === dang;
				return '<button type="button" class="vkb-chon' + (on ? " on" : "") + '" data-chon="' + n.k + '" aria-pressed="' + on + '"><span>' + n.ten + "</span>"
					+ (n.so == null ? "" : "<i>" + n.so + "</i>") + (on ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>' : "") + "</button>";
			}).join("") || '<div class="vkb-rong">Không có lựa chọn nào khớp.</div>';
		}
		function dong() {
			document.removeEventListener("keydown", phim, true);
			if (ov.parentNode) ov.parentNode.removeChild(ov);
			xong();
		}
		function phim(e) { if (e.key === "Escape" || e.key === "Esc") { e.preventDefault(); dong(); } }
		ov.onclick = function (e) {
			var n = e.target.closest("[data-chon]");
			if (n) { chon(n.getAttribute("data-chon")); dong(); } else if (e.target === ov || e.target.closest("[data-dong]")) dong();
		};
		if (tim) tim.oninput = ve;
		ve();
		document.addEventListener("keydown", phim, true);
		document.body.appendChild(ov);
		var dau = ov.querySelector(".vkb-chon.on") || ov.querySelector("[data-dong]");
		if (dau && dau.focus) dau.focus();
	}

	/* Dong bao khi loc ra rong: noi ro dang loc gi, kem nut bo loc. */
	function rong(tong) {
		return '<div class="kb-trong">Không có bánh nào khớp bộ lọc (bảng có ' + tong + ' dòng).<br>'
			+ '<button class="kb-chip kb-bo-loc" data-boloc="1">Bỏ lọc</button></div>';
	}

	function tieuDe(ten, so) {
		return '<div class="kb-nhom-td">' + ten + ' <span>' + so + "</span></div>";
	}

	return { NHOM: NHOM, nhomCua: nhomCua, boDau: boDau, khop: khop, loc: loc,
		chiaNhom: chiaNhom, veThanh: veThanh, rong: rong, tieuDe: tieuDe };
}());

(function () {
	var DL = null, DANG_SUA = null, VE_TRUOC = null, NGAY_CHON = null;
	/* v571: bo loc cua bang (o tim, chip nhom, chip trang thai). Giu khi doi
	   ngay: nguoi ta dang soi banh lanh thi qua ngay mai van muon soi banh lanh. */
	var LOC = { tim: "", nhom: "", tt: "" };
	var TT_NGAY = [
		{ k: "con", ten: "Còn bán", loc: function (d) { return d.co_the_ban > 0; } },
		{ k: "het", ten: "Hết", loc: function (d) { return !d.an_con && !d.co_the_ban; } },
		{ k: "dem", ten: "Chưa đếm", loc: function (d) { return !!d.an_con; } },
		{ k: "am", ten: "Nhận lố", loc: function (d) { return d.co_the_ban < 0; } },
		{ k: "cho", ten: "Khách chờ chốt", loc: function (d) { return d.cho_chot > 0; } },
		{ k: "huy", ten: "Có huỷ", loc: function (d) { return d.huy > 0; } },
		{ k: "web", ten: "Tắt web", loc: function (d) { return !!d.tat_web; } }
	];
	function doiLoc(k, v) {
		LOC[k] = v || "";
		ve();
	}
	/* Mỗi bánh một dòng, mỗi lần một con số (anh Việt 02/01/2027: màn rối nên ghi nhầm). XEM: số đang bày ở cuối
	   dòng. MO: bánh đang mở đủ các ô. Ô của số đang bày chỉ có một chỗ gõ: trên dòng khi đóng, trong thẻ khi mở. */
	var XEM = "ban", MO = "";
	var CACH_XEM = [["ban", "Còn bán"], ["sx", "Bếp làm"], ["so_btp", "BTP sẵn"]];
	try { if (/^(sx|so_btp)$/.test(localStorage.getItem("kb_xem") || "")) XEM = localStorage.getItem("kb_xem"); } catch (e) {}
	function veXem() {
		var g = document.getElementById("kb-xem");
		if (g) g.innerHTML = CACH_XEM.map(function (x) { return '<button type="button" data-xem="' + x[0] + '" aria-pressed="' + (XEM === x[0]) + '"' + (XEM === x[0] ? ' class="on"' : "") + ">" + x[1] + "</button>"; }).join("");
	}
	function doiXem(k) {
		XEM = k; MO = "";
		try { localStorage.setItem("kb_xem", k); } catch (e) {}
		veXem(); ve();
	}
	function oGon(d) { return XEM !== "ban" && MO !== d.ma_hang; }
	function oSX(d) {
		return o(d, "sx", "Bếp làm " + fmtNgan(NGAY_CHON), d.sx, suaSx(), suaSx() ? "" : "khoa-sx", d.sx_ai ? '<div class="kb-nguon kb-ai">' + chuSach(d.sx_ai) + "</div>" : "");
	}
	function dongGon(d) {
		var mo = MO === d.ma_hang, b = Number(d.co_the_ban) || 0, x = d.an_con ? '<span class="kb-tt vang">Chưa đếm</span>' : "";
		if (b < 0) x += '<span class="kb-tt do">Nhận lố ' + (-b) + "</span>";
		if (d.cho_chot > 0) x += '<span class="kb-tt vang">Khách chờ ' + d.cho_chot + "</span>";
		if (d.huy > 0) x += '<span class="kb-tt do">Huỷ ' + d.huy + "</span>";
		if (d.tat_web) x += '<span class="kb-tt xam">Tắt web</span>';
		return '<div class="kb-gon"><button type="button" class="kb-mo" data-mo="' + chuSach(d.ma_hang) + '" aria-expanded="' + mo + '">'
			+ (d.hinh ? '<img src="' + d.hinh + '" loading="lazy" alt="">' : '<i class="kb-noimg"></i>')
			+ "<span><strong>" + chuSach(d.ten_banh || d.ma_hang) + "</strong>" + (x ? '<em class="kb-tts">' + x + "</em>" : "") + "</span>"
			+ (oGon(d) ? "" : '<u class="' + (b > 0 ? "duong" : b < 0 ? "am" : "") + '">' + (d.an_con ? "·" : b) + "</u>")
			+ '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>'
			+ (oGon(d) ? (XEM === "sx" ? oSX(d) : BTP[d.ma_hang] ? oBTP(d.ma_hang, "so_btp", "BTP sẵn") : '<div class="kb-o"><b>-</b></div>') : "") + "</div>";
	}
	var NGHI_DEN = 0;   // moc thoi gian duoc phep goi dong bo lai
	var BTP = {}; // ma -> {so_btp, con_nhan, web} tu bang BTP cua bep (v677: web = ba ngày web nhận)
	var BTP_SUA = false; // chi bep duoc sua (server quyet qua quyen_btp)
	/* v646 Refill (anh Việt duyệt 09/11): đơn đặt xa ngày theo mã, lịch refill sắp tới. */
	var BTP_XA = {}, LICH_RF = [], RF_LOI = "", DOT_XONG = [];
	var SO_NGAY = 4; // hom nay + 3 ngay ke

	function ngayISO(d) {
		return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
	}
	function homNay() { return ngayISO(new Date()); }
	function fmtVN(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4); }
	function fmtNgan(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7); }

	function API(m, b) {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		return fetch("/api/method/vagabond.kiem_banh." + m, {
			method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify(b || {})
		}).then(function (r) {
			if (r.status === 403 || r.status === 401) {
				location.href = "/login?redirect-to=/kiem-banh"; throw new Error("login");
			}
			return r.json().then(function (j) {
				if (!r.ok) {
					var loi = j.exception || "Loi he thong";
					try { loi = JSON.parse(JSON.parse(j._server_messages)[0]).message; } catch (e) {}
					throw new Error(loi);
				}
				return j.message;
			});
		});
	}

	/* Luoi chan cuoi cung: khong bao gio de mot khoa API di ra man hinh.
	   May chu da giau roi (vagabond/lib.giau_khoa), day la lop thu hai,
	   phong khi loi den tu mot duong khac chua qua cho do.
	   Ngay 26/08/2026 Sales chup duoc mot man hinh co ca khoa Pancake. */
	function sach(t) {
		return String(t == null ? "" : t)
			.replace(/(api_key|access_token|token|key)=[^&\s"']+/gi, "$1=***");
	}

	/* Loi cua thu vien mang dai loang ngoang va khong noi ai phai lam gi.
	   Bat lay may dang hay gap, doi thanh mot cau nguoi doc hieu duoc. */
	function loiNguoiDoc(t) {
		var x = sach(t);
		if (/403|Forbidden/i.test(x)) {
			return "Sổ đơn đang từ chối lượt gọi. Thường do nhiều máy cùng mở màn "
				+ "kiểm bánh, đợi vài phút là hết. Số dưới đây là của lần đồng bộ trước.";
		}
		if (/401|Unauthorized/i.test(x)) return "Sổ đơn cũ không nhận khoá. Báo quản trị hệ thống.";
		if (/50\d|Server Error/i.test(x)) return "Máy chủ sổ đơn đang trục trặc. Lát nữa thử lại.";
		if (/Timeout|timed out|Connection/i.test(x)) return "Không nối được sổ đơn. Kiểm tra mạng rồi thử lại.";
		return x.length > 160 ? "Chưa kéo được đơn từ sổ đơn. Lát nữa thử lại." : x;
	}

	function bao(t, xau) {
		var el = document.getElementById("kb-bao");
		el.textContent = sach(t); el.className = xau ? "loi" : "";
		if (t) setTimeout(function () { if (el.textContent === sach(t)) el.textContent = ""; }, 4000);
	}

	/* Dong canh bao NAM LAI tren man, khong tu tat sau bon giay nhu bao().
	   So dang bay la so cu thi phai noi ro chung nao no con cu, chu khong
	   nhap nhay mot cai roi bien mat. */
	function baoDai(t) {
		var el = document.getElementById("kb-canh");
		if (!el) return;
		if (!t) { el.textContent = ""; el.style.display = "none"; return; }
		el.textContent = sach(t);
		el.style.display = "";
	}

	function veChips() {
		var g = document.getElementById("kb-chips");
		var t = new Date(); t.setHours(0, 0, 0, 0);
		var h = "";
		/* v660 (Loan Anh 15/11/2026): chip Hôm qua đứng trước Hôm nay để tra soát
		   tồn, và ô Ngày khác mở bảng trong 30 ngày gần đây. Ngày đã qua chỉ xem. */
		var trong = false;
		for (var i = -1; i < SO_NGAY; i++) {
			var d = new Date(t); d.setDate(t.getDate() + i);
			var iso = ngayISO(d);
			if (iso === NGAY_CHON) trong = true;
			h += '<button class="kb-chip' + (iso === NGAY_CHON ? " on" : "") + '" data-ngay="' + iso + '">'
				+ (i === -1 ? "Hôm qua " : (i === 0 ? "Hôm nay " : "")) + fmtNgan(iso) + "</button>";
		}
		var xa = new Date(t); xa.setDate(t.getDate() - 30);
		h += '<label class="kb-chip kb-ngay-khac' + (trong ? "" : " on") + '">Ngày khác'
			+ (trong ? "" : " " + fmtNgan(NGAY_CHON))
			+ '<input type="date" id="kb-ngay-khac" min="' + ngayISO(xa) + '" max="' + ngayISO(new Date(t.getTime() - 86400000))
			+ '" value="' + (trong ? "" : NGAY_CHON) + '" aria-label="Chọn ngày khác"></label>';
		g.innerHTML = h;
		document.getElementById("kb-ngay-to").textContent = fmtVN(NGAY_CHON);
		// Chot ngay chi danh cho HOM NAY - ngay mai chua ban xong thi chot gi.
		var laHomNay = NGAY_CHON === homNay();
		document.getElementById("kb-chot").style.display = laHomNay ? "" : "none";
	}

	function chonNgay(iso) {
		NGAY_CHON = iso; DL = null; VE_TRUOC = null; DANG_SUA = null;
		veChips();
		document.getElementById("kb-luoi").innerHTML = '<div class="kb-trong">Đang tải ngày ' + fmtVN(iso) + "...</div>";
		MUA_MO = null; veMua();
		/* Ngày đã qua chỉ đọc bảng (máy chủ cũng chặn kéo Pancake cho ngày cũ). */
		API(daQua(iso) ? "bang" : "dong_bo", { ngay: iso }).then(nhan).catch(function () { taiLai(true); });
		taiSi(true);
	}
	function daQua(iso) { return iso < homNay(); }
	/* Codex #569: bảng ngày đã qua chỉ để tra soát. Mọi chỗ ghi (ô sửa, Refill,
	   công tắc bán web, nút xoá dòng) hỏi hàm này, kể cả bảng quên chốt. */
	function chiXem() { return daQua(NGAY_CHON); }
	var CAU_CHI_XEM = "Bảng ngày cũ chỉ xem được. Số cần sửa thì ghi ở bảng hôm nay.";
	var CAU_KHOA_SX = "Ô Bếp làm do bên Sales nhập. Cần đổi số thì báo bạn Sales đang ca.";
	function suaSx() { return !!(DL && DL.sua_sx); }

	function nhan(m) {
		// Chong dua nhau: nguoi dung vua doi tab ngay thi bo qua ket qua cu.
		if (!m || m.ngay !== NGAY_CHON) return;
		DL = m;
		/* May chu bao chua keo duoc don: bay canh bao va NGHI dung bang do,
		   khong dap cua Pancake ba muoi giay mot lan vao cai cua dang dong. */
		if (m.loi) {
			baoDai(m.loi);
			NGHI_DEN = Date.now() + Math.max(Number(m.cho_giay) || 0, 60) * 1000;
		} else {
			baoDai("");
			NGHI_DEN = 0;
		}
		document.getElementById("kb-luc").textContent =
			(m.dong_bo_luc ? "Cập nhật đơn lúc " + m.dong_bo_luc.slice(11, 16) : "Chưa đồng bộ")
			+ ((m.dong || []).some(function (d) { return d.an_con; }) ? " · Số Còn hiện sau khi đếm từng món" : "");
		var chot = m.tinh_trang === "Da chot";
		if (chot) document.getElementById("kb-chot").style.display = "none";
		var oChot = document.getElementById("kb-dachot");
		oChot.style.display = chot ? "" : "none";
		/* v660: ghi giờ chốt, và nói rõ số trên bảng là số lúc chốt. */
		if (chot) oChot.textContent = "Đã chốt" + (m.chot_luc ? " lúc " + m.chot_luc.slice(11, 16) : "")
			+ ". Bảng giữ nguyên số lúc chốt. Bánh bán sau giờ chốt nằm ở ô Bán sau chốt và máy đã trừ tiếp vào tồn ngày hôm sau.";
		var qua = daQua(NGAY_CHON);
		document.getElementById("kb-dongbo").style.display = qua ? "none" : "";
		document.getElementById("kb-them").style.display = qua ? "none" : "";
		veNutGiay();
		/* v1200: đếm tủ là việc của hôm nay; ngày cũ mở ra xem lại số đã đếm, ngày mai chưa có tủ để đếm. */
		var nutDem = document.getElementById("kb-dem");
		if (nutDem) { nutDem.style.display = NGAY_CHON > homNay() ? "none" : ""; nutDem.textContent = qua ? "Xem số đếm" : "Đếm bánh"; }
		ve();
		veMua();
		taiSi(false);
	}

	/* v1268: đơn bánh mùa giao ngày này. Bánh mùa không tự thành dòng của bảng nên trước đây Bếp không thấy ở đây.
	   Khối chỉ để xem; muốn ghi Bếp làm thì thêm món vào bảng. Ít món thì mở sẵn, nhiều món thì thu gọn. */
	var MUA_MO = null, MUA_VE = "";
	function muaDon(m) {
		var ds = m.don || [], hien = ds.slice(0, 6).map(function (x) { return chuSach(x[0]) + (x[1] > 1 ? " (" + x[1] + ")" : ""); });
		return "Đơn " + hien.join(", ") + (ds.length > 6 ? " và " + (ds.length - 6) + " đơn nữa" : "") + (m.cho ? ". Chờ chốt " + m.cho + " cái" : "");
	}
	function veMua() {
		var o = document.getElementById("kb-mua"), ds = (DL && DL.don_mua) || [];
		if (!o) return;
		if (!o.__daGan) { o.__daGan = 1; o.addEventListener("click", bamMua); }
		var mo = !!MUA_MO, them = DL && DL.tinh_trang !== "Da chot" && !chiXem();
		var h = "", so = 0, cho = 0;
		ds.forEach(function (m) { so += Number(m.so) || 0; cho += Number(m.cho) || 0; });
		if (ds.length) {
			h = '<div class="kb-si-the"><button type="button" class="kb-mua-dau" data-mua-mo="1" aria-expanded="' + mo + '"><span><b>Bánh mùa giao ngày này</b><em>'
				+ ds.length + " món, " + so + " cái" + (cho ? ", " + cho + " cái chờ chốt" : "") + '</em></span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>';
			if (mo) h += '<div class="kb-si-ghi">Khung này chỉ để xem.' + (them ? " Muốn ghi Bếp làm cho món nào thì bấm Thêm vào bảng." : "") + "</div>"
				+ ds.map(function (m) {
					return '<div class="kb-mua-mon">' + siMon({ anh: m.hinh, ten: m.ten, ma: m.ma, sl: m.so }) + '<div class="kb-si-ghi">' + muaDon(m) + (m.co_dong ? ". Đã có trên bảng" : "") + "</div>"
						+ (them && !m.co_dong ? '<button type="button" class="kb-si-nut" data-mua-them="' + chuSach(m.ma) + '">Thêm vào bảng</button>' : "") + "</div>";
				}).join("");
			h += "</div>";
		}
		if (h === MUA_VE && (o.childElementCount || !h)) return;
		MUA_VE = h; o.innerHTML = h;
	}
	function bamMua(e) {
		var t = e.target && e.target.closest ? e.target.closest("[data-mua-mo],[data-mua-them]") : null;
		if (!t) return;
		if (t.hasAttribute("data-mua-mo")) { MUA_MO = t.getAttribute("aria-expanded") !== "true"; veMua(); return; }
		var ma = t.getAttribute("data-mua-them"), ngay = NGAY_CHON;
		t.disabled = true;
		API("them_dong", { ngay: ngay, ma_hang: ma }).then(function () {
			bao("Đã thêm vào bảng. Số Đã đặt tự có ở lần đồng bộ tới.");
		}).catch(function (x) { t.disabled = false; bao(loiNguoiDoc(x.message), true); }).then(function () { if (ngay === NGAY_CHON) taiLai(); });
	}

	/* v1249: chụp giấy bếp. Chỉ hiện với người ghi được Bếp làm (Sales) hoặc BTP sẵn (Bếp), bảng còn mở. */
	function veNutGiay() {
		var n = document.getElementById("kb-giay");
		if (!n) return;
		var mo = DL && DL.tinh_trang !== "Da chot" && !chiXem() && (suaSx() || BTP_SUA);
		n.style.display = mo ? "" : "none";
		if (mo) demGiay(n);
	}
	/* v1251: số món đọc từ giấy trong nhóm Zalo bếp đang chờ ghi. Mỗi ngày hỏi lại tối đa hai phút một lần. */
	var GIAY_LUC = 0, GIAY_NGAY = "";
	function demGiay(n) {
		if (GIAY_NGAY === NGAY_CHON && Date.now() - GIAY_LUC < 120000) return;
		if (GIAY_NGAY !== NGAY_CHON) n.textContent = "Số từ giấy bếp";
		var ngay = GIAY_NGAY = NGAY_CHON; GIAY_LUC = Date.now();
		window.GIAY_BEP.dem(ngay).then(function (so) {
			if (ngay !== NGAY_CHON) return;
			n.textContent = so ? "Số từ giấy bếp: " + so + " món chờ ghi" : "Số từ giấy bếp";
			nhacKhac("giay", so ? "Giấy bếp: " + so + " món chờ ghi" : "");
		});
	}
	/* Việc đang chờ trong khung Việc khác: nói ngay trên dòng gập để không ai bỏ sót. */
	var NHAC_KHAC = {};
	function nhacKhac(viec, chu) {
		var k = document.getElementById("kb-khac-so");
		NHAC_KHAC[viec] = chu;
		if (k) k.textContent = [NHAC_KHAC.giay, NHAC_KHAC.menu].filter(Boolean).join(" · ");
	}

	/* v770 (#704 đợt 2): nhóm Đơn sỉ theo ngày. Chờ xếp lịch để Bếp cân đối, không cộng;
	   Đã chốt theo ngày giao, chỉ đơn đủ điều kiện mới cộng vào số phải làm (máy chủ quyết
	   cờ `tinh`). Không có giá, tiền, số điện thoại. Đọc lại tối đa một phút một lần. */
	var SI_DL = null, SI_LUC = 0;
	function taiSi(ep) {
		if (!ep && Date.now() - SI_LUC < 60000) return;
		SI_LUC = Date.now();
		var ngay = NGAY_CHON;
		var o = document.getElementById("kb-si");
		if (ep && o) o.innerHTML = '<div class="kb-si-the"><div class="kb-si-kt">Đơn sỉ Bếp làm</div><div class="kb-si-ghi">Đang tải đơn sỉ...</div></div>';
		API("don_si", { ngay: ngay }).then(function (m) {
			if (!m || m.ngay !== NGAY_CHON) return;
			SI_DL = m; veSi();
		}).catch(function (e) {
			if (ngay !== NGAY_CHON || !o) return;
			o.innerHTML = '<div class="kb-si-the"><div class="kb-si-kt">Đơn sỉ Bếp làm</div><div class="kb-si-ghi">Chưa đọc được đơn sỉ: ' + chuSach(loiNguoiDoc(e.message)) + ' Bấm Đồng bộ để thử lại.</div></div>';
		});
	}
	function siMon(d) {
		return '<div class="kb-si-mon">' + (d.anh ? '<img src="' + chuSach(d.anh) + '" loading="lazy" alt="">' : "<i></i>")
			+ "<span>" + chuSach(d.ten || d.ma) + "</span><b>" + (Number(d.sl) || 0) + "</b></div>";
	}
	/* v786 (#704 đợt 3): ngày giao do Sales chốt, ngày làm do Bếp xếp. Đơn hiện ở ngày
	   LÀM; chưa ai xếp thì làm trước ngày giao 1 ngày. Bếp đổi bằng nút Đổi ngày làm. */
	var THU_SI = ["Chủ nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
	function thuNgay(iso) {
		if (!iso) return "";
		var d = new Date(iso.slice(0, 10) + "T00:00:00");
		return THU_SI[d.getDay()] + " " + fmtNgan(iso);
	}
	var LY_DO_QUA = {
		vao_tre: "Khách trả tiền sau ngày làm dự kiến nên đơn chưa có trong số Bếp làm hôm đó. Kiểm tra bánh trong tủ; chưa có thì Đổi ngày làm sang hôm nay.",
		cho_tien: "Chưa đủ tiền nên chưa cộng vào số phải làm. Chờ tiền về rồi mới xếp lại ngày làm.",
		qua_giao: "Đã quá ngày giao. Sales trao đổi lịch giao mới với khách."
	};
	var CHIP_QUA = { vao_tre: ["do", "Cần kiểm tra"], cho_tien: ["xam", "Chờ tiền về"], qua_giao: ["do", "Quá ngày giao"] };
	function siDon(r, chip) {
		var ngay = r.ngay_muon && r.lich !== "da_chot" ? "Khách muốn " + fmtNgan(r.ngay_muon) + (r.ngay_xn ? ", Sales đề xuất " + fmtNgan(r.ngay_xn) : "")
			: "Giao " + thuNgay(r.ngay_hen || "");
		var lam = r.ngay_lam ? "Làm " + thuNgay(r.ngay_lam) + (r.lam_da_xep ? " (Bếp đã xếp)" : " (trước ngày giao 1 ngày)") : "";
		// #704 ca trả tiền trễ: máy chủ quyết còn đổi được không (doi_duoc), kể cả
		// khi ngày làm dự kiến đã qua mà còn kịp giao.
		var doi = !chiXem() && !!(SI_DL && SI_DL.sua_lam) && r.ngay_lam && !!r.doi_duoc;
		return '<div class="kb-si-don" data-kbsi="' + chuSach(r.ma) + '"><div class="kb-si-dau"><b>' + chuSach(r.ma) + '</b><span class="kh">'
			+ chuSach(r.khach) + "</span>" + chip + "</div>"
			+ '<div class="kb-si-ghi">' + chuSach(ngay) + "</div>"
			+ (r.ly_do && LY_DO_QUA[r.ly_do] ? '<div class="kb-si-ghi kb-si-canh">' + chuSach(LY_DO_QUA[r.ly_do]) + "</div>" : "")
			+ (lam ? '<div class="kb-si-lam"><span>' + chuSach(lam) + "</span>"
				+ (doi ? '<button type="button" class="kb-si-nut" data-si-doi="' + chuSach(r.name) + '">Đổi ngày làm</button>' : "") + "</div>"
				+ (doi ? '<div class="kb-si-chon" data-si-chon="' + chuSach(r.name) + '" hidden><label>Ngày Bếp làm<input type="date" value="' + chuSach(r.ngay_lam < homNay() ? homNay() : r.ngay_lam)
					+ '" min="' + homNay() + '" max="' + chuSach((r.ngay_hen || "").slice(0, 10)) + '"></label>'
					+ '<button type="button" class="kb-si-nut chinh" data-si-luu="' + chuSach(r.name) + '">Lưu ngày làm</button>'
					+ '<div class="kb-si-ghi">Ngày giao Sales chốt giữ nguyên. Số sỉ giữ chỗ từ ngày làm tới lúc giao.</div></div>' : "") : "")
			+ (r.dong || []).map(siMon).join("") + "</div>";
	}
	function ganSi(o) {
		if (!o || o.__daGanSi) return;
		o.__daGanSi = 1;
		o.addEventListener("click", function (e) {
			var t = e.target && e.target.closest ? e.target.closest("[data-si-doi],[data-si-luu]") : null;
			if (!t) return;
			if (chiXem()) { bao(CAU_CHI_XEM, true); return; }
			var ten = t.getAttribute("data-si-doi") || t.getAttribute("data-si-luu");
			var hop = o.querySelector('[data-si-chon="' + ten + '"]');
			if (!hop) return;
			if (t.hasAttribute("data-si-doi")) { hop.hidden = !hop.hidden; return; }
			var v = (hop.querySelector("input") || {}).value || "";
			if (!v) { bao("Chọn ngày làm.", true); return; }
			t.disabled = true;
			API("xep_ngay_lam_si", { name: ten, ngay: v }).then(function () {
				bao("Đã xếp ngày làm " + thuNgay(v) + ". Đơn chuyển sang ngày đó trên Kiểm bánh.");
				VE_TRUOC = null;
				taiLai();
				taiSi(true);
			}).catch(function (e2) { t.disabled = false; bao(loiNguoiDoc(e2.message), true); });
		});
	}
	function veSi() {
		var o = document.getElementById("kb-si"), m = SI_DL;
		if (!o || !m) return;
		ganSi(o);
		var cho = m.cho_xep || [], chot = m.da_chot || [], tong = m.tong || [], giao = m.giao_hom_nay || [], qua = m.qua_lam || [];
		var h = '<div class="kb-si-the"><div class="kb-si-kt">Đơn sỉ Bếp làm ngày <em>' + fmtVN(m.ngay) + "</em></div>"
			+ '<div class="kb-tts"><span class="kb-tt vang">Chờ xếp lịch ' + cho.length + '</span><span class="kb-tt xanh">Đã chốt ' + chot.length + "</span>"
			+ (qua.length ? '<span class="kb-tt do">Cần xử lý ' + qua.length + "</span>" : "") + "</div>";
		var hQua = qua.length ? '<div class="kb-si-nhom">Ngày làm dự kiến đã qua</div><div class="kb-si-ghi">Chưa cộng vào số phải làm hôm nay. Xử lý từng đơn trước khi giao.</div>'
			+ qua.map(function (r) { var c = CHIP_QUA[r.ly_do] || ["vang", "Cần xem"]; return siDon(r, '<span class="kb-tt ' + c[0] + '">' + c[1] + "</span>"); }).join("") : "";
		if (!cho.length && !chot.length && !giao.length && !qua.length) {
			o.innerHTML = h + '<div class="kb-si-ghi">Ngày này Bếp chưa có đơn sỉ web nào phải làm. Sales chốt ngày giao ở màn Đơn sỉ web thì đơn hiện ở ngày làm (trước ngày giao 1 ngày, Bếp đổi được).</div></div>';
			return;
		}
		h += hQua + '<div class="kb-si-nhom">Đã chốt</div>';
		if (tong.length) {
			h += '<div class="kb-si-ghi">Số sỉ phải làm ngày này, đã giữ chỗ (trừ Bán được) tới lúc giao:</div><div class="kb-si-tong">' + tong.map(siMon).join("") + "</div>";
		}
		h += chot.length ? chot.map(function (r) {
			return siDon(r, r.tinh ? '<span class="kb-tt xanh">Đã cộng</span>' : '<span class="kb-tt xam">Chờ tiền về</span>');
		}).join("") : '<div class="kb-si-ghi">Chưa có đơn sỉ nào đã chốt làm ngày này.</div>';
		if (giao.length) {
			h += '<div class="kb-si-nhom">Giao ngày này, ngày làm trước đó</div><div class="kb-si-ghi">Kiểm tra bánh trước khi giao. Số sỉ giữ chỗ tới lúc giao.</div>'
				+ giao.map(function (r) { return siDon(r, '<span class="kb-tt vang">Chờ giao</span>'); }).join("");
		}
		h += '<div class="kb-si-nhom">Chờ xếp lịch</div><div class="kb-si-ghi">Để Bếp cân đối, chưa cộng vào số phải làm.</div>';
		h += cho.length ? cho.map(function (r) {
			return siDon(r, '<span class="kb-tt vang">' + chuSach(r.lich_nhan) + "</span>");
		}).join("") : '<div class="kb-si-ghi">Không có đơn sỉ nào đang chờ xếp lịch dự kiến làm ngày này.</div>';
		o.innerHTML = h + "</div>";
	}

	function taiLai() {
		return API("bang", { ngay: NGAY_CHON }).then(nhan)
			.catch(function (e) { bao(loiNguoiDoc(e.message), true); });
	}

	function nsxLui(n) {
		var d = new Date(NGAY_CHON + "T00:00:00");
		d.setDate(d.getDate() - n);
		return ("0" + d.getDate()).slice(-2) + "/" + ("0" + (d.getMonth() + 1)).slice(-2);
	}
	function fmtNSX(iso) { if (!iso) return ""; return iso.slice(8, 10) + "/" + iso.slice(5, 7); }

	function ve() {
		var g = document.getElementById("kb-luoi");
		/* Dang go do trong o thi khong ve lai, ve lai la mat so dang go. */
		var dangGo = document.getElementById("kb-inp");
		if (DANG_SUA !== null && dangGo && document.activeElement === dangGo && dangGo.getAttribute("data-cua") === DANG_SUA) return;
		veLichRefill();
		var khoa = JSON.stringify([XEM, MO, NGAY_CHON, DL && DL.dong, DANG_SUA, BTP, BTP_SUA, LOC, BTP_XA, !!(DL && (DL.don_mua || []).length)]);
		if (khoa === VE_TRUOC && g.childElementCount) return;
		VE_TRUOC = khoa;
		if (!DL || !DL.dong.length) {
			g.innerHTML = '<div class="kb-trong">Ngày ' + fmtVN(NGAY_CHON) + (DL && (DL.don_mua || []).length ? " chưa có dòng nào trên bảng." : " chưa có đơn nào và chưa có dòng nào.") + '<br>Bấm Đồng bộ để lấy đơn, hoặc Thêm mã cho bánh bếp định làm.</div>';
			return;
		}
		var h = "";
		var xep = DL.dong.slice().sort(function (a, b) { return a.ma_hang < b.ma_hang ? -1 : 1; });
		var kq = KB_LOC.loc(xep, LOC, TT_NGAY);
		KB_LOC.veThanh("kb-loc", LOC, kq, xep.length, TT_NGAY, doiLoc);
		if (!kq.ds.length) {
			g.innerHTML = KB_LOC.rong(xep.length);
			return;
		}
		/* Chia theo nhom banh, moi nhom mot dong tieu de kem so dong. */
		KB_LOC.chiaNhom(kq.ds).forEach(function (nh) {
			h += KB_LOC.tieuDe(nh.ten, nh.ds.length);
			nh.ds.forEach(function (d) {
				/* v723 (giám đốc duyệt bản vẽ 06/12/2026): thẻ bánh theo giao diện mới, gom ô theo
				   việc: Hôm nay tại quầy, Web nhận đặt trước, Tủ bán thành phẩm. Ô giữ nguyên lớp
				   kb-o, nhãn và data-id cũ nên mọi đường sửa số, nhật ký, Refill chạy như trước. */
				h += '<div class="kb-the' + (MO === d.ma_hang ? " mo" : "") + '">' + dongGon(d) + '<div class="kb-than">'
					+ '<div class="kb-ten">'
					+ (d.hinh ? '<img src="' + d.hinh + '" loading="lazy" alt="">' : '<i class="kb-noimg"></i>')
					+ '<div class="kb-tenchu"><span>' + chuSach(d.ten_banh || d.ma_hang) + '</span><b>' + d.ma_hang + "</b></div>"
					+ nutWeb(d) + nutXoa(d) + "</div>"
					+ chipDong(d) + dongDem(d)
					+ '<div class="kb-khoi kb-k-quay"><div class="kb-kt">' + (NGAY_CHON === homNay() ? "Hôm nay tại quầy" : "Tại quầy ngày " + fmtNgan(NGAY_CHON)) + "</div>"
					+ '<div class="kb-ban-hang"><div class="kb-o kb-ban ' + (d.co_the_ban < 0 ? "am" : (d.co_the_ban ? "duong" : "")) + '"><label>BÁN ĐƯỢC</label><b>' + (d.an_con ? "·" : d.co_the_ban) + "</b></div>"
					+ '<div class="kb-phep">' + phepTinh(d) + "</div></div>"
					+ '<div class="kb-so kb-l3">'
					/* v653: dưới ô Bếp làm hiện ai sửa lần gần nhất ("Hân 21:05").
					   v764 (Loan Anh 09/12/2026): ô Bếp làm chỉ bên Sales sửa. Máy chủ quyết qua cờ
					   sua_sx và tự chặn lại khi lưu; người khác thấy số, không có bút chì. */
					+ (oGon(d) && XEM === "sx" ? "" : oSX(d))
					/* Cột Huỷ, gõ tay (anh Việt 06/09/2026, hướng A của issue #216). Huỷ trừ vào
					   BÁN ĐƯỢC, lúc chốt ngày ăn vào lô hàng như bánh bán ra; vỏ BTP KHÔNG trừ theo
					   huỷ (kiem_banh.chot_ngay). */
					+ o(d, "huy", "Huỷ", d.huy, true, "huy")
					+ o(d, "ton_d1", "Tồn " + (fmtNSX(d.nsx_d1) || nsxLui(1)), d.ton_d1, true, "", nguonO(d, "ton_d1"))
					+ o(d, "ton_d2", "Tồn " + (fmtNSX(d.nsx_d2) || nsxLui(2)), d.ton_d2, true, "", nguonO(d, "ton_d2"))
					+ o(d, "ton_cu", d.nsx_cu ? "Tồn " + fmtNSX(d.nsx_cu) : "Tồn cũ hơn", d.ton_cu, true, "", nguonO(d, "ton_cu"))
					/* v660: bánh bán sau giờ chốt, máy đã trừ vào Bán được và tồn hôm sau. */
					+ (d.ban_sau_chot ? '<div class="kb-o kb-sau-chot"><label>Bán sau chốt</label><b>' + d.ban_sau_chot + "</b></div>" : "")
					+ "</div>"
					+ '<div class="kb-so kb-l4 kb-giu">'
					/* Từ 20:00 món chưa đếm: máy chủ không gửi Bán được và các đơn đã trừ (kiem_banh.ma_an_con). */
					+ (d.an_con ? "" : o(d, "da_dat", "Đã đặt", d.da_dat, false) + o(d, "phat_sinh", "Phát sinh", d.phat_sinh, false))
					+ oCho(d.cho_chot)
					+ (d.an_con ? "" : oKhac(d.don_khac))
					+ "</div>"
					+ dsKhach(d)
					+ "</div>"
					/* v677 (Loan Anh 20/11/2026): ba ô Web nhận. v723: không còn nguồn đợt Refill. */
					+ '<div class="kb-khoi kb-k-web"><div class="kb-kt">Web nhận đặt trước</div>'
					+ '<div class="kb-so kb-l3">' + oWeb(d.ma_hang) + "</div>"
					+ '<div class="kb-ghi">Khách thấy đúng số này. Ngày kia và ngày thứ ba dùng chung số BTP sẵn. ' + chuXa(d.ma_hang) + '</div></div>'
					+ '<div class="kb-khoi kb-k-tu"><div class="kb-kt">Tủ bán thành phẩm <em>Bếp đếm</em></div>'
					+ '<div class="kb-so kb-l4">'
					+ (oGon(d) && XEM === "so_btp" ? "" : oBTP(d.ma_hang, "so_btp", "BTP sẵn"))
					+ oBTP(d.ma_hang, "so_decor", "Đủ decor")
					+ oDatXa(d.ma_hang)
					+ oRefill(d.ma_hang)
					+ "</div></div>"
					+ "</div></div>";
			});
		});
		g.innerHTML = h;
		if (chiXem()) {
			var oSua = g.querySelectorAll(".kb-o.sua");
			for (var iS = 0; iS < oSua.length; iS++) { oSua[iS].classList.remove("sua"); oSua[iS].removeAttribute("data-refill"); }
		}
		ganInput();
		ganXoa(g);
		ganWeb(g);
	}

	/* v1200: kết quả đếm tủ, chỉ hiện khi món đã đếm. Bấm vào mở đúng món trong tấm Đếm bánh. */
	function dongDem(d) {
		var k = d.dem;
		if (!k) return "";
		return '<button type="button" class="kb-dem-kq' + (k.lech ? " lech" : "") + '" data-dem="' + chuSach(d.ma_hang) + '">Đếm lúc ' + chuSach(k.luc) + ": "
			+ (k.lech ? "máy " + k.may + ", đếm " + k.dem + ", " + (k.lech > 0 ? "dư " : "thiếu ") + Math.abs(k.lech) : "khớp, " + k.dem + " cái") + "</button>";
	}

	/* Dau x go mot dong go nham. Chi hien khi ca dong chua co so nao, nen
	   khong the lo tay lam mat so cua bep hay cua sales. Han bao 03/08/2026:
	   so co hai dong rac la BAWC00025 va mot dong ten dung "BAWC". */
	function trongTron(d) {
		/* Máy chủ quyết dòng có xoá được không (kiem_banh.co_dau_vet): đã đếm
		   tay ô nào, kể cả đếm ra 0, hay máy đã chuyển số vào thì không xoá.
		   Màn hình không tự suy từ số nữa (Codex P1 vòng 4, PR #224). Bản ghi
		   cũ chưa có khoá xoa_duoc thì vẫn xét số như trước. */
		if (d.xoa_duoc !== undefined) return !!d.xoa_duoc;
		return !(d.ton_cu || d.ton_d2 || d.ton_d1 || d.sx || d.huy || d.da_dat || d.phat_sinh || d.cho_chot || d.don_khac);
	}

	function nutXoa(d) {
		if (chiXem() || !trongTron(d)) return "";
		/* #793 P2: vùng chạm 44 x 44 (v827 đo 31 x 22), nhãn đủ dấu nói rõ thao tác. */
		var nhan = "Xoá dòng " + d.ma_hang + " gõ nhầm";
		return '<button type="button" data-xoa="' + d.ma_hang + '" title="' + kbEsc(nhan) + '" aria-label="' + kbEsc(nhan) + '"'
			+ ' class="kb-xoa"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg></button>';
	}

	/* Cong tac tam ngung ban mot ma tren web dat banh.

	   Anh Viet 27/08/2026: *"co vai truong hop bat kha khang, con ton nhung
	   phai tat, khong ban duoc hom do"*.

	   Nut noi ro NGAY BAN LAI chu khong chi noi "dang tat". Ban truoc luu mot
	   o co / khong thi tat xong tat mai: hom sau bep lam duoc, so ton len, ma
	   web van khong hien, va khong ai nho ra la hom kia co nguoi bam tat.
	   Ban nay tat den het ngay dang xem, sang hom sau tu ban lai. */
	function nutWeb(d) {
		var tat = !!d.tat_web;
		var den = d.tat_web_den || "";
		var nhan = tat ? "Tắt bán web" : "Đang bán web";
		if (chiXem()) return '<span class="kb-web' + (tat ? " tat" : "") + '" data-webxem="1">' + (tat ? "&#9679; " : "&#9675; ") + nhan + "</span>";
		var tip = tat
			? ("Không hiện trên web đặt bánh đến hết " + (den ? fmtVN(den) : "hôm nay")
				+ ". Bấm để cho bán lại ngay.")
			: "Đang hiện trên web đặt bánh theo số bán được. Bấm để tạm ngừng bán hết ngày "
				+ fmtVN(NGAY_CHON) + ".";
		return '<button type="button" class="kb-web' + (tat ? " tat" : "") + '"'
			+ ' data-web="' + d.ma_hang + '" data-tat="' + (tat ? 1 : 0) + '"'
			+ ' title="' + tip.replace(/"/g, "&quot;") + '">'
			+ (tat ? "&#9679; " : "&#9675; ") + nhan + "</button>";
	}

	function ganWeb(g) {
		if (g.__daGanWeb) return;
		g.__daGanWeb = 1;
		g.addEventListener("click", function (e) {
			var n = e.target && e.target.closest ? e.target.closest("[data-web]") : null;
			if (!n) return;
			e.preventDefault();
			e.stopPropagation();
			if (chiXem()) { bao(CAU_CHI_XEM, true); return; }
			var ma = n.getAttribute("data-web");
			var dangTat = n.getAttribute("data-tat") === "1";
			/* Tat la mot quyet dinh co hau qua tien bac: khach dang xem web se
			   khong dat duoc ma do nua. Hoi mot cau, va noi ro bao gio ban lai. */
			if (!dangTat && !window.confirm(
				"Tạm ngừng bán " + ma + " trên web đến hết ngày " + fmtVN(NGAY_CHON)
				+ "?\n\nKho vẫn giữ nguyên số tồn, chỉ web không hiện mã này. "
				+ "Sang ngày hôm sau tự bán lại.")) return;
			n.disabled = true;
			API("tat_ban_web_dat", { ma_hang: ma, tat: dangTat ? 0 : 1, den_ngay: NGAY_CHON })
				.then(function (r) {
					VE_TRUOC = null;
					taiLai();
					bao(r && r.tat
						? ("Đã tạm ngừng bán " + ma + " trên web đến hết " + fmtVN(r.den_ngay))
						: ("Đã cho bán lại " + ma + " trên web"));
				})
				.catch(function (e2) { n.disabled = false; bao(loiNguoiDoc(e2.message), true); });
		});
	}

	function ganXoa(g) {
		if (g.__daGanXoa) return;
		g.__daGanXoa = 1;
		g.addEventListener("click", function (e) {
			var n = e.target && e.target.closest ? e.target.closest("[data-xoa]") : null;
			if (!n) return;
			e.preventDefault();
			e.stopPropagation();
			if (chiXem()) { bao(CAU_CHI_XEM, true); return; }
			var ma = n.getAttribute("data-xoa");
			if (!window.confirm("Xoá mã " + ma + " khỏi bảng ngày " + fmtVN(NGAY_CHON) + "?")) return;
			API("xoa_dong", { ngay: NGAY_CHON, ma_hang: ma })
				.then(function () { taiLai(); bao("Đã xoá " + ma); })
				.catch(function (e2) { bao(e2.message, true); });
		});
	}

	function o(d, truong, nhan, gt, sua, lop, phu) {
		var id = d.ma_hang + "|" + truong;
		var them = lop ? " " + lop : "";
		if (DANG_SUA === id) {
			return '<div class="kb-o dang' + them + '"><label>' + nhan + '</label>'
				+ '<input id="kb-inp" data-cua="' + id + '" type="number" min="0" inputmode="numeric" value="' + (gt || 0) + '">' + nutOK() + '</div>';
		}
		return '<div class="kb-o' + (sua ? " sua" : "") + them + (lop && gt ? " co" : "") + '" data-id="' + id + '">'
			+ "<label>" + nhan + "</label><b>" + (gt || 0) + "</b>" + (phu || "") + "</div>";
	}

	/* Dòng phụ dưới ô tồn: NGUỒN của số đang bày (issue #216, v444).
	   "Tự chuyển" là máy ghi lúc chốt hôm trước; "Đã kiểm đếm" là người gõ,
	   kèm số máy và chênh lệch để đối chiếu; "Cần xác nhận" là số có từ
	   trước khi có ô nguồn, máy không đè. Trống là chưa ai ghi gì. */
	function gioDem(luc) {
		/* "2026-09-07 06:10:00.123" -> "07/09 06:10". Bày THẲNG trong chữ, không
		   giấu trong title: điện thoại không có hover (Codex P2 vòng 4). */
		var t = String(luc || "");
		if (t.length < 16) return "";
		return t.slice(8, 10) + "/" + t.slice(5, 7) + " " + t.slice(11, 16);
	}
	function nguonO(d, truong) {
		var n = d.nguon && d.nguon[truong];
		if (!n || !n.trang_thai) return "";
		var so = d[truong] || 0, may = n.may_chuyen || 0;
		var lop = "kb-nguon", chu = n.trang_thai;
		if (n.trang_thai === "Cần xác nhận") { lop += " xn"; chu += " · máy " + may; }
		else if (n.trang_thai === "Đã kiểm đếm" && may !== so) {
			var lech = so - may;
			lop += " lech"; chu += " · máy " + may + " (" + (lech > 0 ? "+" : "") + lech + ")";
		}
		if (n.ai) chu += " · " + chuSach(String(n.ai).split("@")[0]);
		var gio = gioDem(n.luc);
		if (gio) chu += " " + gio;
		return '<div class="' + lop + '">' + chuSach(chu) + "</div>";
	}

	function chuSach(t) {
		return String(t || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
	}
	function oKhach(nhan, ds) {
		return '<div class="kb-o khach"><label>' + nhan + '</label><div>' + (chuSach(ds) || "&nbsp;") + '</div></div>';
	}
	function oCho(gt) {
		return '<div class="kb-o cho' + (gt ? " co" : "") + '"><label>Chờ chốt</label><b>' + (gt || 0) + '</b></div>';
	}
	/* Banh ban qua Grab, Shopee, khach si, quay - khong di qua Pancake nen
	   khong co don Pancake de dem. May dem thang tu hoa don ban ra trong
	   ngay (08/08/2026, y Loan Anh - truoc day phai tao mot don Pancake gia
	   de tru so, thanh ra mot khach hai bill). */
	function oKhac(gt) {
		return '<div class="kb-o khac' + (gt ? ' co' : '') + '"><label>Kênh khác</label><b>' + (gt || 0) + '</b></div>';
	}


	/* v723: chip trạng thái trên từng thẻ (xanh còn bán, xám hết, đỏ nhận lố, vàng khách chờ,
	   xám tắt web), màu luôn kèm chữ, mỗi chip tối đa khoảng 16 ký tự. */
	function chipDong(d) {
		var b = d.co_the_ban, x = "";
		if (d.an_con) x += '<span class="kb-tt vang">Chưa đếm</span>';
		else if (b > 0) x += '<span class="kb-tt xanh">Còn bán ' + b + "</span>";
		else if (b < 0) x += '<span class="kb-tt do">Nhận lố ' + (-b) + "</span>";
		else x += '<span class="kb-tt xam">Hết</span>';
		if (d.cho_chot > 0) x += '<span class="kb-tt vang">Khách chờ ' + d.cho_chot + "</span>";
		if (d.huy > 0) x += '<span class="kb-tt do">Huỷ ' + d.huy + "</span>";
		if (d.tat_web) x += '<span class="kb-tt xam">Tắt web</span>';
		return '<div class="kb-tts">' + x + "</div>";
	}

	/* v723: phép tính Bán được ghi ngay dưới số. Chỉ ghi số khi cộng trừ đúng bằng số máy chủ
	   trả (máy chủ còn trừ giữ chỗ, bán sau chốt); lệch thì ghi cách tính bằng chữ, không bịa số. */
	function phepTinh(d) {
		if (d.an_con) return "Đếm món này xong thì hiện số Còn.";
		var n = function (k) { return Number(d[k]) || 0; };
		var ton = n("ton_d1") + n("ton_d2") + n("ton_cu");
		var tru = [["Huỷ", n("huy")], ["Đã đặt", n("da_dat")], ["Phát sinh", n("phat_sinh")], ["Chờ chốt", n("cho_chot")],
			["Kênh khác", n("don_khac")], ["Giữ chỗ", n("giu_cho")], ["Bán sau chốt", n("ban_sau_chot")]];
		var tong = ton + n("sx") - tru.reduce(function (a, t) { return a + t[1]; }, 0);
		if (tong !== Number(d.co_the_ban)) return "Tồn cộng Bếp làm, trừ Huỷ và các đơn đang giữ";
		var co = tru.filter(function (t) { return t[1]; });
		return "Tồn " + ton + " + Bếp làm " + n("sx") + (co.length ? ", trừ " + co.map(function (t) { return t[0] + " " + t[1]; }).join(", ") : "");
	}

	/* v723: tên khách chỉ hiện khi có, mỗi nhóm một dòng gọn (đếm số, vài tên đầu), không chiếm ô trống. */
	function dsKhach(d) {
		var nhom = [["Khách phát sinh", d.ten_khach_ps], ["Khách chờ chốt", d.ten_khach_cho], ["Đơn kênh khác", d.ten_khach_khac]];
		return nhom.filter(function (x) { return String(x[1] || "").trim(); }).map(function (x) {
			return '<div class="kb-o khach kb-dongkh"><label>' + x[0] + "</label><div>" + chuSach(x[1]) + "</div></div>";
		}).join("");
	}

	function nutOK() {
		/* Dien thoai can mot nut chot so ro rang - khong the trong cho blur. */
		return '<button type="button" id="kb-ok" class="kb-ok" aria-label="Lưu số"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></button>';
	}

	function ganInput() {
		/* Tren dien thoai su kien blur hay khong ban ra: nguoi dung go xong roi de
		   nguyen do, hoac luoi bi ve lai lam mat o input truoc khi blur kip chay.
		   So vua go bi mat, man hinh ve lai so cu nen bep thay nhu la "nhap so nao
		   cung nhay ve 0". Nen chot so theo 5 duong: nut OK, phim Enter, su kien
		   change, go xong 3 giay tu luu, va blur. */
		var inp = document.getElementById("kb-inp");
		if (!inp || inp.__daGan) return;
		inp.__daGan = 1;
		var hen = null;
		var hoan = function () { if (hen) { clearTimeout(hen); hen = null; } };
		inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); hoan(); luuO(); } });
		inp.addEventListener("input", function () { hoan(); hen = setTimeout(function () { hen = null; luuO(); }, 3000); });
		inp.addEventListener("change", function () { hoan(); luuO(); });
		inp.addEventListener("blur", function () { hoan(); luuO(); });
	}

	/* Số huỷ hợp lệ: ô trống là 0, còn lại phải là SỐ NGUYÊN KHÔNG ÂM viết
	   thẳng. Trả về số, hoặc null khi không hợp lệ. Cùng một chính sách với
	   máy chủ (kiem_banh.doc_so_o và KiemBanhNgay._doc_so_huy), kiểm trên
	   CHUỖI GỐC người gõ chứ không parseInt trước: parseInt("1.9") là 1,
	   parseInt("-0.5") là -0, tức là màn hình tự bịa ra một con số rồi gửi
	   đi mà người gõ không hề biết (Codex trên PR #218, vòng 4). */
	function docSoHuy(inp) {
		var chuoi = String(inp.value == null ? "" : inp.value);
		/* Ô kiểu number: trình duyệt trả value rỗng khi chữ gõ vào không phải
		   số, nhưng validity.badInput cho biết là có chữ rác chứ không phải
		   ô trống. Không có validity (DOM giả) thì tin chuỗi. */
		if (inp.validity && inp.validity.badInput) return null;
		if (!chuoi.trim()) return 0;
		if (!/^\s*\d+\s*$/.test(chuoi)) return null;
		return parseInt(chuoi, 10);
	}

	function luuO() {
		var inp = document.getElementById("kb-inp");
		/* Ô cũ mất con trỏ muộn thì không được ghi số của nó vào ô vừa mở. */
		if (!inp || DANG_SUA === null || inp.getAttribute("data-cua") !== DANG_SUA) return;
		var phan = DANG_SUA.split("|"), ma = phan[0], truong = phan[1];
		var gt;
		if (truong === "huy") {
			gt = docSoHuy(inp);
			if (gt === null) {
				/* KHÔNG gửi, KHÔNG đóng ô, KHÔNG đổi số trên bảng: giữ nguyên
				   chuỗi người vừa gõ trong ô để họ sửa, và nói rõ mã nào sai.
				   Cột khác vẫn đọc theo cách cũ, không tự đổi chính sách. */
				bao("Số huỷ của mã " + ma + " phải là số nguyên không âm (0, 1, 2...). "
					+ "Anh chị sửa lại số trong ô rồi bấm \u2713.", true);
				return;
			}
		} else {
			gt = parseInt(inp.value || "0", 10);
		}
		DANG_SUA = null;
		if (truong === "so_btp" || truong === "so_decor") { luuBTP(ma, gt, truong); return; }
		API("luu_o", { ngay: NGAY_CHON, ma_hang: ma, truong: truong, gia_tri: gt })
			.then(function (m) { return Promise.resolve(taiLai()).then(function () { if (m && m.dem_lai) bao("Mã " + ma + " có thêm bánh sau lúc đếm. Số đếm cũ đã bỏ, bấm Đếm bánh để đếm lại món này."); }); })
			.catch(function (e) { bao(loiNguoiDoc(e.message), true); taiLai(); });
	}

	function ganSuKien() {
		/* Safari iPhone chạm ô khác, chip ngày, bộ lọc mà ô đang gõ chưa mất con trỏ: lưu ô đó trước đã. */
		document.addEventListener("click", function (ev) { var i = document.getElementById("kb-inp"); if (i && ev.target !== i && ev.target.id !== "kb-ok") luuO(); }, true);
		document.getElementById("kb-chips").addEventListener("click", function (ev) {
			var c = ev.target.closest("[data-ngay]"); if (!c) return;
			chonNgay(c.getAttribute("data-ngay"));
		});
		document.getElementById("kb-chips").addEventListener("change", function (ev) {
			if (ev.target.id === "kb-ngay-khac" && ev.target.value) chonNgay(ev.target.value);
		});
		document.getElementById("kb-luoi").addEventListener("click", function (ev) {
			var nDem = ev.target.closest("[data-dem]");
			if (nDem) { window.DEM_BANH.mo("SALES", NGAY_CHON, nDem.getAttribute("data-dem"), function () { VE_TRUOC = null; taiLai(); }); return; }
			if (ev.target.closest("#kb-ok")) { luuO(); return; }
			var moEl = ev.target.closest("[data-mo]");
			if (moEl) { var maMo = moEl.getAttribute("data-mo"); MO = MO === maMo ? "" : maMo; ve(); return; }
			if (ev.target.closest("[data-boloc]")) {
				LOC = { tim: "", nhom: "", tt: "" };
				var oT = document.getElementById("kb-loc-tim");
				if (oT) oT.value = "";
				ve();
				return;
			}
			var lsEl = ev.target.closest("[data-lsbtp]");
			if (lsEl) { moLichSuBTP(lsEl.getAttribute("data-lsbtp")); return; }
			var rfEl = ev.target.closest("[data-refill]");
			var oEl = ev.target.closest(".kb-o.sua");
			if (chiXem()) { if (rfEl || oEl) bao(CAU_CHI_XEM, true); return; }
			if (ev.target.closest(".kb-o.khoa-sx")) { bao(CAU_KHOA_SX, true); return; }
			if (rfEl) { moRefill(rfEl.getAttribute("data-refill")); return; }
			if (!oEl) return;
			if (DL && DL.tinh_trang === "Da chot") { bao("Ngày này đã chốt sổ, không sửa nữa", true); return; }
			DANG_SUA = oEl.getAttribute("data-id");
			ve();
			var inp = document.getElementById("kb-inp");
			if (inp) { inp.focus(); inp.select(); ganInput(); }
		});
		var gXem = document.getElementById("kb-xem");
		if (gXem) gXem.addEventListener("click", function (ev) { var n = ev.target.closest("[data-xem]"); if (n) doiXem(n.getAttribute("data-xem")); });
		document.getElementById("kb-dongbo").onclick = function () {
			bao("Đang cập nhật đơn...");
			/* Bam tay thi BO ky nghi: nguoi dung dang dung truoc man hinh va
			   co chu dinh, khac han vong tu dong chay ngam. */
			NGHI_DEN = 0;
			API("dong_bo", { ngay: NGAY_CHON })
				.then(function (m) { nhan(m); if (!m || !m.loi) bao("Đã đồng bộ xong"); })
				.catch(function (e) { baoDai(loiNguoiDoc(e.message)); });
		};
		document.getElementById("kb-them").onclick = kbChonMon;
		var nTai = document.getElementById("kb-tai");
		if (nTai) nTai.addEventListener("click", function () { if (document.getElementById("kb-goc").style.display !== "none") { VE_TRUOC = null; bao("Đã tải lại số"); taiLai(); } });
		var nTuVan = document.getElementById("kb-tuvan");
		if (nTuVan) nTuVan.onclick = kbTuVan;
		var nutDem = document.getElementById("kb-dem");
		if (nutDem) nutDem.onclick = function () {
			/* Kéo đơn mới nhất trong lúc người đếm ra tủ: đơn vừa giao mà bảng chưa biết thì món đó báo lệch oan. */
			if (!daQua(NGAY_CHON)) API("dong_bo", { ngay: NGAY_CHON }).then(nhan).catch(function () {});
			window.DEM_BANH.mo("SALES", NGAY_CHON, "", function () { VE_TRUOC = null; taiLai(); });
		};
		var nutGiay = document.getElementById("kb-giay");
		if (nutGiay) nutGiay.onclick = function () { window.GIAY_BEP.mo(NGAY_CHON, function () { VE_TRUOC = null; taiLai(); taiBTP(); }); };
		document.getElementById("kb-chot").onclick = function () {
			var ngay = NGAY_CHON;
			window.DEM_BANH.hoiChot("SALES", ngay, "Chốt sổ hôm nay? Số còn lại sẽ chuyển thành tồn đầu ngày mai và bảng hôm nay bị khoá.", function () {
				bao("Đang chốt ngày...");
				API("chot_ngay", { ngay: ngay }).then(function () { taiLai(); bao("Đã chốt. Tồn đã chuyển sang ngày mai."); })
					.catch(function (e) { bao(loiNguoiDoc(e.message), true); });
			});
		};
	}

	/* ---- Bang chon mon va bang tu van (anh Viet 03/08/2026) ----
	   Nut "Them ma" truoc day bat go tay vao window.prompt: sales tren dien
	   thoai go nham ma hoai, ma go nham thi server chan nhung van mat cong.
	   Gio mo bang tim co ten, ma va anh - giong bang chon mon luc chot doanh
	   thu ben /bep. Nut "Banh con ban" tra loi cau hoi sales hoi nhieu nhat:
	   gio nay con con gi de tu van cho khach. */

	function kbEsc(s) {
		return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
			.replace(/>/g, "&gt;").replace(/"/g, "&quot;");
	}

	function kbAnh(url, chu) {
		return url ? '<img src="' + kbEsc(url) + '" loading="lazy" alt="">' : "<i></i>";
	}

	/* Hộp nổi dùng chung (Thêm bánh, Bánh còn bán). #793 P2: nút Đóng là nút thật, có chữ,
	   44 x 44; Escape đóng; đóng xong trả tiêu điểm về chỗ đã mở hộp; hộp khai role dialog. */
	var kbSoHop = 0;
	function kbLop(tieuDe) {
		var truoc = document.activeElement;
		var idTd = "kb-hop-td-" + (++kbSoHop);
		var ov = document.createElement("div");
		ov.className = "vkb-lop";
		var box = document.createElement("div");
		box.setAttribute("role", "dialog");
		box.setAttribute("aria-modal", "true");
		box.setAttribute("aria-labelledby", idTd);
		box.className = "vkb-hop";
		box.innerHTML = '<div class="vkb-dau"><b id="' + idTd + '">' + kbEsc(tieuDe) + '</b><button type="button" data-dong="1" aria-label="Đóng hộp ' + kbEsc(tieuDe) + '"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg></button></div>';
		ov.appendChild(box);
		function phim(e) {
			if (e.key === "Escape" || e.key === "Esc") { e.preventDefault(); ov.dongLai(); }
		}
		ov.dongLai = function () {
			document.removeEventListener("keydown", phim, true);
			if (!ov.parentNode) return;
			ov.parentNode.removeChild(ov);
			if (truoc && truoc.focus && document.body.contains(truoc)) { try { truoc.focus(); } catch (e) {} }
		};
		ov.onclick = function (e) {
			var t = e.target;
			if (t === ov || (t.closest && t.closest("[data-dong]"))) ov.dongLai();
		};
		document.addEventListener("keydown", phim, true);
		document.body.appendChild(ov);
		ov.hop = box;
		var nutDong = box.querySelector("[data-dong]");
		if (nutDong && nutDong.focus) nutDong.focus();
		return ov;
	}

	function kbChonMon() {
		if (DL && DL.tinh_trang === "Da chot") {
			bao("Ngày này đã chốt sổ, không thêm mã nữa", true);
			return;
		}
		var ov = kbLop("Thêm bánh cho ngày " + fmtVN(NGAY_CHON));
		var oTim = document.createElement("div");
		oTim.className = "vkb-tim";
		oTim.innerHTML = '<input id="kb-ptim" placeholder="Gõ tên hoặc mã bánh" aria-label="Tìm bánh" autocomplete="off">';
		var ds = document.createElement("div");
		ds.className = "vkb-ds";
		ov.hop.appendChild(oTim);
		ov.hop.appendChild(ds);

		var tmr = null, phienChay = 0;
		function nhanTrong(t) {
			ds.innerHTML = '<div class="vkb-rong">' + kbEsc(t) + '</div>';
		}
		function veDs(rs) {
			if (!rs.length) { nhanTrong("Không thấy mã nào khớp"); return; }
			ds.innerHTML = rs.map(function (r) {
				return '<div class="vkb-dong' + (r.da_co ? " mo" : "") + '" data-ma="' + kbEsc(r.ma) + '" data-co="' + (r.da_co ? 1 : 0) + '">' + kbAnh(r.anh)
					+ '<div><div class="t">' + kbEsc(r.ten || r.ma) + '</div><div class="p">' + kbEsc(r.ma) + (r.da_co ? " · đã có trong bảng" : "") + "</div></div></div>";
			}).join("");
		}
		function chay(q) {
			phienChay++;
			var phien = phienChay;
			nhanTrong("Đang tìm...");
			API("tim_mon", { tu_khoa: q, ngay: NGAY_CHON })
				.then(function (rs) { if (phien === phienChay) veDs(rs || []); })
				.catch(function (e) { if (phien === phienChay) nhanTrong(e.message || "Lỗi tìm mã"); });
		}
		ds.onclick = function (ev) {
			var n = ev.target.closest("[data-ma]");
			if (!n) return;
			if (n.getAttribute("data-co") === "1") { bao("Mã này đã có trong bảng rồi", true); return; }
			var ma = n.getAttribute("data-ma");
			ov.dongLai();
			bao("Đang thêm " + ma + "...");
			API("them_dong", { ngay: NGAY_CHON, ma_hang: ma })
				.then(function () { taiLai(); bao("Đã thêm " + ma); })
				.catch(function (e) { bao(loiNguoiDoc(e.message), true); });
		};
		var inp = oTim.firstChild;
		inp.oninput = function () {
			clearTimeout(tmr);
			var v = inp.value.trim();
			tmr = setTimeout(function () { chay(v); }, 280);
		};
		chay("");
		setTimeout(function () { inp.focus(); }, 60);
	}

	function kbTuVan() {
		if (!DL || !DL.dong || !DL.dong.length) { bao("Chưa có dữ liệu ngày này", true); return; }
		var conBan = [], maiGiao = [], het = [], chuaDem = [];
		DL.dong.forEach(function (d) {
			var b = BTP[d.ma_hang] || {};
			var o = {
				ma: d.ma_hang, ten: d.ten_banh || d.ma_hang, anh: d.hinh || "",
				ban: d.co_the_ban || 0,
				cho: d.cho_chot || 0,
				/* v677: số web nhận ngày mai (ô Web nhận đầu tiên), BTP sẵn còn nhận. */
				mai: Math.max(0, ((b.web || [])[0] || [])[1] || 0),
				btp: b.con_nhan || 0
			};
			if (d.an_con) chuaDem.push(o);
			else if (o.ban > 0) conBan.push(o);
			else if (o.mai > 0) maiGiao.push(o);
			else het.push(o);
		});
		function sapXep(a) { a.sort(function (x, y) { return (y.ban - x.ban) || (y.mai - x.mai); }); }
		/* Sales de nghi 06/08/2026: gom cac size cua cung mot loai banh lai voi nhau.
		   Truoc day xep thuan theo so con ban nen 12cm va 16cm cua cung mot banh nam
		   cach xa nhau, sales phai do mat tim va de bo sot size. */
		function kbTachTen(t) {
			t = String(t || "");
			var m = t.match(/^(.*?)[,\s]*\bsize\b\s*(.*)$/i);
			if (!m) return { goc: t.trim(), size: "" };
			return { goc: (m[1] || "").replace(/[,\s]+$/, "").trim(), size: (m[2] || "").trim() };
		}
		function kbCoSize(s2) { var m = String(s2 || "").match(/\d+/); return m ? parseInt(m[0], 10) : 999; }
		function kbGomNhom(ds, kieu) {
			var nhom = [], viTri = {};
			ds.forEach(function (o) {
				var t = kbTachTen(o.ten);
				if (!(t.goc in viTri)) { viTri[t.goc] = nhom.length; nhom.push({ goc: t.goc, ds: [], ban: 0, mai: 0 }); }
				var n = nhom[viTri[t.goc]];
				n.ds.push({ o: o, size: t.size });
				n.ban += o.ban || 0; n.mai += o.mai || 0;
			});
			nhom.sort(function (x, y) {
				return (y.ban - x.ban) || (y.mai - x.mai) || x.goc.localeCompare(y.goc, "vi");
			});
			return nhom.map(function (n) {
				n.ds.sort(function (x, y) { return kbCoSize(x.size) - kbCoSize(y.size); });
				var dau = '<div class="vkb-goc">' + kbEsc(n.goc) + (n.ds.length > 1 ? " <span>" + n.ds.length + " cỡ</span>" : "") + "</div>";
				return dau + n.ds.map(function (x) {
					var ban = {};
					for (var k in x.o) ban[k] = x.o[k];
					if (x.size) ban.ten = "Size " + x.size;
					return dongMon(ban, kieu);
				}).join("");
			}).join("");
		}
		sapXep(conBan); sapXep(maiGiao); sapXep(het); sapXep(chuaDem);

		var ov = kbLop("Bánh còn bán ngày " + fmtVN(NGAY_CHON));
		var than = document.createElement("div");
		than.className = "vkb-ds";
		ov.hop.appendChild(than);

		function dongMon(o, kieu) {
			var phu = "";
			if (kieu === "ban") {
				phu = "Bán được <b>" + o.ban + "</b>"
					+ (o.cho ? " · " + o.cho + " đang giữ chỗ" : "")
					+ (o.mai ? ' · mai giao thêm ' + o.mai : "");
			} else if (kieu === "dem") {
				phu = "Đếm xong thì hiện số Còn" + (o.cho ? " · " + o.cho + " đang giữ chỗ" : "") + (o.mai ? " · nhận giao mai " + o.mai : "");
			} else if (kieu === "mai") {
				phu = "Hôm nay hết · <b>nhận giao mai " + o.mai + "</b>";
			} else {
				phu = "Hết hàng" + (o.cho ? " · " + o.cho + " đang giữ chỗ" : "");
			}
			return '<div class="vkb-dong' + (kieu === "het" ? " mo" : "") + '">' + kbAnh(o.anh)
				+ '<div><div class="t">' + kbEsc(o.ten) + '</div><div class="p">' + phu + '</div><div class="p">' + kbEsc(o.ma) + "</div></div>"
				+ (kieu === "ban" ? '<div class="so">' + o.ban + "</div>" : "") + "</div>";
		}
		function nhomHtml(ten, ds, kieu) {
			if (!ds.length) return "";
			return '<div class="vkb-muc">' + kbEsc(ten) + " (" + ds.length + ")</div>"
				+ kbGomNhom(ds, kieu);
		}
		var tong = 0;
		conBan.forEach(function (o) { tong += o.ban; });
		than.innerHTML = '<div class="vkb-loi">Còn <b>' + tong + "</b> cái của <b>" + conBan.length + "</b> mã bán được hôm nay. Số này đã trừ đơn đã chốt và đơn đang giữ chỗ." + (chuaDem.length ? " Chưa tính <b>" + chuaDem.length + "</b> món chưa đếm tối nay." : "") + "<br>"
			+ 'Đúng danh sách này đang hiện cho khách ở <a href="https://thevagabondpatisserie.com" target="_blank" rel="noopener">thevagabondpatisserie.com</a>. Bấm "Thêm mã" là bánh lên web ngay.</div>'
			+ nhomHtml("Còn bán hôm nay", conBan, "ban")
			+ nhomHtml("Chưa đếm tối nay", chuaDem, "dem")
			+ nhomHtml("Hôm nay hết, nhận giao ngày mai", maiGiao, "mai")
			+ nhomHtml("Hết hàng", het, "het");
	}

	function oBTP(ma, truong, nhan) {
		truong = truong || "so_btp"; nhan = nhan || "BTP sẵn";
		var b = BTP[ma] || {};
		var gt = b[truong] || 0;
		var id = ma + "|" + truong;
		if (DANG_SUA === id) {
			return '<div class="kb-o dang"><label>' + nhan + '</label><input id="kb-inp" data-cua="' + id + '" type="number" min="0" inputmode="numeric" value="' + gt + '">' + nutOK() + '</div>';
		}
		if (!BTP_SUA) {
			return '<div class="kb-o"><label>' + nhan + '</label><b>' + gt + "</b>" + doiBTP(ma, truong) + "</div>";
		}
		return '<div class="kb-o sua" data-id="' + id + '"><label>' + nhan + '</label><b>' + gt + "</b>" + doiBTP(ma, truong) + "</div>";
	}

	/* v653 Nhật ký BTP (sự cố Tira 18cm 12/11/2026): dòng "ai đổi, lúc nào"
	   luôn hiện dưới BTP sẵn và Đủ decor. Chữ do máy chủ dựng sẵn (btp.nhan_doi),
	   màn không tự ghép. Bấm vào thì mở 10 lần đổi gần nhất của mã. */
	function doiBTP(ma, truong) {
		var x = ((BTP[ma] || {}).doi || {})[truong];
		if (!x || !x.chu) return "";
		return '<div class="kb-nguon kb-doi" role="button" data-lsbtp="' + chuSach(ma) + '">' + chuSach(x.chu) + "</div>";
	}

	function moLichSuBTP(ma) {
		var ten = (BTP[ma] || {}).ten_banh || ma;
		var lop = document.createElement("div");
		lop.id = "kb-ls-lop";
		lop.innerHTML = '<div class="kb-ls-tam"><h3>Lịch sử BTP · ' + chuSach(ten) + '</h3>'
			+ '<div class="kb-ls-giai">10 lần đổi BTP sẵn, Đủ decor, Refill gần nhất của bánh này. Máy ghi từ bản v653.</div>'
			+ '<div id="kb-ls-ds" class="kb-ls-giai">Đang tải...</div>'
			+ '<div class="kb-rf-nut"><button type="button" id="kb-ls-dong">Đóng</button></div></div>';
		document.body.appendChild(lop);
		lop.addEventListener("click", function (ev) {
			if (ev.target.id === "kb-ls-lop" || ev.target.id === "kb-ls-dong") lop.remove();
		});
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp.lich_su_btp", { method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify({ ma_hang: ma, so: 10 }) })
			.then(function (r) { if (!r.ok) { return r.text().then(function (t) { throw new Error(loiMayChu(t)); }); } return r.json(); })
			.then(function (j) {
				var ds = (j.message && j.message.dong) || [];
				var el = document.getElementById("kb-ls-ds"); if (!el) return;
				el.innerHTML = ds.length ? ds.map(function (x) {
					return '<div class="kb-ls-dong"><b>' + chuSach(x.o) + ": " + chuSach(x.truoc === "" ? "trống" : x.truoc) + " → " + chuSach(x.sau === "" ? "trống" : x.sau)
						+ '</b><span>' + chuSach(x.chu) + "</span></div>";
				}).join("") : "Chưa có lần đổi nào được ghi. Nhật ký bắt đầu từ bản v653.";
			})
			.catch(function (e) { var el = document.getElementById("kb-ls-ds"); if (el) el.textContent = loiNguoiDoc(e.message); });
	}

	/* v677 (Loan Anh báo 20/11/2026: số bánh đặt trước không khớp cột nào trên bảng;
	   anh Việt chọn hướng A): ba ô ĐÚNG số web nhận cho ngày mai, ngày kia, ngày thứ
	   ba, máy chủ tính bằng chính phép của trang đặt bánh (btp.bang_btp, trường web).
	   Dòng nhỏ ghi số lấy từ đâu: phiếu ngày mai, BTP sẵn (chung cho ngày kia và
	   ngày thứ ba), hay đợt refill. Số âm là đã nhận quá, web hiện hết. */
	/* v723 (Sales báo 06/12/2026, giám đốc chốt): web không bán theo đợt Refill nữa, máy chủ chỉ trả
	   hai nguồn. */
	var NGUON_WEB = { phieu: "theo phiếu ngày mai", btp: "theo BTP sẵn" };
	function oWeb(ma) {
		var ds = (BTP[ma] && BTP[ma].web) || [];
		if (!ds.length) return '<div class="kb-o kb-nh2 kb-wn dau kb-rong3"><label>Web nhận</label><b>-</b><div class="kb-nguon">chưa có trên bảng BTP</div></div>';
		return ds.map(function (p, i) {
			var lop = "kb-o kb-nh2 kb-wn" + (i ? "" : " dau");
			var nhan = "Web nhận " + p[0].slice(8, 10) + "/" + p[0].slice(5, 7), n = p[1];
			if (n === null || n === undefined) {
				return '<div class="' + lop + '"><label>' + nhan + '</label><b>?</b><div class="kb-nguon xn">'
					+ (p[2] === "phieu" ? "chưa có phiếu ngày mai" : "chưa biết số") + "</div></div>";
			}
			return '<div class="' + lop + " " + (n > 0 ? "duong" : (n < 0 ? "am" : "")) + '"><label>' + nhan + "</label><b>" + n
				+ '</b><div class="kb-nguon">' + (NGUON_WEB[p[2]] || "") + "</div></div>";
		}).join("");
	}

	/* ---------- v1096 (anh Việt chọn 27/12/2026): web nhận xa hơn ba ngày, có trần mỗi ngày ----------
	   Ngày cuối và số bánh lưu ở máy chủ (dat_xa_web), sửa ngay ở đây. Tấm sửa là phần con của màn
	   Kiểm bánh, dùng lại khung tấm Refill. */
	var WEB_XA = null, SUA_XA = false;
	var MENU_LINK = (/[?&]menu=(\d{4}-\d{2}(?:-\d{2})?)(?:&|$)/.exec((window.location && window.location.search) || "") || [])[1] || "";
	function ngayDu(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4); }
	function chuXa(ma) {
		if (!WEB_XA || !WEB_XA.mo) return "Web không nhận xa hơn.";
		if ((WEB_XA.ma || []).indexOf(ma) < 0) return "Bánh này web không nhận xa hơn (không có trong menu đặt trước, cả các cỡ đều hết BTP sẵn, hoặc là bánh theo mùa).";
		/* v1100: mỗi tháng một số, theo menu đã duyệt. */
		var th = (WEB_XA.thang || {})[ma] || {};
		return "Từ " + fmtNgan(congNgay(homNay(), 4)) + " tới " + fmtNgan(WEB_XA.cuoi) + " web nhận mỗi ngày tối đa: "
			+ Object.keys(th).sort().map(function (t) { return th[t] + " bánh (tháng " + Number(t.slice(5)) + ")"; }).join(", ") + ".";
	}
	function veWebXa() {
		var el = document.getElementById("kb-web-xa"); if (!el) return;
		if (!WEB_XA) { el.style.display = "none"; return; }
		el.style.display = "";
		el.innerHTML = '<div><b>' + (WEB_XA.mo ? "Web nhận đặt trước tới " + ngayDu(WEB_XA.cuoi) : "Web chỉ nhận đặt trước trong 3 ngày tới") + "</b><span>"
			+ (WEB_XA.mo ? "Từ " + fmtNgan(congNgay(homNay(), 4)) + ", mỗi cỡ bánh tối đa " + WEB_XA.tran + " bánh một ngày" + ((WEB_XA.menu || []).some(function (t) { return t.duyet; }) ? ", tháng đã duyệt menu thì theo menu." : ".") : "Khách chưa đặt được cho ngày xa hơn.")
			+ (WEB_XA.nguoi ? " " + chuSach(WEB_XA.nguoi) + " đổi " + WEB_XA.luc.slice(11, 16) + " " + fmtNgan(WEB_XA.luc) + "." : "") + "</span>"
			+ (WEB_XA.menu || []).map(function (t) { return '<span class="kb-mn-chip ' + (t.duyet ? "xong" : "cho") + '">' + t.ten.charAt(0).toUpperCase() + t.ten.slice(1).split("/")[0] + (t.duyet ? ": đã duyệt" : ": chờ duyệt") + "</span>"; }).join("") + "</div>"
			+ (SUA_XA ? '<button type="button" id="kb-wx-sua">Đổi</button>' : "");
		var nut = document.getElementById("kb-wx-sua");
		if (nut) nut.onclick = moWebXa;
		nhacKhac("menu", SUA_XA && (WEB_XA.menu || []).some(function (t) { return !t.duyet; }) ? "Menu chờ duyệt" : "");
		/* Link trong tin nhắc (?menu=2027-01-16, tin cũ là 2027-01) mở thẳng menu, một lần khi vào màn. */
		if (SUA_XA && MENU_LINK && DANG_SUA === null) { var t = MENU_LINK; MENU_LINK = ""; moMenu(t); }
	}
	/* Màn con của Kiểm bánh: đổi ngày cuối và số bánh web nhận mỗi ngày. */
	function moWebXa() {
		var cu = document.getElementById("kb-rf-lop"); if (cu) cu.remove();
		DANG_SUA = "web_xa";
		var lop = document.createElement("div");
		lop.id = "kb-rf-lop"; lop.className = "kb-wx";
		lop.innerHTML = '<div class="kb-rf-tam"><h3>Web nhận đặt trước</h3>'
			+ '<label for="kb-wx-den">Nhận tới hết ngày</label><input id="kb-wx-den" type="date" min="' + homNay() + '" max="' + WEB_XA.xa_nhat + '" value="' + WEB_XA.den + '">'
			+ '<div class="kb-rf-giai">Xa nhất ' + ngayDu(WEB_XA.xa_nhat) + ". Để trống thì web chỉ nhận trong 3 ngày tới.</div>"
			+ '<label for="kb-wx-tran">Mỗi cỡ bánh, một ngày nhận tối đa</label><input id="kb-wx-tran" type="text" inputmode="numeric" maxlength="2" autocomplete="off" data-khong-ngan="số bánh từ 0 tới 50" value="' + WEB_XA.tran + '">'
			+ '<div class="kb-rf-giai">Áp cho ngày nhận từ ' + fmtNgan(congNgay(homNay(), 4)) + ". Ngày mai vẫn theo Bán được, ngày kia và ngày thứ ba vẫn theo BTP sẵn. Chỉ đếm đơn khách đặt trên web.</div>"
			+ '<div id="kb-rf-bao" class="kb-rf-giai" style="color:#b91c1c;font-weight:600"></div>'
			+ '<div class="kb-rf-nut"><button type="button" id="kb-rf-huy">Đóng</button><button type="button" id="kb-rf-luu">Lưu</button></div>'
			+ (WEB_XA.menu || []).map(function (t) {
				return '<div class="kb-rf-dot"><div><b>Menu ' + t.ten + "</b><span>" + (t.duyet
					? "Đã duyệt " + t.so_co + " cỡ bánh. " + chuSach(t.nguoi) + ", " + t.luc.slice(11, 16) + " " + fmtNgan(t.luc) + "."
					: "Chờ duyệt. " + (t.co_menu ? "Menu nửa đầu tháng được giữ sẵn." : "Máy đã soạn sẵn từ bánh bán đều.")) + '</span></div><button type="button" data-menu="' + t.thang + '">' + (t.duyet ? "Sửa" : "Xem, duyệt") + "</button></div>";
			}).join("") + "</div>";
		document.body.appendChild(lop);
		lop.addEventListener("click", function (ev) {
			if (ev.target.id === "kb-rf-lop" || ev.target.id === "kb-rf-huy") dongRefill();
			if (ev.target.id === "kb-rf-luu") luuWebXa();
			var t = ev.target.getAttribute && ev.target.getAttribute("data-menu");
			if (t) moMenu(t);
		});
	}
	/* Màn con của Kiểm bánh: duyệt menu đặt trước của nửa tháng (v1100, anh Việt chọn 27/12/2026; nửa tháng từ v1334).
	   Máy soạn sẵn, người bỏ bớt và sửa số. Số đang gõ nằm trong ô, không vẽ lại khi tìm hay tích. */
	function goiMenu(ham, than) {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		return fetch("/api/method/vagabond.menu_dat_truoc." + ham, { method: "POST", headers: h, credentials: "same-origin", body: JSON.stringify(than) })
			.then(function (r) { if (!r.ok) { return r.text().then(function (t) { throw new Error(loiMayChu(t)); }); } return r.json(); });
	}
	function moMenu(thang) {
		var cu = document.getElementById("kb-rf-lop"); if (cu) cu.remove();
		DANG_SUA = "menu";
		var lop = document.createElement("div"), M = null;
		lop.id = "kb-rf-lop"; lop.className = "kb-wx kb-mn";
		lop.innerHTML = '<div class="kb-rf-tam"><h3>Menu đặt trước</h3><div id="kb-mn-than" class="kb-rf-giai">Đang soạn menu...</div>'
			+ '<div class="kb-rf-nut"><button type="button" id="kb-rf-huy">Đóng</button></div></div>';
		document.body.appendChild(lop);
		lop.addEventListener("click", function (ev) {
			var id = ev.target.id;
			if (id === "kb-rf-lop" || id === "kb-rf-huy") dongRefill();
			if (id === "kb-mn-het") tichHet(true);
			if (id === "kb-mn-bo") tichHet(false);
			if (id === "kb-rf-luu") duyetMenu(M);
		});
		lop.addEventListener("change", function (ev) {
			var i = ev.target.getAttribute && ev.target.getAttribute("data-banh");
			if (i !== null && i !== undefined) tich(i, ev.target.checked);
		});
		lop.addEventListener("input", function (ev) { if (ev.target.id === "kb-mn-tim") timMenu(ev.target.value); });
		goiMenu("xem", { thang: thang }).then(function (j) {
			if (document.getElementById("kb-rf-lop") !== lop) return;
			M = j.message; lop.innerHTML = veMenu(M);
			M.banh.forEach(function (b, i) { tich(i, !!b.chon); });
		}).catch(function (e) {
			var o = document.getElementById("kb-mn-than");
			if (o) { o.textContent = loiNguoiDoc(e.message); o.className = "kb-rf-giai kb-mn-loi"; }
		});
	}
	function veMenu(M) {
		var truoc = null;
		return '<div class="kb-rf-tam"><h3>Menu đặt trước ' + M.ten + '</h3><span class="kb-mn-chip ' + (M.duyet ? "xong" : "cho") + '">' + (M.duyet ? "Đã duyệt" : "Chờ duyệt") + "</span>"
			+ '<div class="kb-rf-giai">' + (M.duyet ? chuSach(M.nguoi) + " duyệt " + M.luc.slice(11, 16) + " " + fmtNgan(M.luc) + ". Sửa rồi bấm Duyệt menu để thay bản này."
				: (M.co_menu ? "Đang dùng lại menu nửa đầu tháng." : "Máy chọn sẵn các bánh bán đều trong 60 ngày qua.") + " Bỏ chọn bánh không làm, sửa số nếu cần.") + "</div>"
			+ '<div class="kb-rf-giai">Số trong ô là số bánh web nhận tối đa mỗi ngày của từng cỡ, 0 là không nhận cỡ đó. Không phụ thuộc BTP trong tủ hôm nay.</div>'
			+ (M.banh.length ? '<input id="kb-mn-tim" type="search" autocomplete="off" placeholder="Tìm tên bánh" aria-label="Tìm tên bánh">'
				+ '<div class="kb-mn-het"><button type="button" id="kb-mn-het">Chọn tất cả</button><button type="button" id="kb-mn-bo">Bỏ chọn tất cả</button></div>' : '<div class="kb-rf-giai">Bảng BTP chưa có bánh nào.</div>')
			+ M.banh.map(function (b, i) {
				var dau = b.deu !== truoc ? '<div class="kb-mn-nhom">' + (b.deu ? "Bán đều" : "Bán ít hoặc đã ngưng, máy để tắt") + "</div>" : "";
				truoc = b.deu;
				return dau + '<div class="kb-mn-banh" id="kb-mn-b' + i + '"><label class="kb-mn-dau"><input type="checkbox" data-banh="' + i + '" id="kb-mn-t' + i + '">'
					+ (b.anh ? '<img src="' + chuSach(b.anh) + '" loading="lazy" alt="">' : '<i class="kb-noimg"></i>')
					+ "<span><b>" + chuSach(b.ten) + "</b><em>" + (b.ban ? "60 ngày qua bán " + b.ban + " bánh" : "60 ngày qua chưa bán") + "</em></span></label>"
					+ '<div class="kb-mn-co">' + b.sizes.map(function (s) {
						return '<label class="kb-mn-o"><span>' + (s.cm ? s.cm + "cm" : "Một cỡ") + "<em>đã bán " + s.ban + '</em></span><input type="text" inputmode="numeric" maxlength="2" autocomplete="off" data-khong-ngan="số bánh từ 0 tới 50" id="kb-mn-' + s.ma + '" value="' + (b.chon ? s.so : s.goi_y) + '"></label>';
					}).join("") + "</div></div>";
			}).join("")
			+ '<div class="kb-mn-day"><div id="kb-rf-bao" class="kb-mn-loi"></div>'
			+ (M.dong ? '<div class="kb-mn-loi">Web đang đóng nhận ngày xa. Đặt lại số bánh tối đa một ngày trước khi duyệt.</div>' : '<div class="kb-rf-giai">Duyệt xong web nhận tới ít nhất hết ngày ' + ngayDu(M.den) + ". Hai nửa của một tháng dùng chung menu này.</div>")
			+ '<div class="kb-rf-nut"><button type="button" id="kb-rf-huy">Đóng</button>' + (M.banh.length && !M.dong ? '<button type="button" id="kb-rf-luu">Duyệt menu</button>' : "") + "</div></div></div>";
	}
	function tich(i, co) {
		document.getElementById("kb-mn-t" + i).checked = co;
		document.getElementById("kb-mn-b" + i).className = "kb-mn-banh" + (co ? "" : " tat");
	}
	/* Đang tìm thì chỉ áp cho bánh đang hiện. */
	function tichHet(co) {
		for (var i = 0, o; (o = document.getElementById("kb-mn-b" + i)); i++) if (o.style.display !== "none") tich(i, co);
	}
	function timMenu(chu) {
		var can = boDauMenu(chu);
		for (var i = 0, o; (o = document.getElementById("kb-mn-b" + i)); i++) {
			o.style.display = boDauMenu(o.querySelector("b").textContent).indexOf(can) >= 0 ? "" : "none";
		}
	}
	function boDauMenu(s) { return String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase().trim(); }
	function duyetMenu(M) {
		var nut = document.getElementById("kb-rf-luu"), oBao = document.getElementById("kb-rf-bao"), so = {};
		if (nut.disabled) return;
		oBao.textContent = "";
		var thieu = "";
		M.banh.forEach(function (b, i) {
			if (!document.getElementById("kb-mn-t" + i).checked) return;
			var tong = 0;
			b.sizes.forEach(function (s) { var v = document.getElementById("kb-mn-" + s.ma).value; so[s.ma] = v; tong += Number(v) || 0; });
			if (!tong && !thieu) thieu = b.ten;
		});
		if (thieu) { oBao.textContent = thieu + " đang chọn mà mọi cỡ đều 0. Nhập số bánh hoặc bỏ chọn."; return; }
		nut.disabled = true;
		goiMenu("duyet", { thang: M.thang, so: JSON.stringify(so), lan: M.lan })
			.then(function () { dongRefill(); bao("Đã duyệt menu " + M.ten + ". Trang đặt bánh đổi theo sau khoảng 1 phút."); taiBTP(); })
			.catch(function (e) { nut.disabled = false; oBao.textContent = loiNguoiDoc(e.message); });
	}
	function luuWebXa() {
		var nut = document.getElementById("kb-rf-luu"), oBao = document.getElementById("kb-rf-bao");
		if (nut.disabled) return;
		nut.disabled = true;
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp.luu_web_nhan_xa", { method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify({ den: document.getElementById("kb-wx-den").value, tran: document.getElementById("kb-wx-tran").value }) })
			.then(function (r) { if (!r.ok) { return r.text().then(function (t) { throw new Error(loiMayChu(t)); }); } return r.json(); })
			.then(function () { dongRefill(); bao("Đã lưu. Trang đặt bánh đổi theo sau khoảng 1 phút."); taiBTP(); })
			.catch(function (e) { nut.disabled = false; oBao.textContent = loiNguoiDoc(e.message); });
	}

	/* ---------- v646 Refill ---------- */
	var THU = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
	function ngayNgan(iso) { if (!iso) return ""; var d = new Date(iso + "T00:00:00"); return THU[d.getDay()] + " " + iso.slice(8, 10) + "/" + iso.slice(5, 7); }
	function congNgay(iso, n) { var d = new Date(iso + "T00:00:00"); d.setDate(d.getDate() + n); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }

	function oDatXa(ma) {
		var x = BTP_XA[ma];
		if (!x) return '<div class="kb-o kb-xa"><label>Đặt xa ngày</label><b>' + (RF_LOI ? "?" : 0) + '</b></div>';
		var ds = (x.ds || []).map(function (p) { return p[0].slice(8, 10) + "/" + p[0].slice(5, 7) + ": " + p[1]; }).join(" · ");
		return '<div class="kb-o kb-xa co"><label>Đặt xa ngày</label><b>' + x.tong + '</b><div class="kb-nguon">' + ds + '</div></div>';
	}

	/* v660 (Loan Anh, bếp báo 15/11/2026): một bánh nhiều đợt refill. Máy chủ trả
	   danh sách đợt đang nhận, đợt sớm nhất trước. */
	function dsRefill(ma) { var r = (BTP[ma] || {}).refill; return Array.isArray(r) ? r : (r ? [r] : []); }
	function khoangNgan(r) { return r.tu.slice(8, 10) + "/" + r.tu.slice(5, 7) + " tới " + r.den.slice(8, 10) + "/" + r.den.slice(5, 7); }

	/* Phần chỉ đọc không được dài theo số đợt: ghi RF_GON đợt đầu rồi "và N đợt nữa". */
	var RF_GON = 2;
	var LICH_GON = 5;
	function gonDot(ds, viet, noi) {
		var dau = ds.slice(0, RF_GON).map(viet).join(noi);
		return ds.length > RF_GON ? dau + noi + "và " + (ds.length - RF_GON) + " đợt nữa" : dau;
	}

	/* v723 (giám đốc chọn giữ 06/12/2026): ô Refill chỉ là ghi chú của bếp, web không dùng. Số còn
	   của từng đợt (số làm trừ đơn giao trong khoảng) gộp vào dòng nhỏ, bỏ ô Còn nhận refill riêng. */
	function oRefill(ma) {
		var ds = dsRefill(ma);
		var duocSua = BTP_SUA && !chiXem();
		var sua = duocSua ? ' sua" data-refill="' + ma : '';
		if (!ds.length) return '<div class="kb-o kb-rf' + sua + '"><label>Refill</label><b>' + (duocSua ? "+" : 0) + '</b><div class="kb-nguon">ghi chú bếp</div></div>';
		var tong = ds.reduce(function (a, r) { return a + (r.so || 0); }, 0);
		var conDot = function (r) { return r.con === null || r.con === undefined ? "chưa đếm được đơn" : "còn " + r.con; };
		/* Codex #569: nhiều đợt thì ô chỉ ghi vài đợt đầu kèm số đếm, bấm ô mới xem đủ. */
		return '<div class="kb-o kb-rf co' + sua + '"><label>Refill</label><b>' + tong + '</b><div class="kb-nguon">'
			+ (ds.length > 1 ? ds.length + " đợt: " + gonDot(ds, function (r) { return r.so + " (" + khoangNgan(r) + ", " + conDot(r) + ")"; }, ", ")
				: ds[0].mo_ta + ", " + conDot(ds[0])) + '</div></div>';
	}

	function veLichRefill() {
		var el = document.getElementById("kb-refill"); if (!el) return;
		if (!LICH_RF.length && !RF_LOI && !DOT_XONG.length) { el.style.display = "none"; return; }
		el.style.display = "";
		var oXong = document.getElementById("kb-rf-da-xong"), oLich = document.getElementById("kb-rf-them-lich");
		var mo = oXong && oXong.open, moLich = oLich && oLich.open;
		function dongLich(r) {
			return '<div class="kb-rf-dong"><span>' + ngayNgan(r.tu) + ' tới ' + r.den.slice(8, 10) + "/" + r.den.slice(5, 7) + '</span><b>' + (r.ten || r.ma_hang)
				+ '</b><span class="kb-rf-so">' + r.so + (r.con === null || r.con === undefined ? "" : " · còn " + r.con) + "</span></div>";
		}
		el.innerHTML = (LICH_RF.length || RF_LOI ? '<div class="kb-rf-tieu">LỊCH REFILL CỦA BẾP</div><div class="kb-rf-giai2">Ghi chú để bếp tính mẻ làm. Web không bán theo Refill.</div>' : "")
			/* Codex #569: lịch dài theo số đợt thì chỉ hiện LICH_GON dòng đầu, phần còn lại gập kèm số đếm. */
			+ LICH_RF.slice(0, LICH_GON).map(dongLich).join("")
			+ (LICH_RF.length > LICH_GON ? '<details class="kb-rf-xong" id="kb-rf-them-lich"' + (moLich ? " open" : "") + '><summary>Xem thêm ' + (LICH_RF.length - LICH_GON) + ' đợt</summary>'
				+ LICH_RF.slice(LICH_GON).map(dongLich).join("") + "</details>" : "")
			+ (RF_LOI ? '<div class="kb-rf-loi">' + RF_LOI + "</div>" : "")
			/* v660: đợt đã qua ngày nhận đơn giữ 60 ngày để tra lại số làm, đã nhận, còn. */
			+ (DOT_XONG.length ? '<details class="kb-rf-xong" id="kb-rf-da-xong"' + (mo ? " open" : "") + '><summary>Đợt đã xong (' + DOT_XONG.length + ')</summary>'
				+ DOT_XONG.map(function (r) {
					var chot = r.da_dat !== null && r.da_dat !== undefined;
					return '<div class="kb-rf-dong"><span>' + khoangNgan(r) + '</span><b>' + (r.ten || r.ma_hang) + '</b><span class="kb-rf-so">làm ' + r.so
						+ (chot ? " · đã nhận " + r.da_dat + " · còn " + r.con : " · máy đang chốt số") + "</span></div>";
				}).join("") + "</details>" : "");
	}

	/* Tấm Refill: danh sách đợt đang nhận của bánh, sửa từng đợt hoặc thêm đợt mới.
	   Chưa có đợt nào thì vào thẳng ô nhập đợt đầu. */
	function moRefill(ma) {
		var cu = document.getElementById("kb-rf-lop"); if (cu) cu.remove();
		var ds = dsRefill(ma);
		if (!ds.length) { moDotRefill(ma, null); return; }
		var ten = (BTP[ma] || {}).ten_banh || ma;
		DANG_SUA = "refill";
		var lop = document.createElement("div");
		lop.id = "kb-rf-lop";
		lop.innerHTML = '<div class="kb-rf-tam"><h3>Refill ' + ten + '</h3>'
			+ '<div class="kb-rf-giai">Mỗi đợt là một mẻ làm sẵn để nhận đơn giao trong khoảng ngày của đợt đó. Hai đợt của cùng một bánh không trùng ngày.</div>'
			+ ds.map(function (r) {
				return '<div class="kb-rf-dot"><div><b>' + ngayNgan(r.tu) + ' tới ' + r.den.slice(8, 10) + "/" + r.den.slice(5, 7) + '</b>'
					+ '<span>' + r.so + ' bánh' + (r.con === null || r.con === undefined ? " · chưa đếm được đơn" : " · đã nhận " + r.da_dat + " · còn " + r.con) + '</span></div>'
					+ '<button type="button" data-suadot="' + r.id + '">Sửa</button></div>';
			}).join("")
			+ '<div class="kb-rf-nut"><button type="button" id="kb-rf-huy">Đóng</button><button type="button" id="kb-rf-them">Thêm đợt</button></div></div>';
		document.body.appendChild(lop);
		lop.addEventListener("click", function (ev) {
			var b = ev.target.closest("[data-suadot]");
			if (b) { moDotRefill(ma, b.getAttribute("data-suadot")); return; }
			if (ev.target.id === "kb-rf-them") { moDotRefill(ma, null); return; }
			if (ev.target.id === "kb-rf-lop" || ev.target.id === "kb-rf-huy") dongRefill();
		});
	}

	function moDotRefill(ma, idDot) {
		var cu = document.getElementById("kb-rf-lop"); if (cu) cu.remove();
		var ds = dsRefill(ma);
		var r = idDot ? (ds.filter(function (x) { return x.id === idDot; })[0] || {}) : {};
		var hn = homNay();
		/* Đợt mới: gợi ý bắt đầu ngay sau đợt cuối đang có, để không trùng ngày. */
		var cuoi = ds.length ? ds[ds.length - 1].den : "";
		var goiY = cuoi && cuoi >= hn ? congNgay(cuoi, 1) : congNgay(hn, 1);
		var tu = r.tu || goiY, den = r.den || congNgay(tu, 6);
		var ten = (BTP[ma] || {}).ten_banh || ma;
		DANG_SUA = "refill";
		var chips = "", goc = idDot ? hn : (goiY > hn ? goiY : hn);
		for (var i = 0; i < 7; i++) {
			var iso = congNgay(goc, i);
			chips += '<button type="button" class="kb-rf-chip' + (iso === tu ? " on" : "") + '" data-tu="' + iso + '">' + ngayNgan(iso) + "</button>";
		}
		var lop = document.createElement("div");
		lop.id = "kb-rf-lop";
		var khac = ds.filter(function (x) { return x.id !== idDot; });
		lop.innerHTML = '<div class="kb-rf-tam"><h3>' + (idDot ? "Sửa đợt refill " : (ds.length ? "Thêm đợt refill " : "Refill ")) + ten + '</h3>'
			+ '<label>SỐ BÁNH REFILL</label><input id="kb-rf-so" type="number" min="0" inputmode="numeric" placeholder="Nhập số bánh làm được" value="">'
			+ '<div class="kb-rf-giai">' + (r.so ? "Đợt này đang có " + r.so + " bánh. Nhập 0 là bỏ đợt này." : "Nhập số bánh bếp làm được cho đợt này.") + '</div>'
			+ '<label>CÓ BÁNH TỪ NGÀY</label><div class="kb-rf-chips">' + chips + '</div><input id="kb-rf-tu" type="date" value="' + tu + '" min="' + (r.tu && r.tu < hn ? r.tu : hn) + '">'
			+ '<div class="kb-rf-giai">Khách đặt trên web chọn được từ ngày này.</div>'
			+ '<label>NHẬN ĐƠN TỚI NGÀY</label><input id="kb-rf-den" type="date" value="' + den + '">'
			+ '<div class="kb-rf-giai">Máy điền sẵn có bánh cộng 6 ngày. Quá ngày này đợt tự rời tab Đặt trước trên web và chuyển xuống Đợt đã xong.</div>'
			+ '<div id="kb-rf-bao" class="kb-rf-giai" style="color:#b91c1c;font-weight:600"></div>'
			+ '<div class="kb-rf-nut"><button type="button" id="kb-rf-huy">' + (ds.length ? "Quay lại" : "Đóng") + '</button><button type="button" id="kb-rf-luu">' + (idDot ? "Lưu đợt này" : "Lưu refill") + '</button></div>'
			/* Codex #569: phần giải thích dài và danh sách đợt khác nằm DƯỚI khối nhập và nút, thu gọn kèm số đếm. */
			+ (khac.length ? '<div class="kb-rf-giai" id="kb-rf-khac">Đợt ' + (idDot ? "khác " : "") + 'đang có (' + khac.length + "): "
				+ gonDot(khac, function (x) { return x.so + " bánh " + khoangNgan(x); }, "; ") + '. Đợt mới không được trùng ngày với các đợt này.</div>' : "")
			+ '<div class="kb-rf-giai">Mẻ lớn làm sẵn BTP và đủ decor để nhận đơn giao những ngày sau. Số này để nhận đơn trước, không cộng vào tồn.</div></div>';
		document.body.appendChild(lop);
		var oTu = document.getElementById("kb-rf-tu"), oDen = document.getElementById("kb-rf-den");
		function datTu(v) {
			oTu.value = v; oDen.value = congNgay(v, 6);
			[].forEach.call(lop.querySelectorAll(".kb-rf-chip"), function (b) { b.classList.toggle("on", b.getAttribute("data-tu") === v); });
		}
		lop.addEventListener("click", function (ev) {
			var c = ev.target.closest(".kb-rf-chip"); if (c) { datTu(c.getAttribute("data-tu")); return; }
			if (ev.target.id === "kb-rf-huy") { if (ds.length) moRefill(ma); else dongRefill(); return; }
			if (ev.target.id === "kb-rf-lop") { dongRefill(); return; }
			if (ev.target.id === "kb-rf-luu") luuRefill(ma, idDot);
		});
		oTu.addEventListener("change", function () { if (oTu.value) datTu(oTu.value); });
		document.getElementById("kb-rf-so").focus();
	}

	function dongRefill() {
		var l = document.getElementById("kb-rf-lop"); if (l) l.remove();
		DANG_SUA = null; ve();
	}

	function luuRefill(ma, idDot) {
		var so = document.getElementById("kb-rf-so").value;
		var oBao = document.getElementById("kb-rf-bao");
		if (String(so).trim() === "") { oBao.textContent = idDot ? "Nhập số bánh của đợt này trước đã. Muốn bỏ đợt này thì nhập 0." : "Nhập số bánh refill bếp làm được trước đã."; return; }
		var nut = document.getElementById("kb-rf-luu");
		if (nut.disabled) return;
		nut.disabled = true;
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp.luu_refill", { method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify({ ma_hang: ma, so_refill: so, refill_tu: document.getElementById("kb-rf-tu").value, refill_den: document.getElementById("kb-rf-den").value, dot: idDot || "" }) })
			.then(function (r) { if (!r.ok) { return r.text().then(function (t) { throw new Error(loiMayChu(t)); }); } return r.json(); })
			.then(function () { dongRefill(); bao(idDot ? "Đã lưu đợt refill" : "Đã thêm đợt refill"); taiBTP(); })
			.catch(function (e) { nut.disabled = false; oBao.textContent = loiNguoiDoc(e.message); });
	}

	function loiMayChu(t) {
		try {
			var j = JSON.parse(t);
			var sm = j._server_messages ? JSON.parse(j._server_messages) : [];
			if (sm.length) { var m = JSON.parse(sm[0]); if (m && m.message) return String(m.message).replace(/<[^>]+>/g, ""); }
			if (j.exception) { var p = String(j.exception).split(": "); return p.length > 1 ? p.slice(1).join(": ") : String(j.exception); }
		} catch (e) { }
		return "Máy chủ không nhận số, anh chị chụp màn hình báo giúp em";
	}

	function luuBTP(ma, gt, truong) {
		truong = truong || "so_btp";
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp." + (truong === "so_decor" ? "luu_decor" : "luu_btp"), { method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify(truong === "so_decor" ? { ma_hang: ma, so_decor: gt } : { ma_hang: ma, so_btp: gt }) })
			.then(function (r) { if (!r.ok) { return r.text().then(function (t) { throw new Error(loiMayChu(t)); }); } return r.json(); })
			.then(function () { taiBTP(); })
			.catch(function (e) { bao(loiNguoiDoc(e.message), true); taiBTP(); });
	}

	function taiBTP() {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp.bang_btp", { method: "POST", headers: h, credentials: "same-origin", body: "{}" })
			.then(function (r) { return r.json(); })
			.then(function (j) {
				var m = j.message; if (!m) return;
				var moi = {};
				(m.dong || []).forEach(function (x) { moi[x.ma_hang] = x; });
				BTP = moi;
				BTP_XA = m.dat_xa || {}; LICH_RF = m.lich_refill || []; RF_LOI = m.refill_loi || ""; DOT_XONG = m.dot_xong || [];
				WEB_XA = m.web_xa || null; veWebXa();
				var el = document.getElementById("kb-btp-luc");
				if (el) el.textContent = m.cap_nhat_luc
					? "BTP bếp cập nhật " + m.cap_nhat_luc.slice(8, 10) + "/" + m.cap_nhat_luc.slice(5, 7) + " " + m.cap_nhat_luc.slice(11, 16)
					: "BTP chưa có số";
				ve();
			}).catch(function () {});
	}

	function taiQuyenBTP() {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		fetch("/api/method/vagabond.btp.quyen_btp", { method: "POST", headers: h, credentials: "same-origin", body: "{}" })
			.then(function (r) { return r.json(); })
			.then(function (j) { BTP_SUA = !!(j.message && j.message.sua); SUA_XA = !!(j.message && j.message.sua_web_xa); veWebXa(); veNutGiay(); ve(); })
			.catch(function () {});
	}

	function boot() {
		NGAY_CHON = homNay();
		ganSuKien();
		veXem();
		veChips();
		API("dong_bo", { ngay: NGAY_CHON }).then(nhan).catch(function () {}).then(function () { taiLai(); });
		/* 10 giay doc bang, 30 giay ep keo Pancake cho NGAY DANG XEM.
		   May chu tu chan neu vua dong bo trong 12 giay - nhieu may cung mo
		   khong doi Pancake. Nut "Dong bo" chi la du phong. */
		taiQuyenBTP();
		taiBTP();
		/* Chi tai lai khi khong ai dang go. Truoc day vong nay chay vo dieu kien,
		   ve lai luoi va xoa mat o input bep dang go do - mat so vua nhap. */
		/* v1047: tab đang ẩn (chuyển sang tab khác, thu nhỏ, tắt màn) thì ngừng hỏi máy chủ; mở lại thì
		   tải ngay. Trước đây tab bỏ quên vẫn hỏi cả ngày, chiếm máy chủ của màn Tính tiền. */
		function an() { return document.visibilityState === "hidden"; }
		setInterval(function () { if (DANG_SUA === null && !an()) taiBTP(); }, 30000);
		setInterval(function () { if (DANG_SUA === null && !an()) taiLai(); }, 10000);
		document.addEventListener("visibilitychange", function () {
			if (!an() && DANG_SUA === null) { taiBTP(); taiLai(); }
		});
		/* NANG TU 30 LEN 120 GIAY (26/08/2026).

		   Moi lan dong bo la HAI luot keo don, moi luot den muoi trang. Ba
		   may sales mo cung luc, ba muoi giay mot lan, ca ngay - Pancake tra
		   403 la phai, va do dung la loi Sales bao hom nay. Hai phut van tuoi
		   chan chan cho mot bang kiem banh, va bang van tu tai lai moi muoi
		   giay tu co so du lieu nen so bep vua go van len ngay.

		   Them ky nghi: may chu vua bao bi tu choi thi khong goi nua cho het
		   nghi, khong dap cua deu tay vao cai cua dang dong. */
		setInterval(function () {
			if (DANG_SUA !== null || an()) return;
			if (NGHI_DEN && Date.now() < NGHI_DEN) return;
			if (daQua(NGAY_CHON)) return;
			API("dong_bo", { ngay: NGAY_CHON }).then(nhan).catch(function () {});
		}, 120000);
	}
	if (document.readyState === "complete") boot();
	else window.addEventListener("load", boot);
})();


/* ---------------- Món trên Grab, ShopeeFood (v1074, anh Việt chọn 26/12/2026) ----------------
   Khối con của màn Kiểm bánh, dùng chung cho mọi tab: món còn 1 hoặc hết mà đang bán trên sàn thì nhắc tắt, món đã
   tắt mà có bánh lại thì nhắc mở. Mỗi sàn một danh sách vì người làm mở
   từng ứng dụng một. Luôn tính cho hôm nay, dù bảng dưới đang xem ngày nào. Chỉ nhắc, không chặn gì. */
window.MON_SAN = (function () {
	var DIEM = null, DL = null, DANG = false, LOI = "", LUOT = 0, MO_HET = false, MO_DA_TAT = false, KENH = "";
	var GON = 5;

	function h(t) {
		return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
			return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
		});
	}
	function goi(ham, b) {
		var hd = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") hd["X-Frappe-CSRF-Token"] = tk;
		return fetch("/api/method/vagabond.nhac_mon_san." + ham, {
			method: "POST", headers: hd, credentials: "same-origin", body: JSON.stringify(b)
		}).then(function (r) {
			if (!r.ok) throw new Error(String(r.status));
			return r.json();
		}).then(function (j) { return j.message; });
	}

	/* Câu trả lời về muộn (đã đổi tab, đã bấm nút sau đó) thì bỏ. */
	function hoi(ham, b) {
		var luot = ++LUOT;
		return goi(ham, b).then(function (m) { if (luot === LUOT) { DL = m; LOI = ""; } return luot === LUOT; });
	}
	function tai() {
		if (DIEM === null || DANG) return Promise.resolve();
		/* Tự tải lại mà lỗi mạng thì giữ khối đang có, nhịp sau thử tiếp. */
		return hoi("bang", { diem: DIEM }).then(function (moi) { if (moi) ve(); }).catch(function () {});
	}
	function doi(diem) {
		if (DIEM !== diem) { DL = null; LOI = ""; MO_HET = MO_DA_TAT = false; DANG = false; KENH = ""; LUOT++; }
		DIEM = diem;
		ve();
		return tai();
	}
	function danhDau(ds, tat) {
		if (DANG || !ds.length) return;
		var diem = DIEM, kenh = dangXem().k;
		DANG = true; LOI = ""; ve();
		hoi("danh_dau", { diem: diem, kenh: kenh, ds_ma: ds, tat: tat }).then(function (moi) {
			if (moi) { DANG = false; ve(); }
		}).catch(function () {
			if (diem !== DIEM) return;
			DANG = false; LOI = "Chưa lưu được. Kiểm tra mạng rồi bấm lại."; ve();
		});
	}

	function con(x) { return x.con == null ? "" : x.con > 0 ? "Còn " + x.con : x.con < 0 ? "Hết, đang nhận lố " + (-x.con) : "Hết"; }
	function dong(x, chu, tat, chinh) {
		return '<div class="gb-dong">' + (x.hinh ? '<img src="' + h(x.hinh) + '" loading="lazy" alt="">' : '<span class="kb-noimg"></span>')
			+ '<div class="t">' + h(x.ten) + "<small>" + h([con(x), x.luc && "Tắt lúc " + x.luc].filter(Boolean).join(" · ")) + "</small></div>"
			+ '<button data-gb="' + h(x.ma) + '" data-tat="' + tat + '"' + (chinh ? ' class="chinh"' : "") + (DANG ? " disabled" : "") + ">" + chu + "</button></div>";
	}
	function nhom(ds, tieu, chu, tat, lop) {
		if (!ds.length) return "";
		var bay = MO_HET ? ds : ds.slice(0, GON);
		return '<div class="gb-nhom ' + lop + '"><b>' + tieu + " (" + ds.length + ")</b>"
			+ (ds.length > 1 ? '<button data-gb-het="' + tat + '"' + (DANG ? " disabled" : "") + ">" + chu + " cả " + ds.length + "</button>" : "") + "</div>"
			+ bay.map(function (x) { return dong(x, chu, tat, true); }).join("")
			+ (ds.length > bay.length ? '<button data-gb-them="1">Xem thêm ' + (ds.length - bay.length) + " món</button>" : "");
	}
	function viec(k) { return k.tat.length + k.mo.length; }
	/* Sàn đang xem: sàn người dùng chọn, chưa chọn thì sàn đầu tiên còn việc. Vẽ xong thì giữ, để làm xong sàn này
	   màn không tự nhảy sang sàn khác dưới tay người đang bấm. */
	function dangXem() {
		var ds = (DL && DL.kenh) || [];
		return ds.filter(function (k) { return k.k === KENH; })[0] || ds.filter(viec)[0] || ds[0];
	}
	function ve() {
		var g = document.getElementById("gb-nhac");
		if (!g) return;
		var co = DL && DL.hien && DL.kenh.some(function (k) { return viec(k) || k.da_tat.length; });
		g.style.display = co ? "" : "none";
		if (!co) { g.innerHTML = ""; return; }
		var x = dangXem();
		KENH = x.k;
		g.className = DL.kenh.some(viec) ? "" : "xong";
		g.innerHTML = '<div class="gb-dau">Món trên sàn · ' + h(DL.ten) + "</div>"
			+ '<div class="gb-san">' + DL.kenh.map(function (k) {
				return '<button data-gb-san="' + k.k + '"' + (k.k === KENH ? ' class="on" aria-pressed="true"' : ' aria-pressed="false"') + ">"
					+ h(k.ten) + (viec(k) ? ' <span class="kb-dem">' + viec(k) + "</span>" : " · xong") + "</button>";
			}).join("") + "</div>"
			+ '<div class="gb-dan">' + (x.tat.length ? "Mở " + h(x.app) + ', chọn ' + h(x.cach) + ' cho món dưới đây, rồi bấm Đã tắt.'
				: x.mo.length ? "Mở " + h(x.app) + ", bật bán lại món dưới đây, rồi bấm Đã mở."
				: x.da_tat.length ? "Các món hết đã tắt xong." : "Không có món nào cần tắt.") + "</div>"
			+ nhom(x.tat, "Cần tắt", "Đã tắt", 1, "")
			+ nhom(x.mo, "Có bánh lại, mở bán", "Đã mở", 0, "mo")
			+ (x.da_tat.length ? "<details" + (MO_DA_TAT ? " open" : "") + "><summary>Đang tắt trên " + h(x.ten) + " (" + x.da_tat.length + ")</summary>"
				+ x.da_tat.map(function (x) { return dong(x, "Bỏ dấu", 0, false); }).join("") + "</details>" : "")
			+ (LOI ? '<div class="gb-loi">' + h(LOI) + "</div>" : "");
	}
	function bam(ev) {
		var n = ev.target.closest("button"), dt = ev.target.closest("summary");
		if (dt) { MO_DA_TAT = !MO_DA_TAT; return; }
		if (!n || n.disabled || !DL) return;
		if (n.hasAttribute("data-gb-san")) { KENH = n.getAttribute("data-gb-san"); MO_HET = MO_DA_TAT = false; LOI = ""; ve(); return; }
		if (n.hasAttribute("data-gb-them")) { MO_HET = true; ve(); return; }
		if (n.hasAttribute("data-gb-het")) {
			var tat = Number(n.getAttribute("data-gb-het"));
			danhDau((tat ? dangXem().tat : dangXem().mo).map(function (x) { return x.ma; }), tat);
			return;
		}
		danhDau([n.getAttribute("data-gb")], Number(n.getAttribute("data-tat")));
	}
	function boot() {
		var g = document.getElementById("gb-nhac");
		if (!g) return;
		g.addEventListener("click", bam);
		setInterval(function () { if (document.visibilityState === "visible") tai(); }, 60000);
		document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") tai(); });
	}
	if (document.readyState === "complete") boot();
	else window.addEventListener("load", boot);
	return { doi: doi, tai: tai };
}());

/* Nút lùi về đúng phân hệ vừa mở: Kiểm bánh nằm ở cả Đơn hàng và Sales lẫn Thu ngân POS.
   Nhớ trong phiên để bấm qua lại thẻ Bánh mùa không mất chỗ quay về. */
(function () {
	function dat() {
		var a = document.querySelector && document.querySelector(".kb-back");
		if (!a) return;
		var tu = /\/phan-he-(ban-hang|thu-ngan-pos)(?:[?#]|$)/.exec(document.referrer || ""), ve = tu ? tu[1] : "";
		try {
			if (ve) sessionStorage.setItem("kb_ve", ve);
			else ve = sessionStorage.getItem("kb_ve") || "";
		} catch (e) {}
		if (ve !== "thu-ngan-pos") return;
		a.setAttribute("href", "/phan-he-thu-ngan-pos");
		a.setAttribute("aria-label", "Về Thu ngân POS");
	}
	if (document.readyState === "complete") dat();
	else window.addEventListener("load", dat);
})();

/* ------------------------------------------------------------------
   Kiem kho theo diem ban - hai tab moi "Kiem banh 9 TCV" va "Kiem banh
   NVHTN" (anh Viet 02/09/2026). Tab tu sinh tu danh sach diem ban co
   quay, nen mo them chi nhanh la co them tab, khong phai sua ma nguon.

   Vi sao la mot khoi rieng chu khong xen vao khoi tren: bang tren dem
   banh cua BEP theo ngay giao, nguon so la don Pancake; bang nay dem
   banh trong TU cua MOT QUAY, nguon so la hoa don ban ra. Hai phep dem
   khac nhau, tron chung mot khoi la som muon cung lay nham so.
   ------------------------------------------------------------------ */
(function () {
	var DIEM = [], DIEM_CHON = "", NGAY = null, DL = null, DANG_SUA = null;
	var SO_NGAY = 3;   // hom nay va hai ngay truoc, de doi chieu nguoc
	var HEN_TIM = null, NHIP = null;

	function ngayISO(d) {
		return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
	}
	function fmtNgan(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7); }
	function h(t) {
		return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
			return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
		});
	}

	/* Anh mon that. Mon chua co anh thi ve O TRONG, khong bao gio lay chu
	   cai dau ten mon thay anh - quy tac thuong truc cua anh Viet tu
	   01/09/2026, ghi trong claude/v373-logo-that-va-anh-mon-that.md. */
	function anhMon(u) {
		if (!u) return '<span class="kb-noimg"></span>';
		return '<img src="' + h(u) + '" loading="lazy" alt="">';
	}

	function API(m, b) {
		var hd = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") hd["X-Frappe-CSRF-Token"] = tk;
		return fetch("/api/method/vagabond.kiem_kho." + m, {
			method: "POST", headers: hd, credentials: "same-origin",
			body: JSON.stringify(b || {})
		}).then(function (r) {
			if (r.status === 403 || r.status === 401) {
				location.href = "/login?redirect-to=/kiem-banh"; throw new Error("login");
			}
			return r.json().then(function (j) {
				if (!r.ok) {
					var loi = j.exception || "Lỗi hệ thống";
					try { loi = JSON.parse(JSON.parse(j._server_messages)[0]).message; } catch (e) {}
					throw new Error(loi);
				}
				return j.message;
			});
		});
	}

	/* Luoi chan khoa API cua rieng khoi nay. Khoi tren co mot cai giong
	   het, va co y giong het: hai khoi la hai pham vi ham khac nhau, dung
	   chung mot ham la phai keo ca hai ra ngoai IIFE - luc do bat ky ma
	   nao tren trang cung goi duoc. Ngay 26/08/2026 Sales chup duoc mot
	   man hinh co ca khoa Pancake, nen cho nay khong duoc thoang. */
	function sachKK(t) {
		return String(t == null ? "" : t)
			.replace(/(api_key|access_token|token|key)=[^&\s"']+/gi, "$1=***");
	}

	function loiKK(e) {
		var x = sachKK(e && e.message);
		if (/403|Forbidden/i.test(x)) return "Bạn chưa có quyền làm việc này. Nhờ quản trị hệ thống cấp quyền.";
		if (/50\d|Server Error/i.test(x)) return "Máy chủ đang trục trặc. Lát nữa thử lại.";
		if (/Timeout|timed out|Connection|Failed to fetch/i.test(x)) return "Không nối được máy chủ. Kiểm tra mạng rồi thử lại.";
		return x.length > 160 ? "Chưa lưu được. Lát nữa thử lại." : x;
	}

	function bao(t, xau) {
		var el = document.getElementById("kk-bao");
		if (!el) return;
		el.textContent = sachKK(t); el.className = xau ? "loi" : "";
		if (t) setTimeout(function () { if (el.textContent === sachKK(t)) el.textContent = ""; }, 4000);
	}

	/* ---------------------------------------------------------- tab */

	function veTabs() {
		var g = document.getElementById("kb-tabs");
		if (!g) return;
		var x = '<button class="kb-tab' + (DIEM_CHON ? "" : " on") + '" data-diem="">Kiểm bánh ngày</button>';
		DIEM.forEach(function (d) {
			x += '<button class="kb-tab' + (DIEM_CHON === d.ma ? " on" : "") + '" data-diem="'
				+ h(d.ma) + '">Kiểm bánh ' + h(d.ten) + "</button>";
		});
		g.innerHTML = x;
	}

	/* v1074: khối Món trên sàn theo tab đang mở (khối riêng ở trên). */
	function nhacMonSan() { if (window.MON_SAN) window.MON_SAN.doi(DIEM_CHON); }

	function chonTab(ma) {
		DIEM_CHON = ma || "";
		veTabs();
		var goc = document.getElementById("kb-goc"), kk = document.getElementById("kk");
		if (!goc || !kk) return;
		goc.style.display = DIEM_CHON ? "none" : "";
		kk.style.display = DIEM_CHON ? "" : "none";
		try { sessionStorage.setItem("kk_tab", DIEM_CHON); } catch (e) {}
		nhacMonSan();
		if (DIEM_CHON) {
			var d = DIEM.filter(function (x) { return x.ma === DIEM_CHON; })[0];
			document.getElementById("kk-diem-to").textContent = d ? d.ten : DIEM_CHON;
			an_them();
			if (!NGAY) NGAY = ngayISO(new Date());
			veChips(); tai();
		}
	}

	function veChips() {
		var g = document.getElementById("kk-chips");
		var t = new Date(); t.setHours(0, 0, 0, 0);
		var x = "";
		for (var i = 0; i < SO_NGAY; i++) {
			var d = new Date(t); d.setDate(t.getDate() - i);
			var iso = ngayISO(d);
			x += '<button class="kb-chip' + (iso === NGAY ? " on" : "") + '" data-ngay="' + iso + '">'
				+ (i === 0 ? "Hôm nay " : "") + fmtNgan(iso) + "</button>";
		}
		g.innerHTML = x;
	}

	/* --------------------------------------------------------- bang */

	function tai() {
		if (!DIEM_CHON) return Promise.resolve();
		return API("bang", { diem: DIEM_CHON, ngay: NGAY }).then(function (m) {
			DL = m; ve();
		}).catch(function (e) { bao(loiKK(e), true); });
	}

	function o(d, truong, nhan, gt, sua, lop) {
		var dang = DANG_SUA && DANG_SUA.ma === d.ma_hang && DANG_SUA.truong === truong;
		var c = "kb-o" + (lop ? " " + lop : "") + (sua ? " sua" : "") + (dang ? " dang" : "");
		var trong = '<b>' + (gt === "" ? "·" : h(gt)) + "</b>";
		if (dang) trong = '<input id="kk-inp" data-cua="' + h(d.ma_hang + "|" + truong) + '" type="number" inputmode="numeric" value="' + h(gt) + '">';
		return '<div class="' + c + '" data-ma="' + h(d.ma_hang) + '" data-truong="' + truong + '">'
			+ "<label>" + h(nhan) + "</label>" + trong + "</div>";
	}

	/* v571: bo loc rieng cho tab diem ban (o tim, nhom, trang thai). */
	var LOC_KK = { tim: "", nhom: "", tt: "" };
	var TT_KK = [
		{ k: "con", ten: "Còn hàng", loc: function (d) { return !d.an_con && d.co_the_ban > 0; } },
		{ k: "het", ten: "Hết", loc: function (d) { return !d.an_con && d.co_the_ban <= 0; } },
		{ k: "lech", ten: "Lệch", loc: function (d) { return !!d.da_kiem && !!d.lech; } },
		{ k: "chua_kiem", ten: "Chưa kiểm tay", loc: function (d) { return !d.da_kiem; } },
		{ k: "chua_khai", ten: "Chưa khai tồn", loc: function (d) { return !d.theo_doi; } }
	];
	function doiLocKK(k, v) {
		LOC_KK[k] = v || "";
		ve();
	}

	/* v638 (anh Việt 04/11/2026): mục "Đồ uống". Máy tự đưa vào TOÀN BỘ món
	   nước của quầy (Trà, Cà phê, Matcha, Cacao, Kem) đang bán và có giá; không
	   đếm số, chỉ có công tắc Bán trên web. Tắt là tắt tới hết hôm nay ở mọi
	   quầy (công tắc nằm trên mặt hàng, cùng nút Tắt web của bánh), sáng mai tự
	   bán lại. Đồ uống đang bật mới hiện ở tab Tại quầy và gọi được tại bàn. */
	function veNuoc() {
		var g = document.getElementById("kk-nuoc");
		if (!g) return;
		var ds = (DL && DL.do_uong) || [];
		if (!DL || !ds.length) { g.innerHTML = ""; return; }
		var tat = ds.filter(function (x) { return !x.ban_web; }).length;
		var sua = !!DL.sua_web;
		g.innerHTML = '<div class="kk-nuoc-tieu">Đồ uống · ' + ds.length + " món" + (tat ? " · " + tat + " đang tắt web" : "") + "</div>"
			+ '<div class="kk-nuoc-phu">Không đếm số. Tắt "Bán trên web" khi hết nguyên liệu: món ẩn khỏi tab Tại quầy và không gọi tại bàn được tới hết hôm nay, ở mọi quầy; sáng mai tự bán lại.'
			+ (sua ? "" : " Chỉ đổi được ở ngày hôm nay.") + "</div>"
			+ ds.map(function (x) {
				var bat = !!x.ban_web;
				return '<div class="kk-nuoc-dong">' + anhMon(x.hinh)
					+ '<div class="t">' + h(x.ten) + "<small>" + h(x.nhom) + " · " + Number(x.gia || 0).toLocaleString("vi-VN") + " đ</small></div>"
					+ '<button data-nuoc="' + h(x.ma_hang) + '" data-bat="' + (bat ? 1 : 0) + '"' + (bat ? "" : ' class="tat"')
					+ (sua ? "" : " disabled") + ">" + (bat ? "Bán trên web" : "Đang tắt web") + "</button></div>";
			}).join("");
	}

	function khoaO(s) { return s.ma + "|" + s.truong; }
	function ve() {
		var g = document.getElementById("kk-luoi"), dangGo = document.getElementById("kk-inp");
		/* Ô trước lưu xong lúc người ta đang gõ ô này: đừng vẽ lại, vẽ là mất số đang gõ. Gõ xong ô này bảng tự vẽ. */
		if (DL && DANG_SUA && dangGo && document.activeElement === dangGo && dangGo.getAttribute("data-cua") === khoaO(DANG_SUA)) return;
		veNuoc();
		if (!DL) { g.innerHTML = ""; return; }
		document.getElementById("kk-phu").textContent =
			(DL.tinh_trang === "Da chot" ? "Ngày này đã chốt sổ" : "Đang bán")
			+ (DL.dong.some(function (d) { return d.an_con; }) ? " · Số Còn hiện sau khi đếm từng món" : "");
		var daChot = DL.tinh_trang === "Da chot";
		document.getElementById("kk-dachot").style.display = DL.sua_duoc ? "none" : "";
		document.getElementById("kk-them").style.display = DL.sua_duoc ? "" : "none";
		document.getElementById("kk-chot").style.display = DL.sua_duoc ? "" : "none";
		document.getElementById("kk-mo-lai").style.display = daChot ? "" : "none";
		var nutDem = document.getElementById("kk-dem");
		if (nutDem) nutDem.textContent = DL.sua_duoc ? "Đếm bánh" : "Xem số đếm";
		veHoi();
		if (!DL.dong.length) {
			g.innerHTML = '<div class="kb-trong">Bảng của ngày này chưa có dòng nào.<br>'
				+ 'Bấm "Thêm mã" để đưa món vào bảng, hoặc cứ bán bình thường - '
				+ 'máy tự thêm dòng cho bánh ngay khi có hoá đơn đầu tiên.</div>';
			return;
		}
		var sua = !!DL.sua_duoc, x = "";
		var kq = KB_LOC.loc(DL.dong, LOC_KK, TT_KK);
		KB_LOC.veThanh("kk-loc", LOC_KK, kq, DL.dong.length, TT_KK, doiLocKK);
		if (!kq.ds.length) { g.innerHTML = KB_LOC.rong(DL.dong.length); return; }
		/* Gom theo nhom banh, trong nhom giu dung thu tu may chu tra ve. */
		KB_LOC.chiaNhom(kq.ds).forEach(function (nh) {
		x += KB_LOC.tieuDe(nh.ten, nh.ds.length);
		nh.ds.forEach(function (d) {
			/* v1249: thẻ quầy cùng khuôn thẻ của Sales: tên trước, số Còn to kèm phép tính, rồi ô sửa, đợt nhập, kiểm tay. */
			x += '<div class="kb-the"><div class="kb-ten">' + anhMon(d.hinh)
				+ '<div class="kb-tenchu"><span>' + h(d.ten_banh || d.ma_hang) + "</span><b>" + h(d.ma_hang) + "</b></div>"
				+ (sua && !d.an_con && !d.ton_dau && !d.tong_nhap && !d.da_ban && !d.hong && !d.dieu_chinh
					? '<button type="button" class="kb-web" data-xoa="' + h(d.ma_hang) + '">Xoá dòng</button>' : "") + "</div>"
				/* Dòng máy tự thêm vì có bán ra mà chưa ai khai tồn: màn tính tiền chưa vẽ chip còn/hết cho món này. */
				+ (d.theo_doi ? "" : '<div class="kb-tts"><span class="kk-chuakhai">chưa khai tồn</span></div>')
				+ '<div class="kb-khoi kb-k-quay"><div class="kb-ban-hang">'
				/* Từ 20:00 món chưa đếm: máy chủ không gửi số Còn và Đã bán xuống (kiem_kho.an_con). */
				+ o(d, "co_the_ban", "CÒN", d.an_con ? "" : d.co_the_ban, false, "kb-ban con " + (d.co_the_ban < 0 ? "am" : d.co_the_ban ? "duong" : ""))
				+ '<div class="kb-phep">' + phepQuay(d) + '</div></div><div class="kb-so kb-l4 kk-ton">'
				+ o(d, "ton_dau", "Tồn đầu", d.ton_dau, sua) + o(d, "da_ban", "Đã bán", d.an_con ? "" : d.da_ban, false)
				+ o(d, "hong", "Hỏng", d.hong, sua) + o(d, "dieu_chinh", "Điều chỉnh", d.dieu_chinh, sua)
				+ '</div><div class="kb-kt kk-dot">Nhập trong ngày</div><div class="kb-so kk-nhap">'
				+ d.nhap.map(function (n, i) { return o(d, "nhap_" + (i + 1), "Đợt " + (i + 1), n, sua, n ? "" : "khong"); }).join("")
				/* v1200: bấm ô này mở tấm Đếm bánh đúng món, không gõ tại chỗ cạnh ô CÒN nữa. */
				+ '</div></div><div class="kk-kiem">'
				+ o(d, "kiem_tay", "Kiểm tay", d.da_kiem ? d.kiem_tay : sua ? "Đếm món này" : "Chưa đếm", sua, d.da_kiem ? "" : "chuakiem")
				+ (d.da_kiem ? o(d, "lech", "Lệch", d.lech, false, "lech" + (d.lech ? " co" : "")) : "")
				+ "</div>" + ghiDong(d) + "</div>";
		});
		});
		g.innerHTML = x;
		ganInput();
	}

	/* Phép tính ra số Còn, cùng công thức co_the_ban của máy chủ; chỉ ghi phần khác 0. */
	function phepQuay(d) {
		if (d.an_con) return DL.sua_duoc ? "Đếm món này xong thì hiện số Còn." : "Món này chưa đếm.";
		var c = "Tồn đầu " + (d.ton_dau || 0) + " + nhập " + (d.tong_nhap || 0) + " - đã bán " + (d.da_ban || 0);
		if (d.hong) c += " - hỏng " + d.hong;
		if (d.dieu_chinh) c += (d.dieu_chinh > 0 ? " + " : " - ") + "điều chỉnh " + Math.abs(d.dieu_chinh);
		return c;
	}

	/* v1200: đợt nào lấy từ sổ Nhận bánh, và món đếm xong còn bán tiếp mấy cái. */
	function ghiDong(d) {
		var c = [];
		if ((d.tu_nhan || []).length) c.push(d.tu_nhan.map(function (k) { return "Đợt " + k.slice(5); }).join(", ") + " lấy từ Nhận bánh");
		if (d.da_kiem && d.dem_luc) c.push("Đếm lúc " + d.dem_luc + (d.sau_dem ? ", sau đó bán thêm " + d.sau_dem : ""));
		return c.length ? '<div class="kk-ghi">' + h(c.join(". ")) + ".</div>" : "";
	}

	/* v1200: đợt bên Nhận bánh mà quầy đã gõ tay một đợt trước đó. Máy không đoán, hỏi một lần. */
	function veHoi() {
		var g = document.getElementById("kk-hoi"), x = "";
		if (!g) return;
		if (DL && DL.sua_duoc) DL.dong.forEach(function (d) {
			(d.cho_tra_loi || []).forEach(function (c) {
				x += '<div class="kk-hoi-dong"><div>Nhận bánh đợt ' + c.dot + " ghi " + c.so + " cái <b>" + h(d.ten_banh) + "</b>. Quầy đã gõ tay một đợt. Có phải cùng một chuyến?</div><div>";
				(d.nhap || []).forEach(function (n, i) {
					var o2 = "nhap_" + (i + 1);
					if (n && (d.tu_nhan || []).indexOf(o2) < 0)
						x += '<button type="button" data-chuyen="' + h(d.ma_hang) + '" data-dot="' + c.dot + '" data-o="' + o2 + '">Cùng chuyến Đợt ' + (i + 1) + " (" + n + ")</button>";
				});
				x += '<button type="button" data-chuyen="' + h(d.ma_hang) + '" data-dot="' + c.dot + '" data-o="">Chuyến khác, cộng thêm</button></div></div>';
			});
		});
		if (g.__chu !== x) { g.innerHTML = x; g.__chu = x; }
	}
	function moDem(ma) { window.DEM_BANH.mo(DIEM_CHON, NGAY, ma || "", function () { nhacMonSan(); tai(); }); }

	function ganInput() {
		var inp = document.getElementById("kk-inp");
		if (!inp) return;
		inp.focus(); inp.select();
		var hen = null;
		var hoan = function () { if (hen) { clearTimeout(hen); hen = null; } };
		inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); hoan(); luu(); } });
		inp.addEventListener("input", function () { hoan(); hen = setTimeout(function () { hen = null; luu(); }, 3000); });
		inp.addEventListener("change", function () { hoan(); luu(); });
		inp.addEventListener("blur", function () { hoan(); luu(); });
	}

	function luu() {
		if (!DANG_SUA) return;
		var inp = document.getElementById("kk-inp");
		if (!inp || inp.getAttribute("data-cua") !== khoaO(DANG_SUA)) return;
		var gt = inp.value;
		var s = DANG_SUA; DANG_SUA = null;
		API("luu_o", { diem: DIEM_CHON, ngay: NGAY, ma_hang: s.ma, truong: s.truong, gia_tri: gt })
			.then(function (m) { nhacMonSan(); return Promise.resolve(tai()).then(function () { if (m && m.dem_lai) bao("Mã " + s.ma + " có thêm bánh sau lúc đếm. Số đếm cũ đã bỏ, bấm Đếm bánh để đếm lại món này."); }); })
			.catch(function (e) { bao(loiKK(e), true); tai(); });
	}

	function chotThat(dongY) {
		API("chot", { diem: DIEM_CHON, ngay: NGAY, dong_y_som: dongY ? 1 : 0 })
			.then(function (r) {
				/* May thay bam som hon gio dong cua thi hoi lai mot lan chu
				   khong chan: co ngay tiem dong som, co ngay kiem so luc trua
				   vi doi ca. */
				if (r && r.hoi_lai) {
					if (confirm(sachKK(r.cau_hoi))) return chotThat(1);
					return;
				}
				bao("Đã chốt. Tồn đã chuyển sang ngày mai.");
				return tai();
			})
			.catch(function (e) { bao(loiKK(e), true); });
	}

	/* ------------------------------------------------------- them ma */

	function an_them() {
		var hop = document.getElementById("kk-them-hop");
		if (hop) { hop.style.display = "none"; document.getElementById("kk-goiy").innerHTML = ""; }
	}

	function goiY() {
		var tu = document.getElementById("kk-tim").value;
		var g = document.getElementById("kk-goiy");
		if (String(tu || "").trim().length < 2) { g.innerHTML = ""; return; }
		API("tim_mon", { diem: DIEM_CHON, ngay: NGAY, tu_khoa: tu }).then(function (ds) {
			if (!ds || !ds.length) { g.innerHTML = '<div class="kb-phu">Không tìm thấy mã nào.</div>'; return; }
			g.innerHTML = ds.map(function (d) {
				return '<button data-them="' + h(d.ma_hang) + '">' + anhMon(d.hinh)
					+ "<span><b>" + h(d.ma_hang) + "</b> · " + h(d.ten_banh) + "</span></button>";
			}).join("");
		}).catch(function (e) { bao(loiKK(e), true); });
	}

	/* ------------------------------------------------------ su kien */

	function ganSuKien() {
		/* Safari iPhone chạm ô khác, chip ngày, tab khác mà ô đang gõ chưa mất con trỏ: lưu đúng ngày, đúng quầy trước đã. */
		document.addEventListener("click", function (ev) { var i = document.getElementById("kk-inp"); if (i && ev.target !== i) luu(); }, true);
		var nTai = document.getElementById("kb-tai");
		if (nTai) nTai.addEventListener("click", function () { if (DIEM_CHON) { bao("Đã tải lại số"); tai(); } });
		document.getElementById("kb-tabs").addEventListener("click", function (ev) {
			var n = ev.target.closest("button[data-diem]");
			if (n) chonTab(n.getAttribute("data-diem"));
		});
		document.getElementById("kk-chips").addEventListener("click", function (ev) {
			var n = ev.target.closest("button[data-ngay]");
			if (!n) return;
			NGAY = n.getAttribute("data-ngay"); DANG_SUA = null; veChips(); tai();
		});
		document.getElementById("kk-luoi").addEventListener("click", function (ev) {
			if (ev.target.closest("[data-boloc]")) {
				LOC_KK = { tim: "", nhom: "", tt: "" };
				var oT = document.getElementById("kk-loc-tim");
				if (oT) oT.value = "";
				ve();
				return;
			}
			var xo = ev.target.closest("button[data-xoa]");
			if (xo) {
				var ma = xo.getAttribute("data-xoa");
				API("xoa_dong", { diem: DIEM_CHON, ngay: NGAY, ma_hang: ma })
					.then(function () { bao("Đã xoá " + ma); return tai(); })
					.catch(function (e) { bao(loiKK(e), true); });
				return;
			}
			var n = ev.target.closest(".kb-o.sua");
			if (!n || !DL || !DL.sua_duoc) return;
			if (n.getAttribute("data-truong") === "kiem_tay") { moDem(n.getAttribute("data-ma")); return; }
			var moi = { ma: n.getAttribute("data-ma"), truong: n.getAttribute("data-truong") };
			DANG_SUA = moi;
			ve();
		});
		var nuoc = document.getElementById("kk-nuoc");
		if (nuoc) nuoc.addEventListener("click", function (ev) {
			var n = ev.target.closest("[data-nuoc]");
			if (!n || n.disabled) return;
			var ma = n.getAttribute("data-nuoc"), dangBat = n.getAttribute("data-bat") === "1";
			n.disabled = true;
			API("ban_web_do_uong", { diem: DIEM_CHON, ma_hang: ma, bat: dangBat ? 0 : 1, ngay: NGAY })
				.then(function () { bao(dangBat ? "Đã tắt bán web tới hết hôm nay" : "Đã bật bán web"); return tai(); })
				.catch(function (e) { n.disabled = false; bao(loiKK(e), true); });
		});
		var nutDem = document.getElementById("kk-dem");
		if (nutDem) nutDem.onclick = function () { moDem(""); };
		var oHoi = document.getElementById("kk-hoi");
		if (oHoi) oHoi.addEventListener("click", function (ev) {
			var n = ev.target.closest("button[data-chuyen]");
			if (!n || n.disabled) return;
			n.disabled = true;
			window.DEM_BANH.traLoi(DIEM_CHON, NGAY, n.getAttribute("data-chuyen"), n.getAttribute("data-dot"), n.getAttribute("data-o"))
				.then(function () { bao("Đã ghi nhận chuyến bánh."); return tai(); })
				.catch(function (e) { n.disabled = false; bao(loiKK(e), true); });
		});
		document.getElementById("kk-them").onclick = function () {
			var hop = document.getElementById("kk-them-hop");
			var mo = hop.style.display === "none";
			hop.style.display = mo ? "" : "none";
			if (mo) { document.getElementById("kk-tim").value = ""; document.getElementById("kk-goiy").innerHTML = ""; document.getElementById("kk-tim").focus(); }
		};
		document.getElementById("kk-tim").addEventListener("input", function () {
			if (HEN_TIM) clearTimeout(HEN_TIM);
			HEN_TIM = setTimeout(goiY, 300);
		});
		document.getElementById("kk-goiy").addEventListener("click", function (ev) {
			var n = ev.target.closest("button[data-them]");
			if (!n) return;
			API("them_dong", { diem: DIEM_CHON, ngay: NGAY, ma_hang: n.getAttribute("data-them") })
				.then(function () { an_them(); bao("Đã thêm vào bảng"); return tai(); })
				.catch(function (e) { bao(loiKK(e), true); });
		});
		document.getElementById("kk-chot").onclick = function () {
			var diem = DIEM_CHON, ngay = NGAY;
			window.DEM_BANH.hoiChot(diem, ngay, "Chốt sổ ngày này? Số còn lại sẽ chuyển thành tồn đầu ngày mai.", function () {
				if (diem === DIEM_CHON && ngay === NGAY) chotThat(0);
			});
		};
		/* Nut mo lai chi hien khi ngay do da chot. Ngay 02/09/2026 quay
		   District 1 bam Chot ngay luc giua buoi va bang khoa cung toi nua
		   dem vi khong co duong mo lai. */
		document.getElementById("kk-mo-lai").onclick = function () {
			if (!confirm("Mở lại ngày này để sửa tiếp?\n\n"
				+ "Tồn đầu ngày mai vẫn giữ số của lần chốt trước. Sửa xong nhớ bấm "
				+ "Chốt ngày lại thì số mới mới chạy sang.")) return;
			API("mo_lai", { diem: DIEM_CHON, ngay: NGAY })
				.then(function (r) { bao((r && r.nhac) || "Đã mở lại ngày này."); return tai(); })
				.catch(function (e) { bao(loiKK(e), true); });
		};
	}

	function moTamDem(lan) {
		/* v1334: tab quầy có nút Đếm bánh riêng, trước đây chỉ tìm nút của tab Sales nên link của quầy không mở được tấm. */
		var n = document.getElementById(DIEM_CHON ? "kk-dem" : "kb-dem");
		if (n && n.offsetParent && (!DIEM_CHON || NGAY)) return n.click();
		if (lan > 0) setTimeout(function () { moTamDem(lan - 1); }, 300);
	}

	function boot() {
		if (!document.getElementById("kb-tabs")) return;
		API("diem_ds").then(function (ds) {
			DIEM = ds || [];
			if (!DIEM.length) { document.getElementById("kb-tabs").style.display = "none"; nhacMonSan(); return; }
			ganSuKien();
			var cu = "";
			try { cu = sessionStorage.getItem("kk_tab") || ""; } catch (e) {}
			/* v1074: chuông Món trên sàn mở thẳng tab của cửa hàng; SALES là tab Kiểm bánh ngày. */
			var link = /[?&]diem=(\w+)/.exec((window.location && window.location.search) || "");
			if (link) cu = link[1];
			if (cu && !DIEM.filter(function (d) { return d.ma === cu; }).length) cu = "";
			/* v1334: về sau 0 giờ thì việc đếm vẫn là tủ của ngày vào ca. */
			var lNgay = /[?&]ngay=(\d{4}-\d{2}-\d{2})(?:&|$)/.exec((window.location && window.location.search) || "");
			if (lNgay && link) NGAY = lNgay[1];
			chonTab(cu);
			/* v1229: việc "đếm lại bánh mùa" mở thẳng tấm Đếm bánh, không bắt tìm nút. */
			if (/[?&]dem=1(?:&|$)/.test((window.location && window.location.search) || "")) moTamDem(20);
			if (NHIP) clearInterval(NHIP);
			NHIP = setInterval(function () {
				if (DIEM_CHON && !DANG_SUA && document.visibilityState === "visible") tai();
			}, 60000);
		}).catch(function () {
			var g = document.getElementById("kb-tabs");
			if (g) g.style.display = "none";
			nhacMonSan();
		});
	}

	if (document.readyState === "complete") boot();
	else window.addEventListener("load", boot);
})();

/* ------------------------------------------------------------------
   v1200 Tấm Đếm bánh. Màn con của Kiểm bánh: đếm tủ cuối ngày, dùng chung cho tab Sales và
   từng quầy. Đếm KÍN: món chưa đếm không có số máy nào trên màn; ghi số xong mới biết khớp
   hay lệch. Trước đó ô Kiểm tay nằm cạnh ô CÒN nên người đếm chép lại số máy.
   Ô đang gõ không bao giờ bị vẽ lại: sau mỗi lần lưu chỉ thay dòng kết quả dưới món.
   ------------------------------------------------------------------ */
window.DEM_BANH = (function () {
	var DIEM = "", NGAY = "", DL = null, GO = {}, MAY = {}, LOC = "", TIM = "", LOP = null, XONG = null, DANG = {}, CHO = {}, HANG = Promise.resolve();
	/* LAN: số thứ tự lần mở tấm. LY: số lý do đang lưu. HONG: vừa có lần lưu hỏng. DOI: đang chờ lưu xong để đóng. */
	var LAN = 0, LY = 0, HONG = 0, DOI = 0;
	/* MOT: mã món đang đếm riêng (mở từ ô của món đó trên bảng). NEO: món người đếm vừa chạm, vẽ lại thì đứng yên. */
	var MOT = "", NEO = "";
	/* KHAY: các ảnh khay đã đọc của lần mở này. KD: số máy đang điền theo các khay, để biết ô nào người đếm đã tự sửa. */
	/* LDMO: món lệch đang mở hàng nút lý do. */
	var LDMO = {};
	var KHAY = [], KD = {}, KHAY_TOI_DA = 6, BAN_ANH = 0;
	var LOC_DS = [["", "Tất cả"], ["chua", "Chưa đếm"], ["khop", "Khớp"], ["lech", "Lệch"]];

	function h(t) {
		return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
			return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
		});
	}
	function ngayVN(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4); }
	function maCSRF() { var t = window.csrf_token || (window.frappe && window.frappe.csrf_token); return t && t !== "None" ? t : ""; }
	function dau(json) {
		var d = { "Accept": "application/json" };
		if (json) d["Content-Type"] = "application/json";
		if (maCSRF()) d["X-Frappe-CSRF-Token"] = maCSRF();
		return d;
	}
	function doc(r) {
		if (r.status === 401) { location.href = "/login?redirect-to=/kiem-banh"; throw new Error("login"); }
		return r.json().catch(function () { return {}; }).then(function (j) {
			if (r.ok) return j.message;
			var loi = "";
			try { loi = JSON.parse(JSON.parse(j._server_messages)[0]).message; } catch (e) {}
			throw new Error(loi || (r.status === 403 ? "Tài khoản này chưa có quyền ghi số đếm." : "Máy chủ đang trục trặc. Lát nữa thử lại."));
		});
	}
	function goi(m, b) {
		return fetch("/api/method/" + (m.indexOf(".") < 0 ? "vagabond.kiem_cuoi_ngay." : "") + m, { method: "POST", headers: dau(1), credentials: "same-origin", body: JSON.stringify(b) }).then(doc);
	}
	/* Chụp điểm, ngày và lần mở NGAY LÚC BẤM. Việc chạy sau (xếp hàng lưu, chờ ảnh) dùng đúng phạm vi này,
	   câu trả lời của tấm đã đóng thì con() là false và bị bỏ. */
	function phamVi() {
		var d = DIEM, n = NGAY, lan = LAN;
		return { diem: d, ngay: n, con: function () { return lan === LAN && !!LOP; },
			goi: function (m, b) { return goi(m, Object.assign({ diem: d, ngay: n }, b || {})); } };
	}
	function loi(e) {
		var x = String((e && e.message) || "").replace(/<[^>]*>/g, "");
		if (/Failed to fetch|NetworkError|Load failed/i.test(x)) return "Không nối được máy chủ. Kiểm tra mạng rồi thử lại, số vừa gõ vẫn còn trên màn.";
		return x || "Chưa lưu được. Lát nữa thử lại.";
	}
	function el(id) { return document.getElementById(id); }
	function bao(t, xau) { var o = el("db-bao"); if (o) { o.textContent = t || ""; o.className = "db-bao" + (xau ? " loi" : ""); } }
	function mon(ma) { return DL.dong.filter(function (x) { return x.ma === ma; })[0]; }
	function tt(x) { return !x.ket ? "chua" : x.ket.lech || x.ket.cho ? "lech" : "khop"; }
	function phaiDem() { return DL.dong.filter(function (x) { return x.co; }); }

	/* Số đang gõ của một món: đủ ô thì trả {ô: số}, còn thiếu thì null, xoá trắng hết thì "". */
	function soGo(x) {
		var go = GO[x.ma] || {}, so = {}, trong = 0;
		x.lo.forEach(function (l) {
			var v = go[l.o] !== undefined ? go[l.o] : (l.so == null ? "" : String(l.so));
			if (v === "") trong++; else so[l.o] = v;
		});
		return trong === x.lo.length ? "" : trong ? null : so;
	}

	/* ------------------------------------------------ vẽ */
	function chuKet(x) {
		var k = x.ket;
		if (!k && !DANG[x.ma] && !CHO[x.ma] && (KD[x.ma] || nghiKhay(x.ma).so)) return '<span class="vang">' + h(chuKhay(x)) + "</span>";
		if (!k) return DANG[x.ma] ? "Đang lưu..." : CHO[x.ma] ? '<span class="do">' + h(CHO[x.ma]) + "</span>" : (MAY[x.ma] ? '<span class="vang">Máy đọc từ ảnh. Xem lại rồi bấm Lưu.</span>' : "");
		var ai = " · " + h(k.luc + (k.boi ? " " + k.boi : "")), sau = k.sau ? " · sau đó đã đi " + k.sau : "";
		var loiLuu = CHO[x.ma] ? '<span class="do">' + h(CHO[x.ma]) + "</span>" : "";
		/* v1229 bánh mùa: số cộng từ quầy, số còn bán theo lần đếm. */
		sau += (k.con_ban == null ? "" : k.con_ban < 0 ? " · đơn đã nhận nhiều hơn số đếm " + (-k.con_ban) + " cái" : " · còn bán " + k.con_ban) + (k.phu ? "<br>" + h(k.phu) : "");
		/* Lần đếm đầu của bánh mùa trước: chưa có số máy đáng tin nên không so. */
		if (!k.lech && !k.cho) return loiLuu + '<span class="xanh">' + (k.dau ? "Đếm được " + k.dem : "Khớp") + "</span>" + ai + sau;
		/* Lần đếm cũ lệch hẳn, lưu từ trước v1368: chưa vào số, đếm lại là xong. */
		if (k.cho) return loiLuu + '<span class="vang">Đếm được ' + k.dem + ", chưa được tính. Đếm lại rồi lưu</span>" + ai + sau;
		var ly = DL.ly_do.filter(function (l) { return l.k === k.ly_do; })[0], mo = !!LDMO[x.ma];
		return loiLuu + '<span class="do">' + (k.lech > 0 ? "Dư " : "Thiếu ") + Math.abs(k.lech) + "</span> (máy " + k.may + ", đếm " + k.dem + ")" + ai + sau
			+ '<div class="db-lydo"><button type="button" data-molydo aria-expanded="' + mo + '">' + (ly ? "Lý do: " + h(ly.ten) : "Chọn lý do") + "</button></div>"
			+ (mo ? '<div class="db-lydo" role="group" aria-label="Lý do lệch">' + DL.ly_do.map(function (l) {
				return '<button type="button" data-lydo="' + h(l.k) + '" aria-pressed="' + (k.ly_do === l.k) + '"' + (k.ly_do === l.k ? ' class="on"' : "") + (DL.sua ? "" : " disabled") + ">" + h(l.ten) + "</button>";
			}).join("") + '<button type="button" class="xem" data-cho>Xem chỗ lệch</button></div><div class="db-cho"></div>' : "");
	}
	function veO(x, l) {
		var v = (GO[x.ma] || {})[l.o];
		if (v === undefined) v = l.so == null ? "" : l.so;
		return "<label>" + (l.nhan ? "<em>" + h(l.nhan) + "</em>" : "") + '<input type="text" inputmode="numeric" maxlength="4" autocomplete="off" placeholder="Đếm" data-o="' + h(l.o)
			+ '" value="' + h(v) + '" aria-label="' + h("Số đếm " + x.ten + " " + x.size + " " + l.nhan) + '"' + (DL.sua ? "" : " disabled") + "></label>";
	}
	function veMon(x) {
		return '<div class="db-mon' + (x.ket ? " dadem" : "") + '" data-mon="' + h(x.ma) + '"><div class="db-hang">' + (x.hinh ? '<img src="' + h(x.hinh) + '" loading="lazy" alt="">' : "<i></i>")
			+ '<div class="db-ten"><b>' + h(x.ten) + "</b>" + (x.size ? "<span>" + h(x.size) + "</span>" : "") + (x.mua && (MOT || !x.co) ? "<span>Đếm cả ở kho và bếp, không tính bánh ở quầy</span>" : "") + "</div>"
			+ '<div class="db-o' + (x.lo.length > 1 ? " nhieu" : "") + '">' + x.lo.map(function (l) { return veO(x, l); }).join("") + "</div>" + (DL.sua ? '<button type="button" class="db-hetmon" data-hetmon aria-label="' + h("Hết " + x.ten + " " + x.size + ", ghi 0") + '">Hết</button>' : "") + '</div><div class="db-kq" aria-live="polite">' + chuKet(x) + "</div></div>";
	}
	function khongDau(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d"); }
	function dangXem() {
		if (MOT) return DL.dong.filter(function (x) { return x.ma === MOT; });
		var tu = khongDau(TIM);
		return DL.dong.filter(function (x) { return (!LOC || (LOC === "khay" ? coKhay(x.ma) : tt(x) === LOC)) && (!tu || khongDau(x.ma + " " + x.ten + " " + x.size).indexOf(tu) >= 0); });
	}
	function veDau() {
		var ds = phaiDem(), dem = { "": ds.length, chua: 0, khop: 0, lech: 0 };
		ds.forEach(function (x) { dem[tt(x)]++; });
		LOP.className = MOT ? "mot" : KHAY.length ? "khay" : "";
		dem.khay = DL.dong.filter(function (x) { return coKhay(x.ma); }).length;
		veNut(el("db-loc"), (dem.khay ? [["khay", "Từ ảnh khay"]] : []).concat(LOC_DS).map(function (l) { return { k: 'data-loc="' + l[0] + '"', chu: l[1] + " " + dem[l[0]], on: LOC === l[0] }; }));
		var tien = el("db-tien");
		if (tien) { tien.querySelector("b").textContent = "Đã đếm " + (ds.length - dem.chua) + "/" + ds.length; tien.querySelector("i").setAttribute("style", "--pt:" + (ds.length ? Math.round((ds.length - dem.chua) * 100 / ds.length) : 0) + "%"); }
		/* Ghi 0 hàng loạt chỉ mời khi đã thật sự bắt đầu đếm: tối 02/01/2027 cả danh sách bị ghi 0 trong một phút. */
		var n = choLuu().length, chua = dem.chua < ds.length ? conHet().length : 0, ke = MOT && DL.sua ? monKe() : null, nut = [];
		if (DL.sua && n) nut.push({ k: 'class="chinh" data-luuhet', chu: "Lưu " + n + " món" });
		if (ke) nut.push({ k: 'class="chinh" data-ke', chu: "Đếm tiếp: " + ke.ten + (ke.size ? " " + ke.size : "") });
		if (MOT) nut.push({ k: "data-tatca", chu: "Xem cả danh sách (" + ds.length + ")" });
		else if (DL.sua && !n && chua) nut.push({ k: "data-het", chu: "Còn " + chua + " món trong tủ chưa đếm: đều hết" });
		el("db-day").style.display = nut.length ? "" : "none";
		veNut(el("db-day"), nut);
	}
	/* Bấm một nút ngay sau khi gõ số: ô mất con trỏ, số được lưu và hàng nút vẽ lại giữa lúc ngón tay đang nhấn.
	   Thay nút lúc đó thì cú bấm rơi vào khoảng không, nên cùng bộ nút thì chỉ đổi chữ. */
	function veNut(o, ds) {
		var khoa = ds.map(function (n) { return n.k; }).join("|");
		if (o.__khoa !== khoa) { o.innerHTML = ds.map(function (n) { return '<button type="button" ' + n.k + "></button>"; }).join(""); o.__khoa = khoa; }
		ds.forEach(function (n, i) {
			var b = o.children[i];
			if (b.textContent !== n.chu) b.textContent = n.chu;
			if (n.on !== undefined) { b.className = n.on ? "on" : ""; b.setAttribute("aria-pressed", String(n.on)); }
		});
	}
	/* Việc còn sót ở món vừa rời đi: chưa lưu được, hoặc lệch mà chưa chọn lý do. */
	function cauSot(x) {
		if (!x) return "";
		var ten = x.ten + (x.size ? " " + x.size : "") + ": ";
		if (CHO[x.ma]) return ten + CHO[x.ma].trim();
		return x.ket && x.ket.lech && !x.ket.ly_do ? ten + "máy " + x.ket.may + ", đếm " + x.ket.dem + ". Bấm Xem cả danh sách, chọn Lệch để ghi lý do." : "";
	}
	/* Món chưa đếm kế tiếp theo thứ tự danh sách, hết thì vòng lại từ đầu. */
	function monKe() {
		var ds = conTrong().filter(function (x) { return x.ma !== MOT; }), vt = DL.dong.indexOf(mon(MOT));
		return ds.filter(function (x) { return DL.dong.indexOf(x) > vt; })[0] || ds[0] || null;
	}
	function nutMon(ma) { return Array.prototype.filter.call(el("db-ds").querySelectorAll("[data-mon]"), function (n) { return n.getAttribute("data-mon") === ma; })[0]; }
	function vaoO(ma) { var i = nutMon(ma) && nutMon(ma).querySelector("input"); if (i && !i.disabled) i.focus(); }
	/* Vẽ lại mà món đang nhìn đứng nguyên chỗ: dòng kết quả hiện ra ở món trên không đẩy món dưới chạy khỏi ngón tay. */
	function giuCho(viec) {
		var o = el("db-ds"), n = null, y = 0;
		if (o.getBoundingClientRect) {
			var k = o.getBoundingClientRect(), thay = function (x) { var v = x && x.getBoundingClientRect(); return v && v.height && v.bottom > k.top && v.top < k.bottom; };
			n = NEO && nutMon(NEO);
			if (!thay(n)) n = Array.prototype.filter.call(o.querySelectorAll("[data-mon]"), thay)[0];
			if (n) y = n.getBoundingClientRect().top;
		}
		viec();
		if (n) o.scrollTop += n.getBoundingClientRect().top - y;
	}
	/* Bánh mùa nằm cả ở kho, bếp nên tách hẳn khỏi bánh trong tủ, không để lẫn một danh sách. */
	function veNhom(ds, ten, dan, lop) {
		return ds.length ? '<div class="db-nhom' + lop + '">' + ten + " <span>" + ds.length + " món" + (dan ? ", " + dan : "") + "</span></div>" + ds.map(veMon).join("") : "";
	}
	function veDs() {
		var ds = dangXem(), chinh = ds.filter(function (x) { return x.co; }), phu = ds.filter(function (x) { return !x.co; }), o = el("db-ds");
		if (MOT) { o.innerHTML = ds.map(veMon).join(""); return; }
		var moPhu = !!TIM || !!(o.querySelector("details") || {}).open;
		o.innerHTML = (chinh.length ? veNhom(chinh.filter(function (x) { return !x.mua; }), "Bánh trong tủ", "", "") + veNhom(chinh.filter(function (x) { return x.mua; }), "Bánh mùa", "gồm kho và bếp, không tính quầy", " mua") : '<div class="db-rong">' + (DL.dong.length ? (LOC || TIM ? "Không có món nào khớp bộ lọc này." : "Hôm nay chưa món nào có số trong bảng.") : "Bảng của ngày này chưa có món nào. Thêm mã hoặc ghi đợt nhận trước rồi đếm.") + "</div>")
			+ (phu.length ? "<details" + (moPhu ? " open" : "") + "><summary>Món không có số hôm nay (" + phu.length + ")</summary>" + phu.map(veMon).join("") + "</details>" : "");
	}
	/* Sau khi lưu: chỉ thay dòng kết quả, và ô nào không ai đang gõ. */
	function capNhat() { if (LOP) giuCho(thayKetQua); }
	function thayKetQua() {
		veDau();
		Array.prototype.forEach.call(el("db-ds").querySelectorAll("[data-mon]"), function (n) {
			var x = mon(n.getAttribute("data-mon"));
			if (!x) return;
			n.classList[x.ket ? "add" : "remove"]("dadem");
			var kq = n.querySelector(".db-kq"), moi = chuKet(x);
			if (kq.__chu !== moi) { kq.innerHTML = moi; kq.__chu = moi; }
			Array.prototype.forEach.call(n.querySelectorAll("[data-o]"), function (i) {
				var l = x.lo.filter(function (y) { return y.o === i.getAttribute("data-o"); })[0];
				if (!l || i === document.activeElement || (GO[x.ma] || {})[l.o] !== undefined) return;
				i.value = l.so == null ? "" : l.so;
			});
		});
	}

	/* ------------------------------------------------ lưu */
	function choLuu() { return DL.dong.filter(function (x) { return GO[x.ma] && soGo(x) && !DANG[x.ma]; }); }
	function conTrong() { return phaiDem().filter(function (x) { return !x.ket && !GO[x.ma] && !DANG[x.ma]; }); }
	/* Món ảnh khay có thấy mà người chưa ghi số thì không được ghi 0 hàng loạt. */
	function conHet() { return conTrong().filter(function (x) { return !x.mua && !coKhay(x.ma); }); }
	function dienO(x) {
		var n = nutMon(x.ma);
		if (n) Array.prototype.forEach.call(n.querySelectorAll("[data-o]"), function (i) { i.value = GO[x.ma][i.getAttribute("data-o")]; });
	}
	function luuMon(ds, het) {
		var gui = [], giu = {};
		ds.forEach(function (x) {
			var so = het ? {} : soGo(x);
			/* Số 0 cũng là số đang gõ cho tới khi máy chủ nhận: lưu hỏng thì ô còn 0, còn nút Lưu, đóng tấm còn hỏi. */
			if (het) { GO[x.ma] = {}; x.lo.forEach(function (l) { so[l.o] = 0; GO[x.ma][l.o] = "0"; }); dienO(x); }
			if (so === null) return;
			gui.push({ ma: x.ma, so: so || null }); giu[x.ma] = JSON.stringify(GO[x.ma] || {}); DANG[x.ma] = 1; delete CHO[x.ma];
		});
		if (!gui.length) return Promise.resolve();
		var pv = phamVi();
		capNhat();
		/* Lưu lần lượt: câu trả lời của lần trước không đè lên số của lần sau. */
		HANG = HANG.then(function () { return guiDem(pv, gui, giu); });
		return HANG;
	}
	/* Một câu cho chính người đếm, xác nhận là vào số, không chờ ai khác. Không nói số hệ thống để khỏi chép theo. */
	function hoiLech(ds) {
		return window.confirm(ds.map(function (x) { return x.ten + ": đếm được " + x.dem + " cái"; }).join("\n") + "\nLệch hẳn so với hệ thống. Đếm đúng rồi thì bấm OK để lưu. Chưa chắc thì bấm Huỷ rồi đếm lại.");
	}
	function guiDem(pv, gui, giu) {
		return pv.goi("luu_dem", { dong: JSON.stringify(gui) }).then(function (m) {
			if (!pv.con()) return;
			/* Món lệch hẳn: máy chủ chưa ghi, hỏi lại đã. Người đếm vừa gõ số khác thì thôi hỏi, số mới lưu ở lần rời ô. */
			var hoi = (m.hoi || []).filter(function (x) { return JSON.stringify(GO[x.ma] || {}) === giu[x.ma]; }), cho = {};
			(m.hoi || []).forEach(function (x) { cho[x.ma] = 1; });
			if (hoi.length && hoiLech(hoi)) {
				var nua = gui.filter(function (g) { return hoi.some(function (x) { return x.ma === g.ma; }); }).map(function (g) { return { ma: g.ma, so: g.so, chac: 1 }; });
				hoi.forEach(function (x) { delete cho[x.ma]; });
				gui = gui.filter(function (g) { return !nua.some(function (x) { return x.ma === g.ma; }); });
			} else if (hoi.length) {
				HONG = 1;
				hoi.forEach(function (x) { CHO[x.ma] = "Chưa lưu. Đếm lại món này. "; });
			}
			gui.forEach(function (g) {
				delete DANG[g.ma];
				if (cho[g.ma]) return;
				delete MAY[g.ma]; delete KD[g.ma];
				/* Người đếm gõ tiếp trong lúc đang lưu thì giữ số mới, lưu ở lần rời ô sau. */
				if (JSON.stringify(GO[g.ma] || {}) === giu[g.ma]) delete GO[g.ma];
			});
			DL = m;
			capNhat();
			/* Đã sang món khác trước khi biết kết quả: món vừa rồi lệch thì nói ra, không để trôi mất. */
			var sai = MOT ? gui.map(function (g) { return g.ma === MOT ? "" : cauSot(mon(g.ma)); }).filter(Boolean)[0] : "";
			if (sai) bao(sai, true);
			return nua && guiDem(pv, nua, giu);
		}).catch(function (e) {
			if (!pv.con()) return;
			HONG = 1;
			gui.forEach(function (g) { delete DANG[g.ma]; CHO[g.ma] = "Chưa lưu. " + loi(e) + " "; });
			giuCho(function () { bao(MOT && gui.length === 1 && gui[0].ma !== MOT ? cauSot(mon(gui[0].ma)) : loi(e), true); });
			capNhat();
		});
	}
	function roiO(i) {
		var n = i.closest("[data-mon]"), x = n && mon(n.getAttribute("data-mon"));
		if (!x || !DL.sua || !GO[x.ma]) return;
		var so = soGo(x);
		if (so === null || (so === "" && !x.ket)) { if (so === "") { delete GO[x.ma]; delete MAY[x.ma]; } capNhat(); return; }
		if (x.ket && !x.ket.cho && so && x.lo.every(function (l) { return String(l.so) === String(Number(so[l.o])); })) { delete GO[x.ma]; return; }
		luuMon([x]);
	}

	/* ------------------------------------------------ chỗ lệch */
	function xemCho(n, x) {
		var o = n.querySelector(".db-cho");
		o.textContent = "Đang xem đơn, bill và sổ nhận...";
		phamVi().goi("cho_lech", { ma_hang: x.ma }).then(function (m) {
			o.innerHTML = (m.ds || []).length ? "<ul>" + m.ds.map(function (y) {
				return "<li>" + h(y.chu) + (y.don || []).map(function (d) {
					return ' <a href="/quan-ly-don-hang-dat-truoc?mo=' + encodeURIComponent(d.ma) + "&ngay=" + encodeURIComponent(d.ngay) + '">' + h(d.ma) + "</a>"
						+ (d.sl ? " (" + d.sl + " cái, hẹn " + ngayVN(d.ngay).slice(0, 5) + ")" : "") + (d.bo ? ' <button type="button" data-bogiu="' + h(d.bo) + '">Đã giao</button>' : "");
				}).join("") + "</li>";
			}).join("") + "</ul>" : "Máy chưa thấy chỗ nào đáng xem. Đếm lại một lần, rồi chọn lý do.";
		}).catch(function (e) { o.textContent = loi(e); });
	}

	/* ------------------------------------------------ in phiếu, chụp phiếu */
	function toPhieu() {
		var d = "", td = function (x) { return "<td>" + x + "</td>"; };
		phaiDem().forEach(function (x) {
			x.lo.forEach(function (l) { d += "<tr>" + td(h(x.ma)) + td(h(x.ten)) + td(h(x.size)) + td(h(l.nhan)) + "<td></td></tr>"; });
		});
		for (var i = 0; i < 5; i++) d += "<tr><td>&nbsp;</td><td></td><td></td><td></td><td></td></tr>";
		return '<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>PHIEU-DEM-' + h(DL.diem + "-" + NGAY) + "</title><style>"
			+ "@page{size:A4;margin:12mm}body{font:12pt Arial,sans-serif;color:#000;margin:0}h1{font-size:17pt;margin:0 0 4px}p{margin:0 0 8px}table{width:100%;border-collapse:collapse}"
			+ "th,td{border:1px solid #444;padding:6px;text-align:left;height:20px}th{background:#eee}thead{display:table-header-group}tr{page-break-inside:avoid}th:last-child{width:25mm}"
			+ "</style></head><body><h1>Phiếu đếm bánh " + h(DL.ten) + "</h1><p>Ngày " + ngayVN(NGAY) + ". Người đếm: ______________________ Giờ đếm: ____________</p>"
			+ "<p>Đếm bánh còn trong tủ, gồm cả bánh của khách chưa lấy. Hết thì ghi 0. Món chưa có tên thì ghi vào dòng trống.</p>"
			+ "<table><thead><tr><th>Mã</th><th>Tên món</th><th>Size</th><th>Ngày làm</th><th>Số đếm</th></tr></thead><tbody>" + d + "</tbody></table></body></html>";
	}
	function inPhieu() {
		var w = window.open("", "_blank");
		if (!w) { bao("Trình duyệt đang chặn cửa sổ in. Cho phép mở cửa sổ mới rồi bấm lại.", true); return; }
		w.document.write(toPhieu()); w.document.close(); w.focus();
		setTimeout(function () { w.print(); }, 300);
	}
	function nenAnh(tep, canh) {
		return new Promise(function (ok, hong) {
			var u = URL.createObjectURL(tep), im = new Image();
			im.onerror = function () { URL.revokeObjectURL(u); hong(new Error("Không mở được ảnh này. Chụp lại bằng máy ảnh.")); };
			im.onload = function () {
				var tl = Math.min(1, (canh || 2000) / Math.max(im.width, im.height)), c = document.createElement("canvas");
				c.width = Math.round(im.width * tl); c.height = Math.round(im.height * tl);
				c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
				URL.revokeObjectURL(u);
				c.toBlob(function (b) { b ? ok(b) : hong(new Error("Không nén được ảnh. Chụp lại.")); }, "image/jpeg", 0.85);
			};
			im.src = u;
		});
	}
	function taiAnh(tep, dauTen, pv, canh) {
		return nenAnh(tep, canh).then(function (b) {
			var f = new FormData();
			f.append("file", b, dauTen + "-" + pv.diem + "-" + pv.ngay + ".jpg"); f.append("is_private", "1");
			return fetch("/api/method/upload_file", { method: "POST", headers: dau(), credentials: "same-origin", body: f }).then(doc);
		}).then(function (f) { return f && f.file_url; });
	}
	/* Một lúc chỉ đọc một loại ảnh, hai nút chụp cùng khoá. */
	function khoaChup(ban) { BAN_ANH = ban; ["db-chup", "db-khay"].forEach(function (i) { var n = el(i); if (n) n.disabled = !!ban; }); }
	function chup(tep) {
		var pv = phamVi();
		khoaChup(1); bao("Máy đang đọc phiếu, chờ khoảng nửa phút...");
		return taiAnh(tep, "PHIEU-DEM", pv).then(function (u) { return pv.goi("doc_phieu", { anh: u }); }).then(function (m) {
			if (pv.con()) nhanAnh(m);
		}).catch(function (e) { if (pv.con()) bao(loi(e), true); }).then(function () { if (pv.con()) khoaChup(0); });
	}

	/* ------------------------------------------------ chụp khay bánh (v1316) */
	/* Mỗi ảnh một khay, đọc lần lượt, xong cả lượt mới điền. Chụp thêm khay thì cộng vào số máy đã điền. */
	function chupKhay(ds) {
		var pv = phamVi(), tep = Array.prototype.slice.call(ds || []), hong = [], trung = 0, moi = [];
		if (!tep.length || BAN_ANH) return Promise.resolve();
		if (tep.length > KHAY_TOI_DA) { bao("Mỗi lần chọn tối đa " + KHAY_TOI_DA + " ảnh khay. Chia làm nhiều lần.", true); return Promise.resolve(); }
		khoaChup(1);
		return tep.reduce(function (truoc, t, i) {
			return truoc.then(function () {
				if (!pv.con()) return;
				var k = t.name ? [t.name, t.size, t.lastModified].join("|") : "";
				if (k && KHAY.some(function (x) { return x.k === k; })) { trung++; return; }
				bao("Máy đang đếm khay " + (i + 1) + "/" + tep.length + ", chờ khoảng nửa phút...");
				return taiAnh(t, "KHAY-BANH", pv, 1600).then(function (u) {
					return pv.con() ? pv.goi("vagabond.dem_khay_banh.doc", { anh: u }).then(function (m) {
						if (!pv.con()) return;
						var x = Object.assign({ k: k, anh: u, ten: "Khay " + ((KHAY.length ? KHAY[KHAY.length - 1].so_khay : 0) + 1), so_khay: (KHAY.length ? KHAY[KHAY.length - 1].so_khay : 0) + 1 }, m);
						KHAY.push(x); moi.push(x); veKhay();
					}) : null;
				}).catch(function (e) { hong.push("Ảnh " + (i + 1) + ": " + loi(e)); });
			});
		}, Promise.resolve()).then(function () {
			if (!pv.con()) return;
			khoaChup(0);
			var giu = moi.length ? apKhay(moi) : [];
			if (moi.length && dangGo()) dienTaiCho();
			else if (moi.length) { if (moi.some(function (x) { return Object.keys(x.so).length || x.xem.length; })) LOC = "khay"; TIM = ""; el("db-tim").value = ""; veDs(); veDau(); el("db-ds").scrollTop = 0; }
			bao(cauKhay(moi, giu, hong, trung), !!hong.length || !moi.length);
		});
	}
	/* Khay đọc xong đúng lúc người đếm đang gõ một ô: không vẽ lại danh sách, chỉ thay số ở các ô máy điền. */
	function dangGo() { var i = document.activeElement; return !!(i && i.hasAttribute && i.hasAttribute("data-o") && LOP.contains(i)); }
	function dienTaiCho() {
		Array.prototype.forEach.call(el("db-ds").querySelectorAll("[data-mon]"), function (n) {
			var ma = n.getAttribute("data-mon");
			if (KD[ma]) Array.prototype.forEach.call(n.querySelectorAll("[data-o]"), function (i) { var v = GO[ma][i.getAttribute("data-o")]; if (v !== undefined) i.value = v; });
		});
		capNhat();
	}
	function tenMon(ma) { var x = mon(ma); return x ? x.ten + (x.size ? " " + x.size : "") : ma; }
	/* Số máy thấy mà không tự điền của một món, cộng mọi khay, và lý do gặp đầu tiên. */
	function nghiKhay(ma) {
		var r = { so: 0, vi: "" };
		KHAY.forEach(function (k) { k.xem.forEach(function (x) { if (x.ma === ma) { r.so += x.so; r.vi = r.vi || x.vi; } }); });
		return r;
	}
	function coKhay(ma) { return KHAY.some(function (k) { return k.so[ma] || k.xem.some(function (x) { return x.ma === ma; }); }); }
	function chuKhay(x) {
		var n = nghiKhay(x.ma), vi = { co: "món này có nhiều cỡ", ngay: "món này có nhiều ngày làm", chua_chac: "máy chưa chắc" }[n.vi];
		if (!n.so) return "Máy đếm từ ảnh khay. Xem lại rồi bấm Lưu.";
		return KD[x.ma] ? "Máy đếm từ ảnh khay, còn " + n.so + " cái chưa cộng vì " + vi + ". Xem lại, sửa số rồi bấm Lưu." : "Ảnh khay thấy " + n.so + " cái, " + vi + ". Tự ghi số.";
	}
	/* Điền lại theo mọi khay còn trên màn. Món đã lưu hay người đếm đã tự gõ thì giữ nguyên, trả về các món đó của khay vừa đổi. */
	function apKhay(moi) {
		var tong = {}, giu = {};
		KHAY.forEach(function (k) { Object.keys(k.so).forEach(function (ma) { Object.keys(k.so[ma]).forEach(function (o) { tong[ma] = tong[ma] || {}; tong[ma][o] = (tong[ma][o] || 0) + k.so[ma][o]; }); }); });
		Object.keys(Object.assign({}, KD, tong)).forEach(function (ma) {
			var x = mon(ma), cu = KD[ma], go = GO[ma];
			if (!x) return;
			if (x.ket || DANG[ma] || (go && JSON.stringify(go) !== JSON.stringify(cu))) {
				delete KD[ma];
				moi.forEach(function (k) { Object.keys(k.so[ma] || {}).forEach(function (o) { giu[ma] = (giu[ma] || 0) + k.so[ma][o]; }); });
				return;
			}
			if (!tong[ma]) { delete KD[ma]; delete GO[ma]; delete MAY[ma]; return; }
			KD[ma] = {}; GO[ma] = {}; MAY[ma] = 1;
			Object.keys(tong[ma]).forEach(function (o) { KD[ma][o] = GO[ma][o] = String(tong[ma][o]); });
		});
		return Object.keys(giu).map(function (ma) { return tenMon(ma) + " (" + giu[ma] + ")"; });
	}
	function cauKhay(moi, giu, hong, trung) {
		var c = [], la = {}, tong = 0, dien = {}, xem = {};
		moi.forEach(function (k) {
			tong += k.tong;
			Object.keys(k.so).forEach(function (ma) { if (KD[ma]) dien[ma] = 1; });
			k.xem.forEach(function (x) { xem[x.ma] = 1; });
			k.la.forEach(function (y) { var t = y.ten + (y.ma ? " " + y.ma : ""); la[t] = (la[t] || 0) + y.so; });
		});
		if (moi.length) c.push(tong ? "Máy thấy " + tong + " cái trên " + moi.length + " khay, điền " + Object.keys(dien).length + " món. So lại với khay rồi bấm Lưu." : "Máy chưa thấy cái bánh nào trong ảnh. Chụp thẳng từ trên xuống, đủ sáng.");
		if (Object.keys(xem).length) c.push(Object.keys(xem).length + " món phải tự ghi số, xem câu dưới từng món.");
		if (giu.length) c.push("Đã có số nên không cộng thêm: " + giu.join(", ") + ".");
		if (Object.keys(la).length) c.push("Chưa có trong bảng, thêm mã rồi đếm: " + Object.keys(la).map(function (t) { return t + " (" + la[t] + ")"; }).join(", ") + ".");
		if (moi.some(function (k) { return k.che; })) c.push("Có bánh bị che hoặc bị cắt ở mép ảnh, đếm lại khay đó bằng mắt.");
		if (trung) c.push(trung + " ảnh đã đọc rồi, không cộng lần hai.");
		return c.concat(hong).join(" ");
	}
	function veKhay() {
		var o = el("db-dskhay");
		o.innerHTML = KHAY.map(function (k) {
			return '<div class="db-kh"><a href="' + h(k.anh) + '" target="_blank" rel="noopener"><img src="' + h(k.anh) + '" alt="' + h("Ảnh " + k.ten + ", bấm để phóng to") + '"></a><span><b>' + h(k.ten) + "</b>" + k.tong + ' cái</span><button type="button" data-bokhay="' + k.so_khay + '" aria-label="' + h("Bỏ " + k.ten) + '">Bỏ</button></div>';
		}).join("");
	}
	function boKhay(so) {
		var k = KHAY.filter(function (x) { return x.so_khay === so; })[0];
		if (!k || BAN_ANH) return;
		KHAY = KHAY.filter(function (x) { return x !== k; });
		var giu = apKhay([k]);
		if (LOC === "khay" && !KHAY.length) LOC = "";
		veKhay(); veDs(); veDau();
		bao("Đã bỏ " + k.ten + "." + (giu.length ? " Món đã lưu hoặc đã sửa tay thì giữ nguyên số, xem lại: " + giu.join(", ") + "." : ""), !!giu.length);
	}
	/* Máy chỉ điền sẵn: món đã đếm hay đang gõ thì giữ nguyên, người đếm xem rồi mới bấm lưu. */
	function nhanAnh(m) {
		var dien = 0, bo = 0;
		Object.keys(m.so || {}).forEach(function (ma) {
			var x = mon(ma);
			if (!x) return;
			if (x.ket || GO[ma]) { bo++; return; }
			GO[ma] = {}; MAY[ma] = 1; dien++;
			Object.keys(m.so[ma]).forEach(function (o) { GO[ma][o] = String(m.so[ma][o]); });
		});
		MOT = ""; LOC = ""; TIM = ""; el("db-tim").value = "";
		veDs(); veDau(); el("db-ds").scrollTop = 0;
		bao((dien ? "Máy điền sẵn " + dien + " món. Xem lại từng số rồi bấm Lưu." : "Máy chưa đọc được số nào mới trên phiếu.")
			+ (bo ? " " + bo + " món đã có số, giữ nguyên." : "")
			+ ((m.la || []).length ? " Dòng viết thêm, cần thêm mã rồi đếm: " + m.la.map(function (y) { return y.ten + (y.so == null ? "" : " (" + y.so + ")"); }).join(", ") + "." : ""), !dien);
	}

	/* ------------------------------------------------ mở, đóng */
	/* Mọi món có số đang gõ khác số đã lưu, kể cả mới gõ một trong nhiều ngày làm hay đang gửi đi. */
	function conSua() {
		return !DL ? [] : DL.dong.filter(function (x) {
			var go = GO[x.ma];
			return go && x.lo.some(function (l) { return go[l.o] !== undefined && go[l.o] !== (l.so == null ? "" : String(l.so)); });
		});
	}
	function dangLuu() { return LY > 0 || Object.keys(DANG).length > 0; }
	function dong() {
		if (!LOP) return;
		if (dangLuu() && !DOI) {
			/* Chờ lưu xong rồi mới đóng. Lưu hỏng thì tấm ở lại, số và câu báo lỗi còn nguyên. */
			var pv = phamVi();
			DOI = 1; HONG = 0; bao("Đang lưu số đếm, lưu xong sẽ tự đóng...");
			HANG.then(function () { if (!pv.con()) return; DOI = 0; if (!HONG) { bao(""); dong(); } });
			return;
		}
		var con = conSua().length;
		if (dangLuu() ? !window.confirm("Số đếm đang gửi đi, chưa biết đã lưu được chưa. Đóng luôn?")
			: con && !window.confirm("Còn " + con + " món chưa lưu. Đóng thì mất số vừa điền.")) return;
		document.removeEventListener("keydown", phim);
		window.removeEventListener("beforeunload", roiTrang);
		LAN++; LOP.remove(); LOP = null; DL = null; document.body.style.overflow = "";
		var x = XONG; XONG = null;
		HANG.then(function () { if (x) x(); });
	}
	function phim(e) { if (e.key === "Escape") dong(); }
	/* Bấm sang đơn ở phần Xem chỗ lệch, tải lại hay lùi trang: trình duyệt hỏi khi còn số chưa lưu. */
	function roiTrang(e) { if (LOP && (conSua().length || dangLuu())) { e.preventDefault(); e.returnValue = ""; } }
	/* Danh sách đủ món, đứng đúng món vừa đếm và tô nền để không phải tìm lại. */
	function toiMon(ma) {
		var n = nutMon(ma), d = n && n.closest("details");
		if (d) d.open = true;
		if (n) n.className = "db-mon dang";
		if (n && n.scrollIntoView) n.scrollIntoView({ block: "center" });
	}
	/* Safari iPhone bấm nút mà ô vừa gõ chưa mất con trỏ: lưu ô đó trước khi nút làm việc của nó. */
	function chotO() {
		var i = document.activeElement, n = i && i.hasAttribute && i.hasAttribute("data-o") && i.closest("[data-mon]"), ma = n && n.getAttribute("data-mon");
		if (!ma) return;
		if (i.blur) i.blur();
		if (DL && GO[ma] && !DANG[ma]) roiO(i);
	}
	function gan() {
		["pointerdown", "focusin"].forEach(function (t) {
			LOP.addEventListener(t, function (e) { var m = e.target.closest && e.target.closest("[data-mon]"); if (m) NEO = m.getAttribute("data-mon"); });
		});
		LOP.addEventListener("input", function (e) {
			var i = e.target;
			if (i.id === "db-tim") { TIM = i.value; veDs(); el("db-ds").scrollTop = 0; return; }
			if (!i.hasAttribute || !i.hasAttribute("data-o")) return;
			var sach = i.value.replace(/\D/g, ""), ma = i.closest("[data-mon]").getAttribute("data-mon");
			if (sach !== i.value) i.value = sach;
			(GO[ma] = GO[ma] || {})[i.getAttribute("data-o")] = sach;
			delete CHO[ma];
		});
		LOP.addEventListener("focusout", function (e) {
			if (e.target.hasAttribute && e.target.hasAttribute("data-o")) roiO(e.target);
		});
		LOP.addEventListener("keydown", function (e) {
			if (e.key !== "Enter" || !e.target.hasAttribute("data-o")) return;
			e.preventDefault();
			var ds = Array.prototype.slice.call(el("db-ds").querySelectorAll("[data-o]")).filter(function (i) { return i.offsetParent !== null; });
			var k = ds[ds.indexOf(e.target) + 1];
			if (k) { k.focus(); k.select(); } else e.target.blur();
		});
		el("db-anh").addEventListener("change", function () { var f = this.files && this.files[0]; this.value = ""; if (f) chup(f); });
		el("db-anhkhay").addEventListener("change", function () { var ds = Array.prototype.slice.call(this.files || []); this.value = ""; chupKhay(ds); });
		LOP.addEventListener("click", function (e) {
			if (e.target === LOP) { chotO(); return dong(); }
			var n = e.target.closest ? e.target.closest("button") : null;
			if (!n || n.disabled || !DL && !n.hasAttribute("data-dong")) return;
			var m = n.closest("[data-mon]"), x = m && mon(m.getAttribute("data-mon"));
			chotO();
			if (n.hasAttribute("data-dong")) return dong();
			if (n.hasAttribute("data-kinh")) { var t = el("db-tim"); t.hidden = !t.hidden; if (t.hidden) { if (TIM) { t.value = TIM = ""; veDs(); } } else t.focus(); return; }
			if (n.id === "db-in") return inPhieu();
			if (n.id === "db-chup") return el("db-anh").click();
			if (n.id === "db-khay") return el("db-anhkhay").click();
			if (n.hasAttribute("data-bokhay")) return boKhay(Number(n.getAttribute("data-bokhay")));
			if (n.hasAttribute("data-loc")) { LOC = n.getAttribute("data-loc"); veDs(); veDau(); el("db-ds").scrollTop = 0; return; }
			if (n.hasAttribute("data-ke")) { var ke = monKe(); if (ke) { var sot = cauSot(mon(MOT)); bao(sot, !!sot); MOT = NEO = ke.ma; veDs(); veDau(); el("db-ds").scrollTop = 0; vaoO(MOT); } return; }
			if (n.hasAttribute("data-tatca")) {
				var cu = nutMon(NEO = MOT) && NEO;
				MOT = ""; bao(""); veDs(); veDau();
				if (cu) toiMon(cu);
				return;
			}
			if (n.hasAttribute("data-luuhet")) { bao(""); return luuMon(choLuu()); }
			if (n.hasAttribute("data-het")) {
				var ds = conHet();
				if (window.confirm("Ghi 0 cho " + ds.length + " món này?\n" + ds.map(function (y) { return "- " + y.ten + (y.size ? " " + y.size : ""); }).join("\n") + "\n\nChỉ bấm OK khi đã nhìn tủ và không còn cái nào.")) luuMon(ds, 1);
				return;
			}
			if (n.hasAttribute("data-hetmon") && x) return luuMon([x], 1);
			if (!x || !x.ket) return;
			if (n.hasAttribute("data-molydo")) { LDMO[x.ma] = !LDMO[x.ma]; capNhat(); return; }
			if (n.hasAttribute("data-cho")) return xemCho(m, x);
			if (n.hasAttribute("data-bogiu")) {
				if (window.confirm("Bánh của đơn này đã giao trước lúc đếm? Máy sẽ thôi giữ và số còn bán tăng lên.")) quanLy("bo_giu", { ma_hang: x.ma, don: n.getAttribute("data-bogiu") });
				return;
			}
			if (n.hasAttribute("data-lydo")) {
				var k = n.getAttribute("data-lydo"), gui = { ma_hang: x.ma, ly_do: x.ket.ly_do === k ? "" : k }, pv = phamVi();
				LY++;
				HANG = HANG.then(function () { return pv.goi("luu_ly_do", gui); })
					.then(function (kq) { if (pv.con()) { LY--; DL = kq; capNhat(); } })
					.catch(function (e2) { if (pv.con()) { LY--; HONG = 1; bao(loi(e2), true); } });
			}
		});
	}
	/* Việc của quản lý Sales trên một món bánh mùa: xếp hàng cùng các lần lưu số đếm. */
	function quanLy(viec, gui) {
		var pv = phamVi();
		LY++;
		HANG = HANG.then(function () { return pv.goi(viec, gui); })
			.then(function (kq) { if (pv.con()) { LY--; DL = kq; bao(""); capNhat(); } })
			.catch(function (e) { if (pv.con()) { LY--; HONG = 1; bao(loi(e), true); } });
	}
	function mo(diem, ngay, ma, xong) {
		if (LOP) return Promise.resolve();
		DIEM = diem || "SALES"; NGAY = ngay; DL = null; GO = {}; MAY = {}; DANG = {}; CHO = {}; LOC = ""; TIM = ""; MOT = ""; NEO = ""; XONG = xong || null;
		LDMO = {}; LAN++; LY = 0; HONG = 0; DOI = 0; KHAY = []; KD = {}; BAN_ANH = 0;
		LOP = document.createElement("div");
		LOP.id = "db-lop";
		LOP.innerHTML = '<div class="db-tam" role="dialog" aria-modal="true" aria-label="Đếm bánh"><div class="db-dau"><div class="db-tieu"><h3 id="db-tieu">Đếm bánh</h3><button type="button" class="db-kinh" data-kinh aria-label="Tìm món"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg></button><button type="button" class="db-dong" data-dong aria-label="Đóng"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg></button></div>'
			+ '<div class="db-tien" id="db-tien"><b></b><i></i></div><p>Đếm cả bánh khách chưa lấy. Không còn thì bấm Hết.</p>'
			+ '<div class="db-hangloc"><div id="db-loc" class="db-loc"></div></div>'
			+ '<input type="text" id="db-tim" placeholder="Tìm mã, tên món" autocomplete="off" aria-label="Tìm món" hidden>'
			+ '<details class="db-khac"><summary>Cách đếm khác: chụp ảnh, in phiếu</summary><div class="db-nut"><button type="button" id="db-khay">Chụp khay bánh</button><input type="file" id="db-anhkhay" accept="image/*" multiple hidden><button type="button" id="db-in">In phiếu đếm</button><button type="button" id="db-chup">Chụp phiếu đã đếm</button><input type="file" id="db-anh" accept="image/*" hidden></div></details><div id="db-dskhay"></div>'
			+ '<div id="db-bao" class="db-bao" aria-live="polite"></div></div>'
			+ '<div id="db-ds"><div class="db-rong">Đang tải danh sách món...</div></div><div id="db-day" style="display:none"></div></div>';
		document.body.appendChild(LOP); document.body.style.overflow = "hidden";
		document.addEventListener("keydown", phim);
		window.addEventListener("beforeunload", roiTrang);
		gan();
		var pv = phamVi();
		return pv.goi("phieu_dem").then(function (m) {
			if (!pv.con()) return;
			DL = m; NGAY = m.ngay;
			el("db-tieu").textContent = "Đếm bánh " + m.ten + " " + ngayVN(NGAY).slice(0, 5);
			el("db-chup").style.display = el("db-khay").style.display = m.sua ? "" : "none";
			if (!m.sua) bao("Ngày này chỉ xem được số đã đếm." + (conHet().length && DIEM.toUpperCase() !== "SALES" ? " Còn " + conHet().length + " món chưa đếm: đóng tấm này, bấm Mở lại ngày rồi đếm tiếp." : ""));
			/* Bấm ô của món nào trên bảng thì tấm chỉ hiện đúng món đó, không sổ cả danh sách ra bắt tìm lại. */
			if (ma && mon(ma)) MOT = NEO = ma;
			else if (ma) bao("Phiếu đếm chưa có mã " + ma + ". Tải lại bảng rồi bấm lại.", true);
			veDau(); veDs();
			if (MOT) vaoO(MOT);
		}).catch(function (e) { if (pv.con()) el("db-ds").innerHTML = '<div class="db-rong">' + h(loi(e)) + "</div>"; });
	}
	/* v1334: chốt khi chưa đếm xong là khoá mất đường đếm, mà người về sau cùng chưa đếm thì chưa Ra ca được. Nói trước
	   khi bấm, không chặn. Đọc hỏng thì hỏi câu thường. */
	function hoiChot(diem, ngay, cau, lam) {
		var hoi = function (n) {
			if (window.confirm(n ? "Còn " + n + " món chưa đếm. Người về sau cùng phải đếm xong mới Ra ca được, chốt rồi thì "
				+ (diem === "SALES" ? "không đếm thêm được nữa." : "phải bấm Mở lại ngày mới đếm được.") + "\n\n" + cau : cau)) lam();
		};
		return goi("phieu_dem", { diem: diem, ngay: ngay }).then(function (m) {
			return ((m && m.dong) || []).filter(function (x) { return x.co && !x.ket; }).length;
		}).catch(function () { return 0; }).then(hoi);
	}
	function traLoi(diem, ngay, ma, dot, o) {
		return goi("tra_loi_chuyen", { diem: diem, ngay: ngay, ma_hang: ma, dot: dot, o: o });
	}
	return { mo: mo, hoiChot: hoiChot, traLoi: traLoi, dangMo: function () { return !!LOP; }, dung: { h: h, dau: dau, doc: doc, loi: loi, nenAnh: nenAnh } };
})();

/* ------------------------------------------------------------------
   v1251 Số từ giấy bếp (anh Việt chọn 30/12/2026): mở rộng màn Kiểm bánh, bếp thôi gõ số.
   Sổ lệnh sản xuất vào ô Bếp làm, phiếu cân mẻ cộng vào BTP sẵn. Máy chỉ đề nghị; món chắc thì tích
   sẵn, món có điều cần xem thì để trống kèm lý do. Bấm Ghi mới vào bảng.
   ------------------------------------------------------------------ */
window.GIAY_BEP = (function () {
	var D = window.DEM_BANH.dung, h = D.h, LOP = null, NGAY = "", XONG = null, DS = [], LAN = 0, BAN = 0, TOI_DA = 6;
	function el(id) { return document.getElementById(id); }
	function bao(t, xau) { var o = el("gy-bao"); if (o) { o.textContent = t || ""; o.className = "gy-bao" + (xau ? " loi" : ""); } }
	function goi(m, b) {
		return fetch("/api/method/vagabond." + (m.indexOf(".") < 0 ? "giay_bep_so_banh." : "") + m, { method: "POST", headers: D.dau(1), credentials: "same-origin", body: JSON.stringify(b) }).then(D.doc);
	}
	function so(x) { var t = String(x.go).trim(); return /^\d{1,3}$/.test(t) && (x.o === "sx" || Number(t) > 0) ? Number(t) : null; }
	function chon() { return DS.filter(function (x) { return x.tich && x.duoc && !x.khoa_lai; }); }
	function chuSo(x) {
		var n = so(x);
		if (n === null) return "Gõ số cái";
		return x.o === "sx" ? "Bếp làm " + x.hien + " → " + (n + x.hong) + (x.hong ? " (" + n + " bán được, " + x.hong + " hỏng" + (x.hien || x.huy ? ")" : ", ghi sang Huỷ)") : "")
			: "BTP sẵn " + Math.max(0, x.hien) + " cộng " + n;
	}
	function veDong(x, i) {
		return '<div class="gy-mon' + (x.nhac.length ? " xem" : "") + '"><label><input type="checkbox" data-tich="' + i + '"' + (x.tich ? " checked" : "") + (x.duoc && !x.khoa_lai ? "" : " disabled") + ' aria-label="Ghi ' + h(x.ten) + '">'
			+ (x.hinh ? '<img src="' + h(x.hinh) + '" alt="" loading="lazy">' : "<i></i>")
			+ "<span><b>" + h(x.ten) + '</b><em>Giấy ghi: ' + h(x.viet || x.ma) + "</em></span></label>"
			+ '<input type="text" inputmode="numeric" data-so="' + i + '" value="' + h(x.go) + '"' + (x.duoc && !x.khoa_lai ? "" : " disabled") + ' aria-label="Số cái ' + h(x.ten) + '">'
			+ '<div class="gy-phu"><span data-chu="' + i + '">' + h(chuSo(x)) + "</span>"
			+ x.nhac.map(function (n) { return "<u>" + h(n) + "</u>"; }).join("")
			+ (x.duoc ? "" : "<u>" + (x.o === "sx" ? "Ô Bếp làm do Sales ghi" : "BTP sẵn do Bếp ghi") + "</u>") + nutGiay(x, i) + "</div></div>";
	}
	/* Ảnh tờ giấy bếp gửi trong nhóm Zalo: bấm mới tải, hiện ngay dưới món để so số. */
	function nutGiay(x, i) { return (x.anh || []).length ? '<button type="button" class="gy-xem" data-xem="' + i + '">Xem giấy</button><div class="gy-to" data-to="' + i + '" hidden></div>' : ""; }
	function xem(n) {
		var i = n.getAttribute("data-xem"), o = el("gy-ds").querySelector('[data-to="' + i + '"]'), x = DS[i], mo = !o.innerHTML || o.hidden;
		if (mo && !o.innerHTML) o.innerHTML = x.anh.map(function (a) {
			var p = String(a).split("/"), u = "/api/method/vagabond.giay_bep_zalo.anh?ma=" + encodeURIComponent(p[0]) + "&i=" + encodeURIComponent(p[1]);
			return '<a href="' + h(u) + '" target="_blank" rel="noopener"><img src="' + h(u) + '" alt="Giấy bếp, bấm để phóng to"></a>';
		}).join("");
		o.hidden = !mo; n.textContent = mo ? "Ẩn giấy" : "Xem giấy";
	}
	function ve(m) {
		var nhom = [["sx", "Bếp làm, từ Sổ lệnh sản xuất"], ["btp", "BTP sẵn, từ phiếu cân mẻ"]].map(function (g) {
			var ds = DS.map(function (x, i) { return x.o === g[0] ? veDong(x, i) : ""; }).join("");
			return ds ? "<h4>" + g[1] + "</h4>" + ds : "";
		}).join("");
		var them = [];
		if (m.du) them.push(m.du + " món trên giấy đã đúng số trong bảng.");
		if (m.hong) them.push(m.hong + " ảnh bếp gửi hệ thống chưa đọc được. Chụp lại ở nút trên, hoặc gõ tay.");
		if (m.khac) them.push(m.khac + " tờ không phải Sổ lệnh hay phiếu cân mẻ nên không đọc.");
		if ((m.la || []).length) them.push("Chưa khớp bánh nào trên bảng: " + m.la.map(function (y) { return y.ten + (y.so == null ? "" : " (" + y.so + ")"); }).join(", ") + ".");
		el("gy-ds").innerHTML = (nhom || '<div class="gy-rong">Không có số nào cần ghi thêm.</div>') + (them.length ? '<div class="gy-them">' + them.map(function (t) { return "<p>" + h(t) + "</p>"; }).join("") + "</div>" : "");
		veNut();
	}
	function veNut() {
		var n = chon().length, o = el("gy-ghi");
		o.style.display = DS.length ? "" : "none";
		o.disabled = !n || !!BAN; o.textContent = BAN === 2 ? "Đang ghi..." : "Ghi " + n + " món đã tích";
		el("gy-chup").disabled = !!BAN;
	}
	function chup(ds) {
		var lan = LAN, tep = Array.prototype.slice.call(ds || []), con = function () { return lan === LAN && !!LOP; };
		if (!tep.length || BAN) return Promise.resolve();
		if (tep.length > TOI_DA) { bao("Mỗi lần chọn tối đa " + TOI_DA + " ảnh. Chia làm nhiều lần.", true); return Promise.resolve(); }
		BAN = 1; DS = []; el("gy-ds").innerHTML = ""; veNut();
		bao("Hệ thống đang đọc " + tep.length + " ảnh, chờ khoảng một phút...");
		var url = [];
		return tep.reduce(function (truoc, t) {
			return truoc.then(function () { return D.nenAnh(t); }).then(function (b) {
				var f = new FormData();
				f.append("file", b, "GIAY-BEP-" + NGAY + ".jpg"); f.append("is_private", "1");
				return fetch("/api/method/upload_file", { method: "POST", headers: D.dau(), credentials: "same-origin", body: f }).then(D.doc);
			}).then(function (f) { url.push(f && f.file_url); });
		}, Promise.resolve()).then(function () { return con() ? goi("doc", { ngay: NGAY, anh: JSON.stringify(url) }) : null; }).then(function (m) {
			if (con() && m) nhan(m);
		}).catch(function (e) { if (con()) { BAN = 0; veNut(); bao(D.loi(e), true); } });
	}
	function nhan(m) {
		BAN = 0;
		DS = (m.dong || []).map(function (x) { return Object.assign({}, x, { go: x.mo && !x.so ? "" : String(x.so), tich: !!(x.chac && x.duoc) }); });
		ve(m);
		var xem = DS.filter(function (x) { return x.nhac.length; }).length;
		bao(DS.length ? "So lại với giấy rồi bấm Ghi." + (xem ? " " + xem + " món chưa chắc, xem rồi mới tích." : "") : "");
	}
	/* Mở tấm là hiện sẵn số từ giấy bếp gửi trong nhóm Zalo, không ai phải chụp lại. */
	function layNhom() {
		var lan = LAN;
		BAN = 1; veNut(); bao("Đang lấy số từ giấy bếp gửi trong nhóm...");
		return goi("giay_bep_zalo.cho", { ngay: NGAY }).then(function (m) {
			if (lan !== LAN || !LOP) return;
			nhan(m);
			if (!DS.length && !m.du && !m.hong && !(m.la || []).length) el("gy-ds").innerHTML = '<div class="gy-rong">Nhóm bếp chưa có giấy mới cho ngày này. Có giấy trên tay thì bấm nút trên để chụp.</div>';
		}).catch(function (e) { if (lan === LAN && LOP) { BAN = 0; veNut(); bao(D.loi(e), true); } });
	}
	function dem(ngay) {
		return goi("giay_bep_zalo.cho", { ngay: ngay }).then(function (m) { return (m.dong || []).filter(function (x) { return x.duoc && !x.khoa_lai; }).length; }).catch(function () { return 0; });
	}
	function ghi() {
		var ds = chon(), lan = LAN;
		if (BAN || !ds.length) return Promise.resolve();
		var sai = ds.filter(function (x) { return so(x) === null; })[0];
		if (sai) { bao("Số của " + sai.ten + " phải là số nguyên" + (sai.o === "btp" ? " từ 1 trở lên." : " từ 0 trở lên."), true); return Promise.resolve(); }
		BAN = 2; veNut(); bao("");
		return goi("ghi", { ngay: NGAY, dong: JSON.stringify(ds.map(function (x) { return { o: x.o, ma: x.ma, so: so(x), hong: x.hong, hien: x.hien, khoa: x.khoa, moc: x.moc || "", phieu: x.phieu || [] }; })) }).then(function (m) {
			var xong = XONG; BAN = 0;
			if (xong) xong();
			if (lan !== LAN || !LOP) return;
			DS = []; el("gy-ds").innerHTML = '<div class="gy-rong">Đã ghi ' + m.xong + " món vào bảng.</div>"
				+ ((m.bo || []).length ? '<div class="gy-them">' + m.bo.map(function (y) { return "<p>" + h(y.ma + ": " + y.chu) + ".</p>"; }).join("") + "</div>" : "");
			veNut();
		}).catch(function (e) { BAN = 0; if (lan === LAN && LOP) { veNut(); bao(D.loi(e), true); } });
	}
	function dong() {
		if (!LOP || BAN === 2) return;
		if (chon().length && !window.confirm("Số vừa đọc chưa ghi vào bảng. Đóng luôn?")) return;
		document.removeEventListener("keydown", phim);
		LOP.remove(); LOP = null; LAN++; BAN = 0; DS = []; document.body.style.overflow = "";
	}
	function phim(e) { if (e.key === "Escape") dong(); }
	function mo(ngay, xong) {
		if (LOP) return;
		NGAY = ngay; XONG = xong; DS = []; BAN = 0; LAN++;
		LOP = document.createElement("div"); LOP.id = "gy-lop";
		LOP.innerHTML = '<div class="gy-tam" role="dialog" aria-modal="true" aria-labelledby="gy-tieu"><div class="gy-dau"><h3 id="gy-tieu">Số từ giấy bếp, ngày ' + h(ngay.slice(8, 10) + "/" + ngay.slice(5, 7)) + '</h3><button type="button" id="gy-dong">Đóng</button></div>'
			+ '<div class="gy-than"><p>Hệ thống lấy ảnh giấy bếp gửi trong nhóm Zalo và đọc sẵn số. Sổ lệnh sản xuất điền ô Bếp làm, phiếu cân mẻ cộng vào BTP sẵn.</p>'
			+ '<button type="button" id="gy-chup" >Chụp giấy trên tay</button><input type="file" id="gy-anh" accept="image/*" multiple hidden>'
			+ '<div id="gy-bao" class="gy-bao" aria-live="polite"></div><div id="gy-ds"></div></div><div class="gy-day"><button type="button" id="gy-ghi" class="chinh" style="display:none"></button></div></div>';
		document.body.appendChild(LOP); document.body.style.overflow = "hidden";
		document.addEventListener("keydown", phim);
		el("gy-dong").onclick = dong;
		el("gy-chup").onclick = function () { el("gy-anh").click(); };
		el("gy-anh").onchange = function () { var o = el("gy-anh"), p = chup(o.files); o.value = ""; return p; };
		el("gy-ghi").onclick = ghi;
		el("gy-ds").addEventListener("click", function (e) { if (e.target.hasAttribute && e.target.hasAttribute("data-xem")) xem(e.target); });
		el("gy-ds").addEventListener("change", function (e) {
			var i = e.target.getAttribute("data-tich");
			if (i !== null) { DS[i].tich = e.target.checked; veNut(); }
		});
		el("gy-ds").addEventListener("input", function (e) {
			var i = e.target.getAttribute("data-so");
			if (i === null) return;
			DS[i].go = e.target.value;
			el("gy-ds").querySelector('[data-chu="' + i + '"]').textContent = chuSo(DS[i]);
		});
		return layNhom();
	}
	return { mo: mo, chup: chup, dem: dem };
})();
