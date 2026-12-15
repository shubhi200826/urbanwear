const API="/api";
let currentRole="";
const $=id=>document.getElementById(id);
async function call(path,options={}){const r=await fetch(API+path,{credentials:"include",...options});const data=await r.json().catch(()=>({}));if(!r.ok)throw new Error(data.error||"Request failed");return data}
function showError(id,msg){$(id).textContent=msg}
async function start(){
 try{const me=await call("/me");currentRole=me.role;$("loginCard").hidden=true;$("app").hidden=false;$("userArea").innerHTML=`<span class="muted">${me.username} · ${me.role}</span> <button id="logout">Log out</button>`;$("logout").onclick=async()=>{await call("/logout",{method:"POST"});location.reload()};await refreshAll()}
 catch{$("loginCard").hidden=false}
}
$("loginForm").onsubmit=async e=>{e.preventDefault();try{await call("/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({username:$("username").value,password:$("password").value})});await start()}catch(err){showError("loginError",err.message)}};
document.querySelectorAll(".nav").forEach(b=>b.onclick=()=>{document.querySelectorAll(".nav").forEach(x=>x.classList.remove("active"));b.classList.add("active");document.querySelectorAll(".tab").forEach(x=>x.hidden=true);$(b.dataset.tab).hidden=false});
async function refreshAll(){await Promise.all([loadStats(),loadProducts()])}
$("refresh").onclick=refreshAll;
async function loadStats(){const d=await call("/dashboard");$("stats").innerHTML=[["Products",d.products],["Units in stock",d.units],["Inventory value",`₹${Number(d.inventory_value).toLocaleString("en-IN")}`],["Low stock",d.low_stock||0]].map(([a,b])=>`<div class="stat"><span>${a}</span><strong>${b}</strong></div>`).join("");const p=await call("/products");const low=p.filter(x=>x.stock<5);$("lowStock").innerHTML=low.length?low.map(x=>`<p>${esc(x.name)} <span class="pill">${x.stock} units left</span></p>`).join(""):"<p class='muted'>No low-stock products.</p>"}
async function loadProducts(){const rows=await call("/products");$("products").innerHTML=rows.map(p=>`<tr><td>${esc(p.name)}</td><td>${esc(p.sku||"—")}</td><td>${esc(p.category||"—")}</td><td>₹${p.price}</td><td>${p.stock}</td><td><button class="smallbtn" onclick="editProduct(${p.id})">Edit</button>${currentRole==="Admin"?`<button class="smallbtn danger" onclick="deleteProduct(${p.id})">Delete</button>`:""}</td></tr>`).join("")}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
window.editProduct=async id=>{const p=(await call("/products")).find(x=>x.id===id);$("productId").value=p.id;$("pname").value=p.name;$("psku").value=p.sku;$("pcategory").value=p.category;$("pprice").value=p.price;$("pstock").value=p.stock;$("saveProduct").textContent="Save changes"};
window.deleteProduct=async id=>{if(!confirm("Delete this product?"))return;try{await call(`/products/${id}`,{method:"DELETE"});await refreshAll()}catch(e){showError("inventoryMsg",e.message)}};
$("productForm").onsubmit=async e=>{e.preventDefault();const id=$("productId").value;const body={name:$("pname").value,sku:$("psku").value,category:$("pcategory").value,price:$("pprice").value,stock:$("pstock").value};try{await call(id?`/products/${id}`:"/products",{method:id?"PUT":"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});$("productForm").reset();$("productId").value="";$("saveProduct").textContent="Add product";showError("inventoryMsg","Saved successfully.");await refreshAll()}catch(err){showError("inventoryMsg",err.message)}};
$("csvFile").onchange=async e=>{const f=e.target.files[0];if(!f)return;const form=new FormData();form.append("file",f);try{const r=await fetch(API+"/upload",{method:"POST",credentials:"include",body:form});const d=await r.json();if(!r.ok)throw new Error(d.error);showError("inventoryMsg",d.message);await refreshAll()}catch(err){showError("inventoryMsg",err.message)}e.target.value=""};
$("export").onclick=async()=>{const r=await fetch(API+"/export",{credentials:"include"});if(!r.ok){alert("Export failed");return}const blob=await r.blob(),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="inventory-export.csv";a.click();URL.revokeObjectURL(url)};
$("promptForm").onsubmit=async e=>{e.preventDefault();try{const d=await call("/prompt",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prompt:$("promptText").value})});$("promptResult").textContent=JSON.stringify(d,null,2)}catch(err){$("promptResult").textContent=err.message}};
start();
