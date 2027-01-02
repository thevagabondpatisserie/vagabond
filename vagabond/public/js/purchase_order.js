/* v1056 (anh Việt 25/12/2026): ô Thuế suất của đơn đã chọn thì máy chủ dựng lại dòng thuế theo ô đó lúc lưu,
   nên các đường cũ (mẫu đầu phiếu, mẫu từng món, tự sửa bảng thuế) không còn tác dụng trên đơn này. */
function vgbDaChonThue(frm) {
	return !!frm.doc.vgb_thue_chon && frm.doc.vgb_thue_chon !== 'Chưa chọn';
}
function vgbKhoaBangThue(frm) {
	frm.set_df_property('taxes', 'read_only', vgbDaChonThue(frm) || Number(frm.doc.vgb_thue_theo_mau) ? 1 : 0);
}
function vgbDoiThueChon(frm) {
	vgbKhoaBangThue(frm);
	if (frm.doc.docstatus === 0) frappe.show_alert({message: 'Thuế và tổng cộng tính lại theo Thuế suất của đơn khi bấm Lưu.', indicator: 'orange'}, 7);
}

/* #227: chọn mẫu đầu phiếu 5% nhưng dòng mang mẫu 8% vẫn tính 8%.
   Giữ thuế nhiều mức, đồng thời cho người dùng chọn rõ khi muốn áp cả đơn.
   Bỏ mẫu từng món bằng chuỗi rỗng để core dùng mẫu đầu phiếu. Không chọn
   template 5% ngoài danh mục món: core có thể đổi nó về 8% khi lưu. */
function vgbTheoThueDauPhieu(frm) {
	if (!vgbDaChonThue(frm) && !Number(frm.doc.vgb_thue_theo_mau)) return;
	(frm.doc.items || []).forEach(function (dong) {
		dong.item_tax_template = '';
		dong.item_tax_rate = '{}';
	});
}

/* v650: mẫu thuế của món khai cả 1331 lẫn 33311 nên ERPNext tự thêm hai dòng
   thuế, đơn mua tính thuế hai lần. Bỏ dòng 33311 máy tự thêm (thuế suất 0)
   khi đã có dòng 1331, cùng luật với máy chủ (thue_don_mua.dong_thue_ra_tu_them). */
function vgbBoThueRaTuThem(frm) {
  var ds = frm.doc.taxes || [];
  var coVao = ds.some(function (r) { return /^1331( |$)/.test(r.account_head || ''); });
  if (!coVao) return;
  var giu = ds.filter(function (r) {
    return !(/^33311/.test(r.account_head || '') && r.charge_type === 'On Net Total' && !Number(r.rate));
  });
  if (giu.length === ds.length) return;
  giu.forEach(function (r, i) { r.idx = i + 1; });
  frm.doc.taxes = giu;
}

function vgbThueDonMua(frm) {
	vgbKhoaBangThue(frm);
	/* Core gọi lại hàm tính này sau khi tải mẫu theo đơn giá. Chặn trên
	   đúng instance PO để phản hồi chậm không nạp lại 8% trên màn hình. */
	if (!frm.cscript.vgbDaGiuThue) {
		var tinhGoc = frm.cscript.calculate_taxes_and_totals;
		frm.cscript.calculate_taxes_and_totals = function () {
			vgbTheoThueDauPhieu(frm);
			vgbBoThueRaTuThem(frm);
			return tinhGoc.apply(this, arguments);
		};
		frm.cscript.vgbDaGiuThue = true;
	}
	frm.set_df_property('taxes_and_charges', 'description',
		'Bật Dùng mẫu thuế đầu phiếu cho mọi món để áp cả đơn. Tắt để dùng thuế riêng từng món.');
	var cot = frm.fields_dict.items && frm.fields_dict.items.grid;
	if (cot) {
		cot.update_docfield_property('item_tax_template', 'in_list_view', 1);
		cot.update_docfield_property('item_tax_template', 'label', 'Mẫu thuế từng món');
	}
	if (frm.doc.docstatus !== 0 || !frm.doc.taxes_and_charges || vgbDaChonThue(frm)) return;
	frm.add_custom_button('Áp mẫu thuế đã chọn cho mọi dòng', function () {
		var tenMau = frm.doc.taxes_and_charges, congTy = frm.doc.company;
		frappe.confirm('Áp ' + frappe.utils.escape_html(tenMau) + ' cho mọi dòng? Mẫu thuế riêng hiện có sẽ được thay trên đơn này.', async function () {
			if (frm.doc.docstatus !== 0 || frm.doc.taxes_and_charges !== tenMau || frm.doc.company !== congTy) return;
			await frm.set_value('vgb_thue_theo_mau', 1);
			if (!Number(frm.doc.vgb_thue_theo_mau)) return;
			vgbTheoThueDauPhieu(frm);
			await frm.trigger('calculate_taxes_and_totals');
			frm.refresh_field('items');
			frappe.show_alert({message: 'Các dòng đã dùng mẫu thuế đầu phiếu. Kiểm tổng rồi lưu đơn.', indicator: 'green'});
		});
	});
}

/* v930 (anh Việt họp Kho 21/12/2026): đơn đã ghi sổ còn chờ giao có hai nút Huỷ phần chưa
   giao, Hẹn lại ngày giao như app (don_mua_cho.py). Lập đơn mới cho món còn đơn cũ
   quá hẹn chỉ được nhắc, không chặn. Trạng thái đọc từ máy chủ (một nguồn chữ "quá hẹn"). */
function vgbDonChoGiaoCau(t) {
	if (!t || !t.cho_giao) return null;
	if (t.dang_nhan) return {mau: 'blue', cau: 'Kho đang nhận hàng của đơn này, phiếu nhập kho chưa ghi sổ. Nhắc Kho ghi sổ phiếu nhập, đừng huỷ phần chưa giao.'};
	if (t.qua_hen) return {mau: 'red', cau: 'Trễ hẹn ' + t.tre_ngay + ' ngày, nhà cung cấp chưa giao đủ. Hỏi nhà cung cấp rồi bấm Huỷ phần chưa giao hoặc Hẹn lại ngày giao, để đơn mới không bị giao gộp.'};
	return null;
}

function vgbDonChoGiao(frm) {
	if (frm.doc.docstatus !== 1 || frm.is_new()) return;
	var ten = frm.doc.name;
	frappe.call({method: 'vagabond.don_mua_cho.tinh_trang', args: {don: ten}}).then(function (r) {
		var t = r && r.message;
		if (!t || frm.doc.name !== ten || !t.cho_giao) return;
		var c = vgbDonChoGiaoCau(t);
		if (c) frm.dashboard.set_headline_alert(frappe.utils.escape_html(c.cau), c.mau);
		if (!t.sua) return;
		var nhom = 'Đơn chưa giao';
		frm.add_custom_button('Hẹn lại ngày giao', function () {
			frappe.prompt([
				{fieldname: 'ngay', fieldtype: 'Date', label: 'Nhà cung cấp hứa giao ngày', reqd: 1, default: frappe.datetime.add_days(frappe.datetime.get_today(), 1)},
				{fieldname: 'ly_do', fieldtype: 'Data', label: 'Ghi chú', default: 'nhà cung cấp hứa giao'}
			], function (v) {
				frappe.call({method: 'vagabond.don_mua_cho.hen_lai', args: {don: ten, ngay: v.ngay, ly_do: v.ly_do}, freeze: true}).then(function () {
					frappe.show_alert({message: 'Đã hẹn lại ngày giao', indicator: 'green'});
					frm.reload_doc();
				});
			}, 'Hẹn lại ngày giao', 'Lưu');
		}, nhom);
		frm.add_custom_button('Huỷ phần chưa giao', function () {
			frappe.prompt([{fieldname: 'ly_do', fieldtype: 'Small Text', label: 'Vì sao (ví dụ: nhà cung cấp báo hết hàng)', reqd: 1},
				{fieldname: 'mua_lai', fieldtype: 'Check', label: 'Mua lại phần thiếu: đưa vào Gom yêu cầu mua', default: 0,
					description: 'Bộ phận đã xin lại món này rồi thì đừng tích, kẻo mua trùng.'}], function (v) {
				frappe.confirm('Kho sẽ không nhận phần còn lại của đơn ' + frappe.utils.escape_html(ten) + ' nữa. Số đã đặt, đã nhận giữ nguyên; mở lại được nếu huỷ nhầm. Huỷ phần chưa giao?', function () {
					frappe.call({method: 'vagabond.don_mua_cho.huy_phan_chua_giao', args: {don: ten, ly_do: v.ly_do, mua_lai: v.mua_lai ? 1 : 0}, freeze: true}).then(function (r) {
						var p = r && r.message && r.message.phieu;
						frappe.show_alert({message: p ? 'Đã huỷ. Phần thiếu đã vào Gom yêu cầu mua' : 'Đã huỷ phần chưa giao', indicator: 'green'});
						frm.reload_doc();
					});
				});
			}, 'Huỷ phần chưa giao', 'Tiếp tục');
		}, nhom);
	});
}

frappe.ui.form.on('Purchase Order', {
	refresh: function (frm) { vgbThueDonMua(frm); vgbDonChoGiao(frm); },
	vgb_thue_chon: function (frm) { vgbDoiThueChon(frm); },
	vgb_thue_gom: function (frm) { vgbDoiThueChon(frm); },
	vgb_thue_theo_mau: async function (frm) {
		vgbKhoaBangThue(frm);
		if (Number(frm.doc.vgb_thue_theo_mau)) {
			if (frm.doc.shipping_rule) {
				await frm.set_value('vgb_thue_theo_mau', 0);
				frappe.msgprint('Đơn có quy tắc phí vận chuyển riêng. Giữ thuế từng món để không mất phí.');
				return;
			}
			// Cùng nguồn với máy chủ: bỏ cả bảng thuế đã chỉnh tay trước đó.
			await frm.trigger('taxes_and_charges');
		}
		vgbTheoThueDauPhieu(frm);
		await frm.trigger('calculate_taxes_and_totals');
		frm.refresh_field('items');
	},
	taxes_and_charges: function (frm) {
		vgbThueDonMua(frm);
		if ((frm.doc.items || []).some(function (r) { return r.item_tax_template; })) {
			frappe.show_alert({message: 'Đơn có thuế riêng từng món. Muốn đổi toàn bộ, bấm Áp mẫu thuế đã chọn cho mọi dòng.', indicator: 'orange'}, 10);
		}
	}
});
