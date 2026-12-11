/* Filtre denetimi: tür filtresinin "gerçekleşen" ölçütü (actualHit) bağımsız hesapla aynı mı? Tüm biten, İY'li maçlarda. */
const {load}=require('./headless.js');const fs=require('fs'),vm=require('vm');
const A=load(__dirname+'/../index.html');const d=JSON.parse(fs.readFileSync(process.argv[2]||'sts-data.json','utf8'));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
vm.runInContext(`globalThis.__ah=actualHit;globalThis.__sc=sc;globalThis.__hp=hasPart;`,A.__ctx);
const ah=A.__ctx.__ah,sc=A.__ctx.__sc,hp=A.__ctx.__hp;const g=(a,b)=>a>b?'1':a<b?'2':'0';
const T=["r11","r01","r21","r20","r00","r10","r12","r02","r22","u05","h25","o35","i05a","i05u","i15a","i15u","i25a","m05u","m15a","m15u","m25a","m25u","m35a","m45a","m45u"];
const L={i05a:['h',.5,0],i05u:['h',.5,1],i15a:['h',1.5,0],i15u:['h',1.5,1],i25a:['h',2.5,0],m05u:['f',.5,1],m15a:['f',1.5,0],m15u:['f',1.5,1],m25a:['f',2.5,0],m25u:['f',2.5,1],m35a:['f',3.5,0],m45a:['f',4.5,0],m45u:['f',4.5,1]};
let n=0,bad={},cnt={};
for(const m of A.uniqFinished){if(!hp(m,'HT'))continue;const h=[sc(m,'HT','H'),sc(m,'HT','A')],f=[sc(m,'FT','H'),sc(m,'FT','A')];if(h[0]==null||f[0]==null)continue;n++;
 for(const t of T){let exp;if(t[0]==='r')exp=g(...h)+g(...f)===t.slice(1);else if(t==='u05')exp=f[0]+f[1]===0;else if(t==='h25')exp=h[0]+h[1]>=3;else if(t==='o35')exp=f[0]+f[1]>=4;
  else{const [p,l,u]=L[t],a=p==='h'?h:f,ta=a[0]+a[1];exp=u?ta>l:ta<l;}
  const got=ah(m,t);if(exp)cnt[t]=(cnt[t]||0)+1;if(got!==exp){bad[t]=(bad[t]||0)+1;if(bad[t]<=2)console.log('FARK',t,m.id,h.join(':'),f.join(':'),'beklenen',exp,'uygulama',got);}}}
console.log('maç',n,'hatalı:',JSON.stringify(bad),'\nsayım:',JSON.stringify(cnt));
