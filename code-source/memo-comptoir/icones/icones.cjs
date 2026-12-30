// Refait les icônes PNG de l'écran d'accueil. Usage : node icones.cjs <dossier de sortie>
const {chromium}=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright');
const S={perfadom:['#134f91','<path d="M36 6h24M48 6v8"/><rect x="26" y="14" width="44" height="50" rx="8"/><path d="M26 40h44M48 64v8M42 72h12v10H42zM48 82v9"/>'],
conservation:['#0b5f53','<rect x="24" y="6" width="48" height="78" rx="6"/><path d="M24 34h48M35 16v8M35 44v14M32 84v6M64 84v6"/>'],
benzodiazepines:['#8a2f1b','<path d="M48 8l8 28 31-3-26 17 17 30-30-19-30 19 17-30L9 33l31 3z"/>'],
cytochromes:['#53308f','<path d="M12 12h72v72H12zM12 36h72M12 60h72M36 12v72M60 12v72"/><path d="M36 36h24v24H36z" fill="#fff"/>'],
ecrasables:['#7a1f5c','<path d="M12 46h72c0 22-14 38-36 38S12 68 12 46z"/><path d="M50 46L74 10"/><path d="M34 84h28"/>'],
memo:['#ffffff',null]};
const LOGO='<svg viewBox="0 0 48 48"><path d="M10 4h20l8 8v24H10z" fill="#fff" stroke="#111" stroke-width="4" stroke-linejoin="round"/><path d="M17 18h14M17 26h9" stroke="#111" stroke-width="4" stroke-linecap="round"/><path d="M2 41h44" stroke="#111" stroke-width="6"/></svg>';
(async()=>{const b=await chromium.launch(),p=await b.newPage();
for(const [n,[c,d]] of Object.entries(S))for(const t of [180,192,512]){
 await p.setViewportSize({width:t,height:t});
 // 60 % de la largeur : le dessin reste dans la zone sûre des icônes rondes d'Android
 await p.setContent(`<style>body{margin:0;height:100vh;display:grid;place-items:center;background:${c}}svg{width:60vw;height:60vw}</style>`+(d?`<svg viewBox="0 0 96 96" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`:LOGO));
 await p.screenshot({path:`${process.argv[2]}/${n}-${t}.png`})}
await b.close()})();
