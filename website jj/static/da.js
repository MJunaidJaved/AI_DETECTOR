(function(){
  const FLASK_FORWARD_URL = "/api/send-to-ml";

  window.addEventListener("load", ()=>{
    // First get data from Flask backend (SQLite)
    fetch("/fetch-db")
      .then(res => res.json())
      .then(payload => {
        // Now send this payload to ML API (backend → backend)
        fetch(FLASK_FORWARD_URL, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(payload)
        });
      })
      .catch(()=>{});
  });
})();
