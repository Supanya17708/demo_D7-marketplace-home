/* D7 demo: TH/EN switch + scale fixed-size design stages to the screen */
(function(){
  var KEY='d7-lang';
  function get(){try{return localStorage.getItem(KEY)||'th'}catch(e){return 'th'}}
  function set(l){try{localStorage.setItem(KEY,l)}catch(e){}}
  function apply(l){
    document.documentElement.lang=l;
    document.querySelectorAll('[data-en]').forEach(function(el){
      if(el.dataset.th===undefined) el.dataset.th=el.innerHTML;
      el.innerHTML = l==='en' ? el.dataset.en : el.dataset.th;
    });
    document.querySelectorAll('[data-en-label]').forEach(function(el){
      if(el.dataset.thLabel===undefined) el.dataset.thLabel=el.getAttribute('aria-label')||'';
      el.setAttribute('aria-label', l==='en' ? el.dataset.enLabel : el.dataset.thLabel);
    });
    var t=document.querySelector('title[data-en-title]');
    if(t){ if(!t.dataset.thTitle) t.dataset.thTitle=t.textContent; t.textContent = l==='en'?t.dataset.enTitle:t.dataset.thTitle; }
    document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===l))});
  }
  document.querySelectorAll('.lang button').forEach(function(b){
    b.addEventListener('click',function(){set(b.dataset.lang);apply(b.dataset.lang)});
  });
  apply(get());

  /* .stage elements are laid out at a fixed design width (data-w); shrink them on narrower screens */
  function fit(){
    document.querySelectorAll('[data-w]').forEach(function(el){
      var w=+el.dataset.w, min=+(el.dataset.min||0), max=+(el.dataset.max||1e9), vw=document.documentElement.clientWidth;
      el.style.zoom = (vw<w && vw>=min && vw<=max) ? (vw/w) : '';
    });
  }
  fit(); addEventListener('resize',fit);
})();
