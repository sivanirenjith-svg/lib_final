//* scripts.js - Django-based UI logic */
/* -----------------------------------
   GLOBAL DJANGO DATA FALLBACKS
----------------------------------- */
/* -----------------------------------
   FAVORITES DATA SOURCE
----------------------------------- */
function openIssuePopup(heading, list){
  $("#modalHeading").textContent = heading;

  if(list.length === 0){
    $("#modalContent").innerHTML = `<p>No records found.</p>`;
  } else {
    $("#modalContent").innerHTML = list.map(i => `
      <div style="display:flex;gap:10px;margin-bottom:14px;border-bottom:1px solid #eee;padding-bottom:10px">
        <img src="${i.book.cover_url}" style="width:55px;height:70px;border-radius:6px">
        <div style="font-size:14px">
          <strong>${i.book.title}</strong>
          <div>${i.book.author}</div>
          <p><b>Issued:</b> ${i.issued_at}</p>
          <p><b>Due:</b> ${i.due_at}</p>
          <p><b>Returned:</b> ${i.returned_at || "Not yet"}</p>
          <p><b>Fine:</b> ₹ ${i.fine}</p>
        </div>
      </div>
    `).join("");
  }

  $("#issueModal").style.display = "flex";
}

$("#modalClose")?.addEventListener("click", ()=> {
  $("#issueModal").style.display = "none";
});

$("#issueModal")?.addEventListener("click", e=> {
  if(e.target.id==="issueModal"){
    $("#issueModal").style.display="none";
  }
});


$("#showPast")?.addEventListener("click", ()=> openIssuePopup("Past Issued Books", PAST_ISSUES));
$("#showActive")?.addEventListener("click", ()=> openIssuePopup("Active Issues", ACTIVE_ISSUES));
$("#showPending")?.addEventListener("click", ()=> openIssuePopup("Pending Returns", RETURN_ISSUES));
let FAVORITES_DATA = [];

if (typeof window.FAVORITES_DATA !== "undefined") {
  FAVORITES_DATA = window.FAVORITES_DATA;
}


/* -----------------------------------
   BOOK DATA FROM DJANGO CONTEXT
----------------------------------- */
const books = typeof DJANGO_BOOKS !== "undefined" ? DJANGO_BOOKS : [];


/* ---- Utility shortcuts ---- */
function $(sel){ return document.querySelector(sel); }
function $all(sel){ return Array.from(document.querySelectorAll(sel)); }

/* -----------------------------------
   SEARCH PAGE LOADER
----------------------------------- */
function loadFavoritesOnDashboard(){
  const box = document.querySelector("#favList");
  if(!box) return;

  if(FAVORITES_DATA.length === 0){
    box.innerHTML = `<p class="small-muted">No favorites yet.</p>`;
    return;
  }

  box.innerHTML = "";
  FAVORITES_DATA.forEach(b=>{
    box.innerHTML += `
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
        <img src="${b.book__cover_url}"
             style="width:45px;height:60px;object-fit:cover;border-radius:5px">
        <div>
          <strong style="font-size:14px">${b.book__title}</strong>
          <div class="small-muted">${b.book__author}</div>
        </div>
      </div>
    `;
  });
}

function loadSearchPage(){
  if(typeof DJANGO_BOOKS === "undefined") return;
  const allBooks = DJANGO_BOOKS.slice();

  const resultsBox = document.getElementById("bookResults");
  if(!resultsBox) return;

  resultsBox.style.display = "grid";
  resultsBox.style.gridTemplateColumns = "repeat(4, 1fr)";
  resultsBox.style.gap = "18px";

  function render(list){
    resultsBox.innerHTML = "";

    if(list.length === 0){
      resultsBox.innerHTML = "<div class='card'>No books found.</div>";
      return;
    }

    list.forEach(b=>{
      resultsBox.innerHTML += `
        <div class="book-card" data-book='${JSON.stringify(b)}'
             style="cursor:pointer;padding:8px;display:flex;flex-direction:column;align-items:center;border:1px solid #eee;border-radius:10px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,0.05)">
          <img src="${b.cover_url}" 
               style="width:140px;height:180px;object-fit:cover;border-radius:6px">
          <h4 style="margin-top:6px;font-size:14px;text-align:center">${b.title}</h4>
        </div>
      `;
    });

    document.querySelectorAll(".book-card").forEach(card=>{
      card.addEventListener("click", ()=>{
        const b = JSON.parse(card.dataset.book);
        openModal(b);
      });
    });
  }

  // initial display
  render(allBooks);

  function filter(){
    const q = $("#searchQuery").value.toLowerCase();
    const cat = $("#categoryFilter").value;
    const auth = $("#authorFilter").value;
    const lang = $("#languageFilter").value;

    let list = allBooks.slice();

    if(q) list = list.filter(b=> (b.title+" "+b.author).toLowerCase().includes(q));
    if(cat) list = list.filter(b=> b.category===cat);
    if(auth) list = list.filter(b=> b.author===auth);
    if(lang) list = list.filter(b=> b.language===lang);

    render(list);
  }

  $("#searchQuery").addEventListener("input", filter);
  $("#categoryFilter").addEventListener("change", filter);
  $("#authorFilter").addEventListener("change", filter);
  $("#languageFilter").addEventListener("change", filter);

  /* ===== MODAL LOGIC ===== */
  function openModal(b){
  $("#modalCover").src = b.cover_url;
  $("#modalTitle").textContent = b.title;
  $("#modalAuthor").textContent = b.author;
  $("#modalCategory").textContent = b.category;
  $("#modalLang").textContent = b.language;
  $("#modalStatus").textContent = b.available ? "Available" : "Checked Out";

  const favBtn = $("#modalFavBtn");
  const resBtn = $("#modalReserveBtn");

  // Initial UI state
  let isFav = FAVORITES_DATA.some(f => f.book__id == b.id);
  paint();

  function paint(){
  if(isFav){
    favBtn.textContent = "❤️ Remove Favorite";
    favBtn.style.background = "#ffe083";
  } else {
    favBtn.textContent = "❤ Add to Favorite";
    favBtn.style.background = "";
  }
}


  favBtn.onclick = ()=>{
  fetch(`/api/fav/${b.id}/`)
    .then(r => r.json())
    .then(data => {

      if(data.status === "added"){
        isFav = true;
        FAVORITES_DATA.push({
          book__id: b.id,
          book__title: b.title,
          book__author: b.author,
          book__cover_url: b.cover_url
        });
      }

      if(data.status === "removed"){
        isFav = false;
        const updated = FAVORITES_DATA.filter(f => f.book__id != b.id);
        FAVORITES_DATA.splice(0, FAVORITES_DATA.length, ...updated);
      }

      paint();
      loadFavoritesOnDashboard();
    });
};


  // reserve logic stays same
  if(!b.available){
    resBtn.disabled = true;
    resBtn.textContent = "Unavailable";
  } else {
    resBtn.disabled = false;
    resBtn.textContent = "Reserve";
  }

  $("#bookModal").style.display = "flex";
}
 document.querySelector("#modalClose").addEventListener("click", ()=>{
    document.querySelector("#bookModal").style.display = "none";
  });
}


/* -----------------------------------
   PAGE DETECTOR
----------------------------------- */
document.addEventListener("DOMContentLoaded", ()=>{
  if($("#bookResults")){
    loadSearchPage();
  }
});


/* -----------------------------------
 HEADER (STATIC NOW - Django handles auth)
----------------------------------- */


/* -----------------------------------
 DASHBOARD
----------------------------------- */

/* -----------------------------------
 PROFILE PAGE
----------------------------------- */
function loadProfilePage(){
}

/* -----------------------------------
 COMPLAINT PAGE
----------------------------------- */
function loadComplaintPage(){

  const TYPES = ["Book damaged","Missing book","Account issue","Reservation issue","WiFi / Facilities","Other"];
  const sel = $('#complaintType');
  if(!sel) return;

  sel.innerHTML = TYPES.map(t=>`<option>${t}</option>`).join('');

  sel.addEventListener('change', ()=>{
    if(sel.value === "Other") $('#otherComplaintRow').style.display = 'block';
    else $('#otherComplaintRow').style.display = 'none';
  });
}

/* -----------------------------------
 ROOM BOOKING
----------------------------------- */
function loadRoomBookingPage(){
  $('#bookRoomBtn')?.addEventListener('click', ()=>{
    alert("Room booking backend coming soon!");
  });
}

/* scripts.js */

/* -----------------------------------
 INIT PAGE ROUTING
----------------------------------- */
document.addEventListener("DOMContentLoaded", ()=>{

  // Dashboard page
  if(document.querySelector("#booksGrid")){
    loadDashboard();
  }
  
  if(document.querySelector("#favList")){
    loadFavoritesOnDashboard();
  }



  // Profile page
  if(document.querySelector("#profileEmail")){
    loadProfilePage();
  }

  // Complaint page
  if(document.querySelector("#complaintDetails")){
    loadComplaintPage();
  }

  // Room Booking page
  if(document.querySelector("form[action*='room_booking']") || document.querySelector("#roomSlot")){
    loadRoomBookingPage();
  }

  // Search Books Page
  if(document.querySelector("#bookResults")){
    loadSearchPage();
  }

});
