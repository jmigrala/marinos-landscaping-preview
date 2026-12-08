(function(){
// lightbox
document.addEventListener('click',function(e){var a=e.target.closest('a[data-lb]');if(!a)return;e.preventDefault();
var d=document.createElement('div');d.className='lb';var i=document.createElement('img');i.src=a.getAttribute('href');var t=a.querySelector('img');i.alt=t?t.alt:'';d.appendChild(i);
d.addEventListener('click',function(){d.remove()});document.body.appendChild(d);});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){var l=document.querySelector('.lb');if(l)l.remove();}});
// quote form -> SMS or email (no server needed)
var f=document.getElementById('quote');if(!f)return;
var q=new URLSearchParams(location.search).get('service');
if(q){f.querySelectorAll('input[name=svc]').forEach(function(c){if(c.value===q)c.checked=true;});}
f.addEventListener('click',function(e){var b=e.target.closest('[data-send]');if(!b)return;
var v=function(id){return (document.getElementById(id).value||'').trim();};
var name=v('f-name'),phone=v('f-phone'),err=document.getElementById('f-err');
if(!name||!phone){err.hidden=false;return;}err.hidden=true;
var svcs=[].map.call(f.querySelectorAll('input[name=svc]:checked'),function(c){return c.value;}).join(', ');
var body='Quote request from the website\nName: '+name+'\nPhone: '+phone+(v('f-email')?'\nEmail: '+v('f-email'):'')+(v('f-town')?'\nTown: '+v('f-town'):'')+(svcs?'\nServices: '+svcs:'')+(v('f-msg')?'\nDetails: '+v('f-msg'):'');
if(b.dataset.send==='sms'){location.href='sms:+18567182600?&body='+encodeURIComponent(body);}
else{location.href='mailto:marinoslawns@gmail.com?subject='+encodeURIComponent('Quote request: '+name)+'&body='+encodeURIComponent(body);}
});
})();
