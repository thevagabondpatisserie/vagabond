'use strict';
const assert = require('assert');
const {run,g,tl} = require('./phan_quyen_a_1113.cjs');
(async function () {
  let calls=[];
  const reply={
    'vagabond.bao_cao_ns.cai_dat_tong_quan':{chi_doc:1,bo_phan:[{ten:'Bếp thử'}]},
    'vagabond.cham_cong.cai_dat_xem':{chi_doc:1,bo_phan:[{ten:'Bếp thử'}]},
    'vagabond.cham_cong.cai_dat_xem_nsq':{chi_doc:1,bo_phan:[{ten:'Bếp thử'}]},
    'vagabond.bao_cao_ns.bao_cao_tong_quan':{chi_doc:1,thang:'2026-12',bo_phan:[{ten:'Bếp thử',quan_so:2,moi:1,nghi:0,so_ca:5,gio_cong:40}],thu_viec:[]},
    'vagabond.bien_dong_ns.ds':{chi_doc:1,dong:[{ma:'BD-A',ho_ten:'Nhân viên thử',ten_bo_phan:'Bếp thử',loai:'Nghỉ việc',tt:'Chờ duyệt',ngay:'2026-12-01'}],ghi:0,luong:0,ke_toan:0,hom_nay:'2026-12-28'},
    'vagabond.thu_viec.nhan_vien':{chi_doc:1,dong:[{k:'HS-A',ho_ten:'Nhân viên thử',ten_bo_phan:'Bếp thử',ngay_vao:'2026-12-01',chu:'Đang làm'}],hom_nay:'2026-12-28',quyen_danh_gia:0,chuyen_ho_so:0,ghi_nhan_tv:0},
    'vagabond.moi_nhan_vien.danh_sach':{chi_doc:1,dong:[{k:'HS-A',ho_ten:'Nhân viên thử',ten_bo_phan:'Bếp thử',ngay_moi:'2026-12-01',tt:'Chờ điền'}]},
    'vagabond.kpi.danh_sach':{chi_doc:1,ky:'2026-12',ds:[{name:'K-A',ten_nguoi:'Nhân viên thử',ky:'2026-12',bo_phan:'Bếp thử',trang_thai:'Chờ quản lý'}]},
    'vagabond.kpi.cai_dat':{chi_doc:1,so_bo:1,so_bac:2,sua_duoc:0},
    'vagabond.tuyen_dung.tong_quan':{chi_doc:1,rows:[{name:'UV-A',ho_ten:'Ứng viên thử',ten_vi_tri:'Bếp thử',bo_phan:'BP-A',trang_thai:'Mới',creation:'2026-12-01'}]}
  };
  g.reply=async(m,a)=>{if(m==='vagabond.chuong.dem')return {};calls.push([m,a]);assert(m in reply,'API chưa khai '+m);return JSON.parse(JSON.stringify(reply[m]));};
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.masterUser=S.user;TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
  for(const [cell,fn] of [['TD','scrTuyenDung()']]){
    run('TC_QUYEN.ma={};');calls=[];await run(fn);assert.strictEqual(calls.length,0,cell+' bị thu');
    run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);assert(calls.length,cell+' đọc');
    const body=tl.getElementById('vgbBody');assert(body.textContent.includes('Ứng viên thử'));
    assert.strictEqual((body.textContent.match(/Đang ẩn/g)||[]).length,1);
    assert(!/undefined|NaN|Bấm nút \+/.test(body.textContent));
    assert(!body.querySelector('[data-td-doc]'),'TD chỉ xem không mở chi tiết thừa');
    assert(!tl.querySelector('[data-tdthemhs]')&&!tl.querySelector('[data-tdchamlai]')&&!tl.querySelector('a[href*="xem_cv"]'));
  }
  for(const [cell,fn] of [['KPI','scrKPI()'],['KPICD','scrKPICau()'],['NSNV','scrNv()'],['NSMOI','scrMoiNv()'],['NSCD','scrNsCdGom()'],['NSCDC','scrCdCc()'],['NSQ','scrQuyenNs()'],['NSBAO','scrNsBaoCao()'],['NSBD','scrBienDong()']]){
    run('TC_QUYEN.ma={};');calls=[];await run(fn);assert.strictEqual(calls.length,0);
    run('TC_QUYEN.ma={'+cell+':true};kpiMa="K-A";');calls=[];await run(fn);assert(calls.length);
    const text=tl.getElementById('vgbBody').textContent;assert.strictEqual((text.match(/Đang ẩn/g)||[]).length,1);
    assert(!tl.getElementById('vgbBody').querySelector('[data-kpi-doc]'),'KPI chỉ xem không mở chi tiết thừa');
    assert(!/undefined|NaN/.test(text));assert(!tl.querySelector('[data-kpidung]')&&!tl.getElementById('kpiDuyet')&&!tl.getElementById('kpiLuu'));
  }
  for (const [cell,fn,api] of [
    ['NSDY','scrNsDuyet()','vagabond.yeu_cau_ns.ds_duyet'],
    ['NSXL','scrXepLich()','vagabond.cham_cong.xep_lich_xem'],
    ['NSCV','scrCv()','vagabond.cong_viec.danh_sach'],
    ['NSBC','scrBangCong()','vagabond.cham_cong.bang_cong']
  ]) {
    run('TC_QUYEN.ma={};S.chamCong={ql:1};');calls=[];await run(fn);assert.strictEqual(calls.length,0,cell+' thu trước API');
    g.reply=async m=>{calls.push(m);throw new Error('Ngoài phạm vi thử');};
    run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);
    assert.deepStrictEqual(calls,[api]);assert(tl.getElementById('vgbBody').textContent.includes('Ngoài phạm vi thử'));
  }
  // Thu ô Hồ sơ không chặn lối nộp hồ sơ bắt buộc.
  g.reply=async m=>{calls.push(m);return {khong_co:1};};calls=[];run('TC_QUYEN.ma={};');await run('scrHsns()');
  assert.deepStrictEqual(calls,['vagabond.ho_so_nhan_su.cua_toi']);
  // Không có ô quản lý vẫn gọi API cho phiếu và việc của mình; máy chủ quyết phạm vi.
  for(const fn of ['scrKPIToi()', 'scrKPICt()', 'scrCv()', 'scrCvCt("CV-A")']) {
    run('S.chamCong={ql:0};TC_QUYEN.ma={};');calls=[];
    g.reply=async m=>{calls.push(m);throw new Error('Lỗi đọc thử');};await run(fn);
    assert(calls.length===1,fn+' phải tới cửa máy chủ');
  }
  run('S.chamCong={ql:1};TC_QUYEN.ma={};');calls=[];await run('scrCvCt("CV-A")');assert(calls.length===1);
  // Ba màn con hợp lệ khi chỉ cha có trong boot, kể cả bản áp dụng cũ.
  for(const [fn,cell] of [['scrCdCc()','NSCD'],['scrQuyenNs()','NSCD'],['scrKPICau()','NSCD'],['scrKPICau()','KPI']]) {
    run('TC_QUYEN.ma={'+cell+':true};cdcKq=null;qnsKq=null;');calls=[];
    g.reply=async m=>{calls.push(m);return JSON.parse(JSON.stringify(reply[m]));};await run(fn);
    assert(calls.length,fn+' qua cha '+cell);
    assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn'));
  }
  // Khung dùng chung: tìm không dấu, giữ đúng nút DOM của ô gõ, lọc bằng sheet thật.
  g.rows=[
    {ten:'Đỗ Ánh',phu:'Bếp thử',bo_phan:'Bếp',tt:'Đã hoàn thành',ngay:'2026-12-20'},
    {ten:'Trần Bình',bo_phan:'Quầy',tt:'Chờ duyệt',ngay:'2026-11-01'},
    {ten:'Cao Chi',bo_phan:'Quầy',tt:'Cần xử lý',ngay:'2026-12-01'},
    {ten:'Dương Dung',bo_phan:'Bếp',tt:'Đã nghỉ',ngay:'2026-12-28'}
  ];
  run('nsDsChiDoc("Nhân viên",window.rows,"liên hệ.","2026-12-28")');
  const inp=tl.getElementById('nsdcTim');inp.focus();inp.value='do anh';inp.oninput();
  assert.strictEqual(tl.getElementById('nsdcTim'),inp);assert.strictEqual(tl.activeElement,inp);
  assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,1);
  assert(tl.getElementById('nsdcDong').textContent.includes('Đỗ Ánh'));
  inp.value='khong khop';inp.oninput();assert(tl.getElementById('nsdcDong').textContent.includes('Không có dòng khớp, bỏ lọc'));
  tl.querySelector('[data-nsdc-bo]').click();assert.strictEqual(inp.value,'');
  assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,4);
  function chon(k,label) {
    tl.querySelector('[data-nsdc-loc="'+k+'"]').click();
    const options=tl.querySelectorAll('.shi');const opt=options.find(x=>x.textContent.includes(label));assert(opt,label);opt.click();
  }
  chon('tt','Chờ duyệt (1)');assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,1);
  tl.querySelector('[data-nsdc-bo]').click();chon('bp','Bếp (2)');assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,2);
  tl.querySelector('[data-nsdc-bo]').click();chon('ngay','30 ngày');assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,3);
  chon('ngay','Tháng này');assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,3);
  tl.querySelector('[data-nsdc-bo]').click();
  const html=tl.getElementById('nsdcDong').innerHTML;
  for(const color of ['#0f766e','#b45309','#b42318','#667085'])assert(html.includes(color),color);
  assert(!tl.querySelector('[data-kpi-doc]')&&!tl.querySelector('[data-td-doc]'));
  // Cài đặt không có bộ phận, ngày: không chip vô dụng, không chữ giữ chỗ; Đang bật, Đang dùng màu xanh, tắt màu xám.
  g.rows=[{ten:'Máy A',phu:'Quầy thử',tt:'Đang bật'},{ten:'Máy B',tt:'Đang dùng'},{ten:'Máy C',tt:'Đang tắt'},{ten:'Máy D',tt:'Ngừng dùng'}];
  run('nsDsChiDoc("Máy in",window.rows,"thông tin riêng.")');
  assert.deepStrictEqual(Array.from(tl.querySelectorAll('[data-nsdc-loc]')).map(x=>x.getAttribute('data-nsdc-loc')),['tt']);
  assert(!tl.getElementById('nsdcDong').textContent.includes('Chưa có bộ phận'));
  const cd=tl.getElementById('nsdcDong').innerHTML;
  assert.strictEqual((cd.match(/#0f766e/g)||[]).length,2);assert.strictEqual((cd.match(/#667085/g)||[]).length,2);
  run('nsDsChiDoc("Nhân viên",[],"liên hệ.","2026-12-28")');assert(tl.getElementById('nsdcDong').textContent.includes('Chưa có dữ liệu'));
  console.log('B2b4 nhân sự: cửa màn, lối cá nhân và màn con, tìm giữ ô gõ, ba lọc và màu trạng thái đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
