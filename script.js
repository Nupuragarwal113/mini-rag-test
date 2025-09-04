const API = "https://huggingface.co/spaces/nupuragarwal/minirag"; // change if deployed

async function insertDoc() {
    let text = document.getElementById("doc").value;
    let source = document.getElementById("source").value;
    let res = await fetch(API + "/insert", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({text, source})
    });
    let data = await res.json();
    document.getElementById("insertResult").innerText = "Inserted: " + data.text;
}

async function askQuery() {
    let query = document.getElementById("query").value;
    let res = await fetch(API + "/query", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({query})
    });
    let data = await res.json();
    document.getElementById("answer").innerText = data.answer;
    document.getElementById("sources").innerText = data.sources;
}
