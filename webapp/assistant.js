/* ALTMASH PRO local assistant helpers. No network or live quotes. */
function altmashAssistantReply(question){
 const q=String(question||'').toLowerCase();
 const positions=Object.entries(state.positions||{}).filter(([,p])=>p.qty>0);
 if(q.includes('portfolio')||q.includes('position')){
  let value=0,pl=0; positions.forEach(([s,p])=>{const px=state.watch.find(x=>x.symbol===s)?.price||p.avg;value+=px*p.qty;pl+=(px-p.avg)*p.qty;});
  return 'Cash '+money(state.cash)+', open positions '+positions.length+', market value '+money(value)+', unrealized P/L '+money(pl)+', realized P/L '+money(state.realized)+'. Based on saved manual prices.';
 }
 if(q.includes('risk')) return 'Risk per trade = account size × risk %. Shares = risk amount ÷ (entry − stop). Keep the planned loss small; gaps, fees and slippage can increase losses.';
 if(q.includes('scan')) {runLocalScan();return 'Local momentum scan completed below. It uses only manually saved price points, not live prices.';}
 if(q.includes('buy')||q.includes('sell')) return 'Use Quick Paper Trade on Overview or Paper Trade. Enter symbol, quantity and manual price. It only updates the local simulation.';
 const stock=state.watch.find(x=>q.toUpperCase().includes(x.symbol));
 if(stock){const a=stock.points||[];const pct=a.length>1?(a[a.length-1]/a[0]-1)*100:null;return stock.symbol+' saved price '+money(stock.price)+'. '+(pct===null?'Need at least two price points.':'Change across '+a.length+' saved points: '+pct.toFixed(2)+'%.')+' Not live data.';}
 return 'I can review your local portfolio, scan saved price points and explain risk. Try portfolio, scan, risk or a ticker symbol. This is a rule-based on-device helper, not a connected generative AI.';
}
function sendChat(){const input=document.querySelector('#chatInput');const q=input.value.trim();if(!q)return;const log=document.querySelector('#chatLog');const u=document.createElement('p');u.textContent='You: '+q;log.appendChild(u);const a=document.createElement('p');a.className='panel small';a.textContent='Assistant: '+altmashAssistantReply(q);log.appendChild(a);input.value='';}
function askChat(q){document.querySelector('#chatInput').value=q;sendChat();}
function runLocalScan(){const el=document.querySelector('#scanResults');if(!state.watch.length){el.textContent='Add symbols first.';return;}el.innerHTML=state.watch.map(x=>{const a=x.points||[];const pct=a.length>1?(a[a.length-1]/a[0]-1)*100:null;const label=a.length<3?'NEED MORE DATA':pct>1?'POSITIVE MOMENTUM':pct< -1?'NEGATIVE MOMENTUM':'SIDEWAYS';return '<div class="between" style="padding:9px;border-bottom:1px solid #293440"><b>'+esc(x.symbol)+'</b><span>'+label+'</span><span>'+(pct===null?'—':pct.toFixed(2)+'%')+'</span></div>';}).join('');}

function quickTrade(isBuy){const s=document.querySelector('#quickSymbol').value;const q=document.querySelector('#quickQty').value;const p=document.querySelector('#quickPrice').value;document.querySelector('#tSymbol').value=s;document.querySelector('#tSide').value=isBuy?'BUY':'SELL';document.querySelector('#tQty').value=q;document.querySelector('#tPrice').value=p;placePaperTrade();document.querySelector('#quickStatus').textContent=document.querySelector('#tStatus').textContent;if(document.querySelector('#tStatus').textContent.includes('recorded')){document.querySelector('#quickQty').value='';document.querySelector('#quickPrice').value='';}}
function askScan(){document.querySelector('#chatInput').value='scan';sendChat();}
function askPortfolio(){document.querySelector('#chatInput').value='portfolio';sendChat();}
function askRisk(){document.querySelector('#chatInput').value='risk';sendChat();}
