// Loaded Hotel game SDK v1. Load once as a classic script inside the game.
(() => {
  'use strict';
  if(window.LoadedHotelSDK)return;
  const protocol='loaded-hotel/1',params=new URL(location.href).searchParams;
  const origin=params.get('hotelOrigin'),runId=params.get('runId');
  const trusted=new Set(['https://loadedhotel.com','https://nfthotel.app']);
  const active=parent!==window&&trusted.has(origin)&&/^[a-f0-9-]{36}$/.test(runId||'');
  const requests=new Map();
  let ready=null,closed=false;
  function receive(event){
    if(event.source!==parent||event.origin!==origin)return;
    const data=event.data;
    if(!data||data.protocol!==protocol||data.runId!==runId||typeof data.ok!=='boolean')return;
    const task=requests.get(data.id);
    if(!task)return;
    clearTimeout(task.timer);
    requests.delete(data.id);
    if(data.ok)task.resolve(data.result);
    else task.reject(Error(typeof data.error==='string'?data.error:'Hotel request failed.'));
  }
  function end(){
    closed=true;
    window.removeEventListener('message',receive);
    for(const task of requests.values()){
      clearTimeout(task.timer);
      task.reject(Error('Game closed.'));
    }
    requests.clear();
  }
  function call(method,args={}){
    if(!active||closed)return Promise.reject(Error('Launch this game from the hotel.'));
    if(requests.size>=12)return Promise.reject(Error('Wait for the previous requests to finish.'));
    return new Promise((resolve,reject)=>{
      const id=crypto.randomUUID();
      const timer=setTimeout(()=>{
        requests.delete(id);
        reject(Error('The hotel did not respond in time.'));
      },method==='requestEconomyAction'?80000:16000);
      requests.set(id,{resolve,reject,timer});
      try{parent.postMessage({protocol,runId,id,method,args},origin)}
      catch(error){requests.delete(id);clearTimeout(timer);reject(error)}
    });
  }
  function init(){
    if(closed)return Promise.reject(Error('Game closed.'));
    if(!ready)ready=call('init').catch(error=>{ready=null;throw error});
    return ready;
  }
  const invoke=async(method,args)=>{await init();return call(method,args)};
  if(active)window.addEventListener('message',receive);
  window.addEventListener('pagehide',end,{once:true});
  window.LoadedHotelSDK=Object.freeze({
    init,
    submitScore:(score,metadata={})=>invoke('submitScore',{score,metadata}),
    getLeaderboard:(scope='room')=>invoke('getLeaderboard',{scope}),
    requestEconomyAction:action=>invoke('requestEconomyAction',{action}),
    restart:()=>invoke('restart'),
    close:async()=>{if(!closed){try{return await call('close')}finally{end()}}}
  });
})();
