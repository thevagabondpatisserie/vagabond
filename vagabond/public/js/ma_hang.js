/* Tên và số mã trên form Item của máy tính (v1004, anh Việt chốt 23/12/2026).
 *
 * Thay Client Script "Item - Tự ghép tên & sinh mã" nằm trong cơ sở dữ liệu (bản vá
 * v1004_form_ma_hang tắt đoạn đó). Khác bản cũ hai điểm:
 *  - hàng mua vào: tên mã CHỈ là ô Tên mặt hàng, không nối Quy cách và Thương hiệu;
 *  - số mã do máy chủ cấp lúc lưu (quy_tac_ma.cap_so), form không tự đếm số.
 * Hàng bán (bánh, nước) vẫn nối size và mùa vào tên vì đó là hàng khác nhau.
 * Quy tắc tên từng loại do máy chủ kiểm, không chép lại ở đây. */
(function () {
	var CHO_SO = 'Máy cấp số khi lưu';
	var MUA_VAO = ['NVLT', 'SNVL', 'CCDC', 'SCDC', 'TSCD', 'BPKG', 'VVPP'];
	var NHAN = [
		{ p: ['BAWC', 'BAEN', 'BACF', 'BANU', 'BASS', 'BAWS', 'BATP', 'BAEV', 'BAPK', 'FCFA', 'KMCB'], l: ['Tên bánh', 'Size', 'Năm (nếu theo mùa)'] },
		{ p: ['NUCC', 'NUCF', 'NUIC', 'NUMC', 'NUTR', 'NUTP', 'BTPN'], l: ['Tên nước', 'Size', 'Nóng / Lạnh'] },
		{ p: ['DVTI', 'DVBH'], l: ['Tên dịch vụ', 'Đơn vị / Số hợp đồng', 'Thương hiệu'] }
	];
	var LOAI = {
		'Thành phẩm': ['BAWC', 'BAEN', 'BACF', 'BANU', 'BASS', 'BAWS', 'FCFA', 'NUCC', 'NUCF', 'NUIC', 'NUMC', 'NUTR'],
		'Bán thành phẩm': ['BTPB', 'BTPN', 'NBTP'],
		'Nguyên vật liệu': ['NVLT', 'SNVL'],
		'Khác (Công cụ dụng cụ, ...)': ['CCDC', 'SCDC', 'BPKG', 'TSCD', 'VVPP'],
		'Dịch vụ': ['DVTI', 'DVBH']
	};

	/* Đọc Mã master của nhóm rồi gọi tiếp. Trả lời về trễ khi người dùng đã đổi nhóm thì bỏ. */
	function tienTo(frm, tiep) {
		var nhom = frm.doc.item_group, ma = frm.doc.name;
		if (!nhom) return;
		frappe.db.get_value('Item Group', nhom, 'custom_ma_master').then(function (r) {
			if (frm.doc.item_group !== nhom || frm.doc.name !== ma) return;
			tiep((r.message && r.message.custom_ma_master) || '');
		});
	}

	function datNhan(frm) {
		tienTo(frm, function (tt) {
			var mua = MUA_VAO.indexOf(tt) > -1;
			var l = ['Tên mặt hàng', 'Quy cách', 'Thương hiệu'];
			NHAN.forEach(function (n) { if (n.p.indexOf(tt) > -1) l = n.l; });
			['custom_ten_mat_hang', 'custom_quy_cach', 'custom_thuong_hieu'].forEach(function (o, i) {
				frm.set_df_property(o, 'label', l[i]);
			});
			frm.set_df_property('custom_ten_mat_hang', 'description', mua ? 'Chỉ ghi tên hàng. Hãng, model, cách đóng gói ghi ở hai ô dưới.' : '');
			frm.set_df_property('custom_quy_cach', 'description', mua ? 'Model, tiêu chuẩn, cách đóng gói. Không vào tên mã.' : '');
			frm.set_df_property('custom_thuong_hieu', 'description', mua ? 'Hãng được mua, nhiều hãng cách nhau dấu chấm phẩy. Không vào tên mã.' : '');
		});
	}

	function ghepTen(frm, o) {
		var ten = String(frm.doc.custom_ten_mat_hang || '').trim();
		if (!ten) return;
		if (!frm.doc.item_group) return void frm.set_value('item_name', ten);
		tienTo(frm, function (tt) {
			var mua = MUA_VAO.indexOf(tt) > -1;
			if (mua && o !== 'custom_ten_mat_hang') return;
			var phan = mua ? [frm.doc.custom_ten_mat_hang] :
				[frm.doc.custom_ten_mat_hang, frm.doc.custom_quy_cach, frm.doc.custom_thuong_hieu];
			frm.set_value('item_name', phan.map(function (x) { return String(x || '').trim(); }).filter(Boolean).join(', '));
		});
	}

	function choSo(frm) {
		if (!frm.is_new()) return;
		frm.set_df_property('item_code', 'read_only', 1);
		if (frm.doc.item_code === CHO_SO) return;
		/* ERPNext chép ô Mã hàng xuống ô Tên khi tên còn trống: gỡ ra ngay. */
		frm.set_value('item_code', CHO_SO).then(function () {
			if (frm.doc.item_name === CHO_SO) frm.set_value('item_name', '');
		});
	}

	function doiNhom(frm) {
		datNhan(frm);
		if (!frm.is_new() || !frm.doc.item_group) return;
		tienTo(frm, function (tt) {
			Object.keys(LOAI).forEach(function (k) { if (LOAI[k].indexOf(tt) > -1) frm.set_value('custom_loai_hang', k); });
		});
		ghepTen(frm, 'custom_ten_mat_hang');
	}

	function ean13(so) {
		var d = '200' + String(so).padStart(9, '0'), s = 0;
		for (var i = 0; i < 12; i++) s += parseInt(d.charAt(i), 10) * (i % 2 === 0 ? 1 : 3);
		return d + String((10 - (s % 10)) % 10);
	}

	function sinhMaVach(frm) {
		if ((frm.doc.barcodes || []).some(function (b) { return (b.barcode || '').indexOf('200') === 0; })) {
			frappe.show_alert({ message: 'Món này đã có mã vạch nội bộ (200...)', indicator: 'orange' });
			return;
		}
		frappe.call({ method: 'frappe.client.get_list', args: { doctype: 'Item Barcode', parent: 'Item', filters: [['barcode', 'like', '200%']],
			fields: ['barcode'], order_by: 'barcode desc', limit_page_length: 1 } }).then(function (r) {
			var so = 1;
			if (r.message && r.message.length) {
				var n = parseInt(r.message[0].barcode.substring(3, 12), 10);
				if (!isNaN(n)) so = n + 1;
			}
			var ma = ean13(so), dong = frm.add_child('barcodes');
			dong.barcode = ma; dong.barcode_type = 'EAN-13';
			frm.refresh_field('barcodes');
			frm.dirty();
			frappe.show_alert({ message: 'Đã sinh mã vạch ' + ma + '. Bấm Lưu để ghi nhận.', indicator: 'green' });
		});
	}

	frappe.ui.form.on('Item', {
		custom_ten_mat_hang: function (frm) { ghepTen(frm, 'custom_ten_mat_hang'); },
		custom_quy_cach: function (frm) { ghepTen(frm, 'custom_quy_cach'); },
		custom_thuong_hieu: function (frm) { ghepTen(frm, 'custom_thuong_hieu'); },
		item_group: doiNhom,
		custom_loai_hang: function (frm) {
			if (!frm.is_new() || ['Thành phẩm', 'Bán thành phẩm'].indexOf(frm.doc.custom_loai_hang) === -1) return;
			if (!(frm.doc.barcodes && frm.doc.barcodes.length)) sinhMaVach(frm);
		},
		onload_post_render: function (frm) {
			if (!frm.is_new()) return;
			if (frm.doc.item_group) frm.set_value('item_group', '');
			if (frm.doc.stock_uom) frm.set_value('stock_uom', '');
		},
		refresh: function (frm) {
			choSo(frm);
			if (!frm.is_new()) frm.set_df_property('item_code', 'read_only', 0);
			if (frm.doc.item_group) datNhan(frm);
			if (frm.fields_dict.barcodes && !frm.__vgb_bc_btn) {
				frm.fields_dict.barcodes.grid.add_custom_button('Sinh mã vạch nội bộ', function () { sinhMaVach(frm); });
				frm.__vgb_bc_btn = true;
			}
		}
	});
})();
