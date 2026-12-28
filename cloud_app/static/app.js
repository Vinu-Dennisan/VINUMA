const messagesEl=document.getElementById("messages");
const welcome=document.getElementById("welcome");
const form=document.getElementById("chat-form");
const promptEl=document.getElementById("prompt");
const dialog=document.getElementById("settings-dialog");
const tokenInput=document.getElementById("access-token");
let accessToken="";
let history=[];
function addMessage(role,content){welcome.classList.add("hidden");const row=document.createElement("div");row.className="message "+role;if(role==="assistant"){const avatar=document.createElement("span");avatar.className="avatar";avatar.textContent="V";row.append(avatar)}const bubble=document.createElement("div");bubble.className="bubble";bubble.textContent=content;row.append(bubble);messagesEl.append(row);messagesEl.scrollTop=messagesEl.scrollHeight;return bubble}
function setBusy(value){document.getElementById("send").disabled=value;document.getElementById("send").textContent=value?"…":"↑"}
async function sendMessage(text){const clean=text.trim();if(!clean)return;if(!accessToken){dialog.showModal();tokenInput.focus();return}addMessage("user",clean);history.push({role:"user",content:clean});history=history.slice(-40);promptEl.value="";promptEl.style.height="auto";setBusy(true);const pending=addMessage("assistant","Thinking…");try{const response=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+accessToken},body:JSON.stringify({messages:history.slice(-40)})});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Request failed");pending.textContent=data.reply;history.push({role:"assistant",content:data.reply});history=history.slice(-40)}catch(error){pending.textContent="I couldn't reach the AI service. "+error.message;if(error.message.toLowerCase().includes("token")){accessToken="";dialog.showModal()}}finally{setBusy(false);messagesEl.scrollTop=messagesEl.scrollHeight}}
form.addEventListener("submit",e=>{e.preventDefault();sendMessage(promptEl.value)});
promptEl.addEventListener("input",()=>{promptEl.style.height="auto";promptEl.style.height=Math.min(promptEl.scrollHeight,180)+"px"});
promptEl.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
document.getElementById("settings").addEventListener("click",()=>dialog.showModal());
document.getElementById("save-token").addEventListener("click",e=>{e.preventDefault();accessToken=tokenInput.value.trim();tokenInput.value="";dialog.close();if(accessToken)promptEl.focus()});
document.getElementById("new-chat").addEventListener("click",()=>{history=[];messagesEl.replaceChildren();welcome.classList.remove("hidden")});
document.querySelectorAll("[data-prompt]").forEach(b=>b.addEventListener("click",()=>{promptEl.value=b.dataset.prompt;sendMessage(promptEl.value)}));
let installPrompt=null;window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();installPrompt=e;document.getElementById("install").classList.remove("hidden")});
document.getElementById("install").addEventListener("click",async()=>{if(installPrompt){installPrompt.prompt();await installPrompt.userChoice;installPrompt=null}});
if("serviceWorker"in navigator)window.addEventListener("load",()=>navigator.serviceWorker.register("/sw.js").catch(()=>{}));
