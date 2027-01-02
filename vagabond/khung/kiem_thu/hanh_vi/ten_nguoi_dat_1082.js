/* v1082: các hàm tên người đặt của thẻ Tạo đơn, chạy THẬT từ 97-hop-thu.js. Tên bịa. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8');
function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Không thấy hàm ' + ten);
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}
var c = { h: function (s) { return String(s); } };
vm.createContext(c);
vm.runInContext(['htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkDatDiaChi', 'htkDoiAi'].map(cat).join('\n') +
  "\nvar HTK_O_DOI = [['ten', 'Tên người đặt']];", c);
var ra = {};
/* Chưa rõ: có hai nút. Chạm Anh: tên máy điền đổi theo, hết hàng nút. */
var d = { goi: { ten: 'Lê Thử', tu: 'kenh', xung: '' } }, p = { ten: 'Lê Thử', ten_may: 'Lê Thử', ten_tu: 'kenh' };
ra.hai_nut = /data-goi="Anh"/.test(c.htkHangGoi(d, p)) && /data-goi="Chị"/.test(c.htkHangGoi(d, p));
c.htkNhanGoi(d, p, { ten: 'Anh Lê Thử', tu: 'kenh', xung: 'Anh' });
ra.may_dien_doi = p.ten === 'Anh Lê Thử' && p.ten_may === 'Anh Lê Thử';
ra.het_hang = c.htkHangGoi(d, p) === '';
/* Tên Sales gõ: chỉ thêm, đổi chữ đầu; vẫn cho lấy lại tên gợi ý. */
p = { ten: 'Bảy Thử', ten_may: 'Lê Thử', sales_sua: ['ten'] }; d = { goi: { ten: 'Lê Thử', tu: 'kenh', xung: '' } };
c.htkNhanGoi(d, p, { ten: 'Anh Lê Thử', tu: 'kenh', xung: 'Anh' });
ra.sales_go = p.ten === 'Anh Bảy Thử';
c.htkNhanGoi(d, p, { ten: 'Chị Lê Thử', tu: 'kenh', xung: 'Chị' });
ra.doi_sang_chi = p.ten === 'Chị Bảy Thử';
ra.lay_lai = /data-dungten/.test(c.htkHangGoi(d, p));
/* Sales đã xoá tên: đổi cách gọi thì đặt lại gợi ý. */
/* Trợ lý đọc tên thật: thay nick, không thay tên hồ sơ hay tên Sales gõ. */
p = { ten: 'nick thử', ten_may: 'nick thử', ten_tu: 'kenh' }; c.htkGhepAi(p, { ten: 'Anh Hai Thử' });
ra.ai_thay_nick = p.ten === 'Anh Hai Thử' && p.ai_dien.join() === 'ten';
p = { ten: 'Anh Lê Thử', ten_may: 'Anh Lê Thử', ten_tu: 'ho_so' }; c.htkGhepAi(p, { ten: 'Anh Hai Thử' });
ra.ai_giu_ho_so = p.ten === 'Anh Lê Thử';
p = { ten: 'Bảy', ten_may: 'nick', ten_tu: 'kenh' }; c.htkGhepAi(p, { ten: 'Anh Hai Thử' });
ra.ai_giu_sales = p.ten === 'Bảy';
/* Cùng tên, khác chữ gọi thì không báo Khách vừa đổi thông tin. */
ra.khong_bao_doi = c.htkDoiAi({ ten: 'Lê Thử' }, { ten: 'Anh Lê Thử' }).length === 0;
ra.van_bao_doi = c.htkDoiAi({ ten: 'Lê Thử' }, { ten: 'Anh Bảy' }).length === 1;
ra.so_ten = c.htkTenTran('Mr. LÊ  Thử') === c.htkTenTran('Anh Lê Thử') && c.htkTenTran('Anh') === 'anh';
process.stdout.write(JSON.stringify(ra));
