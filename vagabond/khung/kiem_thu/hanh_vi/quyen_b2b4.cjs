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
    'vagabond.kpi.chi_tiet':{chi_doc:1,name:'K-A',ten_nguoi:'Nhân viên thử',ky:'2026-12',bo_phan:'Bếp thử',trang_thai:'Chờ quản lý'},
    'vagabond.kpi.cai_dat':{chi_doc:1,so_bo:1,so_bac:2,sua_duoc:0},
    'vagabond.tuyen_dung.tong_quan':{chi_doc:1,rows:[{name:'UV-A',ho_ten:'Ứng viên thử',ten_vi_tri:'Bếp thử',bo_phan:'BP-A',trang_thai:'Mới',creation:'2026-12-01'}]}
  };
  g.reply=async(m,a)=>{if(m==='vagabond.chuong.dem')return {};calls.push([m,a]);assert(m in reply,'API chưa khai '+m);return JSON.parse(JSON.stringify(reply[m]));};
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.masterUser=S.user;TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
  for(const [cell,fn] of [['TD','scrTuyenDung()'],['TD','scrTdChiTiet("UV-A")']]){
    run('TC_QUYEN.ma={};');calls=[];await run(fn);assert.strictEqual(calls.length,0,cell+' bị thu');
    run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);assert(calls.length,cell+' đọc');
    const body=tl.getElementById('vgbBody');assert(body.textContent.includes('Ứng viên thử'));
    assert.strictEqual((body.textContent.match(/Đang ẩn/g)||[]).length,1);
    assert(!/undefined|NaN|Bấm nút \+/.test(body.textContent));
    assert(!tl.querySelector('[data-tdthemhs]')&&!tl.querySelector('[data-tdchamlai]')&&!tl.querySelector('a[href*="xem_cv"]'));
  }
  for(const [cell,fn] of [['KPI','scrKPI()'],['KPI','scrKPICt()'],['KPICD','scrKPICau()'],['NSNV','scrNv()'],['NSMOI','scrMoiNv()'],['NSCD','scrNsCdGom()'],['NSCDC','scrCdCc()'],['NSQ','scrQuyenNs()'],['NSBAO','scrNsBaoCao()'],['NSBD','scrBienDong()']]){
    run('TC_QUYEN.ma={};');calls=[];await run(fn);assert.strictEqual(calls.length,0);
    run('TC_QUYEN.ma={'+cell+':true};kpiMa="K-A";');calls=[];await run(fn);assert(calls.length);
    const text=tl.getElementById('vgbBody').textContent;assert.strictEqual((text.match(/Đang ẩn/g)||[]).length,1);
    assert(!/undefined|NaN/.test(text));assert(!tl.querySelector('[data-kpidung]')&&!tl.getElementById('kpiDuyet')&&!tl.getElementById('kpiLuu'));
  }
  for (const [cell,fn,api] of [
    ['KPITOI','scrKPIToi()','vagabond.kpi.cua_toi'],
    ['HSNS','scrHsns(null,false,true)','vagabond.ho_so_nhan_su.cua_toi_hsns'],
    ['NSDY','scrNsDuyet()','vagabond.yeu_cau_ns.ds_duyet'],
    ['NSXL','scrXepLich()','vagabond.cham_cong.xep_lich_xem'],
    ['NSCV','scrCv()','vagabond.cong_viec.danh_sach'],
    ['NSBC','scrBangCong()','vagabond.cham_cong.bang_cong']
  ]) {
    run('TC_QUYEN.ma={};');calls=[];await run(fn);assert.strictEqual(calls.length,0,cell+' thu trước API');
    g.reply=async m=>{calls.push(m);throw new Error('Ngoài phạm vi thử');};
    run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);
    assert.deepStrictEqual(calls,[api]);assert(tl.getElementById('vgbBody').textContent.includes('Ngoài phạm vi thử'));
  }
  // Thu ô Hồ sơ không chặn lối nộp hồ sơ bắt buộc.
  g.reply=async m=>{calls.push(m);return {khong_co:1};};calls=[];run('TC_QUYEN.ma={};');await run('scrHsns()');
  assert.deepStrictEqual(calls,['vagabond.ho_so_nhan_su.cua_toi']);
  console.log('B2b4 nhân sự: cửa màn, dữ liệu chỉ đọc và nút đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
