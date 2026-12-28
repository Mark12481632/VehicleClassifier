const get = (id) => document.getElementById(id);
const input = get("photo"),
  drop = get("drop"),
  result = get("result");
const statusLine = get("status"),
  choose = get("choose");
choose.onclick = () => input.click();
input.onchange = () => {
  const file = input.files[0];
  input.value = "";
  if (file) submitPhoto(file);
};
get("again").onclick = () => {
  result.hidden = true;
  get("preview").removeAttribute("src");
  drop.hidden = false;
  statusLine.textContent = "";
  choose.focus();
};
for (const event of ["dragover", "drop"]) {
  window.addEventListener(event, (e) => e.preventDefault());
}
drop.ondragover = () => drop.classList.add("active");
drop.ondragleave = () => drop.classList.remove("active");
drop.ondrop = (e) => {
  drop.classList.remove("active");
  if (e.dataTransfer.files.length === 1) submitPhoto(e.dataTransfer.files[0]);
  else statusLine.textContent = "Drop one photo at a time.";
};
async function submitPhoto(file) {
  if (choose.disabled) return;
  if (file.size > 10 * 1024 ** 2) {
    statusLine.textContent = "Choose a photo no larger than 10 MB.";
    return;
  }
  choose.disabled = true;
  choose.textContent = "Classifying…";
  statusLine.textContent = "";
  try {
    const body = new FormData();
    body.append("photo", file);
    const response = await fetch("/classify", { method: "POST", body });
    const data = await response.json();
    if (!response.ok) {
      statusLine.textContent = data.error;
      return;
    }
    if (!["Bus", "Lorry"].includes(data.label) || !Number.isFinite(data.confidence)) throw Error();
    get("preview").src = "data:image/jpeg;base64," + data.preview;
    get("label").textContent = data.label;
    get("score").textContent = data.confidence >= 100 ? ">99.9%" : data.confidence + "%";
    document.querySelector("meter").value = data.confidence;
    drop.hidden = true;
    result.hidden = false;
    get("again").focus();
    statusLine.textContent = "";
  } catch {
    statusLine.textContent = "Upload failed. Check the server and try again.";
  } finally {
    choose.disabled = false;
    choose.textContent = "Choose photo";
  }
}
