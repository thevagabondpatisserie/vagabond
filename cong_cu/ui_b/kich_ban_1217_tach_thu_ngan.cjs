/* v1217: trang chủ, phân hệ Đơn hàng và Sales, phân hệ Thu ngân POS. Chạy: chup.cjs --vai sales --kich-ban <tệp này>. */
async function cao(t){var h=await t.evaluate(function(){var v=document.getElementById('vgbBody');return v?v.scrollHeight-v.clientHeight:0;}),s=t.viewportSize();if(h>0){await t.setViewportSize({width:s.width,height:Math.min(s.height+h+8,3600)});await t.waitForTimeout(300);}}
async function hub(t,k){await t.click('.gt[data-nhom="'+k+'"]');await t.waitForSelector('#vgbBack');await t.waitForTimeout(300);await cao(t);}
module.exports=[{ten:'trang-chu',cho:'.gwrap',mo:cao},{ten:'don-hang-va-sales',cho:'.gwrap',mo:t=>hub(t,'BH')},{ten:'thu-ngan-pos',cho:'.gwrap',mo:t=>hub(t,'TN')}];
