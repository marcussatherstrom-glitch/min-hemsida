(function(){
var grid=document.getElementById('vgrid'),box=document.getElementById('filters'),cnt=document.getElementById('fcount'),sel=document.getElementById('sort');
if(!grid||!box)return;
var cards=[].slice.call(grid.querySelectorAll('.post')),orig=cards.slice();
function groups(){var g={};[].forEach.call(box.querySelectorAll('input[type=checkbox]:checked'),function(i){(g[i.getAttribute('data-f')]=g[i.getAttribute('data-f')]||[]).push(i.value)});return g}
function apply(){
 var g=groups(),n=0;
 cards.forEach(function(c){
  var ok=true;
  Object.keys(g).forEach(function(k){var have=(c.getAttribute('data-'+k)||'').split(' ');if(!g[k].some(function(v){return have.indexOf(v)>-1}))ok=false});
  c.hidden=!ok; if(ok)n++;
 });
 var s=sel.value,arr=orig.slice();
 if(s==='price')arr.sort(function(a,b){var x=parseFloat(a.getAttribute('data-price')),y=parseFloat(b.getAttribute('data-price'));if(isNaN(x))x=1e9;if(isNaN(y))y=1e9;return x-y});
 if(s==='name')arr.sort(function(a,b){return a.getAttribute('data-name').localeCompare(b.getAttribute('data-name'),'sv')});
 arr.forEach(function(c){grid.appendChild(c)});
 cnt.textContent=n===cards.length?'Visar alla '+n+' bastur.':'Visar '+n+' av '+cards.length+' bastur.';
}
box.addEventListener('change',apply);apply();
})();
