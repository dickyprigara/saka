/* @ds-bundle: {"format":4,"namespace":"Saka","components":[{"name":"Button"},{"name":"TextField"},{"name":"StatusLabel"},{"name":"DataTable"},{"name":"StatTile"},{"name":"BarChart"},{"name":"Notice"},{"name":"EmptyState"},{"name":"LoadingRows"},{"name":"Tabs"}]} */
(function(){
var R=window.React,h=R.createElement;
function cx(){return Array.prototype.filter.call(arguments,Boolean).join(' ')}
function Button(p){var q=Object.assign({type:'button'},p),v=p.variant||'secondary';delete q.variant;q.className=cx('sk-btn body-strong sk-btn--'+v,p.className);return h('button',q)}
function TextField(p){var id=R.useId(),q=Object.assign({type:'text'},p);delete q.label;delete q.hint;delete q.error;
 return h('div',{className:'sk-field'},h('label',{htmlFor:id,className:'body-strong'},p.label),p.hint&&h('span',{id:id+'h',className:'sk-hint small'},p.hint),p.error&&h('span',{id:id+'e',className:'sk-err small'},'Error: '+p.error),
  h('input',Object.assign(q,{id:id,className:'sk-input body','aria-invalid':p.error?true:undefined,'aria-describedby':cx(p.hint&&id+'h',p.error&&id+'e')||undefined})))}
function StatusLabel(p){return h('span',{className:'sk-status small sk-status--'+(p.tone||'neutral')},p.children)}
function DataTable(p){return h('div',{className:'sk-panel'},h('table',{className:'sk-table body'},p.caption&&h('caption',{className:'title'},p.caption),
 h('thead',null,h('tr',null,p.columns.map(function(c){return h('th',{key:c.key,scope:'col',className:cx('small',c.numeric&&'sk-num')},c.label)}))),
 h('tbody',null,p.rows.map(function(r,i){return h('tr',{key:r.id||i},p.columns.map(function(c,j){return h(j===0?'th':'td',{key:c.key,scope:j===0?'row':undefined,className:c.numeric?'sk-num':undefined},r[c.key])}))}))))}
function StatTile(p){return h('div',{className:'sk-panel sk-stat'},h('p',{className:'sk-lab body-strong'},p.label),h('p',{className:'display'},p.value),p.note&&h('p',{className:'sk-sub small'},p.note))}
function BarChart(p){var m=p.max||Math.max.apply(null,p.items.map(function(i){return i.value}));
 return h('section',{className:'sk-panel sk-chart'},h('h3',{className:'title'},p.title),h('ul',null,p.items.map(function(i){return h('li',{key:i.label,className:'body'},h('span',null,i.label),h('div',{className:'sk-track','aria-hidden':true},h('div',{className:cx('sk-bar',i.tone&&'sk-bar--'+i.tone),style:{width:Math.max(0,Math.min(100,i.value/m*100))+'%'}})),h('b',null,i.display||String(i.value)))})),p.source&&h('p',{className:'sk-src small'},'Source: '+p.source))}
function Notice(p){var t=p.tone||'info';return h('div',{className:'sk-notice sk-notice--'+t,role:t==='danger'?'alert':undefined},h('p',{className:'body-strong'},p.title),h('p',{className:'body'},p.children))}
function EmptyState(p){return h('div',{className:'sk-panel sk-empty'},h('h3',{className:'title'},p.title),h('p',{className:'body'},p.children),p.action)}
function LoadingRows(p){var a=[92,74,83,66,79,70,88,62].slice(0,p.rows||4);return h('div',{className:'sk-panel sk-load','aria-busy':true},h('p',{className:'body',role:'status'},p.label),a.map(function(w,i){return h('i',{key:i,'aria-hidden':true,style:{width:w+'%'}})}))}
function Tabs(p){var ref=R.useRef(null);function key(e){var d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();var n=p.items.length,i=p.items.findIndex(function(t){return t.id===p.value});i=(i+d+n)%n;p.onChange&&p.onChange(p.items[i].id);ref.current.children[i].focus()}
 return h('div',{ref:ref,className:'sk-tabs',role:'tablist','aria-label':p.label,onKeyDown:key},p.items.map(function(t){var on=t.id===p.value;return h('button',{key:t.id,type:'button',role:'tab','aria-selected':on,tabIndex:on?0:-1,className:'sk-tab body-strong',onClick:function(){p.onChange&&p.onChange(t.id)}},t.label)}))}
window.Saka={Button:Button,TextField:TextField,StatusLabel:StatusLabel,DataTable:DataTable,StatTile:StatTile,BarChart:BarChart,Notice:Notice,EmptyState:EmptyState,LoadingRows:LoadingRows,Tabs:Tabs};
})();
