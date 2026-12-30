/* BTP banh o - bep nhap so BTP cho finish, sales xem Web nhan ba ngay (v677).
   Chay trong truong `javascript` cua Web Page /btp. Boot trong window load. */
(function () {
	var DL = null, DANG_SUA = null, VE_TRUOC = null;

	function API(m, b) {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-CSRF-Token"] = tk;
		return fetch("/api/method/vagabond.btp." + m, {
			method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify(b || {})
		}).then(function (r) {
			if (r.status === 403 || r.status === 401) {
				location.href = "/login?redirect-to=/btp"; throw new Error("login");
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

	function bao(t, xau) {
		var el = document.getElementById("bt-bao");
		el.textContent = t; el.className = xau ? "loi" : "";
		if (t) setTimeout(function () { if (el.textContent === t) el.textContent = ""; }, 4000);
	}

	function chuSach(t) {
		return String(t || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
	}

	function ve() {
		var g = document.getElementById("bt-luoi");
		/* Ô trước lưu xong lúc bếp đang gõ ô này: đừng vẽ lại, vẽ là mất số đang gõ. */
		var dangGo = document.getElementById("bt-inp");
		if (DANG_SUA !== null && dangGo && document.activeElement === dangGo && dangGo.getAttribute("data-cua") === DANG_SUA) return;
		var khoa = JSON.stringify([DL && DL.dong, DANG_SUA]);
		if (khoa === VE_TRUOC && g.childElementCount) return;
		VE_TRUOC = khoa;
		if (!DL || !DL.dong.length) {
			g.innerHTML = '<div class="bt-trong">Chưa có mã nào.<br>Bấm "Lấy từ Kiểm bánh" để lấy sẵn danh sách bánh đang bán, hoặc "Thêm mã" từng cái.</div>';
			return;
		}
		var h = "";
		DL.dong.slice().sort(function (a, b) { return a.ma_hang < b.ma_hang ? -1 : 1; })
			.forEach(function (d) {
				var oBtp = DANG_SUA === d.ma_hang
					? '<div class="bt-o dang"><label>BTP sẵn</label><input id="bt-inp" data-cua="' + d.ma_hang + '" type="number" min="0" value="' + (d.so_btp || 0) + '"></div>'
					: '<div class="bt-o sua" data-id="' + d.ma_hang + '"><label>BTP sẵn</label><b>' + (d.so_btp || 0) + "</b>"
						/* v653: ai đổi BTP sẵn lần gần nhất (chữ máy chủ dựng sẵn). */
						+ (((d.doi || {}).so_btp || {}).chu ? '<div class="bt-ai">' + chuSach(d.doi.so_btp.chu) + "</div>" : "") + "</div>";
				h += '<div class="bt-the"><div class="bt-ten">'
					+ (d.hinh ? '<img src="' + d.hinh + '" loading="lazy" alt="">' : '<i class="bt-noimg"></i>')
					+ '<div class="bt-tenchu"><span>' + chuSach(d.ten_banh || d.ma_hang) + "</span><b>" + d.ma_hang + "</b></div></div>"
					+ '<div class="bt-so">' + oBtp
					+ '<div class="bt-o"><label>Đơn đang giữ</label><b>' + (d.dang_giu || 0) + "</b></div>"
					/* v677 (Codex #596): ba ô Web nhận theo từng ngày (trường web của máy chủ,
					   cùng phép trang đặt bánh); ngày thuộc đợt refill theo đợt, không theo BTP. */
					+ "</div>" + ((d.web || []).length ? '<div class="bt-khoi"><div class="bt-kt">Web nhận đặt trước</div><div class="bt-so">' + oWeb(d) + "</div></div>" : "") + "</div>";
			});
		g.innerHTML = h;
	}

	function oWeb(d) {
		return (d.web || []).map(function (p) {
			var n = p[1], nhanO = "Web " + p[0].slice(8, 10) + "/" + p[0].slice(5, 7);
			if (n === null || n === undefined) return '<div class="bt-o bt-nhan bt-web"><label>' + nhanO + "</label><b>?</b></div>";
			return '<div class="bt-o bt-nhan bt-web ' + (n > 0 ? "duong" : (n < 0 ? "am" : "")) + '"><label>' + nhanO + "</label><b>" + n + "</b></div>";
		}).join("");
	}

	function nhan(m) {
		if (!m) return;
		DL = m;
		document.getElementById("bt-luc").textContent =
			m.cap_nhat_luc ? "Bếp cập nhật " + m.cap_nhat_luc.slice(8, 10) + "/" + m.cap_nhat_luc.slice(5, 7) + " lúc " + m.cap_nhat_luc.slice(11, 16) : "Chưa có số";
		ve();
	}

	function taiLai() { return API("bang_btp", {}).then(nhan).catch(function (e) { bao(e.message, true); }); }

	function luuO() {
		var inp = document.getElementById("bt-inp");
		if (!inp || DANG_SUA === null || inp.getAttribute("data-cua") !== DANG_SUA) return;
		var ma = DANG_SUA, gt = parseInt(inp.value || "0", 10);
		DANG_SUA = null;
		API("luu_btp", { ma_hang: ma, so_btp: gt })
			.then(nhan)
			.catch(function (e) { bao(e.message, true); taiLai(); });
	}

	/* ---- Bang chon mon cho nut "Them ma" (anh Viet 03/08/2026) ----
	   Truoc day nut nay bat go tay vao window.prompt: bep go nham ma hoai,
	   go nham thi server chan nhung van mat cong. Gio mo bang tim co ten, ma
	   va anh - giong bang chon mon ben /kiem-banh. Nguon tim la
	   vagabond.kiem_banh.tim_mon nen goi thang, khong qua API() cua /btp. */

	function btEsc(s) {
		return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
			.replace(/>/g, "&gt;").replace(/"/g, "&quot;");
	}

	function btTimMon(q) {
		var h = { "Content-Type": "application/json", "Accept": "application/json" };
		var tk = window.csrf_token || (window.frappe && frappe.csrf_token);
		if (tk && tk !== "None") h["X-Frappe-" + "CSRF-" + "Token"] = tk;
		return fetch("/api/method/vagabond.kiem_banh.tim_mon", {
			method: "POST", headers: h, credentials: "same-origin",
			body: JSON.stringify({ tu_khoa: q || "" })
		}).then(function (r) {
			return r.json().then(function (j) {
				if (!r.ok) throw new Error(j.exception || "Lỗi tìm mã");
				return j.message || [];
			});
		});
	}

	function btAnh(url) {
		return url ? '<img src="' + btEsc(url) + '" loading="lazy" alt="">' : "<i></i>";
	}

	function btLop(tieuDe) {
		var ov = document.createElement("div");
		ov.className = "vkb-lop";
		var box = document.createElement("div");
		box.setAttribute("role", "dialog");
		box.setAttribute("aria-modal", "true");
		box.setAttribute("aria-label", tieuDe);
		box.className = "vkb-hop";
		box.innerHTML = '<div class="vkb-dau"><b>' + btEsc(tieuDe) + '</b><button type="button" data-dong="1" aria-label="Đóng"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg></button></div>';
		ov.appendChild(box);
		ov.dongLai = function () { if (ov.parentNode) ov.parentNode.removeChild(ov); };
		ov.onclick = function (e) {
			if (e.target === ov || (e.target.closest && e.target.closest("[data-dong]"))) ov.dongLai();
		};
		document.body.appendChild(ov);
		ov.hop = box;
		return ov;
	}

	function btChonMon() {
		var daCo = {};
		((DL && DL.dong) || []).forEach(function (d) { daCo[d.ma_hang] = 1; });
		var ov = btLop("Thêm mã bánh");
		var oTim = document.createElement("div");
		oTim.className = "vkb-tim";
		oTim.innerHTML = '<input id="bt-ptim" placeholder="Gõ tên hoặc mã bánh" aria-label="Tìm bánh" autocomplete="off">';
		var ds = document.createElement("div");
		ds.className = "vkb-ds";
		ov.hop.appendChild(oTim);
		ov.hop.appendChild(ds);

		var tmr = null, phienChay = 0;
		function nhanTrong(t) {
			ds.innerHTML = '<div class="vkb-rong">' + btEsc(t) + '</div>';
		}
		function veDs(rs) {
			if (!rs.length) { nhanTrong("Không thấy mã nào khớp"); return; }
			ds.innerHTML = rs.map(function (r) {
				var co = daCo[r.ma] ? 1 : 0;
				return '<div class="vkb-dong' + (co ? " mo" : "") + '" data-ma="' + btEsc(r.ma) + '" data-co="' + (co ? 1 : 0) + '">' + btAnh(r.anh)
					+ '<div><div class="t">' + btEsc(r.ten || r.ma) + '</div><div class="p">' + btEsc(r.ma) + (co ? " · đã có trong bảng" : "") + "</div></div></div>";
			}).join("");
		}
		function chay(q) {
			phienChay++;
			var phien = phienChay;
			nhanTrong("Đang tìm...");
			btTimMon(q)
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
			API("them_ma_btp", { ma_hang: ma })
				.then(function (m) { nhan(m); bao("Đã thêm " + ma); })
				.catch(function (e) { bao(e.message, true); });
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


	function boot() {
		/* Safari iPhone chạm ô khác, nút khác mà ô đang gõ chưa mất con trỏ: lưu ô đó trước đã. */
		document.addEventListener("click", function (ev) { var i = document.getElementById("bt-inp"); if (i && ev.target !== i) luuO(); }, true);
		document.getElementById("bt-luoi").addEventListener("click", function (ev) {
			var o = ev.target.closest(".bt-o.sua");
			if (!o) return;
			DANG_SUA = o.getAttribute("data-id");
			ve();
			var inp = document.getElementById("bt-inp");
			if (inp) {
				inp.focus(); inp.select();
				inp.addEventListener("keydown", function (e) { if (e.key === "Enter") inp.blur(); });
				inp.addEventListener("blur", luuO);
			}
		});
		document.getElementById("bt-them").onclick = btChonMon;
		var nTai = document.getElementById("bt-tai");
		if (nTai) nTai.addEventListener("click", function () { bao("Đã tải lại số"); taiLai(); });
		document.getElementById("bt-gieo").onclick = function () {
			bao("Đang lấy mã từ Kiểm bánh...");
			API("gieo_tu_kiem_banh", {})
				.then(function (m) { return taiLai().then(function () { bao("Đã thêm " + m.them + " mã"); }); })
				.catch(function (e) { bao(e.message, true); });
		};
		taiLai();
		setInterval(function () { if (DANG_SUA === null) taiLai(); }, 15000);
	}
	if (document.readyState === "complete") boot();
	else window.addEventListener("load", boot);
})();
