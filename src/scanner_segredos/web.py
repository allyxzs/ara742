"""Página: portal detector de metais — arco com coluna de luzes e
esteira embaixo; cada arquivo/item passa pelo arco e o portal apita
(vermelho) quando acha segredo. Sem CDN, tudo embutido."""


def pagina_html() -> str:
    return """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 742 · Scanner de Segredos — portal detector de metais</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,serif;background:#191410;color:#f5ead6}
header{padding:16px 26px;border-bottom:3px solid #8a6d3b;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;align-items:center}
h1{margin:0;font-size:24px}h1 span{color:#e8b84b}
.sub{color:#c9b48f;font-size:13px;margin-top:4px;font-family:Verdana,sans-serif}
.placar{border:2px solid #e8b84b;border-radius:8px;padding:8px 16px;background:#241c12;font-family:Verdana,sans-serif}
.placar.apitou{border-color:#d64541;color:#ffb3ae}
main{display:grid;grid-template-columns:460px 1fr;gap:26px;padding:24px 26px;align-items:start}
@media(max-width:980px){main{grid-template-columns:1fr}}
.portal{position:relative;height:520px}
.arco{position:absolute;left:50%;top:6px;transform:translateX(-50%);width:330px;height:430px;
 border:26px solid #4a4238;border-bottom:0;border-radius:170px 170px 0 0;
 box-shadow:inset 0 0 0 4px #6b5f4c,0 14px 30px rgba(0,0,0,.5);background:rgba(255,240,210,.04)}
.arco.apitou{border-color:#8c2b27;animation:treme .18s 6}
@keyframes treme{0%{transform:translateX(-50%)}50%{transform:translateX(calc(-50% + 3px))}}
.luzes{position:absolute;top:70px;display:flex;flex-direction:column;gap:16px}
.luzes.esq{left:calc(50% - 196px)}.luzes.dir{right:calc(50% - 196px)}
.luz{width:16px;height:16px;border-radius:50%;background:#3a3226;border:2px solid #6b5f4c}
.luz.verde{background:#3fae5a;box-shadow:0 0 12px #3fae5a}
.luz.vermelha{background:#d64541;box-shadow:0 0 14px #d64541}
.placa{position:absolute;top:-2px;left:50%;transform:translateX(-50%);background:#e8b84b;color:#3a2c00;
 font-family:Verdana,sans-serif;font-weight:bold;font-size:13px;padding:5px 14px;border-radius:4px;white-space:nowrap}
.esteira{position:absolute;left:0;right:0;bottom:26px;height:54px;border-radius:8px;
 background:repeating-linear-gradient(90deg,#2e2a24 0 34px,#3d382f 34px 38px);border:2px solid #55493a;overflow:hidden}
.item{position:absolute;bottom:8px;background:#e8dcc0;color:#3a2c00;font-family:Consolas,monospace;
 font-size:12px;padding:7px 10px;border-radius:4px;border:1px solid #b8a67e;animation:passa 7s linear infinite;white-space:nowrap}
.item.sujo{background:#f3c1bd;border-color:#d64541}
@keyframes passa{from{left:-170px}to{left:105%}}
textarea{width:100%;height:300px;background:#241c12;color:#f5ead6;border:1px solid #6b5f4c;border-radius:8px;
 padding:12px;font-family:Consolas,monospace;font-size:13px}
button{background:#e8b84b;color:#3a2c00;border:0;border-radius:6px;padding:11px 22px;font-weight:bold;cursor:pointer;margin-top:12px}
button:hover{background:#ffd34d}
h2{font-size:17px;color:#e8b84b;margin:18px 0 12px}
.achado{background:#241c12;border-left:5px solid #d64541;border-radius:6px;padding:10px 14px;margin-bottom:10px;
 font-size:13px;line-height:1.55;font-family:Verdana,sans-serif}
.achado code{color:#ffd34d}
.limpo{border-left-color:#3fae5a}
</style></head><body>
<header>
 <div><h1>ARA 742 · <span>Scanner de Segredos</span></h1>
 <div class="sub">portal detector de metais — chaves e senhas vazadas detectadas antes do commit · 127.0.0.1:7420 · nada sai da máquina</div></div>
 <div class="placar" id="placar">portal calibrando…</div>
</header>
<main>
 <section class="portal" aria-label="portal detector de metais">
  <div class="arco" id="arco"></div>
  <div class="placa">DETECTOR DE SEGREDOS</div>
  <div class="luzes esq" id="luzes-esq"></div>
  <div class="luzes dir" id="luzes-dir"></div>
  <div class="esteira" id="esteira"></div>
 </section>
 <section>
  <h2 style="margin-top:0">Texto para passar pelo portal</h2>
  <textarea id="texto" spellcheck="false"></textarea>
  <button id="passar">Passar pelo portal</button>
  <p class="sub">Padrões AWS/GitHub/GitLab/Slack/Stripe/Google/JWT/chave privada + senha genérica por entropia de Shannon. Achados sempre mascarados; placeholders ignorados.</p>
  <h2>Itens retidos na revista</h2>
  <div id="achados"></div>
 </section>
</main>
<script>
// AVISO: valores FICTÍCIOS montados em runtime; nenhuma credencial real neste repo.
// Chave real vazada = revogar imediatamente no provedor.
var EXEMPLO=[
"# confi"+"g fictí"+"cia — n"+"enhum v"+"alor re"+"al",
"AWS_ACC"+"ESS_KEY"+"_ID=AKI"+"AEXEMPL"+"O123456"+"789",
"GITHUB_"+"TOKEN=g"+"hp_EXEM"+"PLOfict"+"icio123"+"4567890"+"abcdEFG"+"HIJK",
"STRIPE_"+"KEY=sk_"+"live_EX"+"EMPLOfi"+"cticio1"+"2345678"+"90",
"DB_PASS"+"WORD=X9"+"!kQ2#mZ"+"8$pL4&v"+"R7",
"SENHA=t"+"roque-e"+"sta-sen"+"ha",
"API_URL"+"=https:"+"//api.e"+"xemplo."+"com.br",
].join("\n");
document.getElementById("texto").value=EXEMPLO;
["luzes-esq","luzes-dir"].forEach(function(id){
  var caixa=document.getElementById(id);
  for(var i=0;i<7;i++){var l=document.createElement("div");l.className="luz";caixa.appendChild(l);}
});
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;");}
function desenhar(rel){
  var apitou=rel.total>0;
  var placar=document.getElementById("placar");
  placar.textContent=(apitou?"APITOU! ":"portal silencioso · ")+rel.veredito+" · "+rel.total+" segredo(s) · "+rel.ignorados+" placeholder(s) ignorado(s)";
  placar.className="placar"+(apitou?" apitou":"");
  document.getElementById("arco").className="arco"+(apitou?" apitou":"");
  document.querySelectorAll(".luz").forEach(function(l,i){
    l.className="luz "+(apitou?(i%2?"vermelha":""):"verde");
  });
  var esteira=document.getElementById("esteira");esteira.innerHTML="";
  var itens=rel.achados.length?rel.achados.map(function(a){return {rotulo:a.tipo+" "+a.mascarado,sujo:true};})
                               :[{rotulo:"commit limpo",sujo:false}];
  itens.forEach(function(item,i){
    var d=document.createElement("div");
    d.className="item"+(item.sujo?" sujo":"");d.textContent=item.rotulo;
    d.style.animationDelay=(i*1.4)+"s";
    esteira.appendChild(d);
  });
  var caixa=document.getElementById("achados");caixa.innerHTML="";
  if(!rel.achados.length)caixa.innerHTML='<div class="achado limpo">Nenhum segredo encontrado. Pode commitar.</div>';
  rel.achados.forEach(function(a){
    var d=document.createElement("div");d.className="achado";
    d.innerHTML="<b>["+a.severidade+"] linha "+a.linha+" · "+esc(a.tipo)+"</b> <code>"+esc(a.mascarado)+
      "</code> (entropia "+a.entropia.toFixed(2)+" bits/char)<br>→ "+esc(a.recomendacao);
    caixa.appendChild(d);
  });
}
function passar(){
  fetch("/api/escanear",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({texto:document.getElementById("texto").value,nome:"texto colado"})})
    .then(function(r){return r.json();}).then(desenhar);
}
document.getElementById("passar").addEventListener("click",passar);
fetch("/api/demo").then(function(r){return r.json();}).then(desenhar);
</script></body></html>"""
