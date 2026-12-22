
(function(){
  var q=document.getElementById('q'),cat=document.getElementById('fcat'),city=document.getElementById('fcity');
  if(!q)return;
  function run(){
    var text=q.value.toLowerCase(),c=cat.value,ci=city.value,shown=0;
    document.querySelectorAll('#alljobs .card').forEach(function(card){
      var ok=(!text||card.dataset.search.indexOf(text)>-1)&&(!c||card.dataset.category===c)&&(!ci||card.dataset.city===ci);
      card.style.display=ok?'':'none'; if(ok)shown++;
    });
    var n=document.getElementById('count'); if(n)n.textContent=shown+' jobs mil gayin';
  }
  [q,cat,city].forEach(function(el){el.addEventListener('input',run);el.addEventListener('change',run);});
})();
