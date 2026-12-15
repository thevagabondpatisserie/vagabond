// v562 (#410): nút cho phần Bắn tin vào nhóm Zalo. Chỉ quản trị mở được
// Cài đặt này, máy chủ cũng kiểm lại quyền ở từng hàm.
// v562 Codex #417, #423: Loại tin và Chủ đề chỉ chọn từ danh mục (hai ô này
// read_only, không gõ tay được); máy chủ vẫn kiểm lại lúc lưu.
// v570: phép thuần (VGB_CD, danh mục và nhãn loại tin Zalo) nằm ở tệp dùng chung
// /assets/vagabond/js/cai_dat_loi_chung.js, cùng tệp màn "Cài đặt lõi và API" của
// app nạp. Hai nơi không giữ hai bản.
// v596 Codex 3d0b446: lời hứa nạp được giữ theo KHOÁ CÓ PHIÊN BẢN. Phiên Desk mở từ
// trước khi deploy còn giữ window.__vgb_cd_nap (đã xong) trỏ tới bản chung cũ thiếu
// tongHop; dùng lại khoá cũ thì trang Cài đặt hỏng tới khi tải lại hẳn trình duyệt.
// Đổi khoá khi bản mới cần hàm mới mà bản cũ không có.
// v604: bản chung có Tin nhận (tinTheoBoPhan), nên đổi khoá và hàm kiểm theo.
// v648: bản chung có ô tìm tin (locTin).
// v817: Tin nhận tích theo danh mục gom (maGom).
var VGB_CD_KHOA_NAP = '__vgb_cd_nap_817';
function vgb_nap_cd_chung() {
	if (window.VGB_CD && window.VGB_CD.tachTinNhan) return Promise.resolve(window.VGB_CD);
	if (window[VGB_CD_KHOA_NAP]) return window[VGB_CD_KHOA_NAP];
	window[VGB_CD_KHOA_NAP] = new Promise(function (ok, hong) {
		var s = document.createElement('script');
		s.src = '/assets/vagabond/js/cai_dat_loi_chung.js?t=' + Date.now();
		s.onload = function () {
			if (window.VGB_CD && window.VGB_CD.tachTinNhan) return ok(window.VGB_CD);
			window[VGB_CD_KHOA_NAP] = null;
			hong(new Error('Tệp cài đặt dùng chung còn bản cũ. Tải lại trang (Ctrl+Shift+R).'));
		};
		s.onerror = function () { window[VGB_CD_KHOA_NAP] = null; hong(new Error('Không nạp được tệp cài đặt dùng chung.')); };
		document.head.appendChild(s);
	});
	return window[VGB_CD_KHOA_NAP];
}
// v604: hộp "Nhóm này nhận những tin nào?" trên lưới. Tin gom dưới tên bộ phận,
// mỗi dòng: ô tích, tên tiếng Việt, một dòng giải thích; mỗi bộ phận có nút Chọn
// cả mục. Giá trị lưu là mã nối ", " như hai ô loại tin, chủ đề.
// v648 (anh Việt 11/11/2026): ô tìm tin và ô "Chỉ hiện tin đã tích" ở đầu hộp,
// cùng phép lọc VGB_CD.khopTim với app. Dòng ẩn vẫn giữ ô tích, Xong lưu đủ.
function zalo_chon_tin_html(dang, motPhan) {
	motPhan = motPhan || {};
	const e = frappe.utils.escape_html;
	return '<div class="vgbz-goi">' + e(VGB_CD.GHI_CHU_TIN) + '</div>' +
		'<div class="vgbz-tim"><input type="text" class="form-control vgbz-tim-o" placeholder="Tìm tin, ví dụ: đối soát, lệch tiền, bill, kho" autocomplete="off">' +
		'<label><input type="checkbox" class="vgbz-chi"> Chỉ hiện tin đã tích</label><small class="vgbz-dem"></small></div>' +
		VGB_CD.tinTheoBoPhan().map((bp, i) => '<div class="vgbz-bp" data-vgbzbph="' + i + '"><b>' + e(bp.bo_phan) + '</b>' +
			'<button type="button" class="btn btn-default btn-sm vgbz-ca" data-vgbzbp="' + i + '">Chọn cả mục</button></div>' +
			bp.tin.map(t => '<label class="vgbz-dong" data-vgbzbpd="' + i + '" data-vgbztim="' + e(VGB_CD.chuTimTin(t, bp.bo_phan)) + '"><input type="checkbox" value="' + e(t.ma) + '"' +
				(dang.includes(t.ma) ? ' checked' : '') + '><span><b>' + e(t.ten) + '</b><small>' + e(t.giai_thich) + '</small></span></label>' +
				// Rà #779: loại đang nhận một phần thì có ô "giữ phần đang nhận" (mặc định tích):
				// bỏ tích ô này mà không tích cả loại là thôi nhận phần đó.
				(motPhan[t.ma] ? '<label class="vgbz-dong vgbz-mp" data-vgbzbpd="' + i + '" data-vgbztim="' + e(VGB_CD.chuTimTin(t, bp.bo_phan)) + '"><input type="checkbox" value="mp:' + e(t.ma) + '" checked>' +
					'<span><b>Giữ phần đang nhận</b><small>' + e(VGB_CD.chuMotPhan(t.ma, motPhan[t.ma])) + '</small></span></label>' : '')).join('')
		).join('') + '<div class="vgbz-goi vgbz-trong" style="display:none">Không có tin nào khớp. Thử chữ khác, gõ không dấu cũng được.</div>';
}
// Lọc dòng theo ô tìm và ô Chỉ hiện tin đã tích; bộ phận không còn dòng nào thì ẩn cả
// đầu mục. Làm trên phần tử gốc của hộp (không qua jQuery) để ca kiểm chạy thật được.
function zalo_tich(x) { return x.checked !== undefined ? !!x.checked : x.hasAttribute('checked'); }
function zalo_loc_tin(goc) {
	const o = goc.querySelectorAll('.vgbz-tim-o')[0], c = goc.querySelectorAll('.vgbz-chi')[0];
	const tu = (o && o.value) || '', chi = !!(c && zalo_tich(c));
	let hien = 0, tong = 0;
	const con = {};
	Array.from(goc.querySelectorAll('[data-vgbztim]')).forEach(function (d) {
		tong++;
		const ok = VGB_CD.khopTim(d.getAttribute('data-vgbztim'), tu) && (!chi || zalo_tich(d.querySelectorAll('input')[0]));
		d.style.display = ok ? '' : 'none';
		if (ok) { hien++; con[d.getAttribute('data-vgbzbpd')] = 1; }
	});
	Array.from(goc.querySelectorAll('[data-vgbzbph]')).forEach(function (b) { b.style.display = con[b.getAttribute('data-vgbzbph')] ? '' : 'none'; });
	Array.from(goc.querySelectorAll('.vgbz-dem')).forEach(function (x) { x.textContent = (tu || chi) ? 'Đang hiện ' + hien + ' trên ' + tong + ' tin' : ''; });
	Array.from(goc.querySelectorAll('.vgbz-trong')).forEach(function (x) { x.style.display = hien ? 'none' : ''; });
	return hien;
}
// Chọn cả mục: còn ô nào chưa tích thì tích hết, đã tích hết thì bỏ hết. v648: đang tìm
// thì chỉ tác động lên các dòng đang hiện của mục đó.
function zalo_chon_ca_muc(goc, i) {
	const o = Array.from(goc.querySelectorAll('[data-vgbzbpd="' + i + '"]')).filter(d => d.style.display !== 'none').map(d => d.querySelectorAll('input')[0]);
	const het = o.every(zalo_tich);
	o.forEach(x => { x.checked = !het; });
}
function zalo_chon(frm, cdt, cdn, truong) {
	const row = locals[cdt][cdn];
	let dang = (row[truong] || '').split(/[,;]/).map(s => s.trim()).filter(Boolean);
	// v817: nhóm còn tích mã nguồn cũ: đủ cả loại hiện ở mã gom, một phần (rà #779) có ô
	// "Giữ phần đang nhận" riêng, không tự mở rộng.
	let motPhan = {};
	if (truong === 'tin_nhan') { const t = VGB_CD.tachTinNhan(dang); dang = t.dang; motPhan = t.motPhan; }
	const nhan = VGB_CD.ZALO_NHAN[truong];
	const e = frappe.utils.escape_html;
	const html = (truong === 'tin_nhan' ? zalo_chon_tin_html(dang, motPhan) : (
		(VGB_CD.tachMa(row.tin_nhan).length ? '<div class="vgbz-goi">Nhóm này đã chọn Tin nhận nên ô này đang không dùng.</div>' : '') +
		'<div class="vgbz-goi">Không tích ô nào là nhóm nhận <b>tất cả</b> ' +
		(truong === 'loai_tin' ? 'loại tin.' : 'chủ đề.') + '</div>' +
		VGB_CD.ZALO_DANH_MUC[truong].map(v => {
			const n = nhan[v] || ['', v, ''];
			return '<label class="vgbz-dong"><input type="checkbox" value="' + e(v) + '"' + (dang.includes(v) ? ' checked' : '') + '>' +
				'<span class="vgbz-ic">' + e(n[0]) + '</span><span><b>' + e(n[1]) + '</b><small>' + e(n[2]) + '</small></span></label>';
		}).join(''))) +
		'<style>.vgbz-goi{font-size:13px;color:var(--text-muted);margin-bottom:8px}' +
		'.vgbz-bp{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:14px 0 4px;font-size:14px}' +
		'.vgbz-ca{min-height:44px;font-size:13px}' +
		'.vgbz-dong{display:flex;align-items:flex-start;gap:12px;min-height:56px;padding:10px 8px;border-top:1px solid var(--border-color);cursor:pointer;margin:0}' +
		'.vgbz-dong input{margin-top:3px;width:18px;height:18px;flex:none}.vgbz-ic{font-size:18px;line-height:22px;flex:none}' +
		'.vgbz-dong b{display:block;font-size:14px}.vgbz-dong small{display:block;font-size:13px;color:var(--text-muted);line-height:1.4}' +
		'.vgbz-tim{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin-bottom:6px}.vgbz-tim-o{flex:1 1 260px;min-height:44px}' +
		'.vgbz-tim label{display:flex;gap:6px;align-items:center;margin:0;min-height:44px;font-weight:normal}.vgbz-dem{color:var(--text-muted)}</style>';
	const d = new frappe.ui.Dialog({
		title: truong === 'tin_nhan' ? 'Nhóm này nhận những tin nào?' : (truong === 'loai_tin' ? 'Nhóm này nhận loại tin nào?' : 'Nhóm này nhận chủ đề nào?'),
		fields: [{ fieldname: 'ds', fieldtype: 'HTML', options: html }],
		primary_action_label: 'Xong',
		primary_action() {
			let chon = d.$wrapper.find('.vgbz-dong input:checked').map((i, x) => x.value).get();
			if (truong === 'tin_nhan') {
				const giu = {};
				chon.filter(x => x.indexOf('mp:') === 0).forEach(x => { const g = x.slice(3); if (motPhan[g]) giu[g] = motPhan[g]; });
				chon = VGB_CD.ghepTinNhan(chon.filter(x => x.indexOf('mp:') !== 0), giu);
			}
			frappe.model.set_value(cdt, cdn, truong, chon.join(', '));
			d.hide();
		},
	});
	// v648: ô tìm và ô Chỉ hiện tin đã tích.
	d.$wrapper.on('input', '.vgbz-tim-o', () => zalo_loc_tin(d.$wrapper[0]));
	d.$wrapper.on('change', '.vgbz-chi', () => zalo_loc_tin(d.$wrapper[0]));
	d.$wrapper.on('click', '[data-vgbzbp]', function () {
		zalo_chon_ca_muc(d.$wrapper[0], $(this).attr('data-vgbzbp'));
	});
	d.show();
}
function zalo_chon_nhom(frm, cdt, cdn) {
	let ds = [];
	try { ds = JSON.parse(frm.doc.zalo_chat_moi || '[]'); } catch (e) { ds = []; }
	ds = ds.filter(x => String(x.loai || '').toUpperCase() === 'GROUP');
	if (!ds.length) {
		frappe.msgprint('Chưa có nhóm nào nhắn bot. Thêm bot vào nhóm Zalo, @nhắc bot một lần, rồi tải lại trang.');
		return;
	}
	const nhan = VGB_CD.nhanNhomZalo;
	// Codex #425 vòng 11: tới 20 nhóm, ô chọn phải gõ tìm được (Autocomplete), không xổ danh sách kéo.
	frappe.prompt({ fieldname: 'nhom', fieldtype: 'Autocomplete', label: 'Gõ mã nhóm để tìm (bot trả lời mã này trong nhóm Zalo)', reqd: 1, options: ds.map(nhan) }, (v) => {
		const x = ds.find(y => nhan(y) === v.nhom);
		if (!x) { frappe.msgprint('Chọn đúng một nhóm trong danh sách gợi ý.'); return; }
		frappe.model.set_value(cdt, cdn, 'chat_id', x.chat_id);
	}, 'Chọn nhóm đã nhắn bot', 'Chọn');
}
frappe.ui.form.on('Vagabond Kenh Zalo', {
	form_render(frm, cdt, cdn) {
		const g = frm.fields_dict.zalo_nhom.grid.grid_rows_by_docname[cdn];
		if (!g || !g.grid_form) return;
		// Ô read_only để trống thì Frappe ẩn cả ô, nên nút đặt ở đầu khung dòng.
		const khung = $(g.grid_form.wrapper);
		if (khung.find('.zalo-chon').length) return;
		const hang = $('<div class="zalo-chon" style="margin:8px 0;display:flex;gap:8px"></div>').prependTo(khung.find('.form-area').first().length ? khung.find('.form-area').first() : khung);
		// v562 Codex #425: mã chat chỉ chọn từ các NHÓM đã nhắn bot, không gõ tay.
		$('<button class="btn btn-xs btn-default"></button>').text('Chọn nhóm đã nhắn bot').appendTo(hang)
			.on('click', () => zalo_chon_nhom(frm, cdt, cdn));
		[['tin_nhan', 'Chọn tin nhận'], ['loai_tin', 'Chọn loại tin'], ['chu_de', 'Chọn chủ đề']].forEach(([f, nhan]) => {
			$('<button class="btn btn-xs btn-default"></button>').text(nhan).appendTo(hang)
				.on('click', () => vgb_nap_cd_chung().then(() => zalo_chon(frm, cdt, cdn, f)));
		});
	},
});
// v581 Codex #447: menu Zalo trên thanh công cụ nay dựng trong khối bên dưới và
// đi qua cùng một hàm zaloTacVu với hàng nút trong mục, để mọi lối vào đều chặn
// khi form chưa lưu (trước đây menu gọi máy chủ rồi reload_doc, xoá bản nháp).


(function () {
	if (typeof frappe === 'undefined' || !frappe.ui || !frappe.ui.form) return;
	var esc = function (s) { return frappe.utils.escape_html(String(s == null ? '' : s)); };
	var CSS = [
		'.vgb-cd .vgbc-bar{background:var(--card-bg,#fff);border:1px solid var(--border-color,#e2e6e9);border-radius:12px;padding:16px 18px;margin:0 0 14px}',
		'.vgb-cd .vgbc-tim{width:100%;min-height:44px;border:1px solid var(--border-color,#cfd6db);border-radius:10px;padding:0 14px;font-size:15px;background:var(--control-bg,#f4f5f6)}',
		'.vgb-cd .vgbc-kq{margin-top:8px}',
		'.vgb-cd .vgbc-nh .vgbc-kq a,.vgb-cd .vgbc-kq a{display:flex;align-items:center;min-height:44px;padding:6px 10px;border-radius:8px;color:inherit;text-decoration:none;gap:8px;font-size:14px}',
		'.vgb-cd .vgbc-kq a:hover{background:var(--fg-hover-color,#f4f5f6)}',
		'.vgb-cd .vgbc-kq small{color:var(--text-muted,#6b737b);font-size:13px}',
		'.vgb-cd .vgbc-h{font-weight:600;font-size:15px;margin:14px 0 2px}',
		'.vgb-cd .vgbc-mo{font-size:13px;color:var(--text-muted,#6b737b);margin-bottom:10px}',
		'.vgb-cd .vgbc-chips{display:flex;flex-wrap:wrap;gap:8px}',
		'.vgb-cd .vgbc-chip{display:inline-flex;align-items:center;gap:7px;min-height:36px;padding:6px 12px;border-radius:999px;font-size:13px;font-weight:500;border:1px solid transparent;cursor:pointer;line-height:1.2}',
		'.vgb-cd .vgbc-chip.nho{min-height:26px;padding:2px 10px;font-size:13px;cursor:default}',
		'.vgb-cd .vgbc-chip i{width:8px;height:8px;border-radius:50%;flex:none}',
		'.vgb-cd .vgbc-ok{background:#e9f7ef;color:#1e6b3c;border-color:#c6ead4}.vgb-cd .vgbc-ok i{background:#22a05a}',
		'.vgb-cd .vgbc-no{background:#f3f4f6;color:#5b636b;border-color:#e2e5e8}.vgb-cd .vgbc-no i{background:#a3abb2}',
		'.vgb-cd .vgbc-off{background:#fff6e5;color:#8a5a00;border-color:#f6dfaa}.vgb-cd .vgbc-off i{background:#e0a100}',
		'.vgb-cd .vgbc-err{background:#fdecec;color:#a42424;border-color:#f6caca}.vgb-cd .vgbc-err i{background:#d93636}',
		'.vgb-cd .vgbc-seg{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}',
		'.vgb-cd .vgbc-seg button{min-height:44px;padding:0 14px;border-radius:9px;border:1px solid var(--border-color,#d8dde1);background:var(--card-bg,#fff);font-size:13px;color:inherit}',
		'.vgb-cd .vgbc-seg button.on{background:#171717;color:#fff;border-color:#171717}',
		'.vgb-cd .vgbc-anchon select{display:none}',
		'.vgb-cd .vgbc-anchon-in{display:none}',
		// Công tắc thay hộp tích: chỉ đổi hình, ô vẫn là checkbox, vẫn lưu 0/1.
		/* v571: tren site that Frappe ep o tich 18px va o .input-area la flex rong 26px,
		   nen cong tac chi con nua hinh tron va de len chu nhan (do 04/10/2026). Phai
		   noi rong hop chua va ep kich thuoc bang !important; thu truc tiep tren site
		   thi cong tac du 42x24. Bo gia lap node khong tinh CSS nen bang chung la anh
		   chup site that dinh tren PR. */
		'.vgb-cd .frappe-control[data-fieldtype="Check"] .input-area{flex:none!important;width:auto!important;min-width:52px}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] input[type="checkbox"]{width:42px!important;min-width:42px!important;max-width:42px!important;height:24px!important;min-height:24px}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] input[type="checkbox"]{-webkit-appearance:none;appearance:none;width:42px;height:24px;border-radius:12px;background:#cfd6db;position:relative;border:0;margin:0 10px 0 0;cursor:pointer;flex:none;vertical-align:middle;transition:background .15s}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] input[type="checkbox"]::after{content:"";position:absolute;width:18px;height:18px;border-radius:50%;background:#fff;top:3px;left:3px;transition:left .15s;box-shadow:0 1px 2px rgba(0,0,0,.2)}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] input[type="checkbox"]:checked{background:#22a05a}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] input[type="checkbox"]:checked::after{left:21px}',
		'.vgb-cd .frappe-control[data-fieldtype="Check"] label{display:flex;align-items:center;min-height:44px}',
		'.vgb-cd .vgbc-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}',
		'.vgb-cd .vgbc-card{border:1px solid var(--border-color,#e2e6e9);border-radius:10px;padding:14px}',
		'.vgb-cd .vgbc-card b{font-size:14px}',
		'.vgb-cd .vgbc-card .p{font-size:13px;color:var(--text-muted,#6b737b);margin:2px 0 8px}',
		'.vgb-cd .vgbc-r{display:flex;align-items:center;gap:8px;justify-content:space-between;font-size:13px;min-height:36px;border-top:1px dashed var(--border-color,#eceef0)}',
		'.vgb-cd .vgbc-r span.g{font-family:var(--font-stack-monospace,monospace);color:var(--text-muted,#6b737b)}',
		'.vgb-cd .vgbc-lnk{display:inline-flex;align-items:center;min-height:44px;font-size:13px;font-weight:500}',
		'.vgb-cd .vgbc-dong{display:flex;align-items:center;justify-content:space-between;min-height:48px;border-top:1px solid var(--border-color,#eef0f2);font-size:14px;gap:12px}',
		'.vgb-cd .vgbc-dong small{color:var(--text-muted,#6b737b);font-size:13px}',
		'.vgb-cd .section-head .vgbc-chip{margin-left:10px;vertical-align:middle}',
		// Codex #435: chip bấm được để nhảy tới ô phải cao đủ 44px cho ngón tay.
		'.vgb-cd .vgbc-chip[data-toi]{min-height:44px}',
		// Codex #435 vòng 7: nút hành động của ô ngân hàng cũng đủ 44px.
		'.vgb-cd .vgbc-thu-lai,.vgb-cd .vgbc-dung-khac{min-height:44px;padding:0 14px}',
		// Codex #435: thanh tình trạng chỉ hai dòng (2 x 44px + khe 8px), phần còn
		// lại sau nút Xem đủ.
		'.vgb-cd .vgbc-tt.gon{max-height:96px;overflow:hidden}',
		// v579: thẻ nhóm Zalo và hàng nút Zalo ngay trong mục.
		'.vgb-cd .vgbc-zl-nut{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}',
		'.vgb-cd .vgbc-zl-nut button,.vgb-cd .vgbc-zl-the button{min-height:44px;padding:0 14px;font-size:13px}',
		'.vgb-cd .vgbc-zl-bot{margin:8px 0}.vgb-cd .vgbc-zl-bot .vgbc-dong{flex-wrap:wrap}.vgb-cd .vgbc-zl-bot button{min-height:44px;padding:0 12px;font-size:13px}',
		'.vgb-cd .vgbc-zl-the{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}',
		'.vgb-cd .vgbc-zl-the .vgbc-card .h{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px}',
		'.vgb-cd .vgbc-zl-the .vgbc-card .d{font-size:13px;line-height:1.5;margin:2px 0}',
		'.vgb-cd .vgbc-zl-the .vgbc-card .d small{color:var(--text-muted,#6b737b)}',
		'.vgb-cd .vgbc-zl-the .vgbc-card .n{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}',
		// v596: tóm tắt một câu, thanh màu và danh sách cần xử lý, cùng nguồn VGB_CD.tongHop với app.
		'.vgb-cd .vgbc-cau{font-weight:600;font-size:15px;margin:14px 0 0}',
		'.vgb-cd .vgbc-thanh{display:flex;height:8px;border-radius:4px;overflow:hidden;background:#eceef0;margin:8px 0 10px;max-width:520px}',
		'.vgb-cd .vgbc-thanh i{display:block;height:100%}',
		'.vgb-cd .vgbc-viec{display:flex;align-items:center;gap:12px;border-left:4px solid #a3abb2;background:var(--fg-hover-color,#f8f9fa);border-radius:8px;padding:8px 12px;margin:0 0 6px;min-height:52px;cursor:pointer}',
		'.vgb-cd .vgbc-viec.err{border-left-color:#d93636}.vgb-cd .vgbc-viec.off{border-left-color:#e0a100}',
		'.vgb-cd .vgbc-viec div{flex:1}.vgb-cd .vgbc-viec b{display:block;font-size:14px}.vgb-cd .vgbc-viec small{color:var(--text-muted,#6b737b);font-size:13px}',
		'.vgb-cd .vgbc-viec .di{font-weight:600;font-size:13px;color:#0a7ea4;white-space:nowrap}',
		'.vgb-cd .vgbc-loi-o{font-size:13px;color:#a42424;margin-top:4px}',
		'.vgb-cd .vgbc-xem{min-height:44px;margin-top:4px;padding:0 4px;background:none;border:0;color:var(--text-color,#1f272e);font-weight:600;font-size:13px;cursor:pointer;text-decoration:underline}',
	].join('');

	function chip(tr, chu, nho, toi) {
		return '<span class="vgbc-chip ' + (nho ? 'nho ' : '') + 'vgbc-' + tr + '"' + (toi ? ' data-toi="' + esc(toi) + '"' : '') +
			' role="' + (toi ? 'button' : 'note') + '"><i></i>' + esc(chu) + '</span>';
	}

	function chiMuc(frm) {
		// Danh bạ cho ô tìm: mỗi ô có nhãn kèm tên tab và tên mục chứa nó.
		var ds = [], tab = '', muc = '';
		(frm.meta.fields || []).forEach(function (df) {
			if (df.fieldtype === 'Tab Break') { tab = df.label || ''; return; }
			if (df.fieldtype === 'Section Break') { muc = df.label || ''; return; }
			if (df.fieldtype === 'Column Break' || df.hidden || !df.label) return;
			ds.push({ fn: df.fieldname, nhan: df.label, mo: df.description || '', tab: tab, muc: muc });
		});
		return ds;
	}

	function veThanh(frm) {
		var $w = $(frm.layout.wrapper);
		var $tabs = $w.find('.form-tabs-list').first();
		var $bar = $w.find('.vgbc-bar');
		if (!$bar.length) {
			$bar = $('<div class="vgbc-bar">' +
				'<input class="vgbc-tim" type="search" placeholder="Tìm cài đặt: mã QR, Ahamove, máy in, điểm thành viên...">' +
				'<div class="vgbc-kq"></div>' +
				'<div class="vgbc-cau"></div><div class="vgbc-thanh"></div><div class="vgbc-viec-ds"></div>' +
				'<div class="vgbc-h">Tình trạng kết nối</div>' +
				'<div class="vgbc-mo">Bấm một ô để nhảy tới phần cài đặt đó. Xanh là đã khai đủ, xám là chưa khai, vàng là đã khai nhưng đang tắt, đỏ là vừa có sự cố.</div>' +
				'<div class="vgbc-chips vgbc-tt gon"></div><button type="button" class="vgbc-xem"></button></div>');
			if ($tabs.length) $bar.insertBefore($tabs); else $bar.prependTo($w);
			$bar.on('input', '.vgbc-tim', function () {
				var kq = VGB_CD.timTruong(this.value, chiMuc(frm));
				$bar.find('.vgbc-kq').html(kq.map(function (x) {
					return '<a href="#" data-toi="' + esc(x.fn) + '"><b>' + esc(x.nhan) + '</b><small>' + esc(x.tab) + ' › ' + esc(x.muc) + '</small></a>';
				}).join('') || (this.value.trim() ? '<small>Không thấy cài đặt nào khớp.</small>' : ''));
			});
			$bar.on('click', '[data-toi]', function (e) {
				e.preventDefault();
				VGB_CD.moToi(frm, $(this).attr('data-toi'));
			});
			$bar.on('click', '.vgbc-xem', function () {
				frm.__vgb_mo_tt = !frm.__vgb_mo_tt;
				veThanh(frm);
			});
		}
		var goc = VGB_CD.tinhTrang(frm.doc);
		var ds = VGB_CD.xepTinhTrang(goc);
		var th = VGB_CD.tongHop(goc);
		var mau = { ok: '#22a05a', no: '#c3c9cf', off: '#e0a100', err: '#d93636' };
		$bar.find('.vgbc-cau').text(th.cau);
		$bar.find('.vgbc-thanh').html(['ok', 'no', 'off', 'err'].filter(function (k) { return th.dem[k]; }).map(function (k) {
			return '<i style="width:' + (100 * th.dem[k] / th.tong).toFixed(2) + '%;background:' + mau[k] + '"></i>';
		}).join(''));
		// Việc đỏ và vàng mỗi việc một dòng kèm hậu quả; chưa khai đã có trong chip bên dưới.
		$bar.find('.vgbc-viec-ds').html(th.can.filter(function (t) { return t.trang !== 'no'; }).map(function (t) {
			return '<div class="vgbc-viec ' + t.trang + '" data-toi="' + esc(t.toi) + '" role="button"><div><b>' + esc(t.ten) + ': ' + esc(t.ghi) + '</b>' +
				(t.hau ? '<small>' + esc(t.hau) + '</small>' : '') + '</div><span class="di">Sửa ›</span></div>';
		}).join(''));
		var $tt = $bar.find('.vgbc-tt');
		$tt.html(ds.map(function (t) {
			return chip(t.trang, t.ten + (t.trang === 'err' ? ': ' + t.ghi : ''), 0, t.toi);
		}).join(''));
		if (frm.__vgb_mo_tt) $tt.removeClass('gon'); else $tt.addClass('gon');
		var can = ds.filter(function (t) { return t.trang !== 'ok'; }).length;
		$bar.find('.vgbc-xem').text(frm.__vgb_mo_tt ? 'Thu gọn'
			: 'Xem đủ ' + ds.length + ' kết nối' + (can ? ' (' + can + ' cần để ý, đã xếp lên đầu)' : ''));
	}

	// v596: ô đang lỗi có câu đỏ ngay dưới ô (cùng nguồn VGB_CD.loiTruong với app).
	function veLoiO(frm) {
		var loi = VGB_CD.loiTruong(frm.doc);
		(frm.meta.fields || []).forEach(function (df) {
			var f = frm.fields_dict && frm.fields_dict[df.fieldname];
			if (!f || !f.$wrapper) return;
			f.$wrapper.find('.vgbc-loi-o').remove();
			if (loi[df.fieldname]) f.$wrapper.append('<div class="vgbc-loi-o">' + esc(loi[df.fieldname]) + '</div>');
		});
	}

	function veChipMuc(frm) {
		var tt = VGB_CD.tinhTrangMuc(frm.doc);
		(frm.layout.sections || []).forEach(function (s) {
			var fn = s.df && s.df.fieldname;
			if (!fn || !s.head) return;
			s.head.find('.vgbc-chip').remove();
			// Codex #435: trên Frappe 16, s.head CHÍNH LÀ .section-head (con duy nhất là
			// .collapse-indicator), nên tìm .section-head bên trong nó luôn ra rỗng và
			// chip không bao giờ hiện. Gắn thẳng vào s.head.
			var $h = s.head.is && s.head.is('.section-head') ? s.head : s.head.find('.section-head').first();
			if (tt[fn] && $h.length) $h.append(chip(tt[fn].trang, tt[fn].ghi, 1));
		});
	}

	function veMatKhau(frm) {
		(frm.meta.fields || []).forEach(function (df) {
			if (df.fieldtype !== 'Password' || !frm.fields_dict[df.fieldname]) return;
			var $l = frm.fields_dict[df.fieldname].$wrapper.find('.control-label').first();
			$l.find('.vgbc-chip').remove();
			var c = frm.doc[df.fieldname] && String(frm.doc[df.fieldname]).trim() !== '';
			$l.append(' ' + chip(c ? 'ok' : 'no', c ? 'Đã khai' : 'Chưa khai', 1));
		});
	}

	function veChipChon(frm) {
		Object.keys(VGB_CD.NHAN_CHON).forEach(function (fn) {
			var f = frm.fields_dict[fn];
			if (!f) return;
			var $ci = f.$wrapper.find('.control-input').first();
			$ci.addClass('vgbc-anchon');
			f.$wrapper.find('.vgbc-seg').remove();
			var $seg = $('<div class="vgbc-seg"></div>').insertBefore($ci);
			VGB_CD.NHAN_CHON[fn].forEach(function (p) {
				$('<button type="button"></button>').text(p[1]).toggleClass('on', frm.doc[fn] === p[0])
					.appendTo($seg).on('click', function () { frm.set_value(fn, p[0]); });
			});
		});
		veNganHang(frm);
	}

	// Ô chọn ngân hàng có tìm nhanh, danh mục từ máy chủ (tai_khoan.NGAN_HANG).
	// Hai ô Mã BIN và Tên hiện cho khách để chỉ đọc, chỉ đổi qua ô này, nên
	// không thể lệch nhau và không ai gõ tay sai một số.
	function veNganHang(frm) {
		var f = frm.fields_dict.ngan_hang_bin;
		if (!f) return;
		f.$wrapper.find('.vgbc-nh').remove();
		// Ô BIN gốc LUÔN ẩn: chỉ đổi qua danh mục, để Mã BIN và Tên hiện cho khách
		// không lệch nhau (Codex #435). Không để ô BIN read_only trong doctype: Frappe
		// ẩn cả ô read_only khi trống, mất luôn ô chọn.
		f.$wrapper.find('.control-input').first().addClass('vgbc-anchon-in');
		var $k = $('<div class="vgbc-nh"></div>').appendTo(f.$wrapper);
		// Khi chưa có danh mục (đang tải hoặc tải hỏng) vẫn cho THẤY mã đang lưu,
		// không để khung trống (Codex #433 vòng 3), nhưng không cho gõ tay.
		function dangLuu() {
			var bin = String(frm.doc.ngan_hang_bin || '').trim();
			return bin ? chip('no', 'Đang lưu: ' + (frm.doc.ngan_hang_hien_thi || 'chưa có tên') + ' · BIN ' + bin, 1) : chip('no', 'Chưa chọn ngân hàng', 1);
		}
		function ve(ds) {
			var hien = VGB_CD.nganHangTheoBin(ds, frm.doc.ngan_hang_bin);
			// Codex #435 vòng 6: BIN đang lưu mà ngoài danh mục (ngân hàng khai tay)
			// KHÔNG phải lỗi: vẫn dùng được, chỉ báo vàng và giữ nguyên.
			$k.html('<div class="vgbc-chips" style="margin:6px 0">' +
				(hien ? chip('ok', 'Đang dùng: ' + hien.ten, 1)
					: (frm.doc.ngan_hang_bin ? chip('off', 'Đang dùng: ' + (frm.doc.ngan_hang_hien_thi || 'chưa có tên') + ' · BIN ' + frm.doc.ngan_hang_bin + ', khai ngoài danh mục', 1)
						: chip('no', 'Chưa chọn ngân hàng', 1))) +
				'</div><input class="vgbc-tim" type="search" placeholder="Gõ tên ngân hàng để đổi: MB, Vietcombank, OCB..."><div class="vgbc-kq"></div>' +
				'<button type="button" class="vgbc-xem vgbc-khac">Ngân hàng không có trong danh sách?</button><div class="vgbc-khac-o"></div>');
			// Ngân hàng ngoài danh mục: khai CẢ HAI ô một lượt (BIN 6 số và tên hiện
			// cho khách), máy chủ kiểm lại bằng tai_khoan.kiem_cap_ngan_hang.
			$k.on('click', '.vgbc-khac', function () {
				$k.find('.vgbc-khac-o').html('<div class="vgbc-mo">Mã BIN là 6 chữ số ngân hàng dùng cho mã QR (hỏi ngân hàng hoặc xem trên app ngân hàng). Tên là chữ khách thấy dưới mã QR.</div>' +
					'<input class="vgbc-tim vgbc-bin-moi" inputmode="numeric" maxlength="6" placeholder="Mã BIN, 6 chữ số">' +
					'<input class="vgbc-tim vgbc-ten-moi" placeholder="Tên ngân hàng hiện cho khách">' +
					'<button type="button" class="btn btn-xs btn-default vgbc-dung-khac">Dùng ngân hàng này</button><div class="vgbc-loi-khac"></div>');
			});
			$k.on('click', '.vgbc-dung-khac', function () {
				var bin = String($k.find('.vgbc-bin-moi').val() || '').trim();
				var ten = String($k.find('.vgbc-ten-moi').val() || '').trim();
				var loi = VGB_CD.kiemCapNganHang(bin, ten);
				if (loi) { $k.find('.vgbc-loi-khac').html(chip('err', loi, 1)); return; }
				frm.set_value('ngan_hang_bin', bin);
				frm.set_value('ngan_hang_hien_thi', ten);
			});
			$k.on('input', '.vgbc-tim', function () {
				var kq = VGB_CD.timNganHang(this.value, ds);
				$k.find('.vgbc-kq').html(kq.map(function (n) {
					return '<a href="#" data-bin="' + esc(n.bin) + '"><b>' + esc(n.ten) + '</b><small>' + esc(n.ma) + ' · BIN ' + esc(n.bin) + '</small></a>';
				}).join('') || (this.value.trim() ? '<small>Không thấy ngân hàng nào khớp.</small>' : ''));
			});
			$k.on('click', '[data-bin]', function (e) {
				e.preventDefault();
				var n = VGB_CD.nganHangTheoBin(ds, $(this).attr('data-bin'));
				if (!n) return;
				frm.set_value('ngan_hang_bin', n.bin);
				frm.set_value('ngan_hang_hien_thi', n.ten);
			});
		}
		if (frm.__vgb_nh) { ve(frm.__vgb_nh); return; }
		$k.html('<div class="vgbc-chips" style="margin:6px 0">' + dangLuu() + '</div><div class="vgbc-mo">Đang tải danh mục ngân hàng...</div>');
		// Tải hỏng (mất mạng, máy chủ lỗi): hiện mã đang lưu, báo rõ và có nút Thử
		// lại; muốn đổi ngân hàng thì phải tải được danh mục (Codex #435).
		function hong() {
			$k.html('<div class="vgbc-chips" style="margin:6px 0">' + dangLuu() + chip('err', 'Không tải được danh mục ngân hàng', 1) +
				'</div><button type="button" class="btn btn-xs btn-default vgbc-thu-lai">Thử lại</button>' +
				'<div class="vgbc-mo">Ngân hàng đang lưu vẫn dùng bình thường. Muốn đổi thì bấm Thử lại để chọn từ danh mục.</div>');
			$k.on('click', '.vgbc-thu-lai', function () { veNganHang(frm); });
		}
		frappe.call({ method: 'vagabond.tai_khoan.danh_sach' }).then(function (r) {
			var ds = ((r && r.message) || {}).ngan_hang;
			if (!ds || !ds.length) return hong();
			frm.__vgb_nh = ds;
			ve(frm.__vgb_nh);
		}, hong);
	}

	function veDuLieuApp(frm) {
		var f = frm.fields_dict.html_du_lieu_app;
		if (!f) return;
		var t = VGB_CD.tomTat(frm.doc);
		var lnk = function (d) { return '<a class="vgbc-lnk" target="_blank" rel="noopener" href="' + esc(d) + '">Sửa ở app ›</a>'; };
		var html = '<div class="vgbc-cards">' + t.the.map(function (c) {
			return '<div class="vgbc-card"><b>' + esc(c.ten) + '</b><div class="p">' + (c.loi ? chip('err', c.phu, 1) : esc(c.phu)) + '</div>' +
				(c.dong || []).map(function (r) {
					return '<div class="vgbc-r"><span>' + esc(r.trai) + '</span><span class="g">' + esc(r.giua) + '</span>' + chip(r.trang, r.nhan, 1) + '</div>';
				}).join('') +
				(c.con ? '<div class="vgbc-r"><small>và ' + c.con + ' tài khoản, điểm bán nữa. Xem đủ ở app.</small></div>' : '') +
				(c.chip && c.chip.length ? '<div class="vgbc-chips" style="gap:6px">' + c.chip.map(function (x) { return chip('no', x, 1); }).join('') + '</div>' : '') +
				'<div>' + lnk(c.duong) + '</div></div>';
		}).join('') + '</div><div style="margin-top:12px">' + t.dong.map(function (r) {
			return '<div class="vgbc-dong"><span>' + esc(r.ten) + ' <small>· ' + (r.loi ? '' : esc(r.ghi)) + '</small>' +
				(r.loi ? chip('err', r.ghi, 1) : '') + '</span>' + lnk(r.duong) + '</div>';
		}).join('') + '</div>';
		f.$wrapper.html(html);
	}

	// ================================================================
	// v579: mục Bắn tin vào nhóm Zalo. Anh Việt 06/10/2026: bảng Nhóm nhận tin
	// chật nửa cột, hiện mã "zgr-d...", "thong...", "quá khó để nhập liệu", và hỏi
	// có nút gửi thử không. Bảng gốc vẫn là nơi lưu (giữ nguyên cách lưu, máy chủ
	// kiểm như cũ) nhưng ẩn đi trên Desk; người dùng thấy mỗi nhóm một thẻ có
	// nút Sửa và Gửi thử, sửa trong hộp có tên tiếng Việt và dòng giải thích.
	// ================================================================
	function guiThuZalo(chat_id, ten) {
		frappe.call({ method: 'vagabond.kenh_zalo.gui_thu', args: { chat_id: chat_id }, freeze: true, freeze_message: 'Đang gửi tin thử tới ' + ten + '...' })
			.then(function (x) { frappe.show_alert({ message: ((x && x.message) || {}).loi_nhan || 'Đã gửi tin thử.', indicator: 'green' }); });
	}

	function veZaloNut(frm) {
		var f = frm.fields_dict.zalo_tac_vu;
		if (!f) return;
		var kq = String(frm.doc.zalo_noi_trang_thai || '');
		var tt = !kq ? chip('no', 'Chưa nối bot: dán token, Lưu, rồi bấm Nối Zalo Bot', 1)
			: (kq.indexOf('Đã xác minh') === 0 ? chip('ok', 'Đã nối bot, Zalo gọi về được', 1)
				: chip(kq.indexOf('THẤT BẠI') >= 0 ? 'err' : 'off', kq.split('. ')[0], 1));
		var coNhom = (frm.doc.zalo_nhom || []).some(function (r) { return r.chat_id; });
		// v606: bot chính đầy nhóm thì thêm bot (bảng Bot thêm, bao nhiêu bot cũng được).
		// Mỗi bot một dòng: tên, trạng thái nối, nút Nối lại và Đổi token.
		var them = (frm.doc.zalo_bot_phu || []).filter(function (r) { return r.ma_bot; });
		// Thêm bot đi qua hộp Thêm bot (kiểm token, cất mã hoá); lưới chỉ để sửa tên, xoá dòng.
		if (frm.fields_dict.zalo_bot_phu) {
			frm.set_df_property('zalo_bot_phu', 'cannot_add_rows', 1);
			frm.toggle_display('zalo_bot_phu', (frm.doc.zalo_bot_phu || []).length > 0);
		}
		var dsBot = them.map(function (r) {
			var k = String(r.trang_thai || ''), ten = (r.ten_bot || ('Bot số ' + r.ma_bot)) + ' (số ' + r.ma_bot + ')';
			var c = !r.co_token ? chip('no', 'Chưa khai token', 1)
				: (!k ? chip('no', 'Chưa nối', 1) : (k.indexOf('Đã xác minh') === 0 ? chip('ok', 'Đã nối', 1)
					: chip(k.indexOf('THẤT BẠI') >= 0 ? 'err' : 'off', k.split('. ')[0], 1)));
			return '<div class="vgbc-dong"><span>' + esc(ten) + ' ' + c + '</span><span>' +
				'<button type="button" class="btn btn-default" data-zl="noi:' + esc(r.ma_bot) + '">Nối lại</button> ' +
				'<button type="button" class="btn btn-default" data-zl="token:' + esc(r.ma_bot) + '">Đổi token</button></span></div>';
		}).join('');
		f.$wrapper.html('<div class="vgbc-chips">' + tt + '</div>' +
			(dsBot ? '<div class="vgbc-zl-bot"><small>Bot thêm (khi bot chính đầy nhóm):</small>' + dsBot + '</div>' : '') +
			'<div class="vgbc-zl-nut">' +
			'<button type="button" class="btn btn-default" data-zl="noi">Nối Zalo Bot</button>' +
			'<button type="button" class="btn btn-default" data-zl="thembot">Thêm bot (bot chính đầy nhóm)</button>' +
			'<button type="button" class="btn btn-default" data-zl="guithu"' + (coNhom ? '' : ' disabled') + '>Gửi thử tới một nhóm</button>' +
			'<button type="button" class="btn btn-default" data-zl="xem">Xem trước tin mẫu</button>' +
			'<button type="button" class="btn btn-default" data-zl="kiem">Kiểm lại đường nhận</button></div>' +
			'<div class="vgbc-mo">' + (coNhom ? 'Gửi thử gửi một tin mẫu thật vào nhóm để xem bot đã tới chưa.' : 'Thêm nhóm ở mục Nhóm nhận tin bên dưới rồi mới gửi thử được.') + '</div>');
		f.$wrapper.off('click.zl').on('click.zl', '[data-zl]', function () { zaloTacVu(frm, $(this).attr('data-zl')); });
	}

	// Nguồn duy nhất cho bốn việc Zalo, dùng chung cho hàng nút trong mục và menu
	// Zalo trên thanh công cụ (Codex #447). Nối và Kiểm gọi máy chủ trên cấu hình
	// ĐÃ LƯU rồi tải lại form, nên phải chặn khi còn bản nháp.
	// v606: nối (đăng ký đường nhận) một bot theo số; '1' là bot chính.
	function noiBot(frm, ma) {
		return frappe.call({ method: 'vagabond.kenh_zalo.dang_ky_webhook', args: { bot: ma }, freeze: true, freeze_message: 'Đang nối bot với Zalo...' })
			.then(function (r) { var m = (r && r.message) || {}; frappe.msgprint({ message: m.loi_nhan || '', indicator: m.ok ? 'green' : 'orange' }); frm.reload_doc(); });
	}
	// v606: thêm bot (ma trống) hoặc đổi token bot đã có. Máy kiểm token với Zalo,
	// cất mã hoá, rồi nối luôn, nên người dùng chỉ dán token một lần là xong.
	function hopBot(frm, ma) {
		var r = (frm.doc.zalo_bot_phu || []).filter(function (x) { return x.ma_bot === ma; })[0];
		var d = new frappe.ui.Dialog({ title: ma ? 'Đổi token ' + ((r && r.ten_bot) || ('bot số ' + ma)) : 'Thêm bot Zalo', fields: [
			{ fieldtype: 'HTML', options: '<div class="vgbc-mo">' + (ma ? 'Dán token mới của bot này. Máy kiểm token với Zalo rồi nối lại.'
				: 'Dùng khi bot chính (hoặc bot thêm trước đó) đã đầy nhóm. Tạo bot mới trên Zalo Bot Manager, bật quyền vào nhóm, chép token dán vào đây. Máy kiểm token, cất mã hoá và nối bot luôn. Sau đó thêm bot mới vào nhóm Zalo và @nhắc nó một lần.') + '</div>' },
			{ fieldname: 'ten', fieldtype: 'Data', label: 'Tên gợi nhớ', default: (r && r.ten_bot) || '', description: 'Ví dụ: Bot nhóm Bếp. Để trống thì lấy tên bot trên Zalo.' },
			{ fieldname: 'token', fieldtype: 'Password', label: 'Token của bot', reqd: 1, description: 'Zalo Bot Manager > chọn bot > Token. Token không hiện lại sau khi lưu.' }
		], primary_action_label: ma ? 'Lưu và nối lại' : 'Thêm và nối bot', primary_action: function (v) {
			d.hide();
			frappe.call({ method: 'vagabond.kenh_zalo.luu_bot', args: { ma: ma || '', ten: v.ten || '', token: v.token || '' }, freeze: true, freeze_message: 'Đang kiểm token với Zalo...' })
				.then(function (x) { var m = (x && x.message) || {}; if (m.ma_bot) return noiBot(frm, m.ma_bot); frm.reload_doc(); });
		} });
		d.show();
		return d;
	}

	function zaloTacVu(frm, v) {
		v = String(v || '');
		var ma = v.indexOf(':') > 0 ? v.split(':')[1] : '';
		if (v === 'noi' || v === 'kiem' || v === 'thembot' || v.indexOf('noi:') === 0 || v.indexOf('token:') === 0) {
			if (frm.is_dirty()) { frappe.msgprint('Bấm Lưu trước (Ctrl+S), rồi mới bấm nút này.'); return; }
			if (v === 'thembot') return hopBot(frm, '');
			if (v.indexOf('token:') === 0) return hopBot(frm, ma);
			if (v === 'noi' || v.indexOf('noi:') === 0) return noiBot(frm, ma || '1');
			frappe.call({ method: 'vagabond.kenh_zalo.kiem_webhook', args: { bot: '1' }, freeze: true })
				.then(function (r) { var m = (r && r.message) || {}; frappe.msgprint({ message: m.loi_nhan || '', indicator: m.ok ? 'green' : 'orange' }); frm.reload_doc(); });
		} else if (v === 'xem') {
			frappe.call({ method: 'vagabond.kenh_zalo.xem_truoc', args: { loai: 'viec' } })
				.then(function (r) { frappe.msgprint('<pre style="white-space:pre-wrap">' + esc(((r && r.message) || {}).tin || '') + '</pre>', 'Xem trước, chưa gửi'); });
		} else if (v === 'guithu') {
			var ds = (frm.doc.zalo_nhom || []).filter(function (r) { return r.chat_id; });
			// Codex #447 vòng 2: menu thanh công cụ luôn bật, nên phải tự báo khi chưa có nhóm.
			if (!ds.length) { frappe.msgprint('Chưa có nhóm nào chọn nhóm Zalo. Bấm + Thêm nhóm nhận tin ở mục Nhóm nhận tin bên dưới, chọn nhóm Zalo đã nhắn bot, bấm Lưu rồi gửi thử.'); return; }
			if (ds.length === 1) return guiThuZalo(ds[0].chat_id, ds[0].ten_nhom || 'nhóm');
			var d = new frappe.ui.Dialog({ title: 'Gửi tin thử tới nhóm nào?', fields: [{ fieldname: 'nhom', fieldtype: 'Autocomplete', label: 'Gõ tên nhóm để tìm', reqd: 1,
				options: ds.map(function (r) { return r.ten_nhom; }) }], primary_action_label: 'Gửi', primary_action: function (val) {
				var r = ds.filter(function (x) { return x.ten_nhom === val.nhom; })[0];
				if (!r) { frappe.msgprint('Chọn đúng một nhóm trong danh sách gợi ý.'); return; }
				d.hide();
				guiThuZalo(r.chat_id, r.ten_nhom);
			} });
			d.show();
		}
	}

	// v606: tên bot cho thẻ nhóm. Bot đã xoá khỏi bảng thì máy gửi bằng bot chính.
	function tenBot(frm, ma) {
		var r = (frm.doc.zalo_bot_phu || []).filter(function (x) { return String(x.ma_bot) === String(ma); })[0];
		return r ? ((r.ten_bot || ('bot số ' + ma)) + ' (số ' + ma + ')') : ('bot số ' + ma + ' đã xoá, đang gửi bằng bot chính');
	}

	function veZaloNhom(frm) {
		var f = frm.fields_dict.zalo_nhom_the;
		if (!f) return;
		// Bảng gốc vẫn lưu dữ liệu nhưng không hiện: hai nơi sửa cùng một thứ là rối.
		if (frm.fields_dict.zalo_nhom) frm.toggle_display('zalo_nhom', false);
		var rows = frm.doc.zalo_nhom || [];
		f.$wrapper.html((rows.length ? '<div class="vgbc-zl-the">' + rows.map(function (r, i) {
			var t = VGB_CD.theNhomZalo(r);
			// v604: nhóm đã tích Tin nhận thì thẻ nói số tin và vài tên, không nói loại, chủ đề.
			return '<div class="vgbc-card"><div class="h"><b>' + esc(t.ten) + '</b>' + chip(t.trang, t.ghi, 1) + '</div>' +
				(t.tin ? '<div class="d"><small>Tin nhận:</small> ' + esc(t.tin) + '</div>' :
					'<div class="d"><small>Nhận:</small> ' + esc(t.loai) + '</div>' +
					'<div class="d"><small>Chủ đề:</small> ' + esc(t.chu_de) + '</div>') +
				'<div class="d"><small>Giờ im:</small> ' + esc(t.im) + '</div>' +
				(String(r.bot || '1') !== '1' ? '<div class="d"><small>Gửi bằng:</small> ' + esc(tenBot(frm, r.bot)) + '</div>' : '') +
				'<div class="n"><button type="button" class="btn btn-default" data-zls="' + i + '">Sửa</button>' +
				(t.guiThu ? '<button type="button" class="btn btn-default" data-zlg="' + i + '">Gửi thử</button>' : '') + '</div></div>';
		}).join('') + '</div>' : '<div class="vgbc-mo">Chưa có nhóm nào. Bấm Thêm nhóm nhận tin, chọn nhóm Zalo đã nhắn bot, tích những tin nhóm cần nhận.</div>') +
			'<div class="vgbc-zl-nut"><button type="button" class="btn btn-primary" data-zls="-1">+ Thêm nhóm nhận tin</button></div>');
		f.$wrapper.off('click.zl').on('click.zl', '[data-zls]', function () { suaNhomZalo(frm, parseInt($(this).attr('data-zls'), 10)); })
			.on('click.zl', '[data-zlg]', function () {
				var r = (frm.doc.zalo_nhom || [])[parseInt($(this).attr('data-zlg'), 10)];
				if (r && r.chat_id) guiThuZalo(r.chat_id, r.ten_nhom || 'nhóm');
			});
	}

	// Mỗi mã một ô tích có tên tiếng Việt và dòng giải thích HIỆN RA (MultiCheck của
	// Frappe chỉ để giải thích trong chú thích di chuột). Giá trị lưu vẫn là mã.
	function oChonMa(cot, dang) {
		var N = VGB_CD.ZALO_NHAN[cot];
		return VGB_CD.ZALO_DANH_MUC[cot].map(function (ma) {
			return { fieldname: cot + '__' + ma, fieldtype: 'Check', label: N[ma][0] + ' ' + N[ma][1], description: N[ma][2], default: dang.indexOf(ma) >= 0 ? 1 : 0 };
		});
	}
	function maDaChon(cot, v) {
		return VGB_CD.ZALO_DANH_MUC[cot].filter(function (ma) { return v[cot + '__' + ma]; });
	}
	// v604: phần Tin nhận của hộp Thêm/Sửa nhóm. Mỗi bộ phận một mục có nút Chọn cả
	// mục, mỗi tin một ô tích có tên và dòng giải thích hiện ra. hop() trả hộp sau khi dựng.
	function oChonTin(tach, hop) {
		var dang = tach.dang, motPhan = tach.motPhan || {};
		// v648: ô tìm tin và ô Chỉ hiện tin đã tích đứng đầu phần Tin nhận (ganTimTin nối sự kiện).
		var ra = [{ fieldtype: 'Section Break', label: 'Nhóm này nhận những tin nào?', description: VGB_CD.GHI_CHU_TIN },
			{ fieldname: 'tim_tin', fieldtype: 'Data', label: 'Tìm tin', placeholder: 'Ví dụ: đối soát, lệch tiền, bill, kho',
				description: 'Gõ vài chữ trong tên tin, gõ không dấu cũng được. Tin bị ẩn vẫn giữ ô tích.' },
			{ fieldtype: 'Column Break' },
			{ fieldname: 'chi_tin_da_tich', fieldtype: 'Check', label: 'Chỉ hiện tin đã tích' }];
		VGB_CD.tinTheoBoPhan().forEach(function (bp, i) {
			ra.push({ fieldtype: 'Section Break', label: bp.bo_phan, fieldname: 'tin_bp_' + i });
			ra.push({ fieldtype: 'Button', label: 'Chọn cả mục', fieldname: 'tin_ca_' + i, click: function () {
				var d = hop();
				if (!d) return;
				// v648: đang tìm thì chỉ tác động lên các tin đang hiện của mục.
				var ds = bp.tin.filter(function (t) { return !d.fields_dict['tin_nhan__' + t.ma].$wrapper.is(':hidden'); });
				var het = ds.every(function (t) { return d.get_value('tin_nhan__' + t.ma); });
				ds.forEach(function (t) { d.set_value('tin_nhan__' + t.ma, het ? 0 : 1); });
			} });
			bp.tin.forEach(function (t) {
				ra.push({ fieldname: 'tin_nhan__' + t.ma, fieldtype: 'Check', label: t.ten, description: t.giai_thich, default: dang.indexOf(t.ma) >= 0 ? 1 : 0 });
				// Rà #779: loại đang nhận một phần có ô "Giữ phần đang nhận" (mặc định tích).
				if (motPhan[t.ma]) ra.push({ fieldname: 'tin_mp__' + t.ma, fieldtype: 'Check', label: 'Giữ phần đang nhận',
					description: VGB_CD.chuMotPhan(t.ma, motPhan[t.ma]), default: 1 });
			});
		});
		return ra;
	}
	// v648: lọc các ô tích tin theo ô Tìm tin và ô Chỉ hiện tin đã tích, cùng phép
	// VGB_CD.khopTim với app; mục không còn tin nào thì ẩn cả mục.
	function ganTimTin(d) {
		var BP = VGB_CD.tinTheoBoPhan();
		function loc() {
			var tu = d.get_value('tim_tin') || '', chi = d.get_value('chi_tin_da_tich');
			BP.forEach(function (bp, i) {
				var con = 0;
				bp.tin.forEach(function (t) {
					var ok = VGB_CD.khopTim(VGB_CD.chuTimTin(t, bp.bo_phan), tu) && (!chi || d.get_value('tin_nhan__' + t.ma));
					d.fields_dict['tin_nhan__' + t.ma].$wrapper.toggle(!!ok);
					if (ok) con++;
				});
				var ca = d.fields_dict['tin_ca_' + i];
				if (ca) ca.$wrapper.closest('.form-section').toggle(con > 0);
			});
		}
		d.fields_dict.tim_tin.$input.on('input', loc);
		d.fields_dict.chi_tin_da_tich.$input.on('change', loc);
	}
	function tinDaChon(v, motPhan) {
		// v817: lưu mã gom theo thứ tự danh mục gom; loại một phần còn tích "Giữ phần đang
		// nhận" mà chưa tích cả loại thì lưu đúng mã nguồn cũ (rà #779).
		var giu = {};
		Object.keys(motPhan || {}).forEach(function (g) { if (v['tin_mp__' + g]) giu[g] = motPhan[g]; });
		return VGB_CD.ghepTinNhan(Object.keys(VGB_CD.ZALO_TIN_GOP).filter(function (ma) { return v['tin_nhan__' + ma]; }), giu);
	}

	// i < 0 là thêm nhóm mới. Ghi vào bảng gốc theo đúng cách lưu cũ: mã nối bằng ", ".
	function suaNhomZalo(frm, i) {
		var r = i >= 0 ? (frm.doc.zalo_nhom || [])[i] : null;
		var nhap = { ten_nhom: r ? r.ten_nhom || '' : '', chat_id: r ? r.chat_id || '' : '', im_tu: r ? r.im_tu || '' : '', im_den: r ? r.im_den || '' : '',
			bat: r ? parseInt(r.bat, 10) === 1 : true };
		var dsChat = VGB_CD.docJson(frm.doc.zalo_chat_moi) || [];
		var nhomBot = (Array.isArray(dsChat) ? dsChat : []).filter(function (x) { return String(x.loai || '').toUpperCase() === 'GROUP'; });
		var nhan = VGB_CD.nhanNhomZalo;
		var tachTin = VGB_CD.tachTinNhan(VGB_CD.tachMa(r && r.tin_nhan));
		var dang = nhomBot.filter(function (x) { return x.chat_id === nhap.chat_id; })[0];
		// Danh sách chat chỉ giữ 20 cuộc gần nhất; nhóm đã lưu từ trước mà không còn
		// trong đó vẫn phải sửa được mà không bị bắt chọn lại.
		if (nhap.chat_id && !dang) { dang = { chat_id: nhap.chat_id, dang_luu: 1, ten: nhap.ten_nhom }; nhomBot.unshift(dang); }
		var d = new frappe.ui.Dialog({
			title: i >= 0 ? 'Sửa nhóm nhận tin' : 'Thêm nhóm nhận tin',
			fields: [
				{ fieldname: 'nhom_zalo', fieldtype: 'Autocomplete', label: 'Nhóm Zalo', reqd: 1, options: nhomBot.map(nhan),
					default: dang ? nhan(dang) : '', description: nhomBot.length ? 'Gõ mã nhóm để tìm. Mã nhóm là 4 ký tự bot trả lời trong nhóm Zalo khi được @nhắc. Nhóm vừa nhắc bot chưa hiện thì tải lại trang.'
						: 'Chưa có nhóm nào nhắn bot. Thêm bot vào nhóm Zalo, @nhắc bot một lần, rồi mở lại hộp này.' },
				{ fieldname: 'ten_nhom', fieldtype: 'Data', label: 'Tên gọi trong ERP', reqd: 1, default: nhap.ten_nhom, description: 'Để bạn nhận ra nhóm, ví dụ Kế toán, Bếp.' },
				{ fieldname: 'bat', fieldtype: 'Check', label: 'Nhóm đang nhận tin', default: nhap.bat ? 1 : 0 },
			].concat(oChonTin(tachTin, function () { return d; }), [
				{ fieldtype: 'Section Break', label: 'Nhóm nhận loại tin nào?', description: 'Không tích ô nào là nhóm nhận tất cả loại tin. Đã tích tin ở phần Tin nhận thì phần này không dùng.' },
			], oChonMa('loai_tin', VGB_CD.tachMa(r && r.loai_tin)), [
				{ fieldtype: 'Section Break', label: 'Nhóm nhận chủ đề nào?', description: 'Không tích ô nào là nhóm nhận tất cả chủ đề. Đã tích tin ở phần Tin nhận thì phần này không dùng.' },
			], oChonMa('chu_de', VGB_CD.tachMa(r && r.chu_de)), [
				{ fieldtype: 'Section Break', label: 'Giờ im (không bắt buộc)', description: 'Trong giờ im chỉ Cảnh báo được gửi; tin khác gom lại gửi khi hết giờ im. Dạng giờ:phút, ví dụ 22:00 và 07:00. Để trống cả hai là không im.' },
				{ fieldname: 'im_tu', fieldtype: 'Data', label: 'Im từ', default: nhap.im_tu, placeholder: '22:00' },
				{ fieldtype: 'Column Break' },
				{ fieldname: 'im_den', fieldtype: 'Data', label: 'Im đến', default: nhap.im_den, placeholder: '07:00' },
			]),
			primary_action_label: 'Xong',
			primary_action: function (v) {
				var x = nhomBot.filter(function (y) { return nhan(y) === v.nhom_zalo; })[0];
				var chat = x ? x.chat_id : '';
				if (!chat) { frappe.msgprint('Chọn đúng một nhóm Zalo trong danh sách gợi ý.'); return; }
				var row = r || frm.add_child('zalo_nhom');
				var gt = { ten_nhom: String(v.ten_nhom || '').trim(), chat_id: chat, bat: v.bat ? 1 : 0,
					loai_tin: maDaChon('loai_tin', v).join(', '), chu_de: maDaChon('chu_de', v).join(', '),
					tin_nhan: tinDaChon(v, tachTin.motPhan).join(', '),
					im_tu: String(v.im_tu || '').trim(), im_den: String(v.im_den || '').trim() };
				Object.keys(gt).forEach(function (k) { frappe.model.set_value(row.doctype, row.name, k, gt[k]); });
				d.hide();
				frm.refresh_field('zalo_nhom');
				frm.dirty();
				veZalo(frm);
				frappe.show_alert({ message: 'Đã ghi vào trang. Bấm Lưu (Ctrl+S) để áp dụng.', indicator: 'blue' });
			},
		});
		if (r) {
			d.set_secondary_action_label('Xoá nhóm này');
			d.set_secondary_action(function () {
				frappe.confirm('Xoá nhóm ' + esc(nhap.ten_nhom || '') + ' khỏi danh sách nhận tin? Bấm Lưu sau đó mới áp dụng.', function () {
					frappe.model.clear_doc(r.doctype, r.name);
					d.hide();
					frm.refresh_field('zalo_nhom');
					frm.dirty();
					veZalo(frm);
				});
			});
		}
		d.show();
		ganTimTin(d);
		return d;
	}

	function veZalo(frm) { veZaloNut(frm); veZaloNhom(frm); }

	function thuGreenSM(frm) {
		if (frm.is_dirty()) { frappe.msgprint('Bấm Lưu trước rồi mới thử kết nối GreenSM.'); return; }
		frappe.call({ method: 'vagabond.greensm.thu_ket_noi', freeze: true, freeze_message: 'Đang thử kết nối GreenSM...' }).then(function (r) {
			var m = r.message || {};
			var dong = (m.buoc || []).map(function (b) { return '<li>' + frappe.utils.escape_html(b) + '</li>'; }).join('');
			frappe.msgprint({ title: m.ok ? 'GreenSM kết nối được' : 'GreenSM chưa chạy hết chuỗi', indicator: m.ok ? 'green' : 'orange',
				message: '<ul style="padding-left:18px;margin:0">' + dong + '</ul>' });
		});
	}

	/* v653 WhatsApp đường phụ: ba nút như màn Cài đặt lõi trên app. Máy chủ đọc
	   PIN và token, không trả ra trình duyệt. */
	function waTacVu(frm, viec) {
		if (viec !== 'trang_thai' && frm.is_dirty()) { frappe.msgprint('Bấm Lưu trước rồi mới bấm nút này.'); return; }
		var m = { trang_thai: 'vagabond.whatsapp.trang_thai', kich_hoat: 'vagabond.whatsapp.kich_hoat', su_kien: 'vagabond.whatsapp.dang_ky_su_kien' }[viec];
		frappe.call({ method: m, freeze: true, freeze_message: 'Đang hỏi Meta...' }).then(function (r) {
			var k = r.message || {};
			if (viec === 'su_kien') { frappe.show_alert({ message: 'Meta đã nhận đăng ký nhận sự kiện.', indicator: 'green' }); return; }
			var kh = k.khai || {};
			var e = frappe.utils.escape_html;
			frappe.msgprint({ title: 'Số WhatsApp: ' + e(k.nhan || ''), indicator: k.chip === 'ok' ? 'green' : (k.chip === 'err' ? 'red' : 'orange'),
				message: [['token', 'Token'], ['pin', 'PIN'], ['app_secret', 'App Secret'], ['verify_token', 'Verify token']].map(function (x) {
					return x[1] + ': ' + (kh[x[0]] ? 'Đã khai' : 'Chưa khai');
				}).join('<br>') + (k.token_loi ? '<br><b>' + e(k.token_loi) + '</b>' : '') + (k.loi ? '<br>' + e(k.loi) : '') });
		});
	}

	/* v661 (anh Việt 15/11/2026): Gửi thử WhatsApp, gửi thẳng qua WhatsApp một mã
	   thử tới số gõ vào, không đi Zalo trước. Cùng hàm với nút trên app. */
	function waGuiThu(frm) {
		if (frm.is_dirty()) { frappe.msgprint('Bấm Lưu trước rồi mới bấm nút này.'); return; }
		frappe.prompt([{ fieldname: 'so', fieldtype: 'Data', label: 'Số nhận tin thử', reqd: 1,
			description: 'Số Việt Nam (0901 486 556) hoặc số nước ngoài có dấu + ở đầu. Mã thử không đăng nhập được gì.' }],
		function (v) {
			frappe.call({ method: 'vagabond.whatsapp.gui_thu', args: { so: v.so }, freeze: true, freeze_message: 'Đang gửi thử...' }).then(function (r) {
				var k = r.message || {};
				frappe.msgprint({ title: 'Đã gửi tin thử WhatsApp', indicator: 'green',
					message: 'Đã gửi tới ' + frappe.utils.escape_html(k.so || '') + '. Mã thử trong tin là ' + frappe.utils.escape_html(k.ma || '') + '.' });
			});
		}, 'Gửi thử WhatsApp', 'Gửi');
	}

	frappe.ui.form.on('Vagabond Settings', {
		onload(frm) {
			if (!document.getElementById('vgb-cd-css')) $('<style id="vgb-cd-css"></style>').text(CSS).appendTo('head');
		},
		refresh(frm) {
			[['Nối Zalo Bot', 'noi'], ['Thêm bot (bot chính đầy nhóm)', 'thembot'], ['Kiểm lại đường nhận', 'kiem'], ['Xem trước tin mẫu', 'xem'], ['Gửi thử tới một nhóm', 'guithu']].forEach(function (x) {
				frm.add_custom_button(x[0], function () { zaloTacVu(frm, x[1]); }, 'Zalo');
			});
			// v612: chạy đủ chuỗi danh sách xe, báo giá, tạo đơn, xem đơn trên môi trường
			// thử GreenSM, để GreenSM nghiệm thu bước tích hợp trước khi cấp khoá thật.
			frm.add_custom_button('Thử kết nối GreenSM', function () { thuGreenSM(frm); }, 'Giao hàng');
			[['Xem trạng thái số WhatsApp', 'trang_thai'], ['Kích hoạt số WhatsApp', 'kich_hoat'], ['Đăng ký nhận sự kiện', 'su_kien']].forEach(function (x) {
				frm.add_custom_button(x[0], function () { waTacVu(frm, x[1]); }, 'WhatsApp');
			});
			frm.add_custom_button('Gửi thử WhatsApp', function () { waGuiThu(frm); }, 'WhatsApp');
			$(frm.wrapper).addClass('vgb-cd');
			vgb_nap_cd_chung().then(function () {
				veThanh(frm);
				veChipMuc(frm);
				veLoiO(frm);
				veMatKhau(frm);
				veChipChon(frm);
				veDuLieuApp(frm);
				veZalo(frm);
			}, function (e) { frappe.show_alert({ message: e.message, indicator: 'orange' }); });
		},
		diem_chu_ky(frm) { vgb_nap_cd_chung().then(function () { veChipChon(frm); }); },
		ngan_hang_bin(frm) { vgb_nap_cd_chung().then(function () { veChipChon(frm); }); },
		// v596: sửa địa chỉ Ahamove thì câu đỏ dưới ô và tóm tắt đầu trang đổi ngay, không chờ Lưu.
		ahamove_base(frm) { vgb_nap_cd_chung().then(function () { veLoiO(frm); veThanh(frm); veChipMuc(frm); }); },
	});
	// Chỉ cho ca kiểm node (hanh_vi/cai_dat_568.js); trên trình duyệt không có module.
	if (typeof module !== 'undefined' && module.exports) module.exports._desk = { veNganHang: veNganHang, veChipMuc: veChipMuc, veThanh: veThanh, veLoiO: veLoiO,
		veZalo: veZalo, suaNhomZalo: suaNhomZalo, zaloChonTinHtml: zalo_chon_tin_html,
		zaloLocTin: zalo_loc_tin, zaloChonCaMuc: zalo_chon_ca_muc, ganTimTin: ganTimTin };
})();

// v716 (anh Việt 04/12/2026): IndexNow cho Bing. Hai nút ở mục "IndexNow cho Bing" của tab
// Web & quảng cáo. Máy chủ kiểm lại quyền ở từng hàm (vagabond.indexnow).
frappe.ui.form.on('Vagabond Settings', {
	indexnow_tao_khoa(frm) {
		const lam = function () {
			frappe.call({method: 'vagabond.indexnow.tao_khoa_moi', type: 'POST', freeze: true, freeze_message: 'Đang tạo khoá...'}).then(function (r) {
				const m = r.message || {};
				frappe.msgprint({title: 'Đã tạo khoá IndexNow', indicator: 'green',
					message: 'Khoá mới đã lưu. Tệp khoá: <a href="' + frappe.utils.escape_html(m.tep || '') + '" target="_blank" rel="noopener">' + frappe.utils.escape_html(m.tep || '') + '</a>'});
				frm.reload_doc();
			});
		};
		if (frm.is_dirty()) return frappe.msgprint('Bấm Lưu các thay đổi đang dở trước khi tạo khoá.');
		if (frm.doc.indexnow_khoa) frappe.confirm('Đã có khoá. Tạo khoá mới thì khoá cũ hết dùng được, Bing sẽ đối chiếu theo khoá mới. Tạo khoá mới?', lam);
		else lam();
	},
	indexnow_gui_het(frm) {
		if (frm.is_dirty()) return frappe.msgprint('Bấm Lưu các thay đổi đang dở trước khi gửi.');
		frappe.confirm('Gửi toàn bộ trang trong sơ đồ trang (sitemap) cho Bing?', function () {
			frappe.call({method: 'vagabond.indexnow.gui_toan_bo', type: 'POST', freeze: true, freeze_message: 'Đang gửi cho Bing...'}).then(function (r) {
				const m = r.message || {};
				frappe.msgprint({title: 'Gửi sitemap cho Bing', indicator: m.that ? 'green' : 'orange',
					message: frappe.utils.escape_html((m.so || 0) + ' URL · ' + (m.ket_qua || ''))});
				frm.reload_doc();
			});
		});
	}
});
