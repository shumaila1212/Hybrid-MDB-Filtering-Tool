// ==UserScript==
// @name         MDB Studio - Mock board filter
// @namespace    local.mdb.studio
// @version      1.0
// @description  Inject an academic-only filter into the local mock MDB board.
// @match        http://127.0.0.1:5000/*
// @match        http://localhost:5000/*
// @grant        none
// ==/UserScript==
(function(){
 'use strict';
 let active=false, busy=false, last=null;
 function mount(){
  const heading=document.querySelector('#heading');
  const posts=document.querySelector('#posts');
  if(!heading||heading.textContent!=='Mock MDB'||!posts){active=false;last=null;return;}
  if(last===posts)return; last=posts; active=false;
  const btn=document.createElement('button');btn.textContent='Extension: show academic only';btn.className='secondary';
  posts.before(btn);
  btn.onclick=async()=>{
   if(busy)return; if(active){posts.querySelectorAll('article').forEach(a=>a.hidden=false);active=false;btn.textContent='Extension: show academic only';return;}
   busy=true;try{
    const articles=[...posts.querySelectorAll('[data-mdb-post]')];
    const token=document.querySelector('meta[name=csrf]').content;
    const res=await fetch('/api/classify',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':token},body:JSON.stringify({messages:articles.map(a=>a.querySelector('.message').textContent)})});
    if(!res.ok)throw Error('Classification failed');const data=await res.json();
    const mode=document.querySelector('#mode').value;
    articles.forEach((a,i)=>a.hidden=data.results[i][mode]!=='Academic');active=true;btn.textContent='Extension: show all posts';
   }catch(e){alert(e.message)}finally{busy=false;}
  };
 }
 new MutationObserver(mount).observe(document.body,{childList:true,subtree:true});mount();
})();
