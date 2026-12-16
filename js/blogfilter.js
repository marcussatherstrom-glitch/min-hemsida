(function(){
var box=document.getElementById('blogfilter'),grid=document.getElementById('blogposts');
if(!box||!grid)return;
var cards=[].slice.call(grid.querySelectorAll('.post')),chips=[].slice.call(box.querySelectorAll('.bf-chip')),
q=document.getElementById('bf-q'),cnt=document.getElementById('bf-count'),empty=document.getElementById('bf-empty'),topic='all';
box.hidden=false;
function norm(s){return (s||'').toLowerCase()}
function apply(){
 var t=norm(q.value).trim(),n=0;
 cards.forEach(function(c){
  var ok=(topic==='all'||c.getAttribute('data-topic')===topic)&&(!t||norm(c.getAttribute('data-title')).indexOf(t)>-1);
  c.hidden=!ok;if(ok)n++;
 });
 cnt.textContent=n===cards.length?'Visar alla '+n+' artiklar.':'Visar '+n+' av '+cards.length+' artiklar.';
 empty.hidden=n>0;
 try{var u=new URL(location.href);topic==='all'?u.searchParams.delete('amne'):u.searchParams.set('amne',topic);history.replaceState(null,'',u)}catch(e){}
}
function set(t){topic=t;chips.forEach(function(c){c.setAttribute('aria-pressed',c.getAttribute('data-t')===t?'true':'false')});apply()}
chips.forEach(function(c){c.addEventListener('click',function(){set(c.getAttribute('data-t'))})});
q.addEventListener('input',apply);
try{var p=new URL(location.href).searchParams.get('amne');if(p&&chips.some(function(c){return c.getAttribute('data-t')===p}))topic=p}catch(e){}
set(topic);
})();
