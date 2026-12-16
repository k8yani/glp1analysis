(() => {
  const words = LANGUAGE_DATA;
  const byId = id => document.getElementById(id);
  const dialog = byId('welcome'), question = byId('general');
  const read = key => { try {return sessionStorage.getItem('sis-'+key)} catch {return null} };
  const save = (key,v) => { try {sessionStorage.setItem('sis-'+key,v)} catch {} };
  const originals = new Map();
  let language, generation = 0;
  function switchTo(lang) {
    generation++;
    originals.forEach((s,node)=>node.nodeValue=s);
    originals.clear();
    language = lang;
    save('language',lang);
    document.documentElement.lang = lang;
    document.documentElement.dir = ['ar','ur'].includes(lang)?'rtl':'ltr';
    document.querySelectorAll('[data-word]').forEach(el=>el.textContent=words[el.dataset.word][lang]);
    document.querySelectorAll('[data-lang]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.lang===lang));
    document.querySelectorAll('input[name=q], #term').forEach(el=>{
      el.placeholder=words.find[lang]; el.setAttribute('aria-label',words.find[lang]);
    });
    byId('language-note').hidden = lang==='en';
    byId('translate').hidden = !('Translator' in window);
    byId('translate').disabled=false;
    byId('progress').textContent = byId('translate').hidden ? words.unavailable[lang] : '';
    document.querySelectorAll('main p, main li, main h1, main h2, main h3, main article, main table').forEach(el=>{
      if (!el.querySelector('[data-word]')) { el.lang='en'; el.dir='ltr' }
    });
  }
  byId('translate').onclick = async () => {
    const run = generation, lang=language;
    let translator;
    byId('translate').disabled=true;
    byId('progress').textContent=' …';
    try {
      translator=await Translator.create({sourceLanguage:'en',targetLanguage:lang});
      const walker=document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);
      const nodes=[];
      while(walker.nextNode()){
        const n=walker.currentNode;
        if(!n.parentElement.closest('script,style,code,svg,[data-word],#hits,#bars,output,table,select') && /[a-z]{2}/i.test(n.data) && !/https?:|@/.test(n.data)) nodes.push(n);
      }
      const translated=[];
      for(const n of nodes) {
        if(run!==generation) return;
        byId('progress').textContent=' '+translated.length+' / '+nodes.length;
        translated.push(await translator.translate(n.data.trim()));
      }
      if(run!==generation) return;
      nodes.forEach((n,i)=>{ originals.set(n,n.data); n.data=' '+translated[i]+' ' });
      document.querySelectorAll('main [lang=en]').forEach(el=>{el.lang=lang;el.dir=document.documentElement.dir});
      byId('progress').textContent=' ✓';
    } catch {
      if(run===generation) byId('progress').textContent=words.unavailable[lang];
    } finally {translator?.destroy()}
  };
  document.querySelectorAll('[data-lang]').forEach(el=>el.onclick=()=>switchTo(el.dataset.lang));
  switchTo(['ar','ur','bn'].includes(read('language'))?read('language'):'en');
  function large(enabled) {
    document.documentElement.classList.toggle('large',enabled);
    byId('large').setAttribute('aria-pressed',enabled);
    save('large',enabled?'1':'0');
  }
  large(read('large')==='1');
  byId('large').onclick=()=>large(!document.documentElement.classList.contains('large'));
  const open = () => {
    if(dialog.showModal) dialog.showModal(); else dialog.setAttribute('open','');
    save('seen','1');
  };
  byId('ask-open').onclick=()=>{open();question.focus()};
  if(byId('community-question')) byId('community-question').onclick=byId('ask-open').onclick;
  function clear(){question.value='';byId('process').hidden=true}
  dialog.onclose=clear;
  window.addEventListener('pagehide',clear);
  byId('continue').onclick=()=>{if(dialog.close) dialog.close();else {dialog.removeAttribute('open');clear()}};
  byId('preview').onclick=()=>{byId('process').hidden=false;byId('process').scrollIntoView({block:'nearest'})};
  if(!read('seen')) open();
})();
