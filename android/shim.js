// Liga o app web às funções nativas do APK (voz, salvar CSV, imprimir).
window.SpeechSynthesisUtterance=class{constructor(t){this.text=t}};
Object.defineProperty(window,'speechSynthesis',{value:{cancel(){},speak:u=>Android.say(u.text)},configurable:true});
window.print=()=>Android.print();
const click=HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click=function(){
 if(!this.download||!this.href.startsWith('blob:'))return click.call(this);
 const name=this.download;
 fetch(this.href).then(r=>r.blob()).then(b=>{const f=new FileReader();f.onload=()=>Android.save(name,f.result.split(',')[1]);f.readAsDataURL(b)});
};
